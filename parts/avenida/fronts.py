# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plain house rows for the tool of parts/chiado (rows.js): every outline edge that looks onto our floor, with pavement and eave heights from the laser. Writes data/houses.json.
uv run -q --with numpy --with shapely python parts/avenida/fronts.py      then: node parts/chiado/rows.check.mjs parts/avenida/data/houses.json"""
import json, math, pathlib, sys
import numpy as np, shapely
from shapely import Point
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import scan
from plan import plan, xy
HAND = {'tivoli': (370, {'w98544531', 'w1055229267'}), 'marques': (1060, {'w822816252'}), 'saojorge': (435, {'w96766860'}), 'shop': (579, {'w99804264'}), 'noticias': (934, {'w96783133'}), 'vitoria': (311, {'w569409942'}), 'lambertini': (294, {'w98544532'}), 'no65': (44, {'r19512139'}), 'no102': (132, {'w633438292'}), 'heritage': (1, {'w98544533'}), 'no69': (60, {'w98056469'}), 'no61': (28, {'w98056467'}), 'no69a': (85, {'w96192128'}), 'no157': (336, {'w1254250318'}), 'mayer': (297, {'r1402729'}), 'no141': (250, {'w96192095'}), 'no193': (597, {'w96851680'}), 'no173': (398, {'w96851683'}), 'no100': (120, {'w98544546'}), 'east28': (28, {'w98544535'}), 'no26': (-37, {'w96192097'}), 'no29': (-28, {'w96192114'}), 'no49': (-2, {'w96192125'})}      # built by hand: file, where along the avenue, houses it replaces. Until <file>_far.glb is there, a plain front stands in
READY = {f: s for f, (s, _) in HAND.items() if (HERE / f'{f}_far.glb').exists() and (HERE / f'{f}.glb').exists()}; SPECIAL = {'w822816252'} | {k for f in READY for k in HAND[f][1]}      # the first one is the monument of the Marques
PALE = ['e6dcc4', 'e9e2d2', 'dfd6c4', 'ece3cf', 'd9d2c6', 'e8dcc0', 'e2d3b4', 'd8c9b0', 'e9d9b8', 'cfd3cf', 'e7c9b4', 'ddc7a0']; COLOUR = ['c9806c', 'e3c478', 'e2b0a4', 'b9ccae', 'dcae62', 'd99c92']      # red, yellow, pink, pale green (photos 263, 275, 279, 282)
PALE = PALE + COLOUR; MODERN = ['d9d5cc', 'cfcac0', 'e2dfd8', 'c9c5bd', 'bfb8ab', 'd6cdbd']
KNOWN = dict(w98544542=dict(gate=[9.55, 13.2, 4.1, 17.4]),      # the way 1147860292 through the house into the yard: from, to along the front, clear height over `base`, depth (modern.js, place.py, gaps.py, near.js)
    w96192129=dict(plaster='d8d4ca', style='glass', panel='e6e4de'),      # no. 21: white bands, thin dark uprights (photo so-04)
    w96192126=dict(style=None, plaster='e6daae', top=26.0, upper=3, pitch=3.72, band=4.9, floors=[[5.5, 'fr', 'low', 'lace'], [10.2, 're', None, 'lace'], [14.6, 'fr', 'c', 'bars']], strings=[[13.9, 14.2]], roof='mansard', dorm=list(range(9)), joinery='white', age='streaks'),      # cream, three high floors, slate mansard (photo so-41)
    r7136148=dict(plaster='c9b294', style='grid', bay=3.0),      # hotel: small windows in a stone grid (photo so-22)
    w99804264=dict(plaster='dcd6c8'), w98544532=dict(plaster='b9b2a4'), w98544531=dict(plaster='e6c987'),
    **{k: dict(plaster='e2ddd0', style='marques', panel='b4c4a4', roof='parapet') for k in ('w96638911', 'w96638914', 'w96638917', 'w96717521', 'w96638901', 'w96638903', 'w96638894', 'w1254250315')})      # facts by house id: photos 183, 241, 299; the houses round the Marques, one design (273, 865)
def main():
    p = plan(); H = {k: g for k, g in p['H'].items() if g.area > 40 and g.distance(p['region']) < 3 and k not in SPECIAL and not {'roof', 'kiosk'} & {p['M']['houses'][k]['tags'].get('building')} and 'building:part' not in p['M']['houses'][k]['tags']}; every = shapely.STRtree(list(p['H'].values())); h = dict(np.load(HERE / 'cache/height.npz')); out = []; look = p['region'].buffer(.8)
    def pave(s, u): i, j = np.clip(((s + 110) * 2).astype(int), 0, h['z'].shape[0] - 1), np.clip(((u - h['corner'][1]) * 2).astype(int), 0, h['z'].shape[1] - 1); return h['z'][i, j] + .12
    def side(r, clear=(1, 2, 4, 6, 8)):
        """The first 11 m (depth of the rows, plain bodies stand behind) round the corner into an open side street, where our floor ends: else a blank wall stands there. South of s 190 every triangle is spent. A round or cut-off corner between the two gets one slanted front."""
        out = []
        for a, b in zip(r, np.roll(r, -1, 0)):
            L = np.hypot(*(b - a)); m = (a + b) / 2
            if L < 5 or m[0] < 190: continue
            d = (b - a) / L; n = np.array([-d[1], d[0]]); near = [p['region'].distance(Point(q)) for q in (a, b)]
            if min(near) > .7 or look.contains(Point(m + n * 1.5)) or any(len(every.query(Point(m + n * t), 'intersects')) for t in clear): continue
            if L > 11: a, b = (a, a + d * 11) if near[0] < near[1] else (b - d * 11, b)
            out.append([a, b, d])
        return out
    def cut(r, u, v):
        """The slanted front between front u and the next one v, as far out as the curve of the outline goes (else a strip of bare ground stays in front of it); u and v grow until they meet it."""
        d = (v[0] - u[1]) / math.dist(v[0], u[1]); n = np.array([-d[1], d[0]]); q = r - u[1]; bulge = max([0, *(float(w @ n) for w in q if -.1 < w @ d < math.dist(v[0], u[1]) + .1 and w @ n < 2)]); o = u[1] + n * bulge
        meet = lambda p, e: p + e * float(((o - p) @ n) / (e @ n)); u[1], v[0] = meet(u[1], u[2]), meet(v[0], v[2]); return [u[1], v[0], d]
    for k, g in H.items():
        r = np.array(shapely.geometry.polygon.orient(g, -1).exterior.coords[:-1]); runs = []; t = p['M']['houses'][k]['tags']      # (s, u) is mirrored: clockwise here, counterclockwise on the map
        for a, b in zip(r, np.roll(r, -1, 0)):
            L = np.hypot(*(b - a)); 
            if L < .05: continue
            d = (b - a) / L; out_ = np.array([-d[1], d[0]]); mid = (a + b) / 2 + out_ * 1.5; free = look.contains(Point(mid)) and not len(every.query(Point(mid), 'intersects'))
            if not free: runs.append(None); continue
            if runs and runs[-1] and abs(runs[-1][2][0] * d[1] - runs[-1][2][1] * d[0]) < .09: runs[-1][1] = b
            else: runs.append([a, b, d])
        if len(runs) > 1 and runs[0] and runs[-1] and abs(runs[-1][2][0] * runs[0][2][1] - runs[-1][2][1] * runs[0][2][0]) < .09: runs[0][0] = runs.pop()[0]
        runs = [q for q in runs if q]; more = side(r, *([(1, 2)] if k == 'w1254250319' else [])) if runs else []; more += [cut(r, u, v) for m in list(more) for q in runs if math.dist(q[0], q[1]) > 4 for u, v in ((q, m), (m, q)) if .5 < math.dist(u[1], v[0]) < 8]; long = [(np.hypot(*(b - a)), i) for i, (a, b, d) in enumerate(runs)]
        if not long or max(long)[0] < 4: continue
        a, b, d = runs[max(long)[1]]; n = np.array([-d[1], d[0]]); T = np.linspace(.12, .88, 12); at = lambda o: float(np.median(scan.at('top', *(a + (b - a) * T[:, None] - n * o).T))); prof = [at(o) for o in (1.5, 2.5, 4, 6, 9)]; eave = max(prof[0], min(prof[1], prof[0] + 1.5)); flat = prof[3] - eave < 1.6; g0 = float(np.median(pave(*(a + (b - a) * T[:, None] + n).T))); tall = eave - g0
        if tall < 5: continue
        upper = max(1, round((tall - 4.3 - .6) / 3.35)); real = int(t['building:levels']) - 1 if t.get('building:levels', '').isdigit() else 0
        if real and 2.55 < (tall - 4.9) / real < 4.7: upper = real                # storeys of the map, where they fit the laser's height; else a storey is an attic in the roof
        elif real > 1 and 2.55 < (tall - 4.9) / (real - 1) < 4.7: upper = real - 1
        rng = np.random.default_rng(abs(hash(k)) % 1000 if 0 else int(k.strip('w r_')[-5:].replace('_', '')) ); new = (flat and tall > 17) or tall > 27; own = dict(plaster=str(rng.choice(MODERN)), roof='parapet', style=['grid', 'piers', 'grid', 'band', 'glass'][int(rng.integers(0, 5))], pitch=round(float(rng.uniform(2.7, 3.2)), 2)) if new else dict(plaster=str(rng.choice(PALE)), pitch=round(float(rng.uniform(2.6, 3.4)), 2)); new or prof[2] - eave < 1.4 or own.update(roof='mansard', dorm=list(range(1, round(max(long)[0] / own['pitch']) - 1, 2))); own.update(KNOWN.get(k, {})); print(k, [round(v - eave, 1) for v in prof], own) if '-v' in sys.argv else None      # one look for all sides of a house
        for i, (a, b, d) in enumerate(runs + more):
            L = float(np.hypot(*(b - a)))
            if L < (2.2 if i < len(runs) else 1.6): continue
            q = a + (b - a) * np.linspace(.02, .98, 9)[:, None] + np.array([-d[1], d[0]]) * 1.; x, y = xy(*np.array([a, b]).T)
            o = dict(id=f'{k}_{i}', a=[round(float(x[0]), 2), round(float(y[0]), 2)], b=[round(float(x[1]), 2), round(float(y[1]), 2)], z=[round(float(v), 2) for v in pave(*q.T)], top=round(eave, 1), base=round(g0 + .1, 2), upper=upper, name='', s=round(float((a[0] + b[0]) / 2)), u=round(float((a[1] + b[1]) / 2)))
            o.update(own); i < len(runs) or o.update(side=1); out.append(o)
    # The corner piece of w1254250319 stands between two walls that meet at 47 degrees, but rows.js slants the backs of two fronts only by the front that touches them, last in the list: two plain stubs touch them at the true angle, else the back walls hang over the lane and the pavement. They stand deep below the ground: at street level their own backs come out of the shop front.
    piece = next((f for f in out if f['id'] == 'w1254250319_3'), None)
    if piece:
        main, lane = (next(f for f in out if f['id'] == 'w1254250319_' + i) for i in '02'); way = lambda f: [(f['b'][i] - f['a'][i]) / math.dist(f['a'], f['b']) for i in (0, 1)]; m, l = way(main), way(lane); off = lambda q, d, k: [round(q[i] + d[i] * k, 2) for i in (0, 1)]
        for i, a, b in (('8', main['b'], off(main['b'], l, 1.05)), ('9', off(lane['a'], m, -1.05), lane['a'])): out.append(dict(id='w1254250319_' + i, a=a, b=b, z=[piece['base'] - 12], top=round(piece['base'] - 7, 2), base=round(piece['base'] - 12, 2), upper=1, name='', s=piece['s'], u=piece['u'], plaster=piece['plaster'], pitch=3, bays=[], floors=[], shops=[], deep=.5, corner=[True, True], roof='parapet', side=1, stub=1))
    for f in out:      # a right-angled corner of one house (as parts/chiado/houses.py): no end walls there, or they stand in the windows round the corner
        for g in out:
            if not (f.get('stub') or g.get('stub')) and f is not g and f['id'].rsplit('_', 1)[0] == g['id'].rsplit('_', 1)[0] and math.dist(f['b'], g['a']) < .05:
                (a, b), (c, d) = ([(q['b'][i] - q['a'][i]) / math.dist(q['a'], q['b']) for i in (0, 1)] for q in (f, g))
                if a * d - b * c > .8: f.setdefault('corner', [False, False])[1] = True; g.setdefault('corner', [False, False])[0] = True
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/houses.json').write_text(json.dumps(out, ensure_ascii=False, indent=0)); ids = {o['id'].rsplit('_', 1)[0] for o in out}; print(len(out), 'fronts of', len(ids), 'houses; metres', round(sum(math.dist(o['a'], o['b']) for o in out)), 'floors', sorted(o['upper'] for o in out))
    return out
if __name__ == '__main__': main()
