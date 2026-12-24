# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Tram wires: contact wire 5.80 m over the rail (as in Rua da Prata and Praça da Figueira) on the map's tracks, cross wires from wall to wall with wall plates, insulators and clamps; traffic lights and no-entry signs at the crossings -> wires.glb, data/posts.json
uv run -q --with numpy --with shapely python parts/fanqueiros/wires.py      after houses.py: the plates sit on the piers between two windows"""
import json, math, pathlib, struct
import numpy as np
from shapely.geometry import LineString, box
import lay
H = pathlib.Path(__file__).resolve().parent; UP, FIX, X = 5.80, 7.75, (157.0, 198.0); houses = json.loads((H / 'data/houses.json').read_text()); P, N, F, C = [], [], [], []; BLACK, GREEN, GREY = (.012, .012, .012), (.012, .055, .040), (.30, .31, .31); ink = [BLACK]      # ink[0]: colour of what is drawn next
def face(pts, n): k = len(P); P.extend(pts); N.extend([n] * len(pts)); C.extend([ink[0]] * len(pts)); F.extend((k, k + i, k + i + 1) for i in range(1, len(pts) - 1))
def tube(pts, r, sides=3):
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); d = q - p; l = np.linalg.norm(d)
        if l < 1e-6: continue
        d /= l; u = np.cross(d, (0, 0, 1.)) if abs(d[2]) < .99 else np.array((1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); c = [r * (math.cos(a) * u + math.sin(a) * v) for a in np.arange(sides) * 2 * math.pi / sides]
        for i in range(sides): a, b = c[i], c[(i + 1) % sides]; n = (a + b) / np.linalg.norm(a + b); face([p + a, p + b, q + b, q + a] if np.dot(np.cross(b - a, q - p), n) > 0 else [q + a, q + b, p + b, p + a], n)
def rod(p, q, r): tube([p, q], r, 6)
ground = lambda x, y: lay.road(min(max(x, X[0]), X[1]), y)
# contact wires: the map's lines with rounded corners
wires = [np.array([(max(x, X[0]), y) for x, y in q if x > X[0] - 2.5]) for q in lay.tracks(2.5)]      # west of x 157 line 28 hangs in the wires of parts/conceicao
for Q in wires: tube([(*q, ground(*q) + UP) for q in Q], .016)
def over(a, b):      # where a cross wire passes over the contact wires
    s, out = LineString([a, b]), []
    for w in wires:
        g = s.intersection(LineString(w))
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Point' and not any(math.dist(p.coords[0], q) < .5 for q in out): out.append(p.coords[0])
    return sorted(out, key=lambda q: math.dist(a, q))
spans = 0
def span(a, b):
    global spans
    hit = over(a[:2], b[:2])
    if not hit: return
    pts = [np.array(a, float), *(np.array((*q, ground(*q) + UP + .42)) for q in hit), np.array(b, float)]; tube(pts, .012); spans += 1
    for e, n in ((pts[0], pts[1]), (pts[-1], pts[-2])):      # plate on the wall, eye bolt, insulator a good metre out
        u = (n - e) / np.linalg.norm(n - e); rod(e - u * .05, e + u * .03, .11); rod(e, e + u * .16, .022); rod(e + u * 1.0, e + u * 1.22, .036)
    for q in pts[1:-1]:      # hanger and clamp on the contact wire
        w = min(wires, key=lambda w: np.hypot(*(w - q[:2]).T).min()); i = min(max(int(np.hypot(*(w - q[:2]).T).argmin()), 1), len(w) - 2); d = w[i + 1] - w[i - 1]; d = np.array((*(d / np.hypot(*d) * .16), 0)); rod(q, q - (0, 0, .42), .016); rod(q - (0, 0, .41) - d, q - (0, 0, .41) + d, .034)
piers = {'FW': [], 'FE': []}; cross = []
for h in houses:
    a, b = np.array(h['a']), np.array(h['b']); L = np.linalg.norm(b - a); u = (b - a) / L; out = np.array((u[1], -u[0])); B = sorted(h['bays'])
    for s, t in zip(B, B[1:]): p = a + u * (s + t) / 2 + out * .04; q = (*p, h['base'] + FIX); piers[h['id'][-2:]].append(q) if h['id'][-2:] in piers else cross.append((h['id'][-2:], q))
near = lambda side, y: min(piers[side], key=lambda p: abs(p[1] - y))
y, k = -124., 0
while y > -640:      # every 13 m or so, every second one askew (photos 14, 17, 18)
    lean = (0, 3.2, 0, -3.2)[k % 4]; a, b = near('FW', y - lean), near('FE', y + lean); k += 1
    if abs(a[1] - y) < 6.5 and abs(b[1] - y) < 6.5: span(a, b)
    y -= 13
for n, s in ((-498.5, -507.4), (-583.1, -596.7)): span(near('FW', n + 1), near('FE', s - 1)); span(near('FW', s - 1), near('FE', n + 1))      # the net over a crossing (photo 04)
S = [q for i, q in cross if i == 'CS' and -512 < q[1] < -500]
for q in [q for i, q in cross if i == 'CN' and -505 < q[1] < -495][::4]:      # Rua da Conceição, line 28
    if S: o = min(S, key=lambda s: abs(s[0] - q[0])); abs(o[0] - q[0]) < 4 and span(q, o)
contact = len(P)
# ---------- traffic lights and no-entry signs: plain shapes in the green of the photos (04, 09, 17), all lamps off
POSTS = []
def disc(c, d, r, col, k=12): d = np.array((*d, 0.)); s = np.array((-d[1], d[0], 0)); ink[0] = col; face([np.array(c) + r * (math.cos(a) * s + math.sin(a) * np.array((0, 0, 1.))) for a in np.arange(k) * 2 * math.pi / k], d)
def block(c, d, w, t, z0, z1, col):      # upright box: middle, way it looks, width, depth
    ink[0] = col; d = np.array(d); s = np.array((-d[1], d[0])); q = [np.array(c) + a * s * w / 2 + b * d * t / 2 for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for i in range(4): a, b = q[i], q[(i + 1) % 4]; m = (a + b) / 2 - c; face([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], (*(m / np.linalg.norm(m)), 0))
    face([(*v, z1) for v in q], (0, 0, 1)); face([(*v, z0) for v in q[::-1]], (0, 0, -1))
def post(x, y, r, high, col): z = lay.pave(x, y); ink[0] = col; tube([(x, y, z - .05), (x, y, z + high)], r, 8); POSTS.append([round(x, 2), round(y, 2), round(r + .05, 2), round(z - .1, 2), round(z + high, 2)]); return z
def signal(x, y, d):      # d: the way the lamps look, against the traffic
    z = post(x, y, .055, 2.45, GREEN); block((x, y), d, .30, .22, z + 2.40, z + 3.32, GREEN); f = np.array((x, y)) + np.array(d) * .115
    for i, c in enumerate(((.16, .012, .010), (.17, .085, .010), (.010, .10, .045))): h = z + 3.17 - .30 * i; disc((*f, h), d, .10, c); ink[0] = GREEN; block(f + np.array(d) * .07, d, .23, .14, h + .10, h + .115, GREEN)      # lamp under its little roof
def no_entry(x, y, d):
    z = post(x, y, .03, 2.75, GREY); f = np.array((x, y)) + np.array(d) * .045; disc((*f, z + 2.45), d, .30, (.42, .012, .016), 20); disc((*(f - np.array(d) * .012), z + 2.45), -np.array(d), .30, GREY, 20); g = f + np.array(d) * .008; s = np.array((-d[1], d[0])); ink[0] = (.75, .75, .73); face([(*(g + s * a), z + 2.45 + b) for a, b in ((-.21, -.05), (.21, -.05), (.21, .05), (-.21, .05))], (*d, 0))
for m in lay.MOUTHS:      # traffic runs south, so its lights stand before each crossing on the north side and look north
    if m[0] in ('nicolau', 'conceicao', 'comercio'): signal(lay.kw(m[2] + 3.6) - .42, m[2] + 3.6, (0, 1)); signal(lay.ke(m[2] + 3.6) + .42, m[2] + 3.6, (0, 1))
    if m[5] and m[1] == 'W': c = (m[2] + m[3]) / 2; x = lay.west((m[2] + m[3]) / 2) - 3; (signal if m[0] in ('nicolau', 'conceicao', 'comercio') else no_entry)(x, c + (m[5] + .45 if m[0] != 'nicolau' else 7.4), (-1, 0))
z = -639.; no_entry(lay.kw(z) - .4, z, (0, -1)); no_entry(lay.ke(z) + .4, z, (0, -1))      # nobody drives up from Rua da Alfândega (photo 17)
def grille(f, y, w, h):      # dark glass behind iron bars, cut corners, in a shop opening of f that rows.js would show as a shutter: same place and height as parts/chiado/rows.js bender() and house()
    A, B = np.array(f['a']), np.array(f['b']); L = math.dist(A, B); u = (B - A) / L; o = np.array((u[1], -u[0])); Z = np.array(f['z']) - f['base']; at = lambda q: float(np.interp(min(L, max(0, q)) / L, np.linspace(0, 1, len(Z)), Z))
    g = max(at(y - w / 2 - .2), at(y), at(y + w / 2 + .2)) + .02; z0 = f['base'] + g; z1 = z0 + h * (4.12 - g) / 4.12 - .02; c = .3; r = w / 2 - .02; P3 = lambda q, z, out: (*(A + u * (y + q) + o * out), z)
    ink[0] = (.016, .020, .020); face([P3(*q, .03) for q in ((-r, z0), (r, z0), (r, z1 - c), (r - c, z1), (c - r, z1), (-r, z1 - c))], (*o, 0)); ink[0] = (.010, .030, .024)
    for q in np.linspace(-r + .02, r - .02, 9): tube([P3(q, z0 + .02, .06), P3(q, z1 - max(0, abs(q) - r + c), .06)], .013, 4)
    for z in (z0 + .06, z0 + .95, z0 + 1.85, z1 - c): tube([P3(-r, z, .062), P3(r, z, .062)], .017, 4)
bars = [(f, s) for f in houses if f['id'].startswith('96315906') for s in f['shops'] if s[3] == 'shutter']
for f, s in bars: grille(f, *s[:3])
print(len(bars), 'barred openings')
for x, y, *_ in POSTS: assert not lay.kw(y) - .05 < x < lay.ke(y) + .05, ('post in the road', x, y)
(H / 'data/posts.json').write_text(json.dumps(POSTS) + '\n')
turn = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4'); p, n, f = turn(np.array(P)), turn(np.array(N)), np.array(F, '<u2' if len(P) < 65536 else '<u4'); f_ = f.ravel().tobytes(); f_ += b'\0' * (-len(f_) % 4); col = np.array([(*c, 1.) for c in C], '<f4'); data = p.tobytes() + n.tobytes() + f_ + col.tobytes()
J = dict(asset=dict(version='2.0', generator='parts/fanqueiros/wires.py'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='wires', mesh=0)], meshes=[dict(name='wires', primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, COLOR_0=3), indices=2, material=0)])],
    materials=[dict(name='fanqueiros_wire', pbrMetallicRoughness=dict(baseColorFactor=[1, 1, 1, 1], metallicFactor=0, roughnessFactor=.6))], buffers=[dict(byteLength=len(data))], bufferViews=[dict(buffer=0, byteOffset=0, byteLength=p.nbytes), dict(buffer=0, byteOffset=p.nbytes, byteLength=n.nbytes), dict(buffer=0, byteOffset=p.nbytes + n.nbytes, byteLength=f.nbytes), dict(buffer=0, byteOffset=p.nbytes + n.nbytes + len(f_), byteLength=col.nbytes)],
    accessors=[dict(bufferView=0, componentType=5126, count=len(p), type='VEC3', min=p.min(0).tolist(), max=p.max(0).tolist()), dict(bufferView=1, componentType=5126, count=len(n), type='VEC3'), dict(bufferView=2, componentType=5123 if f.dtype == '<u2' else 5125, count=f.size, type='SCALAR'), dict(bufferView=3, componentType=5126, count=len(col), type='VEC4')])
j = json.dumps(J, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); (H / 'wires.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(data)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(data), b'BIN\0') + data)
low = min(q[2] - ground(q[0], q[1]) for q in P[:contact]); print(f'{len(wires)} contact wires, {sum(LineString(w).length for w in wires):.0f} m; {spans} cross wires; {len(F):,} triangles; {(H / "wires.glb").stat().st_size / 1e6:.2f} MB; lowest {low:.2f} m over the road; {len(POSTS)} posts')
assert low > 5.6 and spans > 35 and np.isfinite(p).all()
