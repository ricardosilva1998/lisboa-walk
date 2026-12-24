# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can one walk everywhere? The check of parts/cais_do_sodre (walk.check.py there explains it) on this part's ground, walls and posts. After build.py wrote data/walk.json.
uv run -q --with numpy --with shapely --with scipy --with pyproj --with rasterio --with pillow python parts/alecrim/walk.check.py [--map]"""
import json, pathlib, sys, types
import numpy as np, shapely
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import place as P, tiles
from osm import load
p = types.ModuleType('plan'); p.HERE = HERE; p.region = lambda: [shapely.Polygon(json.loads((HERE / 'place.json').read_text())['outline'])]; H = load()[-1]; b = [-900, -620, -380, -220]
p.buildings = lambda: {k: g for k, (t, g) in H.items() if 'building' in t and g.intersects(shapely.box(*b)) and k not in ('w585939895', 'w1581588620')}; p.RAMP_W, p.RAMP_E = [(0, 0), (0, 1)], [(1, 0), (1, 1)]; sys.modules['plan'] = p
real = np.load
def ground(f, *a, **k): g = dict(real(f, *a, **k)); return {**g, 'T0': g['T'], 'K0': g['K'], 'kinds': np.array([*tiles.INDEX['kinds'], 'sand'])} if str(f).endswith('alecrim/cache/ground.npz') else g
np.load = ground; src = HERE.parent / 'cais_do_sodre/walk.check.py'; text = src.read_text(); i = text.index('shore = '); text = text[:i] + 'wet = free & np.isin(lab, np.argsort(-np.bincount(lab[free]))[:2])' + text[text.index('\n', i):]      # no beach here; two halves, joined by the streets of cais_do_sodre
exec(compile(text, str(src), 'exec'), {'__name__': '__main__', '__file__': str(src)})
