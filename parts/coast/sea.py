# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sea for the Blender pictures: surface with swell and breakers (cache/sea.npz) and its colour with foam (cache/sea.png). The browser has parts/river/water.js for this.   ./run.sh sea.py"""
import numpy as np, shapely
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur
import land, rock
from land import HERE
LEVEL = .3      # metres above the sea level of the map: z -10, as the river
STEP = .5; X0, X1, Y0, Y1 = -22500., -21250., 5450., 6150.
if __name__ == '__main__':
    x, y = np.meshgrid(np.arange(X0, X1, STEP), np.arange(Y0, Y1, STEP)); p = np.c_[x.ravel(), y.ravel()]; q = p - (X0, Y0); shape = x.shape
    near = shapely.contains_xy(land.SHORE.union(land.beach).buffer(3), *p.T); bed = np.full(len(p), -9.); bed[near] = land.sand(*p[near].T); dry = (near & (bed > LEVEL) | shapely.contains_xy(land.SHORE.difference(land.beach), *p.T)).reshape(shape)
    stone = shapely.contains_xy(shapely.union_all([land.bare, land.ZONES['riprap'], land.mole]), *p.T).reshape(shape); d = edt(~(dry | stone)) * STEP; ds = edt(~stone) * STEP; db = edt(~dry) * STEP
    n = lambda s, seed, k=3: rock.noise(q, s, seed, k).reshape(shape); long, fine, lace = n(60, 1), n(4, 2, 4), n(1.3, 3, 3)
    z = np.zeros(shape); foam = np.zeros(shape); open_ = np.clip(n(150, 7) * 1.4 + .75, 0, 1)      # surf is not equally strong everywhere
    for at, high, tail in ((9, .38, 7), (24, .62, 9), (43, .45, 5)):
        c = db + long * 5 + fine * .7; u = c - at; z += high * open_ * np.where(u > 0, np.exp(-(u / 2.6) ** 2), np.exp(-(u / 1.0) ** 2)); broke = np.clip(n(35, at) * 1.5 + .55, 0, 1) * open_
        foam += broke * np.where((u < .8) & (u > -tail), np.exp(np.minimum(u, 0) / tail * 2.2) * np.clip(.75 + lace * 1.1 + u / tail, 0, 1), 0)
    foam += np.clip(1 - db / 1.5, 0, 1) * np.clip(.55 + lace * 1.2 + fine * .4, 0, 1) * .8      # the last thin wave on the sand
    foam += np.clip(1.15 - ds / (3.5 + 2.5 * fine), 0, 1) * np.clip(.55 + lace * 1.3, 0, 1)      # white water round the rocks
    z += .16 * np.sin((y * .9 + x * .35 + long * 9) / 4.6) * np.clip(d / 25, .1, 1) + .05 * n(3, 11, 2); foam = np.clip(blur(foam, .6), 0, 1); z += foam * .06
    deep = np.clip(d / 70, 0, 1)[..., None] ** .6; col = np.array([.11, .25, .24]) * (1 - deep) + np.array([.030, .125, .165]) * deep; col = col * (1 + .1 * long[..., None]); sandy = np.exp(-db / 3.5)[..., None]; col = col * (1 - .55 * sandy) + np.array([.30, .27, .17]) * .55 * sandy
    f = foam[..., None]; rgb = (col * (1 - f) + .82 * f).clip(0, 1) ** (1 / 2.2); Image.fromarray((np.concatenate([rgb, f], -1)[::-1] * 255).astype('u1')).save(HERE / 'cache/sea.png')
    k = 3; np.savez_compressed(HERE / 'cache/sea.npz', x=x[::k, ::k].astype('f4'), y=y[::k, ::k].astype('f4'), z=(blur(z, .8)[::k, ::k] - 10).astype('f4'), box=[X0, X1, Y0, Y1]); print('sea', shape, 'foam covers', foam[(d > 0)].mean().round(3))

    # the same for the test page in the browser: cache/sea.glb (parts/river/water.js ends at x -17200 and takes over later)
    import sys; sys.path.append(str(land.ROOT / 'parts/alcantara')); import glb; glb.TEX = HERE / 'cache'; Image.open(HERE / 'cache/sea.png').convert('RGB').resize((1250, 700)).save(HERE / 'cache/sea_b.webp', quality=86)
    j = 6; X, Y, Z = (a[::j, ::j] for a in (x, y, blur(z, .8) - 10)); V = np.stack([X, Y, Z], -1); W = np.stack([(X - X0) / (X1 - X0), 1 - (Y - Y0) / (Y1 - Y0)], -1); f = lambda q: np.concatenate([np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:]], 2).reshape(-1, 3, q.shape[-1]), np.stack([q[:-1, :-1], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 3, q.shape[-1])]); T, U = f(V), f(W)
    wet = ~shapely.contains_xy(land.SHORE.difference(land.beach).buffer(-6), *T.mean(1)[:, :2].T); G = glb.Glb(); G.mesh('sea', T[wet], np.ones_like(T[wet]), G.material('coast_sea', .16, 'sea'), U[wet], smooth=.9)
    # open sea out to 38 km south of the coast, its rim stands up to the horizon as in parts/river/water-rim.js: without it the underside of the sky shows there as a grey band
    c = np.array([-21850., 5850]); t = np.radians(np.linspace(178, 362, 47)); rim = c + 38000 * np.c_[np.cos(t), np.sin(t)]; q = lambda C: np.array([[[*C[i], -10.05] for i in t_] for t_ in ((0, 1, 2), (0, 2, 3))]); inner = c + np.array([[-6000., -390], [6000, -390]]); arc = np.vstack([inner[0], rim, inner[1]])
    fan = np.array([[[*(c + (0, -390)), -10.05], [*a, -10.05], [*b, -10.05]] for a, b in zip(arc, arc[1:])]); up = np.concatenate([[[[*a, -10.05], [*b, 95.]  , [*b, -10.05]], [[*a, -10.05], [*a, 95.], [*b, 95.]]] for a, b in zip(rim, rim[1:])]); S = np.array([[-6000., -390], [-640, -390], [-640, 300], [-6000, 300]]) + c
    T = np.concatenate([fan, q(S), up]); G.mesh('ocean', T, np.ones_like(T) * (.030, .125, .165), G.material('coast_ocean', .16))
    # land behind the plain houses up to the horizon, or the underside of the sky shows there too. Coast by hand from Guincho to Carcavelos, hills by noise; shortcut: goes when the simple city covers the strip
    far_ = shapely.Polygon([(-29000, 16000), (-28500, 9000), (-27500, 5600), (-24500, 5150), (-23050, 6100), (-20650, 5500), (-19000, 5000), (-16800, 3900), (9000, 2500), (16000, 20000), (0, 38000), (-40000, 38000)]); shapely.prepare(far_); a = np.radians(np.linspace(-30, 210, 61)); R = np.geomspace(700, 34000, 15); c = np.array([-21850., 6300.])
    P = c + R[:, None, None] * np.stack([np.cos(a), np.sin(a)], -1)[None]; q = P.reshape(-1, 2); b0 = (land.X0 - 780, land.Y0 + 170), (land.X1 + 330, land.Y1 + 630); inner = np.clip(q, *b0); off = np.hypot(*(q - inner).T); shore = shapely.distance(far_.boundary, shapely.points(q)); hill = np.minimum(land.H(*inner.T) - 2. + (rock.noise(q, 2600., 5) * .5 + .55) * np.minimum(off / 60, 95) + off / 400, shore * .16 - 8)
    haze = 1 - np.exp(-off / 5200)[:, None]; col = (np.array([.062, .073, .030]) * (1 + .5 * rock.noise(q, 420., 9)[:, None])) * (1 - haze) + np.array([.25, .33, .42]) * haze; V = np.c_[q, hill].reshape(*P.shape[:2], 3); K = col.reshape(V.shape); T, C = f(V)[:, ::-1], f(K)[:, ::-1]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 2]; T[n < 0], C[n < 0] = T[n < 0][:, ::-1], C[n < 0][:, ::-1]
    m = T.mean(1); ok = shapely.contains_xy(far_, *m[:, :2].T) & ((m[:, 0] < b0[0][0]) | (m[:, 0] > b0[1][0]) | (m[:, 1] > b0[1][1])); G.mesh('land', T[ok], C[ok], G.material('coast_ground_far', .97), smooth=.9); G.save(HERE / 'sea.glb')
