# Biscotte : petite souris, lunettes trop grandes, écharpe or, bonnet tricoté. Boîte 100x110, pattes y=106.
from noel_cat import *
from noel_cat import _pts
CRM=(0.985,0.925,0.875); CRM2=(0.94,0.80,0.76); LAV=(0.608,0.510,0.737); LAV2=(0.46,0.37,0.60); ORR=(0.914,0.561,0.263); ORD=(0.72,0.38,0.18)
def livres(c,lw=2.4):
    "sa pile de livres (signature) : 0,0 = sol, dessus à y=-27"
    for (y,w,x,col) in ((0,74,0,(.796,.29,.373)),(-10,64,3,(.46,.37,.60)),(-19,68,-3,ORR)):
        rrect(c,x-w/2,y-10,w,10,2.5); ink(c,col,lw); c.rectangle(x-w/2+5,y-7.6,w-7,5); fillc(c,(1,.95,.88)); c.move_to(x-w/2+8,y-5.1); c.line_to(x+w/2-4,y-5.1); line(c,(.85,.72,.70),.8)
def biscotte(c,t=0.0,mouth=0.0,look=(0,0),mood='calm',wing=0.0,blink=0.0,book=False,lw=2.4,hat=True):
    """Biscotte la souris : oreilles géantes, lunettes énormes, deux dents, salopette. wing 0..1 = bras levés"""
    surpr=mood=='surprised'; happy=mood=='happy'; doubt=mood=='doubt'; shy=mood=='shy'
    FU=(.985,.90,.84); FU2=(.90,.70,.70); EAR=(.97,.55,.62)
    sw=math.sin(t*2.3)
    # queue en tire-bouchon avec un noeud
    def q(cc): cc.move_to(62,96); cc.curve_to(88,104,100,92,95+2*sw,80); cc.curve_to(91+2*sw,70,80+2*sw,76,86+2*sw,84); cc.curve_to(92+2*sw,91,106+3*sw,80,104+4*sw,64)
    q(c); line(c,OUT,7.4); q(c); line(c,EAR,3.2)
    # pieds
    for x in (39,61): ell(c,x,103.5,9.5,4.4); ink(c,EAR,lw)
    # corps + salopette
    def body(cc): cc.move_to(50,66); cc.curve_to(68,66,74,82,72,93); cc.curve_to(71,102,62,102,50,102); cc.curve_to(38,102,29,102,28,93); cc.curve_to(26,82,32,66,50,66); cc.close_path()
    body(c); ink(c,FU,lw); c.save(); body(c); c.clip(); c.rectangle(20,86,60,20); fillc(c,LAV2); rrect(c,38,77,24,20,3); fillc(c,LAV2); c.restore()
    for s in (-1,1): c.move_to(50+s*10,79); c.line_to(50+s*14,69); line(c,LAV2,4); ell(c,50+s*10,80.5,1.9,1.9); fillc(c,GOLD)
    rrect(c,43,85,14,9,2.5); c.set_source_rgb(.36,.28,.50); c.set_line_width(1.3); c.stroke(); body(c); c.set_source_rgb(*OUT); c.set_line_width(lw); c.stroke()
    # oreilles géantes : elles trahissent ses émotions
    ea={'surprised':-.16,'shy':.62,'doubt':.16,'happy':-.04}.get(mood,0)+.035*math.sin(t*2.7)
    for s in (-1,1):
        tw=(.10*max(0,math.sin(t*1.9+s))**8)+(.26 if doubt and s>0 else 0)
        c.save(); c.translate(50+s*22,30); c.scale(s,1); c.rotate(ea+tw)
        ell(c,17,-14,27,28.5,.35); g=cairo.RadialGradient(10,-22,4,17,-14,31); g.add_color_stop_rgb(0,1,.95,.90); g.add_color_stop_rgb(1,*FU2); ink(c,g,lw)
        ell(c,18.5,-12.5,19,20.5,.35); g=cairo.LinearGradient(0,-34,0,10); g.add_color_stop_rgb(0,1,.66,.70); g.add_color_stop_rgb(1,.86,.38,.52); c.set_source(g); c.fill()
        c.move_to(13,-22); c.curve_to(20,-26,29,-20,30,-11); line(c,(1,.80,.82),1.6)
        if s<0: c.save(); c.translate(33,10); c.rotate(.25*math.sin(t*4)); star(c,0,5,11,(.98,.80,.40)); c.restore()   # boucle d'oreille étoile
        c.restore()
    # tête : joues larges, museau
    def head(cc): cc.move_to(50,17); cc.curve_to(72,17,84,32,85,48); cc.curve_to(86,64,68,74,50,74); cc.curve_to(32,74,14,64,15,48); cc.curve_to(16,32,28,17,50,17); cc.close_path()
    g=cairo.RadialGradient(38,32,4,50,48,42); g.add_color_stop_rgb(0,1,.975,.94); g.add_color_stop_rgb(1,*FU); head(c); ink(c,g,lw)
    c.save(); head(c); c.clip(); ell(c,72,38,21,23,.3); fillc(c,(.74,.60,.78)); c.restore(); head(c); c.set_source_rgb(*OUT); c.set_line_width(lw); c.stroke()   # tache lilas autour d'un oeil
    for x in (22.5,77.5): ell(c,x,60,5.6,3.4); fillc(c,(.97,.42,.52),.85 if shy else .6)
    # yeux
    for s,x in ((-1,34),(1,66)):
        if blink>.5 or happy:
            k=-5 if happy else 4; c.move_to(x-7.5,46); c.curve_to(x-3,46+k*1.5,x+3,46+k*1.5,x+7.5,46); line(c,OUT,2.4)
        else:
            rr=9.4 if surpr else 8.6; c.save(); ell(c,x,44,rr,rr*1.1); c.clip()
            g=cairo.LinearGradient(0,34,0,55); g.add_color_stop_rgb(0,.28,.16,.42); g.add_color_stop_rgb(1,.72,.42,.74); c.set_source(g); c.paint(); k=.58 if surpr else 1.
            ell(c,x+look[0],44.5+look[1],5.6*k,6.3*k); fillc(c,(.08,.05,.13)); ell(c,x-3+look[0]*.6,40+look[1]*.4,3.1,3.1); fillc(c,WH); ell(c,x+3.2+look[0]*.4,48.6,1.5,1.5); fillc(c,WH)
            if doubt: c.rectangle(x-12,30,24,11.5 if s<0 else 6.5); fillc(c,FU2)
            c.restore(); ell(c,x,44,rr,rr*1.1); c.set_source_rgb(*OUT); c.set_line_width(1.9); c.stroke()
            if doubt: yy,hw=(41.5,8) if s<0 else (36.5,5.6); c.move_to(x-hw,yy); c.line_to(x+hw,yy); line(c,OUT,2)
    # lunettes énormes, une branche réparée au sparadrap
    sl=.6*math.sin(t*1.3)+(2 if doubt else 0)+(-2 if surpr else 0)
    for x in (33.5,66.5):
        ell(c,x,44.5+sl,14.6,14.6); c.set_source_rgba(1,1,1,.14); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(4.8); c.stroke_preserve(); c.set_source_rgb(*ORR); c.set_line_width(2.6); c.stroke()
        c.move_to(x-9,38.5+sl); c.line_to(x-4.5,34.5+sl); c.set_source_rgba(1,1,1,.85); c.set_line_width(1.7); c.stroke()
    rrect(c,45.5,40.5+sl,9,6,2); ink(c,(1,.93,.80),1.5); c.move_to(49,42+sl); c.line_to(49,45+sl); c.move_to(51.5,42+sl); c.line_to(51.5,45+sl); line(c,(.85,.60,.50),.8)
    if doubt: c.move_to(59,27); c.curve_to(64,22,71,23,75,27); line(c,OUT,2); c.move_to(25,28.5); c.line_to(40,30.5); line(c,OUT,2)
    elif surpr or shy:
        for s in (-1,1): c.move_to(50+s*9,27 if shy else 24); c.curve_to(50+s*13,24 if shy else 20,50+s*20,26 if shy else 21,50+s*23,30 if shy else 25); line(c,OUT,1.9)
    # moustaches
    for s in (-1,1):
        for k in (-1,1): c.move_to(50+s*19,62+k*1.6); c.line_to(50+s*40,61+k*4+sw*.6)
    c.set_source_rgba(.45,.30,.45,.75); c.set_line_width(.9); c.stroke()
    # bouche + deux dents
    m=max(min(1,mouth),.75 if surpr and mouth<.1 else 0,.5 if happy and mouth<.1 else 0)
    if m>.08:
        def mo(cc): cc.move_to(42.5,62.5); cc.curve_to(46,61.5,54,61.5,57.5,62.5); cc.curve_to(57,65+9*m,43,65+9*m,42.5,62.5); cc.close_path()
        mo(c); c.set_source_rgb(.42,.08,.20); c.fill(); c.save(); mo(c); c.clip(); ell(c,50,65.5+6*m,5,3*m+.4); fillc(c,(1,.5,.62)); c.restore(); mo(c); c.set_source_rgb(*OUT); c.set_line_width(1.6); c.stroke()
    else: c.move_to(43,62); c.curve_to(45,65.5,49,65.5,50,62.5); c.curve_to(51,65.5,55,65.5,57,62); line(c,OUT,1.6)
    for s in (-1,1): rrect(c,50-(3.7 if s<0 else 0),62.3,3.7,5.2,1); ink(c,WH,1.1)
    ell(c,50,57.6,4.6,3.5); ink(c,EAR,1.7); ell(c,48.6,56.6,1.3,.9); fillc(c,WH,.9)
    # écharpe courte
    def sc(cc): cc.move_to(31,70.5); cc.curve_to(40,77,60,77,69,70.5); cc.line_to(71,76); cc.curve_to(60,84,40,84,29,76); cc.close_path()
    g=cairo.LinearGradient(0,70,0,84); g.add_color_stop_rgb(0,.89,.40,.49); g.add_color_stop_rgb(1,.68,.25,.36); sc(c); ink(c,g,lw)
    _pts(c,[(59,79),(67,77),(72+2*sw,91),(63+2*sw,93)]); ink(c,g,lw); c.move_to(62.5+sw,86); c.line_to(69.5+sw,84); line(c,(.98,.82,.62),1.6)
    if book:
        c.save(); c.translate(50,90); c.rotate(.03*math.sin(t*3))
        for s in (-1,1): _pts(c,[(0,-9),(s*21,-13),(s*21,6),(0,10)]); ink(c,(.46,.37,.60),lw); _pts(c,[(0,-9),(s*18.5,-14),(s*18.5,3),(0,7.5)]); ink(c,(1,.96,.90),1.4)
        spark_(c,-10,-3,5); c.restore()
    # bras
    for s in (-1,1):
        if book: x0,y0,x1,y1=50+s*21,80,50+s*21,92
        else:
            a=.25+1.95*wing+(.14*math.sin(t*20) if wing>.6 else 0); x0,y0=50+s*20,80; x1,y1=x0+s*math.sin(a)*19,y0+math.cos(a)*19
        caps(c,x0,y0,x1,y1,4.3); ink(c,FU,lw); ell(c,x1,y1,5,5); ink(c,EAR,lw)
    if hat=='bougie':   # version HORREUR : un bougeoir sur la tête (lueur chaude)
        c.save(); c.translate(50,17); c.rotate(-.08); fl=1.2*math.sin(t*9)
        rg=cairo.RadialGradient(0,-30,1,0,-30,44); rg.add_color_stop_rgba(0,.98,.80,.54,.7); rg.add_color_stop_rgba(1,.83,.46,.27,0); c.set_source(rg); c.arc(0,-30,44,0,7); c.fill()
        rrect(c,-6,-20,12,20,2.5); ink(c,(.98,.93,.86),lw); _pts(c,[(-6,-18),(6,-18),(5,-11),(2,-14),(-1,-9),(-4,-14)]); fillc(c,WH)
        c.move_to(0,-42+fl*.4); c.curve_to(8+fl,-32,6,-22,0,-22); c.curve_to(-6,-22,-7+fl,-31,0,-42+fl*.4); c.close_path(); ink(c,ORR,1.8); ell(c,0,-27,2.4,4); fillc(c,(1,.95,.75))
        ell(c,0,1,19,5); ink(c,LAV2,lw); c.restore()
    elif hat:
        c.save(); c.translate(50,19); c.rotate(-.12); c.move_to(-17,1); c.curve_to(-17,-19,17,-19,17,1); c.close_path(); ink(c,ORR,lw)
        for x in (-8,0,8): c.move_to(x,-1); c.curve_to(x*.95,-8,x*.6,-12,x*.4,-14); line(c,ORD,1.4)
        rrect(c,-20,-3,40,8,4); ink(c,(.98,.86,.70),lw)
        for x in range(-15,16,6): c.move_to(x,-.8); c.line_to(x,2.8); line(c,(.90,.66,.44),1.2)
        ell(c,1.2*math.sin(t*3),-17,6,6); ink(c,(.98,.86,.70),lw); c.restore()
def spark_(c,x,y,r):
    c.move_to(x,y-r)
    for k in range(1,9): a=-math.pi/2+k*math.pi/4; rr=r if k%2==0 else r*.3; c.line_to(x+rr*math.cos(a),y+rr*math.sin(a))
    c.close_path(); fillc(c,ORR)
def BI(c,x,feet,s,pile=True,**kw):
    c.save(); c.translate(x,feet); c.scale(s*.88,s*.88)
    c.push_group()
    if pile: livres(c); c.translate(0,-26)
    c.translate(-50,-107); biscotte(c,**kw); P=c.pop_group(); c.set_source(P); c.paint()
    g=cairo.LinearGradient(-35,-100,40,0); g.add_color_stop_rgba(0,1,.85,.6,.16); g.add_color_stop_rgba(.45,1,1,1,0); g.add_color_stop_rgba(1,.20,.12,.34,.26); c.set_source(g); c.mask(P); c.restore()
if __name__=="__main__":
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,1900,1350); c=cairo.Context(S); c.set_source_rgb(.62,.55,.75); c.paint()
    GN(c,300,640,4.6,mood='smug',arm=2.3,t=.3); BI(c,760,640,4.3,t=.3)
    for k,kw in enumerate([dict(mood='happy',wing=1,pile=False),dict(mood='surprised',wing=.7),dict(mood='doubt'),dict(mood='shy'),dict(book=True,look=(0,3),mouth=.5),dict(mouth=.9,look=(-2,0))]):
        BI(c,[1210,1650,230,700,1170,1640][k],[640,640,1300,1300,1300,1300][k],4.2,t=k*.4,**kw)
    S.write_to_png("b.png")
