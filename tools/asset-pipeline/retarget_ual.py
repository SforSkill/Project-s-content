"""Samples Quaternius "Universal Animation Library" clips (CC0) and retargets
them onto the Project S procedural rig as compact keypoint data (RON).

Run (headless):
  blender -b --python retarget_ual.py -- <UAL1_Standard.glb> <out_dir> [clip ...]

Output frame (units: game units, axes of ps-engine-character: x right, y up,
-z forward, model origin at the feet, in place):
  p      pelvis position
  r      model-space rotation deltas (x, y, z, w) of pelvis, spine, chest, neck, head
  l      limbs [leg_l, leg_r, arm_l, arm_r]: end = ankle/wrist and mid = knee/elbow,
         relative to the hip/shoulder of the source skeleton and scaled to our
         bone lengths; rot = foot rotation / hand frame rotation
The engine re-solves the limbs with its own two-bone IK, so bone lengths and
hitbox proportions of the procedural rig are always respected.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

S = 39.3701  # m -> game units
# Blender (x left, y back, z up)  ->  rig (x right, y up, z back)
M = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))
MQ = M.to_quaternion()

# Clip name in the pack -> (id exported, looped, align gait)
CLIPS = {
    "Idle_Loop": ("idle", True, False),
    "Walk_Loop": ("walk", True, True),
    "Jog_Fwd_Loop": ("jog", True, True),
    "Crouch_Idle_Loop": ("crouch_idle", True, False),
    "Crouch_Fwd_Loop": ("crouch_walk", True, True),
    "Jump_Start": ("jump_start", False, False),
    "Jump_Loop": ("jump_loop", True, False),
    "Jump_Land": ("jump_land", False, False),
    "Hit_Chest": ("hit_chest", False, False),
    "Hit_Head": ("hit_head", False, False),
    "Death01": ("death", False, False),
    "Pistol_Idle_Loop": ("pistol_idle", True, False),
    "Pistol_Shoot": ("pistol_shoot", False, False),
    "Pistol_Reload": ("pistol_reload", False, False),
    "Sword_Idle": ("blade_idle", True, False),
    "Sword_Attack": ("blade_attack", False, False),
    "Interact": ("interact", False, False),
}
# Same clips under the names of the trimmed packs in assets/animations/.
CLIPS.update({
    "idle": CLIPS["Idle_Loop"],
    "walk_fwd": CLIPS["Walk_Loop"],
    "crouch_idle": CLIPS["Crouch_Idle_Loop"],
    "crouch_walk_fwd": CLIPS["Crouch_Fwd_Loop"],
    "jump_start": CLIPS["Jump_Start"],
    "jump_air": CLIPS["Jump_Loop"],
    "jump_land": CLIPS["Jump_Land"],
    "hit_chest": CLIPS["Hit_Chest"],
    "hit_head": CLIPS["Hit_Head"],
    "death": CLIPS["Death01"],
    "pistol_idle": CLIPS["Pistol_Idle_Loop"],
    "pistol_shoot": CLIPS["Pistol_Shoot"],
    "pistol_reload": CLIPS["Pistol_Reload"],
    "melee_idle": CLIPS["Sword_Idle"],
    "melee_attack": CLIPS["Sword_Attack"],
})

# our rig reference lengths (rig.rs BIND)
OUR_LEG = 31.6  # hip y 35 -> ankle y 3.4
OUR_ARM = 22.6
OUR_PELVIS_Y = 36.0


def vec(v):
    return M @ v * S


def quat_delta(pb, obj):
    w = obj.matrix_world @ pb.matrix
    rest = obj.matrix_world @ pb.bone.matrix_local
    d = w.to_quaternion() @ rest.to_quaternion().inverted()
    return MQ @ d @ MQ.inverted()


def q4(q):
    if q.w < 0:
        q = -q
    return [round(q.x, 4), round(q.y, 4), round(q.z, 4), round(q.w, 4)]


def v3(v):
    return [round(v.x, 3), round(v.y, 3), round(v.z, 3)]


def basis(d, s):
    d = d.normalized()
    s = (s - d * s.dot(d)).normalized()
    return Matrix((d, s, d.cross(s))).transposed()  # columns


def frame_rot(bd, bs, d, s):
    return (basis(d, s) @ basis(bd, bs).transposed()).to_quaternion().normalized()


# our rig: bind_dir / bind_side of the wrists (rig.rs)
BIND_DIR = Vector((0.2, -3.2, -0.2)).normalized()
SIDE = {"l": Vector((1, 0, 0)), "r": Vector((-1, 0, 0))}


def world_head(obj, pb):
    return obj.matrix_world @ pb.head


def sample_frame(obj, rest):
    pb = obj.pose.bones
    f = {}
    pelvis = vec(world_head(obj, pb["pelvis"]))
    f["p"] = [pelvis.x, pelvis.y * (OUR_PELVIS_Y / rest["pelvis_y"]), pelvis.z]
    f["r"] = [
        quat_delta(pb["pelvis"], obj),
        quat_delta(pb["spine_01"], obj),
        quat_delta(pb["spine_03"], obj),
        quat_delta(pb["neck_01"], obj),
        quat_delta(pb["Head"], obj),
    ]
    limbs = []
    for side, bs in (("l", "l"), ("r", "r")):
        hip = vec(world_head(obj, pb["thigh_" + bs]))
        knee = vec(world_head(obj, pb["calf_" + bs]))
        ank = vec(world_head(obj, pb["foot_" + bs]))
        k = OUR_LEG / rest["leg"]
        limbs.append(((ank - hip) * k, (knee - hip) * k, quat_delta(pb["foot_" + bs], obj)))
    for side in ("l", "r"):
        sh = vec(world_head(obj, pb["upperarm_" + side]))
        el = vec(world_head(obj, pb["lowerarm_" + side]))
        wr = vec(world_head(obj, pb["hand_" + side]))
        k = OUR_ARM / rest["arm"]
        d = vec(world_head(obj, pb["middle_01_" + side])) - wr
        dw = quat_delta(pb["hand_" + side], obj)
        palm = MQ @ Vector((0, 0, -1))  # rest palm: down (T-pose), rig axes
        palm = dw @ palm
        rot = frame_rot(BIND_DIR, SIDE[side], d, palm)
        limbs.append(((wr - sh) * k, (el - sh) * k, rot))
    f["l"] = limbs
    f["foot_w"] = [vec(world_head(obj, pb["foot_l"])), vec(world_head(obj, pb["foot_r"]))]
    return f


def rest_info(obj):
    b = obj.data.bones
    h = lambda n: vec(obj.matrix_world @ b[n].head_local)
    return {
        "pelvis_y": h("pelvis").y,
        "leg": (h("thigh_l") - h("foot_l")).length,
        "arm": (h("upperarm_l") - h("hand_l")).length,
        "ankle_y": h("foot_l").y,
    }


def process(obj, action, name, looped, align, rest):
    obj.animation_data.action = action
    a, b = int(action.frame_range[0]), int(action.frame_range[1])
    sc = bpy.context.scene
    frames = []
    for fr in range(a, b + 1):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        frames.append(sample_frame(obj, rest))
    fps = sc.render.fps
    if looped and len(frames) > 2:
        first, last = frames[0]["p"], frames[-1]["p"]
        if abs(first[1] - last[1]) < 0.05 and abs(first[0] - last[0]) < 0.05:
            frames.pop()
    n = len(frames)
    # in place: centre the pelvis on the model origin
    if looped:
        cx = sum(f["p"][0] for f in frames) / n
        cz = sum(f["p"][2] for f in frames) / n
    else:
        cx, cz = frames[0]["p"][0], frames[0]["p"][2]
    for f in frames:
        f["p"][0] -= cx
        f["p"][2] -= cz
    speed = 0.0
    shift = 0
    if align and n > 6:
        # Left foot (rig side: -x) forward-most frame becomes phase 0.
        zs = [f["foot_w"][0].z for f in frames]
        # relative to the pelvis, forward = -z
        rel = [zs[i] - (frames[i]["p"][2]) for i in range(n)]
        shift = min(range(n), key=lambda i: rel[i])
        frames = frames[shift:] + frames[:shift]
        # Nominal ground speed: while a foot is planted it moves backwards,
        # relative to the pelvis, at the body speed.
        vs = []
        for sd in (0, 1):
            ys = [f["foot_w"][sd].y for f in frames]
            thr = min(ys) + 1.2
            for i in range(n):
                j = (i + 1) % n
                if ys[i] <= thr and ys[j] <= thr:
                    zi = frames[i]["foot_w"][sd].z - frames[i]["p"][2]
                    zj = frames[j]["foot_w"][sd].z - frames[j]["p"][2]
                    vs.append((zj - zi) * fps)
        vs.sort()
        speed = max(0.0, vs[len(vs) // 2]) if vs else 0.0
    # lowest ankle (hip is 1 u under the pelvis in our rig), for ground contact
    ground = min(f["p"][1] - 1.0 + min(f["l"][0][0].y, f["l"][1][0].y) for f in frames)
    out = []
    for f in frames:
        out.append({
            "p": v3(Vector(f["p"])),
            "r": [q4(q) for q in f["r"]],
            "l": [{"end": v3(e), "mid": v3(m), "rot": q4(r)} for e, m, r in f["l"]],
        })
    return {"name": name, "fps": float(fps), "looped": looped, "speed": round(speed, 1), "ground": round(ground, 2), "frames": out, "shift": shift}


def ron_clip(c):
    def a(xs):
        return "(" + ",".join(f"{x:g}" for x in xs) + ")"

    lines = [f'(name:"{c["name"]}",fps:{c["fps"]:g},looped:{str(c["looped"]).lower()},speed:{c["speed"]:g},ground:{c["ground"]:g},frames:[']
    for f in c["frames"]:
        l = ",".join(f"(end:{a(x['end'])},mid:{a(x['mid'])},rot:{a(x['rot'])})" for x in f["l"])
        r = ",".join(a(x) for x in f["r"])
        # fixed-size arrays are tuples in RON
        lines.append(f"(p:{a(f['p'])},r:({r}),l:({l})),")
    lines.append("])")
    return "\n".join(lines) + "\n"


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, outdir = argv[0], argv[1]
    only = set(argv[2:])
    os.makedirs(outdir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps = 30  # the pack is authored at 30 fps
    bpy.ops.import_scene.gltf(filepath=src)
    obj = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bpy.context.view_layer.objects.active = obj
    rest = rest_info(obj)
    # Packs re-exported at another scale (assets/animations/ are in game
    # units): rescale so the pelvis rests at our height, positions included.
    global S
    S *= OUR_PELVIS_Y / rest["pelvis_y"]
    rest = rest_info(obj)
    print("REST", rest)
    for action in list(bpy.data.actions):
        base = action.name.replace("_Armature", "")
        if base not in CLIPS or (only and base not in only):
            continue
        name, looped, align = CLIPS[base]
        c = process(obj, action, name, looped, align, rest)
        with open(os.path.join(outdir, name + ".ron"), "w") as fh:
            fh.write(ron_clip(c))
        with open(os.path.join(outdir, name + ".json"), "w") as fh:
            json.dump(c, fh)
        print("CLIP", name, len(c["frames"]), "fps", c["fps"], "speed", c["speed"], "shift", c["shift"])


main()
