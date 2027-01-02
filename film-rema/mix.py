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
# musique originale, 107 BPM, ré mineur
B = 60 / 107; ev = []; E = lambda *a: ev.append(a)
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
up = [(('D2', 'A1', 'C2'), ['F4', 'A4', 'C5']), (('A#1', 'F2', 'A1'), ['D4', 'F4', 'A4']), (('F1', 'C2', 'E2'), ['C4', 'F4', 'A4']), (('C2', 'G1', 'A#1'), ['C4', 'E4', 'G4'])]
calm = [up[0], up[1]]
for a, b, p, l in ((0, 2.9, calm, 1), (3.0, 4.25, up, 2), (4.45, 7.7, up, 1), (7.95, 9.9, up, 1), (10.05, 13.5, up, 1), (13.7, 15.0, calm, 0), (15.1, 16.35, up, 2), (17.26, 20.0, up, 2), (20.2, 21.95, calm, 1), (22.2, 23.9, up, 1), (24.03, 25.35, up, 2), (25.55, 27.85, up, 2), (28.0, 29.45, up, 2), (29.7, 31.4, calm, 1), (31.5, 36.2, up, 2), (36.45, 38.8, calm, 0), (39.05, 44.1, up, 2)): groove(a, b, p, l)
def chord(t, ps, bass, v=.7):
    for j, p in enumerate(ps): E(t + j * .03, 'vibraphone', p, 1.3, v, -.3 + .15 * j, .8)
    E(t, 'jazz_bass', bass, 1.3, .95, 0, 1.6)
chord(16.49, ['F4', 'A4', 'C5'], 'F1', .7); chord(44.6, ['C4', 'F4', 'A4', 'C5', 'E5'], 'F1'); E(44.6, 'claps', 'group', None, .7, 0, .6); E(44.6, 'glockenspiel', 'C7', 1, .5, .2, .4)
for t in (2.97, 12.48, 16.49, 21.34, 24.8, 28.0, 31.9, 33.48):
    for j, p in enumerate(['A5', 'C6', 'F6', 'A6']): E(t + j * .06, 'glockenspiel', p, .8, .5, -.2 + .12 * j, .4)
for k in range(20): E(29.8 + k * .1, 'glockenspiel', ['D6', 'F6', 'A6', 'C7'][k % 4], .25, .22 + .008 * k, -.3 + .03 * k, .5)
for k in range(6): E(12.55 + k * .14, 'glockenspiel', ['A6', 'C7'][k % 2], .2, .3, .4 - .15 * k, .5)
mu = S.render(ev, dur=DUR + 3, master=False)[:N].astype(float); mu = S.room(mu, size=.25, mix=.1); mu *= .075 / rms(mu)
# bruitages
fo = np.zeros((N, 2))
def stamp(v): a = thump(v=1, f=85) * .7; s = hp(nz(.07), 900); a[:len(s)] += s * np.exp(-np.arange(len(s)) / SR / .012) * .35; return a * v
def sheet(v): x = nz(.26); return bp(x, 700, 4500) * np.hanning(len(x)) * .22 * v
for t, v in ((0, 1), (1.93, .8), (2.97, 1.3), (3.55, .7), (4.45, .9), (5.5, 1), (7.04, .6), (7.95, .8), (8.68, .8), (10.08, .7), (10.78, .8), (12.48, 1.3), (13.8, .9), (14.33, .7), (15.14, .8), (15.7, 1), (16.49, 1.5), (17.26, .9), (18.3, .8), (20.2, .8), (21.34, 1.2), (22.2, .7), (22.97, 1), (24.03, .9), (24.8, 1.5), (25.58, .6), (26.0, 1.1), (27.37, .7), (28.0, 1.4), (29.75, .8), (31.5, 1), (31.9, 1.5), (32.55, .6), (33.48, 1.2), (34.84, .9), (36.46, .7), (37.12, .8), (37.5, .5), (39.06, .7), (39.64, .9), (40.34, 1.1), (40.9, 1.1), (41.97, .6), (43.0, .8), (44.6, 1), (45.46, .7)): add(fo, stamp(v), t, .55)
for t in (4.25, 7.75, 9.92, 13.55, 17.08, 22.0, 25.4, 29.5, 33.3, 36.25, 38.85, 44.2): add(fo, sheet(1), t, .7)
for t in (4.9, 15.05, 18.9, 26.0): add(fo, whoosh(.6, 1), t - .1, .28)
crowd = bp(nz(DUR), 350, 1800) * (1 + .4 * np.sin(tt * 5)) * np.interp(tt, [2.9, 3.1, 4.1, 4.3, 22.9, 23.2, 25.2, 25.5, 27.9, 28.2, 29.3, 29.6, 31.8, 32.1, 35.9, 36.3], [0, .1, .1, 0, 0, .13, .12, 0, 0, .12, .1, 0, 0, .16, .12, 0])
fo += crowd[:, None]
quiet = np.interp(tt, [0, DUR - .8, DUR], [1, 1, 0])
duck = 1 - .45 * act
m = vo[:, None] + (mu * duck[:, None] + fo * .5 * (1 - .25 * act)[:, None]) * quiet[:, None] + lp(nz(DUR), 500)[:, None] * .0015
m = np.stack([limit(m[:, c], .7) for c in (0, 1)], 1)
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', m, SR)
A_ = act > .5; print('voix/musique dB', 20 * np.log10(rms(vo[A_]) / rms((mu * duck[:, None])[A_])), 'crête', np.abs(m).max())
