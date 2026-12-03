# Layout 2 « Laminoir » : le mid est une longue halle couverte (laminoir) coupée en deux allées par la ligne de laminage ;
# A = parc à cuves extérieur (est), B = entrepôt couvert (ouest). Couloir de service au nord : rotation rapide de la défense.
for r in (
    (27, 3, 36, 8),    # spawn défense
    (3, 6, 16, 18),    # site B (entrepôt)
    (46, 3, 60, 16),   # site A (cuves)
    (17, 5, 26, 8),    # défense -> B
    (37, 4, 45, 7),    # défense -> A
    (14, 0, 49, 1),    # couloir de service (rotation défense)
    (14, 2, 15, 5), (48, 2, 49, 3),
    (33, 9, 36, 10),   # défense -> halle
    (26, 11, 37, 40),  # halle du laminoir
    (38, 11, 45, 14),  # halle -> A « quai »
    (17, 22, 25, 25),  # halle -> B
    (12, 19, 16, 25),
    (4, 36, 8, 55),    # B main, partie basse
    (9, 19, 12, 37),   # B main, coude
    (6, 56, 25, 59),   # couloir attaque ouest
    (24, 54, 39, 61),  # spawn attaque
    (26, 41, 29, 53),  # attaque -> halle
    (38, 56, 55, 59),  # couloir attaque est
    (56, 32, 60, 55),  # A main, partie basse
    (51, 17, 55, 33),  # A main, coude
):
    carve(*r)
base(lambda c, r: "plaster" if c < 26 else ("brick" if c < 38 else "concrete"))
roof(3, 6, 16, 18)                 # entrepôt B
roof(26, 11, 37, 40, 288)          # halle haute
ceiling(14, 0, 49, 1, 128)         # couloir de service bas
block(31, 20, 32, 34, 96, "metal_thick")   # ligne de laminage
for c, r, h in ((28, 16, 48), (35, 24, 96), (28, 30, 48), (35, 37, 48), (29, 38, 96)):
    crate(c, r, h)
# B : rayonnages et bureau en mezzanine
for c in (6, 10):
    block(c, 9, c, 12, 96, "wood")
block(3, 14, 5, 18, 96, "concrete_dark")
m.stairs((X(6), 0, Z(16)), (X(8), 96, Z(18)), "NegX", "concrete_dark")
for c, r, h in ((13, 8, 48), (14, 15, 96), (8, 15, 48)):
    crate(c, r, h)
site("B", 3, 6, 16, 18)
# A : cuves et tuyauteries
for c, r in ((49, 7), (55, 6), (52, 12)):
    block(c, r, c + 1, r + 1, 160, "metal_thick")
for c, r, h in ((47, 13, 48), (58, 11, 96), (57, 15, 48), (48, 4, 48)):
    crate(c, r, h)
site("A", 46, 3, 60, 16)
for c, r, h in ((6, 44, 48), (58, 42, 48), (10, 28, 96), (53, 25, 48)):
    crate(c, r, h)
spawns("Attack", 31, 58, 0)
spawns("Defense", 31, 5, 180)
m.buy("Attack", (X(24), 0, Z(54)), (X(40), 160, Z(62)))
m.buy("Defense", (X(27), 0, Z(3)), (X(37), 160, Z(9)))
for (c, r), t in (((9, 12), "B"), ((53, 9), "A"), ((31, 26), "Laminoir"), ((6, 45), "B main"), ((58, 45), "A main"), ((31, 0), "Service")):
    m.label((X(c), 0, Z(r)), t)
