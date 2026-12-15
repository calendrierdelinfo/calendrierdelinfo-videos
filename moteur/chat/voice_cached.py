"""Voix verifiee : chaque morceau est genere, re-ecoute (whisper), compare au texte, regenere si besoin, et coupe proprement."""
import sys, re, json, os, difflib, unicodedata, torch, torchaudio as ta, numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
torch.set_num_threads(2)
text, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
EX = float(os.environ.get("EX", .5)); CFG = float(os.environ.get("CFG", .3))
tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
asr = WhisperModel('small', device='cpu', compute_type='int8')
def n(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", x).split()
raw = [p.strip() for p in re.split(r'(?<=[.!?])\s+', text) if p.strip()]
parts = []
for p in raw:
    if parts and (len(parts[-1]) < 20 or len(parts[-1]) + len(p) < 120): parts[-1] += ' ' + p
    else: parts.append(p)
segs, marks, t = [], [], 0.0
import os.path
for pi,p in enumerate(parts):
    cf=f'chunk_{pi}.pt'
    if os.path.exists(cf):
        w,sc=torch.load(cf); d=w.shape[1]/tts.sr; marks.append([p,round(t,3),round(t+d,3),sc]); t+=d+0.3; segs.append(w); segs.append(torch.zeros(1,int(tts.sr*0.3))); continue
    best = None
    for attempt in range(4):
        w = tts.generate(p, language_id="fr", audio_prompt_path=ref, exaggeration=EX, cfg_weight=CFG, temperature=0.75 if attempt else 0.8)
        a16 = ta.functional.resample(w, tts.sr, 16000)[0].numpy().astype(np.float32)
        sg, _ = asr.transcribe(a16, language='fr', word_timestamps=True)
        words = [x for s in sg for x in s.words]
        got = " ".join(x.word for x in words)
        score = difflib.SequenceMatcher(None, n(p), n(got)).ratio()
        end = (words[-1].end + .18) if words else w.shape[1] / tts.sr
        w = w[:, :int(min(end, w.shape[1] / tts.sr) * tts.sr)]
        print(f"[{attempt}] {score:.2f} | {got}", flush=True)
        if best is None or score > best[0]: best = (score, w)
        if score >= .88: break
    w = best[1]; d = w.shape[1] / tts.sr
    fade = int(tts.sr * .03); w[:, -fade:] *= torch.linspace(1, 0, fade)
    torch.save((w,round(best[0],2)),cf)
    marks.append([p, round(t, 3), round(t + d, 3), round(best[0], 2)]); t += d + 0.3
    segs.append(w); segs.append(torch.zeros(1, int(tts.sr * 0.3)))
ta.save(out, torch.cat(segs, 1), tts.sr)
json.dump(marks, open(out + ".json", "w"), ensure_ascii=False, indent=1)
print("ok", [m[3] for m in marks])
