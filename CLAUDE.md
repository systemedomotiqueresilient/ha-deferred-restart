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
- **Pas de bricolage** : aucune API interne non documentée, aucun patch de HA. Seule exception, accordée
  par Mathieu le 2026-12-10 : le remplacement de l'action `homeassistant.restart`, cœur de l'intégration,
  par l'API publique des services, comme Spook. En contrepartie, pas d'entrée au catalogue (pas de gel).
- **Contributions** : `CONTRIBUTING.md` est la copie du fichier commun de `ha-sdr/templates` (ne pas le
  modifier ici) ; pas de pull request sans accord explicite de Mathieu dans une issue.
- README en deux langues : `README.md` (EN) et `README.fr.md` (FR), à garder synchronisés.
- Marketplace (HA 2026.11+) a remplacé HACS : écrire « Marketplace » pour 2026.11+ et « HACS » pour
  avant, jamais HACS seul. Ne rien lire de HACS dans le code. Voir la note 04 du carnet Evernote.
- Journal : un WARNING ou plus dans `custom_components.deferred_restart` devient une réparation chez
  l'utilisateur (Bug Beacon). Réserver WARNING aux vrais problèmes ; un cas prévu va en INFO.
- `tools/check_manifest.py` est une copie du vérificateur de `ha-sdr` : ne pas le modifier ici.

- **Statut** : dépôt personnalisé, hors catalogue (décision du 2026-12-10, exception à la règle « pas de
  bricolage » parce que l'action `homeassistant.restart` est remplacée). Pas de demande au catalogue.
- **Identité Git** : auteur et committer `systemedomotiqueresilient
  <317274367+systemedomotiqueresilient@users.noreply.github.com>` ; Claude en co-auteur accepté ; jamais
  l'ancienne adresse noreply sans l'id ni une adresse personnelle. Contrôle :
  `git log --all --format='%an <%ae> | %cn <%ce>' | sort -u`.
- **CHANGELOG** : phrase d'en-tête Keep a Changelog 1.1.0 (fr) et SemVer ; rubriques Ajouté, Modifié,
  Obsolète, Supprimé, Corrigé, Sécurité.
- **Dépôt GitHub** : description en anglais ; zip construit à chaque push sur main (job `build-zip`) et
  joint aux releases (`release.yml`) ; topics fixés par Mathieu, contrôlés par le job `repository`.
- **Leçons de la revue du catalogue** : pas de `allowlist_external_dirs`, pas de lecture du `hass.data`
  d'une autre intégration, pas de rechargement automatique de page, imports seulement depuis `__all__`,
  pas d'accès disque sur la boucle principale. Ressources proposées, jamais copiées.

## Liste de fin de version obligatoire (note 00)
Une version n'est terminée que si tout est fait dans le même tour de travail que le code :
1. CHANGELOG et versions cohérents partout (voir « Versions »).
2. Fiche du site : `src/content/integrations/deferred-restart.md` du dépôt `systemedomotiqueresilient/sdr-site`
   (version, miseAJour, texte, ligne du journal des versions ; pas de tableau). Seulement cette fiche.
3. Ligne « Deferred Restart » de `SUIVI.md` dans `systemedomotiqueresilient/sdr-suivi-integrations`,
   commit « Deferred Restart : <changement> », `git pull --rebase` avant.
4. Entrée à la fin de la note 02 du carnet Evernote.
5. Bundle avec HEAD (`git bundle list-heads` montre HEAD et la branche), identité Git conforme.
Un changement de statut sans nouvelle version déclenche les points 2 à 4.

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
