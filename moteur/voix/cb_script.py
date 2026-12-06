import sys, re, time, torch, torchaudio as ta
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
text, ref, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = [p.strip() for p in re.split(r'(?<=[.!?])\s+', text) if p.strip()]
parts = []
for p in raw:
    if parts and (len(parts[-1]) < 20 or len(parts[-1]) + len(p) < 120): parts[-1] += ' ' + p
    else: parts.append(p)
segs = []; marks = []; t = 0.0
for p in parts:
    w = m.generate(p, language_id="fr", audio_prompt_path=ref, exaggeration=float(__import__("os").environ.get("EX", .5)), cfg_weight=float(__import__("os").environ.get("CFG", .3)), temperature=0.8)
    d = w.shape[1] / m.sr; marks.append([p, round(t, 3), round(t + d, 3)]); t += d + 0.28
    segs.append(w); segs.append(torch.zeros(1, int(m.sr * 0.28)))
ta.save(out, torch.cat(segs, 1), m.sr)
import json; json.dump(marks, open(out + '.json', 'w'), ensure_ascii=False, indent=1); print("ok", len(parts))
