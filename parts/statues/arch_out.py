# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared by arch_glory.py, arch_pair.py, arch_river.py: from one fine closed mesh to the two files of a figure, and quick pictures of them.
    import arch_out;  arch_out.save('arch_valour', v, f, 7000, 2000)            # v metres (n x 3), f triangles or quads facing out -> cache/arch_valour.npz and cache/arch_valour_far.npz
    arch_out.picture('look.png', v, f, eye, at, metres=8, px=700, n=, col=)     # clay with sun and shadow; read(name) gives v, f, col, n of a saved file
Run with Blender's own python: PY = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy, openvdb). The triangles are thinned in uv's python.
Files: v float32, f int32, col uint8 sRGB as ARCH.md says, and n int8 x 127: the normals of the fine shape at each vertex, use them for shading, they carry folds the triangles lost."""
import pathlib, subprocess, sys, tempfile
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; CACHE = HERE / 'cache'
OPEN, DEEP, GRIME, GREEN = (np.array(c, float) for c in ((206, 199, 185), (84, 77, 67), (112, 108, 100), (38, 56, 44)))      # measured against the block under Glory in photo 488: figure median 1.0, darkest twentieth .15, lightest 1.33 of it
SUFFIX = '_new'      # names the files being worked on: arch_glory_new.npz, arch_glory_far_new.npz; without it (SUFFIX = '') the states the arch shows until the new ones are accepted

def tris(f): f = np.asarray(f); return f.astype(np.int32) if f.shape[1] == 3 else np.vstack([f[:, :3], f[:, [0, 2, 3]]]).astype(np.int32)
def volume(v, f): a, b, c = (np.asarray(v, float)[f[:, i]] for i in range(3)); return (a * np.cross(b, c)).sum() / 6
def closed(f):
    """Every edge is walked as often one way as the other: no hole, no flipped face."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).astype(np.int64); k = e.max() + 1; a, b = np.sort(e[:, 0] * k + e[:, 1]), np.sort(e[:, 1] * k + e[:, 0]); return bool((a == b).all())
def normals(v, f):
    v = np.asarray(v, float); n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); N = np.stack([sum(np.bincount(f[:, i], n[:, k], len(v)) for i in range(3)) for k in range(3)], 1); return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)
def used(v, f, *more): k, g = np.unique(f, return_inverse=True); return (v[k], g.reshape(-1, 3).astype(np.int32), *(m[k] for m in more))
def main_pieces(v, f, least=.01):
    """Without loose crumbs: pieces with under `least` of the triangles go."""
    lab = np.arange(len(v))
    while True:
        m = lab[f].min(1); new = lab.copy()
        for i in range(3): np.minimum.at(new, f[:, i], m)
        new = new[new]
        if (new == lab).all(): break
        lab = new
    cnt = np.bincount(lab[f[:, 0]], minlength=len(v)); f = f[cnt[lab[f[:, 0]]] >= least * len(f)]; return used(v, f)
def spread(a, f, times):
    """Mean with the neighbours along the edges, some times over."""
    e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); cnt = np.bincount(e[:, 0], minlength=len(a)) + 1.
    for _ in range(times): a = (a + np.bincount(e[:, 0], a[e[:, 1]], len(a))) / cnt
    return a
def _box(d, r):
    for i in range(3): c = np.cumsum(np.pad(d, [(r + 1, r) if j == i else (0, 0) for j in range(3)], mode='edge'), axis=i, dtype=np.float32); n = d.shape[i]; hi = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), i); d = (hi - np.take(c, np.arange(n), i)) / (2 * r + 1)
    return d
def shade(v, f, n, cell=.03):
    """0 on open faces to 1 in deep folds and undersides, from how much stone lies round each point at three sizes."""
    import openvdb
    v = np.asarray(v, float); lo = v.min(0) - .5; size = np.ceil((v.max(0) + .5 - lo) / cell).astype(int); g = openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / cell, triangles=f.astype(np.uint32), halfWidth=3.)
    d = np.empty(size, np.float32); g.copyToArray(d); full = np.clip(.5 - d, 0, 1); p = (v + n * .02 - lo) / cell; i = np.floor(p).astype(int); w = p - i; s = np.zeros(len(v))
    for r, gain in ((2, 1.6), (5, 2.2), (11, 1.5)):
        b = _box(_box(full, r), max(1, r // 2)); at = sum(b[tuple((i + c).T)] * np.prod(np.where(c, w, 1 - w), 1) for c in np.ndindex(2, 2, 2)); s += gain * np.clip(at - (.40 if r > 2 else .30), 0, 1)
    return np.clip(s + .30 * np.clip(-n[:, 2] - .15, 0, 1), 0, 1)
def cloud(p, size, seed=0):
    """Smooth noise in space, about -1 to 1."""
    q = np.asarray(p, float) / size + 37.7 + seed * 11.3; i = np.floor(q).astype(int); w = q - i; w = w * w * (3 - 2 * w)
    h = lambda c: np.modf(np.sin((i + c) @ (12.9898, 78.233, 37.719)) * 43758.5453)[0]
    return sum(h(np.array(c)) * np.prod(np.where(c, w, 1 - w), 1) for c in np.ndindex(2, 2, 2))
def stone(v, n, s):
    """Old lioz, sRGB per point: s = shade(). Dark folds, grey runs that rain left below folds and on faces that look up or away from the sun, faint warm patches."""
    big, run, fine = cloud(v, .9), cloud(v * (1, 1, .14), .16, 1), cloud(v, .07, 2); tone = OPEN * (1 + .05 * big + .025 * fine)[:, None] * (1 + .022 * cloud(v, .6, 3)[:, None] * (1, 0, -1.6))
    wet = np.clip(.30 * np.clip(n[:, 2], 0, 1) + .22 * np.clip(n[:, 1], 0, 1) + .35 * s, 0, 1) * np.clip(.55 + run + .5 * big, 0, 1.4); c = tone + (GRIME - tone) * np.clip(wet, 0, .75)[:, None]
    return c + (DEEP - c) * np.clip(1.25 * s ** .85, 0, 1)[:, None]
def reduce(v, f, n):
    """At most n triangles, and for every new point its nearest point of v. Thinning in one step can tear a body (Belém's shield, 23 December): when the volume is more than 10 % off, it goes down in stages, with other steps until the body holds. Runs in uv's python: fast-simplification and scipy are in uv's cache, nothing is downloaded."""
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); np.savez(t / 'i.npz', v=np.asarray(v, np.float32), f=f.astype(np.int32))
        py = "import sys, numpy as np, fast_simplification as fs; from scipy.spatial import cKDTree; z = np.load(sys.argv[1] + '/i.npz'); n = int(sys.argv[2])\ndef thin(v, f, n):\n    for agg in (3, 5, 7, 9):\n        a, b = fs.simplify(v, f, target_count=n, agg=agg)\n        if len(b) <= n * 1.02: break\n    return a, b\nvol = lambda v, f: float((v[f[:, 0]].astype(float) * np.cross(v[f[:, 1]].astype(float), v[f[:, 2]])).sum())\noff = lambda v, f: abs(vol(v, f) / (vol(z['v'], z['f']) or 1) - 1)\nv, f = thin(z['v'], z['f'], n)\nbest = off(v, f)\nfor r in (3, 2, 1.5, 6):\n    if best <= .1: break\n    a, b = z['v'], z['f']\n    for k in range(12, -1, -1):\n        if n * r ** k < min(len(b), 60000): a, b = thin(a, b, int(n * r ** k))\n    if off(a, b) < best and len(b) <= max(len(f), n * 1.02): v, f, best = a, b, off(a, b)\nnp.savez(sys.argv[1] + '/o.npz', v=v, f=f, near=cKDTree(z['v']).query(v)[1])"
        subprocess.run(['uv', 'run', '-q', '--offline', '--with', 'numpy', '--with', 'scipy', '--with', 'fast-simplification', 'python', '-c', py, str(t), str(n)], check=True, cwd=t); o = np.load(t / 'o.npz'); return o['v'], o['f'].astype(np.int32), o['near']
def write(name, v, f, col, n):
    assert closed(f), f'{name}: not closed'; assert volume(v, f) > 0, f'{name}: faces look inwards'; assert np.isfinite(v).all()
    CACHE.mkdir(exist_ok=True); np.savez_compressed(CACHE / f'{name}{SUFFIX}.npz', v=np.asarray(v, np.float32), f=np.asarray(f, np.int32), col=np.clip(np.rint(col), 0, 255).astype(np.uint8), n=np.rint(n * 127).astype(np.int8)); print(f'{name}: {len(f)} triangles, {len(v)} points, closed, box {np.round(v.min(0), 2)} {np.round(v.max(0), 2)}', flush=True)
def save(name, v, f, near, far, lioz=True): save_parts(name, [(v, f, near, far)], lioz)
def save_parts(name, parts, lioz=True, add=None, warp=None):
    """As save, for a figure of a few closed pieces that run into each other, each (v, f, near, far) with triangles of its own (a face needs more than a skirt).
    add: {'': (v, f, col, n), '_far': ...} small closed pieces already built from few triangles (leaves), taken as they are.
    warp: {part number: points -> points}: thinned in this enlarged shape, then put back, so that what is enlarged (a face) keeps more triangles."""
    parts = [(*main_pieces(np.asarray(v, np.float32), tris(f)), a, b) for v, f, a, b in parts]; k = np.cumsum([0] + [len(p[0]) for p in parts]); V_, F_ = np.vstack([p[0] for p in parts]), np.vstack([p[1] + i for p, i in zip(parts, k)])
    N_ = np.vstack([normals(p[0], p[1]) for p in parts]); S_ = shade(V_, F_, N_); a, b = GREEN * 1.12, GREEN * .55
    for p, i in list(zip(parts, k))[1:]: S_[i:i + len(p[0])] = np.maximum(S_[i:i + len(p[0])], .9 * shade(p[0], p[1], N_[i:i + len(p[0])], .013))      # the finer pieces also get their small hollows
    for j, (tag, soft) in enumerate((('', 2), ('_far', 8))):
        out = [add[tag]] if add else []
        for no, ((v, f, *count), i) in enumerate(zip(parts, k)):
            assert volume(v, f) > 0, f'{name}: faces look inwards'; count = count[j]; s, n = S_[i:i + len(v)], N_[i:i + len(v)]; big = (warp or {}).get(no); w, g, i = reduce(big(v) if big else v, f, count); w = v[i] if big else w; assert len(g) <= count * 1.02, f'{name}{tag}: stuck at {len(g)} triangles'
            t = spread(s, f, soft)[:, None]; N = np.stack([spread(n[:, k_], f, soft // 2) for k_ in range(3)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; w, g, i = used(w, g, i); out.append((w, g, (stone(v, N, t[:, 0]) if lioz else a + (b - a) * t)[i], N[i]))
        m = np.cumsum([0] + [len(o[0]) for o in out]); write(name + tag, np.vstack([o[0] for o in out]), np.vstack([o[1] + i for o, i in zip(out, m)]), np.vstack([o[2] for o in out]), np.vstack([o[3] for o in out]))
def read(name): z = np.load(CACHE / f'{name}{SUFFIX}.npz'); return z['v'], z['f'], z['col'], z['n'] / 127.

def _splat(p, w, h, dens=3):
    """Nearest triangle and its weights per pixel; p: triangles x 3 x (px, py, depth)."""
    e = p[..., :2]; area = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) / 2; cnt = np.minimum(np.ceil(area * dens + 2), 60000).astype(int); cum = np.cumsum(cnt)
    r = np.random.default_rng(1); Z = np.full(w * h, np.inf, np.float32); who = np.full(w * h, -1, np.int32); ab = np.zeros((w * h, 2), np.float32); at = 0
    while at < len(cnt):
        end = max(at + 1, int(np.searchsorted(cum, (cum[at - 1] if at else 0) + 1e6))); i = np.repeat(np.arange(at, end), cnt[at:end]); a, b = r.random((2, len(i)), np.float32); k = a + b > 1; a[k], b[k] = 1 - a[k], 1 - b[k]; at = end
        s = p[i, 0] + (p[i, 1] - p[i, 0]) * a[:, None] + (p[i, 2] - p[i, 0]) * b[:, None]; x, y = np.floor(s[:, 0]).astype(int), np.floor(s[:, 1]).astype(int); k = (x >= 0) & (x < w) & (y >= 0) & (y < h); c = (y * w + x)[k]; z, i, a, b = s[k, 2], i[k], a[k], b[k]
        o = np.lexsort((z, c)); c, z, i, a, b = c[o], z[o], i[o], a[o], b[o]; k = np.r_[True, c[1:] != c[:-1]] if len(c) else np.zeros(0, bool); c, z, i, a, b = c[k], z[k], i[k], a[k], b[k]; k = z < Z[c]; c = c[k]; Z[c], who[c] = z[k], i[k]; ab[c] = np.stack([a[k], b[k]], 1)
    return Z, who, ab
def picture(path, v, f, eye, at, metres=8., px=700, wide=1., n=None, col=None, sun=(.45, -.60, .66), sky=(.36, .52, .78)):
    """v seen from eye towards at; metres = height of the picture at the figure. Sun with shadow, soft sky light. Writes a PNG, returns the array."""
    v = np.asarray(v, float); f = tris(f); n = normals(v, f) if n is None else n; un = lambda a: np.asarray(a, float) / np.linalg.norm(a); eye, at = np.array(eye, float), np.array(at, float); fw = un(at - eye); rt = un(np.cross(fw, (0, 0, 1))); up = np.cross(rt, fw)
    k = px / metres * np.linalg.norm(at - eye); w = round(px * wide); q = v - eye; z = q @ fw; p = np.stack([w / 2 + k * (q @ rt) / z, px / 2 - k * (q @ up) / z, z], 1)
    Z, who, ab = _splat(p[f].astype(np.float32), w, px, 7); g = who >= 0; t = f[who[g]]; W = np.stack([1 - ab[g].sum(1), ab[g, 0], ab[g, 1]], 1); mix = lambda a: (a[t] * W[..., None]).sum(1); P, N = mix(v), mix(n); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    s = un(sun); a = un(np.cross(s, (0, 0, 1))); b = np.cross(a, s); c = .02; o = np.array([(v @ a).min(), (v @ b).min()]); sw, sh = (int(np.ptp(v @ m) / c) + 2 for m in (a, b)); S = lambda x: np.stack([(x @ a - o[0]) / c, (x @ b - o[1]) / c, -(x @ s)], -1)
    D = _splat(S(v)[f].astype(np.float32), sw, sh, 4)[0]; m = S(P + N * .03); lit = m[:, 2] < D[np.clip(m[:, 1].astype(int), 0, sh - 1) * sw + np.clip(m[:, 0].astype(int), 0, sw - 1)] + .04
    base = (np.full((len(P), 3), 176.) if col is None else mix(np.asarray(col, float))) / 255; light = (np.clip(N @ s, 0, 1) * lit * .80)[:, None] * (1, .96, .88) + (.22 + .10 * N[:, 2:]) * (.95, 1, 1.08)
    im = np.zeros((px * w, 3)) + np.array(sky) ** 2.2; im[g.nonzero()[0]] = base ** 2.2 * light; im = (np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(px, w, 3)
    if path: import OpenImageIO as oi; o = oi.ImageOutput.create(str(path)); o.open(str(path), oi.ImageSpec(w, px, 3, 'uint8')); o.write_image(im); o.close()
    return im

if __name__ == '__main__':      # self-check: a ball with a groove comes back closed, small enough, darker in the groove
    sys.path.insert(0, str(HERE)); from sdf import Field, ell, tube
    F_ = Field((-1.2,) * 3, (1.2,) * 3, .03); F_.add(ell((0, 0, 0), (1, 1, 1)), .01); F_.add(tube([(-1, -1, 0), (0, -1.0, 0), (1, -1, 0)], .15), .02, sub=True); CACHE = pathlib.Path(tempfile.mkdtemp()); save('t', *F_.mesh(), 1500, 300)
    v, f, c, n = read('t'); mid = np.linalg.norm(v, axis=1) < .93; assert 1200 < len(f) <= 1530; assert mid.any() and c[mid, 0].mean() < c[v[:, 1] > .5, 0].mean() - 15, (c[mid, 0].mean(), c[v[:, 1] > .5, 0].mean()); assert ((n * v).sum(1) > 0).mean() > .9; print('ok')
