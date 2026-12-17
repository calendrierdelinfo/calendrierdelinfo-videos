# Décors et accessoires du duo (palette NOEL)
from biscotte import *
from noel_cat import _pts
from palette import NOEL as P,h
W,H=1080,1920
GLD=(.98,.80,.54)
def lerp(a,b,u): return a+(b-a)*u
def cl(x): return max(0.,min(1.,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return 3*x*x-2*x*x*x
def back(x,s=1.9): x=cl(x)-1; return x*x*((s+1)*x+s)+1
def glow(c,x,y,r,col,a):
    rg=cairo.RadialGradient(x,y,0,x,y,r); rg.add_color_stop_rgba(0,*col,a); rg.add_color_stop_rgba(.5,*col,a*.35); rg.add_color_stop_rgba(1,*col,0); c.set_source(rg); c.arc(x,y,r,0,7); c.fill()
def spark(c,x,y,r,col=GLD,a=1.):
    c.move_to(x,y-r)
    for k in range(1,9):
        an=-math.pi/2+k*math.pi/4; rr=r if k%2==0 else r*.22; c.line_to(x+rr*math.cos(an),y+rr*math.sin(an))
    c.close_path(); c.set_source_rgba(*col,a); c.fill()
def sky(c,stops=None):
    g=cairo.LinearGradient(0,0,0,1250)
    for o,k in stops or ((0,'nuit'),(.45,'violet'),(.78,'mauve'),(1,'rose')): g.add_color_stop_rgb(o,*P[k])
    c.set_source(g); c.paint()
    r=random.Random(5)
    for k in range(110): c.arc(r.uniform(0,W),r.uniform(0,900),r.uniform(1.2,3.6),0,7); c.set_source_rgba(1,.95,.9,r.uniform(.3,.9)); c.fill()
def aurora(c):
    r=random.Random(2)
    for (y0,col,a) in ((470,P['lavande'],.20),(380,P['rose'],.16),(560,P['or'],.10)):
        for k in range(90):
            x=-60+k*13.5; y=y0+70*math.sin(k*.11+y0)+26*math.sin(k*.31); hh=250+70*math.sin(k*.23+1)
            g=cairo.LinearGradient(0,y-hh,0,y); g.add_color_stop_rgba(0,*col,0); g.add_color_stop_rgba(.8,*col,a); g.add_color_stop_rgba(1,*col,0); c.set_source(g); c.rectangle(x,y-hh,14.2,hh); c.fill()
def hills(c,y,amp,seed,c1,c2):
    f=lambda x:y+amp*math.sin(x*.0052+seed)+amp*.45*math.sin(x*.013+seed*2)
    c.move_to(-60,H+60); [c.line_to(x,f(x)) for x in range(-60,W+80,12)]; c.line_to(W+60,H+60); c.close_path()
    g=cairo.LinearGradient(0,y-amp,0,y+420); g.add_color_stop_rgb(0,*c1); g.add_color_stop_rgb(1,*c2); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*OUT,.55); c.set_line_width(4); c.stroke()
def peaks(c,y):
    for (x,w,hh,co) in ((120,330,330,'violet'),(930,400,390,'violet'),(520,420,270,'mauve')):
        c.move_to(x-w,y); c.line_to(x-w*.45,y-hh*.55); c.line_to(x-w*.3,y-hh*.5); c.line_to(x,y-hh); c.line_to(x+w*.35,y-hh*.48); c.line_to(x+w*.5,y-hh*.52); c.line_to(x+w,y); c.close_path(); g=cairo.LinearGradient(0,y-hh,0,y); g.add_color_stop_rgb(0,*P[co]); g.add_color_stop_rgb(1,*P['nuit']); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*OUT,.6); c.set_line_width(4); c.stroke()
        c.move_to(x-w*.2,y-hh*.67); c.line_to(x,y-hh); c.line_to(x+w*.23,y-hh*.66); c.line_to(x+w*.1,y-hh*.72); c.line_to(x+.02*w,y-hh*.6); c.line_to(x-w*.08,y-hh*.73); c.close_path(); fillc(c,(.93,.90,.97))
def fir(c,x,y,s,col=None):
    c.save(); c.translate(x,y); c.scale(s,s); rrect(c,-9,-22,18,26,3); ink(c,P['prune'],4)
    for k in range(3):
        w=78-k*17; yy=-18-k*52; _pts(c,[(-w,yy),(-w*.5,yy-8),(0,yy-92),(w*.5,yy-8),(w,yy)]); ink(c,col or (.31,.25,.46),4)
        _pts(c,[(-w*.42,yy-43),(0,yy-92),(w*.42,yy-43),(w*.18,yy-52),(0,yy-40),(-w*.2,yy-53)]); fillc(c,(.93,.90,.97))
    c.restore()
def home(c,x,y,s,col,lit=True):
    "maison islandaise : toit d'herbe enneigé"
    c.save(); c.translate(x,y); c.scale(s,s)
    rrect(c,56,-268,34,70,4); ink(c,P['gris'],5)
    _pts(c,[(-110,0),(-110,-130),(0,-240),(110,-130),(110,0)]); ink(c,col,6)
    for k in range(-4,5): c.move_to(k*24,0); c.line_to(k*24,-125 if abs(k)>2 else -190)
    c.set_source_rgba(*OUT,.16); c.set_line_width(3); c.stroke()
    c.move_to(-140,-108); c.line_to(0,-254); c.line_to(140,-108); c.curve_to(132,-88,118,-92,108,-112); c.line_to(0,-218); c.line_to(-108,-112); c.curve_to(-118,-92,-132,-88,-140,-108); c.close_path(); ink(c,(.96,.94,.99),5)
    if lit: glow(c,-52,-72,120,P['or'],.5)
    rrect(c,-84,-102,62,58,6); ink(c,GLD if lit else P['violet'],5); c.move_to(-53,-102); c.line_to(-53,-44); c.move_to(-84,-73); c.line_to(-22,-73); line(c,OUT,4)
    rrect(c,14,-96,58,96,8); ink(c,P['prune'],5); ell(c,60,-46,4,4); fillc(c,GLD); ell(c,43,-72,14,14); c.set_source_rgb(.45,.40,.62); c.set_line_width(7); c.stroke(); ell(c,43,-58,4,4); fillc(c,P['rouge'])
    c.restore()
def gift(c,x,y,s,a,b):
    c.save(); c.translate(x,y); c.scale(s,s); rrect(c,-50,-74,100,74,6); ink(c,a,5); c.rectangle(-9,-74,18,74); fillc(c,b); rrect(c,-56,-92,112,24,5); ink(c,a,5); c.rectangle(-9,-92,18,24); fillc(c,b)
    for q in (-1,1): ell(c,q*19,-106,20,11,q*-.4); ink(c,b,4)
    c.restore()
def sock(c,s=1.,t=0.,ugly=True):
    c.save(); c.scale(s,s)
    def p(cc): cc.move_to(-34,-110); cc.line_to(34,-110); cc.line_to(36,10); cc.curve_to(40,30,72,30,90,42); cc.curve_to(112,60,100,92,70,92); cc.line_to(0,92); cc.curve_to(-34,92,-42,60,-38,20); cc.close_path()
    p(c); ink(c,P['or'],6); c.save(); p(c); c.clip()
    for k in range(5): c.rectangle(-60,-70+k*34,200,15); fillc(c,(P['rouge'],P['lavande'])[k%2])
    ell(c,96,66,32,34); fillc(c,P['rouge']); ell(c,-34,70,28,30); fillc(c,P['lavande']); c.restore()
    if ugly:
        for (x,y) in ((-2,-30),(4,32)): star(c,x,y,17,(1,.95,.85),t)
    p(c); c.set_source_rgb(*OUT); c.set_line_width(6); c.stroke()
    rrect(c,-44,-132,88,32,12); ink(c,(1,.95,.90),6)
    c.restore()
def yule(c,t=0.,look=(0,0),mouth=0.,scared=0.,paws=True,smile=0.):
    """Le Chat de Noël : énorme chat hirsute, centre de la tête en 0,0 (≈ 440 de large)"""
    r=random.Random(3); FU=(.25,.20,.36); FL=(.41,.34,.54)
    def shag(rx,ry,cx,cy,n,d,sd):
        rr=random.Random(sd); c.new_path()
        for k in range(n*2):
            a=k*math.pi/n; q=1+ (d if k%2 else -d*.3)*rr.uniform(.6,1.2); x,y=cx+rx*q*math.cos(a),cy+ry*q*math.sin(a); c.line_to(x,y)
        c.close_path()
    br=6*math.sin(t*1.7)
    shag(330,300+br,0,400-br*.4,34,.06,1); g=cairo.LinearGradient(0,120,0,680); g.add_color_stop_rgb(0,*FL); g.add_color_stop_rgb(.6,*FU); ink(c,g,8)
    shag(120,130,0,250,20,.09,5); fillc(c,(.47,.40,.60))
    for s in (-1,1):
        e=26*scared; _pts(c,[(s*198,-70),(s*(178+e*1.4),-268+e*3),(s*52,-158)]); ink(c,FU,8); _pts(c,[(s*174,-110),(s*(164+e*1.4),-222+e*3),(s*86,-158)]); fillc(c,(.78,.46,.56))
        _pts(c,[(s*(178+e*1.4),-268+e*3),(s*(200+e),-300+e*3),(s*(166+e),-244+e*3)]); ink(c,FL,5)
    shag(226,186,0,0,30,.075,2); g=cairo.RadialGradient(-60,-70,10,0,0,250); g.add_color_stop_rgb(0,*FL); g.add_color_stop_rgb(1,*FU); ink(c,g,8)
    c.move_to(-120,-146); c.curve_to(-80,-200,70,-206,118,-148); c.curve_to(90,-132,70,-150,44,-136); c.curve_to(10,-120,-20,-150,-50,-134); c.curve_to(-80,-124,-96,-144,-120,-146); c.close_path(); ink(c,(.96,.94,.99),5)
    for s in (-1,1):
        x=s*92; glow(c,x,-24,170,GLD,.42); rx,ry=(58,64) if scared<.5 else (64,74)
        ell(c,x,-24,rx,ry); g=cairo.LinearGradient(0,-90,0,40); g.add_color_stop_rgb(0,.95,.58,.10); g.add_color_stop_rgb(1,1,.94,.55); ink(c,g,7)
        c.save(); ell(c,x,-24,rx,ry); c.clip(); ell(c,x+look[0]*20,-22+look[1]*18,18 if scared<.5 else 12,44 if scared<.5 else 16); fillc(c,(.08,.05,.12)); ell(c,x-20+look[0]*8,-52,15,15); fillc(c,WH); ell(c,x+20,4,7,7); fillc(c,WH)
        if scared<.5 and smile<.5: c.move_to(x-s*80,-120); c.line_to(x+s*80,-120); c.line_to(x+s*80,-88); c.line_to(x-s*80,-52); c.close_path(); ink(c,FU,6)
        c.restore()
    _pts(c,[(-22,46),(22,46),(0,70)]); ink(c,(.88,.52,.62),5)
    m=max(mouth,.0)
    if m>.06:
        c.move_to(-72,86); c.curve_to(-40,74,40,74,72,86); c.curve_to(64,92+90*m,-64,92+90*m,-72,86); c.close_path(); mp=c.copy_path(); c.save(); c.clip(); c.set_source_rgb(.36,.07,.18); c.paint(); ell(c,0,104+74*m,40,26*m+4); fillc(c,(.95,.5,.6)); c.restore(); c.new_path(); c.append_path(mp)
        c.set_source_rgb(*OUT); c.set_line_width(6); c.stroke()
        for s in (-1,1): _pts(c,[(s*46,80),(s*28,79),(s*37,104)]); ink(c,WH,4)
    else:
        for s in (-1,1): c.move_to(0,70); c.curve_to(0,98,s*44,104,s*62,84); line(c,OUT,7)
        for s in (-1,1): _pts(c,[(s*44,93),(s*30,97),(s*38,113)]); ink(c,WH,4)
    for s in (-1,1):
        for k in (-1,0,1): c.move_to(s*128,62+k*14); c.curve_to(s*190,52+k*22,s*230,60+k*28,s*268,52+k*34); line(c,(.86,.82,.95),4)
def sit(c):
    "silhouette de chat assis (statue), 0,0 = sol ; ~420 x 560 ; renvoie des points"
    c.move_to(-150,0); c.curve_to(-190,-120,-120,-230,-92,-300); c.curve_to(-150,-350,-140,-420,-128,-440); c.line_to(-132,-548); c.line_to(-62,-490); c.curve_to(-30,-500,30,-500,62,-490); c.line_to(132,-548); c.line_to(128,-440); c.curve_to(140,-420,150,-350,92,-300); c.curve_to(120,-230,190,-120,150,0); c.close_path()
def statue(c,t,on):
    sit(c); ink(c,(.18,.13,.28),7)
    sit(c); c.save(); c.clip(); glow(c,0,-260,420,P['or'],.35*on); c.restore()
    c.move_to(150,-20); c.curve_to(250,-20,262,-130,200,-150); line(c,(.18,.13,.28),34)
    pts=[]; sit(c); c.set_tolerance(.5); fp=c.copy_path_flat(); c.new_path(); c.set_tolerance(.1); last=None; acc=0
    for ty,p in fp:
        if ty in (0,1):
            if last and ty==1:
                d=math.hypot(p[0]-last[0],p[1]-last[1]); q=0
                while acc+d-q>=19:
                    q+=19-acc; acc=0; pts.append((last[0]+(p[0]-last[0])*q/d,last[1]+(p[1]-last[1])*q/d))
                acc+=d-q
            last=p
    for k in range(5): pts+= [(-60+k*30,-170+abs(k-2)*-16),(-60+k*30,-100+abs(k-2)*-16)]
    for k in range(7): u=k/6; pts.append((150+100*math.sin(u*2.6),-20-130*u))
    for s in (-1,1):
        for k in range(10): a=k*math.pi/5; pts.append((s*56+28*math.cos(a),-400+28*math.sin(a)))
    for k,(x,y) in enumerate(pts):
        if k/len(pts)>on: break
        a=.72+.28*math.sin(t*5+k*.9); glow(c,x,y,22,GLD,.5*a); c.arc(x,y,6,0,7); c.set_source_rgba(1,.93,.72,a); c.fill()
    if on>.8:
        for s in (-1,1): glow(c,s*56,-400,60,P['or'],.8); ell(c,s*56,-400,8,20); fillc(c,(1,.95,.8))
def vacuum(c,t):
    "aspirateur avec une tête un peu menaçante ; sol en y=0"
    j=2*math.sin(t*70); c.save(); c.translate(j,0)
    c.move_to(60,-110); c.curve_to(150,-330,330,-260,300,-60); line(c,OUT,34); c.move_to(60,-110); c.curve_to(150,-330,330,-260,300,-60); line(c,P['lavande'],22)
    _pts(c,[(215,0),(235,-50),(365,-50),(385,0)]); ink(c,P['gris'],7)
    c.move_to(-150,-20); c.curve_to(-170,-190,130,-220,140,-20); c.close_path(); g=cairo.LinearGradient(0,-180,0,0); g.add_color_stop_rgb(0,.90,.42,.50); g.add_color_stop_rgb(1,*P['prune']); ink(c,g,7)
    for x in (-95,85): ell(c,x,-14,32,32); ink(c,(.25,.2,.34),7); ell(c,x,-14,11,11); fillc(c,P['brume'])
    for s,x in ((-1,-50),(1,30)): ell(c,x,-104,20,20); ink(c,GLD,5); ell(c,x+6,-102,7,7); fillc(c,OUT); c.move_to(x-26,-124-s*-8); c.line_to(x+26,-124+s*-8); line(c,OUT,8)
    c.move_to(-60,-62); [c.line_to(-60+k*12,-62+(8 if k%2 else -3)) for k in range(1,10)]; line(c,OUT,5); c.restore()
def bowl(c,s=1.):
    c.save(); c.scale(s,s); r=random.Random(1)
    for k in range(26): ell(c,r.uniform(-62,62),-34-r.uniform(0,26)*(1),13,10,r.uniform(0,3)); ink(c,(.72,.42,.28),3)
    _pts(c,[(-90,-34),(90,-34),(68,38),(-68,38)]); ink(c,P['rouge'],6); ell(c,0,4,12,9); fillc(c,WH)
    for k in range(4): ell(c,-15+k*10,-9+abs(k-1.5)*2,5,6); fillc(c,WH)
    c.restore()
def choc(c,s=1.):
    c.save(); c.scale(s,s); c.rotate(-.15); rrect(c,-70,-74,140,148,10); ink(c,(.45,.25,.22),6)
    for i in range(3):
        for j in range(3): rrect(c,-62+i*43,-66+j*46,37,40,6); ink(c,(.58,.33,.27),3)
    _pts(c,[(-80,0),(-50,14),(-20,-4),(16,14),(46,-6),(82,10),(82,86),(-80,86)]); ink(c,P['lavande'],6); c.restore()
def jumper(c,s=1.):
    c.save(); c.scale(s,s); _pts(c,[(-40,-74),(40,-74),(112,-28),(84,28),(58,6),(58,80),(-58,80),(-58,6),(-84,28),(-112,-28)]); ink(c,P['rouge'],6)
    ell(c,0,-74,32,14); ink(c,P['prune'],5)
    c.rectangle(-55,62,110,14); fillc(c,(1,.95,.9))
    for k in range(5): star(c,-44+k*22,-8+(k%2)*10,9,GLD)
    fir(c,0,54,.34,(.98,.86,.70)); c.restore()
