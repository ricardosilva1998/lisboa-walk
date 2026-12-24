# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Curves of the MAAT read from the laser (roof edge, quay line) and the cameras of the photos that show it, solved together. Adds to cams.json, writes curves.json.
uv run -q --with numpy --with scipy python parts/maat/lip.py"""
import sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cams, scan
GR, SF = scan.grids()
def at(grid, u, v):
    """Bilinear height at u, v."""
    i, j = np.clip((np.asarray(u, float) + 60) * 2, 0, grid.shape[1] - 1.001), np.clip((np.asarray(v, float) + 50) * 2, 0, grid.shape[0] - 1.001); a, b = i.astype(int), j.astype(int); p, q = i - a, j - b
    return (grid[b, a] * (1 - p) + grid[b, a + 1] * p) * (1 - q) + (grid[b + 1, a] * (1 - p) + grid[b + 1, a + 1] * p) * q
def dense(p, step=1.):
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p[:, :2], axis=0), axis=1))]; t = np.linspace(0, s[-1], int(s[-1] / step) + 1); return np.stack([np.interp(t, s, p[:, i]) for i in range(p.shape[1])], -1)
def smooth(a, w): k = np.hanning(2 * w + 3)[1:-1]; k /= k.sum(); q = np.pad(a, ((w, w), (0, 0)), mode='reflect', reflect_type='odd'); return np.stack([np.convolve(q[:, i], k, 'valid') for i in range(a.shape[1])], -1)
ROUGH = [(76, -8), (85, -4), (100, 1), (118, 4.5), (132, 6), (145, 6), (165, 6), (176, 6), (184, 9), (190, 13), (196, 18), (203, 23), (212, 28), (222, 33), (235, 35.5), (248, 37)]
def edge():
    """Roof edge on the river side, first guess: halfway between ground and roof in the 2 m cells; the height one cell in. bundle() then moves it by what the photos say."""
    p = smooth(dense(ROUGH), 6); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], -1); t = np.arange(-6, 6.01, .1); out = []
    for q, m in zip(p, n):
        z = at(SF, q[0] + m[0] * t, q[1] + m[1] * t); low, top = z[t > 4].mean(), z[t < -4].mean(); c = t[np.nonzero(z < (low + top) / 2)[0][0]] if top > low + .3 else 0.; out.append((*(q + m * c), float(at(SF, *(q + m * (c - 2.5))))))
    return smooth(np.array(out), 6)
def level(z, u0, u1):
    """Where the ground comes up from the river to height z."""
    out = []
    for u in np.arange(u0, u1, 2.):
        v = np.arange(-50, 60, .1); h = at(GR, u, v); out.append((u, v[int(np.argmax(h > z))], z))
    return smooth(np.array(out), 6)
LIP, QUAY = edge(), level(-6.8, -40, 256)
def far(x, y, z=0): return (*scan.local(x, y), z)
PADRAO, AJUDA = far(-6172.5, -340.5), far(-5032, 927)     # Ajuda palace only within 50 m
H = -10.3                                                                   # sea level: the horizon
END = (251, 36.5, -6.2)                                                      # where the roof's edge runs into the ground in the east
SEEN = {                                                                    # photo: size, picks on the lip, rows of the horizon (x, y), landmark bearings (point, x), known points, picks on the quay's top line
 '084': (1920, 1440, [(0, 340), (180, 377), (400, 415), (600, 452), (800, 483), (1000, 500), (1200, 517), (1300, 536), (1350, 555), (1371, 575)], [(1600, 788), (1900, 786)], [], [], []),
 '092': (1920, 1440, [(1920, 787), (1700, 752), (1500, 720), (1300, 693), (1100, 667), (900, 648), (700, 638), (600, 641), (500, 652), (440, 668), (428, 683)], [(20, 903), (180, 903)], [(PADRAO, 394)], [], []),
 '062': (1920, 1027, [(1700, 571), (1600, 547), (1500, 521), (1400, 490), (1300, 457), (1200, 432), (1100, 416), (1000, 411), (900, 413), (800, 422), (740, 432), (721, 447)], [(20, 680), (400, 681)], [(PADRAO, 767)], [], []),
 '020': (1920, 1280, [(300, 740), (500, 722), (700, 700), (900, 676), (1100, 652), (1300, 635), (1500, 627), (1570, 631), (1597, 645)], [], [], [(END, (1820, 827))], [(200, 845), (800, 846), (1300, 847), (1800, 848)]),
 '028': (1920, 777, [(100, 375), (300, 358), (500, 338), (700, 312), (850, 298), (950, 295), (1050, 298), (1200, 316), (1350, 343), (1500, 372), (1650, 402), (1800, 428)], [], [(AJUDA, 1072), ((72.5, 36, 0), 217)], [(END, (1845, 432))], [(150, 424), (480, 428), (960, 432), (1440, 434)]),
}
START = {'084': ((110, -8, -5), 30, (.4, 1331)), '092': ((250, 25, -5), 175, (.4, 1691)), '062': ((255, 30, -5), 187, (.4, None)), '020': ((-15, -148, -6), 46, (1.5, 4417)), '028': ((230, -140, -5), 110, (2, 1746))}
def miss(P, lip):
    """Signed distance in pixels from each pick to the drawn curve."""
    a, b = P[:-1], P[1:]; d = b - a; r = []
    for p in lip: t = np.clip(((p - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1); e = p - a - d * t[:, None]; k = int(np.argmin((e * e).sum(1))); l = max(np.linalg.norm(d[k]), 1e-9); r += [(e[k, 0] * -d[k, 1] + e[k, 1] * d[k, 0]) / l, (e[k] @ d[k]) / l]
    return r
def one(q, c, C):
    w, h, lip, hor, marks, known, quay = SEEN[q]; r = miss(cams.project(c, w, h, C), lip) + ([a / 2 for a in miss(cams.project(c, w, h, QUAY), quay)] if quay else []); s, dn, f = cams.axes(c)
    for x, y in hor: ray = f + s * (x - w / 2) / c[6] + dn * (y - h / 2) / c[6]; r.append(c[6] * ray[2] / np.linalg.norm(ray))
    for m, x in marks: r.append((cams.project(c, w, h, np.array([m[0], m[1], c[2]]))[0] - x) / (30 if m is AJUDA else 2))
    for m, p in known: r += list((cams.project(c, w, h, np.array(m)) - p) / 2)
    return np.array(r)
def prior(q, c): z, (sz, f) = START[q][0][2], START[q][2]; return np.array([(c[2] - z) / sz, c[5] / 1.5, (c[6] / f - 1) / .01 if f else 0])
def fit(q):
    from scipy.optimize import least_squares
    (u, v, z), head, _ = START[q]; C = dense(LIP, 1); best = None
    for du in (-20, 0, 20):
        for dv in ((-30, 0, 30) if v < -50 else (-6, 0, 6)):
            for f in ((START[q][2][1],) if START[q][2][1] else (1330, 1800, 2700, 3500)):
                s = least_squares(lambda c: np.r_[np.arcsinh(one(q, c, C) / 8), prior(q, c), *[(cams.project(c, *SEEN[q][:2], np.array(m)) - p) / 20 for m, p in SEEN[q][5]]], (u + du, v + dv, z, head, 0, 0, f), x_scale=(5, 5, .3, 3, 3, 1, 200), max_nfev=60)
                if best is None or s.cost < best.cost: best = s
    return best.x
def bundle(cs):
    """All cameras and the lip together: 24 stations along the lip, each free to move out and up a little, smoothly."""
    from scipy.optimize import least_squares
    K = LIP[np.linspace(0, len(LIP) - 1, 24).astype(int)]; d = np.gradient(K[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([d[:, 1], -d[:, 0]], -1); k = list(cs)
    def lip(m): m = m.reshape(2, -1); return np.c_[K[:, :2] + n * m[0][:, None], K[:, 2] + m[1]]
    def cost(x):
        m = x[7 * len(k):]; C = dense(smooth(dense(lip(m), 2), 3), 1); g = m.reshape(2, -1)
        return np.r_[np.concatenate([np.r_[np.arcsinh(one(q, c, C) / 2), prior(q, c)] for q, c in zip(k, x.reshape(-1)[:7 * len(k)].reshape(-1, 7))]), g[0] / .7, g[1] / 1.5, np.diff(g[0], 2) / .3, np.diff(g[1], 2) / .3]
    s = least_squares(cost, np.r_[np.concatenate([cs[q] for q in k]), np.zeros(48)], x_scale=np.r_[np.tile((5, 5, .3, 3, 3, 1, 200), len(k)), np.ones(48)], max_nfev=60); C = dense(smooth(dense(lip(s.x[7 * len(k):]), 2), 3), 1); out = {}
    for q, c in zip(k, s.x[:7 * len(k)].reshape(-1, 7)): print(q, 'camera', np.round(c, 2), 'px', np.round(one(q, c, C), 1)); out[q] = dict(w=SEEN[q][0], h=SEEN[q][1], cam=[round(float(t), 4) for t in c])
    print('moved out', np.round(s.x[-48:-24], 1), 'up', np.round(s.x[-24:], 1)); return out, C
if __name__ == '__main__':
    import json
    from concurrent.futures import ProcessPoolExecutor as X
    with X(5) as x: cs = dict(zip(SEEN, x.map(fit, SEEN)))
    for q, c in cs.items(): print(q, 'alone', np.round(c, 1), 'px', round(float(np.abs(one(q, c, dense(LIP, 1))).mean()), 1))
    out, C = bundle(cs); cams.keep(out); (cams.HERE / 'curves.json').write_text(json.dumps(dict(lip=np.round(C, 2).tolist(), quay=np.round(QUAY, 2).tolist()))); print('lip', np.round(C[::8], 1).tolist())
