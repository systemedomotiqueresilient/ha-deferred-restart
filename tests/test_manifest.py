"""Le manifest respecte le modèle commun des intégrations SDR (check_manifest.py)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).parent.parent


def _checker():
    spec = importlib.util.spec_from_file_location(
        "check_manifest", ROOT / "tools" / "check_manifest.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_manifest_follows_sdr_model() -> None:
    manifest = json.loads(
        (ROOT / "custom_components/deferred_restart/manifest.json").read_text(encoding="utf-8")
    )
    version = (ROOT / "VERSION").read_text(encoding="utf-8")
    assert _checker().check(manifest, version) == []


def test_hacs_json_minimum_version() -> None:
    hacs = json.loads((ROOT / "hacs.json").read_text(encoding="utf-8"))
    assert hacs["name"] == "Deferred Restart"
    assert hacs["homeassistant"] == "2026.2.0"
