# Pimousse, la petite souris (d'après les planches de Maréva, 17 déc. 2026). Boîte 100 x 120, pieds y=116.
from noel_cat import *
from noel_cat import _pts
LN=(.17,.07,.19)
def _h(s): return tuple(int(s[i:i+2],16)/255 for i in (0,2,4))
GR,GRL,GRD=_h('B49FBC'),_h('CDBBD3'),_h('8C7698'); PALE=_h('FBEAEE'); ROSE,ROSE2=_h('F6B3CD'),_h('DD82A8')
BOR,BORL,BORD=_h('8E1F45'),_h('AE3259'),_h('5E1233'); FLU,FLUS=_h('FFF6F6'),_h('E9CBD6'); OR1=_h('E9B25A')
SOR,SORL,SORD=_h('35203E'),_h('4F2F5A'),_h('20122A'); NOE,NOEL_=_h('6B2A66'),_h('8A3D80')
def _lg(y0,y1,a,b): g=cairo.LinearGradient(0,y0,0,y1); g.add_color_stop_rgb(0,*a); g.add_color_stop_rgb(1,*b); return g
def trait(c,lw,col=LN): c.set_source_rgb(*col); c.set_line_width(lw); c.set_line_cap(1); c.set_line_join(1); c.stroke()
def remp(c,f,lw):
    c.set_source(f) if isinstance(f,cairo.Pattern) else c.set_source_rgb(*f)
    c.fill_preserve(); trait(c,lw)
def mousse(c,pts,r,lw=2.,seed=1):
    "bande de fourrure : bosses irrégulières, ombre rosée dessous"
    R=random.Random(seed); q=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=max(1,round(math.hypot(x1-x0,y1-y0)/(r*1.05)))
        for k in range(n): u=k/n; q.append((x0+(x1-x0)*u,y0+(y1-y0)*u,r*R.uniform(.88,1.16)))
    q.append((*pts[-1],r))
    for dr,dy,col in ((lw*.5+.1,0,LN),(-lw*.45,0,FLUS),(-lw*.45-.7,-.9,FLU)):
        for x,y,rr in q: c.new_sub_path(); c.arc(x,y+dy,max(.3,rr+dr),0,7)
        c.set_source_rgb(*col); c.fill()
def noeud(c,x,y,s,a,b,lw):
    c.save(); c.translate(x,y); c.scale(s,s)
    for d in (-1,1):
        _pts(c,[(d*1,1),(d*9,15),(d*5.5,14),(d*3.5,17),(0,3)]); remp(c,b,lw)
        c.move_to(0,0); c.curve_to(d*5,-8,d*14,-10,d*15,-5); c.curve_to(d*15.8,0,d*15.5,5,d*14,8); c.curve_to(d*10,9,d*5,6,0,0); c.close_path(); remp(c,_lg(-9,9,a,b),lw)
        c.move_to(d*3,-.5); c.curve_to(d*6,-3,d*8,-3.5,d*10,-3); c.move_to(d*3,1); c.curve_to(d*6,2.5,d*8,3,d*9.5,4.5); trait(c,.8,b)
    c.restore()
def crane(c,x,y,s,lw):
    c.save(); c.translate(x,y); c.scale(s,s); c.move_to(-3,3); c.curve_to(-8,2,-7,-7,0,-7); c.curve_to(7,-7,8,2,3,3); c.line_to(3,6); c.line_to(-3,6); c.close_path(); remp(c,_h('EBCFD6'),lw)
    for d in (-1,1): ell(c,d*2.7,-1,1.7,2.1); fillc(c,LN)
    for d in (-1,1): c.move_to(d,3.6); c.line_to(d,5.6)
    trait(c,.6); c.restore()
def pimousse(c,t=0.,mouth=0.,look=(0,0),mood='calm',wing=0.,blink=0.,book=False,tenue='noel',lw=2.1):
    """mood calm|happy|surprised|doubt|shy|angry ; wing 0..1 = pattes levées ; book = tient son livre ; tenue noel|horreur"""
    hor=tenue=='horreur'; surpr=mood=='surprised'; happy=mood=='happy'; dbt=mood in('doubt','angry'); shy=mood=='shy'; sw=math.sin(t*2.1)
    C1,C2,C3=(SORL,SOR,SORD) if hor else (BORL,BOR,BORD)
    # queue
    def q(): c.move_to(62,107); c.curve_to(84,113,100,104,98+1.5*sw,88); c.curve_to(96+2*sw,74,81+2*sw,77,84+2*sw,86)
    q(); trait(c,5.6); q(); g=cairo.LinearGradient(62,0,100,0); g.add_color_stop_rgb(0,*ROSE); g.add_color_stop_rgb(1,*GRD); c.set_source(g); c.set_line_width(2.6); c.stroke()
    # dos de la cape
    if hor: _pts(c,[(33,74),(22,98),(17,110),(25,106),(28,113),(36,105),(64,105),(71,113),(75,106),(84,110),(78,98),(67,74)]); remp(c,C3,lw)
    else: c.move_to(34,74); c.curve_to(24,86,20,96,20,101); c.line_to(80,101); c.curve_to(80,96,76,86,66,74); c.close_path(); remp(c,C3,lw)
    # pieds
    for d in (-1,1):
        ell(c,50+d*9.5,114,7.6,3.9); remp(c,GRL if hor else C2,lw)
        if not hor: mousse(c,[(50+d*4,109.5),(50+d*15,109.5)],3.1,1.7,3)
    # corps en poire
    c.move_to(50,74); c.curve_to(62,74,69,90,69,99); c.curve_to(69,109,60,111.5,50,111.5); c.curve_to(40,111.5,31,109,31,99); c.curve_to(31,90,38,74,50,74); c.close_path(); remp(c,_lg(74,112,GRL,GR),lw)
    c.move_to(50,82); c.curve_to(58,82,62,92,62,99); c.curve_to(62,107,57,109.5,50,109.5); c.curve_to(43,109.5,38,107,38,99); c.curve_to(38,92,42,82,50,82); fillc(c,PALE)
    # oreilles géantes
    e={'surprised':-.12,'shy':.34,'happy':-.05,'doubt':.16,'angry':.22}.get(mood,.03)+.03*math.sin(t*2.6)
    for d in (-1,1):
        tw=.12*max(0,math.sin(t*1.7+d*1.3))**10
        c.save(); c.translate(50+d*25,42); c.scale(d,1); c.rotate(e+tw)
        ell(c,14.5,-9,22,24,.22); remp(c,_lg(-34,14,GRL,GR),lw)
        ell(c,15.6,-7.2,17.4,19.6,.22); cp=c.copy_path(); c.set_source(_lg(-28,12,ROSE2,ROSE)); c.fill()
        c.append_path(cp); c.save(); c.clip(); ell(c,17.5,-3.2,17.4,19.4,.22); g=_lg(-24,16,_h('F09CBD'),_h('FAC6D9')); c.set_source(g); c.fill(); c.restore()
        # touffe à la base
        _pts(c,[(-4,-12),(2,-13),(1,-8),(6,-7),(2.5,-3),(6,1.5),(0,1.5),(1,7),(-6,6)]); c.set_source_rgb(*GRL); c.fill_preserve(); trait(c,1.1,GRD)
        c.restore()
    # tête large, touffes aux joues
    def tete():
        c.move_to(50,21.5); c.curve_to(69,21.5,82,33,82.5,50)
        c.line_to(87,56); c.line_to(81.5,57.5); c.line_to(84,63.5); c.line_to(77.5,63.5); c.line_to(78,69); c.curve_to(70,75,60,76,50,76)
        c.curve_to(40,76,30,75,22,69); c.line_to(22.5,63.5); c.line_to(16,63.5); c.line_to(18.5,57.5); c.line_to(13,56); c.line_to(17.5,50); c.curve_to(18,33,31,21.5,50,21.5); c.close_path()
    tete(); remp(c,_lg(22,76,GR,_h('BDA9C5')),lw)
    c.save(); tete(); c.clip()
    g=cairo.LinearGradient(0,54,0,72); g.add_color_stop_rgba(0,*PALE,0); g.add_color_stop_rgba(.55,*PALE,.95); g.add_color_stop_rgba(1,*PALE,1); c.set_source(g); c.move_to(24,80); c.curve_to(22,62,34,64,42,57.5); c.curve_to(47,52,53,52,58,57.5); c.curve_to(66,64,78,62,76,80); c.close_path(); c.fill()
    for d in (-1,1):
        x=50+d*24.5; rg=cairo.RadialGradient(x,65,0,x,65,9); a=.95 if shy or happy else .62; rg.add_color_stop_rgba(0,.96,.48,.64,a); rg.add_color_stop_rgba(1,.96,.48,.64,0); c.set_source(rg); c.arc(x,65,9,0,7); c.fill()
    if hor: # ombre du chapeau
        g=cairo.LinearGradient(0,28,0,46); g.add_color_stop_rgba(0,*SORD,.45); g.add_color_stop_rgba(1,*SORD,0); c.set_source(g); c.paint()
    c.restore()
    # moustaches
    for d in (-1,1):
        for k in (0,1): c.move_to(50+d*27,63.5+k*3.2); c.curve_to(50+d*33,62.5+k*4,50+d*38,62+k*5+sw*.5,50+d*42,63.5+k*6+sw*.7)
    trait(c,.75)
    # sourcils
    for d in (-1,1):
        yy=38-(2.5 if surpr else 0)+(1.5 if dbt and d<0 else (-1.5 if dbt else 0)); ell(c,50+d*12.5,yy,2.7,1.5,d*(.25 if not shy else -.45)); c.set_source_rgb(*GRL); c.fill_preserve(); trait(c,.9,GRD)
    # yeux
    for d in (-1,1):
        x=50+d*16; y=54
        if happy or blink>.5:
            up=-1 if happy else 1; c.move_to(x-7.5,y+(2.5 if happy else 0)); c.curve_to(x-4,y+up*5,x+4,y+up*5,x+7.5,y+(2.5 if happy else 0)); trait(c,2.1)
            c.move_to(x+d*7.5,y+(2.5 if happy else 0)); c.line_to(x+d*9.8,y+(.5 if happy else -1.5)); trait(c,1.4); continue
        rx,ry=(7.7,10.2) if surpr else (7.3,9.5)
        c.save(); ell(c,x,y,rx,ry); c.clip()
        g=cairo.LinearGradient(0,y-ry,0,y+ry); g.add_color_stop_rgb(0,.13,.04,.14); g.add_color_stop_rgb(.48,.27,.06,.22); g.add_color_stop_rgb(1,.74,.25,.47); c.set_source(g); c.paint()
        ell(c,x+look[0]*.7,y-.6+look[1]*.6,rx*(.42 if surpr else .6),ry*(.42 if surpr else .58)); fillc(c,(.09,.02,.10))
        ell(c,x+look[0]*.3,y+6.4,4.8,2.5); fillc(c,(.93,.52,.68),.6)
        ell(c,x-2.5+look[0]*.6,y-4.6+look[1]*.4,2.9,3.3); fillc(c,WH); ell(c,x+2.9+look[0]*.4,y+2.6,1.3,1.4); fillc(c,WH); ell(c,x-3.4,y+3.8,.8,.8); fillc(c,WH,.8)
        if dbt or hor:
            cut=(6.6 if d<0 else 4.4) if mood=='doubt' else (6.6 if mood=='angry' else (4.2 if not(surpr or shy) else 0))
            if cut:
                tilt=2.6 if mood=='angry' else .9; _pts(c,[(x-12,y-14),(x+12,y-14),(x+12,y-ry+cut-d*tilt),(x-12,y-ry+cut+d*tilt)]); c.set_source_rgb(*GR); c.fill_preserve(); trait(c,2.2)
        c.restore()
        c.new_path(); c.save(); c.translate(x,y); c.scale(rx,ry); c.arc(0,0,1,math.pi*1.02,math.pi*1.98); c.restore()
        if not((dbt or (hor and not(surpr or shy)))): trait(c,2.3); 
        else: c.new_path()
        c.new_path(); c.save(); c.translate(x,y); c.scale(rx,ry); c.arc(0,0,1,0,math.pi); c.restore(); trait(c,.9)
        yy=y-3.6; c.move_to(x+d*(rx-.4),yy); c.line_to(x+d*(rx+2.8),yy-2.4); c.move_to(x+d*rx,yy+2); c.line_to(x+d*(rx+2.4),yy+.8); trait(c,1.3)
    if mood=='angry': # petite veine manga
        for a in range(4): c.save(); c.translate(28,33); c.rotate(a*math.pi/2+.4); c.move_to(1.2,4.4); c.curve_to(1.2,1.8,1.8,1.2,4.4,1.2); trait(c,1.4,BOR); c.restore()
    # nez + bouche
    c.move_to(48.2,62.2); c.curve_to(49,61.3,51,61.3,51.8,62.2); c.curve_to(51.5,63.6,50.6,64.2,50,64.2); c.curve_to(49.4,64.2,48.5,63.6,48.2,62.2); c.close_path(); fillc(c,ROSE2)
    m=max(min(1,mouth),.7 if surpr and mouth<.1 else 0,.5 if happy and mouth<.1 else 0)
    if m>.08:
        def mo(): c.move_to(45.2,66.2); c.curve_to(47,67,49,66.6,50,65.8); c.curve_to(51,66.6,53,67,54.8,66.2); c.curve_to(54.6,68+6.4*m,45.4,68+6.4*m,45.2,66.2); c.close_path()
        mo(); c.set_source_rgb(.48,.10,.25); c.fill(); c.save(); mo(); c.clip(); ell(c,50,68.2+4.3*m,3.3,2.2*m+.3); fillc(c,_h('F595AE')); c.restore(); mo(); trait(c,1.2)
    elif shy or dbt or hor: c.move_to(47.6,68); c.curve_to(49,66.2,51,66.2,52.4,68); trait(c,1.2)
    else: c.move_to(46.4,66.4); c.curve_to(47.4,68.3,49.4,68,50,66.2); c.curve_to(50.6,68,52.6,68.3,53.6,66.4); trait(c,1.2)
    # cape (devant) + pattes
    if hor:
        for d in (-1,1): _pts(c,[(50+d*3,76),(50+d*20,76),(50+d*27,92),(50+d*31,103),(50+d*25,99),(50+d*23,106),(50+d*18,98),(50+d*14,103),(50+d*11,92),(50+d*7,95)]); remp(c,_lg(76,104,C1,C2),lw)
    else:
        for d in (-1,1):
            c.move_to(50+d*3,77); c.line_to(50+d*18,76); c.curve_to(50+d*25,82,50+d*29,90,50+d*30,96); c.curve_to(50+d*24,100,50+d*17,97,50+d*14,94); c.curve_to(50+d*12,88,50+d*8,83,50+d*3,77); c.close_path(); remp(c,_lg(76,98,C1,C2),lw)
            c.move_to(50+d*17,80); c.curve_to(50+d*20,85,50+d*21,89,50+d*21,93); trait(c,1,C3)
            mousse(c,[(50+d*31,97),(50+d*22,99),(50+d*14,95),(50+d*10,88)],3.7,1.8,5 if d>0 else 6)
    if book:
        c.save(); c.translate(50,97); c.rotate(.03*math.sin(t*3)); cv=C2 if hor else _h('7A5C8E')
        for d in (-1,1): _pts(c,[(0,-9),(d*19,-12.5),(d*19,5),(0,9)]); remp(c,cv,lw*.9); _pts(c,[(0,-9),(d*17,-13.2),(d*17,2.6),(0,6.8)]); remp(c,_h('FFF3E6'),1.2); [(c.move_to(d*3.5,-5+k*3.6),c.line_to(d*14,-7.6+k*3.6)) for k in range(3)]; trait(c,.7,GRD)
        c.restore()
    for d in (-1,1):
        if book: x1,y1=50+d*19,98
        else:
            a=.15+2.0*wing+(.12*math.sin(t*19) if wing>.6 else 0); x0,y0=50+d*17,86; x1,y1=x0+d*math.sin(a)*15,y0+math.cos(a)*13
            if wing>.12: caps(c,x0,y0,x1,y1,4.4); remp(c,C2,lw); (None if hor else mousse(c,[(x0+(x1-x0)*.72-2.5*math.cos(a),y0+(y1-y0)*.72+d*2.5*math.sin(a)),(x0+(x1-x0)*.72+2.5*math.cos(a),y0+(y1-y0)*.72-d*2.5*math.sin(a))],3.2,1.6,2))
            elif not hor: x1,y1=50+d*22,102.5
            else: x1,y1=50+d*13,97
        if book or wing>.12 or not hor: ell(c,x1,y1,4.6,4.4); remp(c,C2 if not hor else GRL,lw*.9)
    # col + noeud + grelot
    if hor: _pts(c,[(30,77),(27,71.5),(36,73.5),(50,76.5),(64,73.5),(73,71.5),(70,77),(60,81),(40,81)]); remp(c,C2,lw); noeud(c,50,80,.82,NOEL_,NOE,1.7); crane(c,50,80.5,.8,1.5)
    else:
        mousse(c,[(30,75.5),(40,78.5),(50,79),(60,78.5),(70,75.5)],3.9,1.8,9); noeud(c,50,82,.82,C1,C2,1.8)
        c.save(); c.translate(50,85+.3*sw); c.rotate(.12*math.sin(t*4)); c.move_to(-4.8,4); c.curve_to(-3.6,2.5,-4.4,-4.6,0,-4.6); c.curve_to(4.4,-4.6,3.6,2.5,4.8,4); c.close_path(); remp(c,_lg(-5,5,_h('F9D98E'),_h('C98438')),1.5); ell(c,0,4.9,1.4,1.3); remp(c,OR1,1.1); ell(c,-1.4,-1.6,.8,1.5); fillc(c,WH,.8); c.restore()
    # coiffe
    if hor:
        c.save(); c.translate(52,27); c.rotate(.12)
        c.move_to(-20,-1); c.curve_to(-14,-12,-13,-25,-1,-35); c.curve_to(7,-41,17,-37,21,-31+sw); c.curve_to(25,-29+sw,27,-25+sw,28,-18+sw); c.curve_to(23,-21+sw,20,-25,14,-26); c.curve_to(13,-18,17,-8,21,-1); c.close_path(); remp(c,_lg(-38,0,SORL,SOR),lw)
        c.move_to(4,-34); c.curve_to(2,-26,6,-20,3,-13); c.move_to(14,-26); c.curve_to(10,-25,8,-27,7,-30); trait(c,1.1,SORD)
        c.move_to(-45,-3); c.curve_to(-32,-13,-20,-8,0,-8); c.curve_to(20,-8,32,-4,43,11); c.curve_to(28,10,20,5,0,5); c.curve_to(-18,5,-32,5,-45,-3); c.close_path(); remp(c,_lg(-12,8,SORL,SORD),lw)
        c.move_to(-19,-8); c.curve_to(-8,-11,10,-11,20,-7); c.line_to(21,-1.5); c.curve_to(10,-5,-8,-5,-20,-2); c.close_path(); remp(c,NOE,1.5); noeud(c,12,-5,.95,NOEL_,NOE,1.7); crane(c,12,-4.5,1.,1.5); c.restore()
    else:
        c.move_to(29,27); c.curve_to(31,8,45,-1,60,1); c.curve_to(76,3,88,13,90,30+sw); c.curve_to(82,27,77,24,72,25); c.curve_to(60,20,42,20,29,27); c.close_path(); remp(c,_lg(0,30,BORL,BOR),lw)
        c.move_to(63,5); c.curve_to(70,10,74,17,74,24); c.move_to(52,4); c.curve_to(57,8,60,13,60,18); trait(c,1.2,BORD)
        c.move_to(38,14); c.curve_to(42,8,47,5.5,52,5); trait(c,1.6,_h('C95377'))
        mousse(c,[(27,30),(38,25.5),(50,24),(62,25),(74,29)],5.3,1.9,4); mousse(c,[(88.5,33+sw),(92,34+sw),(90,37+sw)],4.6,1.9,8)
    if surpr:
        for k in (0,1):
            c.save(); c.translate(6+k*6,16-k*2); c.rotate(-.25); c.move_to(-1.6,-8); c.line_to(1.8,-8); c.line_to(.9,1); c.line_to(-.7,1); c.close_path(); fillc(c,BOR if not hor else NOEL_); ell(c,0,4,1.4,1.4); fillc(c,BOR if not hor else NOEL_); c.restore()
def PI(c,x,feet,s,**kw):
    "même échelle s que Gustave : elle fait ~60 % de sa taille"
    k=s*.63; c.save(); c.translate(x-50*k,feet-118*k); c.scale(k,k); c.push_group(); pimousse(c,**kw); P=c.pop_group(); c.set_source(P); c.paint()
    g=cairo.LinearGradient(15,10,88,112); g.add_color_stop_rgba(0,1,.9,.85,.13); g.add_color_stop_rgba(.45,1,1,1,0); g.add_color_stop_rgba(1,.25,.08,.30,.20); c.set_source(g); c.mask(P); c.restore()
if __name__=="__main__":
    S=cairo.ImageSurface(cairo.FORMAT_RGB24,1900,1300); c=cairo.Context(S); c.set_source_rgb(.80,.74,.84); c.paint(); GN(c,230,640,4.6,mood='smug',arm=.4); PI(c,560,640,4.6)
    for k,kw in enumerate([dict(),dict(mood='happy',wing=1,mouth=.6),dict(mood='surprised',wing=.5),dict(mood='doubt'),dict(book=True,look=(0,3)),dict(tenue='horreur'),dict(tenue='horreur',mood='surprised',wing=.6)]):
        PI(c,[900,1260,1650,200,650,1100,1600][k],[640,640,640,1270,1270,1270,1270][k],[7,7,7,7.5,7.5,7.5,7.5][k],t=k*.4,**kw)
    S.write_to_png('b.png')
