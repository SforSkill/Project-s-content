# kovna.crate_low : caisse de bois 64 × 48 × 64 u (couvert bas, collision = boîte pleine).
B("corps", 60, 60, 44, 0, 0, 2, "bois")
for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # montants d'angle
    B(f"angle{sx}{sy}", 6, 6, 48, sx * 29, sy * 29, 0, "bois")
for sy in (-1, 1):  # lisses haute et basse des faces ±Y
    for z in (0, 42):
        B(f"lisse{sy}{z}", 64, 4, 6, 0, sy * 30, z, "bois")
for sx in (-1, 1):
    for z in (0, 42):
        B(f"lisseX{sx}{z}", 4, 64, 6, sx * 30, 0, z, "bois")
B("plaque", 18, 0.6, 10, 12, -31.6, 26, "#C8C2A8")  # étiquette de fret
finish("kovna_crate_low")
