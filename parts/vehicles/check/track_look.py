# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Quick picture of the shared track with the train on it, no Blender: uv run --offline -q --with numpy --with 'shapely>=2.1' --with pillow --with trimesh --with embreex python parts/vehicles/check/track_look.py <out.png> <s along rail.json back> <beside, + north> <eye height> <look ahead m> <degrees>"""
import json, pathlib, pickle, sys
import numpy as np, trimesh
from PIL import Image
from shapely.geometry import LineString, Point
from trimesh.ray.ray_pyembree import RayMeshIntersector
sys.dont_write_bytecode = True; V = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(V)); import track as K, tex_train as X
out, s0, side, up, ahead, fov = sys.argv[1], *map(float, sys.argv[2:7]); G = -6.7; H = lambda x, y: np.zeros(len(np.atleast_1d(x))) + G; back = LineString(json.loads((V / 'rail.json').read_text())['back'])
P = lambda s: np.array(back.interpolate(s).coords[0]); D = lambda s: (lambda d: d / np.hypot(*d))(P(s + 1) - P(s - 1)); c = P(s0); got = K.railway(Point(c).buffer(170), H); T, C, N = [], [], []; tile = np.asarray(Image.open(K.ROOT / 'parts/alcantara/tex/track_b.webp').convert('RGB'), float) / 255
def add(t, col, uv=None): T.append(t); C.append(col.mean(1) if col.ndim == 3 else col); N.append(np.full((len(t), 3, 2), np.nan) if uv is None else uv)
for k in ('bed', 'iron', 'wires'): t, col, uv = got[k].get(); add(t, col, uv if k == 'bed' else None)
t, col, _ = got['mast'].get()
for x, y, z, a, k in got['masts']: r = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]]); add(t @ r + (x, y, z), col)
skin = np.asarray(Image.open(V / 'tex/train_c.webp').convert('RGB'), float) / 255; O = pickle.load(open(V / 'cache/train/work/dry1.pkl', 'rb')); TR = []
def on(v):      # train frame (front at y 0 looking +y, middle at y -39.5) to the line: every vertex by its own place, near enough for a picture
    s = s0 + 39.5 + v[:, 1]; g = np.linspace(s.min() - 1, s.max() + 1, 200); q = np.array([P(t) for t in g]); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; at = np.stack([np.interp(s, g, q[:, i]) for i in (0, 1)], 1); u = np.stack([np.interp(s, g, d[:, i]) for i in (0, 1)], 1); return np.c_[at + np.c_[u[:, 1], -u[:, 0]] * v[:, :1], v[:, 2] + G + K.TOP]
for n, (v, f, m, nn, uv) in O.items():
    w = on(v); u = uv[f].mean(1); h, l = skin.shape[:2]; col = skin[np.clip(((1 - u[:, 1]) * h).astype(int), 0, h - 1), np.clip((u[:, 0] * l).astype(int), 0, l - 1)] ** 2.2; col[m != 'train_skin'] = (.03, .03, .035); add(w[f], col)
e = 400; add(np.array([[[c[0] - e, c[1] - e, G - .1], [c[0] + e, c[1] - e, G - .1], [c[0] + e, c[1] + e, G - .1]], [[c[0] - e, c[1] - e, G - .1], [c[0] + e, c[1] + e, G - .1], [c[0] - e, c[1] + e, G - .1]]]), np.tile([.2, .19, .17], (2, 1)))
T, C, N = map(np.concatenate, (T, C, N)); R = RayMeshIntersector(trimesh.Trimesh(T.reshape(-1, 3), np.arange(len(T) * 3).reshape(-1, 3), process=False)); FN = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); FN /= np.maximum(np.linalg.norm(FN, axis=1), 1e-12)[:, None]
d = D(s0); n = np.array([-d[1], d[0]]); eye = np.array([*(c + n * side), G + K.TOP + up]); to = np.array([*P(s0 + ahead), G + 2.6]); w = to - eye; w /= np.linalg.norm(w); r = np.cross(w, (0, 0, 1)); r /= np.linalg.norm(r); u = np.cross(r, w); W, Q, A = 1280, 800, 2; x, y = np.meshgrid((np.arange(W * A) + .5) / W / A * 2 - 1, 1 - (np.arange(Q * A) + .5) / Q / A * 2); k = np.tan(np.radians(fov / 2)); ray = w + x.reshape(-1, 1) * k * r + y.reshape(-1, 1) * k * Q / W * u; ray /= np.linalg.norm(ray, axis=1)[:, None]; I = np.zeros((len(ray), 3)); sun = np.array([-.55, .45, .7]); sun /= np.linalg.norm(sun)
for j in np.array_split(np.arange(len(ray)), 12):
    loc, i, f = R.intersects_location(np.tile(eye, (len(j), 1)), ray[j], multiple_hits=False); I[j] = np.array([.75, .82, .9]) * (1 - .4 * np.clip(ray[j, 2:], 0, 1)); col = C[f].copy(); has = ~np.isnan(N[f, 0, 0])
    if has.any(): a, b, q = T[f[has]].transpose(1, 0, 2); v0, v1, v2 = b - a, q - a, loc[has] - a; dd = [(p_ * q_).sum(1) for p_, q_ in ((v0, v0), (v0, v1), (v1, v1), (v2, v0), (v2, v1))]; den = dd[0] * dd[2] - dd[1] ** 2; b1, b2 = (dd[2] * dd[3] - dd[1] * dd[4]) / den, (dd[0] * dd[4] - dd[1] * dd[3]) / den; t = N[f[has]]; z = t[:, 0] * (1 - b1 - b2)[:, None] + t[:, 1] * b1[:, None] + t[:, 2] * b2[:, None]; z = (z % 1 * tile.shape[0]).astype(int) % tile.shape[0]; col[has] = tile[z[:, 1], z[:, 0]] ** 2.2
    nn = FN[f] * -np.sign((FN[f] * ray[j][i]).sum(1))[:, None]; lit = np.clip(nn @ sun, 0, 1); lit *= ~R.intersects_any(loc + nn * .01, np.tile(sun, (len(loc), 1))); I[j[i]] = col * (2.4 * lit[:, None] + .75)
I = I.reshape(Q, A, W, A, 3).mean((1, 3)); Image.fromarray((np.clip(I, 0, 1) ** (1 / 2.2) * 255).astype('u1')).save(out)
