"""« Himra : 60 000 places vendues au stade Ebimpé » Short (Kali style): his voice note (60 000 tickets sold for the 26 December
concert at the Ebimpé stadium, only the pit left, a month to go, take your tickets, he will give some away on his TikTok),
Himra's clips from the library (vertical videos pillarboxed in 16:9) and the Djorobité clip, the stadium photo (Xinhua mark
blurred small, credited) with a counter to 60 000, the two proofs he sent (Himra's story « On est à 60.000 tickets » and the
« 60 000 tickets vendus » visual) as tilted 3D captures, 3D cards, word-by-word neon captions, his logo top left, library
transitions, a synthesized trap beat underneath (no copyright). His voice kept as recorded (limiter only).
usage: kali_himra_ebimpe_60k.py WORK OUT.mp4   (WORK: voix.mp3, w.json, stade.jpg, himra.jpg, djoro.mp4, visuel_60k.jpg, story_himra.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EXT = os.path.join(REPO, "assets/extraits/musique")
VOICE = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/voix.mp3"]))
# his new intro (« Yessir ! », intro.mp3) replaces the first « Yessir » of the voice note: the edit is built on the voice
# note's timeline (voice time) and mapped to output time with tv()/to()
I0, V0 = 2.07, 1.60                            # end of the new intro / where the voice note resumes (« c'est le Big Vass »)
OFF = I0 - V0
def tv(t): return t * V0 / I0 if t < I0 else t - OFF          # output time -> voice time
def to(t): return t * I0 / V0 if t < V0 else t + OFF          # voice time -> output time
DUR = VOICE + 0.3 + OFF; N = int(DUR * FPS)
ORANGE = (255, 140, 30)

# ---------- captions ----------
REN = [(0.08, "Yessir !"), (1.76, "c'est le"), (2.48, "Big Vass"), (6.08, "Himra"), (7.50, "60 000"), (11.02, "Ebimpé."), (22.38, "il y aura"),
       (22.78, "le"), (22.86, "fameux"), (23.50, "Ebimpé."), (27.02, "places,"), (27.74, "places."), (36.38, "ciao,"), (37.10, "peace !")]
RM = [2.72, 6.32, 7.82, 11.18, 23.74, 32.18]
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
PILLAR = f"crop=ih*9/16:ih,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5"
def frames(path, t0, d, vf):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(d + 0.3), "-i", path, "-an", "-vf",
                          f"{vf},fps={FPS},eq=contrast=1.05:saturation=1.12", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
SCENES = [  # (start, kind, source, src start, vf)
    (0.0, "vid", f"{EXT}/himra-zenith-live-16x9.mp4", 0.5, PILLAR), (3.60, "vid", f"{EXT}/himra-flammes-16x9.mp4", 1.0, PILLAR),
    (6.86, "proof", "visuel_60k.jpg", 0, ""), (9.42, "stade", "stade.jpg", 0, ""), (12.10, "vid", f"{EXT}/himra-zenith-live-16x9.mp4", 44.0, PILLAR),
    (17.70, "vid", f"{WORK}/djoro.mp4", 13.0, f"transpose=1,scale=-2:{H}:flags=lanczos,crop={W}:{H}"),
    (22.38, "stade", "stade.jpg", 0, ""), (24.54, "proof", "story_himra.jpg", 0, ""), (28.18, "pic", "himra.jpg", 0, ""), (35.74, "end", "stade.jpg", 0, "")]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def load_img(name):
    im = cv2.imread(f"{WORK}/{name}").astype(np.float32) / 255
    if name == "stade.jpg":                                           # Xinhua mark (bottom right), blurred small
        x0, y0, x1, y1 = 540, 282, 597, 330; im[y0:y1, x0:x1] = cv2.GaussianBlur(im[y0:y1, x0:x1], (0, 0), 6)
    return im
def footage(i, k):
    s0, kind, src, a, vf = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0
    if i not in _c: _c.clear(); _c[i] = frames(src, a, d, vf) if kind == "vid" else load_img(src)
    u = k / d
    if kind == "vid":
        c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
        z = 1.0 + 0.04 * u + 0.04 * max(0, 1 - k / 0.15)
        return cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    im = _c[i]
    if kind == "proof":                                                # capture tilted in 3D over its own blurred copy
        b = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (40, int(40 * im.shape[0] / im.shape[1]))), (0, 0), 3), (W, int(W * im.shape[0] / im.shape[1])))
        y0 = max((b.shape[0] - H) // 2, 0); img = cv2.resize(b, (W, H)) * 0.35 if b.shape[0] < H else b[y0:y0 + H] * 0.35
        hh = 1120; s = hh / im.shape[0]; f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); h, w = f.shape[:2]
        rgba = glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), (255, 255, 255), 14, 0.6)
        e = 1 - (1 - min(k / 0.5, 1)) ** 3; tl = (1 - e) * 0.25 + 0.03; hh2, ww2 = rgba.shape[:2]
        src = np.float32([[0, 0], [ww2, 0], [ww2, hh2], [0, hh2]]); dy = tl * hh2 * 0.5
        rgba = cv2.warpPerspective(rgba, cv2.getPerspectiveTransform(src, np.float32([[0, dy], [ww2, 0], [ww2, hh2], [0, hh2 - dy]])), (ww2, hh2))
        paste(img, rgba, W / 2, 1180, (0.85 + 0.15 * e) * (1 + 0.04 * u), min(k / 0.1, 1)); return img
    if kind == "pic":                                                  # portrait photo: fill, slow push-in
        s = max(W / im.shape[1], H / im.shape[0]) * (1.0 + 0.06 * u); f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
        x0 = (f.shape[1] - W) // 2; y0 = int((f.shape[0] - H) * 0.3); return f[y0:y0 + H, x0:x0 + W].copy()
    # the stadium photo is small (597 px): sharp 16:9 band over a blurred copy rather than a blurry full screen
    b = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (60, 34)), (0, 0), 3), (int(H * im.shape[1] / im.shape[0]), H))
    x0 = (b.shape[1] - W) // 2; img = b[:, x0:x0 + W] * 0.4
    s = W / im.shape[1] * (1.0 + 0.08 * u); f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    x0 = (f.shape[1] - W) // 2; band = f[:, x0:x0 + W]; y0 = 1000 - band.shape[0] // 2
    img[y0:y0 + band.shape[0]] = band
    return img * (0.45 if kind == "end" else 1.0)

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
NEWS = block("LA NOUVELLE", "EST TOMBÉE", 1000, 520)
PLACES = block("PRENEZ", "VOS PLACES", 1000, 520)
GIFT = block("JE VOUS OFFRE", "DES PLACES", 1000, 520)
END = block("RDV LE 26 DÉC.", "À EBIMPÉ", 1000, 520)
CREDIT, _ = neon("Photo : Xinhua", 38, WHT)
CRED_V, _ = neon("Visuel : @mby_225", 38, WHT); CRED_S, _ = neon("Story Instagram : Himra", 38, WHT)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)
def counter(img, t, t0, t1, y):
    p = min(max((t - t0) / (t1 - t0), 0), 1); p = 1 - (1 - p) ** 3; n = int(round(60000 * p))
    im, _ = neon(f"{n:,}".replace(",", " "), 230, GOLD if n == 60000 else YEL); paste(img, im, W / 2, y, popk(t, t1) if t >= t1 else 1.0)

def draw(t):
    i, k = scene(t); img = footage(i, k)
    if i == 0: stack(img, t, [(0.08, "YESSIR !", YEL)], 170, 420, 0)
    elif i == 1: card(img, NEWS, t, 4.72, 420)
    elif i == 2:
        stack(img, t, [(6.86, "HIMRA A VENDU", WHT)], 100, 300, 0)
        if t >= 7.10: counter(img, t, 7.10, 8.40, 480)
        paste(img, CRED_V, W / 2, 1880)
    elif i == 3:
        stack(img, t, [(9.42, "LE 26 DÉCEMBRE", YEL), (10.62, "AU STADE EBIMPÉ", ORANGE)], 95, 1380, 115); paste(img, CREDIT, W / 2, 1865)
    elif i == 4: stack(img, t, [(13.46, "IL NE RESTE", WHT), (14.02, "QUE LA FOSSE", RED), (16.02, "UN TRUC DE OUF", YEL)], 120, 330, 150)
    elif i == 5: stack(img, t, [(18.90, "C'EST BIENTÔT", WHT), (20.50, "DANS UN MOIS", YEL)], 130, 330, 160)
    elif i == 6:
        stack(img, t, [(22.86, "LE FAMEUX", WHT), (23.18, "STADE EBIMPÉ", ORANGE)], 115, 330, 145); paste(img, CREDIT, W / 2, 1865)
    elif i == 7:
        stack(img, t, [(24.54, "HIMRA L'A CONFIRMÉ", YEL)], 95, 330, 0) if t < 26.62 else card(img, PLACES, t, 26.62, 380)
        paste(img, CRED_S, W / 2, 1880)
    elif i == 8:
        card(img, GIFT, t, 30.74, 420); stack(img, t, [(33.58, "SUR MON TIKTOK", YEL)], 110, 1330, 0)
    elif i == 9:
        card(img, END, t, 35.74, 900)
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
WHITE = {"himra", "big vass", "ebimpé.", "tiktok", "stade"}
REDW = {"60 000", "fosse", "ouf,", "ouf.", "décembre", "places,", "places.", "offrirai"}
words = [{"w": "Yessir !", "s": 0.16, "e": 1.95}] + [dict(w, s=to(w["s"]), e=to(w["e"])) for w in words if w["s"] >= V0]
for w in words:
    y = {'stade': 1790, 'end': 1790, 'proof': 1810}.get(SCENES[scene(tv(w['s']))[0]][1], 1700)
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
TRANS = [(3.60, "light"), (6.86, "burn"), (9.42, "light"), (12.10, "red"), (17.70, "bw"), (22.38, "light"), (24.54, "bw"), (28.18, "red"), (35.74, "burn")]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    t = tv(n / FPS); img = draw(t); i, k = scene(t)
    if 0 < k < 0.07 and t > 0.1: img = np.clip(img + (0.07 - k) / 0.07 * 0.45, 0, 1)
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((t - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- sound: voice as recorded + synthesized trap beat (low) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    if buf is fx: t = to(t)                                            # SFX are placed in voice time
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(13)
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
for bar in range(int((VOICE + OFF) / (4 * B)) + 1):
    t0 = bar * 4 * B
    if t0 >= (VOICE + OFF): break
    r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    for bo in (0, 1.5, 2.5): place(bed, s808(r), t0 + bo * B, 0.8)
    for c in (1, 3): place(bed, clap(), t0 + c * B, 0.7)
    for h in range(8): place(bed, hat(), t0 + h * B / 2, 0.8 if h % 2 == 0 else 0.5)
bed[int((VOICE + OFF) * SR):] *= np.exp(-np.arange(L - int((VOICE + OFF) * SR)) / SR / 0.3)
def load(p, ss=0.0, d=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for t0 in (0.08, 4.72, 14.02, 26.62, 30.74, 35.74): place(fx, hit, t0, 0.45)
mc = load(S("money-counter.mp3"), 0.6, 1.3); mc[-int(0.1 * SR):] *= np.linspace(1, 0, int(0.1 * SR)); place(fx, mc, 7.10, 0.45)
place(fx, load(S("cash-ding.mp3")), 8.35, 0.45); [place(fx, load(S("camera-shutter-short.mp3")), t0, 0.45) for t0 in (6.86, 24.54)]
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
intro = load(f"{WORK}/intro.mp3")[:int(I0 * SR)]
intro *= ref * 1.6 / (np.sqrt(np.mean(intro[int(0.1 * SR):int(2.0 * SR)] ** 2)) + 1e-9)   # it came in very hot (clipping): brought ~4 dB above his voice
rest = voice[int(V0 * SR):].copy(); n_ = int(0.02 * SR); rest[:n_] *= np.linspace(0, 1, n_); intro[-n_:] *= np.linspace(1, 0, n_)
voice = np.concatenate([intro, rest]).astype(np.float32)
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.33 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
