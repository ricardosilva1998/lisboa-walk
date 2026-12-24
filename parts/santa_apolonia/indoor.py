# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Daylight in the train hall and the entrance hall, painted into the corners of the models. The page lights every room with the whole open sky: flat and without depth (parts/sky/NOTES.md). Here each corner gets what glass roof, open end, doors and lamps really send it, seen by an eye that has got used to the room.
Same idea as parts/santo_antao/light.py. Goal: photos 635 (hall: pale floor, beige roof, bright walls) and 252 (entrance hall: white, lamps on).
All in the station's frame: o out of the front, y from the north corner, z height."""
import math
import numpy as np
F, Y0, Y1, BACK, CROSS, VEST, SEAM = -5.68, 12.95, 37.52, -156., -17.9, -17.1, 25.235; ENTRY = (15.6, 34.9); TRAIN = True      # near.js has two trains: dark under them
def patch(o, a, b, i, j):
    """Face o, o + a, o + b in i x j small pieces: middles, area of one, normal."""
    o, a, b = (np.array(v, float) for v in (o, a, b)); u, v = np.meshgrid((np.arange(i) + .5) / i, (np.arange(j) + .5) / j); c = np.cross(a, b); return o + u.reshape(-1, 1) * a + v.reshape(-1, 1) * b, np.linalg.norm(c) / i / j, c / np.linalg.norm(c)
def shine(P, N, face):
    """Share of the half sky over each corner that the face fills."""
    S, area, n = face; e = np.zeros(len(P))
    for q in S: d = q - P; r = np.linalg.norm(d, axis=1) + 1e-6; e += np.clip((d * N).sum(1) / r, 0, 1) * np.clip(-(d @ n) / r, 0, 1) * area / (math.pi * np.maximum(r * r, area))
    return np.minimum(e, 1)
L, W = CROSS - BACK, Y1 - Y0
GLASS = patch((BACK, SEAM - 5.6, 4.3), (0, 11.2, 0), (L, 0, 0), 3, 34)      # looks down
FLOOR = patch((BACK, Y0, F), (L, 0, 0), (0, W, 0), 34, 4); END = patch((BACK, Y0, F), (0, W, 0), (0, 0, 8.4), 5, 2); ARCHES = patch((CROSS, Y1, F), (0, -W, 0), (0, 0, 4), 5, 1)
o_, w_ = VEST, -.6 - VEST; ye, we = ENTRY[0], ENTRY[1] - ENTRY[0]
LAMPS = patch((o_, ye, F + 5.9), (0, we, 0), (w_, 0, 0), 6, 5); DOORS = patch((-.6, ye + we - 1, F), (0, 2 - we, 0), (0, 0, 4.4), 5, 2); ROOM = patch((o_, ye, F), (w_, 0, 0), (0, we, 0), 5, 6); INNER = patch((VEST, ye + 1, F), (0, we - 2, 0), (0, 0, 4.3), 5, 1)
assert GLASS[2][2] < 0 and LAMPS[2][2] < 0 and FLOOR[2][2] > 0 and END[2][0] > 0 and DOORS[2][0] < 0 and INNER[2][0] > 0 and ARCHES[2][0] < 0, (GLASS[2], END[2], DOORS[2], INNER[2], ARCHES[2])
def factor(P, N):
    """What the colour at P (n, 3) with normal N is multiplied by, (n, 3). Outside the rooms 1."""
    o, y, z = P.T; hall = (o > BACK - .3) & (o <= CROSS + .02) & (y > Y0 - .4) & (y < Y1 + .4) & (z < 5.3); room = (o > CROSS + .02) & (o < -.35) & (y > ye - .6) & (y < ye + we + .6) & (z < F + 6.1); out = np.ones((len(P), 3)); sky = .55 + .45 * (N[:, 2] + 1) / 2
    for k, sides, colour in ((hall, ((GLASS, 1.), (FLOOR, .19), (END, .9), (ARCHES, .12)), (1., .985, .955)), (room, ((LAMPS, .62), (DOORS, .75), (ROOM, .34), (INNER, .30)), (1., .97, .92))):
        if not k.any(): continue
        p, n = P[k], N[k]; e = .10 + sum(shine(p, n, s) * w for s, w in sides); f = np.minimum(1 - np.exp(-2.6 * e), 1) / sky[k]
        if colour[2] > .93: t = np.clip((o[k] - BACK) / 12, 0, 1); f = f * t + (1 - t)      # towards the open end the daylight takes over
        if TRAIN and colour[2] > .93: f = np.where((o[k] < -30.3) & ((o[k] > -126.) & (y[k] > 27.6) & (y[k] < 31.1) | (y[k] > 18.8) & (y[k] < 22.6)) & (z[k] < F - .3), f * .4, f)      # under the standing train (TRAIN in near.js)
        out[k] = np.minimum(f, 1)[:, None] * colour
    out[(o > -300.1) & (o < BACK - .01) & (np.abs(z - F) < .02)] *= .62      # platforms under their roofs
    return out
def porch(q):
    """Pavement behind the columns of the Museu Militar, q (n, 2) in project metres: 3.5 m deep, 6 m high, open to the south-east. The sky fades towards the wall."""
    a, n = np.array((1269.53, -484.99)), np.array((.545, -.8385)); out, along = (q - a) @ n, (q - a) @ np.array((-.8385, -.545)); s = np.clip((out + .3) / 4.8, 0, 1); end = np.clip(np.minimum(along - 25.5, 61. - along) / 2.5 + 1, 0, 1); f = np.where(out > -.6, .52 + .48 * s * s * (3 - 2 * s), 1.); return 1 - (1 - f) * end
def passage(q):
    """Floor of the vaulted east gate of the museum: .85 at both ends, .42 in the middle, as the walls there (under_porch and gate in parts/museu_militar/museum.py)."""
    a, b = np.array((1255.4, -462.1)), np.array((1247.37, -467.08)); d = b - a; n = np.linalg.norm(d); d /= n; t = (q - a) @ d / n; w = np.abs((q - a) @ np.array((-d[1], d[0]))); return np.where((t > -.02) & (t < 1.02) & (w < 1.8), .42 + .43 * np.clip(np.abs(2 * t - 1), 0, 1) ** 2, 1.)
def split(T, *more, longest=2.5):
    """Cuts triangles until no edge is longer: an edge is halved for both its neighbours alike, so no gaps. more: values at the corners, (n, 3, k)."""
    A = [np.asarray(T, float), *(np.asarray(m, float) for m in more)]; done = [[] for _ in A]
    for _ in range(12):
        e = np.linalg.norm(A[0] - np.roll(A[0], -1, 1), axis=2) > longest; n = e.sum(1); [d.append(a[n == 0]) for d, a in zip(done, A)]; new = [[] for _ in A]
        for s in range(3):      # turn every triangle so that its first cut edge is known
            for want, pieces in (((1, 0, 0), ((0, 3, 2), (3, 1, 2))), ((1, 1, 0), ((3, 1, 4), (0, 3, 4), (0, 4, 2)))):
                k = (np.roll(e, -s, 1) == np.array(want, bool)).all(1)
                for a, l in zip(A, new): q = np.roll(a[k], -s, 1); q = np.concatenate([q, (q + np.roll(q, -1, 1)) / 2], 1); l.extend(q[:, p] for p in pieces)
        k = n == 3
        for a, l in zip(A, new): q = np.concatenate([a[k], (a[k] + np.roll(a[k], -1, 1)) / 2], 1); l.extend(q[:, p] for p in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)))
        A = [np.concatenate(l) for l in new]
        if not len(A[0]): break
    return [np.concatenate(d + [a]) for d, a in zip(done, A)]
def bake(m, frame, skip=('sky', 'lamp', 'glass'), longest=2.5):
    """Paints a kit.Model. frame(points) and frame(normals, True): project metres -> station's frame."""
    for mat, l in m.p.items():
        if mat in skip: continue
        for i, (T, N, uv, C) in enumerate(l):
            o = frame(np.asarray(T, float).reshape(-1, 3)).reshape(-1, 3, 3).mean(1); k = (o[:, 0] > BACK - 5) & (o[:, 0] < -.3); shape = np.asarray(T).shape
            if not k.any(): continue
            C = np.broadcast_to(C, shape); uv = np.asarray(uv, float).reshape(-1, 3, 2); N = np.broadcast_to(N, shape); a = split(T[k], N[k], uv[k], C[k], longest=longest); f = factor(frame(a[0].reshape(-1, 3)), frame(a[1].reshape(-1, 3), True)).reshape(-1, 3, 3); a[3] = a[3] * f; l[i] = tuple(np.concatenate([q[~k], r]) for q, r in zip((T, N, uv, C), a))
if __name__ == '__main__':
    q = np.array([(1234.4, -511.4), (1235.95, -508.9 - .4), (1240, -521.)]); assert (np.diff(porch(q)[[1, 0, 2]]) > 0).all() and porch(q)[2] == 1, porch(q)
    t = np.array([[[0, 0, 0], [9, 0, 0], [0, 7, 0]], [[9, 0, 0], [9, 7, 0], [0, 7, 0]]], float); s, = split(t); assert np.linalg.norm(s - np.roll(s, -1, 1), axis=2).max() <= 2.5; assert abs(np.linalg.norm(np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0]), axis=1).sum() / 2 - 63) < 1e-9 and (np.cross(s[:, 1] - s[:, 0], s[:, 2] - s[:, 0])[:, 2] > 0).all()
    mid = (BACK + CROSS) / 2
    for name, p, n in (('hall floor middle', (mid, SEAM, F), (0, 0, 1)), ('floor by the wall', (mid, Y0 + .3, F), (0, 0, 1)), ('wall low', (mid, Y0, F + 1), (0, 1, 0)), ('wall high', (mid, Y0, F + 7), (0, 1, 0)), ('roof underside', (mid, Y0 + 4, 3.2), (0, .2, -.98)), ('track bed', (mid, 20.3, F - .65), (0, 0, 1)), ('open end', (BACK + 1, SEAM, F), (0, 0, 1)), ('entrance floor', (-9, 25, F), (0, 0, 1)), ('entrance corner', (-16.8, 15.9, F), (0, 0, 1)), ('entrance wall', (-9, 15.6, F + 2), (0, 1, 0)), ('coffer', (-9, 25, F + 5.5), (0, 0, -1)), ('outside', (5, 25, F), (0, 0, 1))): print(f'{name:20}', factor(np.array([p], float), np.array([n], float))[0].round(2))
