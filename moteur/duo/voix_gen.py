"""Voix du duo : clone les voix de référence (Qwen3-TTS Base), réécoute chaque réplique, garde la meilleure.
usage : voix_duo.py script.json dossier_repliques"""
import ctypes,gc,torch,soundfile as sf,json,sys,os,re,difflib,unicodedata,numpy as np,librosa
from qwen_tts import Qwen3TTSModel
from transformers import logging; logging.set_verbosity_error()
torch.set_num_threads(2)
D=os.path.dirname(os.path.abspath(__file__))
REF={"G":("voix_ref/gustave.wav","Hé, attends, attends ! Écoute bien, parce que cette histoire est complètement dingue ! Moi, je sais tout, absolument tout. Quoi ? Mais non, j'ai pas peur du tout !"),
"B":("voix_ref/biscotte.wav","Euh… tu es sûr de ça ? Parce que moi, j'ai lu tout le contraire ! Oh là là, mais c'est génial ! Bon, d'accord, vas-y, raconte la suite.")}
m=Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base",device_map="cpu",dtype=torch.bfloat16)
P={k:m.create_voice_clone_prompt(ref_audio=f"{D}/{a}",ref_text=t) for k,(a,t) in REF.items()}
out,seed=sys.argv[2],int(sys.argv[3]); os.makedirs(out,exist_ok=True); lib=ctypes.CDLL("libc.so.6"); k=0
for i,(who,txt,tts,_) in enumerate(json.load(open(sys.argv[1]))):
    if os.path.exists(f"{out}/{i:02d}.wav") or os.path.exists(f"{out}/t{i:02d}_{seed}.wav"): continue
    torch.manual_seed(100*seed+i)
    with torch.inference_mode(): w,sr=m.generate_voice_clone(text=tts or txt,language="French",voice_clone_prompt=P[who],max_new_tokens=110)
    sf.write(f"{out}/t{i:02d}_{seed}.wav",w[0],sr); del w; gc.collect(); lib.malloc_trim(0); print("gen",i,seed,open('/proc/self/status').read().split('VmRSS:')[1].split('kB')[0].strip(),flush=True)
