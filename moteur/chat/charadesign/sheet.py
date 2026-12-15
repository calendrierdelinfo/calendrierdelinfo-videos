import cairocffi as cairo, math, random
from art2 import *
W,H=1600,2000
def font(c,s): c.select_font_face("Lilita One",0,0); c.set_font_size(s)
def label(c,s,x,y,size,col=(1,1,1),outline=(0.15,0.12,0.30),center=True):
    font(c,size); e=c.text_extents(s); x0=x-e[4]/2 if center else x
    c.move_to(x0,y); c.text_path(s); c.set_source_rgb(*outline); c.set_line_width(size*0.16); c.set_line_join(1); c.stroke_preserve(); c.set_source_rgb(*col); c.fill()
def sparkle(c,x,y,r,col,a=1.0):
    c.save(); c.translate(x,y); c.move_to(0,-r)
    for k in range(4):
        ang=k*math.pi/2; c.curve_to(r*0.12*math.cos(ang+math.pi/4),r*0.12*math.sin(ang+math.pi/4)-0,0,0, r*math.cos(ang+math.pi/2)*0+math.cos(ang+math.pi/2)*r*0, 0) if False else None
    c.new_path()
    pts=[]
    for k in range(8):
        ang=k*math.pi/4-math.pi/2; rr=r if k%2==0 else r*0.22; pts.append((rr*math.cos(ang),rr*math.sin(ang)))
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path(); c.set_source_rgba(*col,a); c.fill(); c.restore()
    rg=cairo.RadialGradient(x,y,0,x,y,r*1.6); rg.add_color_stop_rgba(0,*col,0.35*a); rg.add_color_stop_rgba(1,*col,0); c.set_source(rg); c.arc(x,y,r*1.6,0,7); c.fill()
def catbox(c,x,y,s,**kw):
    c.save(); c.translate(x-50*s,y-123*s); c.scale(s,s); shaded(c,lambda cc: cat(cc,**kw),bbox=(10,0,95,125)); c.restore()
def card(c,x,y,w,h,col,a=0.85):
    rrect(c,x,y,w,h,30); c.set_source_rgba(*col,a); c.fill_preserve(); c.set_source_rgba(1,1,1,0.6); c.set_line_width(4); c.stroke()

def cloak(c):
    # cape à capuche violette derrière/autour du corps (repère du chat 100x130)
    c.move_to(50,30); c.curve_to(18,32,12,70,16,118); c.curve_to(30,124,70,124,84,118); c.curve_to(88,70,82,32,50,30); c.close_path()
    g=cairo.LinearGradient(0,30,0,120); g.add_color_stop_rgb(0,0.36,0.22,0.55); g.add_color_stop_rgb(1,0.20,0.12,0.35); ink(c,g,2.4)
def lantern(c,t=0.0,glow=True):
    if glow:
        rg=cairo.RadialGradient(0,0,2,0,0,60); rg.add_color_stop_rgba(0,1,0.85,0.45,0.75); rg.add_color_stop_rgba(1,1,0.8,0.4,0); c.set_source(rg); c.arc(0,0,60,0,7); c.fill()
    c.arc(0,-20,6,math.pi,0); c.set_source_rgb(*OUT); c.set_line_width(2); c.stroke()
    rrect(c,-11,-16,22,6,2); ink(c,(0.25,0.22,0.30),1.8)
    rrect(c,-9,-10,18,22,4); ink(c,(1,0.88,0.5),1.8)
    ell(c,0,3,3.5,5); fillc(c,(1,0.6,0.2))
    rrect(c,-11,12,22,6,2); ink(c,(0.25,0.22,0.30),1.8)

def sheet_noel():
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.55,0.80,1); g.add_color_stop_rgb(0.6,0.98,0.80,0.88); g.add_color_stop_rgb(1,1,0.93,0.82); c.set_source(g); c.paint()
    random.seed(3)
    for k in range(70):
        sparkle(c,random.uniform(0,W),random.uniform(0,H),random.uniform(6,18),(1,0.85,0.35),random.uniform(0.5,1))
    label(c,"GUSTAVE",W/2,150,150,(1,0.84,0.22)); label(c,"CHARA DESIGN — NOËL",W/2,240,60)
    card(c,80,300,860,1040,(1,1,1),0.55)
    shadow_=lambda x,y,w: (c.save(),c.translate(x,y),c.scale(1,0.18),c.arc(0,0,w,0,7),c.set_source_rgba(0.2,0.25,0.5,0.25),c.fill(),c.restore())
    shadow_(510,1240,260); catbox(c,510,1240,7.2,mouth=0.0,arm=2.4,look=(1,0))
    for k in range(14):
        a=k*0.45; sparkle(c,510+math.cos(a)*(330+k*6),760+math.sin(a)*(380),10+k%3*5,(1,0.85,0.35))
    label(c,"POSE PRINCIPALE",510,1310,48,(1,1,1))
    # vue de dos / profil simplifié : vue de 3/4 -> on montre la silhouette retournée
    card(c,980,300,540,500,(1,1,1),0.55); label(c,"COUCOU !",1250,370,46,(1,0.84,0.22))
    catbox(c,1250,760,3.0,mouth=0.7,arm=2.6+0.0,look=(-1,0))
    card(c,980,840,540,500,(1,1,1),0.55); label(c,"IL RACONTE",1250,910,46,(1,0.84,0.22))
    catbox(c,1250,1300,3.0,mouth=0.5,arm=1.8,look=(2,-1))
    # expressions
    label(c,"EXPRESSIONS",W/2,1430,64,(1,0.84,0.22))
    ex=[("CONTENT",dict(blink=1.0,mouth=0.0,arm=0.3)),("SURPRIS",dict(surprised=1.0,mouth=0.9,arm=0.3)),("PARLE",dict(mouth=0.6,arm=0.3)),("CURIEUX",dict(look=(3,-2),arm=0.3))]
    for k,(n,kw) in enumerate(ex):
        x=230+k*380; card(c,x-170,1470,340,430,(1,1,1),0.55)
        c.save(); c.rectangle(x-170,1470,340,430); c.clip()
        catbox(c,x,1980,4.2,**kw); c.restore()
        label(c,n,x,1880,44,(1,1,1))
    # palette
    pal=[(FUR,"FOURRURE"),(BLUE,"YEUX"),(RED,"NOEUD / BONNET"),(WH,"FOURRURE BONNET"),(PINK,"NEZ / JOUES"),((1,0.85,0.35),"PAILLETTES")]
    for k,(col,n) in enumerate(pal):
        x=110+k*235; c.arc(x+40,1380,0,0,7)
    return S

def sheet_horreur():
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.05,0.07,0.20); g.add_color_stop_rgb(0.7,0.13,0.10,0.30); g.add_color_stop_rgb(1,0.20,0.14,0.35); c.set_source(g); c.paint()
    rg=cairo.RadialGradient(1250,330,20,1250,330,260); rg.add_color_stop_rgba(0,0.95,0.95,1,1); rg.add_color_stop_rgba(0.5,0.92,0.93,1,0.95); rg.add_color_stop_rgba(0.55,0.8,0.85,1,0.25); rg.add_color_stop_rgba(1,0.8,0.85,1,0); c.set_source(rg); c.paint()
    random.seed(5)
    for k in range(60): sparkle(c,random.uniform(0,W),random.uniform(0,H*0.8),random.uniform(5,14),(0.75,0.85,1),random.uniform(0.4,0.9))
    for k in range(25):
        x,y=random.uniform(0,W),random.uniform(400,H); rg=cairo.RadialGradient(x,y,0,x,y,16); rg.add_color_stop_rgba(0,0.8,1,0.5,0.9); rg.add_color_stop_rgba(1,0.8,1,0.5,0); c.set_source(rg); c.arc(x,y,16,0,7); c.fill()
    # brume
    for k in range(6):
        y=1150+k*60; rg=cairo.LinearGradient(0,y-40,0,y+40); rg.add_color_stop_rgba(0,0.8,0.8,1,0); rg.add_color_stop_rgba(0.5,0.8,0.8,1,0.10); rg.add_color_stop_rgba(1,0.8,0.8,1,0); c.set_source(rg); c.rectangle(0,y-40,W,80); c.fill()
    label(c,"GUSTAVE",W/2,150,150,(0.75,0.85,1),(0.05,0.05,0.12)); label(c,"CHARA DESIGN — MODE HORREUR",W/2,240,60,(1,1,1),(0.05,0.05,0.12))
    def hcat(x,y,s,lant=True,**kw):
        c.save(); c.translate(x-50*s,y-123*s); c.scale(s,s)
        def d(cc):
            cloak(cc)
            ell(cc,50,46,38,37); ink(cc,(0.24,0.14,0.38),2.4)
            cat(cc,hat=False,**kw)
            cc.move_to(14,66); cc.curve_to(8,10,92,10,86,66); cc.curve_to(84,30,16,30,14,66); cc.close_path()
            g=cairo.LinearGradient(0,10,0,66); g.add_color_stop_rgb(0,0.42,0.27,0.62); g.add_color_stop_rgb(1,0.28,0.17,0.45); ink(cc,g,2.4)
            cc.move_to(50,12); cc.curve_to(60,0,74,-4,80,2); line(cc,OUT,0.1)
        shaded(c,d,bbox=(10,0,95,125),dark=0.35)
        if lant:
            hx,hy=66+math.sin(kw.get('arm',0.3))*20,82+math.cos(kw.get('arm',0.3))*20
            c.save(); c.translate(hx,hy+20); lantern(c); c.restore()
        c.restore()
    card(c,80,300,860,1040,(0.3,0.25,0.5),0.35)
    c.save(); c.translate(510,1240); c.scale(1,0.18); c.arc(0,0,260,0,7); c.set_source_rgba(0,0,0,0.35); c.fill(); c.restore()
    hcat(510,1240,7.2,arm=2.2,look=(2,-1))
    label(c,"POSE PRINCIPALE",510,1310,48,(1,1,1),(0.05,0.05,0.12))
    card(c,980,300,540,500,(0.3,0.25,0.5),0.35); label(c,"CHUT…",1250,370,46,(0.75,0.85,1),(0.05,0.05,0.12))
    hcat(1250,760,3.0,lant=False,mouth=0.0,arm=2.9,look=(-2,0))
    card(c,980,840,540,500,(0.3,0.25,0.5),0.35); label(c,"IL ENQUÊTE",1250,910,46,(0.75,0.85,1),(0.05,0.05,0.12))
    hcat(1250,1300,3.0,mouth=0.4,arm=2.0,look=(3,-2))
    label(c,"EXPRESSIONS",W/2,1430,64,(0.75,0.85,1),(0.05,0.05,0.12))
    ex=[("INQUIET",dict(look=(-3,0),arm=0.3)),("A PEUR !",dict(surprised=1.0,mouth=1.0,arm=0.3)),("MYSTÉRIEUX",dict(blink=1.0,arm=0.3)),("RACONTE",dict(mouth=0.5,arm=0.3,look=(2,0)))]
    for k,(n,kw) in enumerate(ex):
        x=230+k*380; card(c,x-170,1470,340,430,(0.3,0.25,0.5),0.35)
        c.save(); c.rectangle(x-170,1470,340,430); c.clip(); hcat(x,1980,4.2,lant=False,**kw); c.restore()
        label(c,n,x,1880,44,(1,1,1),(0.05,0.05,0.12))
    return S
sheet_noel().write_to_png("Gustave chara design Noel.png")
sheet_horreur().write_to_png("Gustave chara design Horreur.png")
