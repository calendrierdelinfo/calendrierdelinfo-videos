"""Filtre pixel art (jours HORREUR) : pixelise(dessine) -> image 1080x1920.
dessine(c) reçoit un contexte en coordonnées 1080x1920 (comme film.py) ; canevas réel 180x320, palette HORREUR, tramage Bayer."""
import cairocffi as cairo, numpy as np, itertools, math
from palette import HORREUR
_B=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16-.47
_b=[np.array(v) for v in HORREUR.values()]+[np.array(v) for v in ((.07,.05,.13),(.12,.11,.17),(.95,.62,.08),(1,.96,.90),(.85,.42,.50),(.95,.62,.66),(.98,.90,.84),(.42,.08,.20))]
PAL=np.array(_b+[(a+b)/2 for a,b in itertools.combinations(_b[:10],2)])
_g=np.stack(np.meshgrid(*[np.linspace(0,1,32)]*3,indexing='ij'),-1).reshape(-1,3); _w=np.array([.5,.8,.4])
LUT=np.concatenate([(((g[:,None]-PAL)*_w)**2).sum(-1).argmin(1) for g in np.array_split(_g,64)]).reshape(32,32,32)
def pixelise(dessine,tram=.07):
    S=cairo.ImageSurface(cairo.FORMAT_RGB24,180,320); c=cairo.Context(S); c.set_antialias(cairo.ANTIALIAS_NONE); c.scale(1/6,1/6); dessine(c)
    a=np.frombuffer(S.get_data(),np.uint8).reshape(320,180,4)[...,2::-1]/255.; a=np.clip(a+(np.tile(_B,(80,45))*tram)[...,None],0,1)
    q=(a*31+.5).astype(int); o=(PAL[LUT[q[...,0],q[...,1],q[...,2]]]*255).astype(np.uint8); return np.repeat(np.repeat(o,6,0),6,1)
if __name__=="__main__":
    from decor import *; from horror_cat import GH; from pimousse import PI; from PIL import Image
    P_=HORREUR
    def sc(c):
        g=cairo.RadialGradient(420,900,40,540,900,1250); g.add_color_stop_rgb(0,*P_['braise']); g.add_color_stop_rgb(.3,*P_['brique']); g.add_color_stop_rgb(.6,*P_['prune']); g.add_color_stop_rgb(1,*P_['nuit']); c.set_source(g); c.paint()
        c.rectangle(0,1175,1080,800); fillc(c,P_['prune']); GH(c,300,1190,4.6,t=.4,mouth=.4,mood='worried',arm=1.2,lantern=True); PI(c,770,1200,5.6,t=.4,tenue='horreur',mood='surprised',mouth=.5)
    Image.fromarray(pixelise(sc)).save('px.png')
