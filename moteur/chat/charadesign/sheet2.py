import cairocffi as cairo, math, random
from art2 import *
from sheet import label, sparkle, card, W, H
from palette import HORREUR as _HP
PURP=(0.36,0.26,0.47); PURP2=_HP['violet']; PURP3=_HP['prune']; TRIM=_HP['flamme']; MAG=_HP['rose']
def jitter_stroke(c,path,col,lw,n=2,amp=0.5,seed=0):
    r=random.Random(seed)
    for k in range(n):
        c.save(); c.translate(r.uniform(-amp,amp),r.uniform(-amp,amp)); path(c); c.restore()
        c.set_source_rgba(*col,0.85); c.set_line_width(lw*r.uniform(0.8,1.1)); c.set_line_join(1); c.set_line_cap(1); c.stroke()
def hatch(c,path,col,alpha=0.25,step=2.2,ang=0.9,lw=0.5):
    c.save(); path(c); c.clip(); c.set_source_rgba(*col,alpha); c.set_line_width(lw)
    for i in [ -80+k*step for k in range(int(260/step)) ]:
        c.move_to(i,-20); c.line_to(i+math.cos(ang)*200,-20+math.sin(ang)*200)
    c.stroke(); c.restore()
def filled(c,path,fill,lw=2.2,seed=0):
    path(c); c.set_source(fill) if isinstance(fill,cairo.Pattern) else c.set_source_rgb(*fill); c.fill()
    jitter_stroke(c,path,OUT,lw,2,0.45,seed)

def witch_hat(c,t=0.0):
    sw=2*math.sin(t*1.5)
    def cone(cc):
        cc.move_to(26,30); cc.curve_to(30,6,44,-10,58,-22); cc.curve_to(66,-28,76,-30,84+sw,-22); cc.curve_to(80,-20,70,-18,66,-12); cc.curve_to(62,0,68,18,76,30); cc.close_path()
    g=cairo.LinearGradient(30,-25,70,30); g.add_color_stop_rgb(0,*PURP2); g.add_color_stop_rgb(1,*PURP)
    filled(c,cone,g,2.2,1); hatch(c,cone,PURP3,0.35)
    # bande
    def band(cc): cc.move_to(27,24); cc.curve_to(40,28,62,28,75,24); cc.line_to(76,30); cc.curve_to(62,34,40,34,26,30); cc.close_path()
    filled(c,band,(0.62,0.48,0.80),1.6,2)
    # pièce cousue
    def patch(cc): cc.move_to(54,0); cc.line_to(63,-3); cc.line_to(65,7); cc.line_to(56,9); cc.close_path()
    filled(c,patch,(0.85,0.70,0.80),1.4,3)
    for k in range(3): c.move_to(55+k*3,-1+k*0.6); c.line_to(56+k*3,1+k*0.6)
    c.set_source_rgb(*OUT); c.set_line_width(0.6); c.stroke()
def brim(c):
    def b(cc):
        cc.save(); cc.translate(50,31); cc.rotate(-0.12); cc.scale(47,9); cc.arc(0,0,1,0,7); cc.restore(); cc.close_path()
    g=cairo.LinearGradient(0,22,0,40); g.add_color_stop_rgb(0,*PURP2); g.add_color_stop_rgb(1,*PURP3)
    filled(c,b,g,2.2,4); hatch(c,b,PURP3,0.3,ang=0.2)
def mantle(c):
    # petite capeline sur les épaules seulement (pas de gros ventre), sans noeud
    def m(cc):
        cc.move_to(30,76); cc.curve_to(40,72,60,72,70,76); cc.curve_to(76,82,78,88,77,92)
        for k in range(5): cc.line_to(77-k*5.4-2.7,96 if k%2==0 else 91); cc.line_to(77-(k+1)*5.4,92)
        cc.curve_to(22,88,24,82,30,76); cc.close_path()
    g=cairo.LinearGradient(0,72,0,96); g.add_color_stop_rgb(0,*PURP2); g.add_color_stop_rgb(1,*PURP)
    filled(c,m,g,2.0,5); hatch(c,m,PURP3,0.3,ang=1.2)
    def tr(cc): cc.move_to(29,77); cc.curve_to(40,73,60,73,71,77); cc.line_to(70,81); cc.curve_to(60,77,40,77,30,81); cc.close_path()
    filled(c,tr,TRIM,1.3,6)
    c.set_source_rgba(0.75,0.55,0.55,0.8); c.set_line_width(0.7)
    for k in range(12): x=31+k*3.3; c.move_to(x,77.5-math.sin((x-29)/42*math.pi)*2.5); c.line_to(x+1,80.5-math.sin((x-29)/42*math.pi)*2.5)
    c.stroke()
def lantern2(c,t=0.0):
    rg=cairo.RadialGradient(0,0,2,0,0,55); rg.add_color_stop_rgba(0,0.98,0.80,0.54,0.75); rg.add_color_stop_rgba(1,0.83,0.46,0.27,0); c.set_source(rg); c.arc(0,0,55,0,7); c.fill()
    c.arc(0,-19,6,math.pi,0); c.set_source_rgb(*OUT); c.set_line_width(1.8); c.stroke()
    rrect(c,-10,-15,20,5,2); ink(c,(0.29,0.17,0.26),1.6)
    rrect(c,-8,-10,16,21,4); ink(c,(0.98,0.80,0.54),1.6)
    for x in (-3,3): c.move_to(x,-10); c.line_to(x,11)
    c.set_source_rgb(*OUT); c.set_line_width(1.2); c.stroke()
    ell(c,0,2,3,4.5); fillc(c,(1,0.97,0.85)); ell(c,0,3,1.6,2.6); fillc(c,(0.83,0.46,0.27))
    rrect(c,-10,11,20,5,2); ink(c,(0.29,0.17,0.26),1.6)
def ghost(c,c1,c2,t=0.0,s=1.0,flip=1,face=0):
    c.save(); c.scale(s*flip,s)
    w=lambda k: 6*math.sin(t*3+k)
    def g(cc):
        cc.move_to(-22,0); cc.curve_to(-24,-34,24,-34,22,0)
        cc.curve_to(24,18,30+w(0),30,48+w(1),36); cc.curve_to(36+w(2),44,18,40,8,32)
        cc.curve_to(0,44,-14,36,-12,26); cc.curve_to(-22,22,-22,12,-22,0); cc.close_path()
    gr=cairo.LinearGradient(-20,-30,40,40); gr.add_color_stop_rgba(0,*c1,0.92); gr.add_color_stop_rgba(1,*c2,0.75)
    g(c); c.set_source(gr); c.fill()
    for k in range(2):
        c.save(); c.translate(random.uniform(-0.5,0.5),random.uniform(-0.5,0.5)); g(c); c.restore(); c.set_source_rgba(*MAG,0.9); c.set_line_width(2.4); c.stroke()
    c.save(); c.scale(flip,1)
    ell(c,-8,-8,4,6); fillc(c,(0.25,0.10,0.35)); ell(c,8,-8,4,6); fillc(c,(0.25,0.10,0.35))
    ell(c,-9,-10,1.4,1.4); fillc(c,(1,1,1)); ell(c,7,-10,1.4,1.4); fillc(c,(1,1,1))
    if face==0: ell(c,0,4,3.5,4); fillc(c,(0.25,0.10,0.35))
    else: c.move_to(-5,3); c.curve_to(-2,7,2,7,5,3); c.set_source_rgb(0.25,0.10,0.35); c.set_line_width(2); c.stroke()
    for x in (-14,14): ell(c,x,2,4,2.3); fillc(c,(1,0.55,0.75),0.6)
    c.restore(); c.restore()
def witchcat(c,t=0.0,lant=True,**kw):
    cat(c,hat=False,belly=False,bow=False,slim=0.85,eyes='yellow',t=t,**kw)
    witch_hat(c,t); brim(c)
    c.move_to(76,40); c.line_to(76,12); c.line_to(60,30); c.close_path(); ink(c,FUR,2.4)   # oreille qui passe à travers le bord
    c.move_to(73,36); c.line_to(73,20); c.line_to(64,30); c.close_path(); fillc(c,PINK)
    if lant:
        arm=kw.get('arm',0.3); hx,hy=66+math.sin(arm)*20,82+math.cos(arm)*20
        c.save(); c.translate(hx,hy+21); lantern2(c,t); c.restore()
def wcat(c,x,y,s,**kw):
    c.save(); c.translate(x-50*s,y-123*s); c.scale(s,s); shaded(c,lambda cc: witchcat(cc,**kw),bbox=(10,-30,95,125),dark=0.30); c.restore()

def sheet():
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
    g=cairo.RadialGradient(W*0.3,H*0.55,50,W*0.5,H*0.5,1300); g.add_color_stop_rgb(0,0.72,0.32,0.45); g.add_color_stop_rgb(0.5,0.38,0.14,0.42); g.add_color_stop_rgb(1,0.16,0.07,0.26); c.set_source(g); c.paint()
    random.seed(4)
    def ostar(x,y,r):
        c.move_to(x,y-r)
        for k in range(1,10): a=-math.pi/2+k*math.pi/5; rr=r if k%2==0 else r*0.45; c.line_to(x+rr*math.cos(a),y+rr*math.sin(a))
        c.close_path(); c.set_source_rgba(1,0.95,0.9,0.85); c.set_line_width(2.5); c.stroke()
    for k in range(26): ostar(random.uniform(30,W-30),random.uniform(30,H-30),random.uniform(10,20))
    for k in range(40):
        x,y=random.uniform(0,W),random.uniform(0,H); r=random.uniform(6,12); c.move_to(x-r,y); c.line_to(x+r,y); c.move_to(x,y-r); c.line_to(x,y+r); c.set_source_rgba(1,0.95,0.9,0.8); c.set_line_width(2.5); c.stroke()
    for k in range(40): sparkle(c,random.uniform(0,W),random.uniform(0,H),random.uniform(5,11),(0.95,0.8,1),random.uniform(0.5,0.9))
    label(c,"GUSTAVE",W/2,150,150,(0.95,0.75,1),(0.12,0.04,0.18)); label(c,"CHARA DESIGN — MODE HORREUR",W/2,240,60,(1,1,1),(0.12,0.04,0.18))
    card(c,80,300,860,1040,(0.25,0.10,0.35),0.35)
    # planches de bois
    c.save(); c.translate(510,1235)
    for k,(dx,dy,w) in enumerate(((-260,0,220),(-40,8,240),(190,-4,160),(-150,40,230),(80,44,210))):
        rrect(c,dx-w/2,dy,w,30,6); filled(c,lambda cc,dx=dx,dy=dy,w=w: rrect(cc,dx-w/2,dy,w,30,6),(0.45,0.30,0.32),2.5,k)
    c.restore()
    wcat(c,510,1240,6.4,arm=2.2,look=(2,-1))
    for (x,y,s,c1,c2,fl,f) in ((200,520,2.0,(0.55,0.65,1),(0.80,0.45,1),1,0),(820,700,1.7,(1,0.70,0.80),(1,0.80,0.65),-1,1),(760,960,1.4,(1,0.75,0.85),(1,0.85,0.70),-1,0)):
        c.save(); c.translate(x,y); ghost(c,c1,c2,0.5,s,fl,f); c.restore()
    label(c,"POSE PRINCIPALE",510,1320,48,(1,1,1),(0.12,0.04,0.18))
    card(c,980,300,540,500,(0.25,0.10,0.35),0.35); label(c,"CHUT…",1250,370,46,(0.95,0.75,1),(0.12,0.04,0.18))
    wcat(c,1250,770,2.7,lant=False,mouth=0.0,arm=2.9,look=(-2,0))
    c.save(); c.translate(1420,560); ghost(c,(0.55,0.65,1),(0.80,0.45,1),1.0,1.0,-1,1); c.restore()
    card(c,980,840,540,500,(0.25,0.10,0.35),0.35); label(c,"IL ENQUÊTE",1250,910,46,(0.95,0.75,1),(0.12,0.04,0.18))
    wcat(c,1250,1310,2.7,mouth=0.4,arm=2.0,look=(3,-2))
    label(c,"EXPRESSIONS",W/2,1430,64,(0.95,0.75,1),(0.12,0.04,0.18))
    ex=[("INQUIET",dict(look=(-3,0),arm=0.3)),("A PEUR !",dict(surprised=1.0,mouth=1.0,arm=0.3)),("MYSTÉRIEUX",dict(blink=1.0,arm=0.3)),("RACONTE",dict(mouth=0.5,arm=0.3,look=(2,0)))]
    for k,(n,kw) in enumerate(ex):
        x=230+k*380; card(c,x-170,1470,340,430,(0.25,0.10,0.35),0.35)
        c.save(); c.rectangle(x-170,1470,340,430); c.clip(); wcat(c,x,2020,3.8,lant=False,**kw); c.restore()
        label(c,n,x,1880,44,(1,1,1),(0.12,0.04,0.18))
    # grain papier
    import numpy as np
    a=np.frombuffer(S.get_data(),np.uint8).reshape(H,W,4).astype(np.int16)
    n=np.random.default_rng(1).normal(0,7,(H,W,1)).astype(np.int16); a[...,:3]=np.clip(a[...,:3]+n,0,255)
    out=np.ascontiguousarray(a.astype(np.uint8)); S2=cairo.ImageSurface.create_for_data(bytearray(out.tobytes()),cairo.FORMAT_ARGB32,W,H)
    S2.write_to_png("Gustave chara design Horreur.png")
sheet()
