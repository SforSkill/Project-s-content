# Project-s-content (contexte agents)

Contenu de Project S. Lire [`SCOPE.md`](SCOPE.md).

- Cartes : modifier `tools/ps-mapgen`, puis `cargo run -p ps-mapgen`. Jamais les `.ron` à la main.
- Après tout changement de `configs/` ou `maps/` : `cargo run -p ps-content-check -- manifest`, puis `cargo test --workspace --release`.
- Valeur de gameplay modifiée : décision de gameplay explicite, version mineure, valeur avant/après dans `CHANGELOG.md`.
- `maps/*.ron` est volumineux : ne pas le lire en entier.
- Aucun asset sans licence compatible.
