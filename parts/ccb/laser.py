# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Laser heights of the CCB and the garden as pictures and a grid. uv run -q --with rasterio --with pyproj --with pillow python parts/ccb/laser.py
Writes cache/laser.npz (x, y, ground, top; 1 m steps, z of the project) and cache/laser-*.png with a line every 50 m."""
import pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = pathlib.Path(__file__).parent; sys.path.insert(0, str(HERE.parents[1] / 'tools'))
from height import height
X, Y = np.arange(-6560, -5880, 1.), np.arange(-440, 90, 1.)
if __name__ == '__main__':
    gx, gy = np.meshgrid(X, Y); g, s = (a.reshape(gx.shape).astype('f4') for a in height(gx.ravel(), gy.ravel()))
    assert np.isfinite(g).mean() > .9, 'laser squares missing'
    np.savez_compressed(HERE / 'cache/laser.npz', x=X, y=Y, ground=g, top=s)
    for name, a, lo, hi in (('ground', g, -10, 0), ('top', s, -8, 14)):
        im = Image.fromarray((np.clip((np.nan_to_num(a[::-1], nan=lo) - lo) / (hi - lo), 0, 1) * 255).astype('u1')).resize((len(X) * 2, len(Y) * 2)); d = ImageDraw.Draw(im)
        for v in range(-6550, -5880, 50): d.line([((v - X[0]) * 2, 0), ((v - X[0]) * 2, im.height)], fill=90); d.text(((v - X[0]) * 2 + 2, 2), str(v), fill=255)
        for v in range(-400, 90, 50): d.line([(0, (Y[-1] - v) * 2), (im.width, (Y[-1] - v) * 2)], fill=90); d.text((2, (Y[-1] - v) * 2 + 2), str(v), fill=255)
        im.save(HERE / f'cache/laser-{name}.png')
    print('ground', np.nanpercentile(g, [1, 25, 50, 75, 99]).round(2), 'top max', np.nanmax(s))
