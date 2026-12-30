"""Musique et bruitages originaux du film (120 BPM). Sortie : out/mix.wav"""
import os, sys
import numpy as np, soundfile as sf
LIB = os.environ['LIB']; sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, limit, whoosh, thump, brown
HERE = os.path.dirname(os.path.abspath(__file__)); DUR = 21.0; N = int(DUR * SR); B = .5
rng = np.random.default_rng(19); nz = lambda d: rng.standard_normal(int(d * SR)); S.seed(4)
ev = []; E = lambda *a: ev.append(a)
# basse : la mineur, puis fa, puis sol ; mi tenu pendant l'impression ; retour la
bass = {0: ['A1', 'A1', 'E2', 'G2'], 1: ['A1', 'C2', 'D2', 'E2'], 2: ['F1', 'F1', 'C2', 'F2'], 3: ['F1', 'A1', 'C2', 'F2'], 4: ['G1', 'G1', 'D2', 'G2'], 5: ['G1', 'B1', 'D2'], 8: ['A1', 'A1', 'E2', 'G2'], 9: ['A1', 'C2', 'E2', 'G2']}
chords = {0: ['A3', 'C4', 'E4', 'G4'], 1: ['A3', 'C4', 'E4', 'G4'], 2: ['A3', 'C4', 'F4', 'E5'], 3: ['A3', 'C4', 'F4', 'E5'], 4: ['B3', 'D4', 'G4', 'A4'], 5: ['B3', 'D4', 'G4', 'A4'], 8: ['A3', 'C4', 'E4', 'B4'], 9: ['A3', 'C4', 'E4', 'B4']}
for bar, notes in bass.items():
    t0 = bar * 4 * B; end = 11.5 if bar == 5 else t0 + 2
    for k, p in enumerate(notes): E(t0 + k * B, 'jazz_bass', p, .46, .85, 0, 1.5)
    if bar != 5: E(t0 + 1.75, 'jazz_bass', notes[-1], .2, .6, 0, 1.2)
    for off in (.25, .75, 1.25) if bar % 2 else (0, .75, 1.25):
        for i, p in enumerate(chords[bar]): E(t0 + off + i * .008, 'vibraphone', p, .3, .55, -.25 + .12 * i, .5)
    for k in range(8):
        if t0 + k * .25 < end: E(t0 + k * .25, 'shaker', 'down' if k % 2 == 0 else 'up', None, .55 if k % 2 else .35, .4, .6)
    if bar >= 2:
        for k, v in ((0, 'tumba'), (1.5, 'quinto'), (2.5, 'conga'), (3, 'quinto'), (3.5, 'conga')):
            if t0 + k * B < end: E(t0 + k * B, 'conga', v, None, .65, -.4, .8)
    if bar >= 4:
        for k in (1, 3):
            if t0 + k * B < end: E(t0 + k * B, 'claps', 'group', None, .7, .15, .7)
# petite mélodie de marimba, une phrase par affiche
for t0, ph in ((0, 'A4 C5 E5 - D5 C5 A4 G4'), (4, 'C5 E5 A5 - G5 E5 C5 A4'), (8, 'D5 G5 B5 - A5 G5 D5 B4'), (16.5, 'A4 C5 E5 G5 A5 G5 E5 -')):
    for k, p in enumerate(ph.split()):
        if p != '-': E(t0 + k * .25 + (1 if t0 < 16 else 0), 'marimba', p, .3, .7, .3, .8)
# impression du micro : une note par encre, qui monte
for t, p in ((12, 'E4'), (12.5, 'G4'), (13, 'B4'), (13.5, 'E5')):
    E(t, 'vibraphone', p, 1.6, .8, 0, .9); E(t, 'marimba', p, .4, .9, .1, .8)
E(12, 'jazz_bass', 'E1', 3.2, .8, 0, 1.5)
for k in range(6): E(14 + k * .25, 'marimba', ['E4', 'B4', 'E5', 'G5', 'B5', 'E6'][k], .25, .55 + .06 * k, -.3 + .12 * k, .8)
E(20, 'jazz_bass', 'A1', 1, .95, 0, 1.6)
for i, p in enumerate(['A3', 'E4', 'G4', 'B4', 'C5']): E(20 + i * .012, 'vibraphone', p, 1, .75, -.3 + .15 * i, .7)
E(20, 'glockenspiel', 'A6', 1, .5, .2, .4); E(20, 'claps', 'group', None, .8, 0, .7)
mu = S.render([e for e in ev if e[0] < DUR], dur=DUR + 3, master=False)[:N].astype(float)
mu = S.room(mu, size=.25, mix=.1)

fo = np.zeros((N, 2)); env = lambda n: np.exp(-np.arange(n) / SR / .012)
def stamp(v): a = thump(v=1, f=88) * .7; s = hp(nz(.07), 900); a[:len(s)] += s * env(len(s)) * .35; return a * v
def squeegee(v): x = nz(.2); return bp(x, 700, 4200) * np.hanning(len(x)) * .2 * v
def boing(v): d = .22; t = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * (95 * t + 9 * np.exp(-t * 18))) * np.exp(-t * 20) + hp(nz(d), 1200) * np.exp(-t * 180) * .25) * v
add(fo, stamp(1), 0, .9)
for t in (4, 8): add(fo, stamp(.8), t, .8); add(fo, squeegee(1), t + .02, .8, -.3)
for t in (3, 7, 11): add(fo, whoosh(1.0, 1), t, .5)                       # plongées
for k in range(1, 7): add(fo, boing(.85), 8 + k * B, .8)                    # rebonds
for i, t in enumerate((12, 12.5, 13, 13.5)): add(fo, squeegee(1.1), t - .06, .9, -.4 + .25 * i); add(fo, stamp(.75 + .08 * i), t, .8)
add(fo, whoosh(.9, 1), 16, .5); add(fo, stamp(1.1), 16.5, 1.0); add(fo, stamp(.6), 17, .8)
tt = np.arange(N) / SR
crk = np.zeros(N); idx = rng.integers(0, 4 * SR, 70); crk[idx] = rng.uniform(.2, 1, 70); crk = bp(crk, 1500, 6000) * 1.5   # vinyle
prj = np.zeros(N)
for t in np.arange(4.1, 7.4, 1 / 12): c = hp(nz(.012), 2000) * np.hanning(int(.012 * SR)) * .06; i = int(t * SR); prj[i:i + len(c)] += c   # projecteur
crowd = bp(nz(DUR), 350, 1400) * np.interp(tt, [7.8, 8.6, 10.8, 11.4], [0, .05, .07, 0])
room = lp(nz(DUR), 500) * .004
amb = crk + prj + crowd + room; fo += amb[:, None]
g = np.interp(tt, [0, 11.42, 11.5, 11.92, 12, 15.45, 15.55, 15.95, 16, 20.9, 21], [1, 1, .06, .06, 1, 1, .04, .04, 1, 1, .0])  # silences
r = lambda x: np.sqrt(np.mean(x ** 2)); mu *= .11 / r(mu)
m = (mu + fo * .55) * g[:, None]
m = np.stack([limit(m[:, c], .62) for c in (0, 1)], 1)
os.makedirs(HERE + '/out', exist_ok=True); sf.write(HERE + '/out/mix.wav', m, SR); print('mix', np.abs(m).max(), 'musique/bruitages', r(mu), r(fo * .55))
