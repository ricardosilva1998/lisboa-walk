# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Study of the Bairro Alto grid: what the map and the laser know. Uses Chiado's plan.py (map) and fronts.py (house fronts on streets).
uv run -q --with rasterio --with pyproj --with numpy --with scipy --with shapely python parts/bairro_alto/houses_study.py      -> data/map.json, data/field.json (street heights, 1 m grid), data/fronts.json"""
import json, pathlib, sys
import numpy as np, shapely
from scipy.ndimage import gaussian_filter, median_filter
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path[:0] = [str(ROOT / 'parts/chiado'), str(ROOT / 'tools')]
import plan
from height import height
plan.HERE = HERE; plan.BOX = (-760, -310, -245, 215)
AREA = [(-735, -80), (-738, -104), (-722, -113), (-700, -129), (-680, -133), (-700, -150), (-690, -175), (-560, -235), (-512, -235), (-512, -188), (-392, -188), (-376, -208), (-352, -208), (-338, -140), (-331, -90), (-324, -40), (-322, 7), (-352, 7), (-372, 12), (-372, 190), (-600, 200), (-640, 60), (-690, -60)]      # houses whose middle lies in here, with both sides of Loreto, Calhariz and Combro (border with parts/bica: their fronts are ours); houses.py takes out what others build; Chiado's outline ends at y -181 to -203, São Roque and the garden (x > -381) are the carmo session's
if __name__ == '__main__':
    nodes, ways, rels = plan.read(); src = (ROOT / 'parts/chiado/plan.py').read_text().split("if __name__ == '__main__':")[1]; exec(compile('if True:' + src, 'plan main', 'exec'), {**vars(plan), '__name__': 'plan'})      # shortcut: plan.py writes its map only as a script; give it a function when a third place needs it
    M = json.loads((HERE / 'data/map.json').read_text())['ways']; x0, x1, y0, y1 = plan.BOX; X, Y = np.meshgrid(np.arange(x0, x1 + 1.), np.arange(y0, y1 + 1.)); ground, top = (a.reshape(X.shape) for a in height(X.ravel(), Y.ravel()))
    houses = shapely.union_all([shapely.Polygon(w['p']).buffer(0) for w in M.values() if 'building' in w['tags'] and len(w['p']) > 3 and w['p'][0] == w['p'][-1]]); free = ~shapely.contains_xy(houses.buffer(.5), X, Y) & np.isfinite(ground)
    z = np.where(free, ground, 0); lane = lambda s: gaussian_filter(z, s) / np.maximum(gaussian_filter(free * 1., s), 1e-6); broad = lane(8.); ok = free & (np.abs(ground - broad) < 1.5); z = np.where(ok, ground, 0); w = np.clip(gaussian_filter(ok * 1., 1.6) * 3, 0, 1)
    Z = gaussian_filter(z, 1.6) / np.maximum(gaussian_filter(ok * 1., 1.6), 1e-6) * w + gaussian_filter(z, 6.) / np.maximum(gaussian_filter(ok * 1., 6.), 1e-6) * (1 - w)
    (HERE / 'data/field.json').write_text(json.dumps(dict(x0=x0, y0=y0, step=1, nx=X.shape[1], ny=X.shape[0], z=Z.round(3).tolist()), separators=(',', ':')))
    import fronts
    fronts.HERE = HERE; fronts.M = {k: {**w, 'p': [q for i, q in enumerate(w['p']) if not i or q != w['p'][i - 1]]} for k, w in M.items()}; fronts.G = json.loads((HERE / 'data/field.json').read_text()); fronts.OWN = AREA; F = fronts.main(wide=True)
    L = [f['L'] for f in F]; up = [f['eave'][3] - max(f['z']) for f in F]; print(len(F), 'fronts of', len({f['house'] for f in F}), 'houses,', round(sum(L)), 'm; eave over the street', np.percentile(up, [0, 5, 25, 50, 75, 95, 100]).round(1).tolist(), '; ground', Z.min().round(1), Z.max().round(1), '; too low:', sum(u < 5 for u in up))
    print('steepest lane pieces:', sorted(((round(abs(f['z'][-1] - f['z'][0]) / f['L'] * 100), f['id']) for f in F if f['L'] > 8), reverse=True)[:5])
