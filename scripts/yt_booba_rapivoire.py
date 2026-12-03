"""YouTube 16:9 video from a voice-over, no face-cam (« Booba et le rap ivoire : de Didi B à Himra », version YouTube 16:9).
Style taken from the explainer he asked to study: photos and covers shown as glowing CARDS over a blurred copy of
themselves, keywords only on screen (no full subtitles), counters on numbers, 3D chapter titles, white flash on cuts,
his burn transition on chapter changes, logo pulsing with his voice, end card. Gentle silence cut for long-form.
usage: yt_booba_rapivoire.py WORK OUT.mp4    (WORK holds src.mp3, words.json and img/*.jpg)"""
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
keep[int(833.5 / 0.02):] = True                       # sign-off kept whole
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
INS = [(160.10, 33.3, "didib-nci-show-buzz-signature-92i.mp4", 4.9),  # Didi B raconte sa signature (NCI, Show Buzz)
       (420.30, 27.9, "booba-cko-didib-himra-9x16.mp4", 14.9),          # Booba's version, CKO
       (500.85, 15.6, "booba-cko-didib-himra-9x16.mp4", 76.2),          # « ça m'amuse de le voir être taquiné »
       (549.05, 26.0, "himra-cko-la-fouine-reaction-9x16.mp4", 3.9),    # Himra: « j'étais… La Fouine » (CKO band only)
       (681.90, 13.8, "himra-face-au-sal-booba-tes-fort.mp4", 0.0),     # Himra, Face au Sal
       (681.91, 19.7, "himra-radio-booba-seul-a-mavoir-poste-9x16.mp4", 0.2),  # Himra, Nostafoot
       (732.35, 31.6, "duc-de-babi-booba-himra-9x16.mp4", 38.3)]        # Le Duc de Babi
VERT = lambda w, h: w / h
INS_LOOK = {  # background, label, credit, quotes (clip seconds, « | » = line break), crop, aspect
    160.10: ("didi-b.jpg", "DIDI B RACONTE SA SIGNATURE", "SOURCE : NCI · SHOW BUZZ",
             [(3.9, 12.0, "« LA VIEILLE MÈRE|JULIETTE FIEVET M'APPELLE »"), (12.0, 33.3, "LE LABEL DE BOOBA|VEUT LE SIGNER")], None, 858 / 480),
    420.30: ("duo.jpg", "BOOBA SUR DIDI B", "SOURCE : CKO (VIA TIKTOK)",
             [(0.5, 6.6, "« UN EGO|C'EST DU JAMAIS VU »"), (6.6, 15.5, "« IL ÉCOUTE RIEN »|« IL FAIT TOUT L'INVERSE »"),
              (15.5, 24.6, "« IL COLLABORE|AVEC DES DADJU »"), (24.6, 27.9, "« LE FRÈRE DE L'AUTRE|QUI INSULTE MES ENFANTS »")], None, VERT(480, 854)),
    500.85: ("duo.jpg", "BOOBA SUR HIMRA VS DIDI B", "SOURCE : CKO (VIA TIKTOK)",
             [(0.3, 7.8, "« CONNAISSANT DIDI|ET SON EGO… »"), (7.8, 15.6, "« ÇA M'AMUSE DE LE VOIR|ÊTRE TAQUINÉ »")], None, VERT(480, 854)),
    549.05: ("la-fouine.jpg", "HIMRA CHEZ CKO", "SOURCE : CKO (VIA RAP IVOIRE 360)",
             [(0.2, 3.5, "« QUAND J'AI COMMENCÉ… »"), (3.5, 8.4, "« J'ÉTAIS… LA FOUINE »"), (8.4, 14.6, "« QUAND J'ÉCOUTE LA FOUINE, JE PARTAIS »"),
              (19.4, 26.0, "« À MINUIT, DIRECT, JE BOUGE »")], "crop=480:270:0:516", 16 / 9),
    681.90: ("himra.jpg", "HIMRA · FACE AU SAL", "SOURCE : FACE AU SAL",
             [(0.2, 4.6, "« SI BOOBA ME DIT|« T'ES FORT » »"), (4.6, 9.0, "« ÇA ANNULE TOUT »"), (9.0, 13.8, "« TOUT LE MONDE CONNAÎT|LA CARRIÈRE DE BOOBA »")],
             "crop=486:800:328:0", VERT(486, 800)),
    681.91: ("himra.jpg", "HIMRA À LA RADIO", "SOURCE : NOSTAFOOT",
             [(0.2, 5.6, "« J'AI APPROCHÉ BEAUCOUP|DE RAPPEURS FRANÇAIS »"), (5.6, 10.2, "« MÊME DES IDOLES À MOI »"),
              (10.2, 17.0, "« BOOBA EST LE SEUL|À M'AVOIR POSTÉ »"), (17.0, 19.7, "« S'IL TE POSTE,|C'EST UNE FORCE »")], None, VERT(384, 848)),
    732.35: ("bestpunch.jpg", "LE DUC DE BABI · FAN DE BOOBA", "SOURCE : TIKTOK LE DUC DE BABI",
             [(0.5, 4.0, "« C'EST PAS BOOBA|QUI EST VENU VERS HIMRA »"), (4.0, 13.0, "« C'EST VOUS QUI AVEZ|ENVOYÉ SES VIDÉOS À BOOBA »"),
              (13.0, 24.0, "« POUR QU'IL SIGNE HIMRA|ET CLASHE DIDI B »"), (24.0, 31.6, "« IL A DONNÉ DE LA FORCE,|C'EST TOUT »")], None, VERT(576, 1024)),
}
def R(t): return R0(t) + sum(d for at, d, *_ in INS if t >= at)
INS_OUT = [(R0(at) + sum(d2 for at2, d2, *_ in INS if at2 < at), d, clip, ss, at) for at, d, clip, ss in INS]
DUR = sum(b - a for a, b in segs) + sum(x[1] for x in INS); N = int(DUR * FPS)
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
    # --- intro ---
    (0.0, 10.0, "grid", [C("duo.jpg", CL, 540, 560), X(0.5, "2021", CR, 200, 120, YEL), X(1.4, "BOOBA DÉBARQUE EN AFRIQUE", CR, 340, 50, WHT, "box"),
        X(4.2, "OUVRIR UN LABEL", CR, 480, 60, WHT), X(5.6, "SIGNER LES MEILLEURS", CR, 590, 60, WHT), X(8.3, "LE PARRAIN DU RAP AFRICAIN", CR, 740, 58, GOLD)]),
    (10.0, 22.2, "paper_red", [X(10.1, "5 ANS PLUS TARD : LA GUERRE", 960, 95, 62, RED),
        C("didi-b.jpg", 560, 500, 440, 13.9), X(13.9, "DIDI B", 560, 830, 60, WHT, "box"), X(14.8, "SON ANCIEN PROTÉGÉ", 560, 930, 40, YEL), S(15.6, "EN JUSTICE", 560, 520, 70),
        C("himra.jpg", 1360, 500, 460, 16.7), X(16.7, "HIMRA", 1360, 830, 60, WHT, "box"), X(17.6, "« LE NOUVEAU BOSS »", 1360, 930, 40, YEL), S(20.3, "FEAT REFUSÉ", 1360, 520, 64)]),
    (22.2, 30.7, "grid", [X(22.3, "QU'EST-CE QUI S'EST PASSÉ ?", 960, 250, 70, WHT), X(24.0, "DE SAUVEUR…", 960, 420, 90, GRN), X(25.9, "…À ENNEMI PUBLIC ?", 960, 570, 96, RED)]),
    (30.7, 36.95, "grid", [X(30.8, "LE BIG VASS", 960, 380, 130, YEL), X(32.8, "JE VOUS RACONTE TOUT", 960, 560, 60, WHT),
        X(34.5, "LIKE · COMMENTE · PARTAGE", 960, 700, 50, WHT, "box"), E(34.5, "👍", 1400, 700, 90)]),
    # --- 1. le Duc en 2021 ---
    (36.95, 48.3, "booba-2.jpg", [C("booba-2.jpg", CL, 540, 600), X(41.4, "LE PLUS PUISSANT", CR, 240, 70, YEL), X(42.8, "LE PLUS INFLUENT", CR, 360, 70, YEL),
        X(44.6, "FRANCO-SÉNÉGALAIS", CR, 500, 54, WHT, "box"), X(45.9, "NÉ À BOULOGNE", CR, 610, 54, WHT, "box"), X(47.2, "SURTOUT UN PATRON", CR, 770, 72, GOLD)]),
    (48.3, 63.0, "grid", [X(48.5, "DEPUIS LA FIN DES ANNÉES 90", 960, 100, 50, WHT, "box"), X(50.6, "LE 92i", 960, 210, 96, YEL),
        C("kaaris.jpg", 210, 540, 260, 57.0), X(57.0, "KAARIS", 210, 740, 44, WHT, "box"), C("damso.jpg", 510, 540, 260, 57.8), X(57.8, "DAMSO", 510, 740, 44, WHT, "box"),
        C("shay.jpg", 810, 540, 260, 58.9), X(58.9, "SHAY", 810, 740, 44, WHT, "box"), C("sdm.jpg", 1110, 540, 260, 59.6), X(59.6, "SDM", 1110, 740, 44, WHT, "box"),
        C("benash.jpg", 1410, 540, 260, 60.6), X(60.6, "BENASH", 1410, 740, 44, WHT, "box"), C("siboy.jpg", 1710, 540, 260, 61.8), X(61.8, "SIBOY", 1710, 740, 44, WHT, "box")]),
    (63.0, 86.0, "damso.jpg", [C("damso.jpg", CL, 540, 520, None, out=73.4), C("damso-ipseite.jpg", CL, 540, 520, 73.5), X(63.2, "QUAND BOOBA SIGNE…", CR, 220, 60, WHT), X(65.8, "ÇA EXPLOSE", CR, 340, 90, RED),
        P(65.8, "3d/lightning-gold.png", CR + 380, 330, 140), X(71.4, "DAMSO", CR, 480, 80, WHT, "box"), X(73.5, "UN DES ALBUMS LES PLUS VENDUS", CR, 600, 42, WHT),
        X(79.0, "DOUBLE DIAMANT", CR, 740, 84, (200, 240, 255)), E(79.0, "💎", CR + 400, 740, 100), X(81.0, "IL DONNE DE LA FORCE", CR, 880, 54, YEL, "box")]),
    (86.0, 92.0, "grid", [C("oklm-radio.jpg", CL, 540, 480, 87.9), X(86.0, "SON MÉDIA", CR, 420, 64, WHT), X(87.9, "OKLM RADIO", CR, 580, 110, YEL)]),
    (92.0, 106.1, "kaaris.jpg", [C("kaaris.jpg", CL, 540, 520), X(93.2, "LA CÔTE D'IVOIRE ?", CR, 220, 64, WHT), X(94.5, "IL CONNAÎT DÉJÀ", CR, 330, 60, YEL),
        X(96.4, "KAARIS", CR, 470, 90, WHT, "box"), X(98.3, "LA BAGARRE D'ORLY", CR, 610, 58, RED), X(100.6, "NÉ EN CÔTE D'IVOIRE", CR, 730, 56, CI),
        X(104.4, "AMOUR ET GUERRE", CR, 870, 72, GOLD)]),
    # --- 2. 92i Africa ---
    (106.1, 123.0, "grid", [V("didib-stade-fhb-concert-16x9.mp4", None, 960, 540, 1920, ss=5.0, mode="bg", gain=0.06),
        X(108.2, "LE RAP IVOIRE", 960, 150, 100, YEL), X(110.0, "PLUS UNE PETITE SCÈNE LOCALE", 960, 280, 52, WHT),
        X(112.9, "SALLES PLEINES", 560, 450, 60, WHT, "box"), X(114.3, "TOURNÉES EN AFRIQUE", 1360, 450, 56, WHT, "box"),
        X(115.8, "DES MILLIONS DE VUES", 560, 580, 56, WHT, "box"), X(117.3, "ÇA S'EXPORTE", 1360, 580, 60, WHT, "box"),
        X(118.5, "LES MAJORS REGARDENT ABIDJAN", 960, 760, 56, GOLD), X(122.2, "BOOBA AUSSI", 960, 900, 84, RED)]),
    (123.0, 137.6, "paper_blue", [X(123.2, "2021", 960, 140, 110, YEL), X(124.8, "BOOBA × UNIVERSAL MUSIC AFRICA", 960, 280, 56, WHT), P(124.8, "logos/universal-music-africa.png", 300, 470, 380), C("92i-africa.jpg", 1620, 470, 300, 128.2),
        X(128.2, "92i AFRICA", 960, 450, 150, GOLD), X(131.6, "SIGNER · DÉVELOPPER", 960, 620, 62, WHT, "box"),
        X(135.9, "LE SIÈGE : PAS À PARIS…", 960, 780, 56, WHT), X(136.9, "À ABIDJAN", 960, 900, 90, YEL)]),
    (137.6, 151.3, "didi-b.jpg", [C("dopeboy.jpg", CL, 520, 440, 140.5, out=146.2), X(140.5, "DOPEBOY", CL, 820, 56, WHT, "box", out=146.2), C("didi-b.jpg", CL, 540, 520, 146.4), X(138.4, "DEUX ARTISTES OUVRENT LE BAL", CR, 200, 48, WHT),
        X(140.5, "UN JEUNE RAPPEUR SÉNÉGALAIS", CR, 330, 48, WHT, "box"), X(146.4, "DIDI B", CR, 490, 130, YEL),
        X(148.2, "EX-KIFF NO BEAT", CR, 650, 60, WHT, "box"), X(149.6, "LE PLUS GRAND GROUPE IVOIRIEN", CR, 780, 46, GOLD)]),
    (151.3, 169.5, "grid", [V("didib-stade-fhb-concert-16x9.mp4", None, CL, 540, 760, ss=20.0, gain=0.05),
        X(151.5, "D'APRÈS DIDI B", CR + 60, 200, 56, WHT, "box"), X(155.2, "JULIETTE FIEVET L'APPELLE", CR + 60, 320, 48, WHT), C("juliette-fievet.jpg", CL, 540, 480, 155.2, out=160.05),
        X(158.0, "LE LABEL DE BOOBA S'INTÉRESSE À LUI", CR + 60, 440, 36, YEL), X(161.6, "L'EUPHORIE", CR + 60, 590, 96, GOLD), E(161.6, "🔥", CR + 400, 590, 90),
        X(165.6, "LE DUC CHOISIT LE RAP IVOIRE", CR + 60, 740, 46, WHT, "box"), X(167.8, "DIDI B TÊTE D'AFFICHE", CR + 60, 870, 56, YEL)]),
    (169.5, 196.0, "mojotrone2.jpg", [C("mojotrone2.jpg", CL, 540, 560),
        X(170.7, "MAI 2022", CR, 200, 64, WHT, "box"), X(175.0, "MOJOTRONE II : HISTORY", CR, 330, 58, GOLD), X(178.3, "NUMÉRO 1 DU PAYS", CR, 470, 70, YEL),
        X(180.5, "BOOBA EST DERRIÈRE LUI", CR, 600, 56, WHT), X(187.5, "SA BANNIÈRE TWITTER ?", CR, 740, 54, WHT, "box"), X(193.0, "LA COVER DE DIDI B", CR, 870, 66, RED)]),
    (196.0, 213.3, "sdm.jpg", [C("sdm.jpg", CL, 540, 460, 199.0), X(198.0, "DANS LE PROJET", CR, 220, 60, WHT), X(200.0, "FEAT SDM", CR, 350, 90, YEL),
        X(204.8, "« PATRON C'EST PATRON »", CR, 500, 54, WHT, "box"), X(207.7, "« ARAFAT 2.0 »", CR, 620, 60, WHT, "box"), X(210.0, "TRÈS BIEN ACCUEILLI", CR, 780, 64, GRN)]),
    (213.3, 219.6, "duo.jpg", [X(213.5, "L'ALLIANCE PARFAITE", 960, 130, 84, GOLD), C("duo.jpg", 960, 500, 620),
        X(215.8, "LE DUC A SON ROI AFRICAIN", 960, 860, 58, WHT), X(217.8, "ET LE ROI A SON DUC", 960, 970, 58, YEL)]),
    # --- 3. les premières tensions ---
    (219.6, 232.3, "cocolia.jpg", [X(221.5, "TOUT SE JOUE DANS LES DÉTAILS", 960, 200, 64, WHT), X(225.9, "UNE CHANSON", 960, 360, 120, RED),
        X(227.0, "FIN 2023", 960, 520, 64, WHT, "box"), C("cocolia.jpg", 960, 790, 360, 229.0)]),
    (232.3, 247.5, "grid", [V("didib-stade-fhb-concert-16x9.mp4", None, CL, 540, 760, ss=40.0, gain=0.05),
        X(233.0, "MAIS AVANT ÇA…", CR + 60, 200, 60, WHT, "box"), X(237.0, "DIDI B MONTE", CR + 60, 340, 84, YEL),
        X(240.0, "EN AFRIQUE ET AU-DELÀ", CR + 60, 470, 50, WHT), X(244.3, "BOOBA NE VALIDE PAS", CR + 60, 640, 58, RED),
        X(245.8, "CERTAINES COLLABORATIONS", CR + 60, 750, 46, WHT)]),
    (247.5, 278.5, "whatsapp-booba-didib-dadju.jpg", [C("whatsapp-booba-didib-dadju.jpg", 520, 540, 500),
        X(249.9, "LA CONVERSATION WHATSAPP", CR, 170, 50, WHT, "box"), X(254.5, "UN SINGLE AVEC DADJU", CR, 290, 62, YEL),
        X(260.4, "« TON BAIL DADJU MOI ÇA PASSE PAS »", CR, 420, 40, WHT), X(264.5, "« J'AI DES PRINCIPES »", CR, 540, 52, WHT),
        X(266.5, "« MANGER À TOUS LES RÂTELIERS »", CR, 650, 44, RED), X(271.5, "DIDI B : « UN FEAT POUR L'AFRIQUE »", CR, 780, 40, YEL),
        X(276.6, "« LAISSE TOMBER »", CR, 910, 66, RED)]),
    (278.5, 292.9, "grid", [C("franglish.jpg", 1360, 470, 420, 280.9), X(280.9, "FRANGLISH", 1360, 790, 60, WHT, "box"), X(282.6, "EN FROID AVEC BOOBA", 1360, 890, 44, RED),
        C("dadju-2.jpg", 560, 470, 420, 285.5), X(285.5, "DADJU", 560, 790, 60, WHT, "box"), X(287.0, "LE FEAT SORT QUAND MÊME", 560, 890, 44, YEL)]),
    # --- 4. l'affaire Cocolia ---
    (292.9, 311.6, "grid", [X(295.5, "AMBIANCE DÉJÀ TENDUE", 960, 150, 64, WHT, "box"), X(300.6, "SEPTEMBRE 2023", 960, 290, 70, YEL),
        X(302.5, "BOOBA DÉVOILE « COCOLIA »", 960, 430, 66, WHT), X(305.6, "UN DÉFI", 960, 590, 120, RED), P(305.6, "3d/music-note-red.png", 1380, 590, 150),
        X(307.5, "POSE TON COUPLET", 960, 750, 62, WHT, "box"), X(309.8, "UN FEAT AVEC BOOBA À LA CLÉ", 960, 880, 56, GOLD)]),
    (311.6, 329.9, "cocolia.jpg", [C("cocolia.jpg", CL, 540, 500, 314.9), X(311.8, "QUELQUES HEURES PLUS TARD", CR, 200, 48, WHT, "box"),
        X(313.0, "LUNDI 18 SEPTEMBRE", CR, 320, 60, YEL), X(314.9, "LA VERSION DE DIDI B", CR, 450, 64, WHT),
        X(316.8, "SELON LUI, LE SON EST À LUI", CR, 590, 50, GOLD), X(321.0, "BOOBA L'AURAIT SORTI SEUL", CR, 730, 50, RED),
        X(324.4, "UN PROCHE CONFIRME", CR, 870, 56, WHT, "box")]),
    (329.9, 342.0, "grid", [X(332.1, "LE CHAOS", 960, 190, 140, RED), E(332.3, "🤯", 1420, 190, 110), X(333.5, "À QUI EST LE MORCEAU ?", 960, 370, 70, WHT),
        X(335.0, "LES FANS SE DÉCHIRENT", 960, 510, 60, YEL, "box"), X(338.4, "NOVEMBRE 2023", 960, 670, 64, WHT, "box"),
        X(339.6, "DIDI B LÂCHE L'AFFAIRE", 960, 820, 74, GOLD)]),
    (342.0, 355.0, "grid", [X(342.3, "« S'IL LUI PLAÎT, IL EST À LUI »", 960, 170, 62, YEL), X(345.0, "MAIS IL NE DIGÈRE PAS", 960, 310, 66, WHT, "box"),
        X(346.1, "EN PLEIN CONCERT…", 960, 450, 64, WHT), X(348.8, "BOOBA A VOULU LUI VOLER LA CHANSON", 960, 590, 50, RED),
        X(351.9, "UN GESTE DE PAIX ?", 960, 750, 66, GRN), X(353.9, "LE DÉBUT DE LA FIN", 960, 900, 96, RED)]),
    (355.0, 365.3, "paper_red", [X(356.8, "LA VRAIE QUESTION :", 960, 170, 70, WHT), X(358.0, "QUI DÉCIDE ?", 960, 330, 150, YEL),
        X(359.4, "L'ARTISTE D'ABIDJAN", 520, 540, 60, WHT, "box"), X(360.6, "OU", 960, 540, 80, RED), X(361.3, "LE PATRON DE PARIS", 1400, 540, 60, WHT, "box"),
        X(363.3, "DIDI B SORT SA VERSION", 960, 760, 62, GOLD), X(364.3, "SUR LES PLATEFORMES", 960, 870, 50, WHT)]),
    # --- 5. le procès ---
    (365.3, 377.0, "booba-story-ego-didib.jpg", [C("booba-story-ego-didib.jpg", CL, 540, 500, None, zoom=(369.2, 371.2, 1.45, 0, -230)),
        X(366.2, "DÉBUT 2024", CR, 200, 64, WHT, "box"), X(367.5, "LA TENSION EXPLOSE", CR, 330, 70, RED), X(369.2, "BOOBA ATTAQUE EN PUBLIC", CR, 470, 54, WHT),
        X(371.6, "DIDI B RÉPOND", CR, 600, 64, YEL), X(372.6, "LE SHOGUN CLAQUE LA PORTE", CR, 740, 52, GOLD), S(374.4, "QUITTE 92i AFRICA", CR, 900, 62)]),
    (377.0, 393.8, "communique-92i-africa-plainte.jpg", [C("communique-92i-africa-plainte.jpg", CL, 540, 560, None, zoom=(384.0, 390.0, 1.12, 0, 0)),
        X(377.7, "MERCREDI 13 MARS", CR, 200, 60, WHT, "box"), X(379.9, "LE COMMUNIQUÉ DE 92i AFRICA", CR, 330, 48, YEL),
        X(386.4, "« SANS RESPECTER SES ENGAGEMENTS »", CR, 480, 40, WHT), X(388.3, "DES TITRES HORS DU LABEL", CR, 610, 50, WHT),
        X(392.4, "92i AFRICA SAISIT LA JUSTICE", CR, 760, 50, RED), S(392.6, "PROCÈS", CR, 910, 90)]),
    (393.8, 412.4, "communique-92i-africa-fin-litige.jpg", [C("communique-92i-africa-fin-litige.jpg", CL, 540, 560),
        X(394.0, "PLUS TARD…", CR, 200, 60, WHT, "box"), X(397.4, "LITIGE TERMINÉ", CR, 340, 88, GRN), X(401.5, "UN ACCORD TROUVÉ", CR, 480, 64, YEL),
        X(406.0, "FIN DE LA PROCÉDURE", CR, 620, 60, WHT), X(409.5, "CHACUN SA ROUTE", CR, 770, 72, GOLD)]),
    (412.4, 420.4, "grid", [X(413.2, "AVANT ÇA…", 960, 300, 84, WHT), X(415.1, "BOOBA DONNE SA VERSION", 960, 460, 84, YEL), X(418.3, "CHEZ CKO", 960, 620, 72, WHT, "box")]),
    # --- 6. le nouveau boss ---
    (420.4, 433.3, "himra.jpg", [C("himra.jpg", CL, 540, 540, 429.2), X(421.0, "2024", CR, 200, 96, YEL), X(423.0, "UN AUTRE NOM MONTE", CR, 330, 60, WHT),
        X(425.1, "LA DRILL", CR, 460, 96, RED), X(426.6, "« ÇA NE MARCHERA JAMAIS ICI »", CR, 590, 44, WHT), X(429.2, "HIMRA", CR, 750, 140, YEL)]),
    (433.3, 439.4, "himra.jpg", [C("himra.jpg", CL, 540, 540), X(433.4, "27 JUILLET 2024", CR, 200, 60, WHT, "box"),
        X(433.8, "PALAIS DE LA CULTURE COMPLET", CR, 330, 46, YEL), X(434.8, "LA MINISTRE DE LA CULTURE", CR, 470, 48, WHT), X(436.0, "POSE À SES CÔTÉS", CR, 570, 52, WHT)]),
    (439.4, 450.0, "bestpunch.jpg", [C("bestpunch.jpg", CL, 540, 520, None, zoom=(440.8, 442.6, 1.5, 0, -300)),
        X(439.4, "SOURCE : BEST PUNCH", CL, 1035, 22, WHT, "box"), X(439.5, "1ER AOÛT 2024", CR, 200, 60, WHT, "box"),
        X(441.4, "« LE NOUVEAU BOSS DE LA CÔTE D'IVOIRE »", CR, 340, 36, YEL), P(441.4, "3d/lightning-gold.png", CR + 400, 470, 120),
        X(444.4, "LE TITRE DE BOSS…", CR, 500, 62, WHT), X(445.8, "C'EST CELUI DE DIDI B", CR, 620, 62, RED), X(447.6, "BOOBA LE DONNE À UN AUTRE", CR, 760, 52, GOLD)]),
    (450.0, 463.3, "grid", [V("himra-zenith-live-16x9.mp4", None, 960, 540, 1920, ss=30.0, mode="bg", gain=0.05),
        X(450.3, "UN SOUTIEN SINCÈRE ?", 960, 200, 84, YEL), X(451.6, "PAS POUR NARGUER DIDI B", 960, 340, 62, WHT),
        X(453.9, "LES FAITS :", 960, 480, 70, WHT, "box"), X(455.0, "PLUS D'UN AN D'ÉLOGES", 960, 610, 66, GOLD),
        X(458.0, "IL LUI DONNE DE LA FORCE", 960, 740, 56, WHT), X(459.7, "IL PARTAGE SES CLIPS", 960, 860, 56, WHT)]),
    (463.3, 478.4, "himra.jpg", [V("himra-flammes-16x9.mp4", None, CL, 540, 760, ss=5.0, gain=0.05),
        X(463.5, "HIMRA NE FAIT QUE MONTER", CR + 60, 200, 52, YEL), X(466.8, "LES PROJETS S'ENCHAÎNENT", CR + 60, 330, 50, WHT),
        X(469.5, "OCTOBRE 2024", CR + 60, 480, 56, WHT, "box"), X(471.5, "MARS 2025", CR + 60, 590, 56, WHT, "box"), X(475.8, "AOÛT 2025", CR + 60, 700, 56, WHT, "box")]),
    (478.4, 490.6, "grid", [X(478.6, "BOOBA CONTINUE DE CLASHER", 960, 160, 64, WHT), X(481.7, "28 AOÛT 2025", 960, 290, 70, YEL, "box"),
        C("tweet28.jpg", 960, 580, 1500, 482.8), X(486.5, "« LA MACHETTE T'AS EU »", 960, 880, 72, RED)]),
    (490.6, 500.9, "grid", [X(490.7, "NOVEMBRE 2025", 960, 100, 64, WHT, "box"), C("didi-b.jpg", 560, 500, 400, 492.0), X(492.0, "DIDI B", 560, 790, 60, WHT, "box"),
        X(494.5, "DISS TRACK", 960, 500, 84, RED), C("himra.jpg", 1360, 500, 400, 495.3), X(495.6, "HIMRA", 1360, 790, 60, WHT, "box"),
        X(496.5, "BOOBA PREND LE PARTI DE HIMRA", 960, 950, 52, GOLD)]),
    (500.9, 511.5, "grid", [X(501.0, "TOUT SEMBLE ÉCRIT", 960, 130, 80, WHT),
        C("didi-b.jpg", 560, 500, 400, 503.0, gray_at=504.3), X(503.0, "PERDU : DIDI B", 560, 790, 54, RED, "box"),
        C("himra.jpg", 1360, 500, 400, 504.3), X(504.3, "TROUVÉ : HIMRA", 1360, 790, 54, GRN, "box"),
        X(505.8, "LE DUC A UN NOUVEAU ROI", 960, 910, 60, GOLD), X(508.3, "SAUF QUE…", 960, 1010, 56, RED)]),
    # --- 7. La Fouine ---
    (511.5, 523.2, "le-monde-himra-la-fouine.jpg", [X(513.6, "LE MONDE", 960, 160, 96, WHT, "box"),
        C("le-monde-himra-la-fouine.jpg", 960, 500, 1000, 516.0, zoom=(518.4, 520.4, 1.2, 0, 0)),
        X(518.5, "« J'AI COMMENCÉ À RAPPER À CAUSE DE LA FOUINE »", 960, 830, 44, YEL), X(521.8, "PASSÉ INAPERÇU…", 960, 950, 56, WHT)]),
    (523.2, 549.1, "la-fouine.jpg", [C("himra.jpg", CL, 540, 500, None, out=539.4), C("la-fouine.jpg", CL, 540, 500, 539.5),
        X(526.4, "CHEZ CKO", CR, 200, 96, YEL), X(527.7, "18 MAI 2025", CR, 320, 56, WHT, "box"), X(532.5, "SON PARCOURS, DIDI B…", CR, 440, 50, WHT),
        X(539.5, "IL CITE LA FOUINE", CR, 570, 72, RED), X(541.0, "INSPIRÉ PAR BOOBA ?", CR, 710, 64, WHT), S(544.8, "NON", CR + 330, 710, 70),
        X(546.6, "PAR L'ENNEMI DU DUC", CR, 860, 64, GOLD)]),
    (549.1, 556.0, "la-fouine.jpg", [C("la-fouine.jpg", CL, 540, 500), X(550.0, "LA FOUINE VS BOOBA", CR, 300, 66, RED),
        X(552.2, "PLUS DE 10 ANS DE CLASH", CR, 440, 54, WHT, "box"), E(552.2, "⚔️", CR, 600, 110)]),
    (556.0, 566.3, "lf_himra2.jpg", [C("lf_himra1.jpg", 560, 540, 760, 559.5), X(556.0, "EN FRANCE…", 1400, 220, 70, WHT, "box"),
        X(560.3, "IL CROISE SON IDOLE", 1400, 360, 64, YEL), X(563.2, "LA FOUINE", 1400, 500, 110, GOLD)]),
    (566.3, 579.0, "cdc2.jpg", [C("cdc2.jpg", 520, 480, 440, 567.0), X(567.0, "CAPITALE DU CRIME RADIO VOL. 2", 520, 790, 36, WHT, "box"),
        X(568.8, "« LÉGENDE »", 520, 890, 56, YEL), C("tranchees.jpg", 1350, 470, 720, 570.4), X(570.4, "VOL. 3 : « TRANCHÉES »", 1350, 790, 50, YEL),
        X(575.2, "PRÉSENTÉ À PARIS", 1350, 890, 44, WHT, "box")]),
    (579.0, 597.0, "grid", [X(579.8, "2026", 960, 140, 110, YEL), X(582.2, "BOOBA LANCE DES PIQUES", 960, 300, 72, RED),
        X(584.2, "MÉLANGER TON ÉNERGIE AVEC LA FOUINE ?", 960, 450, 46, WHT), X(590.0, "HIMRA SORT UN NOUVEAU SON", 960, 620, 56, WHT, "box"),
        X(595.2, "BOOBA RÉAGIT", 960, 770, 76, GOLD)]),
    (597.0, 606.0, "himra.jpg", [V("himra-bara-bara-teaser-16x9.mp4", None, CL, 540, 760, ss=2.0, gain=0.1),
        X(601.5, "« BARA BARA »", CR + 60, 300, 90, YEL), X(603.0, "JE KIFFE DE OUF", CR + 60, 450, 60, WHT, "box"), E(603.0, "🔥", CR + 400, 450, 90),
        X(605.2, "BOOBA VALIDE", CR + 60, 620, 80, GRN)]),
    # --- 8. « je suis froid » ---
    (606.0, 622.8, "bestpunch.jpg", [C("bestpunch.jpg", CL, 540, 480, None, gray_at=612.6), X(609.6, "TOUT EXPLOSE", CR, 200, 100, RED),
        X(611.3, "FIN NOVEMBRE 2026", CR, 350, 60, WHT, "box"), X(612.6, "HIMRA REFUSE LE FEAT", CR, 490, 66, YEL),
        X(622.0, "LA GOUTTE DE TROP", CR, 650, 72, RED)]),
    (622.8, 643.6, "grid", [V("booba-story-feat-himra-16x9.mp4", None, CL, 540, 760, ss=0.0, gain=0.0),
        X(624.0, "LE CONCEPT : UN FEAT…", CR + 60, 200, 54, WHT), X(626.6, "AVEC UN RAPPEUR À LAMBORGHINI", CR + 60, 320, 40, GOLD),
        X(628.4, "HIMRA EN A UNE", CR + 60, 440, 64, YEL), X(638.4, "« D'ACCORD OU PAS ? »", CR + 60, 580, 58, WHT, "box"),
        X(639.7, "« SINON JE LE FAIS SEUL »", CR + 60, 700, 52, WHT, "box"), X(642.1, "« JE SUIS FROID »", CR + 60, 860, 96, (140, 220, 255)),
        E(642.5, "🥶", CR + 470, 860, 110)]),
    (643.6, 664.9, "paper_blue", [X(644.0, "LES ÉCHANGES S'ENVENIMENT", 960, 200, 64, WHT), X(646.8, "ÇA PART EN CACAHUÈTE", 960, 360, 72, YEL),
        E(646.8, "🥜", 1460, 360, 100), X(650.5, "LA COMPAGNE DE HIMRA", 960, 540, 64, WHT, "box"), X(652.5, "MISE DANS L'HISTOIRE", 960, 660, 56, WHT),
        X(657.6, "RUMEURS", 960, 820, 130, RED), S(663.0, "NON CONFIRMÉ", 960, 980, 54)]),
    # --- 9. mon avis ---
    (664.9, 681.95, "booba.jpg", [C("booba.jpg", CL, 540, 600), X(667.4, "BOOBA EST DÉGOÛTÉ", CR, 220, 72, RED),
        X(669.8, "HIMRA L'A RECONNU", CR, 370, 62, WHT, "box"), X(674.4, "BOOBA LUI A DONNÉ DE LA FORCE", CR, 510, 46, YEL),
        X(672.2, "OZONE AFRICA · SALI VOIRE", CR, 640, 40, WHT), X(680.3, "LES EXTRAITS", CR, 790, 66, GOLD, "box")]),
    (681.95, 697.5, "la-fouine.jpg", [C("la-fouine.jpg", 560, 470, 420), X(684.4, "SON IDOLE LA FOUINE", 560, 790, 50, WHT, "box"),
        X(687.5, "NE L'A PAS AIDÉ", 560, 890, 54, RED), C("duo.jpg", 1360, 470, 480, 690.4), X(690.4, "C'ÉTAIT LE DUC", 1360, 790, 62, GOLD, "box")]),
    (697.5, 707.8, "grid", [X(698.0, "LA DÉCEPTION", 960, 250, 120, RED), X(700.3, "MAIS SON INSPIRATION…", 960, 450, 66, WHT),
        X(702.0, "C'EST LA FOUINE", 960, 590, 96, YEL), X(704.0, "DIGNITÉ · LOYAUTÉ", 960, 770, 72, GOLD, "box")]),
    (707.8, 732.4, "grid", [X(708.8, "UNE VIDÉO SUR CE CLASH ?", 960, 140, 56, WHT, "box"), X(713.2, "LE DUC DE BABI", 960, 290, 104, YEL),
        X(714.8, "FAN DE BOOBA À ABIDJAN", 960, 430, 58, WHT), X(720.6, "FEMUA 2023", 960, 590, 96, GOLD),
        X(723.8, "BOOBA, ARTISTE PHARE", 960, 740, 58, WHT, "box"), X(728.0, "IL L'AVAIT VALIDÉ", 960, 880, 66, GRN)]),
    (732.4, 734.3, "grid", [X(732.4, "COMME VOUS LE VOYEZ…", 960, 540, 76, WHT)]),
    # --- 10. le bilan ---
    (734.3, 766.5, "duo.jpg", [X(734.5, "5 ANS APRÈS 92i AFRICA", 960, 90, 62, WHT), X(737.6, "EN CONFLIT AVEC LES DEUX", 960, 190, 58, RED, "box"),
        C("mojotrone2.jpg", 560, 520, 380, 742.3), X(742.3, "CELUI QU'IL A SIGNÉ", 560, 790, 50, WHT, "box"),
        C("himra.jpg", 1360, 520, 400, 743.5), X(743.5, "CELUI QU'IL A COURONNÉ", 1360, 790, 50, WHT, "box"),
        X(755.6, "ÉNORMÉMENT DE FORCE", 1360, 900, 46, YEL), X(760.1, "TRAHI", 960, 960, 110, RED)]),
    (766.5, 787.5, "grid", [V("didib-stade-fhb-concert-16x9.mp4", None, 960, 540, 1920, ss=30.0, mode="bg", gain=0.05),
        X(766.8, "CE QUE ÇA NOUS DIT", 960, 140, 64, WHT, "box"), X(769.5, "BOOBA AVAIT VU JUSTE", 960, 290, 84, YEL),
        X(773.8, "LE RAP IVOIRE ALLAIT EXPLOSER", 960, 430, 56, WHT), X(777.0, "PAS TROMPÉ SUR LE TALENT", 960, 570, 62, GOLD),
        X(778.8, "DIDI B : STAR CONTINENTALE", 960, 710, 58, WHT, "box"), X(781.5, "BIENTÔT LE STADE D'EBIMPÉ", 960, 850, 62, YEL)]),
    (787.5, 806.0, "grid", [X(788.0, "MAIS UNE ERREUR :", 960, 100, 60, WHT), X(790.2, "LE RAPPORT DE FORCE", 960, 210, 86, RED),
        X(793.4, "EN FRANCE, LE DUC = LA PORTE D'ENTRÉE", 960, 330, 46, YEL, "box"),
        C("kaaris.jpg", 210, 640, 260, 799.2), C("damso.jpg", 510, 640, 260, 800.1), C("sdm.jpg", 810, 640, 260, 801.0), C("benash.jpg", 1110, 640, 260, 801.7), C("siboy.jpg", 1410, 640, 260, 802.5), C("shay.jpg", 1710, 640, 260, 803.5),
        X(805.0, "LA LISTE EST LONGUE", 960, 930, 62, GOLD)]),
    (806.0, 821.9, "paper_red", [X(806.4, "LE RAP IVOIRE DE 2026", 960, 150, 84, YEL), X(807.8, "N'ATTEND PLUS QU'ON LUI OUVRE LA PORTE", 960, 280, 44, WHT),
        X(809.0, "SON PUBLIC", 560, 430, 62, WHT, "box"), X(810.0, "SES SALLES", 1360, 430, 62, WHT, "box"),
        X(810.8, "SES STADES", 560, 545, 62, WHT, "box"), X(811.6, "SES STARS", 1360, 545, 62, WHT, "box"),
        X(816.0, "LA FIN D'UNE ÉPOQUE", 960, 730, 96, RED), X(819.0, "QUAND L'AFRIQUE AVAIT BESOIN DE LA FRANCE", 960, 880, 42, GOLD)]),
    # --- et vous ? ---
    (821.9, 833.5, "grid", [X(822.4, "SELON VOUS ?", 960, 170, 96, WHT), X(823.8, "BOOBA A RÉUSSI SON PARI ?", 960, 340, 74, YEL),
        X(826.6, "OU DIDI B ET HIMRA", 960, 490, 66, WHT), X(828.0, "ONT ÉTÉ INGRATS ?", 960, 610, 84, RED),
        X(830.0, "DITES-LE EN COMMENTAIRE", 960, 800, 56, WHT, "box"), E(830.0, "💬", 1470, 800, 90)]),
    (833.5, END + 1, "end", []),
]
CHAPTERS = [  # (source time, top, bottom)
    (0.0, "INTRO", ""), (36.95, "CHAPITRE 1", "LE DUC EN 2021"), (106.1, "CHAPITRE 2", "92i AFRICA"), (219.6, "CHAPITRE 3", "LES PREMIÈRES TENSIONS"),
    (292.9, "CHAPITRE 4", "L'AFFAIRE COCOLIA"), (365.3, "CHAPITRE 5", "LE PROCÈS"), (420.4, "CHAPITRE 6", "LE NOUVEAU BOSS"),
    (511.5, "CHAPITRE 7", "LA FOUINE"), (606.0, "CHAPITRE 8", "« JE SUIS FROID »"), (664.9, "CHAPITRE 9", "MON AVIS"),
    (734.3, "CHAPITRE 10", "LE BILAN"), (821.9, "ET VOUS ?", "")]
HOOK = (R(27.6), R(30.6))
hook_img = block("LE RAP IVOIRE A-T-IL", "ENCORE BESOIN DE BOOBA ?", 1300, 640)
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
for o0, d, clip, ss, _at in INS_OUT:
    place(clip_audio(clip, ss, d), o0, 1.0); place(whooshes[0][0], o0 - whooshes[0][1], 0.25)
for c in CHAPTERS:
    if c[2]: place(hit, R(c[0]), 0.45)
for b_ in BURN_AT: place(burn_a, b_ - BURN_PEAK, 0.45)
place(hit, HOOK[0], 0.5); place(riser, HOOK[0] - 2.95, 0.4); place(riser, R(642.1) - 2.95, 0.45)     # « je suis froid »
place(uhh, R(642.9), 0.18); place(riser, R(609.6) - 2.95, 0.35); place(hit, R(353.9), 0.4); place(hit, R(392.4), 0.4)
place(crowd[int(0.3 * SR):], R(161.6) - 0.2, 0.25)                                               # l'euphorie
sf.write(f"{WORK}/sfx.wav", sfx[:int(DUR * SR)], SR)
# royalty-free bed (scripts/bg_music.py, made from scratch): silent under clip audio and inserts, ducked under the voice
subprocess.run([sys.executable, os.path.join(REPO, "scripts/bg_music.py"), f"{WORK}/bed_raw.wav", f"{DUR:.2f}"], check=True)
bed = sf.read(f"{WORK}/bed_raw.wav", dtype="float32")[0][:, 0]; env = np.ones(len(bed), np.float32)
mute = [(o0, o0 + d) for o0, d, *_ in INS_OUT]
for a, b, bgs, els in SC:
    for el in els:
        if isinstance(el, V): mute.append((a if el.t0 is None else R(el.t0), b if el.out is None else R(el.out)))
for m0, m1 in mute: env[max(0, int((m0 - 0.6) * SR)):int((m1 + 0.6) * SR)] = 0
k = int(1.2 * SR); env = np.convolve(env, np.ones(k, np.float32) / k, "same")
sf.write(f"{WORK}/bed.wav", bed * env, SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-i", f"{WORK}/voice_ins.wav", "-i", f"{WORK}/sfx.wav", "-i", f"{WORK}/bed.wav", "-filter_complex",
    "[1:a]highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2dB,loudnorm=I=-14:TP=-1.5:LRA=7,"
    "aresample=48000,asetpts=N/SR/TB[vo];[2:a]aresample=48000,asetpts=N/SR/TB[fx];"
    "[3:a]aresample=48000,asetpts=N/SR/TB,volume=0.3[bd];[vo]asplit[vo1][vo2];"
    "[bd][vo2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[bdk];"
    "[vo1][fx][bdk]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.75:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000",
    "-movflags", "+faststart", "-shortest", OUT], check=True)
with open(os.path.splitext(OUT)[0] + "_chapitres.txt", "w") as f:
    for c in CHAPTERS:
        s = int(R(c[0])); nm = (c[2] or c[1]).capitalize()
        for a_, b_ in (("africa", "Africa"), ("cocolia", "Cocolia"), ("fouine", "Fouine"), ("« je", "« Je")): nm = nm.replace(a_, b_)
        f.write(f"{s // 60}:{s % 60:02d} {nm}\n")
print("done", OUT, flush=True)
