# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Inside of the old tram (28, 12, 25) for who rides in it: python3 tools/slot.py blender -b --factory-startup -P parts/vehicles/inside/tram28/build.py -- [--fast] [--relight: light of the last bake, new LIFT and HUE] [--beside: into cache/inside/tram28, to be checked and then moved here in one go]
Places and most shapes are those of inside() in tram.py; new here: seats, floor, wall boards, window frames, light and all pictures (pictures.py). It takes the place of the whole inside() there. Frame while building: that of tram.py (nose -y, z up over the rail, x > 0 left); soup.write turns it.
Writes inside.glb and inside.json"""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1])]
import kit, tram as T, pictures as X, soup as S
from kit import Mesh as Plain, spline, rot, unit
from surf import fillet
from tram import FLOOR, HW, PITCH, YS, Z_RAIL, arch, bar, box, ring, rod, sheet, side_at
TINT = dict(cream=('gloss', (.80, .765, .68)), black=('gloss', (.050, .047, .045)), redpanel=('gloss', (.21, .034, .025)), red_seat=('gloss', (.29, .024, .020)), ochre=('gloss', (.42, .305, .125)), strip=('metal', (.38, .37, .355)), screw=('metal', (.44, .30, .11)), validator=('gloss', (.58, .36, .035)), grey=('gloss', (.44, .44, .42)), rubber=('matt', (.018, .017, .016)), gap=('matt', (.030, .021, .014)), cloth=('matt', (.30, .205, .115)), leather=('matt', (.12, .042, .018)), paper=('matt', (.66, .65, .58)), screen=('gloss', (.02, .024, .025)),
    steel=('metal', (.43, .425, .41)), chrome=('metal', (.55, .545, .53)), brass=('metal', (.60, .40, .13)), seat=('vinyl', (1, 1, 1)), oak=('wood', (1, 1, 1)), dark=('wood', (.90, .84, .78)), slats=('floor', (1, 1, 1)), lamp_inside=('lamp_inside', (1, 1, 1)), glass=('glass_inside', (1, 1, 1)), note=('note', (1, 1, 1)))
CUT = dict(slats=.095, cream=.22, wood=.26, gloss=.4, matt=.4, metal=.7, vinyl=.25, lamp_inside=9, note=9, glass_inside=9)

def pic(M, name, c, w, h, right, up):
    """A drawing of note_c round the point c"""
    name = {'plate': 'nosmoke' if w < .09 or w == .100 else 'plate'}.get(name, name); W, H = X.NOTE; x, y, a, b = X.REG[name]; c, r, t = np.asarray(c, float), unit(np.asarray(right, float)) * w / 2, unit(np.asarray(up, float)) * h / 2; n = unit(np.cross(r, t)); M.add(np.array([c - r - t, c + r - t, c + r + t, c - r + t]) + n * .0022, [(0, 1, 2, 3)], 'note', np.tile(n, (4, 1)), [(x / W, 1 - (y + b) / H), ((x + a) / W, 1 - (y + b) / H), ((x + a) / W, 1 - y / H), (x / W, 1 - y / H)])
def slat(M, x0, x1, y0, y1, z=None): z = FLOOR if z is None else z; M.add([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], 'slats', np.tile([0, 0, 1.], (4, 1)), np.zeros((4, 2)))
def pad(M, P, R, at, puff=(.010, .004)):
    """Upholstered board with this outline in (x, z), thickness along y: rolled edge, seam, soft middle. puff: how far front (-y) and back stand out"""
    e = np.roll(P, -1, 0) - P; e = unit(e); no = np.stack([e[:, 1], -e[:, 0]], -1); m = unit(no + np.roll(no, 1, 0)); m = m / np.maximum((m * no).sum(1, keepdims=True), .6); k = len(P); c = P.mean(0); inner = P - m * .032
    for s, u in ((-1, puff[0]), (1, puff[1])):
        L = [(P - m * i, d) for i, d in ((0, .0), (0, .012), (.006, .0195), (.0185, .0190), (.0215, .0165), (.0255, .0195), (.032, .0225))] + [(c + (inner - c) * f, .0225 + u * (1 - f * f)) for f in (.75, .38)]
        v = np.array([np.c_[p[:, 0], np.full(k, s * d), p[:, 1]] for p, d in L]).reshape(-1, 3); v = np.vstack([v, [c[0], s * (.0225 + u), c[1]]]); f = kit.quads(len(L), k, 2) + [((len(L) - 1) * k + i, len(v) - 1, (len(L) - 1) * k + (i + 1) % k) for i in range(k)]; q = v[list(f[0])]; f = f if (np.cross(q[1] - q[0], q[2] - q[0]) @ np.r_[m[0][0], 0, m[0][1]] > 0) else [g[::-1] for g in f]
        M.add(v, f, 'seat', uv=np.zeros((len(v), 2)), R=R, at=at)
def seat(M, a, b, y, sg):
    """Bench for one or two, looking forward (photo 703): padded back with a steel strip over its edge and a hoop at the aisle, cushion with welts, golden cast frame. sg -1: aisle at a, 1: at b"""
    c = (a + b) / 2; w = (b - a) / 2; R = rot('X', -8); at = np.array([c, y + .005, FLOOR + .72]); P = np.array([(-w, -.27), (w, -.27), (w, .28), (-w + .15, .28), (-w, .13)]) * (1 if sg < 0 else -1, 1); P = fillet(P if sg < 0 else P[::-1], .034, 4); F = lambda p, d=0.: np.array([(x, d, z) for x, z in p]) @ R.T + at; n = R @ np.array([0, 1., 0])
    pad(M, P, R, at); i = int(np.argmin(P[:, 1] + 9 * (np.abs(P[:, 0] - sg * w) > .1))); q = np.roll(P, -i, 0); q = q[(q[:, 1] > .135) & (q[:, 0] * -sg < w - .030)]; q = q[np.argsort(np.unwrap(np.arctan2(q[:, 1] + .1, q[:, 0])) * -sg)]; m = unit(np.gradient(q, axis=0)) @ np.array([[0, 1], [-1, 0]]) * -sg; m *= np.sign((m * (q - (0, -.1))).sum(1, keepdims=True))
    bar(M, F(q + m * .0015), .004, .026, 'strip', n); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    for t in np.arange(.05, L[-1] - .02, .115): j = np.array([np.interp(t, L, q[:, 0]), np.interp(t, L, q[:, 1])]); g = np.array([np.interp(t, L, m[:, 0]), np.interp(t, L, m[:, 1])]); studs(M, F([j + g * .0035]), R @ np.array([g[0], 0, g[1]]), 'screw', .0045, .0016)
    x0 = a if sg < 0 else b; d = 1 if sg < 0 else -1; X_ = x0 - c; rod(M, spline(F([(X_ + d * .002, .06), (X_ + d * .002, .13), (X_ + d * .002, .30), (X_ + d * .030, .362), (X_ + d * .080, .372), (X_ + d * .122, .335), (X_ + d * .148, .285)]), 5), .0088, 'chrome', 9)
    Q = kit.pillow((2 * w, .43, .105), 5, 5, (c, y - .245, FLOOR + .425)); M.put(Q, 'seat'); V = Q[0]; E = np.array(sorted({tuple(sorted((f[i], f[i - 1]))) for f in Q[1] for i in range(4)}))
    for z in (.392, .452):      # welts: where the cushion's own faces cross this height, so they lie tight round the corners too
        a_, b_ = V[E[:, 0]], V[E[:, 1]]; g = (a_[:, 2] - FLOOR - z) * (b_[:, 2] - FLOOR - z) < 0; k = (FLOOR + z - a_[g, 2]) / (b_[g, 2] - a_[g, 2]); e = a_[g] + (b_[g] - a_[g]) * k[:, None]; e = e[np.argsort(np.arctan2((e[:, 1] - y + .245) / .215, (e[:, 0] - c) / w))]; e = e[np.linalg.norm(e - np.roll(e, 1, 0), axis=1) > .004]; rod(M, np.vstack([e, e[:1]]), .0048, 'seat', 4)
    box(M, a + .06, b - .06, y - .42, y - .07, FLOOR + .352, FLOOR + .380, 'dark')
    x = x0 + d * .055; from mathutils import Matrix; T.turned(M, np.array(Matrix.Translation((x, y - .21, FLOOR))), [(.0001, .352), (.060, .350), (.060, .335), (.040, .315), (.030, .285), (.027, .20), (.031, .09), (.040, .055), (.058, .030), (.078, .020), (.080, 0)][::-1], 16, 'ochre'); studs(M, [(x + .062 * np.cos(q), y - .21 + .062 * np.sin(q), FLOOR + .022) for q in (.8, 2.4, 3.9, 5.5)], (0, 0, 1), 'steel', .008, .005)
    x = x0 + d * .012; bar(M, spline([(x, y - .425, FLOOR + .392), (x, y - .39, FLOOR + .375), (x, y - .22, FLOOR + .362), (x, y - .04, FLOOR + .372), (x, y + .035, FLOOR + .43), (x, y + .032, FLOOR + .56), (x, y + .015, FLOOR + .66)], 4), .030, .034, 'ochre', (1, 0, 0)); rod(M, [(x - d * .030, y + .015, FLOOR + .400), (x - d * .024, y + .015, FLOOR + .400), (x + d * .030, y + .015, FLOOR + .400)], [.026, .037, .037], 'ochre', 14); studs(M, [(x - d * .030, y + .015, FLOOR + .400)], (-d, 0, 0), 'steel', .010, .006)
    x = x0 + d * (2 * w - .03); box(M, x - .02, x + .02, y - .44, y - .02, FLOOR + .33, FLOOR + .38, 'ochre'); rod(M, [(x, y - .22, FLOOR), (x, y - .22, FLOOR + .35)], .024, 'ochre', 10); box(M, x - .02, x + .02, y - .01, y + .045, FLOOR + .36, FLOOR + .62, 'ochre')

OPEN = {(1, -1): {1: 1}, (-1, -1): {0: 1, 2: .45}, (-1, 1): {0: 1, 2: .3}, (1, 1): {0: 1, 1: .6, 2: 1}}      # which panes are let down, as in pieces() of tram.py: (side, end)
def windows(M):
    """What one sees of the window from the seat beside it: sashes with a rubber round the pane, lifts, notched strips on the posts, water marks come with the glass"""
    for (s, e), low in OPEN.items():
        Q = T.Mesh()
        for i in range(3):
            a, b = -i * PITCH - .034, -(i + 1) * PITCH + .034 if i < 2 else -2.394; [box(Q, HW - .0745, HW - .053, *y, Z_RAIL, 2.506, 'oak', 0) for y in ((a - .004, a + .002), (b - .002, b + .004))]; i in low and [box(Q, HW - .0580, HW - .001, *y, Z_RAIL + .0065, 2.1665, 'oak', 0) for y in ((a - .0215, a + .003), (b - .003, b + .0215))]; box(Q, HW - .0745, HW - (.001 if i in low else .0600), b, a, Z_RAIL + .002, Z_RAIL + .0080, 'oak', 0); up = arch(a - .0470, b + .0470, 2.2290, 2.4530, .035); o = arch(a - .0015, b + .0015, 2.1650, 2.505, .040); ring(Q, side_at, o, up, -.050, -.0630, 'oak', True); f = arch(a - .040, b + .040, 2.222, 2.460, .035); g = arch(a - .0510, b + .0510, 2.2330, 2.4490, .035); ring(Q, side_at, f, g, -.0385, -.0425, 'rubber', True)
            ring(Q, side_at, arch(a - .0445, b + .0445, 2.2265, 2.4555, .035), up, -.0175, -.0350, 'oak', True)      # brown reveals of body_0 outside the panes
            if i in low: box(Q, HW - .0560, HW - .0150, b + .001, a - .001, 2.1640, 2.1672, 'oak', 0); z = 1.592 + (1 - low[i]) * .50; box(Q, HW - .0905, HW - .0480, b + .0225, a - .0225, z - .0740, z + .0025, 'oak', .003)      # over the brown rail of the pane let down, which belongs to body_0
            if i not in low:
                k = len(arch(0, 1, 0, 1)) // 2 - 1; lo = arch(a - .0470, b + .0470, 1.6370, 2.1630, k=k); ring(Q, side_at, arch(a, b, Z_RAIL + .004, 2.170, k=k), lo, -.050, -.0595, 'oak', True); ring(Q, side_at, arch(a - .0445, b + .0445, 1.6345, 2.1675, k=k), lo, -.0175, -.0470, 'oak', True); ring(Q, side_at, arch(a - .040, b + .040, 1.630, 2.172, k=k), arch(a - .0510, b + .0510, 1.6410, 2.1590, k=k), -.0500, -.0565, 'rubber', True); z = 1.590; d = .0595
            elif low[i] < 1: z = 1.592 + (1 - low[i]) * .50 - .035; d = .088
            else: continue
            m = (a + b) / 2; [rod(Q, spline([(HW - d + .002, m + v - .035, z), (HW - d - .018, m + v - .028, z + .004), (HW - d - .018, m + v + .028, z + .004), (HW - d + .002, m + v + .035, z)], 4), .0050, 'brass', 8) for v in (-.16, .16)]
        M.join(Q, np.diag([s, -e, 1, 1.])) if s * -e > 0 else M.join(mirrored(Q, s, e))
    for s in (-1, 1):
        for y in (*(i * PITCH for i in range(-2, 3)),):      # strip with notches for the catches, one each side of a post
            for v in (-.0185, .0185):
                box(M, *sorted((s * 1.0660, s * 1.0755)), y + v - .0085, y + v + .0085, 1.60, 2.440, 'dark', .002); [M.add([(s * 1.0652, y + v + g * .0045, z + h) for g, h in ((s, 0), (-s, 0), (-s, .017), (s, .017))], [(0, 1, 2, 3)], 'gap', np.tile([-s, 0, 0.], (4, 1)), np.zeros((4, 2))) for z in np.arange(1.655, 2.14, .066)]
            studs(M, [(s * 1.0755, y, z) for z in (1.585, 2.455)], (-s, 0, 0), 'screw', .006, .002)
def mirrored(Q, s, e):
    """Mirrored in one direction only"""
    O = T.Mesh(); v, n = np.concatenate(Q.v), np.concatenate(Q.n); k = np.array([s, -e, 1.]); O.v, O.n, O.uv, O.f, O.m, O.count = [v * k], [n * k], [np.concatenate(Q.uv)], [q[::-1] for q in Q.f], list(Q.m), len(v); return O
def walls(M):
    """Boards with grooves below the windows, skirting, screws along the cornice and the beams, cuffs on the poles"""
    n = 58; w = 2 * YS / n; t = np.array([.0035, .0075, w / 2, w - .0075, w - .0035]); d = np.array([0, .0055, .006, .0055, 0]); Y = np.r_[-YS, (-YS + np.arange(n)[:, None] * w + t).ravel(), YS]; D = np.r_[0, np.tile(d, n), 0]
    for s in (-1, 1):
        for i in range(n): y = -YS + i * w + t; P = np.array([np.c_[s * (1.1035 - d), y, np.full(5, z)] for z in (FLOOR + .085, 1.0, 1.25, Z_RAIL - .028)]); sheet(M, P, 'oak', np.array([s * 9., y[2], 1.1]), uv=np.array([[(z + .37 * i, (v - y[0]) + .001) for v in y] for z in (0, .22, .47, .72)]).reshape(-1, 2))
        [box(M, *sorted((s * 1.098, s * 1.112)), *sorted((e * 2.477, e * 2.594)), Z_RAIL, 2.506, 'oak', 0) for e in (-1, 1)]      # over the white lining of the corner posts
        box(M, *sorted((s * 1.088, s * 1.106)), -YS, YS, FLOOR, FLOOR + .090, 'dark'); rod(M, [(s * 1.086, -YS, FLOOR + .006), (s * 1.086, YS, FLOOR + .006)], .010, 'dark', 6)
        bar(M, [(s * 1.071, -YS, 2.712), (s * 1.071, YS, 2.712)], .012, .018, 'oak'); bar(M, [(s * 1.071, -YS, 2.508), (s * 1.071, YS, 2.508)], .010, .014, 'oak')
        studs(M, [(s * 1.0745, y, z) for y in np.arange(-YS + .1, YS, .404) for z in (2.530, 2.690)], (-s, 0, 0), 'screw', .0050, .0015)
    zc = lambda x: T.Z_EDGE - .05 + (T.Z_TOP - T.Z_EDGE) * np.sqrt(1 - abs(x / 1.10) ** 2.7); studs(M, [(x + v, y, zc(x) - .0175) for x in (-.45, .45) for v in (-.025, .025) for y in np.arange(-2.5, 2.6, .44)], (0, 0, -1), 'screw', .0055, .002)
    for x, y in ((-.53, -2.05), (-.53, -.48), (-.53, 1.10), (.16, -2.30)):
        rod(M, [(x, y, zc(x) - .035), (x, y, zc(x) + .004)], .034, 'steel', 14); rod(M, [(x, y, FLOOR + .018), (x, y, FLOOR + .040)], [.030, .021], 'steel', 14); studs(M, [(x + .027 * np.cos(q), y + .027 * np.sin(q), FLOOR + .020) for q in (.8, 2.4, 3.9, 5.5)], (0, 0, 1), 'chrome', .005, .003)
        for z in (2.56, 1.52) if y < -2 and x < 0 else (2.56,) if x < 0 else (1.56,): rod(M, [(x, y, z - .030), (x, y, z + .030)], .0215, 'chrome', 12)
        if x < 0: box(M, x - .024, x + .024, y - .048, y - .014, 1.93, 2.03, 'validator', .008); pic(M, 'stop', (x, y - .0490, 1.98), .038, .038, (1, 0, 0), (0, 0, 1)); pic(M, 'stop', (x, y - .0130, 1.98), .038, .038, (-1, 0, 0), (0, 0, 1)); box(M, x - .024, x + .024, y - .014, y + .0, 1.94, 2.02, 'validator', .006)
    pic(M, 'valid', (.49, -2.4585, 1.775 - LOW), .085, .128, (-1, 0, 0), (0, 0, 1)); pic(M, 'hand', (.84, -YS + .0220, 2.225), .080, .080, (-1, 0, 0), (0, 0, 1)); pic(M, 'plate', (.20, -YS + .0415, 2.50), .110, .077, (-1, 0, 0), (0, 0, 1))

def prints(M):
    """Something to read on every paper of tram.py; two of them belong to body_0 (card behind the windscreen, back of the notice for the platform): mine lie 4 mm before those"""
    for x, y, n in ((1.108, -2.03, 'map'), (1.108, -.41, 'notice'), (1.108, 2.0, 'map'), (-1.108, -1.2, 'map'), (-1.108, 2.03, 'notice')): s = np.sign(x); pic(M, n, (x - s * .002, y, 2.3875), .206, .236, (0, -s, 0), (0, 0, 1))
    pic(M, 'paper', (-.82, -2.634, 1.610), .150, .205, (-1, 0, 0), (0, 0, 1)); pic(M, 'notice', (-.75, -YS + .0160, 1.840), .206, .226, (1, 0, 0), (0, 0, 1))
    q = T.flat_at(-T.T_SEAM + .095 / T.R_END, -np.arcsin(.358 / T.R_END) - .035 / T.R_END)[0](np.array([.055, .275]), 0, -.034)[:, :2]; q = q[np.argsort(-q[:, 0])]; d = unit(q[1] - q[0]); pic(M, 'map', (*(q.mean(0) + np.array([d[1], -d[0]]) * .004), 1.810), .206, .206, (*d, 0), (0, 0, 1))
    for c, w, h, rx, rz, n in (((-.17, -3.86, 1.695), .194, .134, -28, 4, 'notice'), ((.10, -3.86, 1.712), .134, .190, -40, -9, 'paper')): R = rot('Z', rz) @ rot('X', rx); pic(M, n, np.array(c) + R @ (0, .0022, 0), w, h, R @ (-1, 0, 0), R @ (0, 0, 1))
def battens(M):
    """Thin strips across the ceiling: those of tram.py sink into it beside the vents and run over one"""
    cz = lambda x: T.Z_EDGE - .045 + (T.Z_TOP - T.Z_EDGE) * np.sqrt(1 - np.abs(x / 1.06) ** 2.7); [bar(M, [(x, y, cz(x) - .005) for x in np.linspace(-.86, .86, 19)], .022, .022, 'oak') for y in (-1.76, -.90, 0, .805, 1.655)]
def wear(M):
    """Rubbed varnish where hands go, grease low on the panes, dirt round every foot on the floor: drawings with ragged edges from note_c"""
    r = np.random.default_rng(9); R = lambda s, c, w, h, g: pic(M, r.choice(['rub', 'rub2']), c, w, h, (0, 0, g), (0, g * s, 0))
    for s in (-1, 1):
        for y in (i * PITCH for i in range(-2, 3)): [R(s, (s * 1.0750, y + g * s * .0312, r.uniform(1.74, 1.86)), r.uniform(.42, .60), .0095, g) for g in (-1, 1)]
        for y in np.linspace(-2.0, 2.0, 4): w = r.uniform(.95, 1.25); pic(M, 'rub', (s * 1.0615, y, Z_RAIL + .0120), w, .022, (0, s, 0), (-s, 0, 0)); pic(M, 'rub2', (s * 1.0500, y + .1, Z_RAIL - .004), w, .020, (0, -s, 0), (0, 0, 1))
        for y in (-YS + .02, YS - .02): [R(s, (s * .4200, y + g * s * .013, 1.78), .62, .022, g) for g in (-1, 1)]
    for (s, e), low in OPEN.items():
        for i in range(3):
            if i not in low: a, b = -i * PITCH - .079, -(i + 1) * PITCH + .079 if i < 2 else -2.349; pic(M, 'smudge', (s * (HW - .0484), -e * (a + b) / 2, 1.76), a - b, .25, (0, -s, 0), (0, 0, 1))
    F = lambda x, y, w: pic(M, 'grime', (x, y, FLOOR + .0008), w, w, *(((1, 0, 0), (0, 1, 0)) if r.random() < .5 else ((0, 1, 0), (-1, 0, 0))))
    for y in np.arange(6) * .787 - 1.70: [F(x, y - .21, .30) for x in (.275, -.675, .93)]
    for x, y in ((-.53, -2.05), (-.53, -.48), (-.53, 1.10), (.16, -2.30)): F(x, y, .24)
def straps(M):
    """Leather straps with grey triangular loops, each at rest in its own way"""
    zt = T.Z_TOP - .05 - .02 + .0; r = np.random.default_rng(4)
    for y in (-1.95, -1.1, -.25, .6, 1.45):
        Q = T.Mesh(); bar(Q, [(0, 0, .015), (0, 0, -.12), (0, .004, -.235)], .028, .005, 'leather', (0, 1, 0)); box(Q, -.018, .018, -.006, .006, -.250, -.205, 'grey', .003); studs(Q, [(0, -.0035, -.05), (0, -.0035, -.09)], (0, -1, 0), 'chrome', .006, .002); studs(Q, [(0, .0065, -.05), (0, .0065, -.09)], (0, 1, 0), 'chrome', .006, .002)
        rod(Q, spline([(0, 0, -.240), (.028, 0, -.262), (.080, 0, -.368), (.076, 0, -.396), (.045, 0, -.408), (0, 0, -.398), (-.045, 0, -.408), (-.076, 0, -.396), (-.080, 0, -.368), (-.028, 0, -.262), (0, 0, -.240)], 3), .0092, 'grey', 7)
        A = np.eye(4); A[:3, :3] = rot('Y', r.normal(0, 3)) @ rot('X', r.normal(0, 5)) @ rot('Z', r.normal(0, 16)); A[:3, 3] = 0, y, zt; M.join(Q, A)
def studs(M, P, n, mat, r=.0075, h=.004):
    """Screw heads as in tram.py, a third of the corners"""
    P = np.asarray(P, float).reshape(-1, 3); w = np.arange(6) * np.pi / 3
    for p, d in zip(P, np.broadcast_to(unit(np.asarray(n, float)), P.shape)):
        a = unit(np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0))); e = np.cos(w)[:, None] * a + np.sin(w)[:, None] * np.cross(d, a); M.add(np.vstack([p + e * r - d * .0005, p + d * h]), [(i, (i + 1) % 6, 6) for i in range(6)], mat, np.vstack([unit(e + d * .5), d]))
LOW = .12
def saloon():
    T.LOD[0] = 0; kit.COARSE[0] = False; kit.SWAP.clear(); T.seat, T.slat, T.pic = seat, slat, pic; M = T.Mesh(); b, o, x, t = T.bar, T.rod, T.box, T.turned; T.turned = lambda M, A, p, k, m, *a: t(M, A, p, 40 if (k, m) == (18, 'steel') else k, m, *a)      # rounder vents
    T.bar = lambda M, p, w, h, m, *a: None if (m == 'ochre' and w == .028) or (m, w, h) == ('oak', .022, .022) else b(M, p, w, h, m, *a); T.rod = lambda M, p, r, m, *a: None if m == 'grey' else o(M, [(x_, y_, 2.523 if (y_, z_) == (-3.97, 2.30) else z_) for x_, y_, z_ in p], r, m, *a); T.box = lambda M, x0, x1, y0, y1, z0, z1, m, *a: None if m in ('screen', 'validator') and y1 < -2.63 or m == 'cloth' and y1 < -3.9 else x(M, x0, x1, y0, y1, z0 - LOW * (z0 in (1.62, 1.74)), z1 - LOW * (z0 in (1.62, 1.74)), m, *a); T.inside(M); T.bar, T.rod, T.box, T.turned = b, o, x, t      # no board behind the front pane, the ticket machine lower: both stood in the first seat's view of the street. The blind of the front window is rolled up: only its roll and rod stay;      # its straps hang all alike: straps() makes them new
    windows(M); walls(M); battens(M); straps(M); prints(M); wear(M); return M
def outer():
    """The rest of the car for the bake: everything but its inside and its glass, with rough colours"""
    keep, T.inside = T.inside, lambda M: None; P = T.pieces(0); T.inside = keep; kit.SWAP.clear(); out = []; col = dict(yellow=(.7, .37, .02), white=(.68, .68, .66), wood=(.40, .18, .055), roof=(.14, .14, .14))
    for n, q in P.items():
        if n in ('letters', 'brand', 'wheel', 'pole') or n[:5] == 'panto': continue
        M = q[0]; V = np.concatenate(M.v) + (np.asarray(q[1]) if n[:4] == 'door' else 0); by = {}
        for f, m in zip(M.f, M.m):
            if m and m not in ('glass', 'lens') : by.setdefault(col.get(m, (.12, .10, .09)), []).extend((f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1))
        for c, f in by.items(): out.append((V, f, c))
    sq = lambda x0, x1, y0, y1, z: np.array([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]); out.append((sq(-60, 60, -60, 60, 0), [(0, 1, 2), (0, 2, 3)], (.30, .29, .27)))
    for s in (-1, 1): out.append((np.array([(s * 7.5, -60, 0), (s * 7.5, 60, 0), (s * 7.5, 60, 13), (s * 7.5, -60, 13)]), [(0, 1, 2), (0, 2, 3)], (.42, .38, .32)))
    return out
def tinted(W):
    """Wear that no repeating picture can give: rubbed edges and hand height on the wood, dark corners and a worn path on the floor, sat-on cushions"""
    r = np.random.default_rng(5); K = r.normal(0, 1, (24, 3)) * 5; ph = r.uniform(0, 6.3, 24); n3 = lambda p: np.cos(p @ K.T + ph).sum(1) / 24 ** .5 * 1.41
    for m, w in W.items():
        p, c = w[0], w[3].copy(); n = n3(p)
        if m == 'floor': path = np.exp(-((p[:, 0] + .22) / .30) ** 2); c *= (.60 + .62 * path + .10 * n)[:, None]; edge = np.exp(-(1.10 - np.abs(p[:, 0])) / .07) + .8 * np.exp(-np.abs(YS - np.abs(p[:, 1])) / .06) * (np.abs(p[:, 0]) > .42); c = c * (1 - .55 * edge[:, None]) + np.array([.62, .60, .58]) * .55 * edge[:, None]
        if m == 'wood': low = np.clip((1.0 - p[:, 2]) / .25, 0, 1); hand = np.exp(-((p[:, 2] - 1.55) / .05) ** 2) * (np.abs(p[:, 0]) > 1.0); c *= ((1 + .07 * n) * (1 - .35 * low))[:, None]; c *= 1 + hand[:, None] * (.10, .10, .14)
        if m == 'vinyl': top = np.clip((p[:, 2] - 1.66) / .08, 0, 1); sat = np.exp(-((p[:, 2] - 1.225) / .02) ** 2) * (w[1][:, 2] > .8); c *= ((1 + .10 * n) * (1 + .45 * top + .35 * sat))[:, None]
        if m in ('gloss', 'matt'): c *= (1 + .05 * n * ~creamy(c))[:, None]
        w[3] = np.clip(c, 0, 1.6)
creamy = lambda c: (c.min(1) > .5) & (np.abs(c[:, 2] / c[:, 0] - .85) < .01)      # the ceiling
LIFT, HUE, WOOD = .42, .12, .80      # LIFT 1: light as measured, lower: the dark parts come up, as for an eye used to the inside. HUE: share of the light's own colour that stays (all of it came out orange beside the street)
def lift(W):
    """The walk has one exposure, set for the street: 7 % of the sky would be nearly black there. Corners hidden in a cuff or a batten first take the light of their neighbours, or they would pull a black streak along the whole face"""
    for m, w in W.items():
        if len(w) < 6: continue
        e, t = w[5].copy(), w[4]; bad = e.mean(1) < .002
        for _ in range(12):
            s, k = np.zeros_like(e), np.zeros(len(e))
            for a in range(3):
                for b in ((a + 1) % 3, (a + 2) % 3): g = ~bad[t[:, b]]; np.add.at(s, t[g, a], e[t[g, b]]); np.add.at(k, t[g, a], 1)
            q = bad & (k > 0)
            if not q.any(): break
            e[q] = s[q] / k[q, None]; bad &= ~q
        v = np.maximum(e.mean(1, keepdims=True), 1e-4); ceil = creamy(w[3])[:, None] & (w[0][:, 2:] > 2.6); cab = (w[0][:, 1:2] < -YS - .02) & ~ceil
        x = np.where(ceil, np.clip(.95 * (v / .5) ** .18, .45, 1), np.where(cab, np.clip(.95 * (v / .5) ** .30, .30, .9), np.clip(.95 * (v / .5) ** LIFT, .07, .9))); h = np.where(ceil, 0, HUE)      # ceiling: smooth and without colour of its own; driver's place: rim, column and desk stay readable
        if m == 'wood': x, h = S.AO * WOOD * np.minimum(x / S.AO, 1) ** .6, .04      # varnish: these colours dim the sun of the page as well, so the brightest wood stays at WOOD of what the file can hold; dark parts as readable as before
        x = x * (1 - h + h * e / v); w[5] = x * np.minimum(1, S.AO / np.maximum((w[3] * x).max(1, keepdims=True), 1e-6))      # as bright as the file can hold, colour kept
def clear(W):
    """The steps at the doors lie on those of body_0: mine stand 4 mm before them, the tread 5 mm (theirs has ribs)"""
    for m in ('wood', 'floor'): p, n = W[m][0], W[m][1]; q = (np.abs(p[:, 1]) > YS - .005) & (np.abs(p[:, 0]) < 1) & (p[:, 2] < FLOOR - .002); p[q] += n[q] * (.004 if m == 'wood' else .008)
    for m in ('wood', 'gloss'): p = W[m][0]; p[:, 2] -= .008 * np.clip((p[:, 2] - 3.10) / .04, 0, 1)      # boards on the roof of body_0 reach 5 mm through the ceiling
def materials():
    t = lambda n: dict(index='@' + n); A = S.AO
    def m(n, rough, normal, metal=0.): return dict(pbrMetallicRoughness=dict(baseColorTexture=t(n + '_c'), metallicRoughnessTexture=t(n + '_orm'), roughnessFactor=rough, metallicFactor=metal), occlusionTexture=t(n + '_orm'), **(dict(normalTexture=dict(index='@' + n + '_n', scale=normal)) if normal else {}))
    return dict(wood=m('wood', 1, 1), vinyl=m('vinyl', 1, 1), floor=m('floor', 1, 1), gloss=m('plain', .42, 1), matt=m('plain', 1, 1), metal=m('metal', 1, 0, 1), note=dict(alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorTexture=t('note_c'), metallicRoughnessTexture=t('plain_orm'), roughnessFactor=.7, metallicFactor=0), occlusionTexture=t('plain_orm')),
        lamp_inside=dict(emissiveFactor=[0, 0, 0], emissiveTexture=t('lamp_c'), extras=dict(lit_strength=1), pbrMetallicRoughness=dict(baseColorFactor=[.30, .29, .25, 1], roughnessFactor=.5, metallicFactor=0)), glass_inside=dict(alphaMode='BLEND', doubleSided=True, extensions=dict(KHR_materials_ior=dict(ior=1.5)), pbrMetallicRoughness=dict(baseColorTexture=t('glass_c'), roughnessFactor=.05, metallicFactor=0)))
def seats():
    """Places for the visitor, best first: at an open or clean window with the view ahead and out; three.js frame"""
    ys = [i * .787 - 1.70 for i in range(6)]; L = [dict(eye=[x, 1.95, round(y - .175, 3)], turn=t, stand=False) for x, y, t in ((-.84, ys[1], 45), (.85, ys[1], -45), (-.85, ys[3], 41), (.86, ys[2], -42), (-.60, ys[0] - .025, 8))] + [dict(eye=[.20, 2.37, -2.22], turn=4, stand=True), dict(eye=[-.05, 2.37, 1.9], turn=0, stand=True), dict(eye=[.10, 2.37, 3.2], turn=180, stand=True)]
    for q in L[:4]:      # no pole within 48 degrees of the first look: outside the picture at 16:9 with the walk's lens
        for x, y in ((-.53, -2.05), (-.53, -.48), (-.53, 1.10), (.16, -2.30)): w = np.degrees(np.arctan2(-x - q['eye'][0], q['eye'][2] - y)) + q['turn']; assert abs((w + 180) % 360 - 180) > 48, (q, x, y, w)
    return dict(seats=L, doors=[dict(at=3.25, side='right'), dict(at=-3.25, side='right')], walk=[[-.18, -2.55, .50, 2.55], [-.40, -3.45, .40, -2.55], [-.40, 2.55, .40, 3.35]], hide=['inside_0'], bodies=['inside'], floor=FLOOR)
def main():
    fast = '--fast' in sys.argv; M = saloon(); W = S.weld(S.soup(M, TINT, X.SIZE, X.REG, X.NOTE, CUT)); clear(W); tinted(W); RAW = HERE.parents[1] / 'cache/inside/tram28/raw.glb'; S.write(RAW, [('inside', None, (0, 0, 0), W)], materials(), HERE / 'tex', True);      # without the baked light, for look.py
    (HERE / 'inside.json').write_text(json.dumps(seats(), indent=1))
    if '--raw' in sys.argv: return
    keep = RAW.with_name('light.npz')
    if '--relight' in sys.argv: L = np.load(keep); [W[m].append(L[m]) for m in L]; assert all(len(w[5]) == len(w[0]) for w in W.values() if len(w) > 5), 'shape changed since the last bake'
    else: S.bake(W, outer(), samples=48 if fast else 220); np.savez(keep, **{m: w[5] for m, w in W.items() if len(w) > 5})
    lift(W); tris, calls = S.write(RAW.with_name('inside.glb') if '--beside' in sys.argv else HERE / 'inside.glb', [('inside', None, (0, 0, 0), W)], materials(), HERE / 'tex'); print({m: len(w[4]) for m, w in W.items()}); assert tris <= 120000 and calls <= 12, (tris, calls)
if __name__ == '__main__': main()
