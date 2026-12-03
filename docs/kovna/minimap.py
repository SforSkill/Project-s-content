"""Minimap tactique d'une carte, lue dans le .ron généré : python minimap.py maps/de_kovna.ron SORTIE.png [--px 1024]

Vue de dessus orthographique (nord = -Z en haut, comme la caméra de jeu à yaw 0) :
- sol en clair, briques teintées selon leur hauteur (couvert bas -> mur plein) ;
- rampes hachurées, sites de bombe (A, B) et zones d'achat en contour coloré ;
- callouts (`labels` de la carte) et points d'apparition.
Aucune donnée inventée : tout vient du fichier de carte. Les murs traversables (balles) ne sont pas distingués.
"""
import argparse
import re

from PIL import Image, ImageDraw, ImageFont

NUM = r"(-?[\d.]+)"
VEC = rf"\({NUM},\s*{NUM},\s*{NUM}\)"
RAW = r"\(-?[\d.]+,\s*-?[\d.]+,\s*-?[\d.]+\)"  # même vecteur, sans groupes


def parse(text):
    boxes, ramps, sites, buys, labels, spawns = [], [], [], [], [], []
    for kind, body in re.findall(r"(Box|Ramp|Clip)\((.*?)\n        \)", text, re.S):
        m = re.search(rf"min: {VEC}.*?max: {VEC}", body, re.S)
        if not m:
            continue
        v = [float(x) for x in m.groups()]
        if kind == "Box":
            boxes.append(v)
        elif kind == "Ramp":
            ramps.append(v)
    for block, out in (("bomb_sites", sites), ("buy_zones", buys)):
        sec = text.split(f"{block}: [", 1)[1].split("\n    ],", 1)[0]
        for name, mn, mx in re.findall(rf'name: "([^"]+)".*?min: ({RAW}).*?max: ({RAW})', sec, re.S):
            a = [float(x) for x in re.findall(NUM, mn)]
            b = [float(x) for x in re.findall(NUM, mx)]
            out.append((name, a + b))
    sec = text.split("labels: [", 1)[1].split("\n    ],", 1)[0]
    for p, t in re.findall(rf'pos: ({RAW}),\s*text: "([^"]+)"', sec):
        labels.append(([float(x) for x in re.findall(NUM, p)], t))
    sec = text.split("spawns: [", 1)[1].split("\n    ],", 1)[0]
    for team, p in re.findall(rf"team: (\w+),\s*pos: ({RAW})", sec):
        spawns.append((team, [float(x) for x in re.findall(NUM, p)]))
    lo = [float(x) for x in re.search(rf"bounds_min: {VEC}", text).groups()]
    hi = [float(x) for x in re.search(rf"bounds_max: {VEC}", text).groups()]
    return boxes, ramps, sites, buys, labels, spawns, lo, hi


def shade(h):
    # Couvert bas (sauté) clair, mi-hauteur moyen, mur plein sombre.
    if h <= 57:
        return (176, 168, 140)
    if h <= 128:
        return (120, 116, 98)
    return (52, 56, 60)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ron")
    ap.add_argument("out")
    ap.add_argument("--px", type=int, default=1024)
    a = ap.parse_args()
    boxes, ramps, sites, buys, labels, spawns, lo, hi = parse(open(a.ron, encoding="utf-8").read())
    k = a.px / max(hi[0] - lo[0], hi[2] - lo[2])
    W, H = round((hi[0] - lo[0]) * k), round((hi[2] - lo[2]) * k)

    def px(x, z):
        return (x - lo[0]) * k, (z - lo[2]) * k

    im = Image.new("RGB", (W, H), (214, 208, 190))
    d = ImageDraw.Draw(im)
    # Les plus basses d'abord, pour que les murs recouvrent les couverts.
    for b in sorted(boxes, key=lambda b: b[4]):
        if b[4] <= 1:  # dalles de sol
            continue
        d.rectangle([px(b[0], b[2]), px(b[3], b[5])], fill=shade(b[4] - max(b[1], 0)))
    for r in ramps:
        x0, z0 = px(r[0], r[2])
        x1, z1 = px(r[3], r[5])
        d.rectangle([x0, z0, x1, z1], fill=(190, 180, 150))
        for t in range(int(x0), int(x1), 6):
            d.line([(t, z0), (t, z1)], fill=(150, 142, 118))
    site_col = {"A": (226, 178, 32), "B": (52, 112, 190)}
    for name, v in sites:
        d.rectangle([px(v[0], v[2]), px(v[3], v[5])], outline=site_col.get(name, (200, 40, 40)), width=4)
    for name, v in buys:
        col = (200, 60, 50) if "attack" in name else (60, 120, 200)
        d.rectangle([px(v[0], v[2]), px(v[3], v[5])], outline=col, width=2)
    for team, p in spawns:
        x, z = px(p[0], p[2])
        col = (200, 60, 50) if team == "Attack" else (60, 120, 200)
        d.ellipse([x - 5, z - 5, x + 5, z + 5], fill=col, outline=(20, 20, 20))
    try:
        font = ImageFont.truetype("arialbd.ttf", max(12, a.px // 52))
        big = ImageFont.truetype("arialbd.ttf", max(24, a.px // 14))
    except OSError:
        font = big = ImageFont.load_default()
    for p, t in labels:
        x, z = px(p[0], p[2])
        if "spawn" in t:  # au-dessus de la rangée de points d'apparition
            z = max(z - 3 * getattr(font, "size", 10), getattr(font, "size", 10))
        if t in site_col:
            d.text((x, z), t, font=big, fill=site_col[t], anchor="mm", stroke_width=3, stroke_fill=(20, 20, 20))
        else:
            d.text((x, z), t, font=font, fill=(255, 255, 255), anchor="mm", stroke_width=2, stroke_fill=(20, 20, 20))
    im.save(a.out)
    print(f"{a.out} : {W}x{H}, {len(boxes)} boîtes, {len(labels)} callouts")


if __name__ == "__main__":
    main()
