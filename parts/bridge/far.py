# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The light far version: python3 with numpy, no Blender.  uv run -q --with numpy python parts/bridge/far.py
Runs the building functions of build.py, but every slim bar, cable and rail becomes one line (from, to, width) that far.js draws as a strip facing the camera.
Writes far.bin: 5 counts (corners, indices, lines, how many of these at the end are thin wires, how many indices at the end throw no shadow), corners xyz, colours, indices, lines (ax ay az bx by bz width), line colours. Axes as in three.js."""
import math, pathlib, struct, sys, types
sys.modules.setdefault('bpy', types.ModuleType('bpy')); sys.dont_write_bytecode = True
import numpy as np, build as b
from build import V, T, Y5, Y6, Y7, H, HB, MATS, deck
COLOUR = {'tower': 'a84a3e', 'truss': '887070', 'cable': '4a211e', 'concrete': 'cbc2b0', 'road': '4a4a4c', 'rail': '7c3a33', 'glass': '2b3a43', 'steel': '84706a', 'pier': 'ece8de', 'vroad': '504f50', 'panel': 'c98f7c', 'holes': '887070', 'grate': '251d1d', 'worn': '56503e', 'bolt': 'a94239',
    'inner': '2a2122', 'arm': '7c332a', 'lamp': 'b9b4ab', 'roof': '746d61', 'joint': '8b8273', 'net': '3a3544'}   # inner: bars inside the truss lie in the shade; arm: slim tower steel, strips catch more sun than the round or boxed bars they stand for
NAMES = [*MATS, 'inner', 'arm', 'lamp', 'roof', 'joint', 'net']; NR = {m: i for i, m in enumerate(NAMES)}
RGB = np.array([[int(COLOUR[m][i:i + 2], 16) for i in (0, 2, 4)] + [128 if m == 'road' else 255] for m in NAMES], np.uint8); INNER = NR['inner']   # alpha 128: far.js draws the lanes

class Far(b.B):
    detail = False
    def __init__(s): super().__init__(); s.lines = []
    def line(s, p, q, w, mat): s.lines.append((*p, *q, w, INNER if s.shade and mat in ('truss', 'holes', 'steel') and max(abs(p[0]), abs(q[0])) < 11.6 and min(abs(p[0]), abs(q[0])) < 10 and max(p[2], q[2]) < b.ROAD else NR['arm' if mat == 'tower' else mat]))
    def bar(s, p, q, w, h, mat='truss', up=(0, 0, 1), caps=False, n=4, smooth=False):
        if min(w, h) >= 1 and mat != 'cable': return super().bar(p, q, w, h, mat, up, True, n)
        if mat == 'cable' and .065 < max(w, h) < .2 or mat != 'cable' and max(w, h) < .2 and math.dist(p, q) < 15: return    # clamps, posts and lacing: too small from 300 m
        s.line(p, q, (w + h)/2, mat)
    def tube(s, pts, r, mat, n, up=None):
        if r >= .04: [s.line(p, q, 2*r, mat) for p, q in zip(pts, pts[1:])]
    def loft(s, rings, mat, caps=(True, True), smooth=False):
        R = np.array(rings, float); size = np.ptp(R[0], axis=0).max()
        if size < .35 and len(R) > 2: return [s.line(p, q, size, mat) for p, q in zip(R.mean(1), R.mean(1)[1:])]
        super().loft(rings, mat, caps, smooth)

def lamp(m): m.line((0, 0, -.5), (0, 0, 9.6), .38, 'lamp'); m.line((0, 0, 9.6), (-3.5, 0, 10.7), .3, 'lamp'); m.line((-3.4, 0, 10.7), (-4.6, 0, 10.8), .5, 'lamp')
def gantry(m, board=0):
    for x in (-11.75, 11.75): m.line((x, 0, -.9), (x, 0, 6.6), .4, 'lamp')
    m.line((-11.75, 0, 6.3), (11.75, 0, 6.3), .45, 'lamp')
    if board: m.box(1.6, 9.2, -.55, -.3, 5.3, 7.3, 'grate')
    for x in () if board else (-8.3, -5.2, -2.1, 2.1, 5.2, 8.3): m.line((x, -.1, 5.93), (x, -.1, 6.62), .72, 'net')
def stairs(m):
    for z, w in ((-.1, .4), (1, .22)): m.line((12, 0, -6.6 + z), (12, 8.6, .1 + z), w, 'lamp'); m.line((12, -2.2, -6.6 + z), (12, 0, -6.6 + z), w, 'lamp')

def platform(m):                                                             # painters' platform: a dark floor between open red lattice
    m.box(-13.4, 13.4, -1.3, 1.3, -5.2, -5.05, 'grate')
    for y in (-1.38, 1.38):
        for z, w in ((-5.2, .22), (-3.2, .22), (-2.05, .2)): m.line((-13.4, y, z), (13.4, y, z), w, 'arm')
        for i in range(9): m.line((-13.4 + 3.35*i, y, -5.2 + 2*(i % 2)), (-13.4 + 3.35*min(i + 1, 8), y, -3.2 - 2*(i % 2)), .2, 'arm')
        for x in (-10.9, 10.9): m.line((x, y, -3.2), (x, y*.3, -.4), .25, 'arm')

def main():
    P, C, I, L, J = [], [], [], [], []; n = 0   # J: plates and brackets of the truss, which must not show in the shadow on the river without their bars
    def put(fn, places=((0, 0, 0, 0, 0),), *a):
        nonlocal n
        m = Far(); m.shade = fn is b.truss; fn(m, *a)
        if m.shade:                                                          # the crowd of inner bars as dark sheets: a wall in the middle under the road, the railway deck
            y = a[0]*a[1]; q = [(0, 0, 9), (0, y, 9), (0, y, 12), (0, 0, 12), (-5, 0, .8), (5, 0, .8), (5, y, .8), (-5, y, .8)]; m.add(q, [(0, 1, 2, 3), (3, 2, 1, 0), (4, 5, 6, 7), (7, 6, 5, 4)], 'grate')
        v = np.array(m.v or np.zeros((0, 3))); l = np.array(m.lines or np.zeros((0, 8)))
        tri = [t + (INNER if m.shade and i in m.tint else NR['roof'] if m.tint.get(i) is b.ROOF else m.m[i],) for i, f in enumerate(m.f) for t in (ears(v, f) if len(f) > 4 else [(f[0], f[k], f[k + 1]) for k in range(1, len(f) - 1)])]
        tri = np.array(tri or np.zeros((0, 4)), int)
        for x, y, z, tilt, turn in places:
            ct, st, cz, sz = math.cos(tilt), math.sin(tilt), math.cos(turn), math.sin(turn)
            M = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ct, -st], [0, st, ct]]); g = lambda p: p @ M.T + (x, y, z)
            for k in range(len(RGB)):                                       # corners are shared within one colour
                t = tri[tri[:, 3] == k][:, :3]
                if len(t): u, inv = np.unique(t, return_inverse=True); P.append(g(v[u])); w = g(v[u])[:, 2:3]; c = np.repeat(RGB[k:k + 1], len(u), 0); C.append((np.where([[1, 1, 1, 0]], np.clip(c*(.84 + .30*np.clip(w/190, 0, 1) + .09*np.sin(w*.9 + .3*g(v[u])[:, :1])), 0, 255), c)*[[1, 1, 1, 0]]).astype(np.uint8) if MATS[k:k + 1] == ["tower"] else c); (J if m.shade and NAMES[k] in ('truss', 'holes') else I).append(inv.reshape(-1) + n); n += len(u)
            if len(l): L.append(np.hstack([g(l[:, :3]), g(l[:, 3:6]), l[:, 6:]]))
    at = lambda y, L: (0, y, deck(y), math.atan2(deck(y + L) - deck(y), L), 0); back = lambda y, L: (0, y, deck(y), math.atan2(deck(y - L) - deck(y), L), math.pi)
    put(b.truss, [at(-Y5 + 2*H*i, 2*H) for i in range(86)], 2, H)
    put(b.truss, [at(Y5, 99.6)], 9, HB, False, 0, 1); put(b.truss, [back(Y7, 99.6)], 9, HB, False); put(b.truss, [back(-Y5, 99.6)], 9, HB, False, 1, 1)
    two = lambda y: [(0, y, 0, 0, 0), (0, -y, 0, 0, 0)]; put(b.tower, two(T)); put(b.pier5, two(Y5)); put(b.pier6, [(0, Y6, 0, 0, 0)]); put(b.cables); put(b.ends); put(b.viaduct, ((0, 0, 0, 0, 0),), 4)
    lamps, along, gates, board, steps, below = b.fittings(); put(lamp, lamps + along); put(gantry, gates); put(gantry, board, 1); put(stairs, steps); put(platform, below)
    l = np.vstack(L); l = l[np.argsort(-l[:, 6], kind='stable')]; out = (abs(abs(l[:, 0]) - b.XT) < .4) & (abs(abs(l[:, 3]) - b.XT) < .4) & (abs(l[:, 1]) < Y7 + 1); wire = l[:, 6] < .2; L = [l[~out & ~wire], l[out & ~wire], l[wire]]; flag = np.r_[np.ones(len(L[0])), np.zeros(len(L[1])), np.ones(len(L[2]))]   # the outer planes of the truss are drawn after the inner bars, then the thin wires, which hide nothing; the planes keep their own sideways light: far.js knows them by alpha 0
    loose = sum(map(len, J)); turn = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); P, C, I, L = np.vstack(P), np.vstack(C), np.concatenate(I + J), np.vstack(L); total = len(I)//3 + 2*len(L)
    (b.HERE/'far.bin').write_bytes(struct.pack('<5I', len(P), len(I), len(L), wire.sum(), loose) + turn(P).astype('<f4').tobytes() + C.tobytes() + I.astype('<u4').tobytes()
        + np.hstack([turn(L[:, :3]), turn(L[:, 3:6]), L[:, 6:7]]).astype('<f4').tobytes() + np.where([[0, 0, 0, 1]], flag[:, None]*255, RGB[L[:, 7].astype(int)]).astype(np.uint8).tobytes())
    print(len(I)//3, 'solid triangles,', len(L), 'lines, drawn', total, ', MB', round((b.HERE/'far.bin').stat().st_size/1e6, 2)); assert total < 60000 and np.isfinite(P).all() and np.isfinite(L).all()

def ears(v, f):
    """Triangles of a flat outline that may be hollow."""
    p = v[list(f)]; n = sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)); k = [i for i in range(3) if i != np.argmax(abs(n))]; q = p[:, k]
    X = lambda a, c, d: (c[0] - a[0])*(d[1] - a[1]) - (c[1] - a[1])*(d[0] - a[0]); s = 1 if sum(X(q[0], q[i], q[i + 1]) for i in range(1, len(q) - 1)) > 0 else -1
    left, out = list(range(len(f))), []
    while len(left) > 3:
        for i in range(len(left)):
            a, c, d = left[i - 1], left[i], left[(i + 1) % len(left)]
            if s*X(q[a], q[c], q[d]) >= -1e-9 and not any(all(s*X(*e, q[o]) > 1e-9 for e in ((q[a], q[c]), (q[c], q[d]), (q[d], q[a]))) for o in left if o not in (a, c, d)): out.append((f[a], f[c], f[d])); left.pop(i); break
        else: raise ValueError('outline crosses itself')
    return out + [tuple(f[i] for i in left)]

if __name__ == '__main__': main()
