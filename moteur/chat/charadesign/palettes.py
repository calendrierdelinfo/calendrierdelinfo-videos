# Planches palettes / mood board : Noël et Horreur (couleurs réelles du moteur vidéo)
import cairocffi as cairo, math, random, numpy as np
from sheet import label, sparkle, card, W, H
from noel_cat import GN
from horror_cat import GH
from sheet2 import ghost

def hx(c): return "#%02X%02X%02X"%tuple(round(v*255) for v in c)
def lum(c): return 0.3*c[0]+0.59*c[1]+0.11*c[2]
def rr(c,x,y,w,h,r):
    c.new_path(); c.arc(x+w-r,y+r,r,-math.pi/2,0); c.arc(x+w-r,y+h-r,r,0,math.pi/2); c.arc(x+r,y+h-r,r,math.pi/2,math.pi); c.arc(x+r,y+r,r,math.pi,1.5*math.pi); c.close_path()
def txt(c,s,x,y,size,col,align='c'):
    c.select_font_face("Lilita One"); c.set_font_size(size); e=c.text_extents(s)
    X=x-e[4]/2 if align=='c' else x
    c.move_to(X,y); c.set_source_rgb(*col); c.show_text(s)
def swatch(c,x,y,w,h,col,name,use,dark):
    rr(c,x+6,y+10,w,h,28); c.set_source_rgba(0,0,0,0.18); c.fill()
    rr(c,x,y,w,h,28); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*dark); c.set_line_width(5); c.stroke()
    tc=(1,1,1) if lum(col)<0.55 else dark
    txt(c,hx(col),x+w/2,y+h-62,46,tc); txt(c,name,x+w/2,y+h-22,30,tc)
    txt(c,use,x+w/2,y+h+44,28,(1,1,1) if lum(dark)<0.3 and False else dark)
def gstrip(c,x,y,w,h,stops,dark,name):
    g=cairo.LinearGradient(x,0,x+w,0)
    for p,col in stops: g.add_color_stop_rgb(p,*col)
    rr(c,x,y,w,h,26); c.set_source(g); c.fill_preserve(); c.set_source_rgb(*dark); c.set_line_width(5); c.stroke()
    label(c,name,x+28,y+h/2+12,36,(1,1,1),dark,False)
def grain(S,path):
    a=np.frombuffer(S.get_data(),np.uint8).reshape(H,W,4).astype(np.int16)
    a[...,:3]=np.clip(a[...,:3]+np.random.default_rng(1).normal(0,5,(H,W,1)).astype(np.int16),0,255)
    cairo.ImageSurface.create_for_data(bytearray(np.ascontiguousarray(a.astype(np.uint8)).tobytes()),cairo.FORMAT_ARGB32,W,H).write_to_png(path)

def board(theme):
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S); random.seed(4)
    from palette import h
    if theme=='noel':
        DARK=h('32254C')
        g=cairo.LinearGradient(0,0,0,H); [g.add_color_stop_rgb(p,*h(x)) for p,x in ((0,'32254C'),(0.35,'685592'),(0.7,'9E6A85'),(1,'E0A7AF'))]; c.set_source(g); c.paint()
        for k in range(28):
            x,y,r=random.uniform(0,W),random.uniform(0,H),random.uniform(20,60); rg=cairo.RadialGradient(x,y,0,x,y,r); rg.add_color_stop_rgba(0,0.91,0.56,0.26,0.30); rg.add_color_stop_rgba(1,0.91,0.56,0.26,0); c.set_source(rg); c.arc(x,y,r,0,7); c.fill()
        for k in range(45): sparkle(c,random.uniform(0,W),random.uniform(0,H),random.uniform(6,15),(0.98,0.80,0.54),random.uniform(0.5,1))
        for k in range(40): c.arc(random.uniform(0,W),random.uniform(0,H),random.uniform(3,7),0,7); c.set_source_rgba(1,1,1,0.8); c.fill()
        title,sub,accent="PALETTE NOËL","Douce · féérique · violet, rose et or",(0.98,0.80,0.54)
        cols=[(h('32254C'),"Nuit étoilée","ciel du haut, contours"),(h('9B82BC'),"Lavande","nuages, lumière"),
              (h('9E6A85'),"Mauve","bas du ciel"),(h('AAA3C6'),"Brume","neige, montagnes"),
              (h('685592'),"Violet doux","milieu du ciel"),(h('CB4A5F'),"Framboise","bonnet, nœud"),
              (h('6D3D5A'),"Prune","ombres du rouge"),(h('E98F43'),"Or","étoiles, paillettes"),
              (h('E0A7AF'),"Rose poudré","horizon, joues"),(h('71696F'),"Gris doux","ombres, sol"),
              (h('1F1C2B'),"Noir Gustave","pelage"),(h('F29E14'),"Ambre","yeux de Gustave")]
        grads=[("Ciel féérique",[(0,h('32254C')),(0.35,h('685592')),(0.7,h('9E6A85')),(1,h('E0A7AF'))]),
               ("Lueur de l'étoile",[(0,h('685592')),(0.5,h('9B82BC')),(1,h('E98F43'))])]
        kw=["DOUX","FÉÉRIQUE","CHALEUREUX","PÉTILLANT"]
    else:
        DARK=h('1B183C')
        g=cairo.RadialGradient(W*0.3,H*0.55,50,W*0.5,H*0.5,1300); [g.add_color_stop_rgb(p,*h(x)) for p,x in ((0,'D47545'),(0.35,'964B44'),(0.65,'492B42'),(1,'1B183C'))]; c.set_source(g); c.paint()
        for k in range(40):
            x,y=random.uniform(0,W),random.uniform(0,H); r=random.uniform(6,12); c.move_to(x-r,y); c.line_to(x+r,y); c.move_to(x,y-r); c.line_to(x,y+r); c.set_source_rgba(1,0.95,0.9,0.7); c.set_line_width(2.5); c.stroke()
        title,sub,accent="PALETTE HORREUR","Nuit violette · lueur de flamme · mystère",(0.98,0.80,0.54)
        cols=[(h('D47545'),"Braise","halo, lumière chaude"),(h('492B42'),"Prune","ombres, fond"),
              (h('964B44'),"Brique","milieu du fond"),(h('F9CD89'),"Flamme","lanterne, titres"),
              (h('1B183C'),"Nuit","fond du haut, contours"),(h('6F5D7F'),"Violet sorcier","chapeau"),
              (h('A9A0B4'),"Cendre","fantômes, brume"),(h('9083A8'),"Lilas","reflets froids"),
              (h('D59CB6'),"Rose fantôme","fantômes, joues"),(h('786665'),"Taupe","pierres, sol"),
              (h('1F1C2B'),"Noir Gustave","pelage"),(h('F29E14'),"Ambre","yeux de Gustave")]
        grads=[("Fond braise",[(0,h('D47545')),(0.35,h('964B44')),(0.65,h('492B42')),(1,h('1B183C'))]),
               ("Lueur lanterne",[(0,h('1B183C')),(0.5,h('D47545')),(1,h('F9CD89'))])]
        kw=["MYSTÉRIEUX","MIGNON","INTRIGANT","JAMAIS GORE"]
    label(c,title,W/2,150,120,accent,DARK); label(c,sub,W/2,232,44,(1,1,1),DARK)
    # Gustave
    card(c,70,290,520,700,(0.67,0.64,0.78) if theme=='noel' else (0.106,0.094,0.235),0.35)
    if theme=='noel':
        GN(c,330,920,4.4,arm=2.4,mood='joy',look=(1,0))
    else:
        rg=cairo.RadialGradient(400,800,10,400,800,260); rg.add_color_stop_rgba(0,0.98,0.80,0.54,0.35); rg.add_color_stop_rgba(1,0.98,0.80,0.54,0); c.set_source(rg); c.rectangle(70,290,520,700); c.fill()
        GH(c,320,950,3.9,arm=2.2,look=(2,-1))
        c.save(); c.translate(500,560); ghost(c,(0.66,0.63,0.71),(0.84,0.61,0.71),0.5,1.3,-1,1); c.restore()
    # nuancier 4x3
    sw,sh=210,230; x0,y0=640,300
    for k,(col,n,u) in enumerate(cols):
        i,j=k%4,k//4; swatch(c,x0+i*(sw+22),y0+j*(sh+78),sw,sh,col,n,u,DARK) if False else None
    for k,(col,n,u) in enumerate(cols):
        i,j=k%4,k//4; x=x0+i*(sw+22); y=y0+j*(sh+80)
        rr(c,x+5,y+8,sw,sh,26); c.set_source_rgba(0,0,0,0.2); c.fill()
        rr(c,x,y,sw,sh,26); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*DARK); c.set_line_width(5); c.stroke()
        tc=(1,1,1) if lum(col)<0.55 else DARK
        txt(c,hx(col),x+sw/2,y+sh-58,40,tc); txt(c,n,x+sw/2,y+sh-20,27,tc)
        label(c,u,x+sw/2,y+sh+44,26,(1,1,1),DARK)
    # dégradés de fond
    label(c,"DÉGRADÉS DE FOND",W/2,1290,56,accent,DARK)
    for k,(n,st) in enumerate(grads): gstrip(c,90+k*720,1320,700,120,st,DARK,n)
    # mots clés d'ambiance
    label(c,"AMBIANCE",W/2,1540,56,accent,DARK)
    for k,w in enumerate(kw):
        x=90+k*362; rr(c,x,1570,340,90,45); c.set_source_rgba(1,1,1,0.25); c.fill_preserve(); c.set_source_rgb(*DARK); c.set_line_width(4); c.stroke()
        label(c,w,x+170,1630,38,(1,1,1),DARK)
    # typo
    label(c,"TYPO : LILITA ONE",W/2,1760,56,accent,DARK)
    label(c,"Titres en "+hx(accent)+" · sous-titres blancs, mot actif or",W/2,1840,36,(1,1,1),DARK)
    label(c,"contour encre "+hx(DARK)+" · fond arrondi semi-transparent",W/2,1900,36,(1,1,1),DARK)
    grain(S,"Palette Noel.png" if theme=='noel' else "Palette Horreur.png")

board('noel'); board('horreur')
