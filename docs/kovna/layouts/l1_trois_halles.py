# Layout 1 « Trois halles » : A = cour de chargement extérieure (ouest), mid = cour ferroviaire ouverte,
# B = atelier de coulée couvert (est). Chaque site a une entrée principale depuis l'attaque et une entrée depuis le mid.
for r in (
    (26, 2, 37, 7),    # spawn défense
    (3, 4, 17, 17),    # site A (cour)
    (45, 5, 59, 16),   # site B (atelier)
    (18, 4, 25, 7),    # défense -> A
    (38, 4, 44, 7),    # défense -> B
    (33, 8, 38, 17),   # défense -> mid (décalé)
    (22, 18, 41, 36),  # mid
    (18, 12, 21, 21),  # mid -> A « bascule »
    (42, 12, 44, 21),  # mid -> B « ventilation »
    (6, 30, 10, 55),   # A main, partie basse
    (11, 18, 15, 31),  # A main, coude
    (8, 56, 23, 59),   # couloir attaque ouest
    (24, 54, 39, 61),  # spawn attaque
    (26, 37, 31, 53),  # attaque -> mid
    (40, 56, 51, 59),  # couloir attaque est
    (52, 30, 56, 59),  # tunnel B, partie basse
    (48, 17, 52, 31),  # tunnel B, coude
):
    carve(*r)
base(lambda c, r: "brick" if c < 22 else ("concrete" if c < 42 else "plaster"))
roof(45, 5, 59, 16)            # atelier B couvert
ceiling(52, 30, 56, 55)        # tunnel B bas de plafond
ceiling(42, 12, 44, 21, 128)   # gaine de ventilation
# A : quai de chargement 48 u au nord, camion, caisses
block(3, 4, 17, 6, 48, "concrete_dark")
m.stairs((X(14), 0, Z(7)), (X(16), 48, Z(8)), "NegZ", "concrete_dark")
block(8, 11, 9, 15, 96, "metal_thick")       # camion
for c, r, h in ((5, 9, 48), (13, 10, 96), (15, 14, 48), (6, 15, 96), (11, 8, 48)):
    crate(c, r, h)
site("A", 3, 7, 17, 17)
# B : four central, mezzanine 96 u à l'est avec escalier
block(51, 9, 53, 11, 160, "brick")
block(57, 5, 59, 12, 96, "metal_thick")
m.stairs((X(55), 0, Z(10)), (X(57), 96, Z(12)), "PosX", "metal_thick")
for c, r, h in ((47, 7, 48), (48, 14, 96), (55, 15, 48), (50, 6, 96)):
    crate(c, r, h)
site("B", 45, 5, 56, 16)
# mid : wagons et quai, couvertures en chicane
block(27, 24, 35, 25, 96, "metal_thick")     # wagon
block(30, 30, 31, 33, 48, "concrete_dark")
for c, r, h in ((24, 20, 48), (39, 21, 96), (38, 33, 48), (24, 34, 96), (36, 28, 48)):
    crate(c, r, h)
for c, r, h in ((8, 40, 48), (13, 25, 48), (54, 40, 48), (50, 24, 48)):
    crate(c, r, h)
spawns("Attack", 31, 58, 0)
spawns("Defense", 31, 4, 180)
m.buy("Attack", (X(24), 0, Z(54)), (X(40), 160, Z(62)))
m.buy("Defense", (X(26), 0, Z(2)), (X(38), 160, Z(8)))
for (c, r), t in (((10, 11), "A"), ((51, 11), "B"), ((31, 27), "Mid"), ((8, 42), "A main"), ((54, 42), "Tunnel B"), ((19, 16), "Bascule"), ((43, 16), "Ventilation")):
    m.label((X(c), 0, Z(r)), t)
