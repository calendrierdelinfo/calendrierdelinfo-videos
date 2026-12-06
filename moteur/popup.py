"""Style « Il était une fois » : livre pop-up en papier découpé, texte à l'écran (aucune voix nécessaire)."""
import math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from advent import W, H, FPS, smooth, over, add, sprite
import fee

LORA = "/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf"
LORA_I = "/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf"
POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
R = np.random.default_rng(5)
GUT = 1430  # ligne du pli du livre


def lora(s, italic=False, w=700):
    f = ImageFont.truetype(LORA_I if italic else LORA, s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f


def eob(x, s=1.70158):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ------------------------------------------------ papier
GRAIN = Image.fromarray((R.normal(128, 22, (H, W))).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))


def paper(mask, col, depth=1.0, edge=True):
    """mask: L image ; renvoie un calque RGBA papier découpé avec ombre portée."""
    w, h = mask.size
    pad = 40
    m = Image.new("L", (w + pad * 2, h + pad * 2), 0); m.paste(mask, (pad, pad))
    g = GRAIN.crop((0, 0, m.width, m.height))
    base = Image.new("RGB", m.size, col)
    gn = np.asarray(g, np.float32) / 128
    arr = np.asarray(base, np.float32) * (0.93 + 0.07 * gn[..., None])
    if edge:  # liseré clair en haut du découpage
        ma = np.asarray(m, np.float32) / 255
        up = np.roll(ma, 3, 0)
        hl = np.clip(ma - up, 0, 1)[..., None]
        arr = arr + hl * 70
    rgb = Image.fromarray(arr.clip(0, 255).astype(np.uint8))
    lay = Image.new("RGBA", m.size, (0, 0, 0, 0)); lay.paste(rgb, (0, 0), m)
    sh = Image.new("RGBA", m.size, (20, 4, 18, 0))
    sa = m.filter(ImageFilter.GaussianBlur(10 * depth)).point(lambda v: int(v * .55))
    sh.putalpha(sa)
    out = Image.new("RGBA", m.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (int(8 * depth), int(14 * depth)))
    out.alpha_composite(lay)
    return out


def hills(w, h, n, amp, seed, base_frac=.55):
    r = np.random.default_rng(seed)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    pts = [(0, h)]
    ph = r.uniform(0, 6, 3)
    for x in range(0, w + 1, 10):
        y = h * base_frac - amp * (.6 * math.sin(x / w * math.pi * n + ph[0]) + .3 * math.sin(x / w * math.pi * n * 2.3 + ph[1]) + .1 * math.sin(x / w * 17 + ph[2]))
        pts.append((x, y))
    pts.append((w, h)); d.polygon(pts, fill=255)
    return m


def tree(d, x, y, s):
    for i in range(3):
        ww = s * (1 - i * .25); yy = y - i * s * .45
        d.polygon([(x - ww / 2, yy), (x + ww / 2, yy), (x, yy - s * .7)], fill=255)
    d.rectangle([x - s * .06, y, x + s * .06, y + s * .15], fill=255)


def village(col=(74, 22, 66)):
    w, h = 1000, 560
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    win = Image.new("L", (w, h), 0); dw = ImageDraw.Draw(win)
    x = 20
    r = np.random.default_rng(3)
    while x < w - 60:
        hw = r.uniform(90, 150); hh = r.uniform(150, 260)
        top = h - hh
        d.rectangle([x, top, x + hw, h], fill=255)
        d.polygon([(x - 12, top + 2), (x + hw + 12, top + 2), (x + hw / 2, top - hw * .55)], fill=255)
        if r.random() < .5: d.rectangle([x + hw * .7, top - hw * .5, x + hw * .82, top - hw * .1], fill=255)
        for wy in range(int(top + 30), h - 60, 70):
            for wx in (x + hw * .22, x + hw * .62):
                if r.random() < .75: dw.rectangle([wx, wy, wx + hw * .18, wy + 34], fill=255)
        x += hw + r.uniform(5, 30)
    # clocher
    cx = 520; d.rectangle([cx - 35, h - 380, cx + 35, h], fill=255); d.polygon([(cx - 45, h - 378), (cx + 45, h - 378), (cx, h - 530)], fill=255)
    dw.ellipse([cx - 18, h - 330, cx + 18, h - 294], fill=255)
    lay = paper(m, col, 1.2)
    glowcol = Image.new("RGBA", m.size, (255, 200, 110, 255)); wa = Image.new("L", lay.size, 0); wa.paste(win, (40, 40))
    lay.paste(glowcol.crop((0, 0) + lay.size), (0, 0), wa)
    glow = wa.filter(ImageFilter.GaussianBlur(14))
    return lay, glow


def santa_sil():
    w, h = 300, 420
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(70, 400), (230, 400), (190, 170), (110, 170)], fill=255)  # manteau long
    d.ellipse([105, 95, 195, 185], fill=255)  # tête
    d.polygon([(100, 120), (200, 120), (175, 20), (130, 60)], fill=255)  # bonnet
    d.polygon([(110, 180), (60, 290), (80, 300), (130, 210)], fill=255)  # bras
    red = paper(m, (196, 32, 56), 1.4)
    fur = Image.new("L", (w, h), 0); f = ImageDraw.Draw(fur)
    f.rectangle([70, 380, 230, 405], fill=255); f.rectangle([140, 185, 160, 400], fill=255)
    f.ellipse([110, 140, 190, 230], fill=255); f.rectangle([98, 108, 202, 128], fill=255); f.ellipse([160, 6, 190, 36], fill=255)
    wfur = paper(fur, (250, 240, 232), .6)
    red.alpha_composite(wfur)
    fc = Image.new('L', (w, h), 0); fd = ImageDraw.Draw(fc); fd.ellipse([122, 118, 178, 160], fill=255)
    red.alpha_composite(paper(fc, (246, 200, 178), .3, edge=False))
    ed = ImageDraw.Draw(red); ed.ellipse([170, 160, 180, 170], fill=(60, 20, 30, 255)); ed.ellipse([200, 160, 210, 170], fill=(60, 20, 30, 255))
    lan = Image.new("L", (w, h), 0); dl = ImageDraw.Draw(lan); dl.rectangle([45, 300, 75, 345], fill=255); dl.line([(60, 300), (68, 290)], fill=255, width=4)
    red.alpha_composite(paper(lan, (255, 205, 110), .5))
    return red


def moon_card(sun=False):
    w, h = 400, 470
    card = Image.new("L", (w, h), 0); ImageDraw.Draw(card).rounded_rectangle([0, 0, w, h], 36, fill=255)
    c = paper(card, (250, 238, 228), 1.3)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    if sun:
        d.ellipse([130, 90, 270, 230], fill=255)
        for i in range(12):
            a = i / 12 * 6.283
            d.polygon([(200 + math.cos(a) * 90, 160 + math.sin(a) * 90), (200 + math.cos(a + .14) * 135, 160 + math.sin(a + .14) * 135), (200 + math.cos(a + .28) * 90, 160 + math.sin(a + .28) * 90)], fill=255)
        art = paper(m, (255, 180, 70), .8)
    else:
        d.ellipse([120, 70, 280, 230], fill=255); d.ellipse([170, 50, 320, 200], fill=0)
        for sx, sy in [(110, 70), (300, 240), (90, 210)]:
            d.polygon([(sx, sy - 16), (sx + 5, sy - 5), (sx + 16, sy), (sx + 5, sy + 5), (sx, sy + 16), (sx - 5, sy + 5), (sx - 16, sy), (sx - 5, sy - 5)], fill=255)
        art = paper(m, (255, 210, 120), .8)
    c.alpha_composite(art, (0, 0))
    return c


def text_img(txt, f, col, shadow=(40, 6, 30), sw=0, spacing=10):
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    bb = d0.multiline_textbbox((0, 0), txt, font=f, align="center", spacing=spacing, stroke_width=sw)
    w, h = int(bb[2] - bb[0] + 60), int(bb[3] - bb[1] + 60)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.multiline_text((30 - bb[0] + 4, 30 - bb[1] + 8), txt, font=f, fill=shadow + (210,), align="center", spacing=spacing, stroke_width=sw)
    im = Image.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), im); d = ImageDraw.Draw(im)
    d.multiline_text((30 - bb[0], 30 - bb[1]), txt, font=f, fill=col, align="center", spacing=spacing, stroke_width=sw, stroke_fill=shadow)
    return im


# ------------------------------------------------ fond
def backdrop():
    yy = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([16, 10, 40]) / 255, np.array([70, 18, 62]) / 255
    bg = (top + (bot - top) * yy) * np.ones((1, W, 1))
    yv, xv = np.mgrid[0:H, 0:W]
    glow = np.exp(-(((xv - W / 2) / 520) ** 2 + ((yv - 1150) / 650) ** 2))[..., None]
    bg = bg + glow * np.array([.5, .22, .28]) * .55
    g = np.asarray(GRAIN, np.float32)[..., None] / 128
    bg = bg * (0.94 + 0.06 * g)
    vig = np.clip(1.2 - .6 * (((xv - W / 2) / (W / 2)) ** 2 * .8 + ((yv - H * .5) / (H / 2)) ** 2 * .7), .5, 1)[..., None]
    return (bg * vig).astype(np.float32)


def book():
    w, h = 1060, 250
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    d.polygon([(40, 30), (w / 2, 60), (w / 2, h), (0, h - 20)], fill=255)
    d.polygon([(w - 40, 30), (w / 2, 60), (w / 2, h), (w, h - 20)], fill=255)
    pg = paper(m, (246, 232, 214), 1.6, edge=False)
    a = np.asarray(pg, np.float32)
    xs = np.abs(np.arange(pg.width) - pg.width / 2) / (w / 2)
    a[..., :3] *= (0.72 + 0.28 * np.clip(xs * 3, 0, 1))[None, :, None]  # ombre du pli
    pg = Image.fromarray(a.clip(0, 255).astype(np.uint8), "RGBA")
    cover = Image.new("L", (w + 40, h + 40), 0); ImageDraw.Draw(cover).polygon([(20, 50), (w / 2 + 20, 90), (w + 20, 50), (w + 40, h + 20), (w / 2 + 20, h + 40), (0, h + 20)], fill=255)
    cv = paper(cover, (120, 26, 52), 1.8, edge=False)
    cv.alpha_composite(pg, (0, 0))
    return cv


# ------------------------------------------------ rendu
def render(sc, out):
    DUR = sc["dur"]; NF = int(DUR * FPS)
    bg = backdrop()
    BOOK = book()
    far = paper(hills(1000, 520, 2.2, 90, 1, .45), (176, 86, 136), 1.0)
    mid_l, mid_glow = village()
    near_m = hills(1060, 300, 1.4, 35, 4, .62); dn = ImageDraw.Draw(near_m)
    for tx, ts in [(90, 150), (200, 110), (860, 160), (970, 120), (760, 90)]: tree(dn, tx, 215, ts * .9)
    near = paper(near_m, (250, 236, 240), 1.4)
    SANTA = santa_sil()
    MOON, SUN = moon_card(False), moon_card(True)
    snow = [(R.uniform(0, W), R.uniform(-H, H), R.uniform(40, 110), R.uniform(15, 40), R.uniform(0, 6.3), R.choice([5, 7, 10])) for _ in range(90)]
    FLK = {r: paper(Image.fromarray((np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r).astype(np.uint8) * 255), (255, 248, 250), .25, edge=False) for r in (5, 7, 10)}
    SPK = {r: sprite(r, (255, 210, 130), True) for r in (4, 6, 9)}
    T = sc["t"]
    TXT = {k: text_img(v[0], v[1], v[2], shadow=(255, 240, 230) if k in ("la", "lb") else (40, 6, 30)) for k, v in sc["texts"].items()}
    # story captions (mot par mot, serif)
    story = sc["story"]
    SW = []
    for it_ in story:
        a, b, line = it_[:3]; yy_ = it_[3] if len(it_) > 3 else None
        words = line.split(); tot = sum(len(x) + 1 for x in words); c = 0; items = []
        for wd in words:
            items.append((wd, a + (b - a - .6) * c / tot)); c += len(wd) + 1
        SW.append((a, b, items, yy_))
    fW = lora(84, False, 700)
    WC = {}
    def wimg(wd, hi):
        k = (wd, hi)
        if k not in WC: WC[k] = text_img(wd, fW, (255, 214, 120) if hi else (255, 244, 236))
        return WC[k]
    SB0, SB1 = fee.sub_button(0), fee.sub_button(1); FING = fee.finger(); VS = fee.vs_badge()
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)

    def rise(img, cx, base_y, k, al=1.0, sx=1.0):
        if k <= .01: return
        hh = max(4, int(img.height * k)); ww = max(4, int(img.width * sx))
        im = img.resize((ww, hh), Image.BILINEAR)
        over(fr, im, cx, base_y - hh / 2, al)

    for fi in range(NF):
        t = fi / FPS; fr = bg.copy()
        # flocons papier
        for (x, y, vy, sw, ph, r) in snow:
            yy = (y + vy * t) % (H + 40) - 20
            over(fr, FLK[r], x + sw * math.sin(t * .8 + ph), yy, .85)
        # hook
        hk = T["open"]
        if t < hk + .6:
            al = smooth(t / .3) * (1 - smooth((t - hk) / .5))
            s = .92 + .08 * eob(t / .5)
            im = TXT["hook"]; im2 = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
            over(fr, im2, W / 2, sc.get("hook_y", 560), al)
            over(fr, TXT["case"], W / 2, sc.get("case_y", 330), al)
        # livre
        bk = eob((t - .2) / .6)
        page1 = t < T["flip"]
        opn = smooth((t - hk + .3) / .7)
        if bk > 0:
            b2 = BOOK.resize((max(4, int(BOOK.width * (.55 + .45 * opn))), BOOK.height), Image.BILINEAR)
            over(fr, b2, W / 2, GUT + 95 + (1 - min(bk, 1)) * 300, min(1, (t - .2) / .3))
        # page 1 : village
        fl = T["flip"]; flipk = smooth((t - fl) / .45)
        if t < fl + .5:
            out_k = 1 - flipk
            base = GUT + 40
            kF = eob((t - hk - .1) / .6) * out_k; kM = eob((t - hk - .3) / .6) * out_k; kN = eob((t - hk - .5) / .6) * out_k
            par = math.sin(t * .5) * 10
            rise(far, W / 2 + par * .3, base - 10, kF)
            if kM > .01:
                gl = mid_glow.resize((mid_l.width, max(4, int(mid_l.height * kM))))
                ga = np.asarray(gl, np.float32) / 255
                lay = (ga[..., None] * np.array([1., .7, .35]) * (.75 + .25 * math.sin(t * 3))).astype(np.float32)
                add(fr, lay, W / 2 + par * .6, base - mid_l.height * kM / 2, 1)
            rise(mid_l, W / 2 + par * .6, base, kM)
            rise(near, W / 2 + par, base + 80, kN)
            # Père Noël qui marche
            sk = eob((t - hk - .9) / .5) * out_k
            if sk > .01:
                sxp = 260 + (t - hk) * 38; bob = abs(math.sin(t * 4)) * 10
                rise(SANTA, sxp, base + 30 - bob, sk)
                add(fr, sprite(40, (255, 190, 90)) * (.5 + .15 * math.sin(t * 9)), sxp - 95, base - 95 - bob, sk)
            # 1931
            y1 = T["y1931"]
            if t > y1:
                k = eob((t - y1) / .45)
                im = TXT["1931"]; im2 = im.resize((max(4, int(im.width * k)), max(4, int(im.height * k))), Image.BILINEAR)
                over(fr, im2, W / 2, sc.get("y1931_y", 860), min(1, (t - y1) / .2) * out_k)
        # page 2 : question
        if t > fl:
            lt = t - fl
            over(fr, TXT["q"], W / 2, 330 + (1 - smooth(lt / .5)) * 40, smooth(lt / .5))
            for (tc, card, lab, x) in ((T["a"], MOON, "la", W / 2 - 235), (T["b"], SUN, "lb", W / 2 + 235)):
                if t > tc:
                    k = eob((t - tc) / .5)
                    rise(card, x, GUT + 20 + 6 * math.sin(t * 2 + x), k, min(1, (t - tc) / .2))
                    over(fr, TXT[lab], x, GUT - 75, smooth((t - tc - .2) / .3))
                    ct = t - tc
                    if ct < 1:
                        for i in range(20):
                            a_ = i / 20 * 6.283; dist = 80 + ct * 380
                            add(fr, SPK[[4, 6, 9][i % 3]], x + math.cos(a_) * dist, GUT - 230 + math.sin(a_) * dist, 1 - ct)
            vt = t - T["b"] - .1
            if vt > 0:
                k = eob(vt / .4)
                over(fr, VS.resize((max(4, int(VS.width * k)), max(4, int(VS.height * k))), Image.BILINEAR), W / 2, GUT - 240, min(1, vt / .2))
            st = t - T["sub"]
            if st > 0:
                tap = T["sub"] + 1.2
                k = eob(st / .45); btn = SB0 if t < tap else SB1
                over(fr, btn.resize((max(4, int(btn.width * k)), max(4, int(btn.height * k))), Image.BILINEAR), W / 2, 1720, min(1, st / .2))
                ft = t - (tap - .55)
                if 0 < ft < 1.3:
                    over(fr, FING, W / 2 + 150 + 220 * (1 - smooth(ft / .5)), 1775 + 200 * (1 - smooth(ft / .5)), smooth(ft / .2) * (1 - smooth((ft - 1) / .3)))
                if t > tap + .8: over(fr, TXT["next"], W / 2, 1840, smooth((t - tap - .8) / .4))
        # page flip (feuille qui tourne)
        if fl - .05 < t < fl + .5:
            p = (t - fl + .05) / .55
            ang = p * math.pi
            pw = int(520 * abs(math.cos(ang))) + 4
            sheet = Image.new("RGBA", (pw, 900), (246, 232, 214, 255))
            xx = W / 2 + (pw / 2 if ang < math.pi / 2 else -pw / 2)
            over(fr, sheet, xx, GUT - 400, math.sin(ang) * .95)
        # récit (texte serif mot par mot)
        for (a, b, items, yy_) in SW:
            if not (a <= t <= b): continue
            al = smooth((b - t) / .3)
            lines, cur, n = [], [], 0
            for it in items:
                if n + len(it[0]) > 22 and cur: lines.append(cur); cur, n = [], 0
                cur.append(it); n += len(it[0]) + 1
            if cur: lines.append(cur)
            y = (yy_ or sc.get("story_y", 1010)) - (len(lines) - 1) * 56
            for ln in lines:
                ims = [(wimg(wd, wd.strip(".,!?…").isdigit() or wd.startswith(("rouge", "1931"))), t0) for wd, t0 in ln]
                tw = sum(i.width - 60 for i, _ in ims) + 24 * (len(ims) - 1)
                x = W / 2 - tw / 2
                for im, t0 in ims:
                    k = smooth((t - t0) / .25)
                    if k > 0: over(fr, im, x + (im.width - 60) / 2, y + (1 - k) * 18, k * al)
                    x += im.width - 60 + 24
                y += 112
        img = np.clip(fr, 0, 1)
        pil = Image.fromarray((img * 255).astype(np.uint8))
        pil.paste(fee.WATERMARK, (W - fee.WATERMARK.width - 40, 70), fee.WATERMARK)
        fade = smooth(t / .25) * (1 - smooth((t - (DUR - .4)) / .4))
        if fade < 1: pil = Image.fromarray((np.asarray(pil, np.float32) * fade).astype(np.uint8))
        proc.stdin.write(pil.tobytes())
    proc.stdin.close(); proc.wait()


# ------------------------------------------------ musique : boîte à musique « Douce nuit » (domaine public) + bruitages
SR = 44100
def music(sc, path):
    DUR = sc["dur"]; n = int(SR * DUR); out = np.zeros(n, np.float32)
    def place(sig, at, g=1.):
        i = int(at * SR)
        if 0 <= i < n: m = min(len(sig), n - i); out[i:i + m] += sig[:m] * g
    def mb(f, d=1.6, a=.12):
        tt = np.arange(int(SR * d)) / SR
        return a * np.exp(-tt * 3.2) * (np.sin(2 * np.pi * f * tt) + .4 * np.sin(2 * np.pi * f * 3 * tt) * np.exp(-tt * 8) + .2 * np.sin(2 * np.pi * f * 4.2 * tt) * np.exp(-tt * 12))
    N = {"E": 659.3, "G": 784, "A": 880, "B": 987.8, "C'": 1046.5, "D'": 1174.7}
    mel = [("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("G", 1.5), ("A", .5), ("G", 1), ("E", 3), ("D'", 2), ("D'", 1), ("B", 3), ("C'", 2), ("C'", 1), ("G", 3),
           ("A", 2), ("A", 1), ("C'", 1.5), ("B", .5), ("A", 1), ("G", 1.5), ("A", .5), ("G", 1), ("E", 3)]
    bt = .40; t = .4
    while t < DUR:
        for note, d in mel:
            if t >= DUR: break
            place(mb(N[note]), t); place(mb(N[note] / 2, 2.2, .05), t); t += d * bt
    tt = np.arange(n) / SR  # nappe douce
    pad = sum(np.sin(2 * np.pi * f * tt) for f in (196, 246.9, 293.7)) * .018 * (.6 + .4 * np.sin(tt * .7))
    out += pad.astype(np.float32)
    rng = np.random.default_rng(2)
    def swish(d=.5, a=.25):
        k = int(SR * d); x = rng.normal(0, 1, k).astype(np.float32); e = np.sin(np.linspace(0, np.pi, k)) ** 2
        x = np.convolve(x, np.ones(18) / 18, "same"); return x * e * a
    def pop(f=600, a=.25):
        tt2 = np.arange(int(SR * .18)) / SR; return a * np.sin(2 * np.pi * f * tt2 * (1 + 2 * np.exp(-tt2 * 40))) * np.exp(-tt2 * 22)
    def chime(a=.12):
        s = np.zeros(int(SR * 1.5), np.float32)
        for i, f in enumerate((1568, 2093, 2637)):
            tt2 = np.arange(len(s) - i * 2200) / SR; s[i * 2200:] += a * np.sin(2 * np.pi * f * tt2) * np.exp(-tt2 * 4)
        return s
    T = sc["t"]
    place(swish(.6, .3), T["open"] - .3)
    for k in range(4): place(pop(500 + k * 120, .18), T["open"] + .1 + k * .2)
    place(chime(), T["y1931"]); place(swish(.55, .35), T["flip"] - .05)
    place(pop(700), T["a"]); place(pop(820), T["b"]); place(pop(400, .3), T["b"] + .1)
    place(pop(900, .22), T["sub"]); place(chime(.1), T["sub"] + 1.2)
    out = np.tanh(out * 1.6) * .8
    # écho léger
    d = int(SR * .23); out[d:] += out[:-d] * .25
    st = np.stack([out, np.roll(out, 400)], 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(st, -1, 1) * 32767).astype(np.int16).tobytes())


def make(sc, out):
    render(sc, out + "_v.mp4"); music(sc, out + "_m.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + "_v.mp4", "-i", out + "_m.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out + ".mp4"], check=True)


CASE2 = dict(
    dur=21.5,
    t=dict(open=2.6, y1931=7.0, flip=12.3, a=13.4, b=14.6, sub=17.6),
    texts={
        "case": ("CASE N°2", lora(54, False, 700), (255, 205, 120)),
        "hook": ("On t'a menti\nsur le Père Noël…", lora(104, False, 700), (255, 244, 236)),
        "1931": ("1931 ?", lora(170, False, 700), (255, 205, 120)),
        "q": ("Et toi ?", lora(120, False, 700), (255, 244, 236)),
        "la": ("Le 24\nau soir", ImageFont.truetype(POP, 46), (110, 30, 70)),
        "lb": ("Le 25\nau matin", ImageFont.truetype(POP, 46), (110, 30, 70)),
        "next": ("Abonne-toi pour la case suivante", ImageFont.truetype(POP, 40), (255, 230, 240)),
    },
    story=[(3.1, 6.8, "Il était une fois un Père Noël déjà vêtu de rouge…"),
           (7.0, 9.6, "bien avant les pubs de 1931 !"),
           (9.7, 12.2, "La marque a juste rendu ce look célèbre."),
           (12.8, 17.3, "Tes cadeaux, tu les ouvres quand ? Dis-le en commentaire", 640)],
    story_y=600,
)

def make_voiced(sc, voice, offset, out):
    render(sc, out + "_v.mp4"); music(sc, out + "_m.wav")
    ms = int(offset * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + "_v.mp4", "-i", out + "_m.wav", "-i", voice, "-filter_complex",
                    f"[2:a]aresample=44100,adelay={ms}:all=1,highpass=f=80,volume=1.5,pan=stereo|c0=c0|c1=c0,asplit=2[vsc][vmix];"
                    "[1:a]volume=0.5[m];[m][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
                    "[duck][vmix]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out + ".mp4"], check=True)


def voiced_case(sc, marks, offset=0.4, tail=1.6):
    """recale les textes du cas sur les phrases de la voix (marks = [[texte, debut, fin], ...])."""
    sc = dict(sc)
    sc["dur"] = offset + marks[-1][2] + tail
    return sc


if __name__ == "__main__":
    make(CASE2, "case2_popup")
