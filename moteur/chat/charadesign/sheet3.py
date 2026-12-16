import cairocffi as cairo, math, random, numpy as np
from horror_cat import *
from sheet import label, sparkle, card, W, H
S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
g=cairo.RadialGradient(W*0.3,H*0.55,50,W*0.5,H*0.5,1300); g.add_color_stop_rgb(0,0.83,0.46,0.27); g.add_color_stop_rgb(0.35,0.59,0.29,0.27); g.add_color_stop_rgb(0.65,0.29,0.17,0.26); g.add_color_stop_rgb(1,0.106,0.094,0.235); c.set_source(g); c.paint()
random.seed(4)
def ostar(x,y,r):
    c.move_to(x,y-r)
    for k in range(1,10): a=-math.pi/2+k*math.pi/5; rr=r if k%2==0 else r*0.45; c.line_to(x+rr*math.cos(a),y+rr*math.sin(a))
    c.close_path(); c.set_source_rgba(1,0.95,0.9,0.85); c.set_line_width(2.5); c.stroke()
for k in range(26): ostar(random.uniform(30,W-30),random.uniform(30,H-30),random.uniform(10,20))
for k in range(40):
    x,y=random.uniform(0,W),random.uniform(0,H); r=random.uniform(6,12); c.move_to(x-r,y); c.line_to(x+r,y); c.move_to(x,y-r); c.line_to(x,y+r); c.set_source_rgba(1,0.95,0.9,0.8); c.set_line_width(2.5); c.stroke()
for k in range(40): sparkle(c,random.uniform(0,W),random.uniform(0,H),random.uniform(5,11),(0.95,0.8,1),random.uniform(0.5,0.9))
label(c,"GUSTAVE",W/2,150,150,(0.98,0.80,0.54),(0.12,0.04,0.18)); label(c,"CHARA DESIGN — MODE HORREUR",W/2,240,60,(1,1,1),(0.12,0.04,0.18))
card(c,80,300,860,1040,(0.106,0.094,0.235),0.40)
# sol : halo de la lanterne
rg=cairo.RadialGradient(560,1240,10,560,1240,330); rg.add_color_stop_rgba(0,0.98,0.80,0.54,0.35); rg.add_color_stop_rgba(1,0.98,0.80,0.54,0); c.save(); c.translate(0,0); c.set_source(rg); c.rectangle(80,900,860,440); c.fill(); c.restore()
c.save(); c.translate(510,1245); c.scale(1,0.16); c.arc(0,0,230,0,7); c.set_source_rgba(0,0,0,0.35); c.fill(); c.restore()
GH(c,510,1245,6.6,arm=2.2,look=(2,-1))
for (x,y,s,c1,c2,fl,f) in ((200,520,2.0,(0.66,0.63,0.71),(0.84,0.61,0.71),1,0),(840,640,1.6,(0.84,0.61,0.71),(0.98,0.80,0.54),-1,1),(250,1000,1.3,(0.56,0.51,0.66),(0.84,0.61,0.71),1,0)):
    c.save(); c.translate(x,y); ghost(c,c1,c2,0.5,s,fl,f); c.restore()
label(c,"POSE PRINCIPALE",510,1320,48,(1,1,1),(0.12,0.04,0.18))
card(c,980,300,540,500,(0.106,0.094,0.235),0.40); label(c,"CHUT…",1250,370,46,(0.98,0.80,0.54),(0.12,0.04,0.18))
GH(c,1250,770,2.8,lantern=False,mood='mysterious',arm=2.9,look=(-1,0))
c.save(); c.translate(1420,560); ghost(c,(0.66,0.63,0.71),(0.84,0.61,0.71),1.0,1.0,-1,1); c.restore()
card(c,980,840,540,500,(0.106,0.094,0.235),0.40); label(c,"IL ENQUÊTE",1250,910,46,(0.98,0.80,0.54),(0.12,0.04,0.18))
GH(c,1250,1310,2.8,mouth=0.4,arm=2.0,look=(3,-2))
label(c,"EXPRESSIONS",W/2,1430,64,(0.98,0.80,0.54),(0.12,0.04,0.18))
ex=[("INQUIET",dict(mood='worried',look=(-3,1))),("A PEUR !",dict(mood='scared')),("MYSTÉRIEUX",dict(mood='mysterious',look=(2,0))),("RACONTE",dict(mouth=0.5,look=(2,0)))]
for k,(n,kw) in enumerate(ex):
    x=230+k*380; card(c,x-170,1470,340,430,(0.106,0.094,0.235),0.40)
    c.save(); c.rectangle(x-170,1470,340,430); c.clip(); GH(c,x,2060,3.9,lantern=False,arm=0.3,**kw); c.restore()
    label(c,n,x,1880,44,(1,1,1),(0.12,0.04,0.18))
# petites notes
label(c,"pupilles rondes + oreilles plaquées + queue gonflée = il a peur",W/2,1960,30,(1,1,1),(0.12,0.04,0.18))
a=np.frombuffer(S.get_data(),np.uint8).reshape(H,W,4).astype(np.int16)
n=np.random.default_rng(1).normal(0,7,(H,W,1)).astype(np.int16); a[...,:3]=np.clip(a[...,:3]+n,0,255)
out=np.ascontiguousarray(a.astype(np.uint8)); cairo.ImageSurface.create_for_data(bytearray(out.tobytes()),cairo.FORMAT_ARGB32,W,H).write_to_png("Gustave chara design Horreur.png")
