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
    assert hacs["homeassistant"] == "2026.3.0"
    assert hacs["zip_release"] is True
    assert hacs["filename"] == "deferred_restart.zip"


def test_manifest_categories() -> None:
    """Décision du 2026-12-10 : catégorie principale en premier."""
    manifest = json.loads(
        (ROOT / "custom_components/deferred_restart/manifest.json").read_text(encoding="utf-8")
    )
    assert manifest["categories"] == ["computers_network", "helpers"]


def test_translations_follow_marketplace_guide() -> None:
    """Pas de strings.json ; en.json et fr.json complets, avec les mêmes clés."""
    base = ROOT / "custom_components/deferred_restart"
    assert not (base / "strings.json").exists()

    def keys(node: object, prefix: str = "") -> set[str]:
        if isinstance(node, dict):
            out: set[str] = set()
            for key, value in node.items():
                out |= keys(value, f"{prefix}{key}.")
            return out
        return {prefix.rstrip(".")}

    en = json.loads((base / "translations/en.json").read_text(encoding="utf-8"))
    fr = json.loads((base / "translations/fr.json").read_text(encoding="utf-8"))
    assert keys(en) == keys(fr)
