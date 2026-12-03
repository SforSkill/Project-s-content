# kovna.crate_tall : deux caisses empilées, 64 × 96 × 64 u (couvert haut, collision = boîte pleine).
def crate(z0, s, h, tag):
    B(f"corps{tag}", s - 4, s - 4, h - 4, 0, 0, z0 + 2, "bois")
    for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        B(f"angle{tag}{sx}{sy}", 6, 6, h, sx * (s / 2 - 3), sy * (s / 2 - 3), z0, "bois")
    for z in (z0, z0 + h - 6):
        for sy in (-1, 1):
            B(f"lisse{tag}{sy}{z}", s, 4, 6, 0, sy * (s / 2 - 2), z, "bois")
        for sx in (-1, 1):
            B(f"lisseX{tag}{sx}{z}", 4, s, 6, sx * (s / 2 - 2), 0, z, "bois")


crate(0, 64, 52, "a")
crate(52, 56, 44, "b")
B("sangle", 64, 64, 3, 0, 0, 20, "#4A5560")  # cerclage d'acier
finish("kovna_crate_tall")
