"""Décors pixel art réutilisables (fond fixe dessiné une fois, puis éléments animés par image)."""
import math, random
import numpy as np
from pixel import *

def town_bg(seed=2):
    fr = Frame(); sky(fr, (10, 14, 40), (44, 54, 112), stars=40, seed=seed)
    r = random.Random(seed)
    # maisons du fond (silhouettes)
    x = -5
    while x < LW:
        w = r.randint(22, 34); h = r.randint(70, 110); y0 = 262 - h - 20
        fr.rect(x, y0, x + w, 262, (26, 30, 62))
        for wy in range(y0 + 8, 250, 14):
            for wx in range(x + 4, x + w - 5, 9):
                if r.random() < .45: fr.rect(wx, wy, wx + 4, wy + 6, (150, 120, 70))
        x += w + 1
    # maisons de devant (briques + fenêtres chaudes + toits enneigés)
    for (x0, w, h, col) in [(-4, 46, 120, (124, 60, 52)), (44, 40, 100, (96, 56, 70)), (86, 48, 130, (118, 74, 52)), (136, 48, 110, (90, 52, 60))]:
        y0 = 262 - h
        fr.rect(x0, y0, x0 + w, 262, col)
        for by in range(y0 + 2, 262, 4):                       # joints de briques
            fr.rect(x0, by, x0 + w, by + 1, tuple(c * .8 for c in col))
        fr.rect(x0 - 2, y0 - 4, x0 + w + 2, y0 + 1, (232, 238, 252))   # neige sur le toit
        for wy in range(y0 + 10, 245, 22):
            for wx in range(x0 + 6, x0 + w - 10, 14):
                fr.rect(wx - 1, wy - 1, wx + 9, wy + 13, (40, 28, 30))
                fr.rect(wx, wy, wx + 8, wy + 12, (255, 196, 92)); fr.rect(wx + 3, wy, wx + 5, wy + 12, (190, 120, 60)); fr.rect(wx, wy + 5, wx + 8, wy + 6, (190, 120, 60))
                fr.rect(wx - 1, wy + 12, wx + 9, wy + 14, (232, 238, 252))
    # sol enneigé tramé
    for y in range(262, LH):
        t = (y - 262) / (LH - 262)
        for x in range(LW):
            v = .25 + .75 * t + BAYER[y % 4, x % 4] * .3
            fr.a[y, x] = (200 + 40 * min(v, 1), 210 + 36 * min(v, 1), 240 + 15 * min(v, 1))
    # réverbère
    fr.rect(37, 168, 41, 262, (24, 22, 30)); fr.rect(34, 256, 44, 262, (24, 22, 30))
    fr.rect(31, 156, 47, 160, (24, 22, 30)); fr.rect(33, 160, 45, 172, (24, 22, 30)); fr.rect(35, 161, 43, 170, (255, 214, 120))
    return fr

def ranch_bg(seed=4):
    fr = Frame(); sky(fr, (40, 46, 70), (96, 104, 128), stars=0)
    r = random.Random(seed)
    fr.rect(0, 215, LW, LH, (204, 212, 230))
    for y in range(215, LH):
        for x in range(LW):
            if BAYER[y % 4, x % 4] < .25 * (1 - (y - 215) / 105): fr.a[y, x] = (170, 180, 205)
    # grange
    fr.rect(20, 150, 110, 225, (128, 46, 40)); fr.rect(20, 150, 110, 154, (96, 30, 28))
    for xx in range(24, 110, 8): fr.rect(xx, 154, xx + 1, 225, (100, 34, 30))
    for k in range(46):                                  # toit triangulaire
        fr.rect(20 + k, 150 - k // 2, 110 - k, 151 - k // 2, (70, 40, 40))
    for k in range(46): fr.rect(18 + k, 148 - k // 2, 21 + k, 150 - k // 2, (234, 240, 252)); fr.rect(109 - k, 148 - k // 2, 112 - k, 150 - k // 2, (234, 240, 252))
    fr.rect(52, 185, 78, 225, (70, 26, 24)); fr.rect(52, 185, 78, 187, (150, 120, 90)); fr.rect(64, 187, 66, 225, (150, 120, 90))
    fr.rect(54, 225, 76, 230, (234, 240, 252))
    # clôture
    for xx in range(116, LW, 12): fr.rect(xx, 200, xx + 3, 228, (90, 62, 40))
    fr.rect(112, 206, LW, 209, (90, 62, 40)); fr.rect(112, 216, LW, 219, (90, 62, 40))
    # lanterne
    fr.rect(84, 168, 92, 178, (40, 30, 26)); fr.rect(85, 170, 91, 177, (255, 190, 80))
    return fr
