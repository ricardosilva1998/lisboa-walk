# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Packs the place: floor.glb + marks_far.glb (light), near.glb (full), data/solid.json, place.json.   ./run.sh build.py [--light]      floors.py, trees.py, rows.py, paint.py first
No Blender in it; preview.py makes the pictures."""
import json, math, sys
import numpy as np
from kit import Model, beam, lathe, write
from study import HERE
import marks
KIND = dict(asphalt='asphalt', cycle='asphalt', basalt='calcada', calcada='calcada', yard='loose', sett='sett', slab='calcada', lawn='grass', kerb='calcada', blocks='wall', water='water')
FAR = dict(asphalt=(.075, .076, .08), cycle=(.085, .13, .09), basalt=(.066, .068, .071), calcada=(.40, .385, .355), yard=(.26, .25, .23), sett=(.17, .168, .16), slab=(.27, .265, .25), lawn=(.075, .11, .035), kerb=(.42, .40, .36), blocks=(.40, .38, .33), water=(1, 1, 1))
TINT = dict(asphalt=(.95, .95, .97), cycle=(.72, 1.0, .74), basalt=(1, 1, 1), calcada=(1, .98, .94), yard=(.7, .68, .65), sett=(1, 1, 1), slab=(.72, .71, .68), lawn=(.30, .42, .12), kerb=(.95, .93, .9), blocks=(.9, .86, .78), water=(1, 1, 1))
F = np.load(HERE / 'cache/floors.npz'); T, M = F['T'].astype(float), F['M']
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(-1)/2.6
def up(t): n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); d = n[:, 2] < -.05*np.linalg.norm(n, axis=1); t = t.copy(); t[d] = t[d][:, ::-1]; return t
def floor(fine):
    m = Model(not fine)
    for k in sorted(set(M)):
        t = up(T[M == k]); q = t.reshape(-1, 3)[:, :2]
        c = np.array(TINT[k] if fine else FAR[k])*np.ones((len(t), 3, 1)); c = c*(1 + .09*noise(q, 11, 3) + .06*noise(q, 3.1, 4)).reshape(-1, 3, 1) if fine and k != 'water' else c; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])/2; g = (k == 'kerb') & (np.abs(np.linalg.norm(n, axis=1) - .092) < .01) & (np.abs(n[:, 2]) > .08) & (np.linalg.norm(t - np.roll(t, 1, 1), axis=2).max(1) < .72); c = np.where(g[:, None, None], .05, c); m.tris(k if fine or k == 'water' else 'floor_' + KIND[k], t, c)      # 60 x 30 cm plates are the road gullies: iron, not stone
    return m
def paint_lines(m):      # white lines of the river road and zebra crossings; flat strips 6 mm above the asphalt, only near
    from floors import height, way; from shapely.geometry import LineString, Point
    def strip(a, b, w):
        a, b = np.array(a), np.array(b); d = (b - a)/np.hypot(*(b - a)); o = np.array([-d[1], d[0]])*w/2; z = [height(*p) for p in (a - o, b - o, b + o, a + o)]
        return [(*p, q[0] + .006) for p, q in zip((a - o, b - o, b + o, a + o), z)] if all(q and q[1] == 'asphalt' for q in z) else None
    def paint(q): m.quad('plain', *q, (.62, .62, .60))
    for end, off in ((7637, 0), (9908, 0), (9909, 0), (9907, 0), (9910, 0), (9906, 0)):
        l = LineString(way(end))
        for s in np.arange(2, l.length - 3, 8): q = strip(l.interpolate(s).coords[0], l.interpolate(s + 3).coords[0], .14); q and paint(q)
    n = 0
    for end in (6717, 6709, 6427, 6708, 3055, 6710):
        l = LineString(way(end))
        run = []      # a zebra is at least four whole stripes in a row; a footpath that only brushes the road leaves none
        for s in [*np.arange(.5, l.length - .5, 1.0), None]:
            q = None
            if s is not None: p, e = (np.array(l.interpolate(v).coords[0]) for v in (s - .25, s + .25)); d = (e - p)/np.hypot(*(e - p)); o = np.array([-d[1], d[0]])*1.6; c = (p + e)/2; q = strip(c - o, c + o, .5)
            if q: run.append(q); continue
            if len(run) > 3: n += 1; [paint(k) for k in run]
            run = []
    print('zebra crossings', n)
def tree(m, x, y, z, h, r, fine, R):
    foot = min(2.0, h*.38); lean = R.normal(0, .15, 2); top = np.array([x + lean[0], y + lean[1], z + h*.8]); bark = (.16, .13, .10); young = r < 2.2; g = R.uniform(.8, 1.15); col = np.array([.085, .125, .035] if R.random() < .75 else [.15, .15, .04])*g
    if not fine: w = .08 if young else .2; m.quad('plain', (x - w, y - w, z - .1), (x + w, y + w, z - .1), (x + w, y + w, z + foot + .4), (x - w, y - w, z + foot + .4), bark); m.quad('plain', (x + w, y + w, z - .1), (x - w, y - w, z - .1), (x - w, y - w, z + foot + .4), (x + w, y + w, z + foot + .4), bark); lathe(m, 'plain', [(0, foot), (r, foot + (h - foot)*.45), (0, h)], (x, y, z), 4 if young else 6, col); return
    if not young:      # the young ones come from the trees team, parts/trees_lamps/trigo_green.glb; stakes and pit are ours
        mid = np.array([x, y, z]) + (top - [x, y, z])*.5; w = .22; beam(m, 'plain', (x, y, z - .1), mid, w, bark, 5); beam(m, 'plain', mid, top, w*.55, bark, 4)
        for i in range(110):      # branches with leaves, thicker toward the middle
            t = R.uniform(0, 1); a = R.uniform(0, 6.28); q = r*math.sqrt(R.uniform(.05, 1))*math.sin(math.pi*min(1, .22 + .75*t)); c = np.array([x + q*math.cos(a), y + q*math.sin(a), z + foot + (h - foot)*t]); w = R.uniform(.42, .7)*1.5; d = np.array([math.cos(a + 1.57 + R.normal(0, .5)), math.sin(a + 1.57 + R.normal(0, .5)), R.uniform(-.35, .35)]); u = np.array([math.cos(a)*R.uniform(-.2, .8), math.sin(a)*R.uniform(-.2, .8), 1.]); u /= np.linalg.norm(u); s = R.uniform(.5, 1.0)*(.62 + .38*q/r)
            m.quad('leaves', c - d*w/2 - u*w/2, c + d*w/2 - u*w/2, c + d*w/2 + u*w/2, c - d*w/2 + u*w/2, (s*g, s*g, s*.8), uv=[(.02, .02), (.45, .02), (.45, .98), (.02, .98)])
        for i in range(7): a = i*.9 + R.uniform(0, 1); s = R.uniform(.35, .75); p = np.array([x, y, z]) + (top - [x, y, z])*s; beam(m, 'plain', p, p + [r*.7*math.cos(a), r*.7*math.sin(a), r*.6], .02, bark, 3)
    if young:      # three stakes, a frame and a stone rim (photo 39), square to the row
        from trees import lean
        w0 = lean(x); cw, sw = math.cos(w0), math.sin(w0)
        for a in (w0, w0 + 2.09, w0 + 4.19): beam(m, 'plain', (x + .42*math.cos(a), y + .42*math.sin(a), z - .05), (x + .42*math.cos(a), y + .42*math.sin(a), z + 1.75), .035, (.12, .095, .072), 5)
        for a in (w0, w0 + 2.09, w0 + 4.19): beam(m, 'plain', (x + .42*math.cos(a), y + .42*math.sin(a), z + 1.62), (x + .42*math.cos(a + 2.09), y + .42*math.sin(a + 2.09), z + 1.62), .025, (.12, .095, .072), 4)
        from floors import height
        g = lambda p, up: (*p, (height(*p) or (z,))[0] + up)      # rim and earth follow the slope
        o, n = ([(x + (a*cw - b*sw)*k, y + (a*sw + b*cw)*k) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for k in (.75, .65))
        for k in range(4): l = (k + 1) % 4; m.quad('kerb', g(o[k], .035), g(o[l], .035), g(n[l], .035), g(n[k], .035), (.42, .41, .39)); m.quad('kerb', g(o[k], -.05), g(o[l], -.05), g(o[l], .035), g(o[k], .035), (.42, .41, .39)); m.quad('kerb', g(n[l], -.05), g(n[k], -.05), g(n[k], .035), g(n[l], .035), (.42, .41, .39))
        m.quad('plain', *(g(p, .012) for p in n), (.06, .05, .04))
def lamps(m, fine):
    from floors import height, way; from shapely.geometry import LineString
    l = LineString([(505, -777), (612, -752), (690, -729), (762, -696), (841, -665), (902, -638), (1080, -598)])
    for side in (-7.5, 8.5):
        o = l.offset_curve(side)
        for s in np.arange(12, o.length - 5, 32):
            x, y = o.interpolate(s).coords[0]; f = height(x, y)
            if f is None or f[1] in ('asphalt', 'cycle'): continue
            q = np.array(l.interpolate(l.project(__import__('shapely').Point(x, y))).coords[0]) - (x, y); q /= np.hypot(*q); z = f[0]
            if f[1] == 'yard':      # a house stands there: out to the pavement
                while height(x, y)[1] == 'yard': x, y = x + .2*q[0], y + .2*q[1]
                x, y = x + .4*q[0], y + .4*q[1]; z = height(x, y)[0]
            g = (.10, .11, .115); marks.POSTS.append([round(float(v), 2) for v in (x, y, .12, z - .2, z + 9)])
            if not fine: continue
            beam(m, 'plain', (x, y, z - .1), (x, y, z + 9.6), .075, g, 6 if fine else 3); beam(m, 'plain', (x, y, z + 9.5), (x + 1.5*q[0], y + 1.5*q[1], z + 9.65), .05, g, 4); c = (x + 1.9*q[0], y + 1.9*q[1]); e = np.array([-q[1], q[0]])*.13; m.prism('plain', [tuple(c - q*.4 - e), tuple(c + q*.4 - e), tuple(c + q*.4 + e), tuple(c - q*.4 + e)], z + 9.6, z + 9.7, g, bottom=True)
def make(fine):
    marks.WALLS.clear(); marks.POSTS.clear(); out = {}; R = np.random.default_rng(8); m = Model(not fine)
    for n, f in marks.MAKERS.items():
        if fine: m = Model(); out[n] = m
        f(m, fine)
    s = np.load(HERE / 'cache/shell.npz'); m.tris('plain', s['T'], s['C']) if not fine else out.setdefault('shell', Model()).tris('plaster', s['T'], s['C']); t = Model() if fine else m
    for x, y, z, h, r in json.loads((HERE / 'data/trees.json').read_text()): tree(t, x, y, z, h, r, fine, R); marks.POSTS.append([x, y, .45 if r < 2.2 else .3, round(z - .2, 2), round(z + 1.8, 2)])
    lamps(t, fine)
    if fine:
        from floors import DOCK, SHELL, height; from shapely.geometry import LineString; import shapely
        g = lambda x, y: (height(x, y) or (-6.7,))[0]; r = shapely.segmentize(DOCK.buffer(.5, join_style='mitre').exterior.difference(SHELL.buffer(1)), 12); r = shapely.line_merge(r); f = out['fence'] = Model()
        for l in getattr(r, 'geoms', [r]): marks.fence(f, list(l.coords), g)
        marks.fence(f, list(shapely.segmentize(LineString(barrier_line()), 12).coords), g)
    if fine: out['trees'] = t; out['lines'] = Model(); paint_lines(out['lines'])
    for r, z in (([(741.08, -666.06), (839.89, -620.01), (853.18, -648.3), (754.37, -694.35)], 9), ([(680.24, -715.28), (738.08, -689.51), (743.14, -700.78), (685.28, -726.53)], 3), ([(890.77, -587.73), (861.95, -600.94), (866.89, -611.65), (852.34, -618.32), (847.32, -607.47), (842.37, -609.74), (858.68, -645.56), (900.41, -626.22), (888.61, -606.23), (885.82, -600.2), (894.66, -596.15)], 9)): marks.stop(r, -8, z)
    return out if fine else {'marks': m}
from floors import DOCK
def above():      # seen from 100 m up and more: landmarks, ground without kerbs, flat house fronts with dark windows; at most 1 MB and 25,000 triangles (far/NOTES.md)
    m = Model(True); R = np.random.default_rng(8); w, p = [list(marks.WALLS), list(marks.POSTS)]
    for n, f in marks.MAKERS.items():
        if n != 'bougain': f(m, False)
    marks.WALLS[:], marks.POSTS[:] = w, p; s = np.load(HERE / 'cache/shell.npz'); m.tris('plain', s['T'], s['C'])
    for k in sorted(set(M) - {'kerb', 'blocks', 'water'}): m.tris('plain', up(T[M == k]), FAR[k])
    m.tris('plain', T[M == 'blocks'], FAR['blocks']); m.flat('water', DOCK, -11.5)
    for x, y, z, h, r in json.loads((HERE / 'data/trees.json').read_text()): lathe(m, 'plain', [(0, h*.3), (r, h*.6), (0, h)], (x, y, z), 4 if r < 2.2 else 6, np.array([.085, .125, .035])*R.uniform(.8, 1.15))
    for f in json.loads((HERE / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); L = math.dist(a, b); d = (b - a)/L; o = np.array([d[1], -d[0]]); z0 = min(f['z']) - .3; col = [(int(f.get('plaster', 'ddd5c2')[i:i + 2], 16)/255)**2.2 for i in (0, 2, 4)]; P = lambda s, z, k=0.: (*(a + d*s + o*k), z); m.quad('plain', P(0, z0), P(L, z0), P(L, f['top']), P(0, f['top']), col)
        n = max(1, round((f['top'] - max(f['z']))/3.4)); g = (f['top'] - max(f['z']))/n
        for i in range(n):
            for s in f['bays']: m.quad('plain', *(P(s + u, max(f['z']) + g*i + v, .1) for u, v in ((-.55, g*.2), (.55, g*.2), (.55, g*.8), (-.55, g*.8))), (.03, .035, .04))
    for k, l in m.p.items():      # nothing smaller than half a metre
        for i, (T_, *r) in enumerate(l): big = np.linalg.norm(T_ - np.roll(T_, 1, 1), axis=2).max(1) > .9; l[i] = (T_[big], *(q[big] for q in r))
    return m
def barrier_line():
    from floors import way
    return way(6732)
def barrier():      # the port's fence and the edges one could fall over: a wall on both sides
    from floors import way
    E = [(way(6732), 1.9)] + [(w['p'], 1.0) for w in json.loads((HERE / 'data/osm.json').read_text())['ways'] if str(w['id']).endswith('4159')]; return [[*(round(v, 2) for v in (*p, *q)), -9, round(-6.6 + h, 1)] for l, h in E for a, b in zip(l, l[1:]) for p, q in ((a, b), (b, a))]
if __name__ == '__main__':
    far = make(False); (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=marks.WALLS + json.loads((HERE / 'data/rowwalls.json').read_text()) + barrier(), posts=marks.POSTS), separators=(',', ':'))); MATS_ = floor(False); write('floor.glb', {'floor': MATS_}, pictures=False); write('marks_far.glb', far, pictures=False); write('above.glb', {'above': above()}, pictures=False)
    if '--light' not in sys.argv: n = make(True); n['ground'] = floor(True); write('near.glb', n); print({k: v.count() for k, v in n.items()})
