# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Old entrance hall (vestibule, 1928) of Cais do Sodré station: porch behind the street doors, hall with balcony, two arched glass windows, coffered vault, three openings to the concourse. Photos (parts/cais_do_sodre/cache/platforms): 154, 155 hall, 466 clock and window. Pictures: paint_vest.py.
Drawn in the frame of the station's front: o metres out of it (negative = inside), y along it from south to north, z height of the project. on('rear', fn): fn draws a wall as (a out of the wall, b to the right seen from the room, z)."""
from frame import *
import bpy                                                                                               # noqa: F401
A_, B_ = (-660.9, -705.9), (-674.1, -678.5); HALF = math.dist(A_, B_) / 2                                # as in cais_do_sodre/station.py
def world_(o, y): d = ((B_[0] - A_[0]) / HALF / 2, (B_[1] - A_[1]) / HALF / 2); y += HALF; return (A_[0] + d[0] * y + d[1] * o, A_[1] + d[1] * y - d[0] * o)
def st(o, y): return tuple(float(q) for q in np.linalg.solve([[-.9425, .334], [.334, .9425]], np.subtract(world_(o, y), (-757, -662))))
TURN = math.degrees(math.atan2(-(B_[0] - A_[0]), B_[1] - A_[1]))                                          # the direction o, from east
O0, O1, OB, HY = -5.2, -20.2, -21.1, 9.4; OM = (O0 + O1) / 2; LEN = O0 - O1                               # hall; back face of the rear wall
P0, PY, PZ, DOOR = -1.75, 8.6, -2.36, -3.0                                                               # porch: inner face of the front wall, half width, ceiling, top of the doors
GAPS = [(-4.39, -1.90), (-1.24, 1.24), (1.90, 4.39)]; SHUT = [(-7.38, -5.15), (5.15, 7.38)]                # street doors that stand open; closed ones
OPEN, OW, OT = (-6.4, 0., 6.4), 1.15, FLOOR + 4.1                                                        # openings to the concourse: middle, half width, top
SHOPS = (-3.4, 3.4); DADO, PLINTH = FLOOR + 3.1, FLOOR + .72
D, SOF, EDGE0, EDGE1 = 1.1, -1.84, -1.98, -1.52                                                           # balcony: depth, soffit, lower and upper edge of its front
R_, CROWN = 16.45, 3.55; ZC = CROWN - R_; Q = R_ * math.asin(HY / R_); arch_z = lambda y: ZC + math.sqrt(R_ * R_ - y * y)
HW, SILL_, BOT, BAND = 7.35, -1.55, .58, .22; rh = (HW * HW + 1.72 ** 2) / 2 / 1.72; HEAD = lambda y: 3.2 - rh + math.sqrt(max(rh * rh - min(abs(y), HW) ** 2, 0))       # window
PIER, POST_ = (-4.72, -1.57, 1.57, 4.72), .355
WHITE_, STONE_, PINK, JOINT, BLACK = (.92, .915, .92), (.92, .92, .90), (.98, .98, .98), (.34, .27, .235), (.016, .0165, .018)
SHEET = json.loads(f.read_text()) if (f := HERE / 'tex/pv_sheets.json').exists() else {}
SIDES = dict(rear=((O1, 0), (0, 1)), back=((OB, 0), (0, -1)), front=((O0, 0), (0, -1)), south=((OM, -HY), (-1, 0)), north=((OM, HY), (1, 0)), door=((P0, 0), (0, -1)), psouth=(((P0 + O0) / 2, -PY), (-1, 0)), pnorth=(((P0 + O0) / 2, PY), (1, 0)))
def own(b):
    PICTURES.update(pv_pink=('pv_pink', .5, (.5, .33, .26)), pv_marble=('pv_marble', .5, (.68, .58, .51)), pv_orn=('pv_orn', .7, (.6, .57, .5)), pv_border=('pv_border', .28, (.25, .19, .16)), pv_field=('pv_field', .27, (.27, .2, .14)), pv_win=('pv_win', .3, (.7, .7, .7)), pv_plaster=('pv_plaster', .8, (.85, .84, .81))); TINTED.update(('pv_marble', 'pv_pink', 'pv_orn', 'pv_border', 'pv_field', 'pv_plaster')); FLAT.update(pv_iron=((1, 1, 1), .5)); TINTED.add('pv_iron'); carmo.SIZE.update(pv_marble=1.4, pv_pink=1.4, pv_plaster=3.4, pv_field=3., pv_border=4.5, pv_orn=4.32)
    if FAR: return
    for n in ('pv_marble', 'pv_pink', 'pv_orn', 'pv_border', 'pv_field', 'pv_plaster'): b.M[n] = mats._material('cds_' + n, img=n, rough=PICTURES[n][1], tint=True, tex=HERE / 'tex')
    b.M['pv_iron'] = mats._material('cds_pv_iron', (1, 1, 1), .5, tint=True)
    g = b.M['pv_win'] = mats._material('cds_pv_win', img='pv_win', rough=.3, tex=HERE / 'tex'); n = g.node_tree; p = n.nodes['Principled BSDF']; n.links.new(p.inputs['Base Color'].links[0].from_socket, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.3       # daylight behind the glass; the lit shops
    for n, k in dict(pv_field=.2, pv_border=.2, pv_iron=.2, pv_marble=.3, pv_pink=.3, pv_orn=.25, pv_plaster=.25, pv_win=.2).items(): b.M[n].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = k      # the page lends the open sky to everything, also indoors: a full mirror would drown the pattern of the floor
    for n, k in dict(pv_plaster=.12, pv_orn=.12, pv_marble=.11, pv_pink=.12, pv_field=.16, pv_border=.16).items(): t = b.M[n].node_tree; q = t.nodes['Principled BSDF']; t.links.new(t.nodes['Image Texture'].outputs[0], q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value = k      # warm light that walls and vault throw at each other; the page has only the blue sky for it
# ---- frames -----------------------------------------------------------------------------------------------------------
ramp = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def shade(v):
    """Soft shade for each point (o, y, z): under the balcony, in corners, along the foot of the walls, deep in the porch."""
    o, y, z = np.asarray(v, float).T; dy, do = HY - np.abs(y), np.minimum(o - O1, O0 - o); near = 1 - ramp(np.minimum(dy, do), 0, 1.7); low = np.interp(z, [FLOOR, FLOOR + .5, -4., -2.7, SOF], [.66, .86, .97, .82, .60]); high = np.interp(z, [EDGE1, -.6, .6, 1.4, 3.6], [.80, .97, .86, .95, 1.])
    k = np.where(z < -1.7, 1 - near * (1 - low), high) * (.80 + .20 * ramp(np.maximum(dy, do), 0, 1.5)); porch = (.58 + .36 * ramp(o, -5.4, -2.)) * np.interp(z, [FLOOR, FLOOR + .6, PZ - .5, PZ], [.86, 1, .95, .74]) * (.82 + .18 * ramp(PY - np.abs(y), 0, 1.2))
    k = np.where(o > O0 + .01, porch, k); k = np.where(o < O1 - .01, np.interp(z, [FLOOR, FLOOR + .6, OT - .6, OT], [.74, .92, .86, .66]), k); return np.where(np.abs(y) > HY + .02, .62, k)
def hall(*fns):
    """Drawings in (o, y, z) -> project metres, with their shade."""
    def f(m):
        for fn in fns:
            q = Mesh(); fn(q)
            if not q.v: continue
            q.t = (np.asarray(q.t, float) * shade(q.v)[:, None]).tolist(); q.t = [tuple(t) for t in q.t]; q.v = [(*world_(o, y), z) for o, y, z in q.v]; m.join(q)
    return f
def on(side, fn):
    c, d = SIDES[side]
    def f(m): q = Mesh(); fn(q); q.v = [(c[0] + d[0] * b + d[1] * a, c[1] + d[1] * b - d[0] * a, z) for a, b, z in q.v]; m.join(q)
    return f
def places(side, bs, a=0., z=0.):
    """For b.copies: spots on a wall, the piece drawn as (a, b, z) round its own zero."""
    c, d = SIDES[side]; return [(*world_(c[0] + d[0] * b + d[1] * a, c[1] + d[1] * b - d[0] * a), z, TURN + math.degrees(math.atan2(-d[0], d[1]))) for b in bs]
def face(m, p, mat, to, tint=(1, 1, 1), uv=None):
    """Flat face that looks towards the point `to`."""
    q = np.asarray(p, float); n = np.cross(q, np.roll(q, -1, 0)).sum(0); s = 1 if n @ (np.asarray(to, float) - q.mean(0)) >= 0 else -1; t = list(tint)[::s] if np.ndim(tint) == 2 else tint; m.add([tuple(a) for a in q[::s]], [list(range(len(q)))], mat, tint=t, uv=uv[::s] if uv else None)
def bars(m, b0, b1, z0, z1, a0, a1, mat='pv_iron', tint=BLACK, back=False): box(m, a0, a1, min(b0, b1), max(b0, b1), min(z0, z1), max(z0, z1), mat, 0, back, tint)
def plain(m, b0, b1, z0, z1, holes=(), mat='pv_plaster', tint=WHITE_, cell=.75, a=0.):
    q = Mesh(); K.wall(q, b0, b1, z0, z1, list(holes), mat, cell); q.t = [tint] * len(q.v); q.s = [False] * len(q.f); m.join(q, (a, 0, 0))
def uv_of(name, x, y): u0, v0, u1, v1 = SHEET['pv_win' if name in SHEET['pv_win'] else 'pv_orn'][name]; return u0 + (u1 - u0) * x, v0 + (v1 - v0) * y
def ring(m, P, a0, a1, b0, b1, w, mat, to, tint=(1, 1, 1), strip_=None, period=1., tile=4.32, step=.6):
    """Frame along the inside of a rectangle, w wide, corners mitred. P(a, b, e) -> point, e = 0 at the outer edge, 1 at the inner. strip_: (v0, v1) of a picture that repeats along the frame; a whole number of its periods fits on every side."""
    C = [np.array(q, float) for q in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
    for i in range(4):
        c, e = C[i], C[(i + 1) % 4]; l = math.dist(c, e); d = (e - c) / l; n = np.array((-d[1], d[0])); k = max(1, round(l / period)) * period / l / tile; s = np.unique(np.r_[0, np.linspace(w, l - w, max(1, round((l - 2 * w) / step)) + 1), l]); t = np.clip(s, w, l - w)
        for j in range(len(s) - 1):
            r = [(s[j], 0), (s[j + 1], 0), (t[j + 1], 1), (t[j], 1)]; r = r if t[j + 1] - t[j] > 1e-6 else r[:3] if j else [r[0], r[1], r[2]]; face(m, [P(*(c + d * x + n * w * h), h) for x, h in r], mat, to, tint, None if strip_ is None else [(x * k, strip_[0] + (strip_[1] - strip_[0]) * h) for x, h in r])
# ---- walls ------------------------------------------------------------------------------------------------------------
RAND = np.random.default_rng(1928)
def slabs(m, b0, b1, z0, z1, rows, size, tint, a, wide=.13):
    """Stone facing: every slab its own piece of the marble picture, open joints before a dark ground."""
    mat = 'pv_pink' if tint is PINK else 'pv_marble'; g = .0018; face(m, [(a - .006, b0, z0), (a - .006, b1, z0), (a - .006, b1, z1), (a - .006, b0, z1)], 'pf_dark', (9, (b0 + b1) / 2, z0), JOINT); h = (z1 - z0) / rows; n = max(1, round((b1 - b0) / size)); w = (b1 - b0) / n
    for i in range(rows):
        cut = [b0 + j * w + (RAND.uniform(-wide, wide) * w if 0 < j < n else 0) for j in range(n + 1)]
        for c, d in zip(cut, cut[1:]):
            f = RAND.uniform(.90, 1.07); t = tuple(q * f * (1 + e) for q, e in zip(tint, RAND.normal(0, .012, 3))); u, v = RAND.uniform(0, 1, 2); s = RAND.choice((-1, 1)); p = [(c + (g if c > b0 else 0), z0 + i * h + g), (d - (g if d < b1 else 0), z0 + i * h + g), (d - (g if d < b1 else 0), z0 + (i + 1) * h - g), (c + (g if c > b0 else 0), z0 + (i + 1) * h - g)]; m.add([(a, *q) for q in p], [[0, 1, 2, 3]], mat, tint=t, uv=[(u + s * (q[0] - c) / 1.4, v + (q[1] - z0) / 1.4) for q in p])
    face(m, [(0, b0, z1), (0, b1, z1), (a, b1, z1), (a, b0, z1)], mat, (a, b0, 9), tint); [face(m, [(-.01, q, z0), (a, q, z0), (a, q, z1), (-.01, q, z1)], mat, (a, q + e, z0), tint) for q, e in ((b0, -9), (b1, 9))]
def foot(m, b0, b1, holes, top, hz=OT, size=1.25):
    """One wall under the balcony: pale plinth, pink slabs, white plaster; holes [(from, to)...] reach the floor and stand in a stone frame."""
    e = [b0] + [q for a, b in holes for q in (a, b)] + [b1]
    for i in range(0, len(e), 2):
        a, b = e[i], e[i + 1]; c, d = a + (.17 if i else 0), b - (.17 if i < len(e) - 2 else 0)
        if b - a < .05: continue
        slabs(m, a, b, FLOOR, PLINTH, 1, .72, STONE_, .055, .10)
        if d - c > .05: slabs(m, c, d, PLINTH, DADO, 5, size, PINK, .022)
    plain(m, b0, b1, DADO, top, [(a - .16, b + .16, DADO - 1, hz + .16) for a, b in holes])
    for a, b in holes:
        for s, q in ((-1, a), (1, b)): bars(m, q, q + s * .17, PLINTH, hz + .17, 0, .038, 'pv_marble', STONE_); bars(m, q + s * .115, q + s * .17, PLINTH, hz + .17, .038, .062, 'pv_marble', STONE_)
        bars(m, a, b, hz, hz + .17, 0, .038, 'pv_marble', STONE_); bars(m, a - .115, b + .115, hz + .115, hz + .17, .038, .062, 'pv_marble', STONE_)
def reveal(m, a, b, z1, deep, tint=STONE_, mat='pv_marble', z0=FLOOR):
    """Inside of an opening, from the wall face to -deep."""
    zs, os_ = [z0, z0 + .72, z0 + 2., z1 - .5, z1], np.linspace(.03, -deep, 3)
    for q, s in ((a, 1), (b, -1)): [face(m, [(o0, q, h0 + .002), (o1, q, h0 + .002), (o1, q, h1 - .002), (o0, q, h1 - .002)], mat, (0, q + s, h0), tuple(c * (.97 if h0 > z0 else 1.04) for c in tint)) for h0, h1 in zip(zs, zs[1:]) for o0, o1 in zip(os_, os_[1:])]
    [face(m, [(o0, a, z1), (o0, b, z1), (o1, b, z1), (o1, a, z1)], mat, (o0, a, -99), tint) for o0, o1 in zip(os_, os_[1:])]
def upper(m, tint=WHITE_, mat='pv_plaster', half=HY, low=SOF, ornament=True):
    """Wall over the balcony round the arched window, up to the vault; the window stands .45 m back."""
    ys = np.unique(np.r_[np.linspace(-half, -HW, 4), np.linspace(-HW, HW, 25), np.linspace(HW, half, 4)]); far = (99, 0, 0)
    for a, b in zip(ys, ys[1:]):
        inside = abs(a + b) / 2 < HW; lo = (lambda y: HEAD(y)) if inside else (lambda y: low); face(m, [(0, a, lo(a)), (0, b, lo(b)), (0, b, arch_z(b)), (0, a, arch_z(a))] if inside else [(0, a, low), (0, b, low), (0, b, .2), (0, a, .2)], mat, far, tint)
        if inside:
            face(m, [(0, a, HEAD(a)), (0, b, HEAD(b)), (-.45, b, HEAD(b)), (-.45, a, HEAD(a))], mat, (0, 0, -30), tuple(.80 * q for q in tint)); face(m, [(0, a, low), (0, b, low), (0, b, SILL_), (0, a, SILL_)], mat, far, tint); face(m, [(0, a, SILL_), (0, b, SILL_), (-.45, b, SILL_), (-.45, a, SILL_)], mat, (0, 0, 30), tint)
            if ornament: v0, v1 = SHEET['pv_orn']['teeth'][1::2]; u = lambda y: rh * math.asin(y / rh) / 4.32; up = lambda y, r: (.004, y * (1 + r / rh), HEAD(y) + r * math.sqrt(1 - (y / rh) ** 2)); face(m, [up(a, 0), up(b, 0), up(b, .17), up(a, .17)], 'pv_orn', far, uv=[(u(a), v0), (u(b), v0), (u(b), v1), (u(a), v1)])
        else: face(m, [(0, a, .2), (0, b, .2), (0, b, arch_z(b)), (0, a, arch_z(a))], mat, far, tint)
    for s in (-1, 1): [face(m, [(0, s * HW, z0), (-.45, s * HW, z0), (-.45, s * HW, z1), (0, s * HW, z1)], mat, (0, 0, z0), tuple(.88 * q for q in tint)) for z0, z1 in ((SILL_, 0), (0, HEAD(HW)))]
    if ornament:
        for s in (-1, 1): y0, y1, z0 = 8.72, 7.66, 1.07; t = [(y0, z0), (y1, z0)] + [(y, arch_z(y) - .05) for y in np.linspace(y1, y0, 5)[:-1]]; face(m, [(.004, s * y, z) for y, z in t], 'pv_orn', far, uv=[uv_of('fan', (y0 - y) / (y0 - y1) * .85 + .15, min(1, (z - z0) / .72)) for y, z in t]); [tube(m, [(.006, s * p[0], p[1]), (.006, s * q[0], q[1])], .008, 'pv_iron', 4, tint=(.05, .05, .05)) for p, q in zip(t, t[1:] + t[:1])]
def notices(m):
    for b, name in ((-2.75, 'no'), (3.0, 'keep')): z = DADO - .27; bars(m, b - .16, b + .16, z, z + .2, .022, .028, 'pv_iron', (.3, .02, .025)); m.add([(.0285, b - .16, z), (.0285, b + .16, z), (.0285, b + .16, z + .2), (.0285, b - .16, z + .2)], [[0, 1, 2, 3]], 'pv_orn', uv=[uv_of(name, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))])
def rear(m):
    H = [(c - OW, c + OW) for c in OPEN]; foot(m, -HY, HY, H, SOF, size=1.4); [reveal(m, a, b, OT, .9) for a, b in H]; upper(m); notices(m)
def concrete_back(m):
    """Face towards the concourse: bare concrete, the same window above."""
    q = Mesh(); plain(q, -HY, HY, FLOOR, SOF, [(c - OW, c + OW, FLOOR - 1, OT) for c in OPEN], 'concrete', (.92, .90, .86), 1.2); m.join(q); upper(m, (.92, .90, .86), 'concrete', ornament=False)
def front(m):
    for a, b in ((-HY, -PY), (PY, HY)): foot(m, a, b, [], SOF)
    plain(m, -PY, PY, PZ, SOF); upper(m); [face(m, [(0, s * PY, FLOOR), (-.02, s * PY, FLOOR), (-.02, s * PY, PZ), (0, s * PY, PZ)], 'pv_plaster', (0, 0, -4), WHITE_) for s in (-1, 1)]
def flank(m): foot(m, -LEN / 2, LEN / 2, [(c - OW, c + OW) for c in SHOPS], SOF, OT - .1); plain(m, -LEN / 2, LEN / 2, SOF, arch_z(HY) + .01)
# ---- porch ------------------------------------------------------------------------------------------------------------
def porch_front(m):
    H = sorted([(-b, -a) for a, b in GAPS + SHUT]); foot(m, -PY, PY, H, PZ, DOOR)
    for a, b in H: reveal(m, a, b, DOOR, .30)
    for a, b in H:
        shut = (-b, -a) in SHUT; w = (b - a) / 4; tr = DOOR - .62; o = -.36; [bars(m, a + i * w - (.04 if i in (0, 4) else .025), a + i * w + (.04 if i in (0, 4) else .025), FLOOR if shut or i in (0, 4) else tr, DOOR, o, o + .06, back=True) for i in range(5)]; [bars(m, a, b, z - .035, z + .035, o, o + .07, back=True) for z in ([tr, DOOR - .03] + ([FLOOR + .30, FLOOR + 1.3] if shut else []))]
        if shut: bars(m, a, b, FLOOR, FLOOR + .30, o, o + .05); [face(m, [(o + .02, a + i * w, z0), (o + .02, a + i * w + w, z0), (o + .02, a + i * w + w, z1), (o + .02, a + i * w, z1)], 'pv_win', (9, a, z0), uv=[uv_of(f'low{i % 3}', *q) for q in ((.05, v0), (.95, v0), (.95, v1), (.05, v1))]) for i in range(4) for z0, z1, v0, v1 in ((FLOOR + .3, tr, .1, .8), (tr, DOOR, .8, .98))]
def porch_side(m): h = (P0 - O0) / 2; foot(m, -h, h, [], PZ)
def porch_lid(m):
    os_, ys = np.linspace(O0, P0 - .0, 5), np.linspace(-PY, PY, 13); [face(m, [(a, c, PZ), (b, c, PZ), (b, d, PZ), (a, d, PZ)], 'pv_plaster', (a, c, -99), WHITE_) for a, b in zip(os_, os_[1:]) for c, d in zip(ys, ys[1:])]
    for y in (-6.3, -3.15, 0, 3.15, 6.3): r = np.arange(14) * -math.tau / 14; m.add([(-3.45 + .17 * math.cos(q), y + .17 * math.sin(q), PZ - .012) for q in r], [list(range(14))], 'pf_lamp'); m.add([(-3.45 + k * math.cos(q), y + k * math.sin(q), PZ - h) for k, h in ((.17, .012), (.20, .03), (.215, 0)) for q in r], [[i * 14 + j, i * 14 + 14 + j, i * 14 + 14 + (j + 1) % 14, i * 14 + (j + 1) % 14] for i in range(2) for j in range(14)], 'pv_iron', tint=(.5, .5, .48))
# ---- floor ------------------------------------------------------------------------------------------------------------
def floor(m):
    # T: less and warmer than painted, because the page lights a floor with the whole open sky
    up = (0, 0, 99); w = 2.25; P = lambda o, y, e: (o, y, FLOOR); T = (.70, .635, .57); ring(m, P, O1, O0, -HY, HY, w, 'pv_border', up, T, (0, 1), .9, 4.5, .75)
    def cells(o0, o1, y0, y1, d=.9, t=T): xs, ys = steps_(o0, o1, d), steps_(y0, y1, d); m.add([(o, y, FLOOR) for o in xs for y in ys], [[i * len(ys) + j, (i + 1) * len(ys) + j, (i + 1) * len(ys) + j + 1, i * len(ys) + j + 1] for i in range(len(xs) - 1) for j in range(len(ys) - 1)], 'pv_field', tint=t, uv=[(o / 3, y / 3) for o in xs for y in ys])
    cells(O1 + w, O0 - w, -HY + w, HY - w); cells(O0, -1.6, -PY, PY)
    for c in OPEN: cells(OB, O1, c - OW, c + OW)
# ---- window -----------------------------------------------------------------------------------------------------------
def pane_(m, a, y0, y1, z0, z1, name, x=(0, 1), v=(0, 1)):
    """A picture of pv_win as an upright rectangle, cut off by the arch."""
    ys = np.linspace(y0, y1, 5 if HEAD(max(abs(y0), abs(y1))) < z1 else 2); top = [min(z1, HEAD(y) - .02) for y in ys]; U = lambda y, z: uv_of(name, x[0] + (x[1] - x[0]) * (y - y0) / (y1 - y0), v[0] + (v[1] - v[0]) * (z - z0) / (z1 - z0))
    for i in range(len(ys) - 1):
        if max(top[i], top[i + 1]) <= z0 + .01: continue
        t, s = max(top[i], z0 + .001), max(top[i + 1], z0 + .001); p = [(ys[i], z0), (ys[i + 1], z0), (ys[i + 1], s), (ys[i], t)]; m.add([(a, *q) for q in p], [[0, 1, 2, 3]], 'pv_win', uv=[U(*q) for q in p])
def window(m):
    """Drawn round the middle of a wall, looking to +a. Five bays of 4 x 3 fields, four chains of blue links between, white waves and clear panes below."""
    r = np.random.default_rng(6); e = [-HW] + [p + s * POST_ for p in PIER for s in (-1, 1)] + [HW]; dz = .905; hd = lambda *y: min(HEAD(q) for q in y)
    for k in range(0, 10, 2):
        a, b = e[k], e[k + 1]; w = (b - a) / 4
        for i in range(4):
            y0, y1 = a + i * w, a + i * w + w; pane_(m, 0, y0, y1, SILL_, BAND, f'low{r.integers(3)}', (.03, .97)); pane_(m, 0, y0, y1, BAND, BOT, 'wave')
            for j in range(3): pane_(m, 0, y0, y1, BOT + j * dz, BOT + (j + 1) * dz, f'cell{r.integers(4)}')
            if i: bars(m, y0 - .024, y0 + .024, SILL_, BAND, 0, .05); bars(m, y0 - .016, y0 + .016, BOT, hd(y0 - .016, y0 + .016), 0, .030)
        for z in (BOT + dz, BOT + 2 * dz):
            ys = [y for y in np.linspace(a, b, 60) if HEAD(y) > z]
            if len(ys) > 1: bars(m, ys[0], ys[-1], z - .016, z + .016, 0, .026)
    for y in PIER:
        t = min(HEAD(y - POST_), HEAD(y + POST_)); g = POST_ - .07; n = math.ceil((HEAD(abs(y) - g) - BOT) / .39)
        for i in range(n): pane_(m, 0, y - g, y + g, BOT + i * .39, BOT + (i + 1) * .39, 'blue')
        pane_(m, 0, y - g, y + g, BAND, BOT, 'grate'); pane_(m, 0, y - g, y + g, SILL_, BAND, 'low1', (.1, .9)); [bars(m, y + s * .20 - .008, y + s * .20 + .008, SILL_, BAND, 0, .03) for s in (-1, 1)]
        for s in (-1, 1): bars(m, y + s * g, y + s * POST_, SILL_, hd(y + s * g, y + s * POST_) - .01, 0, .09); bars(m, y + s * (g + .02), y + s * (g + .05), SILL_, hd(y + s * g, y + s * POST_) - .01, .09, .105)
    for z, h in ((BAND, .030), (BOT, .030), (SILL_ + .03, .05)): bars(m, -HW, HW, z - h, z + h, 0, .06)
    ys = np.linspace(HW, -HW, 33); sweep(m, [(HW, SILL_), *[(y, HEAD(y)) for y in ys], (-HW, SILL_)], [(-.085, 0), (0, 0), (0, .11), (-.085, .11)], 'pv_iron', BLACK)
def clock(m):
    n = 28; w = np.arange(n) * math.tau / n; C = 1.30; c = lambda r, a: [(a, r * math.cos(q), C + r * math.sin(q)) for q in w]; bars(m, -.63, .63, .62, 1.94, .0, .10); prof = [(.60, .10), (.60, .22), (.575, .245), (.515, .245), (.50, .20)]
    m.add([p for r, a in prof for p in c(r, a)], [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for i in range(4) for j in range(n)], 'pv_iron', True, BLACK); m.add(c(.50, .20), [list(range(n))], 'pv_win', uv=[uv_of('clock', .5 + .5 * math.cos(q), .5 + .5 * math.sin(q)) for q in w])
# ---- vault ------------------------------------------------------------------------------------------------------------
def V_(u, q, d=0.): f = q / R_; return (u, (R_ + d) * math.sin(f), ZC + (R_ + d) * math.cos(f))                 # u = o; q = metres along the arc from the crown; d = depth into the coffers
CU = [(O1 + 1.5, O1 + 3.2), (O1 + 3.64, O0 - 3.64), (O0 - 3.2, O0 - 1.5)]; CQ = [(-8. + i * 3.29, -8. + i * 3.29 + 2.84) for i in range(5)]
def vault(m):
    to = (OM, 0, -4); S = SHEET['pv_orn']; ring(m, lambda u, q, e: V_(u, q), O1, O0, -Q, Q, .95, 'pv_orn', to, WHITE_, S['frieze'][1::2], 4.32 / 13, step=.6)
    us, qs = [sorted({x for c in C for x in c} | {a, b}) for C, a, b in ((CU, O1 + .95, O0 - .95), (CQ, -Q + .95, Q - .95))]
    for a, b in zip(us, us[1:]):
        for c, d in zip(qs, qs[1:]):
            if (a, b) in CU and (c, d) in CQ: continue
            n, k = max(1, round((d - c) / .66)), max(1, round((b - a) / 1.6)); [face(m, [V_(p, x), V_(o, x), V_(o, y), V_(p, y)], 'pv_plaster', to, WHITE_) for p, o in zip(np.linspace(a, b, k + 1), np.linspace(a, b, k + 1)[1:]) for x, y in zip(np.linspace(c, d, n + 1), np.linspace(c, d, n + 1)[1:])]
    for i, (a, b) in enumerate(CU):
        for c, d in CQ:
            ring(m, lambda u, q, e: V_(u, q), a, b, c, d, .15, 'pv_orn', to, WHITE_, S['coffer'][1::2], .216, step=.66); g = .15; mid = ((a + b) / 2, *V_(0, (c + d) / 2, .05)[1:]); ring(m, lambda u, q, e: V_(u, q, .20 * e), a + g, b - g, c + g, d - g, .11, 'pv_orn', mid, (1, 1, 1), S['flute'][1::2], .09, step=.66)
def skylight(m):
    """Dark glass in the coffers, half-metre panes, some broken; bands of black and white checks: across the short ones, along the outer long ones."""
    to = (OM, 0, -4); r = np.random.default_rng(23); g = .26
    def pane(a, b, c, d, name): t = [uv_of(name, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))]; k = r.integers(4); face(m, [V_(a, c, .20), V_(b, c, .20), V_(b, d, .20), V_(a, d, .20)], 'pv_win', to, uv=t[k:] + t[:k] if name[0] in 'dh' else t)
    for i, (a, b) in enumerate(CU):
        for j, (c, d) in enumerate(CQ):
            a_, b_, c_, d_ = a + g, b - g, c + g, d - g; long_ = i == 1; check = not long_ or j in (0, 4); x0, x1, y0, y1 = (a_, b_, c_, d_) if long_ else (c_, d_, a_, b_)                # x along the checks
            P = (lambda p, q, s, t, n: pane(p, q, s, t, n)) if long_ else (lambda p, q, s, t, n: pane(s, t, p, q, n)); mid = (y0 + y1) / 2; h = .28 if long_ else .24; rows = [(y0, mid - h), (mid + h, y1)] if check else [(y0, y1)]; nx = round((x1 - x0) / (2 * h)); xs = np.linspace(x0, x1, nx + 1)
            if check: [P(p, q, mid - h, mid + h, f'cheq{r.integers(2)}') for p, q in zip(xs, xs[1:])]
            for s, t in rows:
                ys = np.linspace(s, t, max(1, round((t - s) / .5)) + 1); xx = np.linspace(x0, x1, round((x1 - x0) / .5) + 1); hole = {(int(r.integers(1, len(xx) - 2)), int(r.integers(len(ys) - 1)))} if long_ and not check else set()
                [P(p, q, y, z, f'hole{j % 2}' if (k, l) in hole else f'dark{r.integers(4)}') for k, (p, q) in enumerate(zip(xx, xx[1:])) for l, (y, z) in enumerate(zip(ys, ys[1:]))]
# ---- balcony ----------------------------------------------------------------------------------------------------------
HALVES = dict(rear=HY, front=HY, south=LEN / 2, north=LEN / 2); STUDS = dict(rear=PIER, front=PIER, south=(-5.45, 0., 5.45), north=(-5.45, 0., 5.45)); RB = EDGE1                # rosettes and brackets; foot of the railing
def balcony(side):
    half = HALVES[side]; S = SHEET['pv_orn']
    def f(m):
        h = half - D; n = round(2 * h / .8); bs = np.linspace(-h, h, n + 1); far = (99, 0, -9); k = round(2 * h / .54) * .54 / (2 * h) / 4.32; low = (1, 0, -99); v = lambda x: x * 1.
        prof = [(D - .13, SOF), (D - .13, EDGE0), (D + .02, EDGE0), (D + .02, EDGE0 + .05), (D, EDGE0 + .06), (D, EDGE1 - .06), (D + .035, EDGE1 - .05), (D + .035, EDGE1), (D - .2, EDGE1)]
        for i, ((a0, z0), (a1, z1)) in enumerate(zip(prof, prof[1:])):
            for a, b in zip(bs, bs[1:]):
                g = lambda x, o: x + (o - D) * -(1 if x > 0 else -1) * (abs(abs(x) - h) < 1e-6); p = [(a0, g(a, a0), z0), (a0, g(b, a0), z0), (a1, g(b, a1), z1), (a1, g(a, a1), z1)]; m.add(p, [[0, 1, 2, 3]], 'pv_orn' if i == 4 else 'pv_plaster', tint=(1, 1, 1) if i == 4 else WHITE_, uv=[(q[1] * k + .5, S['herring'][1] + (S['herring'][3] - S['herring'][1]) * w) for q, w in zip(p, (0, 0, 1, 1))] if i == 4 else None)
        for a, b in zip(np.linspace(-half, half, n + 1), np.linspace(-half, half, n + 1)[1:]):                 # soffit, mitred in the corners
            c = lambda x, o: max(-half + o, min(half - o, x)); [face(m, [(o0, c(a, o0), SOF), (o0, c(b, o0), SOF), (o1, c(b, o1), SOF), (o1, c(a, o1), SOF)], 'pv_plaster', low, WHITE_) for o0, o1 in ((0, .5), (.5, D - .13))]; d0, d1 = S['dentil'][1::2]; m.add([(.02, a, SOF - .10), (.02, b, SOF - .10), (.02, b, SOF), (.02, a, SOF)], [[0, 1, 2, 3]], 'pv_orn', tint=WHITE_, uv=[(a / 4.32, d0), (b / 4.32, d0), (b / 4.32, d1), (a / 4.32, d1)]); face(m, [(0, a, SOF - .10), (0, b, SOF - .10), (.02, b, SOF - .10), (.02, a, SOF - .10)], 'pv_plaster', low, WHITE_)
    return f
def bracket(m):
    """Console under the balcony, zero on the wall at the soffit: strokes in relief on its cheeks."""
    P = [(0, -.50), (.09, -.50), (.16, -.46), (.30, -.36), (.50, -.25), (.72, -.17), (.96, -.13), (.96, 0), (0, 0)]; w = .13; n = len(P); S = SHEET['pv_orn']['herring']; uv = [(a / 4.32 * 1.6, S[1] + (S[3] - S[1]) * min(1, max(0, -z / .52))) for a, z in P]
    face(m, [(a, w, z) for a, z in P], 'pv_orn', (.3, 9, 0), (.70, .69, .66), uv); face(m, [(a, -w, z) for a, z in P], 'pv_orn', (.3, -9, 0), (.70, .69, .66), uv)
    m.add([(a, b, z) for a, z in P[:-1] for b in (-w, w)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::-1] for i in range(n - 2)], 'pv_plaster', tint=[tuple(q * (.52 + .3 * a) for q in WHITE_) for a, z in P[:-1] for _ in (0, 1)]); [m.add([(a + .012, b, z - .012) for a, z in P[2:7] for b in (c - .018, c + .018)], [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::-1] for i in range(4)], 'pv_plaster', tint=tuple(.85 * q for q in WHITE_)) for c in (-.075, 0, .075)]
def rail(side):
    """Black iron: handrail, three thin bars, three zigzags, four thin bars, an upright about every metre."""
    h = HALVES[side] - D + .07; a = D - .07
    def f(m):
        tube(m, [(a, -h, RB + 1.0), (a, h, RB + 1.0)], .024, 'pv_iron', 8, tint=BLACK); cuts = [-h] + [x + s * .32 for x in STUDS[side] for s in (-1, 1)] + [h]
        for i in range(0, len(cuts), 2):
            b0, b1 = cuts[i], cuts[i + 1]; [bars(m, b0, b1, RB + z - .009, RB + z + .009, a - .009, a + .009) for z in (.05, .12, .18, .24, .67, .74, .82)]; n = max(1, round((b1 - b0) / 1.05)); [bars(m, x - .013, x + .013, RB, RB + 1.0, a - .016, a + .016) for x in np.linspace(b0, b1, n + 1)]; k = max(1, round((b1 - b0) / .34)) * 2; bs = np.linspace(b0, b1, k + 1)
            for z in (.37, .45, .53):
                p = [(b, RB + z + (.045 if j % 2 else -.045)) for j, b in enumerate(bs)]; t = .013; m.add([(a + o, b, y + s) for b, y in p for o, s in ((-.011, -t), (.011, -t), (.011, t), (-.011, t))], [[4 * j + q, 4 * j + 4 + q, 4 * j + 5 + q, 4 * j + 1 + q] for j in range(k) for q in range(3)], 'pv_iron', tint=BLACK)
    return f
def rosette(m):
    """Oval iron flower of sixteen domed petals between two uprights, scrolls in the corners; zero on the balcony's edge."""
    N_, A, B = 16, .265, .44; c = .50; k = 4; rr = (.26, .42, .70, .90, .97); n = N_ * k; V, F_ = [], []; E = lambda r, w, a: (a, r * A * math.sin(w), c + r * B * math.cos(w)); th = np.arange(n) * math.tau / n
    for r in rr:
        for i, w in enumerate(th): e = (0, .75, 1, .75)[i % k]; V.append(E(r * (1 if r < .9 else .955 + .045 * e), w, .012 + .030 * e * {.26: .55, .42: .9, .70: 1., .90: .75, .97: 0.}[r]))
    F_ = [[j * n + i, j * n + (i + 1) % n, j * n + n + (i + 1) % n, j * n + n + i] for j in range(len(rr) - 1) for i in range(n)]; m.add(V, F_, 'pv_iron', True, tint=[tuple(q * (2.4 if i % k == 2 else .6 if i % k == 0 else 1.6) for q in BLACK) for _ in rr for i in range(n)])
    t = np.arange(32) * math.tau / 32; ov = lambda r, a: [E(r, w, a) for w in t]; m.add(ov(1.05, .0) + ov(1.05, .022) + ov(.97, .022) + ov(.97, .008), [[j * 32 + (i + 1) % 32, j * 32 + i, j * 32 + 32 + i, j * 32 + 32 + (i + 1) % 32] for j in range(3) for i in range(32)], 'pv_iron', True, BLACK); m.add(ov(1.05, 0)[::1], [list(range(32))], 'pv_iron', tint=BLACK)
    s = t[::2]; hub = lambda r, a: [E(r, w, a) for w in s]; m.add(hub(.27, .02) + hub(.27, .05) + hub(.21, .055) + hub(.19, .038) + hub(.10, .055), [[j * 16 + (i + 1) % 16, j * 16 + i, j * 16 + 16 + i, j * 16 + 16 + (i + 1) % 16] for j in range(4) for i in range(16)] + [[64 + i for i in range(16)][::-1]], 'pv_iron', True, tint=tuple(1.3 * q for q in BLACK))
    for sb in (-1, 1):
        bars(m, sb * .32 - .016, sb * .32 + .016, 0, 1.0, -.018, .018)
        for sz in (-1, 1): w = np.linspace(0, 5.2, 10); tube(m, [(.0, sb * (.245 + (.050 - .006 * q) * math.cos(q + 1.2)), c + sz * (.415 + (.050 - .006 * q) * math.sin(q + 1.2))) for q in w], .010, 'pv_iron', 4, tint=BLACK, up=(1, 0, 0))
    bars(m, -.32, .32, .02, .045, -.012, .012); bars(m, -.32, .32, .945, .97, -.012, .012)
# ---- shops, lamps -----------------------------------------------------------------------------------------------------
def shops(first):
    def f(m):
        top, dep = OT - .1, 1.5
        for i, c in enumerate(SHOPS):
            a, b = c - OW, c + OW; reveal(m, a, b, top, .22); g = -.16; name = f'shop{first + i}'; face(m, [(-dep, a - .2, FLOOR), (-dep, b + .2, FLOOR), (-dep, b + .2, top), (-dep, a - .2, top)], 'pv_win', (9, c, 0), uv=[uv_of(name, *q) for q in ((0, 0), (1, 0), (1, 1), (0, 1))]); W_ = (.42, .37, .30)
            for q, s in ((a - .2, 1), (b + .2, -1)): face(m, [(-.2, q, FLOOR), (-dep, q, FLOOR), (-dep, q, top), (-.2, q, top)], 'pv_plaster', (-.7, c, 0), W_)
            face(m, [(0, a - .2, FLOOR), (0, b + .2, FLOOR), (-dep, b + .2, FLOOR), (-dep, a - .2, FLOOR)], 'pv_field', (-.7, c, 0), (.7, .7, .7)); face(m, [(-.2, a - .2, top), (-.2, b + .2, top), (-dep, b + .2, top), (-dep, a - .2, top)], 'pv_plaster', (-.7, c, -9), W_); [bars(m, q - .35, q + .35, top - .05, top - .01, -.8, -.68, 'pf_lamp', (1, 1, 1)) for q in (c,)]
            for q in (a, b - .06): bars(m, q, q + .06, FLOOR, top, g - .05, g + .05, back=True)
            tr = FLOOR + 2.72; [bars(m, a, b, z0, z1, g - .05, g + .05, back=True) for z0, z1 in ((top - .06, top), (tr, tr + .07), (FLOOR, FLOOR + .09))]; x = a + (.78 if i else 1.52); bars(m, x - .035, x + .035, FLOOR, tr, g - .05, g + .05, back=True); bars(m, x + (.09 if i else -.12), x + (.12 if i else -.09), FLOOR + .85, FLOOR + 1.35, g + .06, g + .10, 'pf_steel', (.6, .6, .58))
            for z0, z1 in ((FLOOR + .09, tr), (tr + .07, top - .06)): m.add([(g, a + .06, z0), (g, b - .06, z0), (g, b - .06, z1), (g, a + .06, z1)], [[0, 1, 2, 3]], 'clearglass')
    return f
def lamp(m):
    """Emergency lamp on a rod: zero under the balcony."""
    tube(m, [(0, 0, 0), (0, 0, -.98)], .014, 'pf_steel', 8, tint=(.24, .22, .20)); bars(m, -.05, .05, -.03, 0, -.05, .05, 'pf_steel', (.24, .22, .20), True); bars(m, -.29, .29, -1.05, -.97, -.075, .075, 'pv_iron', (.72, .72, .70), True); bars(m, -.24, .24, -1.17, -1.05, -.05, .05, 'pf_lamp', (1, 1, 1), True)
# ---- what the walk needs ----------------------------------------------------------------------------------------------
def _walls():
    r = []; both = lambda a, b, z1=3.: r.extend([(st(*a), st(*b), FLOOR - 1, FLOOR + z1), (st(*b), st(*a), FLOOR - 1, FLOOR + z1)]); e = [-HY] + [c + s * OW for c in OPEN for s in (-1, 1)] + [HY]
    for a, b in zip(e[::2], e[1::2]): both((O1, a), (O1, b)); both((OB, a), (OB, b))
    for y in e[1:-1]: both((OB, y), (O1, y))
    for s in (-1, 1): both((O1, s * HY), (O0, s * HY)); both((O0, s * HY), (O0, s * PY)); both((O0, s * PY), (P0, s * PY))
    e = [-PY] + [q for g in GAPS for q in g] + [PY]
    for a, b in zip(e[::2], e[1::2]): both((P0, a), (P0, b))
    for y in e[1:-1]: both((P0, y), (-.75, y))
    return r
WALLS, POSTS = _walls(), []
FEET = [[world_(*p) for p in ((o0, y0), (o1, y0), (o1, y1), (o0, y1))] for o0, o1, y0, y1 in [(O0, -1.55, -PY, PY), (O1, O0, -HY, HY)] + [(OB, O1, c - OW, c + OW) for c in OPEN]]
def dark(m):
    """Seen from the square through the open doors while the hall is not loaded."""
    a, b, c, d, z, t = O0 - 3., -1.6, -PY, PY, PZ, (.045, .040, .033); p = [(o, y, h) for h in (FLOOR, z) for o, y in ((a, c), (b, c), (b, d), (a, d))]; [face(m, [p[i] for i in f], 'pf_dark', ((a + b) / 2, 0, -4), t) for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (3, 0, 4, 7))]
def pieces(b):
    own(b); kw = dict(cell=0, weather=False)
    if FAR: b.piece('pv_dark', lambda m: (lambda q: (dark(q), setattr(q, 'v', [(*world_(o, y), z) for o, y, z in q.v]), m.join(q)))(Mesh()), lightmap=False, **kw); return
    b.piece('pv_walls', hall(on('rear', rear), on('front', front), on('south', flank), on('north', flank)), **kw); b.piece('pv_back', hall(on('back', concrete_back)), **kw); b.piece('pv_porch', hall(on('door', porch_front), on('psouth', porch_side), on('pnorth', porch_side), porch_lid), **kw)
    b.piece('pv_floor', hall(floor), **kw); b.piece('pv_vault', hall(vault, skylight), **kw); b.piece('pv_balcony', hall(*[on(s, balcony(s)) for s in HALVES]), **kw); b.piece('pv_rail', hall(*[on(s, rail(s)) for s in HALVES]), lightmap=False, **kw); b.piece('pv_shops', hall(on('south', shops(0)), on('north', shops(2))), lightmap=False, **kw)
    b.copies('pv_window', window, places('rear', (0,), -.45) + places('front', (0,), -.45) + places('back', (0,), -.44), weather=False); b.piece('pv_clock', hall(on('rear', lambda m: (lambda q: (clock(q), m.join(q, (-.45, 0, 0))))(Mesh()))), lightmap=False, **kw)
    b.copies('pv_rosette', rosette, [p for s in HALVES for p in places(s, STUDS[s], D - .07, RB)], weather=False); b.copies('pv_bracket', bracket, [p for s in HALVES for p in places(s, STUDS[s], 0, SOF)], weather=False); b.copies('pv_lamp', lamp, places('rear', OPEN, .55, SOF), weather=False)
