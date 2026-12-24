# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Canopies, columns, masts and wires. Photos (parts/cais_do_sodre/cache/platforms): 13 soffit, round lamps, pipes, skylight; 232, 454 frames; 465, 470 masts and wires."""
from frame import *
BAY = 4.05; S0, S1 = -10., 206.                                                                         # the canopies reach over the cross passage to the halls
def edges(name, lo, hi): return (lambda s: lo(max(s, 0)) + (.05 if name != '6' else -.35)), (lambda s: hi(max(s, 0)) - (.05 if name != '1' else -.05))
def grid(a, b): n = round((b - a) / BAY); return np.linspace(a, b, n + 1)
def part(name, lo, hi, a, b):
    """One canopy between s = a and b."""
    l, h = edges(name, lo, hi); c0 = MID[name]; vault = name in ('23', '45')
    def fn(m):
        r = np.random.default_rng(int(a) + 99 + len(name)); ss = grid(a, b); EB = (.50, .515, .525)
        for i, (p, q) in enumerate(zip(ss, ss[1:])):
            j = round((p - S0) / BAY); sky = vault and p < 26; tone = 1 + r.normal(0, .045); cuts = [l, (lambda s: c0 - 1.75) if sky else None, (lambda s: c0 - .35) if sky else None, h]; cuts = [x for x in cuts if x]
            for k in range(0, len(cuts), 2) if sky else (0,):                                                    # soffit: concrete slabs, dark joints, water stains towards the joints
                f, g = (cuts[k], cuts[k + 1]) if sky else (l, h); n = L(5, 1); gap = .012; S = (p + gap, q - gap) if FAR else (p + gap, p + .5, q - .5, q - gap); V, C = [], []
                for s in S:
                    for u in np.linspace(0, 1, n + 1): t = f(s) + (g(s) - f(s)) * u; d = min(s - p, q - s) < .1; V.append((s, t, ROOF)); C.append(tuple(x * tone * (1 + .10 * noise(s, t, 1.9)) * (.80 if d and not FAR else 1) for x in SOFFIT))
                w = n + 1; m.add(V, [[x * w + y, x * w + y + 1, (x + 1) * w + y + 1, (x + 1) * w + y] for x in range(len(S) - 1) for y in range(n)], 'concrete', tint=C)
                if not FAR: bx(m, q - gap, q + gap, f(q), g(q), ROOF + .02, ROOF + .03, 'pf_dark', (.02, .019, .017))
            if not FAR:
                for u in (.17, .36, .64, .83) if h(p) - l(p) > 6 else (.25, .75):                                        # flat round lamps
                    s, t = (p + q) / 2, l(p) + (h(p) - l(p)) * u
                    if not (sky and c0 - 2.2 < t < c0 - .1): disc(m, s, t)
            tops = [(l, h)] if not sky else [(l, lambda s: c0 - 1.75), (lambda s: c0 - .35, h)]
            for f, g in tops: quad(m, [(p, f(p), TOP), (q, f(q), TOP), (q, g(q), TOP), (p, g(p), TOP)], 'gravel', (.62, .60, .57))
            if j % 2 == 1 or FAR and j % 4 == 1: ibeam(m, l(p) + .85, h(p) - .85, TOP + .0, TOP + .34, .20, 'pf_steel', STEEL, 't', p)                                                       # cross beams lie on the roof, their ends stand free
        for f, side in ((l, -1), (h, 1)):                                                                            # edge beam: a channel 55 cm high
            P = [(-.02, -3.62), (.12, -3.62), (.12, -3.585), (.02, -3.585), (.02, -3.085), (.12, -3.085), (.12, -3.05), (-.02, -3.05)] if not FAR else [(0, -3.62), (.05, -3.62), (.05, -3.05), (0, -3.05)]; P = [(side * o, z) for o, z in P]; k = len(P)
            sh = [.55, .55, .8, .9, 1.0, .75, 1.1, 1.1] if not FAR else [.8] * 4; V = [(s, f(s) + o, z) for s in ss for o, z in P]; F = [[i * k + x, (i + 1) * k + x, (i + 1) * k + (x + 1) % k, i * k + (x + 1) % k][::-side] for i in range(len(ss) - 1) for x in range(k)]
            m.add(V, F, 'pf_steel', tint=[tuple(c * y for c in EB) for _ in ss for y in sh]); [m.add(V[x * k:(x + 1) * k], [list(range(k))[::d]], 'pf_steel', tint=EB) for x, d in ((0, side), (len(ss) - 1, -side))]
            if not FAR:
                for s in ss[1:-1:3]: bx(m, s - .20, s + .20, f(s) + side * .02, f(s) + side * .032, -3.55, -3.12, 'pf_steel', tuple(.93 * c for c in EB)); [bx(m, s + d - .014, s + d + .014, f(s) + side * .03, f(s) + side * .05, z - .014, z + .014, 'pf_steel', (.30, .30, .30)) for d in (-.14, -.05, .05, .14) for z in (-3.48, -3.36, -3.24)]      # bolted joint
        frame(m, ss, c0)
        if FAR: return
        for t in (c0 - 1.95, c0 + (.35 if vault else .9)) if name != '1' else (c0 - 1.2,):                       # fat white pipes under the slabs
            tube(m, [(s, t, ROOF - .24) for s in (a, b)], .105, 'paint', 14, True, (.62, .61, .58)); [bx(m, s - .02, s + .02, t - .012, t + .012, ROOF - .15, ROOF, 'pf_steel', (.2, .2, .2)) for s in ss[::2]]; [tube(m, [(s - .03, t, ROOF - .24), (s + .03, t, ROOF - .24)], .118, 'paint', 14, tint=(.50, .49, .47)) for s in ss[1::3]]
        if vault and a < 26: skylight(m, c0 - 1.75, c0 - .35, a, min(b, 26.45))
        for s in ss[:-1]:                                                                                        # strips of tubes
            if s > 26 and round((s - S0) / BAY) % 2: continue
            t = c0 + (.72 if vault else -.6); bx(m, s + .5, s + 3.4, t - .11, t + .11, ROOF - .09, ROOF, 'paint', (.60, .60, .57)); quad(m, [(s + .55, t - .08, ROOF - .092), (s + .55, t + .08, ROOF - .092), (s + 3.35, t + .08, ROOF - .092), (s + 3.35, t - .08, ROOF - .092)], 'pf_lamp')
    return fn
def disc(m, s, t, r=.17):
    w = np.arange(14) * math.tau / 14; R = [(r + .02, ROOF), (r + .02, ROOF - .035), (r - .02, ROOF - .04), (r - .03, ROOF - .02)]; V = [(s + q * math.cos(a), t + q * math.sin(a), z) for q, z in R for a in w]; m.add(V, [[k * 14 + i, k * 14 + 14 + i, k * 14 + 14 + (i + 1) % 14, k * 14 + (i + 1) % 14] for k in range(3) for i in range(14)], 'paint', tint=(.55, .53, .48)); m.add(V[-14:], [list(range(14))[::-1]], 'paint', tint=(.70, .69, .64))
def frame(m, ss, t):
    """Open frame of heavy sections on the middle line, one storey above the canopy."""
    z0, z1, z2, z3 = TOP + .34, TOP + .62, -1.58, -1.30; ibeam(m, ss[0], ss[-1], z0, z1, .30, 'pf_steel', STEEL, 's', t); ibeam(m, ss[0], ss[-1], z2, z3, .30, 'pf_steel', STEEL, 's', t)
    for i, s in enumerate(ss[:-1]):
        s += BAY / 2
        for a, b, c, d in ((-.26, .26, -.012, .012), (-.26, -.235, -.15, .15), (.235, .26, -.15, .15)) if not FAR else ((-.26, .26, -.12, .12),): bx(m, s + a, s + b, t + c, t + d, z1, z2, 'pf_steel', STEEL)
        if not FAR: [bx(m, s + x - .008, s + x + .008, t - .14, t + .14, z, z + .28, 'pf_steel', STEEL) for x in (-.25, .25) for z in (z0, z2)]
def skylight(m, t0, t1, a, b):
    """Long glazed vault beside the frame, light panels along both its feet (photo 13)."""
    n = 9; A = np.linspace(0, math.pi, n); c, r = (t0 + t1) / 2, (t1 - t0) / 2; ss = np.arange(a, b + .01, 1.35); arc_ = [(c - r * math.cos(w), TOP + .12 + .55 * r * math.sin(w)) for w in A]
    V = [(s, t, z) for s in (ss[0], ss[-1]) for t, z in arc_]; m.add(V, [[i, i + 1, n + i + 1, n + i] for i in range(n - 1)], 'clearglass'); 
    for s in ss: tube(m, [(s, t, z) for t, z in arc_], .025, 'pf_steel', 5, tint=STEEL)
    for t in (t0, t1): d = 1 if t == t0 else -1; see(m, [(ss[0], t, ROOF), (ss[-1], t, ROOF), (ss[-1], t, TOP + .12), (ss[0], t, TOP + .12)], 'concrete', (ss[0], c, ROOF), (.42, .40, .36)); ibeam(m, ss[0], ss[-1], ROOF - .02, ROOF + .20, .14, 'pf_steel', STEEL, 's', t)
    for s in ss[:-1]: quad(m, [(s + .06, t0 + .05, ROOF + .01), (s + .06, t0 + .33, ROOF + .01), (s + 1.29, t0 + .33, ROOF + .01), (s + 1.29, t0 + .05, ROOF + .01)], 'pf_lamp')
def post(h):
    """Two square steel columns side by side with a dark gap (photos 13, 465)."""
    def fn(m):
        for t in (-.21, .21): bx(m, -.13, .13, t - .125, t + .125, -.02, h, 'pf_steel', (.47, .48, .485), .012)
        bx(m, -.03, .03, -.09, .09, 0, h - .25, 'pf_steel', (.16, .165, .17)); FAR or bx(m, -.17, .17, -.38, .38, 0, .015, 'pf_steel', (.25, .25, .25))
        if not FAR: tube(m, [(.0, 0, 0), (.0, 0, h - .3)], .05, 'pf_steel', 8, tint=(.11, .11, .105)); [bx(m, -.10, .10, -.09, .09, z, z + .02, 'pf_steel', STEEL) for z in np.arange(1.2, h, 1.45)]
    return fn
def wires(m):
    """Contact and carrying wire over each track, wires across from mast to mast with insulators."""
    C, Z, H = (.045, .047, .045), -1.9, -.55; r = L(.0085, .02); sup = (-9.7, *MASTS, 224., STOP)
    for i, (q, f) in enumerate(TRACKS.items()):
        zig = [f(s) + (.18 if (i + j) % 2 else -.18) for j, s in enumerate(sup)]; at = lambda s: float(np.interp(s, sup, zig))
        for a, b in zip(sup, sup[1:]):
            wire(m, [(s, at(s), Z) for s in np.linspace(a, b, L(3, 2))], r, C); sag = lambda s: H - .62 * 4 * (s - a) * (b - s) / (b - a) ** 2; wire(m, [(s, f(s), sag(s)) for s in np.linspace(a, b, L(9, 4))], r, C)
            if not FAR: [wire(m, [(s, at(s), Z), (s, f(s), sag(s))], .005, C) for s in np.linspace(a, b, 7)[1:-1]]
    ts = sorted(MID.values())
    for s in MASTS:
        for z, dip in ((2.6, 1.3), (-.35, 0), (-1.72, 0)):
            for a, b in zip(ts, ts[1:]):
                n = L(7, 2); P = [(s, a + (b - a) * u, z - dip * 4 * u * (1 - u)) for u in np.linspace(0, 1, n)]; wire(m, P, r, C)
                if not FAR:
                    for u in (.06, .5, .94): t = a + (b - a) * u; h = z - dip * 4 * u * (1 - u); tube(m, [(s, t - .16, h), (s, t - .08, h), (s, t + .08, h), (s, t + .16, h)], [.012, .034, .034, .012], 'paint', 8, tint=(.09, .06, .05))
        if not FAR:
            for q, f in TRACKS.items(): wire(m, [(s, f(s), 1.35), (s, f(s), -.55)], .006, C); wire(m, [(s, f(s) - .55, -1.72), (s, f(s), Z)], .009, C); tube(m, [(s, f(s), -.42), (s, f(s), -.52)], .035, 'paint', 8, tint=(.09, .06, .05))
def wire(m, P, r, tint):
    P = np.array(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; u = np.cross(d, (0, 0, 1.) if abs(d[0][2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(d, u); m.add([tuple(p + r * (math.cos(w) * a + math.sin(w) * b)) for p, a, b in zip(P, u, v) for w in (0, math.tau / 3, 2 * math.tau / 3)], [[3 * i + j, 3 * i + (j + 1) % 3, 3 * i + 3 + (j + 1) % 3, 3 * i + 3 + j] for i in range(len(P) - 1) for j in range(3)], 'paint', True, tint)
WALLS, POSTS = [], [(s, t, .30, FLOOR - .5, FLOOR + 3) for s, t in [*SPOTS, *((s, t) for t in MID.values() for s in MASTS)]]
def pieces(b):
    kw = dict(cell=0, weather=False); cuts = [S0, S0 + 13 * BAY, S0 + 27 * BAY, S0 + 40 * BAY, S0 + 53 * BAY]
    for name, lo, hi in PLATFORMS:
        for i, (a, e) in enumerate(zip(cuts, cuts[1:])): b.piece(f'pf_canopy_{name}_{i}', lay(part(name, lo, hi, a, e)), **kw)
    b.copies('pf_mast', here(post(3. - FLOOR)), [spot(s, t, FLOOR) for t in MID.values() for s in MASTS], weather=False); b.copies('pf_column', here(post(ROOF + .1 - FLOOR)), [spot(s, t, FLOOR) for s, t in SPOTS], weather=False)
    b.piece('pf_wires', lay(wires), lightmap=False, **kw)
