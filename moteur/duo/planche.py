import json,subprocess,sys,glob,os
from PIL import Image
L=json.load(open('lines.json'))
T=[float(x) for x in sys.argv[1:]] or sorted([round(l['start']+(l['end']-l['start'])*.75,1) for l in L]+[L[4]['start']+2.5,51.3])
for f in glob.glob('f_*.png'): os.remove(f)
print(subprocess.run(['python3','film.py','test']+[str(x) for x in T],capture_output=True,text=True).stderr[-800:])
F=sorted(glob.glob('f_*.png')); print(F)
for p in range(0,len(F),10):
    o=Image.new('RGB',(5*380,2*672))
    for k,f in enumerate(F[p:p+10]): o.paste(Image.open(f).convert('RGB').resize((376,668)),((k%5)*380,(k//5)*672))
    o.save(f'pl{p//10}.png')
