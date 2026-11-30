# Pipeline d'assets

Sources CC0 (ou CC-BY) uniquement ; cache hors dépôt dans `~/assets-cache/<pack>/` (archive + `x/` extrait).
Tout est piloté par `selection.json` (packs, assets, échelles, propriétés tactiques). Depuis la racine du dépôt :

```
B=~/tools/blender-4.2.3-linux-x64/blender
python3 tools/asset-pipeline/make_jobs.py . tools/asset-pipeline/selection.json /tmp/jobs_env.json
$B -b --python tools/asset-pipeline/import_normalize.py -- /tmp/jobs_env.json      # décors -> assets/environment/**.glb (+ .json temporaire)
$B -b --python tools/asset-pipeline/import_character.py -- /tmp/jobs_char.json    # personnages + animations (voir docs/animations.md)
python3 tools/asset-pipeline/build_catalog.py . tools/asset-pipeline/selection.json
cargo run -p ps-content-check -- manifest && cargo test --workspace --release
```

- `import_normalize.py` : échelle vers unités de jeu (1 m = 39.37 u ; les packs Kenney ont une échelle propre, d'où un
  `scale` par asset : prototype-kit 72-120, conteneurs 292, modular 200), yaw (escaliers : 90 pour monter vers -Z), Y-up,
  pivot centre-bas, nettoyage (doublons), fusion des matériaux, textures <= 1024, export GLB, AABB + triangles dans `<dst>.json`.
- `build_catalog.py` : `catalog/assets.toml`, `catalog/characters.toml`, `licenses/ASSET_SOURCES.toml`, `licenses/<pack>.txt`
  (SHA-256 des GLB et des archives). Collisions : `box` (AABB), `boxes` (L, escaliers en marches <= 18 u, ouvertures de
  portes/passages via `boxes_k`), `none` explicite pour le décor fin. Les `.json` temporaires sont supprimés.
- Contraintes de jeu respectées par la sélection : crans <= 18 u, ouvertures >= 56 x 96 u, couvertures 45 u ou >= 96 u.
- Ids : `kenney.<pkg>.<nom>` (décor), `quaternius.<pack>.<nom>` (personnages/animations).
