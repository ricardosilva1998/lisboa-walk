# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Chafariz de Dentro: terrace wall of old ashlar before the white house and its neighbour, railing, tablet, long basin, two bronze horse heads (photos trigo-152 to 166). Called by lanes.py: put(m) adds it to the mesh; WALLS: what a walker bumps into (fronts.py).
Local frame: y along the wall from the white house's left corner, o out of the wall into the square, z above the square."""
import math
import numpy as np
A, B, OUT, Z = np.array([831.43, -570.67]), np.array([850.87, -561.41]), 1.5, -6.78      # the two houses' front line; the wall stands 1.5 m before it
L = float(np.hypot(*(B - A))); D = (B - A)/L; N = np.array([D[1], -D[0]]); TOP, Y0, B0, B1, WIDE, RIM = 3.05, .9, 4.7, 15.6, 1.75, .56
at = lambda o, y: A + D*y + N*(OUT + o)
WALLS = [[*(round(float(v), 2) for v in (*at(*p), *at(*q))), Z - 1, Z + h] for p, q, h in (((-OUT, Y0), (0, Y0), TOP), ((0, Y0), (0, L), TOP), ((0, L), (-OUT, L), TOP), ((0, B0), (WIDE, B0), RIM), ((WIDE, B0), (WIDE, B1), RIM), ((WIDE, B1), (0, B1), RIM))]
def horse(m, y, z):
    from mesh import ball, box, tube as tube_
    M, G = 'medal', (.075, .135, .115); tube = lambda *a, **k: tube_(*a, **k, tint=G)      # bronze gone green
    tube(m, [(-.05, y, z + .03), (.05, y, z + .03), (.16, y, z + .02), (.34, y, z - .005), (.46, y, z - .02)], [.150, .150, .135, .098, .088], M, 14, flat=1.2)
    tube(m, [(.44, y, z + .03), (.54, y, z + .055), (.60, y, z + .035)], [.086, .070, .045], M, 12, True, flat=.62); tube(m, [(.42, y, z - .08), (.50, y, z - .115), (.555, y, z - .135)], [.078, .058, .040], M, 12, True, flat=.40)      # open mouth: upper and lower jaw
    ball(m, (.455, y, z - .035), (.03, .068, .075), 'groove', 10, 6)
    for s in (-1, 1): ball(m, (.17, y + .085*s, z - .055), (.085, .060, .105), M, 12, 8, tint=G); ball(m, (.245, y + .098*s, z + .045), .022, M, 8, 6, tint=G); ball(m, (.565, y + .040*s, z + .075), (.022, .018, .018), 'groove', 7, 5); tube(m, [(.10, y + .10*s, z + .13), (.05, y + .15*s, z + .16), (.0, y + .19*s, z + .165)], [.020, .034, .004], M, 7, True, flat=.5)
    box(m, .0, .17, y - .012, y + .012, z + .14, z + .275, M, back=True, tint=G); box(m, .575, .605, y - .035, y + .035, z + .005, z + .025, 'lioz', tint=(.95, .95, .9))
    tube_(m, [(.50, y, z - .05), (.60, y, z - .10), (.70, y, z - .24), (.76, y, z - .45), (.79, y, z - .80)], [.010, .012, .014, .017, .022], 'lampglass', 6)
APRON = [(o, y) for y in np.arange(B0 - .7, B1 + .51, .4) for o in (.1, WIDE + .55, WIDE + .75)]      # where lanes.py measures the ground for the slabs and the drain
def put(big, low):
    from mesh import Mesh, box, strip, tube
    m = Mesh(); r = np.random.default_rng(3); windows = [(4.6, 6.0, 1.95, 2.5), (13.1, 13.75, 1.95, 2.4)]; plate = (9.6, 11.5, 1.75, 2.62); H = np.r_[-.35, .12, .56, .98, 1.40, 1.80, 2.18, 2.62]
    box(m, -.42, -.035, Y0 + .03, L, -.35, TOP - .1, 'lioz', tint=(.50, .47, .41))                                                            # core, seen as the joints
    for i, (z0, z1) in enumerate(zip(H, H[1:])):
        y = Y0
        while y < L - .01:
            e = min(L, y + r.uniform(.62, 1.45)); e = L if L - e < .4 else e; cut = [q for q in windows if z1 > q[2] + .01 and z0 < q[3] - .01 and y < q[1] and e > q[0]]; parts = [(y, e)]
            for q in cut: parts = [p for a, b in parts for p in ((a, min(b, q[0])), (max(a, q[1]), b)) if p[1] - p[0] > .05]
            t = r.uniform(.80, 1.02)*np.array([1, r.uniform(.955, .995), r.uniform(.86, .95)])*(.80 if i < 2 else 1); t = t*[1, .86, .80] if r.random() < .05 else t
            for a, b in parts: box(m, -.05, r.uniform(-.006, .010), a + .006, b - .006, z0 + .006, z1 - .006, 'lioz', tint=tuple(np.minimum(t, 1)))
            y = e
    for o, z0, z1, k in ((.035, 2.62, 2.70, .95), (0, 2.70, 2.86, .88), (.09, 2.86, 2.93, .80), (.17, 2.93, TOP, .72)): box(m, -.42, o, Y0 - o, L, z0, z1, 'lioz', tint=(k, .97*k, .90*k))      # moulding and cap, darker upwards where the rain runs
    box(m, -OUT, -.4, Y0 + .02, L, TOP - .2, TOP - .02, 'slab', tint=(.8, .78, .72)); box(m, -OUT, .01, Y0, Y0 + .3, -.35, TOP - .1, 'lioz', tint=(.86, .83, .75))
    for y0, y1, z0, z1 in windows:      # cellar windows with bars
        box(m, -.4, -.03, y0, y1, z0, z1, 'groove'); [box(m, -.02, .03, *q, 'lioz', tint=(.92, .89, .82)) for q in ((y0 - .14, y1 + .14, z0 - .16, z0), (y0 - .14, y0, z0, z1), (y1, y1 + .14, z0, z1))]
        [tube(m, [(-.012, y, z0), (-.012, y, z1)], .010, 'greeniron', 5) for y in np.linspace(y0, y1, round((y1 - y0)/.13) + 1)[1:-1]]; [tube(m, [(-.012, y0, z), (-.012, y1, z)], .009, 'greeniron', 4) for z in np.linspace(z0, z1, 5)[1:-1]]
    a, b, c, d = plate; red = (.80, .56, .50); [box(m, 0, .055, *q, 'lioz', tint=red) for q in ((a, b, c, c + .17), (a, b, d - .15, d), (a, a + .26, c, d), (b - .26, b, c, d))]; box(m, 0, .025, a + .2, b - .2, c + .1, d - .1, 'lioz', tint=(.86, .80, .72))
    box(m, 0, .02, 7.35, 7.75, 1.52, 1.66, 'greeniron'); [horse(m, y, 1.14) for y in (6.75, 8.35)]
    # basin: a wall with round corners, open at the back
    def ring(off, R): w, y0, y1 = WIDE - off, B0 + off, B1 - off; q = [(0., y0)] + [(w - R + R*math.sin(t), y0 + R - R*math.cos(t)) for t in np.linspace(0, math.pi/2, 7)]; return q + [(o, y0 + y1 - y) for o, y in q[::-1]]
    shape = [(0, .42, -.1), (0, .42, RIM - .05), (.04, .40, RIM), (.22, .30, RIM), (.25, .28, RIM - .04), (.25, .28, RIM - .4)]; rows = [[(o, y, z) for o, y in ring(off, R)] for off, R, z in shape]; n = len(rows[0]); v = [p for q in rows for p in q]
    t = (.80, .74, .66); m.add(v, [[j*n + i, j*n + i + 1, (j + 1)*n + i + 1, (j + 1)*n + i] for j in range(len(rows) - 1) for i in range(n - 1)], 'lioz', False, t); w = ring(.24, .28); m.add([(o, y, RIM - .13) for o, y in w], [list(range(len(w)))], 'water')
    for y in np.arange(B0 + 1.6, B1 - 1, 1.9): box(m, WIDE - .001, WIDE + .002, y - .005, y + .005, 0, RIM - .05, 'lioz', tint=(.45, .42, .36)); box(m, WIDE - .17, WIDE - .10, y - .13, y + .13, RIM, RIM + .006, 'greeniron')
    q = [(o, y, z - Z + .012) for (o, y), z in zip(APRON, low)]; a, b, c = q[0::3], q[1::3], q[2::3]; strip(m, b, a, 'slab', tint=(.90, .85, .78)); strip(m, c, b, 'groove')      # slabs and drain lie on the paving, which slopes
    for y in np.arange(B0 - .65, B1 + .4, .075): z = np.interp(y, [p[1] for p in c], [p[2] for p in c]); box(m, WIDE + .56, WIDE + .74, y, y + .035, z - .02, z + .006, 'greeniron')
    box(m, .45, .85, 1.7, 3.7, .42, .50, 'lioz', tint=(.80, .77, .70)); [box(m, .5, .8, y, y + .42, -.1, .42, 'lioz', tint=(.72, .69, .62)) for y in (1.95, 3.05)]                 # bench
    for z in (TOP + .06, TOP + .86): box(m, -.20, -.16, Y0 + .1, L, z, z + .035, 'greeniron')
    for i, y in enumerate(np.arange(Y0 + .1, L, .125)): h = .022 if i % 14 == 0 else .009; box(m, -.18 - h, -.18 + h, y - h, y + h, TOP - .02, TOP + (.95 if i % 14 == 0 else .87), 'greeniron')
    m.v = [(*at(o, y), Z + z) for o, y, z in m.v]; big.join(m)
