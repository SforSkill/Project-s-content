# Humanoïde liquide facetté pour Project S, dérivé de Quaternius UBC « Superhero Male » (CC0).
# Le squelette (65 os UAL) et la pose de liaison restent ceux de l'original : les clips UAL
# existants s'appliquent sans reciblage. Unités du jeu (1 u = 1 pouce), Z vers le haut, face vers -Y.
# Script de travail `model` de la Creative Factory (Project-s-studio, docs/travaux.md : variables cf, bpy, np,
# params) : script_file=<ce fichier>, source_glb=assets/characters/ubc_superhero_male.glb, facet_ratio=0.5.
# Sortie : model.glb -> assets/characters/liquid_male.glb, puis
# `python3 tools/asset-pipeline/build_catalog.py . tools/asset-pipeline/selection.json --characters-only`.
# Garde-fou hitbox : échec si la silhouette s'écarte de plus de 3 u de l'original (v007 : +1,22 / -0,93 u).
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

P = params
SRC = P["source_glb"]
RATIO = float(P.get("facet_ratio", 0.22))
TEX = int(P.get("tex_size", 1024))
SEED = int(P.get("seed", 7))
TEAM = P.get("team_color", "#F0612A")
rng = random.Random(SEED)

cf.stage("import du personnage source", 0.02)
bpy.ops.import_scene.gltf(filepath=SRC, disable_bone_shape=True)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
body = max((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: len(o.data.vertices))
for o in [o for o in bpy.data.objects if o.type == "MESH" and o is not body]:
    bpy.data.objects.remove(o)  # sourcils, yeux : visage lisse, lecture de la tête par la silhouette
body.name = "LiquidBody"

# Le visage UBC est une coque à part (coutures dédoublées, orbites et bouche ouvertes) : souder et
# boucher avant toute fonte, sinon le lissage la décolle du crâne.
bm = bmesh.new()
bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.03)
dl = bm.verts.layers.deform.active
hgi = body.vertex_groups["Head"].index
holes = [e for e in bm.edges if e.is_boundary and all(v[dl].get(hgi, 0.0) > 0.3 for v in e.verts)]
if holes:
    bmesh.ops.holes_fill(bm, edges=holes, sides=64)
bm.to_mesh(body.data)
bm.free()

# Copie de référence (surface d'origine) pour mesurer l'écart à la silhouette validée.
ref = body.copy()
ref.data = body.data.copy()
ref.modifiers.clear()
bpy.context.scene.collection.objects.link(ref)
ref.parent = None
ref["cf_tool"] = 1
bm = bmesh.new()
bm.from_mesh(ref.data)
bmesh.ops.triangulate(bm, faces=bm.faces)
REF = BVHTree.FromBMesh(bm)
bm.free()
KD = KDTree(len(body.data.vertices))
for v in body.data.vertices:
    KD.insert(v.co, v.index)
KD.balance()
REF_W = [[(body.vertex_groups[g.group].name, g.weight) for g in v.groups if g.weight > 0] for v in body.data.vertices]

# ------------------------------------------------------------------ facettes
cf.stage("facettes", 0.08)
HAND = ("hand", "index", "middle", "pinky", "ring", "thumb")
# Poids 1 = réductible, 0 = conservé : les mains gardent leurs doigts (prise d'arme lisible).
# Attention : inverser un groupe « mains » ne donne pas le même résultat et effondre le corps.
keep = body.vertex_groups.new(name="cf_keep")
hand_idx = {g.index for g in body.vertex_groups if any(k in g.name for k in HAND)}
for v in body.data.vertices:
    keep.add([v.index], max(0.0, 1.0 - min(1.0, sum(g.weight for g in v.groups if g.group in hand_idx))), "REPLACE")
cf.act(body)
m = body.modifiers.new("Facettes", "DECIMATE")
m.ratio = RATIO
m.vertex_group = keep.name
m.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier=m.name)
body.vertex_groups.remove(body.vertex_groups["cf_keep"])

# Visage et orteils fondus : tête lisse de mannequin (références 1, 2, 5), pieds en moufle liquide.
cf.stage("fonte du visage et des pieds", 0.12)
MELT = {"Head": 1.0, "ball_l": 0.8, "ball_r": 0.8, "foot_l": 0.35, "foot_r": 0.35}
gi = {body.vertex_groups[n].index: f for n, f in MELT.items() if n in body.vertex_groups}
bm = bmesh.new()
bm.from_mesh(body.data)
dl = bm.verts.layers.deform.active
fac = [min(1.0, sum(v[dl].get(g, 0.0) * f for g, f in gi.items())) for v in bm.verts]
for _ in range(int(P.get("melt_iterations", 28))):
    new = []
    for v, f in zip(bm.verts, fac):
        if f <= 0 or not v.link_edges or v.is_boundary:
            new.append(None)
            continue
        avg = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
        new.append(v.co.lerp(avg, 0.5 * f))
    for v, c in zip(bm.verts, new):
        if c is not None:
            v.co = c
# Gonflement léger pour compenser le retrait du lissage des pieds.
bm.normal_update()
for v, f in zip(bm.verts, fac):
    if f > 0:
        v.co += v.normal * 0.35 * f

# Tête de mannequin : projection sur un ovoïde aux dimensions de la tête d'origine (menton 61,9 u,
# sommet 71,3 u, largeur ±3,6, profondeur -4,5…4,2). Lisser la tête la tassait (v006 : 69 u, retrait
# 2,4 u) et décalait la cible visible de la hitbox de tête.
HC = Vector(P.get("head_center", (0.0, -0.15, 66.6)))
HA = Vector(P.get("head_axes", (3.55, 4.35, 4.7)))
hw = [v[dl].get(hgi, 0.0) if v.co.z > 61.0 else 0.0 for v in bm.verts]
for v, f in zip(bm.verts, hw):
    if f <= 0:
        continue
    d = v.co - HC
    s = math.sqrt((d.x / HA.x) ** 2 + (d.y / HA.y) ** 2 + (d.z / HA.z) ** 2)
    if s > 1e-4:
        v.co = v.co.lerp(HC + d / s, min(1.0, f) ** 0.7)
# Raccord cou / crâne : lissage limité à la zone de transition des poids.
for _ in range(4):
    new = []
    for v, f in zip(bm.verts, hw):
        t = 4 * f * (1 - f)
        if t <= 0.02 or v.is_boundary:
            new.append(None)
            continue
        avg = sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges)
        new.append(v.co.lerp(avg, 0.4 * t))
    for v, c in zip(bm.verts, new):
        if c is not None:
            v.co = c
bm.to_mesh(body.data)
bm.free()


# ------------------------------------------------------------------ liquide
def weights_at(p):
    """Poids de peau du sommet d'origine le plus proche : l'élément suit l'os du corps."""
    _, i, _ = KD.find(p)
    return REF_W[i]


_SURF = []


def surf(p):
    """Point et normale sur la surface finale (après facettes et fonte) : les coulures y adhèrent."""
    if not _SURF:
        b = bmesh.new()
        b.from_mesh(body.data)
        bmesh.ops.triangulate(b, faces=b.faces)
        _SURF.append(BVHTree.FromBMesh(b))
        b.free()
    loc, nor, _, _ = _SURF[0].find_nearest(p)
    return loc, nor


extra = bmesh.new()
skin = []  # poids par sommet ajouté, dans l'ordre de création


def vert(co, w):
    v = extra.verts.new(co)
    skin.append(w)
    return v


def tube(rings, sides=6):
    """Anneaux (centre, axe local x, axe local y, rayon) reliés, pointe finale fermée."""
    loops = []
    for c, ax, ay, r, w in rings:
        if r <= 1e-4:
            loops.append([vert(c, w)])
            continue
        loops.append([vert(c + (ax * math.cos(a) + ay * math.sin(a)) * r, w) for a in (2 * math.pi * k / sides for k in range(sides))])
    for a, b in zip(loops, loops[1:]):
        if len(b) == 1:
            for k in range(len(a)):
                extra.faces.new((a[k], a[(k + 1) % len(a)], b[0]))
        elif len(a) == 1:
            for k in range(len(b)):
                extra.faces.new((a[0], b[(k + 1) % len(b)], b[k]))
        else:
            n = len(a)
            for k in range(n):
                extra.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    if len(loops[0]) > 2:
        extra.faces.new(list(reversed(loops[0])))


def run(start, length, width, depth=0.4, steps=8):
    """Coulure plaquée sur la surface : descend selon -Z en suivant le corps, s'achève en goutte."""
    width *= float(P.get("run_scale", 1.4))
    p = Vector(start)
    rings = []
    for i in range(steps + 1):
        t = i / steps
        loc, nor = surf(p)
        down = (Vector((0, 0, -1)) - nor * nor.dot(Vector((0, 0, -1))))
        down = down.normalized() if down.length > 1e-3 else Vector((0, 0, -1))
        side = nor.cross(down).normalized()
        bulb = math.exp(-((t - 0.86) / 0.1) ** 2)
        grow = min(1.0, t / 0.25) ** 0.7  # la coulure sort de la peau au lieu d'y être collée
        r = width * (0.25 + 0.45 * grow + 0.6 * bulb)
        if i == steps:
            r = 0.0
        c = loc + nor * (depth * (0.1 + 0.35 * grow + 0.6 * bulb) - 0.12)
        rings.append((c, side, nor * 0.5, r, weights_at(loc)))  # section aplatie contre la peau
        p = loc + down * (length / steps)
    tube(rings)


def hang(start, length, radius):
    """Goutte pendante sous un relief (menton, coude) : col, bulbe, pointe."""
    loc, nor = surf(Vector(start))
    w = weights_at(loc)
    X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
    top = loc + Z * 0.25
    rings = [
        (top, X, Y, radius * 1.15, w),
        (top - Z * length * 0.35, X, Y, radius * 0.55, w),
        (top - Z * length * 0.62, X, Y, radius * 0.95, w),
        (top - Z * length * 0.85, X, Y, radius * 0.7, w),
        (top - Z * length, X, Y, 0.0, w),
    ]
    tube(rings)


def bead(start, radius):
    """Perle posée sur la peau, à moitié enfoncée."""
    loc, nor = surf(Vector(start))
    w = weights_at(loc)
    b = bmesh.ops.create_icosphere(extra, subdivisions=1, radius=radius)
    for v in b["verts"]:
        v.co = loc + nor * (radius * 0.35) + v.co
        skin.append(w)


def jrun(st, ln, wd):
    """Coulure irrégulière : position, longueur et largeur tirées au hasard, certaines absentes."""
    if rng.random() < 0.25:
        return
    run((st[0] + rng.uniform(-0.8, 0.8), st[1], st[2] + rng.uniform(-1.5, 1.5)), ln * rng.uniform(0.6, 1.25), wd * rng.uniform(0.8, 1.2))


cf.stage("coulures et gouttes", 0.2)
for s in (-1, 1):
    jrun((s * 3.2, -6.0, 56.5), 7.5, 0.55)  # pectoraux
    jrun((s * 6.5, -4.5, 55.0), 5.0, 0.45)
    jrun((s * 1.6, -5.5, 47.0), 4.5, 0.4)  # ventre
    jrun((s * 7.5, 4.5, 56.0), 8.0, 0.55)  # omoplates
    jrun((s * 3.0, 5.0, 46.0), 5.5, 0.45)  # reins
    jrun((s * 6.8, -2.0, 33.0), 7.0, 0.5)  # cuisses avant
    jrun((s * 7.4, 1.5, 28.0), 6.0, 0.45)  # cuisses côté
    jrun((s * 4.5, 4.4, 16.0), 7.5, 0.5)  # mollets
    jrun((s * 5.8, -3.0, 12.0), 6.5, 0.4)  # tibias
    jrun((s * 9.5, 0.0, 59.5), 3.0, 0.45)  # haut d'épaule
    hang((s * 18.6, 3.4, 55.5), 1.8, 0.42)  # coudes (sous le bras en T)
    hang((s * 26.5, 2.6, 55.8), 1.3, 0.32)  # poignets
    for _ in range(9):
        z = rng.uniform(14, 57)
        bead((s * rng.uniform(2.5, 8.5), rng.choice((-7.0, 7.0)), z), rng.uniform(0.25, 0.45))
hang((0.0, -4.4, 61.2), 2.2, 0.55)  # menton
run((0.0, -5.0, 69.0), 5.0, 0.5)  # front, coule sur le visage lisse

bmesh.ops.recalc_face_normals(extra, faces=extra.faces)
me = bpy.data.meshes.new("Liquide")
extra.to_mesh(me)
extra.free()
drops = bpy.data.objects.new("Liquide", me)
bpy.context.scene.collection.objects.link(drops)
for i, ws in enumerate(skin):
    for name, wt in ws:
        g = drops.vertex_groups.get(name) or drops.vertex_groups.new(name=name)
        g.add([i], wt, "REPLACE")
drops.parent = arm
mod = drops.modifiers.new("Armature", "ARMATURE")
mod.object = arm
bpy.ops.object.select_all(action="DESELECT")
drops.select_set(True)
body.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
# Ombrage lissé (surface liquide) mais arêtes vives au-delà de 38° (angles francs du profil).
for p in body.data.polygons:
    p.use_smooth = True
cf.act(body)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38), keep_sharp_edges=True)
bpy.ops.object.select_all(action="DESELECT")

# ------------------------------------------------------------------ matière
cf.stage("dépliage UV", 0.3)
while body.data.uv_layers:
    body.data.uv_layers.remove(body.data.uv_layers[0])
cf.uv(body, angle=60, margin=0.004)
body.data.materials.clear()


def node(nt, kind, loc, **kw):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in kw.items():
        setattr(n, k, v)
    return n


proc = bpy.data.materials.new("Proc")
proc.use_nodes = True
nt = proc.node_tree
nt.nodes.clear()
L = nt.links
tc = node(nt, "ShaderNodeTexCoord", (-1400, 0))
# Écoulement : coordonnées étirées vers le bas, déformées par un bruit lent.
mp = node(nt, "ShaderNodeMapping", (-1200, 0))
mp.inputs["Scale"].default_value = (0.11, 0.11, 0.035)
L.new(tc.outputs["Object"], mp.inputs["Vector"])
warp = node(nt, "ShaderNodeTexNoise", (-1000, -250))
warp.inputs["Scale"].default_value = 3.0
warp.inputs["Detail"].default_value = 3.0
add = node(nt, "ShaderNodeVectorMath", (-800, 0), operation="MULTIPLY_ADD")
add.inputs[1].default_value = (0.9, 0.9, 0.9)
L.new(mp.outputs["Vector"], warp.inputs["Vector"])
L.new(warp.outputs["Color"], add.inputs[0])
L.new(mp.outputs["Vector"], add.inputs[2])
# Volutes (référence 5) : bandes d'une onde déformée, sombres dans la masse.
wave = node(nt, "ShaderNodeTexWave", (-600, 200))
wave.wave_type = "RINGS"
wave.rings_direction = "SPHERICAL"
wave.inputs["Scale"].default_value = 1.2
wave.inputs["Distortion"].default_value = 6.0
wave.inputs["Detail"].default_value = 2.0
L.new(add.outputs["Vector"], wave.inputs["Vector"])
band = node(nt, "ShaderNodeMapRange", (-400, 200))
band.inputs["From Min"].default_value = 0.5
band.inputs["From Max"].default_value = 1.0
L.new(wave.outputs["Fac"], band.inputs["Value"])
# Ruissellement fin : stries verticales pour la rugosité et le relief.
streak_map = node(nt, "ShaderNodeMapping", (-1200, -500))
streak_map.inputs["Scale"].default_value = (0.9, 0.9, 0.06)
L.new(tc.outputs["Object"], streak_map.inputs["Vector"])
streak = node(nt, "ShaderNodeTexNoise", (-1000, -500))
streak.inputs["Scale"].default_value = 4.0
streak.inputs["Detail"].default_value = 6.0
streak.inputs["Roughness"].default_value = 0.6
L.new(streak_map.outputs["Vector"], streak.inputs["Vector"])
ripple = node(nt, "ShaderNodeTexVoronoi", (-1000, -800))
ripple.feature = "SMOOTH_F1"
ripple.inputs["Scale"].default_value = 0.55
L.new(tc.outputs["Object"], ripple.inputs["Vector"])
# Couleur : neutre (le jeu multiplie par la couleur d'équipe), volutes plus sombres.
col = node(nt, "ShaderNodeMix", (-150, 250), data_type="RGBA")
col.inputs["A"].default_value = (0.95, 0.95, 0.95, 1)
col.inputs["B"].default_value = (0.84, 0.84, 0.84, 1)
L.new(band.outputs["Result"], col.inputs["Factor"])
depth = node(nt, "ShaderNodeMix", (50, 250), data_type="RGBA", blend_type="MULTIPLY")
depth.inputs["Factor"].default_value = 0.05
L.new(col.outputs["Result"], depth.inputs["A"])
L.new(streak.outputs["Color"], depth.inputs["B"])
rough = node(nt, "ShaderNodeMapRange", (-150, -300))
rough.inputs["To Min"].default_value = 0.05
rough.inputs["To Max"].default_value = 0.24
L.new(streak.outputs["Fac"], rough.inputs["Value"])
hmix = node(nt, "ShaderNodeMath", (-400, -650), operation="MULTIPLY_ADD")
hmix.inputs[1].default_value = 0.6
L.new(streak.outputs["Fac"], hmix.inputs[0])
L.new(ripple.outputs["Distance"], hmix.inputs[2])
bump = node(nt, "ShaderNodeBump", (-150, -650))
bump.inputs["Strength"].default_value = 0.35
bump.inputs["Distance"].default_value = 0.15
L.new(hmix.outputs["Value"], bump.inputs["Height"])
bsdf = node(nt, "ShaderNodeBsdfPrincipled", (250, 0))
L.new(depth.outputs["Result"], bsdf.inputs["Base Color"])
L.new(rough.outputs["Result"], bsdf.inputs["Roughness"])
L.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
outn = node(nt, "ShaderNodeOutputMaterial", (500, 0))
L.new(bsdf.outputs["BSDF"], outn.inputs["Surface"])
body.data.materials.append(proc)

cf.stage("cuisson des textures", 0.4)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 8
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "CUDA"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    sc.cycles.device = "GPU"
except Exception:
    pass
sc.render.bake.margin = 6


def bake(kind, name, colorspace, **kw):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=False)
    img.colorspace_settings.name = colorspace
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    for n in nt.nodes:
        n.select = False
    t.select = True
    nt.nodes.active = t
    cf.act(body)
    bpy.ops.object.bake(type=kind, **kw)
    nt.nodes.remove(t)
    img.pack()
    return img


arm_mod = next(md for md in body.modifiers if md.type == "ARMATURE")
img_col = bake("DIFFUSE", "liquid_basecolor", "sRGB", pass_filter={"COLOR"})
# Occlusion cuite désactivée par défaut : sur ce maillage simplifié aux normales lissées, les rayons
# partent sous la surface et noircissent des facettes entières (taches en patchwork, v004-v005).
if P.get("bake_ao", False):
    sc.cycles.samples = 64
    if sc.world is None:
        sc.world = bpy.data.worlds.new("Monde")
    sc.world.light_settings.distance = 8.0  # unités du jeu : creux entre muscles, aisselles, entrejambe
    img_ao = bake("AO", "liquid_ao", "Non-Color")
    sc.cycles.samples = 8
    a = np.empty(TEX * TEX * 4, np.float32)
    o = np.empty(TEX * TEX * 4, np.float32)
    img_ao.pixels.foreach_get(a)
    img_col.pixels.foreach_get(o)
    o = o.reshape(-1, 4)
    o[:, :3] *= (0.62 + 0.38 * a.reshape(-1, 4)[:, :1])  # occlusion cuite : profondeur sans éclairage peint
    img_col.pixels.foreach_set(o.ravel())
    img_col.pack()
    bpy.data.images.remove(img_ao)
img_rgh = bake("ROUGHNESS", "liquid_roughness", "Non-Color")
img_nrm = bake("NORMAL", "liquid_normal", "Non-Color", normal_space="TANGENT")

cf.stage("matière finale", 0.55)
fin = bpy.data.materials.new("MI_Liquid_Team")
fin.use_nodes = True
ft = fin.node_tree
pb = ft.nodes["Principled BSDF"]
team = cf.srgb(TEAM)
tint = ft.nodes.new("ShaderNodeMix")
tint.data_type = "RGBA"
tint.blend_type = "MULTIPLY"
tint.inputs["Factor"].default_value = 1.0
tint.inputs["B"].default_value = (*team[:3], 1) if len(team) >= 3 else (1, 0.4, 0.2, 1)
tc_ = ft.nodes.new("ShaderNodeTexImage")
tc_.image = img_col
ft.links.new(tc_.outputs["Color"], tint.inputs["A"])
ft.links.new(tint.outputs["Result"], pb.inputs["Base Color"])
tr = ft.nodes.new("ShaderNodeTexImage")
tr.image = img_rgh
ft.links.new(tr.outputs["Color"], pb.inputs["Roughness"])
tn = ft.nodes.new("ShaderNodeTexImage")
tn.image = img_nrm
nm = ft.nodes.new("ShaderNodeNormalMap")
ft.links.new(tn.outputs["Color"], nm.inputs["Color"])
ft.links.new(nm.outputs["Normal"], pb.inputs["Normal"])
pb.inputs["Coat Weight"].default_value = 0.6
pb.inputs["Coat Roughness"].default_value = 0.05
pb.inputs["Specular IOR Level"].default_value = 0.6
body.data.materials.clear()
body.data.materials.append(fin)
bpy.data.materials.remove(proc)

# ------------------------------------------------------------------ contrôles
cf.stage("écart à la silhouette d'origine", 0.6)
dg = bpy.context.evaluated_depsgraph_get()
out_max = in_max = 0.0
far = 0
for v in body.data.vertices:
    loc, nor, _, d = REF.find_nearest(v.co)
    s = 1.0 if (v.co - loc).dot(nor) >= 0 else -1.0
    if s > 0:
        out_max = max(out_max, d)
    else:
        in_max = max(in_max, d)
    far += d > 1.5
unweighted = sum(1 for v in body.data.vertices if not any(g.weight > 0 for g in v.groups))
bpy.data.objects.remove(ref)
tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
print(f"CF_METRIC saillie_max_u={out_max:.2f} retrait_max_u={in_max:.2f} sommets_hors_1_5u={far} sans_poids={unweighted} triangles={tris}")
body["cf_silhouette"] = {"out_max_u": round(out_max, 2), "in_max_u": round(in_max, 2), "verts_beyond_1_5u": far, "unweighted": unweighted}
if unweighted:
    raise RuntimeError(f"{unweighted} sommet(s) sans poids de peau")
if out_max > 3.0:
    raise RuntimeError(f"saillie de {out_max:.2f} u hors de la silhouette validée (tolérance hitbox 3 u)")
