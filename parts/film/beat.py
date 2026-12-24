# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The beat grid of one song: uv run --with numpy python3 parts/film/beat.py <song> <from s> <to s>"""
import subprocess, sys, numpy as np
R, H = 22050, 256; f, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
S = np.log1p(20 * np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 1024)[::H] * np.hanning(1024), axis=1))); d = np.maximum(0, np.diff(S, axis=0)); fps = R / H; t = (np.arange(len(d)) * H + 512 + H) / R
on, low = d.mean(1), d[:, :8].mean(1); at = lambda o, s: np.interp(s, t, o)
best = max(((at(on, np.arange(a + p, b, 60 / bpm)).mean(), bpm, p) for bpm in np.arange(132, 140, .05) for p in np.arange(0, 60 / bpm, .01)))
_, bpm, p = best; beats = np.arange(a + p, b, 60 / bpm); print(f'{bpm:.2f} bpm, first beat {beats[0]:.3f}, strength {best[0] / at(on, np.linspace(a, b, 4000)).mean():.2f} times the average')
for k in (3, 4): print(k, 'beats to a bar:', [round(float((at(low, beats[i::k]) + at(on, beats[i::k])).mean() / (low.mean() + on.mean())), 2) for i in range(k)])
lev = lambda s: 20 * np.log10(np.sqrt((x[int(s * R):int((s + .44) * R)] ** 2).mean()) + 1e-6)
print('level per beat', ' '.join(f'{lev(s):.0f}' for s in beats))
