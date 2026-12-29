"""« Fally Ipupa, l'Aigle d'Afrique » Short (Kali style): his facecam (Fally's incredible year: two Stade de France, the only
African artist to do it; two O2 Arena in London, two Félix-Houphouët-Boigny in Côte d'Ivoire; gold record SNEP for Tokooos II;
album XX number one in the SNEP Top Albums, close to gold; a single certified gold; a date announced for 2027 in Kinshasa,
Stade des Martyrs; « pour moi c'est lui l'Aigle d'Afrique »), the two images he sent (SNEP gold certificate, Stade de France
poster) as tilted 3D cards, 3D title cards, word-by-word neon captions (unclear passages left uncaptioned), his logo top left,
library transitions, a synthesized beat underneath (no copyright). Blanks cut, voice as recorded (limiter only).
usage: kali_fally_aigle_afrique.py WORK OUT.mp4   (WORK: v.mp4 = facecam, w.json, or.jpg, sdf.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/v.mp4"]))
GAPS = [(10.42, 10.78), (41.70, 42.06), (63.10, 1e9)]   # blanks cut (source time)
def to(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)                               # source -> output
def tv(o):                                                                                           # output -> source
    t = o
    for a, b in GAPS:
        if t >= a: t += b - a
    return t
DUR = to(SRC); N = int(DUR * FPS)
ORANGE = (255, 140, 30); BLUE = (120, 190, 255)


# ---------- captions (source time; unclear passages not captioned) ----------
REN = [(2.08, "Fally"), (2.48, "Ipupa,"), (3.20, "vérité."), (4.80, "incroyable."), (7.36, "Stade"), (7.76, "France,"), (10.00, "exploit."),
       (13.28, "O2"), (14.24, "Londres"), (14.88, "FHB"), (15.76, "d'Ivoire."), (20.24, "SNEP"), (21.28, "Tokooos II."), (24.08, "XX,"),
       (27.28, "SNEP."), (29.76, "ouf !"), (34.32, "SNEP."), (36.72, "d'or"), (37.20, "SNEP"), (39.52, "Fally,"), (45.44, "2027"),
       (46.16, "Kinshasa."), (47.60, "Stade"), (48.00, "Martyrs,"), (53.44, "l'Aigle"), (55.04, "l'Aigle"), (60.16, "donnez"),
       (60.56, "votre"), (60.64, "avis"), (62.08, "ciao !")]
RM = [2.72, 13.44, 61.84]
NOCAP = [(34.70, 35.65), (37.55, 38.85), (40.10, 41.70), (62.30, 63.2)]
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
POST = {n: cv2.imread(f"{WORK}/{n}.jpg").astype(np.float32) / 255 for n in ("or", "sdf")}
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
SCENES = [(0.0, "face"), (5.36, "sdf"), (10.78, "face"), (16.40, "or"), (22.00, "face"), (30.00, "face"), (38.88, "face"),
          (42.06, "kin"), (48.96, "face"), (53.40, "face"), (59.76, "end")]
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def footage(i, k, t):
    kind = SCENES[i][1]; f = facecam(t)
    if kind in ("face", "end"):
        z = 1.0 + 0.03 * min(k / 4, 1) + 0.05 * max(0, 1 - k / 0.15)
        return cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.35), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    if kind in ("sdf", "or"):
        img = blurred(POST[kind], 0.35); tilted(img, POST[kind], k, W / 2, 1000, 1080, 1 if kind == "sdf" else -1); return img
    return bg("paper_red", t) * 0.6

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
ANNEE = block("UNE ANNÉE", "INCROYABLE", 1000, 520)
KIN = block("KINSHASA", "2027", 1000, 560)
AIGLE = block("L'AIGLE", "D'AFRIQUE", 1000, 560)
AVIS = block("TON AVIS EN", "COMMENTAIRE", 1000, 520)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    i, k = scene(t); img = footage(i, k, t)
    if i == 0: card(img, ANNEE, t, 3.84, 1250)
    elif i == 1: stack(img, t, [(7.20, "2 STADE DE FRANCE", YEL), (8.64, "SEUL ARTISTE", WHT), (9.12, "AFRICAIN", GOLD)], 105, 250, 125)
    elif i == 2: stack(img, t, [(13.04, "2 O2 ARENA", YEL), (14.24, "LONDRES", WHT), (14.64, "2 STADE FHB", ORANGE), (15.52, "CÔTE D'IVOIRE", GOLD)], 100, 340, 125)
    elif i == 3: stack(img, t, [(19.44, "DISQUE D'OR", GOLD), (21.04, "TOKOOOS II", YEL)], 115, 250, 140)
    elif i == 4: stack(img, t, [(23.60, "ALBUM XX", YEL), (25.68, "N°1", GOLD), (26.48, "TOP ALBUMS SNEP", WHT)], 110, 340, 135)
    elif i == 5: stack(img, t, [(32.88, "BIENTÔT", WHT), (33.68, "DISQUE D'OR", GOLD), (36.48, "+ UN SINGLE D'OR", YEL)], 110, 340, 135)
    elif i == 6: pass                                   # « Fally, félicitations » unclear in the audio: no card
    elif i == 7:
        card(img, KIN, t, 45.44, 820); stack(img, t, [(47.60, "STADE DES MARTYRS", YEL)], 110, 1200, 0)
    elif i == 8: stack(img, t, [(51.20, "POUR MOI…", WHT)], 110, 1250, 0)
    elif i == 9:
        card(img, AIGLE, t, 53.44, 1220); stack(img, t, [(56.64, "IL A TOUT RAFLÉ", GOLD)], 105, 1450, 0)
    elif i == 10:
        pass                                            # the CTA card (add_cta.py) covers the end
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
WHITE = {"fally", "fally,", "ipupa,", "tokooos ii.", "xx,", "kinshasa.", "londres"}
REDW = {"incroyable.", "exploit.", "ouf !", "d'ivoire.", "martyrs,"}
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
TRANS = [(to(s), n) for s, n in [(5.36, "light"), (10.78, "red"), (16.40, "bw"), (22.00, "light"), (30.00, "bw"), (38.88, "light"),
                                 (42.06, "burn"), (48.96, "red"), (53.40, "bw"), (59.76, "burn")]]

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
for t0 in (3.84, 7.20, 19.44, 25.68, 45.44, 53.44, 60.16): place(fx, hit, to(t0), 0.45)
place(fx, load(S("cash-ding.mp3")) if os.path.exists(S("cash-ding.mp3")) else hit, to(19.44), 0.35)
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
