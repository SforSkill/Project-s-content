# Personnages et animations (Quaternius, CC0)

Sources : Universal Base Characters [Standard] et Universal Animation Library [Standard] (version sans root motion),
voir `licenses/ASSET_SOURCES.toml`. Squelette commun `quaternius-ual65` (65 os, noms `root`, `pelvis`, `spine_01`…) :
tout clip s'applique à tout personnage par nom d'os (retargeting inutile). GLB en unités de jeu, Y-up, pieds à y ≈ 0,
face vers +Z ; hauteur du mannequin masculin 71,6 u (hull 72 u, dimensions de gameplay inchangées).
Les translations d'animation sont mises à l'échelle (bassin ≈ 36 u au repos). Clips en place (pas de root motion).

| Fichier | Contenu |
|---|---|
| `assets/characters/ubc_superhero_male.glb`, `..._female.glb` | maillage skinné, textures <= 1024 |
| `assets/characters/liquid_male.glb` | humanoïde liquide dérivé du mannequin masculin (même squelette, voir plus bas) |
| `assets/animations/ual_locomotion.glb` | idle, walk_fwd, crouch_idle, crouch_walk_fwd, jump_start, jump_air, jump_land |
| `assets/animations/ual_combat.glb` | pistol_idle, pistol_aim_{neutral,up,down}, pistol_shoot, pistol_reload, hit_chest, hit_head, death, melee_idle, melee_attack |

Mapping `nom du jeu <- clip UAL` : idle<-Idle_Loop, walk_fwd<-Walk_Loop, crouch_idle<-Crouch_Idle_Loop,
crouch_walk_fwd<-Crouch_Fwd_Loop, jump_start<-Jump_Start, jump_air<-Jump_Loop (sert de chute), jump_land<-Jump_Land,
pistol_*<-Pistol_*, hit_*<-Hit_*, death<-Death01, melee_idle<-Sword_Idle, melee_attack<-Sword_Attack.
Durées exactes dans `catalog/characters.toml`.

`assets/animations/clips/*.ron` : jump_land, hit_chest et death échantillonnés pour le rig procédural du moteur
(bras FPS, personnages de repli), en points clés (bassin, rotations du tronc, extrémités et coudes/genoux) que le moteur
re-résout avec sa propre IK : longueurs d'os et hitboxes inchangées. Regénération :
`blender -b --python tools/asset-pipeline/retarget_ual.py -- assets/animations/ual_combat.glb <dossier> hit_chest death`
(idem `ual_locomotion.glb jump_land`), puis `cargo run -p ps-content-check -- manifest`. `Sprint_Loop`, `Jog_Fwd_Loop` et `Roll` sont volontairement exclus.

## Manques (aucun clip fabriqué)
Marche 8 directions (seul l'avant existe : strafe/arrière à fournir par blend ou par UAL2), marche silencieuse,
rotation sur place (turn), pose et tir fusil/sniper/couteau, changement d'arme, inspection, grenade, bombe, respawn.
Le standard UAL n'en contient pas ; Universal Animation Library 2 (payant ou « nom ton prix ») ou clips locaux
(`docs/mixamo.md`) peuvent les combler. La cadence de marche = vitesse réelle et le découpage haut/bas du corps sont à
faire côté client (non couverts ici, non vérifiés).

## Humanoïde liquide (`liquid_male.glb`)

Dérivé de `ubc_superhero_male.glb` par `tools/asset-pipeline/liquid_humanoid.py` (Creative Factory, Blender) :
maillage simplifié à 8 368 triangles (mains gardées), tête lissée en ovoïde aux dimensions d'origine, coulures et
gouttes collées à la peau, un matériau `MI_Liquid_Team` (couleur neutre, rugosité et normales cuites en 1024 px).
Squelette et pose de liaison identiques : les clips UAL s'appliquent tels quels. Silhouette à 1,5 u au plus de
l'original (contrôlé par le script), donc lecture de la hitbox inchangée. Hauteur 71,26 u.
Après régénération : `build_catalog.py . selection.json --characters-only`, puis `cargo run -p ps-content-check -- manifest`.
