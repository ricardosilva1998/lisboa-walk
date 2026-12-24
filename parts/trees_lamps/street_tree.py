# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Young street tree of the kit: round thin trunk, narrow loose crown of small leaves. Plain numpy, no Blender.

    import street_tree as ST
    for mat, T, UV, C, N in ST.tree(x, y, ground_z, height, crown_radius, seed=i, far=False):
        ...  # T (n,3,3) metres, z up; UV (n,3,2) with v = 0 at the bottom of the picture, or None; C (n,3) linear colour; N (n,3,3) normals
mat is 'bark' (colour only, give it your plain material) or 'leaves' (picture ST.LEAF, alpha cut at .42, two-sided, the word
'leaves' in the material's name so that the page lights it as foliage). Near: at most 300 triangles; far: 12, colour only.
Check: uv run -q --with numpy python parts/trees_lamps/street_tree.py"""
import math, pathlib
import numpy as np

LEAF = pathlib.Path(__file__).resolve().parents[1] / 'props/tex/trees_nettle_leaf.webp'      # four sprigs of small grey leaves, tinted by C
BARK, GREEN, YELLOW = (.13, .11, .085), (.20, .31, .075), (.42, .40, .085)
CARDS = 108


def prism(a, b, ra, rb, sides):
    a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
    ring = [math.cos(t) * u + math.sin(t) * v for t in np.arange(sides) * math.tau / sides]; T, N = [], []
    for i in range(sides):
        p, q = ring[i], ring[(i + 1) % sides]
        T += [[a + ra * p, a + ra * q, b + rb * q], [a + ra * p, b + rb * q, b + rb * p]]; N += [[p, q, q], [p, q, p]]
    return T, N


def flat_normals(T):
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]
    return np.repeat(n[:, None], 3, 1)


def tree(x, y, z, h, r, seed=0, far=False, thick=1.):
    R = np.random.default_rng([seed, int(abs(x * 10)), int(abs(y * 10))]); o = np.array((x, y, z), float)
    tint = np.array(GREEN if R.random() < .72 else YELLOW) * R.uniform(.85, 1.12)
    foot = min(2.3, h * .42); centre = o + (0, 0, (foot + h) / 2); half = (h - foot) / 2
    if far:
        ring = [centre + (r * math.cos(t), r * math.sin(t), 0) for t in np.arange(4) * math.pi / 2]; top, low = centre + (0, 0, half), centre - (0, 0, half)
        crown = np.array([t for i in range(4) for t in ([ring[i], ring[(i + 1) % 4], top], [ring[(i + 1) % 4], ring[i], low])])
        trunk = np.array([t for d in ((.07 * thick, 0, 0), (0, .07 * thick, 0)) for t in ([o - d, o + d, o + d + (0, 0, foot + .3)], [o - d, o + d + (0, 0, foot + .3), o - d + (0, 0, foot + .3)])])
        T = np.concatenate([crown, trunk]); C = np.array([tint * .55] * 8 + [BARK] * 4)      # .55: what the leaf picture's holes and grey do to the colour from afar
        return [('bark', T, None, C, flat_normals(T))]
    lean = np.array((*R.normal(0, .07, 2), 0)); mid, fork, top = o + lean * .5 + (0, 0, foot * .55), o + lean + (0, 0, foot + .2), o + lean * 1.6 + (0, 0, h - .4)
    wood = [prism(o - (0, 0, .1), mid, .068 * thick, .056 * thick, 6), prism(mid, fork, .056 * thick, .046 * thick, 6), prism(fork, top, .046 * thick, .012, 4)]
    for i in range(6):
        a = i * 2.4 + R.uniform(0, .8); s = fork + (top - fork) * (.08 + .11 * i)
        wood.append(prism(s, s + (.8 * r * math.cos(a), .8 * r * math.sin(a), r * R.uniform(.45, .9)), .022, .006, 3))
    T = np.array([t for w, _ in wood for t in w]); N = np.array([n for _, w in wood for n in w])
    leaves, uvs, cols, nors = [], [], [], []
    for i in range(CARDS):      # evenly up the crown, more out than in: the sky shows through
        t = (i + R.random()) / CARDS; a = i * 2.39996 + R.uniform(-.4, .4); wide = r * math.sin(math.pi * (.14 + .80 * t)) ** .7; q = wide * math.sqrt(R.uniform(.12, 1.0))
        c = o + lean + (q * math.cos(a), q * math.sin(a), foot + (h - foot) * t); w = R.uniform(.40, .60)
        d = np.array((math.cos(a + 1.57 + R.normal(0, .7)), math.sin(a + 1.57 + R.normal(0, .7)), R.uniform(-.35, .35))); d /= np.linalg.norm(d)
        up = np.array((math.cos(a) * R.uniform(-.3, .9), math.sin(a) * R.uniform(-.3, .9), R.uniform(.35, 1.0))); up -= d * (up @ d); up /= np.linalg.norm(up)
        quad = [c - (d + up) * w / 2, c + (d - up) * w / 2, c + (d + up) * w / 2, c - (d - up) * w / 2]
        u0, v0 = .5 * R.integers(2), .0625 + .46875 * R.integers(2); uv = [(u0, v0), (u0 + .5, v0), (u0 + .5, v0 + .46875), (u0, v0 + .46875)]
        out = c - centre; out[2] *= .7; out /= np.linalg.norm(out) + 1e-9; n = out + (0, 0, .5); n /= np.linalg.norm(n)      # normals of the whole crown, not of the card: no grey patches
        shade = tint * (.68 + .42 * q / max(wide, .1)) * R.uniform(.85, 1.12)
        for ix in ((0, 1, 2), (0, 2, 3)):
            leaves.append([quad[j] for j in ix]); uvs.append([uv[j] for j in ix]); cols.append(shade); nors.append([n] * 3)
    return [('bark', T, None, np.tile(BARK, (len(T), 1)), N), ('leaves', np.array(leaves), np.array(uvs), np.array(cols), np.array(nors))]


if __name__ == '__main__':
    near, far = tree(10, 20, 3, 5.5, 1.2), tree(10, 20, 3, 5.5, 1.2, far=True)
    n, f = sum(len(p[1]) for p in near), sum(len(p[1]) for p in far)
    assert n <= 300 and f == 12, (n, f)
    for parts in (near, far):
        for _, T, UV, C, N in parts:
            assert len(T) == len(C) == len(N) and (UV is None or (len(UV) == len(T) and UV.min() >= 0 and UV.max() <= 1))
            assert T[..., 2].min() > 2.85 and T[..., 2].max() < 3 + 5.5 + .6 and np.abs(T[..., 0] - 10).max() < 2.2
    assert np.allclose(tree(10, 20, 3, 5.5, 1.2)[1][1], near[1][1]), 'same place, same tree'
    assert LEAF.exists(), LEAF
    print('OK', n, 'near,', f, 'far')
