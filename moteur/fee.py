"""Calendrier de l'Avent des faits magiques - rendu 'pro' (captions mot a mot, camera, rayons, VS, bouton abonnement)."""
import math, wave, subprocess, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from advent import (W, H, FPS, font, smooth, text_layer, sp, sprite, add, over, background, reindeer_eye,
                    PINK, GOLD, CREAM, nt)

RNG = np.random.default_rng(11)


def ease_out_back(x, s=1.70158):
    x = min(max(x, 0.0), 1.0) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ------------------------------------------------------------------ word timing
def word_times(segments):
    """segments: list of (start, end, text). returns list of (word, t0, t1, seg_index)."""
    out = []
    for si, (a, b, txt) in enumerate(segments):
        words = txt.split()
        w = [len(x) + 1.5 for x in words]
        tot = sum(w); t = a
        for wd, ww in zip(words, w):
            d = (b - a) * ww / tot
            out.append((wd, t, t + d, si)); t += d
    return out


def pages(words, maxc=20):
    pg, cur, n = [], [], 0
    for i, (wd, t0, t1, si) in enumerate(words):
        if cur and (n + len(wd) > maxc or si != words[cur[-1]][3]):
            pg.append(cur); cur, n = [], 0
        cur.append(i); n += len(wd) + 1
        if wd.endswith(("?", "!", ".", "…", ",")) and n > 10:
            pg.append(cur); cur, n = [], 0
    if cur: pg.append(cur)
    return pg


def word_img(wd, col, size=74):
    f = font(size)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    tw = int(d0.textlength(wd, font=f)) + 30
    im = Image.new("RGBA", (tw, size + 50), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.text((15, 22), wd, font=f, fill=(60, 0, 40, 200), stroke_width=10, stroke_fill=(60, 0, 40, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    d.text((15, 15), wd, font=f, fill=col, stroke_width=6, stroke_fill=(40, 6, 30, 255))
    return Image.alpha_composite(sh, im)

# ------------------------------------------------------------------ assets

def gift_parts(num):
    s = 560
    body = Image.new("RGBA", (s, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(body)
    for i in range(30):  # vertical gradient body
        c = (int(255 - i * 1.2), int(150 - i * 1.6), int(196 - i * 1.2), 255)
        d.rounded_rectangle([40, 20 + i * 14, s - 40, 460], 40, fill=c)
    d.rounded_rectangle([40, 20, s - 40, 460], 40, outline=(255, 200, 225, 255), width=4)
    d.rectangle([s / 2 - 35, 20, s / 2 + 35, 460], fill=(255, 210, 120, 255))
    d.rectangle([s / 2 - 35, 20, s / 2 - 22, 460], fill=(255, 235, 170, 255))
    f = font(170); tw = d.textlength(num, font=f)
    d.text(((s - tw) / 2 + 4, 150 + 4), num, font=f, fill=(170, 50, 110, 255))
    d.text(((s - tw) / 2, 150), num, font=f, fill=(255, 255, 255, 255))
    lid = Image.new("RGBA", (s, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(lid)
    d.rounded_rectangle([20, 140, s - 20, 250], 30, fill=(255, 175, 210, 255), outline=(255, 215, 235, 255), width=4)
    d.rectangle([s / 2 - 35, 140, s / 2 + 35, 250], fill=(255, 210, 120, 255))
    for sx in (-1, 1):
        d.ellipse([s / 2 + sx * 110 - 85, 40, s / 2 + sx * 110 + 85, 145], fill=(255, 210, 120, 255))
        d.ellipse([s / 2 + sx * 110 - 45, 70, s / 2 + sx * 110 + 45, 118], fill=(255, 150, 196, 255))
    d.ellipse([s / 2 - 40, 90, s / 2 + 40, 150], fill=(255, 228, 160, 255))
    return body, lid


def soft_shadow(im, r=18, a=150):
    sh = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
    m = im.split()[3].point(lambda v: v * a // 255)
    blk = Image.new("RGBA", im.size, (40, 0, 30, 255)); blk.putalpha(m)
    sh.paste(blk, (40, 60), blk)
    sh = sh.filter(ImageFilter.GaussianBlur(r))
    sh.alpha_composite(im, (40, 40))
    return sh


def papillote():
    w, h = 420, 300
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    red, red2, gold = (220, 30, 60, 255), (150, 10, 40, 255), (255, 205, 90, 255)
    for sx in (-1, 1):  # frilly ends
        cx = w / 2 + sx * 130
        pts = [(cx, h / 2 - 20), (cx, h / 2 + 20)]
        for k in range(9):
            y = h / 2 - 90 + k * 22.5
            x = cx + sx * (85 + (12 if k % 2 else 0))
            pts.insert(-1, (x, y))
        d.polygon(pts, fill=gold)
        for k in range(8):
            y = h / 2 - 80 + k * 22.5
            d.line([(cx + sx * 10, h / 2 + (y - h / 2) * .25), (cx + sx * 85, y)], fill=(230, 170, 60, 255), width=3)
    d.ellipse([w / 2 - 140, h / 2 - 75, w / 2 + 140, h / 2 + 75], fill=red)
    d.ellipse([w / 2 - 140, h / 2 - 5, w / 2 + 140, h / 2 + 75], fill=red2)
    d.ellipse([w / 2 - 140, h / 2 - 75, w / 2 + 140, h / 2 + 50], fill=red)
    d.ellipse([w / 2 - 95, h / 2 - 60, w / 2 + 10, h / 2 - 25], fill=(255, 140, 160, 255))
    for k in range(5):
        d.ellipse([w / 2 - 110 + k * 50, h / 2 + 5, w / 2 - 100 + k * 50, h / 2 + 15], fill=(255, 220, 120, 255))
    return im


def golden_praline():
    w, h = 340, 320
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    # fluted brown paper cup
    cup = [(40, 170), (300, 170), (270, 290), (70, 290)]
    d.polygon(cup, fill=(110, 60, 30, 255))
    for k in range(11):
        x0 = 45 + k * 23.5
        d.line([(x0, 172), (x0 + (170 - x0) * .14, 288)], fill=(80, 40, 18, 255), width=4)
    d.ellipse([30, 150, 310, 195], fill=(135, 78, 40, 255))
    # golden crinkled sphere
    cx, cy, r = 170, 135, 115
    for k in range(r, 0, -3):
        t = k / r
        c = (int(200 + 55 * (1 - t)), int(150 + 80 * (1 - t)), int(40 + 90 * (1 - t) ** 2), 255)
        d.ellipse([cx - k - (1 - t) * 30, cy - k - (1 - t) * 40, cx + k - (1 - t) * 30, cy + k - (1 - t) * 40], fill=c)
    for _ in range(70):
        a = RNG.uniform(0, 6.28); rr = RNG.uniform(0, r * .9)
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        L = RNG.uniform(8, 22); b = RNG.uniform(0, 6.28)
        col = (255, 240, 170, 200) if RNG.random() < .5 else (170, 110, 20, 200)
        d.line([(x, y), (x + math.cos(b) * L, y + math.sin(b) * L)], fill=col, width=3)
    # little label oval (generic, no logo)
    d.ellipse([cx - 45, cy - 18, cx + 45, cy + 18], fill=(250, 245, 230, 255), outline=(180, 130, 40, 255), width=3)
    return im


def choice_card(art, label):
    w, h = 440, 560
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([8, 8, w - 8, h - 8], 46, fill=(255, 244, 249, 250), outline=(255, 170, 210, 255), width=7)
    d.rounded_rectangle([30, 30, w - 30, 380], 32, fill=(255, 224, 236, 255))
    a = art.copy(); a.thumbnail((380, 330))
    im.alpha_composite(a, ((w - a.width) // 2, 30 + (350 - a.height) // 2))
    for i, line in enumerate(label.split("\n")):
        f = font(52 if len(label) < 12 else 46); tw = d.textlength(line, font=f)
        d.text(((w - tw) / 2, 400 + i * 62), line, font=f, fill=(120, 30, 70))
    return soft_shadow(im)


def vs_badge():
    s = 230
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, s - 10, s - 10], fill=(255, 205, 90, 255), outline=(255, 255, 255, 255), width=8)
    f = font(100); tw = d.textlength("VS", font=f)
    d.text(((s - tw) / 2, 48), "VS", font=f, fill=(160, 20, 80), stroke_width=4, stroke_fill=(255, 255, 255))
    return soft_shadow(im, 14, 120)


def sub_button(state):
    w, h = 560, 150
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if state == 0:
        d.rounded_rectangle([0, 0, w, h], 75, fill=(254, 44, 85, 255))
        txt = "+  S'abonner"; col = (255, 255, 255)
    else:
        d.rounded_rectangle([0, 0, w, h], 75, fill=(245, 236, 242, 255), outline=(255, 170, 210, 255), width=5)
        txt = "Abonné(e)"; col = (150, 40, 90)
    f = font(66); tw = d.textlength(txt, font=f)
    if state == 0:
        d.text(((w - tw) / 2, 32), txt, font=f, fill=col)
    else:
        x0 = (w - tw - 80) / 2
        d.text((x0, 32), txt, font=f, fill=col)
        cx = x0 + tw + 30
        d.line([(cx, 78), (cx + 20, 100), (cx + 55, 52)], fill=(254, 44, 85), width=12, joint="curve")
    return soft_shadow(im, 16, 130)


def finger():
    s = 170
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([30, 30, 140, 140], fill=(255, 255, 255, 235), outline=(200, 120, 160, 255), width=6)
    d.ellipse([62, 62, 108, 108], fill=(255, 140, 190, 255))
    return im


def rays(rot, strength, size=1100):
    n = 360
    y, x = np.mgrid[:n, :n] - n / 2
    th = np.arctan2(y, x); r = np.sqrt(x * x + y * y) / (n / 2)
    v = ((0.5 + 0.5 * np.cos(14 * th + rot)) ** 6) * np.exp(-r * 2.2) * strength
    v = v + np.exp(-r * 7) * strength * 1.4
    img = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).resize((size, size), Image.BILINEAR)
    a = np.asarray(img, np.float32)[..., None] / 255
    return a * np.array([1.0, .82, .9], np.float32)


# ------------------------------------------------------------------ render
def _wm(txt="Le Calendrier de l'Info"):
    f = font(34)
    d0 = ImageDraw.Draw(Image.new("RGB", (4, 4))); tw = int(d0.textlength(txt, font=f))
    im = Image.new("RGBA", (tw + 40, 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, tw + 40, 58], 29, fill=(40, 6, 30, 110))
    d.text((20, 8), txt, font=f, fill=(255, 235, 245, 215))
    return im


WATERMARK = _wm()


def render(cfg, out):
    DUR = cfg["dur"]; NF = int(DUR * FPS)
    T_OPEN, T_END, T_Q = cfg["t_open"], cfg["t_end"], cfg["t_q"]
    bg = background()
    # parallax bokeh
    bok = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(40, 120), RNG.uniform(8, 25), RNG.choice([0, 1, 2]), RNG.uniform(0, 6.3))
           for _ in range(16)]
    BOK = {}
    for (_, _, r, _, c, _) in bok:
        BOK[(int(r), c)] = sprite(r / 2.2, [GOLD, PINK, CREAM][c]) * .18
    snow = [(RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(50, 140), RNG.uniform(10, 50), RNG.uniform(0, 6.3),
             RNG.choice([2.5, 3.5, 5, 7], p=[.35, .3, .25, .1])) for _ in range(130)]
    SNOW = {r: sprite(r, (255, 235, 245)) for r in [2.5, 3.5, 5, 7]}
    cols = [GOLD, PINK, CREAM]
    SPK = {(r, c): sprite(r, cols[c], True) for r in [4, 6, 9] for c in range(3)}
    burst = [(RNG.uniform(0, 6.28), RNG.uniform(300, 1200), RNG.choice([4, 6, 9]), RNG.integers(0, 3)) for _ in range(150)]
    grain = [RNG.normal(0, .018, (H // 2, W // 2, 1)).astype(np.float32) for _ in range(6)]
    L = {k: text_layer(sp(v[0], v[1]), tuple(v[2]), tuple(v[3]) if len(v) > 3 else None) for k, v in cfg["texts"].items()}
    body, lid = gift_parts(str(cfg["day"]))
    q = cfg["question"]
    cardA = choice_card(q["art_a"](), q["a"]); cardB = choice_card(q["art_b"](), q["b"])
    VS = vs_badge(); SB0, SB1 = sub_button(0), sub_button(1); FING = finger()
    BUB = None
    # captions
    words = cfg["words"]; PG = pages(words)
    WIMG = [(word_img(w[0], (255, 255, 255, 255)), word_img(w[0], (255, 214, 90, 255))) for w in words]
    def wt(key):
        for wd, t0, t1, si in words:
            if key.lower() in wd.lower(): return t0
        return None
    tA, tB, tC, tS = cfg["q_times"]
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    events = {"open": T_OPEN, "q": T_Q, "a": tA, "b": tB, "c": tC, "tap": tS + .7}
    for fi in range(NF):
        t = fi / FPS; fr = bg.copy()
        for (x, y, r, sp_, c, ph) in bok:
            add(fr, BOK[(int(r), c)], (x + sp_ * t) % (W + 200) - 100, y + 30 * math.sin(t * .4 + ph), .8 + .2 * math.sin(t + ph))
        for (x, y, vy, sw, ph, r) in snow:
            add(fr, SNOW[r], x + sw * math.sin(t * .9 + ph), (y + vy * t) % (H + 60) - 30, .5 + .45 * math.sin(t * 2 + ph) ** 2)
        # flashes
        for T in (T_OPEN, T_Q):
            fl = math.exp(-((t - T) / .2) ** 2)
            if fl > .01: fr += np.array([.6, .4, .5], np.float32) * fl * .5
        # ---------------- scene 1 : gift
        if t < T_OPEN + 1.0:
            k = ease_out_back(t / .7)
            add(fr, L["top"], W / 2, 330 + (1 - smooth(t / .6)) * 50, smooth(t / .6) * (1 - smooth((t - T_OPEN) / .3)))
            add(fr, L["hook"], W / 2, 560 + (1 - smooth((t - .5) / .6)) * 40, smooth((t - .5) / .6) * (1 - smooth((t - T_OPEN) / .3)))
            shake = math.sin(t * 38) * 7 * smooth((t - (T_OPEN - 1.1)) / .4) if t < T_OPEN else 0
            p = max(0.0, t - T_OPEN)
            fade = 1 - smooth((t - T_OPEN - .5) / .4)
            sc = .55 + .45 * k
            if fade > .01:
                b = body.resize((max(4, int(body.width * sc)), max(4, int(body.height * sc))), Image.BILINEAR).rotate(shake * .3, resample=Image.BILINEAR, expand=True)
                over(fr, b, W / 2 + shake, 1120 + (1 - sc) * 200, min(1, k) * fade)
                ly = 870 - p * 1500 + p * p * 900; lrot = p * 160
                l2 = lid.resize((max(4, int(lid.width * sc)), max(4, int(lid.height * sc))), Image.BILINEAR).rotate(lrot + shake * .4, resample=Image.BILINEAR, expand=True)
                over(fr, l2, W / 2 + shake + p * 260, ly + (1 - sc) * 200, min(1, k) * (1 - smooth((t - T_OPEN - .3) / .4)))
            if 0 <= p <= 1.0:
                add(fr, rays(t * 1.5, math.sin(min(p / 1.0, 1) * math.pi)), W / 2, 1000, 1.0)
        # burst particles
        bt = t - T_OPEN
        if 0 <= bt <= 1.8:
            for (a, v, r, c) in burst:
                dist = v * (1 - math.exp(-bt * 3)) / 3 * 1.7
                add(fr, SPK[(r, c)], W / 2 + math.cos(a) * dist, 1000 + math.sin(a) * dist + 140 * bt * bt, (1 - bt / 1.8) * 1.3)
        # ---------------- scene 2 : fact
        if T_OPEN <= t <= T_END + .3:
            lt = t - T_OPEN; oa = 1 - smooth((t - (T_END - .3)) / .4)
            add(fr, L["title"], W / 2, 330 + (1 - smooth((lt - .2) / .6)) * 50, smooth((lt - .2) / .6) * oa)
            mix = smooth((lt - cfg["mix_start"]) / 1.4)
            blink = 1.0
            for bt_ in cfg.get("blinks", []):
                db = abs(t - bt_)
                if db < .12: blink = min(blink, .12 + db / .12 * .88)
            ill = cfg["illus"](mix, lt)
            ill = ill.resize((int(ill.width * 1.15), max(4, int(ill.height * 1.15 * blink))), Image.BILINEAR)
            k = ease_out_back((lt - .4) / .7)
            if k > 0:
                ill2 = ill.resize((max(4, int(ill.width * k)), max(4, int(ill.height * k))), Image.BILINEAR)
                over(fr, soft_shadow(ill2, 20, 90), W / 2, 900 + 10 * math.sin(lt * 1.4), min(1, smooth((lt - .4) / .4)) * oa)
            # glow ring when it turns blue
            if mix > 0 and mix < 1:
                add(fr, sprite(60, cfg.get("glow", (120, 180, 255))) * (math.sin(mix * math.pi) * 2.5), W / 2, 900, oa)
            add(fr, L["lab_a"], W / 2, 1265, smooth((lt - .9) / .5) * oa * (1 - .5 * mix))
            add(fr, L["lab_b"], W / 2, 1345, smooth((lt - cfg["mix_start"]) / .6) * oa)
            if cfg.get("counter"):
                c0, target, suf = cfg["counter"]
                ct = t - c0
                if ct > 0:
                    v = int(target * smooth(ct / 1.8))
                    txt = f"{v:,}".replace(",", " ") + suf
                    ci = word_img(txt, (255, 214, 90, 255), 96)
                    k2 = ease_out_back(ct / .4)
                    over(fr, ci.resize((max(4, int(ci.width * k2)), max(4, int(ci.height * k2))), Image.BILINEAR), W / 2, 1460, min(1, ct / .2) * oa)
        # ---------------- scene 3 : question VS + subscribe
        if t >= T_Q - .1:
            lt = t - T_Q
            add(fr, L["q_top"], W / 2, 300 + (1 - smooth(lt / .5)) * 40, smooth(lt / .5))
            add(fr, L["q_main"], W / 2, 470 + (1 - smooth((lt - .3) / .5)) * 40, smooth((lt - .3) / .5))
            for (tc, card, x) in ((tA, cardA, W / 2 - 250), (tB, cardB, W / 2 + 250)):
                ct = t - tc + .15
                if ct > 0:
                    k = ease_out_back(ct / .45)
                    pulse = 1 + .03 * math.sin(ct * 4 + x)
                    c2 = card.resize((max(4, int(card.width * .95 * k * pulse)), max(4, int(card.height * .95 * k * pulse))), Image.BILINEAR)
                    over(fr, c2, x, 930 + 8 * math.sin(ct * 2 + x), min(1, ct / .2))
                    if ct < 1.1:
                        for i in range(26):
                            a_ = i / 26 * 6.283; dist = 80 + ct * 420
                            add(fr, SPK[([4, 6, 9][i % 3], i % 3)], x + math.cos(a_) * dist, 930 + math.sin(a_) * dist, 1 - ct / 1.1)
            vt = t - (tB - .1)
            if vt > 0:
                k = ease_out_back(vt / .4); vs = VS.rotate(8 * math.sin(vt * 3), resample=Image.BILINEAR)
                over(fr, vs.resize((max(4, int(vs.width * k)), max(4, int(vs.height * k))), Image.BILINEAR), W / 2, 930, min(1, vt / .2))
            # subscribe button
            st = t - (tS - .2)
            if st > 0:
                tap = events["tap"]
                k = ease_out_back(st / .45)
                btn = SB0 if t < tap else SB1
                press = 1 - .08 * math.exp(-((t - tap) / .08) ** 2)
                bb = btn.resize((max(4, int(btn.width * k * press)), max(4, int(btn.height * k * press))), Image.BILINEAR)
                over(fr, bb, W / 2, 1385, min(1, st / .2))
                ft = t - (tap - .55)
                if 0 < ft < 1.3:
                    fx = W / 2 + 150 + 220 * (1 - smooth(ft / .5)); fy = 1440 + 260 * (1 - smooth(ft / .5))
                    over(fr, FING, fx, fy, smooth(ft / .2) * (1 - smooth((ft - 1.0) / .3)))
                if t >= tap and t - tap < 1.2:
                    dt = t - tap
                    for i in range(34):
                        a_ = i / 34 * 6.283 + i; dist = 60 + dt * 520 * (0.6 + (i % 5) / 6)
                        add(fr, SPK[([4, 6, 9][i % 3], i % 3)], W / 2 + math.cos(a_) * dist, 1385 + math.sin(a_) * dist * .7 + 200 * dt * dt, 1 - dt / 1.2)
            if t > tS + 1.2:
                add(fr, L["next"], W / 2, 1530, smooth((t - tS - 1.2) / .5))
        # ---------------- captions (word by word)
        for pi_, idxs in enumerate(PG):
            p0 = words[idxs[0]][1]; p1 = words[idxs[-1]][2] + .25
            if pi_ + 1 < len(PG): p1 = min(p1, words[PG[pi_ + 1][0]][1])
            if not (p0 <= t <= p1): continue
            pk = ease_out_back((t - p0) / .25)
            imgs = []
            for i in idxs:
                wd, t0, t1, _ = words[i]
                cur = t0 <= t < t1 + .05
                im = WIMG[i][1] if cur else WIMG[i][0]
                s = 1.12 if cur else 1.0
                pk2 = max(pk, .6); imgs.append(im.resize((max(4, int(im.width * s * pk2)), max(4, int(im.height * s * pk2))), Image.BILINEAR) if (s != 1 or pk2 != 1) else im)
            tw = sum(i.width for i in imgs) - 18 * (len(imgs) - 1)
            x = W / 2 - tw / 2
            cy = 1705 if t < T_Q else 1745
            for im in imgs:
                over(fr, im, x + im.width / 2, cy, min(1, (t - p0) / .12 + .01))
                x += im.width - 18
        # ---------------- camera + grade
        zoom = 1.0 + .045 * smooth(((t - (0 if t < T_OPEN else T_OPEN if t < T_Q else T_Q)) / 6.0))
        img = np.clip(fr, 0, 1)
        if cfg.get("post"): img = cfg["post"](img, t)
        g = grain[fi % 6]
        img = np.clip(img + np.repeat(np.repeat(g, 2, 0), 2, 1), 0, 1)
        pil = Image.fromarray((img * 255).astype(np.uint8))
        if zoom > 1.001:
            cw, ch = W / zoom, H / zoom
            pil = pil.resize((W, H), Image.BILINEAR, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
        pil.paste(WATERMARK, (W - WATERMARK.width - 40, 70), WATERMARK)
        fade = smooth(t / .25) * (1 - smooth((t - (DUR - .4)) / .4))
        if fade < 1:
            pil = Image.fromarray((np.asarray(pil, np.float32) * fade).astype(np.uint8))
        proc.stdin.write(pil.tobytes())
    proc.stdin.close(); proc.wait()
    return events


# ------------------------------------------------------------------ music + sfx
SR = 44100


def music(cfg, ev, path):
    DUR = cfg["dur"]; n = int(SR * DUR); out = np.zeros(n, np.float32); rng = np.random.default_rng(3)

    def place(sig, at, g=1.0):
        i = int(at * SR)
        if 0 <= i < n:
            m = min(len(sig), n - i); out[i:i + m] += sig[:m] * g

    def bell(f, dur=1.4, amp=.1):
        tt = np.arange(int(SR * dur)) / SR; e = np.exp(-tt * 3.5)
        return (amp * e * (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 6)
                           + .12 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 10))).astype(np.float32)

    def jingle(amp=.05):
        L_ = int(.18 * SR); nz = rng.standard_normal(L_).astype(np.float32)
        hp = nz - np.convolve(nz, np.ones(6) / 6, "same"); tt = np.arange(L_) / SR
        tone = sum(np.sin(2 * np.pi * f * tt) for f in (5200, 6900, 8100)) / 3
        return (amp * (hp * .6 + tone * .5) * np.exp(-tt * 28)).astype(np.float32)

    def whoosh(d=.9, amp=.35):
        nz = rng.standard_normal(int(d * SR)).astype(np.float32); tt = np.arange(len(nz)) / SR
        env = np.sin(np.clip(tt / d, 0, 1) * np.pi) ** 1.5
        a = np.convolve(nz, np.ones(14) / 14, "same"); b = np.convolve(nz, np.ones(4) / 4, "same")
        sw = np.clip(tt / d, 0, 1)
        return (amp * env * (a * (1 - sw) + b * sw)).astype(np.float32)

    def pop(f=600, amp=.35):
        tt = np.arange(int(.12 * SR)) / SR
        return (amp * np.sin(2 * np.pi * (f + 900 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 30)).astype(np.float32)

    def sub_bass(amp=.4):
        tt = np.arange(int(.6 * SR)) / SR
        return (amp * np.sin(2 * np.pi * (90 - 40 * tt) * tt) * np.exp(-tt * 6)).astype(np.float32)

    bpm = 104; beat = 60 / bpm
    chords = [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]]
    mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 74, 72, 74, 79, 77, 76]
    for k in range(int(DUR / beat) + 1):
        at = k * beat; ch = chords[(k // 4) % 4]
        if k % 4 == 0:
            for m in ch:
                tt = np.arange(int(SR * beat * 4.5)) / SR; env = np.minimum(1, tt / .5) * np.exp(-tt * .5)
                place((.04 * env * (np.sin(2 * np.pi * nt(m) * tt) + .2 * np.sin(4 * np.pi * nt(m) * tt))).astype(np.float32), at)
            tt = np.arange(int(SR * beat * 3)) / SR
            place((.06 * np.sin(2 * np.pi * nt(ch[0] - 12) * tt) * np.exp(-tt * 1.2)).astype(np.float32), at)
        place(bell(nt(mel[k % 16]), 1.3, .08), at)
        place(jingle(.055 if k % 2 == 0 else .03), at); place(jingle(.022), at + beat / 2)
    T = ev["open"]
    tt = np.arange(int(1.1 * SR)) / SR
    place((.07 * np.sin(2 * np.pi * (300 * tt + 450 * tt * tt)) * (tt / 1.1) ** 2).astype(np.float32), T - 1.1)
    place(whoosh(), T - .4); place(sub_bass(), T)
    for j, m in enumerate([84, 88, 91, 96, 100, 103]): place(bell(nt(m), 1.5, .07), T + j * .05)
    place(whoosh(.8, .3), ev["q"] - .4); place(sub_bass(.3), ev["q"])
    place(pop(650), ev["a"] - .1); place(pop(780), ev["b"] - .1)
    for j, m in enumerate([91, 96]): place(bell(nt(m), 1, .06), ev["c"] + j * .08)
    place(pop(900, .25), ev["tap"]); place(bell(nt(96), 1.6, .12), ev["tap"] + .03); place(bell(nt(103), 1.6, .08), ev["tap"] + .12)
    for dly, g in [(.3, .28), (.6, .14)]:
        d = int(dly * SR); out[d:] += out[:-d] * g
    out *= np.minimum(1, np.arange(n) / SR / .3) * np.clip((DUR - np.arange(n) / SR) / .8, 0, 1)
    out /= np.abs(out).max() / .85
    st = np.stack([out, np.roll(out, 250)], 1)
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())



def speech_intervals(path, offset):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "silencedetect=n=-32dB:d=0.15", "-f", "null", "-"], capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", r)]
    en = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", r)]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True).stdout)
    sil = list(zip(st, en + [dur] * (len(st) - len(en))))
    iv, cur = [], 0.0
    for a, b in sil:
        if a - cur > .05: iv.append((cur, a))
        cur = b
    if dur - cur > .05: iv.append((cur, dur))
    return [(a + offset, b + offset) for a, b in iv], dur


def align(script, path, offset):
    iv, dur = speech_intervals(path, offset)
    raw = script.split(); words = []
    for x in raw:
        if words and all(ch in "!?:;…." for ch in x): words[-1] += "\u00a0" + x
        else: words.append(x)
    # sentences
    sents, cur = [], []
    for wd in words:
        cur.append(wd)
        if wd[-1] in "?!.…": sents.append(cur); cur = []
    if cur: sents.append(cur)
    tot_t = sum(b - a for a, b in iv)
    def at(frac, ivs):
        tt = frac * sum(b - a for a, b in ivs)
        for a, b in ivs:
            if tt <= b - a: return a + tt
            tt -= b - a
        return ivs[-1][1]
    # provisional sentence starts by character weight
    sw = [sum(len(x) + 1.5 for x in s_) for s_ in sents]
    acc, prov = 0.0, []
    for x in sw:
        prov.append(at(acc / sum(sw), iv)); acc += x
    starts = [a for a, b in iv]
    if len(iv) < len(sents):  # pas assez de pauses detectees : repartition proportionnelle
        out, c = [], 0.0
        allw = [w_ for s_ in sents for w_ in s_]; ww = [len(x) + 1.5 + (3 if x[-1] in "?!.…" else 0) for x in allw]; tw = sum(ww)
        si = 0
        for wd, wv in zip(allw, ww):
            out.append((wd, at(c / tw, iv), at((c + wv * .85) / tw, iv), si)); c += wv
            if wd[-1] in "?!.…": si += 1
        return out, dur
    # appariement optimal : chaque phrase recoit des segments de parole consecutifs, debit le plus regulier possible
    S, I = len(sents), len(iv)
    sl = [b - a for a, b in iv]
    rate = sum(sw) / sum(sl)
    INF = 1e18
    dp = [[INF] * (I + 1) for _ in range(S + 1)]; bk = [[-1] * (I + 1) for _ in range(S + 1)]
    dp[0][0] = 0.0
    for j in range(1, S + 1):
        for i in range(j, I + 1):
            for k in range(j - 1, i):
                if dp[j - 1][k] >= INF: continue
                d = sum(sl[k:i]); exp = sw[j - 1] / rate
                c = dp[j - 1][k] + (d - exp) ** 2 / max(exp, .3)
                if c < dp[j][i]: dp[j][i], bk[j][i] = c, k
    snapped = [0] * S; i = I
    for j in range(S, 0, -1):
        k = bk[j][i]; snapped[j - 1] = k; i = k
    out = []
    for j, s_ in enumerate(sents):
        i0 = snapped[j]; i1 = snapped[j + 1] if j + 1 < len(sents) else len(iv)
        ivs = iv[i0:max(i1, i0 + 1)]
        w = [len(x) + 1.5 for x in s_]; tw = sum(w); c = 0.0
        for wd, ww in zip(s_, w):
            out.append((wd, at(c / tw, ivs), at((c + ww * .9) / tw, ivs), j)); c += ww
    return out, dur


def build(base, script, voice, offset=0.25):
    words, vdur = align(script, voice, offset)
    import unicodedata
    def norm(x):
        x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn")
        return re.sub(r"[^a-z0-9'-]", "", x)
    def wt(key, after=-1.0, prefix=False):
        k = norm(key)
        for wd, t0, t1, si in words:
            n = norm(wd)
            if t0 > after and (n == k or (prefix and n.startswith(k))): return t0
        raise KeyError(key)
    cfg = dict(base)
    cfg["words"] = words
    cfg["t_open"] = wt(base["open_key"]) - .35
    cfg["t_q"] = wt(base["q_key"]) - .35
    cfg["t_end"] = cfg["t_q"] - .1
    cfg["mix_start"] = wt(base["mix_key"], cfg["t_open"]) - cfg["t_open"]
    q = base["question"]
    tA = wt(q["a_key"], cfg["t_q"]); tB = wt(q["b_key"], tA)
    cfg["q_times"] = (tA, tB, wt("commentaire", tB, True), wt("abonne", tB, True))
    if base.get("counter_spec"):
        k, target, suf = base["counter_spec"]; cfg["counter"] = (wt(k, cfg["t_open"]), target, suf)
    cfg["dur"] = offset + vdur + 1.6
    cfg["blinks"] = []
    return cfg


def make(base, script, voice, out):
    cfg = build(base, script, voice)
    ev = render(cfg, out + "_silent.mp4")
    music(cfg, ev, out + "_music.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + "_silent.mp4", "-i", out + "_music.wav", "-i", voice, "-filter_complex",
                    "[2:a]aresample=44100,adelay=250:all=1,highpass=f=80,aecho=1.0:0.95:50:0.07,volume=1.2,pan=stereo|c0=c0|c1=c0,asplit=2[vsc][vmix];"
                    "[1:a]volume=0.45[m];[m][vsc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=350[duck];"
                    "[duck][vmix]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", out + ".mp4"], check=True)
    return cfg, ev
