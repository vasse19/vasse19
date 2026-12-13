"""« Quavo et Offset à Abidjan : une occasion pour nos trappeurs » Short (Kali style): his facecam (he agrees with JKR's last
video: Quavo at the Mother Africa Festival on 27-28 December, Offset at Soluna Village on 29 December; pioneers of Atlanta
trap in Abidjan, an occasion for Ivorian trappers; imagine an open mic at Iconiq or Babilab with them and our gems; they
validate, post stories, the others look at the Ivorian market and rap ivoire; the ball is in our camp), the two posters he
sent as tilted 3D cards, 3D title cards, word-by-word neon captions (unclear passages left uncaptioned), his logo top left,
library transitions, a synthesized trap beat underneath (no copyright). Blanks cut, voice as recorded (limiter only).
usage: kali_quavo_offset_abidjan.py WORK OUT.mp4   (WORK: v.mp4 = facecam, w.json, quavo.jpg, offset.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/v.mp4"]))
GAPS = [(17.03, 17.42), (23.93, 24.40), (40.30, 40.55), (45.02, 45.27), (58.48, 58.72), (61.34, 61.52)]   # blanks cut (source time)
def to(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)                               # source -> output
def tv(o):                                                                                           # output -> source
    t = o
    for a, b in GAPS:
        if t >= a: t += b - a
    return t
DUR = to(SRC); N = int(DUR * FPS)
ORANGE = (255, 140, 30); BLUE = (120, 190, 255)

# ---------- captions (source time; unclear passages not captioned) ----------
REN = [(0.00, "Yes,"), (2.16, "Big Vass"), (4.52, "dernière"), (5.16, "JKR"), (9.62, "Quavo"), (10.50, "Mother Africa"), (11.22, "Festival."),
       (12.58, "Offset"), (14.02, "franchement,"), (15.90, "trap"), (16.22, "d'Atlanta"), (17.50, "à Abidjan,"), (27.58, "Iconiq"), (28.30, "Babilab."), (30.66, "Quavo,"), (31.38, "Offset,"),
       (38.60, "chill"), (39.40, "chill,"), (44.78, "Snap."), (51.60, "intéressés"), (52.40, "ivoirien,"), (53.12, "rap ivoire."),
       (56.36, "la balle"), (65.42, "JKR."), (67.74, "Ciao,")]
RM = [2.40, 20.12, 22.12, 22.20, 36.92, 37.08, 37.24, 38.04, 46.92, 47.00, 51.12, 51.36, 56.04, 60.80, 61.12]
NOCAP = [(2.60, 3.20), (59.20, 60.70), (65.70, 67.60)]
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP) or w["w"] in ("?", "!"): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else SRC
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage ----------
_fc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{WORK}/v.mp4", "-an", "-vf", f"fps={FPS},scale={W}:{H},eq=contrast=1.05:saturation=1.08",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
_fi = [-1, np.zeros((H, W, 3), np.float32)]
def facecam(t):                                        # streamed: frames are read forward only (output time is monotonic)
    want = int(t * FPS)
    while _fi[0] < want:
        raw = _fc.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        _fi[0] += 1
        if _fi[0] >= want: _fi[1] = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    return _fi[1].copy()
POST = {n: cv2.imread(f"{WORK}/{n}.jpg").astype(np.float32) / 255 for n in ("quavo", "offset")}
def blurred(im, dark):
    b = cv2.GaussianBlur(cv2.resize(im, (40, int(40 * im.shape[0] / im.shape[1]))), (0, 0), 3)
    s = max(W / b.shape[1], H / b.shape[0]); b = cv2.resize(b, (int(b.shape[1] * s) + 1, int(b.shape[0] * s) + 1))
    y0 = (b.shape[0] - H) // 2; x0 = (b.shape[1] - W) // 2; return b[y0:y0 + H, x0:x0 + W] * dark
def tilted(img, im, k, cx, cy, hh, sign=1):           # poster as a 3D card swinging in
    s = hh / im.shape[0]; f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC); h, w = f.shape[:2]
    rgba = glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), (255, 200, 120), 16, 0.6)
    e = 1 - (1 - min(max(k, 0) / 0.5, 1)) ** 3; tl = (1 - e) * 0.25 + 0.04; hh2, ww2 = rgba.shape[:2]; dy = tl * hh2 * 0.5
    src = np.float32([[0, 0], [ww2, 0], [ww2, hh2], [0, hh2]])
    dst = np.float32([[0, dy], [ww2, 0], [ww2, hh2], [0, hh2 - dy]]) if sign > 0 else np.float32([[0, 0], [ww2, dy], [ww2, hh2 - dy], [0, hh2]])
    rgba = cv2.warpPerspective(rgba, cv2.getPerspectiveTransform(src, dst), (ww2, hh2))
    paste(img, rgba, cx, cy, (0.85 + 0.15 * e) * (1 + 0.03 * k), min(max(k, 0) / 0.1, 1))
SCENES = [(0.0, "face"), (8.98, "quavo"), (11.78, "offset"), (14.62, "duo"), (19.16, "face"), (24.54, "mic"), (29.14, "duo"),
          (34.92, "face"), (45.32, "market"), (54.76, "face"), (61.60, "face"), (64.70, "end")]
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def footage(i, k, t):
    kind = SCENES[i][1]; f = facecam(t)
    if kind in ("face", "end"):
        z = 1.0 + 0.03 * min(k / 4, 1) + 0.05 * max(0, 1 - k / 0.15)
        return cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.35), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    if kind in ("quavo", "offset"):
        img = blurred(POST[kind], 0.35); tilted(img, POST[kind], k, W / 2, 900, 1250, 1 if kind == "quavo" else -1); return img
    if kind == "duo":
        img = blurred(POST["offset"], 0.3)
        tilted(img, POST["quavo"], k, 285, 1020, 560, 1); tilted(img, POST["offset"], k - 0.15, 795, 1020, 560, -1); return img
    if kind == "mic": return bg("black", t)
    return bg("paper_red", t)

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
JKR = block("LA VIDÉO", "DE JKR", 1000, 520)
MIC = block("UN OPEN MIC", "À ABIDJAN ?", 1000, 560)
BALLE = block("LA BALLE EST", "DANS NOTRE|CAMP", 1000, 640)
AVIS = block("TON AVIS EN", "COMMENTAIRE", 1000, 520)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    i, k = scene(t); img = footage(i, k, t)
    if i == 0:
        card(img, JKR, t, 4.84, 1250); stack(img, t, [(6.52, "100% D'ACCORD", GRN)], 110, 1520, 0) if t >= 6.52 else None
    elif i == 1: stack(img, t, [(9.62, "QUAVO", YEL), (10.50, "27 & 28 DÉC.", ORANGE)], 120, 260, 140)
    elif i == 2: stack(img, t, [(12.58, "OFFSET", YEL), (12.90, "29 DÉC.", ORANGE)], 120, 260, 140)
    elif i == 3: stack(img, t, [(15.18, "LES PIONNIERS", WHT), (15.90, "DE LA TRAP D'ATLANTA", RED), (17.50, "À ABIDJAN", GOLD)], 100, 300, 125)
    elif i == 4: stack(img, t, [(19.72, "UNE OCCASION", WHT), (21.40, "POUR NOS TRAPPEURS", YEL)], 110, 1250, 135)
    elif i == 5:
        card(img, MIC, t, 25.98, 700); stack(img, t, [(27.58, "ICONIQ", BLUE), (28.30, "BABILAB", GOLD)], 130, 1150, 160)
    elif i == 6: stack(img, t, [(30.66, "QUAVO + OFFSET", YEL), (33.54, "+ NOS PÉPITES", GOLD)], 105, 300, 130)
    elif i == 7: stack(img, t, [(38.60, "ILS SONT CHILL", WHT), (42.86, "ILS VALIDENT", GRN), (43.74, "STORIES INSTA & SNAP", YEL)], 100, 1200, 125)
    elif i == 8:
        stack(img, t, [(46.44, "LES AUTRES ARTISTES", WHT), (48.60, "REGARDENT", WHT), (48.92, "LE MARCHÉ IVOIRIEN", GOLD),
                       (50.80, "LES PRODUCTEURS AUSSI", YEL), (53.12, "LE RAP IVOIRE", ORANGE)], 105, 420, 150)
    elif i == 9: card(img, BALLE, t, 56.36, 1250)
    elif i == 10: stack(img, t, [(62.08, "UN MAL POUR UN BIEN", YEL)], 110, 1300, 0)
    elif i == 11:
        stack(img, t, [(64.94, "D'ACCORD AVEC JKR", GRN)], 105, 1080, 0); card(img, AVIS, t, 65.80, 1330)
        if to(t) > DUR - 0.4: img *= max(0.0, (DUR - to(t)) / 0.4)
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
WHITE = {"big vass", "jkr", "jkr.", "quavo", "quavo,", "offset", "offset,", "iconiq", "babilab.", "mother africa"}
REDW = {"trappeurs.", "pépites.", "ivoirien.", "ivoirien,", "camp,", "d'atlanta.", "rap ivoire."}
for w in words:
    s, e = to(w["s"]), to(max(w["e"], w["s"] + 0.15)); y = 1720
    lw = w["w"].lower()
    col = r"\c&H002A2AFF&\3c&H002A2AFF&" if lw in REDW else (r"\c&H00FFFFFF&\3c&H00FFFFFF&" if lw in WHITE else "")
    txt = w["w"].upper().strip(",.…: ") or w["w"]
    pp = r"\fscx72\fscy72\t(0,90,\fscx108\fscy108)\t(90,150,\fscx100\fscy100)"
    ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},G,,0,0,0,,{{\\an5\\pos(540,{y}){col}\\blur14{pp}}}{txt}")
    ass.append(f"Dialogue: 1,{ts(s)},{ts(e)},W,,0,0,0,,{{\\an5\\pos(540,{y}){col.split(chr(92) + '3c')[0] if col else ''}{pp}}}{txt}")
open(f"{WORK}/caps.ass", "w").write("\n".join(ass) + "\n")

# ---------- transitions ----------
def trans(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, "transitions", name), "-vf", f"fps={FPS},scale=-2:{H},crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
TR = {"burn": (trans("burn-transition-12.mp4"), 11 / 30), "red": (trans("red-flash-39.mp4"), 17 / 30),
      "bw": (trans("bw-flash-33.mp4"), 4 / 23.976), "light": (trans("light-flash-23.mp4"), 5 / 23.976)}
TRANS = [(to(s), n) for s, n in [(8.98, "light"), (11.78, "red"), (14.62, "bw"), (19.16, "light"), (24.54, "burn"), (29.14, "bw"),
                                 (34.92, "light"), (45.32, "red"), (54.76, "bw"), (64.70, "burn")]]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    o = n / FPS; t = tv(o); img = draw(t); i, k = scene(t)
    if 0 < k < 0.07 and t > 0.1: img = np.clip(img + (0.07 - k) / 0.07 * 0.45, 0, 1)
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((o - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); _fc.kill()

# ---------- sound: voice as recorded (blanks cut) + synthesized trap beat (low) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(29)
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
for bar in range(int(DUR / (4 * B)) + 1):
    t0 = bar * 4 * B; r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    for bo in (0, 1.5, 2.5): place(bed, s808(r), t0 + bo * B, 0.8)
    for c in (1, 3): place(bed, clap(), t0 + c * B, 0.7)
    for h in range(8): place(bed, hat(), t0 + h * B / 2, 0.8 if h % 2 == 0 else 0.5)
bed[int(DUR * SR):] = 0; fo = int(0.6 * SR); e_ = int(DUR * SR); bed[e_ - fo:e_] *= np.linspace(1, 0, fo)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for t0 in (4.84, 15.18, 25.98, 56.36, 65.80): place(fx, hit, to(t0), 0.45)
place(fx, load(S("camera-shutter-short.mp3")), to(8.98), 0.4); place(fx, load(S("camera-shutter-short.mp3")), to(11.78), 0.4)
src = load(f"{WORK}/v.mp4"); voice = []; prev = 0.0; n_ = int(0.015 * SR)
for a, b in GAPS + [(SRC, SRC)]:
    seg = src[int(prev * SR):int(a * SR)].copy()
    if len(seg) > 2 * n_: seg[:n_] *= np.linspace(0, 1, n_); seg[-n_:] *= np.linspace(1, 0, n_)
    voice.append(seg); prev = b
voice = np.concatenate(voice); ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.3 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx * (ref / 0.1)
mix *= 0.21 / (ref + 1e-9)                              # his take is quiet (-18.5 LUFS): whole mix raised, then the limiter
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
