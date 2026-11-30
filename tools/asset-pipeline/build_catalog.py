#!/usr/bin/env python3
"""Génère catalog/assets.toml et licenses/ASSET_SOURCES.toml (stdlib seulement).

    python3 build_catalog.py <racine Project-s-content> <selection.json>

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
"""
import hashlib
import json
import os
import shutil
import sys
from datetime import date


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 16), b""):
            h.update(b)
    return h.hexdigest()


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
    sel = json.load(open(sel_path))
    out = [
        "# Généré par tools/asset-pipeline/build_catalog.py — ne pas éditer à la main.\n",
    ]
    used = set()
    for a in sel["assets"]:
        pack = sel["packs"][a["pack"]]
        rel = f"assets/environment/{a['category']}/{name_of(a)}.glb"
        glb = os.path.join(root, rel)
        meta = json.load(open(glb + ".json"))
        size, tris = meta["size"], meta["tris"]
        coll, boxes = guess_collision(a, size, tris)
        tactical = a["tactical"]
        bullets = a["bullets"] if a.get("bullets") is not None else coll != "none"
        walk = a["walkable_top"] if a.get("walkable_top") is not None else (
            coll in ("box", "boxes") and tactical in ("cover", "floor", "stairs") and size[1] <= 130
        )
        used.add(a["pack"])
        out.append("[[asset]]")
        out.append(f"id = {q('kenney.' + sel['packs'][a['pack']]['pkg'] + '.' + name_of(a))}")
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
        os.remove(glb + ".json")
    os.makedirs(os.path.join(root, "catalog"), exist_ok=True)
    os.makedirs(os.path.join(root, "licenses"), exist_ok=True)
    open(os.path.join(root, "catalog/assets.toml"), "w").write("\n".join(out))

    # Personnages et jeux d'animations (squelette Quaternius commun) -> catalog/characters.toml
    ch = ["# Généré par build_catalog.py. Squelette commun `quaternius-ual65` (65 os) : un clip s'applique à tout personnage.\n"]
    for c in sel.get("characters", []):
        glb = os.path.join(root, c["path"])
        meta = json.load(open(glb + ".json"))
        used.add(c["pack"])
        ch.append("[[character]]" if c["kind"] == "character" else "[[animation_set]]")
        ch += [f"id = {q(c['id'])}", f"path = {q(c['path'])}", f"source = {q(c['pack'])}",
               'skeleton = "quaternius-ual65"', f"bones = {meta['bones']}"]
        if c["kind"] == "character":
            ch += [f"size = {fl(meta['size'])}", f"tris = {meta['tris']}"]
        else:
            ch += ["clips = [" + ", ".join(
                "{ name = %s, source = %s, seconds = %s }" % (q(k["name"]), q(k["source"]), k["seconds"])
                for k in meta["clips"]) + "]"]
        ch += [f"sha256 = {q(sha256(glb))}", ""]
        os.remove(glb + ".json")
    if sel.get("characters"):
        open(os.path.join(root, "catalog/characters.toml"), "w").write("\n".join(ch))

    src = ["# Généré par build_catalog.py.\n"]
    for key in sorted(used):
        p = sel["packs"][key]
        archive = os.path.expanduser(p["archive"])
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
    open(os.path.join(root, "licenses/ASSET_SOURCES.toml"), "w").write("\n".join(src))
    print(f"{len(sel['assets'])} assets, {len(used)} packs")


main()
