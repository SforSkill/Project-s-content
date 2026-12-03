"""Boucle de jeu à partir du rendu SoundCraft : python finalize.py MIX.wav SORTIE.wav [SPECTRO.png]

Le rendu SoundCraft dure 34 s pour une boucle de 32 s : les 2 s de queue de réverbération sont
replacées sur le début (la boucle s'enchaîne sans coupure). Sortie mono 22,05 kHz 16 bits (le client
lit le WAV), crête à -3 dBFS ; le niveau d'écoute est réglé par le client.
"""
import sys
import wave

import numpy as np

LOOP = 32.0
OUT_SR = 22050


def read(path):
    with wave.open(path, "rb") as w:
        sr, ch = w.getframerate(), w.getnchannels()
        x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768
    return sr, x.reshape(-1, ch).mean(axis=1)


def main():
    sr, x = read(sys.argv[1])
    n = int(LOOP * sr)
    loop = x[:n].copy()
    tail = x[n:]
    loop[: tail.size] += tail  # la queue de la fin retombe sur le début
    # Rééchantillonnage simple : filtre passe-bas (moyenne glissante) puis interpolation.
    k = int(round(sr / OUT_SR))
    if k > 1:
        loop = np.convolve(np.concatenate([loop[-k:], loop]), np.ones(k) / k, "valid")[1:]
    t = np.linspace(0, loop.size, int(LOOP * OUT_SR), endpoint=False)
    y = np.interp(t, np.arange(loop.size), loop)
    y *= 10 ** (-3 / 20) / (np.abs(y).max() + 1e-9)
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(OUT_SR)
        w.writeframes((y * 32767).astype("<i2").tobytes())
    if len(sys.argv) > 3:  # spectrogramme pour le contrôle visuel
        from PIL import Image

        win, hop = 1024, 256
        frames = np.lib.stride_tricks.sliding_window_view(y, win)[::hop] * np.hanning(win)
        s = 20 * np.log10(np.abs(np.fft.rfft(frames, axis=1)) + 1e-6)
        s = np.clip((s - s.max() + 80) / 80, 0, 1).T[::-1]
        Image.fromarray((s * 255).astype(np.uint8)).resize((1200, 400)).save(sys.argv[3])
    print(f"{sys.argv[2]} : {y.size / OUT_SR:.1f} s, {OUT_SR} Hz mono")


if __name__ == "__main__":
    main()
