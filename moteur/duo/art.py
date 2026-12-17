# Dessins cartoon (cairo) : chat, Père Noël, colonel, téléphone, journal, radar, traîneau, décors.
import cairocffi as cairo, math, random
OUT=(0.13,0.10,0.22)
FUR=(0.16,0.16,0.22); FUR2=(0.30,0.30,0.40); BLUE=(0.30,0.72,1.0); PUP=(0.05,0.10,0.28)
RED=(0.90,0.16,0.22); RED2=(0.65,0.07,0.12); WH=(1,1,1); CREAM=(0.99,0.97,0.92); PINK=(1.0,0.62,0.72)
SKIN=(1.0,0.82,0.68); GOLD=(1.0,0.80,0.25); GREEN=(0.18,0.62,0.35); BROWN=(0.55,0.35,0.20)

def ell(c,x,y,rx,ry,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(rx,ry); c.arc(0,0,1,0,2*math.pi); c.restore(); c.close_path()
def caps(c,x0,y0,x1,y1,w):
    a=math.atan2(y1-y0,x1-x0); c.new_sub_path()
    c.arc(x1,y1,w,a-math.pi/2,a+math.pi/2); c.arc(x0,y0,w,a+math.pi/2,a+3*math.pi/2); c.close_path()
def rrect(c,x,y,w,h,r):
    c.new_sub_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def ink(c,col,lw=2.4,alpha=1.0):
    if isinstance(col,cairo.Pattern): c.set_source(col)
    else: c.set_source_rgba(*col[:3],alpha)
    c.fill_preserve(); c.set_source_rgba(*OUT,alpha); c.set_line_width(lw); c.set_line_join(1); c.set_line_cap(1); c.stroke()
def fillc(c,col,alpha=1.0): c.set_source_rgba(*col[:3],alpha); c.fill()
def line(c,col,lw):
    c.set_source_rgb(*col); c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); c.stroke()

# ---------------- CHAT (boîte 100x130, pieds y≈123) ----------------
def cat(c,mouth=0.0,blink=0.0,arm=0.3,look=(0,0),surprised=0.0,t=0.0,hat=True,belly=True,bow=True,slim=1.0,eyes='blue'):
    lw=2.4
    # queue (ondule)
    sw=3*math.sin(t*2.2)
    c.move_to(62,104); c.curve_to(92,104,92+sw,70,80+sw,58); c.curve_to(76+sw,54,70+sw,56,72+sw,61); c.curve_to(84,74,84,96,60,96); c.close_path(); ink(c,FUR,lw)
    for x in (42,58): caps(c,x,100,x,116,6.5); ink(c,FUR,lw)
    for x in (41,59): ell(c,x,119,8,4.5); ink(c,FUR,lw)
    g=cairo.RadialGradient(42,80,2,50,92,26); g.add_color_stop_rgb(0,*FUR2); g.add_color_stop_rgb(1,*FUR)
    ell(c,50,92,19*slim,20); ink(c,g,lw)
    if belly: ell(c,50,96,10,12); fillc(c,FUR2)
    caps(c,33,82,29,100,5); ink(c,FUR,lw)
    hx,hy=66+math.sin(arm)*20,82+math.cos(arm)*20
    caps(c,66,82,hx,hy,5); ink(c,FUR,lw); ell(c,hx,hy,6,6); ink(c,FUR,lw)
    # oreilles
    eu=surprised*3
    c.move_to(22,44); c.line_to(24,14-eu); c.line_to(44,34); c.close_path(); ink(c,FUR,lw)
    c.move_to(78,44); c.line_to(76,14-eu); c.line_to(56,34); c.close_path(); ink(c,FUR,lw)
    c.move_to(26,38); c.line_to(27,22-eu); c.line_to(37,32); c.close_path(); fillc(c,PINK)
    c.move_to(74,38); c.line_to(73,22-eu); c.line_to(63,32); c.close_path(); fillc(c,PINK)
    g=cairo.RadialGradient(38,40,3,50,55,34); g.add_color_stop_rgb(0,*FUR2); g.add_color_stop_rgb(1,*FUR)
    ell(c,50,52,31,25); ink(c,g,lw)
    for x in (28,72): ell(c,x,62,5,3); fillc(c,PINK,0.6)
    # yeux
    s=1+0.12*surprised
    if blink<0.5:
        for x in (37,63):
            ell(c,x,51,7.5*s,8.5*s); g=cairo.LinearGradient(0,43,0,60)
            if eyes=='yellow': g.add_color_stop_rgb(0,.93,.60,.05); g.add_color_stop_rgb(1,1,.93,.40)
            else: g.add_color_stop_rgb(0,.15,.45,.95); g.add_color_stop_rgb(1,.55,.90,1)
            ink(c,g,1.6)
            if surprised>0.5: ell(c,x+0.3+look[0]*0.5,51.5+look[1]*0.5,5.6,6.4); fillc(c,(0.08,0.06,0.10) if eyes=='yellow' else PUP)
            elif eyes=='yellow': ell(c,x+0.5+look[0],52+look[1],2.0,6.2); fillc(c,(0.08,0.06,0.10))
            else: ell(c,x+0.5+look[0],52+look[1],3.6,5.6); fillc(c,PUP)
            ell(c,x-2.5+look[0]*0.5,47.5,2.4,2.4); fillc(c,WH); ell(c,x+3,55,1.2,1.2); fillc(c,WH)
    else:
        for x in (37,63):
            c.move_to(x-6,51); c.curve_to(x-3,55,x+3,55,x+6,51); line(c,OUT,1.8)
    # nez + bouche
    c.move_to(47,58.5); c.line_to(53,58.5); c.line_to(50,62); c.close_path(); fillc(c,PINK)
    if mouth>0.08:
        m=min(1,mouth)
        ell(c,50,65+2.2*m,3.2+1.8*m,0.8+4.2*m); c.set_source_rgb(0.45,0.05,0.12); c.fill_preserve(); c.save(); c.clip()
        ell(c,50,69+3*m,4,2.5+1.5*m); fillc(c,(1,0.5,0.6)); c.restore()
        ell(c,50,65+2.2*m,3.2+1.8*m,0.8+4.2*m); line(c,OUT,1.2)
    else:
        c.move_to(45,63); c.curve_to(46,66,49,66,50,63); c.curve_to(51,66,54,66,55,63); line(c,OUT,1.2)
    # moustaches
    for sgn in (-1,1):
        for k in (-1,0,1):
            c.move_to(50+sgn*16,61+k*2); c.line_to(50+sgn*28,59+k*4); 
    c.set_source_rgba(0.85,0.85,0.95,0.8); c.set_line_width(0.6); c.stroke()
    # noeud papillon
    for sgn in ((-1,1) if bow else ()):
        c.move_to(50,80); c.curve_to(50+sgn*6,72,50+sgn*14,70,50+sgn*14,74); c.line_to(50+sgn*14,86); c.curve_to(50+sgn*12,90,50+sgn*6,88,50,80); c.close_path(); ink(c,RED,1.8)
    if bow: ell(c,50,80,3.6,4.2); ink(c,RED2,1.6)
    # bonnet
    if not hat: return
    c.move_to(33,31); c.curve_to(40,12,62,2,80,8); c.curve_to(88,11,92,18,90,24); c.curve_to(84,16,76,16,70,24); c.close_path(); ink(c,RED,lw)
    c.save(); c.translate(51,30); c.rotate(-0.16); rrect(c,-25,-5,50,10,5); c.restore(); ink(c,WH,lw)
    ell(c,91,26,6,6); ink(c,WH,lw)

# ---------------- PÈRE NOËL (boîte 200x300, pieds y=300) ----------------
def santa(c,t=0.0,wave=0.0,smile=1.0,blink=0.0,body=True):
    lw=4.5
    if body:
        for x in (70,130): ell(c,x,288,28,14); ink(c,(0.12,0.10,0.12),lw)
        for x in (72,128): rrect(c,x-18,220,36,62,10); ink(c,RED,lw)
        # bras gauche (épaule où s'assoit le chat)
        caps(c,42,150,22,215,17); ink(c,RED,lw); ell(c,20,226,17,15); ink(c,GREEN,lw)
        g=cairo.RadialGradient(80,160,10,100,190,95); g.add_color_stop_rgb(0,1,0.35,0.38); g.add_color_stop_rgb(1,*RED)
        ell(c,100,190,80,75); ink(c,g,lw)
        c.save(); ell(c,100,190,80,75); c.clip()
        rrect(c,90,110,20,160,8); fillc(c,WH)
        c.rectangle(0,203,200,26); fillc(c,(0.12,0.10,0.12)); c.restore()
        rrect(c,80,198,40,36,6); ink(c,GOLD,lw); rrect(c,90,207,20,18,3); fillc(c,(0.12,0.10,0.12))
        # bras droit (salue)
        a=0.4+wave*(1.9+0.35*math.sin(t*8))
        hx,hy=160+math.sin(a)*58,150+math.cos(a)*58
        caps(c,158,150,hx,hy,17); ink(c,RED,lw); ell(c,hx,hy,17,15); ink(c,GREEN,lw)
    # tête
    ell(c,100,92,42,42); ink(c,SKIN,lw)
    for x in (74,126): ell(c,x,100,9,6); fillc(c,(1,0.55,0.55),0.7)
    if blink<0.5 and smile<0.5:
        for x in (84,116): ell(c,x,88,4,5.5); fillc(c,OUT)
    else:
        for x in (84,116): c.move_to(x-7,90); c.curve_to(x-3,83,x+3,83,x+7,90); line(c,OUT,3)
    # barbe (nuage)
    circ=[(66,112,22),(80,132,24),(100,142,26),(120,132,24),(134,112,22),(100,120,26)]
    for x,y,r in circ: c.arc(x,y,r,0,7); c.set_source_rgb(*OUT); c.set_line_width(lw*2); c.stroke()
    for x,y,r in circ: c.arc(x,y,r,0,7); c.close_path(); c.set_source_rgb(*WH); c.fill()
    c.move_to(90,128); c.curve_to(95,134,105,134,110,128); line(c,(0.75,0.3,0.35),3)
    for sgn in (-1,1): ell(c,100+sgn*15,111,17,9,sgn*0.25); ink(c,WH,lw-1)
    ell(c,100,103,9,8); ink(c,(1,0.5,0.5),lw-1.5)
    for sgn in (-1,1): ell(c,100+sgn*16,78,10,4,-sgn*0.2); fillc(c,WH)
    # bonnet
    c.move_to(58,70); c.curve_to(62,20,120,10,150,30); c.curve_to(165,40,170,50,168,58); c.curve_to(150,42,140,45,142,70); c.close_path(); ink(c,RED,lw)
    rrect(c,52,58,96,22,11); ink(c,WH,lw); ell(c,168,60,14,14); ink(c,WH,lw)

# ---------------- COLONEL derrière un bureau (boîte 200x260) ----------------
def colonel(c,t=0.0,phone=1.0,smile=0.0,mouth=0.0):
    lw=4.5; UNI=(0.36,0.47,0.30)
    ell(c,100,200,70,70); ink(c,UNI,lw)
    c.move_to(85,135); c.line_to(100,175); c.line_to(115,135); c.close_path(); fillc(c,(0.95,0.93,0.85))
    c.move_to(96,150); c.line_to(104,150); c.line_to(106,190); c.line_to(100,198); c.line_to(94,190); c.close_path(); ink(c,(0.25,0.30,0.22),2.5)
    for y in (180,205,230): ell(c,120,y,4,4); ink(c,GOLD,2)
    rrect(c,135,150,30,8,2); fillc(c,(0.9,0.2,0.2)); rrect(c,135,160,30,8,2); fillc(c,(0.2,0.4,0.9))
    ell(c,100,95,40,40); ink(c,SKIN,lw)
    for x in (76,124): ell(c,x,104,7,5); fillc(c,(1,0.55,0.55),0.6)
    if smile>0.5:
        for x in (86,114): c.move_to(x-6,94); c.curve_to(x-3,88,x+3,88,x+6,94); line(c,OUT,3)
    else:
        for x in (86,114): ell(c,x,93,4,5); fillc(c,OUT)
    ell(c,100,104,7,6); ink(c,(1,0.7,0.6),2.5)
    c.move_to(80,114); c.curve_to(90,108,110,108,120,114); c.curve_to(110,120,90,120,80,114); ink(c,(0.45,0.28,0.15),2.5)
    if mouth>0.1: ell(c,100,123,5,2+4*min(1,mouth)); ink(c,(0.45,0.05,0.12),2)
    else: c.move_to(92,122); c.curve_to(96,127,104,127,108,122); line(c,OUT,2.5)
    # casquette
    c.move_to(60,72); c.curve_to(60,30,140,30,140,72); c.close_path(); ink(c,UNI,lw)
    c.move_to(55,72); c.curve_to(80,62,120,62,145,72); c.curve_to(130,84,70,84,55,72); ink(c,(0.15,0.15,0.15),lw)
    ell(c,100,52,9,9); ink(c,GOLD,2.5)
    # bras + combiné
    if phone>0:
        caps(c,150,165,142,112,16); ink(c,UNI,lw); ell(c,140,108,13,13); ink(c,SKIN,lw)
        caps(c,138,70,136,128,8); ink(c,RED,3); ell(c,138,70,11,8); ink(c,RED,3); ell(c,136,128,11,8); ink(c,RED,3)

def desk(c,w=700,h=160):
    rrect(c,-w/2,0,w,h,18); ink(c,(0.62,0.42,0.26),6)
    c.rectangle(-w/2+6,14,w-12,10); fillc(c,(0.75,0.55,0.35))

def red_phone(c,t=0.0,lifted=0.0,ringing=0.0):
    lw=4
    # cordon
    c.move_to(-50,30)
    for k in range(20): c.line_to(-50-k*4,30+8*math.sin(k*1.6)+k*1.5)
    line(c,OUT,3)
    c.move_to(-75,40); c.curve_to(-70,-10,70,-10,75,40); c.line_to(80,55); c.line_to(-80,55); c.close_path(); ink(c,RED,lw)
    ell(c,0,22,24,20); ink(c,(0.96,0.95,0.92),3)
    for k in range(8):
        a=k*0.7-1.2; ell(c,math.cos(a)*14,22+math.sin(a)*12,3.5,3.5); fillc(c,(0.6,0.6,0.6))
    ly=-lifted*70; lr=-lifted*0.3
    c.save(); c.translate(0,-15+ly); c.rotate(lr)
    caps(c,-55,0,55,0,10); ink(c,RED,lw); ell(c,-58,4,20,13); ink(c,RED,lw); ell(c,58,4,20,13); ink(c,RED,lw)
    c.restore()
    if ringing>0:
        for k in range(3):
            ph=(t*2.5+k/3)%1; r=90+ph*80
            for sgn in (-1,1):
                c.arc(0,0,r,(-math.pi/2)+sgn*0.6-0.3,(-math.pi/2)+sgn*0.6+0.3) if False else c.arc(0,0,r,-math.pi/2+sgn*0.9-0.25,-math.pi/2+sgn*0.9+0.25)
                c.set_source_rgba(*RED,(1-ph)*ringing); c.set_line_width(7); c.set_line_cap(1); c.stroke()

def newspaper(c,t=0.0):
    lw=5
    c.save(); c.rotate(-0.05)
    rrect(c,-300,-380,600,760,14); ink(c,CREAM,lw)
    c.select_font_face("Lilita One",0,0); c.set_font_size(54); c.set_source_rgb(*OUT)
    s="LA GAZETTE — 1955"; e=c.text_extents(s); c.move_to(-e[4]/2,-310); c.show_text(s)
    c.rectangle(-270,-290,540,5); fillc(c,OUT)
    # pub encadrée
    rrect(c,-250,-250,500,520,14); c.set_source_rgb(*OUT); c.set_line_width(5); c.set_dash([14,9]); c.stroke(); c.set_dash([])
    c.save(); c.translate(-70,-215); c.scale(0.7,0.7); santa(c,t,wave=0,body=False); c.restore()
    c.set_font_size(64); c.set_source_rgb(*RED)
    for k,s in enumerate(("APPELLE","LE PÈRE NOËL !")):
        e=c.text_extents(s); c.move_to(-e[4]/2,-0+k*72); c.show_text(s)
    # icône téléphone + numéro
    c.save(); c.translate(-150,190); c.scale(0.55,0.55); red_phone(c,t); c.restore()
    c.set_font_size(58); c.set_source_rgb(*OUT); c.move_to(-90,215); c.show_text("N° : ? ? ? ?")
    for y in (300,330):
        c.rectangle(-270,y,540,10); fillc(c,(0.75,0.73,0.70))
    c.restore()

def radar(c,t=0.0,blip=1.0,r=170):
    lw=6
    c.arc(0,0,r+18,0,7); ink(c,(0.75,0.78,0.82),lw)
    c.arc(0,0,r,0,7); g=cairo.RadialGradient(0,0,10,0,0,r); g.add_color_stop_rgb(0,0.25,0.75,0.55); g.add_color_stop_rgb(1,0.08,0.40,0.32); ink(c,g,lw)
    c.set_source_rgba(0.7,1,0.85,0.45); c.set_line_width(2.5)
    for k in (0.33,0.66): c.arc(0,0,r*k,0,7); c.stroke()
    c.move_to(-r,0); c.line_to(r,0); c.move_to(0,-r); c.line_to(0,r); c.stroke()
    a=t*2.2
    c.move_to(0,0); c.arc(0,0,r-3,a-0.8,a); c.close_path()
    g=cairo.LinearGradient(0,0,math.cos(a)*r,math.sin(a)*r); g.add_color_stop_rgba(0,0.6,1,0.8,0.0); g.add_color_stop_rgba(1,0.6,1,0.8,0.55); c.set_source(g); c.fill()
    if blip>0:
        bx,by=r*0.45*math.cos(t*0.5),r*0.45*math.sin(t*0.5)-20
        c.arc(bx,by,10+4*math.sin(t*8),0,7); fillc(c,GOLD,blip)
        c.arc(bx,by,22+(t*30)%20,0,7); c.set_source_rgba(*GOLD,0.5*blip); c.set_line_width(3); c.stroke()

def reindeer(c,t=0.0,nose=False):
    lw=4; ph=t*10
    for k,(x0,dx) in enumerate(((20,1),(35,-1),(75,1),(90,-1))):
        a=0.5*math.sin(ph+k*1.5)
        caps(c,x0,45,x0+math.sin(a)*30,45+math.cos(a)*30,6); ink(c,(0.45,0.28,0.15),lw)
    ell(c,55,40,45,24); ink(c,(0.65,0.42,0.24),lw)
    ell(c,60,48,25,12); fillc(c,(0.95,0.85,0.70))
    caps(c,92,30,108,0,9); ink(c,(0.65,0.42,0.24),lw)
    ell(c,118,-6,20,15); ink(c,(0.65,0.42,0.24),lw)
    for sgn in (-1,1):
        c.move_to(110+sgn*6,-18); c.line_to(106+sgn*14,-48); c.move_to(108+sgn*10,-32); c.line_to(96+sgn*18,-40); c.move_to(107+sgn*12,-40); c.line_to(118+sgn*14,-52)
        line(c,(0.35,0.22,0.12),5)
    ell(c,124,-10,3,4); fillc(c,OUT)
    ell(c,137,-4,6,5); ink(c,(0.95,0.15,0.2) if nose else (0.3,0.2,0.15),2.5)
    c.move_to(10,35); c.curve_to(-5,30,-5,45,8,45); ink(c,(0.65,0.42,0.24),lw)

def sleigh(c,t=0.0,catparams=None):
    lw=5
    # Père Noël assis (haut du corps)
    c.save(); c.translate(-30,-215); c.scale(0.85,0.85)
    ell(c,100,190,80,75); ink(c,RED,lw); santa(c,t,body=False); c.restore()
    if catparams is not None:
        c.save(); c.translate(70,-175); c.scale(1.3,1.3); cat(c,**catparams); c.restore()
    c.move_to(-120,-40); c.curve_to(-140,-120,-90,-130,-80,-90); c.line_to(150,-90); c.curve_to(170,-90,175,-40,150,10); c.line_to(-100,10); c.close_path(); ink(c,RED,lw)
    c.move_to(-95,-60); c.line_to(140,-60); line(c,GOLD,8)
    c.move_to(-130,40); c.line_to(150,40); c.curve_to(190,40,200,20,185,5); line(c,GOLD,10)
    for x in (-80,100): c.move_to(x,10); c.line_to(x,40); line(c,GOLD,8)

# ---------------- DÉCORS ----------------
def bg_outdoor(c,W,H,t=0.0):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.52,0.80,1.0); g.add_color_stop_rgb(0.6,0.80,0.92,1.0); g.add_color_stop_rgb(1,0.95,0.98,1.0); c.set_source(g); c.paint()
    rg=cairo.RadialGradient(W*0.8,H*0.12,20,W*0.8,H*0.12,420); rg.add_color_stop_rgba(0,1,0.97,0.8,0.9); rg.add_color_stop_rgba(1,1,0.97,0.8,0); c.set_source(rg); c.paint()
    for k,(x,y,s) in enumerate(((180,420,1.0),(760,300,0.8),(520,620,0.7),(950,700,0.9))):
        xx=(x+t*12*(k%2*2-1)*s)%(W+300)-150
        c.save(); c.translate(xx,y); c.scale(s,s)
        for cx,cy,r in ((0,0,50),(55,-20,62),(115,0,48),(60,15,50)): c.arc(cx,cy,r,0,7); c.close_path()
        c.set_source_rgba(1,1,1,0.95); c.fill(); c.restore()
    c.move_to(0,H*0.70); c.curve_to(W*0.3,H*0.64,W*0.55,H*0.74,W,H*0.66); c.line_to(W,H); c.line_to(0,H); c.close_path(); ink(c,(0.86,0.93,1.0),5)
    for x,y,s in ((110,1330,1.0),(220,1300,0.75),(900,1290,1.05),(1000,1330,0.8)):
        c.save(); c.translate(x,y); c.scale(s,s)
        rrect(c,-14,40,28,40,4); ink(c,BROWN,4)
        for k in range(3):
            w=110-k*28; yy=40-k*55
            c.move_to(-w/2-10,yy); c.line_to(0,yy-90); c.line_to(w/2+10,yy); c.close_path(); ink(c,(0.20,0.62,0.40),4)
            c.move_to(-w/4,yy-50); c.line_to(0,yy-90); c.line_to(w/4,yy-50); c.close_path(); fillc(c,WH)
        c.restore()
    c.move_to(0,H*0.80); c.curve_to(W*0.4,H*0.76,W*0.7,H*0.84,W,H*0.78); c.line_to(W,H); c.line_to(0,H); c.close_path(); ink(c,(0.97,0.99,1.0),5)
def bg_indoor(c,W,H,t=0.0):
    c.set_source_rgb(0.80,0.92,0.93); c.paint()
    c.set_source_rgba(1,1,1,0.35)
    for x in range(0,W,120): c.rectangle(x,0,60,H*0.78); c.fill()
    # fenêtre
    c.save(); c.translate(760,640); rrect(c,0,0,260,300,16); ink(c,(0.65,0.85,1.0),8)
    random.seed(4)
    for k in range(18):
        x=random.uniform(15,245); y=(random.uniform(0,300)+t*40)%290+5; c.arc(x,y,4,0,7); fillc(c,WH)
    c.move_to(130,0); c.line_to(130,300); c.move_to(0,150); c.line_to(260,150); line(c,OUT,7)
    c.restore()
    # guirlande
    c.move_to(-20,140)
    for k in range(12): c.curve_to(k*100+30,200,k*100+70,200,k*100+100,140)
    line(c,(0.2,0.55,0.3),8)
    for k in range(11):
        cols=[RED,GOLD,(0.3,0.6,1)]; ell(c,k*100+100-50+20,190,12,15); ink(c,cols[k%3],3)
    c.rectangle(0,H*0.78,W,H); ink(c,(0.70,0.55,0.42),6)
SNOW=None
def snow(c,W,H,t):
    global SNOW
    if SNOW is None:
        random.seed(11); SNOW=[(random.uniform(0,W),random.uniform(0,H),random.uniform(4,9),random.uniform(30,70)) for _ in range(40)]
    for x,y,r,s in SNOW:
        yy=(y+t*s*1.5)%H; xx=x+15*math.sin(t*0.8+y)
        c.arc(xx,yy,r,0,7); c.set_source_rgba(1,1,1,0.95); c.fill_preserve(); c.set_source_rgba(0.6,0.75,0.95,0.7); c.set_line_width(1.5); c.stroke()
