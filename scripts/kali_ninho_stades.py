"""Video from a voice note (« Ninho : 6 Stades de France »): no face-cam, full motion design in the Kali Muscle style,
built on kali_vocal.py. B-roll: Ninho's two announcement clips (stades.mp4 16:9, dates2.mp4 9:16), muted, credited.
His voice (silences cut, -14 LUFS) drives a pulsing Monsieur Vass logo and a waveform; photos, covers and his clips
follow what he says; neon word captions all along; burns, risers, clicks; 3D hook and cards; end card.
Clip watermarks are blurred and the account credited on screen.
usage: kali_ninho_stades.py WORK OUT.mp4   (WORK holds src.mp3, w.json, stades.mp4, dates2.mp4)"""
import sys, os, json, subprocess, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kali_fx import W, H, FPS, LIB, ANTON, YEL, RED, WHT, GRN, GOLD, paste, neon, stack, typewriter, rgba_file, glow_rgba, bg, block

WORK, OUT = sys.argv[1:3]
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SR = 48000
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/src.mp3", "-ac", "1", "-ar", "16000", f"{WORK}/a16.wav"], check=True)
au, sr16 = sf.read(f"{WORK}/a16.wav"); END = len(au) / sr16

# ---------- transcript + his corrections (source seconds) ----------
words = sorted(json.load(open(f"{WORK}/w.json")), key=lambda w: w["s"])
def near(t): return min(words, key=lambda w: abs(w["s"] - t))
def ren(t, txt): near(t)["w"] = txt
def rm(t):
    global words; x = near(t); words = [w for w in words if w is not x]
for t in (37.8, 0.9): rm(t)                       # « puis » heard after « Ciao », lone « ! »
ren(0.0, "Yes !"); ren(3.0, "Ninho,"); ren(3.84, "Vass"); ren(4.16, "va vous"); ren(6.0, "Ninho")
for w in words:
    if w["w"] == "vabiller": w["w"] = "La billetterie"
words = sorted(words + [{"w": "4", "s": 7.22}], key=lambda w: w["s"])   # « 4 » missed by the ASR (Whisper hears it)
words = [w for w in words if w["s"] < END]
for i, w in enumerate(words):
    nxt = words[i + 1]["s"] if i + 1 < len(words) else END
    w["e"] = min(nxt, w["s"] + 0.12 + 0.065 * len(w["w"]))
NOCAP = [(36.55, END)]                          # « bientôt disponible. Ciao » under the end card

# ---------- silences out (audio only) ----------
hop = int(0.02 * sr16)
db = 20 * np.log10(np.array([np.sqrt(np.mean(au[i:i + hop] ** 2)) for i in range(0, len(au) - hop, hop)]) + 1e-9)
db = np.convolve(db, np.ones(3) / 3, mode="same")
keep = db >= np.median(db) - 10
i = 0
while i < len(keep):
    if not keep[i]:
        j = i
        while j < len(keep) and not keep[j]: j += 1
        if (j - i) * 0.02 < 0.16: keep[i:j] = True
        else: keep[i:i + 3] = True; keep[max(j - 3, i):j] = True
        i = j
    else: i += 1
keep[int(21.95 / 0.02):int(23.15 / 0.02)] = False   # « c'est un truc de ouf » said twice
keep[int(36.5 / 0.02):] = True
runs = []
for k, v in enumerate(keep):
    if v:
        if runs and runs[-1][1] == k: runs[-1][1] = k + 1
        else: runs.append([k, k + 1])
segs = [[a * 0.02, b * 0.02] for a, b in runs if (b - a) * 0.02 >= 0.12]
segs[-1][1] = END
fc = [f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st={b-a-0.012:.3f}:d=0.012[a{n}]" for n, (a, b) in enumerate(segs)]
fc.append("".join(f"[a{n}]" for n in range(len(segs))) + f"concat=n={len(segs)}:v=0:a=1[a]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{WORK}/src.mp3", "-filter_complex", ";".join(fc), "-map", "[a]",
                "-ar", str(SR), "-ac", "1", f"{WORK}/voice_cut.wav"], check=True)
def R(t):
    acc = 0.0
    for a, b in segs:
        if t < a: return acc
        if t < b: return acc + t - a
        acc += b - a
    return acc
DUR = sum(b - a for a, b in segs); N = int(DUR * FPS)
print(f"{len(segs)} segments, {DUR:.1f}s (from {END:.1f}s)", flush=True)
voice = sf.read(f"{WORK}/voice_cut.wav")[0]
lvl = np.array([np.sqrt(np.mean(voice[int(i / FPS * SR):int((i + 1) / FPS * SR)] ** 2) + 1e-12) for i in range(N)])
lvl = np.clip(lvl / (np.percentile(lvl, 95) + 1e-9), 0, 1.2)

# ---------- graphics ----------
def popk(t, t0): return 1 + 0.3 * max(0, 1 - max(t - t0, 0) / 0.12) ** 2
def settle(k): return (1.1 - 0.1 * min(max(k, 0) / 0.3, 1) ** 0.4) * (1 + 0.03 * max(k, 0))
def card(path, width, rim):
    im = cv2.imread(path); s = width / im.shape[1]
    c = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
    c = cv2.addWeighted(c, 1.4, cv2.GaussianBlur(c, (0, 0), 2), -0.4, 0)
    c[:7] = c[-7:] = c[:, :7] = c[:, -7:] = rim[::-1]
    return glow_rgba(np.dstack([c[..., ::-1].astype(np.float32) / 255, np.ones(c.shape[:2], np.float32)]), rim, 26, 1.1)
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
_em = {}
def emoji(ch, size):
    if (ch, size) not in _em:
        f = ImageFont.truetype(EMOJI, 109); im = Image.new("RGBA", (160, 160)); ImageDraw.Draw(im).text((20, 15), ch, font=f, embedded_color=True)
        im = im.crop(im.getbbox()); im = im.resize((size, int(size * im.height / im.width)), Image.LANCZOS)
        _em[(ch, size)] = np.asarray(im).astype(np.float32) / 255
    return _em[(ch, size)]
logo = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 210)
END_LOGO = rgba_file(os.path.join(REPO, "showreel/assets/logos/monsieur-vass.png"), 640)
CARDS = [(0.0, R(1.15), "6 STADES", "DE FRANCE", "hook", 1150), (R(30.95), R(33.85), "C'EST", "HISTORIQUE", "card", 960),
         (R(36.55), DUR, "LE BIG", "VASS", "end", 1370)]
card_img = [block(c[2], c[3], 1040, {"hook": 820, "end": 700}.get(c[4], 1000)) for c in CARDS]

# Ninho's clips, muted: 16:9 one either centre-cropped ("crop") or shown whole and larger over its blurred copy ("fit");
# the vertical one full screen. `hold` freezes the last frame before a given clip time (the old 19 → 22 date card is never shown).
_vc = {}
def vclip(key, path, src_t, mode, hold=None):
    st = _vc.get(key)
    if st is None:
        if mode == "crop": vf = f"scale=-2:{H},crop={W}:{H}"
        elif mode == "fit": vf = (f"split[p][q];[p]scale=-2:{H},crop={W}:{H},boxblur=26,eq=brightness=-0.3[bgv];"
                                  f"[q]scale=1300:-2,crop={W}:ih[fg];[bgv][fg]overlay=0:(H-h)/2-80")
        else: vf = f"scale={W}:{H}"
        cmd = ["ffmpeg", "-v", "error", "-ss", str(src_t)] + (["-t", str(hold - src_t)] if hold else []) + ["-i", path, "-an",
               "-filter_complex", vf + ",eq=contrast=1.05:saturation=1.08", "-r", str(FPS), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
        st = _vc[key] = {"p": subprocess.Popen(cmd, stdout=subprocess.PIPE), "last": None}
    buf = st["p"].stdout.read(W * H * 3)
    if len(buf) == W * H * 3: st["last"] = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    return st["last"].copy()
def credit(img):
    im, _ = neon("IMAGES : NINHO · STADE DE FRANCE", 38, WHT); paste(img, im, W / 2, 1890, 1.0, 0.85)
def shade(img, y0, y1, k=0.55):                                  # darken a band so neon text reads over footage
    img[y0:y1] *= k

A, V = f"{WORK}/stades.mp4", f"{WORK}/dates2.mp4"
SCENES = [  # (start, end, name) in source seconds; every moment has one
    (0.0, 4.70, "intro"), (4.70, 8.95, "quatre"), (8.95, 13.0, "dates"), (13.0, 19.5, "ajout"), (19.5, 23.15, "ouf"),
    (23.15, 26.1, "manager"), (26.1, 30.0, "compteur"), (30.0, 33.85, "historique"), (33.85, 36.55, "avis"), (36.55, END + 1, "end")]
SC = [(R(a), R(b), n) for a, b, n in SCENES]
def scene(t, i):
    for a, b, n in SC:
        if a <= t < b: return a, n
    return SC[-1][0], SC[-1][2]
def popk(t, t0): return 1 + 0.3 * max(0, 1 - max(t - t0, 0) / 0.12) ** 2
def draw(name, t, k):
    if name == "intro":
        img = vclip("aerien", A, 0.0, "crop"); shade(img, 120, 420)
        typewriter(img, t, R(3.0), "NINHO", 190, YEL, 260, 10)
    elif name == "quatre":                                       # his notebook with the « 4 » circled lands on « 4 dates »
        img = vclip("carnet", A, 29.0 - (7.22 - 4.70) - 0.1, "fit"); shade(img, 120, 460)
        stack(img, t, [(R(7.22), "4 DATES", YEL), (R(8.0), "AU STADE DE FRANCE", WHT)], 120, 230, 150)
    elif name == "dates":                                        # the stadium screen: 20.04 → 21.04 → 22.04, frozen before the old card
        img = vclip("ecran", A, 34.15, "fit", hold=36.9); shade(img, 120, 330)
        typewriter(img, t, R(11.4), "DU 20 AU 23 AVRIL", 115, YEL, 230, 16)
    elif name == "ajout":                                        # official card: 20 → 23 avril, 3 × COMPLET, then 15.04 / 16.04
        img = vclip("carte", V, 16.0 - (16.8 - 13.0), "full")
        stack(img, t, [(R(14.0), "+ 2 DATES", RED)], 150, 230, 0)
    elif name == "ouf":
        img = vclip("scene", A, 5.6, "crop"); shade(img, 120, 460)
        stack(img, t, [(R(20.9), "UN TRUC", WHT), (R(21.2), "DE OUF", RED)], 170, 230, 170)
        if t >= R(21.4): paste(img, emoji("🤯", 170), W / 2, 760, popk(t, R(21.4)))
    elif name == "manager":                                      # the manager's message on the phone
        img = vclip("tel", V, 8.2, "full"); shade(img, 120, 470)
        stack(img, t, [(R(24.6), "LE 20 AVRIL", WHT), (R(25.4), "PRESQUE COMPLET", YEL)], 120, 230, 150)
    elif name == "compteur":
        img = bg("red", t)
        n = 4 + (t >= R(28.5)) + (t >= R(29.15))
        num, _ = neon(str(n), 560, YEL); paste(img, num, W / 2, 820, popk(t, R(28.5) if n == 5 else R(29.15) if n == 6 else 0))
        stack(img, t, [(R(26.9), "ENCORE 2 DATES", WHT)], 110, 300, 0)
        stack(img, t, [(R(29.15), "STADES DE FRANCE", GOLD)], 120, 1260, 0)
    elif name == "historique":
        img = vclip("foule", A, 2.5, "crop") * 0.8
        stack(img, t, [(R(32.7), "POUR UN RAPPEUR", WHT), (R(33.2), "FRANÇAIS", YEL)], 110, 1300, 140)
    elif name == "avis":
        img = bg("black", t)
        stack(img, t, [(R(34.0), "DONNEZ VOTRE AVIS", WHT), (R(34.8), "EN COMMENTAIRE", YEL)], 120, 560, 160)
        if t >= R(35.0): paste(img, emoji("💬", 190), W / 2, 950, popk(t, R(35.0)))
        stack(img, t, [(R(35.95), "BILLETTERIE BIENTÔT DISPO", GOLD)], 90, 1250, 0)
        return img
    else:
        return bg("red", t) * 0.6
    if name not in ("compteur",): credit(img)
    return img

# ---------- captions (neon Anton, one word at a time, y 1660) ----------
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
ass = [f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: G,Anton,150,&H6000E5FF,&H0000E5FF,&H8000C8FF,&H00000000,0,0,0,0,100,100,1,0,1,10,0,5,40,40,0,1
Style: W,Anton,150,&H0000E5FF,&H0000E5FF,&H00000000,&H99000000,0,0,0,0,100,100,1,0,1,4,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]
key = lambda w: w["w"].lower().strip(",.?!…«» :")
WHITE = {"ninho", "big", "vass", "stade", "france", "2028", "20", "23", "15", "16", "avril"}
REDW = {"ouf", "historique", "six", "4", "deux"}
in_card = lambda t: any(c[0] <= t < c[1] for c in CARDS)
for w in words:
    if any(a <= w["s"] < b for a, b in NOCAP) or not any(a <= w["s"] < b for a, b in segs): continue
    s0, e0 = R(w["s"]), R(w["e"])
    if in_card(s0): continue
    col = r"\c&H002A2AFF&\3c&H002A2AFF&" if key(w) in REDW else (r"\c&H00FFFFFF&\3c&H00FFFFFF&" if key(w) in WHITE else "")
    txt = w["w"].upper().strip(",.?!… ") or w["w"]
    pop = r"\fscx72\fscy72\t(0,90,\fscx108\fscy108)\t(90,150,\fscx100\fscy100)"
    ass.append(f"Dialogue: 0,{ts(s0)},{ts(max(e0, s0 + 0.15))},G,,0,0,0,,{{\\an5\\pos(540,1660){col}\\blur14{pop}}}{txt}")
    ass.append(f"Dialogue: 1,{ts(s0)},{ts(max(e0, s0 + 0.15))},W,,0,0,0,,{{\\an5\\pos(540,1660){col.split(chr(92) + '3c')[0] if col else ''}{pop}}}{txt}")
open(f"{WORK}/caps.ass", "w").write("\n".join(ass) + "\n")

# ---------- render ----------
burn = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, "transitions/burn-transition-12.mp4"), "-vf", f"scale=-2:{H},crop={W}:{H}",
                       "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
BURN = np.frombuffer(burn, np.uint8).reshape(-1, H, W, 3); BURN_PEAK = 11 / FPS
BURN_AT = [R(13.0), R(26.1), R(30.0), R(36.55)]
VIDEO_ONLY = f"{WORK}/video_only.mp4"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", f"noise=alls=3:allf=t+u,ass={WORK}/caps.ass:fontsdir={os.path.dirname(ANTON)},format=yuv420p",
    "-c:v", "libx264", "-preset", "medium", "-crf", "19", VIDEO_ONLY], stdin=subprocess.PIPE)
bars = 48
for i in range(N):
    t = i / FPS; a, name = scene(t, i); k = t - a
    img = draw(name, t, k)
    if k < 0.07 and name != "end": img = np.clip(img + (0.07 - k) / 0.07 * 0.6, 0, 1)
    for ci, c in enumerate(CARDS):
        if not (c[0] <= t < c[1]): continue
        kk = t - c[0]
        if c[4] == "end": img = bg("red", t) * 0.55; paste(img, END_LOGO, W / 2, 700, min(kk / 0.25, 1) * 0.15 + 0.85)
        elif c[4] == "hook": img = img * 0.75
        sc = 0.55 + 0.55 * min(kk / 0.12, 1) - 0.1 * min(max(kk - 0.12, 0) / 0.1, 1)
        paste(img, card_img[ci], W / 2, c[5], sc)
    if name != "end":
        lv = lvl[i]                                                  # presenter: his logo pulses with his voice
        cv2.circle(img, (120, 120), int(108 + 14 * lv), (0.25, 0.75, 1.0), 5, cv2.LINE_AA)
        paste(img, logo, 120, 120, 1.0 + 0.06 * lv)
        for b in range(bars):                                        # waveform under the captions
            j = min(N - 1, max(0, i - bars // 2 + b)); hgt = int(8 + 70 * lvl[j] * (0.6 + 0.4 * np.sin(b * 1.7 + t * 9) ** 2))
            x = int(W / 2 + (b - bars / 2) * 18); img[1780 - hgt // 2:1780 + hgt // 2, x:x + 9] = (0.25, 0.85, 1.0)
    for b_ in BURN_AT:
        kb = int(round((t - (b_ - BURN_PEAK)) * FPS))
        if 0 <= kb < len(BURN): img = 1 - (1 - img) * (1 - BURN[kb].astype(np.float32) / 255)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
    if i % 300 == 0: print(f"frame {i}/{N}", flush=True)
enc.stdin.close(); enc.wait()
for st in _vc.values(): st["p"].stdout.close(); st["p"].kill(); st["p"].wait()

# ---------- sound ----------
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32)
sfx = np.zeros(int(DUR * SR) + SR, np.float32)
def place(snd, t, g):
    i0 = int(t * SR)
    if i0 < 0: snd, i0 = snd[-i0:], 0
    n = min(len(snd), len(sfx) - i0); sfx[i0:i0 + n] += snd[:n] * g
whoosh = load(os.path.join(LIB, "sfx/synth-whoosh.wav")); hit = load(os.path.join(LIB, "sfx/synth-hit.wav"))
click = load(os.path.join(LIB, "sfx/synth-click.wav")); riser = load(os.path.join(LIB, "sfx/riser-metallic-transition.mp3"))
burn_a = load(os.path.join(LIB, "transitions/burn-transition-12.mp4"))
cash = load(os.path.join(LIB, "sfx/cash-ding.mp3")); wh = [load(os.path.join(LIB, f"sfx/whoosh-{n}.mp3")) for n in (1, 2, 3, 4)]
for n_, (a, b, n) in enumerate(SC[1:]): place(wh[n_ % 4], a - 0.25, 0.3)
for c in CARDS: place(hit, c[0], 0.45)
for t0, txt, cps in [(R(3.0), "NINHO", 10), (R(11.4), "DU 20 AU 23 AVRIL", 16)]:
    for j, ch in enumerate(txt):
        if ch != " ": place(click, t0 + j / cps, 0.22)
for t0 in (R(7.22), R(14.0), R(21.2), R(24.6)): place(hit, t0, 0.25)
place(cash, R(28.5) - 0.4, 0.35); place(cash, R(29.15) - 0.4, 0.45)
place(riser, R(30.95) - 2.95, 0.45)
for b_ in BURN_AT: place(burn_a, b_ - BURN_PEAK, 0.5)
sf.write(f"{WORK}/sfx.wav", sfx[:int(DUR * SR)], SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", VIDEO_ONLY, "-i", f"{WORK}/voice_cut.wav", "-i", f"{WORK}/sfx.wav", "-filter_complex",
    "[1:a]highpass=f=70,acompressor=threshold=-22dB:ratio=3:attack=5:release=90:makeup=2dB,loudnorm=I=-14:TP=-1.5:LRA=7,"
    "aresample=48000,asetpts=N/SR/TB[vo];[2:a]aresample=48000,asetpts=N/SR/TB[fx];"
    "[vo][fx]amix=inputs=2:normalize=0:duration=first,volume=1.8dB,alimiter=limit=0.75:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-cutoff", "18000", "-ar", "48000",
    "-movflags", "+faststart", "-shortest", OUT], check=True)
print("done", OUT, flush=True)
