# Roadmap

## Fait
- 0.1.0 : report des redémarrages autour des déclenchements prévisibles.
- 0.2.0 : renommage, mode développement, réparations HACS, compatibilité Spook, CI.
- 0.3.0 : téléphone admin (module commun `admin_phone.py` 1.1.0), tests et couverture.
- 0.3.1 : module `admin_phone.py` 1.2.0 (Outdoor Brief reconnue comme sœur).
- 0.4.0 : notifications persistantes et raisons traduites (FR/EN), libellés lisibles des déclencheurs, `admin_phone.py` 1.3.0, Marketplace (HA 2026.11+), manifest commun vérifié.

## Prochaines étapes
- Vérifier sur une installation réelle : réception sur le téléphone, vrai Spook, réparation « Redémarrage requis » du Marketplace (HA 2026.11+).
- Release complète (une préversion n'atteint pas les utilisateurs du Marketplace par défaut), puis inscription au catalogue du Marketplace, qui fige aussi le nom et le domaine.
- Suivre les nouvelles versions du module `admin_phone.py` publiées dans `ha-sdr` (recopie à l'identique, test de SHA-256 à mettre à jour). La 2.0.0 retirera la liste fermée des sœurs.
- Hub SDR : Deferred Restart n'a pas de panneau, donc pas de brique pour l'instant.

## Idées, non planifiées
- Intercepter `update.install` sur la mise à jour du core.
- Utiliser la condition native `homeassistant.restart_required`.
- Évaluer les conditions des automatisations pour réduire les reports inutiles.

## Écarté
- Reboot de l'hôte : bouton caché par défaut dans HA, pas de raison valable de complexifier.
