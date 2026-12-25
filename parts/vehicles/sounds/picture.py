# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The trams' .wav files as pictures (loudness and pitch over time): uv run --with numpy --with pillow python parts/vehicles/sounds/picture.py <folder of .wav> <out.png>
import pathlib, sys, wave, numpy as np
from PIL import Image, ImageDraw
rows = []
for f in sorted(pathlib.Path(sys.argv[1]).glob('*.wav')):
    w = wave.open(str(f)); r = w.getframerate(); d = np.frombuffer(w.readframes(w.getnframes()), 'i2') / 32768; N, H = 1024, r // 60
    k = np.arange(0, len(d) - N, H); S = np.abs(np.fft.rfft(d[k[:, None] + np.arange(N)] * np.hanning(N))) / N * 4; hz = np.geomspace(60, 9000, 220); S = S[:, (hz * N / r).astype(int)]
    p = np.clip((20 * np.log10(S + 1e-6) + 85) / 65, 0, 1).T[::-1]; im = Image.fromarray((p * 255).astype('u1')).resize((1200, 260)); c = Image.new('RGB', (1200, 380)); c.paste(Image.merge('RGB', (im, im.point(lambda v: v * .75), im.point(lambda v: v * .35))), (0, 24)); g = ImageDraw.Draw(c)
    g.text((6, 6), f'{f.stem}   {len(d) / r:.0f} s; above: pitch 60 to 9000 a second, below: loudness', fill='white'); e = [np.sqrt(np.mean(q ** 2)) for q in np.array_split(d, 1200)]; [g.line((x, 376, x, 376 - v * 330), fill=(240, 180, 60)) for x, v in enumerate(e)]; rows.append(c)
o = Image.new('RGB', (1200, 384 * len(rows))); [o.paste(c, (0, 384 * i)) for i, c in enumerate(rows)]; o.save(sys.argv[2])
