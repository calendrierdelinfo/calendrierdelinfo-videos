"""Style « vrai dessin animé 2D » via fal.ai (brief de Maréva du 12 déc. 2026).
Chaque plan : image clé dessinée (nano-banana/edit, avec la fiche personnage en référence pour garder le même héros)
-> animée en clip de 5 s (Kling 2.5 Turbo image-to-video) -> montage + voix FR + musique + sous-titres.

Clé : variable d'environnement FAL_KEY (jamais dans le dépôt GitHub, il est public).
  python3 -I anime.py sheet spec.json   -> fiche personnage ref.png (si absente)
  python3 -I anime.py keys  spec.json   -> images clés kNN.png (manquantes seulement)
  python3 -I anime.py clips spec.json   -> clips cNN.mp4 (manquants seulement)
  python3 -I anime.py make  spec.json   -> montage final spec["out"].mp4 (voix + musique + sous-titres)
spec.json :
{ "style": "traditional hand-drawn 2D anime, visible slightly irregular ink outlines, flat painted colours, illustrated shadows, ...",
  "character": "fiche du héros en anglais (vêtements, cheveux...)",
  "shots": [{"key": "ce que montre l'image clé", "motion": "ce qui bouge pendant 5 s", "dur": "5"}],
  "voice": "voix.wav", "words": "words.json", "out": "/home/claude/caseNN/caseNN", "offset": 0.3 }
"""
import sys, os, json, subprocess, urllib.request, re
import fal_client

IMG = "fal-ai/nano-banana/edit"
IMG_T2I = "fal-ai/nano-banana"
I2V = "fal-ai/kling-video/v2.5-turbo/standard/image-to-video"
NEG = "3d render, cgi, photorealistic, flat vector, infographic, text, letters, watermark, blur, distorted face, extra limbs"


def dl(url, path):
    urllib.request.urlretrieve(url, path); return path


def sheet(spec, base):
    p = os.path.join(base, "ref.png")
    if os.path.exists(p): return p
    r = fal_client.subscribe(IMG_T2I, arguments={"prompt": f"Character sheet, full body, front view, plain light background. {spec['character']}. {spec['style']}. No text.",
                                                 "aspect_ratio": "9:16", "num_images": 1})
    return dl(r["images"][0]["url"], p)


def keys(spec, base):
    ref = fal_client.upload_file(sheet(spec, base))
    for i, s in enumerate(spec["shots"]):
        p = os.path.join(base, f"k{i:02d}.png")
        if os.path.exists(p): continue
        if s.get("ref", True):
            prompt = (f"{s['key']}. The main character is exactly the person of the reference image (same face, hair, clothes). "
                      f"Vertical 9:16 frame. {spec['style']}. No text, no letters, no watermark.")
            r = fal_client.subscribe(IMG, arguments={"prompt": prompt, "image_urls": [ref], "aspect_ratio": "9:16", "num_images": 1})
        else:   # plan sans le héros (ex. flash-back) : même style, sans référence
            r = fal_client.subscribe(IMG_T2I, arguments={"prompt": f"{s['key']}. Vertical 9:16 frame. {spec['style']}. No text, no letters, no watermark.",
                                                         "aspect_ratio": "9:16", "num_images": 1})
        dl(r["images"][0]["url"], p); print("key", i, flush=True)


def clips(spec, base):
    for i, s in enumerate(spec["shots"]):
        p = os.path.join(base, f"c{i:02d}.mp4")
        if os.path.exists(p): continue
        url = fal_client.upload_file(os.path.join(base, f"k{i:02d}.png"))
        r = fal_client.subscribe(I2V, arguments={"prompt": f"{s['motion']}. Hand-drawn 2D animation, natural character movement, expressive face.",
                                                 "image_url": url, "duration": s.get("dur", "5"), "negative_prompt": NEG, "cfg_scale": 0.5})
        dl(r["video"]["url"], p); print("clip", i, flush=True)


def ass_time(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def make(spec, base):
    out = spec["out"]; O = spec.get("offset", .3)
    n = len(spec["shots"])
    # 1) assemblage des clips en 1080x1920
    parts = []
    for i in range(n):
        q = os.path.join(base, f"n{i:02d}.mp4")
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", os.path.join(base, f"c{i:02d}.mp4"), "-an",
                        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", q], check=True)
        parts.append(q)
    lst = os.path.join(base, "list.txt"); open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out + "_v.mp4"], check=True)
    # 2) sous-titres mot à mot (ASS, mot courant en or)
    words = [w for w in json.load(open(os.path.join(base, spec["words"]))) if w[0] not in ("!", "?")]
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 3 or re.search(r"[.,!?…:;]$", w[0]): groups.append(cur); cur = []
    if cur: groups.append(cur)
    ev = []
    for gi, g in enumerate(groups):
        end_g = (groups[gi + 1][0][1] if gi + 1 < len(groups) else g[-1][2] + .5) + O
        for j, w in enumerate(g):
            t0 = w[1] + O; t1 = (g[j + 1][1] + O) if j + 1 < len(g) else end_g
            txt = " ".join(("{\\c&H4BD2FF&}" + x[0] + "{\\c&HFFFFFF&}") if k == j else x[0] for k, x in enumerate(g))
            ev.append(f"Dialogue: 0,{ass_time(t0)},{ass_time(t1)},S,,0,0,0,,{txt}")
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           "Style: S,Poppins,74,&H00FFFFFF,&H00FFFFFF,&H00140A0F,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,90,90,330,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
    ap = os.path.join(base, "subs.ass"); open(ap, "w").write(ass)
    # 3) musique (moteur maison) + voix
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import fx
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out + "_v.mp4"], capture_output=True, text=True).stdout)
    fx.music(dict(att=O, pere=.2), dur, out + "_m.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", out + "_v.mp4", "-i", out + "_m.wav", "-i", os.path.join(base, spec["voice"]),
                    "-filter_complex", fx.MIX.format(ms=int(O * 1000)) + f";[0:v]ass={ap}[v]",
                    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-b:v", "2200k", "-c:a", "aac", "-b:a", "160k",
                    "-movflags", "+faststart", "-shortest", out + ".mp4"], check=True)
    print("ok", out + ".mp4", round(dur, 1), "s")


if __name__ == "__main__":
    mode, sp = sys.argv[1], sys.argv[2]
    spec = json.load(open(sp)); base = os.path.dirname(os.path.abspath(sp))
    {"sheet": sheet, "keys": keys, "clips": clips, "make": make}[mode](spec, base)
