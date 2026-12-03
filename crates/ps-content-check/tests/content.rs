//! Tests against the shipped `configs/rules.toml`, the whole data set and the manifest.

use ps_rules::RulesFile;
use std::path::Path;

fn root() -> &'static Path {
    Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/../.."))
}

#[test]
fn shipped_rules_file_is_valid() {
    let path = concat!(env!("CARGO_MANIFEST_DIR"), "/../../configs/rules.toml");
    let f = RulesFile::from_toml(&std::fs::read_to_string(path).unwrap()).unwrap();
    for p in [
        "competitive",
        "competitive_mr12",
        "competitive_mr16",
        "duel",
        "deathmatch",
        "training",
    ] {
        assert!(f.profiles.contains_key(p), "{p}");
    }
    assert_eq!(f.profiles["competitive"].max_rounds, 30);
}

#[test]
fn whole_content_loads() {
    let data = ps_sim::GameData::load(root()).expect("content loads with the pinned simulation");
    // aim_redline_ps, de_foundry, de_kovna, ps_aim_duel, ps_citadel, ps_duel_lab, ps_training_lab
    assert_eq!(data.maps.len(), 7);
}

#[test]
fn manifest_is_up_to_date() {
    let version = std::fs::read_to_string(root().join("version.txt")).unwrap();
    let actual = ps_content_check::build(root(), version.trim()).unwrap();
    let expected = ps_content_check::read(root()).unwrap();
    let diff = ps_content_check::diff(&expected, &actual);
    assert!(
        diff.is_empty(),
        "run `cargo run -p ps-content-check -- manifest`: {diff:?}"
    );
}
