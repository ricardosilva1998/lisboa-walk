# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A man beside the photos, through their own solved cameras, without Blender: zsh parts/arch_men/tools/py.sh parts/arch_men/tools/look.py <ww|w|e|ee> [cell .035] [head]
-> cache/look/<name>[_head].jpg: photo 407, figure, photo 418, figure; then the figure alone from 30 m in front of the arch on the pavement (as in the walk) and at level height, half from his right. Photos to look at only."""
import pathlib, sys, time
HERE = pathlib.Path(__file__).resolve().parents[1]; ROOT = HERE.parents[1]; sys.path[:0] = [str(HERE), str(ROOT / 'tools')]
import guard, importlib, json, numpy as np, model
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
n = sys.argv[1]; h = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != 'head' else (.014 if 'head' in sys.argv else .035); head = 'head' in sys.argv; t_ = time.time(); C = json.loads((HERE.parent / 'arch/cams.json').read_text()); AT = np.array(model.PLACE[n]); SZ = model.SIZE[n]
mod = importlib.import_module(model.FILE[n]); men = sys.modules['men']
if head: men.LO = mod.LO = (-1.75, -1.75, 5.9)      # head and shoulders alone, so the real build's cell (.012) costs little: faces look puckered in coarse cells
F = getattr(mod, n)(h); print(n, 'built', round(time.time() - t_), 's', flush=True); lo, hi = F.lo + .02, F.lo + (F.n - 1) * F.h - .02; H = 900; W = int(H * (.8 if head else .56)); ZC, ZE = (7.15, 1.25) if head else (4.15, 4.4)
D_, N_ = F.d.ravel(), F.n; SY, SX = int(N_[2]), int(N_[1] * N_[2]); LO_ = F.lo.astype('f4')
def at(p):      # as Field.at, several times faster: flat places, 32 bit
    g = np.clip((p.astype('f4') - LO_) / np.float32(F.h), 0, (N_ - 1.001).astype('f4')); i = g.astype('i4'); x, y, z = (g - i).T; j = i[:, 0] * SX + i[:, 1] * SY + i[:, 2]
    e = lambda k: D_[j + k] * (1 - z) + D_[j + k + 1] * z
    return (e(0) * (1 - y) + e(SY) * y) * (1 - x) + (e(SX) * (1 - y) + e(SX + SY) * y) * x
def grad(p): e = F.h * 1.5; g = np.stack([at(p + e * v) - at(p - e * v) for v in np.eye(3)], 1); return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
def march(o, d, t0, t1, eps, m):
    t = t0.copy(); hit = np.zeros(len(t), bool); live = t < t1
    for _ in range(m):
        i = np.flatnonzero(live)
        if not len(i): break
        s = at(o[i] + d[i] * t[i, None]); q = s < eps; hit[i[q]] = True; live[i[q]] = False; t[i[~q]] += np.maximum(s[~q] * .75, h * .3); live &= t < t1
    return t, hit
def shade(O, D):
    D = D / np.linalg.norm(D, axis=1)[:, None]; q0 = (lo - O) / D; q1 = (hi - O) / D; t0 = np.minimum(q0, q1).max(1); t1 = np.maximum(q0, q1).min(1); o = np.broadcast_to(O, D.shape); t, hit = march(o, D, t0, t1, h * .1, 260); im = np.zeros((H * W, 3)); im[:] = (.16, .26, .46); i = np.flatnonzero(hit); P = o[i] + D[i] * t[i, None]; g = grad(P)
    L = np.array([-.55, -.55, .75]); L /= np.linalg.norm(L); q = P + g * h * 2; _, sh = march(q, np.broadcast_to(L, q.shape), np.zeros(len(q)), np.full(len(q), 3.), h * .1, 70); ao = np.ones(len(P))
    for r in (.03, .08, .2): ao -= np.clip(r - at(np.clip(P + g * r, lo, hi)), 0, r) / r * .27
    im[i] = (np.clip(g @ L, 0, 1) * ~sh * .62 + (.13 + .05 * g[:, 2]) * np.clip(ao, .1, 1))[:, None]; return Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1').reshape(H, W, 3))
def photo(ph):
    c = C[ph]; u, v, z0, hd, p, r, f, sy = c['cam']; w, hh = c['size']; fw = np.array([np.sin(hd) * np.cos(p), np.cos(hd) * np.cos(p), np.sin(p)]); rt = np.array([np.cos(hd), -np.sin(hd), 0]); up = np.cross(rt, fw); O = (np.array([u, v, z0]) - AT) / SZ
    def pr(X): d = X - O; a, b, q = d @ rt, d @ up, d @ fw; x, y = f * a / q, -f * b / q; return np.array([w / 2 + x * np.cos(r) - y * np.sin(r), hh / 2 + sy + x * np.sin(r) + y * np.cos(r)])
    m = pr(np.array([0, 0, ZC])); s = abs(pr(np.array([0, 0, ZC + ZE])) - m)[1]; x0, y0 = m[0] - s * W / H, m[1] - s; k = H / (2 * s); X, Y = np.meshgrid((np.arange(W) + .5) / k + x0 - w / 2, (np.arange(H) + .5) / k + y0 - hh / 2 - sy); a = X * np.cos(r) + Y * np.sin(r); b = -X * np.sin(r) + Y * np.cos(r)
    up_ = (pr(np.array([0, 0, ZC + (1.95 - .17 * ZC if ph == '407' else 0)])) - m).astype(int)      # the camera of 407 does not fit at this height (the photo's figures are a fifth lower): only the cut-out is moved, never judge heights in it, 418 fits
    return [Image.open(HERE / f'cache/ref/praca-do-comercio-{ph}.jpg').convert('RGB').crop((int(x0) + up_[0], int(y0) + up_[1], int(x0 + W / k) + up_[0], int(y0 + 2 * s) + up_[1])).resize((W, H), 3), shade(O, fw + rt * (a.ravel() / f)[:, None] - up * (b.ravel() / f)[:, None])]
def free(O):      # a camera at O (units of the figure) that looks at him
    m = np.array([0, 0, ZC]); fw = m - O; l = np.linalg.norm(fw); fw /= l; rt = np.cross(fw, (0, 0, 1.)); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); X, Y = np.meshgrid((np.arange(W) + .5) / H - W / H / 2, .5 - (np.arange(H) + .5) / H); return shade(O, fw + (rt * X.ravel()[:, None] + up * Y.ravel()[:, None]) * 2 * ZE / l)
with ThreadPoolExecutor(4) as pool: J = [pool.submit(*q) for q in ((photo, '407'), (photo, '418'), (free, (np.array([0, -30, 1.65]) - AT) / SZ), (free, np.array([-14., -20, ZC])))]
T = J[0].result() + J[1].result() + [J[2].result(), J[3].result()]; R = Image.new('RGB', (W * len(T), H)); [R.paste(a, (j * W, 0)) for j, a in enumerate(T)]
f = HERE / f'cache/look/{n}{"_head" * head}.jpg'; f.parent.mkdir(exist_ok=True); R.save(f, quality=88); print(f, R.size, round(time.time() - t_), 's')
