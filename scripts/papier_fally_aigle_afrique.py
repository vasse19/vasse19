"""« Fally Ipupa, l'Aigle d'Afrique » in the paper-collage style (« style papier », the 'AFTER' look of the editing demo he
sent on 2026-12-30): same voice and words as kali_fally_aigle_afrique.py, but every scene is rebuilt — crumpled paper
backgrounds (kraft, grey, navy, cream), one big keyword title per idea (torn paper strips, typewriter, handwriting), his
facecam cut out (rembg) in B&W with a thick coloured sticker outline, red circles, the Stade de France poster and the SNEP
certificate as taped torn photos, a rubber stamp, a concert ticket, the eagle from the poster, small boxed captions with the
active word in black, torn-paper slide transitions. Logo top left; synthesized beat underneath (no copyright).
usage: papier_fally_aigle_afrique.py WORK OUT.mp4
  WORK: v.mp4 (facecam 480x854), w.json (Parakeet words), masks.npy (rembg u2net_human_seg masks at 15 fps),
        sdf.jpg, or.jpg, fally_or.png (cutout from the certificate), fally_head.png (from the poster), eagle.png"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from papier_fx import *

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); LIB = os.path.join(REPO, "assets"); FPS = 30
SRC = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/v.mp4"]))
GAPS = [(10.42, 10.78), (41.70, 42.06), (63.10, 1e9)]
def to(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)
def tv(o):
    t = o
    for a, b in GAPS:
        if t >= a: t += b - a
    return t
DUR = to(SRC); N = int(DUR * FPS)

# ---------- words (same corrections as the Kali version; unclear passages not captioned) ----------
REN = [(2.00, "Fally"), (2.48, "Ipupa,"), (3.28, "vérité."), (4.80, "incroyable."), (7.36, "Stade"), (7.76, "France,"), (10.00, "exploit."),
       (14.88, "FHB"), (20.24, "SNEP"), (21.36, "Tokooos II."), (24.16, "XX,"), (27.28, "SNEP."), (28.00, "Et"), (29.04, "ouf !"),
       (34.32, "SNEP."), (36.64, "d'or"), (37.20, "SNEP"), (46.16, "Kinshasa."), (47.60, "Stade"), (48.00, "Martyrs,"),
       (53.36, "l'Aigle"), (55.04, "l'Aigle"), (60.08, "donnez"), (60.56, "votre"), (60.64, "avis"), (60.88, "en"),
       (61.04, "commentaire."), (62.08, "ciao !")]
RM = [2.72, 2.96, 3.04, 36.96, 60.48]
NOCAP = [(34.70, 35.65), (37.50, 38.85), (39.40, 41.70), (62.30, 63.2)]      # unclear: « et vous voulez qu'on dise quoi », the single's title, « Fally, félicitations », the last word
words = []
for w in json.load(open(f"{WORK}/w.json")):
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP) or w["w"] in ("?", "!"): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else SRC
    w["e"] = min(nxt, w["s"] + 0.25 + 0.065 * len(w["w"]))
groups, cur = [], []
for i, w in enumerate(words):                                   # caption groups: <= 3 words, break on punctuation / pauses
    cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
    if len(cur) == 3 or w["w"][-1] in ".,!?…" or nxt is None or nxt["s"] - w["e"] > 0.3: groups.append(cur); cur = []
CAPS = {}
def cap_at(t):
    for g in groups:
        if g[0]["s"] <= t < g[-1]["e"] + 0.05:
            k = max(j for j, w in enumerate(g) if w["s"] <= t); key = (id(g), k)
            if key not in CAPS: CAPS[key] = pil_rgba(caption([w["w"] for w in g], k))
            return CAPS[key]

# ---------- facecam cutout ----------
MASKS = np.load(f"{WORK}/masks.npy")
def _headx(m):                                                   # x of the head: centroid of the top 260 px of the person
    rows = np.where((m > 128).any(1))[0]
    if len(rows) == 0: return 240.0
    band = m[rows[0]:rows[0] + 260] > 128; xs = np.where(band)[1]
    return float(xs.mean()) if len(xs) else 240.0
HEADX = np.array([_headx(m) for m in MASKS], np.float32)
HEADX = cv2.GaussianBlur(HEADX[None], (0, 0), sigmaX=6, borderType=cv2.BORDER_REPLICATE)[0]   # smoothed: no jitter
_fc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f"{WORK}/v.mp4", "-an", "-vf", f"fps={FPS}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE)
FW, FH = 480, 854; _fi = [-1, None]; _him = {}
def frame(t):
    want = int(t * FPS)
    while _fi[0] < want:
        raw = _fc.stdout.read(FW * FH * 3)
        if len(raw) < FW * FH * 3: break
        _fi[0] += 1
        if _fi[0] >= want: _fi[1] = np.frombuffer(raw, np.uint8).reshape(FH, FW, 3); _him.clear()
    return _fi[1]
def him(t, col):
    f = frame(t)
    if col not in _him:
        m = MASKS[min(int(t * 15), len(MASKS) - 1)].copy(); fi = f.astype(np.int16)
        side = np.zeros(m.shape, bool); side[400:600, :40] = True; side[400:600, 345:] = True        # the black chair at his sides
        beige = (fi[..., 0] > 140) & (fi[..., 1] > 125) & (fi[..., 2] > 95) & (np.abs(fi[..., 0] - fi[..., 2]) < 75)
        skin = (fi[..., 0] - fi[..., 2] > 22) & (fi[..., 0] > 45)
        m[side & ~beige & ~skin] = 0
        m = cv2.morphologyEx(np.where(m > 60, 255, 0).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
        _him[col] = pil_rgba(sticker(Image.fromarray(np.dstack([f, m])), col, width=9, off=(-6, -5), contrast=1.35))
    return _him[col]

# ---------- assets ----------
P = {k: paper(c, s) for k, c, s in (("kraft", KRAFT, 1), ("grey", GREY, 2), ("navy", NAVY, 3), ("cream", PAPER, 4))}
LOGO_ = Image.open(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png")).convert("RGBA").resize((170, 170), Image.LANCZOS)
LOGO = pil_rgba(LOGO_)
fo = Image.open(f"{WORK}/fally_or.png"); fh = Image.open(f"{WORK}/fally_head.png"); eg = Image.open(f"{WORK}/eagle.png")
eg = eg.resize((eg.width * 3, eg.height * 3), Image.LANCZOS); ega = np.asarray(eg.getchannel("A"))
ega = (cv2.GaussianBlur(ega, (0, 0), 3) > 120).astype(np.uint8) * 255                # smooth the 4x upscale
eg = Image.fromarray(np.dstack([np.full(ega.shape + (3,), INK, np.uint8), ega]))
def T(txt, font, size, col, stroke=0, sc=INK): return text_rgba(txt, font, size, col + (255,), stroke, sc + (255,) if stroke else None)
A, AP = arrow((0, 0), (-150, 190), 0.35, WHITE)
A2, _ = arrow((0, 0), (40, -230), -0.3, INK)
E = {
 "fally": strip("FALLY IPUPA", ANTON, 150, ORANGE + (255,), CREAM, 4), "verite": T("la vérité", HAND, 92, WHITE),
 "annee": T("UNE ANNÉE", ANTON, 130, WHITE), "incroyable": T("INCROYABLE", ANTON, 190, LIME, 6),
 "sdf_t": T("2 STADE DE FRANCE", ANTON, 128, WHITE), "sdf": torn_photo(f"{WORK}/sdf.jpg", 700, 3), "tape1": tape(240, 66, -14, 1),
 "seul": stamp(["SEUL ARTISTE", "AFRICAIN"], RED, 78, -9, 3, CREAM),
 "two": T("2", ANTON, 330, RED), "o2": T("O2 ARENA", ANTON, 160, INK), "londres": T("Londres", HAND, 100, INK),
 "fhb": T("STADE FHB", ANTON, 160, INK), "ci": T("Côte d'Ivoire", HAND, 100, INK),
 "or_t": strip("DISQUE D'OR", ANTON, 160, INK + (255,), GOLD, 7), "or": torn_photo(f"{WORK}/or.jpg", 640, 5, 0, 18, "t"),
 "tape2": tape(230, 64, 10, 2), "tok": T("Tokooos II", HAND, 110, WHITE),
 "xx": T("ALBUM XX", ANTON, 170, WHITE), "n1": T("N°1", ANTON, 300, RED, 8, WHITE),
 "top": strip("TOP ALBUMS SNEP", ANTON, 90, INK + (255,), PAPER, 9), "ouf": T("un truc de ouf !", HAND, 96, ORANGE),
 "bientot": T("BIENTÔT", ANTON, 130, INK), "dor": T("DISQUE D'OR", ANTON, 180, GOLD, 7),
 "fo_gold": sticker(fo, GOLD, 16), "single": stamp(["+ UN SINGLE", "D'OR"], RED, 74, 8, 4, CREAM),
 "y27": T("2027", ANTON, 280, RED, 8, WHITE), "kin": T("KINSHASA", ANTON, 190, WHITE),
 "head": sticker(fh.resize((int(fh.width * 1.7), int(fh.height * 1.7)), Image.LANCZOS), WHITE, 12, bw=True),
 "ticket": ticket("CONCERT · KINSHASA · RDC", "STADE DES MARTYRS", "date annoncée pour 2027"),
 "pour": T("POUR MOI…", ANTON, 170, RED),
 "aigle": T("L'AIGLE", ANTON, 220, INK), "dafr": T("D'AFRIQUE", ANTON, 200, RED), "eagle": sticker(eg, RED, 12, (-8, -6), bw=False),
 "fo_red": sticker(fo, RED, 16), "rafle": stamp(["IL A TOUT", "RAFLÉ"], RED, 80, 10, 6, CREAM),
 "avis": T("ton avis en commentaire", HAND, 84, WHITE),
 "c_red": circle(760, RED, 1), "c_lime": circle(700, LIME, 2), "c_gold": circle(720, GOLD, 3), "c_red2": circle(640, RED, 4),
 "c_ink": circle(700, INK, 5),
}
E = {k: pil_rgba(v) for k, v in E.items()}

def typed(key, txt, font, size, col, t, t0, t1):
    n = int(len(txt) * min(max((t - t0) / max(t1 - t0, 0.01), 0), 1))
    if n <= 0: return None
    k = (key, n)
    if k not in E: E[k] = pil_rgba(T(txt[:n], font, size, col))
    return E[k]

# ---------- scenes (source time) ----------
# item: (t_appear, element-key, cx, cy, anim, extra) ; anim: pop | slide | fade | sway ; extra: rotation
SCENES = [
 (0.00, "kraft", dict(him=(ORANGE, 1.75, 540, 1230), circ=("c_red", 540, 1150, 0.0)),
  [(2.08, "fally", 540, 330, "pop", -2), (3.12, "verite", 840, 560, "pop", 8), (3.12, "A", 790, 760, "fade", 0)]),
 (3.84, "grey", dict(him=(LIME, 1.75, 540, 1240), circ=("c_ink", 540, 1180, 3.84)),
  [(3.84, "annee", 540, 250, "pop", 0), (4.80, "incroyable", 540, 420, "pop", -3)]),
 (5.36, "navy", None,
  [(5.36, "sdf", 540, 1030, "slide", -3), (5.60, "tape1", 400, 470, "pop", 0), (7.20, "sdf_t", 540, 250, "pop", 0),
   (8.64, "seul", 720, 1500, "pop", 0)]),
 (10.78, "cream", dict(him=(RED, 1.25, 540, 1560)),
  [(13.04, "two", 210, 420, "pop", -4), (13.28, "o2", 640, 400, "pop", 0), (14.24, "londres", 660, 560, "pop", -4),
   (14.64, "two", 210, 820, "pop", 3), (14.88, "fhb", 640, 800, "pop", 0), (15.52, "ci", 660, 960, "pop", -4)]),
 (16.40, "kraft", None,
  [(16.40, "or", 540, 1040, "slide", 3), (16.70, "tape2", 700, 470, "pop", 0), (19.44, "or_t", 540, 280, "pop", -2),
   (21.28, "tok", 300, 1530, "pop", -6)]),
 (22.00, "grey", dict(him=(WHITE, 1.7, 540, 1300), circ=("c_red2", 540, 1240, 22.0)),
  [(23.60, "xx", 540, 330, "pop", 0), (25.68, "n1", 230, 600, "pop", -8), (26.48, "top", 690, 770, "pop", 4),
   (28.80, "ouf", 770, 930, "pop", -7)]),
 (30.00, "kraft", None,
  [(30.00, "c_gold", 540, 1100, "pop", 0), (30.15, "fo_gold", 540, 1140, "slide", 0), (32.88, "bientot", 540, 260, "pop", 0),
   (33.68, "dor", 540, 430, "pop", -3), (36.48, "single", 760, 1520, "pop", 0)]),
 (38.88, "grey", dict(him=(ORANGE, 1.8, 540, 1250), circ=("c_lime", 540, 1150, 38.88)), []),
 (42.06, "navy", None,
  [(42.06, "head", 540, 1000, "slide", 0), (45.44, "y27", 540, 560, "pop", -4), (46.16, "kin", 540, 290, "pop", 0),
   (47.60, "ticket", 540, 1420, "slide", 0)]),
 (48.96, "cream", dict(him=(RED, 1.75, 540, 1260)),
  [(51.20, "pour", 540, 460, "pop", -3)]),
 (53.40, "cream", None,
  [(53.40, "c_red", 540, 1230, "pop", 0), (53.44, "aigle", 540, 250, "pop", 0), (53.84, "dafr", 540, 470, "pop", -2),
   (53.60, "eagle", 760, 760, "sway", -8), (54.56, "fo_red", 540, 1290, "slide", 0), (56.64, "rafle", 300, 800, "pop", -10)]),
 (59.76, "grey", dict(him=(ORANGE, 1.75, 540, 1250), circ=("c_red2", 540, 1180, 59.76)),
  [(60.16, "avis", 540, 330, "pop", -4)]),
]
TYPED = [(22.32, 23.20, "il y a quelques mois…", 5, 540, 200), (50.00, 50.90, "vous voulez qu'on dise quoi ?", 9, 540, 270)]
def scene(t): return max(j for j, s in enumerate(SCENES) if s[0] <= t)

def draw_scene(i, t):
    t0, bgk, hb, items = SCENES[i]; k = t - t0
    img = P[bgk].copy()
    if hb and "circ" in hb:
        ck, cx, cy, ct = hb["circ"]; paste(img, E[ck], cx, cy, pop(t - ct, 0.3))
    for ta, key, cx, cy, anim, rot in items:
        if key in ("c_red", "c_gold"): kk = t - ta; paste(img, E[key], cx, cy, pop(kk, 0.3)); continue
    if hb:
        col, sc, cx, cy = hb["him"]; z = 1 + 0.025 * min(k / 4, 1)
        hx = HEADX[min(int(t * 15), len(HEADX) - 1)]                  # keep his head centred on the frame (he asked)
        paste(img, him(t, col), cx + (240 - hx) * sc * z, cy, sc * z)
    for ta, key, cx, cy, anim, rot in items:
        kk = t - ta
        if kk < 0 or key in ("c_red", "c_gold"): continue
        if key == "A": paste(img, A, cx, cy, 1, min(kk / 0.2, 1)); continue
        el = E[key]
        if anim == "pop": paste(img, el, cx, cy, pop(kk), 1, rot)
        elif anim == "slide": e = ease(kk / 0.4); paste(img, el, cx, cy + (1 - e) * 1300, 1, 1, rot * e)
        elif anim == "fade": paste(img, el, cx, cy, 1, min(kk / 0.2, 1), rot)
        elif anim == "sway": paste(img, el, cx, cy, pop(kk, 0.3) * (1 + 0.03 * np.sin(kk * 2.2)), 1, rot + 4 * np.sin(kk * 1.7))
    for a, b, txt, ki, cx, cy in TYPED:
        if t0 <= a < (SCENES[i + 1][0] if i + 1 < len(SCENES) else 1e9):
            el = typed(ki, txt, TYPE, 64 if len(txt) < 24 else 54, INK if bgk != "grey" else WHITE, t, a, b)
            if el is not None: paste(img, el, cx, cy)
    if i == 4 and t >= 21.28: paste(img, A2, 330, 1380, 1, min((t - 21.28) / 0.2, 1))
    return img

TEAR = torn_mask(W, 160, 11, "t", 22)                             # torn top edge for the slide transitions
TEAR = np.asarray(TEAR, np.float32)[..., None] / 255
def compose(t):
    i = scene(t); img = draw_scene(i, t); k = t - SCENES[i][0]
    if i > 0 and k < 0.32:                                        # new page torn in from below over the previous one
        prev = draw_scene(i - 1, t); off = int((1 - ease(k / 0.32)) * H)
        if off > 0:
            new = img; img = prev.copy(); ys = max(off - 40, 0); body = new[:H - ys]
            m = np.ones((body.shape[0], W, 1), np.float32); m[:min(160, len(m))] = TEAR[:min(160, len(m))]
            s0 = max(ys - 40, 0)
            if ys > s0: img[s0:ys] *= np.linspace(1, 0.6, ys - s0, dtype=np.float32)[:, None, None]
            img[ys:] = img[ys:] * (1 - m) + body * m
    paste(img, LOGO, 120, 120)
    c = cap_at(t)
    if c is not None: paste(img, c, 540, 1660)
    if to(t) > DUR - 0.35: img *= max(0.0, (DUR - to(t)) / 0.35)
    return img

if os.environ.get("STILLS"):                                    # preview: STILLS="1.0 9.0 ..." (source times) -> WORK/still_*.jpg
    for t in map(float, os.environ["STILLS"].split()):
        cv2.imwrite(f"{WORK}/still_{t:05.2f}.jpg", (np.clip(compose(t), 0, 1)[..., ::-1] * 255).astype(np.uint8))
    sys.exit()
VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "noise=alls=2:allf=t+u,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    enc.stdin.write((np.clip(compose(tv(n / FPS)), 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); _fc.kill()

# ---------- sound: voice as recorded (blanks cut) + synthesized beat (low) + paper whooshes / pops ----------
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
def rip():                                                    # paper tear: band-passed crackling noise
    t_ = tt(0.32); n = rng.normal(0, 1, len(t_)).astype(np.float32) * (rng.random(len(t_)) > 0.7)
    return filt(n * np.minimum(1, t_ / 0.03).astype(np.float32) * np.exp(-t_ * 7).astype(np.float32), "bandpass", [1500, 7000]) * 0.9
B = 60 / 100; ROOTS = [(41.2, (164.8, 196.0, 246.9)), (36.7, (146.8, 174.6, 220.0)), (32.7, (130.8, 164.8, 196.0)), (38.9, (155.6, 185.0, 233.1))]
for bar in range(int(DUR / (4 * B)) + 1):
    t0 = bar * 4 * B; r, ch = ROOTS[bar % 4]; place(bed, pad(4 * B, ch), t0, 1.3)
    for bo in (0, 2.5): place(bed, s808(r), t0 + bo * B, 0.6)
    for c in (1, 3): place(bed, clap(), t0 + c * B, 0.5)
    for h in range(8): place(bed, hat(), t0 + h * B / 2, 0.5 if h % 2 == 0 else 0.3)
bed[int(DUR * SR):] = 0; fo_ = int(0.6 * SR); e_ = int(DUR * SR); bed[e_ - fo_:e_] *= np.linspace(1, 0, fo_)
def load(p):
    return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-vn", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32).copy()
S = lambda f: os.path.join(LIB, "sfx", f)
click = load(S("synth-click.wav")); wh = [load(S(f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]; hit = load(S("synth-hit.wav"))
for m, s in enumerate(SCENES[1:]):
    place(fx, wh[m % 4], to(s[0]) - 0.05, 0.16); place(fx, rip(), to(s[0]), 0.5)
for s in SCENES:
    for ta, key, *_ in s[3]:
        if key not in ("A", "tape1", "tape2"): place(fx, click, to(ta), 0.25)
for t0 in (8.64, 36.48, 56.64): place(fx, hit, to(t0), 0.4)
riser = load(S("riser-metallic-transition.mp3"))[int(1.0 * SR):int(3.0 * SR)]       # the build-up part (peak at ~2.8 s)
riser[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR), dtype=np.float32)
for t0 in (7.20, 19.44, 45.44, 53.44):                          # risers into the big reveals (he asked, from his library)
    place(fx, riser, to(t0) - len(riser) / SR, 0.3); place(fx, hit, to(t0), 0.4)
place(fx, load(S("cash-ding.mp3")), to(19.44), 0.3); place(fx, load(S("camera-shutter-short.mp3")), to(5.36), 0.35)
for a, b, txt, *_ in TYPED:
    for j in range(len(txt)): place(fx, click, to(a + (b - a) * j / len(txt)), 0.08)
src = load(f"{WORK}/v.mp4"); voice = []; prev = 0.0; n_ = int(0.015 * SR)
for a, b in GAPS + [(SRC, SRC)]:
    seg = src[int(prev * SR):int(min(a, SRC) * SR)].copy()
    if len(seg) > 2 * n_: seg[:n_] *= np.linspace(0, 1, n_); seg[-n_:] *= np.linspace(1, 0, n_)
    voice.append(seg); prev = min(b, SRC)
voice = np.concatenate(voice); ref = np.sqrt(np.mean(voice ** 2))
mix = np.zeros(L, np.float32); mix[:len(voice)] += voice
mix += bed * (ref * 0.28 / (np.sqrt(np.mean(bed[:len(voice)] ** 2)) + 1e-9)) + fx * (ref / 0.1)
mix *= 0.21 / (ref + 1e-9)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT],
    input=mix[:int(DUR * SR)].tobytes(), check=True)
print("done", OUT, f"{DUR:.1f}s")
