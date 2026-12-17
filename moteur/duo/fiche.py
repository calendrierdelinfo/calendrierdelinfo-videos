from decor import *
from noel_cat import _pts
from pimousse import PI
from horror_cat import GH
W,H=1600,2000; S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(S)
g=cairo.LinearGradient(0,0,0,H)
for o,k in ((0,'nuit'),(.4,'violet'),(.72,'mauve'),(1,'rose')): g.add_color_stop_rgb(o,*P[k])
c.set_source(g); c.paint(); r=random.Random(4)
for k in range(30): glow(c,r.uniform(0,W),r.uniform(0,H),r.uniform(40,110),P['or'],.25)
for k in range(60): spark(c,r.uniform(0,W),r.uniform(0,H),r.uniform(8,20),GLD,r.uniform(.4,.9))
def tx(s,x,y,z,col=(1,1,1),o=True):
    c.select_font_face("Lilita One",0,0); c.set_font_size(z); w=c.text_extents(s)[4]; c.move_to(x-w/2,y); c.text_path(s)
    if o: c.set_source_rgb(*P['nuit']); c.set_line_width(z*.2); c.set_line_join(1); c.stroke_preserve()
    c.set_source_rgb(*col); c.fill()
def card(x,y,w,h_): rrect(c,x,y,w,h_,34); c.set_source_rgba(.85,.80,.95,.24); c.fill_preserve(); c.set_source_rgba(1,1,1,.4); c.set_line_width(4); c.stroke()
tx("GUSTAVE & PIMOUSSE",W/2,150,128,GLD)
for x,n,l in ((60,"GUSTAVE",["Très sûr de lui, très miaou.","Il exagère tout, et déteste","qu'on lui coupe la parole."]),(820,"PIMOUSSE",["Curieuse, précise, un peu naïve.","Elle vérifie tout dans son livre","et finit les phrases des autres."])):
    card(x,210,720,1100); tx(n,x+360,315,78,GLD)
    for k,q in enumerate(l): tx(q,x+360,1155+k*54,40)
for x,w in ((420,230),(1180,190)): c.save(); c.translate(x,1060); c.scale(1,.15); c.arc(0,0,w,0,7); c.restore(); c.set_source_rgba(.1,.06,.2,.35); c.fill()
GN(c,410,1060,5.5,mood='joy',arm=2.3,look=(1.5,0),t=.3); PI(c,1180,1060,6.6,mood='happy',wing=.9,t=.2)
ex=[(GN,"FRIMEUR",dict(mood='smug',arm=.3)),(GN,"VEXÉ",dict(mood='angry',mouth=.6,arm=.3)),(GN,"PANIQUÉ",dict(mood='surprised',arm=.3)),(PI,"SCEPTIQUE",dict(mood='doubt')),(PI,"OUPS…",dict(mood='shy')),(PI,"ÉMERVEILLÉE",dict(mood='surprised'))]
for k,(f,n,kw) in enumerate(ex):
    x=60+k*250; card(x,1370,230,400); c.save(); rrect(c,x,1370,230,400,34); c.clip(); f(c,x+115-(8 if f is GN else 0),1775 if f is GN else 1712,2.35 if f is GN else 2.95,t=.5,**kw); c.restore(); tx(n,x+115,1755,32)
tx("LE CALENDRIER DE L'INFO",W/2,1890,60,GLD); S.write_to_png("Gustave et Pimousse - personnages.png")
