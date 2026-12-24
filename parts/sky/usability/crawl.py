# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Flicker of two versions from crawl.mjs's frames: uv run -q --with pillow --with numpy python parts/sky/usability/crawl.py <folder old> <folder new> <sheet.jpg>
A pixel flickers when a frame differs from the mean of the ones before and after. Tiles of 80 x 60: the ones where new flickers most above old are shown in six frames in a row, three times enlarged, old above new"""
import sys, glob, os, numpy as np
from PIL import Image
A, B, S = sys.argv[1:4]; F = lambda d, n: np.stack([np.asarray(Image.open(p).convert('L'), np.float32) for p in sorted(glob.glob(f'{d}/crawl/{n}-[0-9][0-9].png'))])
def tiles(f): d = np.abs(f[1:-1] - (f[:-2] + f[2:]) / 2).mean(0); return d.reshape(12, 60, 16, 80).mean((1, 3))
names = sorted({os.path.basename(p)[:-7] for p in glob.glob(f'{B}/crawl/*-00.png')}); rows = []
for n in names:
    a, b = F(A, n), F(B, n)
    if not len(a) or not len(b): print(n, 'missing frames', len(a), len(b)); continue
    x, y = tiles(a), tiles(b); d = y - x; d[8:, :3] = -9; k = np.unravel_index(d.argmax(), d.shape); print(f'{n:12} flicker mean old {x.mean():.2f} new {y.mean():.2f} | worst tile old {x.max():.2f} new {y.max():.2f} | most added at {k[1]*80+40},{k[0]*60+30}: {x[k]:.2f} -> {y[k]:.2f}')
    for d_ in (A, B): rows.append([Image.open(f'{d_}/crawl/{n}-{i:02d}.png').convert('RGB').crop((k[1]*80-20, k[0]*60-15, k[1]*80+100, k[0]*60+75)).resize((360, 270), 0) for i in range(14, 20)])
if rows:
    s = Image.new('RGB', (6 * 364, len(rows) * 274))
    for j, r in enumerate(rows):
        for i, m in enumerate(r): s.paste(m, (i * 364, j * 274))
    s.save(S, quality=88)
if __name__ == '__main__':      # still picture = 0, a blinking pixel pattern = its full height
    t = np.zeros((5, 720, 1280), np.float32); assert tiles(t).max() == 0; t[::2] = 10; assert abs(tiles(t).mean() - 10) < 1e-3
