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


def horror(dur, events=(), path="horror.wav", seed=0):
    """ambiance horreur 8 bits originale : nappe grave, battements de cœur, boîte à musique en mineur, coups sourds sur les pops"""
    n = int(SR * (dur + 1)); out = np.zeros(n); t = np.arange(n) / SR
    out += .06 * np.where((t * 55) % 1 < .5, 1, -1) * (.6 + .4 * np.sin(t * .7))          # nappe carrée grave
    out += .04 * (2 * np.abs(2 * ((t * 58.3) % 1) - 1) - 1)                                # battement dissonant
    beat = 60 / 62
    for k in range(int(dur / beat) + 1):                                                   # cœur : boum-boum
        for off, v in ((0, .22), (.22, .15)):
            s = note(48, .18, "tri", v); i0 = int((k * beat + off) * SR); out[i0:i0 + len(s)] += s[:n - i0]
    box = [69, 72, 76, 75, 72, 69, 68, 71, 74, 72, 68, 64]                                   # boîte à musique (la mineur)
    step = .42
    for k in range(int(dur / step)):
        if (k // 12) % 2 == 0 or k % 3 == 0:
            s = note(hz(box[k % 12] + 12), .5, "tri", .05); i0 = int(k * step * SR); out[i0:i0 + len(s)] += s[:n - i0]
    for e in events:                                                                       # coup sourd + souffle
        s = note(40, .5, "tri", .35) + np.concatenate([note(0, .0, "noise", 0), note(90, .5, "noise", .08)])[:int(SR * .5)]
        i0 = int(e * SR); out[i0:i0 + len(s)] += s[:n - i0]
    out = out[:int(SR * dur)]; fade = int(SR * 1.5); out[-fade:] *= np.linspace(1, 0, fade)
    out = np.clip(out, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32000).astype(np.int16).tobytes())
    return path
