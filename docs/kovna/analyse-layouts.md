# Kovna : choix du layout

Kovna (`de_kovna`) est une carte bombe 5v5 originale. Le décor est une aciérie désaffectée d'Europe de l'Est que la végétation reprend. Ce document compare les trois layouts étudiés, motive le choix et sépare ce qui est **mesuré** de ce qui reste une **hypothèse** à confirmer en **playtest humain**.

Références d'ambiance : des cours industrielles ouvertes, du béton clair et de la brique, avec des repères de couleur, dans l'esprit de Cache (CS:GO, 2019). Aucun layout, asset ni texture d'un autre jeu n'est repris. La référence n'a pas été étudiée en image pendant la conception : seules des descriptions textuelles ont servi.

## Méthode

- Échelle du moteur :
  - 1 u = 2,54 cm ;
  - hull 32 × 32 × 72 (54 accroupi) ;
  - marche 18 u, saut ≈ 57 u, yeux à 64 u ;
  - course 250 u/s ;
  - passage minimal 56 × 96.
- Cibles de conception :
  - attaque → site : 7 à 20 s ;
  - défense → site : 3 à 12 s ;
  - ligne de vue : 2000 u au plus.
- Outil : `mapkit analyze` (Project-s-studio), qui reprend la collision et le graphe de navigation (`NavGraph`) de la simulation. Il mesure :
  - les chemins A* ;
  - le premier contact ;
  - la visibilité moyenne ;
  - les lignes de vue des nœuds à hauteur des yeux ;
  - les passages étroits.

  Les rotations entre sites et les temps d'accès aux zones nommées (labels) ont été ajoutés à mapkit pendant ce travail.
- Sources : les scripts des layouts sont dans `layouts/` (Creative Factory, travail `map`). `_prelude.py` contient la grille commune : 64 × 64 cases de 48 u, murs de 224 u. Chaque layout a sa version dans la Factory, avec planche, minimap et `analysis.json` :
  - `kovna-layout-1-trois-halles` ;
  - `kovna-layout-2-laminoir` ;
  - `kovna-layout-3-diagonale` ;
  - `kovna-blockout`.

## Les trois variantes (mesuré)

| | L1 Trois halles | L2 Laminoir | L3 Diagonale |
|---|---|---|---|
| Principe | trois halles parallèles, mid couvert | long hall central (laminoir), sites aux extrémités | spawns décalés NE/SO, A extérieur, B couvert, butte au mid |
| Premier contact | 5,3 s | 5,2 s | 7,8 s |
| Visibilité moyenne | 0,16 | 0,13 | 0,18 |
| Ligne de vue max | 2421 u | 2700 u | 2589 u |
| Lignes > 2000 u | 165 | 345 | 114 |
| Rotation A ↔ B | 8,3 s | 9,4 s | 7,9 s |
| Attaque → sites | A 10,6-11,0 s ; B 10,8-11,0 s | B 11,1-11,6 s ; A 12,5-12,9 s | dans la fenêtre |
| Défense → sites | A 4,1-5,2 s ; B 3,6-4,75 s | ≈ 4,1-5,7 s | B 6,9-8,0 s |

Les chiffres des trois variantes sont ceux de leur première version, avant correction.

### Pourquoi L3

- **Asymétrie lisible**. Les deux spawns sont aux coins opposés de la diagonale. A se joue dehors, B dans une halle couverte : deux sites de nature différente, donc deux manières de les prendre et de les retaker. L1 et L2 font des sites jumeaux.
- **Mid à relief**. Le crassier de 48 u donne une position haute à conquérir, sans en faire une ligne de vue sur toute la carte. L1 avait un mid couvert et plat. Le mid de L2 était un couloir de 2700 u qu'on ne pouvait pas casser sans dénaturer le concept.
- **Premier contact plus tardif** (7,8 s contre 5,2-5,3 s), ce qui laisse le temps des utilitaires d'ouverture.
- **Moins de lignes trop longues** au départ (114 contre 165 et 345). C'est la variante la plus facile à corriger.

Défauts de L3 à corriger, relevés à la mesure :

- la défense atteignait le crassier en 6,7 s contre 12,5 s pour l'attaque ;
- des lignes de vue dépassaient 2000 u ;
- la mezzanine de B bloquait l'entrée nord.

## Corrections du blockout retenu (mesuré)

Cinq passes de mapkit sur `layouts/kovna_blockout.py` :

1. Mezzanine de B (le Deck) déplacée contre le mur est.
2. Entrées de B décalées. Hatch décalée par rapport au Depot.
3. Couloir de l'attaque coudé (Loop) et couloir défense → A coudé (Office).
4. Couloir défense → B (Stack) élargi en c57-60. Il rejoignait le spawn en diagonale, et la défense mettait 8-9 s pour atteindre B.
5. Accès au crassier par un escalier ouest, côté attaque. Ses faces nord et est sont des murs : la défense venant de Pipe doit en faire le tour. Une caisse a été ajoutée à l'entrée de la halle (Canal).

Résultat (`kovna-blockout` v001, refait par les tests du dépôt) :

| Mesure | Valeur | Cible |
|---|---|---|
| Premier contact | 7,2 s | — |
| Visibilité moyenne | 0,16 | — |
| Ligne de vue max | 1971 u (0 au-delà de 2000) | ≤ 2000 u |
| Attaque → A | 11,3-11,8 s | 7-20 s |
| Attaque → B | 11,4-12,6 s | 7-20 s |
| Défense → A | 4,6-5,7 s | 3-12 s |
| Défense → B | 6,5-7,7 s | 3-12 s |
| Rotation A → B | 7,5 s | test : 5-12 s |
| Couverts | 29 | — |

Accès aux zones nommées, en secondes depuis le spawn le plus proche :

| Zone | Attaque | Défense | Lecture (hypothèse) |
|---|---|---|---|
| Crassier (Heap) | 9,1 | 7,6 | la défense arrive en premier, sans pouvoir monter directement |
| Gate | 7,8 | 7,9 | disputée : la défense peut y monter en push par A, risque de rush défensif à surveiller |
| Depot | 6,7 | 8,1 | à l'attaque, porte vers A par le mid |
| Hatch | 11,0 | 6,4 | à la défense, l'attaque doit la conquérir |
| Pipe | 11,3 | 3,5 | zone de la défense |
| Long | 2,6 | 12,4 | zone de l'attaque |
| Canal (B main) | 7,0 | 10,3 | zone de l'attaque |

Dans le moteur, les tests `kovna_*` de `crates/ps-content-check/tests/maps_nav.rs` vérifient ce qui suit :

- tous les spawns sont reliés entre eux et aux deux sites ;
- les temps de trajet restent dans les fenêtres ;
- la rotation A → B est comprise entre 5 et 12 s ;
- sur 60 s de match de bots (graine fixe), chaque attaquant s'éloigne d'au moins 300 u de son spawn et au moins un kill a lieu.

Ce dernier test a relevé 6 kills et 1 pose de bombe. `maps_scale.rs` vérifie aussi que le hull passe partout et qu'aucun spawn n'est dans une brique.

## Ce que ces mesures ne prouvent pas

- **L'équilibre n'est pas validé.** Les temps de trajet, la visibilité et les matchs de bots décrivent la géométrie. Ils ne disent rien des taux de victoire par site, de la valeur des utilitaires, des angles que tiendront de vrais joueurs ni du plaisir de jeu. Aucune statistique d'équilibrage n'a été produite.
- **La lecture des zones est une hypothèse.** « Hatch appartient à la défense », par exemple, se déduit des temps d'accès et doit être vérifié en playtest.
- **Les passages étroits signalés (31 nœuds à 45 u) sont des coins concaves.** mapkit mesure la largeur en diagonale (2 × 16√2). Ce ne sont pas des passages réels : le test du hull de `maps_scale.rs` passe.
- **Les lignes de vue sont mesurées entre nœuds de navigation à hauteur des yeux.** Les positions surélevées (deck, crassier, caisses), les sauts et les boosts peuvent en ouvrir d'autres : à vérifier en jeu.

## Prochaines étapes

1. Playtests humains 5v5 ([playtest.md](playtest.md)) : taux de victoire par site, temps de pose et de retake, positions réellement tenues.
2. Ajustements à envisager selon les playtests, seulement à partir de données :
   - largeur de Hatch ;
   - hauteur du crassier ;
   - nombre de couverts sur A.
