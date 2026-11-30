//! `aim_redline_ps` ("Redline"): symmetric industrial aim arena (training, duel, deathmatch).
//!
//! 2304 x 3072 units, every element is mirrored through the centre (x, z) -> (-x, -z)
//! (props through `prop_sym`, spawns and brushes listed for the +z half). A red line
//! marks the centre; the spawns face each other along z.

use super::*;

const PID: &str = "kenney.prototype";
const IND: &str = "kenney.industrial";

pub fn aim_redline(catalog: Catalog) -> Generated {
    let mut b = Builder::new(
        "aim_redline_ps",
        "Redline",
        &["training", "duel", "deathmatch"],
        Vec3::new(-1152.0, -32.0, -1536.0),
        Vec3::new(1152.0, 1536.0, 1536.0),
    )
    .with_catalog(catalog);
    b.map.sky_color = [0.6, 0.62, 0.66];
    b.perimeter(256.0, "concrete_dark");
    b.shell("concrete", 256.0);

    // Floor markings, 1 u high so they never block movement.
    b.solid(
        Vec3::new(-1120.0, 0.0, -8.0),
        Vec3::new(1120.0, 1.0, 8.0),
        "site_a",
    );
    for x in [-384.0f32, 384.0] {
        b.solid(
            Vec3::new(x - 4.0, 0.0, -1504.0),
            Vec3::new(x + 4.0, 1.0, 1504.0),
            "site_a",
        );
    }

    let v = |x: f32, y: f32, z: f32| Vec3::new(x, y, z);
    // Centre: a 48 u block, jumpable but it breaks the crouch-level sightline.
    b.prop(&format!("{PID}.shape_cube_half"), v(0.0, 0.0, 0.0), 0.0);

    // Shipping containers (109 x 102 x 240): standing cover, not climbable.
    b.prop_sym(&format!("{IND}.container_a"), v(-640.0, 0.0, 560.0), 0.0);
    b.prop_sym(&format!("{IND}.container_b"), v(520.0, 0.0, 900.0), 90.0);
    b.prop_sym(&format!("{IND}.container_c"), v(880.0, 0.0, 300.0), 0.0);
    // Low walls and crates (45 u, crouch cover) around the middle.
    b.prop_sym(&format!("{PID}.wall_low"), v(-300.0, 0.0, 120.0), 90.0);
    b.prop_sym(&format!("{PID}.wall_low"), v(190.0, 0.0, 330.0), 0.0);
    b.prop_sym(&format!("{PID}.crate"), v(-220.0, 0.0, 700.0), 0.0);
    b.prop_sym(&format!("{PID}.crate_color"), v(-170.0, 0.0, 700.0), 0.0);
    b.prop_sym(&format!("{PID}.crate"), v(-195.0, 45.0, 700.0), 0.0);
    // Standing cover (96 u) and a tank.
    b.prop_sym(&format!("{PID}.shape_cube"), v(120.0, 0.0, 1000.0), 0.0);
    b.prop_sym(
        &format!("{IND}.detail_tank_large"),
        v(300.0, 0.0, 1150.0),
        90.0,
    );

    // Gantry: a 96 u deck (3 x 2 cubes) reached by small stairs, with low cover on top.
    for x in [-870.0f32, -774.0, -678.0] {
        for z in [1000.0f32, 1096.0] {
            b.prop_sym(&format!("{PID}.shape_cube"), v(x, 0.0, z), 0.0);
        }
    }
    b.prop_sym(&format!("{PID}.stairs_small"), v(-774.0, 0.0, 904.0), 180.0);
    b.prop_sym(&format!("{PID}.wall_low"), v(-870.0, 96.0, 968.0), 90.0);
    b.prop_sym(&format!("{PID}.wall_low"), v(-678.0, 96.0, 968.0), 90.0);

    // Industrial backdrop (decor with a coarse box collision).
    b.prop_sym(&format!("{IND}.building_a"), v(-1070.0, 0.0, 1150.0), 90.0);
    b.prop_sym(&format!("{IND}.building_b"), v(1070.0, 0.0, 950.0), 90.0);
    b.prop_sym(&format!("{IND}.water_tower"), v(-1000.0, 0.0, 250.0), 0.0);
    b.prop_sym(&format!("{IND}.chimney_medium"), v(1000.0, 0.0, 700.0), 0.0);

    // Spawns: five per team, facing each other.
    for x in [-480.0f32, -240.0, 0.0, 240.0, 480.0] {
        b.spawn(Team::Attack, x, 0.0, 1400.0, 0.0);
        b.spawn(Team::Defense, -x, 0.0, -1400.0, 180.0);
    }
    for (x, z, yaw) in [
        (-940.0f32, 700.0f32, 0.0f32),
        (-300.0, 800.0, 0.0),
        (360.0, 680.0, 0.0),
        (900.0, 1250.0, 0.0),
        (-420.0, 1250.0, 0.0),
        (150.0, 1250.0, 0.0),
        (-940.0, 1300.0, 0.0),
    ] {
        b.dm(x, 0.0, z, yaw);
        b.dm(-x, 0.0, -z, yaw + 180.0);
    }
    b.map.buy_zones.push(ZoneDef {
        name: "buy".into(),
        team: Team::Spectator,
        min: Vec3::new(-1152.0, 0.0, -1536.0),
        max: Vec3::new(1152.0, 400.0, 1536.0),
    });
    b.label(0.0, 80.0, 0.0, "Redline");

    b.finish(
        Lighting {
            sun_dir: Vec3::new(-0.35, -0.85, -0.4).normalize(),
            sun_color: (1.0, 0.96, 0.9),
            sun_lux: 9000.0,
            ambient: (0.72, 0.76, 0.82),
            ambient_brightness: 450.0,
        },
        MapMeta {
            description: "Arène industrielle symétrique : conteneurs, caisses, passerelle surélevée et ligne rouge centrale. Référence d'entraînement et de duel.".into(),
            players: "1v1 - 5v5".into(),
            bots: true,
            thumbnail: "maps/thumbs/aim_redline_ps.png".into(),
        },
    )
}
