"""Normalise des modèles 3D en GLB aux unités de jeu (Blender 4.2, headless).

    blender -b --python import_normalize.py -- jobs.json

jobs.json : liste d'objets
    {"src": "chemin.glb|gltf|fbx|obj", "dst": "assets/.../nom.glb",
     "scale": 39.37, "yaw": 0, "max_tex": 512}
`scale` = facteur source -> unités de jeu (1 m = 39.37 u ; Kenney : 1 unité = 1 m).
`yaw` = rotation autour de Y (degrés) pour orienter la façade vers +Z.
Écrit à côté de chaque GLB un `<dst>.json` {"size": [x,y,z], "tris": n}.
Le pivot est au centre bas (x,z centrés, y=0 au sol).
"""
import json
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def import_any(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        raise ValueError(f"format non géré : {path}")


def merge_materials(obj):
    """Fusionne les slots dont le nom ne diffère que par le suffixe .001 ; retire les slots inutilisés."""
    base = {}
    for slot in obj.material_slots:
        m = slot.material
        if m is None:
            continue
        key = re.sub(r"\.\d{3}$", "", m.name)
        if key in base:
            slot.material = base[key]
        else:
            base[key] = m
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.material_slot_remove_unused()


def clamp_textures(max_tex):
    for img in bpy.data.images:
        if img.size[0] > max_tex or img.size[1] > max_tex:
            k = max_tex / max(img.size)
            img.scale(max(1, int(img.size[0] * k)), max(1, int(img.size[1] * k)))


def process(job):
    reset()
    import_any(job["src"])
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        raise RuntimeError("aucun mesh : " + job["src"])
    for o in bpy.context.scene.objects:  # on détache les parents en gardant le monde
        o.select_set(False)
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    for o in list(bpy.context.scene.objects):
        if o is not obj:
            bpy.data.objects.remove(o, do_unlink=True)

    # Échelle + orientation (Blender est Z-up : le yaw glTF autour de Y = rotation autour de Z).
    s = float(job.get("scale", 39.37))
    obj.matrix_world = (
        Matrix.Rotation(math.radians(job.get("yaw", 0)), 4, "Z") @ Matrix.Scale(s, 4)
    )
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    # Nettoyage trivial : sommets doublons, géométrie libre, faces dégénérées.
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.01)
    bmesh.ops.dissolve_degenerate(bm, dist=0.01, edges=bm.edges)
    seen, dup = set(), []
    for f in bm.faces:  # faces strictement dupliquées (même ensemble de sommets)
        k = frozenset(v.index for v in f.verts)
        if k in seen:
            dup.append(f)
        seen.add(k)
    bmesh.ops.delete(bm, geom=dup, context="FACES")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()

    # Pivot centre-bas.
    corners = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    mx = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    obj.data.transform(Matrix.Translation(Vector((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z))))
    obj.location = (0, 0, 0)

    merge_materials(obj)
    clamp_textures(int(job.get("max_tex", 512)))
    obj.data.calc_loop_triangles()
    tris = len(obj.data.loop_triangles)
    size = [round(mx.x - mn.x, 2), round(mx.z - mn.z, 2), round(mx.y - mn.y, 2)]  # glTF : x, y(haut), z

    os.makedirs(os.path.dirname(os.path.abspath(job["dst"])), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=job["dst"],
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_image_format="AUTO",
        export_materials="EXPORT",
        export_cameras=False,
        export_lights=False,
    )
    with open(job["dst"] + ".json", "w") as f:
        json.dump({"size": size, "tris": tris}, f)
    return size, tris


def main():
    jobs = json.load(open(sys.argv[sys.argv.index("--") + 1]))
    for job in jobs:
        try:
            size, tris = process(job)
            print(f"OK {job['dst']} size={size} tris={tris}")
        except Exception as e:  # on continue le lot
            print(f"ERREUR {job['src']}: {e}")


main()
