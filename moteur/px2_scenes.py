"""Décors pixel art v2 (135x240) — dessinés une fois, éclairage appliqué par image."""
import math, random
import numpy as np, cv2
from px2 import *

def _pines(fr, y_base, col, seed, x0=0, x1=LW, scale=1.0):
    r = random.Random(seed); x = x0 - 6
    while x < x1:
        h = int(r.randint(18, 34) * scale); w = int(h * .55)
        for k in range(h):
            half = int((k / h) * w / 2) + 1; yy = y_base - h + k
            fr.rect(x - half, yy, x + half + 1, yy + 1, col)
            if k % 6 == 3: fr.rect(x - half, yy, x + half + 1, yy + 1, tuple(min(255, c + 70) for c in col))   # neige sur les branches
        fr.rect(x, y_base, x + 1, y_base + 3, (30, 22, 26)); x += r.randint(8, 16)

def bedroom(door=0):
    fr = Frame()
    # mur : papier peint violet nuit à motif + lambris
    for y in range(0, 168):
        for x in range(LW):
            base = (48, 36, 66) if (x // 5) % 2 else (42, 31, 58)
            if (x % 10 == 2 and y % 12 in (3, 4)) or (x % 10 == 7 and y % 12 in (9, 10)): base = (66, 52, 88)
            fr.a[y, x] = base
    fr.rect(0, 160, LW, 168, (70, 46, 40)); fr.rect(0, 166, LW, 168, (52, 34, 30))
    for x in range(0, LW, 14): fr.rect(x, 168, x + 1, 186, (52, 34, 30))
    fr.rect(0, 168, LW, 186, (86, 56, 46)); fr.rect(0, 168, LW, 169, (110, 74, 58))
    # parquet en perspective
    for y in range(186, LH):
        for x in range(LW):
            plank = int((x - 67) * (1 + (y - 186) / 60) / 9)
            fr.a[y, x] = (98, 64, 44) if plank % 2 else (88, 56, 40)
        if y % 7 == 0: fr.rect(0, y, LW, y + 1, (70, 44, 32))
    # tapis
    for y in range(204, 232):
        w = 30 + (y - 204); fr.rect(67 - w, y, 67 + w, y + 1, (110, 30, 44) if (y // 3) % 2 else (124, 36, 50))
    fr.rect(37, 204, 97, 205, (170, 130, 70))
    # fenêtre + paysage
    fr.rect(48, 34, 112, 116, (40, 26, 24))
    fr.dither_grad(52, 38, 108, 112, (8, 12, 34), (34, 44, 86), 7)
    fr.rect(92, 46, 101, 55, (230, 230, 214)); fr.rect(95, 48, 98, 50, (200, 200, 186))
    r = random.Random(3)
    for _ in range(16): x, y = r.randrange(53, 107), r.randrange(39, 80); fr.rect(x, y, x + 1, y + 1, (210, 214, 240))
    _pines(fr, 104, (16, 28, 40), 5, 52, 108, .9); fr.rect(52, 104, 108, 112, (190, 200, 228))
    fr.rect(79, 38, 81, 112, (40, 26, 24)); fr.rect(52, 74, 108, 76, (40, 26, 24))
    fr.rect(46, 114, 114, 119, (96, 66, 50)); fr.rect(46, 114, 114, 115, (130, 92, 70))
    for (cx, cy) in ((53, 39), (107, 39), (53, 111), (107, 111)): fr.rect(cx - 1, cy - 1, cx + 2, cy + 2, (170, 190, 220))   # givre
    # rideaux de velours
    for side in (0, 1):
        for x in range(13):
            xx = 38 + x if side == 0 else 109 + x
            col = (128, 24, 38) if (x // 2) % 2 else (156, 32, 48)
            fr.rect(xx, 28, xx + 1, 126 + (x % 3), col)
    fr.rect(34, 26, 126, 30, (60, 40, 30)); fr.rect(34, 26, 126, 27, (110, 80, 50))
    # placard (gauche)
    fr.rect(2, 72, 34, 186, (60, 38, 26)); fr.rect(4, 74, 32, 184, (96, 62, 40))
    for (x0, x1) in ((6, 17), (19, 30)):
        fr.rect(x0, 80, x1, 126, (84, 54, 36)); fr.rect(x0, 132, x1, 178, (84, 54, 36))
        fr.rect(x0, 80, x1, 81, (120, 82, 56)); fr.rect(x0, 132, x1, 133, (120, 82, 56))
    fr.rect(17, 74, 19, 184, (50, 32, 22)); fr.rect(15, 126, 16, 132, (210, 176, 90)); fr.rect(20, 126, 21, 132, (210, 176, 90))
    # table de nuit + lampe
    fr.rect(100, 150, 124, 186, (90, 58, 40)); fr.rect(100, 150, 124, 152, (120, 82, 56)); fr.rect(110, 164, 114, 166, (210, 176, 90))
    fr.rect(110, 136, 113, 150, (60, 50, 50)); fr.rect(104, 126, 119, 137, (220, 190, 130)); fr.rect(104, 126, 119, 127, (240, 214, 160))
    # réveil
    fr.rect(116, 144, 124, 150, (30, 22, 26)); fr.blit(ptext("0:00", 5, (255, 60, 60), (30, 22, 26), FONT2), 114, 143)
    return fr

def street_night():
    fr = Frame(); fr.dither_grad(0, 0, LW, 150, (6, 8, 26), (40, 46, 92), 8)
    r = random.Random(2)
    for _ in range(40): x, y = r.randrange(LW), r.randrange(0, 90); fr.rect(x, y, x + 1, y + 1, (220, 220, 245))
    fr.rect(18, 22, 28, 32, (232, 232, 214)); fr.light(23, 27, 26, (120, 130, 170), .6)
    _pines(fr, 150, (20, 30, 48), 8, 0, LW, 1.3)
    # maison (vue de face) avec une seule fenêtre allumée à l'étage
    fr.rect(30, 80, 106, 176, (70, 52, 62));
    for y in range(80, 176, 4): fr.rect(30, y, 106, y + 1, (60, 44, 54))
    for k in range(40): fr.rect(28 + k, 80 - k // 1.6, 108 - k, 81 - k // 1.6, (44, 30, 40))
    for k in range(40): fr.rect(26 + k, 78 - k // 1.6, 30 + k, 80 - k // 1.6, (226, 232, 250)); fr.rect(106 - k, 78 - k // 1.6, 110 - k, 80 - k // 1.6, (226, 232, 250))
    for (x, y, on) in ((40, 92, 0), (78, 92, 1), (40, 132, 0), (78, 132, 0)):
        fr.rect(x - 1, y - 1, x + 19, y + 23, (40, 28, 30)); fr.rect(x, y, x + 18, y + 22, (255, 200, 110) if on else (24, 26, 44))
        fr.rect(x + 8, y, x + 10, y + 22, (40, 28, 30)); fr.rect(x, y + 10, x + 18, y + 12, (40, 28, 30)); fr.rect(x - 2, y + 22, x + 20, y + 25, (226, 232, 250))
    fr.rect(60, 150, 76, 176, (50, 32, 26)); fr.rect(72, 162, 74, 164, (210, 176, 90))
    for y in range(176, LH):
        for x in range(LW):
            v = (y - 176) / 64 + BAYER[y % 4, x % 4] * .2; fr.a[y, x] = (176 + 50 * min(v, 1), 186 + 46 * min(v, 1), 220 + 30 * min(v, 1))
    return fr

def candle_room():
    """flash-back : la chambre de mamie à la bougie"""
    fr = Frame()
    for y in range(LH):
        for x in range(LW): fr.a[y, x] = (58, 40, 34) if (x // 6) % 2 else (52, 36, 30)
    fr.rect(0, 180, LW, LH, (74, 48, 34))
    for y in range(180, LH, 6): fr.rect(0, y, LW, y + 1, (58, 38, 28))
    # fauteuil
    fr.rect(64, 120, 116, 190, (110, 40, 40)); fr.rect(60, 150, 120, 190, (126, 48, 46)); fr.rect(66, 122, 114, 124, (140, 60, 56))
    # cadre photo + horloge comtoise
    fr.rect(14, 60, 40, 92, (120, 86, 50)); fr.rect(17, 63, 37, 89, (150, 140, 120))
    fr.rect(6, 100, 26, 190, (90, 58, 36)); fr.rect(10, 106, 22, 120, (230, 220, 190))
    # table + bougie
    fr.rect(30, 160, 56, 166, (100, 66, 44)); fr.rect(40, 166, 44, 190, (80, 52, 36)); fr.rect(40, 148, 44, 160, (240, 232, 210)); fr.rect(41, 144, 43, 148, (255, 200, 90))
    return fr
