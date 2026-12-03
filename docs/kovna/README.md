# Kovna (`de_kovna`)

Carte bombe 5v5 originale, développée avec Creative Factory : une aciérie désaffectée d'Europe de l'Est que la nature reprend. Le site A est dehors, dans la cour des silos ; le site B est couvert, dans la halle de coulée avec son four et son deck à 96 u. Le mid se joue autour du crassier, à 48 u.

| Document | Contenu |
|---|---|
| [analyse-layouts.md](analyse-layouts.md) | les trois layouts comparés, le choix de L3, les corrections du blockout et les mesures |
| [playtest.md](playtest.md) | protocole de playtest humain 5v5, à suivre avant toute décision d'équilibrage |
| [evaluation.md](evaluation.md) | évaluation sur 12 critères, avec ce qui reste à faire |
| `layouts/` | scripts mapkit des trois variantes et du blockout retenu |
| `props/` | scripts Blender (cfkit) du kit modulaire |
| `sound/` | synthèse et finalisation de l'ambiance |
| `minimap.py`, `minimap.png` | minimap tactique générée depuis la carte |
| `shots.py`, `captures.jpg` | plan de captures (25 vues, 10 personnages) et planche |

La carte est écrite en Rust dans `tools/ps-mapgen/src/kovna.rs`, sur une grille de 48 u. Les fichiers `maps/de_kovna.ron` (79 briques, 10 spawns) et `maps/dressing/de_kovna.ron` (54 props, éclairage, ambiance) sont générés : ils ne s'éditent jamais à la main.

![Minimap](minimap.png)

## Kit modulaire (12 props)

Chaque prop est un script Blender sous `props/` (`_prelude.py` + le script), exécuté par un travail `model` de Creative Factory. Les GLB sont en unités du jeu, pivot au centre de la base, façade vers +Z. Les textures sont générées par le worker (PBR : couleur de base et normale ; rugosité et métal en constantes).

| Prop | Rôle | Taille (u) | Triangles | Poids | Collision |
|---|---|---|---|---|---|
| `kovna.silo` | silos de la cour A | 96 × 418 × 96 | 826 | 550 Ko | boîte, `metal_thick`, arrête les balles |
| `kovna.crate_low` | caisse basse (couvert sauté) | 64 × 48 × 64 | 168 | 121 Ko | boîte, `crate` |
| `kovna.crate_tall` | caisse haute | 64 × 96 × 64 | 324 | 129 Ko | boîte, `crate` |
| `kovna.drums` | palette de 4 fûts | 64 × 48 × 64 | 748 | 294 Ko | boîte, `metal_thin` |
| `kovna.kiln` | four de coulée (B) | 192 × 112 × 192 | 216 | 583 Ko | boîte, `brick`, praticable |
| `kovna.chimney` | cheminées (repère lointain) | 180 × 1300 × 180 | 468 | 588 Ko | aucune |
| `kovna.sign_a`, `kovna.sign_b` | plaques de site (jaune, bleu) | 96 × 96 × 5,5 | 80 / 464 | 7 / 21 Ko | aucune |
| `kovna.pipe_run` | tuyauterie murale | 384 × 30 × 24 | 316 | 291 Ko | aucune |
| `kovna.truss` | fermes de la halle B | 626 × 48 × 12 | 324 | 294 Ko | aucune |
| `kovna.birch` | bouleaux sur les toits | ~111 × 266 × 80 | 216 | 21 Ko | aucune |
| `kovna.weeds` | touffes d'herbe | ~20 × 27 × 20 | 56 | 9 Ko | aucune |

Le kit pèse 2,9 Mo. Le worker embarque des PNG 512 px même quand le nœud demande du JPEG, et le client ne décode pas le JPEG. `tools/asset-pipeline/shrink_glb.py SOURCE DEST --max 256` réduit donc les textures embarquées à 256 px sans toucher à la géométrie : le kit passe de 11,9 à 2,9 Mo.

Les couverts gardent **exactement** les boîtes de collision du blockout : `Builder::prop` écrit la boîte du catalogue (`size`) à la place de la brique, aux mêmes coordonnées. Les mesures de `analyse-layouts.md` restent donc valables. Deux écarts :

- les fûts ont la physique `metal_thin` (pénétration différente du bois des caisses) ;
- le silo monte à 418 u au lieu de 192. Le haut n'est pas atteignable.

Le client ne dessine plus la brique d'un prop dont le modèle est chargé : la boîte de collision identique, calculée depuis le catalogue, est masquée. Sinon les caisses, le silo et le four apparaissaient en boîtes pleines sous leur modèle. Cette modification est dans `Project-s` (`dressing.rs`, `world.rs`).

## Lumière

Fin de printemps, milieu d'après-midi : soleil `(0.5, -0.62, -0.6)`, 8500 lux, couleur `(1.0, 0.94, 0.84)`, ambiance bleutée `(0.66, 0.72, 0.80)` à 420. Le soleil vient du sud-ouest, ce qui met les ombres des murs dans les couloirs et laisse la cour A éclairée.

## Ambiance sonore

`assets/audio/kovna_ambience.wav` : boucle mono de 32 s à 22,05 kHz (1,4 Mo). Elle est déclarée dans le dressing (`ambience: (sound, volume: 0.5)`) et lue en boucle par le client sous le volume « jeu » du joueur, coupure comprise.

Tout est synthétisé, sans aucun échantillon externe :

1. `python sound/stems.py DOSSIER` écrit quatre pistes bouclables (graine fixe 2026) :
   - vent : bruit rose, Butterworth d'ordre 3 par FFT, rafales lentes ;
   - oiseaux : gazouillis FM lointains ;
   - tôle : grincements inharmoniques et claquements ;
   - gouttes : dans la halle.
2. Mixage dans SoundCraft (session `kovna-ambience/kovna_ambience_v2.scraft` du workspace Creative Factory) :

   | Piste | Volume | Traitement |
   |---|---|---|
   | vent | −6 dB | passe-haut 60 Hz, compresseur 2:1 |
   | oiseaux | −16 dB | plate reverb 35 % |
   | tôle | −11 dB | room reverb 45 %, 3,5 s |
   | gouttes | −20 dB | room reverb 50 % |

   Le rendu fait 34 s, à −28,9 LUFS.
3. `python sound/finalize.py MIX.wav SORTIE.wav [SPECTRO.png]` replie la queue de réverbération sur le début, passe en mono à 22,05 kHz et règle la crête à −3 dBFS.

La boucle n'a été contrôlée qu'au spectrogramme et par mesure : continuité de la boucle, centroïde du vent à 866 Hz. Elle **n'a pas été écoutée** : à valider à l'oreille.

## Captures et performances

`python shots.py EXE CONTENU SORTIE` lance une seule capture du jeu : 25 vues, 10 personnages posés (pose de la bombe sur A, défense du deck, course sur Long, grenade à Canal…). Les PNG (1920 × 1080) restent hors du dépôt ; la planche est `captures.jpg`. La miniature `maps/thumbs/de_kovna.png` est une vraie capture du jeu.

![Captures](captures.jpg)

Benchmark mesuré le 2026-12-03 : client release, RTX 4060 Ti, Windows 11, fenêtre 1600 × 900, `--autotest --mode competitive --bots 9 --seconds 60`, soit 10 joueurs et un serveur embarqué à 128 Hz.

| Carte | FPS moyen | Frame p50 | p95 | p99 (≈ 1 % low) | Max | Joueurs visibles max |
|---|---|---|---|---|---|---|
| `de_kovna` | 281 | 3,51 ms | 4,02 ms | 4,51 ms (≈ 222 FPS) | 96,5 ms | 7 |
| `de_foundry` (référence) | 287 | 3,45 ms | 3,93 ms | 4,35 ms (≈ 230 FPS) | 88,0 ms | 7 |

Le « 1 % low » est estimé par 1000 / p99, car l'autotest ne relève pas le 1 % low exact. Le maximum est le pic du chargement. Il s'agit d'une seule mesure sur une seule machine, sans statistique de variance.

## Licences et provenance

Tous les assets de Kovna sont originaux, produits par scripts dans ce dépôt, sans texture ni modèle extrait d'un autre jeu :

- props : pack `kovna` du catalogue (`licenses/ASSET_SOURCES.toml`, `licenses/kovna.txt`) ;
- son : scripts `sound/` ;
- licence : `LicenseRef-Projet-S`, soit la licence du dépôt (`LICENSE`, tous droits réservés).

Les poids de modèles IA, caches et fichiers temporaires restent dans le workspace Creative Factory, hors Git. La référence d'ambiance était « Cache (2019) » : ni son layout ni ses assets n'ont été repris. Elle n'a pas non plus été étudiée en image.

## Régénérer

```
cargo run -p ps-mapgen --release        # maps/*.ron et maps/dressing/*.ron
python docs/kovna/minimap.py maps/de_kovna.ron docs/kovna/minimap.png
cargo run -p ps-content-check -- manifest
cargo test --workspace --release
```
