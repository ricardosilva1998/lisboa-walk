# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Where things stand here, in metres of layout.json (x east, y to the theatre, z 0 = Rossio's road). Everything else in this folder reads from here.
Outlines: OpenStreetMap (study.py); heights: DGT laser (cache/scan.npz -> data/floor.json, made by `uv run -q --with numpy --with scipy python parts/sao_domingos/place.py`, which also checks it and writes data/seams.json)."""
import json, os, pathlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; F = HERE / 'data/floor.json'; STEP = 1.
# COLISEU=1 before rows.py, plug.py, build.py street and pack.mjs street: the version that goes with parts/santo_antao (their inside, roofs, dome, passage), written to next/ beside the live files. Both places go live together
COLISEU = bool(os.environ.get('COLISEU')); OUT = HERE / (os.environ.get('SD_OUT') or 'next' * COLISEU); (OUT / 'data').mkdir(parents=True, exist_ok=True)
# parts/lavra in the walk: our north end meets its floor, its shop fronts stand on our house there. LAVRA=1 SD_OUT=cache/<folder> before rows.py and plug.py: try it before
LAVRA = bool(os.environ.get('LAVRA')) or 'lavra' in json.loads((HERE.parents[1] / 'app/places.json').read_text())
GAPS = [((11.49, 241.14), 1.72), ((-50.18, 399.22), 3.6)] if COLISEU else []          # their two ways in: middle, width (parts/santo_antao/leave_out.json)
ROSSIO = .12                                                 # Rossio's paving is flat; the real corner lies about half a metre lower
EDGE = [(31.3, 99.6), (35.9, 99.6), (35.9, 104.), (58., 104.), (58., 88.7), (61.7, 88.5)]             # where parts/calcada_square ends
EAST_N = [(61.7, 88.5), (61.55, 67.2)]                       # the east session's wall (N2_back)
FIGUEIRA = [(72.4, 66.4), (83.6, 64.7)]
CHURCH = [(83.6, 64.7), (87.5, 89.3)]; CREAM = [(87.5, 89.3), (89.4, 102.9), (113.7, 97.6), (119.9, 96.3)]
WALL = [(60., 113.3), (65., 113.6), (84.5, 115.), (122., 103.)]                                       # the wall that carries the terrace; its height grows from 0 to 4 m
SHOPS = [(84.5, 115.), (87.2, 113.3), (90., 112.), (95., 110.8), (105., 107.8), (115., 104.4), (121.8, 102.3)]      # front of the low jewellers' shops that lean on it
PARAPET = [(43.4, 137.4), (43.9, 132.), (46.5, 128.), (50.7, 125.2), (54.3, 124.), (63.5, 123.6), (69.5, 127.), (75.6, 134.), (76.6, 141.4)]      # edge of the palace's own terrace
PALACE = [(43.4, 137.4), (57.2, 139.2), (63.3, 140.), (76.6, 141.4), (80.5, 141.9), (81.6, 150.3)]
WEST = [(31.2, 129.), (29.7, 134.9), (25.4, 150.2), (23.7, 159.), (22.4, 167.5), (20.8, 171.9), (19.4, 176.9), (17.6, 183.6), (15., 192.9), (12.2, 203.), (10.7, 206.7), (3.8, 230.4), (0., 237.6), (-3., 245.7),
        (-5.6, 250.6), (-9., 260.3), (-6.4, 270.7), (-12.3, 286.3), (-17.5, 301.), (-25.2, 322.6), (-36.4, 356.2), (-41., 370.), (-45.3, 383.5), (-49., 394.7), (-50.9, 402.5)]       # foot of the west row, south to north
EAST = [(38.7, 137.), (32.7, 165.6), (31.1, 180.8), (29.1, 185.8), (24.7, 198.4), (20.5, 213.6), (8.1, 251.5), (2.8, 269.4), (6.3, 271.), (10.6, 274.2), (4.5, 286.), (-3.2, 288.7), (-5., 295.), (-22., 343.), (-25.8, 349.6), (-34.4, 375.6), (-37.8, 385.1), (-42.3, 398.2)]
SIDES = {'Travessa do Forno': (9, 10), 'Rua do Jardim do Regedor': (11, 12), 'Travessa de Santo Antao': (15, 16), 'Rua dos Condes': (21, 22)}                    # openings in WEST: from point, to point
# floor zones, each one smooth in itself; between them stand walls
LOW = EDGE + EAST_N[1:] + FIGUEIRA + CHURCH[1:] + CREAM[1:] + SHOPS[::-1] + WALL[1::-1] + [(60., 123.75)] + PARAPET[4::-1] + EAST + WEST[::-1] + [(31.3, 123.4), (35.9, 123.4), (35.9, 105.3), (31.3, 105.3)]
RAMP = WALL + [(122.7, 112.), (112.5, 117.), (103.7, 122.6), (80.5, 134.), (87.3, 148.3), (89., 157.), (88.6, 163.), (91.2, 166.5), (88.2, 171.5), (86., 173.3), (80.2, 170.), (82.4, 165.), (81.6, 150.3), (80.5, 141.9), (76.6, 141.4)] + PARAPET[-2:4:-1] + [(60., 123.75)]
COURT = PARAPET + PALACE[-4:0:-1]
ZONES = dict(low=LOW, ramp=RAMP, court=COURT)
def inside(poly, x, y):
    p = np.asarray(poly, float); q = np.roll(p, -1, 0); x, y = np.asarray(x, float), np.asarray(y, float); c = np.zeros(x.shape, bool)
    for (ax, ay), (bx, by) in zip(p, q):
        if ay != by: c ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return c
def apart(line, x, y):
    d = np.full(np.shape(x), 1e9)
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]): v = b - a; t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1]) / max(v @ v, 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * v[0], y - a[1] - t * v[1]))
    return d
_D = None
def z(zone, x, y):
    """Height of the floor of one zone; works a little beyond its edges too."""
    global _D
    if _D is None: _D = json.loads(F.read_text())
    d = _D[zone]; a = np.asarray(d['z'], float); fx = np.clip((np.asarray(x, float) - d['x0']) / STEP, 0, a.shape[1] - 1.001); fy = np.clip((np.asarray(y, float) - d['y0']) / STEP, 0, a.shape[0] - 1.001); i, j = fx.astype(int), fy.astype(int); u, v = fx - i, fy - j
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
def _make():
    from scipy.ndimage import gaussian_filter as soft
    import study as S
    G = S.read('ground').astype(float); X, Y = np.meshgrid(np.arange(S.X0, S.X1 + .1, S.STEP), np.arange(S.Y0, S.Y1 + .1, S.STEP)); out = {}; M = {k: inside(p, X, Y) for k, p in ZONES.items()}
    near = (X > 50) & (X < 72) & (Y > 113.7) & (Y < 123.4); mask = dict(low=M['low'] | near & (X < 62), ramp=M['ramp'] | near, court=M['court'])                    # the ramp rises out of the Largo: both see the same ground there
    fields = {}
    for k, m in mask.items():
        ring = [apart(p + p[:1], X, Y) for n, p in ZONES.items() if n == k][0]; core = m & ((ring > 1.1) | near); a = np.where(core, G, 0.); s = 2.2 if k != 'low' else 3.; w = soft(core.astype(float), s); f = soft(a, s) / np.maximum(w, 1e-9)
        for _ in range(3):                                   # beyond the reach of the blur: the nearest wide average
            s *= 3; w2 = soft(core.astype(float), s); f = np.where(w > .02, f, soft(a, s) / np.maximum(w2, 1e-9)); w = np.maximum(w, w2)
        fields[k] = f
    d = np.minimum(apart(EDGE, X, Y), apart([(35.9, 104.), (35.9, 117.)], X, Y)); w = 1 - np.clip(d / 17, 0, 1); w = w * w * (3 - 2 * w)      # Rossio is built flat: come down to the true height over 17 m
    for k in ('low', 'ramp'): fields[k] = fields[k] + w * (ROSSIO - fields[k])
    t = np.clip((X - 56.) / 8, 0, 1); t = t * t * (3 - 2 * t); both = fields['low'] * (1 - t) + fields['ramp'] * t; zone = (Y > 112.8) & (Y < 124.3) & (X > 56); fields['low'] = np.where(zone & (X < 61), both, fields['low']); fields['ramp'] = np.where(zone & (X < 64), both, fields['ramp'])
    for k, p in ZONES.items():
        p = np.asarray(p); i0, j0 = int((p[:, 0].min() - S.X0 - 3)), int((p[:, 1].min() - S.Y0 - 3)); i1, j1 = int(p[:, 0].max() - S.X0 + 5), int(p[:, 1].max() - S.Y0 + 5); n = round(STEP / S.STEP); out[k] = dict(x0=S.X0 + i0, y0=S.Y0 + j0, z=np.round(fields[k][j0 * n:j1 * n:n, i0 * n:i1 * n:n], 3).tolist())
    F.write_text(json.dumps(out, separators=(',', ':')))
    line = lambda a, b, n=5: [(round(float(x), 2), round(float(y), 2), round(float(z('low', x, y)), 3)) for x, y in zip(np.linspace(a[0], b[0], n), np.linspace(a[1], b[1], n))]
    seams = {'Figueira: Rua Dom Antao de Almada': line(*FIGUEIRA), 'Restauradores: gap behind the theatre': line((31.3, 129.), WEST[1]), **{'Restauradores: ' + k: line(WEST[a], WEST[b]) for k, (a, b) in SIDES.items()}, 'Martim Moniz: Rua Barros Queiros': line((119.9, 96.3), SHOPS[-1]), 'north end of the street': line(WEST[-1], EAST[-1])}
    (HERE / 'data/seams.json').write_text(json.dumps(seams, indent=1))
    for k, v in seams.items(): print(k, v)
    # checks: true to the laser away from Rossio, level at Rossio, no steep places in the Largo and the street, the ramp joins without a step
    x, y = X[M['low'] & (d > 18)], Y[M['low'] & (d > 18)]; core = apart(LOW + LOW[:1], x, y) > 1.5; e = z('low', x, y) - S.at(G, x, y); print('low: worst error', np.abs(e[core]).max().round(2), 'at', x[core][np.abs(e[core]).argmax()], y[core][np.abs(e[core]).argmax()], 'mean', np.abs(e[core]).mean().round(3)); assert np.abs(e[core]).mean() < .06
    q = np.array(EDGE); assert np.abs(z('low', *q.T) - ROSSIO).max() < .02, z('low', *q.T)
    yy = np.linspace(113.4, 123.7, 9); assert np.abs(z('low', 60, yy) - z('ramp', 60, yy)).max() < .01
    ok = M['low'] & (apart(WALL, X, Y) > .8); x, y = X[ok], Y[ok]; g = np.hypot(z('low', x + .5, y) - z('low', x - .5, y), z('low', x, y + .5) - z('low', x, y - .5)); print('steepest', g.max().round(3), 'at', x[g.argmax()], y[g.argmax()]); assert g.max() < .20
    for k in ZONES: a = np.asarray(ZONES[k]); print(k, 'points', len(a), 'area', round(abs(sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1])) / 2), 'm2; z', z(k, *a.T).min().round(2), z(k, *a.T).max().round(2))
if __name__ == '__main__': _make()
