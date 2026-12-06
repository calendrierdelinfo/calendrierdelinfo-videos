import sys, json, re, unicodedata, difflib, numpy as np, subprocess
from faster_whisper import WhisperModel
wav, script, out = sys.argv[1], sys.argv[2], sys.argv[3]
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", wav, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
a = np.frombuffer(raw, np.float32)
m = WhisperModel('small', device='cpu', compute_type='int8')
segs, _ = m.transcribe(a, language='fr', word_timestamps=True)
ww = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
def n(x):
    x = unicodedata.normalize("NFD", x.lower()); x = "".join(c for c in x if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", x)
st = script.split()
A = [n(x) for x in st]; B = [n(x[0]) for x in ww]
times = [None] * len(st)
for blk in difflib.SequenceMatcher(None, A, B, autojunk=False).get_matching_blocks():
    for k in range(blk.size): times[blk.a + k] = (ww[blk.b + k][1], ww[blk.b + k][2])
# interpolate gaps
known = [i for i, t in enumerate(times) if t]
for i in range(len(st)):
    if times[i] is None:
        p = max([k for k in known if k < i], default=None); q = min([k for k in known if k > i], default=None)
        t0 = times[p][1] if p is not None else 0.0; t1 = times[q][0] if q is not None else ww[-1][2]
        lo = p if p is not None else -1; hi = q if q is not None else len(st)
        f0 = (i - lo) / (hi - lo); f1 = (i - lo + 1) / (hi - lo)
        times[i] = (t0 + (t1 - t0) * f0 - 0, t0 + (t1 - t0) * f1)
json.dump([[w, round(t[0], 3), round(t[1], 3)] for w, t in zip(st, times)], open(out, "w"), ensure_ascii=False)
print(" ".join(x[0] for x in ww))
