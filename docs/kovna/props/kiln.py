# kovna.kiln : four de coulée en brique, 192 × 112 × 192 u (même boîte que le blockout, site B).
B("corps", 184, 184, 100, 0, 0, 0, "brique")
B("plateau", 192, 192, 12, 0, 0, 100, "rouille")
for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):  # cornières d'acier
    B(f"corniere{sx}{sy}", 8, 8, 100, sx * 92, sy * 92, 0, "acier")
for z in (30, 70):  # tirants
    B(f"tirantY{z}", 192, 4, 6, 0, -94, z, "acier")
    B(f"tirantY2{z}", 192, 4, 6, 0, 94, z, "acier")
    B(f"tirantX{z}", 4, 192, 6, -94, 0, z, "acier")
    B(f"tirantX2{z}", 4, 192, 6, 94, 0, z, "acier")
B("porte", 64, 4, 48, 0, -93, 16, "olive")  # porte du foyer (face -Y)
B("linteau", 76, 5, 8, 0, -93.5, 64, "rouille")
B("bec", 24, 6, 6, 50, -93, 84, "rouille")  # bec de coulée
B("gueulard", 64, 64, 4, 0, 0, 108, "acier")  # trappe de chargement au sommet (ne dépasse pas 112)
finish("kovna_kiln")
