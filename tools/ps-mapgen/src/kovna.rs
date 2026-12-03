//! `de_kovna` ("Kovna"): original 5v5 bomb map (MR15 profile `competitive`).
//!
//! A disused Eastern European steelworks, 3072 x 3072 units on a 48 u grid (columns c west -> east,
//! rows r north -> south). Defenders spawn in the north-east, attackers in the south-west: the
//! asymmetry is intended (design notes and measurements: `docs/kovna/`).
//!
//! - **A** (north, outdoor): the silo yard, two silo bases, a 32 u loading dock;
//!   attackers come through **Long** then **Gate**, or from the heap through **Depot**/mid.
//! - **Mid**: the slag **Heap**, a 48 u mound climbed by a ramp (south, attacker side) and stairs
//!   (west); its north and east faces are walls, so defenders coming from **Pipe** must go round.
//! - **B** (east, covered): the casting hall, a central kiln and a 96 u **Deck** on the east wall;
//!   attackers come through **Canal**, or from mid through **Hatch** (low ceiling).
//!
//! The layout was chosen among three studied variants and corrected with `mapkit` (sight lines
//! at most 2000 u, spawn-to-site timings, rotations); the Creative Factory script that mirrors this
//! file is `docs/kovna/layouts/kovna_blockout.py`.
//!
//! Dressing: the `kovna.*` catalogue kit (`docs/kovna/props`, Creative Factory). Every prop that
//! blocks (silos, kiln, crates, drums) keeps the exact box of the blockout brick it replaces, so
//! the measurements of `docs/kovna/analyse-layouts.md` still hold; decoration has no collision.

use super::*;

const C: f32 = 48.0;
const N: usize = 64;
const X0: f32 = -1536.0;
const Z0: f32 = -1536.0;
/// Wall height: above a standing jump (57 u + 72 u hull), below the shell clip.
const H: f32 = 224.0;

fn x(c: f32) -> f32 {
    X0 + c * C
}

fn z(r: f32) -> f32 {
    Z0 + r * C
}

/// Wall material by area: brick in the south and west (old works), concrete in the centre,
/// plaster around the casting hall.
fn wall_mat(c: f32, r: f32) -> &'static str {
    if r > 40.0 || c < 20.0 {
        "brick"
    } else if c < 45.0 {
        "concrete"
    } else {
        "plaster"
    }
}

/// Cell rectangle (inclusive) as a box from `y0` to `y1`.
fn cells(c0: usize, r0: usize, c1: usize, r1: usize, y0: f32, y1: f32) -> (Vec3, Vec3) {
    (
        Vec3::new(x(c0 as f32), y0, z(r0 as f32)),
        Vec3::new(x((c1 + 1) as f32), y1, z((r1 + 1) as f32)),
    )
}

/// Solid stairs rising towards `high`, steps of at most 16 u (step limit 18 u).
fn stairs(b: &mut Builder, lo: Vec3, hi: Vec3, high: RampDir, mat: &str) {
    let n = ((hi.y - lo.y) / 16.0).round().max(1.0) as usize;
    let along_x = matches!(high, RampDir::PosX | RampDir::NegX);
    let (a0, a1) = if along_x { (lo.x, hi.x) } else { (lo.z, hi.z) };
    let w = (a1 - a0) / n as f32;
    for i in 0..n {
        let (mut p, mut q) = (lo, hi);
        q.y = lo.y + (hi.y - lo.y) * (i + 1) as f32 / n as f32;
        let (s, e) = match high {
            RampDir::PosX | RampDir::PosZ => (a0 + w * i as f32, a1),
            RampDir::NegX | RampDir::NegZ => (a0, a1 - w * i as f32),
        };
        if along_x {
            (p.x, q.x) = (s, e);
        } else {
            (p.z, q.z) = (s, e);
        }
        b.solid(p, q, mat);
    }
}

/// 64 x 64 cover centred on the corner of cell (c, r): a tall crate stack (96 u), a low crate or
/// a pallet of drums (48 u). The catalogue box is exactly the blockout brick (64 x h x 64).
fn crate_at(b: &mut Builder, c: f32, r: f32, h: f32, drums: bool) {
    let id = match (h as i32, drums) {
        (96, _) => "kovna.crate_tall",
        (48, false) => "kovna.crate_low",
        (48, true) => "kovna.drums",
        _ => panic!("hauteur de couvert {h}"),
    };
    // Alternate the facing so neighbouring crates do not look stamped.
    let yaw = if (c + r) as i32 % 2 == 0 { 0.0 } else { 90.0 };
    b.prop(id, Vec3::new(x(c), 0.0, z(r)), yaw);
}

pub fn de_kovna(catalog: Catalog) -> Generated {
    let mut b = Builder::new(
        "de_kovna",
        "Kovna",
        &["competitive"],
        Vec3::new(X0, -32.0, Z0),
        Vec3::new(X0 + N as f32 * C, 1536.0, Z0 + N as f32 * C),
    )
    .with_catalog(catalog);
    b.map.sky_color = [0.62, 0.68, 0.74];
    let mut g = Grid::new(N, N, C, Vec3::new(X0, 0.0, Z0));
    let rooms: &[(usize, usize, usize, usize)] = &[
        (46, 2, 57, 7),   // defender spawn
        (20, 4, 33, 15),  // A site (silo yard)
        (48, 22, 60, 34), // B site (casting hall)
        (40, 6, 45, 10),  // Office, east part (defender -> A)
        (34, 10, 39, 13), // Office, west part (offset: no spawn-to-A sight line)
        (57, 8, 60, 23),  // Stack (defender -> B, enters the hall's north-east corner)
        (40, 8, 44, 14),  // Pipe, upper part (defender -> mid)
        (36, 14, 40, 21), // Pipe, bend
        (22, 22, 44, 38), // mid (Heap)
        (31, 16, 34, 21), // mid -> A
        (45, 30, 47, 33), // Hatch (mid -> B), offset from Depot
        (6, 34, 10, 53),  // Long, lower part
        (11, 31, 13, 35), // Long, airlock
        (14, 10, 18, 32), // Gate (upper A main)
        (19, 10, 19, 13),
        (17, 26, 21, 29), // Depot (Gate <-> mid)
        (6, 54, 19, 61),  // attacker spawn
        (20, 40, 25, 53), // attacker -> mid
        (20, 56, 32, 59), // Loop, west part
        (31, 52, 34, 59), // Loop, bend
        (33, 52, 44, 55), // Loop, east part
        (45, 40, 50, 57), // Canal (B main)
        (48, 35, 50, 39), // Canal, hall entrance
    ];
    for &(c0, r0, c1, r1) in rooms {
        g.carve(c0, r0, c1, r1);
    }
    // Rock walls, greedy-merged like `Grid::walls`, with a material per area.
    let mut used = vec![false; N * N];
    for r in 0..N {
        for c in 0..N {
            if !g.solid[r * N + c] || used[r * N + c] {
                continue;
            }
            let mut c1 = c;
            while c1 + 1 < N && g.solid[r * N + c1 + 1] && !used[r * N + c1 + 1] {
                c1 += 1;
            }
            let mut r1 = r;
            while r1 + 1 < N
                && (c..=c1).all(|k| g.solid[(r1 + 1) * N + k] && !used[(r1 + 1) * N + k])
            {
                r1 += 1;
            }
            for rr in r..=r1 {
                for cc in c..=c1 {
                    used[rr * N + cc] = true;
                }
            }
            let (lo, hi) = cells(c, r, c1, r1, 0.0, H);
            b.solid(
                lo,
                hi,
                wall_mat((c + c1) as f32 / 2.0, (r + r1) as f32 / 2.0),
            );
        }
    }
    b.shell("concrete", H);

    // Roofs and low ceilings.
    let (lo, hi) = cells(48, 22, 60, 34, H, H + 16.0);
    b.solid(lo, hi, "metal_thin");
    let (lo, hi) = cells(17, 26, 21, 29, 128.0, H);
    b.solid(lo, hi, "concrete_dark");
    let (lo, hi) = cells(45, 30, 47, 33, 144.0, H);
    b.solid(lo, hi, "concrete_dark");

    // Mid: the 48 u slag heap, ramp from the south, stairs from the west.
    let (lo, hi) = cells(30, 27, 35, 32, 0.0, 48.0);
    b.solid(lo, hi, "concrete_dark");
    let (lo, hi) = cells(30, 33, 35, 35, 0.0, 48.0);
    b.ramp(lo, hi, RampDir::NegZ, "concrete_dark");
    let (lo, hi) = cells(27, 27, 29, 29, 0.0, 48.0);
    stairs(&mut b, lo, hi, RampDir::PosX, "concrete_dark");

    // A: two silos (96 x 96 footprint on two cells, taller than the old 192 u bases: the extra
    // height is above any reachable eye position), loading dock.
    for (c, r) in [(22.0, 5.0), (31.0, 5.0)] {
        b.prop("kovna.silo", Vec3::new(x(c + 1.0), 0.0, z(r + 1.0)), 0.0);
    }
    let (lo, hi) = cells(20, 13, 23, 15, 0.0, 32.0);
    b.solid(lo, hi, "concrete_dark");

    // B: deck on the east wall, stairs, kiln.
    let (lo, hi) = cells(59, 24, 60, 33, 0.0, 96.0);
    b.solid(lo, hi, "metal_thick");
    let (lo, hi) = cells(57, 31, 58, 32, 0.0, 96.0);
    stairs(&mut b, lo, hi, RampDir::PosX, "metal_thick");
    // Kiln (192 x 112 x 192 on cells 52-55 x 26-29), fire door towards the Canal entrance (south).
    b.prop("kovna.kiln", Vec3::new(x(54.0), 0.0, z(28.0)), 0.0);

    // Cover (corner of cell, height, drums instead of a crate): mid, A, B, lanes.
    for (c, r, h, drums) in [
        (24.0, 24.0, 48.0, false),
        (42.0, 24.0, 96.0, false),
        (25.0, 36.0, 96.0, false),
        (41.0, 35.0, 48.0, true),
        (26.0, 33.0, 96.0, false),
        (26.0, 11.0, 48.0, false),
        (30.0, 12.0, 96.0, false),
        (21.0, 9.0, 48.0, true),
        (27.0, 8.0, 96.0, false),
        (32.0, 9.0, 48.0, false),
        (50.0, 33.0, 96.0, false),
        (57.0, 24.0, 96.0, false),
        (49.0, 25.0, 96.0, false),
        (56.0, 31.0, 48.0, true),
        (8.0, 42.0, 48.0, false),
        (16.0, 18.0, 48.0, false),
        (47.0, 46.0, 48.0, true),
        (32.0, 54.0, 48.0, false),
        (42.0, 11.0, 48.0, true),
        (43.0, 30.0, 96.0, false),
        (33.0, 56.0, 96.0, false),
    ] {
        crate_at(&mut b, c, r, h, drums);
    }

    // Decoration, no collision. Site plates on the walls (facade +Z at yaw 0, +X at yaw 90).
    b.prop("kovna.sign_a", Vec3::new(x(26.0), 88.0, z(4.0) + 3.0), 0.0);
    b.prop(
        "kovna.sign_a",
        Vec3::new(x(14.0) + 3.0, 88.0, z(12.0)),
        90.0,
    );
    b.prop(
        "kovna.sign_b",
        Vec3::new(x(48.0) + 3.0, 88.0, z(28.5)),
        90.0,
    );
    b.prop(
        "kovna.sign_b",
        Vec3::new(x(45.0) + 3.0, 88.0, z(48.0)),
        90.0,
    );
    // Roof trusses of the casting hall (13 cells = 624 u, just under the roof).
    for r in [24.0, 28.0, 32.0] {
        b.prop("kovna.truss", Vec3::new(x(54.5), H - 48.0, z(r)), 0.0);
    }
    // Pipe runs high on the walls (back of the bracket against the wall).
    b.prop(
        "kovna.pipe_run",
        Vec3::new(x(26.5), 180.0, z(22.0) + 15.0),
        0.0,
    );
    b.prop(
        "kovna.pipe_run",
        Vec3::new(x(36.0) + 15.0, 180.0, z(18.0)),
        90.0,
    );
    b.prop(
        "kovna.pipe_run",
        Vec3::new(x(55.0), 180.0, z(35.0) - 15.0),
        180.0,
    );
    // Landmarks: two works chimneys standing on solid blocks outside the play space.
    b.prop("kovna.chimney", Vec3::new(x(3.0), H, z(20.0)), 0.0);
    b.prop("kovna.chimney", Vec3::new(x(62.0), H, z(42.0)), 0.0);
    // Nature taking back the works: birches on the wall tops, weeds along the walls (low enough
    // to hide nothing: 28 u at most).
    for (c, r) in [
        (24.5, 2.5),
        (17.0, 6.0),
        (28.0, 19.0),
        (46.0, 37.0),
        (3.0, 45.0),
        (38.0, 47.0),
    ] {
        b.prop("kovna.birch", Vec3::new(x(c), H, z(r)), 0.0);
    }
    for (c, r) in [
        (20.4, 4.4),
        (33.6, 14.6),
        (20.4, 11.0),
        (6.4, 36.0),
        (10.6, 50.0),
        (22.4, 22.4),
        (43.6, 37.6),
        (14.4, 28.0),
        (45.4, 56.6),
        (20.4, 58.6),
        (44.6, 52.4),
        (36.4, 20.6),
    ] {
        b.prop("kovna.weeds", Vec3::new(x(c), 0.0, z(r)), 0.0);
    }

    // Zones.
    let zone = |n: &str, t: Team, c0, r0, c1, r1| {
        let (min, max) = cells(c0, r0, c1, r1, 0.0, 128.0);
        ZoneDef {
            name: n.into(),
            team: t,
            min,
            max,
        }
    };
    b.map
        .bomb_sites
        .push(zone("A", Team::Spectator, 20, 4, 33, 15));
    b.map
        .bomb_sites
        .push(zone("B", Team::Spectator, 48, 22, 60, 34));
    let buy = |n: &str, t: Team, c0, r0, c1, r1| {
        let (min, max) = cells(c0, r0, c1, r1, 0.0, 160.0);
        ZoneDef {
            name: n.into(),
            team: t,
            min,
            max,
        }
    };
    b.map
        .buy_zones
        .push(buy("buy_attack", Team::Attack, 6, 54, 19, 61));
    b.map
        .buy_zones
        .push(buy("buy_defense", Team::Defense, 46, 2, 57, 7));
    for i in 0..5 {
        let dx = (i as f32 - 2.0) * 72.0;
        b.spawn(Team::Attack, x(12.0) + dx, 0.0, z(58.0), 0.0);
        b.spawn(Team::Defense, x(51.0) + dx, 0.0, z(4.0), 180.0);
    }

    // Callouts (labels are data: minimap, documentation, mapkit zone timings).
    for (c, r, y, t) in [
        (26.0, 10.0, 0.0, "A"),
        (52.0, 30.0, 0.0, "B"),
        (32.0, 29.0, 48.0, "Heap"),
        (8.0, 45.0, 0.0, "Long"),
        (16.0, 20.0, 0.0, "Gate"),
        (19.0, 27.0, 0.0, "Depot"),
        (38.0, 18.0, 0.0, "Pipe"),
        (42.0, 8.0, 0.0, "Office"),
        (58.0, 15.0, 0.0, "Stack"),
        (46.0, 31.0, 0.0, "Hatch"),
        (47.0, 50.0, 0.0, "Canal"),
        (38.0, 54.0, 0.0, "Loop"),
        (59.0, 28.0, 96.0, "Deck"),
        (22.0, 14.0, 32.0, "Dock"),
        (12.0, 58.0, 0.0, "Attack spawn"),
        (51.0, 4.0, 0.0, "Defense spawn"),
    ] {
        b.label(x(c), y, z(r), t);
    }

    // Wind, distant birds, sheet metal and drips (docs/kovna/sound, mixed in SoundCraft).
    b.ambience("assets/audio/kovna_ambience.wav", 0.5);

    // Late spring, mid-afternoon: warm low sun from the south-west, cool sky fill.
    b.finish(
        Lighting {
            sun_dir: Vec3::new(0.5, -0.62, -0.6).normalize(),
            sun_color: (1.0, 0.94, 0.84),
            sun_lux: 8500.0,
            ambient: (0.66, 0.72, 0.80),
            ambient_brightness: 420.0,
        },
        MapMeta {
            description: "Aciérie désaffectée que la nature reprend : site A dehors dans la cour des silos, site B dans la halle de coulée, mid autour du crassier. 5v5 MR15, bots.".into(),
            players: "5v5 (MR15)".into(),
            bots: true,
            thumbnail: "maps/thumbs/de_kovna.png".into(),
        },
    )
}
