"""Case 9 — HORREUR en pixel art : le col Dyatlov (1959). Modèle pour la ligne « posts horreur ».
python3 -I dyatlov_pixel.py DOSSIER  (voix.wav + words.json)"""
import sys, os, json, re, math, random, subprocess, unicodedata
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import *
import chip

D = sys.argv[1]; FPS = 24; O = 0.4
words = [w for w in json.load(open(os.path.join(D, "words.json"))) if w[0] not in ("!", "?")]
WT = [(w, a + O, b + O) for w, a, b in words]; DUR = WT[-1][2] + 2.2; NF = int(DUR * FPS)
def norm(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z0-9]", "", x)
def at(k, after=0):
    k = norm(k)
    for w, a, b in WT:
        if a >= after - 1e-3 and (norm(w).startswith(k) or norm(w)[1:].startswith(k)): return a
    raise KeyError(k)
TF = at("fevrier"); TS = at("secours"); TC = at("cette"); TP = at("pendant"); TY = at("yeti"); TA = at("armes")
T21 = at("2021"); TM = at("mais", T21); TT = at("toi", TM); TO = at("oses")
CUTS = [0, TF - .1, TS - .1, TC - .1, TP - .1, T21 - .1, TM - .1, DUR]

# ------------------------------------------------------------ décor : la montagne la nuit
def mountain_bg(seed=7, red=0.0):
    fr = Frame(); sky(fr, (4, 6, 16), (22, 26, 46), stars=55, seed=seed)
    fr.glow(140, 52, 22, (200, 205, 220), 1.4); fr.rect(134, 46, 147, 59, (214, 218, 228)); fr.rect(140, 48, 144, 51, (190, 194, 206))  # lune
    for (yb, amp, col, ph) in [(150, 40, (30, 34, 58), 0), (185, 32, (42, 48, 74), 2), (215, 18, (60, 68, 98), 4)]:
        for x in range(LW):
            y = int(yb - amp * (.5 + .5 * math.sin(x / 23 + ph)) * (.6 + .4 * math.sin(x / 9 + ph * 2)))
            fr.a[y:, x] = col
            fr.a[y:y + 2, x] = tuple(min(255, c + 60) for c in col)                    # crête enneigée
    for y in range(215, LH):                                                            # pente enneigée tramée
        for x in range(LW):
            v = (y - 215) / 105 + BAYER[y % 4, x % 4] * .25
            fr.a[y, x] = (96 + 50 * min(v, 1), 106 + 50 * min(v, 1), 140 + 40 * min(v, 1))
    r = random.Random(seed)
    for _ in range(7):                                                                  # arbres morts
        x = r.randrange(LW); y = r.randrange(205, 235); h = r.randint(14, 26)
        fr.rect(x, y - h, x + 1, y, (14, 14, 24))
        for k in range(3): yy = y - h + 3 + 5 * k; fr.rect(x - 3 + k, yy, x, yy + 1, (14, 14, 24)); fr.rect(x + 1, yy + 2, x + 4 - k, yy + 3, (14, 14, 24))
    return fr

TENT = parse([
"......kk......",
".....kXXk.....",
"....kXXXXk....",
"...kXXxXXXk...",
"..kXXxxXXXXk..",
".kXXXxx.XXXXk.",
"kXXXXx...XXXXk",
"kkkkkkkkkkkkkk",
]) if False else None
def tent_sprite(cut=0.0):
    """tente (toile ocre) ; cut = ouverture de la déchirure 0..1"""
    rows = []
    for y in range(14):
        half = y + 1; row = ['.'] * 30
        for x in range(15 - half, 15 + half): row[x] = 'L' if x < 15 else 'l'
        rows.append("".join(row))
    a = parse(rows)
    if cut > 0:
        n = int(1 + cut * 9)
        for y in range(3, 3 + n): a[y + 1, 18 + (y % 2), :3] = (6, 6, 10); a[y + 1, 19, :3] = (6, 6, 10)
    return a

def hiker(phase):
    rows = ["..S..", ".SSS.", ".CRC.", "CCCCC", ".CCC.", ".J.J." if phase else "J...J", ".W.W." if phase else "W...W"]
    return parse(rows)
YETI = parse(["...KKKK...", "..KKKKKK..", "..KEKKEK..", "..KKKKKK..", ".KKKKKKKK.", "KKKKKKKKKK", "KK.KKKK.KK", "KK.KKKK.KK", "K..KKKK..K", "...KKKK...", "...KK.KK..", "..KKK.KKK."])
YETI[..., :3] = np.where(YETI[..., 3:4] > 0, np.array((8, 8, 14)), 0)
for (yy, xx) in ((3, 4), (3, 7)): YETI[yy, xx, :3] = (220, 40, 40)

BG = mountain_bg(); SNOW = Snow(110, 9, wind=-25)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)

def dark(fr, cx, cy, r, amb=.22):
    """obscurité + lampe torche tramée"""
    yy, xx = np.mgrid[0:LH, 0:LW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
    v = np.clip(1.15 - d, 0, 1); q = np.floor(v * 3 + BAYER[yy % 4, xx % 4]) / 3
    fr.a *= (amb + (1 - amb) * np.clip(q, 0, 1))[..., None]

def cam(fr, cx, cy, zoom):
    w, h = LW / zoom, LH / zoom
    x0 = int(round(min(max(cx - w / 2, 0), LW - w))); y0 = int(round(min(max(cy - h / 2, 0), LH - h)))
    a = np.clip(fr.a[y0:y0 + int(h), x0:x0 + int(w)], 0, 255).astype(np.uint8)
    return cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST)

def shot(i, t):
    k = t - CUTS[i]; fr = Frame(); fr.a = BG.a.copy()
    if i == 0:                                   # ils fuient la tente
        fr.blit(tent_sprite(1), 120, 222)
        for j in range(9):
            x = 118 - (k * 18 + j * 7) ; y = 234 + (j % 3) * 4 + k * 3
            if x > -6: fr.blit(hiker(int(t * 8 + j) % 2), x, y)
        SNOW.draw(fr, t); dark(fr, 100, 235, 70, .3)
        return cam(fr, 105, 230, 2.2)
    if i == 1:                                   # le campement au loin, la lumière s'éteint
        on = 1 if k < (CUTS[2] - CUTS[1]) * .7 or int(k * 10) % 3 else 0
        fr.blit(tent_sprite(0), 120, 222)
        if on: fr.glow(135, 230, 18, (255, 170, 70), 1)
        SNOW.draw(fr, t)
        return cam(fr, 110 + 10 * ease(k / 4), 190, 1.15 + .3 * ease(k / 4))
    if i == 2:                                   # la lampe torche découvre la tente lacérée
        fr.blit(tent_sprite(min(1, .4 + k / 2)), 120, 222)
        for j in range(12): fr.rect(118 - j * 6, 238 + (j % 2) * 3, 121 - j * 6, 240 + (j % 2) * 3, (34, 38, 56))   # traces de pas
        SNOW.draw(fr, t); lx = 60 + 75 * ease(k / 1.8); dark(fr, lx, 232, 22, .12)
        return cam(fr, 120, 232, 3.2)
    if i == 3:                                   # la montagne de la mort (ciel qui rougit lentement)
        p = ease(k / 2.5); fr.a[:150] = fr.a[:150] * (1 - .5 * p) + np.array((90, 8, 14)) * .5 * p
        SNOW.draw(fr, t)
        return cam(fr, 90, 150, 1.0 + .15 * ease(k / 4))
    if i == 4:                                   # yéti ? armes secrètes ?
        x = -12 + 60 * (k / max(.1, CUTS[5] - CUTS[4])) ; fr.blit(YETI, x + 40, 190 - 10)
        SNOW.draw(fr, t); dark(fr, 90, 190, 90, .45)
        return cam(fr, 90, 195, 1.8)
    if i == 5:                                   # 2021 : une petite plaque de neige glisse
        fr.blit(tent_sprite(0), 120, 222)
        p = ease(k / 2.2); sx, sy = 150 - 28 * p, 196 + 26 * p
        pts = np.array([[sx, sy], [sx + 22, sy - 6], [sx + 26, sy + 4], [sx + 4, sy + 10]], np.int32)
        m = np.zeros((LH, LW), np.uint8); cv2.fillPoly(m, [pts], 1); fr.a[m > 0] = (226, 232, 246)
        for j in range(18): fr.rect(int(sx + j * 1.7), int(sy + 10 + (j * 7) % 5), int(sx + j * 1.7) + 1, int(sy + 11 + (j * 7) % 5), (240, 244, 255))
        SNOW.draw(fr, t)
        return cam(fr, 135, 220, 2.6)
    for j in range(16): fr.rect(118 - j * 7, 240 + (j % 2) * 3, 121 - j * 7, 242 + (j % 2) * 3, (34, 38, 56))     # fin : les traces dans le noir
    SNOW.draw(fr, t); dark(fr, 120 - 50 * ease(k / 4), 240, 30 * (1 - .6 * ease(k / 5)) + 4, .08)
    return cam(fr, 90, 236, 2.4)

def overlay(img, spr, x, y, scale=1.0):
    s = cv2.resize(spr, None, fx=SC * scale, fy=SC * scale, interpolation=cv2.INTER_NEAREST)
    h, w = s.shape[:2]; X, Y = int(x * SC - w / 2), int(y * SC - h / 2)
    xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if xa >= xb or ya >= yb: return
    ss = s[ya - Y:yb - Y, xa - X:xb - X]; m = ss[..., 3:4] > 0
    img[ya:yb, xa:xb] = np.where(m, ss[..., :3], img[ya:yb, xa:xb])

RED = (225, 40, 44); WHITE = (235, 235, 240)
HOOK = ptext("ILS ONT FUI\nLEUR TENTE\nEN PLEINE NUIT", 14, RED)
POPS = [(TF, ptext("FÉVRIER 1959", 15, RED), 60), (TF + 1.0, ptext("MONTS OURAL", 11, WHITE), 80),
        (at("decoupee"), ptext("DÉCOUPÉE\nDE L'INTÉRIEUR", 13, RED), 62),
        (at("mort"), ptext("LA MONTAGNE\nDE LA MORT", 16, RED), 60),
        (TY, ptext("YÉTI ?", 18, WHITE), 60), (TA, ptext("ARMES SECRÈTES ?", 12, WHITE), 84),
        (T21, ptext("2021", 18, WHITE), 58), (at("avalanche"), ptext("UNE AVALANCHE ?", 13, RED), 80)]
CHIP = ptext("Avalanche ou mystère ?", 11, WHITE); OSE = ptext("SI TU OSES...", 16, RED)
groups, cur = [], []
for w in WT:
    cur.append(w)
    if len(cur) >= 3 or re.search(r"[.,!?…:;]$", w[0]): groups.append(cur); cur = []
if cur: groups.append(cur)
sub_cache = {}
def subline(gi, wi):
    if (gi, wi) not in sub_cache:
        parts = [ptext(x[0], 10, RED if j == wi else WHITE) for j, x in enumerate(groups[gi])]
        hh = max(p.shape[0] for p in parts); ww = sum(p.shape[1] for p in parts) + 2 * (len(parts) - 1)
        a = np.zeros((hh, ww, 4), np.uint8); x = 0
        for p in parts: a[:p.shape[0], x:x + p.shape[1]] = p; x += p.shape[1] + 2
        if ww > 170: a = cv2.resize(a, (170, int(hh * 170 / ww)), interpolation=cv2.INTER_NEAREST)
        sub_cache[(gi, wi)] = a
    return sub_cache[(gi, wi)]

TILE = np.kron(BAYER, np.ones((SC * 2, SC * 2))); DITH = np.tile(TILE, (H // TILE.shape[0] + 1, W // TILE.shape[1] + 1))[:H, :W]
proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", os.path.join(D, "v.mp4")], stdin=subprocess.PIPE)
NS = len(CUTS) - 1
for f in range(NF):
    t = f / FPS; i = max(j for j in range(NS) if CUTS[j] <= t)
    img = shot(i, t)
    if i > 0 and t - CUTS[i] < .4:
        p = (t - CUTS[i]) / .4; prev = shot(i - 1, t); img = np.where((DITH < p)[..., None], img, prev)
    if t < CUTS[1] - .2: overlay(img, HOOK, 90, 52, 1 if t > .3 else .5 + .5 * t / .3)
    for t0, spr, y in POPS:
        if t0 <= t < t0 + 1.7: overlay(img, spr, 90, y, 1 if t - t0 > .15 else .6 + .4 * (t - t0) / .15)
    if t >= TT - .1: overlay(img, CHIP, 90, 56)
    if t >= TO - .1: overlay(img, OSE, 90, 80)
    if t >= TO + .9: overlay(img, ptext("ABONNE-TOI", 12, WHITE, (150, 20, 26)), 90, 102)
    cv2.rectangle(img, (0, 0), (W, 12), (10, 8, 14), -1); cv2.rectangle(img, (0, 0), (int(W * t / DUR) // SC * SC, 12), RED, -1)
    for gi, g in enumerate(groups):
        if g[0][1] - .05 <= t < (groups[gi + 1][0][1] - .05 if gi + 1 < len(groups) else g[-1][2] + .6):
            wi = max([j for j, w in enumerate(g) if w[1] <= t + .02] or [0]); overlay(img, subline(gi, wi), 90, 286); break
    proc.stdin.write(img.tobytes())
proc.stdin.close(); proc.wait()
chip.horror(DUR, [t0 for t0, _, _ in POPS], os.path.join(D, "m.wav"))
ms = int(O * 1000)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(D, "v.mp4"), "-i", os.path.join(D, "m.wav"), "-i", os.path.join(D, "voix.wav"),
                "-filter_complex", f"[1:a]volume=0.6[m];[2:a]adelay={ms}|{ms},volume=1.6[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]",
                "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-b:v", "1600k", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                os.path.join(D, "case09a.mp4")], check=True)
print("ok", round(DUR, 1))
