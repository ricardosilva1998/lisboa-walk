# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Follows the beats of "Sotaque de Mar" back from its last chord, prints every beat with its bass and loudness: uv run --with numpy python3 parts/film/bars.py"""
import subprocess, numpy as np
R, H = 22050, 128
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'menu/music/sotaque-de-mar-1.mp3', '-ss', '140', '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
S = np.log1p(20 * np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 1024)[::H] * np.hanning(1024), axis=1))); D = np.maximum(0, np.diff(S, axis=0)); d, low = D.mean(1), D[:, 1:9].mean(1); t = 140 + (np.arange(len(d)) * H + 512 + H) / R
beats, step = [177.93], .462
while beats[-1] > 146:
    g = beats[-1] - step; w = np.abs(t - g) < .05; k = np.argmax(np.where(w, d * np.exp(-((t - g) / .035) ** 2), 0)); s = t[k]; step = .85 * step + .15 * (beats[-1] - s); beats.append(float(s))
beats = beats[::-1]; lev = lambda s: 20 * np.log10(np.sqrt((x[int((s - 140) * R):int((s - 140 + .3) * R)] ** 2).mean()) + 1e-6)
rows = [(s, d[np.abs(t - s) < .03].max(), low[np.abs(t - s) < .04].max(), lev(s)) for s in beats]
for k in range(3): print(k, 'bass %.2f loud %.1f' % tuple(np.mean([[r[2], r[3]] for r in rows[k::3]], 0)))
print(' '.join(f'{i % 3}:{s:.2f}({b:.2f},{l:.0f})' for i, (s, _, b, l) in enumerate(rows)))
