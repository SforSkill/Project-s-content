# Prélude commun des props de Kovna (travaux `model` de Creative Factory, variables `cf`, `bpy`).
# Dimensions en unités de jeu (1 u = 2,54 cm). Blender : Z vers le haut ; la façade (game +Z) regarde -Y.
# Le worker recentre le pivot au centre-bas et exporte `game.glb` en unités de jeu.
import math

import bmesh
import bpy

U = 0.0254
WS = "C:/Users/Lucas/CreativeFactory/workspace/project-s"
# Matériaux MaterialCraft de Kovna (versions v001) et taille d'une tuile en mètres.
_MATS = {  # clé : (slug Factory, nom, tuile en mètres, rugosité, métal)
    "beton": ("kv-beton-clair", "kv_beton_clair", 2.0, 0.9, 0.0),
    "brique": ("kv-brique", "kv_brique", 1.2, 0.9, 0.0),
    "acier": ("kv-acier-bleu", "kv_acier_bleu", 1.5, 0.6, 0.6),
    "rouille": ("kv-rouille", "kv_rouille", 1.5, 0.85, 0.3),
    "olive": ("kv-olive-peint", "kv_olive_peint", 1.2, 0.7, 0.2),
    "bois": ("kv-bois", "kv_bois", 0.8, 0.85, 0.0),
}
_cache = {}


def M(key):
    """Matériau PBR de Kovna (basecolor, normal, roughness, metallic) ou couleur unie `#RRGGBB`."""
    if key in _cache:
        return _cache[key]
    if key.startswith("#"):
        m = cf.mat("peint_" + key[1:], key, roughness=0.6)
    else:
        # basecolor + normal seulement, en JPEG dans le GLB (poids du dépôt) ; rugosité et métal constants.
        slug, name, tile, rough, metal = _MATS[key]
        d = f"{WS}/{slug}/v001/cartes/{name}_"
        m = cf.pbr(name, {"basecolor": d + "basecolor.png", "normal": d + "normal.png"})
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["Metallic"].default_value = metal
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                n.image.file_format = "JPEG"
    m["kv_tile"] = _MATS[key][2] if key in _MATS else 1.0
    _cache[key] = m
    return m


def B(name, sx, sy, sz, cx, cy, z0, mat, rot=(0, 0, 0)):
    """Boîte de sx × sy × sz u, centrée en (cx, cy), base à z0."""
    return cf.box(name, (sx * U, sy * U, sz * U), (cx * U, cy * U, (z0 + sz / 2) * U), M(mat), rot=rot)


def C(name, r, h, cx, cy, z0, mat, sides=20, r2=None, rot=(0, 0, 0)):
    """Cylindre vertical de rayon r et hauteur h (u), base à z0."""
    return cf.cylinder(name, r * U, h * U, (cx * U, cy * U, (z0 + h / 2) * U), M(mat), sides=sides,
                       radius2=None if r2 is None else r2 * U, rot=rot)


def H(name, r, length, cx, cy, cz, mat, axis="x", sides=12):
    """Cylindre horizontal (tuyau) de rayon r, long de `length`, axe x ou y, centré en (cx, cy, cz)."""
    rot = (0, 90, 0) if axis == "x" else (90, 0, 0)
    return cf.cylinder(name, r * U, length * U, (cx * U, cy * U, cz * U), M(mat), sides=sides, rot=rot)


def T(name, text, size, cx, cy, z, mat, depth=1.0):
    """Lettres en relief sur une façade -Y (taille de capitale ≈ size u)."""
    bpy.ops.object.text_add(location=(cx * U, cy * U, z * U), rotation=(math.radians(90), 0, 0))
    o = bpy.context.object
    o.name = name
    o.data.body = text
    o.data.size = size * U * 1.38
    o.data.extrude = depth * U / 2
    o.data.align_x, o.data.align_y = "CENTER", "CENTER"
    bpy.ops.object.convert(target="MESH")
    o.data.materials.clear()
    o.data.materials.append(M(mat))
    return o


def finish(name):
    """UV cubiques à densité constante par matériau, modificateurs appliqués, un seul objet."""
    bpy.context.view_layer.update()
    objs = [o for o in cf.meshes() if not o.get("cf_tool")]
    for o in objs:
        tile = o.data.materials[0].get("kv_tile", 1.0) if o.data.materials else 1.0
        cf.uv_box(o, tile)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    me = o.data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(me)
    bm.free()
    return o
