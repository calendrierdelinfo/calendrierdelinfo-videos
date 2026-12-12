"""Histoire d'horreur originale en pixel art : « Trois coups » (la règle de mamie, le placard).
python3 -I placard_pixel.py DOSSIER   (voix.wav + words.json)"""
import sys, os, math, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixel import *
from pixel_scenes import town_bg
from pixel_story import *

st = Story(sys.argv[1]); at = st.at
TC = at("cette"); TT = at("toc"); TR = at("regarde"); TS = at("souri"); TL = at("la", TS + .5)
TP = at("placard"); TD = at("derriere"); TE = at("toi", TP); TO = at("oses")
TOCS1 = [at("toc", 0, n) for n in (1, 2, 3)]; T3 = at("trois", TS)
CUTS = [0, TC - .1, TT - .3, TR - .1, TS - .1, TL - .1, TE - .1, st.DUR]

# ------------------------------------------------------------ personnages
GRAN = lambda e='open', m='calm', a='down': recolor(heroine(e, m, a), {'H': (190, 190, 196), 'h': (140, 140, 150), 'R': (120, 70, 140), 'r': (90, 50, 110), 'C': (90, 60, 100), 'c': (120, 90, 130), 'J': (70, 50, 80), 'j': (50, 36, 60)})
PYJ = {'C': (150, 170, 210), 'c': (190, 205, 235), 'J': (150, 170, 210), 'j': (120, 140, 185), 'R': (150, 170, 210), 'r': (120, 140, 185), 'B': (230, 230, 236)}
def girl(e='open', m='calm', a='down'): return recolor(heroine(e, m, a), PYJ)

# ------------------------------------------------------------ décors
def bedroom():
    fr = Frame()
    for y in range(LH):
        for x in range(LW):
            fr.a[y, x] = (52, 40, 70) if (x // 6) % 2 else (46, 35, 62)          # papier peint à rayures
    for y in range(0, 250, 12):
        for x in range(3, LW, 12): fr.rect(x, y + 4, x + 2, y + 6, (70, 56, 92))       # motif
    fr.rect(0, 250, LW, LH, (92, 60, 40))
    for y in range(250, LH, 6): fr.rect(0, y, LW, y + 1, (70, 44, 30))               # parquet
    fr.rect(0, 246, LW, 250, (60, 40, 30))
    # placard (gauche)
    fr.rect(6, 118, 62, 250, (78, 50, 34)); fr.rect(10, 122, 58, 246, (104, 68, 44))
    fr.rect(33, 122, 35, 246, (60, 38, 26)); fr.rect(28, 180, 30, 188, (200, 170, 90)); fr.rect(38, 180, 40, 188, (200, 170, 90))
    for yy in (140, 200): fr.rect(14, yy, 30, yy + 18, (92, 60, 40)); fr.rect(38, yy, 54, yy + 18, (92, 60, 40))
    # fenêtre (droite)
    fr.rect(98, 104, 164, 184, (40, 30, 30)); fr.rect(102, 108, 160, 180, (16, 22, 52))
    fr.rect(130, 108, 132, 180, (40, 30, 30)); fr.rect(102, 143, 160, 145, (40, 30, 30))
    fr.rect(98, 180, 164, 186, (70, 50, 40))
    # horloge
    fr.rect(70, 92, 90, 106, (30, 24, 30)); fr.blit(ptext("00:00", 7, (255, 60, 60), (30, 24, 30)), 69, 92)
    # lit
    fr.rect(96, 214, 176, 250, (120, 40, 50)); fr.rect(96, 208, 176, 216, (150, 54, 64)); fr.rect(150, 200, 176, 212, (230, 226, 220))
    fr.rect(92, 196, 98, 250, (78, 50, 34)); fr.rect(172, 196, 178, 250, (78, 50, 34))
    return fr

def curtains(fr, t, twitch=0.0):
    w = 9 + int(2 * math.sin(t * 2) + 4 * twitch)
    fr.rect(96, 100, 96 + w, 196, (150, 30, 40)); fr.rect(166 - w, 100, 166, 196, (150, 30, 40))
    for x in range(96, 96 + w, 3): fr.rect(x, 100, x + 1, 196, (120, 20, 32))
    for x in range(166 - w, 166, 3): fr.rect(x, 100, x + 1, 196, (120, 20, 32))
    fr.rect(92, 98, 170, 101, (60, 40, 30))

def window_snow(fr, t):
    r = random.Random(5)
    for k in range(40):
        x = 102 + (r.randrange(58) + int(4 * math.sin(t + k))) % 58; y = 108 + int((r.randrange(72) + 10 * t) % 72)
        fr.rect(x, y, x + 1, y + 1, (230, 236, 255))

BED = bedroom(); TOWN = town_bg(9); SNOW = Snow(90, 4)
def outside():
    fr = Frame(); fr.a = TOWN.a.copy(); fr.rect(0, 250, LW, LH, (214, 222, 244))          # neige lisse, sans aucune trace
    return fr
OUT = outside()
EYES = lambda op: None

def closet_gap(fr, g, eyes=0.0, blink=False):
    if g <= 0: return
    fr.rect(34 - int(g / 2), 122, 34 + int(math.ceil(g / 2)), 246, (4, 2, 6))
    if eyes > 0 and not blink:
        c = tuple(int(v * eyes) for v in (255, 40, 40))
        fr.glow(35, 161, 7, (255, 30, 30), .6 * eyes)
        fr.rect(32, 160, 34, 162, c); fr.rect(36, 160, 38, 162, c)

def shot(i, t):
    k = t - CUTS[i]; fr = Frame()
    if i == 0:                                        # flash-back : la règle de mamie (sépia, bougie)
        fr.a = BED.a.copy(); g = GRAN('open', 'calm', 'up' if t > at("si") else 'down')
        fr.blit(g, 70, 250 - g.shape[0]); fr.rect(56, 238, 60, 250, (240, 230, 200)); fr.glow(58, 236, 40, (255, 180, 80), 1)
        dark(fr, 70, 225, 55, .15); tint(fr, (255, 210, 150), .55)
        return cam(fr, 72, 225, 2.6)
    if i == 1:                                        # la maison sous la neige, minuit
        fr.a = TOWN.a.copy(); SNOW.draw(fr, t); dark(fr, 100, 150, 140, .5)
        return cam(fr, 100, 190 - 30 * ease(k / 3), 1.3 + .6 * ease(k / 3))
    if i == 2:                                        # toc, toc, toc
        fr.a = BED.a.copy(); window_snow(fr, t)
        tw = max([max(0, 1 - (t - x) * 4) for x in TOCS1 if t >= x] or [0]); curtains(fr, t, tw)
        g = girl('open' if t < TOCS1[0] else 'open', 'calm' if t < TOCS1[0] else 'gasp'); fr.blit(g, 112, 250 - g.shape[0])
        dark(fr, 130, 170, 90, .35)
        return cam(fr, 128, 200, 2.4)
    if i == 3:                                        # dehors : personne, aucune trace
        fr.a = OUT.a.copy(); SNOW.draw(fr, t); dark(fr, 40 + 100 * ease(k / 2.5), 262, 30, .2)
        return cam(fr, 90, 240, 1.9)
    if i == 4:                                        # soulagement
        fr.a = BED.a.copy(); window_snow(fr, t); curtains(fr, t)
        g = girl('happy' if k > .4 else 'open', 'smile'); fr.blit(g, 112, 250 - g.shape[0]); dark(fr, 125, 210, 80, .3)
        return cam(fr, 125, 215, 2.8)
    if i == 5:                                        # les coups reviennent... du placard
        fr.a = BED.a.copy(); window_snow(fr, t); curtains(fr, t)
        turned = t >= TD
        g = girl('open', 'gasp' if t > T3 else 'smile'); fr.blit(g, 112, 250 - g.shape[0], flip=turned)
        gap = 4 * ease((t - TP + .3) / 1.2); closet_gap(fr, gap, eyes=ease((t - TP) / .8), blink=(t % 2.3) < .12)
        dark(fr, 110, 200, 110, .25)
        p = ease((t - T3) / 2.2)
        return cam(fr, 125 - 80 * p, 205, 2.4)
    fr.a = BED.a.copy(); closet_gap(fr, 4, 1, blink=(t % 2.1) < .12); dark(fr, 34, 165, 40, .05)   # les yeux dans le noir
    return cam(fr, 34, 165, 4.0 + .6 * ease(k / 5))

HOOK = ptext("NE JAMAIS OUVRIR\nAPRÈS MINUIT", 14, RED)
POPS = [(at("trois"), ptext("3 COUPS", 18, RED), 60), (at("minuit"), ptext("APRÈS MINUIT", 13, WHITE), 84),
        (at("minuit", TC), ptext("00:00", 20, RED), 112)]
POPS += [(x, ptext("TOC", 18, WHITE), (60 + 30 * n, 70 + 14 * n)) for n, x in enumerate(TOCS1)]
POPS += [(at("personne"), ptext("PERSONNE.", 15, WHITE), 60), (at("trace"), ptext("AUCUNE TRACE", 13, RED), 84),
         (T3, ptext("TOC TOC TOC", 16, RED), 60), (TP, ptext("LE PLACARD", 16, RED), 84), (TD, ptext("DERRIÈRE MOI", 13, WHITE), 106)]
ENDING = [(TE - .1, ptext("Tu aurais ouvert ?", 12, WHITE), 56), (TO - .1, ptext("SI TU OSES...", 16, RED), 80), (TO + .9, ptext("ABONNE-TOI", 12, WHITE, (150, 20, 26)), 102)]
render(st, shot, CUTS, HOOK, POPS, ENDING, "case09a.mp4", hook_end=at("trois") - .15)
