# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures without Blender and outside the queue, in seconds: splats every triangle with its texture and a hard shadow; red = seen from behind. Only for checking shapes and colours.
uv run -q --with numpy --with pillow python parts/cordoaria/dry.py out.png (--photo 17 | --pos=u,v,z --look=u,v,z --f 1.2) [--sun=0.05,-0.65,0.75] [--only west,middle] [--width 1200] [--crop 0,0,.5,.5] [--maps: paint the wall picture too (tex/walls_c.webp)]
Building frame (NOTES.md). The photo stands beside the picture."""
import json, math, pathlib, sys, time, types
import numpy as np
from PIL import Image
GROUND = -6.62; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent/'buildings')]; sys.dont_write_bytecode = True
class M4:                                                                            # stands in for mathutils: only PLACE needs it, and nothing here uses PLACE
    Translation = Rotation = staticmethod(lambda *a: M4()); __matmul__ = lambda s, o: s
mu = types.ModuleType('mathutils'); mu.Matrix = M4; mu.Vector = tuple; sys.modules.update({'bpy': types.ModuleType('bpy'), 'mathutils': mu})
import build as B, near, paint
arg = lambda n, d=None: next((a.split('=', 1)[1] for a in sys.argv if a.startswith(n + '=')), None) or (sys.argv[sys.argv.index(n) + 1] if n in sys.argv else d)
def load(n): f = HERE/'tex'/f'{n}_c.webp'; return (np.asarray(Image.open(f).convert('RGB'), np.float32)[::-1]/255)**2.2 if f.exists() else None
def corners(m, mats):
    t = np.array([(q[0], q[i], q[i + 1]) for q in m.f for i in range(1, len(q) - 1)], int); k = [(j, i) for j, q in enumerate(m.f) for i in range(1, len(q) - 1)]
    uv = np.array([[m.uv[j][a] for a in (0, i, i + 1)] if j in m.uv else [(0, 0)]*3 for j, i in k], np.float32); return np.array(m.v, np.float32)[t], np.array(m.t, np.float32)[t], uv, np.array([mats.index(m.m[j]) for j, _ in k])
def gather(parts):
    mats = ['wall', 'wall2', 'stone', 'clay', 'gates', 'rooms', 'paint', 'glass']; lib = {}; out = []; n = 0
    for name, (m, places) in parts.items():
        a = corners(m, mats); out.append(a); drawn = len(a[0])
        for s, u, v, z, turn in places:
            if s not in lib: lib[s] = corners(near.SHAPES[s], mats)
            T, *rest = lib[s]; c, q = round(math.cos(math.radians(turn))), round(math.sin(math.radians(turn))); out.append((np.stack([T[..., 0]*c - T[..., 1]*q + u, T[..., 0]*q + T[..., 1]*c + v, T[..., 2] + z], -1), *rest)); drawn += len(T)
        print(f'{name:10} own {len(a[0]):7} with copies {drawn:7} in {len(places)} places'); n += drawn
    print('shapes', len(near.SHAPES), sum(len(corners(m, mats)[0]) for m in near.SHAPES.values()), 'drawn', n); return [np.concatenate(x) for x in zip(*out)], mats
def splat(T, project, w, h, dens, rng):
    """Points on all triangles in front: yields triangle, weights, pixel, depth."""
    q, Z = project(T); ok = (Z.min(1) > .3) & (q[..., 0].max(1) > 0) & (q[..., 1].max(1) > 0) & (q[..., 0].min(1) < w) & (q[..., 1].min(1) < h); i = np.where(ok)[0]; e, f = q[i, 1] - q[i, 0], q[i, 2] - q[i, 0]; A = np.abs(e[:, 0]*f[:, 1] - e[:, 1]*f[:, 0])/2; c = np.minimum(3 + A*dens, 3e6).astype(int)
    order = np.arange(len(i)); cut = np.searchsorted(np.cumsum(c), np.arange(1, c.sum()//2_000_000 + 1)*2_000_000)
    for part in np.split(order, np.unique(cut)):
        if not len(part): continue
        j = np.repeat(part, c[part]); u = rng.random((len(j), 2), np.float32); s = u.sum(1) > 1; u[s] = 1 - u[s]; g = np.c_[1 - u.sum(1), u]; iz = 1/Z[i][j]; z = 1/(iz*g).sum(1); xy = (q[i][j]*g[..., None]).sum(1); x, y = np.floor(xy).astype(int).T; k = (x >= 0) & (y >= 0) & (x < w) & (y < h); b = g*iz*z[:, None]; yield i[j][k], b[k], (y*w + x)[k], z[k]
def picture(data, mats, o, r, u, fw, f, w, h, sun, cx=0, cy=0, W=None):
    T, C, UV, mt = data; W = W or w; rng = np.random.default_rng(1); T = T - np.asarray(o, np.float32); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; back = (T[:, 0]*n).sum(1) > 0; tex = {i: load({'wall': 'walls', 'wall2': 'walls2'}.get(k, k)) for i, k in enumerate(mats) if k not in ('paint', 'glass')}
    sun = np.array(sun)/np.linalg.norm(sun); sr = np.cross(sun, (0, 0, 1.)); sr /= np.linalg.norm(sr); su = np.cross(sr, sun); near_ = np.linalg.norm(T.mean(1), axis=1) < 90; S = 3200; D = np.full(S*S, 1e9, np.float32); see = T[near_ & (mt != mats.index('glass'))]; mid = see.reshape(-1, 3).mean(0); k = .98*S/2/max(np.abs((see.reshape(-1, 3) - mid) @ q).max() for q in (sr, su)); sh = lambda X: (np.stack([((X - mid) @ sr)*k + S/2, ((X - mid) @ su)*k + S/2], -1), 500 - (X - mid) @ sun)
    for _, _, p, z in splat(see, sh, S, S, 2.5, rng): np.minimum.at(D, p, z)
    Zb = np.full(w*h, 1e9, np.float32); out = np.zeros((w*h, 3), np.float32); yy = np.linspace(0, 1, h)[:, None]; sky = np.array([.10, .22, .55]) + yy*np.array([.18, .22, .15]); out[:] = np.repeat(sky, w, 0); red = 0
    pr = lambda X: (np.stack([W/2 + f*W*(X @ r)/np.maximum(X @ fw, .1) - cx, W/3 - f*W*(X @ u)/np.maximum(X @ fw, .1) - cy], -1), X @ fw); glass = mats.index('glass')
    px, py = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5); d = fw + ((px + cx - W/2)/f/W)[..., None]*r + ((W/3 - py - cy)/f/W)[..., None]*u; t = (GROUND - o[2])/np.where(d[..., 2] < -1e-4, d[..., 2], np.nan); t = np.where(t < 400, t, np.nan).ravel(); g = np.where(np.isfinite(t))[0]; Zb[g] = t[g]; X = d.reshape(-1, 3)[g]*t[g, None]      # the ground
    q, e = sh(X); a, e = np.clip(q.astype(int), 0, S - 1).T, e; out[g] = np.where((e < D[a[1]*S + a[0]] + .06)[:, None], (.95, .90, .82), (.22, .24, .28))
    for only in (mt != glass, mt == glass):
      ids = np.where(only)[0]
      for i, b, p, z in splat(T[ids], pr, w, h, 7, rng):
        i = ids[i]; o_ = np.lexsort((z, p)); first = np.r_[True, np.diff(p[o_]) > 0]; k_ = o_[first]; k_ = k_[z[k_] < Zb[p[k_]]]; i, b, p, z = i[k_], b[k_], p[k_], z[k_]; g = mt[i] == glass
        X = (T[i]*b[..., None]).sum(1); c = (C[i]*b[..., None]).sum(1); uv = (UV[i]*b[..., None]).sum(1)
        for a, t in tex.items():
            s = mt[i] == a
            if t is not None and s.any(): H_, W_ = t.shape[:2]; c[s] *= t[(uv[s, 1]*H_).astype(int) % H_, (uv[s, 0]*W_).astype(int) % W_]
            elif s.any() and t is None: c[s] *= (.6, .55, .4)
        q, d = sh(X + n[i]*.02); a, e = np.clip(q.astype(int), 0, S - 1).T; lit = np.maximum(n[i] @ sun, 0)*(d < D[e*S + a] + .06); col = c*(np.outer(lit, (2.6, 2.45, 2.2)) + np.outer(.55 + .25*n[i][:, 2], (.62, .72, .95))); col[g] = out[p[g]]*.78 + (.02, .03, .05); s = back[i] & ~g; col[s] = (1, 0, 0); red += s.sum(); out[p] = col; Zb[p[~g]] = z[~g]
    print('seen from behind', int(red), 'points'); return Image.fromarray((np.clip(out/(out + .55)*1.45, 0, 1)**(1/2.2)*255).astype(np.uint8).reshape(h, w, 3))
if __name__ == '__main__':
    t = time.time(); parts = B.near_shapes()
    if '--maps' in sys.argv: import maps; maps.walls(B); parts = B.near_shapes()
    else: import maps; maps.lay(B); parts = B.near_shapes()
    only = [s for s in arg('--only', '').split(',') if s]; data, mats = gather({k: v for k, v in parts.items() if not only or any(k.startswith(s) for s in only)}); print('shapes', round(time.time() - t, 1), 's'); w = int(arg('--width', 1200)); sun = [float(a) for a in arg('--sun', '0.05,-0.65,0.75').split(',')]
    if ph := arg('--photo'):
        from ray import frame
        o, r, u, fw, f, _ = frame(ph); x0, y0, x1, y1 = [float(a) for a in arg('--crop', '0,0,1,1').split(',')]; W = w/(x1 - x0); h = round((y1 - y0)*W*2/3); im = picture(data, mats, o, r, u, fw, f, w, h, sun, x0*W, y0*W*2/3, W); I = Image.open(HERE.parents[1]/f'reference/refs/cordoaria-{int(ph):03d}.jpg').convert('RGB'); a, b = I.size; I = I.crop((round(x0*a), round(y0*b), round(x1*a), round(y1*b))).resize((w, h)); q = Image.new('RGB', (2*w, h)); q.paste(im, (0, 0)); q.paste(I, (w, 0)); im = q
    else:
        o, l = [np.array([float(a) for a in arg(n).split(',')]) for n in ('--pos', '--look')]; fw = (l - o)/np.linalg.norm(l - o); r = np.cross(fw, (0, 0, 1.)); r /= np.linalg.norm(r); im = picture(data, mats, o, r, np.cross(r, fw), fw, float(arg('--f', 1.)), w, w*2//3, sun)
    im.save(sys.argv[1]); print('saved', sys.argv[1], round(time.time() - t, 1), 's')
