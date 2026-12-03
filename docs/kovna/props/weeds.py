# kovna.weeds : touffe d'herbes folles au pied des murs, ≈ 40 × 28 × 40 u ; décor sans collision.
import random
rnd = random.Random(7)
cols = ["#6E8A3A", "#839C48", "#9A9A55", "#5E7A34"]
for i in range(14):
    a = rnd.uniform(0, 2 * math.pi)
    d = rnd.uniform(0, 14)
    h = rnd.uniform(14, 28)
    o = cf.cylinder(f"brin{i}", 2.2 * U, h * U, (math.cos(a) * d * U, math.sin(a) * d * U, h / 2 * U),
                    M(cols[i % 4]), sides=3, radius2=0.0001, rot=(rnd.uniform(-18, 18), rnd.uniform(-18, 18), 0))
finish("kovna_weeds")
