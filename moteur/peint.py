"""Style « film d'animation peint » (validé par Maréva le 12 déc. 2026) :
illustrations peintes générées (sd-turbo, CPU) + caméra lente, fondus, lumières qui scintillent, neige, bokeh,
accroche choc, sous-titres mot à mot, mots-clés qui surgissent, barre de progression, bandeau question, bouton s'abonner.

Usage :
  python3 -I peint.py gen  spec.json      -> génère les illustrations manquantes (scenes[i].img)
  python3 -I peint.py make spec.json      -> rend la vidéo finale spec["out"] + ".mp4"
spec.json : {"words": ..json, "voice": ..wav, "out": chemin sans .mp4, "offset": .15,
             "hook": "Titre\\nchoc", "hook_end": 3.6, "chip": "A ou B ? Réponds en com", "chip_t": 12,
             "scenes": [{"prompt": "...", "seed": 3, "img": "s0.png", "at": "mot" | secondes, "move": "in|out|left|right|up"}],
             "pops": [{"at": "mot", "text": "PARASITE !"}]}
"""
import sys, os, json, math, subprocess, re, unicodedata
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
W, H, FPS = 1080, 1920, 30
GF = "/usr/share/fonts/truetype/google-fonts/"
POP = GF + "Poppins-Bold.ttf"; LORA = GF + "Lora-Variable.ttf"
STYLE = ("stylized 2D animated feature film frame, painterly lighting, volumetric light, soft rim light, warm golden glow against "
         "cool blue shadows, dreamy bokeh, rich hand painted texture, cinematic depth of field, masterpiece, ")
GOLD = (255, 214, 120)


def lora(s, w=700):
    f = ImageFont.truetype(LORA, s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f


def norm(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", x)


# ------------------------------------------------------------------ génération des illustrations
def gen(spec, base):
    import torch
    from diffusers import AutoPipelineForText2Image
    torch.set_num_threads(2)
    p = None
    for i, sc in enumerate(spec["scenes"]):
        path = os.path.join(base, sc.setdefault("img", f"s{i}.png"))
        if os.path.exists(path): continue
        if p is None: p = AutoPipelineForText2Image.from_pretrained("stabilityai/sd-turbo", torch_dtype=torch.float32)
        img = p(prompt=STYLE + sc["prompt"], num_inference_steps=4, guidance_scale=0.0, width=512, height=768,
                generator=torch.Generator().manual_seed(sc.get("seed", 1))).images[0]
        img.save(path); print("scene", i, "ok", flush=True)


# ------------------------------------------------------------------ préparation des plans
def prep_scene(path):
    """512x768 (ou 896) -> plan peint 1188x2112 (marge pour la caméra), nettoyé, étalonné, grain de toile."""
    im = cv2.imread(path)
    im = cv2.edgePreservingFilter(im, flags=1, sigma_s=20, sigma_r=.2)          # lisse le bruit IA, garde les formes
    h0, w0 = im.shape[:2]; sc_ = 2112 / h0; big = cv2.resize(im, (int(w0 * sc_), 2112), interpolation=cv2.INTER_LANCZOS4)
    if big.shape[1] >= 1188: x0 = (big.shape[1] - 1188) // 2; big = big[:, x0:x0 + 1188]
    else: big = cv2.resize(big, (1188, 2112), interpolation=cv2.INTER_LANCZOS4)
    blur = cv2.GaussianBlur(big, (0, 0), 2.2); big = cv2.addWeighted(big, 1.45, blur, -.45, 0)   # netteté douce
    # étalonnage : ombres bleu nuit, lumières chaudes
    lut = np.arange(256, dtype=np.float32) / 255
    b = np.clip(lut * .92 + .06 * (1 - lut) ** 2, 0, 1); g = np.clip(lut * .97, 0, 1); r = np.clip(lut ** .95 * 1.02, 0, 1)
    big = cv2.merge([cv2.LUT(c, (x * 255).astype(np.uint8)) for c, x in zip(cv2.split(big), (b, g, r))])
    rng = np.random.default_rng(3)
    grain = cv2.GaussianBlur(rng.normal(0, 1, (2112 // 2, 1188 // 2)).astype(np.float32), (0, 0), .8)
    grain = cv2.resize(grain, (1188, 2112))[..., None] * 4
    big = np.clip(big.astype(np.float32) + grain, 0, 255).astype(np.uint8)
    # halo des lumières (pour le scintillement)
    lum = cv2.cvtColor(big, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    hi = np.clip((lum - .72) / .28, 0, 1)
    small = cv2.resize(hi, (1188 // 6, 2112 // 6))
    glow = cv2.GaussianBlur(small, (0, 0), 6) * .9 + cv2.GaussianBlur(small, (0, 0), 2) * .6
    glow = cv2.resize(glow, (1188, 2112))[..., None] * np.array([90, 170, 255], np.float32)  # BGR chaud
    return big, np.clip(glow, 0, 255).astype(np.uint8)


def cam(big, move, p):
    """p : 0..1 progression du plan -> image 1080x1920 (zoom/pan lents, ease)."""
    e = p * p * (3 - 2 * p) * .7 + p * .3
    s0, s1, dx, dy = {"in": (1.0, 1.09, 0, 0), "out": (1.09, 1.0, 0, 0), "left": (1.06, 1.06, 50, 0),
                      "right": (1.06, 1.06, -50, 0), "up": (1.05, 1.08, 0, 60)}.get(move, (1.0, 1.08, 0, 0))
    s = (s0 + (s1 - s0) * e) * W / 1188
    tx = W / 2 - 1188 / 2 * s + dx * (e - .5); ty = H / 2 - 2112 / 2 * s + dy * (e - .5)
    M = np.float32([[s, 0, tx], [0, s, ty]])
    return M


# ------------------------------------------------------------------ calques texte
def text_rgba(txt, font, fill, stroke=8, stroke_fill=(20, 14, 30), shadow=True, align="center", spacing=8):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = d0.multiline_textbbox((0, 0), txt, font=font, stroke_width=stroke, align=align, spacing=spacing)
    w, h = int(bb[2] - bb[0] + 60), int(bb[3] - bb[1] + 60)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).multiline_text((30 - bb[0], 36 - bb[1]), txt, font=font, fill=(0, 0, 0, 170), stroke_width=stroke,
                                           stroke_fill=(0, 0, 0, 170), align=align, spacing=spacing)
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).multiline_text((30 - bb[0], 30 - bb[1]), txt, font=font, fill=fill, stroke_width=stroke,
                                       stroke_fill=stroke_fill, align=align, spacing=spacing)
    return im


def pill(txt, font, bg, fg, padx=40, pady=22):
    d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1))); bb = d0.textbbox((0, 0), txt, font=font)
    w, h = int(bb[2] - bb[0] + 2 * padx), int(bb[3] - bb[1] + 2 * pady)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 26, 20 + w, 26 + h], h // 2, fill=(0, 0, 0, 140))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(8))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], h // 2, fill=bg, outline=(255, 226, 150, 255), width=3)
    d.text((20 + padx - bb[0], 20 + pady - bb[1]), txt, font=font, fill=fg)
    return im


def fit(im, maxw):
    if im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im


def over(fr, rgba, cx, cy, a=1.0, scale=1.0, rot=0.0):
    """compose une image PIL RGBA centrée (cx, cy) sur fr (uint8 BGR)."""
    if a <= 0.01: return
    if scale != 1.0 or rot:
        rgba = rgba.resize((max(1, int(rgba.width * scale)), max(1, int(rgba.height * scale))), Image.BILINEAR)
        if rot: rgba = rgba.rotate(rot, Image.BICUBIC, expand=True)
    arr = np.asarray(rgba); h, w = arr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    src = arr[ya - y0:yb - y0, xa - x0:xb - x0]; al = src[..., 3:4].astype(np.float32) / 255 * a
    roi = fr[ya:yb, xa:xb].astype(np.float32)
    fr[ya:yb, xa:xb] = (roi * (1 - al) + src[..., 2::-1].astype(np.float32) * al).astype(np.uint8)


def back(t):
    """rebond d'apparition 0..1"""
    t = min(max(t, 0), 1); c = 1.7
    return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2


# ------------------------------------------------------------------ particules
class Snow:
    def __init__(self, n=170, seed=5):
        r = np.random.default_rng(seed)
        self.p = [(r.uniform(0, W), r.uniform(0, H), d, r.uniform(0, 6.3)) for d in (1, 2, 3) for _ in range(n // 3 if d < 3 else 14)]
        self.bok = [(r.uniform(0, W), r.uniform(0, H), r.uniform(25, 70), r.uniform(0, 6.3), r.uniform(-12, 12)) for _ in range(10)]

    def draw(self, fr, t):
        lay = np.zeros((H // 2, W // 2, 3), np.uint8)
        for x, y, d, ph in self.p:
            sp = (30, 60, 110)[d - 1]; rr = (1, 2, 4)[d - 1]
            xx = (x + 25 * math.sin(t * .7 + ph) * d) % W; yy = (y + sp * t) % H
            cv2.circle(lay, (int(xx / 2), int(yy / 2)), rr, (255, 250, 245) if d < 3 else (210, 205, 200), -1, cv2.LINE_AA)
        lay = cv2.GaussianBlur(lay, (0, 0), 1.2)
        for x, y, r_, ph, vx in self.bok:
            xx = (x + vx * t) % W; yy = (y - 8 * t) % H
            a = .35 + .25 * math.sin(t * 1.3 + ph)
            cv2.circle(lay, (int(xx / 2), int(yy / 2)), int(r_ / 2), (int(90 * a), int(170 * a), int(255 * a)), -1, cv2.LINE_AA)
        lay = cv2.resize(cv2.GaussianBlur(lay, (0, 0), 1.0), (W, H))
        cv2.add(fr, lay, dst=fr)


# ------------------------------------------------------------------ rendu
def make(spec, base):
    words = [w for w in json.load(open(os.path.join(base, spec["words"]))) if w[0] not in ("!", "?")]
    O = spec.get("offset", .15); WT = [(w, a + O, b + O) for w, a, b in words]
    DUR = WT[-1][2] + 1.8; NF = int(DUR * FPS)

    def at(v, after=0.0):
        if isinstance(v, (int, float)): return float(v)
        k = norm(v)
        for w, a, b in WT:
            if a >= after - 1e-3 and norm(w).startswith(k): return a
        raise KeyError(v)

    # plans
    scenes, last = [], 0.0
    for i, sc in enumerate(spec["scenes"]):
        t0 = 0.0 if i == 0 else at(sc["at"], last) - .25
        last = t0 + .3
        big, glow = prep_scene(os.path.join(base, sc.get("img", f"s{i}.png")))
        scenes.append(dict(t0=t0, big=big, glow=glow, move=sc.get("move", ["in", "left", "out", "right", "up"][i % 5])))
    for i, s in enumerate(scenes): s["t1"] = scenes[i + 1]["t0"] if i + 1 < len(scenes) else DUR

    # textes
    HOOK = fit(text_rgba(spec.get("hook", "Attends…"), lora(96), GOLD, stroke=7), 980)
    hook_end = spec.get("hook_end", 3.6)
    pops = []
    for pp in spec.get("pops", []):
        pops.append((at(pp["at"]), fit(text_rgba(pp["text"], lora(118), (255, 246, 230), stroke=8, stroke_fill=(70, 20, 30)), 940), pp.get("y", 760)))
    CHIP = fit(pill(spec.get("chip", "Réponds en com !"), ImageFont.truetype(POP, 58), (30, 24, 54, 225), (255, 240, 220)), 1000)
    chip_t = spec.get("chip_t", 12.0)
    try: t_sub = at("abonne")
    except KeyError: t_sub = DUR - 2.5
    try: t_q = at("toi", DUR - 12)
    except KeyError: t_q = t_sub - 4
    SUBB = pill("ABONNE-TOI !", ImageFont.truetype(POP, 52), (200, 36, 54, 240), (255, 255, 255))
    # sous-titres : groupes de ~3 mots
    groups, cur = [], []
    for w in WT:
        cur.append(w)
        if len(cur) >= 3 or re.search(r"[.,!?…:;]$", w[0]): groups.append(cur); cur = []
    if cur: groups.append(cur)
    FS = ImageFont.truetype(POP, 70)
    sub_cache = {}

    def subtitle(gi, wi):
        key = (gi, wi)
        if key not in sub_cache:
            g = groups[gi]; d0 = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
            parts = [x[0] for x in g]; widths = [d0.textlength(p + " ", font=FS) for p in parts]
            tw = sum(widths); im = Image.new("RGBA", (int(tw) + 80, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            x = 40
            for j, (p, wd) in enumerate(zip(parts, widths)):
                d.text((x, 30), p, font=FS, fill=GOLD if j == wi else (255, 255, 255), stroke_width=8, stroke_fill=(15, 10, 25))
                x += wd
            sub_cache[key] = fit(im, 900)
        return sub_cache[key]

    snow = Snow()
    proc = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", spec["out"] + "_v.mp4"],
                            stdin=subprocess.PIPE)
    yv, xv = np.mgrid[0:H, 0:W]
    VIG = (np.clip(1.15 - .42 * (((xv - W / 2) / (W / 2)) ** 2 * .7 + ((yv - H * .5) / (H / 2)) ** 2 * .7), .55, 1) * 255).astype(np.uint8)
    VIG = cv2.merge([VIG] * 3); del yv, xv
    XF = .55
    for f in range(NF):
        t = f / FPS
        # plan(s)
        fr = None
        for i, s in enumerate(scenes):
            if s["t0"] - XF <= t < s["t1"] + (XF if i + 1 < len(scenes) else 1):
                p = min(max((t - s["t0"] + XF) / (s["t1"] - s["t0"] + 2 * XF), 0), 1)
                M = cam(s["big"], s["move"], p)
                img = cv2.warpAffine(s["big"], M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
                gl = cv2.warpAffine(s["glow"], M, (W, H), flags=cv2.INTER_LINEAR)
                tw = .55 + .45 * (.5 + .5 * math.sin(t * 2.3 + i)) * (.7 + .3 * math.sin(t * 5.1))
                img = cv2.addWeighted(img, 1, gl, .5 * tw, 0)
                a = 1.0
                if i > 0 and t < s["t0"] + XF: a = min(max((t - (s["t0"] - XF)) / (2 * XF), 0), 1)
                a = a * a * (3 - 2 * a)
                fr = img if fr is None or a >= 1 else cv2.addWeighted(fr, 1 - a, img, a, 0)
        fr = cv2.multiply(fr, VIG, scale=1 / 255)
        snow.draw(fr, t)
        # barre de progression
        cv2.rectangle(fr, (0, 0), (W, 12), (40, 26, 20), -1)
        cv2.rectangle(fr, (0, 0), (int(W * t / DUR), 12), (110, 200, 255), -1)
        # accroche
        if t < hook_end + .4:
            a = min(1, t / .25) * min(1, (hook_end + .4 - t) / .4)
            over(fr, HOOK, W / 2, 560, a, scale=.75 + .25 * back(t / .45))
        # mots-clés qui surgissent
        for t0, im, y in pops:
            if t0 - .05 <= t < t0 + 1.7:
                k = t - t0; a = min(1, k / .12) * min(1, (1.7 - k) / .3)
                over(fr, im, W / 2, y - 20 * k, a, scale=.6 + .4 * back(k / .35), rot=-3)
        # bandeau question
        if chip_t <= t < chip_t + 4.5:
            k = t - chip_t; a = min(1, k / .3) * min(1, (4.5 - k) / .4)
            over(fr, CHIP, W / 2 + (1 - min(1, k / .35)) ** 2 * 500, 1340, a)
        if t >= t_q - .2:
            k = t - t_q; over(fr, CHIP, W / 2, 1340, min(1, k / .3), scale=.8 + .2 * back(k / .4))
        if t >= t_sub - .1:
            k = t - t_sub; over(fr, SUBB, W / 2, 1200, min(1, k / .25), scale=(.6 + .4 * back(k / .4)) * (1 + .04 * math.sin(k * 6)))
        # sous-titres
        for gi, g in enumerate(groups):
            if g[0][1] - .05 <= t < (groups[gi + 1][0][1] - .05 if gi + 1 < len(groups) else g[-1][2] + .6):
                wi = max([j for j, w in enumerate(g) if w[1] <= t + .02] or [0])
                over(fr, subtitle(gi, wi), W / 2, 1560)
                break
        proc.stdin.write(fr.tobytes())
    proc.stdin.close(); proc.wait()
    # audio
    import fx
    ev = dict(att=O, pere=.2)
    for j, (t0, _, _) in enumerate(pops): ev[f"big{j}"] = t0
    ev["toi"] = t_q; ev["sub"] = t_sub; ev["chip"] = chip_t
    fx.music(ev, DUR, spec["out"] + "_m.wav")
    ms = int(O * 1000)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", spec["out"] + "_v.mp4", "-i", spec["out"] + "_m.wav",
                    "-i", os.path.join(base, spec["voice"]), "-filter_complex", fx.MIX.format(ms=ms),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", spec["out"] + ".mp4"], check=True)
    print("ok", spec["out"] + ".mp4", round(DUR, 1), "s")


if __name__ == "__main__":
    mode, sp = sys.argv[1], sys.argv[2]
    spec = json.load(open(sp)); base = os.path.dirname(os.path.abspath(sp))
    if mode == "gen": gen(spec, base)
    else:
        gen(spec, base) if any(not os.path.exists(os.path.join(base, s.get("img", f"s{i}.png"))) for i, s in enumerate(spec["scenes"])) else None
        make(spec, base)
