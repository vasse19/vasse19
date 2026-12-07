"""« BadX55 : un artiste à découvrir » Short (Kali style): his voice note (his « Yessir » is at the start) presenting BadX55 — a mix of
DMX and Ja Rule, Ivorian rapper from Abobo, drill / hardcore rap, his single « Abobolais Mignon », guest of Himra's concert at the
Ebimpé stadium (26 December), recognisable by his baseball bat — over his two clips (YouTube screen recordings, 16:9 fill-cropped),
DMX + Ja Rule = BadX55 equation, the single cover and Himra's poster as tilted 3D cards, 3D cards, word-by-word neon captions,
his logo top left, library transitions, a synthesized drill beat underneath (no copyright). Voice as recorded (limiter only).
usage: kali_badx55.py WORK OUT.mp4   (WORK: voix.mp3, w.json, c1.mp4 / c2.mp4 clips, badx.jpg, cover.jpg, dmx.jpg, jarule.jpg, affiche.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
VOICE = dur(f"{WORK}/voix.mp3"); DUR = VOICE + 0.4; N = int(DUR * FPS)
ORANGE = (255, 140, 30)

# ---------- captions ----------
REN = [(0.00, "Yessir !"), (5.60, "Ja Rule."), (7.00, "BadX55,"), (10.28, "d'Abobo."), (13.96, "rap hardcore,"), (16.64, "Abobolais"),
       (17.44, "Mignon"), (23.58, "Himra"), (28.78, "dit à"), (33.26, "batte"), (34.20, "donc,")]
RM = [0.56, 7.32, 17.20, 34.06]
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage ----------
def frames(name, t0, d, cx=0.5):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(d + 0.3), "-i", f"{WORK}/{name}", "-an", "-vf",
                          f"crop=iw:ih*0.96:0:0,scale=-2:{H}:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:0,unsharp=5:5:0.5,fps={FPS},eq=contrast=1.08:saturation=1.1",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
SCENES = [  # (start, kind, source, src start, crop centre)
    (0.0, "vid", "c2.mp4", 2.4, 0.42), (3.76, "eq", None, 0, 0), (6.84, "photo", "badx.jpg", 0, 0), (11.00, "vid", "c2.mp4", 16.0, 0.5),
    (14.88, "cover", "c1.mp4", 9.0, 0.45), (19.40, "vid", "c1.mp4", 19.5, 0.5), (21.08, "poster", "affiche.jpg", 0, 0),
    (25.90, "vid", "c2.mp4", 21.0, 0.5), (29.98, "vid", "c2.mp4", 12.6, 0.45), (32.30, "bat", "badx.jpg", 0, 0), (34.20, "end", "badx.jpg", 0, 0)]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def img_of(name): return np.asarray(Image.open(f"{WORK}/{name}").convert("RGB"))[..., ::-1].astype(np.float32) / 255
def fill(im, z, fy=0.3):
    s = max(W / im.shape[1], H / im.shape[0]) * z; f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    x0 = (f.shape[1] - W) // 2; y0 = int((f.shape[0] - H) * fy); return f[y0:y0 + H, x0:x0 + W].copy()
def card_of(im, w, h, glow, fy=0.2):
    s = max(w / im.shape[1], h / im.shape[0]); f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    x0 = (f.shape[1] - w) // 2; y0 = int((f.shape[0] - h) * fy); f = f[y0:y0 + h, x0:x0 + w].copy()
    f[:6] = f[-6:] = f[:, :6] = f[:, -6:] = np.array(glow[::-1], np.float32) / 255
    return glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), glow, 22, 0.9)
def tilted(im, k, sw=0.0):
    h, w = im.shape[:2]; e = 1 - (1 - min(k / 0.45, 1)) ** 3; tl = (1 - e) * 0.28 + 0.035 * np.sin(k * 1.4 + sw)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dy = tl * h
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, np.float32([[0, dy], [w, -dy * 0.25], [w, h + dy * 0.25], [0, h - dy]])), (w, h)), e
BADX = img_of("badx.jpg")
DMX_C, JA_C = card_of(img_of("dmx.jpg"), 420, 520, WHT), card_of(img_of("jarule.jpg"), 420, 520, WHT, 0.05)
BADX_C = card_of(BADX, 560, 640, RED, 0.1)
COVER_C = card_of(img_of("cover.jpg"), 560, 700, GOLD, 0.0)
AFF = img_of("affiche.jpg"); AFF_C = card_of(AFF, 760, int(760 * AFF.shape[0] / AFF.shape[1]), ORANGE, 0.0)
def footage(i, k):
    s0, kind, src, a, cx = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0; u = k / d
    if kind in ("vid", "cover"):
        if i not in _c: _c.clear(); _c[i] = frames(src, a, d, cx)
        c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
        z = 1.0 + 0.04 * u + 0.04 * max(0, 1 - k / 0.15)
        f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        return f * (0.45 if kind == "cover" else 1.0)
    if kind == "eq": return bg("black", s0 + k)
    if kind == "photo": return fill(BADX, 1.0 + 0.06 * u, 0.15)
    if kind == "bat":                                                  # camera down onto the baseball bat in his hand
        e = 1 - (1 - min(u / 0.7, 1)) ** 3; z = 1.0 + 0.9 * e; s = max(W / BADX.shape[1], H / BADX.shape[0]) * z
        f = cv2.resize(BADX, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        cx = f.shape[1] * (0.5 + 0.17 * e); cy = f.shape[0] * (0.5 + 0.33 * e)
        x0 = int(min(max(cx - W / 2, 0), f.shape[1] - W)); y0 = int(min(max(cy - H / 2, 0), f.shape[0] - H)); return f[y0:y0 + H, x0:x0 + W].copy()
    if kind == "poster": return fill(cv2.GaussianBlur(cv2.resize(AFF, (60, 75)), (0, 0), 2), 1.0) * 0.35
    return fill(BADX, 1.06, 0.15) * 0.4

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
DISC = block("UN ARTISTE", "À DÉCOUVRIR", 1000, 520)
LOURD = block("DU TRÈS", "LOURD", 900, 560)
PLUS, _ = neon("+", 200, GOLD); EQ, _ = neon("=", 200, GOLD)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    i, k = scene(t); img = footage(i, k)
    if i == 0:
        stack(img, t, [(0.0, "YESSIR !", YEL)], 160, 420, 0) if t < 0.8 else card(img, DISC, t, 2.72, 420)
    elif i == 1:                                                           # DMX + JA RULE = BADX55
        if t >= 4.88: paste(img, DMX_C, 290, 640, popk(t, 4.88)); im, _ = neon("DMX", 90, WHT); paste(img, im, 290, 960)
        if t >= 5.44: paste(img, PLUS, W / 2, 640, popk(t, 5.44))
        if t >= 5.60: paste(img, JA_C, 790, 640, popk(t, 5.60)); im, _ = neon("JA RULE", 90, WHT); paste(img, im, 790, 960)
        if t >= 6.20: paste(img, EQ, W / 2, 1150, popk(t, 6.20)); q, _ = neon("?", 220, RED); paste(img, q, W / 2, 1400, 1 + 0.05 * np.sin(t * 9))
    elif i == 2:
        img *= 0.8
        im, _ = neon("BADX55", 200, RED); paste(img, im, W / 2, 360, popk(t, 7.00))
        stack(img, t, [(8.76, "RAPPEUR IVOIRIEN", WHT), (9.88, "D'ABOBO", ORANGE)], 110, 1320, 140)
    elif i == 3: stack(img, t, [(12.60, "IL MANGE LA VOIX", WHT), (13.40, "DE LA DRILL", RED), (13.96, "DU RAP HARDCORE", YEL)], 105, 330, 135)
    elif i == 4:
        kk = t - 15.76
        if kk >= 0: im, e = tilted(COVER_C, kk); paste(img, im, W / 2, 900, (0.75 + 0.25 * e) * popk(t, 15.76), min(kk / 0.1, 1))
        stack(img, t, [(16.00, "SON DERNIER SINGLE", WHT)], 90, 330, 0)
        if t >= 18.00: im, _ = neon("FAIT SENSATION", 110, YEL); paste(img, im, W / 2, 1420, popk(t, 18.00))
    elif i == 5: stack(img, t, [(19.96, "ÉCOUTEZ-LE", YEL)], 160, 420, 0)
    elif i == 6:
        kk = t - 21.08; im, e = tilted(AFF_C, kk, 0.7); paste(img, im, W / 2, 900, (0.75 + 0.25 * e) * popk(t, 21.08), min(kk / 0.1, 1))
        if t >= 22.46: im, _ = neon("1RE PARTIE DE HIMRA", 95, ORANGE); paste(img, im, W / 2, 1530, popk(t, 22.46))
    elif i == 7: stack(img, t, [(26.06, "DÉJÀ ÉCOUTÉ ?", WHT), (27.82, "DONNE TON AVIS", YEL)], 120, 330, 150)
    elif i == 8: stack(img, t, [(30.46, "AVANT DE COUPER…", WHT)], 110, 330, 0)
    elif i == 9: stack(img, t, [(32.30, "RECONNAISSABLE", WHT), (33.18, "À SA BATTE DE BASEBALL", RED)], 100, 330, 130)
    else:
        card(img, LOURD, t, 34.60, 900)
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
WHITE = {"dmx", "ja rule.", "badx55,", "d'abobo.", "abobolais", "mignon", "himra", "côte", "d'ivoire."}
REDW = {"drill", "rap hardcore,", "sensation", "batte", "baseball", "lourd."}
for w in words:
    i, _ = scene(w["s"])
    y = 1830 if i == 6 else 1720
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
NAMES = ["red", "burn", "bw", "light", "red", "burn", "bw", "light", "light", "burn"]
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

# ---------- sound: voice as recorded + synthesized drill beat (low) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(29)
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
for bar in range(int(VOICE / (4 * B)) + 1):
    t0 = bar * 4 * B
    if t0 >= VOICE: break
    r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    for bo, gl in ((0, 1.0), (1.5, 1.12), (2.75, 0.94)): place(bed, s808(r, 0.7, gl), t0 + bo * B, 0.8)
    place(bed, snare(), t0 + 2 * B, 0.75)
    for h in range(12): place(bed, hat(), t0 + h * B / 3, 0.7 if h % 3 == 0 else 0.4)
bed[int(VOICE * SR):] *= np.exp(-np.arange(L - int(VOICE * SR)) / SR / 0.3)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for t0 in (2.72, 4.88, 5.60, 6.20, 7.00, 22.46, 34.60): place(fx, hit, t0, 0.45)
place(fx, load(S("camera-shutter-short.mp3")), 15.76, 0.4); place(fx, load(S("camera-shutter-short.mp3")), 21.08, 0.4)
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.3 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
