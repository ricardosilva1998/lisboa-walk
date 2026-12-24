# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Centro de Congressos de Lisboa: vaulted hall of 1957, wavy canopy, glass entrance, newer halls, office house, car park. Built by parts/arte_antiga/stand.py. Numbers: laser (cache/roofmap, groundmap), map lines (ids in the code), photos in STUDY.md."""
import json
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from stand import MAT, ccw, flat, lin, polys
MAT['polish'] = (None, .2)      # dark shining floor under the entrance roof
WHITE, EDGE, SHEET, DARK, STONE, GREY = '#e6e4dd', '#efede6', '#b3c2cd', '#2a3138', '#c9c0ae', '#a9a59b'
big = lambda *p: Polygon(p).buffer(0)
HALL = [(-4304., -371.4), (-4304.3, -414.), (-4182., -415.3), (-4181.6, -372.8)]      # north-west, south-west, south-east, north-east
ROOF = [(-4160.5, -413.6), (-4158.8, -400.9), (-4157.7, -388.1), (-4157.2, -375.2), (-4157.4, -362.4), (-4158.2, -349.5), (-4159.6, -336.7), (-4155.4, -336.8), (-4155.3, -332.6), (-4169.3, -332.5), (-4169.3, -417.5), (-4156.3, -417.6), (-4156.2, -413.7)]
CX = (-4304.3, -4205.8); CY = (-424., -420.4); LOW = -6.45      # canopy; its foot
BLOCKS = [(box(-4341, -309.6, -4275, -290), 1.5), (box(-4292, -371.3, -4283.5, -347), 3.), (box(-4341, -357, -4279, -309.6), 5.9), (box(-4341, -377, -4283.5, -357), 2.6), (box(-4286, -346.5, -4258, -338), -1.6), (box(-4268, -341, -4208, -293), 8.3), (box(-4270, -373, -4204, -341), 6.4), (box(-4230, -331, -4166, -280), 3.4), (box(-4204, -373, -4184, -331), 4.7), (box(-4206, -426, -4168, -330), 3.2)]
def post(s, x, y, q, z0, z1): s.walls += [[x + i * q, y + j * q, x + k * q, y + l * q, z0, z1] for i, j, k, l in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]      # small walk walls round a post
def smooth(s, name, where, rods=(), balls=()):
    """Round things with rounded shading, one draw: rods (x, y, z0, z1, r, colour), balls (x, y, z, r, colour)."""
    T, C = [], []; a = np.linspace(0, 2 * np.pi, 25)
    for x, y, z0, z1, r, c in rods: p = np.c_[x + r * np.cos(a), y + r * np.sin(a)]; T += [t for (i, j), (k, l) in zip(p, p[1:]) for t in ([[i, j, z0], [k, l, z0], [k, l, z1]], [[i, j, z0], [k, l, z1], [i, j, z1]])]; C += [lin(c)] * 48
    b, h = a[::2], np.linspace(-np.pi / 2, np.pi / 2, 9)
    for x, y, z, r, c in balls:
        f = lambda i, j: [x + r * np.cos(h[j]) * np.cos(b[i]), y + r * np.cos(h[j]) * np.sin(b[i]), z + r * np.sin(h[j])]; q = [t for i in range(12) for j in range(8) for t in ([f(i, j), f(i + 1, j), f(i + 1, j + 1)], [f(i, j), f(i + 1, j + 1), f(i, j + 1)])]; T += q; C += [lin(c)] * len(q)
    s.objects.append((name, np.array(T, float), np.array(C)[:, None], None, None, where))
def dress(s, a, e, top, foot=None, plinth=True, gate=False, cope=True):
    """What keeps a long bare wall from being a blank sheet: plinth, coping, panel joints, downpipes; gate: also a lorry gate and two service doors. No photo shows these sides: all guessed, plain and likely."""
    L, u, o, slab, pane, at = s.front(a, e, EDGE); g = [s.at(*at(x, .7, 0)[:2]) for x in (0, L / 2, L)]; low = max(g) + .75 if plinth else foot; J, col = s.N('bars'), lin('#8f8d86'); line = lambda x0, x1, z0, z1, out=.03: s.pane(J, np.array(a), u, o, x0, x1, z0, z1, col, out)
    if cope: slab(0, L, top - .3, top + .22, .18, mat='white', col=EDGE); slab(0, L, top + .22, top + .28, .24, col='#8f949a')
    if plinth: slab(0, L, min(g) - 1, low, .07, mat='block', col='#b9b0a0')
    n = max(1, round(L / 3.8)); m = max(1, round((top - low) / 2.9))
    for i in range(1, n): line(L * i / n - .014, L * i / n + .014, low, top - .3)
    for j in range(1, m): z = low + (top - .3 - low) * j / m; line(0, L, z - .014, z + .014)
    doors = ((L * .30, 3.8, 3.9, '#8b979f'), (L * .62, 1.1, 2.2, '#6f7d86'), (L * .86, 1.1, 2.2, '#6f7d86')) if gate else ()
    if plinth and L > 9:
        for x in (L * i / n + .35 for i in range(1, n, 3)):
            if any(abs(x - d[0]) < d[1] / 2 + .4 for d in doors): continue
            s.N('white').rod(at(x, .12, min(g) - .2), at(x, .12, top - .3), .06, lin('#d2d0c8'), 6); slab(x - .16, x + .16, top - .75, top - .4, .24, near=True, mat='white', col='#d2d0c8')
    for x, w, h, c in doors:
        z = s.at(*at(x, .7, 0)[:2]); pane(x - w / 2, x + w / 2, z - .4, z + h, 'door', c, .1); [slab(p, q, y0, y1, .16, near=True, mat='white', col='#c4c1b8') for p, q, y0, y1 in ((x - w / 2 - .14, x - w / 2, z - .4, z + h + .14), (x + w / 2, x + w / 2 + .14, z - .4, z + h + .14), (x - w / 2, x + w / 2, z + h, z + h + .14))]
        if w > 2: [line(x - w / 2, x + w / 2, z + k, z + k + .025, .115) for k in np.arange(.3, h, .4)]      # ribs of a roller gate
def levels(s):
    W = s.way; s.next, s.raised = ['junqueira'], {'low', 'hill'}; b_ = lambda i, r: s.line(i).buffer(r, cap_style='flat', join_style='mitre')
    s.avoid = unary_union([s.feet['r17352961'], Polygon(ROOF), box(-4133, -319, -4108, -307), box(-4125, -421, -4103, -410), box(-4337, -415, -4329, -408), box(-4166, -389, -4154, -381), box(-4105, -348, -4091, -338)])      # last: a pit of 80 cm in the laser picture before the office house
    line = [(-4345, -305.6), (-4331.7, -303.8), (-4275.7, -293.8), (-4217.6, -284.), (-4205, -282.4)]
    s.levels = [('entry', big((-4169.3, -424), (-4156.6, -424), (-4153.8, -406), (-4152.3, -375), (-4153, -334), (-4169.3, -334)), -6.3, None), ('low', big(*line, (-4205, -255), (-4345, -255)), 'laser', None), ('hill', box(-4350, -440, -4030, -240), 'laser', None)]
    s.joins = [('low', 'hill', [(-4205, -282.4), (-4205, -262)])]; s.wall_of = {'hill': ('plaster', WHITE)}
    drive = unary_union([*[b_(i, 3.6) for i in (21640904, 21644525, 218562229, 218562230, 673166122, 673166130, 673166127, 673166121, 51707012, 4235655, 693637322, 430336632, 693637323, 683850618, 683851066, 440221915)], *[b_(i, 2.6) for i in (21644526, 1042104135, 673166131, 673166132, 673166124, 673166133, 673166149, 683851065, 673166150)], *[Polygon(W(i)).buffer(.3) for i in (1263282812, 1263282813)]]).buffer(1.2).buffer(-1.2)
    drive = drive.difference(unary_union([Polygon(W(i)).buffer(0) for i in (1263282808, 1263290043)])); park = unary_union([Polygon(W(218562241)).buffer(-.3), LineString([(-4056, -360.4), (-4046, -359.7)]).buffer(3), LineString([(-4103, -416.8), (-4102, -424)]).buffer(3)]).difference(drive)
    yard = big((-4332.5, -418.4), (-4305.8, -419.4), (-4305.8, -363.6), (-4333.2, -363.6), (-4328, -370.5), (-4332.5, -378)); court = box(-4285, -372, -4257, -294); strip = big((-4305.8, -419.6), (-4205.8, -420.6), (-4205.8, -414), (-4304.3, -412.8)); lane = big((-4168.3, -325.8), (-4159.8, -299), (-4163.4, -279.5), (-4175.2, -287), (-4170.4, -308))
    s.surfaces = [('asphalt', drive), ('concrete', unary_union([park, yard, court, lane])), ('grass', strip), ('slabs', s.levels[0][1])]; s.rest = {}; return s
def rim(M, at, pts, w, d, col):
    """Raised white edge along points (along, height) of a wall: w wide towards the right of the line, standing out by d."""
    q = np.array(pts, float); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; r = q + np.c_[t[:, 1], -t[:, 0]] * w
    for i in range(len(q) - 1):
        a, b, c, e = q[i], q[i + 1], r[i + 1], r[i]; f = lambda p, o: at(p[0], o, p[1]); M.quad(f(e, d), f(c, d), f(b, d), f(a, d), col); M.quad(f(a, d), f(b, d), f(b, -.05), f(a, -.05), col); M.quad(f(c, d), f(e, d), f(e, -.05), f(c, -.05), col)
def section(L):      # roof line of the hall over its width: wing, valley, round vault, valley, wing
    arch = lambda x: -3.4 + 14. * np.sqrt(np.maximum(0, 1 - (x / 20.2)**2)); top = lambda t: np.where(abs(t - L / 2) < 14.5, arch(t - L / 2), 6.4 + (abs(t - L / 2) - 14.5) * .13); return arch, top
def hall(s):
    c = [np.array(p) for p in HALL]; S, st, R = s.S('stone'), lin(EDGE), s.S('roof'); grey = np.array(lin('#a7a69f'))
    for k, (a, b) in enumerate(((c[0], c[1]), (c[2], c[3]))):      # gables: west (k = 0, open to the yard) and east (above the glass block)
        L, u, o, slab, pane, at = s.front(a, b, WHITE); arch, top = section(L); m = L / 2; t = np.unique(np.r_[0, np.linspace(m - 20, m + 20, 33), m - 14.5, m + 14.5, L]); z = top(t); M = s.S('sheet'); foot = -1.2
        s.S('white').quad(at(0, 0, -7.2), at(L, 0, -7.2), at(L, 0, foot), at(0, 0, foot), lin(WHITE), [(0, 0), (L / 4, 0), (L / 4, 1.5), (0, 1.5)])
        for p, q, y, v in zip(t, t[1:], z, z[1:]): M.quad(at(p, 0, foot), at(q, 0, foot), at(q, 0, v), at(p, 0, y), lin(SHEET), [(p / 2, foot / 2), (q / 2, foot / 2), (q / 2, v / 2), (p / 2, y / 2)])
        g = np.linspace(-1, 1, 41) * 20.05; rim(s.S('white'), at, [(m + x, float(arch(x))) for x in g], .85, .5, st)
        for e in (-1, 1): w = [(m + e * x, float(top(np.array(m + e * x)))) for x in np.linspace(14.5, m, 4)][::e]; rim(s.S('white'), at, w, .7, .5, st)
        for x in (0, L - 1.1): slab(x, x + 1.1, -7.2, 7., .5, mat='white', col=EDGE)
        slab(0, L, foot, foot + .35, .12, mat='white', col=EDGE); k2 = np.linspace(0, 2 * np.pi, 17); s.note.setdefault('portholes of the hall, middle', []).extend([at(m + i * 3., .1, 5.6) for i in range(-4, 5)])
        for i in range(-4, 5):
            for r, d, col, M2 in ((.8, .1, EDGE, 'white'), (.56, .16, '#3a4046', 'door')): s.S(M2).add([[at(m + i * 3., d, 5.6), at(m + i * 3. + r * np.cos(p), d, 5.6 + r * np.sin(p)), at(m + i * 3. + r * np.cos(q), d, 5.6 + r * np.sin(q))] for p, q in zip(k2, k2[1:])], lin(col))
        if k == 0:
            slab(0, L, -7.2, -5.5, .06, mat='block', col='#b9b0a0'); z0 = -6.2
            for x, w, h in ((4.2, 1.2, 2.3), (11.5, 4., 4.4), (17.8, 1.3, 2.4), (22.2, 4.6, 4.8), (30.6, 1.2, 2.4)): pane(x, x + w, z0 - .2, z0 + h, 'door', '#aebccb', .1)
    # roof along the hall and the plain long wall behind the newer halls
    a, b = c[1], c[2]; L = np.hypot(*(c[1] - c[0])); _, top = section(L); m = L / 2; t = np.unique(np.r_[0, np.linspace(m - 14.5, m + 14.5, 23), L]); z = top(t) + .12; f = lambda w, v: c[1] + (c[0] - c[1]) * v / L if w else c[2] + (c[3] - c[2]) * v / L; n = 12
    for i in range(n):
        for p, q, y, v in zip(t, t[1:], z, z[1:]): e = [f(1, p) * (1 - x) + f(0, p) * x for x in (i / n, (i + 1) / n)] + [f(1, q) * (1 - x) + f(0, q) * x for x in ((i + 1) / n, i / n)]; R.quad([*e[0], y], [*e[1], y], [*e[2], v], [*e[3], v], grey * (1 + .03 * ((i * 7) % 3 - 1)))
    A, B = c[3], c[0]; s.S('white').quad([*A, -7], [*B, -7], [*B, 7.42], [*A, 7.42], lin(WHITE), [(0, 0), (30, 0), (30, 3.5), (0, 3.5)])
    # south wall: ribs, lattice band, slits
    L, u, o, slab, pane, at = s.front(a, b, WHITE); W = s.S('white'); N = s.N('white'); E = L - 19.; n = 13; w = E / n; W.quad(at(0, 0, -7.2), at(L, 0, -7.2), at(L, 0, 7.1), at(0, 0, 7.1), lin(WHITE), [(0, 0), (L / 4, 0), (L / 4, 3.5), (0, 3.5)]); slab(0, L, 6.9, 7.42, .95, mat='white', col=EDGE); slab(0, L, 6.35, 6.6, .5, mat='white', col=EDGE); slab(0, L, 2.95, 3.2, .5, mat='white', col=EDGE); slab(0, E, -7.2, -5.9, .06, mat='block', col='#b9b0a0')
    for i in range(n + 1): slab(min(i * w, E - .4), min(i * w, E - .4) + .45, -7.2, 7., .75, mat='white', col=EDGE)
    for i in range(n):
        x0, x1 = i * w + .5, (i + 1) * w - .05; pane(x0, x1, 3.2, 6.35, 'stone', '#8f8f8a', .06); pane(x0, x1, 1.75, 2.95, 'glass', DARK, .05); k = 20; d = (x1 - x0) / k
        for j in range(1, 10): pane(x0 + (x1 - x0) * j / 10 - .09, x0 + (x1 - x0) * j / 10 + .09, 1.75, 2.95, 'white', EDGE, .1)
        for j in range(k):
            for e in range(4): p, q = x0 + (j + e % 2) * d, x0 + (j + 1 - e % 2) * d; zz, h = 3.2 + e * .7875, .7875; N.quad(*([at(p - .07, .38, zz), at(p + .07, .38, zz), at(q + .07, .38, zz + h), at(q - .07, .38, zz + h)]), st); p, q = q, p; N.quad(*([at(p - .07, .34, zz), at(p + .07, .34, zz), at(q + .07, .34, zz + h), at(q - .07, .34, zz + h)]), st)
def halls(s):
    glass = LineString([(-4169.25, -413.5), (-4168.35, -336.6)]); left = s.ring.difference(unary_union([shapely.Polygon(HALL).buffer(.05)]))
    for b, z in BLOCKS:
        for q in polys(left.intersection(b)):
            if q.area < 1.5: continue
            q = ccw(q); W, st = lin(WHITE), lin(EDGE)
            for a, e in [v for g in (q.exterior, *q.interiors) for c in [np.array(g.coords)[:, :2]] for v in zip(c, c[1:])]:
                L = np.hypot(*(e - a)); front = L > 15 and glass.distance(Point((a + e) / 2)) < .6      # the glass front is open below
                z0 = 1.55 if front else -8.2; s.S('white').quad([*a, z0], [*e, z0], [*e, z], [*a, z], W, [(0, z0 / 4), (L / 4, z0 / 4), (L / 4, z / 4), (0, z / 4)])
                if L > 2.5 and not front and s.free(a, e): dress(s, a, e, z, gate=L > 12 and e[0] < a[0] and a[1] > -300)      # the long sides to Rua da Junqueira have gate and doors
                elif L > 1.5 and not front: _, u, o, slab, *_ = s.front(a, e, EDGE); slab(0, L, z - .25, z + .2, .08, mat='white', col=EDGE)
            t = flat(q); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], z)]), lin('#a9a7a0'), t / 4)
        left = left.difference(b)
def entrance(s):
    """Photos 0 and 15. Below, set back: glass doors between grey columns; above them a storey whose glass front runs in a hollow curve out to the roof edge at both ends (south end guessed like the north one), white band under it; four tall columns carry the roof."""
    a, b = np.array([-4169.25, -413.5]), np.array([-4168.35, -336.6]); L, u, o, slab, pane, at = s.front(a, b, GREY); n = 21; w = L / n; low, mid, top = -2.95, -1.8, 1.5; deep = lambda x: 2.8 + 3.6 * (2 * x / L - 1)**2; W, N, B = s.S('white'), s.N('stone'), s.N('bars'); rods = []
    for i in range(n):
        x0, x1, m = i * w, (i + 1) * w, (i + .5) * w
        for p, q in ((x0 + .3, m - .09), (m + .09, x1 - .3)): pane(p, q, -6.27, low - .08, 'hallglass', '#36444c', .04); [N.rod(at((p + q) / 2 + e, .13, -5.7), at((p + q) / 2 + e, .13, -4.2), .018, lin('#c9ccd0'), 5) for e in (-.1, .1)]
        slab(m - .1, m + .1, -6.5, low, .08, col='#8f949a'); p, q = at(x0, deep(x0), 0)[:2], at(x1, deep(x1), 0)[:2]; l, v, r, slab2, pane2, at2 = s.front(p, q, EDGE)
        slab2(0, l, low, mid, .1, mat='white', col=EDGE); pane2(.09, l - .09, mid, top, 'hallglass', '#36444c', .03); slab2(-.1, .1, mid, top, .07, col='#aeb3b8'); [N.rod(at2(-.02, .16, z), at2(l + .02, .16, z), .035, lin('#d5d8da'), 6) for z in (-.95, -.12, .7)]
        W.quad(at(x0, 0, low), at(x1, 0, low), at(x1, deep(x1), low), at(x0, deep(x0), low), lin('#b9bec4'), [(x0 / 4, 0), (x1 / 4, 0), (x1 / 4, 1), (x0 / 4, 1)])
        for d in (1.2, deep(m) - .7): k = np.linspace(0, -2 * np.pi, 9); c = at(m, d, low - .02); B.add([[c, [c[0] + .16 * np.cos(e), c[1] + .16 * np.sin(e), c[2]], [c[0] + .16 * np.cos(f), c[1] + .16 * np.sin(f), c[2]]] for e, f in zip(k, k[1:])], lin('#4b4f54'))      # round lamps in the ceiling
    for x, k in ((0, 1), (L, -1)): W.quad(*[at(x, d, z) for d, z in ((0, low), (deep(x), low), (deep(x), top), (0, top))][::k], lin(WHITE))      # ends of the upper storey
    slab(0, L, low - .1, low, .1, col='#9a9fa5')
    for i in range(n + 1): x, y = at(min(max(i * w, .3), L - .3), .5, 0)[:2]; slab(max(0, i * w - .3), min(L, i * w + .3), -6.5, low, .06, col='#8f949a'); rods.append((x, y, -6.5, low, .24, '#a3a9b0')); post(s, x, y, .22, -7.5, 1)
    P = ccw(shapely.Polygon(ROOF).buffer(0)); c = np.array(P.exterior.coords)[:, :2]; W = lin(EDGE)
    for p, q in zip(c, c[1:]): l = np.hypot(*(q - p)); s.S('white').quad([*p, 1.5], [*q, 1.5], [*q, 2.35], [*p, 2.35], W, [(0, 0), (l / 4, 0), (l / 4, .2), (0, .2)])
    t = flat(P); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], 2.35)]), lin('#b9b8b2'), t / 4); s.S('white').add(np.dstack([t, np.full(t.shape[:2], 1.5)])[:, ::-1], lin('#aeb2b6'), t[:, ::-1] / 4)
    edge = LineString(ROOF[:7]); tall = [(edge.intersection(LineString([(-4175, y), (-4150, y)])).x - 2.2, y) for y in (-409.5, -390.5, -371.5, -352.5)]      # 19 m apart, by both photos
    for x, y in tall: rods.append((x, y, -6.5, top, .62, '#d3d6d9')); post(s, x, y, .56, -7.5, 1); [B.rod([x, y, z], [x, y, z + .02], .626, lin('#83888e'), 24) for z in (-4.2, -2., .2)]
    smooth(s, 'columns', 'floor', rods)
    # joints of the ceiling plates and of the dark floor
    out = P.difference(Polygon([at(0, -1, 0)[:2], *[at(x, deep(x) + .1, 0)[:2] for x in np.linspace(0, L, n + 1)], at(L, -1, 0)[:2]])); under = P.intersection(Polygon([at(x, d, 0)[:2] for x, d in ((0, 0), (L, 0), (L, 15), (0, 15))])); D = np.array(lin('#4d535a')); s.S('polish').add(np.dstack([flat(under), np.full((len(flat(under)), 3), -6.275)]), D)
    for area, z, across, along, c in ((out, top - .012, w * 2 / 3, 1.5, '#5d6165'), (under, -6.268, w, 3., '#33383d')):
        for g in [LineString([at(x, -1, 0)[:2], at(x, 15, 0)[:2]]) for x in np.arange(-4 * w, L + 9, across)] + [LineString([at(-5, d, 0)[:2], at(L + 5, d, 0)[:2]]) for d in np.arange(.8, 14, along)]: t = flat(area.intersection(g.buffer(.013, cap_style='flat'))); t = t if z < 0 else t[:, ::-1]; B.add(np.dstack([t, np.full(t.shape[:2], z)]), lin(c))
    # screen of glass slats at the north end, from the upper storey's front to the end of the roof; the way out beside the doors stays open
    p, q = (-4161.9, -336.95), (-4155.5, -336.95); l, *_, slab3, _, at3 = s.front(p, q, '#c9ccd0'); s.barrier([p, q], 3., GREY, mat=None)
    for x in (0, l / 2, l): slab3(x - .06, x + .06, -6.4, top, .12)
    for z in (-2.95, 1.3): slab3(0, l, z, z + .12, .12)
    for z in np.arange(-6.1, 1.25, .16): N.box(at3(l / 2, .06, z), [1, 0], (l, .1, .02), lin('#a9bdb6'))
    s.note['entrance columns, foot and radius'] = [[x, y, -6.3, .62] for x, y in tall] + [[x, y, -6.3, r] for x, y, _, _, r, _ in rods if r < .5]
def canopy(s):
    """Straight end piece, then 16 round concrete waves on pillars at the valleys, benches between them (photos 4, 7, 8)."""
    y0, y1 = CY; M, C, U = s.S('canopy'), lin('#a49c8b'), lin('#8d8272'); valley, rise, th, n = LOW + 2.5, 1.1, .15, 16; xs = np.linspace(CX[0] + 2.9, CX[1] - .3, n + 1); line = [(CX[0], valley + .1), (CX[0] + 2.4, valley + .1)] + [(xs[i] + (xs[i + 1] - xs[i]) * t, valley + rise * 4 * t * (1 - t)) for i in range(n) for t in np.linspace(0, 1, 9)[(0 if i == 0 else 1):]]
    for (xa, za), (xb, zb) in zip(line, line[1:]):
        for z, col, back in ((th, C, 0), (0, U, 1)): q = [[xa, y0, za + z], [xb, y0, zb + z], [xb, y1, zb + z], [xa, y1, za + z]]; uv = [(xa / 4, 0), (xb / 4, 0), (xb / 4, .9), (xa / 4, .9)]; M.quad(*(q[::-1] if back else q), col, uv[::-1] if back else uv)
        for y, k in ((y0, 1), (y1, -1)): q = [[xa, y, za], [xb, y, zb], [xb, y, zb + th], [xa, y, za + th]]; M.quad(*q[::k], C)
    M.quad([CX[0], y1, line[0][1]], [CX[0], y0, line[0][1]], [CX[0], y0, line[0][1] + th], [CX[0], y1, line[0][1] + th], C); W = s.S('white'); st = lin(EDGE); y = -421.35; feet = [CX[0] + 1.6, *xs]
    for x in feet:
        g = s.at(x, y - 1); p, q = [[(-.32, -.26), (.32, -.26), (.32, .26), (-.32, .26)], [(-.5, -.26), (.5, -.26), (.5, .26), (-.5, .26)]]; h = valley + .12
        for i in range(4): j = (i + 1) % 4; W.quad([x + p[i][0], y + p[i][1], g - .3], [x + p[j][0], y + p[j][1], g - .3], [x + q[j][0], y + q[j][1], h], [x + q[i][0], y + q[i][1], h], st)
        s.walls += [[x + i * .45, y + j * .3, x + k * .45, y + l * .3, g - 1, g + 2.4] for i, j, k, l in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]
    for a, b in zip(feet[1:], feet[2:]):
        x = (a + b) / 2; g = s.at(x, y - 1); l = b - a - 1.1; B = s.S('stone'); B.box([x, y, g + .33], [1, 0], (l, .52, .13), lin('#b3a88f')); [B.box([x + e * l * .33, y, g - .1], [1, 0], (.32, .4, .44), lin('#a89c84')) for e in (-1, 1)]
        s.walls += [[x + i * l / 2, y + j * .3, x + k * l / 2, y + m * .3, g - 1, g + .5] for i, j, k, m in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]
    s.note['canopy pillars, foot'] = [[x, y, s.at(x, y - 1)] for x in feet]
def fence(s, line, h=2.1, k='fence'):      # white frames with mesh, near by only: panels and a double gate of the small-objects team (photo 6)
    s.barrier(line, h, WHITE, mat=None); s.note.setdefault(k, []).append([[*p, s.at(*p)] for p in line]); T = {'fence_2m': [], 'gate_2m': []}
    for e, (a, b) in enumerate(zip(line, line[1:])):
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b - a)); n = max(1, round(L / 2)); w = np.degrees(np.arctan2(*(b - a)[::-1]))
        for i in range(n): p = a + (b - a) * (i + .5) / n; T['gate_2m' if e == 1 and i in (n // 2, n // 2 + 1) else 'fence_2m'].append([round(float(q), 3) for q in (*p, s.at(*p), w, L / n / 2)])
    (s.D / 'data/things.json').write_text(json.dumps(T))
def office(s):
    q = s.houses['1263282824']['ring']; P = ccw(shapely.Polygon(q).buffer(0)); W, st = lin(WHITE), lin(EDGE); G = s.glass; g = s.body(G, -2.6, '#b9b6ae', mat='plaster'); s.body(P, 3.3, WHITE, -2.6, 'white'); t = flat(P.difference(G)); s.S('white').add(np.dstack([t, np.full(t.shape[:2], -2.6)])[:, ::-1], lin('#d5d3cb'), t[:, ::-1] / 4); t = flat(P); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], 3.3)]), lin('#b1afa8'), t / 4)
    a, b = np.array([-4129.5, -344.1]), np.array([-4071.4, -343.2]); L, u, o, slab, pane, at = s.front(a, b, EDGE); slab(0, L, 3.05, 3.45, .12, mat='white', col=EDGE); slab(0, L, -2.75, -2.45, .1, mat='white', col=EDGE); f = (L - 1.6) / 32; [pane(.8 + i * f + .085, .8 + (i + 1) * f - .085, -.85, 0., 'shopglass', DARK, .04) for i in range(32)]
    for x in 1.7 + 6.8 * np.arange(9): p = at(x, -.5, 0)[:2]; z = s.at(*p); s.S('stone').box([*p, z - .2], u, (.5, .5, -2.6 - z + .2), lin('#d9d6cd')); s.walls += [[p[0] + i * .3, p[1] + j * .3, p[0] + k * .3, p[1] + l * .3, z - 1, z + 3] for i, j, k, l in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1))]
    a2, b2 = a - o * 2.9, b - o * 2.9; L2, u, o, slab2, pane2, at2 = s.front(a2, b2, EDGE); cols = [5.1, *(1.7 + 6.8 * np.arange(1, 8)), L - 5.1]      # light glass front, set back; open corners at both ends
    for x0, x1 in zip(cols, cols[1:]): z = max(s.at(*at2(x, .7, 0)[:2]) for x in (x0, x1)); pane2(x0 + .12, x1 - .12, z + .35, -2.85, 'shopglass', DARK, .05); slab2(x0, x1, z - .5, z + .35, .3, col='#c9c5ba')
    for R, top, kw in ((P, 3.3, dict(foot=-2.6, plinth=False)), (ccw(G), -2.6, dict(cope=False))):      # end walls and north side: no photo
        c = np.array(R.exterior.coords)[:, :2]
        for p, q in zip(c, c[1:]):
            if np.hypot(*(q - p)) > 5 and s.free(p, q) and not (q[0] - p[0] > 40 and p[1] < -338): dress(s, p, q, top, **kw)
    U = big(tuple(a - o * 1.6 + u * 1.6), tuple(b - o * 1.6 - u * 1.), tuple(b - o * 12 - u * 1.), tuple(a - o * 12 + u * 1.6)); s.body(U, 5.8, WHITE, 3.2, 'white'); L3, u, o, slab3, pane3, at3 = s.front(a - o * 1.6 + u * 1.6, b - o * 1.6 - u, EDGE); w = L3 / 28; [pane3(i * w + .16, (i + 1) * w - .16, 4., 5.3, 'glass', DARK, .05) for i in range(28)]
    X = L3 - 20.; t = flat(U.buffer(.5, join_style='mitre')); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], 6.05)]), lin('#b9b8b2'), t / 4); slab3(-.5, X, 5.75, 6.05, .55, mat='white', col=EDGE); line = [(X - .5, 5.95), (X + 3.2, 7.9), (X + 10., 6.7), (L3 + 1.2, 8.3)]; R = s.S('white')      # butterfly roof
    for (xa, za), (xb, zb) in zip(line, line[1:]):
        f, k = 1.5, -12.; p = [at3(xa, f, za), at3(xb, f, zb), at3(xb, k, zb), at3(xa, k, za)]; up = [[*v[:2], v[2] + .28] for v in p]; R.quad(*up, st); R.quad(*p[::-1], lin('#cfccc3')); R.quad(p[0], p[1], up[1], up[0], st); R.quad(p[2], p[3], up[3], up[2], st)
        s.S('white').quad(at3(xa, 0, 5.7), at3(xb, 0, 5.7), at3(xb, 0, zb), at3(xa, 0, za), W)
    e = line[-1]; f, k = 1.5, -12.; p = [at3(e[0], f, e[1]), at3(e[0], k, e[1])]; R.quad(p[0], p[1], [*p[1][:2], e[1] + .28], [*p[0][:2], e[1] + .28], st); R.quad(at3(L3, 0, 5.7), at3(L3, k + 1, 5.7), at3(L3, k + 1, 8.), at3(L3, 0, 8.), W)
def carpark(s):
    """Photos 9 and 15: flagpoles without flags at the west edge, ball lamps, kerb stones, low steel posts on the south and east edge. Counts by eye; posts keep 1.3 m from every way."""
    ways = unary_union([LineString([p[:2] for p in w]) for w in json.loads((s.D / 'data/ways.json').read_text()).values()]); strips = [q for q in polys(s.Z['hill|paving']) if box(-4152, -421.5, -4046, -343).contains(q) and q.area > 5]; K, B = s.N('stone'), s.N('bars')
    for y in np.linspace(-390, -367, 12): z = s.at(-4132.3, y); s.S('white').rod([-4132.3, y, z - .2], [-4132.3, y, z + 9.6], .075, lin('#f2f1ec'), 8, .045); post(s, -4132.3, y, .1, z - 1, z + 2.4)
    lamps = [(-4120., -350.2), (-4088.5, -350.2), (-4132.2, -402.), (-4132.2, -358.), (-4111., -418.3), (-4075., -416.8), (-4051.6, -404.), (-4053.4, -372.)]; Z = [s.at(*p) for p in lamps]
    for (x, y), z in zip(lamps, Z): B.rod([x, y, z - .1], [x, y, z + 4.1], .055, lin('#a5a9ab'), 8, .04); B.rod([x, y, z - .1], [x, y, z + .7], .09, lin('#a5a9ab'), 8); post(s, x, y, .1, z - 1, z + 2.4)
    smooth(s, 'lamps', 'part', balls=[(x, y, z + 4.32, .25, '#efe8cc') for (x, y), z in zip(lamps, Z)]); low = []
    for q in strips:
        c = np.array(shapely.segmentize(ccw(q).exterior, 3.).coords)[:, :2]
        for a, b in zip(c, c[1:]):
            l = np.hypot(*(b - a))
            if l > .3: m = (a + b) / 2; v = (b - a) / l; m = m + np.array([-v[1], v[0]]) * .07; K.box([*m, s.at(*m) - .12], v, (l, .16, .15), lin('#cfcabd'))
    for line in (LineString([(-4131., -419.8), (-4048.6, -415.)]), LineString([(-4048.6, -414.), (-4053., -363.8)])):
        for d in np.arange(0, line.length, 1.9):
            p = line.interpolate(d); on = min(strips, key=p.distance)
            if not on.contains(p) or ways.distance(p) < 1.3 or min(p.distance(Point(l)) for l in lamps) < .5: continue
            z = s.at(p.x, p.y); B.rod([p.x, p.y, z - .1], [p.x, p.y, z + .85], .045, lin('#7c8083'), 7); low.append(p); post(s, p.x, p.y, .06, z - 1, z + .85)
    s.note['flagpoles x, y first and last'], s.note['ball lamps'] = [[-4132.3, -390], [-4132.3, -367]], [[*p, z] for p, z in zip(lamps, Z)]; print(len(low), 'low posts,', len(strips), 'strips with kerbs')
def street_wall(s, line, h):
    """Wall along Rua da Junqueira: coping, plinth, pillars and a shut gate on the street side (no photo, guessed). The pieces of 4 m are those of barrier(); the ground behind is up to 1 m higher, its edge lies 30 cm before the wall's middle: plinth and gate cover it."""
    s.barrier(line, h, WHITE); a, b = np.array(line, float)[::-1]; n = int(np.hypot(*(b - a)) // 4); q = [a + (b - a) * i / n for i in range(n + 1)]
    for i, (c, d) in enumerate(zip(q, q[1:])):
        L, u, o, slab, pane, at = s.front(c, d, EDGE); z = [s.at(*c), s.at(*d)]; t = max(z) + h; g = min(s.at(*at(x, .6, 0)[:2]) for x in (.1, L - .1)); k = max(g + .5, max(z) + .08); s.S('stone').box([*(c + d) / 2, t], u, (L + .1, .46, .1), lin('#b7b2a6'))
        slab(-.2, .2, g - .4, t + .02, .26, base=.15, near=True, mat='white', col=EDGE)
        if i != n // 2: slab(0, L, g - .4, k, .2, base=.15, mat='block', col='#b9b0a0')
        else: slab(.2, L - .2, g - .3, t - .1, .2, base=.15, mat='door', col='#7d8a90'); s.pane(s.N('bars'), c, u, o, L / 2 - .015, L / 2 + .015, g, t - .1, lin('#3c4348'), .37)
def clear(s, line, r=1.9):
    """Trunks on or behind the street wall come out onto the pavement (their crowns hide the wall in the laser picture); then every trunk must stand 1.5 m from walls and houses."""
    f = s.D / 'data/trees.json'; T = json.loads(f.read_text()); w = LineString(line); v = np.subtract(line[1], line[0]) / w.length; o = np.array([-v[1], v[0]])
    for t in (t for l in T.values() for t in l):
        d = w.distance(Point(t[:2]))
        if d < r: p = np.array(w.interpolate(w.project(Point(t[:2]))).coords[0]) + o * r; t[:3] = [round(float(p[0]), 1), round(float(p[1]), 1), round(s.at(*p) + .02, 2)]
        p = Point(t[:2]); assert min(s.built.distance(p), w.distance(p)) >= 1.5, t
    f.write_text(json.dumps(T))
def build(s):
    s.note = {}; Q = lambda i: Polygon(s.houses[i]['ring']).buffer(0); arms = unary_union([box(-4169.2, -418, -4150, -413), box(-4168.2, -337.2, -4150, -332)]); s.ring = max(polys(Q('r17352961').difference(Polygon(s.way(1263282804))).difference(arms).difference(box(-4207, -421.2, -4200.6, -430))), key=lambda g: g.area)
    P = Q('1263282824'); s.glass = max(polys(P.difference(big((-4131, -341.2), (-4069, -340.3), (-4069, -346), (-4131, -347))).difference(box(-4131, -347, -4124.5, -333)).difference(box(-4076.4, -347, -4069, -333))), key=lambda g: g.area); s.feet['r17352961'], s.feet['1263282824'] = unary_union([s.ring, shapely.Polygon(HALL).buffer(0)]), s.glass
    for i in ('1263282820', '1263282823'): del s.feet[i]
    for i in ('r17352961', '1263282824', '1263282820', '1263282823', '1263282797'): s.own[i] = 1
    levels(s).ground(); s.solid(); s.plain({'491679225': '#e3cfc4', '655899792': '#dfdcd3', '655899793': '#d9d2c2'}, ('655899793', '1263282798', '1263282801'))
    k = s.feet['1263282797']; s.body(k, -3.5, EDGE, mat='white'); t = flat(k.buffer(.25, join_style='mitre')); s.S('roof').add(np.dstack([t, np.full(t.shape[:2], -3.4)]), lin('#cfcdc6'), t / 4); r = ccw(k.buffer(.25, join_style='mitre')); [s.S('white').quad([*a, -3.65], [*b, -3.65], [*b, -3.4], [*a, -3.4], lin(EDGE)) for a, b in zip(r.exterior.coords, r.exterior.coords[1:])]; s.windows(ccw(k), -3.5, storey=9, bay=3., w=1.1, h=1., top=.9, doors=False)
    hall(s); halls(s); entrance(s); canopy(s); office(s); fence(s, [(-4205.9, -420.75), (-4304.3, -420.05), (-4332.5, -418.7), (-4332.5, -378), (-4328., -370.5), (-4328., -363.6)])
    edge = s.O.buffer(-1.5); kerb = [[*edge.exterior.interpolate(edge.exterior.project(Point(t[:2]))).coords[0], *t[2:]] for t in json.loads((s.D / 'data/tree_tops.json').read_text()) if t[1] < -422 and not s.O.contains(Point(t[:2])) and s.O.distance(Point(t[:2])) < 5]      # crowns that lean over the avenue: the trunk stands on our pavement
    wall = [(-4275.6, -294.), (-4217.6, -284.3)]; street_wall(s, wall, 2.2); carpark(s); s.trees(kinds=lambda x, y, h: 'pine' if y < -422 and x < -4150 and h > 9 else None, more=[[-4285., -417.2, -6.4, 6.5], *kerb]); clear(s, wall); (s.D / 'data/spots.json').write_text(json.dumps({k: np.round(np.array(v, float), 2).tolist() for k, v in s.note.items()}, ensure_ascii=False, indent=1)); return s
