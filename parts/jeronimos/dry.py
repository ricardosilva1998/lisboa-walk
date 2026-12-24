# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes without Blender, in seconds and outside the queue: draws the pieces from a photo's camera as grey picture, photo beside it, and counts triangles.
uv run -q --with numpy --with pillow python parts/jeronimos/dry.py out.png [--far] [--photo 013 | --pos u,v,z --look u,v,z --f 1.2] [--only nave,tower] [--width 1200] [--crop x0,y0,x1,y1 of the picture, 0..1]
Two stand-ins replace what the shape code takes from Blender: Vector and tessellate_polygon."""
import sys as _s; _s.path.insert(0, __file__.rsplit('/', 3)[0] + '/tools'); import guard
import json, math, pathlib, sys, time, types
import numpy as np
from PIL import Image
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]; sys.dont_write_bytecode = True
def cross(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
def tessellate(rings):
    """Ear cutting; holes are joined to the outline by a bridge first."""
    P, idx = [], []
    for r in rings: idx.append(list(range(len(P), len(P) + len(r)))); P += [(q[0], q[1]) for q in r]
    area = lambda ix: sum(P[a][0] * P[b][1] - P[b][0] * P[a][1] for a, b in zip(ix, ix[1:] + ix[:1])); o = idx[0] if area(idx[0]) > 0 else idx[0][::-1]
    def cut(a, b, c, d): return cross(a, b, c) * cross(a, b, d) < -1e-12 and cross(c, d, a) * cross(c, d, b) < -1e-12
    for h in sorted((h if area(h) < 0 else h[::-1] for h in idx[1:]), key=lambda h: -max(P[i][0] for i in h)):
        k = max(range(len(h)), key=lambda i: P[h[i]][0]); p = P[h[k]]
        for j in sorted(range(len(o)), key=lambda j: math.dist(P[o[j]], p)):
            q = P[o[j]]
            if not any(cut(p, q, P[a], P[b]) for a, b in zip(o, o[1:] + o[:1])) and not any(cut(p, q, P[a], P[b]) for a, b in zip(h, h[1:] + h[:1])): break
        o = o[:j + 1] + h[k:] + h[:k + 1] + o[j:]
    out, n = [], 0
    while len(o) > 3:
        best = None
        for i in range(len(o)):
            a, b, c = o[i - 1], o[i], o[(i + 1) % len(o)]; s = cross(P[a], P[b], P[c])
            if s <= 1e-12:
                if abs(s) <= 1e-12 and best is None: best = (i, False)
                continue
            if not any(x not in (a, b, c) and P[x] not in (P[a], P[b], P[c]) and cross(P[a], P[b], P[x]) >= 0 and cross(P[b], P[c], P[x]) >= 0 and cross(P[c], P[a], P[x]) >= 0 for x in o): best = (i, True); break
        if best is None: n += 1; best = (0, True)
        i, k = best
        if k: out.append((o[i - 1], o[i], o[(i + 1) % len(o)]))
        o.pop(i)
    if n: print('  crossing outline in a face with', len(rings), 'rings, starts', [tuple(round(x, 2) for x in P[r[0]]) for r in idx][:4])
    return out + [tuple(o)]
g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = tessellate; mu = types.ModuleType('mathutils'); mu.Vector = tuple; mu.geometry = g; sys.modules.update({'bpy': types.ModuleType('bpy'), 'mathutils': mu, 'mathutils.geometry': g})
from kit import FAR, Mesh, south, west
import wing, church, portal, ground, stains
if '--ground' in sys.argv: import ground_check; ground.write(); ground_check.check(); sys.exit()
def arg(n, d=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d
ONLY = [s for s in arg('--only', '').split(',') if s]
def pieces():
    """The same calls as build.py: {name: [(mesh, places)]}."""
    P = {}
    def piece(name, *fns, **k):
        if ONLY and name not in ONLY: return
        t = time.time(); m = Mesh(); [f(m) for f in fns]; P[name] = (m, [(0, 0, 0, 1)]); print(f'{name:12} {time.time() - t:5.1f} s {tris(m):8}')
    def place(name, fn, at, plan=False, **k):
        if ONLY and name not in ONLY: return
        t = time.time(); s = Mesh(); fn(s); m = s if plan else south(Mesh(), s); P[name] = (m, at); print(f'{name:12} {time.time() - t:5.1f} s {tris(m):8} x {len(at)} = {tris(m) * len(at)}')
    wing.wing(place); piece('west_end', lambda m: (lambda t: (wing.west_end(t), west(m, t, -94.2, 5.9)))(Mesh())); piece('roofs', wing.roofs); church.church(piece); FAR or (piece('floor', ground.floor), piece('things', ground.things), piece('stains_wing', stains.wing), piece('stains_church', stains.church)); piece('portal', portal.far if FAR else getattr(portal, 'near', portal.far)); return P
DARK = dict(runs=(.45, .44, .42), crust=(.2, .19, .18), rust=(.6, .4, .2), glass=(.05, .06, .08), leaded=(.10, .11, .12), red=(.35, .05, .04), white=(.8, .8, .75), iron=(.05, .05, .06), bronze=(.12, .18, .14), door=(.2, .11, .08), tile=(.7, .4, .25), grass=(.2, .35, .1), paving=(.75, .72, .66))
def tris(m): return sum(len(f) - 2 for f in m.f)
def corners(m):
    f = np.array([(q[0], q[i], q[i + 1]) for q in m.f for i in range(1, len(q) - 1)], int); t = np.array(m.t, float)[f].mean(1); mat = [a for q, a in zip(m.f, m.m) for _ in range(len(q) - 2)]
    for i, a in enumerate(mat):
        if a in DARK and t[i].min() > .9: t[i] = DARK[a]
    return np.array(m.v, float)[f], t
def relief(m):
    """Places in the sculpted sheet for the corners of every triangle (-1: none), and the sheet itself, lit from the upper left."""
    uv = np.array([(m.uv[k][0], m.uv[k][i], m.uv[k][i + 1]) if a == 'relief' and k in m.uv else ((-1, -1),) * 3 for k, (q, a) in enumerate(zip(m.f, m.m)) for i in range(1, len(q) - 1)], np.float32)
    if not hasattr(relief, 'pic'):
        try: c, n = [np.asarray(Image.open(HERE / f'tex/relief_{x}.webp').convert('RGB').resize((1024, 1024)), np.float32)[::-1] / 255 for x in 'cn']; relief.pic = c.mean(2) * np.clip(.35 + .75 * n[..., 2] - .55 * (n[..., 0] - .5) * 2 + .55 * (n[..., 1] - .5) * 2, .1, 1.5)
        except FileNotFoundError: relief.pic = np.ones((4, 4), np.float32)
    return uv, relief.pic
def picture(P, cam, w, h, box=(0, 0, 1, 1)):
    """Splat points of every triangle into a depth picture; seen from behind = red."""
    from cams import axes
    s, d, F = axes(np.array(cam)); D, C = np.full(w * h, 1e9), np.zeros((w * h, 3)); C[:] = (.45, .6, .85); rng = np.random.default_rng(1); sun = np.array([-.62, -.45, .64]); X0, Y0, k = box
    for m, at in P.values():
        T0, t0 = corners(m); uv, pic = relief(m)
        for a, b, z, e in at:
            T = T0 * (e, 1, 1) + (a, b, z); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * e; L = np.linalg.norm(n, axis=1) + 1e-12; n = n / L[:, None]; r = T - cam[:3]; Z = r @ F; ok = (Z.min(1) > .3); q = np.stack([(cam[7] + cam[6] * (r @ s) / np.maximum(Z, .1) - X0) * k, (cam[8] + cam[6] * (r @ d) / np.maximum(Z, .1) - Y0) * k], -1)
            lo, hi = q.min(1), q.max(1); ok &= (hi[:, 0] > 0) & (hi[:, 1] > 0) & (lo[:, 0] < w) & (lo[:, 1] < h); i = np.where(ok)[0]; a_, b_ = q[i, 1] - q[i, 0], q[i, 2] - q[i, 0]; A = np.abs(a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]) / 2; c = np.minimum(4 + A * 3.5, 1.2e6).astype(int); back = ((r[i, 0] * n[i]).sum(1) > 0)
            lit = .30 + .25 * np.maximum(n[i] @ (0, 0, 1.), 0) + .65 * np.maximum(n[i] @ sun, 0); col = np.clip(t0[i], 0, 1) * lit[:, None] * .95; col[back] = (.8, .1, .1)
            for part in np.array_split(np.arange(len(i)), max(1, int(c.sum() // 3e5))):
                j = np.repeat(part, c[part]); u = rng.random((len(j), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; g_ = np.c_[1 - u.sum(1), u]; iz = 1 / Z[i][j]; xy = (q[i][j] * g_[..., None]).sum(1); z_ = 1 / (iz * g_).sum(1); x, y = xy.astype(int).T; o = (xy[:, 0] >= 0) & (xy[:, 1] >= 0) & (x < w) & (y < h); p = (y * w + x)[o]; z_ = z_[o]; j = j[o]; order = np.argsort(-z_, kind='stable'); p, z_, j = p[order], z_[order], j[order]; w_ = (uv[i][j] * g_[o][order][..., None]).sum(1); lay = np.where(w_[:, 0] == -1, 1., pic[(w_[:, 1] * len(pic)).astype(int) % len(pic), (w_[:, 0] * len(pic)).astype(int) % len(pic)]); last = np.zeros(w * h, int) - 1; last[p] = np.arange(len(p)); hit = np.where(last >= 0)[0]; l = last[hit]; nearer = z_[l] < D[hit] - 1e-4; D[hit[nearer]] = z_[l][nearer]; C[hit[nearer]] = col[j[l][nearer]] * lay[l][nearer][:, None]
    return Image.fromarray((np.clip(C, 0, 1) ** (1 / 1.6) * 255).astype(np.uint8).reshape(h, w, 3)), D.reshape(h, w)
if __name__ == '__main__':
    P = pieces(); print('all', sum(tris(m) * len(a) for m, a in P.values())); W = int(arg('--width', 1200)); x0, y0, x1, y1 = [float(a) for a in arg('--crop', '0,0,1,1').split(',')]
    if n := arg('--photo'):
        c = json.loads((HERE / 'cams.json').read_text())[n]; X0, Y0, w0, h0 = x0 * c['w'], y0 * c['h'], (x1 - x0) * c['w'], (y1 - y0) * c['h']; k = W / w0; H = round(h0 * k); im, _ = picture(P, c['cam'], W, H, (X0, Y0, k)); ph = Image.open(HERE.parents[1] / f'reference/refs/jeronimos-{n}.jpg').crop((round(X0), round(Y0), round(X0 + w0), round(Y0 + h0))).resize((W, H)); wide = W > H; o = Image.new('RGB', (W, 2 * H + 6) if wide else (2 * W + 6, H)); o.paste(ph, (0, 0)); o.paste(im, (0, H + 6) if wide else (W + 6, 0))
    else:
        p, l = [np.array([float(a) for a in arg(n).split(',')]) for n in ('--pos', '--look')]; d = l - p; H = W * 2 // 3; o, _ = picture(P, [*p, math.degrees(math.atan2(d[1], d[0])), math.degrees(math.atan2(d[2], math.hypot(d[0], d[1]))), 0, float(arg('--f', 1.)) * W, W / 2, H / 2], W, H, (0, 0, 1))
    o.save(sys.argv[1]); print('saved', sys.argv[1], o.size)
