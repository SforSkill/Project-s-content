//! `de_foundry` ("Foundry"): original 5v5 bomb map (MR15 profile `competitive`).
//!
//! A disused steel foundry, 3072 x 2688 units on a 48 u grid (hull 32 u: lanes of 144-288 u,
//! 96 u minimum). North: defenders (CT side); south: attackers. Defenders reach both sites in
//! about 5 s through doors; attackers have three routes:
//!
//! - west: **A long** (288 x 1248, straight sniper lane) from the yard, or the **forge**
//!   pocket through mid; both end on the raised **A site** (platform 32 u, 16 u steps);
//! - centre: the **mid hall** (768 x 1104) around a furnace block, with a **gantry** at 96 u
//!   (small stairs, 78 u of clearance below) overlooking it; a wood **window** (8 u,
//!   wallbang) opens onto the east dock;
//! - east: covered **B tunnel** (144 u ceiling), the **dock** (containers) via the garage
//!   corridor or the mid window, all ending on **B site**, overlooked by a 96 u mezzanine.
//!
//! North/south symmetry is not wanted: sites differ in size, height and cover.

use super::*;

const CELL_F: f32 = 48.0;
const PID: &str = "kenney.prototype";
const IND: &str = "kenney.industrial";

pub fn de_foundry(catalog: Catalog) -> Generated {
    let mut b = Builder::new(
        "de_foundry",
        "Foundry",
        &["competitive", "deathmatch"],
        Vec3::new(-1536.0, -32.0, -1344.0),
        Vec3::new(1536.0, 1536.0, 1344.0),
    )
    .with_catalog(catalog);
    b.map.sky_color = [0.66, 0.62, 0.58];
    let mut g = Grid::new(64, 56, CELL_F, Vec3::new(-1536.0, 0.0, -1344.0));

    // (c0, r0, c1, r1) inclusive cell rectangles carved out of the rock.
    let rooms: &[(usize, usize, usize, usize)] = &[
        (26, 1, 37, 6),   // defender spawn
        (3, 2, 16, 13),   // A site
        (47, 2, 60, 13),  // B site
        (17, 3, 25, 5),   // defender -> A
        (38, 3, 46, 5),   // defender -> B
        (29, 7, 34, 11),  // defender -> mid
        (24, 12, 39, 34), // mid hall
        (2, 14, 7, 39),   // A long
        (2, 40, 15, 46),  // west yard
        (12, 47, 15, 47), // yard -> corridor
        (12, 48, 23, 50), // west corridor
        (10, 19, 16, 28), // forge pocket
        (10, 14, 13, 18), // forge -> A
        (17, 23, 23, 25), // mid -> forge
        (8, 22, 9, 24),   // forge -> A long
        (24, 48, 39, 54), // attacker spawn
        (29, 35, 34, 47), // attacker -> mid
        (40, 48, 52, 50), // east corridor
        (53, 14, 58, 50), // B tunnel
        (41, 18, 50, 30), // dock
        (47, 14, 50, 17), // dock -> B
        (51, 25, 52, 27), // dock <-> tunnel door
        (40, 26, 40, 29), // mid window
        (44, 31, 46, 47), // garage corridor
    ];
    for &(c0, r0, c1, r1) in rooms {
        g.carve(c0, r0, c1, r1);
    }
    g.walls(&mut b, WALL_H, "concrete");
    b.shell("concrete_dark", WALL_H);

    // Cell edge -> world (x, z).
    let p = |c: f32, r: f32| (-1536.0 + c * CELL_F, -1344.0 + r * CELL_F);
    let v = |x: f32, y: f32, z: f32| Vec3::new(x, y, z);

    // Bomb sites and buy zones.
    let zone = |g: &Grid, n: &str, t: Team, r: (usize, usize, usize, usize)| {
        super::zone(g, n, t, r.0, r.1, r.2, r.3)
    };
    b.map
        .bomb_sites
        .push(zone(&g, "A", Team::Spectator, (3, 2, 16, 13)));
    b.map
        .bomb_sites
        .push(zone(&g, "B", Team::Spectator, (47, 2, 60, 13)));
    b.map
        .buy_zones
        .push(zone(&g, "buy_defense", Team::Defense, (26, 1, 37, 6)));
    b.map
        .buy_zones
        .push(zone(&g, "buy_attack", Team::Attack, (24, 48, 39, 54)));

    // A site: platform 32 u; one 16 u step on each outside edge.
    let (lo, hi) = g.rect(3, 2, 16, 13, 0.0, 32.0);
    b.solid(lo, hi, "tile");
    for (c0, r0, c1, r1) in [(2, 14, 7, 14), (10, 14, 13, 14), (17, 3, 17, 5)] {
        let (lo, hi) = g.rect(c0, r0, c1, r1, 0.0, 16.0);
        b.solid(lo, hi, "tile");
    }
    // B site mezzanine (96 u deck, solid underneath) with small stairs from the south.
    let (lo, hi) = g.rect(55, 2, 60, 6, 0.0, 96.0);
    b.solid(lo, hi, "metal_thick");
    let (x, z) = p(57.0, 7.0);
    b.prop(&format!("{PID}.stairs_small"), v(x, 0.0, z + 48.0), 0.0);
    b.prop(
        &format!("{PID}.wall_low"),
        v(x + 120.0, 96.0, z - 30.0),
        90.0,
    );
    b.prop(&format!("{PID}.crate"), v(x + 150.0, 96.0, z - 200.0), 0.0);
    // Mid gantry: 18 u slab at 96 u (78 u clearance below), stairs from the south.
    b.solid(
        Vec3::new(-192.0, 78.0, 0.0),
        Vec3::new(192.0, 96.0, 96.0),
        "metal_thin",
    );
    b.prop(&format!("{PID}.stairs_small"), v(-144.0, 0.0, 144.0), 0.0);
    b.prop(&format!("{PID}.wall_low"), v(-60.0, 96.0, 10.0), 90.0);
    b.prop(&format!("{PID}.wall_low"), v(120.0, 96.0, 10.0), 90.0);
    // B tunnel ceiling (144 u clearance).
    let (lo, hi) = g.rect(53, 20, 58, 32, 144.0, WALL_H);
    b.solid(lo, hi, "concrete_dark");

    // Furnace block in the middle of the hall.
    let (lo, hi) = g.rect(30, 21, 33, 24, 0.0, 128.0);
    b.solid(lo, hi, "concrete_dark");
    b.prop(&format!("{IND}.chimney_medium"), v(0.0, 128.0, -240.0), 0.0);

    // Doors (wide doorway: 120 u opening, 96 u lintel) with a ceiling above.
    let door = |b: &mut Builder, x: f32, z: f32, yaw: f32| {
        b.prop(&format!("{PID}.wall_doorway_wide"), v(x, 0.0, z), yaw);
        let (hx, hz) = if yaw == 0.0 {
            (18.0, 72.0)
        } else {
            (72.0, 18.0)
        };
        b.solid(
            Vec3::new(x - hx, 120.0, z - hz),
            Vec3::new(x + hx, WALL_H, z + hz),
            "concrete",
        );
    };
    door(&mut b, -504.0, -1128.0, 0.0); // defender -> A
    door(&mut b, 504.0, -1128.0, 0.0); // defender -> B
    door(&mut b, 960.0, -72.0, 0.0); // dock <-> B tunnel
    door(&mut b, 648.0, 600.0, 90.0); // garage

    // Wallbang walls: wood window between mid and the dock, metal sheet in the forge.
    let (x, z) = p(40.5, 28.0);
    b.solid(
        Vec3::new(x - 4.0, 0.0, z),
        Vec3::new(x + 4.0, 112.0, z + 96.0),
        "wood",
    );
    b.label(x, 130.0, z + 48.0, "Bois 8 u");
    let (x, z) = p(8.5, 22.0);
    b.solid(
        Vec3::new(x - 4.0, 0.0, z),
        Vec3::new(x + 4.0, 112.0, z + 48.0),
        "metal_thin",
    );

    // Cover. A site (on the platform, y = 32).
    let (x, z) = p(6.0, 5.0);
    b.prop(&format!("{PID}.crate_color"), v(x, 32.0, z), 0.0);
    b.prop(&format!("{PID}.crate"), v(x + 45.0, 32.0, z), 0.0);
    let (x, z) = p(10.5, 8.0);
    b.prop(&format!("{PID}.shape_cube"), v(x, 32.0, z), 0.0);
    let (x, z) = p(12.5, 10.5);
    b.prop(&format!("{IND}.container_a"), v(x, 32.0, z), 90.0);
    let (x, z) = p(4.5, 4.0);
    b.prop(&format!("{IND}.detail_tank_large"), v(x, 32.0, z), 0.0);
    let (x, z) = p(14.5, 3.5);
    b.prop(&format!("{IND}.water_tower"), v(x, 32.0, z), 0.0);
    // A long and yard.
    let (x, z) = p(4.5, 28.0);
    b.prop(&format!("{IND}.container_c"), v(x - 10.0, 0.0, z), 0.0);
    let (x, z) = p(6.4, 21.0);
    b.prop(&format!("{PID}.crate"), v(x, 0.0, z), 0.0);
    let (x, z) = p(5.0, 42.0);
    b.prop(&format!("{PID}.crate_color"), v(x, 0.0, z), 0.0);
    let (x, z) = p(10.0, 44.0);
    b.prop(&format!("{IND}.container_b"), v(x, 0.0, z), 90.0);
    // Forge pocket.
    let (x, z) = p(13.0, 24.0);
    b.prop(&format!("{IND}.detail_tank_large"), v(x, 0.0, z), 90.0);
    // Mid hall (west wall x = -384, east wall x = 384, z from -768 to 336).
    b.prop(&format!("{IND}.container_c"), v(-329.0, 0.0, -520.0), 0.0);
    b.prop(&format!("{IND}.container_a"), v(329.0, 0.0, -200.0), 0.0);
    b.prop(&format!("{IND}.container_b"), v(329.0, 0.0, 150.0), 0.0);
    b.prop(&format!("{PID}.crate_color"), v(60.0, 0.0, -560.0), 0.0);
    b.prop(&format!("{PID}.crate"), v(105.0, 0.0, -560.0), 0.0);
    b.prop(&format!("{PID}.crate"), v(-320.0, 0.0, 200.0), 0.0);
    b.prop(&format!("{PID}.crate_color"), v(-320.0, 0.0, 245.0), 0.0);
    // Dock.
    b.prop(&format!("{IND}.container_a"), v(700.0, 0.0, -310.0), 90.0);
    b.prop(&format!("{IND}.container_c"), v(500.0, 0.0, -40.0), 0.0);
    b.prop(&format!("{PID}.crate"), v(850.0, 0.0, 90.0), 0.0);
    b.prop(&format!("{PID}.crate_color"), v(850.0, 45.0, 90.0), 0.0);
    // B site.
    let (x, z) = p(50.0, 10.0);
    b.prop(&format!("{IND}.container_b"), v(x, 0.0, z), 0.0);
    let (x, z) = p(54.0, 9.0);
    b.prop(&format!("{PID}.shape_cube_half"), v(x, 0.0, z), 0.0);
    b.prop(&format!("{PID}.wall_low"), v(x + 90.0, 0.0, z + 100.0), 0.0);
    let (x, z) = p(52.5, 11.0);
    b.prop(&format!("{IND}.detail_tank_large"), v(x, 0.0, z), 0.0);
    let (x, z) = p(52.0, 4.0);
    b.prop(&format!("{PID}.crate"), v(x, 0.0, z), 0.0);
    b.prop(&format!("{PID}.crate_color"), v(x + 45.0, 0.0, z), 0.0);
    // B tunnel and spawn approaches.
    let (x, z) = p(56.0, 38.0);
    b.prop(&format!("{PID}.crate"), v(x, 0.0, z), 0.0);
    let (x, z) = p(55.0, 27.0);
    b.prop(&format!("{PID}.wall_low"), v(x, 0.0, z), 90.0);
    // Backdrop at the back of the attacker spawn.
    b.prop(&format!("{IND}.building_a"), v(330.0, 0.0, 1240.0), 0.0);
    b.prop(&format!("{IND}.building_b"), v(-330.0, 0.0, 1240.0), 0.0);

    // Spawns: five per team, in the spawn rooms.
    for (c, r) in [(28, 2), (30, 2), (32, 2), (34, 2), (36, 2)] {
        let (x, z) = g.center(c, r);
        b.spawn(Team::Defense, x, 0.0, z, 180.0);
    }
    for (c, r) in [(27, 52), (30, 52), (33, 52), (36, 52), (31, 50)] {
        let (x, z) = g.center(c, r);
        b.spawn(Team::Attack, x, 0.0, z, 0.0);
    }
    for (c, r, yaw, y) in [
        (4, 10, 180.0, 32.0),
        (12, 4, 90.0, 32.0),
        (14, 12, 0.0, 32.0),
        (4, 22, 0.0, 0.0),
        (4, 36, 180.0, 0.0),
        (13, 44, 90.0, 0.0),
        (13, 26, 0.0, 0.0),
        (20, 24, 90.0, 0.0),
        (27, 15, 180.0, 0.0),
        (36, 16, 180.0, 0.0),
        (27, 33, 0.0, 0.0),
        (36, 31, 0.0, 0.0),
        (31, 9, 180.0, 0.0),
        (42, 21, 270.0, 0.0),
        (49, 13, 180.0, 0.0),
        (55, 44, 0.0, 0.0),
        (56, 28, 180.0, 0.0),
        (58, 10, 180.0, 96.0),
    ] {
        let (x, z) = g.center(c, r);
        b.dm(x, y, z, yaw);
    }
    b.label(g.center(9, 6).0, 170.0, g.center(9, 6).1, "Site A");
    b.label(g.center(52, 8).0, 170.0, g.center(52, 8).1, "Site B");
    b.label(0.0, 150.0, -60.0, "Mid");

    b.finish(
        Lighting {
            sun_dir: Vec3::new(0.45, -0.7, 0.55).normalize(),
            sun_color: (1.0, 0.9, 0.78),
            sun_lux: 7500.0,
            ambient: (0.62, 0.66, 0.74),
            ambient_brightness: 380.0,
        },
        MapMeta {
            description: "Fonderie désaffectée : deux sites de bombe, mid autour d'un four, trois voies (A long, mid, tunnel B), passerelle, mezzanine et murs traversables. 5v5 MR15, bots.".into(),
            players: "5v5 (MR15) - deathmatch".into(),
            bots: true,
            thumbnail: "maps/thumbs/de_foundry.png".into(),
        },
    )
}
