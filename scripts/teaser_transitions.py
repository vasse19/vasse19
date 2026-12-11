"""Vertical teaser made only of shots and transitions (no voice, no text, no logo): 16:9 camcorder rushes (interlaced
1080i50, deinterlaced) cropped to 9:16 around the subject, each shot cut on the beat with a small zoom-in, his library
transitions over every cut, a calm synthesized lo-fi beat (no copyright) with whooshes, fade out on the last shot.
Photos (.jpg in RUSHES_DIR) are shots too: a pan across them. Output at 25 fps like the deinterlaced rushes, so no frame is
duplicated (no stutter); rushes are seeked after decoding (input seeking on these .MTS files repeats
the first frame for about a second, which read as a freeze at the start of each shot), and every shot starts early enough in its rush never to run out of frames (no freeze).
usage: teaser_transitions.py RUSHES_DIR OUT.mp4"""
import sys, os, subprocess, numpy as np, cv2

RUSH, OUT = sys.argv[1:3]
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
W, H, FPS = 1080, 1920, 25
BPM = 100; BEAT = 60 / BPM; SEG = 4 * BEAT          # one shot = 4 beats (2.4 s)
# video: (rush, start s, centre of the 9:16 crop as a fraction of the 16:9 width)
# photo: (file.jpg, crop centre at the start, crop centre at the end, zoom at the start, zoom at the end)
SHOTS = [("00747", 0.2, 0.42), ("00740", 9.5, 0.52), ("00741", 2.0, 0.46), ("00743", 1.0, 0.50), ("makan.jpg", 0.53, 0.53, 1.0, 1.12),
         ("00742", 4.0, 0.44), ("00745", 3.0, 0.62), ("livres.jpg", 0.36, 0.62, 1.0, 1.0), ("00744", 0.2, 0.55),
         ("00740", 11.0, 0.52), ("00746", 2.0, 0.45), ("00748", 1.0, 0.50), ("groupe.jpg", 0.18, 0.82, 1.0, 1.0)]
LAST = 1.2                                               # the last shot lasts SEG + LAST and fades out
N_SHOT = len(SHOTS); DUR = N_SHOT * SEG + LAST; N = int(DUR * FPS)

def photo_frames(name, c0, c1, z0, z1, d):
    im = cv2.imread(f"{RUSH}/{name}"); h, w = im.shape[:2]; im = cv2.resize(im, (int(w * H / h), H), interpolation=cv2.INTER_AREA)
    out = []
    for j in range(int(d * FPS) + 1):
        u = j / (d * FPS); u = u * u * (3 - 2 * u); z = z0 + (z1 - z0) * u; cw = int(W / z); ch = int(H / z)
        x = int(min(max((c0 + (c1 - c0) * u) * im.shape[1] - cw / 2, 0), im.shape[1] - cw)); y = (H - ch) // 2
        out.append(cv2.resize(im[y:y + ch, x:x + cw], (W, H), interpolation=cv2.INTER_LINEAR))
    return np.array(out)

def shot_frames(name, t0, cx, d):
    cw = int(1080 * 9 / 16) // 2 * 2; x = int(min(max(cx * 1920 - cw / 2, 0), 1920 - cw))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{RUSH}/{name}.MTS", "-ss", str(t0), "-t", str(d + 0.1), "-an", "-sn", "-vf",
                          f"yadif=0,crop={cw}:1080:{x}:0,scale={W}:{H}:flags=lanczos,unsharp=5:5:0.6,"
                          "eq=contrast=1.07:saturation=1.12:gamma=1.03,colorbalance=rs=0.03:bs=-0.03",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)

def trans(name):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(LIB, "transitions", name), "-vf", f"fps={FPS},scale=-2:{H},crop={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
TR = [(trans("light-flash-23.mp4"), 5 / 23.976), (trans("burn-transition-12.mp4"), 11 / 30), (trans("bw-flash-33.mp4"), 4 / 23.976)]

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "vignette=angle=PI/5,noise=alls=4:allf=t+u,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
    f"{OUT}.v.mp4"], stdin=subprocess.PIPE)
cur = (-1, None)
for n in range(N):
    t = n / FPS; i = min(int(t / SEG), N_SHOT - 1); k = t - i * SEG
    if cur[0] != i:
        d = SEG + (LAST if i == N_SHOT - 1 else 0)
        cur = (i, photo_frames(*SHOTS[i], d) if SHOTS[i][0].endswith(".jpg") else shot_frames(*SHOTS[i], d))
    fr = cur[1]; f = fr[min(int(k * FPS), len(fr) - 1)].astype(np.float32) / 255
    z = 1.0 + (0.05 * k / SEG if not SHOTS[i][0].endswith(".jpg") else 0) + 0.06 * max(0, 1 - k / 0.2) ** 2      # slow push-in + small punch on each cut
    img = cv2.warpAffine(f, cv2.getRotationMatrix2D((W / 2, H / 2), 0, z), (W, H), borderMode=cv2.BORDER_REFLECT)
    for c in range(1, N_SHOT):                                       # a library transition over every cut
        frs, pk = TR[(c - 1) % len(TR)]; j = int(round((t - (c * SEG - pk)) * FPS))
        if 0 <= j < len(frs): img = 1 - (1 - img) * (1 - frs[j].astype(np.float32) / 255)
    if t < 0.5: img *= t / 0.5
    if t > DUR - 1.5: img *= max(0.0, (DUR - t) / 1.5)
    enc.stdin.write((np.clip(img, 0, 1) * 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()

# ---------- calm lo-fi beat (synthesized) ----------
SR = 48000; L = int(DUR * SR); mix = np.zeros(L, np.float32); rng = np.random.default_rng(7)
def place(snd, t, g):
    i0 = int(t * SR); m = min(len(snd), L - i0)
    if m > 0: mix[i0:i0 + m] += snd[:m] * g
def env(d, a=0.005, r=None):
    n = int(d * SR); e = np.exp(-np.arange(n) / SR / (r or d / 4)); e[:int(a * SR)] *= np.linspace(0, 1, int(a * SR)); return e
def keys(freqs, d):
    tt = np.arange(int(d * SR)) / SR; s = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 3) for f in freqs)
    return (s * env(d, 0.01, 1.4) * 0.12).astype(np.float32)
def kick():
    tt = np.arange(int(0.35 * SR)) / SR; return (np.sin(2 * np.pi * (45 + 90 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)).astype(np.float32)
def snare():
    n = int(0.25 * SR); x = rng.standard_normal(n).astype(np.float32); x = np.convolve(x, np.ones(6) / 6, "same"); return x * env(0.25, 0.002, 0.05) * 0.5
def hat():
    n = int(0.06 * SR); x = rng.standard_normal(n).astype(np.float32); x = x - np.convolve(x, np.ones(3) / 3, "same"); return x * env(0.06, 0.001, 0.012) * 0.25
nt = lambda m: 440 * 2 ** ((m - 69) / 12)
CHORDS = [[57, 60, 64, 67], [53, 57, 60, 64], [48, 52, 55, 59], [55, 59, 62, 65]]       # Am7 Fmaj7 Cmaj7 G7
BAR = 4 * BEAT; nbar = int(np.ceil(N_SHOT * SEG / BAR))
for b in range(nbar):
    t0 = b * BAR; place(keys([nt(m) for m in CHORDS[b % 4]], BAR * 1.2), t0, 1.0)
    place(keys([nt(CHORDS[b % 4][0] - 12)], BAR), t0, 1.2)
    if b == 0: continue                                              # first bar: keys only, then the drums come in
    for s in range(8):
        ts = t0 + s * BEAT / 2
        place(hat(), ts + (0.03 if s % 2 else 0), 0.8 if s % 2 == 0 else 0.5)
    for s in (0, 2.5): place(kick(), t0 + s * BEAT, 0.7)
    for s in (1, 3): place(snare(), t0 + s * BEAT, 0.55)
place(keys([nt(m) for m in CHORDS[0]], 3.0), nbar * BAR, 1.0)        # last chord rings out
mix += (rng.standard_normal(L).astype(np.float32) * 0.004)            # light vinyl hiss
def load(p): return np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]), np.float32)
wh = [load(os.path.join(LIB, "sfx", f"whoosh-{m}.mp3")) for m in (1, 2, 3, 4)]
for c in range(1, N_SHOT): place(wh[c % 4], c * SEG - 0.25, 0.18)
mix *= 0.25 / (np.sqrt(np.mean(mix ** 2)) + 1e-9)                # about -14 LUFS after the limiter
fo = int(1.5 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{OUT}.v.mp4", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-filter_complex",
    "[1:a]alimiter=limit=0.89:level=false,aformat=sample_fmts=s16:channel_layouts=stereo[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT], input=mix.tobytes(), check=True)
os.remove(f"{OUT}.v.mp4"); print("done", OUT, f"{DUR:.1f}s")
