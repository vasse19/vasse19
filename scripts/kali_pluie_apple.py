"""« Le son de pluie et de tonnerre sur Apple Music » Short (Louaista essay × Kali): his voice note on the rain-and-thunder
track topping Apple Music Côte d'Ivoire / Congo — published as Traxlab, a studio of the Brazilian label Integral Music Group,
behind it Judson Mancebo (composer, pianist, psychologist); used to meditate and sleep, played on loop; fake-stream talk vs
Apple Music's stricter rules; the 7 h × 1 min = 420 plays a night calculation. Stormy background (the cover blurred), rain
falling over everything and lightning flashes on the strong words, the cover and his photo as tilted 3D cards, 3D cards,
an animated calculation, a blank cut, word-by-word neon captions, his logo top left. Voice as recorded (limiter only).
usage: kali_pluie_apple.py WORK OUT.mp4   (WORK: voix.mp3, w.json, cover.png, judson.webp, img_fb.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
VOICE = dur(f"{WORK}/voix.mp3")
GAPS = [(35.90, 37.55)]                                  # blank before « Donc non », cut
def to(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)
DUR = to(VOICE) + 0.4; N = int(DUR * FPS)
BLUE, PINK = (120, 190, 255), (255, 80, 160)

# ---------- captions ----------
REN = [(0.40, "son"), (4.40, "Music"), (19.80, "dans"), (19.96, "autant"), (20.60, "de playlists ?"), (28.46, "durci"), (29.74, "bots."),
       (39.04, "mystère,"), (39.92, "musique"), (57.80, "le Big Vass")]
RM = [20.20, 20.28, 20.52, 57.96]                  # « … il trouve dans autant de » doubled by the ASR
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in GAPS): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    w["s"] = to(w["s"]); words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- background: storm (the cover, blurred and dark) + rain + lightning ----------
COV = np.asarray(Image.open(f"{WORK}/cover.png").convert("RGB"))[..., ::-1].astype(np.float32) / 255
STORM = cv2.resize(cv2.GaussianBlur(cv2.resize(COV[int(COV.shape[0] * 0.15):], (54, 96)), (0, 0), 1.5), (W, H)) * 0.55
rng = np.random.default_rng(5)
DROPS = np.c_[rng.uniform(0, W, 420), rng.uniform(0, H, 420), rng.uniform(1400, 2400, 420), rng.uniform(25, 70, 420), rng.uniform(0.25, 0.7, 420)]
FLASHES = [to(t) for t in (1.28, 5.28, 14.70, 26.14, 29.74, 33.70, 40.40, 49.06)]
def background(t):
    img = STORM * (1 + 0.04 * np.sin(t * 0.7)); lay = np.zeros((H, W), np.float32)
    for x, y, v, l, a in DROPS:
        yy = (y + v * t) % (H + 200) - 100; xx = (x - 0.18 * v * t) % W
        cv2.line(lay, (int(xx), int(yy)), (int(xx - 0.18 * l), int(yy + l)), float(a), 2, cv2.LINE_AA)
    img = img + cv2.GaussianBlur(lay, (0, 0), 0.8)[..., None] * np.array([1.0, 0.95, 0.85], np.float32) * 0.45
    for f in FLASHES:                                   # lightning: a white flash that flickers twice
        k = t - f
        if 0 <= k < 0.35: img = img + (0.75 if k < 0.06 or 0.12 < k < 0.18 else 0.25 * (1 - k / 0.35))
    return img

# ---------- graphics ----------
def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
def photo_card(im, w, h, glow):
    s = max(w / im.shape[1], h / im.shape[0]); f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_CUBIC)
    x0 = (f.shape[1] - w) // 2; y0 = int((f.shape[0] - h) * 0.3); f = f[y0:y0 + h, x0:x0 + w].copy()
    f[:6] = f[-6:] = f[:, :6] = f[:, -6:] = 1.0
    return glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), glow, 22, 0.9)
def tilted(im, k, sw=0.0):
    h, w = im.shape[:2]; e = 1 - (1 - min(k / 0.45, 1)) ** 3; tl = (1 - e) * 0.28 + 0.035 * np.sin(k * 1.4 + sw)
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]]); dy = tl * h
    return cv2.warpPerspective(im, cv2.getPerspectiveTransform(src, np.float32([[0, dy], [w, -dy * 0.25], [w, h + dy * 0.25], [0, h - dy]])), (w, h)), e
COVER = photo_card(COV, 620, 620, BLUE)
FBI = np.asarray(Image.open(f"{WORK}/img_fb.jpg").convert("RGB"))[..., ::-1].astype(np.float32) / 255
FB = photo_card(FBI, 560, int(560 * FBI.shape[0] / FBI.shape[1]), (60, 140, 255))   # the label's Facebook page, as a proof
JUD = photo_card(np.asarray(Image.open(f"{WORK}/judson.webp").convert("RGB"))[..., ::-1].astype(np.float32) / 255, 640, 520, GOLD)
WHERE = block("MAIS D'OÙ", "VIENT-IL ?", 1000, 520)
RELAX = block("MUSIQUE DE", "RELAXATION", 1000, 520)
END = block("TON AVIS EN", "COMMENTAIRE", 1000, 520)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)

def draw(t):
    img = background(t)
    if t < to(5.28):                                     # the track everywhere on Apple Music
        k = t - 0.1
        if k >= 0: im, e = tilted(COVER, k); paste(img, im, W / 2, 900, (0.75 + 0.25 * e) * popk(t, 0.1), min(k / 0.1, 1))
        stack(img, t, [(to(1.84), "PARTOUT SUR APPLE MUSIC", WHT)], 85, 330, 0)
        stack(img, t, [(to(2.72), "CÔTE D'IVOIRE", (255, 140, 30)), (to(4.72), "CONGO", GRN)], 110, 1340, 140)
    elif t < to(6.74): card(img, WHERE, t, to(5.28), 900)
    elif t < to(12.70):
        if t < to(8.70): stack(img, t, [(to(7.06), "PUBLIÉ PAR", WHT), (to(7.94), "TRAXLAB", BLUE)], 120, 760, 170)
        else:
            stack(img, t, [(to(9.02), "UN STUDIO DU LABEL", WHT)], 85, 330, 0)
            k = t - to(8.70); im, e = tilted(FB, k, 0.5); paste(img, im, W / 2, 950, (0.75 + 0.25 * e) * popk(t, to(8.70)), min(k / 0.1, 1))
            if t >= to(10.46): nm, _ = neon("INTEGRAL MUSIC GROUP", 85, YEL); paste(img, nm, W / 2, 1600, popk(t, to(10.46)))
    elif t < to(18.94):
        stack(img, t, [(to(12.70), "BRÉSILIEN", GRN)], 110, 330, 0)
        k = t - to(13.98)
        if k >= 0:
            im, e = tilted(JUD, k, 1.0); paste(img, im, W / 2, 840, (0.75 + 0.25 * e) * popk(t, to(13.98)), min(k / 0.1, 1))
            nm, _ = neon("JUDSON MANCEBO", 100, GOLD); paste(img, nm, W / 2, 1190, popk(t, to(14.70)) if t >= to(14.70) else 1.0)
        stack(img, t, [(to(16.46), "COMPOSITEUR", WHT), (to(17.18), "PIANISTE", WHT), (to(18.14), "PSYCHOLOGUE", YEL)], 85, 1330, 105)
    elif t < to(25.26):
        stack(img, t, [(to(18.94), "POURQUOI DANS", WHT), (to(18.94) + 0.3, "AUTANT DE PLAYLISTS ?", YEL)], 95, 400, 120)
        stack(img, t, [(to(22.60), "POUR MÉDITER", BLUE), (to(23.56), "POUR DORMIR", BLUE), (to(24.78), "EN BOUCLE", GOLD)], 125, 900, 160)
    elif t < to(37.55):
        if t >= to(26.14):
            im, _ = neon("FAUX STREAMS ?", 140, RED); paste(img, im, W / 2, 480, popk(t, to(26.14)))
            if t >= to(27.10):
                p = min((t - to(27.10)) / 0.25, 1); cv2.line(img, (110, 510), (int(110 + 860 * p), 450), (1, 1, 1), 22, cv2.LINE_AA)
        stack(img, t, [(to(28.46), "APPLE MUSIC A DURCI", WHT), (to(29.18), "SES RÈGLES CONTRE LES BOTS", YEL), (to(33.46), "PLUS SÉVÈRE", RED),
                       (to(34.50), "QUE LES AUTRES PLATEFORMES", WHT)], 85, 820, 125)
    elif t < to(41.86): card(img, RELAX, t, to(38.88), 900)
    elif t < to(50.84):                                  # the calculation
        stack(img, t, [(to(42.74), "1 PERSONNE QUI DORT", WHT)], 95, 360, 0)
        if t >= to(45.06): im, _ = neon("7 H = 420 MIN", 120, BLUE); paste(img, im, W / 2, 600, popk(t, to(45.06)))
        if t >= to(48.90): im, _ = neon("UN SON D'1 MIN", 100, WHT); paste(img, im, W / 2, 780, popk(t, to(48.90)))
        if t >= to(49.30):
            p = min((t - to(49.30)) / 1.0, 1); p = 1 - (1 - p) ** 3; n = int(round(420 * p))
            im, _ = neon(f"{n}", 300, GOLD if n == 420 else YEL); paste(img, im, W / 2, 1060, popk(t, to(50.30)) if t >= to(50.30) else 1.0)
            if p >= 1: im, _ = neon("ÉCOUTES EN UNE NUIT", 95, GOLD); paste(img, im, W / 2, 1290, popk(t, to(50.30)))
    else:
        card(img, END, t, to(51.48), 900)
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
WHITE = {"apple", "music", "côte", "d'ivoire", "congo.", "traxlab.", "intégral", "group.", "judson", "mancebo.", "le big vass"}
REDW = {"tonnerre", "bots.", "sévère", "faux", "stream,", "dormir.", "boucle.", "boucle,"}
for w in words:
    y = 1720
    lw = w["w"].lower()
    col = r"\c&H002A2AFF&\3c&H002A2AFF&" if lw in REDW else (r"\c&H00FFFFFF&\3c&H00FFFFFF&" if lw in WHITE else "")
    txt = w["w"].upper().strip(",.…: ") or w["w"]
    pp = r"\fscx72\fscy72\t(0,90,\fscx108\fscy108)\t(90,150,\fscx100\fscy100)"
    ass.append(f"Dialogue: 0,{ts(w['s'])},{ts(max(w['e'], w['s'] + 0.15))},G,,0,0,0,,{{\\an5\\pos(540,{y}){col}\\blur14{pp}}}{txt}")
    ass.append(f"Dialogue: 1,{ts(w['s'])},{ts(max(w['e'], w['s'] + 0.15))},W,,0,0,0,,{{\\an5\\pos(540,{y}){col.split(chr(92) + '3c')[0] if col else ''}{pp}}}{txt}")
open(f"{WORK}/caps.ass", "w").write("\n".join(ass) + "\n")

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    enc.stdin.write((np.clip(draw(n / FPS), 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- sound: his voice (blank cut) + rain ambience (synthesized, low) + thunder on the flashes + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; mix = np.zeros(L, np.float32)
def place(snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), L - i0)
    if n > 0: mix[i0:i0 + n] += snd[:n] * g
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
from scipy.signal import butter, sosfilt
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2)); f_ = int(0.015 * SR)
prev = 0.0
for a, b in GAPS + [(VOICE, VOICE)]:
    seg = voice[int(prev * SR):int(a * SR)].copy(); seg[:f_] *= np.linspace(0, 1, f_); seg[-f_:] *= np.linspace(1, 0, f_)
    place(seg, to(prev), 1.0); prev = b
rain = filt(rng.normal(0, 1, L).astype(np.float32), "bandpass", [700, 9000])
rain *= (0.8 + 0.2 * np.sin(np.arange(L) / SR * 0.9)).astype(np.float32); rain *= ref * 0.12 / (np.sqrt(np.mean(rain ** 2)) + 1e-9)
fade_n = int(0.6 * SR); rain[:fade_n] *= np.linspace(0, 1, fade_n); rain[int((DUR - 0.6) * SR):int(DUR * SR)] *= np.linspace(1, 0, int(0.6 * SR))
mix += rain
def thunder(d=2.2):
    t_ = np.arange(int(d * SR)) / SR; n = rng.normal(0, 1, len(t_)).astype(np.float32)
    env = (np.minimum(1, t_ / 0.02) * np.exp(-t_ / 0.7) * (1 + 0.6 * np.sin(t_ * 9) ** 2)).astype(np.float32)
    return filt(n * env, "lowpass", 260) * 2.5 + filt(n * np.exp(-t_ / 0.08).astype(np.float32), "bandpass", [800, 4000]) * 0.6
for f in FLASHES: place(thunder() * ref / 0.08, f, 0.06)
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav"))
for t0 in (to(5.28), to(13.98), to(38.88), to(51.48)): place(hit, t0, 0.4)
mc = load(S("money-counter.mp3"))[int(0.6 * SR):int(1.6 * SR)]; place(mc, to(49.30), 0.35); place(load(S("cash-ding.mp3")), to(50.30), 0.4)
place(load(S("camera-shutter-short.mp3")), to(13.98), 0.4); place(load(S("camera-shutter-short.mp3")), to(8.70), 0.4)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
