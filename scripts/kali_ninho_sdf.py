"""« Ninho : 4 Stades de France » Short (Kali style): his voice note (with his « Yessir ») announcing Ninho's four Stade de France
dates (20-23 avril 2028), equalling Coldplay's record, ticketing (prévente jeudi 3 décembre 10 h, vente générale vendredi
4 décembre 14 h), over the official teaser (16:9 fill-cropped) with the teaser's « mets-moi 4 Stades de France » line inserted
with its own sound, the official poster as a tilted 3D proof, 3D cards, a 1 → 4 counter, blanks cut, word-by-word neon captions,
his logo top left, library transitions, no added music (the teaser's own sound only under the insert). Voice as recorded.
usage: kali_ninho_sdf.py WORK OUT.mp4   (WORK: voix.mp3, w.json, v1.mp4 teaser, vw.json teaser words, affiche.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
VOICE = dur(f"{WORK}/voix.mp3")
INS = (23.60, 25.65)                                   # teaser: « … et mets-moi 4 Stades de France, s'il te plaît »
CUT_AT = 6.70                                          # inserted after « Ninho va encore marquer l'histoire »
GAPS = [(22.98, 23.55), (24.25, 24.80), (26.04, 26.35)]  # blanks between his « waouh », cut
def vcut(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)
INS_D = INS[1] - INS[0]
def to(t):                                             # voice time -> output time
    t2 = vcut(t); return t2 if t < CUT_AT else t2 + INS_D
O_INS = vcut(CUT_AT)
DUR = to(VOICE) + 0.4; N = int(DUR * FPS)
BLUE = (120, 190, 255)

# ---------- captions ----------
REN = [(0.00, "Yessir,"), (1.84, "Big Vass"), (4.56, "Ninho"), (8.30, "4"), (15.06, "ouf."), (18.34, "Coldplay,"), (19.62, "artiste"),
       (24.54, "4"), (25.66, "France !"), (31.44, "10h"), (35.20, "4"), (36.08, "14h."), (37.82, "Big Vass"), (39.10, "peace !")]
RM = [2.00, 27.10, 36.40, 37.98]
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in GAPS): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    w["s"] = to(w["s"]); words.append(w)
for w in json.load(open(f"{WORK}/vw.json")):                       # the teaser line
    if INS[0] <= w["s"] < INS[1] and w["w"] not in ("te", "plaît."):
        words.append({"w": {"stats": "Stades", "francs,": "France,", "s'il": "s'il te plaît."}.get(w["w"], w["w"]), "s": O_INS + w["s"] - INS[0]})
words.sort(key=lambda w: w["s"])
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage: the teaser, 16:9 -> 9:16 fill crop ----------
def frames(t0, d, cx=0.5):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(d + 0.3), "-i", f"{WORK}/v1.mp4", "-an", "-vf",
                          f"scale=-2:{H}:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:0,unsharp=5:5:0.5,fps={FPS},eq=contrast=1.06:saturation=1.1",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
SCENES = [  # (output start, kind, teaser start, crop centre)
    (0.0, "vid", 0.0, 0.5), (to(2.80), "vid", 5.0, 0.5), (O_INS, "vid", INS[0], 0.62), (to(7.10), "vid", 33.0, 0.5),
    (to(12.94), "vid", 3.2, 0.5), (to(15.30), "rec", 18.0, 0.62), (to(21.58), "vid", 6.0, 0.5), (to(26.30), "poster", None, 0),
    (to(36.70), "endposter", None, 0)]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
AFF = np.asarray(Image.open(f"{WORK}/affiche.jpg").convert("RGB"))[..., ::-1].astype(np.float32) / 255
def poster(k, d):
    img = bg("black", k + 30) * 0.9
    hh = 1060; s = hh / AFF.shape[0]; f = cv2.resize(AFF, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = f.shape[:2]
    rgba = glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), BLUE, 18, 0.8)
    e = 1 - (1 - min(k / 0.5, 1)) ** 3; tl = (1 - e) * 0.25 + 0.03 * np.sin(k * 1.3); hh2, ww2 = rgba.shape[:2]
    src = np.float32([[0, 0], [ww2, 0], [ww2, hh2], [0, hh2]]); dy = tl * hh2 * 0.5
    rgba = cv2.warpPerspective(rgba, cv2.getPerspectiveTransform(src, np.float32([[0, dy], [ww2, 0], [ww2, hh2], [0, hh2 - dy]])), (ww2, hh2))
    paste(img, rgba, W / 2, 760, (0.85 + 0.15 * e) * (1 + 0.02 * k / d), min(k / 0.1, 1)); return img
def footage(i, k):
    s0, kind, a, cx = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0
    if kind == "poster": return poster(k, d)
    if kind == "endposter": return poster(k + 2.0, d) * 0.55                # the poster again, darker, under the end card
    if i not in _c: _c.clear(); _c[i] = frames(a, d, cx)
    c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
    z = 1.0 + 0.04 * k / d + 0.04 * max(0, 1 - k / 0.15)
    f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    return f * (0.45 if kind == "rec" else 1.0)

# ---------- graphics ----------
def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
ANN = block("ANNONCE", "ANNONCE !", 1000, 520)
SDF = block("4 STADES", "DE FRANCE", 1000, 560)
END = block("RDV EN", "AVRIL 2028", 1000, 520)
PRE = block("PRÉVENTE", "JEUDI 3 DÉC. 10H", 960, 380)
GEN = block("VENTE GÉNÉRALE", "VENDREDI 4 DÉC. 14H", 960, 380)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    i, k = scene(t); img = footage(i, k)
    if i == 0: stack(img, t, [(0.0, "YESSIR !", YEL)], 160, 420, 0)
    elif i == 1:
        card(img, ANN, t, to(3.44), 420)
        stack(img, t, [(to(4.56), "NINHO VA MARQUER", WHT), (to(5.84), "L'HISTOIRE", GOLD)], 110, 1330, 135)
    elif i == 2: pass                                                # the teaser speaks
    elif i == 3:
        card(img, SDF, t, to(8.30), 420)
        for n, tt in enumerate((10.54, 11.18, 11.18, 11.66)):        # the four dates drop in, one by one
            if t >= to(tt) + n * 0.12:
                im, _ = neon(f"{20 + n} AVRIL", 100, BLUE if n < 3 else GOLD); paste(img, im, 290 if n % 2 == 0 else 790, 1250 + (n // 2) * 140, popk(t, to(tt) + n * 0.12))
        if t >= to(12.22): im, _ = neon("2028", 150, GOLD); paste(img, im, W / 2, 1560, popk(t, to(12.22)))
    elif i == 4: stack(img, t, [(to(14.74), "UN TRUC DE OUF", YEL)], 150, 420, 0)
    elif i == 5:
        stack(img, t, [(to(17.38), "ÉGALER LE RECORD DE", WHT), (to(18.34), "COLDPLAY", BLUE), (to(18.34) + 0.4, "4 STADES DE FRANCE EN 2022", WHT)], 95, 360, 125)
        if t >= to(20.22): im, _ = neon("NINHO PEUT LE FAIRE", 110, GOLD); paste(img, im, W / 2, 1150, popk(t, to(20.22)))
    elif i == 6:
        for tt in (22.78, 23.66):
            if t >= to(tt): im, _ = neon("WAOUH", 200, YEL); paste(img, im, W / 2, 500 if tt < 23 else 760, popk(t, to(tt)))
        for n in range(4):                                           # 1 -> 4 counter
            if t >= to(24.54) + n * 0.18:
                im, _ = neon(str(n + 1), 260, GOLD if n == 3 else WHT); paste(img, im, W / 2, 1180, popk(t, to(24.54) + n * 0.18), 1.0 if n == 3 or t < to(24.54) + (n + 1) * 0.18 else 0.0)
    elif i == 7:
        if t >= to(29.92): card(img, PRE, t, to(29.92), 1420)
        if t >= to(33.28): card(img, GEN, t, to(33.28), 1420)
    elif i == 8:
        card(img, END, t, to(37.10), 1350)
        if t > DUR - 0.4: img *= max(0.0, (DUR - t) / 0.4)
    paste(img, LOGO_S, 130, 130)
    return img

# ---------- captions ----------
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: G,Anton,130,&H6000E5FF,&H0000E5FF,&H8000C8FF,&H00000000,0,0,0,0,100,100,1,0,1,10,0,5,40,40,0,1
Style: W,Anton,130,&H0000E5FF,&H0000E5FF,&H00000000,&H99000000,0,0,0,0,100,100,1,0,1,4,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
WHITE = {"ninho", "stades", "france", "france,", "france !", "coldplay,", "big vass", "4"}
REDW = {"l'histoire.", "2028", "ouf.", "record", "exploit", "pré-ventes", "générale"}
for w in words:
    i, _ = scene(w["s"])
    y = 1820 if i in (3, 7) else 1720
    lw = w["w"].lower()
    col = r"\c&H002A2AFF&\3c&H002A2AFF&" if lw in REDW else (r"\c&H00FFFFFF&\3c&H00FFFFFF&" if lw in WHITE else "")
    txt = w["w"].upper().strip(",.…: ") or w["w"]
    pp = r"\fscx72\fscy72\t(0,90,\fscx108\fscy108)\t(90,150,\fscx100\fscy100)"
    ass.append(f"Dialogue: 0,{ts(w['s'])},{ts(max(w['e'], w['s'] + 0.15))},G,,0,0,0,,{{\\an5\\pos(540,{y}){col}\\blur14{pp}}}{txt}")
    ass.append(f"Dialogue: 1,{ts(w['s'])},{ts(max(w['e'], w['s'] + 0.15))},W,,0,0,0,,{{\\an5\\pos(540,{y}){col.split(chr(92) + '3c')[0] if col else ''}{pp}}}{txt}")
open(f"{WORK}/caps.ass", "w").write("\n".join(ass) + "\n")

# ---------- transitions ----------
def trans(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, "transitions", name), "-vf", f"fps={FPS},scale=-2:{H},crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
TR = {"burn": (trans("burn-transition-12.mp4"), 11 / 30), "red": (trans("red-flash-39.mp4"), 17 / 30),
      "bw": (trans("bw-flash-33.mp4"), 4 / 23.976), "light": (trans("light-flash-23.mp4"), 5 / 23.976)}
NAMES = ["light", "red", "burn", "bw", "light", "red", "burn", "bw"]
TRANS = [(s[0], NAMES[(n - 1) % len(NAMES)]) for n, s in enumerate(SCENES) if n > 0]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS; img = draw(t); i, k = scene(t)
    if 0 < k < 0.07 and t > 0.1: img = np.clip(img + (0.07 - k) / 0.07 * 0.45, 0, 1)
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((t - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- sound: his voice (blanks cut) + the teaser line + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; mix = np.zeros(L, np.float32)
def place(snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), L - i0)
    if n > 0: mix[i0:i0 + n] += snd[:n] * g
def load(p, ss=0.0, d=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).copy()
def fade(x, f=0.02):
    n = int(f * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
bounds = [0.0]
for a, b in GAPS: bounds += [a, b]
bounds.append(VOICE); segs = [(bounds[j], bounds[j + 1]) for j in range(0, len(bounds), 2)]
for a, b in segs:                                                    # split the voice at the insert point too
    for a2, b2 in ((a, min(b, CUT_AT)), (max(a, CUT_AT), b)):
        if b2 - a2 > 0.05: place(fade(voice[int(a2 * SR):int(b2 * SR)]), to(a2), 1.0)
ins = load(f"{WORK}/v1.mp4", INS[0], INS_D); place(fade(ins * ref / (np.sqrt(np.mean(ins ** 2)) + 1e-9), 0.06), O_INS, 1.0)
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(wh[m % 4], t0 - 0.13, 0.2)
for t0 in (to(3.44), to(8.30), to(18.34), to(22.78), to(23.66), to(29.92), to(33.28), to(37.10)): place(hit, t0, 0.45)
for n in range(4): place(load(S("synth-click.wav")), to(24.54) + n * 0.18, 0.6)
place(load(S("camera-shutter-short.mp3")), to(26.30), 0.45)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
