"""Outils communs aux histoires d'horreur en pixel art : minutage sur la voix, caméra, obscurité/lampe,
textes pixel, sous-titres mot à mot, rendu image par image, fondus en tramage, mixage voix + musique 8 bits."""
import os, json, re, subprocess, unicodedata
import numpy as np, cv2
from pixel import *
import chip

RED = (225, 40, 44); WHITE = (235, 235, 240); FPS = 24

class Story:
    def __init__(self, folder, offset=0.4, tail=2.2):
        self.D = folder; self.O = offset
        words = [w for w in json.load(open(os.path.join(folder, "words.json"))) if w[0] not in ("!", "?")]
        self.WT = [(w, a + offset, b + offset) for w, a, b in words]
        self.DUR = self.WT[-1][2] + tail

    @staticmethod
    def norm(x):
        x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn")
        return re.sub(r"[^a-z0-9]", "", x)

    def at(self, k, after=0.0, nth=1):
        """début du nth-ième mot qui commence par k (élision acceptée : d'armes, l'intérieur) après « after »"""
        k = self.norm(k); n = 0
        for w, a, b in self.WT:
            ww = self.norm(w)
            if a >= after - 1e-3 and (ww.startswith(k) or ww[1:].startswith(k)):
                n += 1
                if n == nth: return a
        raise KeyError(k)

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def dark(fr, cx, cy, r, amb=.22):
    yy, xx = np.mgrid[0:LH, 0:LW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    v = np.clip(1.15 - d, 0, 1); q = np.floor(v * 3 + BAYER[yy % 4, xx % 4]) / 3
    fr.a *= (amb + (1 - amb) * np.clip(q, 0, 1))[..., None]

def tint(fr, col, k):
    fr.a = fr.a * (1 - k) + (fr.a.mean(2, keepdims=True) / 255) * np.array(col, np.float32) * k

def cam(fr, cx, cy, zoom):
    w, h = LW / zoom, LH / zoom
    x0 = int(round(min(max(cx - w / 2, 0), LW - w))); y0 = int(round(min(max(cy - h / 2, 0), LH - h)))
    a = np.clip(fr.a[y0:y0 + int(h), x0:x0 + int(w)], 0, 255).astype(np.uint8)
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST)

def overlay(img, spr, x, y, scale=1.0):
    s = cv2.resize(spr, None, fx=SC * scale, fy=SC * scale, interpolation=cv2.INTER_NEAREST)
    h, w = s.shape[:2]; X, Y = int(x * SC - w / 2), int(y * SC - h / 2)
    xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if xa >= xb or ya >= yb: return
    ss = s[ya - Y:yb - Y, xa - X:xb - X]; m = ss[..., 3:4] > 0
    img[ya:yb, xa:xb] = np.where(m, ss[..., :3], img[ya:yb, xa:xb])

def recolor(spr, mapping):
    """change des couleurs de palette d'un sprite (ex. cheveux bruns -> gris)"""
    s = spr.copy()
    for a, b in mapping.items():
        m = np.all(s[..., :3] == np.array(PAL[a]), axis=2) & (s[..., 3] > 0); s[m, :3] = b
    return s

def render(st, shot, cuts, hook, pops, ending, out_name, music_events=None, hook_end=None):
    """shot(i, t) -> image 1080x1920 ; cuts = débuts des plans + fin ; hook = sprite texte du début ;
    pops = [(t, sprite, y)] ; ending = [(t, sprite, y)] textes qui restent jusqu'à la fin"""
    D = st.D; NF = int(st.DUR * FPS); NS = len(cuts) - 1
    groups, cur = [], []
    for w in st.WT:
        cur.append(w)
        if len(cur) >= 3 or re.search(r"[.,!?…:;]$", w[0]): groups.append(cur); cur = []
    if cur: groups.append(cur)
    cache = {}
    def subline(gi, wi):
        if (gi, wi) not in cache:
            parts = [ptext(x[0], 10, RED if j == wi else WHITE) for j, x in enumerate(groups[gi])]
            hh = max(p.shape[0] for p in parts); ww = sum(p.shape[1] for p in parts) + 2 * (len(parts) - 1)
            a = np.zeros((hh, ww, 4), np.uint8); x = 0
            for p in parts: a[:p.shape[0], x:x + p.shape[1]] = p; x += p.shape[1] + 2
            if ww > 170: a = cv2.resize(a, (170, int(hh * 170 / ww)), interpolation=cv2.INTER_NEAREST)
            cache[(gi, wi)] = a
        return cache[(gi, wi)]
    TILE = np.kron(BAYER, np.ones((SC * 2, SC * 2))); DITH = np.tile(TILE, (H // TILE.shape[0] + 1, W // TILE.shape[1] + 1))[:H, :W]
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(D, "v.mp4")], stdin=subprocess.PIPE)
    for f in range(NF):
        t = f / FPS; i = max(j for j in range(NS) if cuts[j] <= t)
        img = shot(i, t)
        if i > 0 and t - cuts[i] < .4:
            p = (t - cuts[i]) / .4; prev = shot(i - 1, t); img = np.where((DITH < p)[..., None], img, prev)
        if t < (hook_end if hook_end else cuts[1] - .2): overlay(img, hook, 90, 52, 1 if t > .3 else .5 + .5 * t / .3)
        for t0, spr, y in pops:
            if t0 <= t < t0 + 1.5: overlay(img, spr, 90 if isinstance(y, (int, float)) else y[0], y if isinstance(y, (int, float)) else y[1], 1 if t - t0 > .12 else .6 + .4 * (t - t0) / .12)
        for t0, spr, y in ending:
            if t >= t0: overlay(img, spr, 90, y)
        cv2.rectangle(img, (0, 0), (W, 12), (10, 8, 14), -1); cv2.rectangle(img, (0, 0), (int(W * t / st.DUR) // SC * SC, 12), RED, -1)
        for gi, g in enumerate(groups):
            if g[0][1] - .05 <= t < (groups[gi + 1][0][1] - .05 if gi + 1 < len(groups) else g[-1][2] + .6):
                wi = max([j for j, w in enumerate(g) if w[1] <= t + .02] or [0]); overlay(img, subline(gi, wi), 90, 286); break
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()
    chip.horror(st.DUR, music_events if music_events is not None else [p[0] for p in pops], os.path.join(D, "m.wav"))
    ms = int(st.O * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(D, "v.mp4"), "-i", os.path.join(D, "m.wav"), "-i", os.path.join(D, "voix.wav"),
                    "-filter_complex", f"[1:a]volume=0.6[m];[2:a]adelay={ms}|{ms},volume=1.6[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-b:v", "1600k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    os.path.join(D, out_name)], check=True)
    print("ok", out_name, round(st.DUR, 1))
