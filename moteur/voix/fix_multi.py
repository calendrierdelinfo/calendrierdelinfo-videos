"""Régénère plusieurs morceaux d'une voix (voice_ok) jusqu'à ce que la transcription contienne les motifs voulus.
usage : python fix_multi.py voix.wav ref.wav '{"0": ["leguisous", "plante parasite$"], "3": ["grainedegui"]}'
Chaque motif est une regex testée sur la transcription sans espaces ni ponctuation, en minuscules."""
import sys, json, re, unicodedata, torch, torchaudio as ta, numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
torch.set_num_threads(2)
wav, ref, rules = sys.argv[1], sys.argv[2], {int(k): v for k, v in json.loads(sys.argv[3]).items()}
def n(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn"); return re.sub(r"[^a-z0-9]", "", x)
tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); asr = WhisperModel('small', device='cpu', compute_type='int8')
marks = json.load(open(wav + ".json")); full, sr = ta.load(wav)
for idx in sorted(rules, reverse=True):
    best = None
    for attempt in range(8):
        w = tts.generate(marks[idx][0], language_id="fr", audio_prompt_path=ref, exaggeration=.5, cfg_weight=.3, temperature=.7 + .03 * attempt)
        a16 = ta.functional.resample(w, tts.sr, 16000)[0].numpy().astype(np.float32)
        ws = [x for s in asr.transcribe(a16, language='fr', word_timestamps=True)[0] for x in s.words]
        got = " ".join(x.word for x in ws); ok = sum(bool(re.search(r, n(got))) for r in rules[idx])
        print(idx, attempt, ok, got, flush=True)
        end = ws[-1].end + .18 if ws else w.shape[1] / tts.sr; w = w[:, :int(min(end, w.shape[1] / tts.sr) * tts.sr)]
        fade = int(tts.sr * .03); w[:, -fade:] *= torch.linspace(1, 0, fade)
        if best is None or ok > best[0]: best = (ok, w)
        if ok == len(rules[idx]): break
    w = best[1]; s0, s1 = int(marks[idx][1] * sr), int(marks[idx][2] * sr)
    full = torch.cat([full[:, :s0], w, full[:, s1:]], 1)
    delta = w.shape[1] / sr - (marks[idx][2] - marks[idx][1]); marks[idx][2] = round(marks[idx][1] + w.shape[1] / sr, 3)
    for m in marks[idx + 1:]: m[1] = round(m[1] + delta, 3); m[2] = round(m[2] + delta, 3)
ta.save(wav, full, sr); json.dump(marks, open(wav + ".json", "w"), ensure_ascii=False, indent=1); print("ok")
