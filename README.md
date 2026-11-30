# Project-s-content

Contenu versionné de [Project S](https://github.com/SforSkill/Project-s-docs) : valeurs de gameplay (`configs/`), cartes (`maps/`, générées) et manifeste d'intégrité (`manifests/content.toml`).

```sh
cargo run -p ps-mapgen                       # régénère maps/
cargo run -p ps-content-check -- manifest    # met à jour le manifeste
cargo run -p ps-content-check -- check .     # valide
```

Assets d'environnement CC0 : `assets/`, `catalog/assets.toml`, `licenses/` (ajout : [`tools/asset-pipeline/README.md`](tools/asset-pipeline/README.md)).

Le client et le serveur trouvent ce dossier via `--data`, `PS_CONTENT_DIR` ou un dépôt voisin `Project-s-content/`. Docs : [`docs/configuration.md`](docs/configuration.md), [`docs/maps.md`](docs/maps.md). Périmètre : [`SCOPE.md`](SCOPE.md). Licence : propriétaire ([`LICENSE`](LICENSE)).
