"""« Didi B et Tata Diba Diallo mis à pied par la Conspiration » Short in the paper-collage style (his default since
2026-12-30), from his voice note only (no facecam): Didi B and his manager Tata Diba Diallo « mis à pied » by the fans of la
Conspiration; the controversy at Himra's [stade, unclear] where Nomeledje Diby (boss of Diby Production) was seen enjoying
himself; Tata Diba Diallo defended him in a live; the fans got angry at her and at Diby Production artists like TRK, who said
he is « pour la culture » when asked « t'es plus Himra ou Didi B ? »; « laissez les gens kiffer tranquillement, arrêtez de
mettre les émotions ». Photos he sent (Tata Diba Diallo, Nomeledje Diby, TRK, the Diby Production logo) + Himra from the
library, cut out (rembg) in B&W with coloured sticker outlines; crumpled paper, torn strips, stamps, typewriter, handwriting,
small boxed captions, torn-paper transitions, risers from his library into the reveals, logo top left, synthesized beat.
usage: papier_didi_b_tata_diba.py WORK OUT.mp4
  WORK: voix.mp3, new.m4a + nw.json (re-recorded « avait défendu Nomeledje Diby »), w.json + w3.json (Parakeet words), didib_cut.png (assets/artistes/didi-b.jpg), tata_cut.png, nomel_cut.png, trk_cut.png, himra_cut.png, diby.jpg"""
import sys, os, json, subprocess, numpy as np, cv2
from scipy.signal import butter, sosfilt
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from papier_fx import *

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); LIB = os.path.join(REPO, "assets"); FPS = 30
SRC = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{WORK}/voix.mp3"]))
# His re-recording (new.m4a, « avait défendu Nomeledje Diby ») replaces « avait tenu à défendre Nomlesh Jibi » (source 31.80-35.02):
# the new take (0.50-2.62 s of new.m4a) is laid at 31.80 and the rest of the old passage is cut as a gap.
REPL_A, REPL_B, NEW0, NEW1 = 31.80, 35.02, 0.50, 2.62
GAPS = [(6.10, 6.45), (13.30, 13.52), (23.32, 23.72), (28.40, 28.60), (REPL_A + NEW1 - NEW0, REPL_B), (50.53, 50.75), (56.48, 56.68), (64.75, 1e9)]
def to(t): return t - sum(min(max(t - a, 0), b - a) for a, b in GAPS)
def tv(o):
    t = o
    for a, b in GAPS:
        if t >= a: t += b - a
    return t
DUR = to(SRC); N = int(DUR * FPS)

# ---------- words: w.json, with 23.8-41.0 taken from w3.json (the French pass) ----------
ws = [w for w in json.load(open(f"{WORK}/w.json")) if not 23.8 <= w["s"] < 41.0]
ws += [w for w in json.load(open(f"{WORK}/w3.json")) if 23.8 <= w["s"] < 41.0] + [{"w": "manageuse,", "s": 39.16, "e": 39.8}]
ws = [w for w in ws if not REPL_A <= w["s"] < REPL_B]
NEWW = {"Nomeles": "Nomeledje", "Diby.": "Diby."}
ws += [{"w": NEWW.get(w["w"], w["w"]), "s": REPL_A + w["s"] - NEW0, "e": REPL_A + w["e"] - NEW0} for w in json.load(open(f"{WORK}/nw.json"))]
ws.sort(key=lambda w: w["s"])
REN = [(2.64, "Vass"), (8.80, "Diba Diallo"), (12.32, "Conspiration."), (18.22, "Himra,"), (19.58, "Nomeledje"), (20.22, "Diby,"),
       (21.10, "Diby"), (21.58, "Production,"), (25.69, "se sont"), (26.33, "fâchés,"), (27.13, "fans"), (27.61, "Conspiration."),
       (30.89, "Diba Diallo"), (42.52, "Production"), (33.85, "Nomeledje"), (34.57, "Diby,"), (36.65, "Conspiration"), (38.81, "la"), (41.96, "Diby"),
       (49.40, "Himra"), (50.36, "B ?"), (62.64, "donnez"), (63.12, "votre"), (63.28, "avis"), (64.40, "peace !")]
RM = [19.98, 40.50]
NOCAP = [(17.05, 18.20)]                                          # « au stade Bimpe de… »: unclear
words = []
for w in ws:
    if any(abs(w["s"] - t) < 0.05 for t in RM) or any(a <= w["s"] < b for a, b in NOCAP) or w["w"] in ("?", "!"): continue
    w = dict(w)
    for t, txt in REN:
        if abs(w["s"] - t) < 0.05: w["w"] = txt
    words.append(w)
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else SRC
    w["e"] = min(nxt, w["s"] + 0.25 + 0.065 * len(w["w"]))
groups, cur = [], []
for i, w in enumerate(words):
    cur.append(w); nxt = words[i + 1] if i + 1 < len(words) else None
    if len(cur) == 3 or w["w"][-1] in ".,!?…" or nxt is None or nxt["s"] - w["e"] > 0.3: groups.append(cur); cur = []
CAPS = {}
def cap_at(t):
    for g in groups:
        if g[0]["s"] <= t < g[-1]["e"] + 0.05:
            k = max(j for j, w in enumerate(g) if w["s"] <= t); key = (id(g), k)
            if key not in CAPS: CAPS[key] = pil_rgba(caption([w["w"] for w in g], k))
            return CAPS[key]

# ---------- assets ----------
P = {k: paper(c, s) for k, c, s in (("kraft", KRAFT, 11), ("grey", GREY, 12), ("navy", NAVY, 13), ("cream", PAPER, 14))}
LOGO = pil_rgba(Image.open(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png")).convert("RGBA").resize((170, 170), Image.LANCZOS))
BIGLOGO = Image.open(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png")).convert("RGBA").resize((620, 620), Image.LANCZOS)
def cut(n, h): im = Image.open(f"{WORK}/{n}_cut.png"); return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
def T(txt, font, size, col, stroke=0, sc=INK): return text_rgba(txt, font, size, col + (255,), stroke, sc + (255,) if stroke else None)
def live():
    im = Image.new("RGBA", (330, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 329, 119), 22, fill=RED + (255,))
    d.ellipse((28, 38, 72, 82), fill=WHITE + (255,)); t = T("LIVE", ANTON, 82, WHITE); im.alpha_composite(t, (95, (120 - t.height) // 2))
    return shadow(im.rotate(6, expand=True, resample=Image.BICUBIC))
from PIL import ImageDraw
A1, _ = arrow((0, 0), (-120, 150), 0.35, WHITE)
E = {
 "logo": shadow(BIGLOGO), "bv": T("c'est le Big Vass !", HAND, 96, INK), "c_red": circle(720, RED, 1),
 "incr": strip("C'EST INCROYABLE", ANTON, 120, WHITE + (255,), RED, 12),
 "didi": T("DIDI B", ANTON, 230, WHITE, 8, INK), "mana": strip("& SA MANAGEUSE", ANTON, 96, INK + (255,), PAPER, 2),
 "tata": sticker(cut("tata", 900), ORANGE, 16), "tata_s": sticker(cut("tata", 680), ORANGE, 14),
 "didib": sticker(cut("didib", 700), LIME, 14), "didib3": sticker(cut("didib", 620), LIME, 14), "tata_n": T("Tata Diba Diallo", HAND, 100, WHITE), "c_lime": circle(760, LIME, 2),
 "pied": stamp(["MIS À PIED"], RED, 110, -8, 3, CREAM), "fans": T("par les fans de la Conspiration", HAND, 76, WHITE),
 "pole": strip("LA POLÉMIQUE", ANTON, 150, WHITE + (255,), RED, 4), "himra": sticker(cut("himra", 760), LIME, 14),
 "himra_n": T("chez Himra", HAND, 90, WHITE), "nomel": sticker(cut("nomel", 820), ORANGE, 16),
 "nomel_n": T("Nomeledje Diby", HAND, 92, WHITE), "diby": torn_photo(f"{WORK}/diby.jpg", 400, 6, 0, 14, "tb"),
 "enj": strip("EN TRAIN DE S'ENJAILLER", ANTON, 84, INK + (255,), LIME, 5),
 "fache": T("LES FANS", ANTON, 170, INK), "consp": strip("DE LA CONSPIRATION", ANTON, 110, WHITE + (255,), INK, 6),
 "fache2": stamp(["FÂCHÉS"], RED, 150, 7, 7, CREAM), "c_ink": circle(820, INK, 3),
 "live": live(), "tata2": sticker(cut("tata", 860), WHITE, 16), "defend": strip("DÉFEND", ANTON, 130, INK + (255,), GOLD, 8),
 "nomel2": sticker(cut("nomel", 560), RED, 14),
 "contre": T("FÂCHÉS CONTRE", ANTON, 120, WHITE), "lamana": strip("LA MANAGEUSE", ANTON, 120, INK + (255,), ORANGE, 9),
 "artistes": T("+ les artistes de Diby Production", HAND, 74, WHITE), "diby2": torn_photo(f"{WORK}/diby.jpg", 560, 7, 0, 16, "tb"),
 "trk": sticker(cut("trk", 1000), LIME, 16), "trk_t": T("TRK", ANTON, 240, INK, 8, WHITE),
 "cult": stamp(["POUR LA", "CULTURE"], RED, 110, -9, 8, CREAM),
 "himra3": sticker(cut("himra", 620), ORANGE, 14), "vs": T("VS", ANTON, 260, RED, 10, WHITE),
 "didi3": T("DIDI B", ANTON, 150, WHITE, 8, INK), "himra_t": T("HIMRA", ANTON, 150, WHITE, 7, INK),
 "kiffer1": T("LAISSEZ LES GENS", ANTON, 130, INK), "kiffer2": strip("KIFFER TRANQUILLE", ANTON, 130, WHITE + (255,), RED, 10),
 "pardon": stamp(["S'IL VOUS PLAÎT", "PARDON"], RED, 76, 8, 9, CREAM),
 "arr1": T("ARRÊTEZ DE METTRE", ANTON, 120, WHITE), "arr2": strip("LES ÉMOTIONS", ANTON, 170, INK + (255,), GOLD, 11),
 "coeur": T("à cœur…", HAND, 110, WHITE),
 "avis": T("ton avis en commentaire", HAND, 88, INK), "logo2": shadow(BIGLOGO.resize((520, 520))),
}
E = {k: pil_rgba(v) for k, v in E.items()}
E["A1"] = pil_rgba(A1)
def typed(key, txt, size, col, t, t0, t1):
    n = int(len(txt) * min(max((t - t0) / max(t1 - t0, 0.01), 0), 1))
    if n <= 0: return None
    k = (key, n)
    if k not in E: E[k] = pil_rgba(T(txt[:n], TYPE, size, col))
    return E[k]

# ---------- scenes (source time): (t0, paper, items); item = (t, key, cx, cy, anim, rot) ----------
SCENES = [
 (0.00, "kraft", [(0.00, "c_red", 540, 900, "pop", 0), (0.10, "logo", 540, 900, "pop", -3), (2.40, "bv", 540, 1380, "pop", -4)]),
 (3.68, "cream", [(5.04, "incr", 540, 800, "pop", -3)]),
 (6.56, "grey", [(6.56, "didi", 540, 260, "pop", 0), (7.52, "mana", 540, 450, "pop", -2), (6.60, "didib", 300, 1120, "slide", -3),
                 (7.80, "tata_s", 770, 1160, "slide", 3), (8.80, "tata_n", 760, 660, "pop", 6), (10.56, "pied", 540, 1420, "pop", 0)]),
 (11.36, "navy", [(11.36, "c_red", 540, 1000, "pop", 0), (11.50, "tata", 540, 1020, "pop", 0), (11.76, "fans", 540, 330, "pop", -3)]),
 (13.58, "kraft", [(16.70, "pole", 540, 270, "pop", -2), (17.20, "himra", 300, 1120, "slide", -4), (18.22, "himra_n", 300, 640, "pop", -6)]),
 (19.10, "navy", [(19.10, "nomel", 540, 1130, "slide", 0), (19.58, "nomel_n", 540, 330, "pop", -3), (21.10, "diby", 830, 640, "pop", 7),
                  (22.62, "enj", 540, 1480, "pop", -3)]),
 (24.73, "grey", [(24.90, "c_ink", 540, 1050, "pop", 0), (25.45, "fache", 540, 300, "pop", 0), (27.61, "consp", 540, 470, "pop", -2),
                  (26.33, "fache2", 540, 1050, "pop", 0)]),
 (28.65, "kraft", [(29.61, "live", 780, 330, "pop", 0), (30.49, "tata2", 380, 1130, "slide", 0), (32.26, "defend", 700, 700, "pop", -4),
                   (32.90, "nomel2", 790, 1250, "slide", 0)]),
 (35.05, "navy", [(37.61, "contre", 540, 320, "pop", 0), (38.81, "lamana", 540, 490, "pop", -2), (41.08, "artistes", 540, 690, "pop", -3),
                  (41.96, "diby2", 540, 1180, "slide", 4)]),
 (43.08, "cream", [(43.08, "trk", 540, 1150, "slide", 0), (43.40, "trk_t", 540, 300, "pop", -3), (46.36, "cult", 540, 1420, "pop", 0)]),
 (47.08, "grey", [(49.40, "himra3", 280, 1150, "slide", -4), (49.40, "himra_t", 280, 760, "pop", -4), (49.88, "didib3", 800, 1150, "slide", 4),
                  (50.04, "didi3", 800, 760, "pop", 4), (49.88, "vs", 540, 1000, "pop", -6)]),
 (51.28, "kraft", [(54.56, "kiffer1", 540, 640, "pop", 0), (55.20, "kiffer2", 540, 830, "pop", -2), (53.44, "pardon", 540, 1250, "pop", 0)]),
 (56.72, "navy", [(58.24, "coeur", 760, 560, "pop", -6), (58.96, "arr1", 540, 860, "pop", 0), (59.92, "arr2", 540, 1050, "pop", -3)]),
 (60.96, "cream", [(60.96, "logo2", 540, 950, "pop", 0), (62.64, "avis", 540, 330, "pop", -4)]),
]
TYPED = [(3.68, 5.20, "alors là, franchement…", 1, 540, 400, INK), (47.08, 49.20, "« t'es plus Himra ou Didi B ? »", 10, 540, 300, WHITE),
         (51.28, 53.20, "non, les gens là…", 11, 540, 330, INK), (57.04, 58.20, "vous prenez cette histoire", 12, 540, 420, WHITE)]
def scene(t): return max(j for j, s in enumerate(SCENES) if s[0] <= t)

def draw_scene(i, t):
    t0, bgk, items = SCENES[i]; img = P[bgk].copy(); t1 = SCENES[i + 1][0] if i + 1 < len(SCENES) else 1e9
    for ta, key, cx, cy, anim, rot in items:
        kk = t - ta
        if kk < 0: continue
        el = E[key]; drift = 1 + 0.02 * min((t - t0) / 4, 1)
        if anim == "pop": paste(img, el, cx, cy, pop(kk, 0.3 if key.startswith("c_") else 0.2) * drift, 1, rot)
        elif anim == "slide": e = ease(kk / 0.4); paste(img, el, cx, cy + (1 - e) * 1300, drift, 1, rot * e)
    for a, b, txt, ki, cx, cy, col in TYPED:
        if t0 <= a < t1:
            el = typed(ki, txt, 60, col, t, a, b)
            if el is not None: paste(img, el, cx, cy)
    if i == 2 and t >= 8.80: paste(img, E["A1"], 720, 820, 1, min((t - 8.80) / 0.2, 1))
    return img

TEAR = np.asarray(torn_mask(W, 160, 11, "t", 22), np.float32)[..., None] / 255
def compose(t):
    i = scene(t); img = draw_scene(i, t); k = t - SCENES[i][0]
    if i > 0 and k < 0.32:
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

if os.environ.get("STILLS"):
    for t in map(float, os.environ["STILLS"].split()):
        cv2.imwrite(f"{WORK}/still_{t:05.2f}.jpg", (np.clip(compose(t), 0, 1)[..., ::-1] * 255).astype(np.uint8))
    sys.exit()
VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "noise=alls=2:allf=t+u,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19", VIDEO_ONLY], stdin=subprocess.PIPE)
for n in range(N):
    enc.stdin.write((np.clip(compose(tv(n / FPS)), 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- sound: voice as recorded (blanks cut) + synthesized beat (low) + paper sounds, pops, risers ----------
SR = 48000; L = int(DUR * SR) + SR; bed = np.zeros(L, np.float32); fx = np.zeros(L, np.float32)
def place(buf, snd, t, g):
    i0 = max(int(t * SR), 0); n = min(len(snd), len(buf) - i0)
    if n > 0: buf[i0:i0 + n] += snd[:n] * g
tt = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(31)
def filt(x, kind, f): return sosfilt(butter(4, f, kind, fs=SR, output="sos"), x).astype(np.float32)
def s808(f, d=0.6):
    t_ = tt(d); fr = f * (1 + 1.6 * np.exp(-t_ * 28)); return (np.tanh(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t_ / 0.3) * 2.2) * 0.8).astype(np.float32)
def clap():
    t_ = tt(0.3); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 22).astype(np.float32), "bandpass", [900, 5000]) * 0.5
def hat(d=0.05): t_ = tt(d); return filt(rng.normal(0, 1, len(t_)).astype(np.float32) * np.exp(-t_ * 70).astype(np.float32), "highpass", 7000) * 0.22
def pad(d, freqs):
    t_ = tt(d); x = sum(np.sin(2 * np.pi * f * t_) for f in freqs); env = np.minimum(1, t_ / 0.3) * np.minimum(1, (d - t_) / 0.3)
    return (x * env * 0.05).astype(np.float32)
def rip():
    t_ = tt(0.32); n = rng.normal(0, 1, len(t_)).astype(np.float32) * (rng.random(len(t_)) > 0.7)
    return filt(n * np.minimum(1, t_ / 0.03).astype(np.float32) * np.exp(-t_ * 7).astype(np.float32), "bandpass", [1500, 7000]) * 0.9
B = 60 / 100; ROOTS = [(36.7, (146.8, 174.6, 220.0)), (41.2, (164.8, 196.0, 246.9)), (32.7, (130.8, 164.8, 196.0)), (38.9, (155.6, 185.0, 233.1))]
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
    for ta, key, *_ in s[2]:
        if not key.startswith("c_"): place(fx, click, to(ta), 0.25)
riser = load(S("riser-metallic-transition.mp3"))[int(1.0 * SR):int(3.0 * SR)]
riser[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR), dtype=np.float32)
for t0 in (10.56, 16.70, 49.88, 58.96):                          # risers into the big reveals
    place(fx, riser, to(t0) - len(riser) / SR, 0.3); place(fx, hit, to(t0), 0.4)
for t0 in (26.33, 46.36, 53.44): place(fx, hit, to(t0), 0.35)
for a, b, txt, *_ in TYPED:
    for j in range(len(txt)): place(fx, click, to(a + (b - a) * j / len(txt)), 0.08)
src = load(f"{WORK}/voix.mp3"); voice = []; prev = 0.0; n_ = int(0.015 * SR)
new = load(f"{WORK}/new.m4a")[int(NEW0 * SR):int(NEW1 * SR)]; old = src[int(REPL_A * SR):int(REPL_B * SR)]
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 0.01] ** 2)) + 1e-9
new = new * (rms(old) / rms(new)); f_ = int(0.01 * SR); new[:f_] *= np.linspace(0, 1, f_); new[-f_:] *= np.linspace(1, 0, f_)
src[int(REPL_A * SR):int(REPL_A * SR) + len(new)] = new           # his new take, loudness matched to the original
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
