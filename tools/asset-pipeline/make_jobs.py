#!/usr/bin/env python3
"""selection.json -> jobs.json pour import_normalize.py (stdlib seulement).

    python3 make_jobs.py <racine Project-s-content> selection.json jobs.json
"""
import json
import os
import sys


def asset_name(a):
    return a["file"].replace("-", "_")


def main():
    root, sel_path, out_path = sys.argv[1:4]
    sel = json.load(open(sel_path))
    jobs = []
    for a in sel["assets"]:
        pack = sel["packs"][a["pack"]]
        stem = a.get("src", a["file"])
        src = os.path.join(os.path.expanduser(pack["models"]), stem + ".glb")
        if not os.path.isfile(src):
            sys.exit(f"source introuvable : {src}")
        dst = os.path.join(root, "assets/environment", a["category"], asset_name(a) + ".glb")
        jobs.append({"src": src, "dst": dst, "scale": a["scale"], "yaw": a.get("yaw", 0), "max_tex": 1024})
    json.dump(jobs, open(out_path, "w"), indent=1)
    print(f"{len(jobs)} jobs")


main()
