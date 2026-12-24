# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Light version of the monument and its square for views from away: writes far.bin (read by far.js).
uv run -q --python 3.13 --with fast-simplification --with scipy python parts/padrao/far.py      (numpy and openvdb come from Blender 5.3; no Blender run)"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import pathlib, struct, sys
sys.path.append('/Applications/Blender.app/Contents/Resources/5.3/python/lib/python3.13/site-packages'); sys.dont_write_bytecode = True
import numpy as np, openvdb, fast_simplification as fs
from scipy import ndimage as nd; from scipy.spatial import cKDTree
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import figs, ground, model, stand
from shape import *
# colours as they look on a screen in even light: pale lioz after the cleaning of 2016 (photo 1, January 2022), its shaded hollows, darker joints, pavement and quay stone
STONE, SHADE, JOINT, STEP, QUAY, BANK, PAVED = [np.array(c, float) for c in ((214, 200, 176), (162, 147, 124), (180, 166, 143), (205, 198, 184), (168, 160, 146), (150, 142, 128), (255, 255, 255))]
ROW = 6000      # triangles of all figures of one side

def row(side, h=.07):
    """The sculpted figures of one side (west -1, east 1, Henry with the east) as one closed skin of few triangles, with their shade (0 dark fold, 1 open) per corner. Their files are thin shells, open at the back: so the space they fill, together with wall and ramp, is filled in small cells and gets a new skin."""
    names = [n for n, f in figs.spots().items() if f['side'] == side]; Z = [np.load(HERE / f'cache/fig_{n}.npz') for n in names]; V = [z['v'].astype(float) for z in Z]; P = np.concatenate([v[z['f'].astype(int)] for v, z in zip(V, Z)]); r = np.random.default_rng(1)
    k = np.repeat(np.arange(len(P)), np.ceil(np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / (h * h) * 3).astype(int)); q = np.einsum('nc,ncx->nx', r.dirichlet((1, 1, 1), len(k)), P[k]); lo = q.min(0) - 6 * h; m = np.ceil((q.max(0) + 6 * h - lo) / h).astype(int) + 1; body = np.zeros(m, bool); body[tuple(((q - lo) / h).round().astype(int).T)] = True
    ax = [lo[i] + h * np.arange(m[i]) for i in range(3)]; y = np.arange(-26, 19, .1); w = np.array([figs.inside(x) for x in y]); body |= (np.abs(ax[0])[:, None] < np.interp(ax[1], y, w)[None])[:, :, None] | (ax[2][None, None, :] < deck(np.minimum(ax[1], 0))[None, :, None])
    body = nd.binary_fill_holes(nd.binary_closing(np.pad(body, 4, mode='edge'), iterations=2)[4:-4, 4:-4, 4:-4]); g = openvdb.FloatGrid(background=1.); g.copyFromArray(.5 - nd.gaussian_filter(body.astype(np.float32), .8)); p, f = g.convertToQuads(0.); p = p * h + lo; t = np.vstack([f[:, :3], f[:, [0, 2, 3]]]).astype(int); c = p[t].mean(1)
    t = t[~((np.abs(c[:, 0]) < np.interp(c[:, 1], y, w) + .1) | (c[:, 2] < deck(np.minimum(c[:, 1], 0)) + .13) | ((c < lo + 1.5 * h) | (c > lo + (m - 2.5) * h)).any(1))]; u, i = np.unique(t, return_inverse=True); v, t = p[u].astype(np.float32), i.reshape(-1, 3).astype(np.int32)
    while len(t) > ROW:      # in small steps: one long step tears the skin
        n = len(t)
        for agg in range(1, 9):
            v2, t2 = fs.simplify(v, t, target_count=max(ROW, int(n * .7)), agg=agg)
            if len(t2) < n * .8 or len(t2) <= ROW: break
        v, t = v2, t2
        if len(t) >= n: break
    return np.asarray(v, float), np.asarray(t, int), np.concatenate([z['ao'] for z in Z])[cKDTree(np.vstack(V)).query(v, k=24)[1]].mean(1)
def joints():
    """Open joints of the tower as thin dark bands just outside its faces."""
    t = TOWER; out = []
    for i in range(1, int((t['top'] - 24.6) / t['course'])): z = t['top'] - i * t['course']; r = lambda z: [(-t['u'] - .012, t['v'][0] - .012, z), (t['u'] + .012, t['v'][0] - .012, z), (t['u'] + .012, t['v'][1] + .012, z), (-t['u'] - .012, t['v'][1] + .012, z)]; v, f = model.hull8(r(z - .03), r(z + .03)); out.append((v, f[4:]))      # no top or bottom
    return model.join(out)
def colour(name, v, t):
    p = v[t]; n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; c = p.mean(1); r = np.sin(c @ np.array([[3.1, 1.7], [-2.3, 4.1], [1.9, .7]])).mean(1)[:, None]
    if name in ('joint', 'paving'): return np.tile(JOINT if name == 'joint' else PAVED, (len(t), 1)) * (1 + .10 * np.sin(2.3 * c[:, 2:] / .782) * (name == 'joint'))      # joints not all alike
    if name in ('bank', 'quay', 'rim'): return (BANK if name == 'bank' else QUAY) * (1 + .06 * r)
    k = np.clip((.16 if name == 'figure' else .04) - .45 * n[:, 2:] * (n[:, 2:] < 0) + .07 * r, 0, 1); return (STEP if name in ('step', 'floor') else STONE) * (1 - k) + SHADE * k

def stone(name, v, t):
    """The large faces cut finer, with the stains of the near version (stand.weather) as colour per corner; the shield's ground and the hollow behind the sword darker, so that both read from away."""
    c = stand.refine(v[t], dict(tower=2.8, prow=2.8, sword=99, shield=99).get(name, 4.6), (1, 1, .55) if name == 'tower' else 1.); n = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; N, p = np.repeat(n, 3, 0), c.reshape(-1, 3)
    def below(p):
        if name == 'tower': return TOWER['top'] - p[:, 2]
        if name[:4] == 'sail': e = np.array(EDGE[int(name[4])]); e = e[np.argsort(e[:, 0])]; return np.maximum(np.interp(p[:, 1], *e.T) - p[:, 2], 0)
        if name == 'prow': return np.maximum(deck(p[:, 1]) - p[:, 2], 0)
    r = np.random.default_rng(4); near = [p + r.uniform(-1, 1, 3) * [.6, 1.6, 1.2] for _ in range(16)]      # the mean of the stains round a corner: single values of the fine noise smeared over whole faces
    k = (np.mean([stand.weather(q, N, 'clad', below(q)) for q in near], 0) / [.95, .90, .81]) ** (1 / 2.2); k = 1 + 2.5 * (k - k.mean(0)) + k.mean(0) - 1; low = np.clip(-N[:, 2], 0, 1)      # the tints are light, the colours here are screen values; contrast raised until it is as uneven as the near version (3 to 6 %)
    if name == 'shield': low = low + .30 * (np.abs(np.abs(p[:, 0]) - 1.82) < .02) * (np.abs(N[:, 0]) > .9)
    if name == 'tower': low = low + .75 * (N[:, 1] > .9) * (p[:, 2] < 25)
    if name[:4] == 'sail': low = low + .5 * (np.abs(p[:, 0]) < 1.6) * (N[:, 1] > .3) + .35 * (np.abs(N[:, 0]) > .3) * (N[:, 0] * p[:, 0] < 0)
    if name == 'sword': k = k * 0 + 1.03
    return c, np.clip(STONE * k * (1 - .62 * np.clip(low, 0, 1))[:, None], 0, 255)
CUT = ('tower', 'sail1', 'sail2', 'sail3', 'prow', 'shield', 'sword')
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'far.bin'
def main():
    parts = model.bodies() + [('joint', *joints())]; P, C, count = [], [], {}
    for a, v, t in parts:
        q = v[t]; e = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); assert a == 'joint' or model.volume(v, t) > 0, (a, 'faces point inwards'); t = t[np.linalg.norm(e, axis=1) > 1e-6]; q, k = stone(a, v, t) if a in CUT else (v[t], np.repeat(colour(a, v, t), 3, 0)); P.append(place(q.reshape(-1, 3))); C.append(k); count[a] = count.get(a, 0) + len(q)
    for s in (-1, 1): v, t, ao = row(s); k = np.repeat(colour('figure', v, t), 3, 0) * (.5 + .55 * np.clip(ao[t].ravel(), 0, 1) ** .6)[:, None]; P.append(place(v[t].reshape(-1, 3))); C.append(k); count['figure'] = count.get('figure', 0) + len(t)
    for a, v, t in ground.edges() + [('paving', *ground.paving(8.))]: P.append(v[t].reshape(-1, 3)); C.append(np.repeat(colour(a, v, t), 3, 0)); count[a] = count.get(a, 0) + len(t)
    paved = 3 * count['paving']; P, C = np.vstack(P), np.clip(np.vstack(C), 0, 255).round().astype(np.uint8); key = np.column_stack([(P * 500).round().astype(np.int64), C // 14]); _, first, I = np.unique(key, axis=0, return_index=True, return_inverse=True); P, C = P[first], C[first]; I = I.ravel().reshape(-1, 3); ok = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); assert ok[-paved // 3:].all(); I = I[ok]
    assert len(I) <= 30000 and np.isfinite(P).all(), (len(I), count)
    OUT.write_bytes(struct.pack('<4I', len(P), I.size, I.size - paved, paved) + np.column_stack([P[:, 0], P[:, 2], -P[:, 1]]).astype('<f4').tobytes() + np.column_stack([C, np.full(len(C), 255, np.uint8)]).tobytes() + I.astype('<u4').tobytes())
    print(len(I), 'triangles', len(P), 'corners', round(OUT.stat().st_size / 1e6, 2), 'MB', P.min(0).round(2), P.max(0).round(2), count)
if __name__ == '__main__': main()
