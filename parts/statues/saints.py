# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone saints for church niches, one pattern for São Vicente, the Panteão and later churches: long gown, knee-length pleated surplice, mantle behind; heads, arms and things differ. All clothed, faces of nobody.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY parts/statues/saints.py [names]     -> cache/saints_part/<name>.npz;  without names all, then cache/saints.npz + tex/saints{,_n,_orm}.webp (one sheet, one draw for a whole front)
cache/saints.npz: for each <name> v_<name>, f_<name>, uv_<name>. Metres, 2 m tall with its base (scale it); origin = foot, middle of the back; front towards +x, +y to the viewer's right, z up. Seen from the front only: no back.
Photos: sao-vicente-343, 105, 107, 182. Heads: parts/jeronimos/figs (our own)."""
import math, pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cap      # memory guard outside the queue
import numpy as np
import crest as K
from sdf import Field, ell, tube, smooth, V
HERE = pathlib.Path(__file__).resolve().parent; F = np.float32; S, MID, CO = 2.2, 1.1, .27      # sheet's size, its middle height, how far the axis stands before the wall
P = lambda x, z, o: V(x, -o, z - MID)
def rod(f, pts, w, th=None, k=.02, nrm=None, n=6, sub=False): f.add(tube([P(*p) for p in pts], np.asarray(w, float), None if th is None else np.asarray(th, float), V(0, -1, 0) if nrm is None else nrm, n=n), k, sub=sub)      # pts (x, z, o)
def blob(f, x, z, o, r, k=.02, sub=False): r = np.broadcast_to(r, 3); f.add(ell(P(x, z, o), (r[0], r[2], r[1])), k, sub=sub)      # wide, high, deep
def plate(f, poly, o0, o1, k=.008, sub=False): K.plate(f, [(x, z - MID) for x, z in poly], o0, o1, k, sub)
def robe(f, rows, n, seed, hem=.02, shell=0., k=.02, twist=0., back=None, sharp=.7):
    """Cloth round an upright axis. rows: (z, middle x, middle o, half width, half depth, fold depth) from the hem up. n folds, narrow valleys, wide ridges; the hem flutters with them. shell: hollow under the hem. back: only what lies behind this o (a mantle)."""
    r = np.array(rows, float); z0, z1 = r[0, 0], r[-1, 0]; w, d = (r[:, 1] + r[:, 3]).max(), r[:, 3].max()
    tz = np.linspace(z0, z1, 80); soft = lambda u: np.convolve(np.pad(u, 8, mode='reflect', reflect_type='odd'), np.hanning(19)[1:-1] / np.hanning(19).sum(), 'valid')[:80]; tab = [soft(np.interp(tz, r[:, 0], r[:, i])) for i in range(1, 6)]
    def fn(X, Y, Z):
        z = Z + F(MID); g = [np.interp(z, tz, u).astype(F) for u in tab]; x, o = X - g[0], -Y - g[1]; a = np.arctan2(x, o); s = (a * n + 2.6 * np.sin(a * 2 + seed) + 1.5 * np.sin(a * 5 + 2.3 * seed) + twist * z + .6 * np.sin(z * 6 + a * 3 + seed)) / 2; vary = 1 + .55 * np.sin(a * 3 + 1.7 * seed + z * 1.5)
        ridge = np.abs(np.sin(s)) ** F(sharp); q = np.sqrt((x / g[2]) ** 2 + (o / g[3]) ** 2); e = (q - 1) * np.sqrt(x * x + o * o) / np.maximum(q, 1e-3) - g[4] * vary * (ridge - F(.6)); out = np.maximum(e, np.maximum(F(z0) + F(hem) * (1 - 2 * ridge) - z, z - F(z1)))
        if shell: out = np.maximum(out, -np.maximum(e + F(shell), z - F(z0 + .13) - F(hem) * (1 - 2 * ridge)))
        return np.maximum(out, o + g[1] - F(back) - F(.022) * np.sin(X * 38 + seed + 2 * z) - F(.015) * np.sin(X * 17 + 2 * seed)) if back else out
    m = .05; f.add((P(r[:, 1].min() - d - m, z0 - 2 * hem, max(r[:, 2] + r[:, 4]) + m) , P(w + m, z1, min(r[:, 2] - r[:, 4]) - m), fn), k)
_heads = {}
def _head(name, size, h, gap=.005):
    """Head of a portal saint as a closed solid: their light meshes are not closed, so distances have no inside; here all that the outside air cannot reach through holes under 1 cm is inside."""
    import openvdb
    if name in _heads: return _heads[name]
    d = np.load(HERE.parent / f'jeronimos/figs/{name}.npz'); v = d['v0'].astype(float) * size; mid = np.median(v[d['v0'][:, 2] > .90], 0); g = Field((-.27, -.31, -.03), (.27, .27, .37), .0035); w = np.stack([v[:, 1] - mid[1], -(v[:, 0] - mid[0]), v[:, 2] - h], 1); t = d['f0'][(w[d['f0']][..., 2] > -.10).any(1)]
    l = openvdb.FloatGrid.createLevelSetFromPolygons((w - g.lo) / g.h, triangles=t.astype(np.uint32), halfWidth=8.); u = np.empty(g.n, F); l.copyToArray(u); u = np.abs(u) * F(g.h); free = u > gap; air = np.zeros(g.n, bool); air[0], air[-1], air[:, 0], air[:, -1], air[:, :, -1] = (free[0], free[-1], free[:, 0], free[:, -1], free[:, :, -1])
    while True:
        n = air.sum()
        for ax in range(3):
            for way in (1, -1):
                a, o = (np.moveaxis(m, ax, 0)[::way] for m in (air, free))
                for i in range(1, len(a)): a[i] |= a[i - 1] & o[i]
        if air.sum() == n: break
    g.d = np.where(air, u - F(gap), np.where(free, -u, u - F(gap))).astype(F); _heads[name] = g; return g
def head(f, name, x=0., z=1.60, o=CO + .02, turn=0., tilt=0., nod=0., size=1.68, neck=.845, wide=False):
    """Head and neck of one of our portal saints, set on the shoulders at (x, z). turn: to the viewer's right; tilt: to that shoulder; nod: down. Degrees."""
    g = _head(name, size, neck * size); a, b, c = np.radians((turn, tilt, nod)); Rz, Ry, Rx = (np.array(m) for m in (((np.cos(a), -np.sin(a), 0), (np.sin(a), np.cos(a), 0), (0, 0, 1)), ((np.cos(b), 0, np.sin(b)), (0, 1, 0), (-np.sin(b), 0, np.cos(b))), ((1, 0, 0), (0, np.cos(c), -np.sin(c)), (0, np.sin(c), np.cos(c)))))
    M = Ry @ Rx @ Rz; at = P(x, z, o); lo, hi = at - V(.24, .24, .02), at + V(.24, .24, .36)
    def fn(X, Y, Z): p = np.stack(np.broadcast_arrays(X, Y, Z), -1) - at; q = p.reshape(-1, 3) @ M; r = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2); return np.maximum(np.where((r < .22) & (q[:, 2] < .34), g.at(np.clip(q, g.lo + .006, V(.26, .26, .36))), .1), np.maximum(-q[:, 2], r - .20 if wide else np.sqrt(q[:, 0] ** 2 + np.where(q[:, 1] < 0, .5 * q[:, 1], q[:, 1]) ** 2) - .070 - 1.6 * np.maximum(q[:, 2] - .03, 0))).reshape(p.shape[:3]).astype(F)
    f.add((lo, hi, fn), .025); return lambda dx, dz, do=0.: tuple((lambda w: (w[0], w[2] + MID, -w[1]))(at + M @ V(dx, -do, dz)))
def hand(f, x, z, o, a=0., s=1.):
    """A closed or lying hand: palm and four fingers, pointing along the angle a (degrees, 0 = to the viewer's right, 90 = up)."""
    c, n = math.cos(math.radians(a)), math.sin(math.radians(a)); blob(f, x, z, o, (.045 * s, .045 * s, .032 * s), .015)
    for i in range(4): t = (i - 1.5) * .020 * s; rod(f, [(x - n * t, z + c * t, o + .01), (x + c * .05 * s - n * t, z + n * .05 * s + c * t, o + .018), (x + c * .085 * s - n * t * 1.05, z + n * .085 * s + c * t * 1.05, o + .004)], [.0125 * s, .0115 * s, .008 * s], k=.004)
    rod(f, [(x, z, o + .01), (x + c * .03 * s - n * .05 * s, z + n * .03 * s + c * .05 * s, o + .025)], [.014 * s, .009 * s], k=.006)
def arm(f, q, pts, cuff=.085, a=0., s=1., wide=.075):
    """Sleeve from the shoulder through the points to a wide cuff, the hand coming out. q: -1 the viewer's left arm. pts: elbow, wrist (x, z, o) with x counted outwards."""
    e, w = ((q * p[0], p[1], p[2]) for p in pts); h = (q * .185, 1.50, CO); rod(f, [h, tuple((np.array(h) + e) / 2 + (q * .02, 0, .01)), e, tuple(np.array(e) * .4 + np.array(w) * .6), w], [wide, wide * 1.05, wide * 1.1, cuff, cuff * .95], k=.03)
    d = np.array(w) - e; d /= np.linalg.norm(d); g = tuple(np.array(w) + d * .025); blob(f, *g, cuff * .72, .006, True); t = tuple(np.array(w) + d * .055); rod(f, [w, t], .034, k=.008); hand(f, *(np.array(w) + d * .075), a, s)
    e, w = np.array(e), np.array(w); drop = .5 + .5 * abs(w[0] - e[0]) / (np.linalg.norm(w - e) + 1e-6)      # the wide sleeve hangs in a bag below the forearm, deepest behind the wrist
    for t, l, r_ in ((.10, .07, .062), (.45, .13, .060), (.78, .15, .052)): m = e + (w - e) * t; rod(f, [tuple(m), tuple(m + (0, -l * .6 * drop, .012)), tuple(m + (0, -l * drop, .0))], [cuff * .8, cuff * .62, cuff * .22], [r_, r_ * .8, r_ * .35], k=.04)
    for i in range(4): m = e + (w - e) * (.02 + .27 * i); rod(f, [tuple(m + (q * .03, .075, .02)), tuple(m + (0, .0, cuff * 1.0)), tuple(m + (-q * .035, -.13 * drop, .055))], [.006, .017, .008], k=.018)      # creases
    h = np.array(h); [rod(f, [tuple(h + (e - h) * t + (q * .05, .03, .05)), tuple(h + (e - h) * (t + .12) + (0, 0, wide)), tuple(h + (e - h) * (t + .30) + (-q * .055, -.02, .045))], [.005, .015, .006], k=.018) for t in (.15, .42, .68)]
def base(f, w=.31, d=.21, h=.09): plate(f, [(-w, 0), (w, 0), (w, h), (-w, h)], CO - d, CO + d, .004)
def gown(f, seed, w=.215, foot=.10, lean=0.):
    robe(f, [(foot, lean, CO, w * 1.22, .185, .034), (.45, lean * .6, CO, w * .95, .155, .026), (.95, 0, CO, w * .88, .135, .016), (1.35, 0, CO, .19, .115, .005)], 13, seed, .012, k=.02)
    for q in (-1, 1): blob(f, lean + q * .085, .105, CO + .175, (.045, .032, .085), .015)      # shoes
def surplice(f, seed, hem=.66, w=.30, lean=0., flare=.055, n=17, twist=0.): robe(f, [(hem, lean, CO + .01, w, .225, flare), (hem + .22, lean * .6, CO + .01, w * .80, .19, flare * .55), (1.14, 0, CO, .185, .140, .014), (1.32, 0, CO, .195, .140, .010), (1.47, 0, CO, .185, .118, .003), (1.56, 0, CO, .085, .075, 0)], n, seed, .022, .030, .018, twist)
def shoulders(f): blob(f, 0, 1.44, CO, (.205, .13, .125), .05); [blob(f, q * .15, 1.50, CO, (.085, .07, .08), .05) for q in (-1, 1)]; rod(f, [(0, 1.50, CO), (0, 1.64, CO + .015)], [.085, .058], k=.03)
def breast(f, n=5, q=1):
    """Soft falls from the neck and slant pulls over the chest and belly: no flat front."""
    for i in range(n): x = -.095 + .19 * i / (n - 1); rod(f, [(x * .55, 1.49, CO + .095), (x * .9 + .012 * q, 1.32, CO + .128), (x + .03 * q, 1.02 + .07 * (i % 2), CO + .132)], [.005, .015 + .006 * (i % 2), .005], k=.045)
def cape(f, seed, low=1.16, w=.285): robe(f, [(low, 0, CO + .005, w, .185, .018), (1.36, 0, CO, w * .90, .16, .009), (1.52, 0, CO, .155, .105, .002), (1.60, 0, CO, .085, .075, 0)], 11, seed, .008, .025, .014); [blob(f, 0, z, CO + .185 - (z - 1.20) * .10, .011, .003) for z in np.arange(1.21, 1.50, .055)]      # short shoulder cape with buttons
def mantle(f, seed, w=.40, low=.16, x=0.): robe(f, [(low, x, .20, w * .92, .17, .040), (.70, x, .20, w, .17, .036), (1.20, x * .5, .20, w * .84, .16, .022), (1.48, 0, .22, .235, .13, .008)], 15, seed, .03, k=.02, back=CO + .03)
def mitre(f, at):
    """Tall bishop's hat: two points, a band and a strip up the middle. at: the head's frame."""
    rod(f, [at(0, .205, -.030), at(0, .275, -.030), at(0, .365, -.030), at(0, .455, -.030), at(0, .500, -.030)], [.103, .122, .112, .058, .012], [.098, .090, .066, .040, .012], k=.004, n=9); rod(f, [at(-.104, .215, .0), at(0, .212, .076), at(.104, .215, .0)], .016, .012, k=.004, n=8); rod(f, [at(0, .225, .070), at(0, .325, .054), at(0, .445, .018)], .014, .012, k=.004)
def biretta(f, at):
    """Square cap with three ridges."""
    rod(f, [at(0, .215, -.025), at(0, .295, -.028)], [.098, .112], [.092, .104], k=.006, n=3); f.add(ell((lambda w: P(*w))(at(0, .515, -.028)), (.21, .21, .21)), .006, True); [rod(f, [at(-.09 * c, .302, .085 * s - .028), at(0, .322, -.028), at(.09 * c, .302, -.085 * s - .028)], .011, .018, k=.006) for c, s in ((1, 0), (.7, .7), (.7, -.7))]
def cross(f, x, z, o, l, lean=0., w=.014): d = lambda t, u=0.: (x + lean * t + u, z + t, o); rod(f, [d(-l * .6), d(l * .4)], w, k=.003); rod(f, [d(l * .16, -l * .22), d(l * .16, l * .22)], w, k=.003)
def book(f, x, z, o, a=0.): c, s = math.cos(a), math.sin(a); plate(f, [(x + c * u - s * v, z + s * u + c * v) for u, v in ((-.085, -.115), (.085, -.115), (.085, .115), (-.085, .115))], o - .025, o + .030, .004)
def child(f, x, z, o):
    """Small child sitting on the arm in a loose, long tunic: closed at the neck, wide sleeves to the wrists, folds down over the feet."""
    robe(f, [(z - .20, x - .05, o + .07, .135, .105, .020), (z - .02, x - .035, o + .055, .130, .105, .017), (z + .12, x - .01, o + .015, .112, .088, .012), (z + .225, x, o + .01, .085, .065, .006), (z + .275, x, o + .01, .045, .042, 0)], 11, 3.3, .012, k=.012)
    for q, p in ((-1, [(-.06, .225, .015), (-.125, .165, .06), (-.165, .195, .105)]), (1, [(.065, .225, .015), (.125, .135, .055), (.075, .085, .115)])): rod(f, [(x + a, z + b, o + c) for a, b, c in p], [.045, .050, .052], k=.02); e = np.array(p[2]) + (x, z, o); blob(f, *e, .036, .004, True); blob(f, *(e + (q * -.004 if q > 0 else -.012, .008, .022)), .021, .006)
    rod(f, [(x - .045, z + .262, o + .035), (x, z + .252, o + .056), (x + .045, z + .262, o + .035)], .010, k=.006); at = head(f, 'child', x, z + .255, o + .01, -14, -4, 4, CHILD[0], CHILD[1]); rod(f, [at(0, .118, .0), at(0, .140, -.004)], [.060, .046], [.066, .050], k=.02); [blob(f, *at(.057 * math.cos(a), .112 + .012 * math.sin(2 * a), -.012 + .062 * math.sin(a)), .023, .012) for a in np.linspace(0, 6.28, 10)[:-1]]; [blob(f, *at(.030 * math.cos(a), .155, -.005 + .032 * math.sin(a)), .022, .012) for a in np.linspace(0, 6.28, 6)[:-1]]

def deacon(f):      # left door: palm in one hand, the other arm out, a wide straight tunic to the knee
    base(f); gown(f, 1.); surplice(f, 2., .62, .275, flare=.030, n=9); shoulders(f); head(f, 'king', turn=8, nod=6)
    arm(f, -1, [(.34, 1.16, CO + .04), (.31, 1.20, CO + .20)], a=80); arm(f, 1, [(.34, 1.24, CO + .03), (.36, 1.34, CO + .19)], .10, 20)
    rod(f, [(-.29, 1.02, CO + .25), (-.31, 1.28, CO + .25), (-.34, 1.52, CO + .22), (-.29, 1.78, CO + .18)], [.010, .034, .042, .008], [.008, .014, .014, .006], k=.004, n=9); [rod(f, [(-.33 + .004 * i, 1.36 + .06 * i, CO + .235 - .008 * i), (-.33 + q * .055, 1.43 + .06 * i, CO + .24 - .008 * i)], [.010, .003], k=.004) for i in range(6) for q in (-1, 1)]
    breast(f, 4)
def bishop(f):      # middle door: tall mitre, cape, one hand on the breast, the other hanging
    base(f); gown(f, 3.); surplice(f, 4., .58, .29); shoulders(f); cape(f, 5.); mitre(f, head(f, 'peter', turn=-6, nod=6)); arm(f, -1, [(.36, 1.26, CO + .08), (.12, 1.34, CO + .23)], a=10); arm(f, 1, [(.33, 1.14, CO + .02), (.36, .92, CO + .12)], a=-70)
def martyr(f):      # right door. The real one is nearly bare; ours wears a long belted tunic and a cloak. One arm bent over the head, a tree trunk behind
    base(f, .33); rod(f, [(-.24, .06, .15), (-.27, .60, .14), (-.24, 1.10, .13)], [.085, .070, .060], k=.02); rod(f, [(-.26, .95, .13), (-.38, 1.16, .12)], [.050, .035], k=.02)
    robe(f, [(.24, .02, CO, .25, .20, .036), (.70, .03, CO, .205, .165, .026), (1.10, .02, CO, .165, .125, .010), (1.32, 0, CO, .195, .130, .008), (1.48, 0, CO, .17, .11, .003)], 13, 1.6, .016, .03, twist=1.2); [rod(f, [(q * .075 + .02, .28, CO + .02), (q * .085 + .02, .12, CO + .03), (q * .095 + .02, .11, CO + .12)], [.052, .042, .034], k=.015) for q in (-1, 1)]
    shoulders(f); rod(f, [(-.165, 1.09, CO + .06), (0, 1.075, CO + .155), (.185, 1.10, CO + .06)], .020, k=.008, n=9); head(f, 'joseph', turn=-14, tilt=-9, nod=-6)
    rod(f, [(.16, 1.48, CO), (.25, 1.58, CO + .01), (.335, 1.70, CO + .02), (.27, 1.82, CO + .06), (.16, 1.89, CO + .10)], [.088, .084, .080, .068, .070], k=.03); [rod(f, [(x - .05, z + .05, CO + .03), (x + .01, z, CO + .095 + o), (x + .055, z - .05, CO + .03)], [.005, .017, .006], k=.018) for x, z, o in ((.23, 1.56, .0), (.30, 1.66, .01), (.31, 1.76, .02), (.24, 1.84, .045))]; rod(f, [(.33, 1.66, CO), (.33, 1.56, CO - .01), (.29, 1.47, CO - .01)], [.07, .055, .02], k=.04); rod(f, [(.16, 1.89, CO + .10), (.09, 1.915, CO + .12)], .030, k=.01); hand(f, .07, 1.92, CO + .13, 190)
    rod(f, [(-.18, 1.49, CO), (-.29, 1.28, CO - .02), (-.25, 1.10, CO - .06), (-.13, 1.03, CO - .13)], [.085, .080, .070, .06], k=.03); rod(f, [(-.17, 1.50, CO + .06), (0, 1.33, CO + .145), (.17, 1.10, CO + .11), (.25, .84, CO + .06), (.27, .62, CO + .06)], [.05, .085, .10, .095, .11], [.02, .018, .018, .02, .02], k=.03, n=9)
    for u, w in ((-.055, .010), (-.02, .019), (.035, .013), (.07, .017)): rod(f, [(-.17 + u * .4, 1.50 + u * .5, CO + .085), (u * .7, 1.33 + u * .75, CO + .165), (.17 + u * .9, 1.10 + u * .5, CO + .13), (.25 + u, .84 + u * .2, CO + .08), (.27 + u * 1.2, .62, CO + .08)], [w * .5, w, w * 1.1, w, w * 1.2], k=.02, n=9)
def anthony(f):      # north tower, below: a child in a tunic on the arm, a cross in the other hand, wide mantle
    base(f); mantle(f, 2.6, .42, x=.05); gown(f, 6.); surplice(f, 7., .60, .30, flare=.060); shoulders(f); breast(f, 5, -1); head(f, 'king', turn=16, tilt=5, nod=6); arm(f, -1, [(.36, 1.24, CO + .06), (.34, 1.30, CO + .22)], a=150); cross(f, -.38, 1.18, CO + .27, .72, .10); arm(f, 1, [(.34, 1.20, CO + .06), (.15, 1.16, CO + .23)], a=170); child(f, .24, 1.27, CO + .12)
def priest(f):      # south tower, below (182): square cap, crossed hands with a small cross, the surplice blown aside, a dog at the feet
    base(f, .35); mantle(f, 4.4, .43, x=-.03); gown(f, 8., lean=.03); surplice(f, 9., .62, .31, -.02, .070, 15, 2.6); shoulders(f); cape(f, 1.5, 1.30, .25); biretta(f, head(f, 'peter', turn=14, tilt=4, nod=-12)); arm(f, 1, [(.37, 1.22, CO + .07), (.08, 1.25, CO + .24)], a=165); arm(f, -1, [(.36, 1.26, CO + .07), (.10, 1.36, CO + .22)], a=10); cross(f, .02, 1.36, CO + .27, .34, .35, .010)
    rod(f, [(.15, .16, CO + .19), (.0, .165, CO + .23), (-.17, .18, CO + .20)], [.075, .070, .078], k=.02); blob(f, .15, .14, CO + .235, (.075, .06, .05)); rod(f, [(.12, .12, CO + .26), (.02, .11, CO + .30)], [.03, .022], k=.012); rod(f, [(.21, .16, CO + .19), (.27, .13, CO + .22), (.24, .11, CO + .27)], [.022, .018, .012], k=.012); rod(f, [(-.16, .20, CO + .20), (-.21, .28, CO + .22)], [.070, .055], k=.02); blob(f, -.215, .315, CO + .235, (.052, .048, .055)); rod(f, [(-.225, .315, CO + .26), (-.265, .295, CO + .315)], [.034, .023], k=.012); [rod(f, [(-.215 + q * .045, .335, CO + .22), (-.215 + q * .066, .27, CO + .235)], [.020, .014], [.010, .008], k=.006) for q in (-1, 1)]; rod(f, [(-.20, .15, CO + .25), (-.28, .115, CO + .29)], [.026, .020], k=.01)
def founder(f):      # north tower, above: bare head bowed to one side, book held at the hip, mantle gathered over both arms
    base(f); mantle(f, 6.6, .43, .30); gown(f, 2.2, lean=-.02); surplice(f, 3.3, .56, .285, .03, .062, 13, -2.); shoulders(f); breast(f, 5); head(f, 'peter', turn=18, tilt=9, nod=8); arm(f, -1, [(.38, 1.24, CO + .05), (.20, 1.12, CO + .22)], .10, 20); arm(f, 1, [(.37, 1.22, CO + .05), (.22, 1.06, CO + .20)], .10, 150); book(f, .10, 1.10, CO + .27, .25)
    for q in (-1, 1): rod(f, [(q * .24, 1.46, CO + .06), (q * .36, 1.18, CO + .10), (q * .30, .84, CO + .12), (q * .22, .60, CO + .16)], [.05, .08, .085, .08], [.03, .035, .03, .03], k=.03, n=9)
def abbot(f):      # south tower, above: mitre, cape, both arms opened
    base(f); gown(f, 5.5, lean=.02); surplice(f, 6.1, .60, .30, .02, .060, 15, 1.5); mantle(f, 8.2, .40, .5); shoulders(f); cape(f, 7.2, 1.20, .275); mitre(f, head(f, 'joseph', turn=-10, tilt=-5, nod=4)); arm(f, -1, [(.35, 1.22, CO + .05), (.22, 1.46, CO + .22)], a=80); arm(f, 1, [(.36, 1.17, CO + .05), (.37, 1.22, CO + .22)], a=10)
def friar(f):      # Panteão: plain habit, hood on the shoulders, book
    base(f); robe(f, [(.10, 0, CO, .285, .205, .038), (.60, 0, CO, .235, .175, .028), (1.10, 0, CO, .185, .135, .012), (1.48, 0, CO, .17, .11, .003)], 14, 3.7, .014); [blob(f, q * .09, .11, CO + .195, (.045, .03, .08), .015) for q in (-1, 1)]; mantle(f, 1.9, .37); shoulders(f); cape(f, 9.1, 1.34, .235); head(f, 'bart', turn=-12, nod=8)
    rod(f, [(-.17, 1.08, CO + .06), (0, 1.06, CO + .15), (.17, 1.08, CO + .06)], .013, k=.006, n=9); rod(f, [(.06, 1.06, CO + .16), (.075, .80, CO + .20), (.07, .58, CO + .200)], .013, k=.012); arm(f, -1, [(.33, 1.22, CO + .06), (.13, 1.24, CO + .22)], a=20); arm(f, 1, [(.33, 1.20, CO + .05), (.20, 1.14, CO + .20)], a=140); book(f, .06, 1.25, CO + .24, -.2)
def abbess(f):      # Panteão: veil, long gown and mantle, hands joined
    base(f); robe(f, [(.10, 0, CO, .285, .205, .036), (.60, 0, CO, .235, .175, .028), (1.08, 0, CO, .165, .125, .010), (1.30, 0, CO, .185, .130, .006), (1.48, 0, CO, .16, .11, .003)], 15, 5.2, .014); mantle(f, 3.1, .39); shoulders(f); at = head(f, 'nun', turn=10, nod=8, wide=True); [rod(f, [at(q * .085, .15, -.02), at(q * .105, .05, -.02), (q * .150, 1.52, CO + .03), (q * .175, 1.36, CO + .06)], [.035, .045, .062, .035], [.05, .055, .045, .02], k=.04, n=9) for q in (-1, 1)]; rod(f, [(-.10, 1.57, CO + .07), (0, 1.52, CO + .115), (.10, 1.57, CO + .07)], [.035, .05, .035], [.02, .022, .02], k=.03, n=9); arm(f, -1, [(.31, 1.20, CO + .06), (.07, 1.28, CO + .22)], a=70); arm(f, 1, [(.31, 1.20, CO + .06), (.07, 1.28, CO + .22)], a=110)

CHILD = (1.12, .845)      # size and neck height of the child's head
NAMES = 'deacon bishop martyr anthony priest founder abbot friar abbess'.split(); COLS, ROWS, PX = 5, 2, 800      # sheet: cells of 400 x 800 pixels
def make(name, tri=6200, vox=.0055):
    f = Field((-.56, -.62, -MID - .02), (.56, .03, MID + .02), vox); globals()[name](f); f.d = np.maximum(f.d, np.maximum(f.ax[1].reshape(1, -1, 1), np.maximum(np.abs(f.ax[0]) - F(.535), 0)[:, None, None] * 3 - F(.0)) if False else f.ax[1].reshape(1, -1, 1)).astype(F)
    lv, lf, uv, col, ts, dirt, v, t = K.bake(f, S, PX, tri, False, True, .035); assert abs(lv[:, 0]).max() < .54, (name, lv.min(0), lv.max(0)); W = HERE / 'cache/saints_part'; W.mkdir(exist_ok=True, parents=True)
    np.savez_compressed(W / f'{name}.npz', v=lv, f=lf, uv=uv, col=col[:, PX // 4:3 * PX // 4], ts=ts[:, PX // 4:3 * PX // 4], dirt=dirt[:, PX // 4:3 * PX // 4]); print(name, len(lf), lv.min(0).round(2), lv.max(0).round(2), flush=True)
    import arch_out as O; vc = O.stone(v + V(3.1, 0, 7.7), O.normals(v, t), 0 * v[:, 0]); [O.picture(W / f'{name}_{i}.png', v, t, e, V(0, -.25, 0), 2.35, 700, .62, None, vc) for i, e in enumerate((V(0, -12, -8), V(-6, -9, -7)))]
def join():
    H, WD = ROWS * PX, COLS * PX // 2; C, N, D = np.ones((H, WD, 3)) * .8, np.ones((H, WD, 3)) * (0, 0, 1), np.zeros((H, WD)); out = {}
    for i, k in enumerate(NAMES):
        d = np.load(HERE / f'cache/saints_part/{k}.npz'); c, r = i % COLS, i // COLS; sl = np.s_[r * PX:(r + 1) * PX, c * PX // 2:(c + 1) * PX // 2]; C[sl], N[sl], D[sl] = d['col'], d['ts'], d['dirt']; v, u = d['v'], d['uv']
        out[f'v_{k}'] = np.stack([-v[:, 1], v[:, 0], v[:, 2] + MID], 1).astype('f4'); out[f'f_{k}'] = d['f'].astype('i4'); out[f'uv_{k}'] = np.stack([((u[:, 0] - .5) * PX + PX / 4 + c * PX / 2) / WD, 1 - (r + 1 - u[:, 1]) * PX / H], 1)[d['f']].astype('f4')
    np.savez_compressed(HERE / 'cache/saints.npz', **out); print('SAINTS', len(NAMES), sum(len(out[f'f_{k}']) for k in NAMES), 'triangles', sum(K.save_webp(n, a, q) for n, a, q in (('saints', C, 82), ('saints_n', N * .5 + .5, 82), ('saints_orm', np.stack([1 - .8 * D, .82 + .12 * D, 0 * D], -1), 75))) / 1e6, 'MB sheets')
def look(name, vox=.0075):
    """Grey picture straight from the shape: front from below, front level, side."""
    import arch_out as O; f = Field((-.56, -.62, -MID - .02), (.56, .03, MID + .02), vox); globals()[name](f); f.d = np.maximum(f.d, f.ax[1].reshape(1, -1, 1)).astype(F); v, q = f.mesh(); t = O.tris(q); W = HERE / 'cache/saints_part'; W.mkdir(exist_ok=True, parents=True)
    [O.picture(W / f'look_{name}_{i}.png', v, t, e, V(0, -.25, 0), 2.35, 800, .52) for i, e in enumerate((V(0, -14, -7), V(0, -14, 0), V(-9, -9, -5)))]
if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == 'look': [look(k) for k in a[1:] or NAMES]; sys.exit()
    [make(k) for k in a or NAMES]; a or join()
