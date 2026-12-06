"""Fond « ciel d'hiver » : nuit bleu profond, voie lactée, aurores boréales animées, étoiles pailletées scintillantes,
lune lumineuse, étoile filante, et table en bois éclairée à la bougie sous le livre."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from advent import W, H, sprite

R = np.random.default_rng(42)
TABLE_Y = 1520


def _noise(w, h, scale, seed, octaves=4):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        sw, sh = max(2, int(w / scale * 2 ** o)), max(2, int(h / scale * 2 ** o))
        n = r.random((sh, sw)).astype(np.float32)
        out += np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255 * amp
        tot += amp; amp *= .5
    return out / tot


def base_layer():
    yy = np.linspace(0, 1, H)[:, None]
    top = np.array([4, 6, 22]) / 255; mid = np.array([12, 22, 62]) / 255; hor = np.array([34, 52, 104]) / 255
    sky = np.where(yy < .6, top + (mid - top) * (yy / .6), mid + (hor - mid) * np.clip((yy - .6) / .2, 0, 1))[..., None, :] * np.ones((1, W, 1))
    sky = sky[:, :, 0, :] if sky.ndim == 4 else sky
    # voie lactée : bande diagonale de nuages + poussière d'étoiles
    yv, xv = np.mgrid[0:H, 0:W].astype(np.float32)
    band = np.exp(-(((yv - (xv * .55 + 150)) / 260) ** 2))
    n = _noise(W, H, 300, 3, 5)
    mw = band * np.clip(n * 1.6 - .45, 0, 1)
    sky += mw[..., None] * np.array([.22, .2, .32]) * .9
    dust = (R.random((H, W)) > .9965).astype(np.float32) * R.random((H, W)).astype(np.float32)
    dust = np.asarray(Image.fromarray((dust * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255
    sky += (dust * (.35 + band * 1.2))[..., None] * np.array([.9, .92, 1.0])
    # lune
    mx, my, mr = 820, 330, 70
    d = np.sqrt((xv - mx) ** 2 + (yv - my) ** 2)
    sky += (np.exp(-(d / 260) ** 2) * .22 + np.exp(-(d / 110) ** 2) * .25)[..., None] * np.array([.8, .85, 1.0])
    moon = np.clip(mr - d, 0, 1.5) / 1.5
    cres = np.clip(np.sqrt((xv - mx - 32) ** 2 + (yv - my + 14) ** 2) - mr * .92, 0, 1.5) / 1.5
    crater = _noise(W, H, 30, 9, 3)
    mc = (moon * cres)[..., None]
    sky = sky * (1 - mc) + mc * (np.array([1.0, .97, .88]) * (.86 + .14 * crater[..., None]))
    # horizon : collines lointaines bleutées + lumières de village floues
    hz = Image.new("L", (W, H), 0); dh = ImageDraw.Draw(hz)
    pts = [(0, H)] + [(x, 1330 - 60 * math.sin(x / 210) - 30 * math.sin(x / 77 + 1)) for x in range(0, W + 10, 10)] + [(W, H)]
    dh.polygon(pts, fill=255)
    hza = np.asarray(hz.filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    sky = sky * (1 - hza) + hza * np.array([.07, .1, .2])
    lights = np.zeros((H, W), np.float32)
    for _ in range(60):
        lx, ly = R.uniform(0, W), R.uniform(1340, 1440); lights[int(ly), int(lx) % W] = R.uniform(.6, 1)
    lights = np.asarray(Image.fromarray((lights * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7)), np.float32) / 255 * 9
    sky += np.clip(lights, 0, 1)[..., None] * np.array([1.0, .7, .35]) * .6
    # table en bois
    ty = TABLE_Y
    hh = H - ty
    gn = np.asarray(Image.fromarray((np.random.default_rng(5).random((hh // 6 + 2, 24)) * 255).astype(np.uint8)).resize((W, hh), Image.BICUBIC), np.float32) / 255
    fine = np.asarray(Image.fromarray((np.random.default_rng(6).random((hh // 2 + 2, 220)) * 255).astype(np.uint8)).resize((W, hh), Image.BICUBIC), np.float32) / 255
    xs = np.arange(W)[None, :]; ys = np.arange(hh)[:, None]
    lines = .5 + .5 * np.sin(ys * .55 + gn * 14 + fine * 2)
    plank = ((ys // 95) % 2).astype(np.float32)
    gap = (np.abs((ys % 95) - 0) < 2).astype(np.float32)
    base_c = np.array([110, 62, 34]) / 255
    wood = base_c[None, None] * (.62 + .22 * lines[..., None] + .12 * fine[..., None] + .06 * plank[..., None]) * (1 - .5 * gap[..., None])
    persp = np.linspace(.6, 1.0, hh)[:, None, None]
    lamp = np.exp(-(((xs - W / 2) / 560) ** 2 + ((ys - 40) / 300) ** 2))[..., None]
    wood = wood * persp * (.4 + .95 * lamp) + lamp * np.array([.08, .04, .0]) * .5
    edge = np.clip(1 - ys / 6, 0, 1)[..., None] * .25
    sky[ty:] = wood + edge
    # ombre douce du livre sur la table
    sh = np.exp(-(((xs - W / 2) / 470) ** 2 + ((ys - 40) / 40) ** 2))[..., None]
    sky[ty:] *= (1 - .55 * sh)
    yvv = np.mgrid[0:H, 0:W][0]; xvv = np.mgrid[0:H, 0:W][1]
    vig = np.clip(1.15 - .5 * (((xvv - W / 2) / (W / 2)) ** 2 * .7 + ((yvv - H * .5) / (H / 2)) ** 2 * .5), .55, 1)[..., None]
    return np.clip(sky * vig, 0, 1.2).astype(np.float32)


def aurora_layers():
    """deux rubans d'aurore (texture large qui glisse)."""
    out = []
    for i, (cy, amp, col, seed) in enumerate([(520, 120, (.15, .95, .6), 11), (680, 90, (.55, .35, 1.0), 12)]):
        w2 = W * 2
        yv, xv = np.mgrid[0:700, 0:w2].astype(np.float32)
        r = np.random.default_rng(seed); ph = r.uniform(0, 6, 3)
        cen = 300 + amp * (np.sin(xv / 260 + ph[0]) * .6 + np.sin(xv / 97 + ph[1]) * .3 + np.sin(xv / 41 + ph[2]) * .1)
        dist = (yv - cen)
        curtain = np.exp(-np.clip(dist, 0, None) / 40) * np.exp(-np.clip(-dist, 0, None) / 160)
        streak = .55 + .45 * _noise(w2, 700, 14, seed + 5, 3) ** 1.5
        win = np.sin(np.linspace(0, np.pi, 700))[:, None] ** 1.5
        a = curtain * streak * win
        out.append((cy, (a[..., None] * np.array(col)).astype(np.float32)))
    return out


class Sky:
    def __init__(self):
        self.base = base_layer()
        self.aur = aurora_layers()
        self.stars = []
        for _ in range(140):
            x, y = R.uniform(0, W), R.uniform(0, 1250)
            if (x - 820) ** 2 + (y - 330) ** 2 < 140 ** 2: continue
            r = R.choice([2.5, 3.5, 5, 7, 10], p=[.4, .3, .17, .09, .04])
            col = [(255, 250, 240), (200, 220, 255), (255, 225, 190)][R.integers(0, 3)]
            self.stars.append((x, y, r, R.uniform(0, 6.3), R.uniform(1.5, 4), col))
        self.SP = {}
        for (_, _, r, _, _, c) in self.stars:
            if (r, c) not in self.SP: self.SP[(r, c)] = sprite(r, c, r >= 5)
        self.shoot = [(R.uniform(2, 6) + i * R.uniform(6, 9), R.uniform(80, 700), R.uniform(80, 500)) for i in range(6)]
        self.ST = sprite(4, (255, 255, 255), False)

    def frame(self, t):
        fr = self.base.copy()
        for cy, lay in self.aur:
            off = int((t * 22 + cy) % W)
            sl = lay[:, off:off + W]
            pulse = .55 + .25 * math.sin(t * .7 + cy) + .1 * math.sin(t * 1.9 + cy * .3)
            y0 = cy - 300
            fr[y0:y0 + 700] += sl * pulse * .32 * (1 - np.linspace(0, 1, 700)[:, None, None] * 0)
        for (x, y, r, ph, sp_, c) in self.stars:
            tw = .45 + .55 * (.5 + .5 * math.sin(t * sp_ + ph)) ** 3
            arr = self.SP[(r, c)]; h, w = arr.shape[:2]; x0, y0 = int(x - w / 2), int(y - h / 2)
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
            if xa < xb and ya < yb: fr[ya:yb, xa:xb] += arr[ya - y0:yb - y0, xa - x0:xb - x0] * tw
        for (t0, sx, sy) in self.shoot:
            u = (t - t0) / .7
            if 0 < u < 1:
                for k in range(14):
                    p = u - k * .012
                    if p < 0: continue
                    px, py = sx + p * 520, sy + p * 260
                    arr = self.ST; h, w = arr.shape[:2]; x0, y0 = int(px - w / 2), int(py - h / 2)
                    if 0 <= x0 < W - w and 0 <= y0 < H - h: fr[y0:y0 + h, x0:x0 + w] += arr * (1 - k / 14) * math.sin(u * math.pi) * 1.4
        return fr
