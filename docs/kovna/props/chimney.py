# kovna.chimney : cheminée d'usine en brique (repère lointain, décor sans collision, posée hors jeu).
C("fut", 72, 1300, 0, 0, 0, "brique", sides=20, r2=46)
for i, z in enumerate((260, 560, 860, 1160)):
    r = 72 - 26 * z / 1300
    C(f"cercle{i}", r + 2, 10, 0, 0, z, "rouille", sides=20)
C("couronne", 52, 30, 0, 0, 1270, "beton", sides=20, r2=50)
B("socle", 180, 180, 120, 0, 0, 0, "brique")
finish("kovna_chimney")
