"""« Mon top 5 2026, spécial rap ivoire » Short (Kali style): his « Yessir ! » intro then his voice note — 1 « Pray for Me »
(OG Mahilet), 2 « Mufassa » (Sindika), 3 « FLB » (Wantché), 4 « Prada Babe » (TRK), 5 « Young Rich Papi » (Himra) — a 3D number
card + title per song, the cover popping in with a 3D tilt and glow over its own blurred copy (Himra's live for N°5), the artist
in neon, the five covers in a grid at the end, word-by-word neon captions, his logo top left, library transitions, a synthesized
trap beat underneath (no copyright). His voice kept as recorded (limiter only); the intro brought ~4 dB above his voice.
usage: kali_top5_2026_ci.py WORK OUT.mp4   (WORK: yessir.mp3, voix.mp3, w.json, c1..c5 covers)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
I0 = 2.07
VOICE = dur(f"{WORK}/voix.mp3"); DUR = I0 + VOICE + 0.4; N = int(DUR * FPS)
def to(t): return t + I0
ORANGE = (255, 140, 30)

# ---------- captions ----------
REN = [(1.60, "5"), (2.24, "5"), (5.04, "2026."), (5.96, "spécial"), (6.36, "rap ivoire."), (8.40, "Pray for Me"), (9.20, "OG Mahilet."),
       (11.08, "Mufassa"), (12.04, "Sindika."), (13.86, "FLB"), (14.66, "Wantché."), (16.12, "Prada Babe"), (19.60, "Young"),
       (20.32, "Papi"), (21.84, "Himra."), (26.96, "peace,"), (27.44, "Big Vass")]
RM = [5.12, 5.36, 5.52, 27.68]
NOCAP = [(20.70, 21.80)]                       # « en featuring avec … » : the name is unclear, no caption rather than a guess
words = [{"w": "Yessir !", "s": 0.16, "e": 1.95}]
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    w["s"] = to(w["s"]); words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- graphics ----------
def load_img(path): return np.asarray(Image.open(f"{WORK}/{path}").convert("RGB"))[..., ::-1].astype(np.float32) / 255
def cover(im, size, glow=(255, 50, 60)):
    m = min(im.shape[:2]); y0 = (im.shape[0] - m) // 2; x0 = (im.shape[1] - m) // 2
    c = cv2.resize(im[y0:y0 + m, x0:x0 + m], (size, size), interpolation=cv2.INTER_AREA)
    a = np.zeros((size, size), np.uint8); r = int(size * 0.05)
    cv2.rectangle(a, (r, 0), (size - r - 1, size - 1), 255, -1); cv2.rectangle(a, (0, r), (size - 1, size - r - 1), 255, -1)
    for cx, cy in ((r, r), (size - r - 1, r), (r, size - r - 1), (size - r - 1, size - r - 1)): cv2.circle(a, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return glow_rgba(np.dstack([c[..., ::-1], a.astype(np.float32) / 255]), glow, 22, 0.9)
def tilted(im, k, swing=0.0):
    h, w = im.shape[:2]; e = 1 - (1 - min(k / 0.45, 1)) ** 3
    tl = (1 - e) * 0.28 + 0.04 * np.sin(k * 1.6 + swing)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dy = tl * h
    dst = np.float32([[0, dy], [w, -dy * 0.25], [w, h + dy * 0.25], [0, h - dy]]) if tl >= 0 else \
          np.float32([[0, dy * 0.25], [w, -dy], [w, h + dy], [0, h - dy * 0.25]])
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, dst), (w, h)), e
def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))

SONGS = {  # n: (voice time it starts, title, artist, cover)
    1: (7.36, "PRAY FOR ME", "OG MAHILET", "c1.png"), 2: (10.36, "MUFASSA", "SINDIKA", "c2.jpg"), 3: (13.46, "FLB", "WANTCHÉ", "c3.jpg"),
    4: (15.40, "PRADA BABE", "TRK", "c4.jpg"), 5: (17.60, "YOUNG RICH PAPI", "HIMRA", "c5.jpg")}
T_END = 22.40
IMS = {n: load_img(s[3]) for n, s in SONGS.items()}
NUMC = {n: block(f"N°{n}", s[1], 1000, 420) for n, s in SONGS.items()}
COV = {n: cover(IMS[n], 640, (255, 200, 60) if n == 5 else (255, 50, 60)) for n in SONGS}
ARTN = {n: neon("DE " + s[2], 105, YEL)[0] for n, s in SONGS.items()}
GRID = {n: cover(IMS[n], 300) for n in SONGS}
def blur_fill(im, a):
    m = min(im.shape[:2]); c = cv2.resize(im[(im.shape[0] - m) // 2:(im.shape[0] + m) // 2, (im.shape[1] - m) // 2:(im.shape[1] + m) // 2], (48, 48))
    c = cv2.resize(cv2.GaussianBlur(c, (0, 0), 2.5), (H, H)); x0 = (H - W) // 2; return c[:, x0:x0 + W] * a
BGS = {n: blur_fill(IMS[n], 0.45) for n in SONGS}
HOOK = block("MON TOP 5", "2026", 900, 560)
CI, _ = neon("SPÉCIAL RAP IVOIRE", 110, ORANGE)
END = block("ET TOI,", "TON TOP 5 ?", 1000, 520)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    tv = t - I0
    if tv < SONGS[1][0]:
        img = bg("red", t)
        card(img, HOOK, t, 0.1, 820)
        if tv >= 5.96: paste(img, CI, W / 2, 1200, popk(t, to(5.96)))
        for j, n in enumerate(SONGS):                                  # the five covers teased, small, under the hook
            if tv >= 2.48 + j * 0.15: paste(img, GRID[n], 140 + j * 200, 1470, 0.62 * popk(t, to(2.48 + j * 0.15)))
    elif tv < T_END:
        n = max(m for m, s in SONGS.items() if s[0] <= tv); s0 = SONGS[n][0]; k = tv - s0 - 0.25
        img = BGS[n].copy(); card(img, NUMC[n], t, to(s0) + 0.05, 300)
        if k >= 0:
            im, e = tilted(COV[n], k, n); paste(img, im, W / 2, 920, (0.75 + 0.25 * e) * popk(t, to(s0) + 0.25) * (1 + 0.015 * k), min(k / 0.1, 1))
            if k > 0.5: paste(img, ARTN[n], W / 2, 1340, popk(t, to(s0) + 0.75))
    else:
        img = bg("black", t)
        for j, n in enumerate(SONGS):
            tt = to(T_END) + j * 0.12
            if t >= tt:
                x, y = ((210, 540, 870, 375, 705)[j], (720, 720, 720, 1060, 1060)[j])
                paste(img, GRID[n], x, y, popk(t, tt) * (1 + 0.02 * np.sin(t * 2 + j)))
        card(img, END, t, to(23.68), 330)
        if t > DUR - 0.4: img *= max(0.0, (DUR - t) / 0.4)
    if t < I0: stack(img, t, [(0.1, "YESSIR !", YEL)], 150, 330, 0)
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
WHITE = {"pray for me", "og mahilet.", "mufassa", "sindika.", "flb", "wantché.", "prada babe", "trk.", "young", "rich", "papi", "himra.", "big vass"}
REDW = {"top", "2026.", "rap ivoire."}
for w in words:
    y = 1700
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
TRANS = [(to(SONGS[1][0]), "burn"), (to(SONGS[2][0]), "red"), (to(SONGS[3][0]), "bw"), (to(SONGS[4][0]), "light"), (to(SONGS[5][0]), "red"),
         (to(T_END), "burn")]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS; img = draw(t)
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((t - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- sound ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(19)
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def s808(f, d=0.6):
    t_ = tt(d); fr = f * (1 + 1.6 * np.exp(-t_ * 28)); return (np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t_ / 0.3) * 2.2) * 0.8).astype(np.float32)
def clap():
    t_ = tt(0.3); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 22).astype(np.float32), "bandpass", [900, 5000]) * 0.5
def hat(d=0.05): t_ = tt(d); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 70).astype(np.float32), "highpass", 7000) * 0.22
def pad(d, freqs):
    t_ = tt(d); x = sum(np.sin(2 * np.pi * f * t_) for f in freqs); env = np.minimum(1, t_ / 0.3) * np.minimum(1, (d - t_) / 0.3)
    return (x * env * 0.05).astype(np.float32)
B = 60 / 140; ROOTS = [(41.2, (164.8, 196.0, 246.9)), (41.2, (164.8, 196.0, 246.9)), (36.7, (146.8, 174.6, 220.0)), (38.9, (155.6, 185.0, 233.1))]
END_B = DUR - 0.4
for bar in range(int(END_B / (4 * B)) + 1):
    t0 = I0 + bar * 4 * B
    if t0 >= END_B: break
    r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    for bo in (0, 1.5, 2.5): place(bed, s808(r), t0 + bo * B, 0.8)
    for c in (1, 3): place(bed, clap(), t0 + c * B, 0.7)
    for h in range(8): place(bed, hat(), t0 + h * B / 2, 0.8 if h % 2 == 0 else 0.5)
bed[int(END_B * SR):] *= np.exp(-np.arange(L - int(END_B * SR)) / SR / 0.3)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.22)
for s in SONGS.values(): place(fx, hit, to(s[0]) + 0.05, 0.5)
place(fx, hit, 0.1, 0.4); place(fx, hit, to(23.68), 0.45)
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
