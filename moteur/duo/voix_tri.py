"""réécoute les essais et garde le meilleur : voix_tri.py script.json rep [final]"""
import sys,json,os,glob,re,difflib,unicodedata,shutil,numpy as np,librosa,soundfile as sf
from faster_whisper import WhisperModel
asr=WhisperModel('small',device='cpu',compute_type='int8'); TGT={"G":140,"B":390}; out=sys.argv[2]; fin=len(sys.argv)>3
def n(x): x=unicodedata.normalize("NFD",x.lower()); return re.sub(r"[^a-z0-9]","","".join(c for c in x if unicodedata.category(c)!="Mn"))
for i,(who,txt,tts,_) in enumerate(json.load(open(sys.argv[1]))):
    f=f"{out}/{i:02d}.wav"; best=None
    if os.path.exists(f): continue
    for g in sorted(glob.glob(f"{out}/t{i:02d}_*.wav")):
        y,sr=librosa.load(g,sr=24000); y=librosa.effects.trim(y,top_db=36)[0]
        s,_x=asr.transcribe(librosa.resample(y,orig_sr=sr,target_sr=16000),language='fr'); got=' '.join(x.text for x in s)
        sc=difflib.SequenceMatcher(None,n(txt),n(got)).ratio(); f0,v,_p=librosa.pyin(y,fmin=110,fmax=800,sr=sr); med=float(np.median(f0[v])) if v.any() else 0; dev=abs(12*np.log2(max(med,1)/TGT[who])); rate=len(y)/sr/len(txt)
        tot=sc-.04*max(0,dev-2.5)-(.2 if rate>.14 and len(txt)>15 else 0); print(i,g[-5],who,round(tot,2),round(med),round(len(y)/sr,2),got,flush=True)
        if best is None or tot>best[0]: best=(tot,y,sr)
    if best and (best[0]>.9 or fin): sf.write(f,best[1],best[2])
