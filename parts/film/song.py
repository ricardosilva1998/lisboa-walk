# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Finds the 30 loudest, liveliest seconds and the beat of every song: uv run --with numpy python3 parts/film/song.py"""
import glob, subprocess, numpy as np
R = 22050; H = 512
for f in sorted(glob.glob('menu/music/*.mp3')):
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(R), '-f', 'f32le', '-'], capture_output=True).stdout, 'f4')
    n = len(x) // H; e = np.sqrt((x[:n * H].reshape(n, H) ** 2).mean(1)); w = np.hanning(1024)
    S = np.abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x, 1024)[::H] * w, axis=1)); L = np.log1p(20 * S); on = np.maximum(0, np.diff(L, axis=0)).mean(1); on -= np.convolve(on, np.ones(43) / 43, 'same')
    ac = np.correlate(on, on, 'full')[len(on) - 1:]; fps = R / H; lags = np.arange(int(fps * 60 / 180), int(fps * 60 / 70)); lag = lags[np.argmax(ac[lags])]; bpm = 60 * fps / lag
    sec = np.array([e[int(s * fps):int((s + 1) * fps)].mean() for s in range(int(n / fps))]); db = 20 * np.log10(sec + 1e-5); best = max(range(len(db) - 30), key=lambda s: db[s:s + 30].mean() + (db[s] - db[max(0, s - 2):s + 1].min()) * .3)
    print(f'{f.split("/")[-1]:38} {bpm:5.1f} bpm, best 30 s from {best}, level', ' '.join(f'{int(v)}' for v in db[::6]))
