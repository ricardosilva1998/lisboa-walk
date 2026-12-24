# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick pictures without Blender or browser, for shapes, signs and holes only: faces from behind stay open as in the page, no shadows, no reflections. About 10 s a view:
uv run -q --with numpy --with pillow python parts/cais_ferry/peek.py <view,view|all> [--far]      -> cache/peek/<view>.jpg, views from views.json. A view inside (IN) gets no sun."""
import importlib, json, sys
import numpy as np
import dry, build, fframe as F
from PIL import Image
IN = {'hall', 'corridor', 'gates', 'waiting', 'passage'}; WI, HI = 960, 640; SUN = np.array((.76, -.095, .643)); FILE = {'cf_glow': 'cf_signs', 'ph_glow': 'ph_sheet'}
def scene():
    b = dry.Dry(); F.own(b); out = []
    def add(m, place=None):
        if not m.f: return
        v = np.array(m.v, float)
        if place: x, y, z, w, *q = place; c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) * (q[0] if q else 1) + (x, y, z)
        for i, (f, mat) in enumerate(zip(m.f, m.m)):
            uv = m.uv.get(i)
            for k in range(1, len(f) - 1): j = (0, k, k + 1); out.append((v[[f[q] for q in j]], np.array([m.t[f[q]] for q in j], float), None if uv is None else np.array([uv[q] for q in j], float), mat))
    def piece(name, *fns, **k): m = F.Mesh(); [f(m) for f in fns]; add(m); return dry.MagicMock()
    def copies(name, fn, places, **k): m = F.Mesh(); fn(m); [add(m, p) for p in places]
    b.piece, b.copies = piece, copies; [importlib.import_module(n).pieces(b) for n in build.ALL]; b.piece('strip', build.strip); return out
def pictures(mats):
    r = {}
    for m in mats:
        f = (F.HERE if m.startswith('cf_') else F.PF) / f'tex/{FILE.get(m, m)}_c.webp'
        if f.exists(): im = Image.open(f).convert('RGBA'); im.thumbnail((1024, 1024)); a = np.asarray(im, float)[::-1] / 255; a = np.dstack([a[..., :3] ** 2.2, a[..., 3]]); r[m] = a
    return r
def draw(S, tex, eye, look, mm, inside):
    e, l = (np.array([*F.W(*p[:2]), p[2]]) for p in (eye, look)); f = (l - e) / np.linalg.norm(l - e); r = np.cross(f, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, f); R = np.array([r, u, f]); k = mm / 36 * WI; Z = np.full((HI, WI), np.inf); C = np.empty((HI, WI, 3)); C[:] = np.linspace((.30, .45, .75), (.75, .82, .88), HI)[:, None]; sun = np.array([-F._c * SUN[0] + F._s * SUN[1], F._s * SUN[0] + F._c * SUN[1], SUN[2]])
    glass = []
    def tri(p, t, uv, mat, a=1.):
        x, y = WI / 2 + k * p[:, 0] / p[:, 2], HI / 2 - k * p[:, 1] / p[:, 2]; x0, x1, y0, y1 = max(0, int(x.min())), min(WI - 1, int(x.max()) + 1), max(0, int(y.min())), min(HI - 1, int(y.max()) + 1); d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if x0 > x1 or y0 > y1 or abs(d) < 1e-9: return
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); b1 = ((X - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (Y - y[0])) / d; b2 = ((x[1] - x[0]) * (Y - y[0]) - (X - x[0]) * (y[1] - y[0])) / d; b0 = 1 - b1 - b2; q = b0 / p[0, 2] + b1 / p[1, 2] + b2 / p[2, 2]; ok = (b0 >= -1e-6) & (b1 >= -1e-6) & (b2 >= -1e-6); z = 1 / np.where(q > 1e-9, q, 1e9); ok &= z < Z[y0:y1 + 1, x0:x1 + 1]
        if not ok.any(): return
        w = np.stack([b0 / p[0, 2], b1 / p[1, 2], b2 / p[2, 2]], -1)[ok] * z[ok][:, None]; c = w @ t; al = np.full(len(c), a)
        if uv is not None and mat in tex: g = tex[mat]; c_ = (w @ uv) % 1; s = g[np.minimum((c_[:, 1] * len(g)).astype(int), len(g) - 1), np.minimum((c_[:, 0] * g.shape[1]).astype(int), g.shape[1] - 1)]; c = c * s[:, :3]; al = al * s[:, 3]
        I, J = np.nonzero(ok); I += y0; J += x0; C[I, J] = C[I, J] * (1 - al[:, None]) + c * al[:, None]
        if a == 1 and mat != 'cf_decal': Z[I, J] = z[ok]
    for v, t, uv, mat in [*S, *water()]:
        n = np.cross(v[1] - v[0], v[2] - v[0]); L = np.linalg.norm(n)
        if L < 1e-9 or n @ (e - v[0]) <= 0: continue
        p = (v - e) @ R.T
        if (p[:, 2] < .08).all(): continue
        col = np.array(F.PICTURES[mat][2] if mat in F.PICTURES else F.FLAT[mat][0] if mat in F.FLAT else (.7, .8, .85)); light = 1.7 if inside else .55 + .25 * n[2] / L + 1.9 * max(0, n @ sun / L); light = 1.8 if mat in ('cf_glow', 'ph_glow', 'cf_lamp') else light; tt = (t if mat in F.TINTED or mat not in F.FLAT and mat != 'clearglass' else np.ones((3, 3))); has = uv is not None and mat in tex; tt = tt * light * (1 if has else col)
        P = [(p[i], tt[i], None if uv is None else uv[i]) for i in range(3)]; Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            if a[0][2] >= .08: Q.append(a)
            if (a[0][2] >= .08) != (b[0][2] >= .08): h = (.08 - a[0][2]) / (b[0][2] - a[0][2]); Q.append(tuple(None if x is None else x + (y - x) * h for x, y in zip(a, b)))
        for i in range(1, len(Q) - 1): g = [Q[0], Q[i], Q[i + 1]]; job = (np.array([q[0] for q in g]), np.array([q[1] for q in g]), None if uv is None else np.array([q[2] for q in g]), mat); glass.append(job) if mat in ('cf_pane', 'clearglass', 'cf_decal') else tri(*job)
    for j in glass: tri(*j, .12 if j[3] in ('cf_pane', 'clearglass') else 1.)
    c = C * 1.5; c = c / (1 + .45 * c); return Image.fromarray((np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
def water():
    q = lambda a, b, c, d, z, col: [(np.array([(*F.W(*p), z) for p in t], float), np.tile(col, (3, 1)).astype(float), None, 'cf_dark') for t in (((a, c), (a, d), (b, d)), ((a, c), (b, d), (b, c)))]; return q(-400, 500, -500, -4, F.WATER, (.10, .16, .16)) + q(-200, 400, 28.2, 300, -7.05, (.2, .19, .17))
if __name__ == '__main__':
    V = json.loads((F.HERE / 'views.json').read_text()); a = [q for q in sys.argv[1:] if not q.startswith('--')]; S = scene(); tex = pictures({s[3] for s in S}); out = F.HERE / 'cache/peek'; out.mkdir(exist_ok=True)
    for n in (V if a[0] == 'all' else a[0].split(',')): draw(S, tex, *V[n], n in IN).save(out / f'{n}.jpg', quality=88); print('peek', n, flush=True)
