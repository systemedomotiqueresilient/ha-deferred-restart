"""La copie d'admin_phone.py doit rester identique à la référence ha-sdr."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from custom_components.deferred_restart import admin_phone

# Référence : ha-sdr, commit bdbe0ec, MODULE_VERSION 1.3.0.
EXPECTED_VERSION = "1.3.0"
EXPECTED_SHA256 = "38f74609b319ceb0c56395ff13454d8bbdc72246b1dc02bcf6ad4babf768ddf8"


def test_admin_phone_is_unmodified_copy() -> None:
    content = Path(admin_phone.__file__).read_bytes()
    assert hashlib.sha256(content).hexdigest() == EXPECTED_SHA256
    assert admin_phone.MODULE_VERSION == EXPECTED_VERSION


def test_own_domain_is_a_sibling() -> None:
    """Les autres intégrations SDR doivent pouvoir lire notre entité."""
    assert "deferred_restart" in admin_phone.SIBLING_PLATFORMS


def test_codeowners_allow_open_recognition() -> None:
    """admin_phone 1.3.0 reconnaît une sœur par le codeowner SDR de son manifest."""
    manifest = json.loads(
        (Path(admin_phone.__file__).parent / "manifest.json").read_text(encoding="utf-8")
    )
    assert admin_phone.SDR_CODEOWNER in manifest["codeowners"]
