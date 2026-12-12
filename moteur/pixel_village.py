"""Style PIXEL ART (8-bit) : rendu en 270x480 agrandi x4 (pixels nets), musique chiptune, voix + sous-titres karaoké pixel."""
import math, json, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LW, LH, SC, FPS = 270, 480, 4, 30
W, H = LW * SC, LH * SC
FD = "/home/claude/fonts/"
PS = lambda s: ImageFont.truetype(FD + "PressStart.ttf", s)
SK = lambda s: ImageFont.truetype(FD + "SilkscreenB.ttf", s)
R = np.random.default_rng(3)

# palette (inspirée PICO-8, version nuit d'hiver)
C = dict(k=(10, 10, 24), n1=(17, 22, 52), n2=(29, 35, 82), n3=(48, 44, 110), v=(83, 60, 140), w=(255, 241, 232), s=(194, 195, 199),
         g=(95, 87, 79), y=(255, 236, 39), o=(255, 163, 0), r=(255, 0, 77), dr=(126, 37, 83), br=(171, 82, 54), dg=(0, 135, 81),
         lg=(0, 228, 54), b=(41, 173, 255), lb=(131, 118, 156), p=(255, 119, 168), pe=(255, 204, 170), sn=(230, 238, 255))


def sprite(rows, pal):
    """rows : liste de chaînes, chaque caractère = clé de pal (ou '.' transparent)."""
    h, w = len(rows), max(len(r) for r in rows)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "." and ch in pal: px[x, y] = pal[ch] + (255,)
    return im


def up(im, k):
    return im.resize((im.width * k, im.height * k), Image.NEAREST)


def ptext(txt, size, col, outline=C["k"], font=None, spacing=4):
    import unicodedata
    txt = "".join(c for c in unicodedata.normalize("NFD", txt) if unicodedata.category(c) != "Mn")  # police rétro : majuscules sans accents
    f = font or PS(size)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    bb = d0.multiline_textbbox((0, 0), txt, font=f, spacing=spacing, align="center")
    w, h = int(bb[2] - bb[0] + 4), int(bb[3] - bb[1] + 4)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx or dy: d.multiline_text((2 - bb[0] + dx, 2 - bb[1] + dy), txt, font=f, fill=outline + (255,), spacing=spacing, align="center")
    d.multiline_text((2 - bb[0], 2 - bb[1]), txt, font=f, fill=col + (255,), spacing=spacing, align="center")
    a = np.asarray(im).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); return Image.fromarray(a)


def paste(img, el, cx, cy, k=1):
    e = up(el, k) if k != 1 else el
    img.alpha_composite(e, (int(round(cx - e.width / 2)), int(round(cy - e.height / 2))))


def bounce(t, t0, d=.25):
    u = (t - t0) / d
    if u < 0: return None
    if u < 1: return int(round(-6 * math.sin(u * math.pi)))
    return 0


# ---------------------------------------------------------------- décor
def sky_base():
    im = Image.new("RGBA", (LW, LH), C["n1"] + (255,)); d = ImageDraw.Draw(im)
    bands = [(0, C["k"]), (60, C["n1"]), (150, C["n2"]), (240, C["n3"]), (300, C["v"])]
    for i, (y0, col) in enumerate(bands):
        y1 = bands[i + 1][0] if i + 1 < len(bands) else 330
        d.rectangle([0, y0, LW, y1], fill=col)
        if i + 1 < len(bands):  # tramage entre deux bandes
            nxt = bands[i + 1][1]
            for y in range(y1 - 8, y1):
                for x in range(0, LW):
                    if (x + y) % 2 == 0 and (y - (y1 - 8)) > (x * 7 + y * 3) % 8: d.point((x, y), fill=nxt)
    # lune
    d.ellipse([196, 40, 226, 70], fill=C["w"]); d.ellipse([205, 36, 233, 66], fill=C["k"])
    # montagnes
    pts = [(0, 330)] + [(x, 300 - 24 * math.sin(x / 40) - 12 * math.sin(x / 13 + 1)) for x in range(0, LW + 4, 3)] + [(LW, 330)]
    d.polygon([(int(a), int(b)) for a, b in pts], fill=C["lb"])
    for x in range(0, LW, 3):
        yy = 300 - 24 * math.sin(x / 40) - 12 * math.sin(x / 13 + 1)
        if yy < 290: d.rectangle([x, int(yy), x + 2, int(yy) + 3], fill=C["sn"])
    # sol enneigé
    d.rectangle([0, 360, LW, LH], fill=C["sn"])
    for x in range(0, LW, 2): d.point((x, 360 + (x * 7) % 3), fill=C["s"])
    d.rectangle([0, 420, LW, LH], fill=C["s"])
    return im


def house(w, h, wall, roof):
    im = Image.new("RGBA", (w + 8, h + w // 2 + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    top = w // 2 + 2
    d.rectangle([4, top, w + 3, top + h], fill=wall)
    d.polygon([(0, top + 1), (w // 2 + 4, 0), (w + 7, top + 1)], fill=roof)
    d.line([(0, top + 1), (w // 2 + 4, 0), (w + 7, top + 1)], fill=C["sn"], width=1)
    for wx in range(8, w - 4, 10):
        d.rectangle([wx, top + 6, wx + 4, top + 11], fill=C["y"])
    d.rectangle([w // 2, top + h - 9, w // 2 + 6, top + h], fill=C["br"])
    return im


def church():
    im = Image.new("RGBA", (70, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([10, 60, 60, 129], fill=C["w"]); d.polygon([(6, 61), (35, 36), (64, 61)], fill=C["dr"])
    d.rectangle([28, 16, 42, 60], fill=C["w"]); d.polygon([(26, 17), (35, 0), (44, 17)], fill=C["dr"])
    d.rectangle([33, 24, 37, 32], fill=C["y"]); d.rectangle([29, 108, 41, 129], fill=C["br"])
    for wx in (16, 48): d.rectangle([wx, 76, wx + 6, 92], fill=C["y"])
    return im


def village():
    im = Image.new("RGBA", (LW, 120), (0, 0, 0, 0))
    x = 0; i = 0
    cols = [(C["pe"], C["dr"]), (C["s"], C["r"]), (C["w"], C["br"]), (C["lb"], C["dr"])]
    while x < LW:
        if 95 < x < 175: x = 175; continue
        w = 26 + (i * 7) % 12; h = 24 + (i * 5) % 14
        hh = house(w, h, *cols[i % 4]); im.alpha_composite(hh, (x, 120 - hh.height)); x += w + 6; i += 1
    ch = church(); im.alpha_composite(ch, (LW // 2 - 35, 120 - ch.height))
    return im


TREE = sprite([
    "....g....", "...ggg...", "..ggwgg..", ".ggggggg.", "...ggg...", "..ggggg..", ".ggwggwg.", "ggggggggg", "....t....", "....t...."],
    {"g": C["dg"], "w": C["sn"], "t": C["br"]})

# ---------------------------------------------------------------- objets pixel
def frame_panel(w, h, title=None):
    im = Image.new("RGBA", (w, h), C["k"] + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, w - 3, h - 3], fill=C["n2"]); d.rectangle([4, 4, w - 5, h - 5], outline=C["w"])
    return im


def organ(broken=False):
    w, h = 120, 90
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([8, 50, 112, 89], fill=C["br"]); d.rectangle([12, 56, 108, 64], fill=C["w"])
    for i in range(10): d.line([(14 + i * 10, 56), (14 + i * 10, 64)], fill=C["k"])
    for i in range(9):
        hh = 18 + abs(4 - i) * -3 + 30
        x = 14 + i * 11
        d.rectangle([x, 50 - hh + 18, x + 7, 50], fill=(C["s"] if not broken else C["g"]))
        d.rectangle([x + 1, 50 - hh + 19, x + 2, 50], fill=C["w"])
    return im


MOUSE = [sprite([
    ".....pp...", "....kkkk..", "pp.kssssk.", ".pkssssssk", "..kssssske", "...kkkkkk.", "....k.k..."], {"s": C["g"], "k": C["k"], "p": C["p"], "e": C["p"]}),
    sprite([
    ".....pp...", "....kkkk..", ".p.kssssk.", "ppkssssssk", "..kssssske", "...kkkkkk.", "...k...k.."], {"s": C["g"], "k": C["k"], "p": C["p"], "e": C["p"]})]


def person(robe, hair, guitar=False, frame=0):
    rows = [
        "...hhh...", "..hhhhh..", "..hpppp..", "..ppkpk..", "...ppp...", "..rrrrr..", ".rrrrrrr.", ".prrrrrp.", "..rrrrr..", "..rrrrr..",
        "..r...r..", "..k...k.."]
    if frame: rows[10], rows[11] = "...r.r...", "...k.k..."
    im = sprite(rows, {"h": hair, "p": C["pe"], "k": C["k"], "r": robe})
    if guitar:
        g = sprite(["......kk", ".....k..", "....k...", "..oo....", ".oooo...", ".oko....", "..o....."], {"o": C["o"], "k": C["br"]})
        im2 = Image.new("RGBA", (12, 14), (0, 0, 0, 0)); im2.alpha_composite(im, (0, 0)); im2.alpha_composite(g, (2, 5)); return im2
    return im


NOTE = sprite(["..kk", "..kk", "..k.", "..k.", "kkk.", "kkk."], {"k": C["y"]})
NOTE2 = sprite([".kkkk", ".k..k", ".k..k", "kk.kk", "kk.kk"], {"k": C["p"]})
GUITAR = sprite([
    "..........kk", ".........kk.", "........kk..", ".......kk...", "..ooo.kk....", ".ooooko.....", "oooooo......", "ookkooo.....", "ookkooo.....",
    "oooooo......", ".oooo.......", "..oo........"], {"o": C["o"], "k": C["br"]})
FLAG = [sprite(["rrrrrrrr", "rrrrrrrr", "wwwwwwww", "wwwwwwww", "rrrrrrrr", "rrrrrrrr"], {"r": C["r"], "w": C["w"]})]


def calendar(d1, d2):
    im = Image.new("RGBA", (64, 64), C["w"] + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 63, 16], fill=C["r"]); d.rectangle([0, 0, 63, 63], outline=C["k"])
    t1, t2 = ptext(d1, 8, C["w"], C["r"]), ptext(d2, 16, C["k"], C["w"])
    im.alpha_composite(t1, (32 - t1.width // 2, 4)); im.alpha_composite(t2, (32 - t2.width // 2, 26))
    t3 = ptext("1818", 8, C["dr"], C["w"]); im.alpha_composite(t3, (32 - t3.width // 2, 48))
    return im


def globe(ph):
    s = 60; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([0, 0, s - 1, s - 1], fill=C["b"])
    for i, (y, r) in enumerate([(14, 7), (28, 10), (44, 7), (22, 5)]):
        x = int((ph * 20 + i * 23) % (s + 30)) - 15
        d.ellipse([x - r, y - r // 2 - 2, x + r, y + r // 2 + 2], fill=C["lg"])
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s - 1, s - 1], fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0)); out.paste(im, (0, 0), m)
    ImageDraw.Draw(out).ellipse([0, 0, s - 1, s - 1], outline=C["w"]); return out


def bubble(txt, col):
    t = ptext(txt, 8, C["k"], C["w"]); w, h = t.width + 8, t.height + 6
    im = Image.new("RGBA", (w, h + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], fill=C["w"], outline=col); d.polygon([(6, h - 1), (12, h - 1), (6, h + 3)], fill=C["w"])
    im.alpha_composite(t, (4, 3)); return im


def card(icon, label):
    im = Image.new("RGBA", (90, 110), C["k"] + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 87, 107], fill=C["w"]); d.rectangle([4, 4, 85, 105], outline=C["lb"])
    im.alpha_composite(up(icon, 3), (45 - icon.width * 3 // 2, 14))
    lt = ptext(label, 8, C["dr"], C["w"], spacing=3); im.alpha_composite(lt, (45 - lt.width // 2, 104 - lt.height - 4))
    return im


MIC = sprite([".ggg.", "gsssg", "gsssg", "gsssg", ".ggg.", "..g..", "..g..", ".ggg."], {"g": C["g"], "s": C["s"]})
EAR = sprite(["..kkk.", ".k...k", "k..k.k", "k.k..k", "k..kk.", ".k....", "..kk.."], {"k": C["pe"]})
BTN = None


def sub_button(done):
    im = Image.new("RGBA", (120, 26), C["k"] + (255,)); d = ImageDraw.Draw(im)
    d.rectangle([2, 2, 117, 23], fill=(C["r"] if not done else C["lb"]))
    t = ptext("▶ ABONNE-TOI" if not done else "ABONNÉ !", 8, C["w"], C["dr"])
    im.alpha_composite(t, (60 - t.width // 2, 13 - t.height // 2)); return im


HAND = sprite(["...kk...", "...kpk..", "...kpk..", "...kpkkk", ".kkkpppk", "kpkpppppk", "kpppppppk", ".kpppppk.", "..kkkkk.."], {"k": C["k"], "p": C["pe"]})


# ---------------------------------------------------------------- rendu
def render(sc, words, out):
    DUR = sc["dur"]; NF = int(DUR * FPS); O = sc["offset"]
    W_ = [(w, a + O, b + O) for w, a, b in words]
    def k(word, after=0):
        for w, a, b in W_:
            ww = w.lower().strip(".,!?…»«").replace("’", "'").split("'")[-1]
            if a >= after and ww.startswith(word.lower()): return a
        raise KeyError(word)
    T = dict(orgue=k("orgue"), panne=k("panne"), d1818=k("1818"), autriche=k("Autriche"), souris=k("souris"), joseph=k("Joseph"),
             organiste=k("organiste"), guitare=k("guitare"), chantent=k("chantent"), langues=k("traduit"), toi=k("toi") - .25,
             a=k("chantes"), b=k("laisses"), com=k("commentaire"), sub=k("abonne"))
    sc["T"] = T
    BG = sky_base(); VIL = village()
    stars = [(R.integers(0, LW), R.integers(0, 250), R.uniform(0, 6.3), R.integers(1, 3)) for _ in range(70)]
    snow = [(R.uniform(0, LW), R.uniform(0, LH), R.uniform(10, 26), R.uniform(0, 6.3)) for _ in range(80)]
    HOOK = ptext(sc["hook"], 14, C["y"], spacing=10); HOOK_END = sc["hook_end"]
    CHIP = ptext(sc.get("chip", ""), 8, C["w"], C["dr"]) if sc.get("chip") else None
    ORG, ORG_B = organ(), organ(True); CAL = calendar("DEC.", "24"); TOI = ptext("ET TOI ?", 16, C["w"])
    T300 = ptext("300\nLANGUES", 16, C["y"], spacing=8)
    BUBS = [bubble("DOUCE NUIT", C["r"]), bubble("SILENT NIGHT", C["b"]), bubble("STILLE NACHT", C["dg"]), bubble("NOCHE DE PAZ", C["o"])]
    CARD_A, CARD_B = card(MIC, "JE\nCHANTE"), card(EAR, "J'ÉCOUTE")
    VS = ptext("VS", 16, C["y"], C["r"]); XRED = ptext("X", 24, C["r"], C["k"])
    PRIEST = [person(C["k"], C["br"], True, f) for f in (0, 1)]; PRIEST0 = person(C["k"], C["br"], False, 0); ORGANIST = [person(C["b"], C["g"], False, f) for f in (0, 1)]
    SB0, SB1 = sub_button(False), sub_button(True)
    PX, PY, PW, PH = 7, 118, 256, 228
    PANEL = frame_panel(PW, PH); LABELS = {}
    INTERIOR = PANEL.copy(); di = ImageDraw.Draw(INTERIOR)
    di.rectangle([5, 176, PW - 6, PH - 6], fill=C["br"])
    for x in range(5, PW - 6, 16): di.line([(x, 176), (x, PH - 6)], fill=C["dr"])
    wx0, wy0 = PW // 2 - 28, 24
    di.rectangle([wx0, wy0 + 28, wx0 + 56, wy0 + 110], fill=C["k"]); di.ellipse([wx0, wy0, wx0 + 56, wy0 + 56], fill=C["k"])
    cols_ = [C["r"], C["b"], C["y"], C["lg"], C["p"], C["o"]]
    for j, yy in enumerate(range(wy0 + 30, wy0 + 108, 13)):
        for i, xx in enumerate(range(wx0 + 4, wx0 + 52, 12)): di.rectangle([xx, yy, xx + 9, yy + 10], fill=cols_[(i + j) % 6])
    di.pieslice([wx0 + 4, wy0 + 4, wx0 + 52, wy0 + 52], 180, 360, fill=C["y"])
    ORG2, ORG_B2 = up(ORG, 2), up(ORG_B, 2)
    PANNE = ptext("EN PANNE !", 12, C["r"], C["w"]); AUT = ptext("AUTRICHE", 8, C["w"])
    ARROW = sprite(["kkkkk", ".kkk.", "..k.."], {"k": C["w"]})
    WM = ptext("Le Calendrier de l'Info", 8, C["w"], C["k"], font=SK(8))
    # sous-titres : groupes de 3 mots
    groups, cur = [], []
    for i, (w, a, b) in enumerate(W_):
        cur.append(i)
        if len(cur) >= 3 or sum(len(W_[j][0]) for j in cur) >= 13 or w.endswith((",", ".", "!", "?", "…")):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    CW = {}
    def cw(i, hi):
        key = (i, hi)
        if key not in CW: CW[key] = ptext(W_[i][0].upper(), 10, C["y"] if hi else C["w"])
        return CW[key]
    STILLS = sc.get("stills")
    if STILLS is None: proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for fi in (range(NF) if STILLS is None else [int(x * FPS) for x in STILLS]):
        t = fi / FPS; ts = math.floor(t * 12) / 12   # animation à 12 i/s, style rétro
        img = BG.copy(); d = ImageDraw.Draw(img)
        for (x, y, ph, s) in stars:
            if math.sin(ts * 3 + ph) > -.3: d.rectangle([x, y, x + s - 1, y + s - 1], fill=C["w"] if s == 1 else C["y"])
        img.alpha_composite(VIL, (0, 362 - VIL.height + 2))
        for tx in (12, 58, 196, 240): img.alpha_composite(up(TREE, 2), (tx, 362 - 20))
        # fenêtres qui clignotent doucement
        for (x, y, v, ph) in snow:
            yy = (y + v * ts) % LH; xx = (x + 6 * math.sin(ts + ph)) % LW
            d.point((int(xx), int(yy)), fill=C["w"])
        # personnages devant l'église dès qu'ils sont nommés
        bob = int(ts * 4) % 2
        if t > T["joseph"] - .1: paste(img, PRIEST[bob], 118, 352, 2)
        if t > T["organiste"] - .1: paste(img, ORGANIST[bob], 152, 352, 2)
        # notes qui s'envolent quand ils chantent
        if t > T["chantent"] and t < T["toi"]:
            for i in range(6):
                u = ((ts - T["chantent"]) * .6 + i / 6) % 1
                paste(img, NOTE if i % 2 else NOTE2, 135 + 30 * math.sin(u * 6 + i), 330 - u * 120, 2)
        # ---- accroche (boîte de dialogue façon jeu rétro)
        if t < HOOK_END:
            b_ = bounce(t, 0, .3) or 0
            bw, bh = HOOK.width + 20, HOOK.height + 20
            d.rectangle([LW // 2 - bw // 2 - 2, 150 - bh // 2 - 2 + b_, LW // 2 + bw // 2 + 2, 150 + bh // 2 + 2 + b_], fill=C["k"])
            d.rectangle([LW // 2 - bw // 2, 150 - bh // 2 + b_, LW // 2 + bw // 2, 150 + bh // 2 + b_], fill=C["dr"], outline=C["w"])
            paste(img, HOOK, LW / 2, 150 + b_)
            if int(ts * 3) % 2: paste(img, ptext("▼", 8, C["w"]) if False else ARROW, LW / 2 + bw // 2 - 10, 150 + bh // 2 - 6 + b_)
        # ---- panneau central (scènes)
        if HOOK_END - .05 < t < T["toi"]:
            img.alpha_composite(PANEL, (PX, PY)); cx, cy = LW / 2, PY + 118
            labq = []
            def lab(txt, t0): labq.append(txt)
            def lab_draw(txt):
                L = LABELS.setdefault(txt, ptext(txt, 8, C["w"], C["dr"]))
                lw = L.width + 10
                d.rectangle([LW // 2 - lw // 2, PY - 6, LW // 2 + lw // 2, PY + 8], fill=C["dr"], outline=C["w"])
                paste(img, L, LW / 2, PY + 1)
            def spark(t0, x, y, r=40):
                u = (t - t0) / .35
                if 0 <= u < 1:
                    for i in range(6):
                        an = i * 1.047 + .3; rr = r * (.6 + .6 * u)
                        sx, sy = int(x + math.cos(an) * rr), int(y + math.sin(an) * rr)
                        c_ = C["y"] if i % 2 else C["w"]
                        d.rectangle([sx - 1, sy - 3, sx, sy + 2], fill=c_); d.rectangle([sx - 3, sy - 1, sx + 2, sy], fill=c_)
            if t < T["langues"] - .2:
                if t < T["d1818"] or T["souris"] < t < T["joseph"]:
                    o = ORG_B2 if t > T["panne"] else ORG2
                    paste(img, o, cx, cy + 8)
                    lab("L'ORGUE DE L'ÉGLISE", 0)
                    if t > T["panne"]:
                        if int(ts * 4) % 2: paste(img, XRED, cx, cy - 20, 2)
                        paste(img, PANNE, cx, PY + 190)
                        spark(T["panne"], cx, cy - 20, 50)
                    if t > T["souris"]:
                        mx = PX + 20 + ((t - T["souris"]) * 70) % (PW - 40)
                        paste(img, MOUSE[int(ts * 8) % 2], mx, cy + 26, 4)
                        paste(img, MOUSE[int(ts * 8 + 1) % 2].transpose(Image.FLIP_LEFT_RIGHT), PX + PW - 20 - ((t - T["souris"]) * 55) % (PW - 40), cy + 66, 4)
                        lab("DES SOURIS ?!", 0)
                elif t < T["souris"]:
                    b_ = bounce(t, T["d1818"]) or 0
                    paste(img, CAL, cx - 52 if t > T["autriche"] - .1 else cx, cy + b_, 2)
                    spark(T["d1818"], cx, cy, 70)
                    lab("1818", 0)
                    if t > T["autriche"] - .1:
                        paste(img, up(FLAG[0], 8), cx + 62, cy - 14 + (int(ts * 6) % 2) * 2)
                        d.rectangle([int(cx + 28), int(cy - 40), int(cx + 29), int(cy + 50)], fill=C["g"])
                        paste(img, AUT, cx + 62, cy + 32); spark(T["autriche"] - .1, cx + 62, cy - 14, 40)
                        lab("OBERNDORF, AUTRICHE", 0)
                else:
                    img.alpha_composite(INTERIOR, (PX, PY))
                    for fx_ in (PX + 30, PX + PW - 30):
                        fl_ = int(ts * 8 + fx_) % 3
                        d.rectangle([fx_ - 3, PY + 150, fx_ + 3, PY + 176], fill=C["w"]); d.rectangle([fx_ - 1, PY + 143 - fl_, fx_ + 1, PY + 149], fill=C["y"])
                        d.rectangle([fx_, PY + 140 - fl_, fx_, PY + 143], fill=C["o"])
                    pf = int(ts * 4) % 2
                    sing = t > T["chantent"]
                    paste(img, up(PRIEST[pf if sing else 0] if t > T["guitare"] + .6 else PRIEST0, 6), cx - 55, cy + 20 - (bounce(t, T["joseph"]) or 0) * -1)
                    spark(T["joseph"], cx - 55, cy + 10, 50)
                    lab("JOSEPH MOHR, PRÊTRE", 0)
                    if t > T["organiste"] - .1:
                        paste(img, up(ORGANIST[pf if sing else 0], 6), cx + 55, cy + 20)
                        spark(T["organiste"] - .1, cx + 55, cy + 10, 50)
                        lab("+ FRANZ GRUBER", 0)
                    if t > T["guitare"] - .1:
                        lab("UNE SIMPLE GUITARE", 0)
                        if t < T["guitare"] + .6:
                            u = max(0, (t - T["guitare"]) / .6)
                            paste(img, up(GUITAR, 4), cx - 50 * u, cy - 40 + 60 * u * u); spark(T["guitare"] - .1, cx, cy - 40, 50)
                    if sing:
                        lab("24/12/1818 : 1ÈRE FOIS !", 0)
                        for i in range(7):
                            u = ((t - T["chantent"]) * .5 + i / 7) % 1
                            paste(img, NOTE if i % 2 else NOTE2, cx + 70 * math.sin(u * 5 + i * 1.7), cy - 10 - u * 90, 3)
            else:
                g = globe(ts * 2); paste(img, g, cx, cy + 10, 2)
                paste(img, T300, LW / 2, PY - 46 + (bounce(t, T["langues"]) or 0)); spark(T["langues"], LW / 2, PY - 46, 60)
                for i, bb in enumerate(BUBS):
                    if t > T["langues"] + .2 + i * .3:
                        paste(img, bb, (72, 198, 72, 198)[i], (PY + 30, PY + 50, PY + 170, PY + 190)[i] + int(math.sin(ts * 3 + i) * 2))
            if t < T["langues"] - .2 and labq: lab_draw(labq[-1])
        # ---- question
        if t >= T["toi"]:
            paste(img, TOI, LW / 2, 90 + (bounce(t, T["toi"]) or 0))
            if t > T["a"] - .1: paste(img, CARD_A, 75, 200 + (bounce(t, T["a"] - .1) or 0))
            if t > T["b"] - .1: paste(img, CARD_B, 195, 200 + (bounce(t, T["b"] - .1) or 0)); paste(img, VS, LW / 2, 200)
            if t > T["com"]:
                bb = bubble("ÉCRIS EN COM !", C["p"]); paste(img, bb, LW / 2, 140 + int(math.sin(ts * 4) * 2))
            if t > T["sub"] - .1:
                tap = T["sub"] + .6
                paste(img, SB0 if t < tap else SB1, LW / 2, 290 + (bounce(t, T["sub"] - .1) or 0))
                if tap - .5 < t < tap + .6: paste(img, HAND, LW / 2 + 30 - min(1, (t - tap + .5) / .4) * 12, 302 + max(0, (tap - t)) * 30, 2)
        # ---- bandeau commentaire
        if CHIP is not None and sc["chip_t"] < t < sc["chip_t"] + 4:
            d.rectangle([0, 30, LW, 30 + CHIP.height + 6], fill=C["dr"]); paste(img, CHIP, LW / 2, 33 + CHIP.height / 2 + 1)
        # ---- sous-titres karaoké
        for gi, g in enumerate(groups):
            g0 = W_[g[0]][1]; g1 = W_[g[-1]][2] + .2
            if gi + 1 < len(groups): g1 = min(g1, W_[groups[gi + 1][0]][1])
            if not (g0 <= t < g1): continue
            ims = [cw(i, W_[i][1] <= t < W_[i][2] + .08) for i in g]
            tw = sum(i.width for i in ims) + 6 * (len(ims) - 1)
            x = LW / 2 - tw / 2
            if tw > 236:
                sc_ = 236 / tw
            d.rectangle([int(LW / 2 - tw / 2 - 6), 372, int(LW / 2 + tw / 2 + 6), 396], fill=C["k"])
            for im in ims: img.alpha_composite(im, (int(x), 384 - im.height // 2)); x += im.width + 6
        # barre de progression + filigrane
        d.rectangle([0, 0, LW, 2], fill=C["n2"]); d.rectangle([0, 0, int(LW * t / DUR), 2], fill=C["y"])
        img.alpha_composite(WM, (LW - WM.width - 6, 12))
        frame = up(img, SC).convert("RGB")
        if STILLS is None: proc.stdin.write(frame.tobytes())
        else: frame.save(f"/tmp/px_{t:05.2f}.png")
    if STILLS is None: proc.stdin.close(); proc.wait()


# ---------------------------------------------------------------- musique chiptune (Douce nuit, domaine public)
SR = 44100
def chiptune(T, dur, path):
    n = int(SR * dur); out = np.zeros(n, np.float32)
    def place(sig, at, g=1.):
        i = int(at * SR)
        if 0 <= i < n: m = min(len(sig), n - i); out[i:i + m] += sig[:m] * g
    def sq(f, d, a=.07, duty=.5):
        t = np.arange(int(SR * d)) / SR; ph = (t * f) % 1
        env = np.clip(t / .005, 0, 1) * np.exp(-t * 1.6)
        return (np.where(ph < duty, 1, -1) * env * a).astype(np.float32)
    def tri(f, d, a=.12):
        t = np.arange(int(SR * d)) / SR; ph = (t * f) % 1
        return ((4 * np.abs(ph - .5) - 1) * np.clip(t / .01, 0, 1) * np.clip((d - t) / .05, 0, 1) * a).astype(np.float32)
    N = {"E": 659.3, "G": 784, "A": 880, "B": 987.8, "C'": 1046.5, "D'": 1174.7, "F'": 1396.9}
    mel = [("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("D'", 2), ("D'", 1), ("B", 3), ("C'", 2), ("C'", 1), ("G", 3),
           ("A", 2), ("A", 1), ("C'", 1.5), ("B", .5), ("A", 1), ("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("A", 2), ("A", 1), ("C'", 1.5), ("B", .5), ("A", 1),
           ("G", 1.5), ("A", .5), ("G", 1), ("E", 3)]
    bt = .36; t = .2
    bass = [196, 196, 147, 196, 131, 196, 147, 196]
    bi = 0
    while t < dur:
        for note, dd in mel:
            if t >= dur: break
            place(sq(N[note] / 2, dd * bt * .95, .06, .25), t)
            t += dd * bt
    t = .2
    while t < dur:
        place(tri(bass[bi % 8], 3 * bt * .9), t); t += 3 * bt; bi += 1
    rng = np.random.default_rng(1)
    for b_ in np.arange(.2, dur, bt):
        k_ = int(SR * .03); place((rng.normal(0, 1, k_) * np.exp(-np.linspace(0, 8, k_)) * .03).astype(np.float32), b_)
    def blip(f0, f1, d=.12, a=.09):
        t = np.arange(int(SR * d)) / SR; f = f0 + (f1 - f0) * t / d; ph = np.cumsum(f) / SR % 1
        return (np.where(ph < .5, 1, -1) * a * (1 - t / d)).astype(np.float32)
    def coin(a=.08):
        return np.concatenate([blip(988, 988, .07, a), blip(1319, 1319, .25, a)])
    for key in ("orgue", "d1818", "autriche", "souris", "joseph", "organiste", "guitare", "chantent", "toi", "a", "b", "com"):
        place(blip(300, 900), T[key])
    place(blip(400, 100, .3, .1), T["panne"]); place(coin(), T["langues"]); place(coin(), T["sub"] + .6)
    fade = np.clip((dur - np.arange(n) / SR) / 1.0, 0, 1)
    out = np.tanh(out * 1.6) * .8 * fade
    st = np.stack([out, out], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())


def make(words_json, voice, out, offset=.15, **extra):
    words = [w for w in json.load(open(words_json)) if w[0] not in ("!", "?")]
    sc = dict(offset=offset, dur=offset + words[-1][2] + 1.8); sc.update(extra)
    render(sc, words, out + "_v.mp4"); chiptune(sc["T"], sc["dur"], out + "_m.wav")
    ms = int(offset * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + "_v.mp4", "-i", out + "_m.wav", "-i", voice, "-filter_complex",
                    f"[2:a]aresample=44100,adelay={ms}:all=1,highpass=f=80,volume=1.5,pan=stereo|c0=c0|c1=c0,asplit=2[vsc][vmix];"
                    "[1:a]volume=0.8[m];[m][vsc]sidechaincompress=threshold=0.06:ratio=2.5:attack=20:release=400[duck];"
                    "[duck][vmix]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out + ".mp4"], check=True)
    return sc
