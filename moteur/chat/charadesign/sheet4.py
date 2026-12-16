import cairocffi as cairo, math, random, numpy as np
from noel_cat import *
from sheet import label, sparkle, card, W, H
S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.45,0.62,0.98); g.add_color_stop_rgb(0.55,0.98,0.75,0.85); g.add_color_stop_rgb(1,1,0.90,0.75); c.set_source(g); c.paint()
random.seed(9)
for k in range(30):   # bokeh doré
    x,y,r=random.uniform(0,W),random.uniform(0,H),random.uniform(20,60); rg=cairo.RadialGradient(x,y,0,x,y,r); rg.add_color_stop_rgba(0,1,0.9,0.6,0.35); rg.add_color_stop_rgba(1,1,0.9,0.6,0); c.set_source(rg); c.arc(x,y,r,0,7); c.fill()
for k in range(60): sparkle(c,random.uniform(0,W),random.uniform(0,H),random.uniform(6,16),(1,0.85,0.35),random.uniform(0.5,1))
for k in range(50):
    x,y,r=random.uniform(0,W),random.uniform(0,H),random.uniform(4,8); c.arc(x,y,r,0,7); c.set_source_rgba(1,1,1,0.9); c.fill()
label(c,"GUSTAVE",W/2,150,150,(1,0.84,0.22)); label(c,"CHARA DESIGN — NOËL",W/2,240,60)
card(c,80,300,860,1040,(1,1,1),0.45)
c.save(); c.translate(510,1245); c.scale(1,0.16); c.arc(0,0,230,0,7); c.set_source_rgba(0.2,0.25,0.5,0.25); c.fill(); c.restore()
GN(c,510,1245,6.6,arm=2.4,look=(1,0),mood='happy')
for k in range(16):
    a=-2.6+k*0.33; sparkle(c,510+math.cos(a)*390,820+math.sin(a)*400,10+(k%3)*5,(1,0.85,0.35))
label(c,"POSE PRINCIPALE",510,1320,48,(1,1,1))
card(c,980,300,540,500,(1,1,1),0.45); label(c,"COUCOU !",1250,370,46,(1,0.84,0.22))
GN(c,1250,770,2.8,arm=2.6,mouth=0.7,look=(-1,0))
card(c,980,840,540,500,(1,1,1),0.45); label(c,"IL RACONTE",1250,910,46,(1,0.84,0.22))
GN(c,1250,1310,2.8,mouth=0.5,arm=1.8,look=(2,-1))
label(c,"EXPRESSIONS",W/2,1430,64,(1,0.84,0.22))
ex=[("CONTENT",dict(mood='happy')),("SURPRIS",dict(mood='surprised')),("PARLE",dict(mouth=0.6)),("CURIEUX",dict(look=(3,-2)))]
for k,(n,kw) in enumerate(ex):
    x=230+k*380; card(c,x-170,1470,340,430,(1,1,1),0.45)
    c.save(); c.rectangle(x-170,1470,340,430); c.clip(); GN(c,x,1985,3.9,arm=0.3,**kw); c.restore()
    label(c,n,x,1880,44,(1,1,1))
label(c,"pupilles rondes + oreilles dressées = surpris   |   yeux en arc = content",W/2,1960,30)
a=np.frombuffer(S.get_data(),np.uint8).reshape(H,W,4).astype(np.int16)
n=np.random.default_rng(1).normal(0,5,(H,W,1)).astype(np.int16); a[...,:3]=np.clip(a[...,:3]+n,0,255)
out=np.ascontiguousarray(a.astype(np.uint8)); cairo.ImageSurface.create_for_data(bytearray(out.tobytes()),cairo.FORMAT_ARGB32,W,H).write_to_png("Gustave chara design Noel.png")
