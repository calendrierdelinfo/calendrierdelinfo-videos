"""Rendu des histoires d'horreur pixel art v2 : ouverture de la case du calendrier, minutage sur la voix,
textes, sous-titres fins (pixels de 4 px), fondus en tramage, musique horreur 8 bits, mixage."""
import os, json, re, subprocess, unicodedata
import numpy as np, cv2
from px2 import *
import chip

RED = (232, 46, 52); WHITE = (238, 236, 244); GOLD = (250, 206, 110); FPS = 24

class Story:
    def __init__(self, folder, offset=1.3, tail=2.2):
        """offset : la voix démarre après l'ouverture de la case (1,3 s)"""
        self.D = folder; self.O = offset
        words = [w for w in json.load(open(os.path.join(folder, "words.json"))) if w[0] not in ("!", "?")]
        self.WT = [(w, a + offset, b + offset) for w, a, b in words]; self.DUR = self.WT[-1][2] + tail
    @staticmethod
    def norm(x):
        x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z0-9]", "", x)
    def at(self, k, after=0.0, nth=1):
        k = self.norm(k); n = 0
        for w, a, b in self.WT:
            ww = self.norm(w)
            if a >= after - 1e-3 and (ww.startswith(k) or ww[1:].startswith(k)):
                n += 1
                if n == nth: return a
        raise KeyError(k)

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def zoom2(img, cx, cy):
    """gros plan x2 (pixels de 16 px, toujours nets) centré sur (cx, cy) en coordonnées canevas"""
    x0 = int(min(max(cx * SC - W / 4, 0), W / 2)); y0 = int(min(max(cy * SC - H / 4, 0), H / 2))
    return cv2.resize(img[y0:y0 + H // 2, x0:x0 + W // 2], (W, H), interpolation=cv2.INTER_NEAREST)

def door_intro(img, t, num, dur=1.2):
    """la case n°NN du calendrier s'ouvre (porte en bois qui pivote) sur la première image"""
    if t >= dur: return img
    p = ease(t / dur); out = img.copy()
    dw = int(W * (1 - p))                                    # largeur visible de la porte
    if dw > 0:
        door = np.zeros((H, W, 3), np.uint8); door[:] = (120, 26, 36)
        for y in range(0, H, 64): door[y:y + 8] = (96, 18, 28)
        cv2.rectangle(door, (60, 60), (W - 60, H - 60), (176, 132, 64), 16)
        num_s = ptext(str(num), 60, GOLD, (60, 30, 20)); s = cv2.resize(num_s, None, fx=SC, fy=SC, interpolation=cv2.INTER_NEAREST)
        h, w = s.shape[:2]; m = s[..., 3:4] > 0; y0, x0 = H // 2 - h // 2, W // 2 - w // 2
        door[y0:y0 + h, x0:x0 + w] = np.where(m, s[..., :3], door[y0:y0 + h, x0:x0 + w])
        door = cv2.resize(door, (max(1, dw), H), interpolation=cv2.INTER_NEAREST)
        shade = 1 - .5 * p; out[:, :dw] = (door * shade).astype(np.uint8)
    return out

def render(st, shot, cuts, hook, pops, ending, out_name, num, music_events=None, hook_end=None):
    D = st.D; NF = int(st.DUR * FPS); NS = len(cuts) - 1
    groups, cur = [], []
    for w in st.WT:
        cur.append(w)
        if len(cur) >= 3 or re.search(r"[.,!?…:;]$", w[0]): groups.append(cur); cur = []
    if cur: groups.append(cur)
    cache = {}
    def subline(gi, wi):
        if (gi, wi) not in cache:
            parts = [ptext(x[0], 16, RED if j == wi else WHITE, thin=True) for j, x in enumerate(groups[gi])]
            hh = max(p.shape[0] for p in parts); ww = sum(p.shape[1] for p in parts) + 4 * (len(parts) - 1)
            a = np.zeros((hh, ww, 4), np.uint8); x = 0
            for p in parts: a[:p.shape[0], x:x + p.shape[1]] = p; x += p.shape[1] + 4
            if ww > 250: a = cv2.resize(a, (250, int(hh * 250 / ww)), interpolation=cv2.INTER_NEAREST)
            cache[(gi, wi)] = a
        return cache[(gi, wi)]
    BRAND = ptext(f"LE CALENDRIER DE L'INFO · CASE {num}", 12, GOLD, thin=True)
    TILE = np.kron(BAYER, np.ones((SC * 2, SC * 2))); DITH = np.tile(TILE, (H // TILE.shape[0] + 1, W // TILE.shape[1] + 1))[:H, :W]
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(D, "v.mp4")], stdin=subprocess.PIPE)
    for f in range(NF):
        t = f / FPS; i = max(j for j in range(NS) if cuts[j] <= t)
        img = shot(i, t)
        if i > 0 and t - cuts[i] < .4:
            p = (t - cuts[i]) / .4; prev = shot(i - 1, t); img = np.where((DITH < p)[..., None], img, prev)
        img = door_intro(img, t, num)
        if t >= 1.2:
            overlay(img, BRAND, 67, 9, .5)
            if t < (hook_end or cuts[1] - .2): overlay(img, hook, 67, 40, 1 if t > 1.5 else .5 + .5 * (t - 1.2) / .3)
        for t0, spr, y in pops:
            x, yy = (67, y) if isinstance(y, (int, float)) else y
            if t0 <= t < t0 + 1.5: overlay(img, spr, x, yy, 1 if t - t0 > .12 else .6 + .4 * (t - t0) / .12)
        for t0, spr, y in ending:
            if t >= t0: overlay(img, spr, 67, y)
        cv2.rectangle(img, (0, 0), (W, 8), (10, 8, 14), -1); cv2.rectangle(img, (0, 0), (int(W * t / st.DUR) // SC * SC, 8), RED, -1)
        for gi, g in enumerate(groups):
            if g[0][1] - .05 <= t < (groups[gi + 1][0][1] - .05 if gi + 1 < len(groups) else g[-1][2] + .6):
                wi = max([j for j, w in enumerate(g) if w[1] <= t + .02] or [0]); overlay(img, subline(gi, wi), 67, 214, .5); break
        proc.stdin.write(img.tobytes())
    proc.stdin.close(); proc.wait()
    ev = music_events if music_events is not None else [p[0] for p in pops]
    chip.horror(st.DUR, [.05] + list(ev), os.path.join(D, "m.wav"))
    ms = int(st.O * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(D, "v.mp4"), "-i", os.path.join(D, "m.wav"), "-i", os.path.join(D, "voix.wav"),
                    "-filter_complex", f"[1:a]volume=0.6[m];[2:a]adelay={ms}|{ms},volume=1.6[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-b:v", "2200k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                    os.path.join(D, out_name)], check=True)
    print("ok", out_name, round(st.DUR, 1))
