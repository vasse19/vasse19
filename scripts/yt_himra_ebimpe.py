"""YouTube 16:9 video from a voice-over, no face-cam (« Himra : de Cocody au stade d'Ebimpé », version YouTube 16:9).
Same engine as yt_booba_rapivoire.py; only the data blocks (inserts, scenes, chapters, hook, special sounds) change.
Style taken from the explainer he asked to study: photos and covers shown as glowing CARDS over a blurred copy of
themselves, keywords only on screen (no full subtitles), counters on numbers, 3D chapter titles, white flash on cuts,
his burn transition on chapter changes, logo pulsing with his voice, end card. Gentle silence cut for long-form.
usage: yt_himra_ebimpe.py WORK OUT.mp4    (WORK holds src.mp3, words.json and img/*.jpg)"""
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

DROP = []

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
keep[int(795.0 / 0.02):] = True                       # sign-off kept whole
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
CLIPS = os.path.join(REPO, "assets/extraits/musique")
VCROP, VAR = "crop=608:1080:656:0", 608 / 1080      # his clips are 9:16 inside a blurred 16:9 frame
INS = [(500.75, 9.0, "himra-zenith-live-16x9.mp4", 26.0),   # live au Zénith de Paris, 28/01/2026
       (578.85, 8.0, "himra-flammes-16x9.mp4", 1.5),        # Flammes 2026 : « c'est la première flamme de l'Afrique »
       (347.6, 8.0, "himra-flammes-2025-prestation-16x9.mp4", 15.0),  # sa prestation aux Flammes 2025
       (205.7, 8.0, "himra-yelams-08-07-2023-16x9.mp4", 8.5),          # concert au Yelam's, 8 juillet 2023
       (222.6, 8.0, "himra-palais-de-la-culture-16x9.mp4", 4.0)]       # concert au Palais de la Culture        # Flammes 2026 : « c'est la première flamme de l'Afrique »
INS.sort()
VERT = lambda w, h: w / h
INS_LOOK = {  # background, label, credit, quotes (clip seconds, « | » = line break), crop, aspect
    500.75: ("himra-affiche-zenith-28-01-2026.jpg", "HIMRA AU ZÉNITH DE PARIS", "IMAGES : ZÉNITH DE PARIS · 28/01/2026",
             [(0.3, 9.0, "28 JANVIER 2026|1er RAPPEUR IVOIRIEN|AU ZÉNITH")], VCROP, VAR),
    347.6: ("himra-flammes-2025.jpg", "HIMRA AUX FLAMMES 2025", "IMAGES : CÉRÉMONIE DES FLAMMES 2025",
            [(0.3, 8.0, "MAI 2025 · SA PRESTATION MARQUE LES ESPRITS")], None, 1294 / 714),
    205.7: ("himra-yelams-8-juillet-2023.jpg", "HIMRA AU YELAM'S", "IMAGES : CONCERT YELAM'S · 08/07/2023",
            [(0.3, 8.0, "ABIDJAN-TREICHVILLE · 8 JUILLET 2023")], None, 1292 / 724),
    222.6: ("himra-affiche-palais-de-la-culture-27-juillet.jpg", "HIMRA AU PALAIS DE LA CULTURE", "IMAGES : CONCERT AU PALAIS DE LA CULTURE",
            [(0.3, 8.0, "SALLE ANOUMABO · L'ASCENSION COMMENCE")], None, 1292 / 724),
    578.85: ("himra-flammes-trophees.jpg", "HIMRA AUX FLAMMES 2026", "SOURCE : TIKTOK @LESFLAMMESAWARDS",
             [(0.6, 2.9, "« MERCI TOUT LE MONDE »"), (2.9, 8.0, "« C'EST LA PREMIÈRE|FLAMME DE L'AFRIQUE »")], VCROP, VAR),
}
def R(t): return R0(t) + sum(d for at, d, *_ in INS if t >= at)
INS_OUT = [(R0(at) + sum(d2 for at2, d2, *_ in INS if at2 < at), d, clip, ss, at) for at, d, clip, ss in INS]
DUR = sum(b - a for a, b in segs) + sum(x[1] for x in INS); N = int(DUR * FPS)
if os.environ.get("PRINT_R"):                          # output time of source times (to cut Shorts)
    print(" ".join(f"{x}->{R(float(x)):.2f}" for x in os.environ["PRINT_R"].split(","))); sys.exit()
if os.environ.get("EXPORT_WORDS"):                     # words with their time in the finished video (for Shorts captions)
    out = [{"w": w["w"], "s": R(w["s"]), "e": R(w["e"]), "src": w["s"]} for w in words if any(a <= w["s"] < b for a, b in segs)]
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
    elif isinstance(el, K):
        x0, y0, x1, y1 = el.r; u = min(k / 0.25, 1)
        cv2.line(img, (x0, y0), (int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)), (0.15, 0.1, 0.95), 18, cv2.LINE_AA)
        if k > 0.15:
            u2 = min((k - 0.15) / 0.25, 1); cv2.line(img, (x1, y0), (int(x1 - (x1 - x0) * u2), int(y0 + (y1 - y0) * u2)), (0.15, 0.1, 0.95), 18, cv2.LINE_AA)

# ---------- the video, scene by scene (source seconds; T('word', after) = when he says it) ----------
CL, CR = 600, 1350                                    # card column / text column (two-column layout)
CI = (255, 150, 40)
SCENES = [
    # --- intro / hook ---
    (0.0, 4.4, "himra.jpg", [C("himra.jpg", CL, 540, 520), X(0.4, "QUAND IL A COMMENCÉ…", CR, 220, 54, WHT, "box"), X(1.9, "« LA DRILL ?", CR, 370, 80, WHT),
        X(2.9, "ÇA MARCHERA JAMAIS »", CR, 490, 76, RED), X(3.6, "EN CÔTE D'IVOIRE", CR, 620, 58, CI)]),
    (4.4, 9.35, "stade-ebimpe-exterieur.jpg", [C("stade-ebimpe-exterieur.jpg", 960, 500, 820), X(4.6, "26 DÉCEMBRE", 960, 100, 90, YEL),
        X(6.6, "LE PLUS GRAND STADE DU PAYS", 960, 860, 56, WHT, "box"), Nn(8.1, 8.7, 60000, 960, 980, 84, GOLD, " PLACES")]),
    (9.35, 16.0, "grid", [X(9.4, "ENTRE LES DEUX", 960, 90, 56, WHT, "box"),
        C("himra-number-one-certif-or-snep.jpg", 360, 470, 340, 10.1), X(10.1, "SINGLE D'OR EN FRANCE", 360, 760, 44, GOLD),
        C("himra-flammes-trophees.jpg", 960, 470, 380, 11.4), X(11.5, "UN TROPHÉE JAMAIS", 960, 760, 44, YEL), X(12.1, "GAGNÉ EN AFRIQUE", 960, 830, 44, YEL),
        C("himra-affiche-zenith-28-01-2026.jpg", 1560, 470, 360, 13.9), X(13.9, "UN ZÉNITH DE PARIS", 1560, 760, 44, WHT), X(14.9, "REMPLI", 1560, 840, 60, RED)]),
    (16.0, 18.7, "himra.jpg", [C("himra.jpg", 960, 540, 520)]),
    (18.7, 31.2, "grid", [X(19.2, "LE BIG VASS", 960, 330, 130, YEL), X(21.0, "POUR VOUS SERVIR", 960, 480, 60, WHT),
        X(25.5, "SPÉCIAL 26 DÉCEMBRE", 960, 620, 64, GOLD, "box"), X(28.0, "LIKE · COMMENTE · PARTAGE", 960, 780, 50, WHT, "box"), E(28.0, "👍", 1400, 780, 90)]),
    # --- 1. les débuts ---
    (31.2, 40.0, "himra.jpg", [C("himra.jpg", CL, 540, 520), X(31.3, "ABDUL RAHIM BAKAYOKO", CR, 220, 56, YEL), X(33.0, "NÉ LE 28 MAI 1998", CR, 350, 56, WHT, "box"),
        X(34.8, "À ABIDJAN", CR, 480, 80, CI), X(35.8, "LA MUSIQUE, TRÈS TÔT", CR, 630, 52, WHT), X(39.1, "DES FREESTYLES", CR, 770, 70, GOLD)]),
    (40.0, 50.9, "la-fouine.jpg", [C("la-fouine.jpg", CL, 540, 520), X(40.2, "SON PREMIER CHOC :", CR, 230, 56, WHT), X(41.4, "LE RAP FRANÇAIS", CR, 360, 76, YEL),
        X(43.4, "LA FOUINE", CR, 510, 100, WHT, "box"), X(44.3, "RETENEZ BIEN CE NOM", CR, 680, 54, RED)]),
    (50.9, 61.9, "grid", [X(51.2, "SES INFLUENCES", 960, 100, 60, WHT, "box"),
        C("lil-wayne.jpg", 420, 380, 300, 52.3), X(52.3, "LIL WAYNE", 420, 590, 60, YEL), C("young-thug.jpg", 960, 380, 240, 53.0), X(53.0, "YOUNG THUG", 960, 590, 60, YEL),
        C("asap-rocky.jpg", 1500, 380, 300, 53.5), X(53.5, "A$AP ROCKY", 1500, 590, 60, YEL), X(56.2, "PAS SEULEMENT DES RAPPEURS", 960, 720, 52, WHT),
        X(58.4, "UN UNIVERS", 420, 870, 56, GOLD, "box"), X(59.0, "UNE IMAGE", 960, 870, 56, GOLD, "box"), X(59.6, "UNE ÉNERGIE", 1500, 870, 56, GOLD, "box")]),
    (61.9, 73.9, "himra-omega.jpg", [C("himra-omega.jpg", CL, 540, 520, 67.4), X(62.0, "UN GROUPE : SBS", CR, 200, 60, WHT, "box"), X(65.3, "PUIS EN SOLO", CR, 320, 64, YEL),
        X(67.4, "2018", CR, 480, 110, YEL), X(69.4, "OMEGA", CR, 640, 120, GOLD), X(70.8, "14 TITRES", CR, 790, 60, WHT, "box")]),
    (73.9, 84.0, "j-haine.jpg", [C("j-haine.jpg", CL, 540, 480, 76.4), X(75.1, "IL ENCHAÎNE", CR, 220, 60, WHT), X(75.7, "« BRUTAL »", CR, 360, 120, YEL), X(76.4, "AVEC J HAINE", CR, 510, 64, WHT, "box"),
        X(81.0, "UN JEUNE RAPPEUR", CR, 680, 60, GOLD), X(81.6, "QUI VEUT PERCER", CR, 780, 60, GOLD)]),
    # --- 2. la drill ivoire ---
    (84.0, 102.6, "grid", [X(86.2, "LA DRILL", 960, 140, 130, RED), X(89.7, "CHICAGO", 480, 350, 80, WHT, "box"), X(90.3, "SOUTH SIDE", 480, 460, 54, YEL),
        X(91.4, "ANNÉES 2010", 480, 560, 54, YEL), X(92.6, "SOMBRE", 1440, 350, 72, WHT), X(93.4, "LOURD", 1440, 450, 72, WHT), X(95.0, "RYTHME SACCADÉ", 1440, 560, 54, WHT),
        X(98.1, "ELLE TRAVERSE L'ATLANTIQUE", 960, 720, 56, GOLD), X(100.1, "LONDRES", 640, 860, 66, WHT, "box"), X(101.8, "LA FRANCE", 1280, 860, 66, WHT, "box")]),
    (102.6, 115.8, "himra.jpg", [C("himra.jpg", CL, 540, 520), X(103.0, "SON IDÉE", CR, 180, 76, YEL), X(104.7, "UNE DRILL VERSION IVOIRE", CR, 310, 50, WHT, "box"),
        X(107.4, "LA DRILL IVOIRE", CR, 450, 86, CI), X(108.7, "PAS UNE COPIE", CR, 590, 64, RED), X(110.6, "UNE VERSION D'ICI", CR, 710, 60, GOLD),
        X(112.7, "EN NOUCHI, L'ARGOT IVOIRIEN", CR, 850, 46, WHT, "box")]),
    (115.8, 135.0, "grid", [X(116.0, "AUTOUR DE LUI :", 960, 120, 56, WHT), X(117.9, "« ÇA NE MARCHERA JAMAIS »", 960, 240, 80, RED),
        X(119.2, "TROP DUR", 420, 390, 58, WHT, "box"), X(119.8, "TROP SOMBRE", 960, 390, 58, WHT, "box"), X(120.3, "TROP LOIN DU PUBLIC", 1500, 390, 52, WHT, "box"),
        X(123.5, "LE PUBLIC IVOIRIEN ÉCOUTE…", 960, 560, 58, YEL), X(126.6, "LA MUSIQUE LOCALE", 960, 670, 54, WHT),
        X(128.2, "COUPÉ-DÉCALÉ", 640, 820, 66, CI), X(129.3, "ZOUGLOU", 1280, 820, 66, CI)]),
    # --- 3. def jam et IDK ---
    (135.0, 150.6, "himra-idk.jpg", [C("def-jam-africa.jpg", CL, 540, 620, 137.8, out=140.6), C("himra-idk.jpg", CL, 540, 520, 140.6), X(135.5, "2021", CR, 190, 110, YEL), X(137.8, "DEF JAM RECORDINGS AFRICA", CR, 330, 48, WHT, "box"),
        X(145.4, "IVOIRE DRILL KING", CR, 490, 66, GOLD), X(147.6, "IDK", CR, 640, 140, YEL), X(149.0, "LE ROI DE LA DRILL IVOIRE", CR, 800, 50, WHT)]),
    (150.6, 158.5, "gazo.jpg", [C("gazo.jpg", CL, 540, 520), X(150.9, "EN FEAT :", CR, 200, 56, WHT), X(151.6, "GAZO", CR, 340, 120, YEL), X(152.3, "LE JUICE", CR, 480, 70, WHT, "box"),
        X(154.6, "L'UN DES PREMIERS", CR, 650, 56, GOLD), X(156.0, "À LUI DONNER DE LA FORCE", CR, 750, 48, WHT)]),
    (158.5, 176.0, "himra-idk-2.jpg", [C("himra-idk-2.jpg", CL, 540, 520), X(159.2, "IDK 2", CR, 220, 130, YEL), X(163.8, "SANS PRESSION", CR, 420, 62, WHT, "box"),
        X(168.2, "YOROBO DRILL ACT", CR, 570, 64, GOLD)]),
    (176.0, 199.3, "grid", [X(176.5, "LA SÉRIE", 960, 170, 64, WHT), X(177.1, "FREESTYLE DRILL IVOIRE", 960, 300, 90, YEL), X(179.5, "DEVIENT UN RENDEZ-VOUS", 960, 450, 60, WHT, "box"),
        X(185.8, "2026", 700, 640, 100, GOLD), X(188.2, "LE 7e ET DERNIER", 1240, 640, 62, WHT)]),
    # --- 4. l'ascension ---
    (199.3, 209.0, "himra-yelams-8-juillet-2023.jpg", [C("himra-yelams-8-juillet-2023.jpg", CL, 540, 500), X(199.5, "UN CONCERT QUI MARQUE", CR, 220, 54, WHT),
        X(203.4, "YELAM'S", CR, 370, 110, YEL), X(204.5, "8 JUILLET 2023", CR, 520, 70, WHT, "box"), X(206.9, "IDK 2 VIENT DE SORTIR", CR, 680, 52, GOLD)]),
    (209.0, 224.0, "himra-jeune-et-riche.jpg", [C("tm-music.jpg", CL, 540, 400, 212.3, out=215.7), C("himra-jeune-et-riche.jpg", CL, 540, 500, 215.7, out=218.8), C("himra-affiche-palais-de-la-culture-27-juillet.jpg", CL, 540, 440, 218.8),
        X(210.4, "IL DEVIENT INDÉPENDANT", CR, 180, 56, WHT, "box"), X(212.3, "DISTRIBUTION : TIEME MUSIC", CR, 300, 52, WHT), X(215.7, "JEUNE ET RICHE", CR, 440, 90, YEL),
        X(218.8, "PALAIS DE LA CULTURE", CR, 600, 60, GOLD), X(219.4, "SAMEDI 27 JUILLET", CR, 710, 52, WHT, "box"), X(221.2, "L'ASCENSION COMMENCE", CR, 860, 62, RED)]),
    (224.0, 252.0, "himra-jeune-et-riche.jpg", [C("himra-jeune-et-riche.jpg", CL, 540, 520, None, out=247.5), C("yode-et-siro.jpg", CL, 540, 600, 247.5), X(224.9, "LA JEUNESSE AMBITIEUSE", CR, 170, 54, WHT, out=230.6),
        X(230.8, "SELON LA PRESSE IVOIRIENNE", CR, 170, 46, WHT, "box"),
        X(232.4, "DISQUE D'OR · DÉCEMBRE", CR, 290, 56, GOLD), X(234.7, "PLATINE · FÉVRIER", CR, 400, 60, (225, 225, 235)),
        X(237.1, "DIAMANT · JUILLET 2025", CR, 510, 60, (200, 240, 255)), E(237.1, "💎", CR + 420, 510, 90), X(240.0, "PRÉSENTÉ AU YARDLAND (PARIS)", CR, 650, 44, WHT, "box"),
        X(247.5, "2e IVOIRIEN APRÈS YODÉ & SIRO", CR, 790, 48, YEL), X(251.2, "À ÊTRE DISQUE DE PLATINE", CR, 890, 46, WHT)]),
    (252.0, 266.3, "himra-jeune-et-riche-deluxe.jpg", [C("himra-jeune-et-riche.jpg", CL, 540, 520, None, out=261.8), C("himra-jeune-et-riche-deluxe.jpg", CL, 540, 520, 261.8),
        X(252.8, "VÊTEMENTS", CR, 180, 58, WHT, "box"), X(253.8, "BANGER", CR, 280, 58, WHT, "box"), X(254.5, "KADO", CR, 380, 58, WHT, "box"),
        X(255.4, "YOROBO DRILL ACT 3", CR, 480, 58, WHT, "box"), X(257.5, "ÇA TOURNE PARTOUT", CR, 630, 62, YEL), X(261.8, "OCTOBRE 2024 : VERSION DELUXE", CR, 790, 46, GOLD)]),
    (266.3, 283.0, "dj-arafat.jpg", [C("dj-arafat.jpg", CL, 540, 640, 270.8, out=276.6), C("tina-glamour-post.jpg", CL, 520, 680, 276.6), X(276.6, "SOURCE : ABIDJANSHOW.COM", CL, 880, 26, WHT, "box"), X(266.6, "DANS YOROBO DRILL ACT 3", CR + 40, 150, 50, WHT, "box"),
        X(270.8, "HOMMAGE À DJ ARAFAT", CR + 40, 290, 70, YEL), X(273.0, "LÉGENDE DU COUPÉ-DÉCALÉ", CR + 40, 420, 52, CI), X(275.0, "DISPARU EN 2019", CR + 40, 540, 54, WHT, "box"),
        X(276.6, "SA MÈRE LUI ÉCRIT", CR + 40, 700, 62, GOLD), X(279.4, "LE MESSAGE FAIT LE TOUR", CR + 40, 820, 48, WHT), X(280.2, "DES RÉSEAUX", CR + 40, 900, 48, WHT)]),
    # --- 5. number one ---
    (283.0, 303.5, "himra-minz-number-one.jpg", [C("himra-minz-number-one.jpg", CL, 540, 520), X(283.1, "MARS 2025", CR, 190, 90, YEL),
        X(286.2, "AVEC LE NIGÉRIAN MINZ", CR, 320, 54, WHT, "box"), X(288.7, "NUMBER ONE", CR, 450, 116, GOLD), X(290.4, "PROJET BIG AKA 4 AKA KAI", CR, 570, 44, WHT, "box"),
        X(294.8, "DEUX MONDES", CR, 680, 60, WHT), X(297.4, "DRILL IVOIRE × AFROBEAT", CR, 780, 50, CI), X(301.0, "ABIDJAN – LAGOS", CR, 890, 64, YEL)]),
    (303.5, 317.4, "minz.jpg", [C("himra-minz-number-one.jpg", CL, 540, 520, None, out=306.6), C("tiakola.jpg", CL, 540, 520, 306.6, out=316.2), C("minz-2.jpg", CL, 540, 520, 316.2),
        X(304.2, "ANECDOTE", CR, 190, 64, WHT, "box"), X(306.6, "À LA BASE : TIAKOLA", CR, 330, 66, YEL), S(310.9, "PAS LE TEMPS", CR, 480, 70),
        X(314.0, "APPEL D'URGENCE", CR, 640, 62, RED), X(316.2, "MINZ", CR, 790, 120, GOLD)]),
    (317.4, 325.0, "grid", [X(317.5, "LE MORCEAU DEVIENT UN HYMNE", 960, 180, 72, YEL), X(319.6, "CÔTE D'IVOIRE", 480, 420, 64, CI), X(321.1, "FRANCE", 960, 420, 64, WHT),
        X(322.4, "BELGIQUE", 1440, 420, 64, WHT), X(323.6, "LA DIASPORA AFRICAINE", 960, 620, 72, GOLD)]),
    # --- 6. les flammes 2025 ---
    (347.6, 353.3, "himra-flammes-2025.jpg", [C("himra-flammes-2025.jpg", CL, 540, 640), X(348.1, "SALUÉ DEPUIS ABIDJAN", CR, 330, 64, YEL),
        X(349.4, "PAR DES PERSONNALITÉS PUBLIQUES", CR, 460, 44, WHT, "box")]),
    (325.0, 347.6, "himra-flammes-2025.jpg", [C("himra-flammes-2025.jpg", CL, 540, 640, None, out=344.4), C("dj-arafat.jpg", CL, 540, 640, 344.4), X(325.8, "MAI 2025", CR, 190, 90, YEL), X(328.3, "CÉRÉMONIE DES FLAMMES", CR, 320, 60, WHT, "box"),
        X(330.5, "1re NOMINATION", CR, 450, 64, GOLD), X(338.6, "CATÉGORIE MUSIQUE AFRICAINE", CR, 570, 44, WHT), S(341.8, "PAS DE TROPHÉE", CR, 700, 66),
        X(344.4, "HOMMAGE À DJ ARAFAT SUR SCÈNE", CR, 840, 44, YEL)]),
    (353.3, 364.0, "grid", [X(353.4, "RETENEZ BIEN CETTE SOIRÉE", 960, 180, 80, YEL), X(355.1, "IL REPART SANS TROPHÉE", 960, 340, 60, WHT, "box"),
        X(357.6, "UN ÉCHEC ?", 960, 480, 96, RED), X(358.4, "LA SCÈNE POUR SE FAIRE CONNAÎTRE", 960, 640, 54, GOLD), X(361.1, "UN AN PLUS TARD… IL REVIENT", 960, 800, 62, YEL)]),
    (364.0, 392.2, "grid", [X(366.6, "SES STREAMS · SA NOTORIÉTÉ", 960, 130, 54, WHT, "box"), X(371.4, "JUILLET 2025", 960, 230, 72, YEL),
        C("affiche-yardland-2025.jpg", 420, 520, 280, 373.0), X(373.0, "YARDLAND · PARIS", 420, 750, 40, WHT, "box"),
        C("himra-affiche-les-ardentes-05-07-2025.jpg", 960, 520, 280, 377.1), X(377.1, "LES ARDENTES · BELGIQUE", 960, 750, 36, WHT, "box"), X(379.4, "IL Y RENCONTRE NINHO", 960, 830, 36, GOLD),
        C("himra-affiche-quai-54-06-07-2025.jpg", 1500, 520, 280, 384.2), X(384.2, "QUAI 54", 1500, 750, 40, WHT, "box"), X(386.5, "UN WEEK-END INCROYABLE", 960, 960, 64, YEL, out=389.6), X(389.6, "PROJET BIG AKA 4 AKA KAI", 960, 960, 56, GOLD, "box")]),
    # --- 7. dashiba kumbachiba ---
    (392.2, 405.5, "himra-dashiba-kumbachiba.jpg", [C("himra-dashiba-kumbachiba.jpg", CL, 540, 520), X(393.4, "22 AOÛT", CR, 220, 96, YEL),
        X(398.9, "DACHIBA KOUMGBA TCHAIBA", CR, 380, 70, GOLD), X(403.0, "13 TITRES", CR, 530, 84, WHT, "box")]),
    (405.5, 439.0, "himra-dashiba-kumbachiba.jpg", [C("himra-dashiba-kumbachiba.jpg", CL, 540, 520, None, out=410.0), C("gazo.jpg", CL, 540, 500, 410.0, out=412.2), C("sheff-g.jpg", CL, 540, 500, 412.2, out=415.0), C("himra-dashiba-kumbachiba.jpg", CL, 540, 520, 415.0), X(407.9, "SA GLOW", CR, 170, 54, WHT, "box"),
        X(410.0, "TAPÉ CRÉÉ FEAT GAZO", CR, 270, 52, WHT, "box"), X(412.2, "225 BROOKLYN FEAT SHEFF G", CR, 370, 48, WHT, "box"), X(415.0, "LE QUARTIER 2 FOIS", CR, 470, 52, WHT, "box"),
        X(427.2, "CHAQUE SON DÉPASSE", CR, 620, 56, YEL), X(428.6, "LE MILLION DE STREAMS", CR, 710, 56, YEL), X(432.9, "LE PLUS STREAMÉ : TAPÉ CRÉÉ", CR, 860, 46, GOLD)]),
    (439.0, 465.5, "himra-dashiba-kumbachiba-dalshim.jpg", [C("himra-dashiba-kumbachiba-dalshim.jpg", CL, 540, 520, None, out=452.2), C("la-rafleuse.jpg", CL, 540, 640, 452.2, out=454.3), C("aya-nakamura.jpg", CL, 540, 500, 454.3, out=457.0), C("himra-dashiba-kumbachiba-dalshim.jpg", CL, 540, 520, 457.0), X(441.0, "LA RÉÉDITION", CR, 170, 60, WHT, "box"),
        X(445.0, "DACHIBA KOUMGBA TCHAIBA DALSHIM", CR, 290, 46, GOLD), X(448.2, "14 NOVEMBRE", CR, 400, 66, YEL), X(452.2, "RASTA FEAT LA RAFLEUSE", CR, 520, 46, WHT, "box"),
        X(454.3, "SÉCURITÉ FEAT AYA NAKAMURA", CR, 620, 42, WHT, "box"), Nn(462.2, 463.2, 100, CR, 780, 120, GOLD, " MILLIONS"), X(463.0, "DE STREAMS SUR SPOTIFY", CR, 900, 50, WHT)]),
    (465.5, 474.0, "himra-affiche-cabaret-sauvage-01-10-2025.jpg", [X(466.2, "1er OCTOBRE", 960, 100, 80, YEL), X(468.6, "CABARET SAUVAGE", 960, 210, 70, WHT, "box"),
        C("himra-affiche-cabaret-sauvage-01-10-2025.jpg", 960, 570, 960, 468.6), X(471.4, "COMPLET EN MOINS D'UNE SEMAINE", 960, 950, 56, GOLD)]),
    # --- 8. le zénith ---
    (474.0, 500.75, "himra-affiche-zenith-28-01-2026.jpg", [C("himra-affiche-zenith-28-01-2026.jpg", CL, 540, 480), X(475.8, "IL ANNONCE", CR, 160, 50, WHT),
        X(476.7, "LE ZÉNITH DE PARIS", CR, 260, 72, YEL), X(482.0, "28 JANVIER 2026", CR, 380, 64, WHT, "box"), X(490.8, "1er RAPPEUR IVOIRIEN AU ZÉNITH", CR, 500, 44, GOLD),
        X(493.8, "INVITÉS :", CR, 600, 44, WHT),
        C("ninho.jpg", CR - 330, 720, 180, 494.6), X(494.6, "NINHO", CR - 330, 830, 30, YEL), C("gazo.jpg", CR - 110, 720, 140, 495.2), X(495.2, "GAZO", CR - 110, 830, 30, YEL),
        C("la-fouine.jpg", CR + 110, 720, 140, 495.7), X(495.7, "LA FOUINE", CR + 110, 830, 30, YEL), C("la-rafleuse.jpg", CR + 330, 720, 180, 496.4), X(496.4, "LA RAFLEUSE", CR + 330, 830, 30, YEL),
        X(499.0, "C'ÉTAIT LE FEU", CR, 960, 72, RED), E(499.0, "🔥", CR + 340, 960, 90)]),
    (500.75, 520.0, "la-fouine.jpg", [C("la-fouine.jpg", CL, 540, 520, None, out=513.8), C("capitale-du-crime-radio-vol-2.jpg", CL, 540, 520, 513.8), X(501.6, "LA FOUINE", CR, 190, 96, YEL), X(502.6, "LUI A FAIT DÉCOUVRIR", CR, 310, 50, WHT),
        X(503.6, "LE RAP FRANÇAIS", CR, 400, 56, WHT), X(505.5, "GAMIN, À ABIDJAN", CR, 510, 50, WHT, "box"), X(508.1, "SUR SCÈNE AVEC SON IDOLE", CR, 640, 54, GOLD),
        X(513.8, "DISQUE D'OR HONORIFIQUE", CR, 780, 54, YEL), X(517.0, "CAPITALE DU CRIME RADIO VOL. 2", CR, 890, 40, WHT, "box")]),
    # --- 9. single d'or ---
    (520.0, 539.5, "himra-minz-number-one.jpg", [C("himra-minz-number-one.jpg", CL, 540, 500, None, out=527.4), C("himra-number-one-certif-or-snep.jpg", CL, 540, 520, 527.4), X(522.9, "2 SEMAINES APRÈS", CR, 150, 48, WHT, "box"),
        X(524.2, "9 FÉVRIER 2026", CR, 260, 70, YEL), X(527.4, "SINGLE D'OR", CR, 390, 104, GOLD), X(529.0, "SNEP · FRANCE", CR, 500, 44, WHT, "box"),
        Nn(530.9, 531.8, 15, CR, 620, 84, YEL, " MILLIONS"), X(531.8, "D'ÉQUIVALENTS STREAMS", CR, 710, 46, WHT),
        Nn(535.0, 535.4, 22, CR, 830, 60, GRN, " M SUR SPOTIFY"), Nn(537.4, 537.9, 37, CR, 940, 60, RED, " M VUES YOUTUBE")]),
    (539.5, 551.7, "grid", [X(541.6, "AVANT LE RAMADAN", 960, 300, 70, WHT, "box"), X(543.5, "IL ANNONCE UN NOUVEAU PROJET", 960, 470, 68, YEL), E(543.5, "💿", 960, 680, 140)]),
    # --- 10. la première flamme ---
    (551.7, 578.85, "himra-flammes-trophees.jpg", [C("himra.jpg", CL, 540, 500, None, out=561.8), C("himra-flammes-trophees.jpg", CL, 540, 480, 561.8, out=571.0), C("himra-flammes-trophees.jpg", CL, 540, 480, 573.0),
        X(552.6, "23 AVRIL 2026", CR, 160, 80, YEL), X(555.6, "RETOUR AUX FLAMMES", CR, 280, 58, WHT, "box"), X(558.7, "UN AN APRÈS", CR, 380, 50, WHT),
        X(561.8, "HIMRA & MINZ GAGNENT", CR, 500, 62, GOLD), X(564.5, "FACE À :", CR, 610, 44, WHT), X(568.0, "ASAKE & TIAKOLA", CR, 700, 46, WHT, "box"), C("fally-ipupa.jpg", CL, 540, 440, 571.0, out=573.0),
        X(571.0, "FALLY IPUPA", CR, 800, 50, WHT, "box"), X(573.0, "1er ARTISTE AFRICAIN", CR, 920, 50, YEL), X(573.6, "À GAGNER CE TROPHÉE", CR, 1000, 44, YEL)]),
    (578.85, 593.0, "grid", [X(579.4, "SOUVENEZ-VOUS", 960, 150, 70, WHT, "box"), X(581.0, "REPARTI SANS RIEN EN 2025", 960, 280, 56, RED),
        X(583.7, "UN AN PLUS TARD", 960, 410, 66, YEL), X(584.5, "IL BAT FALLY IPUPA", 960, 540, 76, WHT), X(585.6, "ET ASAKE", 960, 650, 76, WHT), C("fally-ipupa.jpg", 250, 600, 280, 584.5), C("asake.jpg", 1670, 600, 300, 585.6),
        X(587.0, "SUR LA MÊME SCÈNE", 960, 760, 54, GOLD), X(589.0, "LA DIFFÉRENCE ENTRE UN TUBE ET UNE CARRIÈRE", 960, 900, 46, YEL)]),
    # --- 11. sorry i'm bad ---
    (593.0, 605.0, "himra-sorry-im-bad.jpg", [C("himra-sorry-im-bad.jpg", 400, 540, 480),
        V("himra-epic-records-promo-16x9.mp4", 593.0, 980, 540, 430, ss=36.0, credit="SOURCE : EPIC RECORDS", gain=0.0, crop=VCROP, ar=VAR),
        X(595.2, "29 MAI 2026", 1560, 230, 72, YEL), X(597.7, "SORRY I'M BAD", 1560, 360, 70, GOLD), X(599.3, "LA DRILL IVOIRE", 1560, 500, 54, CI),
        X(600.9, "UN PHÉNOMÈNE", 1560, 600, 60, WHT, "box"), X(602.1, "ARTISTE FRANCOPHONE", 1560, 740, 48, WHT), X(603.4, "À PART ENTIÈRE", 1560, 840, 58, YEL)]),
    # --- 12. ebimpé ---
    (605.0, 623.0, "stade-ebimpe-exterieur.jpg", [C("stade-ebimpe-exterieur.jpg", 560, 520, 760, None, out=620.6), X(605.3, "IL RESTE UNE MARCHE", CR + 60, 160, 54, WHT, "box"),
        X(610.0, "LE STADE OLYMPIQUE", CR + 60, 280, 56, YEL), X(612.0, "ALASSANE OUATTARA", CR + 60, 370, 56, YEL), X(613.6, "D'EBIMPÉ", CR + 60, 480, 96, GOLD),
        X(616.5, "2e PLUS GRAND D'AFRIQUE DE L'OUEST", CR + 60, 610, 34, WHT), X(618.9, "LE PLUS GRAND DE CÔTE D'IVOIRE", CR + 60, 700, 38, CI),
        C("stade-ebimpe-interieur.jpg", 560, 520, 800, 620.6), Nn(620.6, 621.5, 60000, CR + 60, 830, 110, GOLD), X(621.6, "PLACES ASSISES", CR + 60, 940, 46, WHT, "box")]),
    (623.0, 638.5, "himra-affiche-ebimpe-26-dec-2026.jpg", [C("stade-felix-houphouet-boigny.jpg", CL, 540, 640, None, out=625.6), C("himra-affiche-ebimpe-26-dec-2026.jpg", CL, 540, 480, 625.6), X(623.3, "DIDI B A FAIT LA FÉLICIA", CR, 170, 50, WHT, "box"),
        X(625.6, "HIMRA VOIT PLUS GRAND", CR, 290, 62, YEL), X(629.0, "PLUSIEURS REPORTS", CR, 420, 58, RED), X(631.6, "DÉCEMBRE 2025", CR - 210, 530, 46, WHT, "box"),
        X(632.7, "MAI 2026", CR + 220, 530, 46, WHT, "box"), S(633.2, "REPORTÉ", CR, 620, 56), X(635.4, "SAMEDI 26 DÉCEMBRE", CR, 750, 68, GOLD), X(637.0, "14H", CR, 880, 100, YEL)]),
    (638.5, 653.3, "grid", [X(638.8, "SORRY I'M BAD", 960, 80, 70, GOLD), X(642.9, "17 TITRES", 960, 170, 52, WHT, "box"),
        C("elgrande-toto.jpg", 240, 380, 220, 645.0), X(645.0, "EL GRANDE TOTO", 240, 540, 32, WHT), C("la-fouine.jpg", 600, 380, 220, 646.2), X(646.2, "LA FOUINE", 600, 540, 32, WHT),
        C("gazo.jpg", 960, 380, 220, 646.9), X(646.9, "GAZO", 960, 540, 32, WHT), C("leto.jpg", 1320, 380, 220, 647.7), X(647.7, "LETO", 1320, 540, 32, WHT),
        C("babydaiz.jpg", 1680, 380, 220, 648.4), X(648.4, "BABY DAIZ", 1680, 540, 32, WHT),
        C("zlatan.jpg", 600, 760, 220, 649.6), X(649.6, "ZLATAN", 600, 920, 32, WHT), C("enfant-noir.jpg", 960, 760, 220, 650.6), X(650.6, "ENFANT NOIR", 960, 920, 32, WHT),
        C("m24.jpg", 1320, 760, 220, 652.2), X(652.2, "M24", 1320, 920, 32, WHT)]),
    (653.3, 659.5, "grid", [X(653.6, "EN TERMES DE DÉMARRAGE", 960, 300, 62, WHT, "box"), X(656.2, "POUR UN ARTISTE AFRICAIN", 960, 450, 66, YEL), X(657.9, "UN EXPLOIT", 960, 640, 130, GOLD)]),
    (659.5, 667.5, "booba-blanco-nemesis.jpg", [C("booba-blanco-nemesis.jpg", CL, 540, 500), X(659.8, "LE MÊME JOUR…", CR, 250, 64, WHT, "box"), X(660.3, "BOOBA", CR, 400, 116, YEL),
        X(662.4, "BLANCO NEMESIS", CR, 560, 74, GOLD)]),
    (667.5, 686.5, "himra-affiche-combat-choc-des-titans-05-12-2026.jpg", [C("himra-affiche-combat-choc-des-titans-05-12-2026.jpg", CL, 520, 460, 674.9),
        X(674.9, "CHOC DES TITANS · 05/12/2026", CL, 880, 30, WHT, "box"),
        X(668.9, "LA PROMO", CR, 130, 84, YEL), X(670.8, "PAS COMME LES AUTRES", CR, 250, 54, WHT, "box"), X(674.9, "EN OCTOBRE", CR, 370, 62, GOLD),
        X(675.8, "IL INTERPELLE", CR, 470, 52, WHT), X(676.6, "LE MINISTÈRE DES SPORTS", CR, 550, 46, WHT), X(678.3, "ET LA FÉDÉRATION DE BOXE", CR, 630, 46, WHT),
        X(679.8, "POUR UN COMBAT", CR, 750, 78, RED), E(679.8, "🥊", CR + 340, 750, 90), X(683.1, "UN ÉVÉNEMENT NATIONAL", CR, 890, 62, CI)]),
    (686.5, 705.0, "stade-felix-houphouet-boigny.jpg", [X(686.7, "ET LA DATE…", 960, 110, 56, WHT, "box"),
        X(687.0, "24-25 DÉC.", 400, 270, 64, YEL), X(688.5, "FALLY IPUPA", 400, 390, 56, WHT, "box"), X(690.6, "STADE FÉLIX HOUPHOUËT-BOIGNY", 400, 490, 30, WHT),
        X(692.6, "26 DÉC.", 960, 270, 64, GOLD), X(693.3, "HIMRA", 960, 390, 64, WHT, "box"), X(693.8, "EBIMPÉ", 960, 490, 46, CI),
        X(695.6, "27-28 DÉC.", 1520, 270, 64, YEL), X(696.8, "UN FESTIVAL", 1520, 390, 56, WHT, "box"),
        X(698.6, "3 SOIRS DE STADE À ABIDJAN", 960, 680, 64, YEL), X(700.8, "POUR NOËL", 960, 800, 74, RED), E(700.8, "🎄", 1290, 800, 90),
        X(701.8, "FALLY, BATTU AUX FLAMMES QUELQUES MOIS PLUS TÔT", 960, 950, 36, GOLD)]),
    # --- 13. mon avis ---
    (705.0, 721.8, "himra.jpg", [C("himra.jpg", CL, 540, 520), X(705.5, "MON AVIS", CR, 150, 90, YEL), X(706.4, "LES REPORTS LE MONTRENT", CR, 270, 46, WHT),
        X(707.7, "REMPLIR 60 000 PLACES", CR, 380, 58, GOLD), X(709.3, "PAS UNE FORMALITÉ", CR, 490, 62, RED), X(711.5, "IL MAINTIENT LE PROJET", CR, 620, 54, WHT, "box"),
        X(714.2, "PAS DE SALLE PLUS PETITE", CR, 730, 48, WHT), X(716.6, "SA CONFIANCE", CR, 860, 72, GOLD), X(719.5, "IL L'A MÉRITÉE", CR, 970, 56, YEL)]),
    (721.8, 744.0, "grid", [X(722.4, "FAISONS LE COMPTE", 960, 90, 64, YEL, "box"),
        X(723.9, "UN GAMIN DE COCODY", 520, 250, 46, WHT), X(727.8, "UN SON QUI « NE MARCHERAIT JAMAIS »", 520, 370, 34, RED),
        X(731.0, "DISQUE DE PLATINE", 520, 490, 46, (225, 225, 235)), X(733.2, "DISQUE DE DIAMANT", 520, 610, 46, (200, 240, 255)), X(734.6, "UN 2e DIAMANT", 520, 730, 46, (200, 240, 255)),
        X(736.5, "1er SINGLE D'OR EN FRANCE", 1400, 250, 46, GOLD), X(738.3, "1re FLAMME AFRICAINE DE L'HISTOIRE", 1400, 370, 38, GOLD),
        X(740.6, "LE ZÉNITH DE PARIS", 1400, 490, 46, WHT), X(742.2, "LE PLUS GRAND STADE DU PAYS", 1400, 610, 46, YEL), E(742.2, "🏟️", 960, 900, 130)]),
    (744.0, 756.0, "himra.jpg", [C("himra.jpg", CL, 540, 520), X(744.2, "QUOI QU'IL SE PASSE LE 26", CR, 190, 50, WHT, "box"), X(747.0, "IL A DÉJÀ CHANGÉ", CR, 320, 64, YEL),
        X(748.1, "LE RAP IVOIRE", CR, 450, 92, CI), X(749.7, "SA PROPRE MUSIQUE", CR, 600, 56, WHT), X(751.8, "SANS COPIER PERSONNE", CR, 700, 56, WHT),
        X(753.8, "ABIDJAN", CR - 200, 850, 72, GOLD), X(754.9, "PARIS", CR + 220, 850, 72, GOLD)]),
    (756.0, 783.3, "stade-ebimpe-interieur.jpg", [X(757.4, "JE NE SERAI PAS LÀ-BAS", 960, 140, 60, WHT, "box"), X(761.9, "GROSSE FORCE À LUI", 960, 290, 86, YEL), E(761.9, "💪", 1470, 290, 100),
        X(766.5, "C'EST LE RAP IVOIRE, CARRÉMENT", 960, 430, 56, CI), X(770.0, "UN RAPPEUR DANS UN GROS STADE ?", 960, 560, 54, WHT),
        X(774.9, "LES TICKETS PARTENT", 960, 700, 62, GOLD), X(777.6, "COMME DES PETITS PAINS", 960, 800, 62, GOLD), X(780.8, "GRANDIOSE", 960, 950, 110, RED)]),
    (783.3, 795.2, "grid", [X(784.2, "MOI, JE SERAI À PARIS", 960, 240, 60, WHT, "box"), X(786.8, "UNE RETRANSMISSION EN LIVE ?", 960, 410, 70, YEL), E(786.8, "📺", 1540, 410, 90),
        X(790.8, "ON A HÂTE", 960, 590, 96, GOLD), X(792.9, "ÇA VA ÊTRE DU LOURD", 960, 760, 72, RED)]),
    (795.2, END + 1, "end", []),
]
SCENES.sort(key=lambda s: s[0])
CHAPTERS = [  # (source time, top, bottom)
    (0.0, "INTRO", ""), (31.2, "CHAPITRE 1", "LES DÉBUTS"), (84.0, "CHAPITRE 2", "LA DRILL IVOIRE"), (135.0, "CHAPITRE 3", "DEF JAM ET IDK"),
    (199.3, "CHAPITRE 4", "L'ASCENSION"), (283.0, "CHAPITRE 5", "NUMBER ONE"), (325.0, "CHAPITRE 6", "LES FLAMMES 2025"), (392.2, "CHAPITRE 7", "DACHIBA KOUMGBA TCHAIBA"),
    (474.0, "CHAPITRE 8", "LE ZÉNITH"), (520.0, "CHAPITRE 9", "SINGLE D'OR"), (551.7, "CHAPITRE 10", "LA PREMIÈRE FLAMME"), (593.0, "CHAPITRE 11", "SORRY I'M BAD"),
    (605.0, "CHAPITRE 12", "EBIMPÉ"), (705.0, "CHAPITRE 13", "MON AVIS")]
HOOK = (R(16.0), R(18.6))
hook_img = block("COMMENT HIMRA", "EN EST ARRIVÉ LÀ", 1300, 640)
chap_img = {c[0]: block(c[1], c[2], 1300, 520) for c in CHAPTERS if c[2]}
CHAP_SHOW = 1.7
SC = [(R(a), R(b), bgs, els) for a, b, bgs, els in SCENES]
logo = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 130)
END_LOGO = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 520)
end_img = block("LE BIG", "VASS", 900, 420)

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
            if c[2] not in lab_cache: lab_cache[c[2]] = kbox(c[2], 30)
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
SILENT = {"himra-yelams-08-07-2023-16x9.mp4", "himra-flammes-2025-prestation-16x9.mp4"}   # screen recordings sent without sound
for o0, d, clip, ss, _at in INS_OUT:
    if clip in SILENT: place(crowd[int(0.3 * SR):int((0.3 + d) * SR)] * np.linspace(1, 0.2, int(d * SR))[:len(crowd[int(0.3 * SR):int((0.3 + d) * SR)])], o0, 0.3)
    else: place(clip_audio(clip, ss, d), o0, 1.0)
    place(whooshes[0][0], o0 - whooshes[0][1], 0.25)
for c in CHAPTERS:
    if c[2]: place(hit, R(c[0]), 0.45)
for b_ in BURN_AT: place(burn_a, b_ - BURN_PEAK, 0.45)
place(hit, HOOK[0], 0.5); place(riser, HOOK[0] - 2.95, 0.4); place(riser, R(8.1) - 2.95, 0.35); place(hit, R(8.7), 0.4)        # 60 000 places
place(riser, R(613.6) - 2.95, 0.45); place(hit, R(613.6), 0.45); place(hit, R(527.4), 0.4); place(hit, R(357.6), 0.35)       # Ebimpé, single d'or, « un échec ? »
place(crowd[int(0.3 * SR):], R(499.0) - 0.2, 0.22); place(crowd[int(0.3 * SR):], R(561.8) - 0.2, 0.25)                         # Zénith, victoire aux Flammes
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
        s = int(R(c[0])); nm = (c[2] or c[1]).lower()
        for a_, b_ in (("def jam", "Def Jam"), ("idk", "IDK"), ("number one", "Number One"), ("flammes", "Flammes"), ("dachiba koumgba tchaiba", "Dachiba Koumgba Tchaiba"),
                       ("zénith", "Zénith"), ("sorry i'm bad", "Sorry I'm Bad"), ("ebimpé", "Ebimpé")): nm = nm.replace(a_, b_)
        nm = nm[0].upper() + nm[1:]
        f.write(f"{s // 60}:{s % 60:02d} {nm}\n")
print("done", OUT, flush=True)
