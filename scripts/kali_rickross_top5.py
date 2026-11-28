"""« Top 5 des albums de Rick Ross » Short (Kali style) from his voice note: count-down 5 → 1 on his red/black grid, a 3D
number card + album title per entry, the album cover popping in with a 3D tilt and glow, the year in neon, the songs he
names popping as smaller covers (The Devil Is a Lie, 3 Kings, B.M.F., Aston Martin Music) or neon titles (Pirates,
MC Hammer), riser into N°1, the five covers in a grid at the end, word-by-word neon captions, his logo top left,
his Rick Ross clip (fond.mp4) as a darkened moving background, a synthesized trap beat underneath (no copyright). His voice kept as recorded (limiter only).
usage: kali_rickross_top5.py WORK OUT.mp4   (WORK: voix.mp3, w.json, fond.mp4, the album and single covers)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
VOICE = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/voix.mp3"]))
DUR = VOICE + 0.4; N = int(DUR * FPS)

# ---------- captions ----------
REN = [(3.12, "Ricky"), (3.68, "Rozay,"), (4.72, "Rick Ross."), (9.44, "Port of"), (10.64, "Miami."), (13.36, "Deeper"), (13.68, "Than"),
       (14.16, "Rap,"), (14.88, "sorti"), (19.74, "classique."), (21.34, "The"), (21.50, "Devil Is a Lie"), (22.70, "Jay-Z."),
       (25.98, "God"), (26.22, "Forgives,"), (27.02, "Don't,"), (28.54, "3 Kings,"), (34.00, "1,"), (34.32, "Teflon"), (35.12, "Don."),
       (35.48, "B.M.F.,"), (36.92, "Martin,"), (41.62, "Et"), (41.78, "pour"), (41.86, "vous,"), (43.86, "Rick Ross ?")]
RM = [20.06, 20.94, 23.02, 25.66, 34.64]
NOCAP = [(23.2, 25.0)]                         # « tout ça… » unclear: no caption rather than a guess
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- graphics ----------
def cover(path, size, glow=(255, 50, 60)):
    im = Image.open(f"{WORK}/{path}").convert("RGB"); m = min(im.size)
    im = im.crop(((im.width - m) // 2, (im.height - m) // 2, (im.width - m) // 2 + m, (im.height - m) // 2 + m)).resize((size, size), Image.LANCZOS)
    rgb = np.asarray(im).astype(np.float32) / 255; a = np.zeros((size, size), np.uint8); r = int(size * 0.05)
    cv2.rectangle(a, (r, 0), (size - r - 1, size - 1), 255, -1); cv2.rectangle(a, (0, r), (size - 1, size - r - 1), 255, -1)
    for cx, cy in ((r, r), (size - r - 1, r), (r, size - r - 1), (size - r - 1, size - r - 1)): cv2.circle(a, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return glow_rgba(np.dstack([rgb, a.astype(np.float32) / 255]), glow, 22, 0.9)
def tilted(im, k, swing=0.0):
    """3D entrance: strong perspective that settles, then a slow sway."""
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

ALBUMS = {  # n: (start, number word time, title, year, cover)
    5: (6.40, 6.64, "PORT OF MIAMI", "2006", "port_of_miami.jpg"), 4: (11.60, 12.16, "DEEPER THAN RAP", "2009", "deeper_than_rap.jpg"),
    3: (16.38, 16.38, "MASTERMIND", "2014", "mastermind.jpg"), 2: (24.94, 25.18, "GOD FORGIVES, I DON'T", "2012", "god_forgives.jpg"),
    1: (32.96, 33.60, "TEFLON DON", "2010", "teflon_don.jpg")}
SINGLES = {3: [(21.34, "devil.jpg", "THE DEVIL IS A LIE", "FEAT. JAY-Z")], 2: [(28.54, "3kings.jpg", "3 KINGS", ""), (29.66, None, "PIRATES", "")],
           1: [(35.48, "bmf.jpg", "B.M.F.", ""), (36.36, "aston.jpg", "ASTON MARTIN MUSIC", ""), (37.56, None, "MC HAMMER", "")]}
NUMC = {n: block(f"N°{n}", a[2], 1000, 420) for n, a in ALBUMS.items()}
COV = {n: cover(a[4], 640, (255, 200, 60) if n == 1 else (255, 50, 60)) for n, a in ALBUMS.items()}
SCOV = {f: cover(f, 330, (255, 222, 40)) for v in SINGLES.values() for _, f, _, _ in v if f}
YEARS = {n: neon(a[3], 110, GOLD if n == 1 else WHT)[0] for n, a in ALBUMS.items()}
HOOK = block("TOP 5", "RICK ROSS", 1000, 600)
END = block("ET TOI,", "TON TOP 5 ?", 1000, 520)
CLASSIC, _ = neon("LE CLASSIQUE", 120, GOLD)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)
GRID = {n: cover(a[4], 300) for n, a in ALBUMS.items()}

# background: his Rick Ross clip, streamed frame by frame (sequential render)
_bgp = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{WORK}/fond.mp4", "-an", "-vf",
                         f"fps={FPS},scale={W}:{H}:flags=lanczos,eq=contrast=1.05:saturation=1.1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                        stdout=subprocess.PIPE)
_last = [np.zeros((H, W, 3), np.float32)]
def bg_frame():
    raw = _bgp.stdout.read(W * H * 3)
    if len(raw) == W * H * 3: _last[0] = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    return _last[0]
def dark(f, a, tint=None):
    img = f * a
    if tint is not None: img = img * 0.7 + np.array(tint, np.float32) * a * 0.3
    return img

def draw(t, fb):
    if t < 6.40: img = fb * 0.6; card(img, HOOK, t, 0.1, 1100)
    elif t < 39.70:
        n = min(m for m, a in ALBUMS.items() if a[0] <= t); s0, tn, title, year, _ = ALBUMS[n]
        img = dark(fb, 0.34, (0.15, 0.1, 0.9) if n == 1 else None)            # the clip, darkened, behind the covers
        tn = s0 + 0.05                                                       # number card right on the cut, no empty frames
        card(img, NUMC[n], t, tn, 300)
        k = t - (tn + 0.25)
        sg = SINGLES.get(n, []); u = 0.0
        if sg and t >= sg[0][0]: u = 1 - (1 - min((t - sg[0][0]) / 0.35, 1)) ** 3       # make room for the songs he names
        if k >= 0:
            im, e = tilted(COV[n], k, n)
            paste(img, im, W / 2, 900 - 150 * u, (0.75 + 0.25 * e) * popk(t, tn + 0.25) * (1 + 0.015 * k) * (1 - 0.3 * u), min(k / 0.1, 1))
            if k > 0.4 and u < 1: paste(img, YEARS[n], W / 2, 1300, popk(t, tn + 0.65), 1 - u)          # the year fades when the songs come in
        if n == 1 and t >= 38.68: paste(img, CLASSIC, W / 2, 1660, popk(t, 38.68))
        for j, (ts_, f, lab, sub) in enumerate(SINGLES.get(n, [])):
            if t < ts_: continue
            kk = t - ts_; x = (790, 290, 790)[j]; y = 1260
            if f:
                im, e = tilted(SCOV[f], kk, j + 3); paste(img, im, x, y, (0.7 + 0.3 * e) * popk(t, ts_), min(kk / 0.1, 1))
                lb, _ = neon(lab, 48 if len(lab) > 12 else 60, YEL); paste(img, lb, x, y + 195, popk(t, ts_))
                if sub: sb, _ = neon(sub, 42, WHT); paste(img, sb, x, y + 245)
            else:
                lb, _ = neon(lab, 95, YEL); paste(img, lb, (790, 290, 540)[j], 1260 if j < 2 else 1555, popk(t, ts_))
    else:
        img = dark(fb, 0.32)
        for j, n in enumerate((5, 4, 3, 2, 1)):
            tt = 39.70 + j * 0.12
            if t >= tt:
                x, y = ((210, 540, 870, 375, 705)[j], (720, 720, 720, 1060, 1060)[j])
                paste(img, GRID[n], x, y, popk(t, tt) * (1 + 0.02 * np.sin(t * 2 + j)))
        card(img, END, t, 42.26, 330)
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
WHITE = {"ricky", "rozay,", "rick ross.", "port of", "miami.", "deeper", "than", "rap,", "mastermind.", "the", "devil is a lie", "jay-z.",
         "god", "forgives,", "i", "don't,", "3 kings,", "pirates.", "teflon", "don.", "b.m.f.,", "aston", "martin,", "mc", "hammer.", "rick ross ?"}
REDW = {"top", "classique.", "banger.", "ouf,", "ouf"}
for w in words:
    y = 1800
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
TRANS = [(6.40, "red"), (11.60, "bw"), (16.38, "light"), (24.94, "red"), (32.96, "burn"), (39.70, "bw")]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    t = n / FPS; img = draw(t, bg_frame())
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((t - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- sound: voice as recorded + synthesized trap beat (low) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(9)
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def s808(f, d=0.6):
    t_ = tt(d); fr = f * (1 + 1.6 * np.exp(-t_ * 28)); return (np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t_ / 0.3) * 2.2) * 0.8).astype(np.float32)
def clap():
    t_ = tt(0.3); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 22).astype(np.float32), "bandpass", [900, 5000]) * 0.5
def hat(d=0.05): t_ = tt(d); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 70).astype(np.float32), "highpass", 7000) * 0.22
def pad(d, freqs):
    t_ = tt(d); x = sum(np.sin(2 * np.pi * f * t_) for f in freqs); env = np.minimum(1, t_ / 0.3) * np.minimum(1, (d - t_) / 0.3)
    return (x * env * 0.05).astype(np.float32)
B = 60 / 140; ROOTS = [(43.65, (174.6, 207.7, 261.6)), (43.65, (174.6, 207.7, 261.6)), (38.9, (155.6, 196.0, 233.1)), (41.2, (164.8, 196.0, 246.9))]
for bar in range(int(VOICE / (4 * B)) + 1):
    t0 = bar * 4 * B
    if t0 >= VOICE: break
    r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.0)
    if t0 < 6.4: continue                                             # intro: pad only, the drums drop on N°5
    for bo in (0, 1.5, 2.5): place(bed, s808(r), t0 + bo * B, 0.8)
    for c in (1, 3): place(bed, clap(), t0 + c * B, 0.7)
    for h in range(8): place(bed, hat(), t0 + h * B / 2, 0.8 if h % 2 == 0 else 0.5)
bed[int(VOICE * SR):] *= np.exp(-np.arange(L - int(VOICE * SR)) / SR / 0.3)
def load(p, ss=0.0, d=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(d)] if d else []) + ["-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.check_output(cmd), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.22)
for a in ALBUMS.values(): place(fx, hit, a[1], 0.5)
for v in SINGLES.values():
    for ts_, f, _, _ in v: place(fx, load(S("camera-shutter-short.mp3")), ts_, 0.4)
place(fx, hit, 0.1, 0.5); place(fx, hit, 42.26, 0.45); place(fx, load(S("cash-ding.mp3")), 38.68, 0.35)
riser = load(S("riser-metallic-transition.mp3"))[int(2.6 * SR):int(5.3 * SR)].copy(); riser[:int(0.4 * SR)] *= np.linspace(0, 1, int(0.4 * SR))
place(fx, riser, 32.96 - len(riser) / SR, 0.45)
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.35 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
