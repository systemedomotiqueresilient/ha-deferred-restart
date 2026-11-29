# Outils

`check_manifest.py` : copie à l'identique du vérificateur de manifest commun aux intégrations SDR
(dépôt de référence `ha-sdr`, dossier `manifest/`, commit `74310a8`). Ne pas le modifier ici.

```bash
python tools/check_manifest.py custom_components/deferred_restart/manifest.json VERSION
```

Il est aussi lancé par `tests/test_manifest.py`.
