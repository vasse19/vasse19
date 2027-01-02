"""Voix de Monsieur Vass + musique et bruitages originaux. Sortie : out/mix.wav"""
import json, os, sys
import numpy as np, soundfile as sf, subprocess
from scipy.ndimage import uniform_filter1d
LIB = os.environ['LIB']; sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, limit, whoosh, thump, click, compress
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(HERE + '/timeline.json')); DUR = TL['dur']; N = int(DUR * SR)
rng = np.random.default_rng(5); nz = lambda d: rng.standard_normal(int(d * SR)); S.seed(9); tt = np.arange(N) / SR
rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12))
raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + '/' + TL['voice'], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
CUTS = TL.get('cuts', []); W = lambda t: t - sum(min(max(t - a, 0), b - a) for a, b in CUTS); ok = lambda t: not any(a <= t < b for a, b in CUTS)
seg_, p_ = [], 0
for a, b in CUTS + [[len(raw) / SR, 0]]:
    x = raw[int(p_ * SR):int(a * SR)].copy(); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); x[-k:] *= np.linspace(1, 0, k); seg_.append(x); p_ = b
vo = np.concatenate(seg_); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo = hp(vo, 80); vo = compress(vo / np.abs(vo).max() * .9, thr=.16, ratio=3, att=.004, rel=.12)
act = uniform_filter1d((np.abs(vo) > .02).astype(float), int(.25 * SR)); act = uniform_filter1d((act > .05).astype(float), int(.2 * SR))
vo *= .16 / rms(vo[np.abs(vo) > .02])
# musique, 105 BPM : plus dansante, l'harmonie monte d'une marche à chaque étape
B = 60 / 105; ev = []; E = lambda *a: ev.append(a)
def groove(t0, t1, prog, lv):
    bar = 0
    while t0 + bar * 4 * B < t1 - .1:
        b, ch = prog[bar % len(prog)]; t = t0 + bar * 4 * B
        for k, p, d in ((0, b[0], .7), (.75, b[0], .4), (1.5, b[1], .7), (2.5, b[0], .5), (3.25, b[2], .6)):
            if t + k * B < t1: E(t + k * B, 'jazz_bass', p, d * B, .9, 0, 1.6)
        for k in ((.5, 1.75, 3) if lv < 2 else (.5, 1.25, 2, 2.75, 3.5)):
            for j, p in enumerate(ch):
                if t + k * B < t1: E(t + k * B + j * .008, 'vibraphone', p, .28, .5, -.3 + .2 * j, .5)
        if lv > 0:
            for i, k in enumerate((0, .75, 1.5, 2.25, 3, 3.5)):
                if t + k * B < t1: E(t + k * B, 'marimba', ch[i % len(ch)], .3, .55, .35, .55)
        for k in range(16 if lv else 8):
            q = k * B / (4 if lv else 2)
            if t + q < t1: E(t + q, 'shaker', 'up' if k % 2 else 'down', None, .5 if k % 4 == 0 else .3, .4, .55)
        for k, v in ((0, 'tumba'), (.75, 'conga'), (1.5, 'quinto'), (2.5, 'conga'), (3.25, 'quinto')):
            if t + k * B < t1: E(t + k * B, 'conga', v, None, .65, -.4, .8)
        if lv > 1:
            for k in (1, 3):
                if t + k * B < t1: E(t + k * B, 'claps', 'group', None, .6, .15, .6)
        bar += 1
calm = [(('A1', 'E2', 'G2'), ['C4', 'E4', 'G4']), (('F1', 'C2', 'E2'), ['A3', 'C4', 'E4'])]
up = [(('A1', 'E2', 'G2'), ['C4', 'E4', 'G4']), (('F1', 'C2', 'E2'), ['A3', 'C4', 'E4']), (('C2', 'G1', 'B1'), ['E4', 'G4', 'B4']), (('G1', 'D2', 'F2'), ['B3', 'D4', 'G4'])]
groove(W(0), W(3.5), up, 1); groove(W(3.76), W(8.5), up, 1); groove(W(10.05), W(15.2), up, 1); groove(W(15.4), W(20.5), calm, 0); groove(W(21.45), W(23.9), up, 2)
groove(W(24.0), W(28.9), up, 2); groove(W(28.97), W(36.2), up, 2); groove(W(36.35), W(44.6), up, 2); groove(W(44.7), W(48.4), calm, 0); groove(W(52.6), W(57.2), up, 2)
def chord(t, ps, bass, v=.7):
    for j, p in enumerate(ps): E(t + j * .03, 'vibraphone', p, 1.3, v, -.3 + .15 * j, .8)
    E(t, 'jazz_bass', bass, 1.3, .95, 0, 1.6)
chord(W(8.62), ['D4', 'F4', 'A4'], 'D2', .6); chord(W(50.5), ['C4', 'E4', 'G4'], 'C2', .5); chord(W(51.6), ['C4', 'E4', 'G4', 'B4'], 'C2'); chord(W(57.76), ['C4', 'E4', 'G4', 'B4', 'E5'], 'C2'); E(W(57.76), 'claps', 'group', None, .7, 0, .6); E(W(57.76), 'glockenspiel', 'C7', 1, .5, .2, .4)
for t in map(W, filter(ok, (1.44, 20.66, 28.0, 38.45, 42.1, 49.56, 51.6))):
    for j, p in enumerate(['G5', 'C6', 'E6', 'G6']): E(t + j * .06, 'glockenspiel', p, .8, .5, -.2 + .12 * j, .4)
for k in range(18): E(11.5 + k * .11, 'glockenspiel', ['E6', 'G6', 'A6', 'C7'][k % 4], .25, .32, -.3 + .035 * k, .5)
mu = S.render(ev, dur=DUR + 3, master=False)[:N].astype(float); mu = S.room(mu, size=.25, mix=.1); mu *= .075 / rms(mu)
# bruitages
fo = np.zeros((N, 2))
def stamp(v): a = thump(v=1, f=85) * .7; s = hp(nz(.07), 900); a[:len(s)] += s * np.exp(-np.arange(len(s)) / SR / .012) * .35; return a * v
def sheet(v): x = nz(.26); return bp(x, 700, 4500) * np.hanning(len(x)) * .22 * v
for t, v in ((0, 1), (1.44, 1.1), (3.76, .9), (5.28, 1), (7.5, .7), (8.62, 1.2), (10.5, .8), (11.6, .9), (13.15, .6), (13.95, .7), (14.55, 1), (15.5, .7), (16.9, .8), (18.3, .8), (19.26, .7), (20.66, 1.2), (21.5, 1), (22.4, 1.2), (23.25, .8), (24.07, 1), (24.8, 1), (25.83, .8), (26.47, 1.1), (27.99, 1.3), (29.05, .9), (30.0, 1), (31.51, .7), (32.7, .9), (33.6, 1), (34.4, .6), (35.19, .9), (36.4, .9), (38.42, 1.5), (39.48, 1.3), (40.52, .9), (42.1, 1.3), (42.76, .8), (43.45, .7), (45.33, 1), (47.16, .9), (47.8, .8), (48.6, 1), (48.84, .8), (49.56, 1.2), (50.6, .8), (51.6, 1.3), (53.0, .9), (54.98, .6), (56.16, .8), (57.76, 1), (58.56, .7)):
    if ok(t): add(fo, stamp(v), W(t), .55)
for t in (3.6, 10.05, 15.3, 22.2, 23.95, 28.95, 36.3, 44.68, 50.47, 52.6, 57.3): add(fo, sheet(1), W(t), .7)
add(fo, whoosh(.7, 1), W(29.4), .25); add(fo, whoosh(.6, 1), W(37.1), .3); add(fo, whoosh(.5, 1), W(41.3), .3)
for k in range(3): add(fo, bp(nz(.9), 120, 420)[:, None].repeat(2, 1)[:, 0] * np.hanning(int(.9 * SR)) * .28, 16.95 + k * 1.15, .5)   # ronflements
add(fo, click(v=.8) if 'v' in click.__code__.co_varnames else click(), 20.6, .6)
crowd = bp(nz(DUR), 350, 1800) * (1 + .4 * np.sin(tt * 5)) * np.interp(tt, [W(x) for x in (22.1, 22.5, 23.8, 24.1, 41.9, 42.2, 44.4, 44.7)], [0, .16, .15, 0, 0, .12, .09, 0])
fo += crowd[:, None]
quiet = np.interp(tt, [0, DUR - .8, DUR], [1, 1, 0])
duck = 1 - .45 * act
m = vo[:, None] + (mu * duck[:, None] + fo * .5 * (1 - .25 * act)[:, None]) * quiet[:, None] + lp(nz(DUR), 500)[:, None] * .0015
m = np.stack([limit(m[:, c], .7) for c in (0, 1)], 1)
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', m, SR)
A_ = act > .5; print('voix/musique dB', 20 * np.log10(rms(vo[A_]) / rms((mu * duck[:, None])[A_])), 'crête', np.abs(m).max())
