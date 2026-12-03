//! Asset catalogue (`catalog/assets.toml`) and map dressing (`maps/dressing/<map>.ron`).
//!
//! `Builder::prop(id, pos, yaw_deg)` does two things from one call: the collision boxes
//! of the catalogue entry go into the map brushes (server and bots), the visual placement
//! goes into the dressing file (client only). `MapDressing` is duplicated on the client
//! side: keep the field names in sync with `~/projet-s/CONTRACT.md`.

use glam::Vec3;
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::path::Path;

/// One `[[asset]]` entry (only the fields the generator needs).
#[derive(Debug, Clone, Deserialize)]
pub struct Asset {
    pub id: String,
    pub size: [f32; 3],
    pub collision: String,
    #[serde(default)]
    pub boxes: Vec<[f32; 6]>,
    #[serde(default = "default_material")]
    pub phys_material: String,
    #[serde(default = "yes")]
    pub bullets: bool,
}

fn default_material() -> String {
    "concrete".into()
}

fn yes() -> bool {
    true
}

#[derive(Deserialize)]
struct CatalogFile {
    asset: Vec<Asset>,
}

#[derive(Debug, Default)]
pub struct Catalog {
    assets: HashMap<String, Asset>,
}

impl Catalog {
    pub fn load(path: &Path) -> Catalog {
        let text = std::fs::read_to_string(path)
            .unwrap_or_else(|e| panic!("catalogue {}: {e}", path.display()));
        let file: CatalogFile = toml::from_str(&text).expect("catalogue parse");
        Catalog {
            assets: file.asset.into_iter().map(|a| (a.id.clone(), a)).collect(),
        }
    }

    pub fn get(&self, id: &str) -> &Asset {
        self.assets
            .get(id)
            .unwrap_or_else(|| panic!("asset inconnu dans le catalogue : {id}"))
    }
}

impl Asset {
    /// Collision boxes in the local frame (pivot: centre of the base, facade towards +Z).
    pub fn local_boxes(&self) -> Vec<[f32; 6]> {
        match self.collision.as_str() {
            "none" => Vec::new(),
            "box" => {
                let [sx, sy, sz] = self.size;
                vec![[-sx / 2.0, 0.0, -sz / 2.0, sx / 2.0, sy, sz / 2.0]]
            }
            "boxes" => self.boxes.clone(),
            other => panic!("{} : collision inconnue {other}", self.id),
        }
    }
}

/// Rotates a local box by `yaw` degrees around +Y (Bevy `Quat::from_rotation_y`:
/// x' = x cos + z sin, z' = -x sin + z cos) and translates it to `pos`.
/// `yaw` must be a multiple of 90 degrees so the result stays an AABB.
pub fn place_box(b: [f32; 6], pos: Vec3, yaw: f32) -> (Vec3, Vec3) {
    let quarter = (yaw / 90.0).round();
    assert!(
        (yaw - quarter * 90.0).abs() < 1e-3,
        "yaw {yaw} n'est pas un multiple de 90"
    );
    let k = (quarter as i32).rem_euclid(4);
    let rot = |x: f32, z: f32| match k {
        0 => (x, z),
        1 => (z, -x),
        2 => (-x, -z),
        _ => (-z, x),
    };
    let (ax, az) = rot(b[0], b[2]);
    let (bx, bz) = rot(b[3], b[5]);
    (
        Vec3::new(ax.min(bx) + pos.x, b[1] + pos.y, az.min(bz) + pos.z),
        Vec3::new(ax.max(bx) + pos.x, b[4] + pos.y, az.max(bz) + pos.z),
    )
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Lighting {
    pub sun_dir: Vec3,
    pub sun_color: (f32, f32, f32),
    pub sun_lux: f32,
    pub ambient: (f32, f32, f32),
    pub ambient_brightness: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct PropPlacement {
    pub asset: String,
    pub pos: Vec3,
    pub yaw: f32,
    pub scale: f32,
    pub tint: Option<(f32, f32, f32)>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MapMeta {
    pub description: String,
    pub players: String,
    pub bots: bool,
    pub thumbnail: String,
}

/// Looping ambient sound of the map (client only): a WAV under the content folder.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Ambience {
    /// Path relative to the content folder, e.g. `assets/audio/kovna_ambience.wav`.
    pub sound: String,
    /// Linear gain before the player's ambience volume, 0..1.
    pub volume: f32,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct MapDressing {
    pub map: String,
    pub version: u32,
    pub lighting: Lighting,
    pub props: Vec<PropPlacement>,
    pub meta: MapMeta,
    /// Absent from the file when the map has none (older clients ignore it).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ambience: Option<Ambience>,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn rotation_is_a_quarter_turn_about_y() {
        let b = [-10.0, 0.0, -30.0, 10.0, 5.0, 30.0];
        let at = |yaw| place_box(b, Vec3::new(100.0, 2.0, 200.0), yaw);
        assert_eq!(
            at(0.0),
            (Vec3::new(90.0, 2.0, 170.0), Vec3::new(110.0, 7.0, 230.0))
        );
        assert_eq!(
            at(90.0),
            (Vec3::new(70.0, 2.0, 190.0), Vec3::new(130.0, 7.0, 210.0))
        );
        assert_eq!(at(180.0), at(0.0));
        assert_eq!(at(-90.0), at(270.0));
        // Stairs: the high end (local -z) points to -x at yaw 90.
        let step = [-36.0, 0.0, -36.0, 36.0, 72.0, -18.0];
        let (lo, _) = place_box(step, Vec3::ZERO, 90.0);
        assert_eq!(lo.x, -36.0);
    }
}
