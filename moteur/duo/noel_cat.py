# Gustave version NOËL — bonnet, noeud papillon, yeux jaunes, humeurs.
import cairocffi as cairo, math, random
from art2 import *
def hatch(c,path,col,alpha=0.25,step=2.2,ang=0.9,lw=0.5):
    c.save(); path(c); c.clip(); c.set_source_rgba(*col,alpha); c.set_line_width(lw)
    for i in [-80+k*step for k in range(int(260/step))]:
        c.move_to(i,-20); c.line_to(i+math.cos(ang)*200,-20+math.sin(ang)*200)
    c.stroke(); c.restore()
F=(0.12,0.11,0.17); F2=(0.24,0.22,0.32)
def _pts(c,pts): c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
def fluffy_band(c,x0,y0,x1,y1,r,col=WH):
    n=int(math.hypot(x1-x0,y1-y0)/(r*1.1))+1; pts=[(x0+(x1-x0)*k/(n-1),y0+(y1-y0)*k/(n-1)) for k in range(n)]
    for (x,y) in pts: c.arc(x,y,r,0,7); c.close_path()
    c.set_source_rgb(*OUT); c.set_line_width(4.4); c.stroke()
    for (x,y) in pts: c.arc(x,y,r,0,7); c.close_path()
    c.set_source_rgb(*col); c.fill()
    for (x,y) in pts: c.arc(x-r*0.3,y-r*0.35,r*0.35,0,7); c.set_source_rgba(1,1,1,0.0); c.fill()
def gustave_n(c,t=0.0,mouth=0.0,look=(0,0),mood='calm',arm=0.3,blink=0.0):
    lw=2.4; surpr=mood=='surprised'; happy=mood=='happy'; joy=mood in('joy','smug')
    sw=3*math.sin(t*2.2)
    c.move_to(62,104); c.curve_to(92,104,92+sw,70,80+sw,58); c.curve_to(76+sw,54,70+sw,56,72+sw,61); c.curve_to(84,74,84,96,60,96); c.close_path(); ink(c,F,lw)
    for x in (43,57): caps(c,x,100,x,116,6); ink(c,F,lw)
    for x in (42,58): ell(c,x,119,7.5,4.3); ink(c,F,lw)
    for x in (42,58):   # coussinets roses sous les pieds
        for dx in (-2.5,0,2.5): ell(c,x+dx,121.5,1.1,0.8); fillc(c,PINK,0.9)
    g=cairo.RadialGradient(44,82,2,50,92,24); g.add_color_stop_rgb(0,*F2); g.add_color_stop_rgb(1,*F)
    def body(cc): ell(cc,50,93,17,19)
    body(c); ink(c,g,lw); hatch(c,body,(0.45,0.40,0.60),0.22,step=2.6,ang=1.1,lw=0.5)
    _pts(c,[(42,78),(45,84),(47,80),(50,87),(53,80),(55,84),(58,78),(50,76)]); fillc(c,F2)
    caps(c,35,82,32,100,4.6); ink(c,F,lw)
    hx,hy=65+math.sin(arm)*19,82+math.cos(arm)*19
    caps(c,65,82,hx,hy,4.6); ink(c,F,lw); ell(c,hx,hy,5.5,5.5); ink(c,F,lw)
    if arm>1.5:   # coussinets visibles quand il fait coucou
        for (dx,dy,r) in ((0,1.5,2.1),(-2.6,-2.0,1.0),(0,-3.2,1.0),(2.6,-2.0,1.0)): ell(c,hx+dx,hy+dy,r,r); fillc(c,PINK)
    # oreilles (dressées, plus hautes si surpris)
    eu=3 if surpr else 0
    for sgn in (-1,1):
        _pts(c,[(50+sgn*28,46),(50+sgn*27,14-eu),(50+sgn*7,33)]); ink(c,F,lw)
        _pts(c,[(50+sgn*24,40),(50+sgn*23.5,22-eu),(50+sgn*13,32)]); fillc(c,PINK)
    g=cairo.RadialGradient(38,40,3,50,55,34); g.add_color_stop_rgb(0,*F2); g.add_color_stop_rgb(1,*F)
    def head(cc):
        cc.move_to(19,52); cc.curve_to(19,30,35,27,50,27); cc.curve_to(65,27,81,30,81,52)
        cc.line_to(84,58); cc.line_to(79,60); cc.line_to(82,66); cc.line_to(74,68); cc.curve_to(66,76,34,76,26,68)
        cc.line_to(18,66); cc.line_to(21,60); cc.line_to(16,58); cc.close_path()
    head(c); ink(c,g,lw)
    for x in (28,72): ell(c,x,62,5.5,3.2); fillc(c,(1,0.55,0.65),0.6)
    for x in (37,63):
        if blink>0.5 or happy:
            c.move_to(x-6,53); c.curve_to(x-3,46,x+3,46,x+6,53); line(c,OUT,2.0); continue
        rg=cairo.RadialGradient(x,51,2,x,51,14); rg.add_color_stop_rgba(0,1,0.85,0.3,0.32); rg.add_color_stop_rgba(1,1,0.85,0.3,0); c.set_source(rg); c.arc(x,51,14,0,7); c.fill()
        s=1.16 if surpr else 1.08
        ell(c,x,51,7.6*s,8.6*s); g=cairo.LinearGradient(0,43,0,60); g.add_color_stop_rgb(0,.95,.62,.08); g.add_color_stop_rgb(1,1,.94,.45); ink(c,g,1.6)
        c.save(); ell(c,x,51,7.6*s,8.6*s); c.clip()
        if surpr: ell(c,x+look[0]*0.4,51.5+look[1]*0.4,5.6,6.4)
        else: ell(c,x+0.5+look[0],52+look[1],3.6,5.8)
        fillc(c,(0.06,0.04,0.09))
        ell(c,x,58.5,6.5*s,3.2); fillc(c,(1,1,0.75),0.35)
        ell(c,x-2.8+look[0]*0.4,47.0,3.0,3.0); fillc(c,WH); ell(c,x+2.8,55.5,1.2,1.2); fillc(c,WH)
        # petite étoile dans l'oeil (magie de Noël)
        c.move_to(x+3,47); c.line_to(x+3.6,48.4); c.line_to(x+5,48.6); c.line_to(x+3.6,49.2); c.line_to(x+3,50.6); c.line_to(x+2.4,49.2); c.line_to(x+1,48.6); c.line_to(x+2.4,48.4); c.close_path(); fillc(c,(1,1,1),0.85)
        if mood in('smug','angry'):
            if mood=='smug': c.rectangle(x-12,38,24,10)
            else:
                d=1 if x<50 else -1; c.move_to(x-12*d,38); c.line_to(x+12*d,38); c.line_to(x+12*d,54); c.line_to(x-12*d,43); c.close_path()
            c.set_source_rgb(0.27,0.24,0.36); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(2); c.stroke()
        c.restore()
    c.move_to(47,58.5); c.line_to(53,58.5); c.line_to(50,62); c.close_path(); fillc(c,PINK)
    if mouth>0.08 or happy or surpr or joy:
        m=max(min(1,mouth),0.55 if happy else (0.8 if surpr else 0))
        if (happy or joy) and mouth<0.08:
            c.move_to(44,63); c.curve_to(46,70,54,70,56,63); c.close_path(); c.set_source_rgb(0.40,0.06,0.18); c.fill_preserve(); line(c,OUT,1.2)
            ell(c,50,67.5,3.2,1.8); fillc(c,(1,0.5,0.65))
        else:
            ell(c,50,65+2.2*m,3.0+1.6*m,0.8+4.0*m); c.set_source_rgb(0.40,0.06,0.18); c.fill_preserve(); c.save(); c.clip()
            ell(c,50,69+3*m,4,2.5+1.5*m); fillc(c,(1,0.5,0.65)); c.restore()
            ell(c,50,65+2.2*m,3.0+1.6*m,0.8+4.0*m); line(c,OUT,1.2)
    else:
        c.move_to(45,63); c.curve_to(46,66,49,66,50,63); c.curve_to(51,66,54,66,55,63); line(c,OUT,1.2)
    for sgn in (-1,1):
        for k in (-1,0,1): c.move_to(50+sgn*16,61+k*2); c.line_to(50+sgn*29,59+k*4)
    c.set_source_rgba(0.9,0.9,1,0.85); c.set_line_width(0.7); c.stroke()
    # noeud papillon
    for sgn in (-1,1):
        c.move_to(50,79); c.curve_to(50+sgn*6,71,50+sgn*14,69,50+sgn*14,73); c.line_to(50+sgn*14,85); c.curve_to(50+sgn*12,89,50+sgn*6,87,50,79); c.close_path()
        gg=cairo.LinearGradient(0,70,0,88); gg.add_color_stop_rgb(0,0.88,0.40,0.50); gg.add_color_stop_rgb(1,0.62,0.22,0.34); ink(c,gg,1.8)
        c.move_to(50+sgn*4,77); c.curve_to(50+sgn*8,75,50+sgn*10,76,50+sgn*11,78); line(c,(0.43,0.24,0.35),0.8)
    ell(c,50,79,3.6,4.2); ink(c,(0.43,0.24,0.35),1.6)
    # bonnet de Noël (penché, une oreille qui passe à travers à gauche)
    def hat(cc):
        cc.move_to(30,33); cc.curve_to(36,10,60,0,78,6); cc.curve_to(90,10,96,20,95,30); cc.curve_to(88,20,80,20,74,30); cc.close_path()
    gg=cairo.LinearGradient(40,0,80,34); gg.add_color_stop_rgb(0,0.86,0.40,0.48); gg.add_color_stop_rgb(1,0.62,0.22,0.34)
    hat(c); ink(c,gg,lw)
    c.move_to(46,12); c.curve_to(56,6,66,5,74,8); line(c,(0.95,0.70,0.72),1.2)   # reflet
    fluffy_band(c,27,33,77,26,4.6)
    c.arc(95,32,6.5,0,7); c.close_path(); ink(c,WH,lw)
    c.arc(93.5,30.5,2.5,0,7); fillc(c,(1,1,1))
    # oreille gauche qui passe devant le bord
    _pts(c,[(22,40),(23,13-eu),(36,30)]); ink(c,F,lw); _pts(c,[(25,36),(25.5,21-eu),(33,30)]); fillc(c,PINK)

def GN(c,x,feet,s,**kw):
    c.save(); c.translate(x-50*s,feet-123*s); c.scale(s,s)
    c.push_group(); gustave_n(c,**kw); P=c.pop_group(); c.set_source(P); c.paint()
    g=cairo.LinearGradient(20,30,85,115); g.add_color_stop_rgba(0,0.91,0.56,0.26,0.20); g.add_color_stop_rgba(0.45,1,1,1,0); g.add_color_stop_rgba(1,0.20,0.15,0.30,0.32)
    c.set_source(g); c.mask(P); c.restore()
