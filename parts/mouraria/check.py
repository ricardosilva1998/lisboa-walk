# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Can you walk everywhere, and does our floor meet the simple city? The checks of parts/martim_moniz/check.py and edge.py on our files, and one for steps: uv run -q --with numpy --with scipy --with "shapely>=2.1" --with pillow python parts/mouraria/check.py picture"""
import sys; sys.path.insert(0, 'tools'); import guard
import pathlib
import numpy as np, shapely
PICTURE = 'picture' in sys.argv; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
def theirs(name, **swap):
    s = (HERE.parent / 'martim_moniz' / name).read_text()
    for a, b in swap.values(): assert a in s, f'{name} changed: {a}'; s = s.replace(a, b)
    g = dict(__file__=str(HERE / name), __name__='theirs'); exec(compile(s, name, 'exec'), g); return g
c = theirs('check.py', start=('(210 - y0)/S*0 + (150 - y0)/S), int((335 - x0)/S)', '(118 - y0)/S), int((490 - x0)/S)'))      # from Largo da Severa
lab, n = c['nd'].label(c['holes'] & ~shapely.contains_xy(c['houses'], c['gx'], c['gy'])); size = np.bincount(lab.ravel())[1:]; print('real holes, outside the houses, more than 2 grid points:', [(round(c['X'][i]), round(c['Y'][j]), int(size[k - 1])) for k in np.flatnonzero(size > 2) + 1 for j, i in [np.argwhere(lab == k)[0]]])
import floors      # as `light`: edge.py sets sys.argv the same way
stair = shapely.union_all([a.buffer(.6) for _, _, a in floors.stairs()]); way = floors.street.difference(floors.steep().buffer(.4)).buffer(-.25); shapely.prepare(way); Z, seen = c['Z'], c['seen']; bad = []
for ax in (0, 1):
    a, b = (Z[1:], Z[:-1]) if ax == 0 else (Z[:, 1:], Z[:, :-1]); s = (seen[1:] & seen[:-1]) if ax == 0 else (seen[:, 1:] & seen[:, :-1]); j, i = np.nonzero(s & (abs(a - b) > .22))      # 10 cm of step on 30 cm of slope at 40 %
    p = np.c_[c['X'][i], c['Y'][j]]; q = ~shapely.contains_xy(stair, *p.T) & shapely.contains_xy(way, *p.T); bad += [(*r.round(0).astype(int).tolist(), round(float(abs(a - b)[y, x]), 2)) for r, y, x in zip(p[q], j[q], i[q])]
print('steps in streets and lanes away from the stairs:', len(bad), sorted(set(bad))[:20])
worst = []      # and along the middle of every lane, which is where people walk
for w in floors.foot:
    l = shapely.LineString(w['p']).intersection(floors.OUT.buffer(-1)).difference(stair)
    for g in getattr(l, 'geoms', [l]):
        if g.length < 1: continue
        p = shapely.get_coordinates(shapely.line_interpolate_point(g, np.arange(0, g.length, .6))); z = Z[((p[:, 1] - c['y0'])/c['S']).astype(int), ((p[:, 0] - c['x0'])/c['S']).astype(int)]; d = np.abs(np.diff(z)); worst += [(round(float(v), 2), w['tags'].get('name', w['tags']['highway']), *p[k].round().astype(int).tolist()) for k, v in enumerate(d) if v > .22]
print('middle of the lanes, more than 22 cm on 60 cm:', len(worst), sorted(worst, reverse=True)[:12])
floors.kind = {k: floors.kinds(k) for k in floors.KINDS}; sys.modules['ground'] = floors; theirs('edge.py')
if PICTURE:
    from PIL import Image, ImageDraw
    k = 4; im = Image.open(HERE / 'cache/check.png').resize((c['nx']*k, c['ny']*k), 0); d = ImageDraw.Draw(im); at = lambda x, y: ((x - c['x0'])/c['S']*k, im.height - (y - c['y0'])/c['S']*k)
    for x, y, z in set(bad): X, Y = at(x + .5, y + .5); d.rectangle((X - 5, Y - 5, X + 5, Y + 5), outline=(255, 0, 0) if z > .42 else (255, 160, 0), width=2)
    for x in range(440, 600, 20): d.text(at(x, c['y0'] + 3), str(x), fill='white', font_size=20)
    for y in range(-40, 170, 20): d.text(at(c['x0'], y), str(y), fill='white', font_size=20)
    im.save(HERE / 'cache/check.png')
