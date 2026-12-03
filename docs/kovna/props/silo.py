# kovna.silo : silo d'acier rouillé sur socle de béton. Emprise 96 × 96 u (même boîte que le blockout),
# hauteur ≈ 420 u (repère au-dessus des murs de 224 u). Socle carré jusqu'à 64 u : les coins de la boîte de collision sont visibles en bas.
B("socle", 96, 96, 64, 0, 0, 0, "beton")
C("fut", 46, 280, 0, 0, 64, "rouille", sides=24)
C("toit", 46, 60, 0, 0, 344, "acier", sides=24, r2=8)
for i, z in enumerate((130, 230, 320)):
    C(f"cercle{i}", 47.5, 6, 0, 0, z, "acier", sides=24)
C("bande", 46.8, 22, 0, 0, 150, "#D9A621", sides=24)  # repère jaune (lisible de loin)
for x in (-7, 7):  # échelle sur la face -Y
    B(f"montant{x}", 2, 2, 290, x, -46.5, 64, "acier")
for z in range(80, 350, 16):
    B(f"barreau{z}", 14, 1.5, 1.5, 0, -46.5, z, "acier")
B("trappe", 24, 24, 14, 0, 0, 404, "acier")
H("goulotte", 5, 60, -14, 0, 380, "rouille", axis="x")  # goulotte de remplissage
finish("kovna_silo")
