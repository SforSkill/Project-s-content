# Changelog

Toutes les versions de `Project-s-content`. Format : [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versions [SemVer](https://semver.org/lang/fr/).

## [0.6.1](https://github.com/SforSkill/Project-s-content/compare/v0.6.0...v0.6.1) (2026-12-04)


### Bug Fixes

* **deps:** simulation v0.3.1 et manifeste régénéré ([6a27b00](https://github.com/SforSkill/Project-s-content/commit/6a27b003c8eaf29136e6577bfd1b1d4800f9d196))

## [0.6.0](https://github.com/SforSkill/Project-s-content/compare/v0.5.0...v0.6.0) (2026-12-03)


### Features

* carte de_kovna, armes texturées, ambiance et personnage liquide ([#14](https://github.com/SforSkill/Project-s-content/issues/14)) ([836dc11](https://github.com/SforSkill/Project-s-content/commit/836dc11475b1228abfc96f3d03f92af675821010))
* **site:** scènes des captures prises à chaque release ([#13](https://github.com/SforSkill/Project-s-content/issues/13)) ([428d351](https://github.com/SforSkill/Project-s-content/commit/428d35120a112858f4d93eff8c0fefa472e8e8ce))
* **site:** textes et captures des armes et cartes pour le site ([#11](https://github.com/SforSkill/Project-s-content/issues/11)) ([faee8ae](https://github.com/SforSkill/Project-s-content/commit/faee8aea225660816b1e041b366d2a1a4fea01e0))

## [0.5.0](https://github.com/SforSkill/Project-s-content/compare/v0.4.0...v0.5.0) (2026-12-01)


### Features

* **animations:** clips UAL retargetés pour le rig procédural ([#8](https://github.com/SforSkill/Project-s-content/issues/8)) ([0eafec7](https://github.com/SforSkill/Project-s-content/commit/0eafec77ec5cede378d7b5cb6190f7c9f7150523))

## [0.4.0](https://github.com/SforSkill/Project-s-content/compare/v0.3.0...v0.4.0) (2026-11-30)


### Features

* bibliothèque d'assets CC0, cartes Redline et Foundry ([#6](https://github.com/SforSkill/Project-s-content/issues/6)) ([0bef058](https://github.com/SforSkill/Project-s-content/commit/0bef05802c1229520c47f1c742b790fbef250fe6))

## [0.3.0](https://github.com/SforSkill/Project-s-content/compare/v0.2.0...v0.3.0) (2026-11-28)


### Features

* **maps:** proportions des cartes et récupération du recul ([#4](https://github.com/SforSkill/Project-s-content/issues/4)) ([45d33cc](https://github.com/SforSkill/Project-s-content/commit/45d33ccd3504d9198bc9f4326e350503ffc38375))

## [0.2.0](https://github.com/SforSkill/Project-s-content/compare/v0.1.0...v0.2.0) (2026-11-28)


### Features

* **maps:** ajoute ps_aim_duel, arène de duel aim ([#2](https://github.com/SforSkill/Project-s-content/issues/2)) ([2862f59](https://github.com/SforSkill/Project-s-content/commit/2862f59a84a6a851f5299d0d21d3d839c804316e))
* **weapons:** ajuste la vitesse max de l'AR-7 et du HX-50 ([#1](https://github.com/SforSkill/Project-s-content/issues/1)) ([2636455](https://github.com/SforSkill/Project-s-content/commit/2636455971f600ab9668cf7e6fbfd9071379b156))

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
