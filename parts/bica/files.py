# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Floor, backs, models -> floor.glb (light, carries the walking), part.glb (near), place.json, data/walls.json with ramp and station.   $U parts/bica/files.py   (last of: place.py, paving.py, fronts.py, models.py, files.py)
Pavings: parts/figueira/tex_ground."""
import json
import numpy as np, shapely
from shapely.geometry import Polygon
import place, paving as G, glb, tex as X, tiles, lines
H = place.H
FLOOR = dict(sett=('sett', 'sett', .92, (7.5, 3.75)), cubes=('calcada', 'field', .86, (7.2, 7.2)), step=('steps', 'stone', .82, (4., 2.)), edge=('edge', 'stone', .82, (4., 2.)), kerb=('side', 'slab', .85, (3.6, 3.6)), riser=('riser', 'stone', .88, (4., 4.)), steel=('steel', None, .42, None), groove=('groove', None, .9, None))
FLAT = dict(sett=(.16, .145, .125), cubes=(.42, .40, .36), step=(.46, .42, .36), edge=(.45, .37, .32), kerb=(.40, .38, .34), riser=(.33, .31, .28), steel=(.13, .118, .105), groove=(.02, .02, .02)); TINT = dict(sett=(.86, .74, .62), cubes=(1.04, .98, .88), riser=(.9, .86, .8))          # the sett picture is blue, the street warm (422, 473)
MODEL = dict(plaster=.88, paint=.5, body=.65, stone=.85, iron=.55, glass=.08, pane=.05, tile=.4, fartile=.5, azulejo=.3, roof=.9, lamp=.3, glow=.5)
def flat(t):          # picture coordinates in metres: level along the face, and up its slope
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; h = np.c_[-n[:, 1], n[:, 0], np.zeros(len(n))]; l = np.linalg.norm(h, axis=1, keepdims=True); h = np.where(l > .05, h/np.maximum(l, 1e-9), (1., 0, 0)); v = np.cross(n, h); return np.stack([(t*h[:, None]).sum(2), -(t*v[:, None]).sum(2)], -1)
_s = np.linspace(228.32, G.gate(0) - .3, 25); HALL = Polygon(np.r_[G.pt(_s, G.HALL_L + .05)[:, :2], G.pt(_s[::-1], G.HALL_R - .05)[:, :2]]); shapely.prepare(HALL)
def dim(t):          # the page lights every room like the street: inside the hall it gets dark two metres from either opening (529, 482)
    p = t.reshape(-1, 3); w = np.ones(len(p)); i = shapely.contains_xy(HALL, p[:, 0], p[:, 1]) & (p[:, 2] < 7.1); a = np.array(G.pt(228.15, 0)[0][:2]); d = np.linalg.norm(p[i, :2] - a, axis=1); e = np.maximum(27.6 - d, 0); w[i] = np.clip(.26 + .6*np.exp(-d/2.2) + .5*np.exp(-e/2.), 0, 1); return w.reshape(-1, 3, 1)
def walls():
    A = json.loads((H / 'data/walls.json').read_text()); W = [w for w in A if len(w) == 6]; u, s = np.array(G.frame([228.15])[2][0]), G.frame([228.15])[0][0]; rel = lambda p: (np.dot(np.subtract(p, s), u), np.dot(np.subtract(p, s), (-u[1], u[0])))
    front = [w for w in W if all(abs(rel(p)[1]) < .6 and -13.9 < rel(p)[0] < 2.9 for p in (w[:2], w[2:4]))]; assert front or len(A) > len(W), 'the front of the station is not among the walls'; front += [w for w in W if {tuple(np.round(w[:2], 0)), tuple(np.round(w[2:4], 0))} == {(-802., -347.), (-792., -353.)}]; W = [w for w in W if w not in front]; new = []
    def wall(a, b, z0, z1, both=False): new.extend([round(float(v), 2) for v in (*p[:2], *q[:2], z0, z1)] + ['bica'] for p, q in (((a, b), (b, a)) if both else ((a, b),)))
    P = lambda s, v: G.pt(s, v)[0]
    for a, b in ((-13.55, -1.62), (1.62, 2.55)): wall(P(228.15, a), P(228.15, b), -3, 16, True)
    for g in (1, -1):
        for a, b in zip(np.linspace(G.RAMP, 228.2, 5)[:-1], np.linspace(G.RAMP, 228.2, 5)[1:]): wall(P(a, g*1.5), P(b, g*1.5), G.zs(b) - .5, G.zs(a) + 3, True)
        wall(P(228.1, g*1.62), P(G.HALL_IN if g < 0 else G.gate(1.62), g*1.62), -8, 7, True)
    for a, b in zip(np.arange(207.5, 224, 1.), np.arange(208.5, 225, 1.)): wall(P(a, 3.9), P(b, 3.9), float(G.terrace(b, 5.)) - .5, float(G.terrace(a, 3.8)) + 1.5, True)          # railing above the lower lane
    wall(P(G.HALL_IN, -1.62), P(G.HALL_IN, G.HALL_R), -8, 7, True); wall(P(G.HALL_IN, G.HALL_R), P(G.gate(G.HALL_R), G.HALL_R), -8, 7, True)
    a, b = np.array((-802.1, -346.6)), np.array((-791.7, -353.2)); d = (b - a)/np.linalg.norm(b - a)
    for u, v in ((0, 8.72), (11.08, 12.3)): wall(a + d*u, a + d*v, -8, 14, True)          # street front, open at the door
    for s0, side in ((17., -1), (236.5, 1)):          # the two cars
        v = side*float(G.gap(s0)); c = [P(s0 + a, v + b) for a, b in ((-3.85, -1), (3.85, -1), (3.85, 1), (-3.85, 1))]; [wall(p, q, G.zs(s0) - 2, G.zs(s0) + 5, True) for p, q in zip(c, c[1:] + c[:1])]
    (H / 'data/walls.json').write_text(json.dumps(W + new, separators=(',', ':'))); return len(W), len(new)
def under(T):          # the simple city's ground climbs under the houses and came through their doors: behind every front it stays at the height of the street before it
    P = T.reshape(-1, 3).copy(); best = np.full(len(P), 1e9); cap = np.full(len(P), 1e9)
    for f in json.loads((H / 'data/houses.json').read_text()):
        a, b = np.array(f['a']), np.array(f['b']); L = np.hypot(*(b - a)); d = (b - a)/L; q = P[:, :2] - a; s, u = q @ d, q @ (d[1], -d[0]); m = (s > -.3) & (s < L + .3) & (u < .12) & (u > -f['deep'] - 1) & (-u < best); best[m] = -u[m]; cap[m] = np.interp(s[m]/L*(len(f['z']) - 1), range(len(f['z'])), f['z']) - .02
    ids = set(json.loads((H / 'data/outline.json').read_text())['houses']); body = shapely.unary_union([g.buffer(.12) for k, (g, *_) in place.feet().items() if k in ids]); shapely.prepare(body); cap[~shapely.contains_xy(body, P[:, 0], P[:, 1])] = 1e9          # only inside the houses, not in the street behind a corner
    s, u = station(P); m = (s > .12) & (u < .06) & (((s < 8.6) & (u > -7.5)) | ((s < 12.4) & (u > -.3))); cap[m] = np.minimum(cap[m], G.LOW - .02)          # the station is no house front: behind its doors, left of the hall, and in the wall
    n = P[:, 2] > cap; P[n, 2] = cap[n]; print('ground under houses lowered:', int(n.sum()), 'corners'); return P.reshape(T.shape)
def station(P): a, b = np.array((-802.1, -346.6)), np.array((-791.7, -353.2)); d = (b - a)/np.hypot(*(b - a)); q = P[..., :2] - a; return q @ d, q @ (d[1], -d[0])          # metres along its front on Rua de Sao Paulo, and out into the street
def split(T, K):          # the paving ran on into the closed rooms of the station, west of the hall, and under() pulled it down there: from the steps one fell onto a ledge under the wall (Alecrim, 23 Dec). Cut at the wall; behind it the floor is drawn, nobody walks on it
    P = lambda s, v: tuple(np.ravel(np.asarray(G.pt(s, v)[0]))[:2]); R = Polygon([(-802.11, -346.64), (-792.98, -331.33), P(G.HALL_IN - 7, G.HALL_R - .05), P(G.gate(G.HALL_R), G.HALL_R - .05)]); assert R.is_valid
    g = shapely.polygons(T[:, :, :2]); w = np.isin(K, ['sett', 'cubes', 'step', 'edge']) & shapely.intersects(R, g); room = w & shapely.contains(R, g); out, kind, inn = [T[~w | room]], [K[~w | room]], [room[~w | room]]
    for t, k, q in zip(T[w & ~room], K[w & ~room], g[w & ~room]):
        n = np.cross(t[1] - t[0], t[2] - t[0])
        if abs(n[2]) < 1e-6: out.append(t[None]); kind.append([k]); inn.append([False]); continue
        for part, r in ((q.difference(R), False), (q.intersection(R), True)):
            for c in shapely.get_parts(shapely.constrained_delaunay_triangles(part)):
                if c.area < 1e-5: continue
                x = np.array(shapely.orient_polygons(c, exterior_cw=n[2] < 0).exterior.coords)[:3]; out.append(np.c_[x, t[0, 2] - ((x - t[0, :2]) @ n[:2])/n[2]][None]); kind.append([k]); inn.append([r])
    T, K, room = np.concatenate(out), np.concatenate(kind), np.concatenate(inn).astype(bool); print('paving cut at the station wall, pieces behind it', int(room.sum())); return T, K, room


def notches(rim, F):          # strips up to 60 cm wide in a notch of the outline: the city's triangle there is hidden (its middle lies inside), so our floor has to count, or a walker stops (lane at (-706, -291), 23 Dec)
    o = Polygon(rim).buffer(0); z = np.load(H / 'cache/floors.npz'); T = z['T'][~np.isin(z['M'], ['steel', 'groove'])].astype(float); ours = shapely.union_all(shapely.buffer(shapely.polygons(T[:, :, :2]), .002)); out = []
    for g in shapely.get_parts(o.buffer(.3).buffer(-.3).difference(o)):
        if g.area > .1 and g.intersection(ours).area > .95 * g.area and not any(f[0].intersects(g.buffer(.1)) for f in F.values()): out.append([[round(x, 2), round(y, 2)] for x, y in g.buffer(.06, join_style=2).simplify(.01).exterior.coords[:-1]])
    return out


def walkable(o):          # nobody can walk on our floor outside the page's outline, and the page hides the city's triangles whole: where both meet (mouth of Travessa do Cabral) walkers stopped, so the outline takes our floor there in
    flat = lambda t: t[np.abs((n := np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9]; z = np.load(H / 'cache/floors.npz'); floor = shapely.polygons(flat(z['T'][np.isin(z['M'], ['sett', 'cubes', 'step', 'edge'])].astype(float))[:, :, :2])
    city = flat(tiles.ground()[0]); c = city.mean(1)[:, :2]; hid = shapely.contains_xy(o, c[:, 0], c[:, 1]); g = shapely.polygons(city[:, :, :2]); by = shapely.distance(g, o) < 5; others = [Polygon(json.loads(f.read_text())['outline']).buffer(0) for f in [tiles.ALECRIM, *(q for q in H.parent.glob('*/place.json') if q.parent.name != 'alecrim')] if f.parent != H and 'outline' in f.read_text()]
    rim = shapely.union_all(shapely.buffer(floor[~shapely.contains(o, floor)], .002)).intersection(shapely.union_all(g[hid & by])).difference(shapely.union_all([o, *g[~hid & by], *others, *[b.buffer(.05) for b, *_ in place.feet().values()]])); wide = o
    homes = shapely.points([b.centroid.coords[0] for b, *_ in place.feet().values()]); homes = homes[~shapely.contains(o, homes)]; new = lambda q: shapely.contains_xy(q, c[:, 0], c[:, 1]) & ~hid
    for r in shapely.get_parts(rim):
        more = shapely.set_precision(shapely.union_all([wide, r.buffer(.012, join_style='mitre')]), .01)          # as the file rounds it
        if r.area < .05 or more.geom_type != 'Polygon': continue
        more = Polygon(more.exterior)
        if shapely.area(g[new(more)]).sum() < .5 and not shapely.contains(more, homes).any(): wide = more
        else: print('outline leaves out', round(r.area, 2), 'm2 at', np.round(r.centroid.coords[0], 1))
    print('outline for the page', round(o.area, 1), '->', round(wide.area, 1), 'm2, triangles of the city laid by us', int(new(wide).sum())); return [[round(x, 2), round(y, 2)] for x, y in shapely.orient_polygons(wide, exterior_cw=not o.exterior.is_ccw).exterior.coords[:-1]], city[new(wide)]
def largo(T, K, own, page):          # the Largo and the city's square meet with steps: a stone face wherever one floor stands higher than the next, along our own outline and along the page's
    flat = lambda t: np.abs((n := np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9
    L = tiles.ground()[0]; m = L.mean(1); L = L[~shapely.contains_xy(page, m[:, 0], m[:, 1]) & flat(L)]; H_ = lines.Height(np.concatenate([T[flat(T) & ~np.isin(K, ['steel', 'groove'])], L])); face = []
    def z(q): h = np.array([H_(q + d) for d in (0, 1e-3, -1e-3)]); return np.nanmax(np.r_[h, np.full((1, len(q)), -99.)], 0)
    shelf = shapely.union_all(shapely.buffer(shapely.polygons(L[shapely.contains_xy(shapely.box(-800, -332, -753, -285), L[:, :, 0].mean(1), L[:, :, 1].mean(1))][:, :, :2]), .001)); rings = [own.exterior, page.exterior] + [r for g in shapely.get_parts(shelf) for r in (g.exterior, *g.interiors)]          # the city's paving reaches over ours in places: its own edge needs a face too
    for ring in rings:
        c = np.array(shapely.segmentize(ring, .2).coords)[:, :2]
        for a, b in zip(c, c[1:]):
            if not (-790 < a[0] < -763 and -322 < a[1] < -297) or np.hypot(*(b - a)) < .005: continue
            d = (b - a)/np.hypot(*(b - a)); w = np.array([d[1], -d[0]]); q = np.array([a + d*.004, b - d*.004]); l, r = z(q + w*.03), z(q - w*.03)
            for hi, lo, o, f in ((l, r, -w, (a, b)), (r, l, w, (b, a))):          # o: towards the lower side
                if (hi < -50).any() or (hi - lo).max() < .04: continue
                (p0, p1), (h0, h1), low = f, hi if f[0] is a else hi[::-1], np.where(lo < -50, hi - 1.8, np.minimum(lo, hi) - .4).min(); p0, p1 = p0 + o*.006, p1 + o*.006; v = [np.r_[p0, low], np.r_[p1, low], np.r_[p1, h1], np.r_[p0, h0]]
                if np.cross(v[1] - v[0], v[2] - v[0])[:2] @ o < 0: v = [v[1], v[0], v[3], v[2]]
                face += [[v[0], v[1], v[2]], [v[0], v[2], v[3]]]
    print('outline: stone face at the Largo', len(face)//2, 'pieces'); return np.concatenate([T, face]), np.concatenate([K, ['riser']*len(face)])
def main():
    d = json.loads((H / 'data/outline.json').read_text()); o = Polygon(d['outline']); F = place.feet(); odd = [k for k in d['houses'] if k in F and not o.contains(F[k][0].centroid)]
    rim, extra = walkable(o)
    (H / 'place.json').write_text(json.dumps(dict(name='Elevador da Bica', add='addBica', outline=rim, floors=notches(rim, F), hide=[[[round(x, 1), round(y, 1)] for x, y in F[k][0].convex_hull.exterior.coords[:-1]] for k in odd] + [[[round(-802.1 + .8443*s - .5358*u, 2), round(-346.6 - .5358*s - .8443*u, 2)] for s, u in ((.5, -.45), (26, -.45), (26, .15), (.5, .15))]], noCars=[[[round(float(v), 1) for v in p[:2]] for p in (*G.pt(np.array([3., 80, 150, 226]), 1.8), *G.pt(np.array([226., 150, 80, 3]), -1.8))]])) + '\n')
    # the last piece of hide: 1 cm of joint between our outline and Alecrim's along Rua de Sao Paulo; the simple city's steep ground came through it and lay across the station's second door. It starts inside the corner: further west it took steps of Calcada da Bica Pequena away (23 Dec)
    z = np.load(H / 'cache/floors.npz'); T, K = z['T'].astype(float), z['M']; T, K = np.concatenate([T, extra]), np.concatenate([K, ['sett']*len(extra)]); T, K = largo(T, K, o, Polygon(rim)); T, K, room = split(T, K); m = np.isin(K, ['sett', 'cubes']); T[m] = under(T[m]); s_, u_ = station(T.mean(1)); m = ~((K == 'kerb') & (s_ > .12) & (s_ < 8.6) & (u_ < .06) & (u_ > -7.5)); T, K, room = T[m], K[m], room[m]; t0 = np.subtract(place.STREET[-1], place.STREET[0]); t0 = t0/np.hypot(*t0); R = np.array([t0, (-t0[1], t0[0])]).T; near, far, tri = glb.Glb(), glb.Glb(), {}
    for k, (name, tex, rough, size) in FLOOR.items():
        m = K == k; t = T[m]
        if not len(t): continue
        p = t[:, :, :2].reshape(-1, 2); w = 1 + .07*glb.noise(p, 11, 3) + .06*glb.noise(p, 3.1, 4) if tex else np.ones(len(p)); w = np.clip(w*(.93 if tex else 1), .6, 1.05).reshape(-1, 3, 1)*dim(t); q = t[:, :, :2] @ R
        uv = None if not tex else (np.stack([q[..., 0] + q[..., 1], t[..., 2]], -1) if k in ('riser', 'kerb') else q[..., ::-1] if k == 'step' else q)/size; tri[k] = near.mesh('bica_' + name, t, w*np.array(TINT.get(k, (1, 1, 1))) if tex else w*FLAT[k], 'bica_floor_' + name, rough, uv, tex, k in ('sett', 'cubes'))
        if k not in ('steel', 'groove', 'riser', 'kerb'):
            for i, n, mat in ((~room[m], name, name), (room[m], name + '_room', 'side')):          # near.js walks on sett, calcada, steps and edge, not on side
                if i.any(): far.mesh('bica_far_' + n, t[i], (w*FLAT[k])[i], 'bica_floor_' + mat, rough, smooth=k in ('sett', 'cubes'))
    t = T[np.isin(K, ['sett', 'cubes', 'step', 'edge'])] - (0, 0, .35); near.mesh('bica_under', t, np.full_like(t, .07), 'bica_floor_groove', .95)          # a dark sheet under the paving: where two pieces meet at different heights, or a crack stays open, one sees shadow and not through the ground
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); steep = np.isin(K, ['sett', 'cubes', 'step', 'edge', 'kerb', 'riser']) & ~room & (abs(n[:, 2]) > 2e-4) & (np.hypot(n[:, 0], n[:, 1]) > 1.45*abs(n[:, 2])); t = T[steep].copy(); t[:, :, 2] = t[:, :, 2].min(1)[:, None]; t[n[steep, 2] < 0] = t[n[steep, 2] < 0][:, ::-1]
    far.mesh('bica_walk', t, np.ones_like(t), 'bica_floor_calcada', .9)          # never drawn (near.js): the walk takes no ground steeper than 1.5, and a steep edge was a gap in the floor one could not step over. A level piece at its lower end closes it
    S = np.load(H / 'cache/shell.npz'); c = np.repeat(S['C'].astype(float)[:, None], 3, 1)
    for g in (near, far): tri['shell'] = g.mesh('bica_shell', S['T'].astype(float), c, 'bica_shell', .9)
    A = np.load(H / 'cache/models.npz'); T, C, K = A['T'].astype(float), np.repeat(A['C'].astype(float)[:, None], 3, 1), A['M']; area = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)/2
    for k, rough in MODEL.items():
        m = K == k; w = 1 + .05*glb.noise(T[m][:, :, :2].reshape(-1, 2) + T[m][:, :, 2:].reshape(-1, 1), 2.3, 5).reshape(-1, 3, 1) if k in ('plaster', 'stone', 'roof') else 1.
        for g, n in ((near, m), (far, m & (area > (.25 if k in ('paint', 'body', 'stone', 'glass') else .1)) & ~np.isin(K, ['iron', 'pane']))):
            if not n.any() or k == 'fartile' and g is near: continue
            c = C[n]*(w if np.isscalar(w) else w[n[m]])*(1 if k == 'glow' else dim(T[n])); pic = k if g is near and k in X.SIZE else None; g.mesh('bica_' + k, T[n], c/X.MEAN if pic else c, 'bica_' + k, rough, flat(T[n])/X.SIZE[k] if pic else None, pic, crease=.8 if k == 'body' and g is near else None); mat = g.J['materials'][-1]
            if k in ('iron', 'lamp', 'glass', 'pane'): mat['doubleSided'] = True
            if k == 'pane': mat['alphaMode'] = 'BLEND'; mat['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, .22]
            if k in ('glow', 'lamp'): mat['emissiveFactor'] = [1., .78, .42] if k == 'glow' else [.05, .05, .04]
        tri[k] = int(m.sum())
    near.save(H / 'part.glb'); far.save(H / 'floor.glb'); print(tri, *(f'{f} {(H / f).stat().st_size/1e6:.2f} MB' for f in ('part.glb', 'floor.glb'))); print('walls (houses, ours)', walls(), 'houses hidden by hand', len(odd)); print('triangles far, drawn', -int(steep.sum()) + sum(a['count'] for a in (far.J['accessors'][p['indices']] for m in far.J['meshes'] for p in m['primitives']))//3)
if __name__ == '__main__': main()
