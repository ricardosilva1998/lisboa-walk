# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Kit: broken shore rock and rock banks, for any outline on the coast.      ./run.sh rock.py   (self-check)
    T, C, UV = rock.shelf(outline, high=1.9, seed=1)            # low rock platform in the surf: tilted beds, cracks, pools, weed below the high water line
    T, C, UV = rock.boulder(seed); rock.bank(outline, height, size) -> places [x, y, z, turn, size]
Heights are metres above the sea; subtract 10.3 for the project's z (done here). Colours are linear and lie on the picture tex/rock."""
import numpy as np, shapely
ASL = 10.3; UP = np.array([.44, .37, .27]); WET = np.array([.10, .088, .068]); WEED = np.array([.15, .21, .03])
def noise(p, s, seed, octaves=3):      # value noise at points, about -1 to 1
    out = 0.
    for o in range(octaves):
        q = p / (s / 2 ** o); i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); h = lambda a, b: ((np.sin((i[:, 0] + a) * 127.1 + (i[:, 1] + b) * 311.7 + seed * 17.3 + o * 51.) * 43758.5453) % 1) * 2 - 1; out = out + ((h(0, 0) * (1 - f[:, 0]) + h(1, 0) * f[:, 0]) * (1 - f[:, 1]) + (h(0, 1) * (1 - f[:, 0]) + h(1, 1) * f[:, 0]) * f[:, 1]) / 2 ** o
    return out / 1.5
def blocks(p, size, seed):      # which block a point lies in, and how far from its crack
    i = np.floor(p / size).astype(int); best = np.full((len(p), 2), 1e9); who = np.zeros((len(p), 2))
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            c = i + (a, b); r = [((np.sin(c[:, 0] * 127.1 + c[:, 1] * 311.7 + seed + k * 74.7) * 43758.5453) % 1) for k in range(3)]; d = np.hypot(*(p - (c + np.stack(r[:2], 1)) * size).T); m = d < best[:, 0]; best[m, 1] = best[m, 0]; best[m, 0] = d[m]; who[m, 0] = r[2][m]; n = ~m & (d < best[:, 1]); best[n, 1] = d[n]
    return who[:, 0], best[:, 1] - best[:, 0]
def height(p, edge, high, seed, dip=.09, bed=.42, foot=-1.6):
    """metres above the sea at points p, edge metres inside the outline"""
    a = np.random.default_rng(seed).uniform(0, 6.28); u = p @ (np.cos(a), np.sin(a)); w = np.stack([noise(p, 9., seed + 1), noise(p, 9., seed + 2)], 1); k, crack = blocks(p + w * 1.3, 3.4, seed); k2, crack2 = blocks(p + w, 1.1, seed + 5)
    h = foot + (high - foot) * (1 - np.exp(-np.maximum(edge, 0) / 5.5)) + noise(p, 16., seed + 3) * .75 + (k - .5) * .75 + (k2 - .5) * .2
    s = (h + dip * u) / bed; f = s - np.floor(s); h = (np.floor(s) + np.clip((f - .72) / .28, 0, 1) ** 1.5) * bed * .62 + h * .38 - dip * u * .62      # beds: level steps on a tilted stack
    return h - .55 * np.exp(-(crack / .16) ** 2) - .16 * np.exp(-(crack2 / .07) ** 2) + noise(p, .8, seed + 4) * .07
def shelf(poly, high=1.9, seed=1, step=.4, inner=None, tile=3.6, foot=None, least=None, sink=None, under=1.5):
    """least(x, y): the rock never lies lower than this, for the line where sand ends. foot(x, y): metres above the sea where the rock ends, for a rim that runs out in sand. inner: shapely line or area where the rock stays high (it joins a wall there). sink(x, y): sand surface in metres above the sea, nan where there is none: the outer `under` metres of the rock stay below it (below the water where there is no sand) and it comes up from there as low ledges."""
    x0, y0, x1, y1 = poly.bounds; nx, ny = int((x1 - x0) / step) + 2, int((y1 - y0) / step) + 2; X, Y = np.meshgrid(x0 + np.arange(nx) * step, y0 + np.arange(ny) * step); r = np.random.default_rng(seed); p = np.stack([X, Y], -1).reshape(-1, 2) + r.uniform(-.12, .12, (nx * ny, 2)); q = shapely.points(p)
    rim = poly.boundary.difference(inner.buffer(2.)) if inner is not None else poly.boundary; edge = shapely.distance(rim, q) * np.where(shapely.contains_xy(poly, *p.T), 1, -1); o = np.array([x0, y0]); edge = edge + noise(p - o, 5., seed + 21) * 1.1 * (edge > 0); z = height(p - o, edge, high, seed, foot=-1.6 if foot is None else foot(*p.T))
    if least is not None: z = np.maximum(z, least(*p.T) + .12 + .22 * np.abs(noise(p - o, 1.7, seed + 23)))
    s = sink(*p.T) if sink is not None else np.full(len(p), np.nan); z = np.minimum(z, np.where(np.isfinite(s), s - .25, -.4 + .45 * under) + .45 * (edge - under))      # no cut edge over the sand, no loose points over the water
    dz = np.nan_to_num(z - s, nan=9.); z = np.where(np.abs(dz) < .7, s + dz * np.abs(dz) / .7, z) - .12 * np.clip((1.2 - dz) / .5, 0, 1) * (dz < 9); c = shade(p - o, z, seed); c = c + (np.array([.62, .54, .40]) - c) * (.7 * np.clip(1 - np.abs(dz) / .25, 0, 1))[:, None]      # where rock and sand meet it leans flat into it, dusted with sand: no upright cut. What would lie level with the sand lies .12 m under it, or patches with straight edges show
    i = np.arange(nx * ny).reshape(ny, nx); a, b, d, e = (v.ravel() for v in (i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1])); F = np.concatenate([np.c_[a, b, d], np.c_[a, d, e]]); F = F[(edge[F] > -.4).all(1) & (z[F].max(1) > -1.55)]
    T = np.c_[p, z - ASL][F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]; side = np.c_[-n[:, 1], n[:, 0]] / np.maximum(np.hypot(n[:, 0], n[:, 1]), 1e-6)[:, None]; k = (np.round(np.arctan2(side[:, 1], side[:, 0]) / (np.pi / 4)) * np.pi / 4); q = T - (x0, y0, 0)
    up = np.stack([q[..., 0] * np.cos(k)[:, None] + q[..., 1] * np.sin(k)[:, None], q[..., 2] / np.maximum(np.hypot(n[:, 0], n[:, 1]), .55)[:, None]], -1); return T, c[F], np.where((n[:, 2] < .82)[:, None, None], up, q[..., :2]) / tile      # steep faces get the picture upright at its true size along the slope: one scale on all faces
def shade(p, z, seed):
    n = noise(p, 5., seed + 8)[:, None]; dry = np.clip((z - 1.05 + noise(p, 2.5, seed + 9) * .25) / .5, 0, 1)[:, None]; weed = (np.clip((1.2 + noise(p, 3., seed + 12) * .2 - z) / .3, 0, 1) * np.clip((z + .1) / .4, 0, 1) * np.clip(noise(p, 6., seed + 11) * 2.2 + .75, 0, 1))[:, None]
    c = WET + (UP * (1 + .22 * n) - WET) * dry; return np.clip(c + (WEED * (1.1 + .5 * n) - c) * weed, .01, 1)
def boulder(seed):      # a ball cut by planes, as parts/alcantara/build.py rock(), with flatter faces
    r = np.random.default_rng(seed); t = np.pi * (3 - 5 ** .5) * np.arange(28); w = 1 - 2 * (np.arange(28) + .5) / 28; v = np.c_[np.sqrt(1 - w * w) * np.cos(t), np.sqrt(1 - w * w) * np.sin(t), w]
    from scipy.spatial import ConvexHull
    F = ConvexHull(v).simplices; F = np.where((np.linalg.det(v[F]) < 0)[:, None], F[:, ::-1], F); n = r.normal(size=(8, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; k = np.min(r.uniform(.55, .9, 8) / np.maximum(v @ n.T, .05), 1); q = v * np.minimum(k, 1.1)[:, None] * (.62, .5, .42)
    T = q[F]; return T, np.broadcast_to(np.array([.36, .325, .27]) * r.uniform(.8, 1.15), T.shape), (T[..., :2] + T[..., 2:] * .5) / 2.5
def bank(poly, H, every=1.55, size=(1., 2.3), seed=1):
    r = np.random.default_rng(seed); x0, y0, x1, y1 = poly.bounds; g = np.stack(np.meshgrid(np.arange(x0, x1, every), np.arange(y0, y1, every)), -1).reshape(-1, 2); g = g + r.uniform(-.45, .45, g.shape) * every; g = g[shapely.contains_xy(poly, *g.T)]
    return np.c_[g, H(*g.T) + r.uniform(-.1, .25, len(g)), r.uniform(0, 6.28, len(g)), r.uniform(*size, len(g))] if len(g) else np.zeros((0, 5))
if __name__ == '__main__':
    g = shapely.Point(-21940, 5870).buffer(18); T, C, U = shelf(g, 1.9, 3); z = T[..., 2] + ASL; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); assert np.isfinite(T).all() and (n[:, 2] > 0).all() and 1.2 < z.max() < 4 and z.min() < -1, (z.min(), z.max()); assert np.array_equal(T, shelf(g, 1.9, 3)[0]); print('ok:', len(T), 'triangles, highest', z.max().round(2), 'm above the sea; share above high water', (z > 1.5).mean().round(2))
