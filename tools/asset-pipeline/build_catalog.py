#!/usr/bin/env python3
"""Génère catalog/assets.toml et licenses/ASSET_SOURCES.toml (stdlib seulement).

    python3 build_catalog.py <racine Project-s-content> <selection.json>

Sans les archives (machine sans ~/assets-cache), la taille et les triangles sont lus dans le GLB,
catalog/characters.toml est conservé et les sources des packs sont reprises de licenses/ASSET_SOURCES.toml.

Pack « original » (créations SforSkill, Creative Factory) : {"original": true, "pkg": "kovna",
"license": "LicenseRef-Projet-S", "license_file": "LICENSE", "tool": "...", ...} ; pas d'archive, ids `<pkg>.<nom>`.

selection.json :
  {"packs": {"kenney-city-kit-industrial": {"name": "...", "author": "Kenney", "url": "...",
             "license": "CC0-1.0", "version": "...", "retrieved": "YYYY-MM-DD",
             "archive": "~/assets-cache/<pack>/<pack>.zip", "license_file": "…/License.txt",
             "scale": 39.37, "modifications": "..."}},
   "assets": [{"pack": "kenney-city-kit-industrial", "name": "container_red",
               "category": "industrial", "tactical": "cover", "phys_material": "metal_thick",
               "collision": null, "bullets": null, "walkable_top": null, "boxes": null}]}
Les champs null sont déduits. Les GLB et leur `.json` (AABB, tris) sont lus sous
assets/environment/<category>/<name>.glb ; les `.json` temporaires sont supprimés.

    python3 build_catalog.py <racine> <selection.json> --characters-only

Régénère seulement les [[character]] de catalog/characters.toml, sans archives ni `.json` :
mesures lues dans le GLB (personnage produit hors import, p. ex. dans la Creative Factory).
Les [[animation_set]] existants sont recopiés tels quels.
"""
import hashlib
import json
import os
import shutil
import struct
import sys
import tomllib
from datetime import date


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


def glb_info(path):
    """AABB (unités du fichier, Y vers le haut) et triangles d'un GLB, transformations des nœuds comprises."""
    with open(path, "rb") as f:
        data = f.read()
    magic, _, _ = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, f"{path}: pas un GLB"
    n, kind = struct.unpack_from("<II", data, 12)
    g = json.loads(data[20:20 + n])
    acc = g["accessors"]

    def mul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

    def local(nd):
        if "matrix" in nd:
            m = nd["matrix"]
            return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
        t = nd.get("translation", [0, 0, 0]); s = nd.get("scale", [1, 1, 1])
        x, y, z, w = nd.get("rotation", [0, 0, 0, 1])
        r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
             [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
             [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
        return [[r[i][0] * s[0], r[i][1] * s[1], r[i][2] * s[2], t[i]] for i in range(3)] + [[0, 0, 0, 1]]

    lo, hi, tris = [float("inf")] * 3, [float("-inf")] * 3, 0
    ident = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    roots = g["scenes"][g.get("scene", 0)]["nodes"]
    stack = [(i, ident) for i in roots]
    while stack:
        i, parent = stack.pop()
        nd = g["nodes"][i]
        m = mul(parent, local(nd))
        if "mesh" in nd:
            for p in g["meshes"][nd["mesh"]]["primitives"]:
                a = acc[p["attributes"]["POSITION"]]
                tris += (acc[p["indices"]]["count"] if "indices" in p else a["count"]) // 3
                mn, mx = a["min"], a["max"]
                for cx in (mn[0], mx[0]):
                    for cy in (mn[1], mx[1]):
                        for cz in (mn[2], mx[2]):
                            v = [m[r][0] * cx + m[r][1] * cy + m[r][2] * cz + m[r][3] for r in range(3)]
                            lo = [min(lo[k], v[k]) for k in range(3)]
                            hi = [max(hi[k], v[k]) for k in range(3)]
        stack += [(c, m) for c in nd.get("children", [])]
    return [hi[k] - lo[k] for k in range(3)], tris


def glb_meta(path):
    """Os, taille (AABB de bind, Y-up) et triangles lus dans l'en-tête JSON du GLB."""
    with open(path, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    d = json.loads(b[20:20 + n])
    lo, hi, tris = [1e9] * 3, [-1e9] * 3, 0
    for m in d["meshes"]:
        for p in m["primitives"]:
            a = d["accessors"][p["attributes"]["POSITION"]]
            lo = [min(x, y) for x, y in zip(lo, a["min"])]
            hi = [max(x, y) for x, y in zip(hi, a["max"])]
            tris += d["accessors"][p["indices"]]["count"] // 3
    return {"bones": len(d["skins"][0]["joints"]), "size": [h - l for l, h in zip(lo, hi)], "tris": tris}


def character_entry(root, c, meta):
    return ["[[character]]", f"id = {q(c['id'])}", f"path = {q(c['path'])}", f"source = {q(c['pack'])}",
            'skeleton = "quaternius-ual65"', f"bones = {meta['bones']}",
            f"size = {fl(meta['size'])}", f"tris = {meta['tris']}",
            f"sha256 = {q(sha256(os.path.join(root, c['path'])))}", ""]


CH_HEADER = "# Généré par build_catalog.py. Squelette commun `quaternius-ual65` (65 os) : un clip s'applique à tout personnage.\n"


def characters_only(root, sel):
    path = os.path.join(root, "catalog/characters.toml")
    old = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    # Blocs [[animation_set]] recopiés à l'identique (leurs clips viennent de l'import, pas du GLB).
    sets = ["[[animation_set]]" + blk.rstrip("\n") + "\n" for blk in old.split("[[animation_set]]")[1:]]
    ch = [CH_HEADER]
    for c in sel.get("characters", []):
        if c["kind"] == "character":
            ch += character_entry(root, c, glb_meta(os.path.join(root, c["path"])))
    ch += sets
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(ch))
    print(f"{sum(c['kind'] == 'character' for c in sel['characters'])} personnages, {len(sets)} jeux d'animations")


def name_of(a):
    return a["file"].replace("-", "_")


def guess_collision(a, size, tris):
    """Heuristique : décor fin/petit -> none, plein -> box, long et bas ou plat -> boxes/stairs."""
    x, y, z = size
    name = name_of(a).lower()
    if a.get("collision"):
        return a["collision"], a.get("boxes") or []
    if a.get("steps"):  # escalier/rampe : n marches disjointes, montée vers -Z (yaw 90 appliqué au GLB)
        n, (x, y, z) = a["steps"], size
        return "boxes", [[-x / 2, 0, z / 2 - (i + 1) * z / n, x / 2, (i + 1) * y / n, z / 2 - i * z / n] for i in range(n)]
    if a.get("boxes_k"):  # boîtes données en unités Kenney (repère du GLB source) -> unités de jeu
        return "boxes", [[c * a["scale"] for c in b] for b in a["boxes_k"]]
    if max(x, y, z) < 12 or min(x, z) < 3 and y < 40 or a["tactical"] == "decor" and min(x, y, z) < 6:
        return "none", []
    if "corner" in name or name.endswith("_l"):  # forme en L : deux boîtes (lame de 25 % de la largeur)
        tz = a["thick_k"] * a["scale"] if a.get("thick_k") else z * 0.25
        tx = a["thick_k"] * a["scale"] if a.get("thick_k") else x * 0.25
        return "boxes", [
            [-x / 2, 0, -z / 2, x / 2, y, -z / 2 + tz],
            [x / 2 - tx, 0, -z / 2, x / 2, y, z / 2],
        ]
    return "box", []


def q(s):
    return json.dumps(s, ensure_ascii=False)


def fl(v):
    return "[" + ", ".join(f"{round(n, 2):g}" for n in v) + "]"


def main():
    root, sel_path = sys.argv[1], sys.argv[2]
    sel = json.load(open(sel_path, encoding="utf-8"))
    if "--characters-only" in sys.argv[3:]:
        return characters_only(root, sel)
    out = [
        "# Généré par tools/asset-pipeline/build_catalog.py — ne pas éditer à la main.\n",
    ]
    used = set()
    for a in sel["assets"]:
        pack = sel["packs"][a["pack"]]
        rel = f"assets/environment/{a['category']}/{name_of(a)}.glb"
        glb = os.path.join(root, rel)
        side = glb + ".json"
        if os.path.isfile(side):
            meta = json.load(open(side, encoding="utf-8"))
            size, tris = meta["size"], meta["tris"]
        else:
            size, tris = glb_info(glb)
        coll, boxes = guess_collision(a, size, tris)
        tactical = a["tactical"]
        bullets = a["bullets"] if a.get("bullets") is not None else coll != "none"
        walk = a["walkable_top"] if a.get("walkable_top") is not None else (
            coll in ("box", "boxes") and tactical in ("cover", "floor", "stairs") and size[1] <= 130
        )
        used.add(a["pack"])
        out.append("[[asset]]")
        prefix = pack["pkg"] if pack.get("original") else "kenney." + pack["pkg"]
        out.append(f"id = {q(prefix + '.' + name_of(a))}")
        out.append(f"path = {q(rel)}")
        out.append(f"category = {q('environment/' + a['category'])}")
        out.append(f"source = {q(a['pack'])}")
        out.append(f"size = {fl(size)}")
        out.append(f"collision = {q(coll)}")
        out.append("boxes = [" + ", ".join(fl(b) for b in boxes) + "]")
        out.append(f"phys_material = {q(a['phys_material'])}")
        out.append(f"bullets = {str(bool(bullets)).lower()}")
        out.append(f"walkable_top = {str(bool(walk)).lower()}")
        out.append(f"tactical = {q(tactical)}")
        out.append(f"tris = {tris}")
        out.append(f"sha256 = {q(sha256(glb))}")
        out.append("")
        if os.path.isfile(side):
            os.remove(side)
    os.makedirs(os.path.join(root, "catalog"), exist_ok=True)
    os.makedirs(os.path.join(root, "licenses"), exist_ok=True)
    open(os.path.join(root, "catalog/assets.toml"), "w", encoding="utf-8", newline="\n").write("\n".join(out))

    # Personnages et jeux d'animations (squelette Quaternius commun) -> catalog/characters.toml
    ch = ["# Généré par build_catalog.py. Squelette commun `quaternius-ual65` (65 os) : un clip s'applique à tout personnage.\n"]
    chars = sel.get("characters", [])
    if not all(os.path.isfile(os.path.join(root, c["path"]) + ".json") for c in chars):
        print("characters.toml conservé (pas de .json d'import des personnages)")
        used.update(c["pack"] for c in chars)
        chars = []
    for c in chars:
        glb = os.path.join(root, c["path"])
        meta = json.load(open(glb + ".json", encoding="utf-8"))
        used.add(c["pack"])
        if c["kind"] == "character":
            ch += character_entry(root, c, meta)
        else:
            ch += ["[[animation_set]]", f"id = {q(c['id'])}", f"path = {q(c['path'])}", f"source = {q(c['pack'])}",
                   'skeleton = "quaternius-ual65"', f"bones = {meta['bones']}",
                   "clips = [" + ", ".join(
                       "{ name = %s, source = %s, seconds = %s }" % (q(k["name"]), q(k["source"]), k["seconds"])
                       for k in meta["clips"]) + "]",
                   f"sha256 = {q(sha256(glb))}", ""]
        os.remove(glb + ".json")
    if chars:
        open(os.path.join(root, "catalog/characters.toml"), "w", encoding="utf-8", newline="\n").write("\n".join(ch))

    old_path = os.path.join(root, "licenses/ASSET_SOURCES.toml")
    old = tomllib.load(open(old_path, "rb")) if os.path.isfile(old_path) else {}
    src = ["# Généré par build_catalog.py.\n"]
    for key in sorted(used):
        p = sel["packs"][key]
        if p.get("original"):  # création du projet : licence du dépôt, pas d'archive externe
            with open(os.path.join(root, p["license_file"]), "rb") as f:
                text = f.read().replace(b"\r\n", b"\n")
            with open(os.path.join(root, f"licenses/{key}.txt"), "wb") as f:
                f.write(text)
            src += [f"[{q(key)}]", f"name = {q(p['name'])}", f"author = {q(p['author'])}",
                    f"license = {q(p['license'])}", f"tool = {q(p['tool'])}",
                    f"modifications = {q(p['modifications'])}", "redistribution = true", ""]
            continue
        archive = os.path.expanduser(p["archive"])
        if not os.path.isfile(archive):  # archive absente : entrée et texte de licence déjà vérifiés conservés
            e = old[key]
            assert os.path.isfile(os.path.join(root, f"licenses/{key}.txt")), f"licenses/{key}.txt manquant"
            src += [f"[{q(key)}]"]
            src += [f"{k} = {str(v).lower() if isinstance(v, bool) else q(v)}" for k, v in e.items()]
            src += [""]
            continue
        with open(os.path.expanduser(p["license_file"]), "rb") as f:  # fins de ligne LF (hash du manifeste stable)
            text = f.read().replace(b"\r\n", b"\n")
        with open(os.path.join(root, f"licenses/{key}.txt"), "wb") as f:
            f.write(text)
        src += [
            f"[{q(key)}]",
            f"name = {q(p['name'])}",
            f"author = {q(p['author'])}",
            f"url = {q(p['url'])}",
            f"download_url = {q(p.get('mirror', p['url']))}",
            f"license = {q(p['license'])}",
            f"version = {q(p['version'])}",
            f"retrieved = {q(p.get('retrieved', date.today().isoformat()))}",
            f"archive_sha256 = {q(sha256(archive))}",
            f"modifications = {q(p['modifications'])}",
            "redistribution = true",
            "",
        ]
    open(os.path.join(root, "licenses/ASSET_SOURCES.toml"), "w", encoding="utf-8", newline="\n").write("\n".join(src))
    print(f"{len(sel['assets'])} assets, {len(used)} packs")


main()
