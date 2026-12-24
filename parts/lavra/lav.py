# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where things stand at Largo da Anunciada and in the Lavra lane, metres of layout.json (x east, y to the theatre's side, z 0 = Rossio's road). Everything else in this folder reads from here.
Outlines: OpenStreetMap (parts/sao_domingos/data/osm.json); heights: laser (parts/sao_domingos/cache/scan.npz -> data/floor.json, made by: uv run -q --with numpy --with scipy python parts/lavra/lav.py, which also checks it)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; sys.path.insert(0, str(HERE.parent / 'sao_domingos')); sys.dont_write_bytecode = True
import place as SD, study as S                               # noqa: E402  sao_domingos: seam, laser
inside, apart = SD.inside, SD.apart; F = HERE / 'data/floor.json'; STEP = .5
# ---------- the edge of the floor = the foot of the walls, clockwise from our seam with Sao Domingos
WEST = [(-50.9, 402.5), (-54.8, 418.3), (-58.9, 433.3), (-61.5, 446.8), (-67., 475.), (-69.9, 478.4), (-73.3, 480.), (-76.1, 480.1), (-86.8, 477.6), (-106.3, 474.2), (-115.9, 471.9), (-118.2, 483.1), (-136.65, 479.15)]
LARGO_N = [(-139.3, 488.6), (-120.2, 492.5), (-120.7, 499.6), (-108.2, 499.5), (-98.9, 499.4), (-86.2, 499.3), (-71.4, 499.2), (-75.2, 511.9), (-80.4, 530.)]
LANE_N = [(-67.2, 530.), (-66.8, 526.8), (-62.9, 494.1), (-42.1, 495.4), (8.1, 493.2), (14.2, 492.9)]
STAIR_W = [(21.4, 499.5), (31.7, 509.3), (42., 519.4), (52.7, 529.6), (68.1, 544.2), (78.6, 543.)]
STAIR_E = [(92.5, 542.4), (92.5, 537.6), (70.3, 537.9), (67.2, 536.1), (55., 524.6), (44.8, 515.), (39.9, 510.5), (34.4, 505.4), (30.8, 502.2), (29.8, 500.1), (29.4, 497.4), (29.9, 495.3), (31.9, 494.3)]
BEND_N = [(41.9, 497.1), (49.6, 499.8), (56.3, 502.5), (67.1, 507.1), (71.5, 509.5), (77.8, 512.9), (97.6, 531.4), (100.4, 534.2)]
BEND_S = [(104., 530.6), (103.3, 527.9), (98.3, 524.7), (94.4, 520.9), (90.3, 517.), (84.4, 511.4), (72.6, 503.2), (61.4, 497.3), (50.5, 493.1), (39., 489.6), (24.7, 487.8), (20.8, 488.2), (9.1, 488.9)]
LANE_S = [(-7.4, 489.6), (-9.5, 489.7), (-26.5, 490.3), (-42., 491.3), (-62.1, 489.5), (-61.1, 482.1), (-60.3, 476.9), (-58.2, 462.6), (-49.4, 426.1), (-42.3, 398.2)]
OUTLINE = WEST + LARGO_N + LANE_N + STAIR_W + STAIR_E + BEND_N + BEND_S + LANE_S
# the way out at the top: from the end of the rails up to Rua Camara Pestana, 13 steps (OSM 238506976) under the stop's roof
D = np.array([.714, .700]); D /= np.hypot(*D); N_ = np.array([-D[1], D[0]]); E0 = np.array([102.2, 532.4]); EXIT_W = 1.35; EXIT_L = 7.6; EXIT_STEPS = (.7, 5.6)      # half width; length; steps from, to
at_exit = lambda s, u: tuple(np.round(E0 + D * s + N_ * u, 3))
EXIT = [at_exit(-.35, EXIT_W), at_exit(EXIT_L, EXIT_W), at_exit(EXIT_L, -EXIT_W), at_exit(-.35, -EXIT_W)]
SEAMS = {'Sao Domingos': [LANE_S[-1], WEST[0]], 'Avenida': [WEST[-1], LARGO_N[0]], 'Rua de Sao Jose': [LARGO_N[-1], LANE_N[0]], 'Travessa da Cruz do Torel': [STAIR_W[-1], STAIR_E[0]], 'steps to Rua Camara Pestana': [STAIR_E[0], STAIR_E[1]], 'upper stop': [EXIT[1], EXIT[2]]}
JOIN = [at_exit(-.35, EXIT_W), at_exit(-.35, -EXIT_W)]          # main floor and exit are one floor here
# ---------- the two tracks (OSM ways 1378960265, 1378960266), foot to top; the slots of the cables
NORTH = [(-62.7, 492.35), (-42.4, 493.75), (-8.8, 492.2), (11.7, 491.35), (16.7, 491.55), (24.3, 491.9), (35.3, 493.35), (39.4, 494.15), (50.9, 497.75), (60.4, 501.6), (69.6, 506.4), (75.9, 510.6), (83., 515.8), (90.4, 522.6), (100.9, 533.)]
SOUTH = [(-62.5, 491.4), (-42.2, 492.8), (-27.1, 492.1), (-8.8, 491.25), (11.8, 490.35), (15.9, 489.9), (27.2, 489.5), (39.2, 491.2), (51.5, 494.6), (63.2, 499.8), (70.1, 503.3), (77.2, 507.8), (85., 514.1), (87.8, 516.7), (93.9, 522.8), (102.5, 531.4)]
def smooth(line, step=.5, r=3.):
    """Even points along a line, its corners rounded over about 2 r metres."""
    p = np.asarray(line, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; s = np.linspace(0, d[-1], round(d[-1] / step) + 1); k = np.linspace(-r, r, 13); w = np.maximum(1 - (k / r) ** 2, 0); w /= w.sum(); t = s[:, None] + k * np.minimum(1, np.minimum(s, d[-1] - s) / r)[:, None]; return np.stack([np.interp(t, d, p[:, i]) @ w for i in (0, 1)], 1)
class Way:
    """Metres along a smooth line and to its left."""
    def __init__(w, p): w.p = np.asarray(p, float); w.d = np.r_[0, np.cumsum(np.hypot(*np.diff(w.p, axis=0).T))]; w.L = w.d[-1]; t = np.gradient(w.p, w.d, axis=0); w.t = t / np.hypot(*t.T)[:, None]
    def at(w, s, u=0.): s = np.asarray(s, float); p = np.stack([np.interp(s, w.d, w.p[:, i]) for i in (0, 1)], -1); t = np.stack([np.interp(s, w.d, w.t[:, i]) for i in (0, 1)], -1); return p + np.stack([-t[..., 1], t[..., 0]], -1) * np.asarray(u, float)[..., None]
    def find(w, x, y):
        """(s, u) of points: nearest place on the line."""
        q = np.stack([np.asarray(x, float).ravel(), np.asarray(y, float).ravel()], 1); i = np.concatenate([np.argmin(((c[:, None] - w.p[None]) ** 2).sum(2), 1) for c in np.array_split(q, max(1, len(q) // 4000))]); r = q - w.p[i]; t = w.t[i]; return (w.d[i] + (r * t).sum(1)).reshape(np.shape(x)), (t[:, 0] * r[:, 1] - t[:, 1] * r[:, 0]).reshape(np.shape(x))
TN, TS = Way(smooth(NORTH)), Way(smooth(SOUTH)); _s = np.linspace(0, 1, 400); LANE = Way(smooth((TN.at(_s * TN.L) + TS.at(_s * TS.L)) / 2)); STAIRS = Way(smooth([(17.6, 492.2), (25.4, 499.), (31.6, 506.), (43.5, 517.2), (54., 527.2), (66.2, 539.), (69.6, 540.6), (84.2, 540.3), (92.5, 540.)], r=1.5))
# ---------- heights
AVENIDA = 7.25                                               # its floor along our line, level (cache/avenida_edge.mjs); ours comes up to it over the last 8 m, the laser has 7.02 to 7.14 there
_D = None
def z(x, y):
    global _D
    if _D is None: q = json.loads(F.read_text()); _D = (q['x0'], q['y0'], np.asarray(q['z'], float))
    x0, y0, a = _D; fx = np.clip((np.asarray(x, float) - x0) / STEP, 0, a.shape[1] - 1.001); fy = np.clip((np.asarray(y, float) - y0) / STEP, 0, a.shape[0] - 1.001); i, j = fx.astype(int), fy.astype(int); u, v = fx - i, fy - j
    h = (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
    p, q = map(np.array, SEAMS['Avenida']); n = (q - p) / np.hypot(*(q - p)); w = np.clip(1 - np.abs((np.asarray(x, float) - p[0]) * n[1] - (np.asarray(y, float) - p[1]) * n[0]) / 8, 0, 1) * (np.asarray(x, float) < -125); w = w * w * (3 - 2 * w); return h + (AVENIDA - h) * w
def z_exit(x, y):
    """The walking slope of the stairs at the upper stop: level, up the steps, level."""
    s = (np.asarray(x, float) - E0[0]) * D[0] + (np.asarray(y, float) - E0[1]) * D[1]; lo, hi = float(z(*E0)), float(EXIT_TOP); t = np.clip((s - EXIT_STEPS[0]) / (EXIT_STEPS[1] - EXIT_STEPS[0]), 0, 1); return lo + (hi - lo) * t
EXIT_TOP = 50.05                                             # laser at (107.5, 537.5)
def _make():
    """A plane fitted at every grid point to the laser near it (Gauss weights, 1.1 m): on a slope of 1 in 4 a plain average would lean at the edges."""
    from scipy.ndimage import gaussian_filter as soft
    G = S.read('ground').astype(float); X, Y = np.meshgrid(np.arange(S.X0, S.X1 + .1, S.STEP), np.arange(S.Y0, S.Y1 + .1, S.STEP)); ring = OUTLINE + OUTLINE[:1]; m = inside(OUTLINE, X, Y); core = (m & (apart(ring, X, Y) > .7)) | (apart([SEAMS['Sao Domingos'][0], SEAMS['Sao Domingos'][1]], X, Y) < 3) & (Y > 392) & (X < -43.5) & (X > -51)
    s = 2.2; x, y = X / 10, (Y - 480) / 10; out = np.zeros(m.shape)
    for turn in range(3):                                    # what stands half a metre off the plane is a wall or a garden behind it: again without
        f = np.where(core, G, 0.); done = np.zeros(m.shape, bool)
        for k in (1, 3, 9):
            A = [soft(core * q, s * k, truncate=4) for q in (1., x, y, x * x, x * y, y * y)]; b = [soft(f * q, s * k, truncate=4) for q in (1., x, y)]
            M = np.stack([np.stack([A[0], A[1], A[2]], -1), np.stack([A[1], A[3], A[4]], -1), np.stack([A[2], A[4], A[5]], -1)], -2); w = A[0]; ok = (w > .06) & ~done; B = np.stack(b, -1)[ok]; T = np.tile(np.eye(3), (ok.sum(), 1, 1)); T[:, 0, 1], T[:, 0, 2] = -x[ok], -y[ok]; U = T.swapaxes(1, 2)      # moments round the point itself
            Q = U @ M[ok] @ T; B = np.einsum('nij,nj->ni', U, B); Q += np.eye(3) * [0, 1, 1] * (2e-3 * w[ok])[:, None, None]; out[ok] = np.linalg.solve(Q, B[..., None])[:, 0, 0]; done |= ok
        if turn < 2: core &= np.abs(G - out) < (1.2, .5)[turn]
    out[~done] = G[~done]
    # our seam: exactly their edge, from there over 3 m into ours
    a, b = map(np.array, SEAMS['Sao Domingos']); d = apart([a, b], X, Y); t = np.clip(1 - d / 3, 0, 1); t = t * t * (3 - 2 * t); e = (b - a) / np.hypot(*(b - a)); q = np.clip((X - a[0]) * e[0] + (Y - a[1]) * e[1], 0, np.hypot(*(b - a))); out += t * (SD.z('low', a[0] + e[0] * q, a[1] + e[1] * q) - np.interp(q, *(lambda k: (k, S.at(out, a[0] + e[0] * k, a[1] + e[1] * k)))(np.linspace(0, np.hypot(*(b - a)), 30))))
    p = np.array(OUTLINE); i0, j0 = [int((v - o - 3) / STEP) for v, o in zip(p.min(0), (S.X0, S.Y0))]; i1, j1 = [int((v - o + 3) / STEP) for v, o in zip(p.max(0), (S.X0, S.Y0))]; global _D; _D = None
    F.write_text(json.dumps(dict(x0=S.X0 + i0 * STEP, y0=S.Y0 + j0 * STEP, z=np.round(out[j0:j1, i0:i1], 3).tolist()), separators=(',', ':')))
    x, y = X[core], Y[core]; e = z(x, y) - S.at(G, x, y); k = np.abs(e).argmax(); print('floor: mean error to the laser', np.abs(e).mean().round(3), 'worst', e[k].round(2), 'at', x[k], y[k]); assert np.abs(e).mean() < .05
    for (a, b) in [SEAMS['Sao Domingos']]: t = np.linspace(0, 1, 9); q = np.array(a) + (np.array(b) - a) * t[:, None]; print('seam Sao Domingos: difference', np.abs(z(*q.T) - SD.z('low', *q.T)).max().round(3)); assert np.abs(z(*q.T) - SD.z('low', *q.T)).max() < .03
    for n, w in (('lane', LANE), ('stairs', STAIRS)): s = np.arange(0, w.L, 1.); h = z(*w.at(s).T); g = np.diff(h); print(n, round(w.L, 1), 'm, z', h[0].round(2), 'to', h[-1].round(2), 'slope', g.min().round(2), 'to', g.max().round(2)); assert g.min() > -.05 and g.max() < .5
    print('exit', z(*E0).round(2), 'to', EXIT_TOP, '| tracks apart', np.round([np.hypot(*(TN.at(q * TN.L) - TS.at(q * TS.L))) for q in np.linspace(0, 1, 12)], 2)); n = len(OUTLINE); r = np.array(OUTLINE); print(n, 'points, area', round(abs(sum(r[:, 0] * np.roll(r[:, 1], -1) - np.roll(r[:, 0], -1) * r[:, 1])) / 2), 'm2')
    from shapely import Polygon; assert Polygon(OUTLINE).is_valid
if __name__ == '__main__': _make()
