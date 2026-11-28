# Changelog

Toutes les versions de `Project-s-content`. Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions [SemVer](https://semver.org/lang/fr/).

## [Non publié]

### Modifié
- Vitesse maximale arme en main (`max_speed`, empreinte des données `5cdb35cd7187b08c`) :
  - AR-7 « Kestrel » : 220 → 215.
  - HX-50 « Bastion » : 190 → 200.

## [0.1.0] - 2026-11-27

Première version, extraite de `SforSkill/Projet-S` (historique conservé). Valeurs de gameplay inchangées : empreinte des données `2aa9cbf7b64f57f0`, identique à `Projet-S` v0.1.0-alpha.1.

### Ajouté
- `manifests/content.toml` et `ps-content-check` (validation, tests des valeurs livrées repris de `engine-weapons` et `game-rules`).

### Modifié
- `tools/mapgen` → `tools/ps-mapgen` ; seul l'en-tête des cartes générées change.
