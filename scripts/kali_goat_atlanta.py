"""« Qui est le GOAT d'Atlanta ? » poll Short (Kali style): his voice note, the five rappers he names (Jeezy, Gucci Mane,
T.I., Future, Young Thug): their clips play full screen in the background (darkened; photo for Jeezy and T.I.), their
photos stay in front as 3D cards (3 + 2 grid) with vote numbers, a big card on each name as he says it, then the
« sans Gucci Mane… » tree (Gucci → Future, Young Thug), 3D cards, word-by-word neon captions, his logo top left,
library transitions, a synthesized trap beat underneath (no copyright). His voice kept as recorded (limiter only).
usage: kali_goat_atlanta.py WORK OUT.mp4   (WORK: voix.mp3, w.json, g1 Thug / g2 Future / g3 Gucci .mp4, jeezy, gucci, ti, future, thug photos)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GAP = (26.7, 27.42)                     # his ~1 s pause before « Young Thug », cut (he pointed out the blank)
VOICE = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/voix.mp3"])) - (GAP[1] - GAP[0])
DUR = VOICE + 0.4; N = int(DUR * FPS)

# ---------- captions ----------
REN = [(6.48, "que :"), (8.16, "GOAT"), (10.24, "GOAT"), (12.50, "Jeezy,"), (14.10, "Mane,"), (14.58, "T.I.,"), (16.66, "Young Thug."),
       (23.56, "Mane,"), (26.76, "Young"), (27.32, "Thug."), (29.02, "Big Vass"), (29.90, "on"), (30.06, "se dit")]
RM = [12.90, 29.90]                            # times in the original recording (before the cut)
NOCAP = []
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP): continue
    w = dict(w)
    if w["s"] >= GAP[1]: w["s"] -= GAP[1] - GAP[0]
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- the four artists: streamed clips (one frame per output frame) or photo ----------
class Clip:
    def __init__(s, path, start, cx, gamma=1.0):
        vf = f"fps={FPS},scale=-2:{H}:flags=lanczos,crop={W}:{H}:(iw-{W})*{cx}:0,eq=contrast=1.05:saturation=1.12:gamma={gamma}"
        s.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(start), "-i", path, "-an", "-vf", vf, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                               stdout=subprocess.PIPE)
        s.last = np.zeros((H, W, 3), np.float32)
    def next(s):
        raw = s.p.stdout.read(W * H * 3)
        if len(raw) == W * H * 3: s.last = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
        return s.last
def photo(path, fy=0.25):
    im = np.asarray(Image.open(path).convert("RGB"))[..., ::-1].astype(np.float32) / 255
    s = max(W / im.shape[1], H / im.shape[0]); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    x0 = (im.shape[1] - W) // 2; y0 = int((im.shape[0] - H) * fy); return im[y0:y0 + H, x0:x0 + W]
def photo_card(path, w=400, h=530):
    im = np.asarray(Image.open(path).convert("RGB"))[..., ::-1].astype(np.float32) / 255
    sc = max(w / im.shape[1], h / im.shape[0]); im = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
    x0 = (im.shape[1] - w) // 2; y0 = int((im.shape[0] - h) * 0.15); im = im[y0:y0 + h, x0:x0 + w]
    im[:6] = im[-6:] = im[:, :6] = im[:, -6:] = np.array(GOLD[::-1], np.float32) / 255
    return glow_rgba(np.dstack([im[..., ::-1], np.ones((h, w), np.float32)]), GOLD, 18, 0.9)
CLIPS = {2: Clip(f"{WORK}/g3.mp4", 0.0, 0.62), 4: Clip(f"{WORK}/g2.mp4", 36.0, 0.45, 1.45), 5: Clip(f"{WORK}/g1.mp4", 3.0, 0.5)}
ARTISTS = [(1, "JEEZY", "jeezy.jpg"), (2, "GUCCI MANE", "gucci.jpg"), (3, "T.I.", "ti.jpg"), (4, "FUTURE", "future.jpg"), (5, "YOUNG THUG", "thug.webp")]
CARDS = {n: photo_card(f"{WORK}/{f}", 300, 400) for n, _, f in ARTISTS}
MID = {n: photo_card(f"{WORK}/{f}", 380, 500) for n, _, f in ARTISTS}
BIG = {n: photo_card(f"{WORK}/{f}", 620, 820) for n, _, f in ARTISTS}
PHOTO_BG = {1: photo(f"{WORK}/jeezy.jpg", 0.2), 3: photo(f"{WORK}/ti.jpg", 0.2)}
NAME_T = {1: 12.50, 2: 13.54, 3: 14.58, 4: 15.54, 5: 16.66}       # when he says each name
NAMES = {n: neon(name, 120, YEL)[0] for n, name, _ in ARTISTS}
NUMS = {n: neon(str(n), 120, GOLD)[0] for n, _, _ in ARTISTS}
BIGNUM = {n: neon(str(n), 160, GOLD)[0] for n, _, _ in ARTISTS}
SMALL = {n: neon(name, 50, WHT)[0] for n, name, _ in ARTISTS}

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
Q = block("UNE QUESTION", "TRÈS DIFFICILE", 1000, 520)
HOOK = block("QUI EST LE GOAT", "D'ATLANTA ?", 1000, 560)
COMPLIQUE = block("C'EST VRAIMENT", "COMPLIQUÉ", 1000, 520)
VOTE = block("VOTE EN", "COMMENTAIRE", 1000, 520)
GOATN, _ = neon("ATLANTA", 120, RED)
SANS, _ = neon("SANS GUCCI MANE…", 100, WHT)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)
POS = {1: (190, 640), 2: (540, 640), 3: (890, 640), 4: (365, 1200), 5: (715, 1200)}
T_NAMES, T_FACE, T_SANS, T_VOTE = 12.0, 18.0, 22.6, 28.14

def bg_of(n, frames): return PHOTO_BG[n] if n in PHOTO_BG else frames[n]
def background(t, frames):
    """Their clips full screen behind the cards: the named artist during his name, Gucci for « sans Gucci », else in turn."""
    if T_NAMES <= t < T_FACE:
        n = max([m for m, tt in NAME_T.items() if tt <= t] or [1]); return bg_of(n, frames) * 0.5
    if T_SANS <= t < T_VOTE: return frames[2] * 0.28                  # the pool shots are very bright: darker here
    return frames[(2, 4, 5)[int(t / 2.4) % 3]] * 0.42

def grid(img, t, hi=None, t_in=None):
    for n, _, _ in ARTISTS:
        x, y = POS[n]; ti = (t_in or 0) + (n - 1) * 0.12
        if t_in is not None and t < ti: continue
        a = 1.0 if hi in (None, n) else 0.35; sc = (1.1 if hi == n else 1.0) * (popk(t, ti) if t_in is not None else 1.0)
        yy = y + 5 * np.sin(t * 2.2 + n)                                    # light float
        paste(img, CARDS[n], x, yy, sc, a); paste(img, NUMS[n], x + 115, yy - 170, sc, a); paste(img, SMALL[n], x, yy + 240, 1.0, a)

def arrow(img, p0, p1, u):
    """Neon arrow drawn from p0 towards p1 (u = 0..1 progress)."""
    x = p0[0] + (p1[0] - p0[0]) * u; y = p0[1] + (p1[1] - p0[1]) * u
    lay = np.zeros(img.shape[:2], np.float32); cv2.line(lay, tuple(map(int, p0)), (int(x), int(y)), 1.0, 14, cv2.LINE_AA)
    if u >= 1:
        d = np.array(p1, float) - np.array(p0, float); d /= np.linalg.norm(d); nrm = np.array([-d[1], d[0]])
        tip = np.array(p1, float); pts = np.int32([tip, tip - d * 60 + nrm * 34, tip - d * 60 - nrm * 34]); cv2.fillPoly(lay, [pts], 1.0, cv2.LINE_AA)
    g = cv2.GaussianBlur(lay, (0, 0), 10)[..., None]; col = np.array(GOLD[::-1], np.float32) / 255
    img[:] = img * (1 - np.clip(lay[..., None], 0, 1)) + col * np.clip(lay[..., None] + g * 1.2, 0, 1)

def draw(t, frames):
    img = background(t, frames)
    if t < 6.88: card(img, Q, t, 0.1, 900)
    elif t < T_NAMES:
        grid(img, t, t_in=6.88); card(img, HOOK, t, 6.88, 935) if t < 9.44 else paste(img, GOATN, W / 2, 935, popk(t, 9.44))
    elif t < T_FACE:                                                    # a big card on each name
        n = max([m for m, tt in NAME_T.items() if tt <= t] or [1]); tt = NAME_T[n]; k = max(t - tt, 0)
        paste(img, BIG[n], W / 2, 860, popk(t, tt) * (1 + 0.02 * k)); paste(img, BIGNUM[n], W / 2 + 270, 430, popk(t, tt))
        paste(img, NAMES[n], W / 2, 1390, popk(t, tt))
    elif t < T_SANS:
        hi = (1, 2, 3, 4, 5)[int((t - T_FACE) / 0.55) % 5] if t < 20.6 else None     # « face à face »
        grid(img, t, hi=hi)
        if t >= 20.84: card(img, COMPLIQUE, t, 20.84, 935)
    elif t < T_VOTE:                                                    # « sans Gucci Mane, pas de Future, pas de Young Thug »
        paste(img, MID[2], W / 2, 560, popk(t, T_SANS)); paste(img, SMALL[2], W / 2, 860)
        paste(img, SANS, W / 2, 980, popk(t, 22.68))
        for n, ts_, x in ((4, 24.84, 290), (5, 26.76, 790)):
            if t < ts_ - 0.4: continue
            arrow(img, (W / 2, 1040), (x, 1130), min((t - ts_ + 0.4) / 0.35, 1))
            if t >= ts_: paste(img, MID[n], x, 1420, popk(t, ts_)); paste(img, SMALL[n], x, 1720)
    else:
        grid(img, t); card(img, VOTE, t, T_VOTE, 935)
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
WHITE = {"gucci", "mane,", "future,", "t.i.,", "young", "thug.", "d'atlanta", "d'atlanta.", "goat"}
REDW = {"question", "goat", "commentaire"}
for w in words:
    if 12.0 <= w["s"] < 18.0: continue                                 # the names are already on screen
    y = 1850 if T_SANS <= w["s"] < T_VOTE else 1700
    lw = w["w"].lower()
    col = r"\c&H002A2AFF&\3c&H002A2AFF&" if lw in REDW else (r"\c&H00FFFFFF&\3c&H00FFFFFF&" if lw in WHITE else "")
    txt = w["w"].upper().strip(",.!…: ") or w["w"]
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
TRANS = [(6.88, "red"), (12.50, "light"), (13.54, "bw"), (14.58, "light"), (15.54, "bw"), (16.66, "light"), (18.0, "burn"), (22.6, "red"), (28.14, "burn")]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS
    frames = {m: c.next() for m, c in CLIPS.items()}
    img = draw(t, frames)
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((t - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
for c in CLIPS.values(): c.p.kill()

# ---------- sound: voice as recorded + synthesized trap beat (low) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(11)
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def s808(f, d=0.6):
    t_ = tt(d); fr = f * (1 + 1.6 * np.exp(-t_ * 28)); return (np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t_ / 0.3) * 2.2) * 0.8).astype(np.float32)
def clap():
    t_ = tt(0.3); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 22).astype(np.float32), "bandpass", [900, 5000]) * 0.5
def hat(d=0.05): t_ = tt(d); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 70).astype(np.float32), "highpass", 7000) * 0.22
def pad(d, freqs):
    t_ = tt(d); x = sum(np.sin(2 * np.pi * f * t_) for f in freqs); env = np.minimum(1, t_ / 0.3) * np.minimum(1, (d - t_) / 0.3)
    return (x * env * 0.05).astype(np.float32)
B = 60 / 140; ROOTS = [(36.7, (146.8, 174.6, 220.0)), (36.7, (146.8, 174.6, 220.0)), (32.7, (130.8, 155.6, 196.0)), (34.6, (138.6, 164.8, 207.7))]
for bar in range(int(VOICE / (4 * B)) + 1):
    t0 = bar * 4 * B
    if t0 >= VOICE: break
    r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    if t0 < 1.8: continue
    for bo in (0, 1.5, 2.5): place(bed, s808(r), t0 + bo * B, 0.8)
    for c in (1, 3): place(bed, clap(), t0 + c * B, 0.7)
    for h in range(8): place(bed, hat(), t0 + h * B / 2, 0.8 if h % 2 == 0 else 0.5)
bed[int(VOICE * SR):] *= np.exp(-np.arange(L - int(VOICE * SR)) / SR / 0.3)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for t0 in (0.1, 6.88, 9.44, 20.84, 22.68, 24.84, 26.76, 28.14): place(fx, hit, t0, 0.45)
for t0 in NAME_T.values(): place(fx, load(S("camera-shutter-short.mp3")), t0, 0.4)
voice = load(f"{WORK}/voix.mp3"); g0, g1 = int(GAP[0] * SR), int(GAP[1] * SR); f_ = int(0.02 * SR)
voice = np.concatenate([voice[:g0] * np.r_[np.ones(g0 - f_), np.linspace(1, 0, f_)], voice[g1:] * np.r_[np.linspace(0, 1, f_), np.ones(len(voice) - g1 - f_)]]).astype(np.float32); ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.35 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
