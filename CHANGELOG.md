# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions selon [SemVer](https://semver.org/lang/fr/).

## [0.4.1] - 2026-12-19

Version de conformité aux règles communes des intégrations SDR. Aucune nouvelle fonction. Deferred Restart reste un **dépôt personnalisé, hors catalogue** (décision du 2026-12-10) : il remplace l'action `homeassistant.restart`, ce que le catalogue n'accepte pas.

### Ajouté
- Zip `deferred_restart.zip` joint à chaque release (workflow `release.yml`, `zip_release` dans `hacs.json`) et construit à chaque push sur `main` (job `build-zip`).
- Contrôle de la description et des topics du dépôt dans le workflow de validation (job `repository`).
- Lien vers la page de l'intégration sur le site SDR dans les deux README.

### Modifié
- README : statut « dépôt personnalisé, hors catalogue » dit franchement, installation par lien du Marketplace (HA 2026.11+) ou dépôt personnalisé HACS (avant) ; mention des préversions retirée (la 0.4.0 est une release complète).
- Catégories du manifest : `computers_network` (principale), puis `helpers`.
- Plus d'accès au registre interne des services (`hass.services._services`) : Deferred Restart lit l'action `homeassistant.restart` avec l'API publique `async_services_for_domain`. Le comportement ne change pas.
- Plus de `strings.json`, comme le demande le guide de publication du Marketplace : `translations/en.json` et `translations/fr.json` complets, avec les mêmes clés (vérifié par un test).
- Version minimale de Home Assistant : **2026.3** (`hacs.json`), plancher commun des intégrations SDR.
- README : section d'installation et badge encadrés par les marqueurs `ha-marketplace:exclude`, pour qu'ils n'apparaissent pas en double dans le Marketplace (HA 2026.12+).

## [0.4.0] - 2026-11-29

La 0.3.2, jamais publiée, est incluse dans cette version.

### Ajouté
- **Module `admin_phone.py` 1.3.0**, copié tel quel depuis `ha-sdr` (commit `bdbe0ec`), SHA-256 `38f74609b319ceb0c56395ff13454d8bbdc72246b1dc02bcf6ad4babf768ddf8`, vérifié par un test. Le capteur « Téléphone admin » expose désormais le marqueur `admin_phone_convention: 1` (via `admin_sensor_attributes`), ce qui permet aux autres intégrations SDR de le reconnaître sans liste fermée. Quand la cible est une entité notify de l'application mobile, l'icône et le tag sont maintenant transmis au service `notify.mobile_app_*` du même téléphone.
- **Marketplace (HA 2026.11+)** : sa réparation « Redémarrage requis » est reconnue comme une demande humaine, comme celle de HACS (test ajouté). Son redémarrage d'urgence après la désinstallation d'un dépôt dangereux ne passe pas par `homeassistant.restart` et n'est jamais retardé.
- Vérificateur de manifest commun (`tools/check_manifest.py`, copie de `ha-sdr` 74310a8) lancé par les tests.

### Modifié
- README : installation par le Marketplace (HA 2026.11+), puis par HACS (avant), avec la marche pour recevoir les préversions.
- `hacs.json` : version minimale de Home Assistant passée à 2026.2.0, la version réellement testée, comme les autres intégrations SDR.
- Journal : le redémarrage forcé au délai maximum est consigné en INFO et non plus en WARNING, puisque c'est un comportement prévu (consigne Bug Beacon : un WARNING devient une réparation chez l'utilisateur).
- **Notifications persistantes, message d'erreur de l'interface et raisons de blocage** en français ou en anglais selon la langue de Home Assistant, comme les notifications du téléphone. L'attribut `reasons` du capteur « Sûr maintenant » suit la même langue.
- **Raisons plus lisibles** : le type de déclencheur n'apparaît plus sous son nom technique. « Volets matin : déclenchement time prévu à 07:00 » devient « Volets matin : prévue à 07:00 (heure fixe) » (EN : « Volets matin: due at 07:00 (fixed time) »). Libellés : heure fixe, motif horaire, soleil, agenda.
- Tests : 34 (notifications persistantes FR et EN, échec en anglais, marqueur de convention, manifest, réparations du Marketplace et de HACS).

## [0.3.1] - 2026-11-21

### Modifié
- Module `admin_phone.py` passé en **MODULE_VERSION 1.2.0**, copié tel quel depuis `ha-sdr` (commit `77a8992`), SHA-256 `1d720150ff1c709547018236afcb1c555e630c504be0c34b20fe0b79ed80545b`, vérifié par un test. Seul changement : `outdoor_brief` ajouté aux intégrations sœurs, ce qui permet de proposer le téléphone admin choisi dans Outdoor Brief. Aucune fonction ni signature modifiée.

## [0.3.0] - 2026-11-21

### Ajouté
- **Téléphone admin** (convention commune SDR, spec v0.2) :
  - module `admin_phone.py` **MODULE_VERSION 1.1.0**, copié tel quel depuis `ha-sdr` (commit `dfc42ab`), SHA-256 `32b3619e975eaeb0606252b4cdca9f3d2402854193f88619cd4bde383b30e1f9`, vérifié par un test ;
  - capteur diagnostic `sensor.deferred_restart_admin_phone`, unique_id `<entry_id>_admin_notify_target`, état et attribut `notify_service` = cible ou `None` ;
  - champ « Téléphone admin » dans le config flow, prérempli via `suggest_admin_target` (une valeur chez les sœurs = préremplie, plusieurs = liste, aucune = services `notify.mobile_app_*` puis entités notify mobiles) ; saisie libre, refusée si elle n'est pas du type `notify.xxx` (`invalid_target`) ;
  - même champ dans l'options flow ; la valeur est stockée dans `entry.data["admin_notify_target"]` (réécrite par `async_update_entry`), les réglages restent dans `entry.options` ;
  - alertes envoyées au téléphone via `async_notify_admin` : redémarrage différé (une fois par report), forcé au délai maximum (envoyé avant le redémarrage), ou en échec. Un échec d'envoi n'empêche jamais un redémarrage. Messages en français si la langue du serveur est le français, en anglais sinon.
  - icônes : titres avec émoji (⏳ différé, ⚠️ forcé, 🚨 échec) sur le téléphone et dans les notifications persistantes ; pour un service `notify.mobile_app_*`, `data.notification_icon` (icône MDI, Android) et `data.tag` = `deferred_restart_pending`, pour que chaque annonce remplace la précédente sur le téléphone.
- Tests pytest (`tests/`) : 25 tests, couverture 77 %, dont aucune / une / plusieurs valeurs sœurs, plateforme non listée ignorée, suppression d'une sœur, options flow, migration, envoi, cohérence des versions.
- `pyproject.toml` (pytest, couverture, ruff alignés sur `ha-sdr`), `requirements_test.txt` (outils de test uniquement), job « Tests » dans la CI.
- `VERSION`, `ROADMAP.md`, `CLAUDE.md`.

### Modifié
- Entrée de configuration en version **1.2** : migration 1.1 → 1.2 automatique et sans perte (ajout de `admin_notify_target: None` dans `entry.data`, réglages conservés).

## [0.2.0] - 2026-11-16

### Ajouté
- Renommage en **Deferred Restart** (domaine `deferred_restart`), le nom Restart Guard étant déjà pris.
- Interrupteur `switch.deferred_restart_protection` : pause de la protection (mode développement), réactivation automatique, état conservé après redémarrage.
- Reconnaissance des réparations HACS « Redémarrage requis » comme demande humaine.
- Compatibilité avec l'option `force` de Spook, quel que soit l'ordre de chargement.
- README EN + FR, licence MIT, icône, workflows hassfest et HACS, catégorie `computers_network`.

## [0.1.0] - 2026-11-15

### Ajouté
- Première version (sous le nom Restart Guard) : report de `homeassistant.restart` autour des déclenchements `time`, `time_pattern`, `sun` et `calendar`, exécution automatique quand la fenêtre se libère, délai maximum de report.
