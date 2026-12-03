//! Bot navigation on the Visual Upgrade maps and Kovna, with the simulation's auto-generated
//! `NavGraph`: every spawn is connected to every other spawn and to the objectives, and
//! the attacker travel times are competitive. Also checks the structure of the maps
//! (symmetry of Redline, five spawns per team, two sites on Foundry).

use glam::Vec3;
use ps_sim::{GameData, Level};
use ps_sim_core::Team;
use std::path::Path;

fn level(name: &str) -> Level {
    let root = Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/../.."));
    let d = GameData::load(root).expect("content loads");
    Level::build(d.maps[name].clone(), &d.materials, &d.movement).expect("map builds")
}

fn site_target(level: &Level, i: usize) -> Vec3 {
    let a = level.def.bomb_sites[i].aabb();
    Vec3::new(a.center().x, a.min.y + 1.0, a.center().z)
}

fn path_len(path: &[Vec3]) -> f32 {
    path.windows(2).map(|w| w[0].distance(w[1])).sum()
}

fn assert_spawns_connected(level: &Level) {
    let all: Vec<_> = level
        .def
        .spawns
        .iter()
        .chain(&level.def.dm_spawns)
        .collect();
    assert!(level.nav.len() > 100, "{}: nav too small", level.def.name);
    for a in &all {
        for b in &all {
            assert!(
                level.nav.path(a.pos, b.pos).is_some(),
                "{}: no path {:?} -> {:?}",
                level.def.name,
                a.pos,
                b.pos
            );
        }
    }
}

#[test]
fn redline_spawns_are_connected_and_symmetric() {
    let l = level("aim_redline_ps");
    assert_spawns_connected(&l);
    for team in [Team::Attack, Team::Defense] {
        assert_eq!(l.def.spawns.iter().filter(|s| s.team == team).count(), 5);
    }
    // Central symmetry (x, z) -> (-x, -z) of spawns (with the opposite yaw)...
    for list in [&l.def.spawns, &l.def.dm_spawns] {
        for s in list {
            assert!(
                list.iter().any(|o| (o.pos.x + s.pos.x).abs() < 0.01
                    && (o.pos.z + s.pos.z).abs() < 0.01
                    && (o.pos.y - s.pos.y).abs() < 0.01),
                "spawn {:?} has no mirrored spawn",
                s.pos
            );
        }
    }
    // ... and of every box brush.
    let boxes: Vec<_> = l
        .def
        .brushes
        .iter()
        .filter_map(|b| match b {
            ps_physics::BrushDef::Box { min, max, mat, .. } => Some((*min, *max, mat.clone())),
            _ => None,
        })
        .collect();
    for (min, max, mat) in &boxes {
        let (mmin, mmax) = (
            Vec3::new(-max.x, min.y, -max.z),
            Vec3::new(-min.x, max.y, -min.z),
        );
        assert!(
            boxes
                .iter()
                .any(|(a, b, m)| m == mat && a.distance(mmin) < 0.01 && b.distance(mmax) < 0.01),
            "brush {min:?}..{max:?} has no mirror"
        );
    }
}

#[test]
fn foundry_spawns_reach_each_other_and_both_sites() {
    bomb_map_spawns_reach_each_other_and_both_sites("de_foundry");
}

#[test]
fn kovna_spawns_reach_each_other_and_both_sites() {
    bomb_map_spawns_reach_each_other_and_both_sites("de_kovna");
}

fn bomb_map_spawns_reach_each_other_and_both_sites(name: &str) {
    let l = level(name);
    assert_spawns_connected(&l);
    assert_eq!(l.def.bomb_sites.len(), 2);
    for team in [Team::Attack, Team::Defense] {
        assert_eq!(l.def.spawns.iter().filter(|s| s.team == team).count(), 5);
    }
    for s in &l.def.spawns {
        for i in 0..2 {
            assert!(
                l.nav.path(s.pos, site_target(&l, i)).is_some(),
                "no path from {:?} spawn {:?} to site {}",
                s.team,
                s.pos,
                l.def.bomb_sites[i].name
            );
        }
    }
}

#[test]
fn foundry_travel_times_are_competitive() {
    bomb_map_travel_times_are_competitive("de_foundry");
}

/// Kovna: same windows (attack 7-20 s, defense 3-12 s), plus the measured A <-> B rotation.
#[test]
fn kovna_travel_times_are_competitive() {
    bomb_map_travel_times_are_competitive("de_kovna");
    let l = level("de_kovna");
    let p = l
        .nav
        .path(site_target(&l, 0), site_target(&l, 1))
        .expect("A -> B path");
    let secs = path_len(&p) / 250.0;
    assert!((5.0..=12.0).contains(&secs), "rotation A -> B: {secs:.1} s");
}

fn bomb_map_travel_times_are_competitive(name: &str) {
    let l = level(name);
    let walk = 250.0;
    for (team, lo, hi) in [(Team::Attack, 7.0, 20.0), (Team::Defense, 3.0, 12.0)] {
        for s in l.def.spawns.iter().filter(|s| s.team == team) {
            for i in 0..2 {
                let p = l.nav.path(s.pos, site_target(&l, i)).expect("path");
                let secs = path_len(&p) / walk;
                println!(
                    "{team:?} {:?} -> {} : {secs:.1} s",
                    s.pos, l.def.bomb_sites[i].name
                );
                assert!(
                    (lo..=hi).contains(&secs),
                    "{team:?} to site {i}: {secs:.1} s"
                );
            }
        }
    }
}

/// Plays `seconds` of a bot-only match with a fixed seed. Returns, per bot, its team and
/// the greatest distance reached from its start position in the first 20 s, then the
/// number of kills and bomb plants.
fn bot_match(
    map: &str,
    profile: &str,
    bots: usize,
    seconds: f32,
) -> (Vec<(Team, f32)>, usize, usize) {
    use ps_sim::{Controller, GameEvent, Sim, SimConfig};
    use std::sync::Arc;
    let root = Path::new(concat!(env!("CARGO_MANIFEST_DIR"), "/../.."));
    let d = Arc::new(GameData::load(root).expect("content loads"));
    let lvl = Arc::new(Level::build(d.maps[map].clone(), &d.materials, &d.movement).unwrap());
    let mut rules = d.rules_profile(profile).unwrap();
    rules.warmup_time = 0.0;
    let mut sim = Sim::new(d, lvl, rules, SimConfig::default(), 7).unwrap();
    for i in 0..bots {
        sim.add_player(&format!("Bot {i}"), Controller::Bot, None)
            .unwrap();
    }
    sim.force_start();
    let mut cmds: Vec<Option<ps_sim_core::cmd::UserCmd>> = (0..64).map(|_| None).collect();
    let mut start: Vec<Option<Vec3>> = vec![None; bots];
    let mut far = vec![(Team::Spectator, 0.0f32); bots];
    let (mut kills, mut plants) = (0, 0);
    for t in 0..(seconds * 128.0) as u32 {
        sim.step(&mut cmds);
        for e in sim.drain().0 {
            match e {
                GameEvent::Kill { .. } => kills += 1,
                GameEvent::BombPlanted { .. } => plants += 1,
                _ => {}
            }
        }
        if t % 64 == 0 && t < 20 * 128 {
            for (i, p) in sim.iter_players().enumerate().take(bots) {
                if p.alive && !sim.rules.players_frozen() {
                    let s = *start[i].get_or_insert(p.mv.origin);
                    far[i] = (p.team, far[i].1.max(s.distance(p.mv.origin)));
                }
            }
        }
    }
    (far, kills, plants)
}

#[test]
fn foundry_bots_leave_their_spawn_and_fight() {
    let (far, kills, plants) = bot_match("de_foundry", "competitive", 10, 60.0);
    println!("foundry: farthest {far:?}, kills {kills}, plants {plants}");
    // Defenders may hold their angles; attackers must move out and take routes.
    assert!(
        far.iter()
            .filter(|(t, _)| *t == Team::Attack)
            .all(|(_, d)| *d > 300.0),
        "an attacker stayed at spawn: {far:?}"
    );
    assert!(kills > 0, "no engagement in 60 s");
}

#[test]
fn kovna_bots_leave_their_spawn_and_fight() {
    let (far, kills, plants) = bot_match("de_kovna", "competitive", 10, 60.0);
    println!("kovna: farthest {far:?}, kills {kills}, plants {plants}");
    assert!(
        far.iter()
            .filter(|(t, _)| *t == Team::Attack)
            .all(|(_, d)| *d > 300.0),
        "an attacker stayed at spawn: {far:?}"
    );
    assert!(kills > 0, "no engagement in 60 s");
}

#[test]
fn redline_bots_leave_their_spawn_and_fight() {
    let (far, kills, _) = bot_match("aim_redline_ps", "deathmatch", 8, 40.0);
    println!("redline: farthest {far:?}, kills {kills}");
    assert!(
        far.iter().all(|(_, d)| *d > 300.0),
        "a bot stayed at spawn: {far:?}"
    );
    assert!(kills > 0, "no engagement in 40 s");
}
