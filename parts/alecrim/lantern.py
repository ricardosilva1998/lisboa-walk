# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One-lantern lamp post of the square (photos 670, 662), lantern on a wall bracket in Rua do Alecrim (geo-098, 389) and the red kiosk (670)."""
from base import *
GREEN, RED, GREY = (.018, .040, .032), (.20, .018, .020), (.13, .14, .15)
def ring4(h, z, y=0., x=0.): return [(x + h * a, y + h * b, z) for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))]
def lantern(m, z, x=0., s=1.):
    """Four panes, wider at the top, under a small roof; z is its foot."""
    lathe(m, [(.05 * s, z - .10 * s), (.10 * s, z - .02 * s), (.13 * s, z)], (x, 0, 0), 'paint', L(8, 4), tint=GREEN); strip(m, ring4(.115 * s, z, x=x), ring4(.195 * s, z + .50 * s, x=x), 'white', tint=(1, 1, 1))
    if FAR: strip(m, ring4(.22 * s, z + .5 * s, x=x), ring4(.05 * s, z + .72 * s, x=x), 'paint', tint=GREEN); return
    for a, b in ((1, -1), (1, 1), (-1, 1), (-1, -1)): tube(m, [(x + .118 * s * a, .118 * s * b, z), (x + .198 * s * a, .198 * s * b, z + .5 * s)], .013 * s, 'paint', 4, tint=GREEN)
    for h, k in ((.0, .125), (.5, .205)): p = ring4(k * s, z + h * s, x=x); [tube(m, [a, b], .016 * s, 'paint', 4, tint=GREEN) for a, b in zip(p, p[1:])]
    for (h, k), (g, l) in zip(((.50, .235), (.53, .235), (.60, .17), (.70, .10), (.73, .10)), ((.53, .235), (.60, .17), (.70, .10), (.73, .10), (.78, .05))): strip(m, ring4(k * s, z + h * s, x=x), ring4(l * s, z + g * s, x=x), 'paint', tint=GREEN)
    lathe(m, [(.06 * s, z + .77 * s), (.075 * s, z + .81 * s), (.03 * s, z + .85 * s), (.04 * s, z + .88 * s), (0, z + .92 * s)], (x, 0, 0), 'paint', 8, tint=GREEN)
def lamp_post(m):
    lathe(m, [(.21, -.1), (.21, .10), (.185, .13), (.17, .55), (.19, .58), (.19, .64), (.13, .70), (.10, .82), (.115, .86), (.115, .92), (.085, .97), (.075, 1.5), (.09, 1.54), (.09, 1.60), (.068, 1.65), (.052, 2.95), (.075, 3.0), (.085, 3.06), (.05, 3.12), (.045, 3.22)][::1 if not FAR else 5], (0, 0, 0), 'paint', L(12, 5), tint=GREEN); lantern(m, 3.30, s=1.12)
def lamp_wall(m):
    """Seen from the wall: x out into the street. The arm at 0, the lantern hangs under its end."""
    tube(m, [(-.02, 0, -.55), (-.02, 0, .18)], .035, 'paint', L(6, 3), tint=GREEN); tube(m, [(0, 0, 0), (1.02, 0, .06)], .022, 'paint', L(6, 3), tint=GREEN); tube(m, [(.95, 0, .05), (.95, 0, -.12)], .014, 'paint', 4, tint=GREEN); lantern(m, -.98, .95, .95)
    if FAR: return
    t = np.linspace(0, 1, 9); tube(m, [(.04 + .72 * a, 0, -.50 + .50 * math.sin(a * math.pi / 2)) for a in t], .016, 'paint', 5, tint=GREEN)      # brace, and two curls in the corner
    for cx, cz, r, k in ((.22, -.13, .10, 1), (.52, -.055, .055, -1)): a = np.linspace(0, 1.6 * math.tau, 18); tube(m, [(cx + r * (1 - .12 * q) * math.cos(q) * k, 0, cz + r * (1 - .12 * q) * math.sin(q)) for q in a], .009, 'paint', 4, tint=GREEN)
def kiosk(m):
    """Eight-sided red cast-iron kiosk, grey posts and arches, dark roof with a point."""
    n = 8; w = [math.tau * (i + .5) / n for i in range(n + 1)]; ring = lambda a, z: [(a * math.cos(t), a * math.sin(t), z) for t in w]
    for (a, z), (b, y), mat, t in (((1.12, -.1), (1.12, .10), 'stone', (.7, .7, .68)), ((1.06, .10), (1.03, .30), 'paint', RED), ((1.03, .30), (.93, .62), 'paint', RED), ((.93, .62), (.92, .86), 'paint', RED), ((1.0, .86), (1.0, .93), 'paint', GREY), ((.90, .93), (.90, 2.62), 'paint', RED), ((.96, 2.62), (.96, 2.86), 'paint', RED), ((1.0, 2.86), (1.0, 2.92), 'paint', GREY),
        ((1.34, 2.90), (1.34, 2.97), 'paint', GREY), ((1.34, 2.97), (.98, 3.10), 'paint', GREY), ((.98, 3.10), (.66, 3.30), 'paint', GREY), ((.66, 3.30), (.40, 3.60), 'paint', GREY), ((.40, 3.60), (.22, 3.92), 'paint', GREY), ((.26, 3.92), (.26, 3.98), 'paint', GREY), ((.24, 3.98), (.05, 4.20), 'paint', GREY)): strip(m, ring(a, z), ring(b, y), mat, tint=t)
    for a, b, z in ((1.12, 1.06, .10), (.92, 1.0, .86), (1.0, .90, .93), (.90, .96, 2.62), (.96, 1.34, 2.90), (.22, .26, 3.92)): strip(m, ring(a, z), ring(b, z), 'paint', tint=GREY)
    lathe(m, [(.05, 4.18), (.08, 4.26), (.025, 4.34), (.05, 4.42), (.012, 4.52), (0, 4.75)], (0, 0, 0), 'paint', L(8, 4), tint=GREY)
    if FAR: return
    for t in w[:-1]: c, s = math.cos(t), math.sin(t); tube(m, [(.93 * c, .93 * s, .90), (.93 * c, .93 * s, 2.90)], .038, 'paint', 6, tint=GREY); tube(m, [(.97 * c, .97 * s, 2.62), (1.24 * c, 1.24 * s, 2.89)], .018, 'paint', 4, tint=GREY)
    for t0, t1 in zip(w, w[1:]):
        a, b = np.array([math.cos(t0), math.sin(t0)]) * .905, np.array([math.cos(t1), math.sin(t1)]) * .905; c = (a + b) / 2; e = (b - a) / math.dist(a, b); o = c / np.hypot(*c); P = lambda x, z, d=.012: (*(c + e * x + o * d), z)
        arch = [(-.26, 1.0), (-.26, 2.2), *[(-.26 * math.cos(q), 2.2 + .26 * math.sin(q)) for q in np.linspace(0, math.pi, 9)[1:-1]], (.26, 2.2), (.26, 1.0), (-.26, 1.0)]; tube(m, [P(*q) for q in arch], .016, 'paint', 4, tint=GREY); m.add([P(x, z, .006) for x, z in arch[:-1]][::-1], [list(range(len(arch) - 1))], 'paint', tint=tuple(.62 * q for q in RED))
        c2, r2 = c / .905 * .99, .085; tube(m, [(*(c2 + e * r2 * math.cos(q)), .50 + r2 * math.sin(q)) for q in np.linspace(0, math.tau, 9)], .014, 'paint', 4, tint=GREY)
        u, v = np.array([math.cos(t0), math.sin(t0)]) * 1.33, np.array([math.cos(t1), math.sin(t1)]) * 1.33; k = 6      # scalloped edge
        for i in range(k): p, q = u + (v - u) * i / k, u + (v - u) * (i + 1) / k; m.add([(*p, 2.92), (*q, 2.92), (*(q + (p - q) * .2), 2.84), (*((p + q) / 2), 2.80), (*(p + (q - p) * .2), 2.84)], [[4, 3, 2, 1, 0]], 'paint', tint=GREY)
