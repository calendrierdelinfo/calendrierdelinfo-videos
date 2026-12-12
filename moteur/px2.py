"""PIXEL ART v2 (12 déc. 2026, « améliore le style ») — taille de pixel constante (canevas 135x240 x8),
personnage grand et expressif avec ombrage, palette nuit cohérente, éclairage coloré, police pixel (Pixelify Sans),
post-traitement doux (halo des lumières, vignette, grain fixe). Pas de flash, pas de secousse."""
import math, random, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

LW, LH, SC = 135, 240, 8
W, H = LW * SC, LH * SC
HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "fonts", "PixelifySans[wght].ttf")
FONT2 = os.path.join(HERE, "fonts", "Silkscreen-Bold.ttf")
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16

PAL = {
    'K': (20, 14, 28),
    'H': (112, 60, 38), 'h': (72, 38, 28), 'g': (156, 92, 56),          # cheveux
    'S': (250, 208, 172), 's': (224, 162, 132), 'z': (196, 128, 108),     # peau
    'E': (34, 20, 30), 'e': (110, 66, 48), 'W': (255, 255, 255), 'b': (232, 120, 130),  # yeux, joues
    'M': (150, 50, 62), 'm': (90, 24, 40),
    'P': (150, 172, 218), 'p': (106, 126, 182), 'q': (196, 212, 242),     # pyjama
    'D': (226, 226, 236), 'd': (180, 180, 200),                           # chaussettes
    'G': (196, 196, 204), 'v': (146, 146, 160), 'V': (120, 80, 140), 'u': (90, 56, 110), 'U': (150, 110, 170),  # mamie
}

def parse(rows, outline=True):
    h = len(rows); w = max(len(r) for r in rows); a = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in PAL: a[y, x, :3] = PAL[ch]; a[y, x, 3] = 255
    if not outline: return a
    b = np.zeros((h + 2, w + 2, 4), np.uint8); b[1:-1, 1:-1] = a
    m = b[..., 3] > 0; o = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): o |= np.roll(np.roll(m, dy, 0), dx, 1)
    o &= ~m; b[o, :3] = PAL['K']; b[o, 3] = 255
    return b

# ------------------------------------------------------------------ héroïne v2 (24 x 58), face
HEAD = [
"........hhhhhhhh........",
"......hhHHHHHHHHhh......",
".....hHHgggHHHHHHHh.....",
"....hHHgggHHHHHHHHHh....",
"...hHHHggHHHHHHHHHHHh...",
"...hHHHHHHHHHHHHHHHHh...",
"..hHHHHHHHHHHHHHHHHHHh..",
"..hHHHhSSSSSSSSSSShHHh..",
"..hHHhSSSSSSSSSSSSShHh..",
"..hHhSSSSSSSSSSSSSSShHh.",
]
EYES = {
 'open':  [".hHHhSSWWESSSSWWESShHHh.", ".hHHhSSWeESSSSWeESShHHh.", ".hHHhSSEEESSSSEEESShHHh."],
 'wide':  [".hHHhSWWWESSSWWWESShHHh.", ".hHHhSWWeESSSWWeESShHHh.", ".hHHhSWWWWSSSWWWWSShHHh."],
 'blink': [".hHHhSSSSSSSSSSSSSShHHh.", ".hHHhSSEEESSSSEEESShHHh.", ".hHHhSSSSSSSSSSSSSShHHh."],
 'happy': [".hHHhSSSSSSSSSSSSSShHHh.", ".hHHhSSESESSSSESESShHHh.", ".hHHhSSSSSSSSSSSSSShHHh."],
 'side':  [".hHHhSSSWWESSSSWWEShHHh.", ".hHHhSSSWeESSSSWeEShHHh.", ".hHHhSSSEEESSSSEEEShHHh."],
}
CHEEK = ".hHHhSbbSSSSSSSSbbShHHh."
MOUTH = {
 'calm':  [".hHHhSSSSSSzSSSSSSShHHh.", ".hHHHhSSSSSSSSSSSShHHHh.", ".hHHHhSSSSMMSSSSSShHHHh."],
 'gasp':  [".hHHhSSSSSSzSSSSSSShHHh.", ".hHHHhSSSSSmmSSSSShHHHh.", ".hHHHhSSSSSmmSSSSShHHHh."],
 'smile': [".hHHhSSSSSSzSSSSSSShHHh.", ".hHHHhSSSMSSSSMSSShHHHh.", ".hHHHhSSSSMMMMSSSShHHHh."],
 'scream':[".hHHhSSSSSSzSSSSSSShHHh.", ".hHHHhSSSSmmmmSSSShHHHh.", ".hHHHhSSSSmmmmSSSShHHHh."],
}
NECK = [
".hHHHHhsSSSSSSSSshHHHHh.",
".hHHHHHhssssssssHHHHHHh.",
".hHHHHHhhzSSSSzhHHHHHHh.",
]
BODY = {
 'down': [
"hHHHHHHqqqPPPPqqqHHHHHHh",
"hHHHHHqqPPPPPPPPqqHHHHHh",
"hHHHHPPPPPPqPPPPPPPHHHHh",
".hHHPPPPPPPqPPPPPPPPHHh.",
".hHPPpPPPPPqPPPPPPpPPHh.",
"..hPPpPPPPPPPPPPPPpPPh..",
"..PPpPPPPPPqPPPPPPpPPP..",
"..PPpPPPPPPqPPPPPPPpPP..",
"..PPpPPPPPPPPPPPPPPpPP..",
"..PPpPPPPPPqPPPPPPPpPP..",
"..SSpPPPPPPqPPPPPPPpSS..",
"..SS.pPPPPPPPPPPPPp.SS..",
".....pPPPPPqPPPPPPp.....",
".....ppppppppppppppp....",
],
 'up': [
"SHHHHHHqqqPPPPqqqHHHHHHS",
"PHHHHHqqPPPPPPPPqqHHHHHP",
"PPHHHPPPPPPqPPPPPPPHHHPP",
".PPHPPPPPPPqPPPPPPPPHPP.",
"..PPPpPPPPPqPPPPPPpPPP..",
"...PPpPPPPPPPPPPPPpPP...",
"....pPPPPPPqPPPPPPpP....",
"....pPPPPPPqPPPPPPPp....",
"....pPPPPPPPPPPPPPPp....",
"....pPPPPPPqPPPPPPPp....",
"....pPPPPPPqPPPPPPPp....",
".....pPPPPPPPPPPPPp.....",
".....pPPPPPqPPPPPPp.....",
".....ppppppppppppppp....",
],
}
LEGS = [
".....PPPPPPP.PPPPPPP....",
".....PPPPPPp.pPPPPPP....",
".....PPPPPPp.pPPPPPP....",
".....PPPPPPp.pPPPPPP....",
".....PPPPPPp.pPPPPPP....",
"......PPPPPp.pPPPPP.....",
"......PPPPPp.pPPPPP.....",
"......PPPPPp.pPPPPP.....",
"......DDDDDd.dDDDDD.....",
".....DDDDDDd.dDDDDDD....",
".....dddddd...dddddd....",
]

def girl(eyes='open', mouth='calm', arms='down', cheeks=False):
    return parse(HEAD + EYES[eyes] + ([CHEEK] if cheeks else [".hHHhSSSSSSSSSSSSSShHHh."]) + MOUTH[mouth] + NECK + BODY[arms] + LEGS)

GRAN_MAP = {'H': 'G', 'h': 'v', 'g': 'D', 'P': 'V', 'p': 'u', 'q': 'U', 'D': 'u', 'd': 'K'}
def granny(eyes='open', mouth='calm', arms='down'):
    rows = HEAD + EYES[eyes] + [".hHHhSSzSSSSSSSSzSShHHh."] + MOUTH[mouth] + NECK + BODY[arms] + LEGS
    rows = ["".join(GRAN_MAP.get(c, c) for c in r) for r in rows]
    rows[0] = "........vvvvvvvv........"; rows = ["..........vGGv..........", ".........vGGGGv........."] + rows   # chignon
    return parse(rows)

# ------------------------------------------------------------------ dessin
class Frame:
    def __init__(self, a=None): self.a = np.zeros((LH, LW, 3), np.float32) if a is None else a.copy()
    def rect(self, x0, y0, x1, y1, col):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        self.a[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = col
    def blit(self, spr, x, y, flip=False, alpha=1.0, light=None):
        if flip: spr = spr[:, ::-1]
        h, w = spr.shape[:2]; x, y = int(round(x)), int(round(y))
        xa, ya, xb, yb = max(0, x), max(0, y), min(LW, x + w), min(LH, y + h)
        if xa >= xb or ya >= yb: return
        s = spr[ya - y:yb - y, xa - x:xb - x]; m = (s[..., 3:4] > 0) * alpha; c = s[..., :3].astype(np.float32)
        if light is not None: c = c * np.array(light, np.float32)
        self.a[ya:yb, xa:xb] = self.a[ya:yb, xa:xb] * (1 - m) + c * m
    def light(self, cx, cy, r, col, k=1.0, levels=5):
        """lumière colorée tramée (additive)"""
        yy, xx = np.mgrid[0:LH, 0:LW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        v = np.clip(1 - d, 0, 1) ** 1.5 * k; q = np.floor(v * levels + BAYER[yy % 4, xx % 4]) / levels
        self.a += np.clip(q, 0, 1)[..., None] * np.array(col, np.float32) * .6
    def shade(self, cx, cy, r, amb=.25, levels=4):
        """obscurité autour d'une zone éclairée (multiplicative, tramée)"""
        yy, xx = np.mgrid[0:LH, 0:LW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        v = np.clip(1.2 - d, 0, 1); q = np.floor(v * levels + BAYER[yy % 4, xx % 4]) / levels
        self.a *= (amb + (1 - amb) * np.clip(q, 0, 1))[..., None]
    def tint(self, col, k):
        self.a = self.a * (1 - k) + self.a * (np.array(col, np.float32) / 255) * k
    def dither_grad(self, x0, y0, x1, y1, c0, c1, steps=6):
        for y in range(int(y0), int(y1)):
            t = (y - y0) / max(1, (y1 - y0 - 1))
            for x in range(int(x0), int(x1)):
                q = math.floor(t * steps + BAYER[y % 4, x % 4]) / steps
                self.a[y, x] = np.array(c0) * (1 - q) + np.array(c1) * q

def ptext(txt, size=10, col=(255, 255, 255), outline=(20, 14, 28), font=None, spacing=1, thin=False):
    f = ImageFont.truetype(font or FONT, size)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    d0 = ImageDraw.Draw(Image.new("L", (1, 1))); bb = d0.multiline_textbbox((0, 0), txt, font=f, align="center", spacing=spacing)
    w, h = int(bb[2] - bb[0] + 4), int(bb[3] - bb[1] + 4)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.fontmode = "1"
    d.multiline_text((2 - bb[0], 2 - bb[1]), txt, font=f, fill=255, align="center", spacing=spacing); m = np.array(m) > 0
    out = np.zeros((h + 2, w + 2, 4), np.uint8); mm = np.zeros((h + 2, w + 2), bool); mm[1:-1, 1:-1] = m; o = np.zeros_like(mm)
    for dy, dx in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if thin else [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)]:
        o |= np.roll(np.roll(mm, dy, 0), dx, 1)
    sh = np.roll(np.roll(o, 1, 0), 1, 1) & ~o                                   # ombre portée 1 px
    out[sh, :3] = (0, 0, 0); out[sh, 3] = 255; out[o, :3] = outline; out[o, 3] = 255; out[mm, :3] = col; out[mm, 3] = 255
    return out

# ------------------------------------------------------------------ post-traitement (pleine résolution)
_GRAIN = None; _VIG = None
def finish(fr, x0=0, y0=0):
    """canevas -> image 1080x1920 : pixels nets x8, halo doux des lumières, vignette, grain fixe"""
    global _GRAIN, _VIG
    a = np.clip(fr.a, 0, 255).astype(np.uint8)
    img = cv2.resize(a, (W, H), interpolation=cv2.INTER_NEAREST)
    small = cv2.resize(a, (LW // 2, LH // 2), interpolation=cv2.INTER_AREA).astype(np.float32)
    hi = np.clip(small - 150, 0, 255) * 1.4
    glow = cv2.GaussianBlur(cv2.resize(hi, (W // 4, H // 4)), (0, 0), 10)
    img = cv2.add(img, cv2.resize(glow, (W, H)).astype(np.uint8))
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; v = np.clip(1.25 - (((xx - W / 2) / (W / 2)) ** 2 * .45 + ((yy - H / 2) / (H / 2)) ** 2 * .55), .45, 1)
        _VIG = cv2.merge([(v * 255).astype(np.uint8)] * 3)
        g = np.random.default_rng(1).normal(0, 6, (H // 2, W // 2)).astype(np.float32); _GRAIN = cv2.resize(g, (W, H))
    img = cv2.multiply(img, _VIG, scale=1 / 255)
    img = np.clip(img.astype(np.float32) + _GRAIN[..., None], 0, 255).astype(np.uint8)
    return img

def overlay(img, spr, x, y, scale=1.0):
    """texte/sprite UI posé en coordonnées canevas, pixels de 8 px"""
    s = cv2.resize(spr, None, fx=SC * scale, fy=SC * scale, interpolation=cv2.INTER_NEAREST)
    h, w = s.shape[:2]; X, Y = int(x * SC - w / 2), int(y * SC - h / 2)
    xa, ya, xb, yb = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
    if xa >= xb or ya >= yb: return
    ss = s[ya - Y:yb - Y, xa - X:xb - X]; m = ss[..., 3:4] > 0
    img[ya:yb, xa:xb] = np.where(m, ss[..., :3], img[ya:yb, xa:xb])

class Snow:
    def __init__(self, n=70, seed=3, wind=0.0, area=None):
        r = random.Random(seed); self.area = area or (0, 0, LW, LH)
        x0, y0, x1, y1 = self.area
        self.p = [(r.uniform(x0, x1), r.uniform(y0, y1), r.choice([1, 1, 1, 2]), r.uniform(0, 6.28)) for _ in range(n)]; self.wind = wind
    def draw(self, fr, t):
        x0, y0, x1, y1 = self.area; w, h = x1 - x0, y1 - y0
        for x, y, s, ph in self.p:
            xx = int(x0 + (x - x0 + self.wind * t + 2.5 * math.sin(t * 1.3 + ph)) % w); yy = int(y0 + (y - y0 + (10 if s == 1 else 18) * t) % h)
            fr.rect(xx, yy, xx + s, yy + s, (236, 240, 255) if s == 2 else (200, 208, 236))
