"""Livre pop-up v2 : scènes enchaînées calées sur les mots de la voix (accroche choc, objets qui surgissent, tampons, frise...)."""
import math, json, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from advent import W, H, FPS, smooth, over, add, sprite
import fee, popup, sky, fx
from popup import paper, hills, village, santa_sil, moon_card, book, backdrop, text_img, lora, eob, tree, GUT, POP

R = np.random.default_rng(9)


def _rays_soft(rot, strength, size=1100):
    n = 360
    y, x = np.mgrid[:n, :n] - n / 2
    th = np.arctan2(y, x); r = np.sqrt(x * x + y * y) / (n / 2)
    v = ((0.5 + 0.5 * np.cos(14 * th + rot)) ** 6) * np.exp(-r * 2.2) * strength * np.clip(1 - r, 0, 1) ** 1.5
    v = v + np.exp(-r * 7) * strength * 1.4
    img = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)
    return np.asarray(img, np.float32)[..., None] / 255 * np.array([1.0, .9, .75], np.float32)
fee.rays = _rays_soft


def bottle():
    w, h = 220, 560
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([90, 0, 130, 40], 8, fill=255)             # col
    d.polygon([(92, 40), (128, 40), (150, 150), (170, 230), (175, 520), (160, 555), (60, 555), (45, 520), (50, 230), (70, 150)], fill=255)
    glass = paper(m, (110, 34, 40), 1.4)
    cap = Image.new("L", (w, h), 0); ImageDraw.Draw(cap).rounded_rectangle([84, 0, 136, 26], 6, fill=255)
    glass.alpha_composite(paper(cap, (210, 200, 190), .4, edge=False))
    lab = Image.new("L", (w, h), 0); ImageDraw.Draw(lab).rectangle([47, 300, 173, 410], fill=255)
    glass.alpha_composite(paper(lab, (214, 40, 52), .5))
    d2 = ImageDraw.Draw(glass)
    for sx, sy in [(110 + 40, 355 + 40), (80 + 40, 335 + 40), (140 + 40, 375 + 40)]:
        r = 12; d2.polygon([(sx, sy - r), (sx + 4, sy - 4), (sx + r, sy), (sx + 4, sy + 4), (sx, sy + r), (sx - 4, sy + 4), (sx - r, sy), (sx - 4, sy - 4)], fill=(255, 240, 230, 255))
    hl = Image.new("RGBA", glass.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle([140 - 30 + 40, 170 + 40, 152 - 30 + 40, 520 + 40], 6, fill=(255, 255, 255, 70))
    glass.alpha_composite(hl)
    return glass


def stamp(txt="FAUX !", col=(220, 30, 50, 255)):
    f = lora(120, False, 700)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4))); tw = int(d0.textlength(txt, font=f))
    im = Image.new("RGBA", (tw + 90, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, tw + 82, 212], 26, fill=(255, 244, 232, 255), outline=col, width=14)
    d.text((45, 30), txt, font=f, fill=col)
    a = np.asarray(im, np.float32)
    return Image.fromarray(a.astype(np.uint8), "RGBA").rotate(-12, expand=True, resample=Image.BICUBIC)


def medallion(year):
    s = 250
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s, s], fill=255)
    c = paper(m, (250, 236, 222), 1.1)
    hm = Image.new("L", (s, s), 0); d = ImageDraw.Draw(hm)
    d.polygon([(85, 120), (165, 120), (140, 45), (110, 70)], fill=255)
    hat = paper(hm, (200, 34, 56), .5)
    bm = Image.new("L", (s, s), 0); db = ImageDraw.Draw(bm); db.ellipse([90, 110, 160, 190], fill=255); db.rectangle([82, 112, 168, 128], fill=255)
    hat.alpha_composite(paper(bm, (255, 250, 245), .4))
    c.alpha_composite(hat, (0, -10))
    d2 = ImageDraw.Draw(c); f = ImageFont.truetype(POP, 46); tw = d2.textlength(year, font=f)
    d2.text((40 + s / 2 - tw / 2, 40 + 190), year, font=f, fill=(120, 30, 60, 255))
    return c


def bubble():
    w, h = 300, 220
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w, 170], 60, fill=255); d.polygon([(70, 160), (130, 160), (60, 220)], fill=255)
    b = paper(m, (255, 244, 236), 1.2)
    d2 = ImageDraw.Draw(b)
    for i in range(3): d2.ellipse([40 + 85 + i * 55 - 16, 40 + 85 - 16, 40 + 85 + i * 55 + 16, 40 + 85 + 16], fill=(200, 60, 100, 255))
    return b


def xmas_card():
    w, h = 360, 460
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 20, fill=255)
    c = paper(m, (250, 238, 226), 1.2)
    fr_ = Image.new("L", (w, h), 0); ImageDraw.Draw(fr_).rounded_rectangle([18, 18, w - 18, h - 18], 14, outline=255, width=8)
    c.alpha_composite(paper(fr_, (190, 40, 60), .3, edge=False))
    s_ = santa_sil().resize((210, 294), Image.BILINEAR)
    c.alpha_composite(s_, (40 + w // 2 - 105, 40 + 60))
    for hx, hy in [(70, 70), (290, 70), (70, 390), (290, 390)]:
        hm = Image.new("L", (w, h), 0); dh = ImageDraw.Draw(hm)
        dh.ellipse([hx - 22, hy - 10, hx, hy + 10], fill=255); dh.ellipse([hx, hy - 10, hx + 22, hy + 10], fill=255)
        c.alpha_composite(paper(hm, (40, 120, 70), .3, edge=False))
        rm = Image.new("L", (w, h), 0); ImageDraw.Draw(rm).ellipse([hx - 7, hy - 7, hx + 7, hy + 7], fill=255)
        c.alpha_composite(paper(rm, (210, 30, 50), .2, edge=False))
    return c


def water_bottle():
    w, h = 200, 520
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.rectangle([82, 0, 118, 70], fill=255); d.polygon([(82, 70), (118, 70), (165, 170), (165, 510), (35, 510), (35, 170)], fill=255)
    g = paper(m, (60, 140, 110), 1.3)
    lab = Image.new("L", (w, h), 0); ImageDraw.Draw(lab).rectangle([37, 260, 163, 380], fill=255)
    g.alpha_composite(paper(lab, (245, 240, 225), .4))
    cap = Image.new("L", (w, h), 0); ImageDraw.Draw(cap).rectangle([78, 0, 122, 22], fill=255)
    g.alpha_composite(paper(cap, (200, 190, 180), .3, edge=False))
    hl = Image.new("RGBA", g.size, (0, 0, 0, 0)); ImageDraw.Draw(hl).rounded_rectangle([40 + 140, 40 + 190, 40 + 150, 40 + 490], 5, fill=(255, 255, 255, 70)); g.alpha_composite(hl)
    return g


def brush():
    w, h = 420, 90
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.rounded_rectangle([0, 30, 300, 60], 14, fill=255)
    b = paper(m, (140, 90, 50), .8)
    f_ = Image.new("L", (w, h), 0); ImageDraw.Draw(f_).rectangle([300, 26, 330, 64], fill=255); b.alpha_composite(paper(f_, (200, 200, 205), .4, edge=False))
    t_ = Image.new("L", (w, h), 0); ImageDraw.Draw(t_).polygon([(330, 22), (400, 38), (418, 45), (400, 52), (330, 68)], fill=255); b.alpha_composite(paper(t_, (205, 30, 50), .4, edge=False))
    return b


def globe(ph):
    s = 360
    m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s, s], fill=255)
    lm = Image.new("L", (s, s), 0); d = ImageDraw.Draw(lm)
    for i, (y, r, w_) in enumerate([(90, 40, 120), (170, 55, 160), (260, 45, 110), (130, 30, 70), (220, 35, 90)]):
        x = ((ph * 120 + i * 97) % (s + 200)) - 100
        d.ellipse([x - w_ / 2, y - r, x + w_ / 2, y + r], fill=255)
    lm = Image.fromarray((np.asarray(lm) * (np.asarray(m) > 0)).astype(np.uint8))
    g = paper(m, (120, 170, 220), 1.2)
    g.alpha_composite(paper(lm, (120, 190, 120), .3, edge=False))
    return g


def reindeer(antlers=1.0, female=False, nose=False, bow=False):
    """renne en papier découpé, de profil (tourné vers la droite)."""
    w, h = 520, 560
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.ellipse([80, 260, 380, 420], fill=255)                       # corps
    d.polygon([(320, 300), (380, 190), (420, 200), (380, 330)], fill=255)  # cou
    d.ellipse([370, 160, 470, 230], fill=255)                      # tête
    d.polygon([(440, 185), (500, 205), (495, 225), (440, 225)], fill=255)  # museau
    for lx in (110, 160, 290, 340):
        d.rounded_rectangle([lx, 380, lx + 26, 540], 10, fill=255)
    d.polygon([(90, 300), (60, 280), (80, 320)], fill=255)           # queue
    d.polygon([(395, 165), (380, 140), (410, 160)], fill=255)        # oreille
    body = paper(m, (150, 96, 64) if not female else (168, 112, 76), 1.3)
    belly = Image.new("L", (w, h), 0); ImageDraw.Draw(belly).ellipse([150, 350, 340, 415], fill=255)
    body.alpha_composite(paper(belly, (236, 220, 200), .3, edge=False))
    if antlers > 0:
        a = Image.new("L", (w, h), 0); da = ImageDraw.Draw(a)
        s = antlers * (0.75 if female else 1.0)
        def br(x, y, ang, ln, wd, depth):
            if depth == 0 or ln < 12: return
            x2, y2 = x + math.cos(ang) * ln, y - math.sin(ang) * ln
            da.line([(x, y), (x2, y2)], fill=255, width=int(wd)); da.ellipse([x2 - wd / 2, y2 - wd / 2, x2 + wd / 2, y2 + wd / 2], fill=255)
            br(x2, y2, ang + .45, ln * .68, wd * .75, depth - 1); br(x2, y2, ang - .35, ln * .62, wd * .75, depth - 1)
        br(405, 168, 1.75, 95 * s, 16 * s + 4, 4); br(425, 168, 1.35, 85 * s, 14 * s + 4, 4)
        body.alpha_composite(paper(a, (230, 210, 180), .6), (0, 0))
    d2 = ImageDraw.Draw(body); d2.ellipse([40 + 432, 40 + 180, 40 + 444, 40 + 192], fill=(40, 20, 20, 255))
    if nose:
        d2.ellipse([40 + 488, 40 + 200, 40 + 512, 40 + 224], fill=(235, 30, 40, 255))
    if bow:
        bm = Image.new("L", (w, h), 0); db = ImageDraw.Draw(bm)
        db.polygon([(372, 150), (342, 130), (346, 172)], fill=255); db.polygon([(372, 150), (402, 130), (398, 172)], fill=255); db.ellipse([362, 140, 382, 160], fill=255)
        body.alpha_composite(paper(bm, (214, 40, 70), .4))
    return body


def antler_piece():
    w, h = 200, 220
    a = Image.new("L", (w, h), 0); da = ImageDraw.Draw(a)
    def br(x, y, ang, ln, wd, depth):
        if depth == 0 or ln < 10: return
        x2, y2 = x + math.cos(ang) * ln, y - math.sin(ang) * ln
        da.line([(x, y), (x2, y2)], fill=255, width=int(wd)); br(x2, y2, ang + .45, ln * .68, wd * .75, depth - 1); br(x2, y2, ang - .35, ln * .62, wd * .75, depth - 1)
    br(100, 210, 1.6, 90, 18, 4)
    return paper(a, (230, 210, 180), .6)


def sleigh_team():
    w, h = 900, 260
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for i in range(4):
        x = 330 + i * 140; y = 110 - i * 12
        d.ellipse([x, y, x + 90, y + 40], fill=255); d.polygon([(x + 80, y + 10), (x + 105, y - 20), (x + 115, y - 10), (x + 92, y + 22)], fill=255)
        for k_ in range(3): d.line([(x + 105, y - 18), (x + 95 + k_ * 10, y - 50)], fill=255, width=5)
        d.line([(x + 15, y + 35), (x - 5, y + 65)], fill=255, width=6); d.line([(x + 70, y + 35), (x + 90, y + 65)], fill=255, width=6)
    d.line([(250, 150), (330, 130)], fill=255, width=4)
    d.polygon([(60, 120), (260, 120), (280, 170), (240, 200), (80, 200), (40, 160)], fill=255)
    d.arc([20, 170, 300, 240], 0, 180, fill=255, width=8)
    d.ellipse([140, 70, 200, 130], fill=255)
    return paper(m, (250, 214, 140), .8)


def tree_card():
    w, h = 400, 470
    card = Image.new("L", (w, h), 0); ImageDraw.Draw(card).rounded_rectangle([0, 0, w, h], 36, fill=255)
    c = paper(card, (250, 238, 228), 1.3)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); tree(d, 200, 250, 210)
    c.alpha_composite(paper(m, (40, 120, 80), .8))
    d2 = ImageDraw.Draw(c)
    for bx, by, col in [(200, 130, (255, 205, 80)), (170, 200, (214, 40, 60)), (240, 215, (90, 140, 230)), (205, 260, (255, 205, 80)), (150, 270, (214, 40, 60)), (260, 280, (255, 205, 80))]:
        d2.ellipse([40 + bx - 11, 40 + by - 11, 40 + bx + 11, 40 + by + 11], fill=col + (255,))
    d2.polygon([(240, 60), (247, 78), (266, 78), (251, 89), (256, 108), (240, 96), (224, 108), (229, 89), (214, 78), (233, 78)], fill=(255, 210, 80, 255))
    return c


def clock_card():
    w, h = 400, 470
    card = Image.new("L", (w, h), 0); ImageDraw.Draw(card).rounded_rectangle([0, 0, w, h], 36, fill=255)
    c = paper(card, (250, 238, 228), 1.3)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.ellipse([110, 80, 290, 260], fill=255); d.ellipse([95, 60, 145, 110], fill=255); d.ellipse([255, 60, 305, 110], fill=255)
    d.line([(140, 250), (120, 285)], fill=255, width=12); d.line([(260, 250), (280, 285)], fill=255, width=12)
    c.alpha_composite(paper(m, (214, 48, 64), .8))
    f = Image.new("L", (w, h), 0); ImageDraw.Draw(f).ellipse([128, 98, 272, 242], fill=255)
    c.alpha_composite(paper(f, (255, 248, 236), .3, edge=False))
    d2 = ImageDraw.Draw(c); d2.line([(240, 210), (240, 150)], fill=(40, 30, 40, 255), width=8); d2.line([(240, 210), (282, 230)], fill=(40, 30, 40, 255), width=6)
    return c


def lichen():
    w, h = 300, 160
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    r = np.random.default_rng(3)
    for _ in range(26):
        x, y, rr = r.uniform(30, 270), r.uniform(60, 140), r.uniform(14, 30); d.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
    return paper(m, (150, 190, 120), .6)


def alsace_village():
    w, h = 1000, 520
    lay = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    glow = Image.new("L", (w + 80, h + 80), 0)
    r = np.random.default_rng(8); x = 10
    cols = [(214, 120, 110), (236, 196, 110), (130, 170, 200), (150, 190, 140), (226, 150, 160), (240, 220, 190)]
    while x < w - 80:
        hw = r.uniform(110, 160); hh = r.uniform(170, 250); top = h - hh
        if 380 < x + hw / 2 < 620: x += hw + 10; continue   # place libre au centre pour le sapin
        m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.rectangle([x, top, x + hw, h], fill=255)
        lay.alpha_composite(paper(m, cols[r.integers(0, len(cols))], 1.0))
        rm = Image.new("L", (w, h), 0); dr = ImageDraw.Draw(rm); dr.polygon([(x - 14, top + 4), (x + hw + 14, top + 4), (x + hw / 2, top - hw * .75)], fill=255)
        lay.alpha_composite(paper(rm, (120, 50, 50), 1.0))
        dd = ImageDraw.Draw(lay); ox = 40
        for k_ in range(3):  # colombages
            yy = top + 30 + k_ * (hh - 40) / 3
            dd.line([(ox + x + 4, 40 + yy), (ox + x + hw - 4, 40 + yy)], fill=(70, 40, 30, 255), width=6)
        dd.line([(ox + x + 6, 40 + top + 30), (ox + x + hw / 2, 40 + top + 30 + (hh - 40) / 3)], fill=(70, 40, 30, 255), width=5)
        dd.line([(ox + x + hw - 6, 40 + top + 30), (ox + x + hw / 2, 40 + top + 30 + (hh - 40) / 3)], fill=(70, 40, 30, 255), width=5)
        dg = ImageDraw.Draw(glow)
        for wy in (top + 30 + (hh - 40) / 3 + 18, top + 30 + 2 * (hh - 40) / 3 + 18):
            for wx in (x + hw * .2, x + hw * .62):
                dd.rectangle([ox + wx, 40 + wy, ox + wx + hw * .18, 40 + wy + 34], fill=(255, 205, 110, 255)); dg.rectangle([ox + wx, 40 + wy, ox + wx + hw * .18, 40 + wy + 34], fill=255)
        x += hw + r.uniform(8, 22)
    return lay, glow.filter(ImageFilter.GaussianBlur(14))


def big_tree():
    w, h = 460, 640
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for i in range(4):
        ww = 420 - i * 90; yb = 560 - i * 120
        d.polygon([(w / 2 - ww / 2, yb), (w / 2 + ww / 2, yb), (w / 2, yb - 230)], fill=255)
    d.rectangle([w / 2 - 26, 560, w / 2 + 26, 630], fill=255)
    t_ = paper(m, (36, 104, 70), 1.4)
    sn = Image.new("L", (w, h), 0); ds = ImageDraw.Draw(sn)
    for i in range(4):
        ww = 420 - i * 90; yb = 560 - i * 120
        for k_ in range(7):
            xx = w / 2 - ww / 2 + 20 + k_ * (ww - 40) / 6; ds.ellipse([xx - 18, yb - 14, xx + 18, yb + 8], fill=255)
    t_.alpha_composite(paper(sn, (245, 250, 255), .3, edge=False))
    tr = Image.new("L", (w, h), 0); ImageDraw.Draw(tr).rectangle([w / 2 - 26, 560, w / 2 + 26, 630], fill=255)
    t_.alpha_composite(paper(tr, (110, 70, 40), .3, edge=False))
    return t_


ORN = [(150, 470), (300, 480), (230, 400), (175, 330), (285, 335), (230, 250), (200, 180), (262, 190), (120, 520), (340, 520), (230, 470)]


def ornament(kind, r=20):
    s = r * 2 + 50; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = s / 2
    if kind == "apple":
        d.ellipse([c - r, c - r * .9, c + r, c + r], fill=(200, 30, 40, 255)); d.line([(c, c - r * .8), (c + 4, c - r * 1.3)], fill=(90, 60, 30, 255), width=4)
        d.ellipse([c - r * .55, c - r * .5, c - r * .15, c - r * .1], fill=(255, 160, 160, 200))
    elif kind == "cake":
        pts = [(c + r * (1 if i % 2 == 0 else .5) * math.cos(-math.pi / 2 + i * math.pi / 5), c + r * (1 if i % 2 == 0 else .5) * math.sin(-math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(pts, fill=(200, 140, 70, 255)); d.line(pts + [pts[0]], fill=(250, 235, 210, 255), width=3)
    else:
        col = {"gold": (230, 180, 60), "red": (200, 40, 60), "blue": (70, 110, 200), "silver": (200, 210, 225)}[kind]
        yy, xx = np.mgrid[:s, :s] - c; dd = np.sqrt(xx ** 2 + yy ** 2) / r
        a = np.clip((1 - dd) * r / 1.5, 0, 1)
        shade = np.clip(1.15 - .55 * ((xx + r * .35) ** 2 + (yy + r * .35) ** 2) ** .5 / r, .35, 1.25)
        spec = np.exp(-(((xx + r * .38) ** 2 + (yy + r * .4) ** 2) / (r * .18) ** 2)) * 1.3
        rgb = np.clip(np.array(col)[None, None] / 255 * shade[..., None] + spec[..., None], 0, 1)
        im = Image.fromarray((np.dstack([rgb, a]) * 255).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
        d.rectangle([c - 5, c - r - 7, c + 5, c - r + 2], fill=(200, 190, 160, 255))
    return im


def ledger():
    w, h = 420, 300
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.polygon([(10, 40), (w / 2, 60), (w - 10, 40), (w - 10, h - 20), (w / 2, h), (10, h - 20)], fill=255)
    b = paper(m, (240, 226, 190), 1.3)
    d2 = ImageDraw.Draw(b)
    for i in range(7):
        y = 40 + 100 + i * 24
        d2.line([(40 + 40, y), (40 + 190, y + 4)], fill=(110, 80, 60, 200), width=3); d2.line([(40 + 230, y + 4), (40 + 380, y)], fill=(110, 80, 60, 200), width=3)
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf", 40); d2.text((40 + 250, 40 + 60), "1521", font=f, fill=(150, 40, 40, 255))
    q = Image.new("L", (w + 80, h + 80), 0); dq = ImageDraw.Draw(q); dq.polygon([(330, 20), (470, -40 + 40), (360, 120)], fill=255)
    b.alpha_composite(paper(q.crop((0, 0, w, h)), (250, 250, 245), .4))
    return b


def coin():
    s = 120; m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s, s], fill=255)
    c = paper(m, (226, 180, 70), .6); d = ImageDraw.Draw(c); d.ellipse([40 + 18, 40 + 18, 40 + s - 18, 40 + s - 18], outline=(170, 120, 40, 255), width=5)
    return c


def guard():
    w, h = 260, 440
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(70, 430), (190, 430), (170, 170), (90, 170)], fill=255); d.ellipse([90, 90, 170, 170], fill=255)
    d.polygon([(70, 110), (190, 110), (160, 50), (100, 50)], fill=255); d.line([(200, 120), (200, 430)], fill=255, width=10)
    g = paper(m, (60, 90, 70), 1.2)
    l = Image.new("L", (w, h), 0); ImageDraw.Draw(l).rectangle([40, 250, 72, 300], fill=255); g.alpha_composite(paper(l, (255, 205, 110), .4))
    return g


def vitrine():
    w, h = 460, 380
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([20, 300, w - 20, 370], fill=(120, 70, 40, 255)); d.rectangle([30, 40, w - 30, 300], fill=(200, 230, 255, 60), outline=(230, 240, 255, 220), width=6)
    for k_ in range(3): d.line([(60 + k_ * 40, 60), (40 + k_ * 40, 140)], fill=(255, 255, 255, 120), width=6)
    return im


def sun_dry():
    s = 300; m = Image.new("L", (s, s), 0); d = ImageDraw.Draw(m); d.ellipse([70, 70, 230, 230], fill=255)
    for i in range(12):
        a = i / 12 * 6.283; d.polygon([(150 + math.cos(a) * 95, 150 + math.sin(a) * 95), (150 + math.cos(a + .12) * 145, 150 + math.sin(a + .12) * 145), (150 + math.cos(a + .26) * 95, 150 + math.sin(a + .26) * 95)], fill=255)
    return paper(m, (255, 150, 50), .8)


def blowpipe():
    w, h = 520, 120
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 50, 400, 70], 8, fill=255)
    return paper(m, (150, 150, 160), .6)


def card_art(kind):
    w, h = 400, 470
    card = Image.new("L", (w, h), 0); ImageDraw.Draw(card).rounded_rectangle([0, 0, w, h], 36, fill=255)
    c = paper(card, (250, 238, 228), 1.3)
    t_ = big_tree().resize((230, 320))
    if kind == "fake":
        bx = Image.new("L", (w, h), 0); ImageDraw.Draw(bx).rectangle([110, 300, 290, 360], fill=255); 
        c.alpha_composite(t_, (40 + 85, 40 + 20)); c.alpha_composite(paper(bx, (200, 160, 110), .5))
        d = ImageDraw.Draw(c); d.text((40 + 150, 40 + 312), "XXL", font=ImageFont.truetype(POP, 34), fill=(110, 60, 30, 255))
    else:
        c.alpha_composite(t_, (40 + 85, 40 + 20))
        p = Image.new("L", (w, h), 0); ImageDraw.Draw(p).polygon([(120, 330), (280, 330), (260, 370), (140, 370)], fill=255)
        c.alpha_composite(paper(p, (180, 80, 60), .5))
    return c


def japan_village():
    w, h = 1000, 520
    lay = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); glow = Image.new("L", (w + 80, h + 80), 0)
    r = np.random.default_rng(12); x = 10
    walls = [(240, 228, 205), (226, 210, 186), (236, 222, 200)]
    while x < w - 90:
        hw = r.uniform(120, 170); hh = r.uniform(130, 190); top = h - hh
        if 360 < x + hw / 2 < 640: x += hw + 10; continue
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rectangle([x, top, x + hw, h], fill=255)
        lay.alpha_composite(paper(m, walls[r.integers(0, 3)], 1.0))
        rm = Image.new("L", (w, h), 0); d = ImageDraw.Draw(rm)
        d.polygon([(x - 34, top + 10), (x - 18, top - 4), (x + hw / 2, top - hw * .42), (x + hw + 18, top - 4), (x + hw + 34, top + 10), (x + hw / 2, top - hw * .30)], fill=255)
        if r.random() < .5:
            d.rectangle([x + hw * .25, top - hw * .55, x + hw * .75, top - hw * .32], fill=255)
            d.polygon([(x + hw * .1, top - hw * .5), (x + hw / 2, top - hw * .8), (x + hw * .9, top - hw * .5)], fill=255)
        lay.alpha_composite(paper(rm, (60, 64, 90), 1.0))
        dd = ImageDraw.Draw(lay); dg = ImageDraw.Draw(glow); ox = 40
        for k_ in range(3):
            wx = x + 12 + k_ * (hw - 24) / 3
            dd.rectangle([ox + wx + 4, 40 + top + 30, ox + wx + (hw - 24) / 3 - 4, 40 + top + 30 + hh * .45], fill=(255, 214, 140, 255))
            dg.rectangle([ox + wx + 4, 40 + top + 30, ox + wx + (hw - 24) / 3 - 4, 40 + top + 30 + hh * .45], fill=255)
            dd.line([(ox + wx + (hw - 24) / 6, 40 + top + 30), (ox + wx + (hw - 24) / 6, 40 + top + 30 + hh * .45)], fill=(90, 60, 50, 255), width=3)
        # lanterne rouge
        lx = x + hw * .5; dd.ellipse([ox + lx - 14, 40 + top + 4, ox + lx + 14, 40 + top + 36], fill=(220, 50, 50, 255)); dg.ellipse([ox + lx - 14, 40 + top + 4, ox + lx + 14, 40 + top + 36], fill=255)
        x += hw + r.uniform(12, 30)
    return lay, glow.filter(ImageFilter.GaussianBlur(14))


def fuji():
    w, h = 1000, 520
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(0, h), (380, 160), (430, 120), (570, 120), (620, 160), (w, h)], fill=255)
    f = paper(m, (90, 110, 170), 1.0)
    s_ = Image.new("L", (w, h), 0); ds = ImageDraw.Draw(s_)
    ds.polygon([(380, 160), (430, 120), (570, 120), (620, 160), (580, 200), (545, 175), (510, 215), (470, 180), (430, 210)], fill=255)
    f.alpha_composite(paper(s_, (245, 248, 255), .3, edge=False))
    return f


def bucket(sc_=1.0):
    w, h = 380, 420
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.polygon([(40, 120), (340, 120), (300, 410), (80, 410)], fill=255)
    b = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    stripes = Image.new("RGBA", (w, h), (250, 248, 240, 255)); ds = ImageDraw.Draw(stripes)
    for i in range(0, w, 56): ds.rectangle([i, 0, i + 27, h], fill=(206, 34, 46, 255))
    st = Image.new("RGBA", (w, h), (0, 0, 0, 0)); st.paste(stripes, (0, 0), m)
    sh = paper(m, (0, 0, 0), 1.4); sh2 = Image.new("RGBA", sh.size, (0, 0, 0, 0)); sh2.alpha_composite(sh)
    a = np.asarray(sh2, np.float32); a[..., :3] = 0; a[..., 3] *= .5; b.alpha_composite(Image.fromarray(a.astype(np.uint8), "RGBA"))
    b.alpha_composite(st, (40, 40))
    rim = Image.new("L", (w, h), 0); ImageDraw.Draw(rim).rounded_rectangle([30, 110, 350, 140], 10, fill=255); b.alpha_composite(paper(rim, (250, 248, 240), .4, edge=False))
    ch = Image.new("L", (w, h), 0); dc = ImageDraw.Draw(ch)
    for (cx, cy, rx, ry) in [(110, 95, 60, 40), (190, 70, 70, 50), (270, 95, 60, 42), (150, 40, 55, 38), (240, 40, 55, 38)]: dc.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    chick = paper(ch, (214, 140, 60), .6)
    dd = ImageDraw.Draw(chick); r = np.random.default_rng(1)
    for _ in range(90):
        px, py = r.uniform(60, 330) + 40, r.uniform(10, 130) + 40; dd.ellipse([px - 4, py - 3, px + 4, py + 3], fill=(180, 100, 40, 200))
    out = Image.new("RGBA", b.size, (0, 0, 0, 0)); out.alpha_composite(chick, (0, 0)); out.alpha_composite(b)
    return out


def turkey():
    w, h = 380, 300
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.ellipse([60, 60, 330, 240], fill=255); d.ellipse([20, 140, 120, 200], fill=255); d.ellipse([270, 140, 370, 200], fill=255)
    t_ = paper(m, (196, 120, 60), 1.2)
    pl = Image.new("L", (w + 40, h), 0); ImageDraw.Draw(pl).ellipse([0, 210, w + 40, 290], fill=255)
    p = paper(pl, (240, 240, 245), .8, edge=False)
    out = Image.new("RGBA", p.size, (0, 0, 0, 0)); out.alpha_composite(p); out.alpha_composite(t_, (20, 0))
    d2 = ImageDraw.Draw(out)
    for bx in (40 + 30, 40 + 380): d2.ellipse([bx - 12, 40 + 160, bx + 12, 40 + 184], fill=(255, 255, 255, 255))
    return out


def tv():
    w, h = 400, 320
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.rounded_rectangle([0, 0, w, 270], 30, fill=255); d.line([(140, 270), (110, 315)], fill=255, width=10); d.line([(260, 270), (290, 315)], fill=255, width=10)
    t_ = paper(m, (120, 80, 60), 1.2)
    sc_ = Image.new("RGBA", (300, 200), (255, 230, 170, 255)); dsc = ImageDraw.Draw(sc_)
    for i in range(8): dsc.line([(0, i * 25), (300, i * 25)], fill=(255, 210, 140, 255), width=2)
    sb = bucket().resize((110, 122)); sc_.alpha_composite(sb, (170, 60))
    ss = santa_sil().resize((90, 126)); sc_.alpha_composite(ss, (40, 60))
    t_.alpha_composite(sc_, (40 + 50, 40 + 35))
    return t_


def people_queue(n=7):
    w, h = 900, 260
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    for i in range(n):
        x = 60 + i * 120
        d.ellipse([x - 26, 20, x + 26, 72], fill=255); d.rounded_rectangle([x - 40, 76, x + 40, 250], 30, fill=255)
    cols = [(80, 110, 170), (170, 70, 90), (70, 140, 110), (200, 150, 60)]
    out = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    for i in range(n):
        mm = Image.new("L", (w, h), 0); dm = ImageDraw.Draw(mm); x = 60 + i * 120
        dm.ellipse([x - 26, 20, x + 26, 72], fill=255); dm.rounded_rectangle([x - 40, 76, x + 40, 250], 30, fill=255)
        out.alpha_composite(paper(mm, cols[i % 4], .8))
    return out


def clock():
    s = 220; m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s, s], fill=255)
    c = paper(m, (250, 246, 236), 1.0); d = ImageDraw.Draw(c)
    d.ellipse([40 + 6, 40 + 6, 40 + s - 6, 40 + s - 6], outline=(200, 50, 60, 255), width=10)
    return c


def calendar_page():
    w, h = 260, 300
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 20, fill=255)
    c = paper(m, (250, 246, 236), 1.1); d = ImageDraw.Draw(c)
    d.rounded_rectangle([40, 40, 40 + w, 40 + 70], 20, fill=(206, 34, 46, 255)); d.rectangle([40, 40 + 40, 40 + w, 40 + 70], fill=(206, 34, 46, 255))
    f = ImageFont.truetype(POP, 40); d.text((40 + 70, 40 + 10), "DÉC.", font=f, fill=(255, 255, 255, 255))
    f2 = ImageFont.truetype(POP, 120); d.text((40 + 60, 40 + 90), "24", font=f2, fill=(60, 40, 50, 255))
    return c


def card_food(kind):
    w, h = 400, 470
    card = Image.new("L", (w, h), 0); ImageDraw.Draw(card).rounded_rectangle([0, 0, w, h], 36, fill=255)
    c = paper(card, (250, 238, 228), 1.3)
    art = (turkey().resize((300, 236)) if kind == "turkey" else bucket().resize((250, 276)))
    c.alpha_composite(art, (40 + w // 2 - art.width // 2, 40 + 40))
    return c


from case4 import reindeer as _reindeer


def store():
    w, h = 520, 420
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.rectangle([20, 80, 500, 420], fill=255); d.rectangle([180, 20, 340, 90], fill=255)
    b = paper(m, (190, 170, 150), 1.3)
    aw = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0)); da = ImageDraw.Draw(aw)
    for i in range(10): da.polygon([(40 + 20 + i * 48, 40 + 150), (40 + 68 + i * 48, 40 + 150), (40 + 68 + i * 48, 40 + 200), (40 + 44 + i * 48, 40 + 215), (40 + 20 + i * 48, 40 + 200)], fill=((206, 34, 46, 255) if i % 2 else (250, 248, 240, 255)))
    b.alpha_composite(aw)
    dd = ImageDraw.Draw(b)
    for wx in (60, 200, 340):
        dd.rectangle([40 + wx, 40 + 240, 40 + wx + 120, 40 + 360], fill=(255, 214, 140, 255))
    f = ImageFont.truetype(POP, 40); dd.text((40 + 205, 40 + 32), "STORE", font=f, fill=(90, 50, 40, 255))
    return b


def booklet(col=(206, 40, 50)):
    w, h = 200, 260
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w, h], 10, fill=255)
    b = paper(m, col, .8); d = ImageDraw.Draw(b)
    d.ellipse([40 + 120, 40 + 120, 40 + 150, 40 + 150], fill=(255, 60, 60, 255)); d.rectangle([40 + 20, 40 + 30, 40 + 180, 40 + 60], fill=(255, 240, 220, 255))
    return b


def name_tag(txt):
    f = ImageFont.truetype(POP, 64); d0 = ImageDraw.Draw(Image.new("RGB", (4, 4))); tw = int(d0.textlength(txt, font=f))
    m = Image.new("L", (tw + 80, 120), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, tw + 80, 120], 24, fill=255)
    b = paper(m, (250, 244, 232), .8); d = ImageDraw.Draw(b); d.text((40 + 40, 40 + 18), txt, font=f, fill=(80, 50, 60, 255))
    return b


def notes():
    w, h = 300, 260
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.ellipse([20, 170, 100, 230], fill=255); d.rectangle([84, 40, 100, 200], fill=255)
    d.ellipse([170, 140, 250, 200], fill=255); d.rectangle([234, 10, 250, 170], fill=255); d.polygon([(84, 40), (250, 10), (250, 50), (84, 80)], fill=255)
    return paper(m, (255, 214, 120), .8)


def vinyl():
    s = 300; m = Image.new("L", (s, s), 0); ImageDraw.Draw(m).ellipse([0, 0, s, s], fill=255)
    v = paper(m, (30, 28, 36), 1.2); d = ImageDraw.Draw(v)
    for r in range(40, 140, 14): d.ellipse([40 + 150 - r, 40 + 150 - r, 40 + 150 + r, 40 + 150 + r], outline=(60, 56, 70, 255), width=2)
    d.ellipse([40 + 105, 40 + 105, 40 + 195, 40 + 195], fill=(206, 40, 50, 255)); d.ellipse([40 + 144, 40 + 144, 40 + 156, 40 + 156], fill=(20, 20, 20, 255))
    return v


def big_star():
    s = 340; m = Image.new("L", (s, s), 0); d = ImageDraw.Draw(m)
    d.polygon([(170 + 160 * math.cos(-math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .45), 170 + 160 * math.sin(-math.pi / 2 + i * math.pi / 5) * (1 if i % 2 == 0 else .45)) for i in range(10)], fill=255)
    return paper(m, (255, 205, 80), 1.0)


def card_icon(kind):
    w, h = 400, 470
    card = Image.new("L", (w, h), 0); ImageDraw.Draw(card).rounded_rectangle([0, 0, w, h], 36, fill=255)
    c = paper(card, (250, 238, 228), 1.3)
    if kind == "music":
        art = notes().resize((300, 260))
    else:
        m = Image.new("L", (300, 260), 0); d = ImageDraw.Draw(m); d.rectangle([20, 90, 280, 250], fill=255); d.polygon([(20, 40), (280, 0), (285, 40), (25, 80)], fill=255)
        art = paper(m, (40, 40, 50), .8); da = ImageDraw.Draw(art)
        for i in range(6): da.polygon([(40 + 40 + i * 45, 40 + 34 - i * 6), (40 + 62 + i * 45, 40 + 30 - i * 7), (40 + 70 + i * 45, 40 + 64 - i * 7), (40 + 48 + i * 45, 40 + 68 - i * 6)], fill=(250, 250, 250, 255))
    c.alpha_composite(art.resize((300, 260)) if art.width != 300 else art, (40 + w // 2 - 150, 40 + 60))
    return c


def cap_img(wd, hi):
    f = ImageFont.truetype(POP, 82)
    return fee.word_img(wd, (255, 214, 90, 255) if hi else (255, 255, 255, 255), 82)


def render(sc, words, out):
    DUR = sc["dur"]; NF = int(DUR * FPS); O = sc["offset"]
    W_ = [(w, a + O, b + O) for w, a, b in words]
    def k(word, after=0):
        for w, a, b in W_:
            if a >= after and w.lower().strip(".,!?…").startswith(word.lower()): return a
        raise KeyError(word)
    T = dict(att=O, pere=-1.0, magasin=k("magasin"), d1939=k("1939"), chicago=k("Chicago"), robert=k("Robert"), histoire=k("histoire"),
             moque=k("moque"), nez=k("nez", k("moque")), rollo=k("Rollo"), regi=k("Reginald"), millions=k("millions"), livrets=k("livrets"),
             chanson=k("chanson"), star=k("star"), toi=k("toi") - .25, a=k("chansons"), b=k("films"), com=k("commentaire"), sub=k("abonne"))
    T.update(coca=T["magasin"], inv=T["magasin"], port=T["d1939"], y31=T["millions"], marque=T["chanson"], celebre=T["star"], filles=T["magasin"], males=T["d1939"],
             perdent=T["millions"], france=T["magasin"], d1521=T["d1939"], d1858=T["millions"], nees=T["star"], dinde=T["magasin"], poulet=T["magasin"])
    sc["EVM"] = dict(att=T["att"], pere=.2, magasin=T["magasin"], big1=T["d1939"], robert=T["robert"], moque=T["moque"], rollo=T["rollo"], regi=T["regi"],
                     big2=T["millions"], chanson=T["chanson"], big3=T["star"], toi=T["toi"], a=T["a"], b=T["b"], com=T["com"], sub=T["sub"])
    T["pere"] = -1.0   # décor déjà déplié dès la 1re image (accroche immédiate)
    sc["T"] = T
    SKY = sky.Sky(); BOOK = popup.book()
    far = paper(hills(1000, 520, 2.2, 90, 1, .45), (78, 104, 168), 1.0)
    mid_l, mid_glow = alsace_village()
    near_m = hills(1060, 300, 1.4, 35, 4, .62); dn = ImageDraw.Draw(near_m)
    for tx, ts in [(90, 150), (200, 110), (860, 160), (970, 120), (760, 90)]: tree(dn, tx, 215, ts * .9)
    near = paper(near_m, (240, 246, 255), 1.4)
    SANTA = santa_sil(); BOT = bottle(); STAMP = stamp(); MOON, SUN = moon_card(False), moon_card(True)
    VRAI = stamp("VRAI !", (30, 140, 80, 255)); BUB = bubble(); FILLES = stamp("FILLES !", (200, 140, 30, 255))
    RUDO = _reindeer(1.0, True, nose=True); STORE = store(); BOOKS = [booklet(c) for c in ((206, 40, 50), (40, 110, 80), (60, 90, 170))]
    T_ROL, T_REG = name_tag("Rollo"), name_tag("Reginald"); NOTES = notes(); VIN = vinyl(); STAR = big_star(); NON = stamp("NON !", (214, 40, 50, 255))
    OTH = _reindeer(1.0); HAHA = text_img("HA HA !", ImageFont.truetype(POP, 56), (255, 244, 236))
    VRAI = stamp("VRAI !", (30, 140, 80, 255))
    APPLE = ornament("apple"); CAKE = ornament("cake", 16); BALLS = [ornament(k_, 22) for k_ in ("gold", "red", "blue", "silver")]
    def tmed(txt, sz):
        sz_ = 230; m_ = Image.new("L", (sz_, sz_), 0); ImageDraw.Draw(m_).ellipse([0, 0, sz_, sz_], fill=255)
        c_ = paper(m_, (250, 236, 222), 1.1); d_ = ImageDraw.Draw(c_); f_ = ImageFont.truetype(POP, sz)
        bb = d_.textbbox((0, 0), txt, font=f_); d_.text((40 + sz_ / 2 - (bb[2] - bb[0]) / 2 - bb[0], 40 + sz_ / 2 - (bb[3] - bb[1]) / 2 - bb[1]), txt, font=f_, fill=(150, 30, 60, 255))
        return c_
    MED = [tmed("1939", 70)]
    MIL = text_img("2,4 MILLIONS\nde livrets", lora(96, False, 700), (255, 214, 120))
    NAG = text_img("CHICAGO", ImageFont.truetype(POP, 60), (255, 244, 236))
    MOON, SUN = card_icon("music"), card_icon("film")
    ATT = None
    HOOK = text_img(sc.get("hook", "Tu ne vas pas\nle croire…"), lora(86, False, 700), (255, 222, 140))
    if HOOK.width > 980: HOOK = HOOK.resize((980, int(HOOK.height * 980 / HOOK.width)))
    HOOK_END = sc.get("hook_end", 3.6)
    CHIP = text_img(sc.get("chip", ""), ImageFont.truetype(POP, 44), (255, 255, 255)) if sc.get("chip") else None
    Y31 = text_img("1931", lora(190, False, 700), (255, 214, 120))
    QT = text_img("Et toi ?", lora(120, False, 700), (255, 244, 236))
    LA = text_img("Chansons\nde Noël", ImageFont.truetype(POP, 44), (110, 30, 70), shadow=(255, 240, 230))
    LB = text_img("Films\nde Noël", ImageFont.truetype(POP, 44), (110, 30, 70), shadow=(255, 240, 230))
    SYM_M = text_img("♂", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90), (120, 170, 255))
    SYM_F = text_img("♀", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 90), (255, 140, 180))
    NEXT = text_img("La suite demain", ImageFont.truetype(POP, 42), (255, 230, 240))
    SB0, SB1 = fee.sub_button(0), fee.sub_button(1); FING = fee.finger(); VS = fee.vs_badge()
    SPK = {r: sprite(r, c, True) for r, c in [(4, (255, 210, 130)), (6, (255, 160, 200)), (9, (255, 240, 220))]}
    snow = [(R.uniform(0, W), R.uniform(-H, H), R.uniform(40, 110), R.uniform(15, 40), R.uniform(0, 6.3), R.choice([5, 7, 10])) for _ in range(80)]
    FLK = {r: paper(Image.fromarray((np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r).astype(np.uint8) * 255), (255, 248, 250), .25, edge=False) for r in (5, 7, 10)}
    bubbles_fx = [(R.uniform(-60, 60), R.uniform(150, 420), R.uniform(3, 9), R.uniform(0, 6)) for _ in range(30)]
    # captions : groupes de 3-4 mots
    groups, cur = [], []
    for i, (w, a, b) in enumerate(W_):
        if w in "!?": continue
        cur.append(i)
        if len(cur) >= 3 or sum(len(W_[j][0]) for j in cur) >= 15 or w.endswith((",", ".", "!", "?", "…")) or (i + 1 < len(W_) and W_[i + 1][1] - b > .35):
            groups.append(cur); cur = []
    if cur: groups.append(cur)
    CI = {}
    def ci(i, hi):
        if (i, hi) not in CI: CI[(i, hi)] = cap_img(W_[i][0].strip("!?"), hi)
        return CI[(i, hi)]
    EV = [T[x] for x in ("magasin", "d1939", "moque", "rollo", "millions", "chanson", "star", "toi", "a", "b", "sub")]
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)

    def rise(img, cx, base_y, kk, al=1.0, rot=0.0):
        if kk <= .01: return
        im = img.resize((img.width, max(4, int(img.height * kk))), Image.BILINEAR)
        if rot: im = im.rotate(rot, expand=True, resample=Image.BILINEAR)
        over(fr, im, cx, base_y - im.height / 2, al)

    def pop(img, cx, cy, kk, al=1.0, rot=0.0):
        if kk <= .01: return
        im = img.resize((max(4, int(img.width * kk)), max(4, int(img.height * kk))), Image.BILINEAR)
        if rot: im = im.rotate(rot, expand=True, resample=Image.BILINEAR)
        over(fr, im, cx, cy, al)

    for fi in range(NF):
        t = fi / FPS; fr = SKY.frame(t)
        shake = 0.0
        for (x, y, vy, sw, ph, r) in snow:
            over(fr, FLK[r], x + sw * math.sin(t * .8 + ph), (y + vy * t) % (H + 40) - 20, .8)
        # --- ACCROCHE : grand titre choc dès la 1re image
        if t < HOOK_END + .3:
            al = 1 - smooth((t - HOOK_END) / .3)
            kk = 1 + .12 * math.exp(-t * 6)
            pop(HOOK, W / 2, 400, kk, al)
        # --- livre
        opn = smooth((t - T["pere"] + .1) / .4)
        b2 = BOOK.resize((max(4, int(BOOK.width * (.55 + .45 * opn))), BOOK.height), Image.BILINEAR)
        over(fr, b2, W / 2, GUT + 95, 1)
        fl = T["toi"] - .15; flipk = smooth((t - fl) / .4)
        base = GUT + 40
        if t < fl + .5:
            ok = 1 - flipk; p0 = T["pere"]
            kF = eob((t - p0) / .5) * ok; kM = eob((t - p0 - .12) / .5) * ok; kN = eob((t - p0 - .24) / .5) * ok
            par = math.sin(t * .6) * 12
            rise(far, W / 2 + par * .3, base - 10, kF)
            if kM > .01:
                gl = mid_glow.resize((mid_l.width, max(4, int(mid_l.height * kM))))
                lay = (np.asarray(gl, np.float32)[..., None] / 255 * np.array([1., .7, .35]) * (.75 + .25 * math.sin(t * 3))).astype(np.float32)
                add(fr, lay, W / 2 + par * .6, base - mid_l.height * kM / 2, 1)
            rise(mid_l, W / 2 + par * .6, base, kM)
            rise(near, W / 2 + par, base + 80, kN)
            sk = eob((t - p0 - .35) / .45) * ok
            sx = 330 + (t - p0) * 14; bob = abs(math.sin(t * 3)) * 3
            # le Père Noël se fait plus discret quand la frise occupe la scène
            # --- Rudolph, héros au centre, nez rouge qui brille, présent dès la 1re image
            rk = 1.0 if t < T["moque"] or t > T["regi"] else 1.0
            add(fr, fee.rays(t * .8, .35), W / 2, 1100, 1)
            RW = RUDO.resize((int(RUDO.width * .95), int(RUDO.height * .95)))
            rise(RW, W / 2 - 20, base + 70 - abs(math.sin(t * 2)) * 6, 1)
            nx, ny = W / 2 - 20 - RW.width / 2 + 500 * .95, base + 70 - RW.height + 252 * .95 - abs(math.sin(t * 2)) * 6
            add(fr, sprite(34, (255, 50, 50)) * (.7 + .3 * math.sin(t * 5)), nx, ny, 1)
            # --- le grand magasin
            mg = t - max(T["magasin"], HOOK_END - .1)
            if mg > 0 and t < T["d1939"] + .2:
                al = 1 - smooth((t - T["d1939"]) / .25)
                pop(STORE, W / 2, 620, eob(mg / .45), al)
            # --- 1939 à Chicago, Robert May écrit l'histoire
            mt = t - T["d1939"]
            if mt > 0 and t < T["moque"]:
                al = 1 - smooth((t - T["moque"] + .25) / .25)
                pop(MED[0], W / 2, 330, eob(mt / .4), al)
                ct = t - T["chicago"] + .2
                if ct > 0: pop(NAG, W / 2, 520, eob(ct / .4), al)
                ht = t - T["histoire"] + .3
                if ht > 0:
                    for i, bk in enumerate(BOOKS):
                        pop(bk, W / 2 - 220 + i * 220, 720 + 8 * math.sin(t * 2 + i), eob((ht - i * .12) / .4), al, (-8, 0, 8)[i])
            # --- les autres rennes se moquent
            mq = t - T["moque"] + .1
            if mq > 0 and t < T["rollo"]:
                al = 1 - smooth((t - T["rollo"] + .2) / .2)
                for i, (x, flp) in enumerate(((230, False), (850, True))):
                    o = OTH.transpose(Image.FLIP_LEFT_RIGHT) if flp else OTH
                    pop(o.resize((int(o.width * .6), int(o.height * .6))), x, 700, eob((mq - i * .15) / .4), al)
                    pop(HAHA, x, 470 + 10 * math.sin(t * 8 + i), eob((mq - .3 - i * .15) / .3), al, (-8, 8)[i])
            # --- Rollo ? Reginald ? -> NON
            rl = t - T["rollo"] + .1
            if rl > 0 and t < T["millions"]:
                al = 1 - smooth((t - T["millions"] + .2) / .2)
                pop(T_ROL, W / 2 - 170, 560, eob(rl / .35), al, -6)
                rg = t - T["regi"] + .1
                if rg > 0: pop(T_REG, W / 2 + 150, 720, eob(rg / .35), al, 5)
                nn = t - T["regi"] - .5
                if nn > 0: pop(NON, W / 2, 640, 1 + .7 * math.exp(-nn * 10), min(1, nn / .1) * al, -10)
            # --- 2,4 millions de livrets qui tombent
            ml = t - T["millions"] + .3
            if ml > 0 and t < T["chanson"]:
                al = 1 - smooth((t - T["chanson"] + .2) / .2)
                pop(MIL, W / 2, 470, eob(ml / .45), al)
                for i in range(14):
                    yy = (ml * 520 + i * 137) % 900 + 450; xx = 80 + (i * 173) % 920
                    pop(BOOKS[i % 3], xx, yy, .45, al * min(1, ml / .3), (i * 37 + ml * 120) % 360)
            # --- la chanson, puis la star
            ch = t - T["chanson"] + .1
            if ch > 0 and t < T["toi"]:
                al = 1 - smooth((t - T["toi"] + .2) / .2)
                pop(VIN, W / 2 - 180, 600, eob(ch / .4), al, t * 90 % 360)
                pop(NOTES, W / 2 + 190, 560 + 15 * math.sin(t * 4), eob((ch - .2) / .4), al)
                st_ = t - T["star"] + .2
                if st_ > 0:
                    add(fr, fee.rays(t * 1.4, .9 * min(1, st_ / .4) * al), W / 2, 700, 1)
                    pop(STAR, W / 2, 700, eob(st_ / .45), al, 8 * math.sin(t * 2))
        # --- page tournée : la question
        if t > fl:
            lt = t - fl
            over(fr, QT, W / 2, 380 + (1 - smooth(lt / .4)) * 40, smooth(lt / .4))
            for (tc, card, lab, x) in ((T["a"], MOON, LA, W / 2 - 235), (T["b"], SUN, LB, W / 2 + 235)):
                if t > tc - .1:
                    kk = eob((t - tc + .1) / .45)
                    rise(card, x, GUT + 20 + 6 * math.sin(t * 2 + x), kk, min(1, (t - tc + .1) / .2))
                    over(fr, lab, x, GUT - 75, smooth((t - tc + .1) / .3))
                    c2 = t - tc + .1
                    if c2 < 1:
                        for i in range(20):
                            a_ = i / 20 * 6.283; dist = 80 + c2 * 380
                            add(fr, SPK[[4, 6, 9][i % 3]], x + math.cos(a_) * dist, GUT - 230 + math.sin(a_) * dist, 1 - c2)
            vt = t - T["b"]
            if vt > 0: pop(VS, W / 2, GUT - 240, eob(vt / .4), min(1, vt / .2), 8 * math.sin(vt * 3))
            bt = t - T["com"] + .1
            if bt > 0: pop(BUB, W / 2 + 300, 610 + 10 * math.sin(t * 3), eob(bt / .4), min(1, bt / .2) * (1 - smooth((t - T["sub"] - .2) / .3)))
            st = t - T["sub"] + .1
            if st > 0:
                tap = T["sub"] + .6
                kk = eob(st / .4); btn = SB0 if t < tap else SB1
                pop(btn, W / 2, 640, kk * (1 - .08 * math.exp(-((t - tap) / .08) ** 2)), min(1, st / .2))
                f_ = t - (tap - .5)
                if 0 < f_ < 1.2: over(fr, FING, W / 2 + 150 + 220 * (1 - smooth(f_ / .45)), 700 + 200 * (1 - smooth(f_ / .45)), smooth(f_ / .2) * (1 - smooth((f_ - .9) / .3)))
                if t > tap:
                    dt = t - tap
                    if dt < 1.1:
                        for i in range(30):
                            a_ = i / 30 * 6.283 + i; dist = 60 + dt * 480 * (0.6 + (i % 5) / 6)
                            add(fr, SPK[[4, 6, 9][i % 3]], W / 2 + math.cos(a_) * dist, 640 + math.sin(a_) * dist * .7 + 200 * dt * dt, 1 - dt / 1.1)
                    over(fr, NEXT, W / 2, 760, smooth((dt - .3) / .4))
        # --- feuille qui tourne
        if fl - .05 < t < fl + .45:
            p = (t - fl + .05) / .5; ang = p * math.pi
            pw = int(520 * abs(math.cos(ang))) + 4
            sheet = Image.new("RGBA", (pw, 900), (246, 232, 214, 255))
            over(fr, sheet, W / 2 + (pw / 2 if ang < math.pi / 2 else -pw / 2), GUT - 400, math.sin(ang) * .95)
        # --- sous-titres karaoké
        for gi, g in enumerate(groups):
            g0 = W_[g[0]][1]; g1 = W_[g[-1]][2] + .2
            if gi + 1 < len(groups): g1 = min(g1, W_[groups[gi + 1][0]][1])
            if not (g0 <= t < g1): continue
            pk = max(.6, eob((t - g0 + .05) / .22))
            ims = []
            for i in g:
                hi = W_[i][1] <= t < W_[i][2] + .05
                im = ci(i, hi); s = (1.12 if hi else 1) * pk
                ims.append(im.resize((max(4, int(im.width * s)), max(4, int(im.height * s))), Image.BILINEAR))
            tw = sum(i.width for i in ims) - 18 * (len(ims) - 1)
            if tw > 860:
                sc_ = 860 / tw; ims = [i.resize((max(4, int(i.width * sc_)), max(4, int(i.height * sc_)))) for i in ims]; tw = sum(i.width for i in ims) - 18 * (len(ims) - 1)
            x = W / 2 - tw / 2
            for im in ims:
                over(fr, im, x + im.width / 2, 1530, 1); x += im.width - 18
        # --- caméra : coup de zoom sur chaque évènement + secousses
        zoom = 1.0 + .02 * smooth(t / DUR) + sum(.012 * math.exp(-(t - e) / .4) * min(1, (t - e) / .12) for e in EV if t >= e)
        img = fx.post(fr, t)
        pil = Image.fromarray((img * 255).astype(np.uint8))
        if zoom > 1.001 or abs(shake) > .5:
            zoom = max(zoom, 1.03); cw, ch = W / zoom, H / zoom; ox = max(-(W - cw) / 2, min((W - cw) / 2, shake))
            pil = pil.resize((W, H), Image.BILINEAR, box=((W - cw) / 2 + ox, (H - ch) / 2, (W + cw) / 2 + ox, (H + ch) / 2))
        for e in ():
            fl_ = math.exp(-((t - e) / .07) ** 2)
            if fl_ > .02: pil = Image.blend(pil, Image.new("RGB", pil.size, (255, 235, 240)), fl_ * .35)
        dpb = ImageDraw.Draw(pil)
        dpb.rectangle([0, 0, W, 9], fill=(30, 30, 60)); dpb.rectangle([0, 0, int(W * t / DUR), 9], fill=(255, 205, 90))
        if CHIP is not None and sc.get("chip_t"):
            c0 = sc["chip_t"]; ca = smooth((t - c0) / .3) * (1 - smooth((t - c0 - 4.0) / .3))
            if ca > .01:
                cp = Image.new("RGBA", (CHIP.width + 30, CHIP.height + 10), (180, 30, 60, int(215 * ca)))
                cp.alpha_composite(CHIP.copy() if ca > .99 else Image.fromarray((np.asarray(CHIP, np.float32) * np.array([1, 1, 1, ca])).astype(np.uint8)), (15, 5))
                pil.paste(cp, (int(W / 2 - cp.width / 2), 128), cp)
        pil.paste(fee.WATERMARK, (W - fee.WATERMARK.width - 40, 70), fee.WATERMARK)
        fade = 1 - smooth((t - (DUR - .4)) / .4)
        if fade < 1: pil = Image.fromarray((np.asarray(pil, np.float32) * fade).astype(np.uint8))
        proc.stdin.write(pil.tobytes())
    proc.stdin.close(); proc.wait()
    return T


SR = 44100
def music(sc, path):
    T = sc["T"]; DUR = sc["dur"]; n = int(SR * DUR); out = np.zeros(n, np.float32); rng = np.random.default_rng(4)
    def place(sig, at, g=1.):
        i = int(at * SR)
        if 0 <= i < n: m = min(len(sig), n - i); out[i:i + m] += sig[:m] * g
    def mb(f, d=1.4, a=.1):
        tt = np.arange(int(SR * d)) / SR
        return a * np.exp(-tt * 3.4) * (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 3 * tt) * np.exp(-tt * 8))
    N = {"E": 659.3, "G": 784, "A": 880, "B": 987.8, "C'": 1046.5, "D'": 1174.7}
    mel = [("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("D'", 2), ("D'", 1), ("B", 3), ("C'", 2), ("C'", 1), ("G", 3),
           ("A", 2), ("A", 1), ("C'", 1.5), ("B", .5), ("A", 1), ("G", 1.5), ("A", .5), ("G", 1), ("E", 3)]
    t = T["pere"]
    while t < DUR:
        for note, d in mel:
            if t >= DUR: break
            place(mb(N[note]), t); place(mb(N[note] / 2, 2, .04), t); t += d * .34
    tt = np.arange(n) / SR
    kick = np.zeros(n, np.float32)  # pulsation douce
    beat = .34 * 3
    for bt in np.arange(T["pere"], DUR, beat):
        k_ = np.arange(int(SR * .25)) / SR; place((np.sin(2 * np.pi * (55 + 90 * np.exp(-k_ * 30)) * k_) * np.exp(-k_ * 14) * .22).astype(np.float32), bt)
    out += (sum(np.sin(2 * np.pi * f * tt) for f in (196, 246.9, 293.7)) * .015).astype(np.float32)
    def noise(d, a, sm=18):
        k_ = int(SR * d); x = rng.normal(0, 1, k_).astype(np.float32); x = np.convolve(x, np.ones(sm) / sm, "same")
        return x * np.sin(np.linspace(0, np.pi, k_)) ** 2 * a
    def thud(a=.6):
        k_ = np.arange(int(SR * .4)) / SR; return (a * np.sin(2 * np.pi * (45 + 120 * np.exp(-k_ * 25)) * k_) * np.exp(-k_ * 9)).astype(np.float32)
    def pop_(f=600, a=.25):
        k_ = np.arange(int(SR * .18)) / SR; return a * np.sin(2 * np.pi * f * k_ * (1 + 2 * np.exp(-k_ * 40))) * np.exp(-k_ * 22)
    def chime(a=.12):
        s = np.zeros(int(SR * 1.5), np.float32)
        for i, f in enumerate((1568, 2093, 2637)):
            k_ = np.arange(len(s) - i * 2200) / SR; s[i * 2200:] += a * np.sin(2 * np.pi * f * k_) * np.exp(-k_ * 4)
        return s
    def fizz(d=1.2, a=.08):
        k_ = int(SR * d); x = rng.normal(0, 1, k_).astype(np.float32) * (rng.random(k_) > .985); return x * a * np.exp(-np.linspace(0, 3, k_))
    place(noise(.5, .35, 6), T["att"] - .15); place(thud(.7), T["att"])
    place(noise(.5, .3), T["pere"] - .2)
    for i in range(3): place(pop_(450 + i * 150, .2), T["pere"] + i * .12)
    place(pop_(900, .3), T["coca"]); place(fizz(), T["coca"] + .05)
    place(thud(.8), T["inv"]); place(noise(.12, .3, 3), T["inv"])
    for i in range(3): place(pop_(600 + i * 100, .18), T["port"] + i * .45 if i < 2 else T["y31"])
    place(thud(.6), T["y31"]); place(chime(), T["y31"] + .05)
    place(noise(.6, .25), T["marque"] - .2); place(chime(.14), T["celebre"])
    place(noise(.5, .35), T["toi"] - .2)
    place(pop_(700), T["a"]); place(pop_(820), T["b"]); place(thud(.4), T["b"] + .1)
    place(pop_(1000, .2), T["com"]); place(pop_(900, .22), T["sub"]); place(chime(.1), T["sub"] + .6)
    out = np.tanh(out * 1.5) * .8
    d = int(SR * .21); out[d:] += out[:-d] * .22
    st = np.stack([out, np.roll(out, 300)], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())


def make(words_json, voice, out, offset=.15, **extra):
    words = json.load(open(words_json))
    clean = []
    for w, a, b in words:
        if w in ("!", "?"): continue
        clean.append([w, a, b])
    sc = dict(offset=offset, dur=offset + clean[-1][2] + 1.8); sc.update(extra)
    render(sc, clean, out + "_v.mp4")
    fx.music(sc["EVM"], sc["dur"], out + "_m.wav")
    ms = int(offset * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + "_v.mp4", "-i", out + "_m.wav", "-i", voice, "-filter_complex",
                    fx.MIX.format(ms=ms),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out + ".mp4"], check=True)
    return sc


if __name__ == "__main__":
    import sys
    make(sys.argv[1], sys.argv[2], sys.argv[3])
