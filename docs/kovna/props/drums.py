# kovna.drums : quatre fûts bleus sur palette, 64 × 48 × 64 u (couvert bas, collision = boîte pleine).
B("palette", 64, 64, 6, 0, 0, 0, "bois")
for i, (x, y) in enumerate(((-16, -16), (16, -16), (-16, 16), (16, 16))):
    C(f"fut{i}", 15.5, 42, x, y, 6, "#3E6488", sides=14)
    for z in (18, 32):
        C(f"cercle{i}{z}", 16, 1.5, x, y, 6 + z - 9, "acier", sides=14)
    C(f"bouchon{i}", 2, 1, x + 7, y, 48 - 1, "acier", sides=8)
finish("kovna_drums")
