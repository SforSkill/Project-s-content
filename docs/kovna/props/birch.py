# kovna.birch : jeune bouleau poussé sur les toits (la nature reprend), ≈ 260 u ; décor sans collision.
C("tronc", 5, 200, 0, 0, 0, "#E4E0D4", sides=8, r2=2.5)
for i, (z, h) in enumerate(((50, 6), (95, 5), (140, 4))):  # marques sombres de l'écorce
    C(f"marque{i}", 5.2 - i * 0.8, h, 0, 0, z, "#2F2D29", sides=8)
B("branche1", 60, 2.5, 2.5, 22, 0, 150, "#D8D4C8", rot=(0, -35, 0))
B("branche2", 50, 2.5, 2.5, -18, 6, 175, "#D8D4C8", rot=(0, 40, 20))
for i, (x, y, z, r) in enumerate(((0, 0, 220, 42), (30, 8, 185, 30), (-26, -10, 195, 32), (8, -22, 245, 26))):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=r * U, location=(x * U, y * U, z * U))
    o = bpy.context.object
    o.name = f"feuillage{i}"
    o.scale = (1, 1, 0.8)
    o.data.materials.append(M("#7C9A45" if i % 2 else "#6B8A3A"))
finish("kovna_birch")
