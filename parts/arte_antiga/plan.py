# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of one place: reads <place>/data/plan.json, writes <place>/place.json (its edge along whole triangles of the simple city) and <place>/shots/01-plan.jpg, prints overlaps with every other place, border heights, houses inside.   run.sh ../arte_antiga/plan.py <place>
data/plan.json: name, add, outline [[x, y] or {"follow": other place, "x": [from, to]}], ways [[x, y, text]], marks [[x, y, number]], own (map ids coloured as landmark), views {name: [x, y, tx, ty]}"""
import sys; from area import *
import glob, shapely; from shapely.geometry import Polygon, LineString
import measure as M
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; import matplotlib.patheffects as pe
p = sys.argv[1]; D = ROOT / 'parts' / p; J = json.loads((D / 'data/plan.json').read_text()); (W, T, R), g, s = load(p); b = BOX[p]
def follow(place, x0, x1):
    """The neighbour's own northern edge between two x, so both outlines share every point."""
    o = json.loads((ROOT / 'parts' / place / 'place.json').read_text())['outline']; best = None
    q = o + o[:1]; hit = lambda x: max(((a[1] + (x - a[0]) * (c[1] - a[1]) / (c[0] - a[0])) for a, c in zip(q, q[1:]) if min(a[0], c[0]) <= x <= max(a[0], c[0]) and a[0] != c[0]), default=None)
    xs = sorted({x0, x1, *(a[0] for a in o if min(x0, x1) < a[0] < max(x0, x1) and abs(hit(a[0]) - a[1]) < .02)}, reverse=x1 < x0); return [[x, round(hit(x), 2)] for x in xs]
def snap(g, u):
    """Our edge runs along whole ground triangles of the simple city (the page hides them whole, by their middle) wherever no neighbour u fixes it: no hole, nothing drawn twice. As in parts/santos/outline.py; check: tools/zonecheck.py, outline()."""
    from importlib import util
    m = util.spec_from_file_location('city_tiles', ROOT / 'parts/cais_do_sodre/tiles.py'); t = util.module_from_spec(m); m.loader.exec_module(t); X = t.read(g.buffer(60).bounds)[0]; q = shapely.polygons(X[:, :, :2]); k = shapely.area(q) > 1e-3; c, q = X[k].mean(1), q[k]
    mine = shapely.contains_xy(g, c[:, 0], c[:, 1]); theirs = shapely.contains_xy(u, c[:, 0], c[:, 1]) & ~mine; fixed = theirs | shapely.intersects(q, u.buffer(.05)) | shapely.contains_xy(shapely.unary_union([h for h, _ in H]), c[:, 0], c[:, 1])      # triangles under houses or at a neighbour's line keep their side
    side, V = {}, X[k][:, :, :2].round(2)
    for i, v in enumerate(V):
        for j in range(3): side.setdefault(frozenset((tuple(v[j]), tuple(v[j - 1]))), []).append(i)
    for _ in range(30):      # a thin spike or notch changes sides: a triangle whose edges to the other side are over 1.6 times as long as those to its own; each change makes the edge shorter, so this ends
        n = 0
        for i in np.flatnonzero(~fixed):
            l = {True: 0., False: 0.}
            for j in range(3):
                for o in side[frozenset((tuple(V[i][j]), tuple(V[i][j - 1])))]:
                    if o != i and not theirs[o]: l[bool(mine[o] == mine[i])] += float(np.hypot(*(V[i][j] - V[i][j - 1])))
            if l[False] > 1.6 * l[True]: mine[i] = not mine[i]; n += 1
        if not n: break
    whole = lambda q: shapely.union_all(q, grid_size=.01)
    g = whole(q[mine]).union(whole(q[theirs]).intersection(g)).union(g.difference(whole(q).buffer(.02))).buffer(.03, join_style='mitre').buffer(-.03, join_style='mitre').difference(u); g = max(getattr(g, 'geoms', [g]), key=lambda p: p.area); return Polygon(g.exterior).difference(u)
out = []
for q in J['outline']: out += follow(q['follow'], *q['x']) if isinstance(q, dict) else [q]
O = Polygon(out); assert O.is_valid, shapely.is_valid_reason(O)
H = [(q.buffer(0), O.contains(q.centroid)) for i, q, t in M.rings() if q.intersects(O)]      # no house is cut: whole in when its middle is inside, whole out when not
others = shapely.unary_union([Polygon(o if isinstance(o[0][0], (int, float)) else o[0]).buffer(0) for f in glob.glob(str(ROOT / 'parts/*/place.json')) if pathlib.Path(f).parent.name != p and (o := json.loads(open(f).read()).get('outline'))])
O = O.union(shapely.unary_union([q for q, k in H if k])).difference(shapely.unary_union([q for q, k in H if not k])).difference(others); O = O.buffer(-.6, join_style=2).buffer(.6, join_style=2).intersection(O.buffer(.01))
O = max(getattr(O, 'geoms', [O]), key=lambda q: q.area); O = snap(Polygon(O.exterior).simplify(.04).difference(others), others); O = shapely.geometry.polygon.orient(max(getattr(O, 'geoms', [O]), key=lambda q: q.area)); out = [[round(v, 2) for v in q] for q in O.exterior.coords[:-1]]
old = json.loads((D / 'place.json').read_text()) if (D / 'place.json').exists() else {}
(D / 'place.json').write_text(json.dumps({**old, 'name': J['name'], 'add': J['add'], 'outline': out, 'planned': True}, ensure_ascii=False))
near = {}
for f in sorted(glob.glob(str(ROOT / 'parts/*/place.json'))):
    n = pathlib.Path(f).parent.name; o = json.loads(open(f).read()).get('outline')
    if n == p or not o: continue
    o = o if isinstance(o[0][0], (int, float)) else o[0]; q = Polygon(o).buffer(0)
    if q.intersects(O.buffer(60)): near[n] = q; print('neighbour', n, 'overlap', round(q.intersection(O).area, 2), 'm2, shared or close border', round(O.exterior.intersection(q.buffer(.05)).length), 'm'); assert q.intersection(O).area < 1, n
print('area', round(O.area), 'm2; border heights (laser):'); hs = []
for a, c in zip(out, out[1:] + out[:1]): z = float(np.nanmedian(sample(p, g, *[np.array(v) for v in zip(*[(a[0] + i, a[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)])]))); hs.append(round(z, 1))
print(' '.join(f'({a[0]:.0f},{a[1]:.0f}) {z}' for a, z in list(zip(out, hs))[::max(1, len(out) // 25)]))
inside = [(i, q, t) for i, q, t in M.rings() if O.contains(q.centroid) and q.area > 25]; cut = [i for i, q, t in inside if not O.contains(q)]; out_cut = [i for i, q, t in M.rings() if not O.contains(q.centroid) and q.intersection(O).area > 5]
print(len(inside), 'houses inside, reaching over the border:', cut, '; houses outside reaching in:', out_cut)
rows = []
for i, q, t in inside:
    lo, hi, eave, mid, top = M.heights(q); q = shapely.geometry.polygon.orient(q); rows.append(dict(id=str(i), ring=[[round(v, 2) for v in c] for c in q.exterior.coords[:-1]], ground=lo, ground_high=hi, eaves=eave, middle=mid, top=top, own=str(i) in map(str, J['own']), **{k: t[k] for k in ('name', 'building:levels') if k in t}))
(D / 'data/bodies.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
x0, y0, x1, y1 = O.buffer(35).bounds; f, a = plt.subplots(figsize=(17, 17 * (y1 - y0) / (x1 - x0) + 1.6)); halo = [pe.withStroke(linewidth=3, foreground='w')]
lo, hi = np.nanpercentile(sample(p, g, *np.meshgrid(np.linspace(x0, x1, 60), np.linspace(y0, y1, 60))), (1, 99))
im = a.imshow(g, origin='lower', extent=(b[0], b[2], b[1], b[3]), cmap='terrain', vmin=lo - (hi - lo) * .35, vmax=hi + (hi - lo) * .3, alpha=.75); f.colorbar(im, ax=a, shrink=.6, label='ground z (height above sea - 10.3)')
cs = a.contour(np.arange(b[0], b[2] + .1), np.arange(b[1], b[3] + .1), g, levels=np.arange(-8, 60, 2), colors='k', linewidths=.3, alpha=.5); a.clabel(cs, fontsize=6)
for i, q, t in M.rings():
    k = str(i) in map(str, J['own']); a.fill(*q.exterior.xy, fc='#c8452f' if k else '#e9c79a' if O.contains(q.centroid) else '#bbbbbb', ec='k', lw=.6, alpha=.95)
for i, w in W.items():
    t = w['tags']; h = t.get('highway'); c = '#0070c0' if 'railway' in t else '#8a2be2' if h == 'steps' else '#777' if h in ('footway', 'path', 'cycleway') else '#444' if h else '#a03000' if t.get('barrier') in ('wall', 'retaining_wall') else '#20a020' if 'leisure' in t else None
    if c: a.plot(*zip(*w['pts']), color=c, lw=1.6 if h == 'steps' else 1)
for e in T.values():
    if e['tags'].get('natural') == 'tree': a.plot(*e['p'], 'o', color='#187018', ms=5)
for n, q in near.items():
    a.plot(*q.exterior.xy, color='#0050ff', lw=2); c = q.intersection(shapely.box(x0, y0, x1, y1))
    if not c.is_empty: a.text(c.representative_point().x, c.representative_point().y, f'parts/{n}', color='#0050ff', fontsize=13, weight='bold', ha='center', path_effects=halo)
a.plot(*zip(*(out + out[:1])), color='red', lw=3)
last = None
for q, z in zip(out, hs):
    if last and np.hypot(q[0] - last[0], q[1] - last[1]) < 14: continue
    last = q; a.text(*q, f'{z:+.1f}', fontsize=8, color='#b00000', weight='bold', path_effects=halo, ha='center')
for x, y, t in J['ways']: a.text(x, y, t, fontsize=10, color='k', path_effects=halo, ha='center')
for x, y, t in J['marks']: a.text(x, y, t, fontsize=13, color='w', weight='bold', ha='center', va='center', bbox=dict(boxstyle='circle', fc='k'))
a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect('equal'); a.set_title(f"{J['name']}\nred line = our outline with border heights, blue = neighbours, dark red = landmarks\nsand = plain houses we build, grey = simple city, purple = steps"); a.grid(alpha=.2); f.tight_layout(); f.savefig(D / 'shots/01-plan.jpg', dpi=95, bbox_inches='tight', pil_kwargs=dict(quality=85))
