# Project-s-content (contexte agents)

Contenu de Project S. Lire [`SCOPE.md`](SCOPE.md).

- Cartes : modifier `tools/ps-mapgen`, puis `cargo run -p ps-mapgen`. Jamais les `.ron` à la main.
- Après tout changement de `configs/` ou `maps/` : `cargo run -p ps-content-check -- manifest`, puis `cargo test --workspace --release`.
- Valeur de gameplay modifiée : décision de gameplay explicite, version mineure, valeur avant/après dans `CHANGELOG.md`.
- Nouvelle arme ou carte : ajouter ses textes dans `site/en.toml`, `site/fr.toml` et `site/media.toml`, et la scène de chaque capture dans `site/captures.toml` (photographiée par le site à chaque release) (publiés sans relecture par le site, vérifiés par `site_texts.rs`).
- `maps/*.ron` est volumineux : ne pas le lire en entier.
- Aucun asset sans licence compatible.
