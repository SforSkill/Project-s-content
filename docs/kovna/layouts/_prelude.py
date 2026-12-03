# Prélude commun des layouts Kovna : grille de cases de 48 u creusée dans la roche (même méthode que tools/ps-mapgen).
# Colonnes c : ouest -> est (x) ; rangées r : nord (défense, z-) -> sud (attaque, z+).
C, N, X0, Z0, H = 48, 64, -1536, -1536, 224
G = [[0] * N for _ in range(N)]
def carve(c0, r0, c1, r1):
    for r in range(r0, r1 + 1):
        for c in range(c0, c1 + 1):
            G[r][c] = 1
def X(c): return X0 + c * C
def Z(r): return Z0 + r * C
def walls(mat_of):
    used = [[0] * N for _ in range(N)]
    for r in range(N):
        for c in range(N):
            if G[r][c] or used[r][c]:
                continue
            c1 = c
            while c1 + 1 < N and not G[r][c1 + 1] and not used[r][c1 + 1]:
                c1 += 1
            r1 = r
            while r1 + 1 < N and all(not G[r1 + 1][k] and not used[r1 + 1][k] for k in range(c, c1 + 1)):
                r1 += 1
            for rr in range(r, r1 + 1):
                for cc in range(c, c1 + 1):
                    used[rr][cc] = 1
            m.wall(X(c), Z(r), X(c1 + 1), Z(r1 + 1), 0, H, mat_of((c + c1) / 2, (r + r1) / 2))
def roof(c0, r0, c1, r1, y=H, mat="metal_thin"):
    m.box((X(c0), y, Z(r0)), (X(c1 + 1), y + 16, Z(r1 + 1)), mat)
def ceiling(c0, r0, c1, r1, y=144, mat="concrete_dark"):
    m.box((X(c0), y, Z(r0)), (X(c1 + 1), H, Z(r1 + 1)), mat)
def crate(c, r, h=48, s=64, mat="crate"):
    x, z = X(c), Z(r)
    m.box((x - s / 2, 0, z - s / 2), (x + s / 2, h, z + s / 2), mat)
def block(c0, r0, c1, r1, h, mat):
    m.box((X(c0), 0, Z(r0)), (X(c1 + 1), h, Z(r1 + 1)), mat)
def site(n, c0, r0, c1, r1, y=0):
    m.site(n, (X(c0), y, Z(r0)), (X(c1 + 1), y + 128, Z(r1 + 1)))
def spawns(team, c, r, yaw):
    for i in range(5):
        m.spawn(team, X(c) + (i - 2) * 72, Z(r), yaw)
def base(mat_of):
    m.floor(X(0), Z(0), X(N), Z(N), 0, "concrete", 32)
    walls(mat_of)
    for a in ((X(0) - 32, Z(0) - 32, X(N) + 32, Z(0)), (X(0) - 32, Z(N), X(N) + 32, Z(N) + 32), (X(0) - 32, Z(0), X(0), Z(N)), (X(N), Z(0), X(N) + 32, Z(N))):
        m.wall(*a, 0, H + 64, "concrete_dark")
