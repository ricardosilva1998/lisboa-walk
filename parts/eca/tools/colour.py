# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The painted pieces beside the photos, as dots from the picture sheets (no Blender, no queue, no cast shadows; judge real light in the walk): zsh parts/arch_men/tools/py.sh parts/eca/tools/colour.py <part> "<camera> <camera>" <name>      cameras as in look.py -> parts/<part>/cache/look/<name>.jpg"""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; part, cams, name = sys.argv[1:4]; HERE = ROOT / 'parts' / part; sys.path[:0] = [str(HERE), str(ROOT / 'tools')]
import guard, numpy as np
from PIL import Image
import model
H, SUN = 900, np.array([-.45, -.70, .75], 'f4'); SUN /= np.linalg.norm(SUN); lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); D = []
for k in model.PIECES:
    f, t = HERE / f'cache/{k}.npz', HERE / f'tex/{k}_c.webp'
    if not (f.exists() and t.exists()): print('MISSING', k); continue
    z = np.load(f); P, n = z['pos'].astype('f4'), z['nor'].astype('f4'); u = np.linalg.norm(n, axis=2) > .5; u &= sum((np.linalg.norm(P - np.roll(P, d, a), axis=2) < .03) for a in (0, 1) for d in (1, -1)) >= 3; c = lin(np.asarray(Image.open(t).convert('RGB'), 'f4')[::-1] / 255); D.append((P[u], n[u] / np.linalg.norm(n[u], axis=1, keepdims=True), c[u]))
if (HERE / 'stone.py').exists():
    sys.path.append(str(ROOT / 'parts/king_jose')); import stone; r = np.random.default_rng(1)
    for v, f in stone.bodies():
        for q in f:
            for i in range(1, len(q) - 1): a, b, c = np.asarray(v)[[q[0], q[i], q[i + 1]]]; e = np.cross(b - a, c - a); s = np.linalg.norm(e); m = int(s / 2 * 2.5e4) + 1; w = r.random((m, 2)); w = np.where(w.sum(1, keepdims=True) > 1, 1 - w, w); D.append(((a + w[:, :1] * (b - a) + w[:, 1:] * (c - a)).astype('f4'), np.tile((e / (s + 1e-9)).astype('f4'), (m, 1)), np.tile(np.array((.60, .57, .50), 'f4'), (m, 1))))
P, N, C = (np.concatenate(q) for q in zip(*D)); C = C * (2.6 * np.clip(N @ SUN, 0, 1) + .55 + .35 * N[:, 2])[:, None]; out = []
for c in cams.split() if '>' in cams else cams.split(','):
    if '>' in c: ph, eye, to, half, box = None, *[[float(q) for q in a.split(',')] for a in c.split('>')[:2]], float(c.split('>')[2]), None
    else: ph, eye, to, half, box = model.CAMS[c]
    W = 640
    if ph: p = Image.open(HERE / f'cache/ref/{ph}.jpg').convert('RGB'); p = p.crop([round(a * b) for a, b in zip(box, p.size * 2)]); W = round(p.width * H / p.height); out.append(p.resize((W, H), 3))
    eye, to = np.array(eye, 'f4'), np.array(to, 'f4'); fw = to - eye; l = np.linalg.norm(fw); fw /= l; rt = np.cross(fw, (0, 0, 1)); rt /= np.linalg.norm(rt); up = np.cross(rt, fw); q = P - eye; d = q @ fw; k = (d > .3) & ((N * q).sum(1) < 0); q, d, col = q[k], d[k], C[k]; S = 1.2 * H; X, Y = (W * .6 + q @ rt / d * l / half * S / 2), (S / 2 - q @ up / d * l / half * S / 2); S, w = int(S), int(W * 1.2)      # the picture is drawn a little larger and shrunk: closes gaps
    k = (X >= 0) & (X < w) & (Y >= 0) & (Y < S); i = Y[k].astype(int) * w + X[k].astype(int); o = np.argsort(-d[k]); im = np.tile(np.array((.18, .30, .55), 'f4'), (S * w, 1)); im[i[o]] = col[k][o]; out.append(Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype('u1').reshape(S, w, 3)).resize((W, H), Image.BOX))
R = Image.new('RGB', (sum(i.width for i in out) + 6 * len(out), H)); x = 0
for i in out: R.paste(i, (x, 0)); x += i.width + 6
f = HERE / f'cache/look/{name}.jpg'; R.save(f, quality=88); print(f, R.size)
