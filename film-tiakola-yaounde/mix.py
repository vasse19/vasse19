"""Voix + nappe originale très discrète (synthèse numpy). Sortie : out/mix.wav"""
import json, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
from scipy.ndimage import uniform_filter1d
H = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(H + '/timeline.json')); v, SR = sf.read(H + '/out/voix.wav'); N = len(v); t = np.arange(N) / SR; V = lambda s: np.interp(s, *zip(*TL['map'])); rng = np.random.default_rng(2)
f = lambda n: 440 * 2 ** ((n - 69) / 12); pad = np.zeros((N, 2)); L = 9.0
CH = [(38, 57, 62, 65), (34, 53, 62, 65), (41, 57, 60, 65), (36, 55, 60, 64)]
for k in range(int(TL['dur'] / L) + 1):
    a, b = int(k * L * SR), min(N, int((k * L + L + 3) * SR)); 
    if a >= N: break
    u = np.arange(b - a) / SR; e = np.clip(u / 3, 0, 1) ** 2 * np.clip((L + 3 - u) / 3, 0, 1) ** 2
    for i, n in enumerate(CH[k % 4]):
        for d, c in ((-.0015, 0), (.0015, 1)):
            w = 2 * np.pi * f(n) * (1 + d) * u; pad[a:b, c] += e * (np.sin(w) + .25 * np.sin(2 * w + i) + .08 * np.sin(3 * w)) * (.5 if i == 0 else .28)
    for j, n in enumerate((CH[k % 4][3] + 12, CH[k % 4][1] + 12)):                # une note de piano feutrée toutes les 4,5 s
        q = a + int((.2 + j * 4.5) * SR); m = min(N - q, int(5 * SR))
        if m > 0: u = np.arange(m) / SR; s = sum(np.sin(2 * np.pi * f(n) * h * u) * np.exp(-u * (.9 + h * .7)) / h ** 2 for h in (1, 2, 3)) * np.clip(u / .012, 0, 1); pad[q:q + m] += s[:, None] * .45
pad = sosfilt(butter(2, 1500, 'low', fs=SR, output='sos'), pad, axis=0); pad *= .03 / np.sqrt(np.mean(pad ** 2))
g = np.interp(t, [0, 2.5, V(29.4), V(30.5), V(36), V(37), V(87), V(87.4), V(90.2), V(91), TL['dur'] - 3.5, TL['dur']], [0, 1, 1, .45, .45, 1, 1, .35, .35, 1, 1.2, 0])
v = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), v); r = np.sqrt(uniform_filter1d(v ** 2, int(.02 * SR)) + 1e-9); v *= np.where(r > .12, (r / .12) ** -.4, 1); v *= .14 / np.sqrt(np.mean(v[np.abs(v) > .02] ** 2))
act = uniform_filter1d((np.abs(v) > .02).astype(float), int(.4 * SR)) > .05; act = uniform_filter1d(act.astype(float), int(.5 * SR))
m = v[:, None] + pad * (g * (1.15 - .4 * act))[:, None]; m = np.tanh(m / .8) * .8; sf.write(H + '/out/mix.wav', m, SR); print('crête', np.abs(m).max())
