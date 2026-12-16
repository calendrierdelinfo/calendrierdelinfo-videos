from art import *
import cairocffi as cairo, math, random

def shaded(c,draw,light=(-0.6,-0.8),dark=0.28,rim=0.18,bbox=(0,0,100,130)):
    """Dessine un personnage avec un ombrage doux (volume) et un liseré de lumière."""
    x0,y0,x1,y1=bbox; cx,cy=(x0+x1)/2,(y0+y1)/2; R=max(x1-x0,y1-y0)*0.7
    c.push_group(); draw(c); P=c.pop_group()
    c.set_source(P); c.paint()
    g=cairo.LinearGradient(cx+light[0]*R,cy+light[1]*R,cx-light[0]*R,cy-light[1]*R)
    g.add_color_stop_rgba(0,1,0.97,0.9,rim); g.add_color_stop_rgba(0.45,1,1,1,0); g.add_color_stop_rgba(1,0.10,0.08,0.30,dark)
    c.set_source(g); c.mask(P)

def soldier(c,t=0.0,skin=SKIN,hair=(0.25,0.18,0.12),headset=False,talk=0.0,phone=True,shirt=(0.36,0.47,0.30),cap=True):
    lw=4.5
    ell(c,100,200,66,66); ink(c,shirt,lw)
    c.move_to(86,138); c.line_to(100,170); c.line_to(114,138); c.close_path(); fillc(c,(0.95,0.93,0.85))
    ell(c,100,96,38,38); ink(c,skin,lw)
    if not cap:
        c.move_to(62,92); c.curve_to(60,50,140,50,138,92); c.curve_to(125,70,75,70,62,92); ink(c,hair,lw)
    for x in (78,122): ell(c,x,106,7,5); fillc(c,(1,0.55,0.55),0.55)
    blink=(t*0.7+skin[0])%3.0<0.12
    for x in (86,114):
        if blink: c.move_to(x-5,95); c.line_to(x+5,95); line(c,OUT,3)
        else: ell(c,x,95,4,5); fillc(c,OUT)
    if talk>0.15: ell(c,100,116,5,2+4*min(1,talk)); ink(c,(0.45,0.05,0.12),2)
    else: c.move_to(92,114); c.curve_to(96,119,104,119,108,114); line(c,OUT,2.5)
    if cap:
        c.move_to(62,76); c.curve_to(62,38,138,38,138,76); c.close_path(); ink(c,shirt,lw)
        c.move_to(58,76); c.curve_to(80,67,120,67,142,76); c.curve_to(128,86,72,86,58,76); ink(c,(0.15,0.15,0.15),lw)
    if headset:
        c.arc(100,92,44,math.pi*1.05,math.pi*1.95); line(c,(0.2,0.2,0.25),7)
        ell(c,58,98,9,13); ink(c,(0.25,0.25,0.3),3); ell(c,142,98,9,13); ink(c,(0.25,0.25,0.3),3)
        c.move_to(58,108); c.curve_to(62,125,78,128,88,122); line(c,(0.2,0.2,0.25),4); ell(c,90,121,5,4); fillc(c,(0.2,0.2,0.25))
    if phone:
        caps(c,150,165,140,114,15); ink(c,shirt,lw); ell(c,138,110,12,12); ink(c,skin,lw)
        caps(c,137,76,135,128,7); ink(c,(0.15,0.15,0.18),3)

def mountains(c,W,H,y=900):
    c.move_to(0,y+60)
    pts=[(0,y+60),(140,y-120),(260,y-20),(420,y-260),(560,y-60),(700,y-200),(860,y-40),(1000,y-180),(1080,y-90),(1080,y+200),(0,y+200)]
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    g=cairo.LinearGradient(0,y-260,0,y+200); g.add_color_stop_rgb(0,0.55,0.60,0.85); g.add_color_stop_rgb(1,0.75,0.80,0.95); c.set_source(g); c.fill()
    for (px,py,w) in ((140,y-120,50),(420,y-260,80),(700,y-200,65),(1000,y-180,60)):
        c.move_to(px-w,py+w*1.1); c.line_to(px,py); c.line_to(px+w,py+w*1.1); c.line_to(px+w*0.4,py+w*0.8); c.line_to(px,py+w*1.0); c.line_to(px-w*0.4,py+w*0.8); c.close_path(); fillc(c,WH,0.95)

def house(c,w,h,col,roof=RED,t=0.0,lit=True,chimney=True,sign=None):
    lw=5
    if chimney:
        rrect(c,w*0.62,-h*0.62,w*0.14,h*0.4,4); ink(c,(0.65,0.35,0.30),lw)
        for k in range(4):
            ph=(t*0.35+k/4)%1; c.arc(w*0.69+ph*30+8*math.sin(ph*6),-h*0.65-ph*140,10+ph*18,0,7); c.set_source_rgba(1,1,1,0.7*(1-ph)); c.fill()
    rrect(c,0,0,w,h,10); ink(c,col,lw)
    c.move_to(-w*0.08,8); c.line_to(w/2,-h*0.55); c.line_to(w*1.08,8); c.close_path(); ink(c,roof,lw)
    c.move_to(-w*0.08,8); c.line_to(w/2,-h*0.55); c.line_to(w*1.08,8); c.line_to(w*0.95,-2); c.line_to(w/2,-h*0.42); c.line_to(w*0.05,-2); c.close_path(); fillc(c,WH)
    wc=(1,0.85,0.40) if lit else (0.7,0.85,1)
    for (x,y) in ((0.15,0.25),(0.62,0.25)):
        rrect(c,w*x,h*y,w*0.23,h*0.25,6); ink(c,wc,4)
        c.move_to(w*(x+0.115),h*y); c.line_to(w*(x+0.115),h*(y+0.25)); line(c,OUT,3)
    rrect(c,w*0.40,h*0.58,w*0.2,h*0.42,8); ink(c,(0.55,0.32,0.20),4)
    ell(c,w*0.5,h*0.62,7,7); ink(c,(0.2,0.6,0.3),3)
    if sign:
        rrect(c,w*0.05,-h*0.25,w*0.9,h*0.2,10); ink(c,(1,0.95,0.85),4)
        c.select_font_face("Lilita One",0,0); c.set_font_size(h*0.14); e=c.text_extents(sign); c.move_to(w/2-e[4]/2,-h*0.10); c.set_source_rgb(*RED); c.show_text(sign)

def lamp(c,t=0.0):
    rrect(c,-5,0,10,200,4); ink(c,(0.25,0.25,0.32),4)
    rrect(c,-22,-30,44,34,8); ink(c,(1,0.88,0.5),4)
    rg=cairo.RadialGradient(0,-12,2,0,-12,90); rg.add_color_stop_rgba(0,1,0.9,0.5,0.45); rg.add_color_stop_rgba(1,1,0.9,0.5,0); c.set_source(rg); c.arc(0,-12,90,0,7); c.fill()

def speech(c,text,w=520,h=170,tail=(-120,150),p=1.0):
    if p<=0: return
    s=back_(p); c.save(); c.scale(s,s)
    tx=tail[0]*0.45
    c.move_to(tx-38,h/2-25); c.line_to(tail[0],tail[1]); c.line_to(tx+38,h/2-25); c.close_path(); ink(c,WH,6)
    rrect(c,-w/2,-h/2,w,h,h/2.2); ink(c,WH,6)
    c.move_to(tx-30,h/2-30); c.line_to(tail[0]-4,tail[1]-8); c.line_to(tx+30,h/2-30); c.close_path(); fillc(c,WH)
    c.select_font_face("Lilita One",0,0); c.set_font_size(58)
    lines=text.split("\n"); 
    for k,l in enumerate(lines):
        e=c.text_extents(l); c.move_to(-e[4]/2,(k-(len(lines)-1)/2)*62+20); c.set_source_rgb(*OUT); c.show_text(l)
    c.restore()
def back_(x,s=1.7):
    x=max(0,min(1,x)); x-=1; return x*x*((s+1)*x+s)+1

def badge(c,t=0.0):
    lw=7
    c.move_to(0,-230); c.curve_to(130,-200,190,-190,200,-150); c.curve_to(205,40,120,170,0,230); c.curve_to(-120,170,-205,40,-200,-150); c.curve_to(-190,-190,-130,-200,0,-230); c.close_path()
    g=cairo.LinearGradient(0,-230,0,230); g.add_color_stop_rgb(0,0.25,0.45,0.95); g.add_color_stop_rgb(1,0.10,0.22,0.60); ink(c,g,lw)
    c.move_to(0,-200); c.curve_to(110,-175,165,-165,172,-135); c.curve_to(176,30,105,145,0,198); c.curve_to(-105,145,-176,30,-172,-135); c.curve_to(-165,-165,-110,-175,0,-200); c.close_path()
    c.set_source_rgba(1,1,1,0.85); c.set_line_width(5); c.stroke()
    for k in range(5):
        a=-math.pi/2+k*2*math.pi/5; star(c,math.cos(a)*120,-20+math.sin(a)*120*0.6-30,16,GOLD,t*1.5+k)
    c.select_font_face("Lilita One",0,0); c.set_font_size(110); e=c.text_extents("NORAD")
    c.move_to(-e[4]/2,40); c.text_path("NORAD"); c.set_source_rgb(*OUT); c.set_line_width(14); c.stroke_preserve(); c.set_source_rgb(*WH); c.fill()
    c.set_font_size(80); e=c.text_extents("1958"); c.move_to(-e[4]/2,135); c.text_path("1958"); c.set_source_rgb(*OUT); c.set_line_width(12); c.stroke_preserve(); c.set_source_rgb(*GOLD); c.fill()
def star(c,x,y,r,col,ph=0.0):
    s=1+0.15*math.sin(ph*3)
    c.save(); c.translate(x,y); c.scale(s,s); c.move_to(r,0)
    for k in range(1,10):
        a=k*math.pi/5; rr=r if k%2==0 else r*0.45; c.line_to(rr*math.cos(a-math.pi/2+math.pi/2),rr*math.sin(a))
    c.close_path(); ink(c,col,3); c.restore()

def globe(c,t=0.0,r=230):
    lw=7
    g=cairo.RadialGradient(-r*0.35,-r*0.35,10,0,0,r); g.add_color_stop_rgb(0,0.55,0.85,1); g.add_color_stop_rgb(1,0.18,0.45,0.85)
    c.arc(0,0,r,0,7); ink(c,g,lw)
    c.save(); c.arc(0,0,r-4,0,7); c.clip()
    random.seed(8); off=(t*25)%(2*r)
    conts=[(-120,-60,90,60),(40,-90,80,50),(100,30,70,90),(-60,80,60,40),(-200,10,50,70)]
    for k,(x,y,a,b) in enumerate(conts):
        for dx in (-2*r,0,2*r):
            ell(c,x+off+dx,y,a,b,0.3*k); c.set_source_rgb(0.35,0.78,0.45); c.fill_preserve(); c.set_source_rgba(*OUT,0.6); c.set_line_width(4); c.stroke()
    c.restore()
    c.arc(0,0,r,0,7); c.set_source_rgba(*OUT); c.set_line_width(lw); c.stroke()

def console(c,w=600,h=180,t=0.0):
    rrect(c,-w/2,0,w,h,20); ink(c,(0.55,0.62,0.70),6)
    for k in range(10):
        x=-w/2+40+k*(w-80)/9; on=0.5+0.5*math.sin(t*2+k*1.3)
        cols=[(1,0.3,0.3),(0.3,1,0.5),(1,0.85,0.3)]; col=cols[k%3]
        c.arc(x,40,11,0,7); c.set_source_rgba(*col,0.45+0.55*on); c.fill_preserve(); c.set_source_rgb(*OUT); c.set_line_width(3); c.stroke()
    for k in range(4):
        rrect(c,-w/2+50+k*135,80,100,60,10); ink(c,(0.35,0.40,0.48),4)

def control_room(c,W,H,t=0.0):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.78,0.90,0.95); g.add_color_stop_rgb(1,0.70,0.84,0.90); c.set_source(g); c.paint()
    c.set_source_rgba(1,1,1,0.3)
    for x in range(0,W,140): c.rectangle(x,0,70,H*0.76); c.fill()
    # carte du monde au mur
    c.save(); c.translate(W/2,830); rrect(c,-420,-170,840,340,24); ink(c,(0.20,0.35,0.55),8)
    random.seed(3)
    for (x,y,a,b) in ((-250,-40,110,70),(-200,80,50,60),(20,-60,90,60),(60,60,60,70),(250,-30,110,60),(300,100,50,35)):
        ell(c,x,y,a,b); c.set_source_rgba(0.45,0.80,0.60,0.85); c.fill()
    c.set_source_rgba(1,1,1,0.25); c.set_line_width(2)
    for k in range(-3,4): c.move_to(k*120,-165); c.line_to(k*120,165)
    for k in range(-1,2): c.move_to(-415,k*110); c.line_to(415,k*110)
    c.stroke(); c.restore()
    # guirlande
    c.move_to(-20,120)
    for k in range(12): c.curve_to(k*100+30,180,k*100+70,180,k*100+100,120)
    line(c,(0.2,0.55,0.3),8)
    for k in range(11):
        cols=[RED,GOLD,(0.3,0.6,1)]; on=0.7+0.3*math.sin(t*2+k)
        ell(c,k*100+70,170,11,14); ink(c,tuple(v*on+(1-on)*0.8 for v in cols[k%3]),3)
    c.rectangle(0,H*0.76,W,H); g=cairo.LinearGradient(0,H*0.76,0,H); g.add_color_stop_rgb(0,0.62,0.50,0.42); g.add_color_stop_rgb(1,0.50,0.40,0.34); ink(c,g,6)

def sky_sunset(c,W,H,t=0.0):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.45,0.55,0.95); g.add_color_stop_rgb(0.45,0.98,0.70,0.80); g.add_color_stop_rgb(0.75,1.0,0.85,0.65); g.add_color_stop_rgb(1,1,0.95,0.85); c.set_source(g); c.paint()
    rg=cairo.RadialGradient(W*0.5,H*0.68,30,W*0.5,H*0.68,520); rg.add_color_stop_rgba(0,1,0.95,0.7,0.95); rg.add_color_stop_rgba(1,1,0.9,0.6,0); c.set_source(rg); c.paint()
    random.seed(2)
    for k in range(40):
        x,y=random.uniform(0,W),random.uniform(0,H*0.35); a=0.4+0.4*math.sin(t*2+k)
        c.arc(x,y,random.uniform(2,4),0,7); c.set_source_rgba(1,1,1,a); c.fill()

def vignette(W,H):
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
    rg=cairo.RadialGradient(W/2,H*0.45,H*0.35,W/2,H*0.45,H*0.8); rg.add_color_stop_rgba(0,0,0,0,0); rg.add_color_stop_rgba(1,0.08,0.05,0.20,0.35)
    c.set_source(rg); c.paint(); return S
