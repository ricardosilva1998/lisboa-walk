# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Broad, deeply cut Manueline carving for both portals and the window reveals: solid blocks, bands and bowls that carry the sculpted sheet of relief.py (sheet, band, drum, plate), knots of rolled leaves, twisted shafts (photos 1418 to 1424). Nothing here is thinner than a hand."""
import math
import numpy as np
from kit import *
import relief as X
SHADE = (.60, .575, .54)                                             # ground behind undercut leaves
def tone(k, tint=WHITE): return tuple(a * k * b for a, b in zip(tint, (1, 1 - .10 * (1 - k), 1 - .22 * (1 - k))))
LOBES = ((0, 1.22), (.42, .78), (.86, 1.06), (1.36, .66), (1.92, .88), (2.62, .42), (3.66, .42), (4.36, .88), (4.92, .66), (5.42, 1.06), (5.86, .78))
def foil(m, p, n, r, a=0., tint=WHITE, flower=False, h=.30):
    """Puffed leaf with five lobes and a sunk rib (or a round flower), lying on a surface: p its middle, n the way it looks, r its radius, a the way its tip points."""
    n = np.asarray(n, float); n = n / np.linalg.norm(n); u = np.cross((0, 0, 1.) if abs(n[2]) < .9 else (0, 1., 0), n); u /= np.linalg.norm(u); w = np.cross(n, u); L_ = [(i * math.tau / 12, .74 if i % 2 else 1.) for i in range(12)] if flower else LOBES; j = len(L_); t = np.array([q for q, _ in L_]) + a; k = np.array([q for _, q in L_])[:, None]; d = np.cos(t)[:, None] * u + np.sin(t)[:, None] * w; p = np.asarray(p, float); up = k > .8
    v = np.vstack([p + n * r * h * (1.3 if flower else .35), p + d * r * k * .62 + n * r * h * np.where(up, 1.1, .55), p + d * r * k - n * r * .08]); m.add(v.tolist(), [[0, 1 + i, 1 + (i + 1) % j] for i in range(j)] + [[1 + i, 1 + j + i, 1 + j + (i + 1) % j, 1 + (i + 1) % j] for i in range(j)], 'dressed', True, [tone(.66, tint)] + [tone(1. if q else .70, tint) for q in up[:, 0]] + [tone(.72 if q else .48, tint) for q in up[:, 0]])
CURL = np.array([(0, 0, .55, .50), (.10, .34, .90, .74), (.34, .50, 1.05, .72), (.58, .50, .95, .80), (.66, .66, .80, 1.), (.50, .82, .70, 1.), (.12, .80, .50, .66)])
def leaf(m, x, y, z, a, k=1., mat='dressed', tint=WHITE):
    """Thick leaf that rises, leans out towards the angle a and ends in a rolled knob; 30 cm high at k = 1 (stands in for the kit's pointed one)."""
    c, s = math.cos(a), math.sin(a); k = k * .37; v, t = [], []
    for d, h, w, g in CURL:
        for e in (-1, 0, 1): q = d - .13 * abs(e); b = e * w * .30; v.append((x + k * (q * c - b * s), y + k * (q * s + b * c), z + k * h)); t.append(tone(g * (1 if e == 0 else .80), tint))
    m.add(v, [[i * 3 + j, i * 3 + j + 1, i * 3 + 4 + j, i * 3 + 3 + j] for i in range(6) for j in (0, 1)], mat, True, t)
CURLS = [(.26, -.85), (.42, -.10), (.70, .40), (.98, .30), (1.0, -.08), (.76, -.16)]
def _roll():
    p = np.array(CURLS); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.array([0, .5])[:, None]; k = lambda q: np.vstack([*[.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u ** 2 + (3 * b - a - 3 * c + e) * u ** 3) for a, b, c, e in zip(q, q[1:], q[2:], q[3:])], q[-2:-1]]); P = k(q); w = np.interp(np.linspace(0, 5, len(P)), range(6), (.20, .34, .42, .40, .32, .12)) * np.where(np.arange(len(P)) % 2, .72, 1.08); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    return P, w, np.c_[-d[:, 1], d[:, 0]]
def bush(m, o, y, z, r, k=1., mat='dressed', tint=WHITE, n=5):
    """Knot of thick lobed leaves, a groove down the middle, whose tips roll over outwards: capitals, crockets, buds."""
    small = r < .17; loft(m, o, y, [(r * .28, -r * .95), (r * .36, -r * .3), (r * .36, r * .45), (r * .30, r * .85), (r * .08, r * 1.1)], z, 6, .5, mat, tone(.62, tint)); P, W, N = _roll(); SEC = ((-1, -.05), (-.55, .30), (0, .02), (.55, .30), (1, -.05), (0, -.45))
    for i in range(n):
        a = (i - (n - 1) / 2) * math.tau / n; c, s = math.cos(a), math.sin(a); g = z + (i % 2) * r * .22
        if c < -.5: continue
        if small: tube(m, [(o + r * k * q * c, y + r * k * q * s, g + r * h) for q, h in CURLS[::2] + CURLS[-1:]], [r * k * e for e in (.20, .34, .26, .16)], mat, 4, True, tint, 1., (-s, c, 0)); continue
        v, t = [], []
        for (q, h), w, (nx, nz) in zip(P, W, N):
            for e, f in SEC: x = r * k * (q + nx * f * w); v.append((o + x * c - r * k * e * w * s, y + x * s + r * k * e * w * c, g + r * (h + nz * f * w))); t.append(tone(1. if f > .1 else .58 if e == 0 else .80, tint))
        j = len(SEC); m.add(v, [[b_ * j + d, b_ * j + (d + 1) % j, (b_ + 1) * j + (d + 1) % j, (b_ + 1) * j + d][::-1] for b_ in range(len(P) - 1) for d in range(j)] + [[(len(P) - 1) * j + d for d in range(j)][::-1]], mat, True, t)
def sheet(m, name, B, s, t, depth, face, tint=WHITE, keep=None, edge=True):
    """Relief picture on a curved surface: B its points [along][across], s and t their places in the motif, depth in metres, face: a direction the front looks to. keep(centre): which cells to draw."""
    B = np.asarray(B, float); n, j = B.shape[:2]; N = np.cross(np.gradient(B, axis=0), np.gradient(B, axis=1)); N /= np.linalg.norm(N, axis=2)[..., None] + 1e-9; turn = (N * np.asarray(face, float)).sum() < 0; N = -N if turn else N; S_, T_ = np.meshgrid(s, t, indexing='ij'); h = X.sample(name, S_, np.clip(T_, .02, .98))
    if edge: h = h * np.where((T_ < .001) | (T_ > .999), 0, 1)
    u0, v0, u1, v1 = X.BOX[name]; V = B + N * (h * depth)[..., None]; f = [[i * j + a, (i + 1) * j + a, (i + 1) * j + a + 1, i * j + a + 1] for i in range(n - 1) for a in range(j - 1)]
    if keep: c = V.reshape(-1, 3); f = [q for q in f if keep(*c[q].mean(0)[1:])]
    m.add(V.reshape(-1, 3).tolist(), [q[::-1] for q in f] if turn else f, 'relief', True, [tone(.80 + .24 * min(x, .84), tint) for x in h.ravel()], np.c_[(u0 + (u1 - u0) * S_).ravel(), (v0 + (v1 - v0) * (.012 + .976 * T_)).ravel()].tolist())
def band(m, line, w, tilt=0., tint=WHITE, step=.98, seed=0, name=None, depth=.17, rows=6):
    """Carved strip along 3D points in the plane of the wall (scroll, vine or the vases of a jamb). w: width; tilt: lean of its face towards the opening."""
    name = name or ('vine' if seed % 2 else 'scroll'); p = np.asarray(line, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(3, round(s[-1] / w * rows)); t = np.linspace(0, s[-1], n + 1); q = np.stack([np.interp(t, s, p[:, i]) for i in range(3)], -1); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; b = np.c_[0 * t, d[:, 2], -d[:, 1]]; B = np.c_[0 * t + math.sin(tilt), b[:, 1:] * math.cos(tilt)]; e = np.linspace(-.5, .5, 7); u0, v0, u1, v1 = X.BOX[name]
    sheet(m, name, q[:, None] + B[:, None] * (e * w * 1.02)[None, :, None], t / (w * (u1 - u0) / (v1 - v0)) + seed * .377, e + .5, w * depth, (1, 0, 0), tint)
def drum(m, name, o, y, prof, depth, s0=0., s1=1., n=18, half=1.9, tint=WHITE):
    """Relief round a turned shape [(radius, z)...]; s0 to s1: how much of the strip goes once round; only the front is drawn."""
    a = np.linspace(-half, half, n + 1); z = np.array([q[1] for q in prof], float); k = np.linspace(0, 1, max(5, len(prof))); g = np.interp(k, np.linspace(0, 1, len(prof)), [q[0] for q in prof]); z = np.interp(k, np.linspace(0, 1, len(prof)), z)
    sheet(m, name, np.stack([o + np.cos(a)[:, None] * g, y + np.sin(a)[:, None] * g, 0 * a[:, None] + z], -1), s0 + (s1 - s0) * (a / math.tau + .5), k, depth, (1, 0, 0), tint, edge=False)
def plate(m, name, o, y0, y1, z0, z1, depth, keep=None, cell=.06, s=None, tint=WHITE):
    """Flat relief in a field; without s the strip runs on at its own scale."""
    n, j = max(3, round((y1 - y0) / cell)), max(3, round((z1 - z0) / cell)); a, b, c, d = X.BOX[name]; s = s or (y0 / ((z1 - z0) * (c - a) / (d - b)), y1 / ((z1 - z0) * (c - a) / (d - b))); y, z = np.linspace(y0, y1, n + 1), np.linspace(z0, z1, j + 1); sheet(m, name, np.stack([np.full((n + 1, j + 1), o), *np.meshgrid(y, z, indexing='ij')], -1), np.linspace(*s, n + 1), np.linspace(0, 1, j + 1), depth, (1, 0, 0), tint, keep, False)
def ground(m, a, b, mat='dressed', tint=SHADE):
    """Dark strip between two lines of 3D points, behind a band."""
    n = len(a); m.add([tuple(q) for q in a] + [tuple(q) for q in b], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], mat, True, tint)
def bracket(m, o, y, z, w, h, back=.3, tint=WHITE):
    """Heavy console: stepped eight-sided plate, rope, bowl of deep leaves, knot below; top at z."""
    r = w / 2; loft(m, o, y, [(r * .84, -h * .34), (r * .98, -h * .27), (r * .98, -h * .20), (r * .90, -h * .17), (r * .90, -h * .10), (r * 1.10, -h * .05), (r * 1.10, 0)], z, 8, .5, 'dressed', tint); rope(m, [(o + r * .96 * math.cos(a), y + r * .96 * math.sin(a), z - h * .135) for a in np.linspace(-1.75, 1.75, 11)], max(r * .10, .022))
    drum(m, 'vine', o, y, [(r * .22, z - h * .90), (r * .56, z - h * .80), (r * .82, z - h * .62), (r * .92, z - h * .46), (r * .84, z - h * .32)], r * .20, .1 + w % .3, .1 + w % .3 + .5, 16, tint=tint); bush(m, o, y, z - h * .92, r * .34, 1., 'dressed', tint)
def twisted(m, o, y, z0, z1, r, tint=WHITE, turns=None):
    """Pillar under a figure: stepped foot, round shaft in two drums with sharp winding fillets and a flower in every field (photo 1424)."""
    h = z1 - z0; b = min(h * .20, r * 4); loft(m, o, y, [(r * 1.8, 0), (r * 1.8, b * .30), (r * 1.55, b * .36), (r * 1.55, b * .70), (r * 1.72, b * .76), (r * 1.72, b * .86), (r * 1.1, b)], z0, 8, .5, 'dressed', tint); L_ = h - b; za = z0 + b; turns = turns or L_ / (r * 13)
    k = max(8, int(turns * 16)); f = np.linspace(0, 1, k + 1); S = ((-.27, .90, .62), (-.21, 1.15, 1), (.21, 1.15, 1), (.27, .90, .62), (.785, .80, .44), (math.pi / 2 - .27, .90, .62))      # four flat fillets with steep sides winding round, a real hollow between them; every flank has its own points, so its edges stay sharp
    for g in range(4):
        for (a0, r0, t0), (a1, r1, t1) in zip(S, S[1:]):
            a = np.array([a0, a1]) + g * math.tau / 4 + (turns * math.tau * f)[:, None]; R = r * np.array([r0, r1]); show = np.cos(a.mean(1)) > -.85; m.add(np.stack([o + R * np.cos(a), y + R * np.sin(a), np.broadcast_to((za + L_ * f)[:, None], a.shape)], -1).reshape(-1, 3).tolist(), [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(k) if show[i] or show[i + 1]], 'dressed', True, [tone(q, tint) for _ in f for q in (t0, t1)])
    for e in np.arange(.06, 1, r * 2.6 / L_):
        for g in range(4):
            a = turns * math.tau * e + (g + .5) * math.tau / 4
            if math.cos(a) > .0: foil(m, (o + r * .80 * math.cos(a), y + r * .80 * math.sin(a), za + L_ * e), (math.cos(a), math.sin(a), 0), r * .40, 0, tint, True, .6)
    for e in (.52, .97): loft(m, o, y, [(r * .9, -r * .3), (r * 1.28, -r * .12), (r * 1.28, r * .12), (r * .9, r * .3)], za + L_ * e, 12, .5, 'dressed', tint)
def _ring(o, y, r, z, n=8): return [(o + r * math.cos((i + .5) * math.tau / n), y + r * math.sin((i + .5) * math.tau / n), z) for i in range(n)]
def canopy(m, o, y, z, w, h, tint=WHITE, tiers=2, spire_=True):
    """Canopy as one carved block: cusped arches round its lower edge, drum over drum of gables and leaves, knots of rolled leaves on top. z = lower edge, h = whole height."""
    r = w / 2; tall = h * (.62 if spire_ else 1.); n = max(1, min(3, round(tall / (r * 1.25)))) if tiers > 1 else 1; Q = (1., .80, .62)[:n]; f = tall / sum(Q); zz = z; u = r * .50; m.add(_ring(o, y, r * 1.02, z + u * .55), [list(range(8))[::-1]], 'dressed', tint=tone(.30, tint)); lite = w < .5
    for i in (-1, 0, 1) if lite else (-2, -1, 0, 1, 2):
        a = i * math.pi / 4; c, s = math.cos(a), math.sin(a); g = r * .99 * math.tan(math.pi / 8); A = lambda e, zq: (o + r * .97 * c - e * g * s, y + r * .97 * s + e * g * c, z + zq); tube(m, [A(e, u * b) for e, b in ((-1., -.12), (-.86, .30), (-.46, .62), (0, .86), (.46, .62), (.86, .30), (1., -.12))], r * .10, 'dressed', 5, False, tint); ball(m, A(1, -u * .10), r * .13, 'dressed', 6, 4, tint); i == -2 and ball(m, A(-1, -u * .10), r * .13, 'dressed', 6, 4, tint)
    for i, q in enumerate(Q):
        R, t = r * q, f * q; b = u * .5 if not i else 0; drum(m, 'leafy', o, y, [(R * .90, zz + b), (R * .92, zz + t * .92)], R * .20, .0625 * i, (.5 if w < .72 else .75) + .0625 * i, 20 if not lite else 14, tint=tint); loft(m, o, y, [(R * .90, t * .86), (R * 1.08, t * .91), (R * 1.08, t * .97), (R * .80, t)], zz, 8, .5, 'dressed', tint)
        for j in (-1, 0, 1): a = j * math.pi / 4; i < n - 1 and bush(m, o + R * .93 * math.cos(a), y + R * .93 * math.sin(a), zz + t * 1.05, R * .22, 1., 'dressed', tint, 3)
        zz += t
    if spire_: k = h - tall; R = min(r * Q[-1] * .95, k * .42); loft(m, o, y, [(R * .62, 0), (R * .30, k * .8), (.01, k)], zz, 6, .5, 'dressed', tone(.8, tint)); [bush(m, o, y, zz + k * e, R * q, 1., 'dressed', tint, 4 + (e < .3)) for e, q in ((.18, 1.), (.52, .70), (.83, .46))]
def pinnacle(m, x, y, z, r, h, base=.0, mat='dressed', tint=WHITE, k=.45):
    """Stout pinnacle with rolled leaves on its edges and a knob."""
    base and loft(m, x, y, [(r, 0), (r, base)], z, 8, .5, mat, tint); z += base; loft(m, x, y, [(r, 0), (r * 1.5, r * .5), (r * 1.5, r * .9), (r * 1.0, r * 1.3), (r * .34, h * .80), (r * .60, h * .86), (r * .50, h * .94), (.01, h)], z, 6, .5, mat, tint)
    for i, t in enumerate((.14, .34, .54)): [leaf(m, x + r * (.9 - .6 * t) * math.cos(a), y + r * (.9 - .6 * t) * math.sin(a), z + h * t, a, h * .62 * (1 - .5 * t), mat, tint) for a in np.arange(4) * math.pi / 2 + i * .5 if math.cos(a) > -.8]
def gable(m, o, y, z, w, h, deg, tint=WHITE):
    """Small leafy arch in front of a shaft: two thick bows, a leaf between them, a knob on top; looks towards deg."""
    g = Mesh(); tube(g, [(.02, w * e, h * b) for e, b in ((-.5, 0), (-.46, .22), (-.26, .42), (0, .62), (.26, .42), (.46, .22), (.5, 0))], w * .085, 'dressed', 5, True, tint); foil(g, (.0, 0, h * .24), (1, 0, 0), w * .30, 1.57, tint, False, .5); leaf(g, 0, 0, h * .55, 0, h * 1.5, 'dressed', tint); g.v = [(a + w * .62, b, c + z) for a, b, c in g.v]; out(m, g, (o, y), deg)
def candelabrum(m, o, y, z0, z1, w, tint=WHITE):
    """Upright of a jamb: vase over vase, leaves, medallions (photo 1424)."""
    band(m, [(o, y, z0), (o, y, z1)], w, 0., tint, name='urns', depth=.09); [box(m, o - .01, o + w * .07, y + e * w * .50 - w * .045, y + e * w * .50 + w * .045, z0, z1, 'dressed', 0, False, tint) for e in (-1, 1)]      # shallow, between two plain fillets: reads as a framed panel, not as noise
def wing(m, o, y, z, s, k, lift=1.1, tint=WHITE):
    """Angel's wing, k metres long, rising to the side s: thick front edge, two rows of long feathers that lie side by side and hang from it."""
    A = lambda t: (y + s * k * (.62 * t * math.cos(lift) + .10 * math.sin(3.1 * t)), z + k * (.72 * t * math.sin(lift) + .06 * math.sin(3.1 * t))); tube(m, [(o + .05 * k * math.sin(3.1 * t), *A(t)) for t in np.linspace(0, 1, 7)], [k * e for e in (.05, .075, .08, .075, .07, .06, .03)], 'dressed', 6, True, tint)
    for row, (n, l, d) in enumerate(((7, .62, 0), (6, .34, .035))):
        for i in range(n): t = .08 + .92 * i / (n - 1); a = lift - 1.05 + .75 * t; p = A(t); q = k * l * (.55 + .45 * t); c, h = s * math.cos(a), math.sin(a); tube(m, [(o + d * k, *p), (o + (d + .03) * k, p[0] + q * .6 * c, p[1] + q * .6 * h), (o + d * k * .6, p[0] + q * c, p[1] + q * h)], [k * .055, k * .085, k * .045], 'dressed', 5, True, tone(1 - .10 * (i % 2) - .08 * (1 - row), tint), .5)
def panels(m, line, w, tilt, step=.56, tint=WHITE):
    """Carved plaques stacked up a splayed reveal, w wide, each with two leaves (photo 280)."""
    p = np.asarray(line, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, round(s[-1] / step)); h = s[-1] / n; at = lambda t: np.array([np.interp(t, s, p[:, i]) for i in range(3)])
    for i in range(n):
        c, d = at((i + .5) * h), at((i + .9) * h) - at((i + .1) * h); d /= np.linalg.norm(d); b = np.array([0, d[2], -d[1]]); N = np.array([math.cos(tilt), 0, 0]) - b * math.sin(tilt); B = np.array([math.sin(tilt), 0, 0]) + b * math.cos(tilt); u = np.cross((0, 0, 1.), N); u /= np.linalg.norm(u); f = lambda g: math.atan2(g @ np.cross(N, u), g @ u)
        V = [c + d * h * .43 * x + B * w * .46 * y - N * .01 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; T = [c + d * (h * .43 - .02) * x + B * (w * .46 - .02) * y + N * .085 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q = [[k, (k + 1) % 4, 4 + (k + 1) % 4, 4 + k] for k in range(4)] + [[4, 5, 6, 7]]; q = q if np.cross(V[1] - V[0], V[2] - V[1]) @ N > 0 else [k[::-1] for k in q]; m.add([tuple(k) for k in V + T], q, 'dressed', tint=[tone(.5, tint)] * 4 + [tone(.86, tint)] * 4)
        if i % 2: foil(m, c + N * .085, N, min(w, h) * .46, 0, tint, True, .8)
        else: [foil(m, c + N * .085 + d * h * .20 * e, N, min(w * .5, h * .27), f(d * e), tint, False, .9) for e in (-1, 1)]
def curve(p, n):
    """n even steps along a smooth line through a few points (any number of columns)."""
    p = np.asarray(p, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); u = np.linspace(0, 1, 12, endpoint=False)[:, None]; P = np.vstack([*[.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) for a, b, c, d in zip(q, q[1:], q[2:], q[3:])], p[-1:]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, i]) for i in range(P.shape[1])], -1)
def on(o): return lambda y, z, h: np.stack(np.broadcast_arrays(o + h, y, z), -1)      # a flat field at depth o, for strap, acanthus and quills
def strip(m, at, c, w, sec, shade, lean=0.):
    """Section [(across -1 to 1, height)...] drawn along the middle line c, w half its width; at(y, z, h) puts it on the ground it lies on; lean: how far the edges run ahead of the middle."""
    d = np.gradient(c, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; e, h = np.moveaxis(np.broadcast_to(sec, (len(c), *np.shape(sec)[-2:])), -1, 0); W = np.broadcast_to(w, len(c))[:, None]; E = np.abs(e) * W * lean; P = at(c[:, :1] - d[:, 1:] * e * W + d[:, :1] * E, c[:, 1:] + d[:, :1] * e * W + d[:, 1:] * E, h); r, n = P.shape[:2]; m.add(P.reshape(-1, 3).tolist(), [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j][::-1] for i in range(r - 1) for j in range(n - 1)], 'dressed', True, [tone(k) for k in np.broadcast_to(shade, (r, n)).ravel()])
def strap(m, at, p, w, h, n=18):
    """Broad scroll with two sharp raised edges and a deep hollow between them, ending in a coil (photo 1611)."""
    c = curve(p, n); W = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w); strip(m, at, c, W, [(-1, -.02), (-.92, h), (-.55, h), (0, h * .30), (.55, h), (.92, h), (1, -.02)], [.45, 1, .95, .55, .95, 1, .45])
def coil(c, r0, r1, a0, a1, n=7): t = np.linspace(0, 1, n); a = a0 + (a1 - a0) * t; r = r0 + (r1 - r0) * t; return [(c[0] + q * math.cos(b), c[1] + q * math.sin(b)) for q, b in zip(r, a)]
def acanthus(m, at, p, w, h, lobes=4):
    """Leaf with forward lobes, a sunk middle rib, raised edges and a tip that rolls up."""
    n = lobes * 5 + 1; c = curve(p, n); t = np.linspace(0, 1, n); q = (t * lobes) % 1; b = np.array([.42, .80, 1., .96, .70])[np.arange(n) % 5]; W = w * np.sin(np.pi * (.16 + .78 * t ** .8)) ** .7 * b; H = h * (.62 + .38 * b + 1.6 * np.clip(t - .75, 0, 1))[:, None]; e = np.array([-1, -.80, -.30, 0, .30, .80, 1]); k = np.array([-.1, .95, .80, .22, .80, .95, -.1]); strip(m, at, c, W, np.stack([e + 0 * H, k * H], -1), np.array([.45, 1, .85, .40, .85, 1, .45]) * (.55 + .45 * b)[:, None], 1.1)
def quills(m, at, A, B, n, h, rows=((1., 0., 1.),), w=1.):
    """Wing: feathers side by side from the root line A to the tips B. rows: (length, lift, how many of n) from the long ones below to the short ones on top. Each overlaps the next like a shingle, so every edge is sharp."""
    for l, up, k in rows:
        g = max(2, round(n * k)); a, b = curve(A, g), curve(B, g); gap = np.hypot(*np.diff(a + (b - a) * l, axis=0).T).mean(); g0 = np.hypot(*np.diff(a, axis=0).T).mean()
        for i in range(g): u = np.array([0, .45, .84, .95, 1.])[:, None]; strip(m, at, a[i] + (b[i] - a[i]) * l * u, np.interp(u[:, 0], [0, .45, .84, .95, 1], [g0 * w, (g0 + gap) / 2 * w, gap * w, gap * w * .74, gap * w * .22]), [(-1, -.01 + up), (-.84, h + up), (-.10, h * .72 + up), (.04, h * .42 + up), (1, .1 * h + up)], [.40, 1, .92, .66, .82])
def rosette(m, o, y, z, r, d=.05):
    """Round boss: rim, dark ground, five petals (the ends of the scrolls in 1611)."""
    a = np.linspace(0, math.tau, 17); P = [(o + h, y + r * q * math.cos(b), z + r * q * math.sin(b)) for q, h in ((1., -.12), (1.04, d * .7), (.90, d), (.80, d * .3), (0, d * .3)) for b in a]; m.add(P, [[i * 17 + j, i * 17 + j + 1, (i + 1) * 17 + j + 1, (i + 1) * 17 + j] for i in range(4) for j in range(16)], 'dressed', True, [tone(k) for k in (.7, 1, 1, .4, .4) for _ in a]); [ball(m, (o + d * .5, y + r * q * math.cos(b), z + r * q * math.sin(b)), (d * .75, r * .26, r * .26), 'dressed', 6, 3, tone(1. if q else .85)) for q, b in [(0, 0)] + [(.46, k * math.tau / 5 + .3) for k in range(5)]]
def child(m, o, y, z, r, tilt=0.):
    """Chubby child's face with curls, r half its height, looking out of the wall and a little down; tilt turns it in the plane of the wall."""
    n, j = 17, 13; b = np.linspace(.12, math.pi - .1, j)[:, None]; a = np.linspace(-1, 1, n)[None]; a = 1.95 * (.65 * a + .35 * a ** 3); X_, Y_, Z_ = np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), -np.cos(b) + 0 * a; g = lambda ca, cz, wa, wz: np.exp(-((a - ca) / wa) ** 2 - ((Z_ - cz) / wz) ** 2); two = lambda f: f(1) + f(-1)
    eye, mouth = two(lambda s: g(s * .42, .10, .20, .13)), g(0, -.47, .30, .055); d = .30 * g(0, -.14, .15, .17) - .20 * eye + .10 * two(lambda s: g(s * .42, .33, .30, .08)) + .13 * two(lambda s: g(s * .55, -.28, .28, .22)) + .12 * g(0, -.37, .24, .06) - .16 * mouth + .10 * g(0, -.59, .20, .06) + .10 * g(0, -.80, .3, .14)
    P = np.stack([(.92 + d) * X_, (.86 + .5 * np.abs(d)) * Y_, Z_], -1); T = np.clip(1 - .75 * eye - .55 * mouth, .3, 1); t = Mesh(); t.add(P.reshape(-1, 3).tolist(), [[i * n + k, i * n + k + 1, (i + 1) * n + k + 1, (i + 1) * n + k] for i in range(j - 1) for k in range(n - 1)], 'dressed', True, [tone(k) for k in T.ravel()])
    [ball(t, (.10 + .16 * (i % 2), 1.0 * math.sin(w), .10 + .98 * math.cos(w)), (.26, .25, .24), 'dressed', 6, 4, tone(.80 if i % 2 else 1)) for i, w in enumerate(np.linspace(-1.9, 1.9, 9))]; [ball(t, (.60, .34 * e, .74), (.20, .24, .17), 'dressed', 6, 4, tone(.92)) for e in (-1, 0, 1)]      # curls round the face, three on the brow
    c, q = math.cos(tilt), math.sin(tilt); m.join(_turned(t, r, c, q), (o, y, z))
def _turned(t, k, c, q): t.v = [((a + .16 * e) * k, (b * c - e * q) * k, (b * q + e * c) * k) for a, b, e in t.v]; return t
def capital(m, o, y, z0, z1, w0, w1, o1, leaf=.035):
    """Bell that widens upwards, three acanthus leaves round its foot, two coils under the corners. w0, w1: half width below and above, o, o1: its front below and above."""
    column(m, [(.0, y - w0), (o, y - w0), (o, y + w0), (.0, y + w0)], z0, z1, 'dressed', tone(.6), False, [(.0, y - w1), (o1, y - w1), (o1, y + w1), (.0, y + w1)]); k = (z1 - z0); lift = lambda yy, zz, h: on(o)(yy, zz, h + (o1 - o) * (np.asarray(zz) - z0) / k); d = w1 - w0
    for e in (-1, 0, 1): acanthus(m, lift, [(y + e * w0 * .9, z0), (y + e * (w0 + d * .2), z0 + k * .4), (y + e * (w0 + d * .5), z0 + k * .75)], w0 * .62, leaf, 2)
    for e in (-1, 1): r = k * .24; strap(m, lift, [(y + e * w0 * .25, z0 + k * .45), (y + e * w0 * .8, z0 + k * .80), *coil((y + e * w1 * .82, z1 - r), r, r * .28, math.pi / 2, math.pi / 2 - e * 5.2, 6)], [k * .06, k * .085, k * .04], leaf * 1.4, 13)
