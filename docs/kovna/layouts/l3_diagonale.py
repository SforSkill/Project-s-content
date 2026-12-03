# Layout 3 « Diagonale » : spawns décalés (défense au nord-est, attaque au sud-ouest), A au nord au pied des silos,
# B à l'est dans une halle ; mid surélevé (crassier de 48 u et rampes) qui domine sans tout contrôler.
for r in (
    (46, 2, 57, 7),    # spawn défense
    (20, 4, 33, 15),   # site A (silos)
    (48, 22, 60, 34),  # site B (halle)
    (34, 4, 45, 7),    # défense -> A
    (52, 8, 56, 21),   # défense -> B
    (40, 8, 44, 21),   # défense -> mid « silos »
    (22, 22, 44, 38),  # mid
    (26, 16, 29, 21),  # mid -> A
    (45, 26, 47, 29),  # mid -> B
    (6, 30, 10, 53),   # A main, partie basse
    (11, 10, 15, 31),  # A main, coude
    (16, 10, 19, 13),
    (6, 54, 19, 61),   # spawn attaque
    (20, 39, 27, 53),  # attaque -> mid
    (20, 56, 44, 59),  # couloir attaque est
    (45, 35, 50, 59),  # B main
):
    carve(*r)
base(lambda c, r: "brick" if r > 40 or c < 20 else ("concrete" if c < 45 else "plaster"))
roof(48, 22, 60, 34)
# crassier central 48 u et ses rampes
block(30, 27, 36, 33, 48, "concrete_dark")
m.ramp((X(30), 0, Z(34)), (X(37), 48, Z(37)), "NegZ", "concrete_dark")
m.ramp((X(37), 0, Z(27)), (X(40), 48, Z(34)), "NegX", "concrete_dark")
for c, r, h in ((24, 24, 48), (42, 24, 96), (25, 36, 96), (40, 36, 48)):
    crate(c, r, h)
# A : pieds de silos, caisses
for c, r in ((22, 5), (31, 5)):
    block(c, r, c + 1, r + 1, 192, "metal_thick")
for c, r, h in ((25, 11, 48), (30, 13, 96), (21, 13, 48), (27, 8, 96)):
    crate(c, r, h)
site("A", 20, 4, 33, 15)
# B : passerelle 96 u au nord, machines
block(48, 22, 60, 23, 96, "metal_thick")
m.stairs((X(58), 0, Z(24)), (X(60), 96, Z(26)), "NegZ", "metal_thick")
block(53, 27, 55, 29, 112, "brick")
for c, r, h in ((50, 31, 48), (58, 30, 96), (49, 26, 96)):
    crate(c, r, h)
site("B", 48, 24, 60, 34)
for c, r, h in ((8, 40, 48), (13, 20, 48), (47, 45, 48), (31, 57, 48)):
    crate(c, r, h)
spawns("Attack", 12, 58, 0)
spawns("Defense", 51, 4, 180)
m.buy("Attack", (X(6), 0, Z(54)), (X(20), 160, Z(62)))
m.buy("Defense", (X(46), 0, Z(2)), (X(58), 160, Z(8)))
for (c, r), t in (((26, 10), "A"), ((54, 30), "B"), ((33, 30), "Crassier"), ((8, 42), "A main"), ((47, 47), "B main"), ((42, 14), "Silos")):
    m.label((X(c), 0, Z(r)), t)
