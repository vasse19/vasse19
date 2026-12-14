"""« Wantché disque d'or » Short (Kali style): his voice note (Wantché officially gold in Côte d'Ivoire, certified by Aprodemci,
with his project Platinum Trapper; singles like FLB; the track with Bilouki was a slap; the new wave pulling up; concert on
23 December at the esplanade of the Palais de la Culture), the label's announcement (480x854, cover then gold record + plaque),
the concert poster as a tilted 3D card and close-ups, 3D title cards, word-by-word neon captions (unclear passages left
uncaptioned), his logo top left, library transitions, the Wantché track from the label clip underneath. Voice as recorded,
blanks cut.
usage: kali_wantche_disque_or.py WORK OUT.mp4   (WORK: voix.mp3, v.json, clip.mov, affiche.png)"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/voix.mp3"]))
GAPS = [(13.55, 13.88), (36.32, 36.62)]                 # blanks cut from the voice (source times)
def to(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)
DUR = to(SRC) + 0.3; N = int(DUR * FPS)
ORANGE = (255, 140, 30)

# ---------- captions (unclear passages not captioned) ----------
REN = [(0.16, "F*ck"), (0.80, "les mogos"), (1.20, "Blockhaus,"), (2.00, "Yessir !"), (2.56, "Yessir !"), (4.72, "Vass"),
       (5.60, "Allez,"), (6.24, "petite"), (6.48, "news :"), (6.88, "Wantché"), (8.32, "officiellement"), (10.16, "Aprodemci"),
       (12.96, "Trapper."), (17.76, "tels"), (22.96, "une"), (34.00, "Wantché"), (38.00, "Vass"), (39.12, "peace !")]
RM = [1.12, 1.60, 7.52, 8.00, 10.32, 10.56, 10.96, 18.08]
NOCAP = [(20.60, 21.15), (22.10, 22.50)]
words = []
for w in json.load(open(f"{WORK}/v.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP) or w["w"] in ("?", "!"): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    w["s"] = to(w["s"]); words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else to(SRC)
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage ----------
def clip_frames(t0, d):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{WORK}/clip.mov", "-ss", str(t0), "-t", str(d + 0.2), "-an", "-vf",
                          f"fps={FPS},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.8,eq=contrast=1.06:saturation=1.15",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
AFF = cv2.imread(f"{WORK}/affiche.png").astype(np.float32) / 255
def blurred(im, dark):
    b = cv2.GaussianBlur(cv2.resize(im, (40, int(40 * im.shape[0] / im.shape[1]))), (0, 0), 3)
    s = max(W / b.shape[1], H / b.shape[0]); b = cv2.resize(b, (int(b.shape[1] * s) + 1, int(b.shape[0] * s) + 1))
    y0 = (b.shape[0] - H) // 2; x0 = (b.shape[1] - W) // 2; return b[y0:y0 + H, x0:x0 + W] * dark
def tilted(img, im, k, cx, cy, hh, sign=1, col=(255, 60, 40)):
    s = hh / im.shape[0]; f = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4); f = np.clip(f, 0, 1); h, w = f.shape[:2]
    rgba = glow_rgba(np.dstack([f[..., ::-1], np.ones((h, w), np.float32)]), col, 16, 0.7)
    e = 1 - (1 - min(max(k, 0) / 0.5, 1)) ** 3; tl = (1 - e) * 0.25 + 0.04; hh2, ww2 = rgba.shape[:2]; dy = tl * hh2 * 0.5
    src = np.float32([[0, 0], [ww2, 0], [ww2, hh2], [0, hh2]])
    dst = np.float32([[0, dy], [ww2, 0], [ww2, hh2], [0, hh2 - dy]]) if sign > 0 else np.float32([[0, 0], [ww2, dy], [ww2, hh2 - dy], [0, hh2]])
    rgba = cv2.warpPerspective(rgba, cv2.getPerspectiveTransform(src, dst), (ww2, hh2))
    paste(img, rgba, cx, cy, (0.85 + 0.15 * e) * (1 + 0.03 * k), min(max(k, 0) / 0.1, 1))
def zoomed(im, cx, cy, z):                             # crop of the poster around (cx, cy) (fractions), filling the frame
    h, w = im.shape[:2]; cw = w / z; ch = cw * H / W
    if ch > h: ch = h; cw = ch * W / H
    x0 = min(max(cx * w - cw / 2, 0), w - cw); y0 = min(max(cy * h - ch / 2, 0), h - ch)
    M = np.float32([[W / cw, 0, -x0 * W / cw], [0, H / ch, -y0 * H / ch]])
    return np.clip(cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_CUBIC), 0, 1)
# (source start, kind, clip time | poster zoom, zoom centre y)
SCENES = [(0.0, "clip", 1.0, 0.5), (6.80, "clip", 8.0, 0.30), (11.30, "clip", 12.0, 0.73), (16.10, "card", 0, 0),
          (20.10, "clip", 15.0, 0.45), (25.70, "face", 0, 0), (30.90, "card2", 0, 0), (36.30, "end", 17.0, 0.5)]
SCENES = [(to(s[0]),) + s[1:] for s in SCENES]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
def footage(i, k, t):
    s0, kind, a, cy = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0
    if kind in ("clip", "end"):
        if i not in _c: _c.clear(); _c[i] = clip_frames(a, d)
        c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
        z = (1.0 if i == 0 else 1.7) + 0.06 * k / d + 0.04 * max(0, 1 - k / 0.15)
        f = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * cy), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
        return f * {1: 0.75, 2: 0.5, 4: 0.5, 7: 0.45}.get(i, 1.0)
    if kind == "card":
        img = blurred(AFF, 0.35); tilted(img, AFF, k, W / 2, 1060, 1150, 1); return img
    if kind == "card2":
        img = blurred(AFF, 0.3); tilted(img, AFF, k, W / 2, 1000, 1300, -1); return img
    return zoomed(AFF, 0.40, 0.52, 1.25 + 0.15 * k / d) * 0.8   # face close-up

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
OR = block("DISQUE", "D'OR", 1000, 520)
DATE = block("23 DÉC.", "2026", 1000, 480)
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)
T = to

def draw(t):
    i, k = scene(t); img = footage(i, k, t)
    if i == 0: stack(img, t, [(T(2.00), "YESSIR !", YEL), (T(6.24), "PETITE NEWS", WHT)], 125, 330, 150)
    elif i == 1:
        stack(img, t, [(T(6.88), "WANTCHÉ", WHT)], 125, 1150, 0); card(img, OR, t, T(9.28), 1480)
    elif i == 2:
        stack(img, t, [(T(10.16), "CERTIFIÉ APRODEMCI", WHT), (T(12.32), "PLATINUM TRAPPER", YEL),
                       (T(14.16), "+10 000 EXEMPLAIRES", GOLD), (T(14.88), "EN CÔTE D'IVOIRE", ORANGE)], 95, 300, 125)
    elif i == 3: stack(img, t, [(T(17.28), "LES SINGLES", WHT), (T(18.56), "FLB", YEL)], 120, 260, 140)
    elif i == 4: stack(img, t, [(T(21.36), "LE SON AVEC BILOUKI", WHT), (T(23.04), "UNE CLAQUE", RED), (T(24.48), "C'EST MÉRITÉ", YEL)],
                       105, 330, 135)
    elif i == 5: stack(img, t, [(T(28.16), "LA NEW WAVE", YEL), (T(29.20), "PULL UP", WHT), (T(30.48), "ÇA FAIT PLAISIR", ORANGE)],
                       115, 330, 140)
    elif i == 6:
        card(img, DATE, t, T(32.08), 330)
        stack(img, t, [(T(33.52), "WANTCHÉ EN CONCERT", WHT), (T(34.64), "ESPLANADE DU", YEL), (T(35.44), "PALAIS DE LA CULTURE", YEL)],
              80, 1230, 100)
    elif i == 7:
        tilted(img, AFF, k, W / 2, 900, 1050, 1)
        stack(img, t, [(T(36.96), "À TRÈS VITE", YEL)], 110, 1560, 0)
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
WHITE = {"wantché", "platinum", "trapper.", "flb", "bilouki", "new", "wave", "aprodemci", "blockhaus,"}
REDW = {"disque", "d'or", "claque,", "mérité,", "mérité.", "23", "décembre", "culture.", "yessir !"}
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
TRANS = list(zip([s[0] for s in SCENES[1:]], ["light", "bw", "red", "light", "burn", "red", "bw"]))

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

# ---------- sound: voice as recorded (blanks cut) + the Wantché track from the label clip (low, looped) + SFX ----------
SR = 48000; L = int(DUR * SR) + SR; fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
song = load(f"{WORK}/clip.mov"); xf = int(1.0 * SR); bed = song.copy()
while len(bed) < L:                                    # loop with a 1 s crossfade
    r = np.linspace(0, 1, xf, dtype=np.float32); bed = np.concatenate([bed[:-xf], bed[-xf:] * (1 - r) + song[:xf] * r, song[xf:]])
bed = bed[:L]; bed[int(DUR * SR):] = 0; fo = int(0.8 * SR); e_ = int(DUR * SR); bed[e_ - fo:e_] *= np.linspace(1, 0, fo)
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(fx, wh[m % 4], t0 - 0.13, 0.2)
for t0 in (T(2.00), T(9.28), T(14.16), T(23.04), T(32.08)): place(fx, hit, t0, 0.45)
place(fx, load(S("cash-ding.mp3")), T(9.28), 0.35)
raw = load(f"{WORK}/voix.mp3"); keep = np.ones(len(raw), bool)
for a, b in GAPS: keep[int(a * SR):int(b * SR)] = False
voice = raw[keep]; ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.3 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx * (ref / 0.1)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
