import sys, json, re, torch, torchaudio as ta, numpy as np
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from faster_whisper import WhisperModel
torch.set_num_threads(2)
wav, idx, must, text = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
tts = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); asr = WhisperModel('small', device='cpu', compute_type='int8')
marks = json.load(open(wav + ".json"))
full, sr = ta.load(wav)
for attempt in range(5):
    w = tts.generate(text, language_id="fr", audio_prompt_path="ref_leda.wav", exaggeration=.5, cfg_weight=.3, temperature=.75)
    a16 = ta.functional.resample(w, tts.sr, 16000)[0].numpy().astype(np.float32)
    ws = [x for s in asr.transcribe(a16, language='fr', word_timestamps=True)[0] for x in s.words]
    got = " ".join(x.word for x in ws); print(attempt, got, flush=True)
    if must in got.replace(" ", ""):
        end = ws[-1].end + .18; w = w[:, :int(min(end, w.shape[1] / tts.sr) * tts.sr)]; break
s0, s1 = int(marks[idx][1] * sr), int(marks[idx][2] * sr)
new = torch.cat([full[:, :s0], w, full[:, s1:]], 1)
delta = w.shape[1] / sr - (marks[idx][2] - marks[idx][1])
marks[idx][2] = round(marks[idx][1] + w.shape[1] / sr, 3)
for m in marks[idx + 1:]: m[1] = round(m[1] + delta, 3); m[2] = round(m[2] + delta, 3)
ta.save(wav, new, sr); json.dump(marks, open(wav + ".json", "w"), ensure_ascii=False, indent=1); print("ok", delta)
