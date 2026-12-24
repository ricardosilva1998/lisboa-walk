# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline of the place, its borders with heights, and the plan picture -> place.json, data/borders.json, shots/01-plan.jpg.   ../belem_river/run.sh ../ajuda/plan.py"""
import sys; sys.path[:0] = ['tools', 'far', 'parts/ajuda']; import guard
import json, pathlib, numpy as np, osm, study as S
from shapely import LineString, Polygon, Point, box
from shapely.ops import unary_union
HERE = pathlib.Path(__file__).resolve().parent; nodes, P, ids, T, L, A = osm.load('west'); g, top = S.scan(), S.scan('top')
CUT_S, CUT_N, CUT_M = 786, 1060, 6.5      # Calcada da Ajuda is ours between these two y; half its width with both pavements
CITY = {'w1148579391', 'w889696395'}      # barracks hall beside the road and the ruin in the car park stay with the simple city
def outline():
    road = unary_union([L[i] for i in (628706439, 183184352)]).buffer(CUT_M, cap_style='flat').intersection(box(-5260, CUT_S, -5100, CUT_N))
    garden = A['r8800175'][1].buffer(.3, join_style='mitre')
    between = Polygon([(-5197, 907), (-5177, 893), (-5165, 880), (-5178, 850), (-5205, 795), (-5236, 779), (-5245, 779), (-5235, 812), (-5210, 802), (-5191, 845), (-5219, 857)])      # houses and gate between garden and road
    slope = Polygon([(-5165, 872), (-5139, 985), (-5139.8, 1083), (-5077, 1046.2), (-5029, 1029.5), (-5025.6, 1026), (-5027.6, 1016), (-5010, 1012), (-5007, 1018), (-5003, 1021), (-4974, 1028), (-4951, 1033.3), (-4932, 1033.3), (-4918, 1030), (-4892, 1027), (-4884, 995), (-4903, 912), (-4869, 899), (-4862, 858), (-4866, 838), (-4958, 842), (-4966, 838), (-5002, 803), (-5030, 798), (-5058, 803), (-5100, 826), (-5145, 852)])      # palace, forecourt, tower, Jardim das Damas, pines
    q = unary_union([road, garden, between, slope])
    q = q.difference(unary_union([p.buffer(.3, join_style='mitre') for k, (t, p) in A.items() if 'building' in t and (k in CITY or not q.contains(p.centroid)) and p.intersects(q)]))
    q = q.buffer(1.5, join_style='mitre').buffer(-1.5, join_style='mitre'); q = max(getattr(q, 'geoms', [q]), key=lambda a: a.area)
    return Polygon(q.exterior).simplify(.4)
def city(x, y, near):      # drawn floor of the simple city: the flat triangle over this point nearest to the laser height
    d = city.d; t = d[(d[..., 0].min(1) <= x) & (d[..., 0].max(1) >= x) & (d[..., 1].min(1) <= y) & (d[..., 1].max(1) >= y)]; best = None
    for a, b, c in t.astype(float):
        n = np.cross(b - a, c - a)
        if abs(n[2]) < 1e-3: continue
        w = [((q - p)[0]*(y - p[1]) - (q - p)[1]*(x - p[0])) * np.sign(n[2]) for p, q in ((a, b), (b, c), (c, a))]
        if min(w) < -1e-6: continue
        z = a[2] - (n[0]*(x - a[0]) + n[1]*(y - a[1]))/n[2]
        if best is None or abs(z - near) < abs(best - near): best = z
    return best
if __name__ == '__main__':
    O = outline(); assert O.is_valid and O.contains(A['r6053715'][1]) and O.contains(A['w196292365'][1]) and A['r8800175'][1].difference(O).area < 150, A['r8800175'][1].difference(O).area
    pts = [[round(x, 2), round(y, 2)] for x, y in O.exterior.coords[:-1]]
    (HERE / 'place.json').write_text(json.dumps({'name': 'Palácio da Ajuda', 'add': 'addAjuda', 'outline': pts, 'hide': [], 'noCars': []}, ensure_ascii=False, separators=(',', ':')) + '\n')
    for f in sorted((HERE.parent).glob('*/place.json')):
        if f.parent.name == 'ajuda': continue
        o = json.loads(f.read_text()).get('outline')
        if o and len(o) > 2 and (a := Polygon(o).buffer(0).intersection(O).area) > .5: print('OVERLAP', f.parent.name, round(a))
    houses = {k: (t, p) for k, (t, p) in A.items() if 'building' in t and O.contains(p.centroid)}; cutby = [k for k, (t, p) in A.items() if 'building' in t and k not in houses and p.intersection(O).area > 3]
    print(f'area {O.area:.0f} m2, {len(pts)} corners, houses whose middle is inside: {len(houses)}; houses outside that the line cuts: {[(k, round(A[k][1].intersection(O).area)) for k in cutby]}')
    for k, (t, p) in houses.items(): c = p.centroid; print(' ', k, f'{c.x:.0f} {c.y:.0f} {p.area:.0f} m2', 'foot %.1f roof %.1f' % (S.at(g, c.x, c.y), S.at(top, c.x, c.y)), t.get('name', ''))
    # streets that lead in and out
    ways = []
    for i, l in L.items():
        h = T.get(i, {}).get('highway')
        if not h: continue
        x = l.intersection(O.exterior)
        for q in getattr(x, 'geoms', [x]):
            if q.geom_type == 'Point': ways.append((round(q.x, 1), round(q.y, 1), T[i].get('name', h), h))
    city.d = np.load(HERE / 'cache/city.npz')['T']; out = []
    for x, y, n, h in sorted(set(ways)):
        z = float(S.at(g, x, y)); c = city(x, y, z); out.append({'x': x, 'y': y, 'z': round(z, 2), 'city': None if c is None else round(c, 2), 'name': n, 'kind': h}); print('way', out[-1])
    rim = []
    for d in np.arange(0, O.exterior.length, 25): p = O.exterior.interpolate(d); z = float(S.at(g, p.x, p.y)); c = city(p.x, p.y, z); rim.append([round(p.x, 1), round(p.y, 1), round(z, 2), None if c is None else round(c, 2)])
    d = np.array([abs(r[2] - r[3]) for r in rim if r[3] is not None]); print('rim', len(rim), 'points; city floor against laser: middle %.2f, 90 %% %.2f, worst %.2f' % (np.median(d), np.percentile(d, 90), d.max()))
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/borders.json').write_text(json.dumps({'note': 'z laser, city = drawn floor of the simple city', 'ways': out, 'rim': rim}, ensure_ascii=False, indent=0))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, a = plt.subplots(figsize=(20, 11.4)); X = np.arange(S.X0, S.X1 + .1); Y = np.arange(S.Y0, S.Y1 + .1); a.set_facecolor('#f4f1ea')
    a.contour(X, Y, g, np.arange(36, 112, 2), colors='#b9a888', linewidths=.6); tr = (top - g > 4); hmask = np.zeros_like(tr)
    def fill(p, **k):
        for q in getattr(p, 'geoms', [p]):
            if q.geom_type == 'Polygon':
                from matplotlib.path import Path; from matplotlib.patches import PathPatch
                a.add_patch(PathPatch(Path.make_compound_path(*[Path(np.array(r.coords)) for r in (q.exterior, *q.interiors)]), **k))
    import shapely; h = shapely.union_all([p for t, p in A.values() if 'building' in t]).buffer(2); shapely.prepare(h); xx, yy = np.meshgrid(X, Y); tr &= ~shapely.contains_xy(h, xx, yy)
    a.contourf(X, Y, tr.astype(float), [.5, 1.5], colors=['#8fb07a'], alpha=.7)
    for i, l in L.items():
        w = T.get(i, {}); r = w.get('highway')
        if r: a.plot(*l.xy, color='#8d8d8d', lw=5 if r in ('residential', 'tertiary', 'living_street') else 1, alpha=.55, solid_capstyle='round', zorder=1)
        elif w.get('barrier') in ('wall', 'retaining_wall'): a.plot(*l.xy, color='#5a4a3a', lw=1)
    for k, (t, p) in A.items():
        if 'building' in t: fill(p, fc='#c9b7a6' if k in houses else '#dddddd', ec='#777', lw=.6)
        elif t.get('leisure') == 'garden' and p.area < 300 or t.get('natural') == 'water': fill(p, fc='#7fb6d6' if t.get('natural') == 'water' else '#a9c58d', ec='#5d7d4a', lw=.4)
    fill(A['r6053715'][1], fc='#e2a15c', ec='k', lw=1.4); fill(A['w1451388965'][1], fc='#c0563b', ec='k', lw=1); fill(A['w196292365'][1], fc='#c0563b', ec='k', lw=1.4)
    a.plot(*O.exterior.xy, color='#c4001a', lw=2.6)
    for r in rim[::2]: a.plot(r[0], r[1], 'o', color='#c4001a', ms=4); a.annotate(f'{r[2]:.1f}', r[:2], xytext=(4, 4), textcoords='offset points', fontsize=9, color='#c4001a')
    seen = []
    for w in out:
        if w['kind'] in ('footway', 'service') or any(np.hypot(w['x'] - u[0], w['y'] - u[1]) < 20 for u in seen): continue
        seen.append((w['x'], w['y'])); a.plot(w['x'], w['y'], 's', color='#0b3d91', ms=9); a.annotate(f"{w['name']}  z {w['z']:.1f}", (w['x'], w['y']), xytext=(-9 if w['x'] > -4900 else 9, -15), ha='right' if w['x'] > -4900 else 'left', textcoords='offset points', fontsize=10, color='#0b3d91', weight='bold')
    for x, y, t in ((-5075, 905, 'Palace\nroof 103 to 105\nforecourt 79'), (-5128, 962, 'New west wing\n(treasure museum)'), (-5082, 942, 'Courtyard\n79'), (-5033, 872, 'SE tower\ntop 112'), (-5012, 977, 'NE tower\ntop 112'), (-4909, 951, 'Torre do Galo\nfoot 81, top 118 with cross'), (-5320, 860, 'Botanic garden, lower terrace\n60 to 62'), (-5330, 945, 'Upper terrace 68'), (-5085, 1048, 'Jardim das Damas'), (-4960, 880, 'Largo da Ajuda'), (-5060, 838, 'Pines\n(Alameda dos Pinheiros)'), (-5330, 1010, 'Cavalry barracks: simple city'), (-5070, 768, 'open slope, view to the river: simple city')):
        a.text(x, y, t, ha='center', va='center', fontsize=11, weight='bold', bbox=dict(fc='white', ec='none', alpha=.75, pad=1.5), zorder=9)
    a.annotate('to the river, 1.2 km', (-5110, 748), (-5110, 760), ha='center', fontsize=11, arrowprops=dict(arrowstyle='->', lw=2)); a.plot([-4900, -4850], [752, 752], 'k', lw=4); a.text(-4875, 756, '50 m', ha='center', fontsize=11)
    a.set_xlim(-5495, -4830); a.set_ylim(745, 1100); a.set_aspect('equal'); a.set_title('Palácio da Ajuda: outline (red, heights in m above Rossio), ways in and out (blue). Brown houses are ours, grey ones stay with the simple city', fontsize=13); f.tight_layout(); f.savefig(HERE / 'shots/01-plan.png', dpi=80); plt.close(f)
    from PIL import Image; Image.open(HERE / 'shots/01-plan.png').convert('RGB').save(HERE / 'shots/01-plan.jpg', quality=88); (HERE / 'shots/01-plan.png').unlink()
