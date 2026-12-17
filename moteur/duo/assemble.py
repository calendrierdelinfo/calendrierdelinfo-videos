"""Assemble les répliques, cale chaque mot -> voix.wav + lines.json [{who,start,end,words}]"""
import json,sys,re,unicodedata,difflib,numpy as np,librosa,soundfile as sf
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8'); SR=24000
def n(x): x=unicodedata.normalize("NFD",x.lower()); return re.sub(r"[^a-z0-9]","","".join(c for c in x if unicodedata.category(c)!="Mn"))
S=json.load(open('script.json')); out=np.zeros(SR*150,np.float32); t=.15; L=[]
for i,(who,txt,tts,gap) in enumerate(S):
    y,_=librosa.load(f'rep/{i:02d}.wav',sr=SR); y=librosa.effects.trim(y,top_db=36)[0]
    r=np.sqrt(np.mean(y[np.abs(y)>.02]**2)); y=y*(.15/r); pk=np.abs(y).max(); y=np.tanh(y*1.1)/1.1 if pk>.9 else y
    f=int(.012*SR); y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f)
    t+=gap; a=int(t*SR); out[a:a+len(y)]+=y; d=len(y)/SR
    sg,_=m.transcribe(librosa.resample(y,orig_sr=SR,target_sr=16000),language='fr',word_timestamps=True); ww=[(w.word.strip(),w.start,w.end) for s in sg for w in s.words]
    st=txt.split(); A=[n(x) for x in st]; B=[n(x[0]) for x in ww]; T=[None]*len(st)
    for b in difflib.SequenceMatcher(None,A,B,autojunk=False).get_matching_blocks():
        for k in range(b.size): T[b.a+k]=(ww[b.b+k][1],ww[b.b+k][2])
    k=0
    while k<len(st):
        if T[k] is None:
            j=k
            while j<len(st) and T[j] is None: j+=1
            t0=T[k-1][1] if k else 0; t1=T[j][0] if j<len(st) else d
            for q in range(k,j): T[q]=(t0+(t1-t0)*(q-k)/(j-k),t0+(t1-t0)*(q-k+1)/(j-k))
            k=j
        else: k+=1
    L.append(dict(who=who,start=round(t,3),end=round(t+d,3),text=txt,words=[[w,round(t+min(x[0],d),3),round(t+min(x[1],d),3)] for w,x in zip(st,T)])); t+=d
out=out[:int((t+.05)*SR)]; sf.write('voix.wav',out,SR); json.dump(L,open('lines.json','w'),ensure_ascii=False,indent=0)
for k,l in enumerate(L): print(k,l['who'],l['start'],l['end'],l['text'][:50])
