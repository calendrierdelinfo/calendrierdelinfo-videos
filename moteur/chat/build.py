import cairocffi as cairo, numpy as np, json, math, subprocess, random, wave, sys, os, unicodedata, re
from art2 import *
W,H,FPS=1080,1920,30
WORDS=json.load(open(os.environ.get("WJ","words.json")))
def nz(s):
    s=unicodedata.normalize("NFD",s.lower()); s="".join(ch for ch in s if unicodedata.category(ch)!="Mn"); return re.sub(r"[^a-z0-9]","",s)
_cur=[0]
def wt(word,end=False):
    for i in range(_cur[0],len(WORDS)):
        if nz(WORDS[i][0])==nz(word) or (len(nz(word))>4 and nz(WORDS[i][0]).startswith(nz(word))):
            _cur[0]=i+1; return WORDS[i][2] if end else WORDS[i][1]
    raise SystemExit("mot introuvable: "+word)
T={}
for k,w in [('attends','Attends'),('direct','direct'),('erreur','erreur'),('on','On'),('y1955','1955'),('colorado','Colorado'),('magasin','magasin'),
 ('publie','publie'),('appelez','appelez'),('erreur2','erreur'),('numero','numéro.'),('telephone','téléphone'),('top','top'),('militaire','militaire'),
 ('urgence','urgence'),('colonel','colonel'),('shoup','Shoup'),('decroche','décroche'),('petite','petite'),('toi1','toi,'),('raccrocher','raccrocher'),
 ('joue','joue'),('explique','explique'),('radars','radars'),('toute','toute'),('soldats','soldats'),('traineau','traîneau'),('y1958','1958'),
 ('norad','NORAD'),('aujourdhui',"Aujourd'hui"),('decembre','décembre'),('centaines','centaines'),('monde','monde'),('michelle','Michelle'),
 ('toi','toi,'),('suivi','suivi'),('oui','Oui'),('non','non'),('dis','Dis-le'),('commentaire','commentaire'),('abonne','abonne-toi')]:
    T[k]=wt(w,end=(k=='numero'))
T['fin']=WORDS[-1][2]; DUR=T['fin']+1.8; N=int(DUR*FPS)
SC=[('A',0),('B',T['on']-0.15),('C',T['publie']-0.3),('D',T['numero']+0.05),('E',T['colonel']-0.25),('F',T['raccrocher']-0.6),
    ('G',T['toute']-0.25),('H',T['y1958']-0.3),('I',T['aujourdhui']-0.25),('J',T['centaines']-0.45),('K',T['toi']-0.6),('L',T['dis']-0.25)]
print({k:round(v,2) for k,v in T.items()},"durée",round(DUR,1))

def read_wav(p,sr=22050):
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-ar",str(sr),"-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.float32)
VO=read_wav(os.environ.get("VW","voix.wav")); SR=22050
env=np.array([np.sqrt(np.mean(VO[int(i/FPS*SR):int((i+1)/FPS*SR)]**2)) if int((i+1)/FPS*SR)<=len(VO) else 0 for i in range(N)])
env=np.clip(env/(np.percentile(env[env>0],92)+1e-6),0,1); MOUTH=np.convolve(env,[0.5,0.5],'same')
def cl(x): return max(0.0,min(1.0,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def eio(x): x=cl(x); return 3*x*x-2*x*x*x
def back(x,s=1.7): x=cl(x); x-=1; return x*x*((s+1)*x+s)+1
def pr(t,a,d=0.4): return cl((t-a)/d)
def lerp(a,b,u): return a+(b-a)*u
def sstart(k): return SC[k][1]
def send(k): return SC[k+1][1] if k+1<len(SC) else DUR

def catp(t,i,arm=0.3,**kw):
    m=float(MOUTH[min(i,N-1)]); blink=1.0 if (t%3.3)<0.12 else 0.0
    return dict(mouth=m,blink=blink,arm=arm,t=t,**kw)
def place(c,x,y,s): c.save(); c.translate(x,y); c.scale(s,s)
def shadow(c,x,y,w,a=0.22):
    c.save(); c.translate(x,y); c.scale(1,0.16); c.arc(0,0,w,0,7); c.set_source_rgba(0.2,0.25,0.5,a); c.fill(); c.restore()
def CAT(c,x,feet,s,p,pop=1.0,hop=True):
    if pop<=0.02: return
    t=p['t']; m=p['mouth']
    tilt=0.035*math.sin(t*2.1)+0.04*(m-0.3)
    b=abs(math.sin(t*3.0))*5 if hop else 0
    sq=back(pop,2.2); sx=lerp(0.6,1,sq)*(1+0.03*math.sin(t*3)); sy=lerp(1.3,1,sq)*(1-0.03*math.sin(t*3))
    shadow(c,x,feet+3,62*s*min(1,pop))
    c.save(); c.translate(x,feet-b); c.rotate(tilt); c.scale(s*sx*min(1,pop*3),s*sy*min(1,pop*3)); c.translate(-50,-123)
    shaded(c,lambda cc: cat(cc,**p),bbox=(10,0,95,125)); c.restore()
def SANTA(c,x,feet,s,t,wave=0.0,pop=1.0):
    if pop<=0.02: return
    sq=back(pop,2.0); shadow(c,x,feet+4,95*s)
    c.save(); c.translate(x,feet); c.scale(s*lerp(0.7,1,sq),s*lerp(1.2,1,sq)); c.translate(-100,-300)
    shaded(c,lambda cc: santa(cc,t,wave=wave),bbox=(0,0,200,300)); c.restore()

# ---------- scènes : (fond, avant-plan)
def A(c,t,i,u,fg):
    if not fg: bg_outdoor(c,W,H,t); return
    SANTA(c,700,1575,2.3,t,wave=eio(pr(t,0.3,0.5)))
    CAT(c,265,1595,3.4,catp(t,i,arm=2.4 if T['direct']-0.2<t<T['erreur']+0.7 else 0.35,look=(1.5,0)),pop=pr(t,0.0,0.5))
def B(c,t,i,u,fg):
    if not fg:
        g=cairo.LinearGradient(0,0,0,H); g.add_color_stop_rgb(0,0.55,0.80,1); g.add_color_stop_rgb(1,0.92,0.97,1); c.set_source(g); c.paint()
        mountains(c,W,H,980)
        c.rectangle(0,1300,W,H); fillc(c,(0.93,0.96,1)); return
    for k,(x,col,roof,sg) in enumerate(((60,(0.95,0.75,0.55),RED,None),(380,(0.55,0.80,0.80),(0.2,0.45,0.7),"GRAND MAGASIN"),(740,(0.98,0.90,0.70),(0.3,0.6,0.35),None))):
        hl=sg and t>T['magasin']-0.2
        sc=1.0+(0.06*back(pr(t,T['magasin']-0.2,0.4)) if hl else 0)
        c.save(); c.translate(x+150,1300); c.scale(sc,sc); c.translate(-150,-260); house(c,300 if not sg else 320,260,col,roof,t+k,sign=sg); c.restore()
    for x in (330,700): place(c,x,1300,1.0); lamp(c,t); c.restore()
    c.rectangle(0,1300,W,H); g=cairo.LinearGradient(0,1300,0,H); g.add_color_stop_rgb(0,0.97,0.99,1); g.add_color_stop_rgb(1,0.88,0.93,1); ink(c,g,5)
    wx=lerp(-120,300,eo(pr(t,sstart(1),1.6)))
    CAT(c,wx,1640,3.0,catp(t,i,arm=2.3 if t>T['colorado']-0.2 else 0.35,look=(2,-1)))
def Cn(c,t,i,u,fg):
    if not fg: bg_outdoor(c,W,H,t); return
    v=back(pr(t,sstart(2),0.6)); c.save(); c.translate(W/2-50,lerp(-600,900,v)); c.rotate(lerp(0.35,-0.03,v))
    c.save(); c.translate(14,18); rrect(c,-300,-380,600,760,14); c.set_source_rgba(0.1,0.1,0.3,0.25); c.fill(); c.restore()
    newspaper(c,t)
    if t>T['erreur2']-0.05:
        p=pr(t,T['erreur2']-0.05,0.25); c.save(); c.translate(60,205); c.rotate(-0.15); s=lerp(1.8,1,eo(p)); c.scale(s,s)
        c.select_font_face("Lilita One",0,0); c.set_font_size(120); e=c.text_extents("ERREUR !")
        rrect(c,-e[4]/2-25,-108,e[4]+50,132,14); c.set_source_rgba(1,1,1,0.85*min(1,p*2)); c.fill_preserve(); c.set_source_rgba(*RED,min(1,p*2)); c.set_line_width(12); c.stroke()
        c.move_to(-e[4]/2,0); c.show_text("ERREUR !"); c.restore()
    c.restore()
    CAT(c,850,1610,2.9,catp(t,i,arm=2.6 if T['appelez']-0.5<t else 0.35,look=(-2,-1)))
def D(c,t,i,u,fg):
    if not fg: control_room(c,W,H,t); return
    c.save(); c.translate(W/2,1430); desk(c,1000,600); c.restore()
    place(c,330,1395,0.9); c.rotate(-0.1); rrect(c,-110,-30,220,40,6); ink(c,(0.95,0.85,0.55),4); c.restore()
    place(c,W/2+170,1365,2.0); red_phone(c,t,0,1.0 if t>T['telephone']-0.2 else 0.0); c.restore()
    CAT(c,230,1442,3.2,catp(t,i,arm=2.2 if t>T['urgence']-0.3 else 0.35,surprised=1.0,look=(2,0)),pop=pr(t,sstart(3),0.5))
def E(c,t,i,u,fg):
    if not fg: control_room(c,W,H,t); return
    held=t>T['decroche']-0.1; v=eo(pr(t,sstart(4),0.5))
    place(c,720-100*3.0,1430-200*3.0+lerp(420,0,v),3.0); shaded(c,lambda cc: colonel(cc,t,phone=1.0 if held else 0.0,smile=0.0),bbox=(30,20,170,260)); c.restore()
    c.save(); c.translate(W/2,1430); desk(c,1000,600); c.restore()
    if not held: place(c,W/2+170,1365,2.0); red_phone(c,t,0,1.0); c.restore()
    if t>T['petite']-0.15:
        place(c,420,860,1.0); speech(c,"C'EST TOI,\nLE PÈRE NOËL ?",560,200,(200,170),pr(t,T['petite']-0.15,0.4)); c.restore()
    CAT(c,230,1442,3.2,catp(t,i,arm=0.35,look=(2,-1)))
def F(c,t,i,u,fg):
    if not fg: control_room(c,W,H,t); return
    place(c,W/2,700,1.55); radar(c,t,1.0 if t>T['radars']-0.4 else 0.0,170); c.restore()
    place(c,800-100*2.6,1430-200*2.6,2.6); shaded(c,lambda cc: colonel(cc,t,phone=1.0,smile=1.0),bbox=(30,20,170,260)); c.restore()
    c.save(); c.translate(W/2,1430); desk(c,1000,600); c.restore()
    CAT(c,250,1442,3.2,catp(t,i,arm=2.2 if t>T['explique']-0.3 else 0.35))
def G(c,t,i,u,fg):
    if not fg: control_room(c,W,H,t); return
    place(c,W/2,560,1.25); radar(c,t,1.0,170); c.restore()
    skins=[(1.0,0.82,0.68),(0.72,0.50,0.35),(0.95,0.74,0.58)]
    for k,x in enumerate((240,540,840)):
        p=max(0.0,back(pr(t,sstart(6)+0.15*k,0.5)))
        place(c,x-100*1.7,1440-210*1.7+lerp(250,0,p),1.7); shaded(c,lambda cc,k=k: soldier(cc,t+k,skin=skins[k],talk=abs(math.sin(t*5+k*2))*0.8),bbox=(30,20,170,260)); c.restore()
    c.save(); c.translate(W/2,1440); desk(c,1060,600); c.restore()
    place(c,W/2,1530,1.0); console(c,700,170,t); c.restore()
    CAT(c,W/2,1440,2.3,catp(t,i,arm=2.3 if t>T['traineau']-0.3 else 0.35),pop=pr(t,sstart(6)+0.4,0.5))
def Hb(c,t,i,u,fg):
    if not fg: bg_outdoor(c,W,H,t); return
    p=max(0.01,back(pr(t,T['y1958']-0.2,0.6),1.4))
    c.save(); c.translate(W/2,900); c.scale(p,p); c.rotate(0.03*math.sin(t*2)); shaded(c,lambda cc: badge(cc,t),bbox=(-200,-230,200,230)); c.restore()
    random.seed(7)
    for k in range(26):
        a=random.uniform(0,6.28); d=lerp(0,random.uniform(300,520),eo(pr(t,T['y1958'],1.2))); y0=900+math.sin(a)*d+pr(t,T['y1958'],3)*200
        c.save(); c.translate(W/2+math.cos(a)*d,y0); c.rotate(t*3+k); rrect(c,-10,-6,20,12,3); fillc(c,[RED,GOLD,(0.3,0.6,1),GREEN][k%4],1-pr(t,T['y1958']+1.6,0.8)); c.restore()
    CAT(c,820,1620,2.8,catp(t,i,arm=2.4,look=(-2,-1)))
def I(c,t,i,u,fg):
    if not fg:
        sky_sunset(c,W,H,t); mountains(c,W,H,1250)
        for k,(x,col) in enumerate(((0,(0.95,0.75,0.55)),(260,(0.55,0.80,0.80)),(520,(0.98,0.90,0.70)),(780,(0.85,0.65,0.80)))):
            place(c,x+20,1460,0.75); c.translate(0,-260); house(c,300,260,col,RED,t+k,chimney=True); c.restore()
        c.rectangle(0,1460,W,H); fillc(c,(0.96,0.95,1)); return
    v=pr(t,sstart(8),send(8)-sstart(8)); x=lerp(-200,520,eo(v)); y=900+25*math.sin(t*1.6)
    for k in range(18):
        kx=x-300-k*40; ky=y+40+16*math.sin(t*6+k); c.arc(kx,ky,10-k*0.45,0,7); c.set_source_rgba(1,0.9,0.4,max(0,0.95-k*0.05)); c.fill()
    for k in range(2):
        rx=x+330+k*250; c.move_to(x+280,y-110); c.line_to(rx+80,y-80); line(c,(0.45,0.28,0.15),5)
        place(c,rx,y-90+12*math.sin(t*7+k),1.55); reindeer(c,t+k*0.3,nose=(k==1)); c.restore()
    place(c,x,y,1.8); sleigh(c,t,catparams=catp(t,i,arm=2.3)); c.restore()
def J(c,t,i,u,fg):
    if not fg: control_room(c,W,H,t); return
    place(c,W/2,640,1.0); globe(c,t,250); c.restore()
    random.seed(4)
    for k in range(10):
        a=random.uniform(0,6.28); ph=(t*0.7+k/10)%1
        x0,y0=W/2+math.cos(a)*250,640+math.sin(a)*250; x1,y1=W/2+math.cos(a)*(260+ph*250),640+math.sin(a)*(260+ph*250)
        c.move_to(x0,y0); c.line_to(x1,y1); c.set_source_rgba(1,0.85,0.3,0.8*(1-ph)); c.set_line_width(6); c.set_line_cap(1); c.stroke()
        place(c,x1,y1,0.28); red_phone(c,t,0,0); c.restore()
    skins=[(0.72,0.50,0.35),(1.0,0.82,0.68),(0.85,0.62,0.45),(0.98,0.78,0.62)]
    shirts=[(0.9,0.3,0.35),(0.3,0.55,0.9),(0.3,0.7,0.45),(0.95,0.7,0.25)]
    for k,x in enumerate((150,400,680,930)):
        p=back(pr(t,sstart(9)+0.12*k,0.5))
        place(c,x-100*1.45,1440-210*1.45+lerp(250,0,p),1.45); shaded(c,lambda cc,k=k: soldier(cc,t+k,skin=skins[k],shirt=shirts[k],headset=True,phone=False,cap=False,talk=abs(math.sin(t*5+k*2))*0.8),bbox=(30,20,170,260)); c.restore()
    c.save(); c.translate(W/2,1440); desk(c,1080,600); c.restore()
    CAT(c,W/2,1440,2.3,catp(t,i,arm=2.3 if t>T['michelle']-0.3 else 0.35),pop=pr(t,sstart(9)+0.4,0.5))
def K(c,t,i,u,fg):
    if not fg: bg_outdoor(c,W,H,t); return
    SANTA(c,700,1575,2.3,t,wave=1.0 if t>T['oui']-0.3 else 0.0)
    CAT(c,265,1595,3.4,catp(t,i,arm=2.3 if t>T['toi']-0.2 else 0.35))
def L(c,t,i,u,fg):
    if not fg: bg_outdoor(c,W,H,t); return
    s=lerp(3.3,4.1,eo(pr(t,sstart(11),0.6)))
    CAT(c,W/2,1500,s,catp(t,i,arm=2.4+0.35*math.sin(t*9) if t>T['abonne']-0.2 else 0.35))
SCN={'A':A,'B':B,'C':Cn,'D':D,'E':E,'F':F,'G':G,'H':Hb,'I':I,'J':J,'K':K,'L':L}

def draw_scene(c,k,t,i):
    name=SC[k][0]; s0,s1=sstart(k),send(k); u=cl((t-s0)/max(0.1,s1-s0))
    z=1.0+0.055*eio(u); px=(k%2*2-1)*18*eio(u)
    for fg,f in ((False,0.45),(True,1.0)):
        c.save(); c.translate(W/2+px*f,H*0.55); c.scale(1+(z-1)*f,1+(z-1)*f); c.translate(-W/2,-H*0.55)
        SCN[name](c,t,i,u,fg); c.restore()

# ---------- texte
NAVY=(0.15,0.12,0.30); YEL=(1,0.82,0.15); GRN=(0.20,0.75,0.40); BLU=(0.30,0.60,1.0); WHT=(1,1,1)
def font(c,s): c.select_font_face("Lilita One",0,0); c.set_font_size(s)
def tw(c,s): return c.text_extents(s)[4]
def txt(c,s,size,col,alpha):
    c.new_path(); c.move_to(0,0); c.text_path(s); path=c.copy_path(); c.new_path()
    c.save(); c.translate(0,size*0.07); c.append_path(path); c.set_source_rgba(0.1,0.05,0.25,0.30*alpha); c.set_line_width(size*0.16); c.set_line_join(1); c.stroke_preserve(); c.fill(); c.restore()
    c.append_path(path); c.set_source_rgba(*NAVY,alpha); c.set_line_width(size*0.16); c.set_line_join(1); c.stroke_preserve()
    g=cairo.LinearGradient(0,-size*0.8,0,0); g.add_color_stop_rgba(0,*[min(1,v+0.15) for v in col],alpha); g.add_color_stop_rgba(1,*col,alpha); c.set_source(g); c.fill()
def word(c,s,x,y,size,col,alpha=1.0):
    font(c,size); w=tw(c,s); c.save(); c.translate(x-w/2,y); txt(c,s,size,col,alpha); c.restore()
def letters(c,s,cx,y,size,col,t,t0,step=0.035,alpha=1.0):
    font(c,size); w=tw(c,s); x=cx-w/2
    for k,ch in enumerate(s):
        adv=c.text_extents(ch)[4]; p=pr(t,t0+k*step,0.3)
        if p>0:
            sc=back(p,2.2); c.save(); c.translate(x+adv/2,y-size*0.35); c.rotate((1-eo(p))*0.4); c.scale(sc,sc); c.translate(-adv/2,size*0.35)
            txt(c,ch,size,col,alpha*min(1,p*3)); c.restore()
        x+=adv
def chip(c,s,x,y,size,bg,fg,p,alpha=1.0):
    if p<=0: return
    font(c,size); w=tw(c,s)+size*1.4; h=size*1.6; r=h/2; sc=back(p,2.0)
    c.save(); c.translate(x,y); c.scale(sc,sc)
    c.new_path(); c.arc(-w/2+r,6,r,math.pi/2,3*math.pi/2); c.arc(w/2-r,6,r,-math.pi/2,math.pi/2); c.close_path(); c.set_source_rgba(0.1,0.05,0.25,0.25*alpha); c.fill()
    c.new_path(); c.arc(-w/2+r,0,r,math.pi/2,3*math.pi/2); c.arc(w/2-r,0,r,-math.pi/2,math.pi/2); c.close_path()
    c.set_source_rgba(*bg,alpha); c.fill_preserve(); c.set_source_rgba(*NAVY,alpha); c.set_line_width(6); c.stroke()
    c.move_to(-tw(c,s)/2,size*0.36); c.set_source_rgba(*fg,alpha); c.show_text(s); c.restore()
def fa(t,a,d=0.3): return 1-eio(pr(t,a,d))
def kinetic(c,t):
    k=max(j for j,(n,s0) in enumerate(SC) if t>=s0); n=SC[k][0]; s0=sstart(k); a=fa(t,send(k)-0.3)
    if n=='A':
        word(c,"SUIVRE",W/2,250,110,WHT,eo(pr(t,0.1,0.3))*a); letters(c,"LE PÈRE NOËL",W/2,390,140,YEL,t,0.25,alpha=a)
        chip(c,"● EN DIRECT",W/2,500,58,RED,WHT,pr(t,T['direct']-0.15,0.3),a)
        if t>T['erreur']-0.4: word(c,"GRÂCE À UNE",W/2,650,72,WHT,eo(pr(t,T['erreur']-0.4,0.3))*a); letters(c,"ERREUR !",W/2,790,140,RED,t,T['erreur']-0.1,alpha=a)
    elif n=='B':
        letters(c,"1955",W/2,280,190,YEL,t,s0+0.1,0.07,alpha=a)
        chip(c,"COLORADO SPRINGS, USA",W/2,400,48,BLU,WHT,pr(t,T['colorado']-0.2,0.3),a)
        chip(c,"UN GRAND MAGASIN",W/2,530,48,RED,WHT,pr(t,T['magasin']-0.2,0.3),a)
    elif n=='C':
        word(c,"UNE PUB DANS",W/2,200,80,WHT,eo(pr(t,s0+0.1,0.3))*a); letters(c,"LE JOURNAL",W/2,330,120,YEL,t,s0+0.3,alpha=a)
    elif n=='D':
        word(c,"UN TÉLÉPHONE",W/2,250,100,WHT,eo(pr(t,T['telephone']-0.1,0.3))*a); letters(c,"ROUGE",W/2,400,150,RED,t,T['telephone']+0.2,0.05,alpha=a)
        chip(c,"TOP SECRET",W/2+230,540,52,NAVY,YEL,pr(t,T['top']-0.1,0.3),a)
        chip(c,"BASE MILITAIRE",W/2-200,660,48,(0.36,0.47,0.30),WHT,pr(t,T['militaire']-0.2,0.3),a)
        chip(c,"= URGENCE !",W/2+150,780,52,RED,WHT,pr(t,T['urgence']-0.2,0.3),a)
    elif n=='E':
        word(c,"LE COLONEL",W/2,200,80,WHT,eo(pr(t,T['colonel'],0.3))*a); letters(c,"HARRY SHOUP",W/2,320,120,YEL,t,T['shoup']-0.1,alpha=a)
        chip(c,"DÉCROCHE…",W/2+220,440,50,RED,WHT,pr(t,T['decroche']-0.1,0.3),a)
    elif n=='F':
        letters(c,"IL JOUE LE JEU !",W/2,250,110,GRN,t,T['joue']-0.15,0.025,alpha=a)
        chip(c,"IL SUIT LE PÈRE NOËL AU RADAR",W/2,1060,42,NAVY,WHT,pr(t,T['radars']-0.4,0.3),a)
    elif n=='G':
        word(c,"TOUTE LA NUIT",W/2,230,100,WHT,eo(pr(t,s0+0.1,0.3))*a)
        chip(c,"POSITION DU TRAÎNEAU",W/2,350,50,RED,WHT,pr(t,T['traineau']-0.3,0.3),a)
    elif n=='H':
        word(c,"UNE NOUVELLE MISSION",W/2,250,80,WHT,eo(pr(t,T['norad']-0.3,0.3))*a)
        chip(c,"LE NORAD REPREND LE SUIVI",W/2,1260,46,BLU,WHT,pr(t,T['norad']+0.2,0.3),a)
    elif n=='I':
        word(c,"AUJOURD'HUI",W/2,230,90,WHT,eo(pr(t,s0+0.1,0.3))*a); letters(c,"CHAQUE 24 DÉCEMBRE",W/2,360,105,YEL,t,T['decembre']-0.5,0.025,alpha=a)
    elif n=='J':
        word(c,"DES CENTAINES",W/2,190,90,WHT,eo(pr(t,s0+0.1,0.3))*a); letters(c,"DE BÉNÉVOLES",W/2,310,115,YEL,t,s0+0.3,alpha=a)
        chip(c,"DU MONDE ENTIER",W/2,950,48,BLU,WHT,pr(t,T['monde']-0.3,0.3),a)
        chip(c,"MÊME MICHELLE OBAMA !",W/2,1060,48,RED,WHT,pr(t,T['michelle']-0.2,0.3),a)
    elif n=='K':
        letters(c,"ET TOI ?",W/2,300,170,YEL,t,s0+0.1,0.05,alpha=a)
        chip(c,"TU L'AS DÉJÀ SUIVI ?",W/2,430,50,WHT,NAVY,pr(t,T['suivi']-0.3,0.3),a)
        chip(c,"OUI",W/2-160,620,80,GRN,WHT,pr(t,T['oui']-0.1,0.3),a); chip(c,"NON",W/2+160,620,80,RED,WHT,pr(t,T['non']-0.1,0.3),a)
    else:
        word(c,"DIS-LE EN",W/2,230,80,WHT,eo(pr(t,T['dis']-0.1,0.3))); letters(c,"COMMENTAIRE",W/2,370,135,YEL,t,T['commentaire']-0.2,0.03)
        p=pr(t,T['abonne']-0.2,0.35)
        if p>0:
            font(c,110); w=tw(c,"ABONNE-TOI")+110; h=170; ww=w*eo(p); x0=W/2-ww/2; y0=1180; r=h/2
            if ww>2*r:
                c.new_path(); c.arc(x0+r,y0+r+8,r,math.pi/2,3*math.pi/2); c.arc(x0+ww-r,y0+r+8,r,-math.pi/2,math.pi/2); c.close_path(); c.set_source_rgba(0.1,0.05,0.25,0.3); c.fill()
                c.new_path(); c.arc(x0+r,y0+r,r,math.pi/2,3*math.pi/2); c.arc(x0+ww-r,y0+r,r,-math.pi/2,math.pi/2); c.close_path()
                c.set_source_rgb(*RED); c.fill_preserve(); c.set_source_rgb(*NAVY); c.set_line_width(8); c.stroke()
            font(c,110); c.move_to(W/2-tw(c,"ABONNE-TOI")/2,y0+125); c.set_source_rgba(1,1,1,min(1,p*2)); c.show_text("ABONNE-TOI")
        word(c,"LE CALENDRIER DE L'INFO",W/2,1420,56,YEL,eo(pr(t,T['abonne']+0.3,0.4)))

CHUNKS=[]; cur=[]
for w_ in WORDS:
    if not re.search(r'\w',w_[0]):
        if cur: CHUNKS.append(cur); cur=[]
        continue
    cur.append(w_)
    if len(cur)>=4 or w_[0][-1] in ".!?:,…»": CHUNKS.append(cur); cur=[]
if cur: CHUNKS.append(cur)
# ZONE SÛRE (demandé par Maréva le 16 déc.) : aucun texte sous y=1450 (légende/boutons TikTok-Reels-Shorts)
# ni à droite de x=930 (icônes j'aime/commentaire). Sous-titres en haut de la zone basse, sur un fond arrondi.
SAFE_Y=1450; SAFE_X0,SAFE_X1=90,930
def subtitles(c,t):
    if t>T['dis']-0.1: return
    for ch in CHUNKS:
        if ch[0][1]-0.05<=t<=ch[-1][2]+0.15:
            size=54; font(c,size); ws=[x[0].upper().replace("«","").replace("»","") for x in ch]; sp=tw(c," ")
            total=sum(tw(c,s) for s in ws)+sp*(len(ws)-1)
            while total>SAFE_X1-SAFE_X0-60 and size>36:
                size-=3; font(c,size); sp=tw(c," "); total=sum(tw(c,s) for s in ws)+sp*(len(ws)-1)
            cx=(SAFE_X0+SAFE_X1)/2; x=cx-total/2; y=1370
            rrect(c,x-28,y-size*0.95,total+56,size*1.35,size*0.6); c.set_source_rgba(0.08,0.06,0.20,0.55); c.fill()
            for (s,a0,a1),S in zip(ch,ws):
                act=a0<=t<=a1+0.05; c.move_to(x,y); c.text_path(S); c.set_source_rgb(*NAVY); c.set_line_width(size*0.2); c.set_line_join(1); c.stroke_preserve()
                c.set_source_rgb(*(YEL if act else WHT)); c.fill(); x+=tw(c,S)+sp
            break

VIG=vignette(W,H)
def frame(i):
    t=i/FPS; S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S)
    k=max(j for j,(n,s0) in enumerate(SC) if t>=s0); u=pr(t,sstart(k),0.5)
    if k>0 and u<1:
        draw_scene(c,k-1,t,i)
        if k%2: # cercle
            c.save(); c.arc(W/2,H*0.5,eio(u)*1450,0,7); c.clip(); draw_scene(c,k,t,i); c.restore()
            c.arc(W/2,H*0.5,eio(u)*1450,0,7); c.set_source_rgba(1,1,1,0.9*(1-u)); c.set_line_width(30); c.stroke()
        else: # balayage diagonal
            x=lerp(-400,W+400,eio(u)); c.save(); c.move_to(x-400,0); c.line_to(x+400,0); c.line_to(x-400+800-800,H) if False else None
            c.move_to(-50,0); c.line_to(x+300,0); c.line_to(x-300,H); c.line_to(-50,H); c.close_path(); c.clip(); draw_scene(c,k,t,i); c.restore()
            c.move_to(x+300,0); c.line_to(x-300,H); c.set_source_rgba(1,1,1,0.9); c.set_line_width(26); c.stroke()
    else: draw_scene(c,k,t,i)
    snow(c,W,H,t)
    c.set_source_surface(VIG,0,0); c.paint()
    kinetic(c,t); subtitles(c,t)
    c.set_source_rgba(1,1,1,.55); rrect(c,90,60,W-180,12,6); c.fill(); c.set_source_rgb(*RED); rrect(c,90,60,max(12,(W-180)*t/DUR),12,6); c.fill()
    return S

def music(path):
    sr=44100; n=int(DUR*sr); out=np.zeros(n,np.float32); sfx=np.zeros(n,np.float32); beat=60/120
    def add(buf,sig,t0,g):
        a=int(t0*sr); b=min(n,a+len(sig))
        if b>a: buf[a:b]+=sig[:b-a]*g
    hz=lambda m:440*2**((m-69)/12); ch=[[60,64,67],[57,60,64],[65,69,72],[67,71,74]]
    mel=[76,74,72,74,76,76,76,None,74,74,74,None,76,79,79,None]
    rng=np.random.default_rng(1); b=0
    while b*beat<DUR:
        cc=ch[(b//4)%4]; t0=b*beat
        for k in range(2):
            m=cc[(b*2+k)%3]+12; tt=np.arange(int(0.45*sr))/sr
            add(out,(np.sin(2*np.pi*hz(m)*tt)+0.25*np.sin(4*np.pi*hz(m)*tt))*np.exp(-tt*8),t0+k*beat/2,0.10)
        tt=np.arange(int(beat*sr))/sr; add(out,np.sin(2*np.pi*hz(cc[0]-24)*tt)*np.exp(-tt*3.5),t0,0.20)
        pad=np.arange(int(beat*sr))/sr; add(out,sum(np.sin(2*np.pi*hz(m)*pad) for m in cc)*0.3*np.sin(np.pi*pad/beat),t0,0.05)
        if (b//16)%2==1:
            m=mel[b%16]
            if m: tt=np.arange(int(0.5*sr))/sr; add(out,(np.sin(2*np.pi*hz(m)*tt)+0.5*np.sin(2*np.pi*hz(m)*2.01*tt))*np.exp(-tt*5),t0,0.07)
        for k in range(2):
            tt=np.arange(int(0.12*sr))/sr; s=sum(np.sin(2*np.pi*f*tt) for f in (2900,4100,5300))*np.exp(-tt*35); add(out,s*(0.6+0.4*rng.random()),t0+k*beat/2,0.02)
        b+=1
    # sonnerie du téléphone rouge
    t0=T['telephone']-0.1
    while t0<T['decroche']-0.2 and t0<sstart(4)+1.5:
        tt=np.arange(int(0.9*sr))/sr; ring=(np.sin(2*np.pi*1200*tt)+np.sin(2*np.pi*1500*tt))*(np.sign(np.sin(2*np.pi*20*tt))*0.5+0.5)*np.exp(-tt*1.2)
        add(sfx,ring,t0,0.05); t0+=1.6
    for k in range(1,len(SC)):
        tt=np.arange(int(0.45*sr))/sr; noise=rng.normal(0,1,len(tt)); env_=np.sin(np.pi*tt/0.45)
        wh=np.convolve(noise,np.ones(12)/12,'same')*env_; add(sfx,wh,sstart(k)-0.05,0.10)
    for k in ('direct','erreur','colorado','magasin','erreur2','top','militaire','urgence','decroche','joue','traineau','y1958','centaines','monde','michelle','oui','non','abonne'):
        tt=np.arange(int(0.12*sr))/sr; add(sfx,np.sin(2*np.pi*(700+2500*tt)*tt)*np.exp(-tt*28),T[k],0.14)
    vo=read_wav(os.environ.get("VW","voix.wav"),sr); L=min(len(vo),n)
    e=np.zeros(n,np.float32); e[:L]=np.abs(vo[:L]); e=np.convolve(e,np.ones(4410)/4410,'same'); duck=1-0.45*np.clip(e*12,0,1)
    mus=out/(np.abs(out).max()+1e-6)*0.24*duck; fade=int(1.5*sr); mus[-fade:]*=np.linspace(1,0,fade)
    mix=mus+sfx; mix[:L]+=vo[:L]*0.95; mix=np.clip(mix,-1,1)
    with wave.open(path,"wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix*32767).astype(np.int16).tobytes())

if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="test":
        for tt in map(float,sys.argv[2:]): frame(int(tt*FPS)).write_to_png(f"n_{tt:.1f}.png")
    else:
        music("mix.wav")
        enc=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i","mix.wav",
            "-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",os.environ.get("OUT","Le Pere Noel en direct PRO.mp4")],stdin=subprocess.PIPE)
        for i in range(N):
            enc.stdin.write(bytes(frame(i).get_data()))
            if i%150==0: print(i,N,flush=True)
        enc.stdin.close(); enc.wait()
