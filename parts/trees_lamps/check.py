# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Checks part.glb itself (needs numpy and pillow): python check.py. Fails loudly when a contract rule is broken."""
import io, json, pathlib, struct
import numpy as np
from PIL import Image
p = pathlib.Path(__file__).with_name('part.glb'); b = p.read_bytes(); n = struct.unpack('<I', b[12:16])[0]; g = json.loads(b[20:20 + n]); B = b[28 + n:]
def acc(i): a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(B, '<' + t, a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k)
use = {}
for o in g['nodes']:
    if 'mesh' in o: use.setdefault(o['mesh'], []).append(o['name'])
total, bad = 0, []
for i, m in enumerate(g['meshes']):
    t = sum(g['accessors'][q['indices']]['count'] // 3 for q in m['primitives']); total += t * len(use[i]); cover = np.zeros((1024, 1024), np.uint8); over = 0
    for q in m['primitives']:
        if 'leaves' in m['name']:                              # LESSONS.md: scattered small pieces get no lightmap
            if 'TEXCOORD_1' in q['attributes']: bad.append(m['name'] + ' has a lightmap UV')
            continue
        if 'TEXCOORD_1' not in q['attributes']: bad.append(m['name'] + ' has no lightmap UV'); continue
        uv = acc(q['attributes']['TEXCOORD_1']); T = uv[acc(q['indices']).reshape(-1, 3)] * 1024
        if uv.min() < -1e-4 or uv.max() > 1.0001: bad.append(m['name'] + ' lightmap UV leaves 0..1'); continue
        for a, d, c in T:                                     # pixel centres strictly inside each triangle
            x0, y0 = np.floor(np.minimum(np.minimum(a, d), c)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, d), c)).astype(int); D = (d[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (d[1] - a[1]); s = cover[y0:y1, x0:x1]
            if abs(D) < 1e-6 or not s.size: continue
            Y, X = np.mgrid[y0:y0 + s.shape[0], x0:x0 + s.shape[1]] + .5; u = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / D; v = ((d[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (d[1] - a[1])) / D; ins = (u > 1e-3) & (v > 1e-3) & (u + v < .999); over += int((s[ins] > 0).sum()); s[ins] = 1
    r = over / max(1, int(cover.sum())); print(f"{m['name']:26s} {t:6d} tris x{len(use[i])}  lightmap fill {cover.mean():.2f} overlap {r:.4f}")
    if r > .002: bad.append(m['name'] + ' lightmap overlaps')
for m in g['materials']: print(m['name'], m.get('alphaMode', 'OPAQUE'), m.get('alphaCutoff', ''), 'double' if m.get('doubleSided') else 'single', list(m.get('extensions', {})))
for im in g['images']:
    v = g['bufferViews'][im['bufferView']]; s = Image.open(io.BytesIO(B[v.get('byteOffset', 0):][:v['byteLength']])).size; print(im['name'], im['mimeType'], s, v['byteLength'] // 1024, 'kB')
    if im['mimeType'] not in ('image/webp', 'image/jpeg') or any(q & (q - 1) for q in s): bad.append(im['name'] + ' format or size')
bad += [m['name'] + ' is not MASK' for m in g['materials'] if m['name'].startswith('leaf') and m.get('alphaMode') != 'MASK']; mb = len(b) / 1e6
# ---------- round 3, finding D, proved on the GLB alone: every leaf card starts on wood, twigs are thick enough, bend gently and do not hang low
CROWN = {'square': (2.7, 3.0), 'kerb': (3.1, 3.5)}              # fork and skirt, trees.py; heights in the mesh's own metres (y is up in a GLB)
floor = lambda kind, P: np.interp(np.hypot(P[:, 0], P[:, 2]), (1., 2.4), (CROWN[kind][0] + .7, CROWN[kind][1])) - .3      # under() in trees.py, with 0.3 m for the curve between two nodes
def pieces(I, n):
    """Label per vertex: which connected piece of the mesh it belongs to."""
    par = list(range(n))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a, d, c in I.tolist(): a, d, c = find(a), find(d), find(c); par[d] = a; par[c] = a
    return np.array([find(i) for i in range(n)])
def tri_dist(q, A, D, C):
    """Distance from point q to each triangle A D C."""
    ab, ac, ap = D - A, C - A, q - A; d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1); e, f, h = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1); den = np.maximum(e * h - f * f, 1e-18); v, w = (h * d1 - f * d2) / den, (e * d2 - f * d1) / den
    seg = lambda a, d: np.linalg.norm(q - a - (d - a) * np.clip(((q - a) * (d - a)).sum(1) / np.maximum(((d - a) ** 2).sum(1), 1e-18), 0, 1)[:, None], axis=1)
    return np.where((v >= 0) & (w >= 0) & (v + w <= 1), np.linalg.norm(ap - ab * v[:, None] - ac * w[:, None], axis=1), np.minimum(np.minimum(seg(A, D), seg(D, C)), seg(C, A)))
def to_surface(Q, T, cell=.3):
    """Distance of each point in Q to the nearest of the triangles T (m x 3 x 3), looked up in boxes of 0.3 m."""
    box = {}
    lo, hi = np.floor(T.min(1) / cell).astype(int), np.floor(T.max(1) / cell).astype(int)      # a triangle is listed in every box it reaches: twig pieces can be half a metre long
    for i, (a, d) in enumerate(zip(lo.tolist(), hi.tolist())):
        for x in range(a[0], d[0] + 1):
            for y in range(a[1], d[1] + 1):
                for z in range(a[2], d[2] + 1): box.setdefault((x, y, z), []).append(i)
    out = np.full(len(Q), 9.)
    for n, q in enumerate(Q):
        k = np.floor(q / cell).astype(int); idx = [i for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for i in box.get((k[0] + x, k[1] + y, k[2] + z), ())]
        if idx: out[n] = tri_dist(q, T[idx, 0], T[idx, 1], T[idx, 2]).min()
    return out
byname = {m['name']: m['primitives'][0] for m in g['meshes']}
for name in sorted(byname):
    if not name.endswith('_leaves'): continue
    q = byname[name]; V, UV, I = acc(q['attributes']['POSITION']).astype(float), acc(q['attributes']['TEXCOORD_0']), acc(q['indices']).reshape(-1, 3); lab = pieces(I, len(V)); order = np.argsort(lab, kind='stable'); cut = np.flatnonzero(np.diff(lab[order])) + 1; foot = []
    for c in np.split(order, cut): u = UV[c, 0]; foot.append(V[c[u < u.min() + 1e-4]].mean(0))      # a card's first row has the stalk in its middle
    w = byname[name.replace('_leaves', '_wood')]; WV, WI = acc(w['attributes']['POSITION']).astype(float), acc(w['indices']).reshape(-1, 3); d = to_surface(np.array(foot), WV[WI]); jac = name.startswith('jacaranda')
    print(f"{name:26s} {len(foot):5d} cards, foot to wood: median {np.median(d) * 100:.1f} cm, worst {d.max() * 100:.1f} cm, over 1 cm {int((d > .01).sum())}, over 15 cm {int((d > .15).sum())}")
    if jac and d.max() > .01: bad.append(f'{name}: {int((d > .01).sum())} leaf cards start more than 1 cm from wood')
    if not jac: continue
    # twigs: a tube's rings share one texture v. Middle and radius of each ring, then length, bends and height
    _, same = np.unique(np.round(WV, 5), axis=0, return_inverse=True); same = same.ravel(); lab = pieces(same[WI], same.max() + 1)[same]; v = acc(w['attributes']['TEXCOORD_0'])[:, 1]; order = np.argsort(lab, kind='stable'); twigs = limbs = worst = elbow = thin = low = blunt = 0; kind = name.split('_')[1][:-1]
    for c in np.split(order, np.flatnonzero(np.diff(lab[order])) + 1):          # rings: without the point that closes a twig's end
        rings = [np.unique(np.round(WV[c[v[c] == k]], 5), axis=0) for k in np.unique(v[c])]; sides = min(map(len, rings)); rings = [r[np.argsort(-np.linalg.norm(r - r.mean(0), axis=1))[:sides]] for r in rings]; mid = np.array([r.mean(0) for r in rings]); rad = np.array([np.linalg.norm(r - m, axis=1).mean() for r, m in zip(rings, mid)])
        blunt = max(blunt, rad[0])      # v runs backwards in a GLB: the first ring is the end
        if len(mid) > 8 and rad.max() >= .03: e = np.diff(mid, axis=0); e = e[2:] / np.linalg.norm(e[2:], axis=1)[:, None]; limbs += 1; elbow = max(elbow, np.degrees(np.arccos(np.clip((e[:-1] * e[1:]).sum(1), -1, 1))).max())
        if len(mid) < 2 or rad.max() >= .03 or rad.min() < .004: continue      # limbs, trunk, stubs and scars are not twigs
        twigs += 1; e = np.diff(mid, axis=0); L = np.linalg.norm(e, axis=1); t = e / L[:, None]; thin = max(thin, .0125 - rad.min()); low = max(low, L[((mid[:-1] + mid[1:]) / 2)[:, 1] < floor(kind, (mid[:-1] + mid[1:]) / 2)].sum())
        if len(t) > 1: worst = max(worst, np.degrees(np.arccos(np.clip((t[:-1] * t[1:]).sum(1), -1, 1))).max())
    print(f"{'':26s} {twigs:5d} twigs: sharpest joint {worst:.1f} deg, thinnest radius {(.0125 - thin) * 100:.2f} cm, longest run under the crown's floor: {low:.2f} m; {limbs} limbs: sharpest joint {elbow:.1f} deg; thickest end of any wood {blunt * 100:.1f} cm radius")
    if blunt > .0165: bad.append(f'{name}: a branch ends blunt, {blunt * 100:.1f} cm radius')
    if elbow > 15.5: bad.append(f'{name}: a limb joint bends {elbow:.0f} degrees')      # half a degree for the lumpy bark: the middle lines in trees.py bend 13 at most
    size = np.linalg.norm(V[I] - V[I][:, [1, 2, 0]], axis=2).max(); print(f"{'':26s} largest leaf card {size:.2f} m corner to corner")
    if size > .54: bad.append(f'{name}: a leaf card is {size:.2f} m across')
    if worst > 15.5: bad.append(f'{name}: a twig joint bends {worst:.0f} degrees')
    if thin > .0006: bad.append(f'{name}: a twig is thinner than 1.2 cm radius')
    if low > .62: bad.append(f'{name}: a twig runs {low:.2f} m under the crown floor')
# clearances in the street, metres (x, height, -y): nothing of a jacaranda within 0.3 m of an evergreen leaf or a lamp, nor over the road lower than 4.5 m
def placed(pick):
    out = {}
    for o in g['nodes']:
        if 'mesh' not in o or not pick(o['name']): continue
        x, y, z, w = o.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * o.get('scale', (1, 1, 1))
        out[o['name']] = np.concatenate([(acc(q['attributes']['POSITION']).astype(float) @ R.T + o.get('translation', (0, 0, 0)))[acc(q['indices']).reshape(-1, 3)] for q in g['meshes'][o['mesh']]['primitives']])
    return out
things = {'evergreen leaves': np.concatenate(list(placed(lambda n: n.startswith('evergreen') and 'leaves' in n).values())), 'lamp': np.concatenate(list(placed(lambda n: n.startswith('lamp')).values()))}
for name, T in placed(lambda n: n.startswith('jacaranda')).items():
    Q = np.concatenate([T[:, 0], T[:, 1], T[:, 2], T.mean(1), (T[:, 0] + T[:, 1]) / 2, (T[:, 1] + T[:, 2]) / 2, (T[:, 2] + T[:, 0]) / 2]); far = []
    for what, O in things.items():
        O = O[((O.max(1) > Q.min(0) - .6) & (O.min(1) < Q.max(0) + .6)).all(1)]; q = Q[((Q > O.min((0, 1)) - .6) & (Q < O.max((0, 1)) + .6)).all(1)] if len(O) else Q[:0]; d = to_surface(q, O).min() if len(q) else 9.; far.append(f'{what} ' + (f'{d:.2f} m' if d < .3 else 'over 0.3 m'))
        if d < .295: bad.append(f'{name} is {d:.2f} m from {what}')
    road = Q[(Q[:, 0] > -33.4) & (Q[:, 0] < -22.9) & (Q[:, 1] > .2)]; low = road[:, 1].min() if len(road) else 9.; print(f"{name:26s} clear of: {', '.join(far)}; lowest over the road {low:.2f} m; lowest {Q[:, 1][Q[:, 1] > 2].min():.2f} m")
    if low < 4.45: bad.append(f'{name} hangs {low:.2f} m over the road')
light = {m['name']: m.get('extras', {}).get('leaf_light') for m in g['materials']}; print('leaf_light', {k: v for k, v in light.items() if v})
if not light.get('leaf_jacaranda') or light.get('leaf_privet'): bad.append('leaf_light must be on leaf_jacaranda only')
print(f'TOTAL {total} triangles drawn, {mb:.2f} MB, meshes {len(g["meshes"])}, nodes {sum(map(len, use.values()))}')
if total > 300000 or mb > 17: bad.append('over budget')
raise SystemExit('BAD: ' + '; '.join(bad) if bad else 0)
