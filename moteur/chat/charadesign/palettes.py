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
    if theme=='noel':
        DARK=(0.13,0.10,0.22)
        bg=[(0,(0.45,0.62,0.98)),(0.55,(0.98,0.75,0.85)),(1,(1,0.90,0.75))]
        g=cairo.LinearGradient(0,0,0,H); [g.add_color_stop_rgb(p,*col) for p,col in bg]; c.set_source(g); c.paint()
        for k in range(28):
            x,y,r=random.uniform(0,W),random.uniform(0,H),random.uniform(20,60); rg=cairo.RadialGradient(x,y,0,x,y,r); rg.add_color_stop_rgba(0,1,0.9,0.6,0.35); rg.add_color_stop_rgba(1,1,0.9,0.6,0); c.set_source(rg); c.arc(x,y,r,0,7); c.fill()
        for k in range(45): sparkle(c,random.uniform(0,W),random.uniform(0,H),random.uniform(6,15),(1,0.85,0.35),random.uniform(0.5,1))
        for k in range(40): c.arc(random.uniform(0,W),random.uniform(0,H),random.uniform(3,7),0,7); c.set_source_rgba(1,1,1,0.85); c.fill()
        title,sub,accent="PALETTE NOËL","Cartoon lumineux · magie dorée · neige",(1,0.84,0.22)
        cols=[((0.90,0.16,0.22),"Rouge bonnet","bonnet, nœud"),((0.65,0.07,0.12),"Rouge profond","ombres du rouge"),
              ((1.0,0.80,0.25),"Or paillette","étoiles, titres"),((0.95,0.62,0.08),"Ambre","yeux de Gustave"),
              ((0.12,0.11,0.17),"Noir Gustave","pelage"),((0.24,0.22,0.32),"Gris lune","reflets du pelage"),
              ((0.45,0.62,0.98),"Bleu ciel","ciel"),((0.98,0.75,0.85),"Rose aurore","crépuscule"),
              ((1.0,0.62,0.72),"Rose câlin","oreilles, coussinets"),((0.99,0.97,0.92),"Blanc neige","fourrure du bonnet"),
              ((0.18,0.62,0.35),"Vert sapin","sapins, houx"),((0.13,0.10,0.22),"Encre","contours")]
        grads=[("Ciel de jour",[(0,(0.45,0.62,0.98)),(0.55,(0.98,0.75,0.85)),(1,(1,0.90,0.75))]),
               ("Crépuscule doré",[(0,(0.35,0.30,0.75)),(0.5,(0.98,0.55,0.55)),(1,(1,0.85,0.45))])]
        kw=["DOUX","FÉÉRIQUE","CHALEUREUX","PÉTILLANT"]
    else:
        DARK=(0.10,0.04,0.16)
        g=cairo.RadialGradient(W*0.3,H*0.55,50,W*0.5,H*0.5,1300); g.add_color_stop_rgb(0,0.72,0.32,0.45); g.add_color_stop_rgb(0.5,0.38,0.14,0.42); g.add_color_stop_rgb(1,0.16,0.07,0.26); c.set_source(g); c.paint()
        for k in range(40):
            x,y=random.uniform(0,W),random.uniform(0,H); r=random.uniform(6,12); c.move_to(x-r,y); c.line_to(x+r,y); c.move_to(x,y-r); c.line_to(x,y+r); c.set_source_rgba(1,0.95,0.9,0.7); c.set_line_width(2.5); c.stroke()
        title,sub,accent="PALETTE HORREUR","Mystère mignon · violet prune · lueur lilas",(0.95,0.75,1)
        cols=[((0.33,0.20,0.48),"Violet sorcier","chapeau"),((0.22,0.12,0.32),"Prune nuit","ombres, fond"),
              ((0.72,0.32,0.45),"Rose braise","halo du fond"),((0.38,0.14,0.42),"Aubergine","milieu du fond"),
              ((0.12,0.11,0.17),"Noir Gustave","pelage"),((0.95,0.62,0.08),"Ambre","yeux de Gustave"),
              ((0.85,0.55,1.0),"Lueur lilas","lanterne, halo"),((0.80,0.70,1.0),"Lilas clair","contre-jour"),
              ((0.55,0.65,1.0),"Bleu fantôme","fantômes"),((1.0,0.75,0.85),"Rose fantôme","fantômes"),
              ((0.98,0.90,0.80),"Crème os","étoiles, coutures"),((0.10,0.04,0.16),"Encre nuit","contours")]
        grads=[("Fond prune",[(0,(0.72,0.32,0.45)),(0.5,(0.38,0.14,0.42)),(1,(0.16,0.07,0.26))]),
               ("Lueur lanterne",[(0,(0.22,0.12,0.32)),(0.5,(0.85,0.55,1.0)),(1,(1,0.85,1))])]
        kw=["MYSTÉRIEUX","MIGNON","INTRIGANT","JAMAIS GORE"]
    label(c,title,W/2,150,120,accent,DARK); label(c,sub,W/2,232,44,(1,1,1),DARK)
    # Gustave
    card(c,70,290,520,700,(1,1,1) if theme=='noel' else (0.25,0.10,0.35),0.40)
    if theme=='noel':
        GN(c,330,920,4.4,arm=2.4,mood='joy',look=(1,0))
    else:
        rg=cairo.RadialGradient(400,800,10,400,800,260); rg.add_color_stop_rgba(0,0.85,0.55,1,0.35); rg.add_color_stop_rgba(1,0.85,0.55,1,0); c.set_source(rg); c.rectangle(70,290,520,700); c.fill()
        GH(c,320,950,3.9,arm=2.2,look=(2,-1))
        c.save(); c.translate(500,560); ghost(c,(0.55,0.65,1),(0.80,0.45,1),0.5,1.3,-1,1); c.restore()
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
