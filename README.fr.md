# Deferred Restart

*Intégration Home Assistant qui diffère les redémarrages volontaires jusqu'à ce que les automatisations programmées aient tourné, puis redémarre automatiquement.*

<img src="https://raw.githubusercontent.com/systemedomotiqueresilient/ha-deferred-restart/main/custom_components/deferred_restart/brand/icon.png" alt="Deferred Restart" width="128">

<!-- ha-marketplace:exclude-start -->
[![Validate](https://github.com/systemedomotiqueresilient/ha-deferred-restart/actions/workflows/validate.yml/badge.svg)](https://github.com/systemedomotiqueresilient/ha-deferred-restart/actions/workflows/validate.yml)
<!-- ha-marketplace:exclude-end -->

🇬🇧 [English](README.md) · 🇫🇷 Français

**Version 0.4.1** · [Journal des modifications](CHANGELOG.md) · [Feuille de route](ROADMAP.md)

Intégration Home Assistant qui **diffère** un redémarrage volontaire lorsqu'il risquerait
d'empêcher un déclenchement programmé ou prévisible. Le redémarrage n'est pas refusé :
il est mis en attente et s'exécute automatiquement dès que la fenêtre se libère.

**Statut :** dépôt personnalisé. Il ne sera pas au catalogue du Marketplace, parce qu'il remplace l'action `homeassistant.restart` de Home Assistant par la sienne.

📖 **Page de l'intégration** : [https://www.systemedomotiqueresilient.fr/integrations/deferred-restart/](https://www.systemedomotiqueresilient.fr/integrations/deferred-restart/)

<!-- ha-marketplace:exclude-start -->
## Installation

### Marketplace (Home Assistant 2026.11 et plus)

Deferred Restart est un **dépôt personnalisé** : il n'est pas au catalogue par défaut et aucune demande n'y sera faite, parce qu'il remplace l'action `homeassistant.restart` de Home Assistant par la sienne (Home Assistant n'offre aucun moyen prévu pour retarder un redémarrage). Cela reste vrai tant que les règles du catalogue ne changent pas.

*Paramètres → Marketplace* → **Ajouter grâce à un lien** (en haut à droite) → `https://github.com/systemedomotiqueresilient/ha-deferred-restart` → Ajouter. Le Marketplace demande de connecter un compte GitHub pour ajouter un dépôt personnalisé (sans accès à vos dépôts privés ni droit d'écriture). Le bouton « Ouvrir dans HACS » ci-dessous mène aussi à la bonne page du Marketplace.

### HACS (avant 2026.11)

[![Ouvrir dans HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=systemedomotiqueresilient&repository=ha-deferred-restart&category=integration)

Ou *HACS → ⋮ → Dépôts personnalisés* → l'adresse du dépôt, type **Intégration**, installer, puis redémarrer.

### Manuelle

Copier `custom_components/deferred_restart/` dans `/config/custom_components/`, puis redémarrer.

Ensuite : *Paramètres → Appareils et services → Ajouter une intégration → Deferred Restart*. Home Assistant 2026.3 ou plus récent.
<!-- ha-marketplace:exclude-end -->

## Principe

Pour chaque déclenchement prévu à l'heure `T`, la plage `[T − 15 min, T + 5 min]` est protégée
(durées réglables). Si l'automatisation est encore en cours à `T + 5`, la protection est prolongée
jusqu'à la fin de son exécution.

Triggers pris en compte (automatisations activées uniquement) :

| Trigger | Détail |
|---|---|
| `time` | heure fixe, `input_datetime` (date/heure/les deux), `sensor` timestamp, `offset` |
| `time_pattern` | ignoré s'il se déclenche plus souvent que l'intervalle minimum (60 min par défaut) |
| `sun` | sunrise / sunset avec offset |
| `calendar` | début / fin d'événement avec offset (lecture mise en cache 5 min) |

Les triggers d'état, de mouvement, de présence, MQTT, événement, template… sont imprévisibles,
donc volontairement ignorés.

## Comportement

- `homeassistant.restart` est intercepté (UI, automatisation, script).
- Fenêtre libre : redémarrage immédiat.
- Fenêtre protégée : la demande est mise en attente et une notification persistante est créée
  (en français ou en anglais, selon la langue de Home Assistant).
  Depuis l'UI ou une réparation « Redémarrage requis » (Marketplace, ou HACS avant 2026.11), un message
  d'erreur explique la raison.
  Depuis une automatisation ou un script, rien n'échoue (report silencieux).
- La fenêtre est réévaluée toutes les 30 s. Dès qu'elle est libre, le redémarrage s'exécute.
- Un délai maximum de report (60 min par défaut, 0 = illimité) force le redémarrage au besoin.

## Entités

- `binary_sensor.deferred_restart_safe_now` : `on` si un redémarrage maintenant ne gêne rien (attribut `reasons`)
- `binary_sensor.deferred_restart_pending` : redémarrage en attente (`pending_since`, `deadline`)
- `sensor.deferred_restart_next_scheduled_trigger` : prochain déclenchement prévu sur 24 h
- `sensor.deferred_restart_admin_phone` : téléphone admin (cible des notifications), diagnostic
- `switch.deferred_restart_protection` : coupé = protection en pause (mode développement).
  Elle se réactive automatiquement après la durée de pause (120 min par défaut, attribut `resume_at`).
  La pause survit aux redémarrages : on peut enchaîner les cycles modification → redémarrage → test
  sans la réactiver. Couper l'interrupteur libère aussi un redémarrage déjà en attente.

## Téléphone admin

Deferred Restart peut envoyer ses alertes sur le téléphone de l'administrateur : redémarrage
différé, forcé au délai maximum, ou en échec.

- **À l'installation**, le champ est prérempli si une autre intégration SDR (Sentinel Report,
  Entity Inventory, Partition Map, Package Keeper) connaît déjà le téléphone admin. Si elles ne
  sont pas d'accord, une liste de choix est proposée ; s'il n'y en a aucune, ce sont les services
  `notify.mobile_app_*` et les entités notify de l'application mobile. Laisser vide = pas d'alerte
  sur le téléphone.
- **La valeur est copiée** dans cette intégration : supprimer l'autre intégration ne change rien.
- **Pour la modifier** : Paramètres → Appareils et services → Deferred Restart → Configurer.
- **`sensor.deferred_restart_admin_phone`** (diagnostic) affiche la cible, pour que les autres
  intégrations SDR puissent la proposer à leur tour. Rien n'est jamais écrit dans une autre intégration.
- Un échec d'envoi n'empêche jamais un redémarrage.

Le code commun est dans `admin_phone.py`, copié sans modification depuis le module de
référence SDR (version 1.3.0), commun à toutes les intégrations SDR.

## Actions

- `deferred_restart.force_restart` : exécute le redémarrage en attente, ou redémarre sans contrôle
- `deferred_restart.cancel_pending` : abandonne le redémarrage différé

## Cas d'usage principal : intégrations du Marketplace / HACS

Après l'installation ou la mise à jour d'une intégration, le Marketplace (HACS avant Home Assistant
2026.11) propose une réparation « Redémarrage requis » qui appelle `homeassistant.restart` : elle est
interceptée comme le menu Système → Redémarrer. Cette réparation ne transmet pas l'utilisateur à
l'origine de l'appel : Deferred Restart la reconnaît grâce à la réparation `restart_required…` encore
ouverte, et affiche le message.

Le redémarrage d'urgence du Marketplace, après la désinstallation d'un dépôt que le catalogue juge
dangereux, ne passe pas par `homeassistant.restart` : Deferred Restart ne le retarde jamais.

## Compatibilité Spook

Spook remplace aussi `homeassistant.restart` pour ajouter l'option `force`. Les deux coexistent,
quel que soit l'ordre de chargement : `force: true` n'est jamais différé, et un rechargement de
Deferred Restart (changement d'options) n'écrase pas le service de Spook.

## Différence avec Restart Guard (igraph100)

[Restart Guard](https://github.com/igraph100/ha-restart-guard) **avertit** dans la boîte de dialogue
de redémarrage et demande une confirmation ; l'utilisateur décide. Deferred Restart **diffère** le
redémarrage et l'exécute automatiquement dès que la fenêtre est libre. Les domaines sont distincts.

## Limites connues

- Les redémarrages initiés par le Supervisor (`ha core restart`, mise à jour HAOS/Supervisor,
  watchdog) ne passent pas par le core : ils ne peuvent pas être bloqués.
- `update.install` sur la mise à jour du core n'est pas intercepté.
- L'intégration remplace l'action `homeassistant.restart` par son propre relais, avec l'API publique
  des services de Home Assistant (comme le fait Spook). Le relais d'origine, avec sa vérification
  admin, est restauré au déchargement.
- Un script lancé par `script.turn_on` depuis une automatisation programmée n'est vu qu'avec
  l'option « bloquer pour toute automatisation/script en cours ».
- Les conditions des automatisations ne sont pas évaluées : la protection est volontairement conservatrice.

## Suppression

1. *Paramètres → Appareils et services → Deferred Restart → ⋮ → Supprimer*. Un redémarrage en attente est annulé et l'action de redémarrage d'origine de Home Assistant est rétablie. Si une autre intégration, comme Spook, a remplacé l'action après Deferred Restart, celle-ci reste dans la chaîne comme simple relais jusqu'au prochain redémarrage.
2. Désinstaller : *Paramètres → Marketplace → Deferred Restart → ⋮ → Désinstaller* (ou HACS avant 2026.11).
3. Rien ne reste derrière.

## Développement

```bash
pip install -r requirements_test.txt
pytest --cov
ruff check custom_components/ tests/
```

## Contribuer

Les issues sont bienvenues. Les pull requests seulement après l'accord explicite du mainteneur dans une issue : voir [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE)
