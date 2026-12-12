"""Test pixel art : le flocon géant (Montana, 1887). Modèle pour les prochaines cases en pixel art.
python3 -I flocon_pixel.py DOSSIER   (DOSSIER contient voix.wav et words.json)"""
import sys, os, json, re, math, subprocess, unicodedata
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import *
from pixel_scenes import town_bg, ranch_bg
import chip

D = sys.argv[1]; FPS = 24; O = 0.3
words = [w for w in json.load(open(os.path.join(D, "words.json"))) if w[0] not in ("!", "?")]
WT = [(w, a + O, b + O) for w, a, b in words]; DUR = WT[-1][2] + 1.6; NF = int(DUR * FPS)

def norm(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z0-9]", "", x)
def at(k, after=0):
    k = norm(k)
    for w, a, b in WT:
        if a >= after - 1e-3 and norm(w).startswith(k): return a
    raise KeyError(k)

T1 = at("janvier"); T2 = at("et", T1 + 1); T3 = at("cest", T2 + 1) if any(norm(w) == "cest" for w, _, _ in WT) else at("toujours") - .3
T4 = at("et", T3 + 1); T38 = at("trente"); TREC = at("record"); TPH = at("photo"); TSUB = at("abonne")
CUTS = [0, T1 - .1, T2 - .1, T3 - .1, T4 - .1, DUR]

TOWN = town_bg(); RANCH = ranch_bg()
snow_t, snow_r = Snow(80, 3), Snow(150, 5, wind=70)
FL_BIG = flake_sprite(15); FL_MED = flake_sprite(10, glow=False); FL_S = flake_sprite(6, glow=False)

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def blink(t, base): return 'blink' if (t % 3.1) < .12 else base
def wind(t): return 1 if int(t * 4) % 2 else -1

def cam(fr, cx, cy, zoom):
    w, h = LW / zoom, LH / zoom
    x0 = int(round(min(max(cx - w / 2, 0), LW - w))); y0 = int(round(min(max(cy - h / 2, 0), LH - h)))
    a = np.clip(fr.a[y0:y0 + int(h), x0:x0 + int(w)], 0, 255).astype(np.uint8)
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST)

def shot(i, t):
    k = t - CUTS[i]; fr = Frame()
    if i == 0:                                     # le flocon descend devant l'héroïne
        fr.a = TOWN.a.copy(); fr.glow(39, 166, 60, (255, 200, 110), .9 + .1 * math.sin(t * 9))
        y = 120 + 105 * ease(k / 2.6); x = 118 + 5 * math.sin(k * 2)
        fr.glow(x, y, 30, (140, 200, 255), .9); fr.blit(FL_BIG, x - 18, y - 18)
        fr.blit(PIZZA, 118, 256)
        hs = heroine(blink(t, 'open' if k < 1.3 else 'wide' if False else 'open'), 'calm' if k < 1.3 else 'gasp', 'down' if k < 1.3 else 'wide', 'stand', wind(t))
        fr.blit(hs, 72, 263 - hs.shape[0]); snow_t.draw(fr, t)
        return cam(fr, 100, 222, 2.2 + .3 * ease(k / 3))
    if i == 1:                                     # le ranch dans la tempête
        fr.a = RANCH.a.copy(); fr.glow(88, 173, 28 + 3 * math.sin(t * 11), (255, 180, 80), 1)
        for j, (x, y) in enumerate([(150, 40), (40, 90), (120, 10), (170, 120)]):
            yy = (y + 30 * k + 20 * j) % 230; fr.blit(FL_S, (x + 40 * k) % 190 - 10, yy)
        snow_r.draw(fr, t)
        return cam(fr, 90 - 10 * ease(k / 3), 175, 1.2 + .25 * ease(k / 3))
    if i == 2:                                     # le fermier attrape un flocon géant
        fr.a = RANCH.a.copy(); fr.glow(88, 173, 28 + 3 * math.sin(t * 11), (255, 180, 80), 1)
        up = t >= T38 - .3
        rc = rancher('blink' if (t % 2.7) < .1 else 'wide', 'gasp' if k > .5 else 'calm', 'up' if up else 'down')
        fr.blit(rc, 120, 228 - rc.shape[0])
        fy = 120 + 58 * ease((t - (T38 - 1.2)) / 1.2) if t < T38 + .1 else 178 + 2 * math.sin(t * 6)
        fr.glow(130, fy, 22, (150, 205, 255), .8); fr.blit(FL_MED, 130 - FL_MED.shape[1] // 2, fy - FL_MED.shape[0] // 2)
        snow_r.draw(fr, t)
        return cam(fr, 130, 200, 2.6)
    if i == 3:                                     # record : flocon posé à côté de la pizza
        fr.a = TOWN.a.copy(); fr.glow(39, 166, 60, (255, 200, 110), .9 + .1 * math.sin(t * 9))
        fr.glow(103, 258, 16, (140, 200, 255), .7); fr.blit(FL_S, 96, 251); fr.blit(PIZZA, 116, 256)
        hs = heroine(blink(t, 'open'), 'gasp' if t < TPH else 'calm', 'wide' if t < TPH else 'down', 'stand', wind(t))
        fr.blit(hs, 74, 263 - hs.shape[0]); snow_t.draw(fr, t)
        return cam(fr, 100, 240, 2.6)
    fr.a = TOWN.a.copy(); fr.glow(39, 166, 60, (255, 200, 110), .9 + .1 * math.sin(t * 9))   # fin : elle rit, clin d'œil
    e = 'happy' if k < 1.6 else ('wink' if int(k * 2) % 3 == 0 else 'open')
    hs = heroine(e, 'laugh' if k < 1.6 else 'smile', 'up' if k < 1.6 and int(k * 5) % 2 else 'down', 'stand', wind(t))
    fr.blit(hs, 74, 263 - hs.shape[0] - (2 if k < 1.6 and int(k * 5) % 2 else 0)); snow_t.draw(fr, t)
    return cam(fr, 82, 245, 3.6)

# ---------------------------------------------------------------- calques texte (taille constante : canevas 180x320 x6)
def overlay(img, spr, x, y, scale=1.0):
    """pose un sprite texte (coordonnées canevas) sur l'image finale, pixels de 6 px (x scale)"""
    s = cv2.resize(spr, None, fx=SC * scale, fy=SC * scale, interpolation=cv2.INTER_NEAREST)
    h, w = s.shape[:2]; X, Y = int(x * SC - w / 2), int(y * SC - h / 2)
    xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if xa >= xb or ya >= yb: return
    ss = s[ya - Y:yb - Y, xa - X:xb - X]; m = ss[..., 3:4] > 0
    img[ya:yb, xa:xb] = np.where(m, ss[..., :3], img[ya:yb, xa:xb])

GOLD = (255, 214, 120)
HOOK = ptext("UN FLOCON\nGRAND COMME\nUNE PIZZA ?!", 15, GOLD)
POPS = [(T1, ptext("JANVIER 1887", 15, GOLD), 70), (T1 + .9, ptext("MONTANA", 12), 92), (T38, ptext("38 CM !", 22, GOLD), 70),
        (TREC, ptext("RECORD\nDU MONDE", 15, GOLD), 70), (TPH, ptext("AUCUNE PHOTO...", 12), 112)]
CHIP = ptext("Tu y crois ?", 13, GOLD); SUBB = ptext("ABONNE-TOI !", 14, (255, 255, 255), (200, 36, 54))
groups, cur = [], []
for w in WT:
    cur.append(w)
    if len(cur) >= 3 or re.search(r"[.,!?…:;]$", w[0]): groups.append(cur); cur = []
if cur: groups.append(cur)
sub_cache = {}
def subline(gi, wi):
    if (gi, wi) not in sub_cache:
        parts = [ptext(x[0], 10, GOLD if j == wi else (255, 255, 255)) for j, x in enumerate(groups[gi])]
        hh = max(p.shape[0] for p in parts); ww = sum(p.shape[1] for p in parts) + 2 * (len(parts) - 1)
        a = np.zeros((hh, ww, 4), np.uint8); x = 0
        for p in parts: a[:p.shape[0], x:x + p.shape[1]] = p; x += p.shape[1] + 2
        if ww > 170: a = cv2.resize(a, (170, int(hh * 170 / ww)), interpolation=cv2.INTER_NEAREST)
        sub_cache[(gi, wi)] = a
    return sub_cache[(gi, wi)]

TILE = np.kron(BAYER, np.ones((SC * 2, SC * 2)))
DITH = np.tile(TILE, (H // TILE.shape[0] + 1, W // TILE.shape[1] + 1))[:H, :W]

proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(D, "px_v.mp4")], stdin=subprocess.PIPE)
for f in range(NF):
    t = f / FPS
    i = max(j for j in range(5) if CUTS[j] <= t)
    img = shot(i, t)
    if i > 0 and t - CUTS[i] < .35:                # fondu en tramage pixel (pas de flash)
        p = (t - CUTS[i]) / .35; prev = shot(i - 1, t); img = np.where((DITH < p)[..., None], img, prev)
    if t < CUTS[1] - .2:
        sc = 1 if t > .3 else .5 + .5 * (t / .3); overlay(img, HOOK, 90, 52, sc)
    for t0, spr, y in POPS:
        if t0 <= t < t0 + 1.6: overlay(img, spr, 90, y, 1 if t - t0 > .15 else .6 + .4 * (t - t0) / .15)
    tq = at("toi", T4 - .2)
    if t >= tq: overlay(img, CHIP, 90, 56)
    if t >= TSUB - .1: overlay(img, SUBB, 90, 80, 1 + .06 * (int(t * 4) % 2))
    cv2.rectangle(img, (0, 0), (W, 12), (22, 16, 32), -1); cv2.rectangle(img, (0, 0), (int(W * t / DUR) // SC * SC, 12), GOLD, -1)
    for gi, g in enumerate(groups):
        if g[0][1] - .05 <= t < (groups[gi + 1][0][1] - .05 if gi + 1 < len(groups) else g[-1][2] + .6):
            wi = max([j for j, w in enumerate(g) if w[1] <= t + .02] or [0]); overlay(img, subline(gi, wi), 90, 286); break
    proc.stdin.write(img.tobytes())
proc.stdin.close(); proc.wait()
chip.music(DUR, [T1, T38, TREC, TPH, TSUB], os.path.join(D, "px_m.wav"))
ms = int(O * 1000)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(D, "px_v.mp4"), "-i", os.path.join(D, "px_m.wav"), "-i", os.path.join(D, "voix.wav"),
                "-filter_complex", f"[1:a]volume=0.55[m];[2:a]adelay={ms}|{ms},volume=1.6[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-b:v", "1600k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                os.path.join(D, "test_pixel_flocon.mp4")], check=True)
print("ok", round(DUR, 1))
