//! The website publishes every weapon and map without review: their texts ship with them.

use ps_weapons::{Catalog, WeaponKind};
use std::path::{Path, PathBuf};
use toml::Table;

fn root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("../..")
}

fn table(rel: &str) -> Table {
    let src = std::fs::read_to_string(root().join(rel)).unwrap_or_else(|e| panic!("{rel}: {e}"));
    src.parse().unwrap_or_else(|e| panic!("{rel}: {e}"))
}

fn text<'a>(t: &'a Table, path: &[&str]) -> Option<&'a str> {
    let (last, parents) = path.split_last()?;
    let mut current = t;
    for key in parents {
        current = current.get(*key)?.as_table()?;
    }
    current
        .get(*last)?
        .as_str()
        .filter(|s| !s.trim().is_empty())
}

fn map_ids() -> Vec<String> {
    let mut ids: Vec<String> = std::fs::read_dir(root().join("maps"))
        .unwrap()
        .map(|e| e.unwrap().path())
        .filter(|p| p.extension().is_some_and(|x| x == "ron"))
        .map(|p| p.file_stem().unwrap().to_string_lossy().into_owned())
        .collect();
    ids.sort();
    ids
}

#[test]
fn every_weapon_and_map_has_its_site_texts() {
    let weapons = std::fs::read_to_string(root().join("configs/weapons.toml")).unwrap();
    let catalog = Catalog::from_toml(&weapons).unwrap();
    let media = table("site/media.toml");
    let mut missing = Vec::new();

    for locale in ["en", "fr"] {
        let texts = table(&format!("site/{locale}.toml"));
        let mut need = |path: &[&str]| {
            if text(&texts, path).is_none() {
                missing.push(format!("site/{locale}.toml: {}", path.join(".")));
            }
        };
        for w in &catalog.weapons {
            if w.kind == WeaponKind::Bomb {
                continue;
            }
            need(&["weapons", &w.id, "role"]);
            if !w.name.contains('«') {
                need(&["weapons", &w.id, "name"]);
            }
            if media["weapons"].get(w.id.as_str()).is_some() {
                need(&["weapons", &w.id, "capture"]);
            }
        }
        for id in map_ids() {
            need(&["maps", &id, "summary"]);
            need(&["maps", &id, "description"]);
            for shot in media["maps"][id.as_str()]["gallery"].as_array().unwrap() {
                need(&["gallery", shot.as_str().unwrap()]);
            }
        }
    }
    assert!(missing.is_empty(), "missing texts:\n{}", missing.join("\n"));
}

#[test]
fn every_map_has_a_known_status() {
    let media = table("site/media.toml");
    for id in map_ids() {
        let status = text(&media, &["maps", &id, "status"]);
        assert!(
            matches!(status, Some("available" | "in_development")),
            "{id}: {status:?}"
        );
    }
}

#[test]
fn every_site_capture_is_a_scene_of_a_known_map() {
    let media = table("site/media.toml");
    let scenes = table("site/captures.toml");
    let maps = map_ids();
    for (name, scene) in &scenes {
        let map = scene["map"].as_str().unwrap();
        assert!(maps.iter().any(|m| m == map), "{name}: unknown map {map}");
        assert!(
            scene.get("play").is_some() != scene.get("cam").is_some(),
            "{name}: exactly one of cam or play"
        );
    }
    let weapons = media["weapons"].as_table().unwrap().values();
    let galleries = media["maps"].as_table().unwrap().values();
    let used = weapons.chain(galleries.flat_map(|m| m["gallery"].as_array().unwrap()));
    for shot in used {
        let shot = shot.as_str().unwrap();
        assert!(
            scenes.contains_key(shot),
            "{shot}: no scene in site/captures.toml"
        );
    }
}
