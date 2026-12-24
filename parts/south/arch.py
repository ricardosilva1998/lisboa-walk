# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A: the Arco do Bandeira in full, its passage and Rua dos Sapateiros behind it. u = metres from the arch axis, g = -1 east half, 1 west half."""
from kit import *
from plan import *
from openings import cloth
KERB, G = G, BASE                                          # stone runs on down below the pavement
SEAM = 5.66; BLOCKS = []                                    # height where the two painted sheets of the stone meet (paint.py); outlines of the rusticated stones, for their tones
S0 = -AX; rng = random.Random(1755)
S = lambda g, u: S0 + g * u
def poly(g, pts): p = [(S(g, u), z) for u, z in pts]; return p if g > 0 else p[::-1]
def both(pts): return [(S(-1, u), b) for u, b in pts] + [(S(1, u), b) for u, b in pts[::-1]]      # path for the east half, mirrored on
def slab_u(m, g, u0, u1, o0, o1, z0, z1, mat='stone', b=.006): a, c = sorted((S(g, u0), S(g, u1))); box(m, o0, o1, a, c, z0, z1, mat, b, True)

def frame(m):
    """Pilasters, set-back strips, smooth ashlar, ochre field, entablature, pediment."""
    y0, y1, z0, z1 = YELLOW; w = Mesh(); block = (S(-1, OUTER + .012), S(1, OUTER + .012), G, 5.66); wall(w, -4.72, 3.5, G, 15.2, [(-y0, -y1, z0, z1), block], 'stone', 3); m.join(w, (ASH, 0, 0)); reveal(m, [(block[0], G), (block[1], G), (block[1], 5.66), (block[0], 5.66)], .05, ASH)
    rect = [(-y0, z0), (-y1, z0), (-y1, z1), (-y0, z1)]; reveal(m, rect, FIELD, ASH); w = Mesh(); a = WIN['w'] + .02; wall(w, -y0, -y1, z0, z1, [(S0 - a, S0 + a, z0, WIN['z1'] + .02)], 'field', 9); m.join(w, (FIELD, 0, 0))
    for x0, x1 in PILS: [solid(m, -x0, -x1, 0, PIL, *z, 'stone', .006) for z in ((G, SEAM), (SEAM, 15.2))]; solid(m, -x0 - .03, -x1 + .03, 0, PIL + .04, G, .50, 'stone', .02)
    for x0, x1 in STRIPS: [solid(m, -x0, -x1, -.1, STRIP, *z, 'stone', .005) for z in ((G, SEAM), (SEAM, 15.2))]; solid(m, -x0, -x1, 0, STRIP + .04, G, .50, 'stone', .02)
    (a0, a1), (b0, b1) = PILS; e0, e1 = STRIPS[0][0], STRIPS[1][1]
    p = [(-e0, .01), (-e0, STRIP), (-a0, STRIP), (-a0, PIL), (-a1, PIL), (-a1, ASH), (-b0, ASH), (-b0, PIL), (-b1, PIL), (-b1, STRIP), (-e1, STRIP), (-e1, .01)]; mould(m, p, ARCHITRAVE, caps=True); mould(m, p, BED, caps=True)
    p = [(-e0, STRIP), (-a0, STRIP), (-a0, PIL), (-b1, PIL), (-b1, STRIP), (-e1, STRIP)]; mould(m, p, CORONA, caps=True)
    crest = [(-x, z) for x, z in CREST]; r = Mesh(); mould(r, crest, RAKE, kind='face', caps=True, cut=(0, 1)); m.join(clipped(r, 15.44))
    for t in ENDS: prism(m, t, 0, .54, 'stone')                 # the lower mouldings step forward over the pilasters; shortcut: plain face, mould it when seen closer than 1000
    a, z0, z1 = LEDGE; k = (z1 - crest[0][1]) / (crest[1][1] - crest[0][1]); solid(m, *(e[0] + (crest[1][0] - e[0]) * k for e in (crest[0], crest[2])), -.9, a, z0, z1, 'stone', .01)
    prism(m, [crest[0], crest[2], crest[1]], -1.0, .06, 'field'); m.add([(-1.0, *p) for p in crest], [[0, 1, 2]], 'stone')
def clipped(mesh, z):
    """The part of a closed mesh above z."""
    import bmesh
    me = bpy.data.meshes.new('t'); me.from_pydata(mesh.v, [], mesh.f); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_inner=True); b.verts.index_update()
    out = Mesh(); out.add([v.co[:] for v in b.verts], [[v.index for v in f.verts] for f in b.faces], mesh.m[0]); b.free(); bpy.data.meshes.remove(me); return out
def flame(m, c, z, h, r):
    """Carved flame on an urn: rings of thick blunt buds that lean out at the tip, one on top (1000)."""
    o, s = c; lathe(m, [(r * .8, z), (r * .85, z + h * .35), (r * .5, z + h * .7), (.01, z + h * .85)], (o, s, 0), 'stone', 8)
    for k, (z0, L, r0, r1, n) in enumerate(((0, .42, .84, 1.12, 8), (.20, .42, .74, 1.02, 7), (.42, .38, .50, .72, 5), (.62, .38, .0, .06, 1))):
        for i in range(n):
            a = math.tau * (i + k * .5) / n + rng.uniform(-.1, .1); q = lambda R, t: (o + r * R * math.cos(a), s + r * R * math.sin(a), z + h * t); e = r * rng.uniform(.27, .33); L_ = L * rng.uniform(.88, 1.1)
            tube(m, [q(r0, z0), q(r0 + (r1 - r0) * .35, z0 + L_ * .45), q(r0 + (r1 - r0) * .7, z0 + L_ * .85), q(r1, z0 + L_)], [e * .8, e * 1.1, e * .85, e * .30], 'stone', 6, True)
def urns(m_):
    m = Mesh()
    u = URN; c = (u['o'], -u['x']); w, z0, z1 = u['plinth']; solid(m, c[1] - w, c[1] + w, c[0] - w, c[0] + w, z0, z1, 'stone', .02); ringed(m, c, u['foot'], 20); lathe(m, u['body'], (*c, 0), 'stone', 28); flame(m, c, *u['flame']); r, z = u['ears']; low = [q for q in u['body'] if 19.27 < q[1] < 19.7]; [tube(m, [(c[0] + q * math.cos(a), c[1] + q * math.sin(a), h) for q, h in low], [.016, .03, .04, .012], 'stone', 5, True) for a in np.arange(14) * math.tau / 14]
    for k in range(4):                                          # acanthus handles on the shoulder
        a = math.tau * k / 4; d = np.array([math.cos(a), math.sin(a), 0]); q = np.array([*c, 0]) + d * r
        t = np.array([-d[1], d[0], 0])
        for dz, e, R in ((-.20, 0, .055), (-.08, -.07, .07), (-.08, .07, .07), (.03, 0, .085)): ball(m, q + t * e + (0, 0, z + dz), (R, R, R * 1.2), 'stone', 7, 5)
        for e, L in ((-.08, .16), (0, .22), (.08, .16)): blade(m, q + t * e + (0, 0, z + .02), d * .35 + np.array([0, 0, 1.]), d, L, .10, 'stone', curl=-.4)
    v = VASE; w, z0, z1 = v['plinth']
    for x, k, cut in v['x']:
        c = (v['o'], -x); solid(m, c[1] - w, c[1] + w, c[0] - w, c[0] + w, z0, z1 - .15, 'stone', .01); solid(m, c[1] - w - .02, c[1] + w + .02, c[0] - w - .02, c[0] + w + .02, z1 - .15, z1, 'stone', .015); ringed(m, c, [(r * k, z) for r, z in v['body']], cut, False); flame(m, c, *v['flame'])
    m.m = ['urn'] * len(m.m); m_.join(m)
def ringed(m, c, prof, p, smooth=True):
    """Turned body whose plan is a square with rounded corners; p = 2 is round."""
    n, k = 16, len(prof); w = [math.tau * i / n for i in range(n)]; f = [(abs(math.cos(a)) ** p + abs(math.sin(a)) ** p) ** (-1 / p) for a in w]; m.add([(c[0] + r * e * math.cos(a), c[1] + r * e * math.sin(a), z) for r, z in prof for a, e in zip(w, f)], [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(k - 1) for i in range(n)] + [[(k - 1) * n + i for i in range(n)]], 'stone', smooth)
def scroll(m, g, K, leaf=False):
    """Consoles: die with a rosette, body swinging back to the wall with two flutes (or a leaf), foot cap and drop."""
    for u0, u1 in K['u']:
        c = S(g, (u0 + u1) / 2); a = (u1 - u0) / 2; z0, z1, o1 = K['die']; box(m, 0, o1, c - a, c + a, z0, z1, 'stone', .008, True)
        if leaf: i = .05; panel(m, o1, c - a + i, c + a - i, z0 + i, z1 - i, .018, .012)
        if not leaf:
            q = (o1 + .004, c, (z0 + z1) / 2); R = min(a, (z1 - z0) / 2) * .58
            for k in range(8): w = math.tau * k / 8; ball(m, (q[0], c + R * .62 * math.cos(w), q[2] + R * .62 * math.sin(w)), (.022, R * .36, R * .36), 'stone', 7, 5)
            ball(m, (q[0] + .012, c, q[2]), (.022, R * .3, R * .3), 'stone', 7, 5); tube(m, [(q[0], c + R * 1.15 * math.cos(w), q[2] + R * 1.15 * math.sin(w)) for w in np.linspace(0, math.tau, 17)], .010, 'stone', 5)
        B = K['body']; n = len(B); t = (-1, -.62, -.56, -.20, -.14, .14, .20, .56, .62, 1); hw = np.interp([-z for _, z in B], [-B[0][1], -B[-1][1]], K['hw']); deep = lambda j, x: .035 * a / .165 * (abs(x) in (.20, .56) and 0 < j < n - 1)
        if leaf: deep = lambda j, x: -.05 * (1 - abs(x)) * (j in (1, 2, 3)) - (.03 if abs(x) < .15 else 0) * (0 < j < n - 1)
        v = [(o - deep(j, x), c + x * h, z) for j, ((o, z), h) in enumerate(zip(B, hw)) for x in t]; k = len(t); m.add(v, [[(j + 1) * k + i, (j + 1) * k + i + 1, j * k + i + 1, j * k + i] for j in range(n - 1) for i in range(k - 1)], 'stone')
        for e, r in ((0, 1), (k - 1, -1)): side = [v[j * k + e] for j in range(n)]; m.add(side + [(0, side[-1][1], side[-1][2]), (0, side[0][1], side[0][2])], [list(range(n + 2))[::-r]], 'stone')
        m.add([v[(n - 1) * k], v[n * k - 1], (0, v[-1][1], B[-1][1]), (0, v[(n - 1) * k][1], B[-1][1])], [[3, 2, 1, 0]], 'stone')
        if 'cap' in K:
            y0, y1, oo, w = K['cap']; box(m, 0, oo, c - w, c + w, y0, y1, 'stone', .008, True); h = y0 - K['drop']; f = oo - .06
            prism(m, [(c + x * w, y0 - h * q) for x, q in ((-.9, 0), (-1, .3), (-.72, .62), (-.3, .85), (0, 1), (.3, .85), (.72, .62), (1, .3), (.9, 0))], .05, f * .8, 'stone', .015)
            for x, q, R in ((-.55, .25, .42), (.55, .25, .42), (0, .3, .34), (0, .62, .30)): ball(m, (f * .8, c + x * w, y0 - h * q), (.035, R * w, R * w), 'stone', 7, 5)
        elif leaf: tube(m, [(B[-1][0] + .02, c - K['hw'][1], B[-1][1] + .05), (B[-1][0] + .02, c + K['hw'][1], B[-1][1] + .05)], .055, 'stone', 8, True)

def window_bay(m, coll_glass):
    """French window with its stone surround, flaring foot, consoles, cornice, side hoods and the ogee."""
    w, z0, z1 = WIN['w'], WIN['z0'], WIN['z1']; top = 11.55
    ear = [(x - AX, z) for x, z in seen(EAR_O, EAR, .1)]; ear = ear[:-1] + [(EAR_U, ear[-1][1])]
    for g in (-1, 1):
        prism(m, poly(g, [(w + .02, z0), *ear, (EAR_U, top), (w + .02, top)]), 0, EAR_O, 'stone', .012)                              # ear slab with the flaring foot
        a, b = PIER; slab_u(m, g, a, b, 0, PIER_O, z0, top); slab_u(m, g, a - .06, b + .05, 0, PIER_O - .06, z0, top); s = sorted((S(g, a + .03), S(g, b - .03))); panel(m, PIER_O, *s, z0 + .25, 9.98, .035, .015)
        slab_u(m, g, a - .06, b + .12, 0, PIER_O + .05, z0, z0 + .14)
        slab_u(m, g, *DIE['u'], 0, DIE['o'], *DIE['z']); scroll(m, g, WSCROLL)
        slab_u(m, g, b + .02, EAR_U + .05, 0, EAR_O + .05, 11.12, 11.17)
    jamb = [(S(-1, w), z0), (S(-1, w), z1), (S(1, w), z1), (S(1, w), z0)]                                                              # architrave round the opening, runs up from the balcony and over
    mould(m, jamb, [(0, -.25), (0, .10), (.015, .125), (.045, .125), (.05, JAMB_O - .02), (.06, JAMB_O - .01), (.20, JAMB_O - .01), (.205, JAMB_O + .02), (.25, JAMB_O + .03), (.255, JAMB_O), (.29, 0)], kind='face')
    slab_u(m, 1, -PIER[0], PIER[0], 0, .12, z1 + .2, top); mould(m, [(S(-1, PIER[0]), .10), (S(1, PIER[0]), .10)], [(0, 11.02), (.05, 11.03), (.08, 11.06), (.09, 11.12), (.12, 11.13), (.12, 11.17), (0, 11.18)], caps=True)
    mould(m, both(CROWN_PATH), CROWN, caps=True); q = both(CROWN_PATH); m.add([(o, s, 11.82) for s, o in q], [list(range(len(q)))], 'stone')
    og = both([(x - AX, z) for x, z in seen(.55, OGEE, .4)][:-1]); apex = seen(.55, OGEE[-1:], .4)[0]; og.insert(len(og) // 2, (S0, apex[1])); k = Mesh(); mould(k, og, OGEE_SEC, kind='face', caps=True); pointed(k, len(og), len(OGEE_SEC)); m.join(k)
    rim = [(s, max(z - .42, 11.80)) for s, z in og]; prism(m, [(rim[0][0], 11.80), (rim[-1][0], 11.80)] + rim[::-1], 0, .06, 'stone')
    wing = [(x - AX, z) for x, z in seen(.90, WING, .4)]
    for g in (-1, 1):                                       # the moulding turns the corner at its inner end and runs back to the wall
        k = Mesh(); mould(k, [(S(-1, u), z) for u, z in wing] if g < 0 else [(S(1, u), z) for u, z in wing[::-1]], WING_SEC, kind='face'); w_, n = len(WING_SEC), len(k.v); end, near, out = (range(n - w_, n), n - 2 * w_, range(w_)) if g < 0 else (range(w_), w_, range(n - w_, n)); t = np.array(k.v[end[0]]) - k.v[near]; t /= np.linalg.norm(t)
        for i in end: k.v[i] = tuple(np.array(k.v[i]) + t * 1.1 * max(0, k.v[i][0] - .74))
        p = [k.v[i] for i in end[1:-1]]; m.join(k); q = [(.05, y, z) for _, y, z in p]; strip(m, *((q, p) if g < 0 else (p, q)), 'stone'); m.add([k.v[i] for i in out], [list(range(w_))[::g * -1]], 'stone')
    # joinery: thick green frame, white casements, the east leaf stands open
    f0, f1 = WIN['fan']; B = lambda m, a, b, c, d, o, mat, t=.06: box(m, o - t, o, a, b, c, d, mat, .005, True); o = -.02; n = Mesh(); fr = .145
    for q in ((S0 - w, S0 - w + fr, z0, z1), (S0 + w - fr, S0 + w, z0, z1), (S0 - w + fr, S0 + w - fr, z1 - .17, z1), (S0 - w + fr, S0 + w - fr, f0, f1), (S0 - .055, S0 + .055, f1, z1 - .17)): B(n, *q, o, 'green', .12)
    def leaf(a, b, c, d, bars=(), foot=.09):
        k = Mesh(); t = .085
        for q in ((a, a + t, c, d), (b - t, b, c, d), (a + t, b - t, d - t, d), (a + t, b - t, c, c + foot)): B(k, *q, o - .03, 'white')
        for z in bars: B(k, a + t, b - t, z - .018, z + .018, o - .045, 'white', .03)
        k.add([(o - .06, a + t, c + foot), (o - .06, b - t, c + foot), (o - .06, b - t, d - t), (o - .06, a + t, d - t)], [[0, 1, 2, 3]], 'shopglass'); return k
    e = w - fr
    for a, b in ((S0 - e, S0 - .055), (S0 + .055, S0 + e)): n.join(leaf(a, b, f1, z1 - .17, (), .085))
    n.join(leaf(S0, S0 + e, z0 + .05, f0, WIN['bars'], .30)); k = leaf(0, e, z0 + .05, f0, WIN['bars'], .30); n.join(turn(k, 78, o - .03, S0 - e, 0)); coll_glass.join(n)      # hinged on the east jamb, swung into the room
def pointed(k, n, w):
    """Under the sharp tip the inner lines of the moulding cross over: cut each one where it meets the axis."""
    c = n // 2
    for j in range(w):
        for g in (-1, 1):
            line = [np.array(k.v[(i if g < 0 else n - 1 - i) * w + j]) for i in range(c + 1)]; i = next(i for i, p in enumerate(line) if i == c or (p[1] - S0) * g < 0)
            if i < c or abs(line[c][1] - S0) > 1e-9: a, b = line[i - 1], line[i]; hit = a + (b - a) * (a[1] - S0) / (a[1] - b[1])
            else: hit = line[c]
            for q in range(i, c + 1): k.v[(q if g < 0 else n - 1 - q) * w + j] = tuple(hit)
    assert all(abs(k.v[c * w + j][1] - S0) < 1e-6 for j in range(w)), 'the ogee tip is off its axis'
def room(m):
    """The room behind the French window; ends 0.7 m before the rear front, whose place the real street takes (parts/sapateiros has its own window there); closed all round, so that no viewer looks through it into the open; its far window (1000) shows dim blue sky, half behind a curtain."""
    y0, y1, z0, z1, d = S0 - 3.4, S0 + 3.4, 5.93, 11.3, -10.05; m.add([(-.15, y0, z0), (-.15, y1, z0), (d, y1, z0), (d, y0, z0), (-.15, y0, z1), (-.15, y1, z1), (d, y1, z1), (d, y0, z1)], [[0, 1, 2, 3], [7, 6, 5, 4], [4, 0, 3, 7], [1, 5, 6, 2]], 'dark')
    w = Mesh(); wall(w, y0, y1, z0, z1, [(S0 - WIN['w'], S0 + WIN['w'], z0, WIN['z1'])], 'dark', 9); m.join(w, (-.15, 0, 0)); a, b, c, e = FARWIN; quad(m, d, y0, y1, z0, z1, 'dark'); quad(m, d + .01, a, b, c, e, 'farsky'); cloth(m, a - .1, a + .62, c, e + .1, d + .12, 9, (.20, .24, .24)); cloth(m, b - .30, b + .1, c, e + .1, d + .12, 5, (.17, .20, .20));
    for q in (((a + b) / 2 - .05, (a + b) / 2 + .05, c, e), (a, b, 9.1, 9.36), (a, b, 7.6, 7.65)): box(m, d + .01, d + .06, *q, 'white', 0, True)

def balcony(m):
    b = BALCONY; u, f = b['u'], b['o']; p = [(S(-1, u), ASH), (S(-1, u), f), (S(1, u), f), (S(1, u), ASH)]; mould(m, p, SLAB); s0, s1 = S(-1, u - .59), S(1, u - .59)
    for z, r in ((5.66, -1), (5.95, 1)): m.add([(0, s0, z), (0, s1, z), (f - .59, s1, z), (f - .59, s0, z)], [[0, 1, 2, 3][::-r]], 'stone')
    for g in (-1, 1): slab_u(m, g, u, 4.14, 0, .30, 5.72, 5.95)
    mould(m, both(SLAB_BED_PATH), SLAB_BED, caps=True)
    line = [(S(-1, u - .02), .10), (S(-1, u - .02), f - .02), (S(1, u - .02), f - .02), (S(1, u - .02), .10)]; h0, (r0, r1) = b['plinth'], b['rail']; T = .24      # balustrade: plinth, balusters, posts, rail
    for sec in ([(-T, 5.94), (.10, 5.94), (.10, 6.10), (.08, h0), (-T, h0), (-T, 5.94)], [(-T - .02, r0), (.06, r0), (.10, r0 + .03), (.12, r0 + .05), (.19, r0 + .09), (.19, r1), (-T - .08, r1), (-T - .08, r0 + .05), (-T - .02, r0)]): mould(m, line, sec, caps=True)
    c = f - .02 - T / 2 + .06; at = lambda s, o: lathe(m, [(r, z + h0) for r, z in BALUSTER], (o, s, 0), 'stone', 8)
    for a0, a1 in b['posts']: a, e = S0 + a0, S0 + a1; box(m, c - .11, f + .05, a, e, h0, r0, 'stone', .008, True); panel(m, f + .05, a + .03, e - .03, h0 + .04, r0 - .04, .05 if a1 - a0 > .5 else .04, .018)
    for g in (-1, 1):
        for i in range(8): at(S(g, .19 + .015 + (i + .5) * (2.155 - .19 - .03) / 8), c)
        side = S(g, u - .02 - T / 2 + .06); at(side, c)
        for i in range(b['side']): at(side, .30 + (i + .5) * (c - .42) / b['side'])
        slab_u(m, g, u - .2, u + .04, .1, .28, h0, r0)
    iron = Mesh(); (o0, z0), (o1, z1) = POLE
    for x0, x1 in POLES:
        tube(iron, [(o0, -x0, z0), (o1, -x1, z1)], [.036, .028], 'white', 8, True); ball(iron, (o1, -x1, z1 + .02), .045, 'white', 8, 5); e = f + .09
        for z in (h0 + .03, r0 - .03): tube(iron, [(e, -x0 - .47, z), (e, -x0 + .47, z)], .012, 'white', 5); box(iron, e, e + .12, -x0 - .05, -x0 + .05, z - .03, z + .03, 'white', 0, True)
    return iron

def fittings(iron):
    """What hangs on the arch at street level (1000): slack cables pinned along the consoles and imposts, their drops, the blue street plate, two round covers, a grey pipe."""
    at = lambda s: PIL if s < -4.67 or s > 3.44 else ASH if s < S0 - OUTER or s > S0 + OUTER else .20; L = lambda P, n=1, r=.005, sag=.05, o=None: loom(iron, P, at if o is None else lambda s: o, n, r, sag)
    L([(-11.6, 4.33), (-9.4, 4.27), (-7.4, 4.32), (-6.18, 4.36), (-5.80, 4.42), (-5.74, 4.50), (-4.70, 4.50), (-4.64, 4.46), (-4.62, 4.24), (-4.45, 4.14), (-3.80, 4.13), (-3.74, 4.17), (-2.86, 4.17), (-2.82, 4.10), (-2.82, 3.72)], 3, .0065); L([(-3.80, 3.70), (-3.1, 3.71), (-2.4, 3.70)], 3, .006, .03); L([(-3.82, 3.70), (-3.81, 3.3), (-3.81, .2)], 1, .006); L([(-4.2, 5.9), (-4.12, 4.9), (-3.80, 4.13)], 1, .0035, .3); L([(-4.17, 5.9), (-4.00, 4.7), (-3.85, 4.1)], 1, .0035, .3)
    L([(1.2, 3.72), (1.9, 3.71), (2.52, 3.70)], 2, .006, .03); L([(2.56, 3.4), (2.57, .2)], 1, .006); L([(2.58, 3.66), (2.62, 5.1), (2.68, 5.44), (3.40, 5.43), (3.95, 5.40), (4.44, 5.52), (4.50, 5.60), (4.50, 4.40), (4.95, 4.28)], 2, .0055); L([(2.72, 5.44), (4.44, 5.50)], 1, .0035, .30); L([(3.02, 5.9), (3.40, 5.45)], 2, .005)
    L([(-4.0, 6.02), (-3.3, 6.0), (-.6, 5.95), (.9, 5.93), (2.6, 6.0)], 2, .0045, .03, 1.52); [tube(iron, [(o, s, z) for z in (.15, q)], r, 'iron', 5, up=(1, 0, 0)) for o, s, q, r in ((.235, 1.53, 3.44, .030), (.23, 1.625, 3.44, .021))]; [box(iron, .2, .27, 1.485, 1.655, z, z + .025, 'iron') for z in (.75, 1.9, 3.0)]
    for s, c in ((-4.52, 'rust'), (4.62, 'iron')): prism(iron, [(s + .10 * math.cos(w), 3.42 + .10 * math.sin(w)) for w in np.arange(24) * math.tau / 24], at(s) - .01, at(s) + .03, c, .008); tube(iron, [(at(s) + .014, s, 3.33), (at(s) + .014, s, .13)], .011, 'iron', 4, up=(1, 0, 0))      # round covers with a thin pipe down (1000)
    a = PIL + .012; box(iron, PIL, a, 3.88, 4.14, 3.36, 3.52, 'blue', .003); [quad(iron, a + .002, 3.90 + i, 4.12 - i, z, z + .024, 'white') for i, z in ((.05, 3.475), (.01, 3.435), (.03, 3.395))]
def basket(half, rise, spring, n, k=32):
    """Flat arch from the east springing over the crown to the west one, as (u, z)."""
    t = np.linspace(math.pi, 0, k + 1); return [(math.copysign(abs(math.cos(a)) ** (2 / n), math.cos(a)) * half, spring + rise * max(0, math.sin(a)) ** (2 / n)) for a in t]
def arch(m):
    """Rusticated block, moulded ring in separate stones, keystone, consoles, imposts."""
    A = ARCH; sp = A['spring']; line = [(S0 + u, z) for u, z in basket(A['half'], A['crown'] - sp, sp, A['n'], 72)]; out = offset(line, A['ring']); ou = np.array([s - S0 for s, _ in out])
    cut = [-9, *(-j for j in JOINTS[:0:-1]), -JOINTS[0], JOINTS[0], *JOINTS[1:], 9]                      # ring stones between the joints
    for a, b in zip(cut, cut[1:]):
        P = [at_u(line, ou, a + .005)] * (a > -9) + [q for q, u in zip(line, ou) if a + .03 < u < b - .03] + [at_u(line, ou, b - .005)] * (b < 9); mould(m, P, RING, kind='face', caps=True); e = np.linspace(max(a, ou[0]), min(b, ou[-1]), 6); BLOCKS.append(np.array([at_u(line, ou, v) for v in e] + [at_u(out, ou, v) for v in e[::-1]], float))
    mould(m, line, [(0, -A['reveal']), (0, .0), *((a + (.012 if a < .01 else 0), b - .009) for a, b in RING[:-1])], kind='face')      # reveal, and the bed of the joints
    for g in (-1, 1):
        edge = [(g * u, z) for u, z in ((s - S0, z) for s, z in out) if g * u > 0]; edge = edge if g > 0 else edge[::-1]          # crown to springing
        for k, (j0, j1, rest) in enumerate(STONES):
            u0 = j0[0] if isinstance(j0, tuple) else j0; ring = [p for p in edge if j1 - 1e-6 < p[0] < u0 + 1e-6]; at = lambda u: tuple(np.interp(u, [p[0] for p in edge], [p[i] for p in edge]) for i in (0, 1)); ring = [at(j1)] + [p for p in ring if j1 + .02 < p[0] < u0 - .02] + [at(u0)]
            if k == 0: ring[-1] = (1.955, 3.71)
            stone(m, poly(g, ccw(ring + rest[::-1])), .02, .145)
        stone(m, poly(g, [(1.475, 5.10), (INNER, 5.10), (INNER, 5.50), (1.475, 5.50)]), .02, .145)
        for z0, z1, two in COURSES:
            for a, b in (((INNER, (INNER + OUTER) / 2), ((INNER + OUTER) / 2, OUTER)) if two else ((INNER, OUTER),)): stone(m, poly(g, [(a, z0), (b, z0), (b, z1), (a, z1)]), .02, .20)
            if z1 < 3.5:                                         # inner pier under the ring: two narrow strips and a rounded edge
                for a, b, o in ((1.98, INNER, .145), (1.76, 1.98, .175)): stone(m, poly(g, [(a, z0), (b, z0), (b, z1), (a, z1)]), .02, o)
        slab_u(m, g, INNER - .02, OUTER + .03, 0, .24, G, .49, b=.025); slab_u(m, g, 1.68, INNER, 0, .20, G, .49, b=.03)
        r = [(1.65, -A['reveal']), (1.65, .06), (1.665, .11), (1.70, .145), (1.76, .16)]; strip(m, [(o, S(g, u), G) for u, o in r][::g], [(o, S(g, u), sp) for u, o in r][::g], 'stone', True)
        mould(m, [(S(g, u), o) for u, o in [(1.65, -A['reveal']), (1.65, .06), (1.70, .13), (1.78, .17), (INNER, .17)][::g]], IMPOST, caps=True); mould(m, [(S(g, u), o) for u, o in [(INNER, .02), (INNER, .20), (OUTER, .20), (OUTER, .02)][::g]], IMPOST, caps=True)
        m.add([(.175, S(g, u), 3.665) for u in (1.65, INNER)] + [(0, S(g, u), 3.665) for u in (INNER, 1.65)], [[0, 1, 2, 3][::g]], 'stone')
        m.add([(.06, S(g, u), z) for u, z in ((1.70, G), (OUTER + .012, G), (OUTER + .012, 5.66), (1.70, 5.66))], [[0, 1, 2, 3][::g]], 'stone'); scroll(m, g, SCROLL)      # bed of the joints
    n = len(line); m.add([(.06, *p) for p in line] + [(.06, s, 5.66) for s, _ in line], [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'stone')       # bed behind the spandrel stones
    scroll(m, 1, KEY, True)
def offset(path, a):
    k = Mesh(); mould(k, path, [(a, 0), (a, 1)], kind='face'); return [v[1:] for v in k.v[::2]]
def at_u(line, ou, u): return tuple(float(np.interp(u, ou, [p[i] for p in line])) for i in (0, 1))
def ccw(p): return p if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) > 0 else p[::-1]
def stone(m, p, o0, o1, b=.006):
    """One block with soft edges; the mortar lies 18 mm behind the face: filled joints (1000)."""
    BLOCKS.append(p); prism(m, inset(p, .007).tolist(), o0, o1, 'stone', b); m.add([(o1 - .018, *q) for q in p], [list(range(len(p)))], 'stone')

def behind(m, roof):
    """Closed shell of the arch house, passage with its vault, rear arch; the page hides it once Rua dos Sapateiros stands there. roof: what stays, its clay roofs."""
    P = PASSAGE; sp = P['spring']; back = -P['back']; x0, x1 = P['x']; c, h = -(x0 + x1) / 2, (x0 - x1) / 2; A = ARCH; ov = -A['reveal']; k = 24
    v = [(c + u, z) for u, z in basket(h, P['crown'] - sp, sp, 2, k)]; f = [(S0 + u, z) for u, z in basket(A['half'], A['crown'] - A['spring'], A['spring'], A['n'], k)]; n = k + 1; rs = (P['rear'][0] + P['rear'][1]) / -2; rh = (P['rear'][0] - P['rear'][1]) / 2; r = [(rs + u, z) for u, z in basket(rh, P['rear'][3] - P['rear'][2], P['rear'][2], 2, k)]
    full = lambda a: [(a[0][0], G), *a, (a[-1][0], G)]; v, f, r = full(v), full(f), full(r); row = lambda o, a: [(o, *p) for p in a]; e = back + .55
    strip(m, row(ov, v), row(ov, f), 'plaster'); L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(v), axis=0).T))]; n = len(v); m.add(row(e, v) + row(ov, v), [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'vault', uv=[(l / L[-1], x) for x in (0, 1) for l in L]); strip(m, row(e, r), row(e, v), 'stone'); strip(m, row(back, r), row(e, r), 'stone')
    for g, x in ((1, -x0), (-1, -x1)): box(m, e, ov, min(x, x + g * .035), max(x, x + g * .035), G, 1.05, 'stone', .01, True)      # dado
    s0, s1 = -STRIPS[0][0], -STRIPS[1][1]; w = Mesh(); wall(w, s0, s1, 5.3, 15.4, [FARWIN], 'far', 3); m.join(w, (back, 0, 0)); f0, f1, f2, f3 = FARWIN; m.add([(back - .01, s, z) for s, z in ((f0, f2), (f0, f3), (f1, f3), (f1, f2))], [[0, 1, 2, 3]], 'pane')       # rear front
    q = [(back, s, 5.3) for s, _ in r]; strip(m, row(back, r), q, 'far'); m.add([(back, s, z) for s, z in ((s0, G), (r[0][0], G), (r[0][0], 5.3), (s0, 5.3), (r[-1][0], G), (s1, G), (s1, 5.3), (r[-1][0], 5.3))], [[0, 1, 2, 3], [4, 5, 6, 7]], 'far')
    for s in (s0 + .02, s1 - .02): m.add([(.05, s, G), (back, s, G), (back, s, 15.4), (.05, s, 15.4)], [[0, 1, 2, 3]], 'dark')
    e0, ax, e1, ez = GABLE_X
    for o0, o1, z in FLAT: solid(roof, s0, s1, o1, o0, 15.4, z, 'clay')
    for (o0, z), (o1, _) in zip(GABLE[::2], GABLE[1::2]): prism(roof, [(-e0, 15.6), (-e1, 15.6), (-e1, ez), (-ax, z), (-e0, ez)], o1, o0, 'clay')
    box(m, -1.3, .30, S0 - 1.72, S0 + 1.72, BASE, KERB, 'stone', .012, True)      # threshold: solid down to BASE, the paving meets its front
    m.add([(-1.2, -2.35, KERB), (-1.2, 1.1, KERB), (e, 2.3, KERB), (e, -3.0, KERB), (back, 2.05, KERB), (back, -2.74, KERB)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'floor')
    for d in (3.2, 7.4): hang(m, -d, c, 4.75)
def hang(m, o, s, z):
    """Lantern on a rod under the vault."""
    k = Mesh(); lantern(k, 0, 0, 0, 1.1); tube(k, [(0, 0, .6), (0, 0, 1.1)], .012, 'iron', 5); k.m = [{'lampglass': 'shopglass', 'opal': 'white'}.get(x, x) for x in k.m]; m.join(k, (o, s, z - .7))
def street(m, rest):
    """Rua dos Sapateiros: two rows of plain fronts, painted openings, balconies, the lanterns on arms. rest: all from Rua de Santa Justa on with the closing house, only for pages without the simple city."""
    T = STREET; o0 = -PASSAGE['back']; c = lambda d: -(T['x0'] - T['slope'] * d); E = T['end']; r = random.Random(7); H = T['half']; A, B = T['justa']; near = m
    for q, a, b in ((near, 0, A), (rest, A, E)): q.add([(o0 - a, c(a) - 9, KERB), (o0 - a, c(a) + 9, KERB), (o0 - b, c(b) + 9, KERB), (o0 - b, c(b) - 9, KERB)], [[0, 1, 2, 3]], 'floor')
    for g, h in ((-1, T['h'][0]), (1, T['h'][1])):
        d = 0.
        while d < E:
            if A <= d < B: d = B      # Rua de Santa Justa crosses here
            m, to = (near, A) if d < A else (rest, E); L = min(r.uniform(10, 15) * (1 if d < A else 2.6), to - d); L = to - d if to - d - L < 6 else L; hh = h + r.uniform(-.7, .5); s = c(d) + g * (H + r.uniform(-.06, .06)); w = Mesh(); f = 'far' if r.random() < .6 else 'plaster'; box(w, -7, 0, 0, L, BASE, hh, f, 0, True); box(w, -5, .4, 0, L, hh, hh + .3, 'clay' if d > A else 'stone', 0, True); n = round(L / 2.9); fl = 4; k = (hh - 4.2) / fl
            if d < A:
                for i in range(n):
                    y = (i + .5) * L / n; v = r.randrange(4) / 4; card = lambda o, a, b, z0, z1, v0, v1: w.add([(o, a, z0), (o, b, z0), (o, b, z1), (o, a, z1)], [[0, 1, 2, 3]], 'rua', uv=[(v, v0), (v + .25, v0), (v + .25, v1), (v, v1)]); card(.012, y - 1.1, y + 1.1, KERB, 3.15, 0, .5)
                    for j in range(fl): z = 4.3 + j * k; card(.012, y - .74, y + .74, z - .16, z + k * .72 + .18, .5, 1)
                for j in range(2 if d < 10 else 1 if d < 24 else 0): z = 4.2 + (j * 2 + r.randint(0, 1)) * k; box(w, 0, .5, L * .08, L * .92, z - .12, z, 'stone'); railing(w, [(0, L * .08), (.47, L * .08), (.47, L * .92), (0, L * .92)], z, .95, 'bars', gap=1.1 if d < 10 else 4)
                for y in ((2.4,) if d < 10 else ()): k_ = Mesh(); lantern(k_, .95, y, 3.75, 1.35); k_.m = [{'lampglass': 'shopglass', 'opal': 'white'}.get(x, x) for x in k_.m]; w.join(k_)
            # east row looks west (+s), so along its front the street runs away to the right; west row the other way round
            if g > 0: w.v = [(a, -b, z) for a, b, z in w.v]; w.f = [q[::-1] for q in w.f]
            m.join(turn(w, 90 * -g, o0 - d, s)); d += L
    m = rest; s = c(E); box(m, o0 - E - 6, o0 - E, s - 14, s + 14, BASE, T['close'], 'far', 0, True); [quad(m, o0 - E + .05, s + i * 1.6 - .5, s + i * 1.6 + .5, z, z + 2, 'pane') for i in range(-3, 4) for z in (4.5, 7.4, 10)]

def build_arch():
    m, glass, back = Mesh(), Mesh(), Mesh(); frame(m); urns(m); window_bay(m, glass); iron = balcony(m); fittings(iron); arch(m); room(back); rear = Mesh(); behind(rear, back); st, rest = Mesh(), Mesh(); street(st, rest); return dict(A_stone=m, A_window=glass, A_iron=iron, A_inside=back, A_behind=rear, A_street=st, A_street_end=rest)
