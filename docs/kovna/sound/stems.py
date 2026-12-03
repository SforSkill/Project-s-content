"""Sources de l'ambiance de Kovna, synthétisées (aucun échantillon externe) : python stems.py DOSSIER

Écrit quatre pistes mono 44,1 kHz de 32 s, bouclables (fondu enchaîné de la fin sur le début) :
- vent.wav : bruit rose filtré, rafales lentes ;
- oiseaux.wav : gazouillis (balayages FM) de passereaux lointains, fin de printemps ;
- tole.wav : grincements et claquements de tôle et de câbles sous le vent ;
- gouttes.wav : gouttes d'eau dans la halle (résonances courtes).
Le mixage (niveaux, égaliseur, réverbération) se fait dans SoundCraft : voir README.md.
"""
import sys
import wave

import numpy as np

SR = 44100
DUR = 32.0
N = int(SR * DUR)
rng = np.random.default_rng(2026)


def lowpass(x, fc, order=3):
    """Passe-bas de Butterworth d'ordre `order` appliqué par FFT (circulaire, sans dépendance)."""
    f = np.fft.rfftfreq(x.size, 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / fc) ** (2 * order)), x.size)


def pink(n):
    # Voss simplifiée : somme de bruits blancs filtrés à plusieurs octaves.
    w = rng.standard_normal(n)
    return sum(lowpass(w, f) * (f ** -0.5) for f in (60, 240, 960, 3840)) / 2


def smooth_env(n, rate, lo, hi):
    k = max(2, int(DUR * rate))
    pts = rng.uniform(lo, hi, k + 1)
    pts[-1] = pts[0]  # bouclable
    return np.interp(np.linspace(0, k, n), np.arange(k + 1), pts)


def loopable(x, fade=1.5):
    f = int(SR * fade)
    out = x[:-f].copy()
    r = np.linspace(0, 1, f)
    out[:f] = out[:f] * r + x[-f:] * (1 - r)
    return out


def norm(x, peak=0.7):
    return x / (np.abs(x).max() + 1e-9) * peak


def vent():
    n = N + int(SR * 1.5)
    base = lowpass(pink(n), 700)
    gust = smooth_env(n, 0.25, 0.25, 1.0)
    whistle = lowpass(rng.standard_normal(n), 1800) - lowpass(rng.standard_normal(n), 1200)
    return norm(base * gust + 0.15 * whistle * gust ** 2)


def chirp(f0, f1, dur, vib):
    t = np.arange(int(SR * dur)) / SR
    f = np.linspace(f0, f1, t.size) + vib * np.sin(2 * np.pi * 38 * t)
    env = np.sin(np.pi * t / dur) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env


def oiseaux():
    n = N + int(SR * 1.5)
    x = np.zeros(n)
    t = 0.5
    while t < DUR - 1:
        f0 = rng.uniform(2600, 4200)
        for k in range(rng.integers(3, 8)):  # une phrase de 3 à 7 notes
            c = chirp(f0, f0 * rng.uniform(0.8, 1.35), rng.uniform(0.05, 0.14), rng.uniform(40, 220))
            i = int((t + k * 0.13) * SR)
            if i + c.size < n:
                x[i:i + c.size] += c * rng.uniform(0.3, 1.0)
        t += rng.uniform(1.5, 4.5)
    return norm(lowpass(x, 6000))


def tole():
    n = N + int(SR * 1.5)
    x = np.zeros(n)
    t = 1.0
    while t < DUR - 2:
        i = int(t * SR)
        if rng.random() < 0.6:  # grincement : partiels inharmoniques à hauteur glissante
            d = rng.uniform(0.6, 1.6)
            tt = np.arange(int(SR * d)) / SR
            f = rng.uniform(140, 320) * (1 + 0.08 * np.sin(2 * np.pi * rng.uniform(1, 3) * tt))
            s = sum(np.sin(2 * np.pi * np.cumsum(f * m) / SR) / m for m in (1, 2.76, 5.4))
            s *= np.sin(np.pi * tt / d) * (1 + 0.5 * rng.standard_normal(tt.size) * 0.1)
        else:  # claquement de tôle : bruit court et résonance grave
            d = 0.8
            tt = np.arange(int(SR * d)) / SR
            s = (rng.standard_normal(tt.size) * np.exp(-tt * 40)
                 + 0.6 * np.sin(2 * np.pi * rng.uniform(70, 110) * tt) * np.exp(-tt * 6))
        x[i:i + s.size] += s * rng.uniform(0.4, 1.0)
        t += rng.uniform(3.0, 7.0)
    return norm(x)


def gouttes():
    n = N + int(SR * 1.5)
    x = np.zeros(n)
    t = 0.3
    while t < DUR:
        tt = np.arange(int(SR * 0.12)) / SR
        f = rng.uniform(900, 1700) * (1 + 0.6 * np.exp(-tt * 60))  # « plic » montant
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 45)
        i = int(t * SR)
        if i + s.size < n:
            x[i:i + s.size] += s * rng.uniform(0.3, 1.0)
        t += rng.exponential(1.1) + 0.15
    return norm(x)


def write(path, x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    out = sys.argv[1]
    for name, fn in (("vent", vent), ("oiseaux", oiseaux), ("tole", tole), ("gouttes", gouttes)):
        write(f"{out}/{name}.wav", loopable(fn()))
        print(name)
