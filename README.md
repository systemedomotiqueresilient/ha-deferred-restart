# Deferred Restart

<img src="https://raw.githubusercontent.com/systemedomotiqueresilient/ha-deferred-restart/main/custom_components/deferred_restart/brand/icon.png" alt="Deferred Restart" width="128">

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-deferred-restart/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-deferred-restart/actions/workflows/validate.yml)
<!-- ha-marketplace:exclude-end -->

🇬🇧 English · 🇫🇷 [Français](README.fr.md)

**Version 0.4.1** · [Changelog](CHANGELOG.md) · [Roadmap](ROADMAP.md)

A Home Assistant integration that **defers** a voluntary restart when it would prevent a
scheduled or predictable automation from running. The restart is not refused: it is queued
and runs automatically as soon as the window is clear.

**Status:** custom repository. It will not be in the Marketplace catalog, because it replaces Home Assistant's `homeassistant.restart` action with its own.

📖 **Integration page** (in French): [https://www.systemedomotiqueresilient.fr/integrations/deferred-restart/](https://www.systemedomotiqueresilient.fr/integrations/deferred-restart/)

<!-- ha-marketplace:exclude-start -->
## Installation

### Marketplace (Home Assistant 2026.11+)

Deferred Restart is a **custom repository**: it is not in the default catalog and no request will be made, because it replaces Home Assistant's `homeassistant.restart` action with its own (Home Assistant offers no supported way to delay a restart). This stays the case unless the catalog rules change.

*Settings → Marketplace* → **Add from link** (top right) → `https://github.com/systemedomotiqueresilient/ha-deferred-restart` → Add. The Marketplace asks you to connect a GitHub account to add a custom repository (no access to your private repositories, no write access). The “Open in HACS” button below also leads to the right Marketplace page.

### HACS (before 2026.11)

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-deferred-restart&category=integration)

Or *HACS → ⋮ → Custom repositories* → the repository URL, type **Integration**, install, then restart.

### Manual

Copy `custom_components/deferred_restart/` into `/config/custom_components/` and restart.

Then: *Settings → Devices & services → Add integration → Deferred Restart*. Requires Home Assistant 2026.3 or later.
<!-- ha-marketplace:exclude-end -->

## How it works

For every trigger due at time `T`, the range `[T − 15 min, T + 5 min]` is protected
(both durations are configurable). If the automation is still running at `T + 5`, protection
is extended until it finishes.

Supported triggers (enabled automations only):

| Trigger | Details |
|---|---|
| `time` | fixed time, `input_datetime` (date, time or both), timestamp `sensor`, `offset` |
| `time_pattern` | ignored if it fires more often than the minimum interval (60 min by default) |
| `sun` | sunrise / sunset with offset |
| `calendar` | event start / end with offset (read cached for 5 min) |

State, motion, presence, MQTT, event, template… triggers are unpredictable, so they are
deliberately ignored.

## Behaviour

- `homeassistant.restart` is intercepted (UI, automation, script).
- Window clear: the restart happens immediately.
- Protected window: the request is queued and a persistent notification is created
  (in French or English, following the Home Assistant language).
  From the UI or a "Restart required" repair (Marketplace, or HACS before 2026.11), an error message
  explains why.
  From an automation or a script, nothing fails (silent deferral).
- The window is re-evaluated every 30 s. As soon as it is clear, the restart runs.
- A maximum deferral time (60 min by default, 0 = unlimited) forces the restart if needed.

## Entities

- `binary_sensor.deferred_restart_safe_now`: `on` if restarting now would disturb nothing (`reasons` attribute)
- `binary_sensor.deferred_restart_pending`: a restart is queued (`pending_since`, `deadline`)
- `sensor.deferred_restart_next_scheduled_trigger`: next predictable trigger within 24 h
- `sensor.deferred_restart_admin_phone`: admin phone (notification target), diagnostic
- `switch.deferred_restart_protection`: off = protection paused (development mode).
  It turns itself back on after the pause duration (120 min by default, `resume_at` attribute).
  The pause survives restarts, so you can loop edit → restart → test without re-arming it.
  Turning the switch off also releases a restart that is already queued.

## Admin phone

Deferred Restart can send its alerts to the administrator's phone: a restart was deferred,
forced after the maximum deferral time, or failed.

- **At installation**, the field is pre-filled when another SDR integration (Sentinel Report,
  Entity Inventory, Partition Map, Package Keeper) already knows the admin phone. If they disagree,
  you pick from a list; if none exists, the `notify.mobile_app_*` services and the mobile app notify
  entities are offered. Leave it empty for no phone alerts.
- **The value is copied** into this integration: removing the other integration changes nothing.
- **Change it** in Settings → Devices & services → Deferred Restart → Configure.
- **`sensor.deferred_restart_admin_phone`** (diagnostic) shows the target, so the other SDR
  integrations can offer it in turn. Nothing is ever written to another integration.
- A failed notification never prevents a restart.

The shared code lives in `admin_phone.py`, copied unchanged from the SDR reference
module (version 1.3.0), shared by all SDR integrations.

## Actions

- `deferred_restart.force_restart`: runs the queued restart, or restarts right away without checks
- `deferred_restart.cancel_pending`: drops the deferred restart

## Main use case: Marketplace / HACS integrations

After installing or updating an integration, the Marketplace (HACS before Home Assistant 2026.11)
offers a "Restart required" repair that calls `homeassistant.restart`: it is intercepted just like
Settings → System → Restart. That repair does not pass on the user who triggered the call, so
Deferred Restart recognises it through the still-open `restart_required…` repair and shows the message.

The Marketplace's own emergency restart, after it removes a repository the catalog marks as
dangerous, does not go through `homeassistant.restart`: Deferred Restart never delays it.

## Spook compatibility

Spook also replaces `homeassistant.restart` to add a `force` option. Both work together whatever
the loading order: `force: true` is never deferred, and reloading Deferred Restart (after an
options change) does not overwrite Spook's service.

## How it differs from Restart Guard (igraph100)

[Restart Guard](https://github.com/igraph100/ha-restart-guard) **warns** you in the restart
dialog and asks for confirmation; you decide. Deferred Restart **defers** the restart and runs it
automatically once the window is clear. The two use different domains.

## Known limitations

- Restarts started by the Supervisor (`ha core restart`, HAOS/Supervisor updates, watchdog) do not
  go through Home Assistant Core, so they cannot be deferred.
- `update.install` on the Core update entity is not intercepted.
- The integration replaces the `homeassistant.restart` action with its own handler, using Home
  Assistant's public service API (as Spook does). The original handler, including its admin check,
  is restored when the integration unloads.
- A script started with `script.turn_on` from a scheduled automation is only taken into account
  with the "block for any running automation/script" option.
- Automation conditions are not evaluated: protection is deliberately conservative.

## Removal

1. *Settings → Devices & services → Deferred Restart → ⋮ → Delete*. A pending restart is cancelled and Home Assistant's original restart action is restored. If another integration, such as Spook, replaced the action after Deferred Restart, Deferred Restart stays in the chain as a plain pass-through until the next restart.
2. Uninstall it: *Settings → Marketplace → Deferred Restart → ⋮ → Uninstall* (or HACS before 2026.11).
3. Nothing is left behind.

## Development

```bash
pip install -r requirements_test.txt
pytest --cov
ruff check custom_components/ tests/
```

## Contributing

Issues are welcome. Pull requests only after the maintainer's explicit approval in an issue: see [CONTRIBUTING.md](CONTRIBUTING.md).

## License

[MIT](LICENSE)
