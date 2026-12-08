"""Améliorations communes : musique plus riche et plus présente, post-traitement « ciné » (bloom, bokeh doré au premier plan,
lueur de bougie, poussière lumineuse, étalonnage)."""
import math, wave
import numpy as np
from PIL import Image, ImageFilter
from advent import W, H, sprite

SR = 44100


# ------------------------------------------------------------------ musique
def music(events, dur, path, seed=4):
    """events : dict nom -> temps (s). Arrangement : boîte à musique + cordes douces + basse + cloches de traîneau + pulsation."""
    n = int(SR * dur); out = np.zeros((n, 2), np.float32); rng = np.random.default_rng(seed)
    tt = np.arange(n) / SR

    def place(sig, at, g=1., pan=0.):
        i = int(at * SR)
        if i < 0 or i >= n: return
        m = min(len(sig), n - i); s = sig[:m] * g
        out[i:i + m, 0] += s * (1 - max(0, pan)); out[i:i + m, 1] += s * (1 + min(0, pan))

    def mbox(f, d=1.6, a=.11):
        t = np.arange(int(SR * d)) / SR
        return (a * np.exp(-t * 3.0) * (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6)
                                         + .25 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t * 9))).astype(np.float32)

    def pluck(f, d=1.2, a=.08):
        t = np.arange(int(SR * d)) / SR
        return (a * np.exp(-t * 4) * np.sign(np.sin(2 * np.pi * f * t)) * (.3 + .7 * np.exp(-t * 12))).astype(np.float32) * .5 + mbox(f, d, a * .5)

    # Douce nuit / Il est né... : on alterne deux mélodies du domaine public (Douce nuit, Mon beau sapin)
    N = {"C": 523.3, "D": 587.3, "E": 659.3, "F": 698.5, "G": 784, "A": 880, "B": 987.8, "C'": 1046.5, "D'": 1174.7, "E'": 1318.5, "G3": 392, "A3": 440, "B3": 493.9}
    sapin = [("G3", 1), ("C", .75), ("C", .25), ("C", 1.5), ("D", .5), ("E", .75), ("E", .25), ("E", 1.5), ("E", .5), ("D", .5), ("E", .5), ("F", 1), ("B3", 1), ("D", 1), ("C", 2),
             ("G", .5), ("G", .5), ("E", .5), ("A", 1.5), ("G", .5), ("G", .5), ("F", .5), ("F", 1.5), ("F", .5), ("F", .5), ("D", .5), ("G", 1.5), ("F", .5), ("F", .5), ("E", .5), ("E", 2)]
    bt = .42
    start = events.get("pere", .5)
    t = start
    chords = [(261.6, 329.6, 392), (220, 261.6, 329.6), (174.6, 220, 261.6), (196, 246.9, 293.7)]  # C Am F G
    ci = 0
    while t < dur:
        for note, d in sapin:
            if t >= dur: break
            place(mbox(N[note]), t, 1, -.2); place(mbox(N[note] * 2, 1.0, .035), t, 1, .3)
            t += d * bt
    # nappe de cordes + basse, accords toutes les 4 temps
    t = start
    while t < dur:
        ch = chords[ci % 4]; ln = 4 * bt; k = int(ln * SR)
        seg = np.arange(k) / SR
        env = np.clip(seg / .4, 0, 1) * np.clip((ln - seg) / .4, 0, 1)
        pad = sum(np.sin(2 * np.pi * f * seg + .3 * np.sin(2 * np.pi * 5 * seg)) + .5 * np.sin(2 * np.pi * f * 1.003 * seg) for f in ch) * .02 * env
        bass = (np.sin(2 * np.pi * ch[0] / 2 * seg) + .3 * np.sin(2 * np.pi * ch[0] * seg)) * .07 * np.exp(-seg * 1.2)
        place((pad + bass).astype(np.float32), t)
        for b in range(4):  # arpège pincé
            place(pluck(ch[b % 3] * 2, .8, .03), t + b * bt, 1, (-.5 if b % 2 else .5))
        t += ln; ci += 1
    # pulsation : kick doux + grelots de traîneau
    for b_ in np.arange(start, dur, bt):
        k_ = np.arange(int(SR * .22)) / SR
        if int((b_ - start) / bt + .5) % 2 == 0:
            place((np.sin(2 * np.pi * (52 + 80 * np.exp(-k_ * 30)) * k_) * np.exp(-k_ * 16) * .28).astype(np.float32), b_)
        jb = int(SR * .12); jn = rng.normal(0, 1, jb).astype(np.float32)
        jn = np.convolve(jn, [1, -1], "same") * np.exp(-np.linspace(0, 6, jb)) * .035
        place(jn, b_ + bt / 2, 1, .4)

    def noise(d, a, sm=18):
        k_ = int(SR * d); x = rng.normal(0, 1, k_).astype(np.float32); x = np.convolve(x, np.ones(sm) / sm, "same")
        return x * np.sin(np.linspace(0, np.pi, k_)) ** 2 * a
    def chime(a=.12):
        s = np.zeros(int(SR * 1.6), np.float32)
        for i, f in enumerate((1568, 2093, 2637, 3136)):
            k_ = np.arange(len(s) - i * 1800) / SR; s[i * 1800:] += a * np.sin(2 * np.pi * f * k_) * np.exp(-k_ * 4)
        return s
    def pop(f=600, a=.22):
        k_ = np.arange(int(SR * .18)) / SR; return (a * np.sin(2 * np.pi * f * k_ * (1 + 2 * np.exp(-k_ * 40))) * np.exp(-k_ * 22)).astype(np.float32)
    def boom(a=.45):
        k_ = np.arange(int(SR * .5)) / SR; return (a * np.sin(2 * np.pi * (40 + 70 * np.exp(-k_ * 20)) * k_) * np.exp(-k_ * 6)).astype(np.float32)
    place(noise(.6, .3, 6), events.get("att", .4) - .2); place(boom(.5), events.get("att", .4)); place(chime(.1), events.get("att", .4) + .1)
    for name, tm in events.items():
        if name in ("att",): continue
        if name in ("toi",): place(noise(.5, .3), tm - .2); continue
        if name.startswith("big"): place(boom(.35), tm); place(chime(.11), tm + .02); continue
        place(pop(500 + (hash(name) % 6) * 90, .2), tm)
    # réverb simple + mastering
    for d_, g in ((.031, .3), (.047, .25), (.071, .2), (.113, .15)):
        k = int(SR * d_); out[k:] += out[:-k][:, ::-1] * g
    fade = np.clip((dur - tt) / 1.2, 0, 1)[:, None]
    out = np.tanh(out * 1.4) * .85 * fade
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())


MIX = ("[2:a]aresample=44100,adelay={ms}:all=1,highpass=f=80,volume=1.5,pan=stereo|c0=c0|c1=c0,asplit=2[vsc][vmix];"
       "[1:a]volume=0.85[m];[m][vsc]sidechaincompress=threshold=0.06:ratio=2.5:attack=20:release=400[duck];"
       "[duck][vmix]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")


# ------------------------------------------------------------------ image
R = np.random.default_rng(11)
_BOK = []
for _ in range(9):
    side = R.choice([-1, 1]); x = W / 2 + side * R.uniform(380, 620); y = R.uniform(1250, 1900)
    r = R.uniform(70, 160)
    s = int(r * 2 + 6); yy, xx = np.mgrid[:s, :s] - s / 2; d = np.sqrt(xx * xx + yy * yy) / r
    v = np.clip((1 - d) * r / 4, 0, 1) * (.6 + .4 * np.clip((d - .75) / .25, 0, 1))
    col = np.array([(1, .78, .45), (1, .9, .7), (1, .6, .35)][R.integers(0, 3)], np.float32)
    _BOK.append((x, y, R.uniform(0, 6.3), (v[..., None] * col).astype(np.float32)))
_DUST = [(R.uniform(0, W), R.uniform(0, H), R.uniform(-8, 8), R.uniform(-14, -4), R.uniform(0, 6.3), R.choice([2, 3, 4])) for _ in range(70)]
_DS = {r: sprite(r, (255, 225, 170), False) for r in (2, 3, 4)}
yv, xv = np.mgrid[0:H, 0:W]
_CANDLE = np.exp(-(((xv - W / 2) / 650) ** 2 + ((yv - 1850) / 300) ** 2)).astype(np.float32)[..., None] * np.array([.16, .09, .03], np.float32)
_VIG = np.clip(1.12 - .38 * (((xv - W / 2) / (W / 2)) ** 2 * .8 + ((yv - H * .48) / (H / 2)) ** 2 * .6), .6, 1).astype(np.float32)[..., None]
del yv, xv


def _add(fr, arr, cx, cy, a):
    h, w = arr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa < xb and ya < yb: fr[ya:yb, xa:xb] += arr[ya - y0:yb - y0, xa - x0:xb - x0] * a


def post(fr, t):
    """fr : float32 HxWx3 (0..1+) -> image finale plus « ciné »."""
    fr = fr + _CANDLE * (.85 + .15 * math.sin(t * 7) * math.sin(t * 3.1))
    for (x, y, vx, vy, ph, r) in _DUST:
        xx = (x + vx * t + 15 * math.sin(t * .5 + ph)) % W; yy = (y + vy * t) % H
        _add(fr, _DS[r], xx, yy, .35 + .3 * math.sin(t * 2 + ph))
    # bloom
    u8 = Image.fromarray((np.clip(fr, 0, 1) * 255).astype(np.uint8))
    sm = u8.resize((W // 6, H // 6), Image.BILINEAR)
    hi = np.clip(np.asarray(sm, np.float32) / 255 - .8, 0, 1) * 3.5
    hiI = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8))
    b1 = np.asarray(hiI.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR), np.float32) / 255
    b2 = np.asarray(hiI.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR), np.float32) / 255
    fr = fr + b1 * .14 + b2 * .22 * np.array([1, .85, .7], np.float32)
    # bokeh doré flou au premier plan (guirlande hors champ)
    for (x, y, ph, arr) in _BOK:
        _add(fr, arr, x + 10 * math.sin(t * .3 + ph), y, .16 + .06 * math.sin(t * 1.3 + ph))
    # étalonnage : ombres bleu nuit, hautes lumières chaudes, compression douce
    k = .85; ex = np.maximum(fr - k, 0); fr = np.where(fr > k, k + ex / (1 + ex * 2.2), fr)
    lum = fr.mean(-1, keepdims=True); fr = lum + (fr - lum) * 1.1
    fr = fr * np.array([1.02, 1.0, .98], np.float32) + (1 - fr) * np.array([0, .005, .02], np.float32)
    return np.clip(fr * _VIG, 0, 1)
