# Gustave version HORREUR (chat sorcier) — chapeau + lanterne, yeux jaunes, humeurs.
import cairocffi as cairo, math, random
from art2 import *
from sorcier_outils import witch_hat, brim, lantern2, ghost, jitter_stroke, hatch, filled, PURP, PURP2, PURP3, MAG
F=(0.12,0.11,0.17); F2=(0.24,0.22,0.32); LIL=(0.98,0.80,0.54)
def _pts(c,pts): c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
def gustave_h(c,t=0.0,mouth=0.0,look=(0,0),mood='calm',arm=0.3,blink=0.0,lantern=True):
    lw=2.4; scared=mood=='scared'; flat=1.0 if scared else (0.35 if mood=='worried' else 0.0)
    # --- queue (gonflée quand il a peur)
    sw=3*math.sin(t*2.2); puff=1.0 if scared else 0.0
    if puff>0:
        r=random.Random(3); pts=[]
        for k in range(26):
            u=k/25; x=62+(92-62)*u*(1-u)*4*0.6+u*14; y=100-u*50
            x=62+30*math.sin(u*2.2)+sw*u; y=102-u*52
            pts.append((x,y))
        for (x,y) in pts:
            c.arc(x,y,8.5,0,7); c.close_path()
        c.set_source_rgb(*OUT); c.set_line_width(lw*2); c.stroke()
        for (x,y) in pts:
            c.arc(x,y,8.5,0,7); c.close_path()
        c.set_source_rgb(*F); c.fill()
        for (x,y) in pts[::2]:
            for a in (0.4,2.2,4.0):
                c.move_to(x+7*math.cos(a+r.random()),y+7*math.sin(a+r.random())); c.line_to(x+11*math.cos(a),y+11*math.sin(a))
        c.set_source_rgb(*F); c.set_line_width(2); c.stroke()
    else:
        c.move_to(62,104); c.curve_to(92,104,92+sw,70,80+sw,58); c.curve_to(76+sw,54,70+sw,56,72+sw,61); c.curve_to(84,74,84,96,60,96); c.close_path(); ink(c,F,lw)
    # --- pattes, corps fin
    for x in (43,57): caps(c,x,100,x,116,6); ink(c,F,lw)
    for x in (42,58): ell(c,x,119,7.5,4.3); ink(c,F,lw)
    g=cairo.RadialGradient(44,82,2,50,92,24); g.add_color_stop_rgb(0,*F2); g.add_color_stop_rgb(1,*F)
    def body(cc): ell(cc,50,93,16,19)
    body(c); ink(c,g,lw); hatch(c,body,(0.45,0.40,0.60),0.25,step=2.6,ang=1.1,lw=0.5)
    # touffe de poils sur le torse
    _pts(c,[(42,78),(45,84),(47,80),(50,87),(53,80),(55,84),(58,78),(50,76)]); fillc(c,F2)
    caps(c,35,82,32,100,4.6); ink(c,F,lw)
    hx,hy=65+math.sin(arm)*19,82+math.cos(arm)*19
    caps(c,65,82,hx,hy,4.6); ink(c,F,lw); ell(c,hx,hy,5.5,5.5); ink(c,F,lw)
    # --- tête + touffes de joues
    g=cairo.RadialGradient(38,40,3,50,55,34); g.add_color_stop_rgb(0,*F2); g.add_color_stop_rgb(1,*F)
    def head(cc):
        cc.move_to(19,52); cc.curve_to(19,30,35,27,50,27); cc.curve_to(65,27,81,30,81,52)
        cc.line_to(84,58); cc.line_to(79,60); cc.line_to(82,66); cc.line_to(74,68); cc.curve_to(66,76,34,76,26,68)
        cc.line_to(18,66); cc.line_to(21,60); cc.line_to(16,58); cc.close_path()
    head(c); ink(c,g,lw)
    for x in (28,72): ell(c,x,62,5,3); fillc(c,(1,0.55,0.75),0.55)
    # --- yeux jaunes
    for x in (37,63):
        if blink>0.5:
            c.move_to(x-6,51); c.curve_to(x-3,55,x+3,55,x+6,51); line(c,OUT,1.8); continue
        rg=cairo.RadialGradient(x,51,2,x,51,14); rg.add_color_stop_rgba(0,1,0.85,0.3,0.35); rg.add_color_stop_rgba(1,1,0.85,0.3,0); c.set_source(rg); c.arc(x,51,14,0,7); c.fill()
        s=1.1 if scared else 1.0
        ell(c,x,51,7.6*s,8.6*s); g=cairo.LinearGradient(0,43,0,60); g.add_color_stop_rgb(0,.95,.62,.08); g.add_color_stop_rgb(1,1,.94,.45); ink(c,g,1.6)
        c.save(); ell(c,x,51,7.6*s,8.6*s); c.clip()
        if scared: ell(c,x+look[0]*0.4,51.5+look[1]*0.4,6.0,6.8)
        elif mood=='mysterious': ell(c,x+look[0],52+look[1],1.6,6.4)
        else: ell(c,x+0.5+look[0],52+look[1],2.6,6.4)
        fillc(c,(0.06,0.04,0.09))
        ell(c,x-2.6+look[0]*0.4,47.2,2.5,2.5); fillc(c,WH); ell(c,x+2.8,55.5,1.2,1.2); fillc(c,WH)
        if mood=='mysterious':   # paupières mi-closes
            c.rectangle(x-10,38,20,13.5); fillc(c,F); c.move_to(x-8,51.5); c.line_to(x+8,50.5); line(c,OUT,1.8)
        c.restore()
    if mood=='worried':
        for sgn in (-1,1):
            x=50+sgn*13; c.move_to(x-sgn*5,40); c.line_to(x+sgn*3,37.5); line(c,LIL,1.6)
    # --- nez + bouche
    c.move_to(47,58.5); c.line_to(53,58.5); c.line_to(50,62); c.close_path(); fillc(c,PINK)
    if mouth>0.08 or scared:
        m=max(min(1,mouth),0.7 if scared else 0)
        ell(c,50,65+2.2*m,3.0+1.6*m,0.8+4.0*m); c.set_source_rgb(0.40,0.06,0.18); c.fill_preserve(); c.save(); c.clip()
        ell(c,50,69+3*m,4,2.5+1.5*m); fillc(c,(1,0.5,0.65)); c.restore()
        ell(c,50,65+2.2*m,3.0+1.6*m,0.8+4.0*m); line(c,OUT,1.2)
        if scared:  # petits crocs
            for sgn in (-1,1): _pts(c,[(50+sgn*2.5,62.3),(50+sgn*1.6,64.6),(50+sgn*0.9,62.3)]); fillc(c,WH)
    elif mood=='mysterious':
        c.move_to(45,64); c.curve_to(48,65.5,52,65.5,56,62.5); line(c,OUT,1.2)
    else:
        c.move_to(45,63); c.curve_to(46,66,49,66,50,63); c.curve_to(51,66,54,66,55,63); line(c,OUT,1.2)
    for sgn in (-1,1):
        for k in (-1,0,1):
            c.move_to(50+sgn*16,61+k*2); c.line_to(50+sgn*29,59+k*4+(4 if scared else 0))
    c.set_source_rgba(*LIL,0.85); c.set_line_width(0.7); c.stroke()
    # --- chapeau + oreilles qui passent à travers le bord
    witch_hat(c,t); brim(c)
    for sgn in (-1,1):
        bx=50+sgn*28; tipx=50+sgn*(30+16*flat); tipy=10+18*flat
        _pts(c,[(bx-sgn*1,35),(tipx,tipy),(bx-sgn*14,29)]); ink(c,F,2.2)
        _pts(c,[(bx-sgn*3,32),(tipx-sgn*2.5,tipy+5),(bx-sgn*11,29)]); fillc(c,PINK)
    if lantern:
        c.save(); c.translate(hx,hy+21); lantern2(c,t); c.restore()

def GH(c,x,feet,s,**kw):
    c.save(); c.translate(x-50*s,feet-123*s); c.scale(s,s)
    def d(cc): gustave_h(cc,**kw)
    c.push_group(); d(c); P=c.pop_group(); c.set_source(P); c.paint()
    g=cairo.LinearGradient(80,40,20,110); g.add_color_stop_rgba(0,0.98,0.66,0.40,0.22); g.add_color_stop_rgba(0.4,1,1,1,0); g.add_color_stop_rgba(1,0.06,0.05,0.20,0.38)
    c.set_source(g); c.mask(P)
    c.restore()
