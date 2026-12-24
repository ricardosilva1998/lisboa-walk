# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Portico: back wall with its five doors, columns, entablature, coffered ceiling, pediment, steps, ramps, pedestals. Same frame as front.py."""
from mesh import lathe
from front import *
from pieces import under, down, coffers, glass_door
from skin import hollows

MID = sum(PF) / 2; EDGE = .75 + COLUMNS[5]                # outer side of the end columns' blocks
FLOOR_O = WALL - STEPS[3]
SILL_Z = 1.27                                        # foot of the doors, two low steps above the floor (306)
GLAZED = BAYS[1:3]                                   # white glass doors; the other three are black and closed (306, 303)
DEEP = PDOOR._replace(depth=.75)
DEPTH, BEAM, SHELF_O = .85, .42, .30                 # thickness of the architrave, half a beam, front of the architrave on the back wall

def back_wall():
    m = Mesh(); low, up = [(y, DEEP if y in GLAZED else PDOOR) for y in BAYS], [(y, FIRST) for y in BAYS]; rnd = random.Random(7)
    rustic(m, *BACK, 0, low); pierced(m, *BACK, STRING[0] + .1, CEILING + .05, 0, up); surrounds(m, low + up, 0); string(m, *BACK, 0)
    e = [BACK[0]] + [y + s * PDOOR.a for y in BAYS for s in (-1, 1)] + [BACK[1]]
    k = len(m.f); [m.add(P(.004, [(a, FLOOR - .03), (b, FLOOR - .03), (b, PLINTH), (a, PLINTH)]), [[0, 1, 2, 3]], S) for a, b in zip(e[::2], e[1::2])]; painted(m, k, lambda y, z: z - FLOOR + G)
    for y in BAYS:
        panel(m, y, 0, *GARLAND)
        for o, z in ((.12, (FLOOR + SILL_Z) / 2 - .01), (-.10, SILL_Z)): run(m, [(-.75 if o < 0 else -.10, FLOOR - .02), (o, FLOOR - .02), (o, z - .05), (o + .02, z - .04), (o + .02, z - .012), (o + .008, z), (-.75 if o < 0 else -.10, z)], y - PDOOR.a, y + PDOOR.a, S)
    for y in COLUMNS: pilaster(m, flat(0, PIL - PAV, y - .51, y + .51), FLOOR, BLOCK[2])
    run(m, [(.27, ARCHI + .24), (.27, ARCHI), (.27, 11.60), (.285, 11.61), (.285, ARCHI + .24), (SHELF_O, ARCHI + .25), (0, ARCHI + .25)][1:], *BACK, S); m.add([(0, BACK[0], ARCHI + .004), (0, BACK[1], ARCHI + .004), (.27, BACK[1], ARCHI + .004), (.27, BACK[0], ARCHI + .004)], [[0, 1, 2, 3]], S)      # architrave on the back wall
    return m
def column_block():
    m = Mesh(); a, z0, z1 = BLOCK; zm = z1 - .22; box(m, -a / 2, a / 2, -a / 2, a / 2, z0 - .02, zm, S, .012, True); box(m, -a / 2 + .045, a / 2 - .045, -a / 2 + .045, a / 2 - .045, zm - .02, z1, S, .014, True); painted(m, 0, lambda y, z: z - .32, mat='pile'); return m      # 339: the upper course stands back
def stains(zs, n):
    """Grey patches on the base of a column, one tone per corner of the lathe: all round different, darkest between the two rolls (339, 326)."""
    out = []
    for z in zs:
        for w in np.arange(n) * math.tau / n: q = math.sin(2 * w + 1) + .7 * math.sin(5 * w + 9 * z) + .6 * math.sin(11 * w - 14 * z); g = .84 * (1 - .40 * min(1, max(0, .5 + .7 * q))) * (.72 if .19 < z - BLOCK[2] < .26 else 1); out.append((g, g, g * .98))
    return out
def column():
    """Base and swelling shaft of four drums. z = 0 of the mesh is the world's. Every copy is turned by its own angle, so that no two show the same stains."""
    m = Mesh(); a, z0, z1 = BLOCK; zm = z1 - .22; roll = lambda z, r, x, n: [(x + r * math.cos(t), z + r + r * math.sin(t)) for t in np.linspace(-1.45, 1.45, n)]
    foot = [(.55, z1)] + roll(z1 + .004, .070, .612, 5) + [(.628, z1 + .150), (.628, z1 + .165), (.580, z1 + .195), (.560, z1 + .24), (.590, z1 + .285)] + roll(z1 + .285, .036, .552, 3) + [(.545, z1 + .365), (.545, z1 + .395), (.515, z1 + .42)]
    at = lambda z: float(np.interp(z, (2.29, 4.4, 6.2, 8.2, 10.0, 11.0), (.505, .497, .483, .455, .424, .416)))      # its joints (303 and 339) are painted, skin.shaft
    shaft = [(z, at(z)) for z in (2.31, 4.4, 6.2, 8.2, 10.0, ARCHI - .40)]; n = 40; lathe(m, foot + [(shaft[0][1], shaft[0][0])], (0, 0, 0), S, n, tint=stains([z for _, z in foot] + [shaft[0][0]], n)); k = len(m.f); lathe(m, [(r, z) for z, r in shaft], (0, 0, 0), 'shaft', n)
    for i in range(k, len(m.f)): j = (i - k) % n; m.uv[i] = [((j + d) / n, (m.v[p][2] - 2.3) / 9.2) for d, p in zip((0, 1, 1, 0), m.f[i])]
    return m
def entablature():
    m = Mesh(); sweep(m, ENT, [(-DEPTH, CEILING - .30), (-DEPTH, ARCHI)], (3, 6), ease=0)
    for ij in ((3, 4), (5, 6)): sweep(m, ENT, ARCHITRAVE + CORNICE, ij, stones=1.7, seed=ij[0], ease=0)
    sweep(m, ENT, ARCHITRAVE + CORNICE[:CORNICE.index((.63, SHELF)) + 1] + [(-.3, SHELF)], (4, 5), stones=1.55, seed=9, ease=0)
    o = PFRIEZE - DEPTH; e = ARCHITRAVE[0][0]; sunk = [(0, 0), (.004, -.022), (.03, -.026), (.034, -.012), (.055, -.012), (.075, -.06)]      # underside with sunk fields inside a double moulding (339)
    for y in COLUMNS[1:5]:      # beams with a sunk panel below
        nest(m, under(ARCHI), y - BEAM, y + BEAM, .24, o, [(0, -.165), (0, 0), (.11, 0), (.12, -.018), (.15, -.018), (.17, -.04)], S)
    for y0, y1, o0, o1, fields in [(PF[0] - e, PF[1] + e, o, PFRIEZE + e, [(a + .62, b - .62, o + .14, PFRIEZE - .12) for a, b in zip(COLUMNS, COLUMNS[1:])])] + [(a, b, 0, o, [(y - .29, y + .29, .42, COL - .66)]) for a, b, y in ((PF[0] - e, PF[0] + DEPTH, PF[0] + DEPTH / 2), (PF[1] - DEPTH, PF[1] + e, PF[1] - DEPTH / 2))]:
        t = Mesh(); wall(t, y0, y1, o0, o1, fields, S); [nest(t, on(0), *q, sunk, S) for q in fields]; down(m, t, 0, 0, ARCHI)
    return m
def ceiling(): return coffers(COLUMNS[1] - COLUMNS[0] - 2 * BEAM, PFRIEZE - DEPTH - SHELF_O)
def pediment():
    """The rising cornice has the profile of the level one, sheared: every line starts where the side cornice ends in the mitre, or on the shelf if it lies lower."""
    m = Mesh(); half_ = MID - PF[0]; s = (APEX - LIP) / (half_ + PROJ); rnd = random.Random(33); ends = lambda d, z: half_ + d - max(0, SHELF - z) / s
    n = 6; joint = [half_ + PROJ - (half_ + PROJ) * (i + rnd.uniform(-.15, .15)) / n for i in range(1, n)]; shift = [(rnd.gauss(0, .003), rnd.gauss(0, .004)) for _ in range(n + 1)]
    for g in (-1, 1):
        rows = []
        for d, z in CORNICE:      # one line from its foot to the apex, with an open joint square to the slope between the stones of the hanging slab
            top, w = z + s * (half_ + d), ends(d, z); at = lambda u, k=(0, 0): (PFRIEZE + d + k[0], MID + g * u, top - s * u + k[1]); hang = d > .5; line = [at(w)]
            for i, c in enumerate(joint):
                c = min(max(c + .357 * (z - LIP), .1), w - .02 - .001 * i); line += [at(c + .008, shift[i] if hang and i else (0, 0)), at(c), at(c - .008, shift[i + 1] if hang and i < n - 2 else (0, 0))]
            rows.append(line + [at(0)])
        rows = [[(PFRIEZE - .15, y, z) for _, y, z in rows[0]]] + rows + [[(0, y, z) for _, y, z in rows[-1]]]      # field, soffits and faces, roof
        slab = [False] + [d > .5 for d, _ in CORNICE] + [False]; ink = lambda i: [(.12, .105, .09) if slab[i] and j % 3 == 2 else (1, 1, 1) for j in range(len(rows[0]))]      # line = foot, three points a joint, apex: the middle ones are dark
        for i, (a, b) in enumerate(zip(rows, rows[1:])): strip(m, *((a, b) if g < 0 else (b, a)), S, tint=ink(i) + ink(i + 1) if g < 0 else ink(i + 1) + ink(i))
        a = rows[0]; q = [a[0], a[-1], (a[0][0], MID, a[0][2])]; m.add(q, [[0, 2, 1] if g < 0 else [0, 1, 2]], S)
    for x0, x1, y0, y1, z in STATUE_BLOCKS:      # the foot follows the slope, or it would show under the hanging slab
        prism(m, [(y, LIP + s * (half_ + PROJ - abs(y - MID)) - .12) for y in ([x0, MID, x1] if x0 < MID < x1 else [x0, x1])] + [(x1, z), (x0, z)], WALL - y1, WALL - y0, S, .012)
    return m
def pile(m, o0, o1, y0, y1, courses):
    """Block that stands on the pavement: smooth faces with painted slabs (skin.plinth). courses: (foot, top, height in the picture minus z), so that a painted bed joint lies where the real one is."""
    for z0, z1, d in courses:
        k = len(m.f); sweep(m, [(o0, y0), (o1, y0), (o1, y1), (o0, y1)], [(0, z0), (0, z1)], (0, 3)); painted(m, k, lambda y, z: z + d, mat='pile'); m.add([(o0, y0, z1), (o1, y0, z1), (o1, y1, z1), (o0, y1, z1)], [[0, 1, 2, 3]], S, tint=mixed((.86, .84, .80), 1 if z1 == courses[-1][1] and z1 > 1.5 else .3))      # the narrow ledges between two courses are dark, or the sun draws them as white lines
CHIPS = (((-1, 0, 1), (0, 1, 0)), ((-1, -.85, .7, 1), (0, 1, .7, 0)), ((-1, -.35, .05, .45, 1), (0, 1, .25, .75, 0)))      # outline of a broken place: flake, notch, jagged
def stair(m, y0, y1, o, z0, z1, back, rnd, chipped=()):
    """One step of separate stones: a flat nose with an edge of 1 cm over a small step back that casts a line of shadow (339), stained and pitted like the grey blocks (the picture `pile`, unrolled from the foot of the riser). chipped: numbers of the stones with a piece broken off. Dirt lies thick where the flight meets the blocks beside it."""
    a, k_ = y0, 0
    while a < y1 - .01:
        b = a + rnd.uniform(1.35, 2.25); b = y1 if y1 - b < .9 else b; n = max(3, round((b - a) / .65)); d, h = rnd.gauss(0, .004), rnd.gauss(-.003, .003); rows, t, uv = [], [], []; c0 = mixed(tone(rnd, .1), rnd.uniform(.84, 1.)); g0, g1 = rnd.uniform(.001, .006), rnd.uniform(.001, .006); off = rnd.uniform(0, 11)
        chip = (rnd.uniform(a + .2, b - .2), rnd.uniform(.035, .10), rnd.uniform(.022, .045), rnd.choice(CHIPS)) if k_ in chipped else None; us = [i / n for i in range(n + 1)] + ([(chip[0] + x * chip[1] - a) / (b - a) for x in chip[3][0]] if chip else []) + [q / (b - a) for q in (.1,) if a == y0] + [1 - q / (b - a) for q in (.1,) if b == y1]; us = sorted(us); n = len(us) - 1; k_ += 1
        for i in range(n + 1):
            y = a + g0 + (b - a - g0 - g1) * us[i]; cut = chip[2] * float(np.interp((y - chip[0]) / chip[1], *chip[3])) if chip else 0.; f = o + d - abs(rnd.gauss(0, .002)); end = (1 - .22 * (i in (0, n))) * (1 - .45 * math.exp(-min(y - y0, y1 - y) / .10)); wet = rnd.uniform(.82, 1.1)
            t.append([tuple(min(1, v * end) for v in mixed(c0, q)) for q in (.50 * wet, .72 * wet, .26, .80, .96 - 5 * cut, 1.05 - 6 * cut, .86 * wet, .14)])
            rows.append([(q, y, z) for q, z in ((f - .024, z0 - .02), (f - .022, z1 - .056), (f - min(cut, .02), z1 - .050), (f - cut, z1 - .044), (f - cut, z1 + h - .010 - .6 * cut), (f - .010 - cut, z1 + h - .6 * cut), (o - min(back - .03, .24), z1 + h), (o - min(back, .37), z1 - .002))])
            uv.append([((y + off) / 11.6, (G - .03 + q + .9) / 2.62) for q in (0, .11, .135, .145, .18, .19, .42, .55)])
        k = 8; m.add([p for r in rows for p in r], [[j * k + i, (j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1] for j in range(n) for i in range(k - 1)], 'pile', tint=[c for r in t for c in r], uv=[q for r in uv for q in r])
        for r, g in ((rows[0], 1), (rows[-1], -1)): m.add(r + [(o - back, r[0][1], z0 - .02)], [list(range(9))[::g]], S, tint=mixed(c0, .02))
        a = b
def paving(m, top, lo, hi):
    """Portico floor: one bay of the mosaic between every two columns, big slabs along the edge of the steps (339)."""
    d = 4.25; b = BAYS[0] - 1.61; m.add([(0, lo, FLOOR), (d, lo, FLOOR), (d, hi, FLOOR), (0, hi, FLOOR)], [[0, 1, 2, 3]], 'floor', uv=[((y - b) / 3.22, o / d) for o, y in ((0, lo), (d, lo), (d, hi), (0, hi))])
    k = len(m.f)
    for i in (0, 1): y = (lo, hi)[i]; m.add([(0, y, FOOT), (top, y, FOOT), (top, y, FLOOR), (0, y, FLOOR)], [[0, 1, 2, 3][::1 if i == 0 else -1]], S)
    painted(m, k, lambda y, z: z, mat='pile')
    rnd = random.Random(12); y = lo
    while y < hi - .01:
        e = min(hi, y + rnd.uniform(1.1, 1.9)); e = hi if hi - e < .6 else e
        for p, q in ((d, d + .62), (d + .62, top)): t = mixed(tone(rnd, .3), rnd.uniform(.62, .80)); z = FLOOR + rnd.uniform(-.002, .001); m.add([(p + .003, y + .003, z), (q - .003, y + .003, z), (q - .003, e - .003, z), (p + .003, e - .003, z)], [[0, 1, 2, 3]], S, tint=t)
        y = e
    m.add([(d, lo, FLOOR - .006), (top, lo, FLOOR - .006), (top, hi, FLOOR - .006), (d, hi, FLOOR - .006)], [[0, 1, 2, 3]], S, tint=JOINT)
def banners():
    """Five cloths between the columns, on a rod at the top and a weight in the hem: they hang in shallow folds that die out towards both (303, 315). Own plain design, skin.banner; hide the object to be without them."""
    m = Mesh(); nx, nz, w, z0, z1 = 12, 8, 2.0, 4.62, 10.92; rnd = random.Random(2022)
    for i, yc in enumerate(BAYS):
        a, b, c, d = (rnd.uniform(0, 6.28) for _ in range(4)); drop = rnd.uniform(-.03, .03); P_ = []
        for k in range(nz + 1):
            v = k / nz; s = math.sin(math.pi * min(1, v * 1.15 + .12)) ** .6 if v * 1.15 + .12 < 1 else 0.
            for j in range(nx + 1):
                u = j / nx; o = COL - .06 + .10 * (1 - v) * math.sin(a) + s * (.030 * math.sin(u * 11 + a + 1.4 * v) + .018 * math.sin(u * 19 + b - 2 * v)) + .11 * math.sin(math.pi * u) * math.sin(math.pi * v) * (.6 + .4 * math.sin(c))      # a little wind stands in the cloth
                P_.append((o, yc + (u - .5) * (w - .05 * math.sin(math.pi * v)) + .012 * math.sin(v * 5 + d), z0 + drop * (1 - v) + v * (z1 - z0) - .025 * math.sin(u * math.pi * 3) ** 2 * (v > .99)))
        m.add(P_, [[k * (nx + 1) + j, k * (nx + 1) + j + 1, (k + 1) * (nx + 1) + j + 1, (k + 1) * (nx + 1) + j] for k in range(nz) for j in range(nx)], 'banner', True, uv=[((i + j / nx) / 5, k / nz) for k in range(nz + 1) for j in range(nx + 1)])
        for z, r in ((z1, .022), (z0 + drop, .018)): tube(m, [(COL - .06 + (.10 * math.sin(a) if z < 6 else 0), yc - w / 2 - .06, z), (COL - .06 + (.10 * math.sin(a) if z < 6 else 0), yc + w / 2 + .06, z)], r, 'steel', 5, True)
        for s in (-1, 1):      # cords from the ends of the rods to the columns (326)
            for z, q, dz in ((z1, 0., .12), (z0 + drop, .10 * math.sin(a), -.14)): y = min(COLUMNS, key=lambda c_: abs(c_ - yc - s * 1.6)); r = float(np.interp(z, (2.3, 5, 10, 11), (.505, .492, .424, .416))); tube(m, [(COL - .06 + q, yc + s * (w / 2 + .05), z), (COL + .02, y - s * r, z + dz)], .010, 'rod', 3)
    for y in COLUMNS:      # and round them
        for z in (11.02 - .06, 4.48): r = float(np.interp(z, (2.3, 5, 10, 11), (.505, .492, .424, .416))) + .006; tube(m, [(COL + r * math.cos(t), y + r * math.sin(t), z) for t in np.linspace(0, math.tau, 19 if z > 9 else 9)], .011, 'rod', 3, up=(0, 0, 1))
    return m
def ground():
    """Steps, floor, the blocks that end the steps, and one ramp with its parapet and pedestal, mirrored to the other side."""
    m = Mesh(); x0, x1, ya, yb = STEPS; lo, hi = 2 * AXIS - EDGE, EDGE; rnd = random.Random(8); top = WALL - BLOCKS_Y[1]; paving(m, top, lo, hi); rise = (FLOOR - G) / 5
    for i in range(5): o = WALL - ya - i * (yb - ya) / 4; stair(m, x0, x1, o, G + i * rise if i else FOOT + .02, G + (i + 1) * rise, .46 if i < 4 else o - top + .001, rnd, ((1, 6), (3,), (0, 5), (4,), (2, 7))[i])
    for a, b in ((lo, x0), (x1, hi)):
        o1 = WALL - BLOCKS_Y[0]; pile(m, top - .3, o1, a, b, ((FOOT, .40, 0), (.40, .95, .40))); pile(m, top - .3, o1 - .05, a + .04, b - .04, ((.95, PED_TOP, -.13),))
    r = Mesh(); ya, yb, end, z0, z1 = RAMP; a = EDGE - AXIS; ped = PEDESTALS[1][0] - AXIS; o = WALL - PEDESTALS[1][1]; back, face = WALL - yb, WALL - ya
    q = [(back, a, FLOOR), (back, ped + .7, G - .02), (0, end, G - .02), (0, a, FLOOR)]; r.add(q, [[0, 1, 2], [0, 2, 3]], 'ramp', uv=[(y / 4.25, o_ / 4.25) for o_, y, _ in q])
    h = lambda y: z0 + (z1 - z0) * (y - a) / (ped - a); ys = np.linspace(a, ped, 7); mid = lambda y: .52 * (h(y) - .1)      # parapet: two courses that follow its slope, painted on one flat face; coping on top
    r.add([(back, ped + .7, G - .02), (back, ped + .7, FOOT), (0, end, FOOT), (0, end, G - .02)], [[0, 1, 2, 3]], S)
    for o_, g in ((face, 1), (back, -1)):
        rows = [[(o_, y, z) for y, z in ((y, f(y)) for y in ys)] for f in (lambda y: FOOT, lambda y: G, mid, lambda y: h(y) - .1)]; vs = [[f(y) for y in ys] for f in (lambda y: -.9, lambda y: G, lambda y: .80, lambda y: .80 + h(y) - .1 - mid(y))]
        for p, q, v, w in zip(rows, rows[1:], vs, vs[1:]): n = len(ys); r.add(p + q, [[i, i + 1, n + i + 1, n + i][::g] for i in range(n - 1)], 'pile', uv=[((y + face) / 11.6, (v_ + .9) / 2.62) for (_, y, _), v_ in zip(p + q, v + w)])
    c = [a + (ped - a) * v for v in (0, .36, .7, 1)]; prof = [(back, -.1), (face, -.1), (face + .04, -.09), (face + .04, -.012), (face + .028, 0), (back - .028, 0), (back - .04, -.012), (back - .04, -.09), (back, -.1)]
    for i, (p, q) in enumerate(zip(c, c[1:])): strip(r, [(u, p, h(p) + w) for u, w in prof], [(u, q, h(q) + w) for u, w in prof], S, tint=mixed((.88, .77, .61), (1, .90, .96)[i])); r.f[-len(prof) + 1:] = [f[::-1] for f in r.f[-len(prof) + 1:]]
    for q, w, z0_, z1_, d in ((.67, .74, FOOT, .30, 0), (.65, .72, .30, .895, .52), (.57, .64, .955, LAMP_TOP, -.13)): pile(r, o + .02 - q, o + .02 + q, ped - w, ped + w, ((z0_, z1_, d),)); r.add([(o + .02 - q, ped + w, z0_), (o + .02 - q, ped - w, z0_), (o + .02 - q, ped - w, z1_), (o + .02 - q, ped + w, z1_)], [[0, 1, 2, 3]], S)      # pedestal: foot, panelled body, slab, plain block (303)
    k = len(r.v); box(r, o - .68, o + .72, ped - .77, ped + .77, .895, .96, S, .012, True); sunk = [(0, 0), (0, .012), (.022, .012), (.032, 0)]
    nest(r, on(o + .67), ped - .60, ped + .60, .40, .80, sunk, S, False); nest(r, lambda u, v, h_: (o - u, ped + .72 + h_, v), -.55, .51, .40, .80, sunk, S, False); r.t[k:] = [mixed((1, .985, .95), rnd.uniform(.62, .80)) for _ in r.t[k:]]      # cap and panel frames as dirty as the block
    m.join(r, (0, AXIS, 0)); m.join(r, (0, AXIS, 0), True); return m
def lamp():
    """Lamp of the four pedestals, 4.76 m, measured in 303 and 306 (+-.1 m): four clawed feet, ring of curled leaves, fluted bell and cup, stout baluster, scrolls with rosettes, square lantern with a crown of points, all olive bronze. Corners on the axes: placed turned by 45 degrees."""
    m = Mesh(); ring = lambda prof, n=11, mat='bronze': lathe(m, prof, (0, 0, 0), mat, n); n = 16; turn = lambda i: i * math.tau / n
    low = [(.33, .28, 0), (.42, .33, .01), (.48, .44, .06), (.40, .53, .05), (.33, .60, .02), (.37, .67, .035), (.29, .71, .014), (.25, .88, .016), (.215, 1.08, .010), (.180, 1.12, .012), (.215, 1.26, .016), (.225, 1.42, .018), (.285, 1.50, .016), (.15, 1.53, 0)]      # radius, height, depth of leaves and flutes
    m.add([((r + f * (-1) ** i) * math.cos(turn(i)), (r + f * (-1) ** i) * math.sin(turn(i)), z + (.03 * (-1) ** i if f > .04 else 0)) for r, z, f in low for i in range(n)], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(low) - 1) for i in range(n)], 'bronze', True)
    ring([(.195, 1.50), (.185, 1.57), (.122, 1.64), (.162, 1.77), (.155, 2.06), (.132, 2.52), (.158, 2.66), (.168, 2.72), (.265, 2.83), (.03, 2.89)]); ring([(.03, 2.88), (.03, 3.36)], 5)
    for k in range(4):
        c, s = math.cos(k * math.pi / 2), math.sin(k * math.pi / 2); at = lambda q, y, z: (q * c - y * s, q * s + y * c, z); limb = lambda pts, r, n, mat='bronze': tube(m, [at(q, 0, z) for q, z in pts], r, mat, n)
        limb([(.25, .34), (.36, .27), (.38, .13), (.44, .05), (.53, .035)], [.10, .085, .05, .055, .06], 5)      # claw
        limb([(.21, 2.90), (.29, 2.98), (.27, 3.08), (.19, 3.17), (.19, 3.27), (.27, 3.35)], .016, 3)      # scroll under the lantern
        disc = [at(.21 + r * math.cos(t), e, 3.0 + r * math.sin(t)) for e, r in ((-.03, .10), (.03, .10)) for t in np.arange(8) * math.tau / 8]; m.add(disc + [at(.21, -.045, 3.0), at(.21, .045, 3.0)], [[16, (i + 1) % 8, i][::-1] for i in range(8)] + [[17, 8 + i, 8 + (i + 1) % 8][::-1] for i in range(8)] + [[8 + i, 8 + (i + 1) % 8, (i + 1) % 8, i] for i in range(8)], 'bronze')
        limb([(.35, 3.38), (.46, 4.08)], .022, 3)
        u, w = np.array(at(.53, 0, 4.12)), np.array(at(0, .53, 4.12))      # points of the crown, both sides
        for i in range(5): q = [tuple(u + (w - u) * (i + d) / 5 + (0, 0, h)) for d, h in ((0, 0), (1, 0), (.5, .085))]; m.add(q, [[0, 1, 2], [2, 1, 0]], 'bronze')
    ring([(.04, 3.33), (.36, 3.36), (.36, 3.40), (.33, 3.40)], 4); ring([(.335, 3.40), (.45, 4.06)], 4, 'milk')
    ring([(.44, 4.05), (.53, 4.12), (.40, 4.18), (.33, 4.25), (.23, 4.33), (.20, 4.46), (.29, 4.59), (.29, 4.62), (.04, 4.65), (.045, 4.71), (.004, 4.76)], 4)
    rnd = random.Random(9); m.t = [tuple(c * k for c in ((.034, .033, .028) if v[2] > 3.3 else (.105, .092, .056) if v[2] > .62 else (.080, .070, .046))) for v in m.v for k in (rnd.uniform(.82, 1.12),)]
    for i in range(len(low) * n): f = low[i // n][2]; m.t[i] = tuple(c * ((1.35 if i % 2 == 0 else .16) if f else .5) for c in m.t[i])      # valleys of leaves and flutes are dirty, ribs rubbed bright
    for i in range(len(low) * n, len(m.v)):
        if any(abs(m.v[i][2] - z) < .004 for z in (1.64, 2.66)) and math.hypot(*m.v[i][:2]) < .2: m.t[i] = tuple(c * .35 for c in m.t[i])      # necks of the shaft
    return hollows(m, .22, .8, 20)      # lantern darker than the foot (303)
def doors():
    """Three black doors and two glazed ones, and their glass."""
    rnd = random.Random(5); g = Mesh(); h = PDOOR.zs - SILL_Z; black, fan = door(h, [(.35, .77), (.93, 1.92), (2.06, 2.42)]); white, fan2, panes = glass_door(h, 0); a, b = ([(0, y, SILL_Z) for y in BAYS if (y in GLAZED) == q] for q in (False, True))
    for o, y, z in a + b: glaze(g, rnd, y, z, -.33, fan, 1.6, 3.6, 3)
    for o, y, z in b: glaze(g, rnd, y, z, -.655, panes, 1.6, 2.6, rnd.randrange(8))
    return [('door_black', black, 'front', a), ('door_glass', white, 'front', b), ('glass_portico', g, 'front')]
def build():
    return [('portico_wall', back_wall(), 'front'), ('columns', column(), 'front', [(COL, y, 0, a) for y, a in zip(COLUMNS, (.3, 1.9, 4.4, 2.8, 5.5, 3.6))]), ('colblock', column_block(), 'front', [(COL, y, 0, a * math.pi / 2) for y, a in zip(COLUMNS, (0, 1, 3, 2, 0, 1))]), ('banners', banners(), 'front'), ('cap_columns', capital(True), 'front', [(COL, y, ARCHI) for y in COLUMNS]), ('cap_portico', 'cap_front', 'front', [(0, y, ARCHI) for y in COLUMNS]),
            ('entablature', entablature(), 'front'), ('ceiling', ceiling(), 'front', [(SHELF_O, y, CEILING) for y in BAYS]), ('pediment', pediment(), 'front'), ('steps', ground(), 'front'), ('lamps', lamp(), 'front', [(WALL - y, x, z, math.pi / 4) for x, y, z in ((*PEDESTALS[0], LAMP_TOP), (-7.2, 92.92, PED_TOP), (8.83, 92.92, PED_TOP), (*PEDESTALS[1], LAMP_TOP))])] + doors()
