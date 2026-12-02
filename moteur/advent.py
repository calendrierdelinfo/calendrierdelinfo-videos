"""Calendrier de l'Avent des faits magiques - generateur de video (rose / whimsy christmas)."""
import math, wave, subprocess, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
PINK = (255, 140, 190); GOLD = (255, 205, 110); CREAM = (255, 240, 245)


def font(s):
    return ImageFont.truetype(FB, s)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def text_layer(lines, color, glowc=None, gap=1.2):
    glowc = glowc or color
    hts = [int(s * gap) for _, s in lines]
    h = sum(hts) + 80
    img = Image.new("RGB", (W, h)); gl = Image.new("RGB", (W, h))
    d, dg = ImageDraw.Draw(img), ImageDraw.Draw(gl)
    y = 40
    for (t, s), hh in zip(lines, hts):
        f = font(s); tw = d.textlength(t, font=f)
        d.text(((W - tw) / 2, y), t, font=f, fill=color)
        dg.text(((W - tw) / 2, y), t, font=f, fill=tuple(int(c * .55) for c in glowc))
        y += hh
    a = np.asarray(img, np.float32) / 255
    g = np.asarray(gl.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    g2 = np.asarray(gl.filter(ImageFilter.GaussianBlur(28)), np.float32) / 255
    return a + g * 1.2 + g2 * .8


def sp(text, size):
    return [(l, size) for l in text.split("\n")]


def sprite(r, color, cross=False):
    s = int(r * 6) | 1
    y, x = np.mgrid[:s, :s] - s // 2
    d2 = (x * x + y * y) / (r * r)
    v = np.exp(-d2 * 1.6) + .35 * np.exp(-d2 * .25)
    if cross:
        v += .9 * np.exp(-(x * x) / (.6 + r * .05)) * np.exp(-np.abs(y) / (r * 1.1))
        v += .9 * np.exp(-(y * y) / (.6 + r * .05)) * np.exp(-np.abs(x) / (r * 1.1))
    return v[..., None] * (np.array(color, np.float32) / 255)


def add(fr, arr, cx, cy, al=1.0):
    if al <= .003: return
    h, w = arr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa < xb and ya < yb:
        fr[ya:yb, xa:xb] += arr[ya - y0:yb - y0, xa - x0:xb - x0] * al


def over(fr, rgba, cx, cy, al=1.0):
    """normal alpha compositing of a PIL RGBA image."""
    if al <= .003: return
    a = np.asarray(rgba, np.float32) / 255
    h, w = a.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa < xb and ya < yb:
        sub = a[ya - y0:yb - y0, xa - x0:xb - x0]
        al_ = sub[..., 3:4] * al
        fr[ya:yb, xa:xb] = fr[ya:yb, xa:xb] * (1 - al_) + sub[..., :3] * al_


def background():
    yy = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([40, 8, 38]) / 255, np.array([120, 34, 84]) / 255
    bg = (top + (bot - top) * yy) * np.ones((1, W, 1))
    neb = Image.new("RGB", (W, H)); dn = ImageDraw.Draw(neb)
    for cx, cy, r, c in [(220, 420, 380, (200, 60, 140)), (880, 1350, 420, (255, 120, 170)), (540, 900, 300, (150, 50, 160))]:
        dn.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    bg = bg + np.asarray(neb.filter(ImageFilter.GaussianBlur(170)), np.float32) / 255 * .3
    xx = np.linspace(-1, 1, W)[None, :]; yv = np.linspace(-1, 1, H)[:, None]
    bg *= np.clip(1.15 - .5 * (xx ** 2 + (yv * .8) ** 2), .35, 1)[..., None]
    return bg.astype(np.float32)


def gift_box(num):
    s = 560
    im = Image.new("RGBA", (s, s + 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 160, s - 40, s + 120], 40, fill=(255, 150, 196, 255))
    d.rounded_rectangle([20, 120, s - 20, 230], 30, fill=(255, 175, 210, 255))  # lid
    d.rectangle([s / 2 - 35, 120, s / 2 + 35, s + 120], fill=(255, 210, 120, 255))
    d.rectangle([20, 160, s - 20, 195], fill=(255, 210, 120, 255))
    for sx in (-1, 1):
        d.ellipse([s / 2 + sx * 110 - 85, 30, s / 2 + sx * 110 + 85, 135], fill=(255, 210, 120, 255))
        d.ellipse([s / 2 + sx * 110 - 45, 60, s / 2 + sx * 110 + 45, 110], fill=(255, 150, 196, 255))
    d.ellipse([s / 2 - 40, 80, s / 2 + 40, 140], fill=(255, 225, 150, 255))
    f = font(170); tw = d.textlength(num, font=f)
    d.text(((s - tw) / 2 + 3, 285 + 3), num, font=f, fill=(190, 60, 120, 255))
    d.text(((s - tw) / 2, 285), num, font=f, fill=(255, 255, 255, 255))
    return im


def reindeer_eye(mix):
    """eye illustration, iris colour from gold (0) to icy blue (1)."""
    s = 620
    im = Image.new("RGBA", (s, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    gold, blue = np.array([255, 185, 60]), np.array([70, 160, 255])
    c = tuple(int(v) for v in gold + (blue - gold) * mix)
    d.ellipse([30, 60, s - 30, 320], fill=(255, 245, 250, 255))
    d.ellipse([s / 2 - 120, 70, s / 2 + 120, 310], fill=c + (255,))
    d.ellipse([s / 2 - 55, 130, s / 2 + 55, 250], fill=(25, 10, 30, 255))
    d.ellipse([s / 2 + 20, 120, s / 2 + 60, 160], fill=(255, 255, 255, 255))
    for i in range(7):  # lashes
        x = 100 + i * 70
        d.line([(x, 75 - abs(3 - i) * 8 + 10), (x - 10 + i * 3, 20 - abs(3 - i) * 6)], fill=(255, 220, 235, 255), width=10)
    return im


ILLUS = {"reindeer_eye": reindeer_eye}


def choc_card(label, base, fg):
    w, h = 300, 400
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([6, 6, w - 6, h - 6], 40, fill=(255, 240, 246, 245), outline=(255, 160, 200, 255), width=6)
    bx0, by0, bw, bh = 50, 40, 200, 230
    dark = tuple(max(0, int(c * .78)) for c in base)
    d.rounded_rectangle([bx0, by0, bx0 + bw, by0 + bh], 22, fill=dark)
    for r in range(3):
        for c in range(2):
            x0 = bx0 + 14 + c * 93; y0 = by0 + 14 + r * 70
            d.rounded_rectangle([x0, y0, x0 + 80, y0 + 58], 12, fill=base)
            d.line([x0 + 8, y0 + 8, x0 + 60, y0 + 8], fill=tuple(min(255, int(v * 1.25 + 20)) for v in base), width=5)
    f = font(48); tw = d.textlength(label, font=f)
    d.text(((w - tw) / 2, 300), label, font=f, fill=fg)
    return im


def bubble(text):
    f = font(50)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    tw = tmp.textlength(text, font=f)
    w, h = int(tw + 120), 130
    im = Image.new("RGBA", (w, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w, h], 60, fill=(255, 205, 110, 255))
    d.polygon([(w / 2 - 30, h - 2), (w / 2 + 30, h - 2), (w / 2, h + 36)], fill=(255, 205, 110, 255))
    d.text(((w - tw) / 2, 30), text, font=f, fill=(110, 30, 70))
    return im


CARDS = [choc_card("Noir", (78, 44, 32), (90, 40, 40)), choc_card("Au lait", (150, 95, 58), (90, 40, 40)),
         choc_card("Blanc", (246, 232, 205), (90, 40, 40))]
BUBBLE = bubble("Dis-le en commentaire !")


def render(cfg, out):
    DUR = cfg["dur"]; NF = int(DUR * FPS)
    rng = np.random.default_rng(cfg["day"])
    bg = background()
    snow = dict(x=rng.uniform(0, W, 110), y=rng.uniform(0, H, 110), vy=rng.uniform(40, 120, 110),
                sw=rng.uniform(10, 50, 110), ph=rng.uniform(0, 6.3, 110), r=rng.choice([2.5, 3.5, 5, 7], 110, p=[.35, .3, .25, .1]))
    SNOW = {r: sprite(r, (255, 235, 245)) for r in [2.5, 3.5, 5, 7]}
    SPK = {(r, c): sprite(r, c, True) for r in [4, 6, 9] for c in [GOLD, PINK, CREAM]}
    burst = dict(a=rng.uniform(0, 6.28, 120), v=rng.uniform(300, 1100, 120), r=rng.choice([4, 6, 9], 120),
                 c=rng.integers(0, 3, 120))
    cols = [GOLD, PINK, CREAM]
    T_OPEN = cfg["t_open"]; T_END = cfg["t_end"]
    L = {k: text_layer(sp(v[0], v[1]), tuple(v[2]), tuple(v[3]) if len(v) > 3 else None) for k, v in cfg["texts"].items()}
    box = gift_box(str(cfg["day"]))
    proc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                             "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out],
                            stdin=subprocess.PIPE)
    for fi in range(NF):
        t = fi / FPS; fr = bg.copy()
        fl = math.exp(-((t - T_OPEN) / .22) ** 2)
        fr += np.array([.5, .3, .4], np.float32) * fl * .45
        for i in range(110):
            y = (snow["y"][i] + snow["vy"][i] * t) % (H + 60) - 30
            x = snow["x"][i] + snow["sw"][i] * math.sin(t * .9 + snow["ph"][i])
            add(fr, SNOW[snow["r"][i]], x, y, .55 + .45 * math.sin(t * 2 + snow["ph"][i]) ** 2)
        # --- phase 1: closed gift + hook
        if t < T_OPEN + .4:
            k = smooth(t / .6)
            wob = math.sin(t * 9) * 4 * smooth((t - (T_OPEN - 1.0)) / .3) if t < T_OPEN else 0
            p = smooth((t - T_OPEN) / .4)
            sc = (0.85 + .15 * k) * (1 + .6 * p)
            bx = box.resize((int(box.width * sc), int(box.height * sc)), Image.BILINEAR).rotate(wob, resample=Image.BILINEAR)
            over(fr, bx, W / 2, 1020, k * (1 - p))
            add(fr, L["top"], W / 2, 330 + (1 - k) * 40, k * (1 - p))
            add(fr, L["hook"], W / 2, 560 + (1 - smooth((t - .5) / .6)) * 40, smooth((t - .5) / .6) * (1 - p))
        # burst
        bt = t - T_OPEN
        if 0 <= bt <= 1.6:
            for i in range(120):
                dist = burst["v"][i] * (1 - math.exp(-bt * 3)) / 3 * 1.6
                x = W / 2 + math.cos(burst["a"][i]) * dist; y = 1020 + math.sin(burst["a"][i]) * dist + 120 * bt * bt
                add(fr, SPK[(burst["r"][i], cols[burst["c"][i]])], x, y, (1 - bt / 1.6) * 1.2)
        # --- phase 2: fact
        if T_OPEN <= t <= T_END + .2:
            lt = t - T_OPEN
            out_a = 1 - smooth((t - (T_END - .4)) / .4)
            add(fr, L["title"], W / 2, 330 + (1 - smooth((lt - .2) / .6)) * 40, smooth((lt - .2) / .6) * out_a)
            mix = smooth((lt - cfg["mix_start"]) / 1.6)
            ill = ILLUS[cfg["illus"]](mix)
            over(fr, ill, W / 2, 860 + 8 * math.sin(lt * 1.5), smooth((lt - .5) / .6) * out_a)
            add(fr, L["lab_a"], W / 2 - 200, 1100, smooth((lt - .9) / .5) * out_a * (1 - .6 * mix))
            add(fr, L["lab_b"], W / 2 + 200, 1100, smooth((lt - cfg["mix_start"]) / .6) * out_a)
            add(fr, L["body"], W / 2, 1420 + (1 - smooth((lt - 1.6) / .6)) * 30, smooth((lt - 1.6) / .6) * out_a)
        # --- phase 3: question finale animee
        if t >= T_END - .1:
            lt = t - T_END
            q = cfg["question"]
            add(fr, L["q_top"], W / 2, 330 + (1 - smooth(lt / .5)) * 40, smooth(lt / .5))
            add(fr, L["q_main"], W / 2, 560 + (1 - smooth((lt - .4) / .6)) * 40, smooth((lt - .4) / .6))
            for j, (lab, col, tj) in enumerate(q["choices"]):
                ct = t - tj
                if ct < 0: continue
                k = smooth(ct / .35)
                bounce = 1 + .18 * math.sin(min(ct, .6) / .6 * math.pi) + .025 * math.sin(ct * 4 + j)
                card = CARDS[j]
                sz = (int(card.width * k * bounce), int(card.height * k * bounce))
                if sz[0] > 4:
                    over(fr, card.resize(sz, Image.BILINEAR), [W / 2 - 330, W / 2, W / 2 + 330][j], 1000 + 6 * math.sin(ct * 2.5 + j), k)
                if ct < 1.2:
                    for i in range(24):
                        a_ = i / 24 * 6.283; dist = 60 + ct * 380
                        add(fr, SPK[([4, 6, 9][i % 3], cols[i % 3])], [W / 2 - 330, W / 2, W / 2 + 330][j] + math.cos(a_) * dist,
                            1000 + math.sin(a_) * dist, (1 - ct / 1.2))
            ca = t - q["t_comment"]
            if ca > 0:
                pul = 1 + .05 * math.sin(ca * 5)
                bub = BUBBLE.resize((int(BUBBLE.width * pul), int(BUBBLE.height * pul)), Image.BILINEAR)
                over(fr, bub, W / 2, 1390, smooth(ca / .4))
            na = t - q["t_next"]
            if na > 0:
                add(fr, L["next"], W / 2, 1640, smooth(na / .5))
        g = smooth(t / .3) * (1 - smooth((t - (DUR - .5)) / .5))
        proc.stdin.write((np.clip(fr, 0, 1) * g * 255).astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    audio(cfg, out + ".wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out, "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac",
                    "-b:a", "192k", "-shortest", out.replace(".mp4", "_final.mp4")], check=True)


SR = 44100


def nt(m):
    return 440 * 2 ** ((m - 69) / 12)


def audio(cfg, path):
    DUR = cfg["dur"]; n = int(SR * DUR); out = np.zeros(n, np.float32)
    rng = np.random.default_rng(3)

    def place(sig, at):
        i = int(at * SR)
        if 0 <= i < n:
            m = min(len(sig), n - i); out[i:i + m] += sig[:m]

    def bell(f, dur=1.4, amp=.1):
        tt = np.arange(int(SR * dur)) / SR; e = np.exp(-tt * 3.5)
        return (amp * e * (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * f * 2.76 * tt) * np.exp(-tt * 6)
                           + .12 * np.sin(2 * np.pi * f * 5.4 * tt) * np.exp(-tt * 10))).astype(np.float32)

    def jingle(amp=.05):
        L_ = int(.18 * SR); nz = rng.standard_normal(L_).astype(np.float32)
        hp = nz - np.convolve(nz, np.ones(6) / 6, "same")
        tt = np.arange(L_) / SR
        tone = sum(np.sin(2 * np.pi * f * tt) for f in (5200, 6900, 8100)) / 3
        return (amp * (hp * .6 + tone * .5) * np.exp(-tt * 28)).astype(np.float32)

    # original music-box melody (C major, waltz-ish) + chords
    bpm = 104; beat = 60 / bpm
    chords = [[48, 52, 55], [43, 47, 50], [45, 48, 52], [41, 45, 48]]  # C G Am F
    mel = [76, 79, 81, 79, 76, 74, 72, 74, 76, 76, 74, 72, 74, 79, 77, 76]
    for k in range(int(DUR / beat) + 1):
        at = k * beat
        ch = chords[(k // 4) % 4]
        if k % 4 == 0:
            for m in ch:
                tt = np.arange(int(SR * beat * 4.5)) / SR
                env = np.minimum(1, tt / .5) * np.exp(-tt * .5)
                place((.04 * env * (np.sin(2 * np.pi * nt(m) * tt) + .2 * np.sin(4 * np.pi * nt(m) * tt))).astype(np.float32), at)
            place((.06 * np.sin(2 * np.pi * nt(ch[0] - 12) * np.arange(int(SR * beat * 3)) / SR) *
                   np.exp(-np.arange(int(SR * beat * 3)) / SR * 1.2)).astype(np.float32), at)
        place(bell(nt(mel[k % 16]), 1.3, .085), at)
        place(jingle(.06 if k % 2 == 0 else .035), at)
        place(jingle(.025), at + beat / 2)
    T = cfg["t_open"]
    # suspense riser before open
    L_ = int(1.0 * SR); tt = np.arange(L_) / SR
    place((.08 * np.sin(2 * np.pi * (300 * tt + 500 * tt * tt)) * (tt / 1.0) ** 2).astype(np.float32), T - 1.0)
    # magic open: whoosh + glissando + sparkle
    nz = rng.standard_normal(int(.9 * SR)).astype(np.float32)
    tt = np.arange(len(nz)) / SR; env = np.sin(np.clip(tt / .9, 0, 1) * np.pi)
    place(np.convolve(nz, np.ones(10) / 10, "same") * env * .35, T - .35)
    for j, m in enumerate([84, 88, 91, 96, 100, 103]):
        place(bell(nt(m), 1.5, .07), T + j * .05)
    for j, m in enumerate([88, 91, 96]):
        place(bell(nt(m), 1.8, .06), cfg["t_end"] + j * .08)
    for dly, g in [(.3, .3), (.6, .15)]:
        d = int(dly * SR); out[d:] += out[:-d] * g
    out *= np.minimum(1, np.arange(n) / SR / .3) * np.clip((DUR - np.arange(n) / SR) / .8, 0, 1)
    out /= np.abs(out).max() / .85
    st = np.stack([out, np.roll(out, 250)], 1)
    with wave.open(path, "w") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


DAY3 = dict(
    day=3, dur=23.8, t_open=4.4, t_end=15.1, mix_start=3.0, illus="reindeer_eye",
    question=dict(choices=[("Noir", 0, 19.0), ("Au lait", 1, 19.7), ("Blanc", 2, 20.4)], t_comment=21.3, t_next=22.0),
    texts=dict(
        top=("Calendrier de l'Avent\ndes faits magiques", 60, CREAM, PINK),
        hook=("Les rennes cachent un secret\ndans leurs yeux...", 54, GOLD),
        title=("Les yeux des rennes\nchangent de couleur", 74, (255, 255, 255), PINK),
        lab_a=("ÉTÉ", 58, GOLD), lab_b=("HIVER", 58, (130, 190, 255)),
        body=("Dorés en été, bleus en hiver !\nÇa les aide à voir dans le noir\npendant les longues nuits polaires.", 46, CREAM, (200, 100, 170)),
        q_top=("Et toi ?", 96, (255, 255, 255), PINK),
        q_main=("Ton chocolat de Noël\npréféré ?", 74, GOLD, (255, 150, 90)),
        next=("Demain : case n°4  -  abonne-toi !", 44, CREAM, PINK),
    ))

if __name__ == "__main__":
    render(DAY3, sys.argv[1] if len(sys.argv) > 1 else "case3.mp4")
