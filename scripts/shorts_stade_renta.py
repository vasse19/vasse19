"""5 vertical Shorts cut from the finished 16:9 YouTube video (« Remplir un stade, ça rapporte combien ? »), same layout as
shorts_booba_rapivoire.py: blurred frame background, the 16:9 video in a glowing card, 3D title, neon word captions,
end card « LA VIDÉO COMPLÈTE SUR YOUTUBE ».
usage: shorts_stade_renta.py FULL_16x9.mp4 WORK OUTDIR   (WORDS_ONLY=1 prints the words without rendering)"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, paste, neon, glow_rgba, rgba_file, bg, block

SRC, WORK, OUTDIR = sys.argv[1:4]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
MODEL = os.path.expanduser("~/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v3-int8")
os.makedirs(WORK, exist_ok=True)

COMMON = {"nito": "NITO", "valde": "Vald", "mercus": "Merkus", "dizib": "Didi B", "contes": "comptes", "aufet-boigny": "Houphouët-Boigny,", "afrique": "Afrique", "toussa": "Tout ça", "félicit": "Félicia"}
W_NAMES = {"vald", "bercy", "coldplay", "taylor", "swift", "beyoncé", "didi", "b", "fally", "ipupa", "abidjan", "afrique", "nito", "billet", "stade", "himra", "ebimpé"}
SHORTS = [  # name, [(start, end) ranges in the finished video, joined], 3D title (chrome | red), word fixes, emphasis words (white / red)
    ("stade_renta_dababy", [(0.0, 26.88)], "DE 500 000 $", "À 30 000 $",     # cold open: his French translation of the DaBaby / Vald clips as captions
     {"_repl": [(0.0, 2.9, "Ton plus gros cachet ? Pas 1 350 $, je sais."), (2.9, 4.75, "500 000 $. Damn."),
                (4.75, 8.5, "Quand ça a mal tourné, c'est descendu à combien ?"), (8.5, 10.6, "Oh là, écoute… fallait continuer."),
                (10.6, 12.75, "C'est sûrement redescendu à 30 000 $."), (12.75, 13.0, ""), (13.0, 17.85, "9 sur 10 ne prennent pas un euro et s'endettent."),
                (17.85, 18.6, "90 000")]}, W_NAMES | {"500", "30"}, {"pauvres", "personnes", "millions", "s'endettent", "damn"}),
    ("stade_renta_billet_100", [(90.80, 146.60)], "TON BILLET À 100 €", "IL RESTE 8 €",
     {"_repl": [(0.0, 5.9, "Prenons un billet à 100 €. Une organisation américaine d'agents et de managers indépendants, la NITO, a"),
                (7.2, 7.7, "type."), (28.7, 29.95, "40,80."), (37.0, 37.85, "D'après les")]}, W_NAMES, {"rien", "8", "petite", "frais"}),
    ("stade_renta_vald", [(194.60, 227.90)], "SALLE PLEINE", "-500 000 €",
     {"_repl": [(4.7, 5.6, "l'Accor Arena,"), (19.85, 21.4, ""), (21.4, 26.4, "750 000 € de chiffre d'affaires…"), (26.4, 27.85, "… et on en perd 500.")]},
     W_NAMES, {"pertes,", "pleine.", "rêve.", "demi-million", "perd"}),
    ("stade_renta_coldplay", [(250.00, 291.90)], "COLDPLAY", "250 M£ DE BÉNÉFICE",
     {"encore": "encore :", "dégagé": "a dégagé", "pas": "pari", "chiffres": "chiffre",
      "_repl": [(9.0, 9.6, "ces comptes,"), (10.3, 11.4, "Music of the Spheres"), (30.7, 31.2, "dates. Il y a"), (33.7, 34.3, "VIP,")]}, W_NAMES, {"folles.", "jackpot", "risqué"}),
    ("stade_renta_afrique", [(292.10, 338.30), (351.78, 356.78)], "UN STADE EN AFRIQUE", "RENTABLE ?",
     {"billboard": "Billboard", "polestar": "Pollstar",
      "_repl": [(6.0, 14.0, "d'Ebimpé, c'est 60 000 places assises. Et il y a quelques jours, Himra a performé dans ce stade. Mais là, le problème, c'est que"),
                (29.4, 34.1, "500 millions de francs CFA, soit environ 760 000 euros."), (36.1, 37.85, "environ 5 000 francs CFA"), (39.3, 40.2, "Résultat, d'après la")]},
     W_NAMES, {"prestige", "8", "rentable"}),
]

def cut(name, rng):
    """The short's source: one or several ranges of the finished video, each cut on its own then joined (low memory)."""
    out = f"{WORK}/{name}_src.mp4"
    if not os.path.exists(out):
        parts = []
        for i, (x, y) in enumerate(rng):
            pp = f"{WORK}/{name}_part{i}.mp4"; parts.append(pp)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(x), "-t", str(y - x), "-i", SRC, "-af", f"afade=t=in:d=0.03,afade=t=out:st={y - x - 0.05:.3f}:d=0.05",
                            "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", pp], check=True)
        open(f"{WORK}/{name}_list.txt", "w").write("".join(f"file '{pp}'\n" for pp in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{WORK}/{name}_list.txt", "-c", "copy", out], check=True)
    return out, sum(y - x for x, y in rng)
EXPORT = json.load(open(os.environ["EXPORT_WORDS"]))["words"]   # his words at their time in the finished video (yt_stade_renta.py EXPORT_WORDS=…)
def asr(name, a, b):
    """Words of the short from the long video's own transcript (better than re-transcribing the cut), shifted to the short's time."""
    rng = next(r for n, r, *_ in SHORTS if n == name); out, acc = [], 0.0
    for x, y in rng:
        out += [{"w": w["w"], "s": acc + w["s"] - x} for w in EXPORT if x <= w["s"] < y - 0.05]; acc += y - x
    return out

def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
HEAD = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: G,Anton,128,&H6000E5FF,&H0000E5FF,&H8000C8FF,&H00000000,0,0,0,0,100,100,1,0,1,10,0,5,40,40,0,1
Style: W,Anton,128,&H0000E5FF,&H0000E5FF,&H00000000,&H99000000,0,0,0,0,100,100,1,0,1,4,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""

# end card (2.6 s): his red background, logo, « LA VIDÉO COMPLÈTE SUR YOUTUBE »
END_DUR = 2.6
endmp4 = f"{WORK}/endcard.mp4"
if not os.path.exists(endmp4):
    logo = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 560)
    ttl = block("LA VIDÉO COMPLÈTE", "SUR YOUTUBE", 1000, 620)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-i", os.path.join(LIB, "sfx/synth-hit.wav"), "-filter_complex", "[1:a]volume=0.5,apad,aresample=48000[a]",
                            "-map", "0:v", "-map", "[a]", "-t", str(END_DUR), "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", endmp4], stdin=subprocess.PIPE)
    for i in range(int(END_DUR * FPS)):
        t = i / FPS; img = bg("red", t) * 0.7
        paste(img, logo, W / 2, 560, 0.9 + 0.1 * min(t / 0.25, 1))
        paste(img, ttl, W / 2, 1180, 0.55 + 0.5 * min(t / 0.12, 1) - 0.05 * min(max(t - 0.12, 0) / 0.1, 1))
        im, _ = neon("LIEN EN DESCRIPTION / EN BIO", 54, YEL); paste(img, im, W / 2, 1600, 1.0, min(max(t - 0.5, 0) / 0.15, 1))
        enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()

CARD_W, CARD_Y = 1000, 900
CARD_H = int(CARD_W * 9 / 16)
g = glow_rgba(np.dstack([np.zeros((CARD_H, CARD_W, 3), np.float32), np.ones((CARD_H, CARD_W), np.float32)]), (255, 255, 255), 24, 1.1)
cv2.imwrite(f"{WORK}/glow.png", (np.dstack([g[..., [2, 1, 0]], g[..., 3:]]) * 255).astype(np.uint8))

ONLY = os.environ.get("ONLY")
os.makedirs(OUTDIR, exist_ok=True)
for name, rng, top, bot, fixes, white, red in SHORTS:
    if ONLY and ONLY not in name: continue
    CUR, b = cut(name, rng); a = 0.0
    words = asr(name, a, b)
    fx = {**COMMON, **fixes}
    for t0, t1, text in fixes.get("_repl", []):          # passages the ASR got wrong: his exact words, spread over the same time
        words = [w for w in words if not (t0 <= w["s"] < t1)]; toks = text.split(); L = sum(len(x) + 2 for x in toks); acc = 0
        for x in toks: words.append({"w": x.replace("_", " "), "s": t0 + (t1 - t0) * acc / L}); acc += len(x) + 2
    if "_clip" in fixes:                                  # interview inserted in the video: words from the clip's own transcript
        c0, c1, js, ss = fixes["_clip"]; cw = json.load(open(os.path.join(WORK, "..", "clips", js)))
        words = [w for w in words if not (c0 <= w["s"] < c1)] + [{"w": w["w"], "s": c0 + w["s"] - ss} for w in cw if ss <= w["s"] < ss + (c1 - c0) - 0.1]
    words = sorted([w for w in words if not any(x <= w["s"] < y for x, y in fixes.get("_drop", []))], key=lambda w: w["s"])
    out_words = []
    for w in words:
        k = w["w"].lower().strip(",.?!…«» :")
        if not k: continue                                # lone « ? » / « : » tokens
        if k in fx and not k.startswith("_"):
            if fx[k] is None: continue
            w = {**w, "w": fx[k]}
        out_words.append(w)
    for i, w in enumerate(out_words):
        nxt = out_words[i + 1]["s"] if i + 1 < len(out_words) else b - a
        w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))
    print(name, " | ".join(f"{w['w']}@{w['s']:.2f}" for w in out_words), flush=True)
    if os.environ.get("WORDS_ONLY"): continue
    ass = [HEAD]
    for w in out_words:
        key = w["w"].lower().strip(",.?!…«» :")
        col = r"\c&H002A2AFF&\3c&H002A2AFF&" if key in red else (r"\c&H00FFFFFF&\3c&H00FFFFFF&" if key in white else "")
        txt = w["w"].upper().strip(",.… ") or w["w"]
        pop = r"\fscx72\fscy72\t(0,90,\fscx108\fscy108)\t(90,150,\fscx100\fscy100)"
        s0, e0 = w["s"], max(w["e"], w["s"] + 0.15)
        ass.append(f"Dialogue: 0,{ts(s0)},{ts(e0)},G,,0,0,0,,{{\\an5\\pos(540,1480){col}\\blur14{pop}}}{txt}")
        ass.append(f"Dialogue: 1,{ts(s0)},{ts(e0)},W,,0,0,0,,{{\\an5\\pos(540,1480){col.split(chr(92) + '3c')[0] if col else ''}{pop}}}{txt}")
    open(f"{WORK}/{name}.ass", "w").write("\n".join(ass) + "\n")
    t3 = block(top, bot, 1000, 470)
    Image.fromarray((t3 * 255).astype(np.uint8)).save(f"{WORK}/{name}_title.png")
    out = os.path.join(OUTDIR, f"{name}.mp4")
    fc = (f"[0:v]split[a][b];[a]scale=-2:{H},crop={W}:{H},boxblur=40:4,eq=brightness=-0.32:saturation=1.2[bgv];"
          f"[b]scale={CARD_W}:{CARD_H}[fg];[bgv][2:v]overlay=(W-w)/2:{CARD_Y}-h/2:shortest=1[g1];[g1][fg]overlay=(W-w)/2:{CARD_Y}-h/2[g2];"
          f"[1:v]format=rgba,fade=in:st=0:d=0.15:alpha=1[ti];[g2][ti]overlay=(W-w)/2:330-h/2:shortest=1[g3];"
          f"[g3]ass={WORK}/{name}.ass:fontsdir={os.path.dirname(ANTON)},fps={FPS},format=yuv420p,setsar=1[mv];"
          f"[0:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=out:st={b - a - 0.25:.2f}:d=0.25[ma];"
          f"[3:v]fps={FPS},format=yuv420p,setsar=1[ev];[3:a]aformat=channel_layouts=stereo[ea];[mv][ma][ev][ea]concat=n=2:v=1:a=1[v][au]")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(b - a), "-i", CUR, "-loop", "1", "-i", f"{WORK}/{name}_title.png",
                    "-loop", "1", "-i", f"{WORK}/glow.png", "-i", endmp4, "-filter_complex", fc,
                    "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "slow", "-crf", "20",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
    print("done", out, flush=True)
