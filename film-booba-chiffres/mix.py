"""Voix de Monsieur Vass + musique et bruitages originaux. Sortie : out/mix.wav"""
import json, os, sys
import numpy as np, soundfile as sf, subprocess
from scipy.ndimage import uniform_filter1d
LIB = os.environ['LIB']; sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, limit, whoosh, thump, click, compress
HERE = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(HERE + '/timeline.json')); DUR = TL['dur']; N = int(DUR * SR)
F = lambda t: np.interp(t, *zip(*TL['warp']))            # temps des scènes → temps du film
V = lambda s: s + sum(g for a, g in TL['gaps_scenes'] if s > a)
rng = np.random.default_rng(5); nz = lambda d: rng.standard_normal(int(d * SR)); S.seed(9); tt = np.arange(N) / SR
rms = lambda x: float(np.sqrt(np.mean(x ** 2) + 1e-12))
# voix : silence allongé avant « Attends »
raw = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', HERE + '/' + TL['voice'], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
parts, p = [], 0
for a, g in TL['gaps']:
    i = int(a * SR); seg = raw[p:i].copy(); n = int(.02 * SR); seg[-n:] *= np.linspace(1, 0, n); parts += [seg, np.zeros(int(g * SR))]; p = i
vo = np.concatenate(parts + [raw[p:]]); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo = hp(vo, 80); vo = compress(vo / np.abs(vo).max() * .9, thr=.16, ratio=3, att=.004, rel=.12)
act = uniform_filter1d((np.abs(vo) > .02).astype(float), int(.25 * SR)); act = uniform_filter1d((act > .05).astype(float), int(.2 * SR))
vo *= .16 / rms(vo[np.abs(vo) > .02])
# musique, 100 BPM
B = .6; ev = []; E = lambda *a: ev.append(a)
def groove(t0, t1, prog, lift):
    bar = 0
    while t0 + bar * 4 * B < t1 - .1:
        b, ch = prog[bar % len(prog)]; t = t0 + bar * 4 * B
        for k, p, d in ((0, b[0], .9), (1.5, b[0], .4), (2, b[1], .9), (3.5, b[2], .4)):
            if t + k * B < t1: E(t + k * B, 'jazz_bass', p, d * B, .85, 0, 1.5)
        for k in ((.5, 2.5) if not lift else (.5, 1.5, 2.5, 3.5)):
            for j, p in enumerate(ch):
                if t + k * B < t1: E(t + k * B + j * .008, 'vibraphone', p, .3, .5, -.3 + .2 * j, .5)
        for k in range(8):
            if t + k * B / 2 < t1: E(t + k * B / 2, 'shaker', 'up' if k % 2 else 'down', None, .5 if k % 2 == 0 else .35, .4, .6)
        for k, v in ((0, 'tumba'), (1.5, 'conga'), (2.5, 'quinto'), (3.5, 'conga')):
            if t + k * B < t1: E(t + k * B, 'conga', v, None, .6, -.4, .8)
        if lift:
            for k in (1, 3):
                if t + k * B < t1: E(t + k * B, 'claps', 'group', None, .6, .15, .6)
        bar += 1
dark = [(('D2', 'A1', 'C2'), ['D4', 'F4', 'C5']), (('D2', 'A1', 'C2'), ['D4', 'F4', 'C5']), (('A#1', 'F2', 'A1'), ['D4', 'F4', 'A4']), (('A1', 'E2', 'C#2'), ['C#4', 'G4', 'A#4'])]
light = [(('F1', 'C2', 'E2'), ['A3', 'C4', 'E4']), (('G1', 'D2', 'F2'), ['B3', 'D4', 'F4']), (('A1', 'E2', 'G2'), ['C4', 'E4', 'G4']), (('C2', 'G1', 'E2'), ['C4', 'E4', 'B4'])]
groove(0, F(27.9), dark, False); groove(F(V(30.62)), F(V(43.4)), light, True); groove(F(V(46.7)), F(V(52.9)), light, True)
E(F(27.95), 'jazz_bass', 'D1', 1.6, .8, 0, 1.5)
for t, p in ((V(43.5), 'E1'), (V(45.85), 'A1')): E(F(t), 'jazz_bass', p, 1.6, .9, 0, 1.5)
f = F(V(52.97))
for j, p in enumerate(['F3', 'C4', 'E4', 'A4']): E(f + j * .02, 'vibraphone', p, 1.2, .6, -.3 + .2 * j, .7)
E(f, 'jazz_bass', 'F1', 1.1, .9, 0, 1.5); g = F(V(55.0))
for j, p in enumerate(['C4', 'E4', 'G4', 'B4', 'E5']): E(g + j * .03, 'vibraphone', p, 1.4, .75, -.3 + .15 * j, .8)
E(g, 'jazz_bass', 'C2', 1.4, .95, 0, 1.6); E(g, 'claps', 'group', None, .7, 0, .6); E(g, 'glockenspiel', 'C7', 1, .5, .2, .4)
# piles : chaque album tombe plus bas ; diamant et platine : montée claire
for (t, d), p in zip(((11.3, 1.25), (15.05, .92), (18.2, .57), (21.2, .46)), ('D5', 'A4', 'F4', 'D4')): E(F(t + d * .8), 'marimba', p, .6, .8, 0, .9)
for j, p in enumerate(['E5', 'G5', 'B5', 'E6']): E(F(V(34.7)) + j * .07, 'glockenspiel', p, .8, .5, .1 * j, .4)
for j, p in enumerate(['G5', 'B5', 'D6', 'G6', 'B6', 'D7']): E(F(V(36.85)) + j * .055, 'glockenspiel', p, .9, .55, -.2 + .1 * j, .45)
mu = S.render(ev, dur=DUR + 3, master=False)[:N].astype(float); mu = S.room(mu, size=.25, mix=.1); mu *= .075 / rms(mu)
# bruitages
fo = np.zeros((N, 2))
def stamp(v): a = thump(v=1, f=85) * .7; s = hp(nz(.07), 900); a[:len(s)] += s * np.exp(-np.arange(len(s)) / SR / .012) * .35; return a * v
def sheet(v): x = nz(.26); return bp(x, 700, 4500) * np.hanning(len(x)) * .22 * v
for t, v in ((0, 1), (1.72, .6), (2.62, .7), (4.9, 1.2), (24.4, .7), (26.1, .9), (28.85, .8), (30.62, 1.1), (V(32.25), .6), (V(33), .7), (V(34.7), 1), (V(36.85), 1.1), (V(37.6), .6), (V(41), .7), (V(41.95), 1.1), (V(43.7), .6), (V(45.0), 1.1), (V(45.87), 1), (V(48.3), 1), (V(49.0), 1), (V(50.3), .6), (V(51.55), .8), (V(53.35), 1), (V(54.2), .7)): add(fo, stamp(v), F(t), .55)
for t in (9.65, V(30.62), V(35.35), V(39.15), V(43.44), V(46.7), V(52.95)): add(fo, sheet(1), F(t), .7)
add(fo, whoosh(1.4, 1), F(5.55), .35); add(fo, whoosh(.8, 1), F(6.5), .25, .4); add(fo, whoosh(.9, 1), F(23.1), .35)
for t, d, n in ((11.3, 1.25, 61), (15.05, .92, 39), (18.2, .57, 15), (21.2, .46, 8)):      # un clic par disque
    for k in range(n): add(fo, click(.8 + .3 * k / 61, 1), F(t + d * (1 - (1 - k / n) ** (1 / 3))), .1, rng.uniform(-.3, .3))
rot = lp(nz(DUR), 500) * np.interp(tt, F([27.9, 29.7, 29.75]), [0, .5, 0]) * .25
crowd = bp(nz(DUR), 350, 1800) * (1 + .4 * np.sin(tt * 5)) * np.interp(tt, F([V(39.3), V(42.2), V(43.2), V(43.7)]), [0, .12, .1, 0])
noise_ = bp(nz(DUR), 900, 5000) * np.interp(tt, F([V(43.5), V(44.9), V(45.78), V(45.82)]), [0, .035, .05, 0])
fo += (rot + crowd + noise_)[:, None]
quiet = np.interp(tt, [*F([0, 29.72, 29.78, 30.56, 30.62, V(45.8), V(45.83), V(46.62), V(46.7)]), DUR - .8, DUR], [1, 1, .03, .03, 1, 1, .5, .5, 1, 1, 0])
duck = 1 - .45 * act
m = vo[:, None] + (mu * duck[:, None] + fo * .5 * (1 - .25 * act)[:, None]) * quiet[:, None] + lp(nz(DUR), 500)[:, None] * .0015
m = np.stack([limit(m[:, c], .7) for c in (0, 1)], 1)
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', m, SR)
A_ = act > .5; print('voix/musique dB', 20 * np.log10(rms(vo[A_]) / rms((mu * duck[:, None])[A_])), 'crête', np.abs(m).max())
