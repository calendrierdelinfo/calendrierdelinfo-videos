"""Case 9 — « Trois coups » (histoire d'horreur inventée), pixel art v2. Modèle des prochaines histoires.
python3 -I trois_coups_v2.py DOSSIER  (voix.wav + words.json)"""
import sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from px2 import *
from px2_scenes import bedroom, street_night, candle_room
from px2_story import *

st = Story(sys.argv[1]); at = st.at
TC = at("cette"); TT = at("toc"); TR = at("regarde"); TS = at("souri"); TL = at("la", TS + .5)
TP = at("placard"); TD = at("derriere"); TE = at("toi", TP); TO = at("oses"); T3 = at("trois", TS)
TOCS = [at("toc", 0, n) for n in (1, 2, 3)]
CUTS = [0, TC - .1, TT - .3, TR - .1, TS - .1, TL - .1, TE - .1, st.DUR]

ROOM = bedroom(); STREET = street_night(); GRAN_ROOM = candle_room()
SN_WIN = Snow(28, 2, area=(52, 38, 108, 104)); SN_OUT = Snow(70, 4)

def lamp(fr, t, on=1.0):
    if on > 0: fr.light(111, 132, 42 + 2 * math.sin(t * 7), (255, 170, 80), .9 * on)
def moon(fr): fr.light(80, 74, 60, (110, 130, 200), .5)
def closet_gap(fr, g, eyes=0.0, blink=False):
    if g <= 0: return
    fr.rect(18 - int(g / 2), 76, 18 + int(math.ceil(g / 2)), 184, (3, 2, 6))
    if eyes > 0 and not blink:
        fr.light(18, 104, 8, (255, 20, 20), .7 * eyes)
        c = tuple(int(v * eyes) for v in (255, 50, 50)); fr.rect(16, 103, 17, 105, c); fr.rect(19, 103, 20, 105, c)

def shot(i, t):
    k = t - CUTS[i]
    if i == 0:                                     # flash-back : mamie à la bougie
        fr = Frame(GRAN_ROOM.a); g = granny('blink' if (t % 2.6) < .12 else 'open', 'calm', 'up' if t > at("si") else 'down')
        fr.blit(g, 76, 194 - g.shape[0] - (1 if int(t * 2) % 2 else 0))
        fr.light(42, 145, 64 + 3 * math.sin(t * 9), (255, 170, 80), 1); fr.shade(62, 150, 95, .18); fr.tint((255, 214, 160), .45)
        return finish(fr)
    if i == 1:                                     # la maison sous la neige, minuit
        fr = Frame(STREET.a); fr.light(87, 103, 30, (255, 180, 90), .9); SN_OUT.draw(fr, t)
        img = finish(fr); return img if k < 1.4 else zoom2(img, 87, 104)
    if i == 2:                                     # toc toc toc
        fr = Frame(ROOM.a); SN_WIN.draw(fr, t); lamp(fr, t); moon(fr)
        g = girl('blink' if (t % 3) < .1 else ('wide' if t > TOCS[0] else 'open'), 'gasp' if t > TOCS[0] else 'calm')
        fr.blit(g, 55, 222 - g.shape[0] - (1 if int(t * 2) % 2 and t < TOCS[0] else 0)); fr.shade(80, 150, 125, .35)
        return finish(fr)
    if i == 3:                                     # dehors : personne, aucune trace
        fr = Frame(ROOM.a); SN_WIN.draw(fr, t); moon(fr); fr.shade(80, 75, 70, .3)
        return zoom2(finish(fr), 80, 76)
    if i == 4:                                     # soulagement
        fr = Frame(ROOM.a); SN_WIN.draw(fr, t); lamp(fr, t); moon(fr)
        g = girl('happy' if k > .3 else 'open', 'smile', cheeks=True); fr.blit(g, 55, 222 - g.shape[0]); fr.shade(80, 150, 125, .35)
        return finish(fr)
    if i == 5:                                     # la lampe s'éteint, les coups viennent du placard
        fr = Frame(ROOM.a); SN_WIN.draw(fr, t); moon(fr)
        lamp(fr, t, 1 - ease((t - T3 + .2) / .5))
        g = girl('wide' if t > T3 else 'happy', 'scream' if t > TD else ('gasp' if t > T3 else 'smile'))
        fr.blit(g, 55, 222 - g.shape[0], flip=t >= TD)
        closet_gap(fr, 5 * ease((t - TP + .4) / 1.0), eyes=ease((t - TP) / .7), blink=(t % 2.3) < .12)
        fr.shade(60, 140, 120, .22)
        return finish(fr)
    fr = Frame(ROOM.a); moon(fr); closet_gap(fr, 5, 1, blink=(t % 2.1) < .12); fr.shade(18, 106, 40, .05)   # les yeux dans le noir
    return zoom2(finish(fr), 30, 110)

HOOK = ptext("NE JAMAIS OUVRIR\nAPRÈS MINUIT", 14, RED)
POPS = [(at("trois"), ptext("3 COUPS", 20, RED), 40), (at("minuit"), ptext("APRÈS MINUIT", 12, WHITE), 60),
        (at("minuit", TC), ptext("00:00", 22, RED), 90)]
POPS += [(x, ptext("TOC", 18, WHITE), (40 + 26 * n, 34 + 12 * n)) for n, x in enumerate(TOCS)]
POPS += [(at("personne"), ptext("PERSONNE.", 16, WHITE), 30), (at("trace"), ptext("AUCUNE TRACE", 13, RED), 50),
         (T3, ptext("TOC TOC TOC", 15, RED), 36), (TP, ptext("LE PLACARD", 16, RED), 56), (TD, ptext("DERRIÈRE MOI", 12, WHITE), 74)]
ENDING = [(TE - .1, ptext("Tu aurais ouvert ?", 11, WHITE), 30), (TO - .1, ptext("SI TU OSES...", 16, RED), 50),
          (TO + .9, ptext("ABONNE-TOI", 12, WHITE, (150, 20, 26)), 70)]
render(st, shot, CUTS, HOOK, POPS, ENDING, "case09a.mp4", 9, hook_end=at("trois") - .15)
