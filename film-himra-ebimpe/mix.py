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
vo = raw; vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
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
groove(0, 6.8, up, 1); groove(8.55, 16.9, calm, 0); groove(16.95, 25.35, up, 1); groove(25.4, 33.1, up, 1); groove(33.15, 39.7, up, 2)
groove(43.5, 45.4, calm, 0); groove(45.5, 50.5, up, 2); groove(51.6, 53.6, up, 2); groove(53.65, 57.4, calm, 0); groove(57.42, 63.2, up, 2)
def chord(t, ps, bass, v=.7):
    for j, p in enumerate(ps): E(t + j * .03, 'vibraphone', p, 1.3, v, -.3 + .15 * j, .8)
    E(t, 'jazz_bass', bass, 1.3, .95, 0, 1.6)
chord(6.95, ['A3', 'C4', 'E4', 'G4'], 'A1'); chord(39.92, ['D4', 'F4', 'A4'], 'D2', .5); chord(42.0, ['G3', 'B3', 'D4', 'G4'], 'G1'); chord(63.75, ['C4', 'E4', 'G4', 'B4', 'E5'], 'C2'); E(63.75, 'claps', 'group', None, .7, 0, .6); E(63.75, 'glockenspiel', 'C7', 1, .5, .2, .4)
for j, (t, p) in enumerate(zip((.05, 1.04, 2.4, 3.44, 4.4, 44.9), ('C5', 'D5', 'E5', 'G5', 'C6', 'C6'))): E(t, 'marimba', p, .6, .9, 0, 1); E(t + .05, 'glockenspiel', p, .8, .5, .2, .4)
for t in (14.55, 19.65, 31.79, 48.4, 56.6):
    for j, p in enumerate(['G5', 'C6', 'E6', 'G6']): E(t + j * .06, 'glockenspiel', p, .8, .5, -.2 + .12 * j, .4)
mu = S.render(ev, dur=DUR + 3, master=False)[:N].astype(float); mu = S.room(mu, size=.25, mix=.1); mu *= .075 / rms(mu)
# bruitages
fo = np.zeros((N, 2))
def stamp(v): a = thump(v=1, f=85) * .7; s = hp(nz(.07), 900); a[:len(s)] += s * np.exp(-np.arange(len(s)) / SR / .012) * .35; return a * v
def sheet(v): x = nz(.26); return bp(x, 700, 4500) * np.hanning(len(x)) * .22 * v
for t, v in ((0, 1), (1.04, .7), (2.4, .7), (3.44, .7), (4.4, .8), (5.5, 1), (6.95, .8), (7.8, 1.1), (8.7, .8), (10.36, .7), (11.64, .9), (13.35, 1.4), (14.55, .9), (15.56, .8), (17.08, .7), (17.96, .8), (18.68, .6), (19.65, 1.1), (23.56, .8), (25.55, .7), (27.07, .9), (28.95, .8), (29.7, .8), (30.44, .9), (31.79, 1.2), (33.28, .8), (34.88, .9), (36.0, .7), (36.96, .7), (37.53, .7), (38.09, .7), (38.72, .8), (39.92, .7), (42.0, 1.2), (43.05, .9), (44.48, .8), (44.95, .9), (45.55, 1.3), (48.35, 1), (50.6, 1.5), (51.75, 1.2), (53.99, .6), (54.9, .8), (55.7, .8), (56.6, 1), (57.83, .6), (58.64, .9), (59.99, .9), (60.87, .6), (62.07, .8), (63.75, 1), (64.56, .7)): add(fo, stamp(v), t, .55)
for t in (8.55, 16.95, 25.4, 33.15, 39.75, 43.5, 49.55, 53.65, 55.55, 57.42, 63.3): add(fo, sheet(1), t, .7)
add(fo, whoosh(.9, 1), 12.5, .4); add(fo, whoosh(.5, 1), 14.2, .25); add(fo, whoosh(.6, 1), 31.3, .35); add(fo, whoosh(.9, 1), 49.75, .35); add(fo, whoosh(.7, 1), 44.3, .3)
for k in range(40): add(fo, click(.9, 1), 21.05 + 1.35 * (1 - (1 - k / 40) ** (1 / 3)), .1, rng.uniform(-.3, .3))
crowd = bp(nz(DUR), 350, 1800) * (1 + .4 * np.sin(tt * 5)) * np.interp(tt, [11.4, 13.4, 14.8, 16.8, 17, 31.4, 31.9, 33, 33.2, 45.4, 48.6, 50.4, 50.62, 51.6, 53.4, 53.7, 56.4, 56.9, 57.4], [0, .07, .12, .08, 0, 0, .09, .06, 0, 0, .13, .13, .03, .05, .06, 0, 0, .08, 0])
fo += crowd[:, None]
quiet = np.interp(tt, [0, 39.72, 39.78, 41.9, 42, DUR - .8, DUR], [1, 1, .6, .6, 1, 1, 0])
duck = 1 - .45 * act
m = vo[:, None] + (mu * duck[:, None] + fo * .5 * (1 - .25 * act)[:, None]) * quiet[:, None] + lp(nz(DUR), 500)[:, None] * .0015
m = np.stack([limit(m[:, c], .7) for c in (0, 1)], 1)
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', m, SR)
A_ = act > .5; print('voix/musique dB', 20 * np.log10(rms(vo[A_]) / rms((mu * duck[:, None])[A_])), 'crête', np.abs(m).max())
