"""« PRIMUD 2026, session rap : les vainqueurs » Short (Kali style): his voice note (his « Yessir » is already in it), the winners —
meilleur beatmaker Mr Champy On The Beat, étoile montante du rap ivoire Likma, meilleur artiste rap Afrique francophone Himra,
meilleur feat urbain Sindika, meilleur artiste rap ivoire TRK, PRIMUD d'or Himra — then the back-to-back (Himra and DJ Arafat).
A 3D category card per award, the winner's photo popping in with a 3D tilt and a gold glow, his name in gold neon, riser into
the PRIMUD d'or, Himra's PRIMUD stage clip behind the intro and the end, blanks cut, word-by-word neon captions, his logo top left,
library transitions, a synthesized trap beat underneath (no copyright). His voice kept as recorded (limiter only).
usage: kali_primud_2026.py WORK OUT.mp4   (WORK: voix.mp3, w.json, champy.jpg, likma.jpg, himra.jpg, sindika.jpg, trk.jpg, arafat.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EXT = os.path.join(REPO, "assets/extraits/musique")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
VOICE = dur(f"{WORK}/voix.mp3")
GAPS = [(19.42, 20.10), (24.34, 24.82), (44.82, 45.80)]          # blanks in his voice, cut (0.1 s of air kept on each side)
def to(t):                                                       # voice time -> output time
    return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)
DUR = to(VOICE) + 0.4; N = int(DUR * FPS)
GREEN = (60, 220, 140)

# ---------- captions ----------
REN = [(0.16, "Yessir,"), (2.24, "c'est"), (2.48, "Big Vass"), (4.46, "hier"), (5.90, "PRIMUD."), (9.98, "écoutez,"), (10.38, "session"),
       (13.44, "Mr Champy"), (14.16, "On The"), (15.12, "beatmaker."), (16.40, "l'étoile"), (17.14, "montante"), (17.46, "rap ivoire"),
       (18.18, "décerné"), (18.74, "Likma."), (21.88, "rap"), (22.20, "Afrique"), (23.64, "à"), (23.80, "Himra."), (25.40, "feat"),
       (27.56, "Sindika"), (28.52, "feat"), (30.64, "TRK."), (32.24, "meilleur"), (32.88, "rap"), (33.08, "ivoire"), (34.20, "TRK."),
       (36.20, "PRIMUD"), (38.12, "à"), (38.76, "Himra."), (39.60, "pour"), (40.96, "DJ"), (43.12, "à avoir fait"), (43.60, "un"),
       (43.84, "back-to-back."), (48.78, "avis"), (50.06, "Big Vass"), (50.38, "pour vous"), (50.54, "servir."), (51.26, "peace !")]
RM = [2.64, 3.20, 14.00, 17.06, 43.36, 44.16, 44.48, 50.22]
NOCAP = [(29.2, 30.5)]                         # « avec … » before TRK: the name is unclear, no caption rather than a guess
words = []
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
def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
def photo(name, w, h):
    im = cv2.imread(f"{WORK}/{name}").astype(np.float32) / 255; s = max(w / im.shape[1], h / im.shape[0])
    im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); x0 = (im.shape[1] - w) // 2; y0 = int((im.shape[0] - h) * 0.2)
    im = im[y0:y0 + h, x0:x0 + w].copy(); im[:7] = im[-7:] = im[:, :7] = im[:, -7:] = np.array(GOLD[::-1], np.float32) / 255
    return glow_rgba(np.dstack([im[..., ::-1], np.ones((h, w), np.float32)]), GOLD, 24, 1.0)
def tilted(im, k):
    h, w = im.shape[:2]; e = 1 - (1 - min(k / 0.45, 1)) ** 3; tl = (1 - e) * 0.28 + 0.03 * np.sin(k * 1.6)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dy = tl * h
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, np.float32([[0, dy], [w, -dy * 0.25], [w, h + dy * 0.25], [0, h - dy]])), (w, h)), e

AWARDS = [  # (voice start, category line 1, line 2, reveal time, winner, photo, gold)
    (12.40, "MEILLEUR", "BEATMAKER", 13.44, "MR CHAMPY ON THE BEAT", "champy.jpg", False),
    (15.92, "ÉTOILE MONTANTE", "DU RAP IVOIRE", 18.18, "LIKMA", "likma.jpg", False),
    (20.10, "MEILLEUR ARTISTE RAP", "AFRIQUE FRANCOPHONE", 23.16, "HIMRA", "himra.jpg", False),
    (24.82, "MEILLEUR", "FEAT URBAIN", 26.84, "SINDIKA", "sindika.jpg", False),
    (31.52, "MEILLEUR ARTISTE", "RAP IVOIRE", 33.72, "TRK", "trk.jpg", False),
    (35.00, "PRIMUD", "D'OR", 37.64, "HIMRA", "himra.jpg", True)]
T_B2B, T_END = 39.20, 45.80
CATS = [block(a[1], a[2], 1000, 400) for a in AWARDS]
PHOTOS = {a[5]: photo(a[5], 560, 700) for a in AWARDS}
NAMES = [neon(a[4], 80 if len(a[4]) > 12 else 130, GOLD)[0] for a in AWARDS]
HIM_S, ARA_S = photo("himra.jpg", 420, 540), photo("arafat.jpg", 420, 540)
HOOK = block("PRIMUD", "2026", 900, 560)
END = block("TON AVIS EN", "COMMENTAIRE", 1000, 520)
B2B, _ = neon("BACK-TO-BACK", 150, GOLD)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

# PRIMUD stage (Himra's Flammes clip, vertical video pillarboxed in 16:9) behind the intro and the end
raw = subprocess.run(["ffmpeg", "-v", "error", "-stream_loop", "1", "-i", f"{EXT}/himra-flammes-16x9.mp4", "-an", "-t", str(14.0), "-vf",
                      f"crop=ih*9/16:ih,scale={W // 2}:{H // 2},fps={FPS}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
STAGE = np.frombuffer(raw, np.uint8).reshape(-1, H // 2, W // 2, 3)
def stage(t, a):
    f = STAGE[int(t * FPS) % len(STAGE)].copy(); y0, y1 = int(H / 2 * 0.43), int(H / 2 * 0.53)
    f[y0:y1, :int(W / 2 * 0.42)] = cv2.GaussianBlur(f[y0:y1, :int(W / 2 * 0.42)], (0, 0), 6)     # TikTok mark left in the clip, blurred small
    return cv2.resize(f, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32) / 255 * a
def green_bg(t):
    img = bg("black", t); img[..., 1] *= 1.35; img[..., 0] *= 0.8; return img

def draw(t):
    tv = t                                             # scene logic in output time; award times converted with to()
    if t < to(12.40):
        img = stage(t, 0.55)
        if t < to(3.40): stack(img, t, [(to(0.16), "YESSIR !", YEL)], 160, 420, 0)
        card(img, HOOK, t, to(5.26), 820)
        stack(img, t, [(to(10.38), "SESSION RAP", WHT), (to(11.82), "LES VAINQUEURS", GOLD)], 110, 1260, 135)
    elif t < to(T_B2B):
        j = max(i for i, a in enumerate(AWARDS) if to(a[0]) <= t); a = AWARDS[j]
        img = green_bg(t)
        if a[6]: img = img * 0.6 + np.array([0.05, 0.35, 0.55], np.float32) * 0.4 * img.mean()   # warmer, gold for the PRIMUD d'or
        card(img, CATS[j], t, to(a[0]) + 0.05, 300)
        k = t - to(a[3])
        if k >= 0:
            im, e = tilted(PHOTOS[a[5]], k); paste(img, im, W / 2, 960, (0.75 + 0.25 * e) * popk(t, to(a[3])), min(k / 0.1, 1))
            paste(img, NAMES[j], W / 2, 1420, popk(t, to(a[3]) + 0.1))
        elif t >= to(a[0]) + 0.4:                                       # suspense: a question mark until he says the name
            q, _ = neon("?", 300, GOLD); paste(img, q, W / 2, 960, 1 + 0.05 * np.sin(t * 8))
    elif t < to(T_END):
        img = green_bg(t)
        paste(img, HIM_S, 290, 860, popk(t, to(T_B2B)))
        im, _ = neon("HIMRA", 90, GOLD); paste(img, im, 290, 1200)
        if t >= to(40.96):
            paste(img, ARA_S, 790, 860, popk(t, to(40.96))); im, _ = neon("DJ ARAFAT", 90, GOLD); paste(img, im, 790, 1200)
        stack(img, t, [(to(42.32), "LES SEULS", WHT)], 110, 330, 0)
        if t >= to(43.84): paste(img, B2B, W / 2, 1420, popk(t, to(43.84)))
    else:
        img = stage(t, 0.45); card(img, END, t, to(47.98), 900)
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
WHITE = {"primud.", "primud", "mr champy", "on the", "beat", "likma.", "himra.", "sindika", "trk.", "dj", "arafat", "big vass"}
REDW = {"vainqueurs.", "beatmaker.", "back-to-back.", "d'or"}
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
TRANS = [(to(a[0]), ("burn", "light", "bw", "red", "light", "burn")[i]) for i, a in enumerate(AWARDS)] + [(to(T_B2B), "red"), (to(T_END), "burn")]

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
rng = np.random.default_rng(23)
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def s808(f, d=0.6):
    t_ = tt(d); fr = f * (1 + 1.6 * np.exp(-t_ * 28)); return (np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t_ / 0.3) * 2.2) * 0.8).astype(np.float32)
def clap():
    t_ = tt(0.3); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 22).astype(np.float32), "bandpass", [900, 5000]) * 0.5
def hat(d=0.05): t_ = tt(d); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 70).astype(np.float32), "highpass", 7000) * 0.22
def pad(d, freqs):
    t_ = tt(d); x = sum(np.sin(2 * np.pi * f * t_) for f in freqs); env = np.minimum(1, t_ / 0.3) * np.minimum(1, (d - t_) / 0.3)
    return (x * env * 0.05).astype(np.float32)
B = 60 / 140; ROOTS = [(43.65, (174.6, 220.0, 261.6)), (43.65, (174.6, 220.0, 261.6)), (38.9, (155.6, 196.0, 233.1)), (41.2, (164.8, 207.7, 246.9))]
END_B = DUR - 0.4
for bar in range(int(END_B / (4 * B)) + 1):
    t0 = bar * 4 * B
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
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for a in AWARDS: place(fx, hit, to(a[3]), 0.55); place(fx, load(S("sparkle.mp3"))[:int(1.2 * SR)], to(a[3]) + 0.05, 0.25)
place(fx, hit, to(5.26), 0.45); place(fx, hit, to(43.84), 0.5); place(fx, load(S("cash-ding.mp3")), to(37.64) + 0.1, 0.35)
riser = load(S("riser-metallic-transition.mp3"))[int(2.6 * SR):int(5.3 * SR)].copy(); riser[:int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
place(fx, riser, to(37.64) - len(riser) / SR, 0.4)
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
parts, prev = [], 0.0; f_ = int(0.015 * SR)
for a, b in GAPS + [(VOICE, VOICE)]:
    seg = voice[int(prev * SR):int(a * SR)].copy()
    if len(seg) > 2 * f_: seg[:f_] *= np.linspace(0, 1, f_); seg[-f_:] *= np.linspace(1, 0, f_)
    parts.append(seg); prev = b
vcut = np.concatenate(parts).astype(np.float32)
mix = np.zeros(L, np.float32); place(mix, vcut, 0, 1.0)
mix += bed * (ref * 0.33 / (np.sqrt(np.mean(bed[:len(vcut)] ** 2)) + 1e-9)) + fx
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
