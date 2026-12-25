# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The files behind menu/next-sounds/listen.html: every sound equally loud, as .mp3, and one picture of all.

1. W=<empty folder>; node parts/vehicles/sounds/tram28.check.mjs $W; node menu/next-sounds/sounds.check.mjs $W $W/tram-28-passes.wav
2. uv run --with numpy --with pillow python parts/sounds/listen.py catch $W 8123      (ends by itself after the five metro files; in a page of the server: see metro.js)
3. uv run --with numpy --with pillow python parts/sounds/listen.py make $W      (with names behind it, such as steps-walking: only these files, no picture)
"""
import http.server, pathlib, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent; what, W, ONLY = sys.argv[1], pathlib.Path(sys.argv[2]), sys.argv[3:]
METRO = {'metro-comes-in', 'metro-doors-open', 'metro-signal-and-doors-close', 'metro-pulls-away', 'metro-on-board'}

def save(path, d, rate=24000):
    with wave.open(str(path), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes((np.clip(d, -1, 1) * 32767).astype('<i2').tobytes())
def load(path):
    with wave.open(str(path)) as w: return np.frombuffer(w.readframes(w.getnframes()), '<i2') / 32768, w.getframerate()

if what == 'catch':
    left = set(METRO)
    class Take(http.server.BaseHTTPRequestHandler):
        def do_POST(self):
            name = self.path.strip('/')
            if name in METRO: save(W / f'{name}.wav', np.frombuffer(self.rfile.read(int(self.headers['Content-Length'])), '<f4')); left.discard(name)
            self.send_response(204); self.end_headers()
    s = http.server.HTTPServer(('127.0.0.1', int(sys.argv[3])), Take); s.timeout = 300
    while left:
        n = len(left); s.handle_request()
        if len(left) == n: sys.exit(f'nothing came; missing: {sorted(left)}')
else:
    out = HERE / 'listen'; out.mkdir(exist_ok=True); rows = []; font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 20)
    files = sorted(W.glob('*.wav')); files = [f for f in files if f.stem in ONLY] if ONLY else files; assert len(files) == len(ONLY) if ONLY else METRO <= {f.stem for f in files}, 'files missing'
    for f in files:
        d, r = load(f); was = np.sqrt(np.mean(d ** 2)); g = 1.68 if f.stem == 'the-rossio-with-eyes-shut' else min(.75 / np.abs(d).max(), .13 / was); d = d * g      # single sounds: levelled, so that a faint one can be judged; the scene stays as loud as when the owner approved it
        if abs(d[:20]).max() > .02 or abs(d[-20:]).max() > .02: u = np.minimum(1, np.arange(len(d)) / (.3 * r)); d = d * np.minimum(u, u[::-1]) if 'bell' not in f.stem else d      # a scene cut out of a drive: no hard edge
        assert abs(d[0]) < .02 and abs(d[-1]) < .02, f'{f.stem} begins or ends with a click'
        # a click is one jump that sticks out of its surroundings: compare each step from sample to sample with the 20 ms before and after it
        j = np.abs(np.diff(d)); m = r // 50; near = np.convolve(j, np.ones(2 * m + 1) / (2 * m + 1), 'same') + .002; worst = int(np.argmax(j / near)); odd = (j / near)[worst]
        save(W / 'levelled.wav_', d, r); subprocess.run(['lame', '--quiet', '-m', 'm', '-b', '80', W / 'levelled.wav_', out / f'{f.stem}.mp3'], check=True); (W / 'levelled.wav_').unlink()
        c = Image.new('RGB', (1200, 150), '#101315'); q = ImageDraw.Draw(c); q.text((10, 6), f'{f.stem.replace("-", " ")}, {len(d) / r:.1f} s', fill='#f5f4ef', font=font)
        for x, p in enumerate(np.array_split(d, 1180)): t, e = np.abs(p).max(), np.sqrt(np.mean(p ** 2)); q.line((10 + x, 92 - 54 * t, 10 + x, 92 + 54 * t), fill='#a87c0a'); q.line((10 + x, 92 - 54 * e, 10 + x, 92 + 54 * e), fill='#f8b90f')
        rows.append(c); print(f'{f.stem:34} {len(d) / r:5.1f} s  mean {20 * np.log10(was):6.1f} dB  gain {20 * np.log10(g):+5.1f} dB  sharpest jump {odd:4.1f} times its surroundings at {worst / r:.2f} s')
    if ONLY: sys.exit()
    p = Image.new('RGB', (1200, 150 * len(rows)), '#101315'); [p.paste(c, (0, 150 * i)) for i, c in enumerate(rows)]; p.save(HERE.parents[1] / 'menu/shots/sounds-listen.png')
