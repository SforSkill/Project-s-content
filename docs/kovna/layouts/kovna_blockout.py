# Kovna : blockout retenu, issu du layout 3 « Diagonale » (voir ../analyse-layouts.md).
# Défense au nord-est, attaque au sud-ouest. A = cour des silos (extérieure, nord), B = halle de coulée (couverte, est),
# mid = cour du crassier (butte de 48 u). Connecteurs : Dépôt (A main <-> mid), Silo (défense -> mid, coudé), Porte B (mid -> B).
for r in (
    (46, 2, 57, 7),    # spawn défense
    (20, 4, 33, 15),   # site A
    (48, 22, 60, 34),  # site B
    (40, 6, 45, 10),   # défense -> A, partie est
    (34, 10, 39, 13),   # défense -> A, partie ouest (décalée)
    (57, 8, 60, 23),   # défense -> B (entre par l'angle nord-est de la halle)
    (40, 8, 44, 14),   # Silo, partie haute
    (36, 14, 40, 21),  # Silo, coude
    (22, 22, 44, 38),  # mid
    (31, 16, 34, 21),  # mid -> A
    (45, 30, 47, 33),  # Porte B (décalée du Dépôt)
    (6, 34, 10, 53),   # A main, partie basse
    (11, 31, 13, 35),  # A main, sas
    (14, 10, 18, 32),  # A main, partie haute
    (19, 10, 19, 13),
    (17, 26, 21, 29),  # Dépôt
    (6, 54, 19, 61),   # spawn attaque
    (20, 40, 25, 53),  # attaque -> mid
    (20, 56, 32, 59),  # couloir attaque est, partie ouest
    (31, 52, 34, 59),  # coude
    (33, 52, 44, 55),  # couloir attaque est, partie est
    (45, 40, 50, 57),  # B main
    (48, 35, 50, 39),  # B main, entrée de la halle
):
    carve(*r)
base(lambda c, r: "brick" if r > 40 or c < 20 else ("concrete" if c < 45 else "plaster"))
roof(48, 22, 60, 34)
ceiling(17, 26, 21, 29, 128)    # Dépôt : passage couvert bas
ceiling(45, 30, 47, 33, 144)    # Porte B
# crassier central 48 u et ses rampes
block(30, 27, 35, 32, 48, "concrete_dark")
m.ramp((X(30), 0, Z(33)), (X(36), 48, Z(36)), "NegZ", "concrete_dark")
m.stairs((X(27), 0, Z(27)), (X(30), 48, Z(30)), "PosX", "concrete_dark")   # escalier ouest ; face nord et est : murs de 48 u
for c, r, h in ((24, 24, 48), (42, 24, 96), (25, 36, 96), (41, 35, 48), (26, 33, 96)):
    crate(c, r, h)
# A : pieds de silos, quai et caisses
for c, r in ((22, 5), (31, 5)):
    block(c, r, c + 1, r + 1, 192, "metal_thick")
block(20, 13, 23, 15, 32, "concrete_dark")
for c, r, h in ((26, 11, 48), (30, 12, 96), (21, 9, 48), (27, 8, 96), (32, 9, 48)):
    crate(c, r, h)
site("A", 20, 4, 33, 15)
# B : mezzanine 96 u contre le mur est, four central
block(59, 24, 60, 33, 96, "metal_thick")
m.stairs((X(57), 0, Z(31)), (X(59), 96, Z(33)), "PosX", "metal_thick")
block(52, 26, 55, 29, 112, "brick")
for c, r, h in ((50, 33, 96), (57, 24, 96), (49, 25, 96), (56, 31, 48)):
    crate(c, r, h)
site("B", 48, 22, 60, 34)
for c, r, h in ((8, 42, 48), (16, 18, 48), (47, 46, 48), (32, 54, 48), (42, 11, 48), (43, 30, 96), (33, 56, 96)):
    crate(c, r, h)
spawns("Attack", 12, 58, 0)
spawns("Defense", 51, 4, 180)
m.buy("Attack", (X(6), 0, Z(54)), (X(20), 160, Z(62)))
m.buy("Defense", (X(46), 0, Z(2)), (X(58), 160, Z(8)))
# Callouts : mêmes noms et positions que tools/ps-mapgen/src/kovna.rs.
for (c, r, y), t in (((26, 10, 0), "A"), ((52, 30, 0), "B"), ((32, 29, 48), "Heap"), ((8, 45, 0), "Long"),
                     ((16, 20, 0), "Gate"), ((19, 27, 0), "Depot"), ((38, 18, 0), "Pipe"), ((42, 8, 0), "Office"),
                     ((58, 15, 0), "Stack"), ((46, 31, 0), "Hatch"), ((47, 50, 0), "Canal"), ((38, 54, 0), "Loop"),
                     ((59, 28, 96), "Deck"), ((22, 14, 32), "Dock")):
    m.label((X(c), y, Z(r)), t)
