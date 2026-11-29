"""Report du redémarrage et notifications vers le téléphone admin."""

from __future__ import annotations

from datetime import timedelta
from unittest.mock import patch

from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import issue_registry as ir
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.deferred_restart.admin_phone import CONF_ADMIN_NOTIFY_TARGET
from custom_components.deferred_restart.const import DEFAULTS, DOMAIN

PHONE = "notify.mobile_app_pixel_9"


async def _scheduled_automation(hass: HomeAssistant, minutes_ahead: int = 8) -> None:
    """Automatisation à trigger time dans quelques minutes : fenêtre protégée."""
    at = (dt_util.now() + timedelta(minutes=minutes_ahead)).strftime("%H:%M:00")
    assert await async_setup_component(
        hass,
        "automation",
        {
            "automation": [
                {
                    "id": "volets",
                    "alias": "Volets matin",
                    "triggers": [{"trigger": "time", "at": at}],
                    "actions": [],
                }
            ]
        },
    )
    await hass.async_block_till_done()


async def _setup(hass: HomeAssistant, target: str | None) -> MockConfigEntry:
    entry = MockConfigEntry(
        domain=DOMAIN,
        version=1,
        minor_version=2,
        data={CONF_ADMIN_NOTIFY_TARGET: target},
        options=DEFAULTS,
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


async def test_restart_allowed_when_window_clear(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _setup(hass, PHONE)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    assert len(restart_calls) == 1
    assert notify_calls == []


async def test_deferral_notifies_admin_phone_once(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _scheduled_automation(hass)
    entry = await _setup(hass, PHONE)

    # Demande d'automatisation (sans utilisateur) : report silencieux
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.async_block_till_done()

    assert restart_calls == []
    assert entry.runtime_data.pending_call is not None
    assert len(notify_calls) == 1  # une seule notification par report
    call = notify_calls[0]
    assert call.service == "mobile_app_pixel_9"
    assert call.data["title"] == "⏳ Restart deferred"
    assert "Volets matin" in call.data["message"]
    assert call.data["data"] == {
        "tag": "deferred_restart_pending",
        "notification_icon": "mdi:timer-sand",
    }
    persistent = hass.states.get("persistent_notification.deferred_restart_pending")
    if persistent is not None:  # selon la version de HA, pas toujours exposée en état
        assert persistent.attributes["title"].startswith("⏳")
    assert hass.states.get("binary_sensor.deferred_restart_pending").state == "on"


async def test_deferral_without_target_sends_nothing(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _scheduled_automation(hass)
    entry = await _setup(hass, None)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.async_block_till_done()
    assert entry.runtime_data.pending_call is not None
    assert notify_calls == []


async def test_deadline_forces_restart_after_notifying(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _scheduled_automation(hass)
    entry = await _setup(hass, PHONE)
    guard = entry.runtime_data
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.async_block_till_done()
    notify_calls.clear()

    guard.pending_since = dt_util.utcnow() - timedelta(minutes=DEFAULTS["max_defer_minutes"] + 1)
    await guard._async_tick()
    await hass.async_block_till_done()

    assert len(restart_calls) == 1
    assert len(notify_calls) == 1
    assert notify_calls[0].data["title"] == "⚠️ Restart forced"
    assert "forcing restart" in notify_calls[0].data["message"]
    assert notify_calls[0].data["data"]["notification_icon"] == "mdi:restart-alert"
    assert guard.pending_call is None


async def test_french_messages(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    hass.config.language = "fr"
    await _scheduled_automation(hass)
    await _setup(hass, PHONE)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.async_block_till_done()
    assert notify_calls[0].data["title"] == "⏳ Redémarrage différé"
    assert notify_calls[0].data["message"].startswith("Redémarrage différé")


async def test_pause_releases_pending_restart(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _scheduled_automation(hass)
    entry = await _setup(hass, PHONE)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.services.async_call(
        "switch", "turn_off", {"entity_id": "switch.deferred_restart_protection"}, blocking=True
    )
    await entry.runtime_data._async_tick()
    await hass.async_block_till_done()
    assert len(restart_calls) == 1


async def test_cancel_pending(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _scheduled_automation(hass)
    entry = await _setup(hass, PHONE)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.services.async_call(DOMAIN, "cancel_pending", {}, blocking=True)
    assert entry.runtime_data.pending_call is None
    assert restart_calls == []


async def test_failed_restart_notifies(
    hass: HomeAssistant, notify_calls: list[ServiceCall]
) -> None:
    """Redémarrage différé refusé par HA (ex : configuration invalide)."""

    async def _refuse(call: ServiceCall) -> None:
        raise HomeAssistantError("configuration invalide")

    hass.services.async_register("homeassistant", "restart", _refuse)
    await _scheduled_automation(hass)
    entry = await _setup(hass, PHONE)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    await hass.async_block_till_done()
    notify_calls.clear()

    await entry.runtime_data._async_run_pending()
    await hass.async_block_till_done()

    assert len(notify_calls) == 1
    assert notify_calls[0].data["title"] == "🚨 Restart failed"
    assert "configuration invalide" in notify_calls[0].data["message"]
    assert notify_calls[0].data["data"]["notification_icon"] == "mdi:alert-octagon"


def _persistent_calls(mock_create) -> list[tuple[str, str]]:
    """(titre, message) de chaque notification persistante créée."""
    return [(c.kwargs["title"], c.args[1]) for c in mock_create.call_args_list]


async def test_persistent_notification_english(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    await _scheduled_automation(hass)
    await _setup(hass, PHONE)
    with patch(
        "custom_components.deferred_restart.guard.persistent_notification.async_create"
    ) as create:
        await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
        await hass.async_block_till_done()

    reasons = hass.states.get("binary_sensor.deferred_restart_safe_now").attributes["reasons"]
    assert len(reasons) == 1
    assert reasons[0].startswith("Volets matin: due at ")
    assert reasons[0].endswith(" (fixed time)")
    title, message = _persistent_calls(create)[0]
    assert title == "⏳ Deferred Restart: restart deferred"
    assert message.startswith("A restart is pending and will run as soon as possible:")
    assert "- Volets matin: due at " in message
    assert "Restart will be forced by " in message
    assert "`deferred_restart.force_restart` or `deferred_restart.cancel_pending`" in message


async def test_persistent_notification_french(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    hass.config.language = "fr"
    await _scheduled_automation(hass)
    await _setup(hass, PHONE)
    with patch(
        "custom_components.deferred_restart.guard.persistent_notification.async_create"
    ) as create:
        await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
        await hass.async_block_till_done()

    title, message = _persistent_calls(create)[0]
    assert title == "⏳ Deferred Restart : redémarrage différé"
    assert message.startswith("Un redémarrage est en attente")
    assert "- Volets matin : prévue à " in message
    assert "(heure fixe)" in message
    assert "Redémarrage forcé au plus tard à " in message
    assert "(heure fixe)" in notify_calls[0].data["message"]


async def test_failed_restart_persistent_english(
    hass: HomeAssistant, notify_calls: list[ServiceCall]
) -> None:
    async def _refuse(call: ServiceCall) -> None:
        raise HomeAssistantError("invalid configuration")

    hass.services.async_register("homeassistant", "restart", _refuse)
    await _scheduled_automation(hass)
    entry = await _setup(hass, None)
    await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    with patch(
        "custom_components.deferred_restart.guard.persistent_notification.async_create"
    ) as create:
        await entry.runtime_data._async_run_pending()
    title, message = _persistent_calls(create)[0]
    assert title == "🚨 Deferred Restart: restart failed"
    assert message == "Deferred restart failed: invalid configuration"


async def _ui_like_restart(hass: HomeAssistant) -> str:
    """Appel sans contexte, comme le font les réparations du Marketplace et de HACS."""
    try:
        await hass.services.async_call("homeassistant", "restart", {}, blocking=True)
    except HomeAssistantError:
        return "message"
    return "silencieux"


async def test_marketplace_restart_repair_is_human(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    """Réparation « Redémarrage requis » du Marketplace (HA 2026.11+) : message affiché."""
    await _scheduled_automation(hass)
    await _setup(hass, PHONE)
    assert await _ui_like_restart(hass) == "silencieux"  # aucune réparation ouverte
    ir.async_create_issue(
        hass,
        "marketplace",
        "restart_required_123456_v1.2.0",
        is_fixable=True,
        severity=ir.IssueSeverity.WARNING,
        translation_key="restart_required",
    )
    assert await _ui_like_restart(hass) == "message"
    assert restart_calls == []


async def test_hacs_restart_repair_is_human(
    hass: HomeAssistant, restart_calls: list[ServiceCall], notify_calls: list[ServiceCall]
) -> None:
    """Réparation « Redémarrage requis » de HACS (HA 2026.2 à 2026.10)."""
    await _scheduled_automation(hass)
    await _setup(hass, PHONE)
    ir.async_create_issue(
        hass,
        "hacs",
        "restart_required_abc",
        is_fixable=True,
        severity=ir.IssueSeverity.WARNING,
        translation_key="restart_required",
    )
    assert await _ui_like_restart(hass) == "message"
