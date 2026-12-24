# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground along the two cross streets from the laser scan: uv run -q --with rasterio --with pyproj python parts/baixa_cross/heights.py  ->  data/ground.json {street: [[x, z north, z middle, z south], ...]}"""
import json, pathlib, sys; import numpy as np
W = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(W.parents[1] / 'tools')); from height import height
SKEW = -.0155      # y falls by this much per metre eastwards (fronts in docs/city/baixa-fronts.json)
ST = {'Santa Justa': (-177.6, (-44, 176)), 'Vitória': (-338.7, (-78, 176))}      # y of the middle at x 0, x from .. to
out = {}
for n, (y0, (a, b)) in ST.items():
    xs = np.arange(a, b + 1, 2.); P = [(xs + dx, y0 + SKEW * xs + off + dy) for off in (3., 0., -3.) for dx in (-1, -.3, .3, 1) for dy in (-.8, 0, .8)]
    rows = np.nanmedian(height(*(np.concatenate(v) for v in zip(*P)))[0].reshape(3, 12, -1), 1)      # median over a patch of 2 x 1.6 m: cars, tables and people stand in the scan. One call: each one opens all laser files
    z = np.array(rows); k = np.ones(5) / 5; z = np.array([np.convolve(np.pad(r, 2, 'edge'), k, 'valid') for r in z]); assert np.isfinite(z).all()
    out[n] = [[float(x), *map(float, r.round(3))] for x, r in zip(xs, z.T)]; print(n, [(int(x), round(float(m), 2)) for x, m in zip(xs[::10], z[1][::10])], 'steepest %.1f %%' % (100 * np.abs(np.diff(z[1]) / 2).max()), 'most across %.2f' % np.ptp(z, 0).max())
(W / 'data/ground.json').write_text(json.dumps(out))
