# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Young trees of the promenade and the old ones by the customs house, from the laser -> data/trees.json [x, y, foot, height, radius].   ./run.sh trees.py"""
import json, math
import numpy as np, shapely
from scipy.ndimage import maximum_filter
from shapely.geometry import LineString, Polygon
from study import HERE, STEP, X0, Y0, scan
from floors import DOCK, OUT, height, way
from simple import houses
MUSEUM = LineString([(890.8, -587.7), (862, -600.9)])
def find():
    top, g = scan('top'), scan('ground'); h = np.nan_to_num(top - g); H = houses(); solid = shapely.union_all([Polygon(t[:, :2]).buffer(.01) for k in json.loads((HERE / 'data/outline.json').read_text())['houses'] for t in H[k][0] if Polygon(t[:, :2]).area > .01]).buffer(1.5)
    solid = solid.union(LineString([(735, -855), (1018, -772), (1085, -730)]).buffer(6)).union(shapely.union_all([LineString(p).buffer(3.5) for p in (((918, -771), (931, -799)), ((985, -745), (1001, -778)), ((1000, -739), (1013, -774)))])); peak = (h == maximum_filter(h, int(5/STEP) + 1)) & (h > 2.2) & (h < 16); out = []
    for i, j in zip(*np.nonzero(peak)):
        x, y = X0 + j*STEP, Y0 + i*STEP; p = shapely.Point(x, y)
        if not OUT.contains(p) or solid.contains(p) or any(math.dist((x, y), q[:2]) < 3 for q in out): continue
        f = height(x, y)
        if f is None or f[1] in ('asphalt', 'water', 'cycle', 'blocks') or f[1] == 'sett' and x < 610 or f[0] < -9 or DOCK.buffer(1.5).contains(p) or y < -790 and x > 690 or y < -762 and 618 < x < 700 or x > 995 and y < -705 - (x - 1000)*-.42: continue      # masts, lorries and cranes on the quay are not trees
        road = lambda x, y: any((height(x + a, y + b) or (0, ''))[1] == 'asphalt' for a in (-.9, .9) for b in (-.9, .9))      # its pit would lie in the road: up to 1.2 m aside onto the pavement, else no tree
        if road(x, y):
            aside = [(x + r*math.cos(t), y + r*math.sin(t)) for r in (.3, .6, .9, 1.2) for t in np.arange(16)*math.tau/16]; spot = next((q for q in aside if (h1 := height(*q)) and h1[1] in ('calcada', 'basalt', 'sett') and not road(*q) and not solid.contains(shapely.Point(q))), None)
            if not spot: continue
            (x, y), f = spot, height(*spot)
        if math.dist((x, y), (500.5, -817)) < 1: continue      # stands 15 cm from Cebolas' red café
        if p.distance(MUSEUM) < 15: continue      # free of trees in photos 172 and 164
        w = h[max(0, i - 8):i + 9, max(0, j - 8):j + 9]; r = math.sqrt((w > .4*h[i, j]).sum()*STEP**2/math.pi)
        if r < .45 and h[i, j] > 7: continue      # lamp posts
        out.append([round(x, 1), round(y, 1), round(f[0], 2), round(float(np.clip(h[i, j], 3.6, 12)), 1), round(float(np.clip(r, .8, 4)), 2)])
    return rows(out)
def lean(x): return math.radians(21.8 if x > 650 else 12.2)      # how the planted rows run, measured from the laser's own points
def rows(out):
    """The laser sees crown tops; the trees were planted in straight rows. Each young tree with four or more neighbours of its row goes onto the line through them, at most 1.1 m sideways."""
    Q = [q for q in out if q[4] < 2.2]
    for reach in (1.1, .8, .5):
        along = np.array([x*math.cos(lean(x)) + y*math.sin(lean(x)) for x, y, *_ in Q]); across = np.array([-x*math.sin(lean(x)) + y*math.cos(lean(x)) for x, y, *_ in Q]); west = np.array([q[0] <= 650 for q in Q]); new = across.copy()
        for i in range(len(Q)):
            k = (np.abs(along - along[i]) < 40) & (np.abs(across - across[i]) < reach) & (west == west[i])
            if k.sum() >= 5: m, b = np.polyfit(along[k] - along[i], across[k], 1); new[i] = b if abs(m) < .03 else np.median(across[k])
        for q, a, b in zip(Q, along, new): w = lean(q[0]); q[0], q[1] = round(a*math.cos(w) - b*math.sin(w), 2), round(a*math.sin(w) + b*math.cos(w), 2)
    for q in Q: q[2] = round((height(*q[:2]) or (q[2],))[0], 2)
    return out
if __name__ == '__main__':
    T = find(); (HERE / 'data/trees.json').write_text(json.dumps(T)); print(len(T), 'trees, heights', np.percentile([t[3] for t in T], [0, 50, 100]), 'radius', np.percentile([t[4] for t in T], [0, 50, 100])); assert 60 < len(T) < 600
    from PIL import Image, ImageDraw
    im = Image.open(HERE / 'shots/02-outline.png'); d = ImageDraw.Draw(im); [d.ellipse([(x - 520 - r)*2.5, (-460 - y - r)*2.5, (x - 520 + r)*2.5, (-460 - y + r)*2.5], outline=(0, 255, 0), width=2) for x, y, _, _, r in T]; im.crop((150, 300, 1500, 1000)).save(HERE / 'cache/trees.png')
