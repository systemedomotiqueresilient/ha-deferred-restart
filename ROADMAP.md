# Feuille de route

Historique des versions : [CHANGELOG.md](CHANGELOG.md).

## Prévu

- Vérifier sur une installation réelle : réception sur le téléphone, vrai Spook, réparation « Redémarrage requis » du Marketplace (HA 2026.11+).
- Prochaine version : plan complet des modèles README SDR (`ha-sdr/templates`), workflows des modèles avec `iqs_check`, garde de tests « aucun accès disque sur la boucle ».
- Suivre les nouvelles versions du module `admin_phone.py` publiées dans `ha-sdr` (recopie à l'identique, test de SHA-256 à mettre à jour). La 2.0.0 retirera la liste fermée des sœurs.

## Idées

- Intercepter `update.install` sur la mise à jour du core.
- Utiliser la condition native `homeassistant.restart_required`.
- Évaluer les conditions des automatisations pour réduire les reports inutiles.
- Hub SDR : pas de brique tant que Deferred Restart n'a pas de panneau.

## Écarté

- Reboot de l'hôte : bouton caché par défaut dans HA, pas de raison valable de complexifier (décision de Mathieu, 2026-11).
- Inscription au catalogue du Marketplace : Deferred Restart remplace l'action `homeassistant.restart` ; il reste un dépôt personnalisé tant que les règles du catalogue ne changent pas (décision du 2026-12-10).

## Jalons

- 2026-11-16 : renommage de Restart Guard en Deferred Restart (nom déjà pris).
- 2026-12-10 : statut de dépôt personnalisé, hors catalogue.
- 2026-12-19 : plancher de Home Assistant passé à 2026.3 (version 0.4.1).
