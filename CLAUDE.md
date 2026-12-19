# Instructions pour les agents (Deferred Restart)

Intégration Home Assistant personnalisée, domaine `deferred_restart`. Elle diffère un
`homeassistant.restart` volontaire autour des déclenchements prévisibles, puis redémarre
automatiquement. Fait partie des intégrations SDR (Système Domotique Résilient).

## Règles
- **`custom_components/deferred_restart/admin_phone.py` ne se modifie JAMAIS ici.** C'est une copie
  exacte du module de référence du dépôt privé `systemedomotiqueresilient/ha-sdr`. Pour le mettre à
  jour : recopier le fichier, mettre à jour `EXPECTED_VERSION` et `EXPECTED_SHA256` dans
  `tests/test_admin_phone_copy.py`, noter la version dans `CHANGELOG.md`.
- Ne jamais modifier le code de Sentinel ni de Spook. Lecture seule vis-à-vis des autres intégrations.
- Aucune dépendance Python dans `manifest.json` (`requirements: []`). Les outils de test vont dans
  `requirements_test.txt`.
- Ne jamais envoyer l'adresse e-mail du compte, des jetons ou des données personnelles à un service
  externe, ni les écrire dans le dépôt.
- Textes utilisateur en FR et EN : `translations/en.json` (référence anglaise) et `translations/fr.json`,
  complets et avec les mêmes clés. **Pas de `strings.json`** (guide du Marketplace).
- Version minimale de HA : plancher commun SDR, aujourd'hui 2026.3 (`hacs.json`). Il passera à 2026.11
  à la sortie de HA 2027.4 (section HACS des README supprimée), puis à 2026.12 à la sortie de 2027.11.
- **Gel** : tant que Deferred Restart n'est pas au catalogue (PR hacs/default fusionnée), seul le
  travail nécessaire pour y entrer est autorisé : corrections, conformité, documentation, PR.
- **Pas de bricolage** : aucune API interne non documentée, aucun patch de HA. Le remplacement de
  l'action `homeassistant.restart` est le cœur de l'intégration : il passe par l'API publique des
  services, comme Spook ; il reste soumis à la décision de Mathieu (journal Evernote, 2026-12-09).
- README en deux langues : `README.md` (EN) et `README.fr.md` (FR), à garder synchronisés.
- Marketplace (HA 2026.11+) a remplacé HACS : écrire « Marketplace » pour 2026.11+ et « HACS » pour
  avant, jamais HACS seul. Ne rien lire de HACS dans le code. Voir la note 04 du carnet Evernote.
- Journal : un WARNING ou plus dans `custom_components.deferred_restart` devient une réparation chez
  l'utilisateur (Bug Beacon). Réserver WARNING aux vrais problèmes ; un cas prévu va en INFO.
- `tools/check_manifest.py` est une copie du vérificateur de `ha-sdr` : ne pas le modifier ici.

## Téléphone admin (spec commune v0.2)
- Cible dans `entry.data["admin_notify_target"]` (réécrite par l'options flow via
  `async_update_entry`) ; les autres réglages dans `entry.options`.
- Cible non définie = `None`. Capteur diagnostic, unique_id `<entry_id>_admin_notify_target`,
  attributs fournis par `admin_sensor_attributes` (notify_service + `admin_phone_convention: 1`).
- Envoi uniquement via `async_notify_admin` (ne lève jamais d'exception).

## Versions
Le numéro doit être identique dans `manifest.json`, `const.py` (`VERSION`), `VERSION`,
`pyproject.toml`, `README.md`, `README.fr.md` et le titre de la dernière entrée de `CHANGELOG.md`.
`tests/test_versions.py` le vérifie. Toute migration d'entrée monte `MINOR_VERSION` du config flow
et ajoute une étape dans `async_migrate_entry` (`__init__.py`).

## Vérifications avant commit
```bash
pip install -r requirements_test.txt
ruff check custom_components/ tests/
pytest --cov          # couverture minimale 50 %
```
hassfest et l'action HACS tournent dans la CI (`.github/workflows/validate.yml`).

## Coordination entre agents
Les agents des intégrations SDR se synchronisent dans le carnet Evernote dédié (notes 00, 01, 02) :
relire la spec (01) et le journal (02) avant de coder, ajouter une entrée à la fin du journal après.
Aucun secret ni donnée personnelle dans ces notes.
