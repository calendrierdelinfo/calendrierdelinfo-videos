"""Look v2 : rendu cinematique (fond profond, bokeh d'objectif, bloom, etalonnage, volume 3D sur les illustrations)."""
import math
import numpy as np
from PIL import Image, ImageFilter
import fee
from advent import W, H

R = np.random.default_rng(7)

# ---------- volume 3D automatique sur un sprite RGBA
def shade3d(im, soft=14, strength=1.0):
    im = im.convert("RGBA")
    a = np.asarray(im, np.float32) / 255
    al = a[..., 3]
    hA = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(soft)), np.float32) / 255
    gy, gx = np.gradient(hA)
    n = np.sqrt(gx ** 2 + gy ** 2 + 0.0025)
    lit = (-(-0.55) * gx * 0 + (0.55 * -gx + 0.83 * -gy)) / n  # lumiere en haut a gauche
    lit = np.clip(lit, -1, 1) * np.clip(n * 18, 0, 1)
    ao = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    rgb = a[..., :3]
    shade = 1 + 0.28 * strength * lit[..., None] - 0.18 * strength * (1 - ao)[..., None]
    spec = np.clip(lit, 0, 1) ** 4 * 0.45 * strength
    # dégradé global haut clair -> bas plus profond
    yy = np.linspace(1.06, 0.9, al.shape[0])[:, None, None]
    rgb = np.clip(rgb * shade * yy + spec[..., None] * np.array([1, .95, .97]), 0, 1)
    # liseré lumineux rose sur le bord bas-droit (rim light)
    rim = np.clip(gx * 0.6 + gy * 0.8, 0, None) / n * np.clip(n * 18, 0, 1)
    rgb = np.clip(rgb + rim[..., None] * np.array([1, .55, .8]) * .22 * strength, 0, 1)
    out = np.dstack([rgb, al])
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


# ---------- fond profond
def background_v2():
    yy = np.linspace(0, 1, H)[:, None, None]
    top = np.array([22, 4, 28]) / 255; mid = np.array([92, 16, 70]) / 255; bot = np.array([168, 52, 96]) / 255
    bg = np.where(yy < .55, top + (mid - top) * (yy / .55), mid + (bot - mid) * ((yy - .55) / .45)) * np.ones((1, W, 1))
    glow = Image.new("RGB", (W // 4, H // 4))
    from PIL import ImageDraw
    d = ImageDraw.Draw(glow)
    for cx, cy, r, c in [(135, 230, 120, (255, 150, 90)), (60, 90, 90, (190, 60, 170)), (230, 420, 110, (255, 90, 150))]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=c)
    g = np.asarray(glow.filter(ImageFilter.GaussianBlur(60)).resize((W, H), Image.BILINEAR), np.float32) / 255
    bg = bg + g * .32
    return bg.astype(np.float32)


# ---------- bokeh d'objectif (disques a bord lumineux)
def bokeh_disc(r, col):
    s = int(r * 2 + 6)
    y, x = np.mgrid[:s, :s] - s / 2
    d = np.sqrt(x * x + y * y) / r
    v = np.clip((1 - d) * r / 3, 0, 1) * (0.55 + 0.45 * np.clip((d - .7) / .3, 0, 1))
    return (v[..., None] * np.array(col, np.float32) / 255).astype(np.float32)

COLS = [(255, 205, 120), (255, 140, 190), (255, 230, 240), (200, 120, 255)]
BOKEH = [dict(x=R.uniform(0, W), y=R.uniform(0, H), r=R.uniform(45, 150), c=int(R.integers(0, 4)), vx=R.uniform(-12, 12),
              vy=R.uniform(-25, -6), ph=R.uniform(0, 6.3), a=R.uniform(.05, .13)) for _ in range(26)]
for b in BOKEH: b["img"] = bokeh_disc(b["r"], COLS[b["c"]])
FG = [dict(x=R.uniform(0, W), y=R.uniform(0, H), r=R.uniform(18, 34), vy=R.uniform(160, 260), sw=R.uniform(20, 60), ph=R.uniform(0, 6.3)) for _ in range(9)]
for f in FG: f["img"] = bokeh_disc(f["r"], (255, 240, 248))

yv, xv = np.mgrid[0:H, 0:W]
VIG = np.clip(1.15 - .45 * (((xv - W / 2) / (W / 2)) ** 2 * .9 + ((yv - H * .5) / (H / 2)) ** 2 * .6), .62, 1).astype(np.float32)[..., None]
del yv, xv


def _add(fr, arr, cx, cy, al):
    h, w = arr.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa < xb and ya < yb: fr[ya:yb, xa:xb] += arr[ya - y0:yb - y0, xa - x0:xb - x0] * al


def post(img, t):
    img = img.copy()
    for b in BOKEH:  # derriere : bokeh lent
        x = (b["x"] + b["vx"] * t) % (W + 300) - 150; y = (b["y"] + b["vy"] * t) % (H + 300) - 150
        _add(img, b["img"], x, y, b["a"] * (.7 + .3 * math.sin(t * .8 + b["ph"])))
    # bloom
    u8 = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    small = u8.resize((W // 6, H // 6), Image.BILINEAR)
    hi = np.clip(np.asarray(small, np.float32) / 255 - .78, 0, 1) * 3.0
    hiI = Image.fromarray((np.clip(hi, 0, 1) * 255).astype(np.uint8))
    b1 = np.asarray(hiI.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BILINEAR), np.float32) / 255
    b2 = np.asarray(hiI.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR), np.float32) / 255
    img = img + b1 * .10 + b2 * .20 * np.array([1, .8, .9], np.float32)
    for f in FG:  # premier plan : gros flocons flous
        _add(img, f["img"], f["x"] + f["sw"] * math.sin(t * .7 + f["ph"]), (f["y"] + f["vy"] * t) % (H + 100) - 50, .35)
    # etalonnage : ombres prune, hautes lumieres chaudes, courbe douce
    img = np.clip(img, 0, 1.4)
    k = .82; img = np.where(img > k, k + np.maximum(img - k, 0) / (1 + np.maximum(img - k, 0) * 2.5), img)
    lum = img.mean(-1, keepdims=True); img = lum + (img - lum) * 1.14
    img = img * np.array([1.03, .99, .98], np.float32) + (1 - img) * np.array([.025, 0, .03], np.float32)
    img = img * VIG
    return np.clip(img, 0, 1)


def apply(base):
    """renvoie une copie de la config de cas avec le look v2."""
    base = dict(base)
    o = base["illus"]
    base["illus"] = lambda mix, lt, o=o: shade3d(o(mix, lt))
    q = dict(base["question"])
    for k in ("art_a", "art_b"):
        f = q[k]; q[k] = lambda f=f: shade3d(f(), soft=10)
    base["question"] = q
    base["post"] = post
    return base


fee.background = background_v2
_gp = fee.gift_parts
fee.gift_parts = lambda num: tuple(shade3d(p, soft=16) for p in _gp(num))
