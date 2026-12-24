# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The relief on the rounded corner of the Condes cinema: Comedy and Tragedy with the mask, the winged Cinema in his film strip, Dance and Music with the harp. Shaped flat as a distance field (x = metres right of
s = 12.85, y = 0 the wall, z = height), pressed to a third of its depth, then thinned and baked by ../king_jose/sculpt.py; condes.py lays it round the corner. Places were read from the unrolled photo 120.
Clay picture in seconds: <Blender's python> condes_relief.py <out.jpg> [turn] [tilt] [size x y z]"""
import math, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))      # Blender does not look in the script's own folder
import obelisk_figures as OF
from obelisk_figures import A, G, Field, KING, cloth, ell, load, pinion, quill, ring, sdf, skirt, spline, tools, tube, unit
HERE = pathlib.Path(__file__).resolve().parent; FLAT = .42; Z0 = 12.; CELL, TRIS, SHEET = .012, 15000, 1024
UP = ((0, -1, 0), (0, 0, 1)); FACE = dict(nose=1., big=1.10, bridge=.1, jaww=1.04, cheek=.003, socket=.003, brow=.002, chin=.002)
def lean(x, f=0.): return ((f, -1, 0), (x, 0, 1))
def body(F, sex, scale, x, hip, dirs, arms, legs, seed, curl=.03, y=-.17, wild=.9):
    """One figure; joints as (x, z) or (x, z, y) in the picture, y added to the plane it stands on."""
    P = lambda p: (x + p[0], y + (p[2] if len(p) > 2 else 0), p[1]); M, b, W = G.posed(sex, scale, P(hip), dirs, {d: ([P(q) for q in j], palm, c) for d, (j, palm, c) in arms.items()}, {d: [P(q) for q in j] for d, j in legs.items()}, FACE, (('upper', 1.12), ('fore', 1.1)), lambda q: q.soften(.35) if sex == 'female' else q)
    G.put(F, M); G.hair(F, b, W, seed, 46, curl, wild); G.eyes(F, b, W); return b, W
def film(F, pts, w=.17, n=(0, -1, .55)):
    """Film strip: a flat band with a raised edge and a row of holes on both sides."""
    T, E = tools(F); p = spline(A(*pts), 7); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = unit(A(*n)); T(p, w, .022, n, .006); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for q in np.arange(.04, s[-1], .075):
        c = A(*[np.interp(q, s, p[:, j]) for j in range(3)]); u = unit(A(*[np.interp(q, s, d[:, j]) for j in range(3)])); v = np.cross(u, n); [E(c + v * e * w * .66 + n * .012, (.016, .016, .018), .004, sub=True) for e in (1, -1)]
def star(F, x, z, r, y=-.03):
    T, _ = tools(F); [T([(x, y - .02, z), (x + r * math.sin(a), y, z + r * math.cos(a))], [r * .34, .006], [.045, .012], (0, -1, 0), .008) for a in np.arange(5) * math.tau / 5 + .12]
def field(h=CELL):
    F = Field((-1.46, -.62, -.10), (1.42, .02, 8.45), h); T, E = tools(F); z = lambda v: v - Z0; X = lambda s: s - 12.85
    # Comedy (left) and Tragedy (right, looking down) in long gowns, mantles behind, the mask between them
    b, W = body(F, 'female', 1.50, X(12.25), (0, z(18.98)), (lean(.03), lean(-.04), lean(-.03), lean(0), lean(.03, .15)), {-1: (((-.22, z(19.72)), (-.36, z(19.30)), (-.30, z(18.88), -.02), (-.28, z(18.76), -.02)), (1, 0, 0), (.4, .4, .3)), 1: (((.20, z(19.72)), (.42, z(19.44)), (.60, z(19.74), -.03), (.64, z(19.86), -.03)), (0, -1, 0), (.8, .8, .5))},
        {1: ((.10, z(18.95)), (.12, z(18.4)), (.10, z(17.84)), (.14, z(17.74), -.2)), -1: ((-.10, z(18.95)), (-.14, z(18.4), -.08), (-.12, z(17.84)), (-.18, z(17.74), -.2))}, 41)
    skirt(F, [(A(X(12.25), -.17, z(19.45)), .20, .17), (A(X(12.24), -.17, z(19.0)), .25, .21), (A(X(12.25), -.17, z(18.3)), .30, .23), (A(X(12.30), -.17, z(17.72)), .46, .26)], 2.8, folds=15, amp=.100, width=.020, seed=3, start=.18, th=.018, hem=.010)
    b, W = body(F, 'female', 1.50, X(13.50), (0, z(18.92)), (lean(-.03), lean(.03), lean(.03), lean(-.08), ((-.55, -.8, -.45), (-.15, -.2, 1))), {-1: (((-.20, z(19.62)), (-.38, z(19.30)), (-.62, z(19.12), -.05), (-.72, z(19.10), -.05)), (0, 0, 1), (.4, .4, .3)), 1: (((.22, z(19.62)), (.44, z(19.35)), (.56, z(19.62)), (.58, z(19.76))), (0, -1, 0), (.2, .2, .1))},
        {1: ((.10, z(18.9)), (.12, z(18.3)), (.10, z(17.74)), (.14, z(17.64), -.2)), -1: ((-.10, z(18.9)), (-.10, z(18.3), -.08), (-.08, z(17.74)), (-.12, z(17.64), -.2))}, 42)
    skirt(F, [(A(X(13.50), -.17, z(19.55)), .20, .17), (A(X(13.50), -.17, z(19.15)), .19, .17), (A(X(13.50), -.17, z(18.4)), .32, .22), (A(X(13.52), -.17, z(17.58)), .48, .25)], 2.8, folds=20, amp=.095, width=.016, seed=5, start=.12, th=.018, hem=.010)
    for rows, k, s in (([[(12.0, 19.85), (11.75, 19.80), (11.62, 19.95)], [(11.92, 19.55), (11.70, 19.45), (11.58, 19.60)]], 6, 6), ([[(12.50, 19.85), (12.72, 19.92), (12.88, 19.60)], [(12.55, 19.35), (12.78, 19.35), (12.98, 19.15)], [(12.55, 18.75), (12.80, 18.70), (13.05, 18.55)], [(12.62, 18.2), (12.85, 18.10), (13.10, 18.02)]], 9, 7),
            ([[(11.98, 19.0), (11.85, 18.9), (11.78, 18.75)], [(11.95, 18.3), (11.78, 18.3), (11.70, 18.15)], [(11.95, 17.85), (11.80, 17.9), (11.72, 17.85)]], 5, 8), ([[(13.72, 19.75), (13.92, 19.62), (14.00, 19.3)], [(13.80, 19.0), (14.0, 18.9), (14.05, 18.7)], [(13.85, 18.2), (13.98, 18.1), (14.05, 18.0)]], 6, 9)): cloth(F, [[(X(a), -.07, z(c)) for a, c in r_] for r_ in rows], .02, folds=k, amp=.055, width=.050, seed=s, ripple=.05)
    c = A(X(12.92), -.24, z(20.06)); E(c, (.135, .09, .175), .01); [E(c + A(e * .055, -.085, .045), (.034, .04, .020), .006, sub=True) for e in (-1, 1)]; E(c + A(0, -.08, -.07), (.075, .05, .035), .008, sub=True); T([c + A(0, -.07, .06), c + A(0, -.115, -.01)], .017, k=.01); [T([c + A(e * .13, -.02, .10), c + A(e * .05, -.06, .165)], .035, k=.01) for e in (-1, 1)]
    [T([(X(p), -.20, z(q)), (X(p) - .55 * l, -.17, z(q) + .03), (X(p) - l, -.09, z(q) - e)], [.040, .036, .008], k=.012) for p, q, l, e in ((12.20, 20.20, .36, .02), (12.18, 20.12, .38, .10), (12.17, 20.04, .34, .16), (13.42, 20.06, .22, .06), (13.44, 19.98, .24, .10), (13.62, 20.04, -.20, .08), (12.44, 14.46, .40, -.02), (12.42, 14.40, .46, .03), (12.42, 14.34, .40, .08), (12.44, 14.28, .30, .10))]      # flying hair
    # the winged Cinema: arms up, legs swept to the right
    for d, r, w, t, s in ((-1, (12.55, 16.55), (12.02, 16.72), (11.60, 17.50), 1), (1, (13.05, 16.50), (13.50, 16.78), (14.18, 17.32), 2)): pinion(F, (X(r[0]), -.06, z(r[1])), (X(w[0]), -.06, z(w[1])), (X(t[0]), -.05, z(t[1])), .070, s, n=13)
    b, W = body(F, 'male', 1.40, X(12.98), (0, z(15.68)), (((.1, -1, .1), (-.22, 0, 1)), ((0, -1, 0), (-.25, 0, 1)), ((-.05, -1, .05), (-.16, 0, 1)), ((-.2, -1, .2), (-.10, 0, 1)), ((-.5, -.8, .4), (-.15, .15, 1))), {-1: (((-.45, z(16.46)), (-.68, z(16.62)), (-.62, z(17.02), -.03), (-.60, z(17.12), -.03)), (0, -1, 0), (.8, .9, .6)), 1: (((-.02, z(16.42)), (.36, z(16.46), -.04), (.66, z(16.72), -.03), (.76, z(16.82), -.03)), (0, -.5, 1), (.2, .2, .1))},
        {1: ((.06, z(15.62)), (.55, z(15.28), -.05), (1.02, z(14.72)), (1.20, z(14.50))), -1: ((-.08, z(15.6)), (.10, z(15.08), -.10), (.02, z(14.98)), (-.02, z(14.84)))}, 43, .032)
    cloth(F, [[(X(12.72), -.33, z(15.92)), (X(13.0), -.36, z(15.76)), (X(13.24), -.30, z(15.80))], [(X(12.75), -.34, z(15.62)), (X(13.10), -.38, z(15.48)), (X(13.42), -.30, z(15.50))], [(X(12.95), -.28, z(15.40)), (X(13.25), -.33, z(15.24)), (X(13.55), -.27, z(15.22))]], .018, folds=7, amp=.05, width=.055, seed=12, ripple=.05)
    cloth(F, [[(X(12.42), -.10, z(16.65)), (X(12.28), -.12, z(16.6)), (X(12.16), -.08, z(16.4))], [(X(12.38), -.12, z(16.1)), (X(12.24), -.14, z(16.0)), (X(12.14), -.08, z(15.95))], [(X(12.75), -.16, z(15.62)), (X(12.62), -.16, z(15.48)), (X(12.5), -.08, z(15.45))]], .018, folds=5, amp=.05, width=.075, seed=13)
    f = lambda pts, w, n: film(F, [(X(a), y, z(c)) for a, y, c in pts], w, n)
    f([(12.92, -.05, 18.15), (12.86, -.06, 17.85), (13.05, -.07, 17.62), (13.30, -.10, 17.50)], .13, (.9, -.8, .1)); f([(12.12, -.10, 17.32), (12.45, -.16, 17.26), (12.95, -.17, 17.20), (13.42, -.10, 17.28)], .17, (0, -1, .1)); f([(13.95, -.06, 16.40), (14.02, -.06, 16.05), (13.75, -.09, 15.82), (13.45, -.10, 15.80)], .13, (.2, -1, .5))
    f([(12.35, -.06, 15.95), (11.95, -.10, 15.92), (11.72, -.12, 15.72), (11.95, -.14, 15.38), (12.45, -.15, 15.18), (12.95, -.13, 15.12), (13.25, -.10, 15.18)], .15, (0, -1, .5)); f([(13.18, -.08, 15.0), (13.02, -.08, 14.72), (12.72, -.09, 14.55), (12.62, -.08, 14.35)], .13, (.7, -1, .2)); f([(12.9, -.06, 14.22), (13.45, -.07, 14.30), (13.92, -.08, 14.24), (13.98, -.08, 13.98), (13.75, -.08, 13.82)], .13, (.1, -1, .4)); f([(13.4, -.05, 13.75), (13.05, -.06, 13.40), (12.75, -.07, 13.05), (12.90, -.06, 12.70)], .13, (.8, -1, 0)); f([(12.85, -.06, 12.62), (12.55, -.06, 12.32), (12.18, -.06, 12.12)], .13, (.5, -1, .4))
    for a, c, r in ((11.70, 16.46, .10), (11.82, 16.17, .19), (11.68, 15.28, .12), (11.80, 14.88, .16), (12.12, 14.92, .12), (12.42, 14.80, .13), (13.86, 15.52, .17)): star(F, X(a), z(c), r)
    cloth(F, [[(X(13.62), -.08, z(15.02)), (X(13.72), -.10, z(15.10)), (X(13.80), -.08, z(15.1))], [(X(13.50), -.08, z(14.60)), (X(13.9), -.10, z(14.75)), (X(14.18), -.08, z(14.95))]], .018, folds=5, amp=.05, width=.08, seed=14)
    # Dance: striding to the left foot, one arm bent over the head, the other reaching for the harp
    b, W = body(F, 'female', 1.40, X(12.38), (0, z(13.26)), (((.1, -1, 0), (-.05, 0, 1)), ((.1, -1, 0), (-.08, 0, 1)), ((.1, -1, .05), (-.02, 0, 1)), ((.4, -1, 0), (.12, 0, 1)), ((1, -.55, .1), (.20, 0, 1))), {-1: (((-.24, z(14.00)), (-.66, z(14.06)), (-.70, z(14.42), -.02), (-.56, z(14.50), -.02)), (0, 0, -1), (.8, .8, .4)), 1: (((.12, z(13.98)), (.45, z(13.88), -.04), (.76, z(14.04), -.05), (.88, z(14.10), -.05)), (0, 0, -1), (.2, .3, .2))},
        {-1: ((-.08, z(13.2)), (-.38, z(12.78), -.05), (-.34, z(12.18)), (-.52, z(12.07))), 1: ((.10, z(13.2)), (.32, z(12.72), -.10), (.70, z(12.28)), (.80, z(12.07)))}, 44, .034, wild=1.5)
    cloth(F, [[(X(12.18), -.10, z(13.75)), (X(12.0), -.10, z(13.85)), (X(11.86), -.07, z(13.72))], [(X(12.12), -.12, z(13.45)), (X(11.95), -.12, z(13.42)), (X(11.82), -.07, z(13.40))], [(X(12.45), -.33, z(13.05)), (X(12.32), -.33, z(12.92)), (X(12.15), -.25, z(12.95))], [(X(12.85), -.28, z(12.45)), (X(12.66), -.30, z(12.40)), (X(12.50), -.22, z(12.45))]], .018, folds=6, amp=.055, width=.07, seed=15, ripple=.05)
    # Music: harp and the kneeling harpist
    T([(X(13.02), -.16, z(12.22)), (X(13.18), -.17, z(12.95)), (X(13.36), -.17, z(13.65)), (X(13.48), -.16, z(14.30))], [.055, .04, .04, .05], k=.01); T([(X(13.48), -.16, z(14.30)), (X(13.68), -.17, z(13.98)), (X(13.80), -.17, z(13.60)), (X(13.82), -.16, z(13.2)), (X(13.72), -.16, z(12.6)), (X(13.60), -.16, z(12.22))], [.06, .05, .045, .05, .07, .09], k=.01); T([(X(12.98), -.16, z(12.18)), (X(13.7), -.16, z(12.16))], .09, k=.01)
    for i in range(8): a = i / 7; T([(X(13.10 + .42 * a), -.20, z(12.24)), (X(13.40 + .32 * a), -.20, z(14.20 - .62 * a))], .011, k=.004)
    b, W = body(F, 'male', 1.18, X(13.98), (0, z(12.58)), (((-.7, -.8, 0), (.02, 0, 1)), ((-.7, -.8, 0), (.0, 0, 1)), ((-.7, -.8, 0), (-.05, 0, 1)), ((-.9, -.5, 0), (-.10, 0, 1)), ((-1, -.45, .05), (-.05, 0, 1))), {-1: (((-.08, z(13.12), -.10), (-.22, z(12.86), -.12), (-.52, z(12.92), -.10), (-.62, z(12.96), -.10)), (0, 0, -1), (.4, .5, .3)), 1: (((.05, z(13.12), .02), (-.12, z(13.0), -.08), (-.40, z(13.18), -.08), (-.50, z(13.24), -.08)), (0, 0, -1), (.4, .5, .3))},
        {-1: ((-.05, z(12.55), -.05), (-.30, z(12.48), -.10), (-.20, z(12.12), -.05), (-.34, z(12.06), -.08)), 1: ((.03, z(12.52)), (.02, z(12.14), -.10), (.14, z(12.10), .02), (.22, z(12.08), .02))}, 45, .026)
    cloth(F, [[(X(13.78), -.33, z(12.72)), (X(13.98), -.36, z(12.66)), (X(14.16), -.28, z(12.66))], [(X(13.80), -.34, z(12.4)), (X(13.98), -.36, z(12.3)), (X(14.18), -.28, z(12.3))], [(X(13.90), -.30, z(12.12)), (X(14.02), -.33, z(12.06)), (X(14.2), -.26, z(12.06))]], .018, folds=6, amp=.045, width=.06, seed=16); return F
def shaped(h=CELL):
    """Pressed flat against the wall and set at the heights the laser gives (the unrolled photo is 1.5 % too tall here)."""
    v, f = field(h).mesh(); v = np.array(v, float); v[:, 1] *= FLAT; v[:, 2] = 9.2 + (v[:, 2] + Z0 - 9.2) * .985; return v, f
def paint_():
    """Plaster a little paler than the wall, dust in the hollows."""
    import obelisk_paint as OP; KP = OP.KP; KP.save = OP.save; KP.CACHE = HERE / 'cache'; KP.TEX = HERE / 'tex'; C, ss, lerp, noise = KP.C, KP.ss, KP.lerp, KP.noise
    def coat(q): m, s = noise(q.p, .5, 3, 31), noise(q.p, .04, 3, 32); c = C(.47, .163, .098) * (1 + .05 * m + .05 * s)[:, None]; c = lerp(c, C(.24, .085, .06), .75 * ss(.85, .25, q.small + .04 * s)); c = lerp(c, C(.60, .30, .21), .30 * ss(.2, .9, q.n[:, 2] + .2 * m)); return c, .86 + .02 * s, np.zeros(len(q.p), 'f4'), .0005 * s
    s = KP.Sheet('condes_relief'); s.write(*s.each(coat))
def apart(script, *made):
    """Runs a sculpting script in a Blender of its own when what it makes is missing or older: its big arrays (gigabytes) are gone before the building and its pictures start."""
    import bpy, subprocess; s = HERE / script
    if any(not (HERE / f).exists() or (HERE / f).stat().st_mtime < s.stat().st_mtime for f in made): subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(s), '--', 'sculpt'], check=True)
def peak(what): import resource; print(f'PEAK {what} {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9:.2f} GB', flush=True)
def make(): apart('condes_relief.py', 'cache/condes_relief.npz', *(f'tex/condes_relief_{k}.webp' for k in 'cnr'))
def sculpt():
    S = load('king_sculpt', KING / 'sculpt.py'); sys.path.remove(str(KING)); S.HERE = HERE; S.PIECES = dict(condes_relief=(CELL, TRIS, SHEET)); S.fields = lambda n, h: [shaped(h)]; S.run('condes_relief'); paint_(); peak('relief')
if __name__ == '__main__' and 'bpy' in sys.modules: sculpt()
elif __name__ == '__main__':
    sys.path.append(str(HERE.parent / 'statues')); q = load('quick', HERE.parent / 'statues/quick.py'); a = sys.argv[1:]; v, f = shaped(CELL * 1.6); P, N = q.cloud([(v, f)], .005); w = [float(x) for x in a[1:]] + [None] * 6; lo, hi = v.min(0), v.max(0); q.save(a[0], q.ortho(P, N, w[0] or 0, w[1] or 0, w[3:6] if w[3] is not None else (lo + hi) / 2, w[2] or 8.6, 1400)); print(len(v), lo.round(2), hi.round(2))
