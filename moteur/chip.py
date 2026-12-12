"""Musique chiptune originale (ondes carrées / triangle façon console 8 bits) + bips sur les mots-clés."""
import numpy as np, wave

SR = 44100
def note(f, d, kind="sq", vol=.2, duty=.5):
    t = np.arange(int(SR * d)) / SR
    if f <= 0: return np.zeros_like(t)
    if kind == "sq": w = np.where((t * f) % 1 < duty, 1.0, -1.0)
    elif kind == "tri": w = 2 * np.abs(2 * ((t * f) % 1) - 1) - 1
    else: w = np.random.default_rng(1).uniform(-1, 1, len(t))
    env = np.minimum(1, t / .005) * np.exp(-t * (3 if kind != "noise" else 30))
    return w * env * vol

def hz(n): return 440 * 2 ** ((n - 69) / 12)

def music(dur, events=(), path="chip.wav", bpm=128, seed=0):
    beat = 60 / bpm; step = beat / 2; n = int(dur / step) + 2
    out = np.zeros(int(SR * (dur + 1)))
    prog = [[60, 64, 67, 72], [57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67]]     # Do La Fa Sol
    mel = [72, 76, 79, 76, 74, 72, 74, 76, 69, 72, 76, 72, 71, 69, 71, 74]
    for i in range(n):
        t0 = int(i * step * SR); ch = prog[(i // 8) % 4]
        a = note(hz(ch[i % 4] + 12), step * .9, "sq", .045, .25)               # arpège
        b = note(hz(ch[0] - 12), step * .95, "tri", .12) if i % 2 == 0 else 0  # basse
        m = note(hz(mel[i % 16]), step * .8, "sq", .035, .5) if (i // 32) % 2 == 1 and i % 2 == 0 else 0
        k = note(60, .06, "noise", .05) if i % 4 == 2 else 0                  # caisse claire
        for s in (a, b, m, k):
            if isinstance(s, np.ndarray): out[t0:t0 + len(s)] += s[:len(out) - t0]
    for t in events:                                                          # « bip » montant sur les pops
        s = np.concatenate([note(hz(84), .05, "sq", .12), note(hz(91), .08, "sq", .12)]); i0 = int(t * SR)
        out[i0:i0 + len(s)] += s[:len(out) - i0]
    out = out[:int(SR * dur)]; fade = int(SR * 1.2); out[-fade:] *= np.linspace(1, 0, fade)
    out = np.clip(out, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32000).astype(np.int16).tobytes())
    return path
