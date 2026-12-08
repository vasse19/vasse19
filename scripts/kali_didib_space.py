"""« Didi B pète un câble contre la Conspiration » Short (Kali style): his voice note (with his « Yessir ») — Didi B answers fans of
his fanbase « la Conspiration » who criticise the quality of his clips, in an X Space — then the whole Space recording he sent
(1 min 01, its own sound brought to his level) with only the lines heard clearly subtitled (no guessing on the rest), then his
outro. Didi B library footage (Stade FHB concert, « Je m'appelle » clip, interview), 3D cards, word-by-word neon captions,
his logo top left, library transitions, no added music. Voice as recorded (limiter only).
usage: kali_didib_space.py WORK OUT.mp4   (WORK: voix.mp3, w.json, space.mov)"""
import sys, os, json, subprocess, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
EXT = os.path.join(REPO, "assets/extraits")
def dur(p): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
VOICE = dur(f"{WORK}/voix.mp3"); SPACE = dur(f"{WORK}/space.mov")
V1 = 19.75                                         # end of « Je vous fais écouter. »
O_SP = V1; O_OUT = V1 + SPACE                      # the Space, then his outro (« On se dit à très vite… »)
def to(t): return t if t < V1 else t - V1 + O_OUT
DUR = O_OUT + (VOICE - V1) + 0.4; N = int(DUR * FPS)
# the Space lines heard clearly (Space time): everything else stays without subtitles rather than guessed
SPACE_LINES = [(3.0, 7.0, "« MAINTENANT VOUS DITES MÊME", "COMMENT JE DOIS FÊTER MON ANNIVERSAIRE »"),
               (30.5, 33.4, "« QUELQU'UN N'A QU'À ME DIRE", "QUE C'EST PAS BIEN FAIT… »"),
               (36.3, 38.1, "« BANDE DE MENTEURS »", ""),
               (38.1, 41.5, "« ESPÈCE D'IMBÉCILE", "CONSPIRATIONNISTE ! »")]

# ---------- captions (his voice) ----------
REN = [(0.00, "Yessir !"), (2.32, "Big Vass"), (4.20, "Didi B"), (5.56, "pété"), (9.84, "fanbase."), (11.98, "qu'en gros"),
       (18.40, "Space X."), (20.92, "peace !")]
RM = [0.64, 1.04, 2.48, 6.52, 10.08, 12.30, 18.80, 21.08]
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    w["s"] = to(w["s"]); words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else DUR
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))

# ---------- footage ----------
PILLAR = f"crop=ih*9/16:ih,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5"
FILL = f"scale=-2:{H}:flags=lanczos,crop={W}:{H},unsharp=5:5:0.5"
def frames(path, t0, d, vf):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t0), "-t", str(d + 0.3), "-i", path, "-an", "-vf",
                          f"{vf},fps={FPS},eq=contrast=1.06:saturation=1.12", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
SCENES = [  # (output start, kind, path, src start, vf)
    (0.0, "vid", f"{EXT}/musique/didib-stade-fhb-concert-16x9.mp4", 8.0, PILLAR),
    (3.48, "vid", f"{EXT}/musique/didib-je-mappelle-clip-16x9.mp4", 3.0, PILLAR),
    (6.96, "vid", f"{EXT}/musique/didib-stade-fhb-concert-16x9.mp4", 40.0, PILLAR),
    (10.46, "vid", f"{EXT}/musique/didib-interview-planete-rap-16x9.mp4", 1.0, FILL),
    (17.04, "x", None, 0, ""), (O_SP, "space", f"{WORK}/space.mov", 0.0, ""), (O_OUT, "out", None, 0, "")]
_c = {}
def scene(t): i = max(j for j, s in enumerate(SCENES) if s[0] <= t); return i, t - SCENES[i][0]
# the Space recording, streamed (61 s): vertical capture filling the width over its blurred copy
_sp = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{WORK}/space.mov", "-an", "-vf", f"fps={FPS},scale={W}:-2:flags=lanczos,unsharp=5:5:0.6",
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
SPW, SPH = W, int(round(W * 792 / 480 / 2)) * 2
_last = [np.zeros((SPH, SPW, 3), np.float32)]
def space_frame():
    raw = _sp.stdout.read(SPW * SPH * 3)
    if len(raw) == SPW * SPH * 3: _last[0] = np.frombuffer(raw, np.uint8).reshape(SPH, SPW, 3).astype(np.float32) / 255
    f = _last[0]; img = cv2.resize(cv2.GaussianBlur(cv2.resize(f, (54, 96)), (0, 0), 2), (W, H)) * 0.35
    y0 = (H - SPH) // 2; img[max(y0, 0):max(y0, 0) + min(SPH, H)] = f[max(-y0, 0):max(-y0, 0) + min(SPH, H)]; return img
def footage(i, k, t):
    s0, kind, path, a, vf = SCENES[i]; d = (SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR) - s0
    if kind == "x": return bg("black", t)
    if kind == "space": return space_frame()
    if kind == "out": return _last_space[0] * 0.4
    if i not in _c: _c.clear(); _c[i] = frames(path, a, d, vf)
    c = _c[i]; f = c[min(int(k * FPS), len(c) - 1)].astype(np.float32) / 255
    z = 1.0 + 0.04 * k / d + 0.04 * max(0, 1 - k / 0.15)
    return cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
_last_space = [np.zeros((H, W, 3), np.float32)]

def popk(t, t0): return 1 + 0.3 * max(0, 1 - (t - t0) / 0.12) ** 2
def card(img, im, t, t0, y):
    k = t - t0
    if k >= 0: paste(img, im, W / 2, y, 0.55 + 0.55 * min(k / 0.12, 1) - 0.1 * min(max(k - 0.12, 0) / 0.1, 1))
CABLE = block("DIDI B", "PÈTE UN CÂBLE", 1000, 520)
AVIS = block("TON AVIS EN", "COMMENTAIRE", 1000, 520)
XLOGO, _ = neon("𝕏", 10, WHT) if False else neon("X", 420, WHT)
LIVE, _ = neon("SPACE X · EN DIRECT", 70, (120, 190, 255))
LOGO_S = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 200)
SPL = [(a, b, neon(l1, 56, YEL)[0], neon(l2, 56, YEL)[0] if l2 else None) for a, b, l1, l2 in SPACE_LINES]

def draw(t):
    i, k = scene(t); img = footage(i, k, t)
    if i == 0: stack(img, t, [(0.0, "YESSIR !", YEL)], 160, 420, 0)
    elif i == 1: card(img, CABLE, t, 4.20, 420)
    elif i == 2: stack(img, t, [(7.20, "CONTRE DES FANS DE", WHT), (7.60, "LA CONSPIRATION", RED), (9.60, "= SA FANBASE", GOLD)], 105, 330, 135)
    elif i == 3:
        stack(img, t, [(11.42, "ILS LUI REPROCHENT", WHT), (13.02, "DES CLIPS PAS DE QUALITÉ", YEL), (15.84, "ET SON TRAVAIL", RED)], 95, 330, 125)
    elif i == 4:
        paste(img, XLOGO, W / 2, 820, popk(t, 17.30)) if t >= 17.30 else None
        stack(img, t, [(17.68, "IL RÉPOND", WHT), (18.40, "DANS UN SPACE X", (120, 190, 255)), (19.12, "ÉCOUTEZ…", YEL)], 110, 1260, 140)
    elif i == 5:
        _last_space[0] = img.copy(); paste(img, LIVE, W / 2, 110 if False else 90)
        ts_ = t - O_SP
        for a, b, l1, l2 in SPL:
            if a <= ts_ < b:
                paste(img, l1, W / 2, 1640, popk(ts_, a))
                if l2 is not None: paste(img, l2, W / 2, 1730, popk(ts_, a))
    else:
        card(img, AVIS, t, O_OUT + 0.1, 900)
        if t > DUR - 0.4: img *= max(0.0, (DUR - t) / 0.4)
    paste(img, LOGO_S, 130, 130 if i != 5 else 210)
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
WHITE = {"didi b", "conspiration.", "conspiration,", "fanbase.", "space x.", "big vass"}
REDW = {"pété", "câble", "qualité.", "travail."}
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
TRANS = [(3.48, "red"), (6.96, "light"), (10.46, "bw"), (17.04, "burn"), (O_SP, "light"), (O_OUT, "burn")]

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
enc.stdin.close(); enc.wait(); _sp.kill()

# ---------- sound ----------
SR = 48000; L = int(DUR * SR) + SR; mix = np.zeros(L, np.float32)
def place(snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), L - i0)
    if n > 0: mix[i0:i0 + n] += snd[:n] * g
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
def fade(x, f=0.03):
    n = int(f * SR); x = x.copy(); x[:n] *= np.linspace(0, 1, n); x[-n:] *= np.linspace(1, 0, n); return x
voice = load(f"{WORK}/voix.mp3"); ref = np.sqrt(np.mean(voice ** 2))
place(fade(voice[:int(V1 * SR)]), 0, 1.0); place(fade(voice[int(V1 * SR):]), O_OUT, 1.0)
sp = load(f"{WORK}/space.mov"); place(fade(sp * ref * 0.8 / (np.sqrt(np.mean(sp ** 2)) + 1e-9), 0.1), O_SP, 1.0)
S = lambda f: os.path.join(LIB, "sfx", f)
hit = load(S("synth-hit.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for m, (t0, _) in enumerate(TRANS): place(wh[m % 4], t0 - 0.13, 0.2)
for t0 in (4.20, 7.60, 17.30, O_OUT + 0.1): place(hit, t0, 0.4)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
