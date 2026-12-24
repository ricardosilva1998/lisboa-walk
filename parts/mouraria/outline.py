# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground and our houses -> data/outline.json, place.json (outline, hide), shots/02-outline.png.
uv run -q --with numpy --with scipy --with "shapely>=2.1" --with pillow python parts/mouraria/outline.py
The page hides ground triangles, houses and trees of the simple city by their middle. So the outline is the exact edge of the triangles whose middle lies in DRAWN and in no neighbour's outline: nothing is left bare and nothing lies twice. After every rebuild of the simple city run it again, then floors.py (all three ways) and fronts.py."""
import sys; sys.path.insert(0, 'tools'); import guard
import json, pathlib
import numpy as np, shapely
from shapely import Point, Polygon
from shapely.ops import unary_union as union
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
load = lambda p: json.loads((ROOT / p).read_text())
# clockwise from the north-west: house fronts on Rua dos Cavaleiros (the street itself is Graca's), mouth of Rua Marques de Ponte de Lima, first houses of Rua da Amendoeira,
# Coleginho, its yard, gate of the driveway, stairs to Costa do Castelo (that street stays the simple city's), houses above the terrace, the west stairs, Martim Moniz
DRAWN = Polygon([(468.0, 157.0), (473.5, 161.3), (486.0, 147.3), (493.2, 141.1), (498.9, 136.2), (507.7, 128.6), (514.4, 122.8), (518.0, 119.6), (527.2, 110.5), (544.6, 99.0), (552.5, 94.2), (559.5, 90.0), (570.7, 83.3), (585.6, 74.4),
    (590.5, 72.7), (597.2, 67.5), (592.3, 61.4), (585.9, 53.2), (582.7, 55.2), (578.5, 49.9), (577.0, 47.0), (584.1, 40.5), (579.2, 35.1), (572.7, 41.3), (566.1, 36.3), (559.8, 44.3), (557.5, 49.0),
    (563.0, 21.0), (563.5, 9.0), (566.0, 7.0), (565.5, -10.0), (548.0, -11.0), (537.0, -13.0), (535.3, -17.0), (534.6, -20.0), (539.5, -23.8), (536.3, -35.5), (537.6, -36.0), (539.4, -45.4), (535.1, -57.4), (522.4, -52.9), (515.0, -51.1), (494.8, -46.0), (475.2, -40.5),
    (477.3, -32.4), (470.0, -23.0), (469.0, -9.0), (447.0, -3.5), (437.0, 0.5), (430.5, 27.5), (432.5, 34.0), (437.0, 36.0), (455.0, 70.0), (466.0, 100.0), (478.0, 130.0)])
def neighbours():
    out = []
    for n in ('martim_moniz', 'castle', 'alfama'): p = load(f'parts/{n}/place.json'); out += [Polygon(p['outline']).buffer(0)] + [Polygon(h).buffer(0) for h in p.get('hide', [])]
    return out
def footprints():
    """{id: (polygon, middle x, y, ground, eave, floors)}: map outlines, relations joined; houses the simple city made from the laser alone (c...) as union of their triangles."""
    H = load('far/data/houses.json')['houses']; D = load('parts/mouraria/data/osm.json'); P = {f"w{w['id']}": Polygon(w['p']).buffer(0) for w in D['ways'] if 'building' in w['tags'] and len(w['p']) > 3}
    P |= {str(a['id']): Polygon(a['p'][0], a['p'][1:]).buffer(0) for a in D['areas'] if 'building' in a['tags']}
    sys.path[:0] = [str(HERE), str(HERE.parent / 'alfama')]; from simple import houses
    for k, (t, *_) in houses().items():
        if k not in P: P[k] = union([p for p in map(Polygon, t[:, :, :2]) if p.area > .01]).buffer(.02).buffer(-.02)
    return {k: (P[k], *H[k]) for k in P if k in H}
if __name__ == '__main__':
    near = neighbours(); X = np.load(ROOT / 'far/cache/mesh.npz')['X'].astype(float)[:, :, :2]; c = X.mean(1); b = DRAWN.buffer(20).bounds; q = (c[:, 0] > b[0]) & (c[:, 0] < b[2]) & (c[:, 1] > b[1]) & (c[:, 1] < b[3]); T = shapely.polygons(X[q]); T = T[shapely.area(T) > 1e-6]; m = shapely.get_coordinates(shapely.centroid(T))
    taken = np.any([shapely.contains_xy(o, *m.T) for o in near], 0); own = shapely.contains_xy(DRAWN, *m.T) & ~taken
    O = shapely.union_all(T[own], grid_size=.002).buffer(.02, join_style='mitre').buffer(-.02, join_style='mitre'); parts = sorted(getattr(O, 'geoms', [O]), key=lambda g: -g.area); O = Polygon(parts[0].exterior).simplify(.01)
    again = shapely.contains_xy(O, *m.T); print('triangles', int(own.sum()), 'middles agree', int((again == own).sum()), 'of', len(m), '| loose pieces', [(round(g.area, 1), round(g.centroid.x), round(g.centroid.y)) for g in parts[1:6]], '| holes', [round(Polygon(r).area, 1) for r in parts[0].interiors])
    lost = again & taken; print('claimed twice:', round(float(shapely.area(T[lost]).sum()), 2), 'm2; forgotten:', round(float(shapely.area(T[own & ~again]).sum()), 2), 'm2; overlap with neighbours', [round(O.intersection(o).area, 2) for o in near[:1]], 'valid', O.is_valid)
    F = footprints(); mid = {k: Point(f[1], f[2]) for k, f in F.items()}; other = {k for k in F if any(o.contains(mid[k]) for o in near)}
    ours = {k for k, f in F.items() if k not in other and (O.contains(mid[k]) or f[0].intersection(DRAWN).area > .6*f[0].area)}; odd = sorted(k for k in ours if not O.contains(mid[k]))
    print(len(ours), 'houses, hidden one by one:', odd, '| in our outline but the neighbour\'s:', sorted(k for k in other if O.contains(mid[k])), '| cut by our outline:', [(k, round(f[0].intersection(O).area)) for k, f in F.items() if k not in ours and f[0].intersection(O).area > 4])
    out = {'outline': [[round(x, 3), round(y, 3)] for x, y in O.exterior.coords[:-1]], 'houses': sorted(ours), 'hide': [[[round(mid[k].x + i, 2), round(mid[k].y + j, 2)] for i, j in ((-.1, -.1), (.1, -.1), (.1, .1), (-.1, .1))] for k in odd]}
    assert Polygon(out['outline']).is_valid; (HERE / 'data/outline.json').write_text(json.dumps(out)); f = HERE / 'place.json'; old = json.loads(f.read_text()) if f.exists() else {}
    f.write_text(json.dumps({'name': 'Mouraria', 'add': 'addMouraria', 'noCars': [], **old, 'outline': out['outline'], 'hide': out['hide']}) + '\n'); print('outline', round(O.area), 'm2', len(out['outline']), 'corners')
    from PIL import Image, ImageDraw
    S = 6; im = Image.open(HERE / 'shots/01-plan.png').convert('RGB'); d = ImageDraw.Draw(im, 'RGBA'); P = lambda c: [((x - 430)*S, (215 - y)*S) for x, y in c]
    for k in ours: [d.polygon(P(g.exterior.coords), fill=(255, 210, 0, 80)) for g in getattr(F[k][0], 'geoms', [F[k][0]])]
    d.line(P(near[0].exterior.coords), fill=(200, 0, 200, 255), width=4); d.line(P(O.exterior.coords), fill=(255, 0, 0, 255), width=5); im.save(HERE / 'shots/02-outline.png')
