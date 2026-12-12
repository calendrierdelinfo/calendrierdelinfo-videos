"""Style PIXEL ART (choisi par Maréva le 12 déc. 2026) — vraie animation image par image, 100 % code, sans IA ni coût.
Canevas 180x320 agrandi x6 (1080x1920, pixels nets). Sprites dessinés à la main (cartes de caractères), contour auto,
cycles d'animation (clignement, cheveux au vent, marche, expressions), neige, lumières qui vacillent, fondus en tramage.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

LW, LH, SC = 180, 320, 6
W, H = LW * SC, LH * SC

PAL = {
    'K': (22, 16, 32), 'H': (120, 66, 38), 'h': (82, 44, 26), 'S': (247, 204, 168), 's': (220, 164, 132), 'E': (34, 22, 24),
    'W': (255, 255, 255), 'M': (170, 64, 70), 'm': (110, 30, 40), 'G': (255, 200, 60), 'R': (214, 42, 48), 'r': (150, 24, 36),
    'C': (42, 42, 58), 'c': (78, 78, 100), 'J': (52, 64, 118), 'j': (36, 44, 86), 'B': (28, 22, 28), 'b': (60, 50, 56),
    # fermier
    'T': (96, 66, 40), 't': (66, 44, 28), 'F': (226, 210, 180), 'f': (190, 170, 140), 'L': (150, 98, 58), 'l': (112, 72, 42),
    'X': (200, 200, 205), 'x': (150, 150, 160),
    # pizza
    'P': (226, 150, 70), 'p': (250, 210, 90), 'O': (200, 50, 40),
}

def parse(rows):
    h = len(rows); w = max(len(r) for r in rows)
    a = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.' and ch in PAL: a[y, x, :3] = PAL[ch]; a[y, x, 3] = 255
    return outline(a)

def outline(a):
    """ajoute un contour sombre d'1 px autour des pixels opaques (look pixel art)"""
    h, w = a.shape[:2]; b = np.zeros((h + 2, w + 2, 4), np.uint8); b[1:-1, 1:-1] = a
    m = b[..., 3] > 0; o = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): o |= np.roll(np.roll(m, dy, 0), dx, 1)
    o &= ~m; b[o, :3] = PAL['K']; b[o, 3] = 255
    return b

# ---------------------------------------------------------------- héroïne (16x32)
HEAD = [
"......hhhh......",
"....hHHHHHHh....",
"...hHHHHHHHHh...",
"..hHHHHHHHHHHh..",
"..hHHSSSSSSHHh..",
".hHHSSSSSSSSHHh.",
]
EYES = {
 'open':  [".hHSWESSSSWESHh.", ".hHSEESSSSEESHh."],
 'blink': [".hHSSSSSSSSSSHh.", ".hHSEESSSSEESHh."],
 'happy': [".hHSESSSSSSESHh.", ".hHSSESSSSESSHh."],
 'wink':  [".hHSWESSSSSSSHh.", ".hHSEESSSSEESHh."],
}
MOUTH = {
 'calm':  [".hHSSSSSSSSSSHh.", ".hHGSSSssSSSGHh."],
 'gasp':  [".hHSSSSMMSSSSHh.", ".hHGSSSmmSSSGHh."],
 'smile': [".hHSSSSSSSSSSHh.", ".hHGSSMMMMSSGHh."],
 'laugh': [".hHSSSMMMMSSSHh.", ".hHGSSmmmmSSGHh."],
}
NECK = [
".hHHsSSSSSSsHHh.",
".hHHHssssssHHHh.",
"hHHRRRRRRRRRRHHh",
"hHHrRRRRRRRRrHHh",
"hHCCCRRRrCCCCCHh",
".hCCCCRRrCCCCCh.",
"..CCCCRRrCCCCC..",
]
ARMS = {
 'down': [".CCCCCCRrCCCCCC.", ".CcCCCCRrCCCCcC.", ".CcCCCCrrCCCCcC.", ".SCCCCCCCCCCCCS.", "..CCCCCCCCCCCC..", "..CCCCCCCCCCCC.."],
 'up':   ["SCCCCCCRrCCCCCCS", "CcCCCCCRrCCCCCcC", ".cCCCCCrrCCCCCc.", "..CCCCCCCCCCCC..", "..CCCCCCCCCCCC..", "..CCCCCCCCCCCC.."],
 'wide': ["CCCCCCCRrCCCCCCC", "S.CCCCCRrCCCCC.S", "..CCCCCrrCCCCC..", "..CCCCCCCCCCCC..", "..CCCCCCCCCCCC..", "..CCCCCCCCCCCC.."],
}
LEGS = {
 'stand': ["..CCCCCCCCCCCC..", "...JJJJ..JJJJ...", "...JJJJ..JJJJ...", "...JJJJ..JJJJ...", "...JjJJ..JJjJ...", "...JJJ....JJJ...", "...BBB....BBB...", "..BBBB....BBBB..", "..BBBB....BBBB.."],
 'walk1': ["..CCCCCCCCCCCC..", "...JJJJ..JJJJ...", "..JJJJ....JJJJ..", "..JJJ......JJJ..", ".JJJ........JJJ.", ".JJJ........JJJ.", ".BBB........BBB.", "BBBB........BBBB", "BBBB.........BBB"],
 'walk2': ["..CCCCCCCCCCCC..", "....JJJJJJJJ....", "....JJJJJJJ.....", ".....JJJJJJ.....", ".....JJJJJ......", ".....JJJ.JJ.....", ".....BBB.BB.....", "....BBBB.BBB....", "....BBBB.BBB...."],
}

def heroine(eyes='open', mouth='calm', arms='down', legs='stand', wind=0):
    rows = HEAD + EYES[eyes] + MOUTH[mouth] + NECK + ARMS[arms] + LEGS[legs]
    rows = list(rows)
    if wind:   # mèches qui volent au vent (2 poses)
        rows[3] = rows[3][:-1] + ('h' if wind > 0 else '.')
        rows[8] = rows[8][:-1] + 'h'; rows[10] = 'h' + rows[10][1:]
    return parse(rows)

# ---------------------------------------------------------------- fermier 1887 (18x34)
RANCH_HEAD = [
"......tttttt......",
".....tTTTTTTt.....",
".....tTTTTTTt.....",
"..ttttTTTTTTtttt..",
".tTTTTTTTTTTTTTTt.",
"....SSSSSSSSSS....",
"....SSSSSSSSSS....",
]
R_EYES = {'open': ["....SWESSSSWES....", "....SEESSSSEES...."], 'wide': ["....WWESSSSWWE....", "....WEESSSSEEW...."], 'blink': ["....SSSSSSSSSS....", "....SEESSSSEES...."]}
R_MOUTH = {'calm': ["....SSXXXXXXSS....", "...SXXXXXXXXXXS...", "....SSSSSSSSSS...."],
           'gasp': ["....SSXXXXXXSS....", "...SXXXXmmXXXXS...", "....SSSSmmSSSS...."]}
R_BODY = {
 'down': ["...FFFFFFFFFFFF...", "..FFLLLLLLLLLLFF..", "..LLLLLLlLLLLLLL..", ".LLLLLLLlLLLLLLLL.", ".LLlLLLLlLLLLlLLL.", ".SLLLLLLlLLLLLLLS.", "..LLLLLLlLLLLLLL..", "..LLLLLLlLLLLLLL..", "..LLLLLLLLLLLLLL.."],
 'up':   ["SS.FFFFFFFFFFFF.SS", "LL.FLLLLLLLLLLF.LL", "LLLLLLLLlLLLLLLLLL", ".LLLLLLLlLLLLLLLL.", "..LLLLLLlLLLLLLL..", "..LLLLLLlLLLLLLL..", "..LLLLLLlLLLLLLL..", "..LLLLLLlLLLLLLL..", "..LLLLLLLLLLLLLL.."],
}
R_LEGS = ["...JJJJJ..JJJJJ...", "...JJJJJ..JJJJJ...", "...JJJJ....JJJJ...", "...JJJJ....JJJJ...", "...JjJJ....JJjJ...", "..bbbbb....bbbbb..", "..bbbbbb...bbbbbb."]

def rancher(eyes='open', mouth='calm', arms='down'):
    return parse(RANCH_HEAD + R_EYES[eyes] + R_MOUTH[mouth] + R_BODY[arms] + R_LEGS)

# ---------------------------------------------------------------- objets
PIZZA = parse([
"PPPPPPPPPPPP",
"PppppppppppP",
".PpOppppOpP.",
".PppppppppP.",
"..PpppOppP..",
"..PppppppP..",
"...PpOppP...",
"....PppP....",
".....PP.....",
])

def flake_sprite(r, col=(205, 235, 255), glow=True):
    """flocon pixel à 6 branches, rayon r px"""
    s = 2 * r + 7; a = np.zeros((s, s, 4), np.uint8); c = s // 2
    def put(x, y, cc=col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s and 0 <= y < s: a[y, x, :3] = cc; a[y, x, 3] = 255
    for k in range(6):
        ang = k * math.pi / 3 - math.pi / 2
        for d in np.linspace(0, r, max(2, r * 2)):
            put(c + d * math.cos(ang), c + d * math.sin(ang))
        for b in (0.4, 0.7):
            bx, by = c + r * b * math.cos(ang), c + r * b * math.sin(ang); L = r * (0.38 if b < .5 else 0.26)
            for sgn in (-1, 1):
                a2 = ang + sgn * math.pi / 3
                for d in np.linspace(0, L, max(2, int(L * 2))): put(bx + d * math.cos(a2), by + d * math.sin(a2))
    put(c, c, (255, 255, 255))
    return outline(a) if not glow else a

# ---------------------------------------------------------------- outils de dessin
class Frame:
    def __init__(self): self.a = np.zeros((LH, LW, 3), np.float32)
    def rect(self, x0, y0, x1, y1, col): self.a[max(0, y0):max(0, y1), max(0, x0):max(0, x1)] = col
    def blit(self, spr, x, y, flip=False, alpha=1.0):
        if flip: spr = spr[:, ::-1]
        h, w = spr.shape[:2]; x, y = int(x), int(y)
        xa, ya, xb, yb = max(0, x), max(0, y), min(LW, x + w), min(LH, y + h)
        if xa >= xb or ya >= yb: return
        s = spr[ya - y:yb - y, xa - x:xb - x]; m = (s[..., 3:4] > 0) * alpha
        self.a[ya:yb, xa:xb] = self.a[ya:yb, xa:xb] * (1 - m) + s[..., :3] * m
    def glow(self, cx, cy, r, col, k=1.0):
        """halo tramé (dithering ordonné) : la lumière reste « pixel »"""
        yy, xx = np.mgrid[0:LH, 0:LW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / r
        v = np.clip(1 - d, 0, 1) ** 1.6 * k
        q = np.floor(v * 4 + BAYER[yy % 4, xx % 4]) / 4      # 4 niveaux tramés
        self.a += np.clip(q, 0, 1)[..., None] * np.array(col, np.float32) * .55
    def img(self):
        a = np.clip(self.a, 0, 255).astype(np.uint8)
        return np.repeat(np.repeat(a, SC, 0), SC, 1)

BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16

def sky(fr, top, bot, stars=0, seed=1):
    for y in range(LH):
        t = y / LH; fr.a[y] = np.array(top) * (1 - t) + np.array(bot) * t
    # bandes de couleur tramées (palette limitée)
    fr.a = np.floor(fr.a / 12) * 12
    r = random.Random(seed)
    for _ in range(stars):
        x, y = r.randrange(LW), r.randrange(0, LH // 2); fr.a[y, x] = (230, 230, 255)

class Snow:
    def __init__(self, n=90, seed=3, wind=0.0):
        r = random.Random(seed); self.p = [(r.uniform(0, LW), r.uniform(0, LH), r.choice([1, 1, 1, 2]), r.uniform(0, 6.28)) for _ in range(n)]; self.wind = wind
    def draw(self, fr, t):
        for x, y, s, ph in self.p:
            sp = 14 if s == 1 else 24
            xx = int((x + self.wind * t * (1.5 if s == 2 else 1) + 3 * math.sin(t * 1.5 + ph)) % LW); yy = int((y + sp * t) % LH)
            fr.rect(xx, yy, xx + s, yy + s, (240, 244, 255))

# ---------------------------------------------------------------- texte pixel
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
def ptext(txt, size=11, col=(255, 255, 255), shadow=(22, 16, 32)):
    f = ImageFont.truetype(FONT, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    bb = d0.multiline_textbbox((0, 0), txt, font=f, align="center", spacing=2)
    w, h = int(bb[2] - bb[0] + 4), int(bb[3] - bb[1] + 4)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m); d.fontmode = "1"
    d.multiline_text((2 - bb[0], 2 - bb[1]), txt, font=f, fill=255, align="center", spacing=2)
    m = np.array(m) > 0
    a = np.zeros((h, w, 4), np.uint8); a[m, :3] = col; a[m, 3] = 255
    # contour épais 1 px pour la lisibilité
    out = np.zeros((h + 2, w + 2, 4), np.uint8); mm = np.zeros((h + 2, w + 2), bool); mm[1:-1, 1:-1] = m
    o = np.zeros_like(mm)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): o |= np.roll(np.roll(mm, dy, 0), dx, 1)
    out[o, :3] = shadow; out[o, 3] = 255; out[1:-1, 1:-1][m] = a[m]
    return out
