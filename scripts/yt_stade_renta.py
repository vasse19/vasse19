"""YouTube 16:9 video from a voice-over, no face-cam (« Remplir un stade, ça rapporte combien ? », Big Vass World).
Same engine as yt_himra_ebimpe.py; data blocks changed (inserts, scenes, chapters, hook, special sounds) and a new
element TK: the 100 € ticket cut into shares (NITO estimate), with the amount left for the artist above it.
usage: yt_stade_renta.py WORK OUT.mp4    (WORK holds src.mp3, words.json and img/*.jpg)"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import LIB, ANTON, YEL, RED, WHT, GRN, GOLD, neon, rgba_file, glow_rgba, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
IMG = f"{WORK}/img"
W, H, FPS, SR = 1920, 1080, 30, 48000
PREVIEW = os.environ.get("PREVIEW")                   # "a-b" (output seconds) renders only that range, no audio mix

# ---------- transcript (source seconds) ----------
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/src.mp3", "-ac", "1", "-ar", "16000", f"{WORK}/a16.wav"], check=True)
au, sr16 = sf.read(f"{WORK}/a16.wav"); END = len(au) / sr16
words = sorted(json.load(open(f"{WORK}/words.json")), key=lambda w: w["s"])
norm = lambda s: s.lower().strip(",.?!…«» :")
def T(sub, after=0.0):
    """Start time of the first word containing `sub` after `after` (source seconds)."""
    for w in words:
        if w["s"] >= after and sub in norm(w["w"]): return w["s"]
    raise KeyError(f"{sub} after {after}")

DROP = [(221.85, 226.05)]                            # « il aurait fallu dépenser seulement 700 000 € » (750 000 in his script): cut

# ---------- silences shortened (long-form: pauses kept short, not removed) ----------
hop = int(0.02 * sr16)
db = 20 * np.log10(np.array([np.sqrt(np.mean(au[i:i + hop] ** 2)) for i in range(0, len(au) - hop, hop)]) + 1e-9)
db = np.convolve(db, np.ones(3) / 3, mode="same")
keep = db >= np.median(db) - 12
i = 0
while i < len(keep):
    if not keep[i]:
        j = i
        while j < len(keep) and not keep[j]: j += 1
        if (j - i) * 0.02 < 0.30: keep[i:j] = True
        else: keep[i:i + 6] = True; keep[max(j - 6, i):j] = True
        i = j
    else: i += 1
for a, b in DROP: keep[int(a / 0.02):int(b / 0.02)] = False
keep[int(407.3 / 0.02):] = True                       # sign-off kept whole
runs = []
for k, v in enumerate(keep):
    if v:
        if runs and runs[-1][1] == k: runs[-1][1] = k + 1
        else: runs.append([k, k + 1])
segs = [[a * 0.02, b * 0.02] for a, b in runs if (b - a) * 0.02 >= 0.10]
segs[-1][1] = END
fc = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012:.3f}:d=0.012[a{n}]" for n, (a, b) in enumerate(segs)]
fc.append("".join(f"[a{n}]" for n in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[a]")
if not os.path.exists(f"{WORK}/voice_cut.wav") or not PREVIEW:
    open(f"{WORK}/fc.txt", "w").write(";".join(fc))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/src.mp3", "-filter_complex_script", f"{WORK}/fc.txt", "-map", "[a]",
                    "-ar", str(SR), "-ac", "1", f"{WORK}/voice_cut.wav"], check=True)
def R0(t):
    acc = 0.0
    for a, b in segs:
        if t < a: return acc
        if t < b: return acc + t - a
        acc += b - a
    return acc
CLIPS = os.path.join(REPO, "assets/extraits")
VCROP, VAR = "crop=1920:906:0:66", 1920 / 906      # Rapelite interview: black bars removed
VALD = "rapelite-vald-500000-accorhotels-arena.mp4"
DABY, DCROP, DAR = "dababy-cachet-500000-30000-wallo.mp4", "crop=1340:600:0:0", 1340 / 600   # his English captions cropped out
INS = [(-0.003, 4.7, DABY, 0.0),                        # cold open: « le plus gros cachet ? » « 500 000 $ »
       (-0.002, 8.0, DABY, 27.3),                       # « quand ça a mal tourné ? » … « redescendu à 30 000 $ »
       (-0.001, 5.2, VALD, 2.3),                        # cold open: « 9 sur 10 ne prennent pas un euro et s'endettent »
       (215.9, 7.9, VALD, 18.0)]                        # « 750 000 € de chiffre d'affaires… et on en perd 500 »
INS.sort()
VERT = lambda w, h: w / h
INS_LOOK = {  # background, label, credit, quotes (clip seconds, « | » = line break), crop, aspect
    -0.003: ("grid", "DABABY · SON CACHET POUR UN CONCERT", "EXTRAIT : DABABY AVEC WALLO · TRADUCTION BIG VASS",
             [(0.1, 2.9, "« TON PLUS GROS CACHET ? PAS 1 350 $, JE SAIS »"), (2.9, 4.7, "« 500 000 $. » — « DAMN. »")], DCROP, DAR),
    -0.002: ("grid", "DABABY · SON CACHET POUR UN CONCERT", "EXTRAIT : DABABY AVEC WALLO · TRADUCTION BIG VASS",
             [(0.1, 3.7, "« QUAND ÇA A MAL TOURNÉ, C'EST DESCENDU À COMBIEN ? »"), (3.9, 5.9, "« OH LÀ, ÉCOUTE… FALLAIT CONTINUER. »"),
              (5.9, 8.0, "« C'EST SÛREMENT REDESCENDU À 30 000 $. »")], DCROP, DAR),
    -0.001: ("vald-bercy-concert.jpg", "VALD & SON MANAGER · RAPELITE", "SOURCE : RAPELITE (YOUTUBE)",
             [(0.3, 5.2, "« 9 SUR 10 NE PRENNENT PAS UN EURO ET S'ENDETTENT »")], VCROP, VAR),
    215.9: ("vald-bercy-concert.jpg", "L'INTERVIEW · VALD & SON MANAGER", "SOURCE : RAPELITE (YOUTUBE)",
            [(1.5, 5.4, "« 750 000 € DE CHIFFRE D'AFFAIRES »"), (6.6, 7.9, "« … ET ON EN PERD 500 »")], VCROP, VAR),
}
def R(t): return R0(t) + sum(d for at, d, *_ in INS if t >= at)
INS_OUT = [(R0(at) + sum(d2 for at2, d2, *_ in INS if at2 < at), d, clip, ss, at) for at, d, clip, ss in INS]
DUR = sum(b - a for a, b in segs) + sum(x[1] for x in INS); N = int(DUR * FPS)
if os.environ.get("PRINT_R"):                          # output time of source times (to cut Shorts)
    print(" ".join(f"{x}->{R(float(x)):.2f}" for x in os.environ["PRINT_R"].split(","))); sys.exit()
if os.environ.get("EXPORT_WORDS"):                     # words with their time in the finished video (for Shorts captions)
    out = [{"w": w["w"], "s": R(w["s"]), "e": R(w["e"]), "src": w["s"]} for w in words if any(a - 0.3 <= w["s"] < b for a, b in segs)]
    json.dump({"words": out, "ins": INS_OUT}, open(os.environ["EXPORT_WORDS"], "w"), ensure_ascii=False); sys.exit()
print(f"{len(segs)} segments, {DUR:.1f}s (from {END:.1f}s)", flush=True)
voice = sf.read(f"{WORK}/voice_cut.wav")[0]
# breath / room-noise gate (his recording was very quiet, so breaths came up with the loudness boost)
_h = int(0.01 * SR); _db = 20 * np.log10(np.array([np.sqrt(np.mean(voice[i:i + _h] ** 2)) for i in range(0, len(voice), _h)]) + 1e-9)
_db = np.convolve(_db, np.ones(5) / 5, mode="same"); _open = (_db > -40).astype(np.float32)
_open = np.convolve(_open, np.ones(13), mode="same") > 0                     # ~60 ms hold either side of speech
_g = np.where(_open, 1.0, 0.1).astype(np.float32); _g = np.convolve(_g, np.ones(3) / 3, mode="same")
voice = voice * np.repeat(_g, _h)[:len(voice)]
for at, d, *_ in sorted(INS, reverse=True):          # silence in his voice while the clip speaks
    i0 = int(R0(at) * SR); voice = np.concatenate([voice[:i0], np.zeros(int(d * SR)), voice[i0:]])
sf.write(f"{WORK}/voice_ins.wav", voice, SR)
lvl = np.array([np.sqrt(np.mean(voice[int(i / FPS * SR):int((i + 1) / FPS * SR)] ** 2) + 1e-12) for i in range(N)])
lvl = np.clip(lvl / (np.percentile(lvl, 95) + 1e-9), 0, 1.2)

# ---------- drawing helpers (frames: float BGR [0,1]; images: float RGBA, RGB order) ----------
def paste(dst, img, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.003: return
    if scale != 1.0: img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)
    h, w = img.shape[:2]; x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0 + w, W), min(y0 + h, H)
    if xa >= xb or ya >= yb: return
    src = img[ya - y0:yb - y0, xa - x0:xb - x0]; a = src[..., 3:4] * alpha
    dst[ya:yb, xa:xb] = dst[ya:yb, xa:xb] * (1 - a) + src[..., [2, 1, 0]] * a
def popk(k): return 1 + 0.28 * max(0.0, 1 - max(k, 0) / 0.13) ** 2
def settle(k): return (1.12 - 0.12 * min(max(k, 0) / 0.32, 1) ** 0.4) * (1 + 0.012 * max(k, 0))
_cards = {}
def card(name, width, rim=(255, 255, 255), gray=False):
    key = (name, width, rim, gray)
    if key not in _cards:
        im = cv2.imread(f"{IMG}/{name}"); s = width / im.shape[1]
        c = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4 if s > 1 else cv2.INTER_AREA)
        c = cv2.addWeighted(c, 1.35, cv2.GaussianBlur(c, (0, 0), 2), -0.35, 0)
        if gray: c = cv2.cvtColor(cv2.cvtColor(c, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); c = (c * 0.55).astype(np.uint8)
        c[:6] = c[-6:] = c[:, :6] = c[:, -6:] = rim[::-1]
        _cards[key] = glow_rgba(np.dstack([c[..., ::-1].astype(np.float32) / 255, np.ones(c.shape[:2], np.float32)]), rim, 22, 1.0)
    return _cards[key]
_png = {}
def png(rel, width):
    if (rel, width) not in _png: _png[(rel, width)] = rgba_file(os.path.join(LIB, rel), width)
    return _png[(rel, width)]
_em = {}
def emoji(ch, size):
    if (ch, size) not in _em:
        f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109); im = Image.new("RGBA", (300, 160))
        ImageDraw.Draw(im).text((20, 15), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()); im = im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
        _em[(ch, size)] = np.asarray(im).astype(np.float32) / 255
    return _em[(ch, size)]
_box = {}
def kbox(text, size=64):
    """Keyword in a dark box with a red bar (lower-third style of the explainer)."""
    if (text, size) not in _box:
        f = ImageFont.truetype(ANTON, size); x0, y0, x1, y1 = f.getbbox(text); px, py = int(size * 0.45), int(size * 0.28)
        im = Image.new("RGBA", (x1 - x0 + 2 * px + 14, y1 - y0 + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 10, fill=(8, 6, 10, 215)); d.rectangle((0, 0, 13, im.height), fill=(230, 30, 45, 255))
        d.text((14 + px - x0, py - y0), text, font=f, fill=(255, 255, 255, 255))
        _box[(text, size)] = np.asarray(im).astype(np.float32) / 255
    return _box[(text, size)]
def stamp(text, size=110):
    if ("stamp", text, size) not in _box:
        f = ImageFont.truetype(ANTON, size); x0, y0, x1, y1 = f.getbbox(text); p = int(size * 0.3)
        im = Image.new("RGBA", (x1 - x0 + 2 * p, y1 - y0 + 2 * p)); d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(235, 30, 40, 255), width=12)
        d.text((p - x0, p - y0), text, font=f, fill=(235, 30, 40, 255))
        im = im.rotate(-8, expand=True, resample=Image.BICUBIC)
        _box[("stamp", text, size)] = np.asarray(im).astype(np.float32) / 255
    return _box[("stamp", text, size)]

# ---------- backgrounds ----------
G = 80
gridm = np.zeros((H + G, W), np.float32); gridm[::G, :] = 1; gridm[:, ::G] = 1
gridm = cv2.GaussianBlur(gridm, (0, 0), 0.8) * 1.5
_rng = np.random.default_rng(7)
EMB = np.c_[_rng.uniform(0, W, 120), _rng.uniform(0, H, 120), _rng.uniform(30, 110, 120), _rng.uniform(1.5, 4.0, 120), _rng.uniform(0, 6.3, 120)]
yy, xx = np.ogrid[:H, :W]
VIG = np.clip(1.25 - np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.35, 0.25, 1).astype(np.float32)[..., None]
def embers(t, strength=1.0):
    lay = np.zeros((H, W), np.float32)
    for x, y, v, r, ph in EMB:
        cv2.circle(lay, (int(x + 16 * np.sin(t * 1.3 + ph)), int((y - v * t) % H)), int(r), 0.5 + 0.5 * np.sin(t * 7 + ph), -1, cv2.LINE_AA)
    return cv2.GaussianBlur(lay, (0, 0), 1.5)[..., None] * np.array([0.2, 0.55, 1.0], np.float32) * strength
_paper = {}
_blur = {}
def background(spec, t, k):
    if spec == "grid":
        img = np.zeros((H, W, 3), np.float32); img[:] = (0.035, 0.02, 0.05)
        gm = gridm[G - int(t * 16) % G:G - int(t * 16) % G + H, :, None]
        img = img * (1 - 0.35 * gm) + np.array([0.1, 0.1, 0.8], np.float32) * 0.3 * gm
        return np.clip(img * VIG + embers(t), 0, 1)
    if spec.startswith("paper_"):
        if spec not in _paper:
            tex = cv2.imread(os.path.join(LIB, f"backgrounds/grid-paper-{spec[6:]}.png"))
            _paper[spec] = cv2.resize(cv2.rotate(tex, cv2.ROTATE_90_CLOCKWISE), (W, H)).astype(np.float32) / 255
        img = np.roll(_paper[spec], int(t * 14) % 36, axis=1) * 0.55
        return np.clip(img * VIG + embers(t, 0.6), 0, 1)
    if spec not in _blur:                             # blurred, darkened, slightly warm copy of the scene's photo
        im = cv2.imread(f"{IMG}/{spec}"); s = max(W * 1.14 / im.shape[1], H * 1.14 / im.shape[0])
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LINEAR)
        im = cv2.GaussianBlur(im, (0, 0), 38).astype(np.float32) / 255
        im = im * 0.42 + np.array([0.02, 0.02, 0.10], np.float32)
        _blur[spec] = im
    im = _blur[spec]; mh, mw = im.shape[0] - H, im.shape[1] - W
    u = (np.sin(k * 0.12) + 1) / 2
    x0, y0 = int(mw * u), int(mh * (1 - u) * 0.6)
    return np.clip(im[y0:y0 + H, x0:x0 + W] * VIG + embers(t, 0.45), 0, 1)

# ---------- scene elements ----------
class C:                                              # photo / cover card
    def __init__(s, name, cx, cy, w, t0=None, rim=(255, 255, 255), gray_at=None, zoom=None, out=None):
        s.name, s.cx, s.cy, s.w, s.t0, s.rim, s.gray_at, s.zoom, s.out = name, cx, cy, w, t0, rim, gray_at, zoom, out
class X:                                              # neon keyword ('pop'), typewriter ('type') or dark box ('box')
    def __init__(s, t0, text, cx, cy, size=90, col=WHT, mode="pop", out=None):
        s.t0, s.text, s.cx, s.cy, s.size, s.col, s.mode, s.out = t0, text, cx, cy, size, col, mode, out
class Nn:                                             # counter
    def __init__(s, t0, t1, value, cx, cy, size=150, col=YEL, suffix="", out=None):
        s.t0, s.t1, s.value, s.cx, s.cy, s.size, s.col, s.suffix, s.out = t0, t1, value, cx, cy, size, col, suffix, out
class E:                                              # emoji
    def __init__(s, t0, ch, cx, cy, size=140, out=None): s.t0, s.ch, s.cx, s.cy, s.size, s.out = t0, ch, cx, cy, size, out
class P:                                              # 3D png from his library, floating
    def __init__(s, t0, rel, cx, cy, w=260, out=None): s.t0, s.rel, s.cx, s.cy, s.w, s.out = t0, rel, cx, cy, w, out
class S:                                              # red stamp
    def __init__(s, t0, text, cx, cy, size=110): s.t0, s.text, s.cx, s.cy, s.size = t0, text, cx, cy, size
class V:                                              # video clip: glowing card, or full-screen background ('bg')
    def __init__(s, clip, t0, cx, cy, w, ss=0.0, out=None, mode="card", credit=None, gain=0.12, crop=None, ar=16 / 9):
        s.clip, s.t0, s.cx, s.cy, s.w, s.ss, s.out, s.mode, s.credit, s.gain = clip, t0, cx, cy, w, ss, out, mode, credit, gain
        s.crop, s.ar = crop, ar
_vp, _vglow = {}, {}
def vframe(v, k):
    st = _vp.get(id(v)); want = int(round(k * FPS)); h = (int(v.w / v.ar) // 2) * 2 if v.mode == "card" else H
    if st is None or st["n"] != want:
        if st: st["p"].kill(); st["p"].wait()
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{v.ss + want / FPS:.3f}", "-i", os.path.join(CLIPS, v.clip), "-an",
                              "-vf", (v.crop + "," if v.crop else "") + f"scale={v.w}:{h}", "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
        st = _vp[id(v)] = {"p": p, "n": want, "last": st["last"] if st else None, "h": h}
    buf = st["p"].stdout.read(v.w * h * 3); st["n"] += 1
    if len(buf) == v.w * h * 3: st["last"] = np.frombuffer(buf, np.uint8).reshape(h, v.w, 3).astype(np.float32) / 255
    return st["last"]
def draw_video(img, v, k, fade):
    fr = vframe(v, k)
    if fr is None: return
    if v.mode == "bg":
        a = min(k / 0.3, 1) * fade; img[:] = img * (1 - a) + fr * 0.42 * a
    else:
        h, w = fr.shape[:2]
        if (w, h) not in _vglow: _vglow[(w, h)] = glow_rgba(np.dstack([np.zeros((h, w, 3), np.float32), np.ones((h, w), np.float32)]), (255, 255, 255), 22, 1.0)
        sc, a = settle(min(k, 2.0)), min(k / 0.15, 1) * fade
        paste(img, _vglow[(w, h)], v.cx, v.cy, sc, a)
        paste(img, np.dstack([fr[..., ::-1], np.ones((h, w), np.float32)]), v.cx, v.cy, sc, a)
        x0, y0, x1, y1 = int(v.cx - w * sc / 2), int(v.cy - h * sc / 2), int(v.cx + w * sc / 2), int(v.cy + h * sc / 2)
        if a > 0.5: cv2.rectangle(img, (x0, y0), (x1, y1), (1.0, 1.0, 1.0), 5)
    if v.credit:
        cb = kbox(v.credit, 24); paste(img, cb, 40 + cb.shape[1] / 2, H - 40, 1.0, 0.85 * fade * min(k / 0.3, 1))
class B:                                              # animated bar duel (e.g. Grammy nominations)
    def __init__(s, t0, items, cx, cy, w, h): s.t0, s.items, s.cx, s.cy, s.w, s.h = t0, items, cx, cy, w, h
def draw_bars(img, el, k):
    n = len(el.items); rowh = el.h / n; vmax = max(v for _, v, _, _ in el.items); x0 = int(el.cx - el.w / 2 + 330)
    for i, (lab, v, col, pic) in enumerate(el.items):
        ki = k - i * 0.35
        if ki < 0: continue
        y = int(el.cy - el.h / 2 + rowh * (i + 0.5)); u = 1 - (1 - min(ki / 0.9, 1)) ** 3
        paste(img, card(pic, 120, col), el.cx - el.w / 2 + 80, y, popk(ki), min(ki / 0.1, 1))
        im, _ = neon(lab, 40, WHT); paste(img, im, x0 + im.shape[1] / 2 - 30, y - 52, 1.0, min(ki / 0.1, 1))
        L = int((el.w - 520) * v / vmax * u); c = tuple(float(x) / 255 for x in col[::-1])
        if L > 2:
            glow = np.zeros_like(img); cv2.rectangle(glow, (x0, y - 18), (x0 + L, y + 30), c, -1)
            img[:] = np.clip(img + cv2.GaussianBlur(glow, (0, 0), 14) * 0.8, 0, 1); cv2.rectangle(img, (x0, y - 18), (x0 + L, y + 30), c, -1)
        num, _ = neon(str(int(round(v * u))), 76, col); paste(img, num, x0 + L + 80, y + 6, popk(ki - 0.9) if ki > 0.9 else 1.0)
class K:                                              # red cross over a rectangle
    def __init__(s, t0, x0, y0, x1, y1): s.t0, s.r = t0, (x0, y0, x1, y1)
class TK:                                             # the 100 € ticket cut into shares, with the amount left above it
    def __init__(s, t0, segs, counts): s.t0, s.segs, s.counts = t0, segs, counts
def draw_tk(img, el, t, k):
    X0, X1, Y, HH = 260, 1660, 450, 150; a = min(k / 0.2, 1); xs = lambda p: int(X0 + (X1 - X0) * p / 100)
    bar = img.copy(); g = tuple(c / 255 for c in GOLD[::-1])
    cv2.rectangle(bar, (X0, Y - HH // 2), (X1, Y + HH // 2), g, -1)
    for p0, p1, col, lab, ts, final in el.segs:
        t1 = R(ts)
        if t < t1: continue
        u = min((t - t1) / 0.35, 1); dim = 1.0 if final else 1 - 0.45 * min(max(t - t1 - 1.2, 0) / 0.5, 1)
        c = tuple(dim * x / 255 for x in col[::-1]); xa, xb = xs(p0), xs(p1)
        cv2.rectangle(bar, (xa, Y - HH // 2), (int(xa + (xb - xa) * u), Y + HH // 2), c, -1)
    for xp in range(X0 + 30, X1, 46): cv2.circle(bar, (xp, Y - HH // 2), 7, (0.03, 0.02, 0.05), -1, cv2.LINE_AA)
    for xp in range(X0 + 30, X1, 46): cv2.circle(bar, (xp, Y + HH // 2), 7, (0.03, 0.02, 0.05), -1, cv2.LINE_AA)
    cv2.rectangle(bar, (X0, Y - HH // 2), (X1, Y + HH // 2), (1, 1, 1), 4, cv2.LINE_AA)
    for p0, p1, col, lab, ts, final in el.segs:
        if t >= R(ts): cv2.line(bar, (xs(p0), Y - HH // 2), (xs(p0), Y + HH // 2), (1, 1, 1), 3, cv2.LINE_AA)
    img[:] = img * (1 - a) + bar * a
    for i, (p0, p1, col, lab, ts, final) in enumerate(el.segs):
        kt = t - R(ts)
        if kt < 0: continue
        im, _ = neon(lab, 40 if not final else 52, col); cx = float(np.clip((xs(p0) + xs(p1)) / 2, 40 + im.shape[1] / 2, W - 40 - im.shape[1] / 2))
        paste(img, im, cx, Y + HH // 2 + 55 + 62 * (i % 2), popk(kt), min(kt / 0.1, 1))
    cur = None
    for tc, txt, col in el.counts:
        if t >= R(tc): cur = (tc, txt, col)
    if cur:
        im, _ = neon(cur[1], 120, cur[2]); paste(img, im, W / 2, 250, popk(t - R(cur[0])), a)

def draw_el(img, el, t, ts):
    t0 = ts if getattr(el, "t0", None) is None else R(el.t0)
    k = t - t0
    if k < 0: return
    out = getattr(el, "out", None)
    fade = 1.0 if out is None else float(np.clip((R(out) - t) / 0.2, 0, 1))
    if fade <= 0: return
    if isinstance(el, C):
        gray = el.gray_at is not None and t >= R(el.gray_at)
        im = card(el.name, el.w, el.rim, gray); sc = settle(k); cx, cy = el.cx, el.cy
        if el.zoom:
            za, zb, s1, dx, dy = el.zoom; u = float(np.clip((t - R(za)) / max(R(zb) - R(za), 0.01), 0, 1)); u = u * u * (3 - 2 * u)
            sc *= 1 + (s1 - 1) * u; cx += dx * u; cy += dy * u
        paste(img, im, cx, cy, sc, min(k / 0.15, 1) * fade)
    elif isinstance(el, X):
        if el.mode == "box":
            im = kbox(el.text, el.size); dx = (1 - min(k / 0.18, 1)) ** 2 * -60
            paste(img, im, el.cx + dx, el.cy, 1.0, min(k / 0.12, 1) * fade)
        elif el.mode == "type":
            n = min(len(el.text), int(k * 18) + 1); full, pad = neon(el.text, el.size, el.col); im, _ = neon(el.text[:n], el.size, el.col)
            left = el.cx - full.shape[1] / 2; paste(img, im, left + im.shape[1] / 2, el.cy, 1.0, fade)
            if n < len(el.text) or (k * 2.2) % 1 < 0.6:
                x = int(left + im.shape[1] - pad + 8); hh = int(el.size * 0.42)
                img[max(int(el.cy - hh), 0):int(el.cy + hh), x:x + 8] = 1.0 * fade + img[max(int(el.cy - hh), 0):int(el.cy + hh), x:x + 8] * (1 - fade)
        else:
            im, _ = neon(el.text, el.size, el.col); paste(img, im, el.cx, el.cy, popk(k), min(k / 0.08, 1) * fade)
    elif isinstance(el, Nn):
        u = min(k / max(R(el.t1) - t0, 0.05), 1); v = int(el.value * (1 - (1 - u) ** 3))
        im, _ = neon(f"{v:,}".replace(",", " ") + el.suffix, el.size, el.col)
        paste(img, im, el.cx, el.cy, popk(k - (R(el.t1) - t0)) if u >= 1 else 1.0, min(k / 0.08, 1) * fade)
    elif isinstance(el, E):
        paste(img, emoji(el.ch, el.size), el.cx, el.cy + 6 * np.sin(t * 2.5 + el.cx), popk(k), min(k / 0.08, 1) * fade)
    elif isinstance(el, P):
        paste(img, png(el.rel, el.w), el.cx, el.cy + 10 * np.sin(t * 2 + el.cy), popk(k) * (1 + 0.02 * np.sin(t * 1.7)), min(k / 0.1, 1) * fade)
    elif isinstance(el, S):
        sc = 1.0 + 1.6 * max(0.0, 1 - k / 0.14) ** 2; paste(img, stamp(el.text, el.size), el.cx, el.cy, sc, min(k / 0.06, 1))
    elif isinstance(el, V): draw_video(img, el, k, fade)
    elif isinstance(el, B): draw_bars(img, el, k)
    elif isinstance(el, TK): draw_tk(img, el, t, k)
    elif isinstance(el, K):
        x0, y0, x1, y1 = el.r; u = min(k / 0.25, 1)
        cv2.line(img, (x0, y0), (int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)), (0.15, 0.1, 0.95), 18, cv2.LINE_AA)
        if k > 0.15:
            u2 = min((k - 0.15) / 0.25, 1); cv2.line(img, (x1, y0), (int(x1 - (x1 - x0) * u2), int(y0 + (y1 - y0) * u2)), (0.15, 0.1, 0.95), 18, cv2.LINE_AA)

# ---------- the video, scene by scene (source seconds; T('word', after) = when he says it) ----------
CL, CR = 600, 1350                                    # card column / text column (two-column layout)
CI = (255, 150, 40); PUR = (175, 120, 255); GRY = (130, 145, 175); ORA = (255, 140, 40)
SCENES = [
    # --- intro / hook ---
    (0.0, 9.3, "beyonce-stade-de-france-cowboy-carter-2025.jpg", [C("beyonce-stade-de-france-cowboy-carter-2025.jpg", CL, 540, 640),
        X(0.1, "90 000 PERSONNES", CR, 200, 90, YEL), X(1.4, "DES ÉCRANS GÉANTS", CR, 330, 56, WHT, "box"), Nn(2.2, 3.3, 11, CR, 480, 130, GOLD, " M€"),
        X(3.4, "DE BILLETS EN UNE SOIRÉE", CR, 620, 48, WHT), X(5.4, "ET POURTANT…", CR, 750, 66, RED), X(7.4, "PLUS PAUVRES QU'EN ENTRANT", CR, 880, 50, YEL)]),
    (9.3, 20.0, "grid", [X(9.4, "ON FAIT LES COMPTES", 960, 200, 76, WHT, "box"), E(10.6, "🧮", 1420, 200, 100),
        X(13.5, "QUI TOUCHE QUOI ?", 960, 400, 80, YEL), X(14.3, "OÙ PART TON BILLET ?", 960, 540, 80, GOLD),
        X(16.8, "UN CONCERT PLEIN…", 960, 730, 66, WHT), X(18.4, "UN GOUFFRE FINANCIER", 960, 870, 84, RED)]),
    (20.0, 31.0, "grid", [X(20.2, "LE BIG VASS", 960, 200, 130, YEL), X(23.1, "BIG VASS WORLD", 960, 360, 64, WHT, "box"),
        X(24.1, "LA POP CULTURE", 680, 510, 64, GOLD), X(24.8, "CÔTÉ ARGENT", 1240, 510, 64, GRN), E(25.0, "💸", 1590, 510, 90),
        X(26.2, "RESTE JUSQU'AU BOUT", 960, 680, 56, WHT, "box"), X(28.2, "L'AFRIQUE", 960, 810, 96, CI), X(29.2, "OÙ PERSONNE NE DONNE LES CHIFFRES", 960, 940, 44, WHT)]),
    # --- 1. les records ---
    (31.0, 44.6, "taylor-swift-eras-tour.jpg", [C("taylor-swift-eras-tour.jpg", CL, 520, 760), X(32.7, "LE RECORD ABSOLU", CR + 60, 170, 58, WHT, "box"),
        X(33.7, "TAYLOR SWIFT", CR + 60, 300, 96, YEL), X(35.1, "THE ERAS TOUR", CR + 60, 420, 60, GOLD), Nn(36.3, 37.1, 149, CR + 60, 550, 100, WHT, " CONCERTS"),
        X(37.9, "+ 10 MILLIONS DE SPECTATEURS", CR + 60, 670, 44, WHT), X(39.9, "2,08 MILLIARDS $", CR + 60, 790, 86, GRN),
        X(42.2, "1er TOUR À DÉPASSER 2 MILLIARDS", CR + 60, 920, 40, YEL, "box")]),
    (44.6, 56.9, "coldplay-music-of-the-spheres-affiche.jpg", [C("coldplay-music-of-the-spheres-affiche.jpg", CL, 540, 450), X(44.8, "JUSTE DERRIÈRE", CR, 170, 56, WHT, "box"),
        X(45.5, "COLDPLAY", CR, 300, 110, YEL), X(46.6, "MUSIC OF THE SPHERES", CR, 430, 56, GOLD), Nn(48.4, 49.2, 223, CR, 560, 96, WHT, " CONCERTS"),
        X(49.9, "13,1 MILLIONS DE BILLETS", CR, 680, 54, WHT), X(51.8, "RECORD DE SPECTATEURS", CR, 780, 46, CI, "box"), X(54.0, "1,52 MILLIARD $", CR, 900, 84, GRN)]),
    (56.9, 69.2, "beyonce-stade-de-france-cowboy-carter-2025.jpg", [C("beyonce-stade-de-france-cowboy-carter-2025.jpg", CL, 540, 640), X(57.2, "EN FRANCE", CR, 150, 56, WHT, "box"),
        X(58.8, "STADE DE FRANCE", CR, 260, 62, WHT), X(59.5, "BEYONCÉ", CR, 390, 116, YEL), X(60.4, "JUIN 2025 · 3 SOIRS", CR, 520, 56, GOLD),
        X(61.8, "215 000 SPECTATEURS", CR, 625, 50, WHT, "box"), Nn(63.6, 64.9, 34, CR, 760, 116, GRN, " M€"), X(65.8, "11,4 M€ PAR SOIRÉE", CR, 900, 58, YEL)]),
    (69.2, 80.4, "grid", [X(69.5, "BEYONCÉ A GAGNÉ 34 M€", 960, 170, 76, WHT), X(71.9, "EN UN WEEK-END ?", 960, 290, 76, WHT), S(73.2, "FAUX", 960, 450, 120),
        X(74.3, "ÇA, C'EST LE CHIFFRE D'AFFAIRES", 960, 630, 60, YEL, "box"), X(76.1, "CE QUE GAGNE VRAIMENT L'ARTISTE…", 960, 780, 56, GOLD),
        X(78.4, "UNE TOUTE AUTRE HISTOIRE", 960, 910, 66, RED)]),
    # --- 2. où part l'argent de ton billet ---
    (80.4, 142.6, "grid", [X(80.6, "TON BILLET À 100 €", 960, 95, 60, YEL, "box"),
        TK(80.6, [(0, 22, RED, "BILLETTERIE · 22", 91.3, False), (22, 52, GRY, "PRODUCTION · 30", 99.3, False),
                  (52, 59.2, PUR, "PROMOTEUR · 7,20", 108.6, False), (59.2, 91.8, ORA, "FRAIS DE L'ARTISTE", 127.1, False), (91.8, 100, GRN, "ARTISTE · 8", 132.7, True)],
           [(80.6, "100 €", YEL), (91.6, "78 €", YEL), (99.9, "48 €", YEL), (112.8, "40,80 €", GOLD), (132.7, "8 €", GRN)]),
        C("nito.jpg", 960, 820, 460, 82.6, out=89.3), X(83.2, "AGENTS & MANAGERS INDÉPENDANTS · USA", 960, 970, 36, WHT, "box", out=89.3),
        X(89.5, "1. LES FRAIS DE BILLETTERIE", 960, 790, 56, WHT, "box", out=97.3), X(92.6, "SALLE · PROMOTEUR · PLATEFORME", 960, 890, 46, WHT, out=97.3),
        X(95.7, "POUR L'ARTISTE : 0 €", 960, 990, 52, RED, out=97.3),
        X(97.4, "2. LA PRODUCTION DU SOIR", 960, 790, 56, WHT, "box", out=103.4), X(100.5, "SCÈNE · SON · SÉCURITÉ · PERSONNEL", 960, 890, 44, WHT, out=103.4),
        X(103.5, "IL RESTE 48", 960, 830, 84, YEL, out=106.6),
        X(106.7, "85 % ARTISTE", 640, 800, 62, GRN, out=114.8), X(108.6, "15 % PROMOTEUR", 1290, 800, 62, PUR, out=114.8),
        X(110.2, "L'ARTISTE TOUCHE ENVIRON 40,80", 960, 930, 52, YEL, "box", out=114.8),
        X(114.9, "3. LES FRAIS DE L'ARTISTE", 960, 770, 54, WHT, "box", out=129.7), X(117.4, "MUSICIENS · DANSEURS · ÉQUIPE", 960, 860, 44, WHT, out=129.7),
        X(119.7, "TRANSPORTS · HÔTELS · AGENT · MANAGER", 960, 935, 40, WHT, out=129.7), X(127.1, "75 À 85 % DE SA PART", 960, 1020, 50, RED, out=129.7),
        X(129.8, "RÉSULTAT", 960, 780, 56, WHT, "box", out=142.6), X(132.7, "DANS LA POCHE DE L'ARTISTE", 960, 900, 60, GRN, out=134.5),
        X(134.5, "8 SUR 100", 960, 900, 110, GRN, out=142.6), X(135.5, "UNE ESTIMATION · CHAQUE TOURNÉE EST DIFFÉRENTE", 960, 1020, 34, WHT, out=142.6),
        X(82.6, "SOURCE : NITO", 150, 1040, 24, WHT, "box")]),
    # --- 3. le deal secret ---
    (142.6, 162.0, "grid", [X(145.4, "COMMENT L'ARTISTE EST PAYÉ ?", 960, 120, 62, WHT, "box"), X(147.6, "2 FORMULES", 960, 250, 86, YEL),
        X(148.6, "1. LE CACHET GARANTI", 520, 410, 58, GOLD), X(150.7, "« JE TE PAIE TANT »", 520, 520, 52, WHT), X(152.8, "SALLE PLEINE OU VIDE", 520, 620, 44, WHT, "box"),
        X(154.5, "SI ÇA VEND MAL :", 520, 730, 46, WHT), X(155.3, "LE PROMOTEUR PERD", 520, 820, 56, RED),
        X(156.9, "2. LE POURCENTAGE", 1400, 410, 58, GOLD), X(158.8, "UNE PART DE CE QUI RESTE", 1400, 520, 46, WHT), X(160.9, "UNE FOIS LES FRAIS PAYÉS", 1400, 620, 44, WHT, "box")]),
    (162.0, 171.4, "ticketmaster.jpg", [C("ticketmaster.jpg", CL, 540, 460, 164.6), X(162.1, "LES SUPERSTARS", CR, 190, 76, YEL),
        X(163.4, "UNE PART ÉNORME", CR, 310, 60, WHT, "box"), X(164.6, "SELON TICKETMASTER", CR, 440, 52, WHT), Nn(169.0, 169.8, 90, CR, 610, 160, GRN, " %"),
        X(170.0, "OU PLUS DES RECETTES NETTES", CR, 780, 46, WHT, "box")]),
    (171.4, 191.3, "grid", [X(171.5, "ET LE PROMOTEUR ?", 960, 110, 56, WHT), X(172.9, "LIVE NATION", 960, 240, 110, YEL), X(174.0, "N°1 MONDIAL DES CONCERTS", 960, 360, 50, WHT, "box"),
        X(176.2, "SA MARGE SUR LES CONCERTS EN 2023", 960, 480, 48, WHT), X(178.7, "1,7 %", 960, 620, 150, RED),
        X(181.7, "À PRENDRE AVEC DES PINCETTES", 960, 780, 48, YEL, "box"), X(182.9, "TICKETMASTER APPARTIENT À LIVE NATION", 960, 870, 38, WHT),
        X(186.7, "LE GROS DE L'ARGENT VA À LA STAR", 960, 980, 50, GRN)]),
    # --- 4. le concert qui coûte une fortune ---
    (191.3, 203.1, "vald-bercy-concert.jpg", [C("vald-bercy-concert.jpg", CL, 540, 700, 193.2), X(194.6, "L'AUTRE CÔTÉ DE LA PIÈCE", CR + 40, 140, 46, WHT, "box"),
        X(196.7, "NOVEMBRE 2019", CR + 40, 250, 70, YEL), X(197.9, "VALD", CR + 40, 380, 126, WHT), X(198.8, "REMPLIT BERCY", CR + 40, 510, 68, GOLD),
        X(200.4, "POUR LA 1re FOIS", CR + 40, 620, 50, WHT, "box"), X(201.4, "SALLE PLEINE · LE RÊVE", CR + 40, 730, 54, YEL), X(202.7, "SAUF QUE…", CR + 40, 860, 74, RED)]),
    (203.1, 215.9, "grid", [X(203.3, "SON MANAGER, MERKUS", 960, 110, 58, WHT, "box"), X(204.6, "LES VRAIS CHIFFRES", 960, 230, 72, YEL),
        X(205.6, "CHIFFRE D'AFFAIRES", 560, 390, 54, WHT), X(206.0, "750 000 €", 1400, 390, 84, GRN),
        X(208.7, "DÉPENSES", 560, 530, 54, WHT), X(209.2, "1,2 M€", 1400, 530, 84, RED),
        X(211.8, "RÉSULTAT", 560, 690, 62, WHT, "box"), X(212.6, "-500 000 €", 1400, 690, 106, RED),
        S(214.1, "EN UNE SOIRÉE", 960, 860, 70), X(214.8, "AVEC UNE SALLE PLEINE", 960, 990, 52, YEL)]),
    (215.9, 226.1, "vald-bercy-concert.jpg", [C("vald-bercy-concert.jpg", CL, 540, 700), X(216.0, "POURQUOI ?", CR + 40, 170, 96, YEL),
        X(217.7, "MARQUER LE COUP", CR + 40, 310, 66, WHT, "box"), X(218.7, "LE SHOW", CR + 40, 440, 58, GOLD), X(219.3, "LES LUMIÈRES", CR + 40, 540, 58, GOLD),
        X(219.9, "LA PYROTECHNIE", CR + 40, 640, 58, GOLD), E(219.9, "🎆", CR + 330, 640, 80), X(220.9, "TOUT LE GRAND JEU", CR + 40, 780, 70, RED)]),
    (226.1, 237.3, "grid", [X(226.2, "PAS UN CAS ISOLÉ", 960, 140, 64, WHT, "box"), X(228.2, "RÉMY CORDUANT", 960, 270, 84, YEL),
        X(228.7, "PRODUCTEUR DE TOURNÉES", 960, 380, 48, WHT), X(231.5, "PRÉPARER UNE TOURNÉE DE ZÉNITH", 960, 520, 54, WHT),
        X(233.4, "500 000 € À 1 M€", 960, 660, 100, RED), X(235.6, "AVANT MÊME LE 1er CONCERT", 960, 810, 56, YEL, "box")]),
    (237.3, 247.4, "grid", [X(237.6, "RETIENS BIEN ÇA", 960, 140, 60, WHT, "box"), X(238.7, "STADE PLEIN", 960, 280, 100, YEL),
        X(239.6, "PAS FORCÉMENT RICHE", 960, 410, 74, RED), X(241.1, "PARFOIS : UN INVESTISSEMENT", 960, 550, 62, GOLD),
        X(242.8, "ON PERD SUR LA GROSSE DATE", 960, 690, 52, WHT), X(244.5, "POUR SE FAIRE UN NOM", 960, 780, 52, WHT),
        X(245.6, "ON SE RATTRAPE SUR LA TOURNÉE", 960, 910, 58, GRN, "box")]),
    # --- 5. qui gagne vraiment ---
    (247.4, 250.7, "grid", [X(249.2, "QUI GAGNE VRAIMENT ?", 960, 540, 110, YEL)]),
    (250.7, 276.3, "coldplay-music-of-the-spheres-affiche.jpg", [C("coldplay-music-of-the-spheres-affiche.jpg", CL, 540, 450),
        X(251.6, "QUAND TOUT SE PASSE BIEN", CR, 120, 46, WHT, "box"), X(253.4, "DES SOMMES FOLLES", CR, 230, 66, YEL), X(255.6, "COLDPLAY", CR, 350, 106, GOLD),
        X(257.2, "COMPTES PUBLIÉS AU ROYAUME-UNI", CR, 470, 40, WHT, "box"), X(263.5, "+ 250 M£ DE BÉNÉFICE", CR, 590, 66, GRN),
        X(266.9, "D'AVRIL 2024 À MARS 2025 :", CR, 710, 44, WHT, "box"), X(270.1, "106,9 M£ DE PROFIT", CR, 820, 68, GRN), X(273.3, "POUR 180,9 M£ DE CHIFFRE D'AFFAIRES", CR, 920, 36, WHT),
        X(257.2, "SOURCE : COMPTES DE LA SOCIÉTÉ DE TOURNÉE DE COLDPLAY (UK)", 420, 1040, 22, WHT, "box")]),
    (276.3, 297.0, "grid", [X(276.4, "CE QUI FAIT LA DIFFÉRENCE", 960, 110, 56, WHT, "box"), X(277.8, "L'ÉCHELLE", 960, 240, 126, YEL),
        X(279.6, "PLUSIEURS SOIRS DE SUITE", 960, 380, 58, WHT), X(281.1, "UNE SCÈNE MONTÉE UNE SEULE FOIS", 960, 480, 48, GOLD),
        X(286.8, "MERCH", 360, 630, 56, WHT, "box"), X(287.3, "PLACES VIP", 760, 630, 56, WHT, "box"), X(288.4, "SPONSORS", 1170, 630, 56, WHT, "box"),
        X(289.3, "CAPTATIONS VIDÉO", 1590, 630, 48, WHT, "box"),
        X(292.6, "UN JACKPOT POUR LES SUPERSTARS", 960, 800, 64, GRN), X(295.1, "UN PARI RISQUÉ POUR LES AUTRES", 960, 920, 60, RED)]),
    # --- 6. et en afrique ---
    (297.0, 310.3, "stade-ebimpe-interieur.jpg", [C("stade-ebimpe-interieur.jpg", CL, 540, 760, None, out=306.3), C("himra-affiche-ebimpe-26-dec-2026-16x9.jpg", CL, 540, 760, 306.3),
        X(298.5, "LE SUJET QUE PERSONNE NE TRAITE", CR + 60, 140, 40, WHT, "box"), X(301.1, "LES ARTISTES REMPLISSENT", CR + 60, 260, 52, WHT),
        X(302.0, "AUSSI DES STADES", CR + 60, 350, 64, YEL), X(302.8, "ABIDJAN · EBIMPÉ", CR + 60, 470, 62, CI),
        Nn(304.8, 305.6, 60000, CR + 60, 600, 104, GOLD, " PLACES"), X(306.3, "26/12/2026", CR + 60, 740, 70, WHT, "box"), X(307.6, "HIMRA Y A JOUÉ", CR + 60, 860, 62, YEL)]),
    (310.3, 316.9, "grid", [X(310.4, "LE PROBLÈME", 960, 120, 86, RED), C("billboard.jpg", 620, 450, 520, 313.2), C("pollstar.jpg", 1300, 450, 320, 314.0),
        K(314.5, 360, 277, 880, 623), K(314.7, 1140, 290, 1460, 610), X(314.7, "PAS DE CHIFFRES OFFICIELS", 960, 770, 72, YEL), X(315.9, "POUR LE MOMENT", 960, 890, 52, WHT, "box")]),
    (316.9, 334.0, "didi-b-affiche-stade-fhb-mars-2025.jpg", [C("didi-b-affiche-stade-fhb-mars-2025.jpg", CL, 540, 470),
        X(316.9, "HEUREUSEMENT…", CR, 130, 56, WHT, "box"), X(317.7, "DIDI B", CR, 250, 124, YEL), X(318.8, "EN A LÂCHÉ UN", CR, 370, 56, WHT),
        X(320.8, "STADE FÉLIX HOUPHOUËT-BOIGNY", CR, 480, 40, WHT, "box"), X(323.0, "LE FÉLICIA", CR, 570, 66, CI),
        X(325.6, "« UN DEMI-MILLIARD DE FCFA", CR, 700, 52, GOLD), X(327.3, "POUR FAIRE UN STADE »", CR, 780, 52, GOLD),
        X(329.7, "500 M FCFA = 760 000 €", CR, 910, 54, GRN, "box")]),
    (334.0, 347.0, "didi-b.jpg", [C("didi-b.jpg", CL, 540, 500), X(334.0, "LE SOUCI", CR, 140, 76, RED), X(335.1, "LE PRIX DU BILLET", CR, 260, 60, WHT, "box"),
        X(336.0, "5 000 FCFA", CR, 390, 100, YEL), X(338.3, "À PEINE 8 €", CR, 520, 82, GOLD), X(339.8, "SELON LA PRESSE IVOIRIENNE", CR, 640, 40, WHT, "box"),
        X(341.2, "BILLETTERIE LOIN DU BUDGET", CR, 740, 50, RED), X(343.6, "L'AIDE DE L'ÉTAT", CR, 850, 50, WHT), X(345.4, "DES SPONSORS · DES MÉCÈNES", CR, 940, 46, WHT)]),
    (347.0, 360.7, "fally-ipupa-affiche-felicia-24-25-dec-2026.jpg", [C("fally-ipupa-affiche-felicia-24-25-dec-2026.jpg", CL, 540, 520, None, out=355.3),
        C("burida.jpg", CL, 540, 680, 355.3), X(347.0, "L'ARGENT DES BILLETS", CR, 130, 52, WHT, "box"), X(350.4, "FALLY IPUPA AU FÉLICIA", CR, 250, 56, YEL),
        X(352.0, "24 & 25 DÉCEMBRE", CR, 350, 50, GOLD), X(352.7, "BILLETTERIE ESTIMÉE", CR, 460, 46, WHT), X(354.0, "PRÈS D'1 MILLIARD FCFA", CR, 550, 62, GRN),
        X(355.4, "LE BURIDA RÉCLAME", CR, 690, 54, WHT, "box"), X(358.3, "+ 140 M FCFA", CR, 820, 96, RED), X(357.0, "DROITS D'AUTEUR", CR, 940, 44, WHT)]),
    (360.7, 366.4, "grid", [X(360.7, "LA VRAIE QUESTION", 960, 190, 60, WHT, "box"), X(362.6, "REMPLIR UN STADE EN AFRIQUE", 960, 340, 74, YEL),
        X(363.9, "RENTABLE ?", 620, 560, 104, GRN), X(364.7, "OU PRESTIGE ?", 1300, 560, 104, GOLD), E(365.5, "🤔", 960, 800, 130)]),
    # --- 7. conclusion ---
    (366.4, 385.1, "grid", [X(368.6, "REMPLIR UN STADE, ÇA RAPPORTE COMBIEN ?", 960, 140, 50, WHT, "box"),
        X(370.5, "TAYLOR SWIFT · COLDPLAY", 520, 340, 50, WHT), X(372.3, "DES CENTAINES DE MILLIONS", 1400, 340, 54, GRN),
        X(374.3, "UN COUP D'ÉCLAT UNIQUE", 520, 540, 50, WHT), X(378.0, "-500 000 €", 1400, 540, 90, RED),
        X(379.6, "ENTRE LES DEUX", 520, 740, 50, WHT), X(383.4, "8 SUR 100", 1400, 740, 96, YEL)]),
    (385.1, 396.1, "grid", [X(385.2, "LA PROCHAINE FOIS QU'UN ARTISTE", 960, 130, 50, WHT, "box"), X(386.7, "ANNONCE UN STADE…", 960, 240, 62, WHT),
        X(388.8, "IL FAIT DE L'ARGENT", 960, 400, 84, GRN), X(389.9, "OU DE L'IMAGE ?", 960, 520, 84, GOLD),
        X(391.4, "ET TOI ?", 960, 690, 96, YEL), X(392.6, "RENTABLE EN AFRIQUE ?", 960, 810, 62, WHT), X(395.1, "DIS-LE EN COMMENTAIRE", 960, 940, 56, WHT, "box"), E(395.4, "💬", 1420, 940, 80)]),
    (396.1, 407.3, "grid", [X(396.3, "ABONNE-TOI", 960, 190, 116, YEL), X(397.3, "BIG VASS WORLD", 960, 330, 80, WHT, "box"),
        X(401.5, "POP CULTURE", 640, 490, 66, GOLD), X(402.1, "BUSINESS", 1280, 490, 66, GRN),
        X(403.3, "LA CULTURE URBAINE EN DOCUMENTAIRE", 960, 660, 50, WHT), X(405.4, "MA CHAÎNE PRINCIPALE", 960, 770, 50, WHT, "box"), X(406.3, "MONSIEUR VASS", 960, 900, 100, YEL)]),
    (407.3, END + 1, "end", []),
]
SCENES.sort(key=lambda s: s[0])
CHAPTERS = [  # (source time, top, bottom)
    (0.0, "INTRO", ""), (31.0, "CHAPITRE 1", "LES RECORDS"), (80.4, "CHAPITRE 2", "OÙ PART|TON BILLET"), (142.6, "CHAPITRE 3", "LE DEAL SECRET"),
    (191.3, "CHAPITRE 4", "LE CONCERT QUI|COÛTE UNE FORTUNE"), (247.4, "CHAPITRE 5", "QUI GAGNE|VRAIMENT ?"), (297.0, "CHAPITRE 6", "ET EN AFRIQUE ?"),
    (366.4, "CHAPITRE 7", "CONCLUSION")]
HOOK = (R(11.1), R(13.4))
hook_img = block("REMPLIR UN STADE", "ÇA RAPPORTE|COMBIEN ?", 1300, 700)
chap_img = {c[0]: block(c[1], c[2], 1300, 520) for c in CHAPTERS if c[2]}
CHAP_SHOW = 1.7
SC = [(R(a), R(b), bgs, els) for a, b, bgs, els in SCENES]
logo = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 130)
END_LOGO = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 520)
end_img = block("BIG VASS", "WORLD", 900, 420)

def chapter_at(t):
    cur = CHAPTERS[0]
    for c in CHAPTERS:
        if R(c[0]) <= t: cur = c
    return cur

# ---------- render ----------
burn = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, "transitions/burn-transition-12.mp4"), "-vf", f"scale={W}:{H}",
                       "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
BURN = np.frombuffer(burn, np.uint8).reshape(-1, H, W, 3); BURN_PEAK = 11 / FPS
BURN_AT = [R(c[0]) for c in CHAPTERS[1:]] + [SC[-1][0]]
f0, f1 = 0, N
SNAP = os.environ.get("SNAP")                         # "src_t1,src_t2,..." writes one PNG per source time, then exits
frames = range(f0, f1)
if SNAP: frames = [int((float(x[1:]) if x[0] == "o" else R(float(x))) * FPS) for x in SNAP.split(",")]
if PREVIEW: a_, b_ = map(float, PREVIEW.split("-")); f0, f1 = int(a_ * FPS), min(int(b_ * FPS), N)
VIDEO_ONLY = f"{WORK}/video_only.mp4" if not PREVIEW else OUT
SKIP_VIDEO = os.environ.get("SKIP_VIDEO")             # reuse WORK/video_only.mp4, redo only the sound
enc = None if SNAP or SKIP_VIDEO else subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "noise=alls=3:allf=t+u,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "19", VIDEO_ONLY], stdin=subprocess.PIPE)
lab_cache = {}; _vins = {}
for i in ([] if SKIP_VIDEO else frames if SNAP else range(f0, f1)):
    t = i / FPS
    si = max(j for j, s in enumerate(SC) if s[0] <= t) if t >= SC[0][0] else 0
    ts, te, bgs, els = SC[si]; k = t - ts
    ins = next((x for x in INS_OUT if x[0] <= t < x[0] + x[1]), None)
    if ins:
        o0, d, clip, ss, at = ins; kk = t - o0; k = kk; bgi, label, cred, quotes, crop, ar = INS_LOOK[at]
        img = background(bgi, t, kk)
        if ins not in _vins:
            _vins[ins] = (V(clip, None, 600, 560, (int(860 * ar) // 2) * 2, ss=ss, credit=cred, crop=crop, ar=ar) if ar < 1
                          else V(clip, None, 960, 495, 1220, ss=ss, credit=cred, crop=crop, ar=ar))
        draw_video(img, _vins[ins], kk, float(np.clip((d - kk) / 0.2, 0, 1)))
        lb = kbox(label, 44); paste(img, lb, W / 2, 75, popk(kk), min(kk / 0.1, 1))
        for q0, q1, q in quotes:
            if not (q0 <= kk < q1): continue
            qa = min((kk - q0) / 0.08, 1) * min((q1 - kk) / 0.15, 1)
            if ar < 1:
                for j, ln in enumerate(q.split("|")):
                    im, _ = neon(ln, 58, YEL); paste(img, im, 1330, 540 + (j - (q.count("|")) / 2) * 100, popk(kk - q0), qa)
            else:
                im, _ = neon(q.replace("|", " "), 48, YEL); paste(img, im, W / 2, 935, popk(kk - q0), qa)
    elif bgs == "end":
        img = background("grid", t, k) * 0.8
        paste(img, END_LOGO, W / 2, 380, 0.85 + 0.15 * min(k / 0.3, 1))
        paste(img, end_img, W / 2, 800, 0.6 + 0.4 * min(k / 0.15, 1))
        im, _ = neon("ABONNE-TOI", 70, YEL); paste(img, im, W / 2, 1010, popk(k - 0.6), min(max(k - 0.6, 0) / 0.1, 1))
    else:
        img = background(bgs, t, k)
        for el in els: draw_el(img, el, t, ts)
        if HOOK[0] <= t < HOOK[1]:
            kk = t - HOOK[0]; img *= 0.55
            paste(img, hook_img, W / 2, 560, 0.55 + 0.55 * min(kk / 0.12, 1) - 0.1 * min(max(kk - 0.12, 0) / 0.1, 1))
        c = chapter_at(t); kc = t - R(c[0])
        if c[2] and kc < CHAP_SHOW:                   # 3D chapter title over the opening of the chapter
            img *= 0.35 + 0.65 * min(max(kc - (CHAP_SHOW - 0.25), 0) / 0.25, 1)
            a = 1 - min(max(kc - (CHAP_SHOW - 0.2), 0) / 0.2, 1)
            paste(img, chap_img[c[0]], W / 2, H / 2, 0.55 + 0.55 * min(kc / 0.12, 1) - 0.1 * min(max(kc - 0.12, 0) / 0.1, 1), a)
        if c[2]:                                      # chapter label, top right
            if c[2] not in lab_cache: lab_cache[c[2]] = kbox(c[2].replace("|", " "), 30)
            lb = lab_cache[c[2]]; paste(img, lb, W - 40 - lb.shape[1] / 2, 60, 1.0, 0.9)
        lv = lvl[min(i, N - 1)]                       # presenter: his logo pulses with his voice
        cv2.circle(img, (95, 95), int(70 + 10 * lv), (0.25, 0.75, 1.0), 4, cv2.LINE_AA)
        paste(img, logo, 95, 95, 1.0 + 0.06 * lv)
    if k < 0.08 and si > 0: img = np.clip(img + (0.08 - k) / 0.08 * 0.55, 0, 1)      # white flash on every cut
    for o0, d, *_ in INS_OUT:
        if 0 <= t - (o0 + d) < 0.08: img = np.clip(img + (0.08 - (t - o0 - d)) / 0.08 * 0.55, 0, 1)
    for b_ in BURN_AT:
        kb = int(round((t - (b_ - BURN_PEAK)) * FPS))
        if 0 <= kb < len(BURN): img = 1 - (1 - img) * (1 - BURN[kb].astype(np.float32) / 255)
    if SNAP: cv2.imwrite(f"{WORK}/snap_{i:05d}.jpg", (np.clip(img, 0, 1) * 255).astype(np.uint8)); continue
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
    if i % 600 == 0: print(f"frame {i}/{N}", flush=True)
if SNAP: sys.exit()
if enc: enc.stdin.close(); enc.wait()
if PREVIEW: print("preview done", OUT); sys.exit()

# ---------- sound ----------
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32)
sfx = np.zeros(int(DUR * SR) + SR, np.float32)
def place(snd, t, g):
    i0 = int(t * SR)
    if i0 < 0: snd, i0 = snd[-i0:], 0
    n = min(len(snd), len(sfx) - i0)
    if n > 0: sfx[i0:i0 + n] += snd[:n] * g
L = lambda p: load(os.path.join(LIB, p))
whooshes = [(L("sfx/whoosh-1.mp3"), 0.42), (L("sfx/whoosh-2.mp3"), 0.13), (L("sfx/whoosh-3.mp3"), 0.26), (L("sfx/whoosh-4.mp3"), 0.08)]
shutter, click, hit = L("sfx/camera-shutter-short.mp3"), L("sfx/synth-click.wav"), L("sfx/synth-hit.wav")
riser, ding, money, sparkle = L("sfx/riser-metallic-transition.mp3"), L("sfx/cash-ding.mp3"), L("sfx/money-counter.mp3"), L("sfx/sparkle.mp3")
uhh, burn_a, crowd = L("sfx/uhh.mp3"), L("transitions/burn-transition-12.mp4"), L("sfx/goal-crowd.mp3")
for n, (a, b, bgs, els) in enumerate(SC[1:]):
    w, pk = whooshes[n % 4]; place(w, a - pk, 0.28)
for a, b, bgs, els in SC:
    for el in els:
        t0 = a if getattr(el, "t0", None) is None else R(el.t0)
        if isinstance(el, C) and t0 > a + 0.05: place(shutter, t0 - 0.2, 0.45)
        elif isinstance(el, X) and el.mode == "type":
            for j, ch in enumerate(el.text):
                if ch != " " and j < 30: place(click, t0 + j / 18, 0.2)
        elif isinstance(el, Nn):
            d = R(el.t1) - t0; seg = money[int(0.6 * SR):int(0.6 * SR) + int(max(d, 0.3) * SR)].copy()
            seg[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR)); place(seg, t0, 0.5); place(ding, R(el.t1) - 0.4, 0.45)
        elif isinstance(el, S) or isinstance(el, K): place(hit, t0, 0.4)
        elif isinstance(el, P) and "gold" in el.rel: place(sparkle[int(4.2 * SR):int(5.4 * SR)], t0 - 0.1, 0.3)
        elif isinstance(el, (E, P)): place(hit, t0, 0.12)
def clip_audio(clip, ss, d):
    a = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{d:.3f}", "-i", os.path.join(CLIPS, clip),
        "-af", "loudnorm=I=-16:TP=-2", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
    f = min(int(0.25 * SR), len(a) // 4)
    if f: a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    return a
for a, b, bgs, els in SC:
    for el in els:
        if isinstance(el, V):
            t0 = a if el.t0 is None else R(el.t0); t1 = b if el.out is None else R(el.out)
            place(clip_audio(el.clip, el.ss, t1 - t0), t0, el.gain)
SILENT = set()
for o0, d, clip, ss, _at in INS_OUT:
    place(clip_audio(clip, ss, d), o0, 1.0); place(whooshes[0][0], o0 - whooshes[0][1], 0.25)
for c in CHAPTERS:
    if c[2]: place(hit, R(c[0]), 0.45)
for b_ in BURN_AT: place(burn_a, b_ - BURN_PEAK, 0.45)
place(hit, HOOK[0], 0.5); place(riser, HOOK[0] - 2.95, 0.4)
_c = crowd[int(0.3 * SR):int(6.0 * SR)]; place(_c * np.linspace(1, 0, len(_c)), R(0.0), 0.2)                      # 90 000 personnes
for a, b, bgs, els in SC:
    for el in els:
        if isinstance(el, TK):
            for p0, p1, col, lab, ts, final in el.segs: place(hit, R(ts), 0.3); place(whooshes[2][0], R(ts) - whooshes[2][1], 0.18)
place(ding, R(132.7) - 0.4, 0.5); place(sparkle[int(4.2 * SR):int(5.4 * SR)], R(132.7) - 0.1, 0.3)                # 8 sur 100
place(riser, R(212.6) - 2.95, 0.35); place(hit, R(212.6), 0.45)                                                # -500 000 €
place(hit, R(178.7), 0.35); place(hit, R(310.4), 0.3); place(crowd[int(0.3 * SR):], R(302.0) - 0.2, 0.18)
sf.write(f"{WORK}/sfx.wav", sfx[:int(DUR * SR)], SR)
# royalty-free bed (scripts/bg_music.py, made from scratch): silent under clip audio and inserts, ducked under the voice
subprocess.run([sys.executable, os.path.join(REPO, "scripts/bg_music.py"), f"{WORK}/bed_raw.wav", f"{DUR:.2f}"], check=True)
bed = sf.read(f"{WORK}/bed_raw.wav", dtype="float32")[0][:, 0]; env = np.ones(len(bed), np.float32)
mute = [(o0, o0 + d) for o0, d, clip, *_ in INS_OUT if clip not in SILENT]   # the bed plays under the silent recordings
for a, b, bgs, els in SC:
    for el in els:
        if isinstance(el, V) and el.gain > 0: mute.append((a if el.t0 is None else R(el.t0), b if el.out is None else R(el.out)))
for m0, m1 in mute: env[max(0, int((m0 - 0.6) * SR)):int((m1 + 0.6) * SR)] = 0
for o0, d, clip, *_ in INS_OUT:
    if clip in SILENT: env[int((o0 + 0.3) * SR):int((o0 + d - 0.3) * SR)] = 3.0          # music up while the silent recordings play
k = int(1.2 * SR); env = np.convolve(env, np.ones(k, np.float32) / k, "same")
sf.write(f"{WORK}/bed.wav", bed * env, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-i", f"{WORK}/voice_ins.wav", "-i", f"{WORK}/sfx.wav", "-i", f"{WORK}/bed.wav", "-filter_complex",
    "[1:a]highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2dB,loudnorm=I=-14:TP=-1.5:LRA=7,"
    "aresample=48000,asetpts=N/SR/TB[vo];[2:a]aresample=48000,asetpts=N/SR/TB[fx];"
    "[3:a]aresample=48000,asetpts=N/SR/TB,volume=1.0[bd];[vo]asplit[vo1][vo2];"
    "[bd][vo2]sidechaincompress=threshold=0.05:ratio=2.5:attack=30:release=500[bdk];"
    "[vo1][fx][bdk]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.75:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000",
    "-movflags", "+faststart", "-shortest", OUT], check=True)
with open(os.path.splitext(OUT)[0] + "_chapitres.txt", "w") as f:
    for c in CHAPTERS:
        s = 0 if c[0] == 0 else int(R(c[0])); nm = (c[2] or c[1]).lower()
        nm = nm.replace("|", " ")
        for a_, b_ in (("afrique", "Afrique"),): nm = nm.replace(a_, b_)
        nm = nm[0].upper() + nm[1:]
        f.write(f"{s // 60}:{s % 60:02d} {nm}\n")
print("done", OUT, flush=True)
