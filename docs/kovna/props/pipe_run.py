# kovna.pipe_run : faisceau de tuyaux muraux, 384 × 30 × 24 u, sur consoles ; décor sans collision (≥ 190 u).
for x in (-144, -48, 48, 144):
    B(f"console{x}", 6, 24, 4, x, 0, 0, "acier")
    B(f"patte{x}", 6, 4, 30, x, 10, 0, "acier")
H("t1", 6, 384, 0, -4, 10, "rouille")
H("t2", 6, 384, 0, -4, 24, "acier")
H("t3", 4, 384, 0, 4, 16, "rouille")
for x in (-120, 100):  # brides
    H(f"bride{x}", 7.5, 4, x, -4, 10, "acier")
finish("kovna_pipe_run")
