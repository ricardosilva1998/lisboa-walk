# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs: mansard slopes with real canal tiles as instanced panels, hips, shallow upper roofs with plain ribs, dormers, the eave rail of S1."""
from openings import *
def around(s0, s1, d, sides, o=0):
    """Plan path along a front, going round the corner where the house has a free side."""
    return ([(s0, o - d)] if 'E' in sides else []) + [(s0, o), (s1, o)] + ([(s1, o - d)] if 'W' in sides else [])
def lift(prof, dz=0, brk=0): return [(a, z + dz + brk * min(1, max(0, (z - 15.7) / 2))) for a, z in prof]
PITCH, ROW = .22, .40
def tile_mesh(prof, ys, seed, bounds=None, m=None, row=ROW):
    """Canal tiles on a curved slope: cover tiles with a pan between them, one column at each of ys; prof (o, z) from the eave up. bounds: functions of z giving the least and greatest s (hips): what lies beyond is pressed onto the edge."""
    m = m or Mesh(); r = random.Random(seed); p = np.array(prof, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; at = lambda t: np.array([np.interp(t, L, p[:, 0]), np.interp(t, L, p[:, 1])]); n = max(1, round(L[-1] / row)); h = L[-1] / n
    def add(v, f, mat, tint):
        if bounds:
            w = [min(max(y, bounds[0](z)), bounds[1](z)) for _, y, z in v]
            if max(abs(a - q[1]) for a, q in zip(w, v)) > PITCH * 1.2 or np.ptp(w) < .012: return
            v = [(q[0], a, q[2]) for a, q in zip(w, v)]
        m.add(v, f, mat, True, tint)
    for y in ys:
        for i in range(n):
            t0, t1 = i * h - .03, min(L[-1], (i + 1) * h + .03); a, b = at(max(0, t0)), at(t1); d = (b - a) / np.linalg.norm(b - a); u = np.array([-d[1], d[0]]) * (1 if d[0] < 0 else -1); u = u if u[1] > 0 else -u; a = a + d * min(0, t0); e = r.gauss(0, .006); k = r.uniform(.72, 1.14) * r.choice((1, 1, 1, 1, .72, .55)); c = r.uniform(-.10, .10); c = (k * (1 + c * .5), k * (1 - c), k * (1 - 2 * c)); c = (.80 * k, 1.25 * k, 1.9 * k) if r.random() < .06 else c      # old and new tiles side by side, now and then one grey with lichen
            q = lambda c, up, s: (float(c[0] + u[0] * up), y + e + s, float(c[1] + u[1] * up)); ring = lambda c, rr, up: [q(c, up + rr * .8 * math.sin(w), -rr * math.cos(w)) for w in (0, 1.05, 2.09, 3.14)]
            A, B = ring(a, .082, .045), ring(b, .066, .012); add(A + B, [[j, j + 1, j + 5, j + 4] for j in range(3)], 'clay', c); add([q(a, .02, PITCH * .3), q(a, .02, PITCH * .7), q(b, .0, PITCH * .3), q(b, .0, PITCH * .7)], [[0, 1, 3, 2]], 'clay', (.6, .6, .6))
            if i == 0: add([(o - .015 * d[0], s, z - .015 * d[1]) for o, s, z in A], [[3, 2, 1, 0]], 'plaster', (.9, .9, .9))      # lime in the tile ends at the eave
    return m
def tiles(u, name, prof, left, right, seed=1, row=ROW):
    """A tiled slope between two edges: whole panels as instances, the columns along sloping edges made to fit."""
    zz = np.linspace(prof[0][1], prof[-1][1], 9); a, b = max(map(left, zz)), min(map(right, zz)); W = 8 * PITCH; n = max(0, int((b - a) / W)); c = (a + b) / 2 - n * W / 2
    P = [tile_mesh(prof, [(i + .5) * PITCH for i in range(8)], seed + k, row=row) for k in range(2)]
    for i in range(n): u.put(f'tiles_{name}_{i % 2}', P[i % 2], 0, c + i * W, 0)
    lo, hi = min(map(left, zz)), max(map(right, zz)); ys = [c - (i + .5) * PITCH for i in range(math.ceil((c - lo) / PITCH) + 1)] + [c + n * W + (i + .5) * PITCH for i in range(math.ceil((hi - c - n * W) / PITCH) + 1)]; tile_mesh(prof, ys, seed + 5, (left, right), u['tiles'], row)
EAVE = [(.05, -.195), (-.37, -.105)]                       # one row of tiles along an upper eave: o, z from the edge
def eave(u, s0, s1, o, z, ang=0, name='eave'):
    """Row of tile ends along an eave, from s0 to s1 in the frame turned by ang."""
    W = 8 * PITCH; m = tile_mesh(EAVE, [(i + .5) * PITCH for i in range(8)], 31); L = abs(s1 - s0); n = max(1, round(L / W)); c, k = math.cos(math.radians(ang)), math.sin(math.radians(ang)); k_ = Unit()
    for i in range(n): k_.put(name, m, o, s0 + i * L / n, z, 0, L / n / W)
    return k_ if ang else u.join(k_)
def ribs(m, f, w, tl=0, tr=0, pitch=PITCH, amp=.045):
    """Shallow tiled slope as plain ribs. f(x, t): point at x along the eave and height share t; tl, tr: how far the hips cut in at the top."""
    n = max(2, round(w / pitch)); e = np.linspace(0, w, 2 * n + 1); top = [min(1, x / tl if tl else 1, (w - x) / tr if tr else 1) for x in e]; up = lambda p, i: (p[0], p[1], p[2] + amp * (i % 2)); a = [up(f(x, 0), i) for i, x in enumerate(e)]; b = [up(f(x, t), i) for i, (x, t) in enumerate(zip(e, top))]; strip(m, a, b, 'clay', True, (.9, .9, .9))
def corrugated(m, prof, left, right, pitch=PITCH, amp=.05):
    """Steep slope as plain ribs between two sloping edges: a fifth of the triangles of `tiles`, for houses seen from afar."""
    ys = np.arange(min(left(z) for _, z in prof), max(right(z) for _, z in prof) + pitch, pitch / 2); R = [[(o + amp * (i % 2), min(max(y, left(z)), right(z)), z + amp * .5 * (i % 2)) for i, y in enumerate(ys)] for o, z in prof]; [strip(m, a, b, 'clay', True) for a, b in zip(R, R[1:])]
def ridge(m, pts, r=.10, fine=True): tube(m, pts, r, 'clay', 6 if fine else 4, fine, (.95, .95, .95)); fine and tube(m, [(a, b, z - r * .55) for a, b, z in pts], r * 1.25, 'mortar', 4, tint=(.36, .32, .27))      # bedded in lime mortar
def hipped(u, s0, s1, d, z, peak, o=0, plain=False):
    """Shallow upper roof: front hip up to the peak, ridge running back; ribs, hips and a row of tile ends."""
    m = u['wall']; ps, po, pz = -peak[0], peak[1], peak[2]; B = -d + o; v = [(o, s0, z), (o, s1, z), (B, s1, z), (B, s0, z), (po, ps, pz), (B, ps, pz)]
    if plain: m.add(v, [[0, 1, 4], [1, 2, 5, 4], [3, 0, 4, 5], [2, 3, 5]], 'clay'); return
    m.add(v, [[2, 3, 5]], 'plaster'); D = o - B; q = o - po
    ribs(m, lambda x, t: (o + (po - o) * t, s0 + x, z + (pz - z) * t), s1 - s0, ps - s0, s1 - ps); ribs(m, lambda x, t: (o - x, s1 + (ps - s1) * t, z + (pz - z) * t), D, q, 0); ribs(m, lambda x, t: (B + x, s0 + (ps - s0) * t, z + (pz - z) * t), D, 0, q)
    for a in (v[0], v[1], v[5]): ridge(m, [(a[0], a[1], a[2] + .05), (po, ps, pz + .05)])
def mansard(u, key, h, s0, s1, d, o, dz, tiled):
    """Steep slope with its upper cornice and the shallow roof above."""
    m = u['wall']; r0, r1 = (-x for x in h.get('roof', h['x'])); brk = h.get('brk', 0); dy = h.get('dy', 0); top = h.get('top', h['hip']); e1 = -h['end'] if 'end' in h else r1; k = len(m.v); sl = lift(SLOPE, dz, brk); full = lambda q: q + [(-1.3, q[-1][1]), (-1.3, q[0][1])]; mould(m, around(r0, -h['x'][1] if 'end' in h else r1, d, h['hip'], o), full(sl), 'clay', caps=True)      # closed at the back, or the end caps cut across the hollow slope
    if 'end' in h: mould(m, [(-h['x'][1], o), (e1, o)], full([q for q in sl if q[1] > 16.1]), 'clay', caps=True)      # S2 runs on behind the pediment, without its eave
    up = lift(UPPER, dz, brk + dy); mould(m, around(r0, r1, d, top, o), up[:6], 'plaster', caps=True); mould(m, around(r0, r1, d, top, o), up[5:], 'clay', caps=True); i = -UPPER[-1][0]; ze = up[-1][1]; solid(m, r0 + 1.1 * ('E' in top), r1 - 1.1 * ('W' in top), o - d, o - 1.1, 15.6, ze); c = (r0 + r1) / 2; lean = h.get('lean', (0, 0))
    rise = lambda z: max(0, min(1, (z - 15.7) / (ze - 15.7))) ** .5; W = lambda a, s, z: (a, s - (s - c) / (r1 - c) * rise(z) * lean[int(s > c)], z)
    for q, (a, s, z) in enumerate(m.v[k:], k): m.v[q] = W(a, s, z)
    w = Unit(); hipped(w, W(0, r0 + i * ('E' in top), ze)[1], W(0, r1 - i * ('W' in top), ze)[1], d - i, ze, h['peak'], o - i, not tiled); m.join(w['wall'])
    if not tiled: return
    n = next(q for q, (a, z) in enumerate(sl) if z > 15.61); pr = [(a - .05, z - .06) for a, z in sl[n:]]; pr[0] = (pr[0][0] + .09, pr[0][1] - .05); A = lambda z: float(np.interp(z, [b for _, b in pr], [a for a, _ in pr]))
    edge = lambda z, g: (r0 - A(z) if 'E' in h['hip'] else r0) if g < 0 else (e1 + A(z) if 'W' in h['hip'] else e1 if 'end' not in h else min(e1, -h['x'][1] + max(0, z - 15.95) * 4)); L = lambda z: W(0, edge(z, -1), z)[1]; R = lambda z: W(0, edge(z, 1), z)[1]; pr = [(o + a, z) for a, z in pr]; corrugated(u['tiles'], pr[::2], L, R) if h.get('plain') else tiles(u, key, pr, L, R, 11)
    s = up[-2]; f = o + s[0]; s2, s3 = r0 - s[0] * ('E' in top), r1 + s[0] * ('W' in top); eave(u, W(0, s2, ze)[1], W(0, s3, ze)[1], f, s[1])
    for g, side in ((-1, 'E'), (1, 'W')):
        if side not in top: continue
        x = r0 if g < 0 else r1; q = [(o + a, W(0, x + g * a, z)[1], z + .05) for a, z in sl[n:]]
        if side in h['hip']: ridge(m, q, .09)
        if side in h.get('free', '') or side in 'W' and 'end' in h:      # the slope down the side street, drawn facing it: along it t = the way to the right, 0 at the front corner
            y = W(0, s2 if g < 0 else s3, ze)[1]; D = d - .1; near = 5.28; k_ = eave(None, *((0, near) if g > 0 else (-near, 0)), 0, s[1], 90 * g); tube(k_['tiles'], [(-.03, g * near, s[1] - .02), (-.03, g * D, s[1] - .02)], .075, 'clay', 5); u.join(k_, 90 * g, f, y)      # tile ends only near the square, a plain roll further back
            if side in h['hip']: ps = [(a + g * (W(0, x + g * a, z)[1] - (x + g * a)), z) for a, z in [(p[0] - o, p[1]) for p in pr]]; F = Unit(); at = lambda z: float(np.interp(z, [b for _, b in pr], [a for a, _ in pr])) - o; ends = ((lambda z: -at(z)) if g > 0 else (lambda z: -D), (lambda z: D) if g > 0 else (lambda z: at(z))); corrugated(F['tiles'], ps[::2], *ends) if h.get('plain') or key == 'S4' else tiles(F, f'{key}_side', ps, *ends, 21, .8); u.join(F, 90 * g, o, x)

# ---------------------------------------------------------------- dormers
def dormer(u, x, kind, w, z0, z1, of, zb, zt, o=0, back=1.6, code='', dx=0, fine=True):
    """Body, own little cornice or gable, window. up: tiles running up under the main eave; cap: hipped tile cap; curved: lead with a round head; gable: grey zinc with a pointed front."""
    m = u['wall']; s = -x; a = w / 2; f = o + of; sw = s - dx; lead = kind in ('curved', 'gable'); mat = 'lead' if lead else 'violet' if kind == 'lilac' else 'plaster'; tile = 'clay' if kind == 'lilac' else mat; ww = {'gable': .84, 'curved': .92, 'deep': 1.10}.get(kind, .94); b = ww / 2; rise = .13 if kind == 'curved' else 0; body = z1 - {'up': .42, 'cap': .22, 'deep': .62, 'curved': .02, 'gable': .56, 'lilac': .52}[kind]
    D = f - (.16 if code in GLASS else .5); solid(m, s - a, s + a, f - back, D, z0, body, mat)
    for q in ((s - a, sw - b, z0, body), (sw + b, s + a, z0, body), (sw - b, sw + b, z0, zb), (sw - b, sw + b, zt, body)): box(m, D, f, *q, mat)
    if rise: prism(m, [(s - b, zt - rise)] + arc(s - b, s + b, zt - rise, rise, 6)[1:-1] + [(s + b, zt - rise), (s + b, zt), (s - b, zt)], D, f, mat)
    n, k, panes = joinery(ww, round(zt - zb, 2), rise, 0, 2, 0, frame='white' if lead or kind == 'deep' else 'green'); u.put(n, k, f - .06, sw, zb); [u['glass'].add([(f - .12, sw + p, zb + q) for p, q in g], [[0, 1, 2, 3]], GLASS.get(code, 'shopglass'), uv=look_in(g, ww, zt - zb, round(sw * 100))) for g in panes]
    if code not in GLASS: k = Unit(); dress(k['inside'], code, sw, zb, zt, ww); quad(k['inside'], SET - .28, sw - b, sw + b, zb, zt, 'black'); u.join(k, 0, f + .14)
    p = [(s - a, f - back), (s - a, f), (s + a, f), (s + a, f - back)]; e = .26
    if kind == 'deep': [m.add([(f - back, s + g * (a + .004), z0), (f - .02, s + g * (a + .004), z0), (f - .02, s + g * (a + .004), body), (f - back, s + g * (a + .004), body)], [[0, 1, 2, 3][::-g]], 'cream') for g in (-1, 1)]; [solid(m, y - .13, y + .13, f, f + .05, zb - .35, body, mat) for y in (s - a + .13, s + a - .13)]; mould(m, p, [(0, zb - .62), (.03, zb - .6), (.12, zb - .22), (.14, zb - .12), (0, zb - .08)], mat)      # flared foot and two flat pilasters of the dormers of W (184)
    if kind in ('up', 'cap', 'deep'):
        t = z1 - (.08 if kind == 'up' else 0); c = body - .02; k = (t - .04 - c) / .24; mould(m, p, [(0, c), (.05, c + .02 * k), (.14, c + .16 * k), (.17, c + .18 * k), (.24, c + .19 * k), (.24, t - .04), (0, t - .03)], 'plaster')
        for g, y in ((1, s + a + .24), (-1, s - a - .24)) if fine else (): k_ = eave(None, *((0, back + .24) if g > 0 else (-back - .24, 0)), 0, t, 90 * g); u.join(k_, 90 * g, f + .24, y)
        eave(u, s - a - .24, s + a + .24, f + .24, t)
        if kind == 'up': m.add([(f + .28, s - a - e, t), (f + .28, s + a + e, t), (f - back, s + a + e, t + .30), (f - back, s - a - e, t + .30)], [[0, 1, 2, 3]], 'clay'); ribs(m, lambda q, r: (f + .22 - (back + .22) * r, s - a - .2 + q, t + .05 + .30 * r), w + .4)
        else:
            H = .42; ribs(m, lambda q, r: (f + e - (a + e) * r, s - a - e + q, t + .04 + H * r), w + 2 * e, a + e, a + e, PITCH * (1 if fine else 1.6)); D = back + e
            for g in (-1, 1): ribs(m, (lambda q, r: (f + e - q, s + a + e - (a + e) * r, t + .04 + H * r)) if g > 0 else (lambda q, r: (f - back + q, s - a - e + (a + e) * r, t + .04 + H * r)), D, a + e if g > 0 else 0, 0 if g > 0 else a + e, PITCH * (1 if fine else 1.6)); ridge(m, [(f + e, s + g * (a + e), t + .08), (f - a, s, t + H + .08)], .07, fine)
            ridge(m, [(f - a, s, t + H + .08), (f - back, s, t + H + .08)], .07, fine)
    if kind == 'curved': q = lambda r: [(s - a - r, body - .10)] + arc(s - a - r, s + a + r, body - .02, .20 + r * .3, 8) + [(s + a + r, body - .10)]; prism(m, q(.05)[::-1], f - back, f + .08, 'lead'); prism(m, q(0)[::-1], f, f + .02, 'lead')
    if kind in ('gable', 'lilac'):                                    # small temple front: level moulding, raking mouldings, sunk field; the roof runs back over the cheeks
        c = a + .07; zc = body; g = z1 - zc - .04; mould(m, p, [(0, zc - .10), (.03, zc - .09), (.05, zc - .02), (.10, zc), (.10, zc + .035), (0, zc + .04)], mat, caps=True); prism(m, [(s - c, zc + .03), (s + c, zc + .03), (s, zc + g + .06)], f - .1, f + .02, mat)
        mould(m, [(s - c, zc + .05), (s, zc + g + .04), (s + c, zc + .05)], [(-.09, f - .1), (-.09, f + .04), (-.05, f + .06), (-.05, f + .08), (0, f + .09), (0, f - .3)], mat, kind='face', caps=True)
        for q in (-1, 1): u.join(eave(None, *((0, back + 1.4) if q > 0 else (-back - 1.4, 0)), 0, zc + .16, 90 * q), 90 * q, f, s + q * c); m.add([(f + .08, s + q * c, zc + .05), (f + .08, s, zc + g + .05), (f - back - 1.4, s, zc + g + .05), (f - back - 1.4, s + q * c, zc + .05), (f + .08, s + q * c, zc), (f - back - 1.4, s + q * c, zc)], [[0, 1, 2, 3][::-q], [4, 0, 3, 5][::q]], tile)
def xrail(u, s0, s1, o, z, h=.85, ang=0, L=1.5):
    """Thin iron rail with crossed bars along the eave of S1 (1135, 1149)."""
    m = Mesh(); I = 'iron'; box(m, -.012, .012, -.012, .012, 0, h, I); [box(m, -.010, .010, 0, L, q - .010, q + .010, I) for q in (h, .06)]; tube(m, [(0, 0, .06), (0, L, h)], .008, I, 3); tube(m, [(0, 0, h), (0, L, .06)], .008, I, 3); n = round((s1 - s0) / L); k = Unit(); [k.put('xrail', m, 0, s0 + i * (s1 - s0) / n, z, 0, (s1 - s0) / n / L) for i in range(n)]; u.join(k, ang, o, 0) if not ang else u.join(k, ang, *o)
