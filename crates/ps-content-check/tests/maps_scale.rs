//! Scale checks on the shipped maps: spawns are not inside a brush and every spawn
//! reaches every other spawn and bomb site with the standing hull (32 x 32 x 72,
//! step 18). Ramps are ignored, which is conservative: it can only hide routes.

use ps_physics::{BrushDef, MapDef};
use std::collections::VecDeque;
use std::path::Path;

const HALF: f32 = 16.0;
const MARGIN: f32 = 4.0;
const HEIGHT: f32 = 72.0;
const STEP: f32 = 18.0;
const GRID: f32 = 16.0;

type Bx = ([f32; 3], [f32; 3]);

fn maps() -> Vec<MapDef> {
    let root = Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/../.."));
    let data = ps_sim::GameData::load(root).expect("content loads");
    data.maps.into_values().collect()
}

/// Boxes that block the player hull.
fn blockers(m: &MapDef) -> Vec<Bx> {
    m.brushes
        .iter()
        .filter_map(|b| match b {
            BrushDef::Box {
                min,
                max,
                players: true,
                ..
            }
            | BrushDef::Clip { min, max } => Some((min.to_array(), max.to_array())),
            _ => None,
        })
        .collect()
}

/// Floor height under a hull centred on (x, z) standing at `h`, or `None` if blocked.
fn floor_at(bx: &[Bx], x: f32, z: f32, h: f32, half: f32) -> Option<f32> {
    let mut floor = f32::MIN;
    for (lo, hi) in bx {
        if x + half <= lo[0] || x - half >= hi[0] || z + half <= lo[2] || z - half >= hi[2] {
            continue;
        }
        if lo[1] >= h + HEIGHT {
            continue;
        }
        if hi[1] > h + STEP {
            return None;
        }
        floor = floor.max(hi[1]);
    }
    if floor == f32::MIN {
        return None;
    }
    // A ceiling lower than the hull above the new floor blocks the passage.
    let blocked = bx.iter().any(|(lo, hi)| {
        !(x + half <= lo[0] || x - half >= hi[0] || z + half <= lo[2] || z - half >= hi[2])
            && lo[1] >= h + HEIGHT - 0.01
            && lo[1] < floor + HEIGHT
    });
    (!blocked).then_some(floor)
}

/// Shortest walking distance (units) from `from` to every grid cell reachable.
fn distances(
    bx: &[Bx],
    from: [f32; 3],
    bounds: ([f32; 3], [f32; 3]),
) -> impl Fn(f32, f32) -> Option<f32> {
    let (lo, hi) = bounds;
    let nx = ((hi[0] - lo[0]) / GRID) as usize + 1;
    let nz = ((hi[2] - lo[2]) / GRID) as usize + 1;
    let idx = move |x: f32, z: f32| {
        let (i, j) = (((x - lo[0]) / GRID).round(), ((z - lo[2]) / GRID).round());
        (i >= 0.0 && j >= 0.0 && (i as usize) < nx && (j as usize) < nz)
            .then_some((i as usize, j as usize))
    };
    let mut dist = vec![f32::MAX; nx * nz];
    let mut height = vec![0.0f32; nx * nz];
    let mut q = VecDeque::new();
    let start = idx(from[0], from[2]).expect("spawn in bounds");
    dist[start.1 * nx + start.0] = 0.0;
    height[start.1 * nx + start.0] = from[1];
    q.push_back(start);
    while let Some((i, j)) = q.pop_front() {
        let k = j * nx + i;
        let (x, z) = (lo[0] + i as f32 * GRID, lo[2] + j as f32 * GRID);
        for (di, dj) in [(1i32, 0i32), (-1, 0), (0, 1), (0, -1)] {
            let (ni, nj) = (i as i32 + di, j as i32 + dj);
            if ni < 0 || nj < 0 || ni as usize >= nx || nj as usize >= nz {
                continue;
            }
            let (ni, nj) = (ni as usize, nj as usize);
            let nk = nj * nx + ni;
            if dist[nk] != f32::MAX {
                continue;
            }
            let (px, pz) = (x + di as f32 * GRID, z + dj as f32 * GRID);
            if let Some(f) = floor_at(bx, px, pz, height[k], HALF + MARGIN) {
                dist[nk] = dist[k] + GRID;
                height[nk] = f;
                q.push_back((ni, nj));
            }
        }
    }
    move |x, z| {
        let (i, j) = idx(x, z)?;
        let d = dist[j * nx + i];
        (d != f32::MAX).then_some(d)
    }
}

#[test]
fn spawns_are_not_inside_a_brush() {
    for m in maps() {
        let bx = blockers(&m);
        for s in m.spawns.iter().chain(&m.dm_spawns) {
            let p = s.pos;
            let inside = bx.iter().any(|(lo, hi)| {
                p.x + HALF > lo[0]
                    && p.x - HALF < hi[0]
                    && p.z + HALF > lo[2]
                    && p.z - HALF < hi[2]
                    && p.y + HEIGHT > lo[1] + 0.01
                    && p.y < hi[1] - 0.01
            });
            assert!(!inside, "{}: spawn {:?} overlaps a brush", m.name, p);
        }
    }
}

#[test]
fn every_passage_is_walkable_by_the_hull() {
    for m in maps() {
        let bx = blockers(&m);
        let bounds = (m.bounds_min.to_array(), m.bounds_max.to_array());
        let all: Vec<_> = m.spawns.iter().chain(&m.dm_spawns).collect();
        for a in &all {
            let reach = distances(&bx, a.pos.to_array(), bounds);
            for b in &all {
                assert!(
                    reach(b.pos.x, b.pos.z).is_some(),
                    "{}: {:?} cannot reach {:?}",
                    m.name,
                    a.pos,
                    b.pos
                );
            }
            for site in &m.bomb_sites {
                let c = (site.min + site.max) * 0.5;
                // Any point of the site is enough (crates may cover the centre).
                let mut ok = false;
                let mut x = site.min.x + GRID;
                while x < site.max.x && !ok {
                    let mut z = site.min.z + GRID;
                    while z < site.max.z && !ok {
                        ok = reach(x, z).is_some();
                        z += GRID;
                    }
                    x += GRID;
                }
                assert!(
                    ok,
                    "{}: {:?} cannot reach site {} ({:?})",
                    m.name, a.pos, site.name, c
                );
            }
        }
    }
}

#[test]
fn citadel_travel_times_are_competitive() {
    let m = maps().into_iter().find(|m| m.name == "ps_citadel").unwrap();
    let bx = blockers(&m);
    let bounds = (m.bounds_min.to_array(), m.bounds_max.to_array());
    let t = m
        .spawns
        .iter()
        .find(|s| s.team == ps_sim_core::Team::Attack)
        .unwrap();
    let reach = distances(&bx, t.pos.to_array(), bounds);
    for site in &m.bomb_sites {
        let c = (site.min + site.max) * 0.5;
        let d = reach(c.x, c.z).or_else(|| reach(site.min.x + 48.0, site.min.z + 48.0));
        let secs = d.expect("site reachable") / 250.0;
        println!("{} : {:.1} s", site.name, secs);
        assert!((7.0..=20.0).contains(&secs), "{}: {secs} s", site.name);
    }
}
