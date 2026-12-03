"""Réduit les textures embarquées d'un GLB (PNG, côté max) et réécrit le buffer binaire.

Usage : python shrink_glb.py SOURCE.glb DEST.glb [--max 256]

Sert aux props créés avec Creative Factory (docs/kovna/props) : le worker embarque des PNG 512 px
dans chaque GLB ; le client ne lit que le PNG (pas de fonctionnalité `jpeg` dans Bevy), donc la seule
façon d'alléger le dépôt est de réduire la résolution. La géométrie et les matériaux sont recopiés tels quels.
"""
import argparse
import io
import json
import struct

from PIL import Image


def read_glb(path):
    b = open(path, "rb").read()
    magic, version, _ = struct.unpack("<4sII", b[:12])
    assert magic == b"glTF" and version == 2, f"{path}: pas un GLB 2.0"
    off, doc, binary = 12, None, b""
    while off < len(b):
        length, kind = struct.unpack("<I4s", b[off:off + 8])
        chunk = b[off + 8:off + 8 + length]
        if kind == b"JSON":
            doc = json.loads(chunk)
        elif kind == b"BIN\x00":
            binary = chunk
        off += 8 + length
    return doc, binary


def write_glb(path, doc, binary):
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    binary += b"\x00" * (-len(binary) % 4)
    total = 12 + 8 + len(js) + 8 + len(binary)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, total))
        f.write(struct.pack("<I4s", len(js), b"JSON") + js)
        f.write(struct.pack("<I4s", len(binary), b"BIN\x00") + binary)


def shrink(doc, binary, max_side):
    images = {i["bufferView"]: i for i in doc.get("images", []) if "bufferView" in i}
    out = bytearray()
    for idx, view in enumerate(doc.get("bufferViews", [])):
        data = binary[view.get("byteOffset", 0):view.get("byteOffset", 0) + view["byteLength"]]
        img = images.get(idx)
        if img and img.get("mimeType") == "image/png":
            im = Image.open(io.BytesIO(data))
            if max(im.size) > max_side:
                k = max_side / max(im.size)
                im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, "PNG", optimize=True)
            data = buf.getvalue()
        out += b"\x00" * (-len(out) % 4)
        view["byteOffset"] = len(out)
        view["byteLength"] = len(data)
        out += data
    doc["buffers"][0]["byteLength"] = len(out)
    return bytes(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dest")
    ap.add_argument("--max", type=int, default=256)
    a = ap.parse_args()
    doc, binary = read_glb(a.src)
    binary = shrink(doc, binary, a.max)
    write_glb(a.dest, doc, binary)


if __name__ == "__main__":
    main()
