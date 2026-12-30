"""Voix : « Yesssiiiir », puis la lecture ralentie (x0,95) avec des silences ajoutés. Sorties : out/voix.wav, timeline.json"""
import json, os, subprocess, numpy as np, soundfile as sf
H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; K = .95; T0 = 3.4
GAPS = [(7.0, 1.0), (10.1, .5), (12.87, .4), (17.05, 1.4), (26.8, .4), (29.3, .7), (36.1, 1.5), (49.4, .6), (54.72, 1.4), (61.55, .7), (69.95, .7), (74.9, .7), (81.78, 1.5), (87.2, .5), (90.25, 1.2), (94.76, 1.5), (103.88, .7), (110.5, .9), (117.92, .8), (123.86, .7)]
def load(f, *a): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/voix/{f}', *a, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
v = load('lecture_1.mp3', '-af', f'atempo={K}'); y = load('yessir_vrai.mp3', '-ss', '0.36', '-t', '2.25'); n = int(.12 * SR); y[-n:] *= np.linspace(1, 0, n)
lv = lambda x: np.sqrt(np.mean(x[np.abs(x) > .02] ** 2)); y *= lv(v) / lv(y) * .9
out = [np.zeros(int(.5 * SR)), y]; out.append(np.zeros(int(T0 * SR) - sum(map(len, out)))); mp = [[0, T0]]; p = 0; add = 0
for a, g in GAPS:
    i = int(a / K * SR); s = v[p:i].copy(); m = int(.02 * SR); s[-m:] *= np.linspace(1, 0, m); out += [s, np.zeros(int(g * SR))]; mp.append([a, T0 + a / K + add]); add += g; mp.append([a + .001, T0 + a / K + add]); p = i
out.append(v[p:]); mp.append([126.32, T0 + 126.32 / K + add]); x = np.concatenate(out); dur = round(len(x) / SR + 4.5, 2)
x = np.pad(x, (0, int(dur * SR) - len(x))); os.makedirs(H + '/out', exist_ok=True); sf.write(H + '/out/voix.wav', x, SR); json.dump({'dur': dur, 'map': mp}, open(H + '/timeline.json', 'w')); print('durée', dur)
