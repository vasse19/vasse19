"""« Gazo × Freeze Corleone : Code Noir » Short (Kali style): his « Yessir ! » intro then his voice note (joint project « Code Noir »
out on 25 December, since their Drill FR#4 collaboration), their clip « Select » (TikTok repost, end card unused), the duo photo,
the dark duo visual and the Drill FR#4 cover as tilted 3D captures, 3D cards, word-by-word neon captions, his logo top left,
library transitions, a synthesized drill beat underneath (no copyright). His voice kept as recorded (limiter only); the intro,
recorded very hot, is brought ~4 dB above his voice.
usage: kali_gazo_freeze.py WORK OUT.mp4   (WORK: yessir.mp3, voix.mp3, w.json, v1.mp4, duo_wall.webp, cover_dark.jpg, drillfr4.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
I0 = 2.07                                         # « Yessir ! » (end of the intro), then the voice note from its start
VOICE = dur(f"{WORK}/voix.mp3"); DUR = I0 + VOICE + 0.3; N = int(DUR * FPS)
def to(t): return t + I0                          # voice time -> output time
CYAN = (60, 220, 255)

# ---------- captions ----------
REN = [(3.04, "Freeze Corleone"), (11.28, "FR#4,"), (19.46, "j'ai hâte"), (21.88, "votre avis"), (23.88, "Big Vass"), (24.44, "servir."),
       (25.24, "peace !")]
RM = [21.96, 24.04]
words = [{"w": "Yessir !", "s": 0.16, "e": 1.95}]
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    w["s"] = to(w["s"]); words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage ----------
def frames(t0, d):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(d + 0.3), "-i", f"{WORK}/v1.mp4", "-an", "-vf",
                          f"scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,fps={FPS},eq=contrast=1.06:saturation=1.1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
SCENES = [  # (output start, kind, source / src start)
    (0.0, "vid", 0.3), (to(0.0), "vid", 4.0), (to(2.00), "photo", "duo_wall.webp"), (to(7.26), "dark", "cover_dark.jpg"),
    (to(8.80), "tilt", "drillfr4.jpg"), (to(12.08), "vid", 9.5), (to(15.14), "vid", 17.0), (to(18.18), "vid", 22.0),
    (to(21.00), "dark", "cover_dark.jpg")]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def img_of(name): return np.asarray(Image.open(f"{WORK}/{name}").convert("RGB"))[..., ::-1].astype(np.float32) / 255
def fill(im, z, fy=0.3):
    s = max(W / im.shape[1], H / im.shape[0]) * z; f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    x0 = (f.shape[1] - W) // 2; y0 = int((f.shape[0] - H) * fy); return f[y0:y0 + H, x0:x0 + W].copy()
def footage(i, k):
    s0, kind, a = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0; u = k / d
    if i not in _c: _c.clear(); _c[i] = frames(a, d) if kind == "vid" else img_of(a)
    if kind == "vid":
        c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
        z = 1.0 + 0.04 * u + 0.04 * max(0, 1 - k / 0.15)
        return cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    im = _c[i]
    if kind == "photo": return fill(im, 1.0 + 0.06 * u, 0.4)
    if kind == "dark": return fill(im, 1.0 + 0.05 * u, 0.5) * (0.5 if i == len(SCENES) - 1 else 1.0)
    # tilt: the Drill FR#4 cover as a tilted 3D capture over its own blurred copy
    img = fill(cv2.GaussianBlur(cv2.resize(im, (48, 48)), (0, 0), 3), 1.0) * 0.35
    f = cv2.resize(im, (800, 800), interpolation=cv2.INTER_AREA)
    rgba = glow_rgba(np.dstack([f[..., ::-1], np.ones((800, 800), np.float32)]), (255, 40, 50), 20, 0.9)
    e = 1 - (1 - min(k / 0.5, 1)) ** 3; tl = (1 - e) * 0.25 + 0.03 * np.sin(k * 1.5); hh, ww = rgba.shape[:2]
    src = np.float32([[0, 0], [ww, 0], [ww, hh], [0, hh]]); dy = tl * hh * 0.5
    rgba = cv2.warpPerspective(rgba, cv2.getPerspectiveTransform(src, np.float32([[0, dy], [ww, 0], [ww, hh], [0, hh - dy]])), (ww, hh))
    paste(img, rgba, W / 2, 1000, (0.85 + 0.15 * e) * (1 + 0.03 * u), min(k / 0.1, 1)); return img

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
DING = block("C'EST UNE", "DINGUERIE", 1000, 520)
CODE = block("CODE", "NOIR", 900, 620)
END = block("TON AVIS EN", "COMMENTAIRE", 1000, 520)
X, _ = neon("×", 200, GOLD)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    i, k = scene(t); img = footage(i, k)
    if i == 0: stack(img, t, [(0.1, "YESSIR !", YEL)], 170, 420, 0)
    elif i == 1: card(img, DING, t, to(0.56), 420)
    elif i == 2:
        img *= 0.75
        if t >= to(2.48): im, _ = neon("GAZO", 150, WHT); paste(img, im, W / 2, 300, popk(t, to(2.48)))
        if t >= to(3.04): paste(img, X, W / 2, 440, popk(t, to(3.04))); im, _ = neon("FREEZE CORLEONE", 120, CYAN); paste(img, im, W / 2, 580, popk(t, to(3.04)))
        stack(img, t, [(to(4.64), "PROJET EN COMMUN", YEL), (to(5.84), "LE 25 DÉCEMBRE", RED)], 100, 1330, 120)
    elif i == 3: img *= 0.8; card(img, CODE, t, to(7.82), 1350)
    elif i == 4: stack(img, t, [(to(9.60), "DEPUIS", WHT), (to(10.72), "DRILL FR#4", RED)], 120, 330, 150)
    elif i == 5: stack(img, t, [(to(13.54), "TROP PLAISIR", YEL)], 150, 330, 0)
    elif i == 6: stack(img, t, [(to(16.26), "UN PROJET COMMUN", WHT), (to(17.38), "DU LOURD", RED)], 125, 330, 160)
    elif i == 7: stack(img, t, [(to(19.46), "J'AI HÂTE DE OUF", YEL)], 140, 330, 0)
    else:
        card(img, END, t, to(21.48), 900)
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
WHITE = {"gazo", "freeze corleone", "drill", "fr#4,", "code", "noir.", "big vass"}
REDW = {"dinguerie,", "dinguerie.", "25", "décembre.", "lourd.", "ouf."}
for w in words:
    y = 1720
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
NAMES = ["light", "red", "burn", "bw", "light", "red", "bw", "burn"]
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

# ---------- sound: « Yessir ! » + voice as recorded + synthesized drill beat (low) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(17)
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def s808(f, d=0.7, glide=1.0):
    t_ = tt(d); fr = f * (1 + 1.6 * np.exp(-t_ * 28)) * (1 + (glide - 1) * np.minimum(t_ / d, 1))
    return (np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t_ / 0.35) * 2.2) * 0.8).astype(np.float32)
def snare():
    t_ = tt(0.3); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 20).astype(np.float32), "bandpass", [800, 6000]) * 0.55
def hat(d=0.05): t_ = tt(d); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 70).astype(np.float32), "highpass", 7000) * 0.22
def pad(d, freqs):
    t_ = tt(d); x = sum(np.sin(2 * np.pi * f * t_) for f in freqs); env = np.minimum(1, t_ / 0.3) * np.minimum(1, (d - t_) / 0.3)
    return (x * env * 0.05).astype(np.float32)
B = 60 / 142; ROOTS = [(36.7, (146.8, 174.6, 220.0)), (36.7, (146.8, 174.6, 220.0)), (34.6, (138.6, 164.8, 207.7)), (32.7, (130.8, 155.6, 196.0))]
END_B = DUR - 0.3
for bar in range(int(END_B / (4 * B)) + 1):                       # drill pattern: snare on 3, sliding 808s, triplet hats
    t0 = I0 + bar * 4 * B
    if t0 >= END_B: break
    r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    for bo, gl in ((0, 1.0), (1.5, 1.12), (2.75, 0.94)): place(bed, s808(r, 0.7, gl), t0 + bo * B, 0.8)
    place(bed, snare(), t0 + 2 * B, 0.75)
    for h in range(12): place(bed, hat(), t0 + h * B / 3, 0.7 if h % 3 == 0 else 0.4)
bed[int(END_B * SR):] *= np.exp(-np.arange(L - int(END_B * SR)) / SR / 0.3)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for t0 in (0.1, to(0.56), to(3.04), to(7.82), to(10.72), to(21.48)): place(fx, hit, t0, 0.45)
place(fx, load(S("camera-shutter-short.mp3")), to(8.80), 0.45)
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
intro = load(f"{WORK}/yessir.mp3")[:int(I0 * SR)]
intro *= ref * 1.6 / (np.sqrt(np.mean(intro[int(0.1 * SR):int(2.0 * SR)] ** 2)) + 1e-9)
n_ = int(0.02 * SR); intro[-n_:] *= np.linspace(1, 0, n_)
mix = np.zeros(L, np.float32); place(mix, intro, 0, 1.0); place(mix, voice, I0, 1.0)
mix += bed * (ref * 0.33 / (np.sqrt(np.mean(bed[int(I0 * SR):int((I0 + VOICE) * SR)] ** 2)) + 1e-9)) + fx
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
