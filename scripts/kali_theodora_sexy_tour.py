"""« Théodora annonce le Sexy Tour 4 Life » Short (Kali style): his voice note (Théodora announces the Sexy Tour 4 Life for autumn
2027, Zéniths and Arenas all over France and two nights at the Accor Arena on 13-14 December 2027; reminder: Bad Boy
Lovestory and Mega BBL were hits, 4 Zéniths in Paris, the biggest festivals, several Flammes; presales tomorrow 3 pm, official
ticketing Wednesday 3 pm), the official tour teaser (4:3, cropped to 9:16 on her), the tour poster as a band, the two album
covers as tilted 3D cards, the tour dates one by one, 3D title cards, word-by-word neon captions (unclear passages left
uncaptioned), his logo top left, library transitions, a synthesized trap beat underneath (no copyright). Voice as recorded.
usage: kali_theodora_sexy_tour.py WORK OUT.mp4   (WORK: voix.mp3, v.json, clip.mp4, tournee.png, badboy.jpg, megabbl.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/voix.mp3"]))
DUR = SRC + 0.3; N = int(DUR * FPS)
ORANGE = (255, 140, 30); PINK = (255, 90, 200)

# ---------- captions (unclear passages not captioned) ----------
REN = [(0.16, "Yeah,"), (3.44, "Théodora"), (4.80, "Sexy"), (5.66, "Tour"), (5.90, "4"), (7.34, "2027."), (8.22, "Zénith"),
       (11.32, "l'Accor Arena"), (15.74, "Rappel"), (16.30, "des faits :"), (17.50, "Lovestory,"), (23.44, "4"), (23.68, "Zénith"),
       (24.80, "a"), (24.88, "enchaîné"), (30.48, "Flammes."), (38.54, "Accor"), (39.10, "Arena."), (40.30, "préventes"),
       (40.70, "seront"), (41.30, "disponibles"), (42.50, "15h,"), (46.10, "mercredi"), (51.10, "peace !")]
RM = [7.42, 7.66, 11.16, 17.74, 22.56, 29.20, 38.94, 42.82]
NOCAP = [(20.98, 22.40), (27.70, 28.35)]
words = []
for w in json.load(open(f"{WORK}/v.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP) or w["w"] in ("?", "!"): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else SRC
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage ----------
def clip_frames(t0, d, cx):                            # 4:3 teaser cropped to 9:16 around her
    cw = int(720 * 9 / 16) // 2 * 2; x = int(min(max(cx * 960 - cw / 2, 0), 960 - cw))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{WORK}/clip.mp4", "-ss", str(t0), "-t", str(d + 0.2), "-an", "-vf",
                          f"fps={FPS},crop={cw}:720:{x}:0,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.7,eq=contrast=1.05:saturation=1.1",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
IMG = {n: cv2.imread(f"{WORK}/{f}").astype(np.float32) / 255 for n, f in (("tour", "tournee.png"), ("bbl", "megabbl.jpg"), ("bad", "badboy.jpg"))}
def blurred(im, dark):
    b = cv2.GaussianBlur(cv2.resize(im, (40, int(40 * im.shape[0] / im.shape[1]))), (0, 0), 3)
    s = max(W / b.shape[1], H / b.shape[0]); b = cv2.resize(b, (int(b.shape[1] * s) + 1, int(b.shape[0] * s) + 1))
    y0 = (b.shape[0] - H) // 2; x0 = (b.shape[1] - W) // 2; return b[y0:y0 + H, x0:x0 + W] * dark
def tilted(img, im, k, cx, cy, hh, sign=1, col=(255, 120, 220)):
    s = hh / im.shape[0]; f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); f = np.clip(f, 0, 1); h, w = f.shape[:2]
    rgba = glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), col, 16, 0.7)
    e = 1 - (1 - min(max(k, 0) / 0.5, 1)) ** 3; tl = (1 - e) * 0.25 + 0.04; hh2, ww2 = rgba.shape[:2]; dy = tl * hh2 * 0.5
    src = np.float32([[0, 0], [ww2, 0], [ww2, hh2], [0, hh2]])
    dst = np.float32([[0, dy], [ww2, 0], [ww2, hh2], [0, hh2 - dy]]) if sign > 0 else np.float32([[0, 0], [ww2, dy], [ww2, hh2 - dy], [0, hh2]])
    rgba = cv2.warpPerspective(rgba, cv2.getPerspectiveTransform(src, dst), (ww2, hh2))
    paste(img, rgba, cx, cy, (0.85 + 0.15 * e) * (1 + 0.03 * k), min(max(k, 0) / 0.1, 1))
SCENES = [(0.0, "clip", 21.0, 0.33), (4.60, "tour", 0, 0), (8.20, "dates", 96.0, 0.5), (15.70, "bad", 0, 0), (18.60, "bbl", 0, 0),
          (22.50, "clip", 125.0, 0.5), (26.60, "clip", 50.0, 0.5), (30.80, "clip", 40.0, 0.5), (36.40, "clip", 58.0, 0.55),
          (39.80, "tix", 0, 0), (47.90, "end", 143.5, 0.5)]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def footage(i, k, t):
    s0, kind, a, cx = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0
    if kind in ("clip", "dates", "end"):
        if i not in _c: _c.clear(); _c[i] = clip_frames(a, d, cx)
        c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
        z = 1.0 + 0.04 * k / d + 0.04 * max(0, 1 - k / 0.15)
        f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        return f * (0.25 if kind == "dates" else 0.5 if kind == "end" else 1.0)
    if kind == "tour":                                 # small landscape poster: sharp band over its blurred copy
        im = IMG["tour"]; img = blurred(im, 0.4); s = W / im.shape[1] * (1.0 + 0.06 * k / d)
        f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); x0 = (f.shape[1] - W) // 2; band = np.clip(f[:, x0:x0 + W], 0, 1)
        y0 = 1000 - band.shape[0] // 2; img[y0:y0 + band.shape[0]] = band; return img
    if kind in ("bad", "bbl"):
        img = blurred(IMG[kind], 0.35); tilted(img, IMG[kind], k, W / 2, 1000, 900, 1 if kind == "bad" else -1); return img
    return bg("paper_red", t)

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
TOUR = block("SEXY TOUR", "4 LIFE", 1000, 520)
ARENA = block("2 ACCOR ARENA", "À PARIS", 1000, 520)
PLACES = block("PRENEZ", "VOS PLACES", 1000, 520)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)
DATES = [(8.40, "14/10 · ZÉNITH TOULOUSE"), (8.90, "20/10 · ZÉNITH NANTES"), (9.40, "25/10 · ARKÉA ARENA BORDEAUX"),
         (9.90, "06/11 · SUD DE FRANCE ARENA MONTPELLIER"), (10.40, "10/11 · ZÉNITH STRASBOURG"), (10.90, "16/11 · LDLC ARENA LYON")]

def draw(t):
    i, k = scene(t); img = footage(i, k, t)
    if i == 0: stack(img, t, [(1.52, "C'EST OFFICIEL", YEL), (3.44, "THÉODORA", PINK)], 125, 330, 150)
    elif i == 1:
        card(img, TOUR, t, 4.80, 420); stack(img, t, [(6.78, "AUTOMNE 2027", YEL)], 110, 1500, 0)
    elif i == 2:
        stack(img, t, [(8.22, "ZÉNITH & ARENA", WHT)], 100, 300, 0)
        for n, (t0, txt) in enumerate(DATES):
            if t >= t0: im, _ = neon(txt, 52, WHT); paste(img, im, W / 2, 470 + n * 95, popk(t, t0))
        if t >= 12.20: stack(img, t, [(12.20, "PARIS · ACCOR ARENA", GOLD), (12.92, "13 & 14 DÉC. 2027", PINK)], 92, 1110, 115)
    elif i == 3: stack(img, t, [(16.86, "BAD BOY LOVESTORY", PINK), (18.06, "UN CARTON", YEL)], 100, 300, 125)
    elif i == 4: stack(img, t, [(18.62, "MEGA BBL", PINK), (19.68, "UN CARTON EN 2026", YEL)], 110, 300, 135)
    elif i == 5: stack(img, t, [(23.44, "4 ZÉNITH À PARIS", YEL), (25.52, "+ LES PLUS GRANDS", WHT), (26.08, "FESTIVALS", ORANGE)], 105, 330, 130)
    elif i == 6: stack(img, t, [(28.56, "INCROYABLE", WHT), (29.84, "PLUSIEURS FLAMMES", ORANGE)], 110, 330, 135)
    elif i == 7: stack(img, t, [(32.34, "LE NIVEAU AU-DESSUS", YEL), (34.74, "TOURNÉE DANS TOUTE LA FRANCE", WHT)], 85, 330, 115)
    elif i == 8: card(img, ARENA, t, 38.22, 420)
    elif i == 9:
        stack(img, t, [(40.30, "PRÉVENTES", PINK), (41.70, "DEMAIN · 15H", YEL), (43.70, "BILLETTERIE OFFICIELLE", PINK), (46.10, "MERCREDI · 15H", YEL)],
              115, 520, 170)
    elif i == 10:
        card(img, PLACES, t, 48.94, 700)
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
WHITE = {"théodora", "théodora,", "sexy", "tour", "4", "l'accor arena", "accor", "arena.", "mega", "bbl.", "lovestory,", "bad", "boy"}
REDW = {"2027.", "carton,", "carton", "zénith", "flammes.", "préventes", "15h,", "15h.", "mercredi", "places."}
for w in words:
    s, e = w["s"], max(w["e"], w["s"] + 0.15); y = 1720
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
TRANS = [(4.60, "light"), (8.20, "red"), (15.70, "bw"), (18.60, "light"), (22.50, "burn"), (26.60, "bw"), (30.80, "light"),
         (36.40, "red"), (39.80, "bw"), (47.90, "burn")]

VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"vignette=angle=PI/6,noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    o = n / FPS; t = o; img = draw(t); i, k = scene(t)
    if 0 < k < 0.07 and t > 0.1: img = np.clip(img + (0.07 - k) / 0.07 * 0.45, 0, 1)
    for t0, name in TRANS:
        fr, pk = TR[name]; j = int(round((o - (t0 - pk)) * FPS))
        if 0 <= j < len(fr): img = 1 - (1 - img) * (1 - fr[j].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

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
for t0 in (1.52, 4.80, 12.20, 18.06, 38.22, 48.94): place(fx, hit, t0, 0.45)
[place(fx, load(S("camera-shutter-short.mp3")), t0, 0.4) for t0 in (15.70, 18.60)]
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.3 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx * (ref / 0.1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
