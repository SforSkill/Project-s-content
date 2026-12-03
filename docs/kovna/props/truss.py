# kovna.truss : ferme de toiture en treillis, 624 × 48 × 12 u (halle B, sous le toit) ; décor sans collision.
L, Hh = 624, 48
B("membrure_basse", L, 12, 5, 0, 0, 0, "acier")
B("membrure_haute", L, 12, 5, 0, 0, Hh - 5, "acier")
n = 12
for i in range(n + 1):
    x = -L / 2 + i * L / n
    B(f"montant{i}", 4, 8, Hh, max(-L / 2 + 2, min(L / 2 - 2, x)), 0, 0, "acier")
    if i < n:
        ang = math.degrees(math.atan2(Hh - 10, L / n)) * (1 if i % 2 else -1)
        B(f"diag{i}", math.hypot(L / n, Hh - 10), 6, 3, x + L / n / 2, 0, Hh / 2 - 1.5, "rouille", rot=(0, ang, 0))
finish("kovna_truss")
