# Périmètre de Project-s-content

## 1. Mission
Fournir le contenu versionné du jeu : valeurs de gameplay et cartes, avec un manifeste d'intégrité. C'est la source unique de ces données pour le client, le serveur et le Lab.

## 2. Responsabilités
| Chemin | Contenu |
|---|---|
| `configs/movement.toml` | Constantes de déplacement |
| `configs/weapons.toml` | Armes et équipement |
| `configs/materials.toml` | Matériaux physiques (pénétration, son, couleur) |
| `configs/rules.toml` | Profils de match (MR15 compétitif officiel, MR12, MR16, duel, deathmatch, entraînement) |
| `maps/*.ron` | Cartes **générées** par `tools/ps-mapgen` (collisions, zones, spawns, navigation des bots) |
| `site/*.toml` | Textes FR/EN et captures des armes et des cartes pour le site web, hors manifeste : jamais livrés avec le jeu |
| `manifests/content.toml` | Taille, SHA-256 et destinataires (`client`, `server`) de chaque fichier, empreinte `GameData::fingerprint()` |
| `crates/ps-content-check` | Validation : chargement par la simulation épinglée, tests des valeurs livrées, manifeste à jour |
| `tools/ps-mapgen` | Génération des cartes originales à partir du code |

## 3. Ne contient jamais
Code de gameplay, asset propriétaire non autorisé, secret, configuration d'un serveur précis (voir Project-s-server pour le modèle, Project-s-infra pour les environnements).

## 4. Dépendances autorisées
Project-s-simulation (schémas des données, via tag épinglé) pour la validation et la génération des cartes.

## 5. Dépendances interdites
Rendu, réseau, back-end. Contrôlé par `boundaries.toml`.

## 6. Interfaces publiques
L'arborescence `configs/` + `maps/` + `manifests/` : un dossier qui la contient est un « dossier de contenu » (`--data`, `PS_CONTENT_DIR`).

## 7. Contrats
Schémas définis par `ps-sim::GameData` et `ps-physics::MapDef`. Client et serveur comparent `GameData::fingerprint()` : des données différentes sont refusées.

## 8. Performance
Données chargées une fois au démarrage. Le serveur ne charge que les fichiers marqués `server` : aujourd'hui tous, car il n'y a encore aucun asset purement cosmétique (les personnages, sons et effets sont procéduraux, dans le client et Project-s-engine).

## 9. Sécurité
SHA-256 de chaque fichier dans le manifeste. Les fins de ligne sont normalisées (LF) avant hachage.

## 10. Compilation
`cargo build --workspace`

## 11. Tests
`cargo test --workspace --release` puis `cargo run -p ps-content-check -- check .`

## 12. Versionnement
SemVer sur `version.txt` (repris dans le manifeste). Une valeur de gameplay modifiée = version mineure au minimum, avec la valeur avant/après au changelog. Les consommateurs épinglent la version dans `.content-version`.

## 13. Déploiement
Les releases du client et du serveur embarquent le contenu à la version épinglée.

## 14. Limites connues
- Bibliothèque d'assets : `assets/`, `catalog/assets.toml`, `licenses/`, `maps/dressing/`, `maps/thumbs/` sont hachés récursivement (octets bruts) et marqués `client` seul ; `configs/` et `maps/*.ron` restent `client` + `server`. Pipeline : `tools/asset-pipeline/` (Blender 4.2 headless). `ps-content-check` vérifie que chaque entrée du catalogue pointe vers un GLB au bon SHA-256 avec une source CC0/CC-BY redistribuable.
- Assets importés (CC0) : 42 décors Kenney (prototype-kit, city-kit-industrial, modular-buildings) et personnages/animations Quaternius (squelette commun) ; `weapons/`, `audio/`, `materials/` restent à créer. Les clips Mixamo restent locaux (`docs/mixamo.md`, `assets/animations/local/` ignoré et hors manifeste). Modular SciFi MegaKit téléchargé en cache mais non importé.
