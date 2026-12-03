# Cartes

Les cartes sont **écrites en code** dans `tools/ps-mapgen/src/main.rs`, puis générées
dans `maps/*.ron` avec `cargo run -p ps-mapgen`. Le code se relit, la génération est
reproductible, et toute la géométrie est originale.

La construction se fait en trois temps :
1. une grille de cases de 96 unités est creusée dans la roche ;
2. les murs sont fusionnés en un minimum de boîtes ;
3. les éléments sont ajoutés : caisses, plates-formes, murs minces traversables,
   rampes.

| Carte | Nom | Briques | Modes | Usage |
|---|---|---|---|---|
| `aim_redline_ps` | Redline | 74 + 47 props | training, duel, deathmatch | arène industrielle symétrique 2304 x 3072 (symétrie centrale testée) : conteneurs, caisses, passerelle à 96 u, ligne rouge centrale ; habillage GLB |
| `de_foundry` | Foundry | 117 + 42 props | competitive (5v5 MR15), deathmatch | carte bombe originale : 2 sites (A surélevé 32 u, B avec mezzanine 96 u), mid autour d'un four avec passerelle, 3 voies (A long, mid, tunnel B), garage, fenêtre et tôle traversables ; habillage GLB |
| `de_kovna` | Kovna | 79 + 54 props | competitive (5v5 MR15) | carte bombe originale, aciérie désaffectée (grille de 48 u, `kovna.rs`) : A extérieur (cour des silos, quai 32 u), B couvert (halle de coulée, four, deck 96 u), mid sur un crassier de 48 u ; spawns décalés NE/SO ; habillage GLB (kit `kovna.*`), ambiance sonore. Layout, kit, mesures, playtest : `docs/kovna/` |
| `ps_aim_duel` | Aim Duel | 26 | duel, deathmatch, training | arène 1v1 longue et étroite : longue ligne de vue entre les spawns, couverts bas symétriques, lignes rouges au sol (milieu, couloirs) |
| `ps_citadel` | Citadelle | 50 | competitive, deathmatch, training | carte compétitive : 2 sites de bombe, zones d'achat, routes longues et courtes, murs traversables |
| `ps_duel_lab` | Duel Lab | 23 | duel, deathmatch, training | arène 1v1 ; utilisée par les tests réseau et le laboratoire |
| `ps_training_lab` | Training Lab | 56 | training, deathmatch | stand de tir : cibles, murs de chaque matériau pour tester la pénétration |

## Échelle (hull 32 x 32 x 72, accroupi 54, marche 18, saut ~57)

Les cartes ont été réduites localement (pas de multiplicateur global) pour coller au
personnage. Le test `maps_scale` vérifie que les spawns ne sont pas dans une brique et
que chaque spawn atteint les autres spawns et les sites avec le hull (marge 4 u), et que
Citadelle reste à 7-20 s de trajet depuis le spawn attaquant (mesuré : A 12,9 s, B 14,8 s).

| Dimension | Avant | Après |
|---|---|---|
| Citadelle : taille, case | 4096 x 4096, 128 | 3072 x 3072, 96 |
| Citadelle : couloirs (A court, T vers B) | 256 | 192 |
| Citadelle : couloirs (mid, A long) | 512 / 384 | 384 / 288 |
| Citadelle : hauteur des murs, plafond tunnel | 256, 160 | 192, 144 |
| Citadelle : caisses | 256 x 256 x 64, 128 x 128 | 64 x 64 (48-64 de haut) |
| Citadelle : spawn T vers sites | non mesuré (~20 s) | A 12,9 s, B 14,8 s |
| Duel Lab : taille, spawns | 2048 x 3072, 2600 u | 2048 x 2560, 2200 u |
| Aim Duel : taille, spawns | 1536 x 4096, 3760 u | 1536 x 2688, 2400 u |
| Murs d'enceinte des arènes | 256-384 | 256 |
| Training Lab | inchangé (stand de test, cibles à 10-40 m) | inchangé |

## Format (`MapDef`, RON)

- `brushes` contient trois sortes de briques :
  - `Box { min, max, mat }` ;
  - `Ramp { min, max, high, mat }` ;
  - `Clip { min, max }`, qui bloque le joueur sans arrêter les balles ni se dessiner.
- `spawns`, par équipe ; `dm_spawns`, pour le deathmatch ; `bomb_sites` et `buy_zones`, qui sont des boîtes ;
  `targets`, pour l'entraînement ; `labels`, les noms de zones.
- `materials` vient de `configs/materials.toml` : pénétrabilité, couleur, son.

Le test `shipped_data_and_maps_are_valid` charge toutes les cartes livrées.
`citadel_nav_connects_spawns_to_both_sites` vérifie que les bots peuvent
atteindre les deux sites depuis les deux points d'apparition.

## Habillage (props du catalogue)

`ps-mapgen` lit `catalog/assets.toml`. `Builder::prop(id, pos, yaw_deg)` (yaw multiple de 90,
pivot au centre de la base, façade vers +Z, rotation de Bevy autour de +Y) écrit :
- dans `maps/<carte>.ron`, les boîtes de collision de l'asset (AABB tournées, matériau
  `phys_material`, balles selon `bullets`), vues par le serveur et les bots ;
- dans `maps/dressing/<carte>.ron` (`MapDressing` : éclairage, props, méta), le placement
  visuel, pour le client seulement (manifeste : cible `client`).

`Builder::ambience(son, volume)` ajoute au dressing une boucle d'ambiance (`ambience`, WAV sous le
dossier de contenu), lue par le client sous le volume « jeu » ; le champ est omis quand la carte n'en a pas.
Le client ne dessine pas la brique d'un prop dont le modèle est chargé (même boîte que le catalogue).

`ps-sim` ignore `maps/dressing/`. La miniature `maps/thumbs/<carte>.png` est référencée mais
doit être produite par une vraie capture du jeu.

## Navigation des bots

`maps_nav` (ps-content-check) construit le `NavGraph` de Redline et Foundry : tous les
spawns sont reliés entre eux et aux sites, Foundry est à 10-13 s (attaquants) et 4-6 s
(défenseurs) des sites à 250 u/s, Redline est symétrique, et des bots jouent une partie à
graine fixe sans rester au spawn.

## Modifier une carte

Éditer le code de la carte dans `tools/ps-mapgen`, puis lancer `cargo run -p ps-mapgen`
et `cargo test -p ps-sim`. Ne pas éditer les `.ron` à la main : ils sont
régénérés.
