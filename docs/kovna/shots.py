"""Plan de captures de Kovna : python shots.py EXE CONTENU SORTIE [--size 1280x720]

Chaque vue est donnée par l'œil et un point visé (unités du jeu) ; le script calcule yaw et pitch
(yaw 0 regarde vers -Z, 90 vers -X) et lance `Project-S --capture-map de_kovna` une seule fois,
avec dix personnages posés à la main (`--char`). Les images vont dans SORTIE (hors dépôt).
"""
import math
import os
import subprocess
import sys

# x, y, z, yaw, vitesse avant, vitesse latérale, arme, équipe[, drapeaux]
CHARS = [
    "-170,1,-1050,0,0,0,bomb,red,w",        # pose de la bombe sur A
    "-230,1,-950,-90,0,0,rifle,red,c",      # couverture accroupie sur A
    "480,1,-1150,90,0,0,rifle,blue",        # Office
    "1340,97,-200,90,0,0,rifle,blue",       # Deck (B)
    "1050,1,20,90,0,0,sniper,blue",         # B, fond de halle
    "640,1,-48,-90,250,0,rifle,red",        # entrée par Hatch, en course
    "40,49,-150,0,0,0,rifle,red",           # sommet du crassier (Heap)
    "288,1,-620,180,0,0,rifle,blue,f",      # Pipe, en tir
    "-1140,1,640,0,250,0,pistol,red",       # Long, en course
    "720,1,820,180,0,0,grenade,blue,t",     # Canal, lancer de grenade
]

VIEWS = [  # nom, œil, cible
    ("a_depuis_dock", (-480, 96, -800), (-170, 40, -1050)),
    ("a_depuis_pipe", (300, 64, -950), (-170, 30, -1050)),
    ("a_large", (40, 90, -790), (-300, 30, -1100)),
    ("a_pose_gros_plan", (-60, 80, -1150), (-180, 30, -1040)),
    ("office", (300, 60, -1100), (480, 40, -1150)),
    ("silo_contre_plongee", (-100, 40, -850), (0, 300, -1250)),
    ("b_depuis_hatch", (520, 64, -60), (1100, 60, -100)),
    ("b_depuis_deck", (1360, 160, -150), (700, 40, -48)),
    ("b_fermes", (900, 40, 100), (1300, 180, -300)),
    ("deck_gros_plan", (1180, 110, -120), (1340, 130, -200)),
    ("b_sniper", (950, 60, 60), (1050, 40, 20)),
    ("four", (800, 80, -400), (1056, 60, -192)),
    ("mid_depuis_depot", (-560, 64, -150), (40, 60, -150)),
    ("heap_gros_plan", (140, 90, -60), (40, 80, -150)),
    ("pipe_tir", (290, 64, -480), (288, 50, -620)),
    ("long_course", (-1060, 64, 380), (-1140, 40, 640)),
    ("canal_grenade", (760, 64, 1000), (720, 50, 820)),
    ("loop", (0, 64, 1100), (700, 40, 1000)),
    ("spawn_attaque", (-1200, 64, 1350), (0, 40, 1250)),
    ("spawn_defense", (1150, 64, -1250), (400, 40, -1150)),
    ("cheminee", (-1000, 64, 300), (-1392, 700, -576)),
    ("vue_generale_sud", (0, 1500, 1500), (0, 0, 150)),
    ("vue_generale_ne", (1700, 1300, -1700), (0, 0, 0)),
    ("a_depuis_gate", (-750, 64, -800), (-300, 80, -1300)),
    ("stack", (1290, 64, -1000), (1290, 60, -450)),
]


def cam(eye, target):
    dx, dy, dz = (t - e for t, e in zip(target, eye))
    yaw = math.degrees(math.atan2(-dx, -dz))
    pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    return f"{eye[0]},{eye[1]},{eye[2]},{yaw:.1f},{pitch:.1f}"


def main():
    exe, content, out = sys.argv[1:4]
    size = sys.argv[sys.argv.index("--size") + 1] if "--size" in sys.argv else "1280x720"
    args = [exe, "--capture-map", "de_kovna", "--size", size, "--out", out]
    for c in CHARS:
        args += ["--char", c]
    for _, eye, target in VIEWS:
        args += ["--cam", cam(eye, target)]
    env = dict(os.environ, PS_CONTENT_DIR=content)
    subprocess.run(args, env=env, check=True, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for i, (name, _, _) in enumerate(VIEWS, 1):  # de_kovna-<n>.png -> <n>_<nom>.png
        src = os.path.join(out, f"de_kovna-{i}.png")
        if os.path.exists(src):
            os.replace(src, os.path.join(out, f"{i:02d}_{name}.png"))
    print(f"{len(VIEWS)} vues dans {out}")


if __name__ == "__main__":
    main()
