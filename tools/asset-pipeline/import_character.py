"""Personnages et animations Quaternius -> GLB en unités de jeu (Blender 4.2, headless).

    blender -b --python import_character.py -- jobs.json

jobs.json : liste de
  {"kind": "character", "src": "x.gltf", "dst": "assets/characters/x.glb", "scale": 39.37, "max_tex": 1024,
   "drop_images": ["T_Hair"]}
  {"kind": "animations", "src": "UAL1_Standard.glb", "dst": "assets/animations/x.glb", "scale": 39.37,
   "clips": {"Idle_Loop": "idle", ...}}
Le squelette (65 os, noms Quaternius) est identique dans les deux types : les clips s'appliquent aux personnages
par nom d'os. L'échelle est appliquée aux os et aux courbes de translation (pas de scale sur le noeud).
Écrit `<dst>.json` : taille, triangles, os, clips (nom, durée, nombre d'images).
"""
import json
import os
import sys

import bpy
from mathutils import Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def scale_scene(scale):
    """Échelle monde `scale` sur meshes + armature (on détache les meshes, on applique, on rattache), puis translations."""
    arm = next(o for o in bpy.context.scene.objects if o.type == "ARMATURE")
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    if meshes:
        bpy.context.view_layer.objects.active = meshes[0]
        bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    for group in [g for g in (meshes, [arm]) if g]:
        bpy.ops.object.select_all(action="DESELECT")
        for o in group:
            o.scale = (o.scale[0] * scale, o.scale[1] * scale, o.scale[2] * scale)
            o.location = (o.location[0] * scale, o.location[1] * scale, o.location[2] * scale)
            o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    if meshes:
        bpy.ops.object.parent_set(type="OBJECT", keep_transform=True)
    for act in bpy.data.actions:
        for fc in act.fcurves:
            if fc.data_path.endswith(".location"):
                for kp in fc.keyframe_points:
                    kp.co[1] *= scale
                    kp.handle_left[1] *= scale
                    kp.handle_right[1] *= scale
                fc.update()
    return arm


def clamp_textures(max_tex, drop=()):
    for img in list(bpy.data.images):
        if any(d in img.name for d in drop):
            continue
        if img.size[0] > max_tex or img.size[1] > max_tex:
            k = max_tex / max(img.size)
            img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k)))
        try:
            img.pack()
        except RuntimeError:  # image absente du disque : l'export l'ignorera
            pass


def export(path, animations):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path,
        export_format="GLB",
        export_yup=True,
        export_apply=False,
        export_image_format="AUTO",
        export_cameras=False,
        export_lights=False,
        export_animations=animations,
        export_animation_mode="ACTIONS" if animations else "ACTIVE_ACTIONS",
        export_force_sampling=True,
        export_optimize_animation_size=False,
        export_skins=True,
    )


def character(job):
    reset()
    bpy.ops.import_scene.gltf(filepath=job["src"])
    for o in list(bpy.context.scene.objects):  # maillages auxiliaires non skinnés (ex. « Icosphere » du pack)
        if o.type == "MESH" and not any(m.type == "ARMATURE" for m in o.modifiers):
            bpy.data.objects.remove(o, do_unlink=True)
    arm = scale_scene(float(job["scale"]))
    for act in list(bpy.data.actions):
        bpy.data.actions.remove(act)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    tris = 0
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in meshes:
        o.data.calc_loop_triangles()
        tris += len(o.data.loop_triangles)
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    clamp_textures(int(job.get("max_tex", 1024)))
    export(job["dst"], False)
    meta = {
        "size": [round(mx.x - mn.x, 2), round(mx.z - mn.z, 2), round(mx.y - mn.y, 2)],
        "tris": tris,
        "bones": len(arm.data.bones),
        "meshes": [o.name for o in meshes],
        "feet_y": round(mn.z, 3),
    }
    json.dump(meta, open(job["dst"] + ".json", "w"))
    return meta


def animations(job):
    reset()
    bpy.ops.import_scene.gltf(filepath=job["src"])
    for o in list(bpy.context.scene.objects):
        if o.type == "MESH":
            bpy.data.objects.remove(o, do_unlink=True)
    for im in list(bpy.data.images):
        bpy.data.images.remove(im)
    arm = scale_scene(float(job["scale"]))
    keep = job["clips"]
    # Blender 4.2 suffixe les actions importées par le nom de l'armature (`Idle_Loop_Armature`).
    by_src = {}
    for act in bpy.data.actions:
        base = act.name[: -len("_" + arm.name)] if act.name.endswith("_" + arm.name) else act.name
        by_src[base] = act
    missing = [k for k in keep if k not in by_src]
    if missing:
        raise RuntimeError(f"clips absents : {missing}")
    wanted = {by_src[k].name for k in keep}
    for act in list(bpy.data.actions):
        if act.name not in wanted:
            bpy.data.actions.remove(act)
    clips = []
    for old, new in keep.items():
        act = by_src[old]
        act.name = new
        act.use_fake_user = True
        clips.append({"name": new, "source": old, "frames": [round(act.frame_range[0]), round(act.frame_range[1])],
                      "seconds": round((act.frame_range[1] - act.frame_range[0]) / bpy.context.scene.render.fps, 3)})
    if arm.animation_data:  # l'import crée des pistes NLA aux noms d'origine : on les retire, seules les actions sont exportées
        arm.animation_data.action = None
        for tr in list(arm.animation_data.nla_tracks):
            arm.animation_data.nla_tracks.remove(tr)
    export(job["dst"], True)
    meta = {"bones": len(arm.data.bones), "clips": clips, "fps": bpy.context.scene.render.fps}
    json.dump(meta, open(job["dst"] + ".json", "w"))
    return meta


def main():
    jobs = json.load(open(sys.argv[sys.argv.index("--") + 1]))
    for job in jobs:
        try:
            meta = character(job) if job["kind"] == "character" else animations(job)
            print("OK", job["dst"], json.dumps(meta)[:300])
        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"ERREUR {job['src']}: {e}")


main()
