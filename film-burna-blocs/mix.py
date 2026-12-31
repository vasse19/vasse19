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
groove(1.6, 5.9, up, 2); groove(5.95, 9.55, calm, 0); groove(11.4, 15.65, up, 2); groove(15.7, 20.6, up, 1); groove(20.68, 24.0, up, 1)
groove(24.1, 26.8, calm, 0); groove(28.13, 31.75, up, 2); groove(31.82, 37.55, up, 2); groove(37.62, 41.8, up, 1); groove(43.05, 48.1, up, 2)
def chord(t, ps, bass, v=.7):
    for j, p in enumerate(ps): E(t + j * .03, 'vibraphone', p, 1.3, v, -.3 + .15 * j, .8)
    E(t, 'jazz_bass', bass, 1.3, .95, 0, 1.6)
chord(0, ['D4', 'F4', 'A4'], 'D2', .6); chord(9.68, ['D4', 'F4', 'A4'], 'D2', .6); chord(41.95, ['G3', 'B3', 'D4', 'G4'], 'G1'); chord(48.64, ['C4', 'E4', 'G4', 'B4', 'E5'], 'C2'); E(48.64, 'claps', 'group', None, .7, 0, .6); E(48.64, 'glockenspiel', 'C7', 1, .5, .2, .4)
for t in (1.75, 10.35, 19.7, 28.13, 30.45, 36.74, 42.0):
    for j, p in enumerate(['G5', 'C6', 'E6', 'G6']): E(t + j * .06, 'glockenspiel', p, .8, .5, -.2 + .12 * j, .4)
for k in range(14): E(40.25 + k * .055, 'marimba', ['C5', 'D5', 'E5', 'G5', 'A5', 'C6'][k % 6], .3, .6, -.3 + .04 * k, .8)
mu = S.render(ev, dur=DUR + 3, master=False)[:N].astype(float); mu = S.room(mu, size=.25, mix=.1); mu *= .075 / rms(mu)
# bruitages
fo = np.zeros((N, 2))
def stamp(v): a = thump(v=1, f=85) * .7; s = hp(nz(.07), 900); a[:len(s)] += s * np.exp(-np.arange(len(s)) / SR / .012) * .35; return a * v
def sheet(v): x = nz(.26); return bp(x, 700, 4500) * np.hanning(len(x)) * .22 * v
for t, v in ((0, 1.2), (1.75, 1), (4.26, .9), (6.08, .8), (7.28, .8), (8.8, .8), (9.68, 1.3), (10.32, .8), (11.48, .9), (12.6, .9), (13.31, .7), (14.35, .9), (15.79, .9), (16.67, .7), (17.23, .9), (18.44, .6), (18.99, .8), (20.77, .8), (21.9, 1), (22.65, .7), (23.15, .7), (24.4, .9), (25.01, .6), (25.97, .9), (26.4, .7), (27.1, .7), (28.13, 1.5), (30.05, 1.2), (31.09, .7), (31.93, .8), (32.96, 1), (34.3, .8), (35.7, .6), (36.74, 1.1), (37.9, .7), (38.41, .8), (39.6, .7), (40.4, .9), (42.0, 1.2), (43.6, .8), (45.0, .9), (45.85, .6), (47.04, .8), (48.64, 1), (49.52, .7)): add(fo, stamp(v), t, .55)
for t in (1.58, 3.34, 5.95, 11.4, 15.7, 18.35, 20.68, 24.05, 29.08, 31.82, 33.86, 37.62, 43.05, 48.15): add(fo, sheet(1), t, .7)
add(fo, whoosh(.9, 1), .5, .35); add(fo, whoosh(.7, 1), 9.6, .3); add(fo, whoosh(.8, 1), 27.4, .4); add(fo, whoosh(.5, 1), 36.4, .3)
crowd = bp(nz(DUR), 350, 1800) * (1 + .4 * np.sin(tt * 5)) * np.interp(tt, [1.5, 1.9, 5.7, 6, 17, 18.6, 19.8, 20.5, 20.8, 27.9, 28.2, 29, 31.6, 32, 33, 37.4, 37.7], [0, .1, .09, 0, 0, .06, .13, .1, 0, 0, .16, .08, .06, .05, .1, .1, 0])
fo += crowd[:, None]
# sons de jeu : pièces, éclatement en blocs, saut, coffre
def sq(f, d, v=1): x = np.arange(int(d * SR)) / SR; return np.sign(np.sin(2 * np.pi * f * x)) * np.exp(-x / d * 4) * v
def coin(t, v=.1):
    for j, f in enumerate((988, 1319)): add(fo, lp(sq(f, .09 if j == 0 else .3, v), 5000), t + j * .08, 1)
def crash(t):
    for k in range(14): add(fo, bp(nz(.06), 300 + 90 * k, 1500 + 150 * k) * np.exp(-np.arange(int(.06 * SR)) / SR / .015) * 1.1, t + .035 * k + .012 * (k % 3), .5)
    x = np.arange(int(.35 * SR)) / SR; add(fo, lp(np.sign(np.sin(2 * np.pi * (420 * x - 480 * x ** 2))) * np.exp(-x / .14) * .16, 3000), t, 1)
def jump(t): x = np.arange(int(.2 * SR)) / SR; add(fo, lp(np.sign(np.sin(2 * np.pi * (260 * x + 1300 * x ** 2))) * np.exp(-x / .09) * .1, 3500), t, 1)
for t in (8.85, 13.4, 31.09, 35.7, 38.6, 42.0, 45.85, 47.04): coin(t)
for t in (.95, 9.68, 28.13): crash(t)
for t in (.3, 8.8, 19.55, 36.6, 43.6): jump(t)
quiet = np.interp(tt, [0, 26.85, 26.95, 28.08, 28.13, DUR - .8, DUR], [1, 1, .5, .5, 1, 1, 0])
duck = 1 - .45 * act
m = vo[:, None] + (mu * duck[:, None] + fo * .5 * (1 - .25 * act)[:, None]) * quiet[:, None] + lp(nz(DUR), 500)[:, None] * .0015
m = np.stack([limit(m[:, c], .7) for c in (0, 1)], 1)
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', m, SR)
A_ = act > .5; print('voix/musique dB', 20 * np.log10(rms(vo[A_]) / rms((mu * duck[:, None])[A_])), 'crête', np.abs(m).max())
