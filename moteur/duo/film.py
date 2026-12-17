# Gustave & Biscotte — moteur dialogue : python3 film.py test t1 t2 … | part a b out | music
import json,sys,os,subprocess,wave,re,numpy as np
from decor import *
from noel_cat import _pts
from pimousse import PI
FPS=30; L=json.load(open('lines.json')); DUR=L[-1]['end']+1.5; N=int(DUR*FPS); SR=24000
w_=wave.open('voix.wav'); V=np.frombuffer(w_.readframes(w_.getnframes()),np.int16).astype(np.float32)/32768
env=np.array([np.sqrt(np.mean(V[int(i/FPS*SR):int((i+1)/FPS*SR)]**2)) if int((i+1)/FPS*SR)<=len(V) else 0 for i in range(N+2)]); env=np.clip(env/(np.percentile(env[env>.005],88)+1e-6),0,1)**.8; env=np.convolve(env,[.25,.5,.25],'same')
s=lambda k:L[k]['start']; e=lambda k:L[k]['end']
def wd(k,word):
    z=lambda x:re.sub(r"[\W_]",'',x.lower())
    for w,a,b in L[k]['words']:
        if z(w).startswith(word) or (len(word)>5 and word in z(w)): return a
    raise SystemExit((k,word))
def pr(t,a,d=.35): return cl((t-a)/d)
def talk(t,who):
    for k,l in enumerate(L):
        if l['who']==who and l['start']-.02<=t<=l['end']+.02: return float(env[min(N,int(t*FPS))])
    return 0.
def speaker(t):
    r=L[0]['who']
    for l in L:
        if t>=l['start']-.08: r=l['who']
    return r
def lstart(t): return max(l['start'] for l in L if t>=l['start']-.08) if t>=L[0]['start'] else 0
def shadow(c,x,y,w,a=.28): c.save(); c.translate(x,y); c.scale(1,.15); c.arc(0,0,w,0,7); c.restore(); c.set_source_rgba(.15,.1,.3,a); c.fill()
def actor(c,fn,x,y,sc,t,who,pop=1.,pivot=50,fly=0.,lean=0.,**kw):
    """squash & stretch, petit bond quand il/elle prend la parole, respiration"""
    if pop<=.01: return
    m=talk(t,who); sp=speaker(t)==who; u=t-lstart(t) if sp else 9
    hop=math.sin(math.pi*cl(u/.28))*34 if sp else 0
    land=math.sin(math.pi*cl((u-.28)/.22))*.07 if sp else 0
    sy=1+.012*math.sin(t*3.2+(who=='B'))+.035*m-land+.05*math.sin(math.pi*cl(u/.28))*(sp); sx=2-sy
    b=back(pop); shadow(c,x,y+4,sc*(36 if who=='G' else 23)*min(1,pop)*(1-fly*.0012))
    ph=0 if who=='G' else 1.4
    kw.setdefault('look',((2.6,1.8) if who=='G' else (-2.6,-1.8)) if not sp else ((1.2,.5) if who=='G' else (-1.2,-.6))); blink=1. if ((t+ph)%3.4)<.12 else 0.
    c.save(); c.translate(x,y-hop*sc/4.5-fly); c.rotate(lean+.03*math.sin(t*2.2+ph)+(.05*(m-.3) if sp else 0)*(1 if who=='G' else -1)); c.scale(sx*b,sy*b); fn(c,0,0,sc,t=t,mouth=m,blink=blink,**kw); c.restore()
def G(c,x,y,sc,t,**k): actor(c,GN,x,y,sc,t,'G',**{'arm':.35+.0*t,**k})
def B(c,x,y,sc,t,**k): actor(c,PI,x,y,sc,t,'B',**k)
def ga(t,a=.35,b=2.0): return lerp(a,b,eio((math.sin(t*4.2)+1)/2)) if speaker(t)=='G' else .35
def wa(t,hi=.55): return (.15+hi*(.5+.5*math.sin(t*6))) if speaker(t)=='B' else 0.
# ---------- fonds mis en cache
_C={}
def cached(key,draw):
    if key not in _C:
        S=cairo.ImageSurface(cairo.FORMAT_RGB24 if key[0]!='_' else cairo.FORMAT_ARGB32,W,H); q=cairo.Context(S); draw(q); _C[key]=S
    return _C[key]
def lay(c,S,z=1.,dx=0,dy=0):
    c.save(); c.translate(W/2+dx,H*.45+dy); c.scale(z,z); c.translate(-W/2,-H*.45); c.set_source_surface(S,0,0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.paint(); c.restore()
def b_sky(q): sky(q); aurora(q); peaks(q,1010)
def b_mid(q): hills(q,1000,26,1,(.80,.75,.88),P['lavande']); home(q,215,1065,.92,P['rouge']); home(q,880,1075,.98,P['or']); fir(q,470,1030,.8); fir(q,625,1040,1.05)
def b_fore(q): hills(q,1120,14,4,(.97,.95,1),P['brume']); gift(q,110,1545,1.25,P['rouge'],GLD); gift(q,250,1600,.95,P['lavande'],(1,.95,.9)); gift(q,960,1570,1.2,P['or'],P['rouge']); fir(q,820,1800,1.9); fir(q,60,1890,2.0)
def b_close(q):
    g=cairo.RadialGradient(W/2,800,60,W/2,900,1250); g.add_color_stop_rgb(0,.93,.70,.70); g.add_color_stop_rgb(.45,*P['mauve']); g.add_color_stop_rgb(1,*P['nuit']); q.set_source(g); q.paint()
    r=random.Random(3)
    for k in range(34): x,y,rr=r.uniform(0,W),r.uniform(0,H),r.uniform(25,90); glow(q,x,y,rr,(GLD,P['rose'])[k%2],.35)
def b_dark(q):
    g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,.10,.07,.17); g.add_color_stop_rgb(1,*P['nuit']); q.set_source(g); q.paint()
    for x,col in ((330,(1,.9,.65)),):
        g=cairo.LinearGradient(0,0,0,1200); g.add_color_stop_rgba(0,*col,.42); g.add_color_stop_rgba(1,*col,.12); _pts(q,[(x-70,-10),(x+70,-10),(x+330,1190),(x-330,1190)]); q.set_source(g); q.fill()
        ell(q,x,1190,330,58); fillc(q,col,.34)
def b_room(q):
    q.set_source_rgb(*P['mauve']); q.paint()
    for x in range(0,W,120): q.rectangle(x,0,60,1130); fillc(q,(1,1,1),.05)
    rrect(q,600,420,330,380,16); ink(q,P['prune'],9); rrect(q,622,442,286,336,8); g=cairo.LinearGradient(0,440,0,780); g.add_color_stop_rgb(0,*P['nuit']); g.add_color_stop_rgb(1,*P['lavande']); ink(q,g,6); q.move_to(765,442); q.line_to(765,778); q.move_to(622,610); q.line_to(908,610); line(q,P['prune'],14)
    q.rectangle(0,1130,W,H); g=cairo.LinearGradient(0,1130,0,H); g.add_color_stop_rgb(0,.62,.40,.44); g.add_color_stop_rgb(1,*P['prune']); ink(q,g,6); ell(q,W/2,1240,500,100); ink(q,P['rouge'],6); ell(q,W/2,1240,430,80); q.set_source_rgb(*GLD); q.set_line_width(5); q.stroke()
def b_city(q):
    sky(q); aurora(q); r=random.Random(8)
    for k in range(9):
        x=k*135-40; hh=r.uniform(150,290); rrect(q,x,1060-hh,128,hh+40,4); ink(q,(P['rouge'],P['or'],P['brume'],P['lavande'],P['rose'])[k%5],5); _pts(q,[(x-10,1064-hh),(x+64,1000-hh),(x+138,1064-hh)]); ink(q,(.95,.93,.99),5)
        for i in range(2):
            for j in range(2): rrect(q,x+20+i*54,1090-hh+j*66,34,40,4); ink(q,GLD if r.random()>.25 else P['violet'],4)
    hills(q,1090,6,2,(.95,.92,.99),P['brume'])
def lay_out(c,u,t): lay(c,cached('sky',b_sky),1+.03*u); lay(c,cached('_mid',b_mid),1+.05*u)
# ---------- plans
CAM=[1.0]
def sc0(c,t,u):  # chat géant qui surgit
    z=1+.07*eio(u); lay(c,cached('sky',b_sky),1+.03*u)
    p=back(pr(t,wd(0,'chat')-.25,.6),1.3); 
    c.save(); c.translate(650,lerp(1300,600,p)); c.scale(1.15,1.15); c.rotate(.03*math.sin(t*2)); yule(c,t,(-.3,.7),mouth=.85*eio(pr(t,wd(0,'dévore')-.1,.2))*(.7+.3*math.sin(t*15)) if t>wd(0,'dévore')-.1 else 0); c.restore()
    lay(c,cached('_mid',b_mid),1+.05*u); lay(c,cached('_fore',b_fore),z)
    G(c,235,1185,4.0,t,arm=2.5 if t<s(0)+1.1 else ga(t,1.2,2.6),mood='surprised' if t>wd(0,'dévore')-.1 else 'joy',pop=pr(t,-.25,.4))
def duo_bg(c,t,u): lay_out(c,u,t); lay(c,cached('_fore',b_fore),1+.07*eio(u))
def sc1(c,t,u):  # Biscotte arrive en volant
    duo_bg(c,t,u); p=eo(pr(t,s(1)-.32,.55)); fly=(1-p)*720
    G(c,290,1180,4.5,t,mood='calm' if t<wd(1,'encore') else 'angry',look=(3,-3*(1-p)))
    c.save(); c.translate((1-p)*260,0); B(c,740,1185,4.9,t,mood='surprised' if t<wd(1,'gustave')-.05 else 'doubt',wing=1. if p<.97 else wa(t,.4),fly=fly)
    if p<.995: # elle descend accrochée à un ballon étoile
        bx,by=830,1180-fly-560; c.move_to(812,1180-fly-185); c.curve_to(850,by+260,810,by+190,bx,by+80); line(c,WH,5); star(c,bx,by,95,(.98,.80,.40))
    c.restore()
    if p>=.995:
        v=pr(t,s(1)+.2,.9); bx,by=830-60*v,620-900*eio(v)
        if v<1: star(c,bx,by,95,(.98,.80,.40))
def sc2(c,t,u):
    duo_bg(c,t,u); p=pr(t,wd(2,'islande')-.2,.4)
    if p>0: # drapeau-panneau : carte d'Islande stylisée
        c.save(); c.translate(560,455); c.scale(.85*back(p),.85*back(p)); c.rotate(.02*math.sin(t*2)); glow(c,0,0,330,GLD,.35)
        pts=[(-190,-20),(-150,-84),(-118,-40),(-92,-96),(-60,-52),(-10,-92),(60,-98),(130,-80),(176,-28),(160,30),(90,72),(10,92),(-70,76),(-120,50),(-176,44),(-140,10)]
        _pts(c,[(x*1.25,y*1.25+14) for x,y in pts]); c.set_source_rgba(.1,.06,.2,.35); c.fill(); _pts(c,[(x*1.25,y*1.25) for x,y in pts]); ink(c,(.97,.95,1),8)
        for x,y in ((40,20),(90,-40),(-40,-20)): _pts(c,[(x-34,y+24),(x,y-32),(x+34,y+24)]); ink(c,P['lavande'],5)
        ell(c,-128,44,13,13); ink(c,P['rouge'],5); c.restore()
    G(c,300,1180,4.6,t,arm=ga(t,1.5,2.5),mood='smug' if t>wd(2,'chat')-.1 else 'joy'); B(c,740,1185,4.8,t,mood='doubt')
def sc3(c,t,u):  # gros plan livre
    lay(c,cached('close',b_close),1+.06*u); wow=t>wd(3,'oh')-.08; z=1+.05*eio(u)+.06*back(pr(t,wd(3,'oh')-.08,.3))
    c.save(); c.translate(W/2,800); c.scale(z,z); c.translate(-W/2,-800)
    if wow:
        for k in range(14): a=k*math.pi/7+t*.3; _pts(c,[(540+300*math.cos(a-.05),720+300*math.sin(a-.05)),(540+1500*math.cos(a-.09),720+1500*math.sin(a-.09)),(540+1500*math.cos(a+.09),720+1500*math.sin(a+.09)),(540+300*math.cos(a+.05),720+300*math.sin(a+.05))]); fillc(c,GLD,.16)
    B(c,530,1230,11.5,t,book=not wow,look=(3*math.sin(t*7),3.5) if not wow else (0,0),mood='surprised' if wow and t<wd(3,'oh')+.7 else ('happy' if wow else 'calm'),wing=1. if wow else 0); c.restore()
def sc4(c,t,u):  # il rôde / regarde par la fenêtre
    lay(c,cached('sky',b_sky),1+.03*u); k5=t>=s(5)-.1
    if not k5:
        x=lerp(-250,600,eio(pr(t,s(4)+.3,e(4)-s(4)))); y=600+18*abs(math.sin(t*4))
        c.save(); c.translate(x,y); c.rotate(.05*math.sin(t*4)); c.scale(1.02,1.02); yule(c,t,(1,.3)); c.restore()
        if t>wd(4,'yeux'):
            for q in (-92,92): glow(c,x+q,y-24,230,GLD,.35+.15*math.sin(t*8))
    else:
        c.save(); c.translate(lerp(600,790,eo(pr(t,s(5)-.1,.6))),lerp(600,760,eo(pr(t,s(5)-.1,.6)))); c.rotate(.16*eo(pr(t,s(5),.5))); yule(c,t,(-.8+.5*math.sin(t*3),1),smile=0); c.restore()
    lay(c,cached('_mid',b_mid),1+.05*u); lay(c,cached('_fore',b_fore),1+.07*u)
    G(c,255,1190,3.8,t,arm=ga(t,1.2,2.4),mood='smug' if not k5 else 'angry'); B(c,560 if k5 else 780,1195,4.3,t,mood='happy' if k5 else 'shy',wing=wa(t,.9),pop=1)
def sc6(c,t,u):  # dispute en gros plan
    lay(c,cached('close',b_close),1+.06*u); m=t<s(7)-.05
    G(c,290,1290 if not m else 1330,6.6 if m else 5.6,t,mood='angry' if t<s(7)+.5 else 'smug',arm=2.1+.3*math.sin(t*14) if m else .35); B(c,770,1310,6.2 if m else 7.2,t,mood='shy' if t<wd(7,'vas')-.1 else 'calm',look=(-2,2) if m else (-2,0),wing=.5 if t>wd(7,'vas') else 0.)
def bubble(c,x,y,r,draw,p,t,tail):
    if p<=0: return
    b=back(p); 
    for k,(q,rr) in enumerate(((.72,16),(.45,26))): c.arc(lerp(x,tail[0],q),lerp(y,tail[1],q),rr*b,0,7); c.close_path(); ink(c,(1,.97,.95),6)
    c.save(); c.translate(x,y+6*math.sin(t*2.5)); c.scale(b,b)
    c.new_path()
    for k in range(9): a=k*2*math.pi/9; c.new_sub_path(); c.arc(math.cos(a)*r*.72,math.sin(a)*r*.6,r*.42,0,7)
    c.set_source_rgb(*OUT); c.set_line_width(13); c.stroke_preserve(); c.set_source_rgb(1,.97,.95); c.fill(); ell(c,0,0,r*.9,r*.8); fillc(c,(1,.97,.95)); draw(c); c.restore()
def cross(c,p):
    for k,(a,b) in enumerate((((-100,-90),(100,90)),((100,-90),(-100,90)))):
        q=eo(cl(p*2-k)); 
        if q>0:
            c.move_to(*a); c.line_to(lerp(a[0],b[0],q),lerp(a[1],b[1],q)); line(c,OUT,34); c.move_to(*a); c.line_to(lerp(a[0],b[0],q),lerp(a[1],b[1],q)); line(c,P['rouge'],22)
def sc8(c,t,u):  # suspense
    lay(c,cached('dark',b_dark),1+.04*u); fin=t>wd(12,'vêtements')-.25
    if fin:
        p=pr(t,wd(12,'vêtements')-.25,.4); c.save(); c.translate(590,500); glow(c,0,0,520,GLD,.6*p)
        for k in range(12): a=k*math.pi/6+t*.4; _pts(c,[(0,0),(700*math.cos(a-.1),700*math.sin(a-.1)),(700*math.cos(a+.1),700*math.sin(a+.1))]); fillc(c,GLD,.13*p)
        c.scale(back(p)*1.9,back(p)*1.9); c.rotate(.05*math.sin(t*4)); jumper(c); c.restore()
    else:
        p=pr(t,s(9)-.05,.3)
        if t<s(11)-.05: bubble(c,690,600,200,lambda q:(bowl(q,1.5),cross(q,pr(t,s(10),.3))),p,t,(760,935))
        else: bubble(c,690,600,200,lambda q:(choc(q,1.3),cross(q,pr(t,s(12),.3))),pr(t,s(11)-.05,.3),t,(760,935))
    G(c,330,1185,4.8,t,arm=2.2 if t<s(9) else (2.5 if fin else 1.4+.5*math.sin(t*12)*(speaker(t)=='G')),mood='smug' if t<s(9)-.1 else ('joy' if fin else 'angry'),look=(0,0) if t<s(9)-.2 else (3,-1))
    B(c,770,1185,4.9,t,pop=pr(t,s(8)+.1,.4),mood='calm' if t<s(9)-.1 else ('surprised' if fin else 'happy' if speaker(t)=='B' else 'shy'),wing=1. if fin else wa(t,.7))
def sc13(c,t,u):
    lay(c,cached('close',b_close),1+.05*u); B(c,700,1195,6.9,t,mood='happy' if t<s(14) else 'shy',wing=1. if t<s(14) else .1)
    x=lerp(-260,240,back(pr(t,s(14)-.12,.35))); 
    if t>s(14)-.15: G(c,x,1200,5.2,t,mood='angry',arm=2.2+.5*math.sin(t*13),lean=.10)
def sc15(c,t,u):  # la chaussette
    k16=t>=s(16)-.08; k17=t>=s(17)-.05
    lay(c,cached('sky',b_sky),1+.03*u); lay(c,cached('_mid',b_mid),1+.05*u)
    if k16:
        p=eo(pr(t,s(16)-.08,.4)); sh=eo(pr(t,s(17)-.05,.5)); c.save(); c.translate(lerp(1250,815,p)+sh*55,545-40*sh); c.rotate(.10*sh+.015*math.sin(t*30)*p); c.scale(.8,.8); yule(c,t,(-1,.2),mouth=.35,scared=1); c.restore()
    lay(c,cached('_fore',b_fore),1+.05*u)
    p=back(pr(t,wd(15,'chaussettes')-.2,.45)); ss=lerp(2.0,1.15,eo(pr(t,s(16)-.08,.4)))
    if k17: ss=lerp(1.15,.62,back(pr(t,wd(17,'toute')-.1,.35)))
    sx,sy=lerp(540,390,eo(pr(t,s(16)-.1,.4))),lerp(590,500,eo(pr(t,s(16)-.1,.4)))+12*math.sin(t*2.5)
    glow(c,sx,sy,460,GLD,.75*eo(pr(t,s(16)-.05,.3)))
    if k16:
        for k in range(12): a=k*math.pi/6-t*.5; spark(c,sx+math.cos(a)*(235 if not k17 else 160),sy+math.sin(a)*(235 if not k17 else 160),22+9*math.sin(t*6+k))
    c.save(); c.translate(sx-15*ss,sy); c.rotate(.12*math.sin(t*3)); sock(c,ss*max(.01,p),0); c.restore()
    G(c,290,1185,4.4,t,arm=2.7 if k16 and not k17 else .35,mood='joy' if k16 else 'calm',look=(1,-3) if not k16 else (2,-1)); B(c,700,1190,4.7,t,mood='happy' if k17 else ('shy' if not k16 else 'surprised'),wing=wa(t,.8),look=(-2,-3))
def sc18(c,t,u):  # statue
    lay(c,cached('city',b_city),1+.05*u); on=eio(pr(t,wd(18,'statue')-.5,1.1))
    c.save(); c.translate(600,1105); c.scale(1.28,1.28); glow(c,0,-260,520,P['or'],.5*on); statue(c,t,on); c.restore()
    cous=t>wd(18,'cousin')-.5
    G(c,235,1200,4.2,t,arm=2.5 if not cous else 1.5,mood='joy' if not cous else 'smug'); B(c,850,1205,4.3,t,mood='happy' if not cous else 'doubt',wing=.8*(not cous))
def sc19(c,t,u):
    g0=wd(19,'peur')-.15
    if t<g0: lay(c,cached('close',b_close),1+.05*u); B(c,530,1250,11.5,t,mood='doubt',look=(-3,1)); return
    lay(c,cached('room',b_room),1+.03*u); p=pr(t,g0,.12); x=lerp(1300,700,eo(pr(t,g0,.9)))
    c.save(); c.translate(x,1215); c.scale(-1.25,1.25); vacuum(c,t); c.restore()
    c.save(); c.translate(3*math.sin(t*60),0); G(c,235,1190,4.4,t,mood='surprised',look=(3,0),arm=2.9+.15*math.sin(t*40),lean=-.12); c.restore()
    for k in range(4): a=-2.4+k*.35; c.move_to(235+190*math.cos(a),800+190*math.sin(a)); c.line_to(235+240*math.cos(a),800+240*math.sin(a)); line(c,WH,9)
def sc20(c,t,u):
    lay(c,cached('close',b_close),1+.05*u); G(c,330,1290,6.2,t,mood='angry',arm=1.9+.7*math.sin(t*12),lean=.04); B(c,790,1300,6.6,t,mood='happy',wing=.35+.2*math.sin(t*16))
def sc21(c,t,u):
    duo_bg(c,t,u); last=t>=s(22)-.05
    p=back(pr(t,wd(21,'chaussettes')-.15,.4)); 
    if p>.01: c.save(); c.translate(530,560); glow(c,0,-20,260,GLD,.5); c.rotate(.14*math.sin(t*3.5)); sock(c,.85*p); c.restore()
    if last: # deux yeux géants derrière les maisons
        q=eo(pr(t,s(22)+.1,.5))
    G(c,270,1185,4.7,t,mood='joy' if not last else 'smug',arm=.35 if not last else 2.1+.3*math.sin(t*6)); gift(c,760,1200,1.75,P['rouge'],GLD); B(c,760,1040,4.8,t,mood='happy' if not last else 'shy',wing=1. if not last else .2,look=(0,0))
SC=[(0,sc0),(s(1)-.12,sc1),(s(2)-.1,sc2),(s(3)-.12,sc3),(s(4)-.1,sc4),(s(6)-.06,sc6),(s(8)-.12,sc8),(s(13)-.2,sc13),(s(15)-.2,sc15),(s(18)-.15,sc18),(s(19)-.25,sc19),(s(20)-.12,sc20),(s(21)-.22,sc21)]
HARD={5,10,11}   # coupes franches (rythme comique)
# ---------- texte
NAVY=P['nuit']; PNK=(.98,.72,.80)
def font(c,z): c.select_font_face("Lilita One",0,0); c.set_font_size(z)
def big(c,txt,cx,y,z,col,t,t0,t1,pop=.3,rot=-.03):
    p=pr(t,t0,pop); a=1-pr(t,t1-.2,.2)
    if p<=0 or a<=0: return
    font(c,z); w=c.text_extents(txt)[4]
    if w>800: z*=800/w; font(c,z); w=800
    b=back(p,2.4); c.save(); c.translate(cx,y); c.rotate(rot); c.scale(b,b); c.new_path(); c.move_to(-w/2,z*.35); c.text_path(txt); pa=c.copy_path(); c.new_path()
    c.save(); c.translate(0,z*.08); c.append_path(pa); c.set_source_rgba(.08,.04,.16,.5*a); c.set_line_width(z*.2); c.set_line_join(1); c.stroke(); c.restore()
    c.append_path(pa); c.set_source_rgba(*NAVY,a); c.set_line_width(z*.19); c.set_line_join(1); c.stroke_preserve(); g=cairo.LinearGradient(0,-z*.4,0,z*.4); g.add_color_stop_rgba(0,*[min(1,v+.14) for v in col],a); g.add_color_stop_rgba(1,*col,a); c.set_source(g); c.fill(); c.restore()
def titles(c,t):
    Y=(1,.80,.45); R=(.95,.42,.50); X=510
    big(c,"ATTENDS…",X,265,150,Y,t,s(0)-.1,wd(0,'noël')-.1); big(c,"UN CHAT GÉANT",X,250,125,Y,t,wd(0,'chat')-.1,SC[1][0])
    big(c,"EN ISLANDE",X,235,130,Y,t,wd(2,'islande')-.1,SC[3][0])
    big(c,"OH !",X,300,190,Y,t,wd(3,'oh')-.05,wd(3,'vraie')-.1); big(c,"UNE VRAIE LÉGENDE",X,300,100,Y,t,wd(3,'vraie')-.05,SC[4][0])
    big(c,"MIAOU.",X,240,170,R,t,s(4)-.02,wd(4,"immense")-.35); big(c,"LE CHAT DE NOËL",X,220,105,Y,t,wd(4,"immense")-.3,s(5)-.1)
    big(c,"HÉ.",X,320,230,R,t,s(6)-.05,s(7)-.1)
    big(c,"IL MANGE TOUS CEUX",X,250,90,WH,t,wd(8,'mange')-.1,s(9)-.1); big(c,"QUI N'ONT PAS REÇU…",X,370,90,Y,t,wd(8,'reçu')-.5,s(9)-.1)
    big(c,"DES VÊTEMENTS NEUFS !",X,290,90,Y,t,wd(12,'vêtements')-.05,SC[7][0])
    a0=wd(13,'abonner')-.3; p=pr(t,a0,.3); a=1-pr(t,s(14)+.8,.2)
    if p>0 and a>0:
        b=back(p)*(1+.03*math.sin(t*7)); c.save(); c.translate(X,370); c.scale(b,b); rrect(c,-300,-74,600,148,74); c.set_source_rgba(*P['rouge'],a); c.fill_preserve(); c.set_source_rgba(*NAVY,a); c.set_line_width(12); c.stroke(); font(c,92); w=c.text_extents("ABONNE-TOI")[4]; c.move_to(-w/2,32); c.set_source_rgba(1,1,1,a); c.show_text("ABONNE-TOI"); c.restore()
    big(c,"ÇA TE SAUVE LA VIE !",X,255,100,Y,t,wd(16,'sauvent')-.15,s(17)-.05); big(c,"MÊME UNE TOUTE PETITE",X,255,84,Y,t,wd(17,'même')-.05,SC[9][0])
    big(c,"REYKJAVIK",X,255,140,Y,t,wd(18,'reykjavik')-.1,wd(18,'classe')-.3); big(c,"C'EST MON COUSIN",X,255,105,Y,t,wd(18,'cousin')-.4,SC[10][0])
    big(c,"TU AS DÉJÀ REÇU",X,265,100,WH,t,wd(21,'déjà')-.2,s(22)+.0); big(c,"DES CHAUSSETTES ?",X,390,110,Y,t,wd(21,'chaussettes')-.1,s(22)); big(c,"DIS OUI.",X,300,190,Y,t,s(22)-.02,wd(22,"miaou")-.02); big(c,"MIAOU.",X,300,180,R,t,wd(22,"miaou")-.02,DUR+9)
CH=[]
for l in L:
    cur=[]; n_=0
    for w in l['words']:
        if cur and (len(cur)>=4 or n_+len(w[0])>20): CH.append((l['who'],cur)); cur=[]; n_=0
        if not re.search(r'\w',w[0]) and cur: cur[-1]=[cur[-1][0]+' '+w[0],cur[-1][1],cur[-1][2]]; continue
        cur.append(w); n_+=len(w[0])+1
        if w[0][-1] in '.!?…' : CH.append((l['who'],cur)); cur=[]; n_=0
    if cur: CH.append((l['who'],cur))
for k in range(len(CH)-1): pass
def subs(c,t):
    best=None
    for k,(who,ch) in enumerate(CH):
        nx=CH[k+1][1][0][1]-.03 if k+1<len(CH) else 1e9
        if ch[0][1]-.04<=t<min(ch[-1][2]+.35,max(nx,ch[0][1]+.1)): best=(who,ch)
    if not best: return
    who,ch=best; z=58; col=(1,.80,.40) if who=='G' else PNK; ws=[w[0].upper() for w in ch]; font(c,z); sp=c.text_extents(" ")[4] or z*.25; tot=sum(c.text_extents(w)[4] for w in ws)+sp*(len(ws)-1)
    if tot>780: z*=780/tot; font(c,z); sp=c.text_extents(" ")[4]; tot=780
    x=510-tot/2; y=1290; rrect(c,x-30,y-z*.98,tot+60,z*1.42,z*.6); c.set_source_rgba(*NAVY,.72); c.fill_preserve(); c.set_source_rgba(*col,.9); c.set_line_width(4); c.stroke()
    for W_,w in zip(ws,ch):
        c.move_to(x,y); c.set_source_rgb(*(col if w[1]-.03<=t else WH)); c.show_text(W_); x+=c.text_extents(W_)[4]+sp
R_=random.Random(11); FL=[(R_.uniform(0,W),R_.uniform(0,H),R_.uniform(2,7),R_.uniform(50,130),R_.uniform(0,6)) for _ in range(75)]; SPK=[(R_.uniform(0,W),R_.uniform(60,1150),R_.uniform(9,24),R_.uniform(0,6)) for _ in range(26)]
def magic(c,t):
    for x,y,r,v,p in ([] if SC[10][0]<=t<SC[11][0] or SC[6][0]+.2<=t<SC[7][0] else FL): c.arc((x+24*math.sin(t*.9+p))%W,(y+v*t)%H,r,0,7); c.set_source_rgba(1,.98,1,.35+.08*r); c.fill()
    for x,y,r,p in SPK:
        a=max(0,math.sin(t*1.8+p))**2
        if a>.05: spark(c,x+10*math.sin(t*.5+p),y-8*t%40,r*(.6+.4*a),GLD if p>2 else (1,.93,.95),.8*a)
def b_vig(q):
    g=cairo.RadialGradient(W/2,820,700,W/2,900,1280); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,.08,.04,.18,.5); q.set_source(g); q.paint()
def shot(c,k,t): a=SC[k][0]; b=SC[k+1][0] if k+1<len(SC) else DUR; c.save(); SC[k][1](c,t,cl((t-a)/(b-a))); c.restore()
def frame(i):
    t=i/FPS; S=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(S); k=max(j for j,(a,_) in enumerate(SC) if t>=a); u=(t-SC[k][0])/.3
    if k and k not in HARD and u<1:
        shot(c,k-1,SC[k][0]-.01); r=eio(u)*1250; x,y=(W/2,820)
        c.save(); c.arc(x,y,r,0,7); c.clip(); shot(c,k,t); c.restore(); c.arc(x,y,r,0,7); c.set_source_rgba(*GLD,1-u*.6); c.set_line_width(26*(1-u)+6); c.stroke()
        for q in range(22): a=q*math.pi/11+u; spark(c,x+math.cos(a)*(r+20),y+math.sin(a)*(r+20),30*(1-u)+12,GLD,1-u*.5)
    else: shot(c,k,t)
    magic(c,t); c.set_source_surface(cached('_vig',b_vig),0,0); c.paint(); titles(c,t); subs(c,t); return S
def music():
    sr=44100; n=int(DUR*sr); mus=np.zeros(n+sr*2); fx=np.zeros(n+sr*2); rg=np.random.default_rng(1)
    def add(b,x,t0,g):
        a=int(max(0,t0)*sr); q=min(len(b),a+len(x)); b[a:q]+=x[:q-a]*g
    hz=lambda m:440*2**((m-69)/12); T=lambda d:np.arange(int(d*sr))/sr
    piz=lambda m,d=.35:(lambda t:(np.sin(2*np.pi*hz(m)*t)+.5*np.sin(4*np.pi*hz(m)*t)*np.exp(-t*8)+.2*np.sin(6*np.pi*hz(m)*t)*np.exp(-t*14))*np.exp(-t*11))(T(d))
    bell=lambda m:(lambda t:(np.sin(2*np.pi*hz(m)*t)+.4*np.sin(2*np.pi*hz(m)*2.76*t)*np.exp(-t*6))*np.exp(-t*4.5))(T(.9))
    bt=60/132; prog=[(48,64,67,72),(45,60,64,69),(50,62,65,69),(43,59,62,67)]; mel=[79,None,76,79,81,None,79,None,77,None,74,77,76,74,72,None,79,81,83,84,None,81,79,None,77,76,74,71,72,None,None,None]
    sus=(SC[6][0],s(12)); b=0
    while b*bt<DUR:
        t0=b*bt; ch=prog[(b//4)%4]; q=sus[0]<t0<sus[1]
        if q:
            if b%2==0: add(mus,piz(38+(b//2)%2,.5),t0,.55)
        else:
            add(mus,piz(ch[0] if b%2==0 else ch[0]+7,.4),t0,.5)
            if b%2: [add(mus,piz(m),t0,.17) for m in ch[1:]]
            for h_ in range(2):
                m=mel[(b*2+h_)%32]
                if m: add(mus,piz(m),t0+h_*bt/2,.24); add(mus,bell(m+12),t0+h_*bt/2,.05)
            x=rg.normal(0,1,int(.05*sr))*np.exp(-T(.05)*90); add(mus,np.diff(x,prepend=0),t0+bt/2,.05)
        b+=1
    for a in (SC[10][0],): # silence comique avant le gag
        i0,i1=int((s(19)-.35)*sr),int((wd(19,'peur')-.15)*sr); mus[i0:i1]*=.08
    def sw(f0,f1,d,k=6): t=T(d); f=f0*(f1/f0)**(t/d); return np.sin(2*np.pi*np.cumsum(f)/sr)*np.exp(-t*k)*np.minimum(1,t*200)
    boing=lambda:(lambda t:np.sin(2*np.pi*(190+120*np.sin(2*np.pi*9*t)*np.exp(-t*4))*t)*np.exp(-t*6))(T(.5))
    for j,(a,_) in enumerate(SC[1:],1):
        if j in HARD: continue
        t=T(.4); x=np.convolve(rg.normal(0,1,len(t)),np.ones(16)/16,'same')*np.sin(np.pi*t/.4)**2; add(fx,x,a-.06,.35); [add(fx,bell(96+q*3),a+.05+q*.05,.05) for q in range(4)]
    pop=lambda t0,g=.22: add(fx,sw(420,1100,.11,18),t0,g)
    for x in (s(0)-.1,wd(2,'islande')-.1,s(9)-.05,s(11)-.05,wd(15,'chaussettes')-.1,wd(13,'abonner')-.25,wd(21,'chaussettes')-.1,s(14)-.1): pop(x)
    tt=T(1.0); add(fx,np.sin(2*np.pi*(62-14*tt)*tt)*np.exp(-tt*3.5)+.25*np.convolve(rg.normal(0,1,len(tt)),np.ones(60)/60,'same')*np.exp(-tt*4)*4,wd(0,'chat')-.2,.5)
    tt=T(.8); add(fx,(np.sign(np.sin(2*np.pi*(70+12*np.sin(2*np.pi*27*tt))*tt))*.3+np.sin(2*np.pi*68*tt))*np.sin(np.pi*tt/.8),wd(0,'dévore'),.16)
    for x in (s(10),s(12)): add(fx,sw(260,110,.3,7),x,.25)
    for x in (s(6)-.05,s(20)-.1): add(fx,boing(),x,.3)
    for x in (wd(3,'oh')-.05,wd(12,'vêtements')-.1,s(16)-.05,wd(18,'statue')-.3): [add(fx,bell(m),x+q*.06,.13) for q,m in enumerate((84,88,91,96,100))]
    d=s(20)-.12-(wd(19,'peur')-.15); t=T(d); vac=sum(np.sin(2*np.pi*f*t)/k for k,f in ((1,118),(2,236),(3,354),(4,710)))*.4+np.convolve(rg.normal(0,1,len(t)),np.ones(5)/5,'same')*.6; add(fx,vac*np.minimum(1,t*8)*np.minimum(1,(d-t)*30),wd(19,'peur')-.15,.12)
    t=T(.5); add(fx,np.convolve(rg.normal(0,1,len(t)),np.ones(10)/10,'same')*(np.sin(2*np.pi*9*t)>0)*np.exp(-t*3),s(1)-.32,.3)
    [add(fx,bell(m),e(22)+.15+q*.11,.16) for q,m in enumerate((79,84,88,91))]
    vo=np.interp(np.arange(int(len(V)*sr/SR))*SR/sr,np.arange(len(V)),V); E=np.zeros(len(mus)); E[:len(vo)]=np.abs(vo); E=np.convolve(E,np.ones(6000)/6000,'same'); duck=1-.5*np.clip(E*14,0,1)
    mus=mus/np.abs(mus).max()*.26*duck; mix=mus+fx*.8; mix[:len(vo)]+=vo*1.15; mix=mix[:n]; mix[-sr:]*=np.linspace(1,0,sr)**.6; mix=np.tanh(mix*1.05)
    with wave.open('mix.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32000).astype(np.int16).tobytes())
if __name__=="__main__":
    m=sys.argv[1]
    if m=='test':
        for x in map(float,sys.argv[2:]): frame(int(x*FPS)).write_to_png(f'f_{x:05.1f}.png')
    elif m=='music': music()
    else:
        a,b=int(sys.argv[2]),min(N,int(sys.argv[3])); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-threads','1',sys.argv[4]],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(bytes(frame(i).get_data()))
        p.stdin.close(); p.wait(); print(a,b,N)
