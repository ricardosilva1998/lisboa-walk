# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""King Sebastian in the niche between the station doors: young man in ruff, doublet and puffed breeches, right hand on the sword, left hand on his long shield (photo 459).
A distance field on the CC0 body of ../king_jose, like obelisk_figures.py; life size here (looks to -y, x = viewer's right), statue() answers it at the size of the niche.
The light mesh is kept in cache/station_king.npz and made again when this file is newer: inside Blender by itself, outside with Blender's python (openvdb): station_doors_king.py raw, then
uv run --with numpy --with fast-simplification python station_doors_king.py light"""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; FILE = HERE / 'cache/station_king.npz'; RAW = HERE / 'cache/station_king_raw.npz'; SIZE = .815; TRIS = 20000
A = lambda *p: np.array(p, float)
def field(h=.0052):
    sys.path.append(str(HERE.parent / 'king_jose')); import groups as G; from groups import Field, curls, ell, sdf, spline, tube, unit
    F = Field((-.66, -.52, -.04), (.50, .34, 1.86), h); T = lambda p, w, t=None, n=None, k=.02, **q: F.add(tube(p, w, t, n, 5), k, **q); E = lambda c, r, k=.02, R=None, **q: F.add(ell(c, r, R), k, **q)
    M, b, W = G.posed('male', 1.0, (.035, .03, .945), (((-.06, -1, 0), (.03, .02, 1)), ((-.02, -1, 0), (0, .02, 1)), ((.02, -1, .05), (-.02, .04, 1)), ((.05, -1, .02), (0, -.04, 1)), ((.10, -1, .06), (.0, .02, 1))),
        {-1: (((-.17, .03, 1.45), (-.31, .0, 1.18), (-.315, -.235, 1.055), (-.300, -.325, .985)), (.25, .6, -.4), (.7, .8, .9)), 1: (((.20, .03, 1.45), (.375, .02, 1.17), (.215, -.215, 1.055), (.125, -.290, 1.015)), (0, .55, -1), (.45, .5, .55))},
        {1: ((.12, .03, .92), (.19, -.07, .52), (.215, .03, .09), (.30, -.14, .02)), -1: ((-.06, .03, .92), (-.05, -.02, .50), (-.045, .06, .09), (-.075, -.14, .02))},
        dict(nose=.9, big=1.09, bridge=.02, jaww=1.06, socket=.003, brow=.003, chin=.002, cheek=.003), (('calf', 1.04),), lambda q: q.soften(.5))
    G.put(F, M); J = lambda n: W(b.head_of(n)); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); s = 1.09
    E(H((0, .088, .048)), (.083 * s, .102 * s, .098 * s), .012, R); g = np.random.default_rng(1578)                                       # short cropped hair
    for i in range(150):
        z = 1 - 1.35 * (i + .5) / 150; a = i * 2.39996; o = A(math.sqrt(1 - z * z) * math.sin(a), math.sqrt(1 - z * z) * math.cos(a), z)
        if o[1] < -.40 and o[2] < .50 or o[2] < -.05 and o[1] < .15: continue
        u = unit(A(g.uniform(-.4, .4), -.8, .3) - o * (A(0, -.8, .3) @ o)); c = A(0, .088, .048) + o * A(.085, .104, .100) * s; T([H(c - u * .018), H(c + o * .005), H(c + u * .020)], [.006, .010, .003], [.005, .007, .003], R @ o, .005)
    for d, e in zip((-1, 1), sorted((np.asarray(e, float) - b.eye for e in b.eyec), key=lambda e: e[0])):                                    # face cut deep: it is read from the pavement, 4 m below
        E(H(e + A(0, -.021, .001)), (.0185, .012, .0125), .004, R, sub=True); E(H(e + A(0, -.004, 0)), (.0125, .0125, .0115), .002, R); T([H(e + A(q * .017, -.014 - .005 * (1 - q * q), .0045 + .007 * (1 - q * q))) for q in (-1, -.5, 0, .5, 1)], .0036, k=.002); T([H(e + A(q * .015, -.012 - .004 * (1 - q * q), -.006 - .004 * (1 - q * q))) for q in (-1, 0, 1)], .0030, k=.002)
        T([H(e + A(-d * .017, -.021, .017)), H(e + A(d * .002, -.021, .0235)), H(e + A(d * .022, -.010, .018))], [.0055, .0065, .004], k=.006); T([H((d * .001, -.036, -.066)), H((d * .016, -.031, -.069)), H((d * .034, -.018, -.079))], [.0065, .0075, .003], k=.003)
        for i in range(4): x = d * (.006 + .010 * i); T([H((x * .9, -.022 + .004 * i, -.088 - .0 * i)), H((x, -.030 + .005 * i, -.104 + .003 * i)), H((x * .7, -.026 + .005 * i, -.122 + .006 * i))], [.005, .0075, .004], k=.003)
    T([H((-.016, -.026, -.0785)), H((0, -.031, -.0775)), H((.016, -.026, -.0785))], .0035, k=.001, sub=True); T([H((-.012, -.027, -.0845)), H((0, -.031, -.085)), H((.012, -.027, -.0845))], .0045, k=.003); T([H((0, -.014, .012)), H((0, -.034, -.030)), H((0, -.043, -.044))], [.006, .0075, .0095], k=.006)
    neck, chest, pel = J('neck'), J('chest'), J('pelvis')
    # doublet: chest, waist, short skirt; a seam with buttons, belt, folds
    c = lambda x, y, z: A(x, y, z); front = [(.02, .015, 1.505), (.02, .005, 1.42), (.02, -.012, 1.30), (.02, -.012, 1.18), (.025, .0, 1.11), (.03, .0, 1.035)]; T(front, [.085, .200, .196, .165, .160, .192], [.080, .122, .138, .124, .128, .155], (0, -1, 0), .035)
    for i, (x0, z0, x1, z1) in enumerate(((.15, 1.30, .05, 1.245), (.155, 1.255, .07, 1.215), (.15, 1.215, .03, 1.185), (.14, 1.185, .06, 1.165))): [T([(.02 + d * x0, -.080, z0 + g.uniform(-.008, .008)), (.02 + d * (x0 + x1) / 2, -.118, (z0 + z1) / 2 - .006), (.02 + d * x1, -.133, z1)], [.002, .0055, .002], None, None, .030) for d in (1, -1)]
    T([(.02, -.120, 1.47), (.02, -.152, 1.33), (.022, -.140, 1.17)], .009, .006, (0, -1, 0), .006); [E((.02, -.158 + .014 * abs(i - 3) / 3, 1.45 - .042 * i), .0085, .003) for i in range(7)]
    ring = lambda z, rx, ry, w, t, k=.006, x=.025, y=0., n=25: T([(x + rx * math.sin(a), y - ry * math.cos(a), z) for a in np.linspace(0, math.tau, n)], w, t, [(math.sin(a), -math.cos(a), 0) for a in np.linspace(0, math.tau, n)], k)
    ring(1.135, .164, .130, .021, .009); T([(-.03, -.142, 1.14), (.075, -.146, 1.13)], .026, .010, (0, -1, 0), .004); ring(1.035, .196, .158, .010, .007)
    for i in range(12): a = -1.4 + 2.8 * i / 11; T([(.025 + .168 * math.sin(a), -.133 * math.cos(a), 1.11), (.03 + .196 * math.sin(a), -.160 * math.cos(a), 1.045)], [.004, .010], None, None, .012)
    q = lambda a, z, r=0.: (.02 + (.110 + r) * math.sin(a), -.03 - (.075 + r) * math.cos(a), z)                                                 # chain with its medal
    T([(-.085, -.080, 1.475), (-.055, -.122, 1.43), (.02, -.148, 1.385), (.095, -.122, 1.43), (.125, -.080, 1.475)], .0075, k=.003); E((.02, -.160, 1.345), (.030, .010, .038), .004); T([(.02, -.172, 1.368), (.02, -.172, 1.322)], .004, k=.002); T([(.005, -.172, 1.35), (.035, -.172, 1.35)], .004, k=.002)
    # sleeves with folds, shoulder wings, cuffs
    for t, d in (('R', -1), ('L', 1)):
        p0, p1, p2 = J('upper' + t), J('fore' + t), J('hand' + t); T([p0 + A(-d * .03, 0, .0), p0 + (p1 - p0) * .35, p0 + (p1 - p0) * .75, p1, p1 + (p2 - p1) * .45, p1 + (p2 - p1) * .93], [.064, .067, .058, .054, .050, .037], k=.02)
        for i in range(11):
            f = .30 + 1.55 * i / 10; o, e, l = (p0, p1, f) if f < 1 else (p1, p2, f - 1); m = o + (e - o) * l; u = unit(e - o); n = unit(np.cross(u, A(0, -1, .2))); w = np.cross(n, u); r = .062 - .016 * f / 1.8; T([m + r * (n * math.sin(a) + w * math.cos(a)) + u * (.022 * math.sin(a * 1.5 + i)) for a in np.linspace(-2.2, 2.2, 7) + i], [.002, .006, .008, .009, .008, .006, .002], None, None, .014)
        u = unit(p2 - p1); m = p1 + (p2 - p1) * .92; e1 = unit(np.cross(u, A(0, 0, 1))); e2 = np.cross(u, e1); T([m + .040 * (e1 * math.cos(a) + e2 * math.sin(a)) for a in np.linspace(0, math.tau, 13)], .009, k=.005)
        for i in range(7): a = -1.35 + 2.7 * i / 6; m = p0 + A(d * .010, .0, .015); T([m + A(-d * .012, math.sin(a) * .078, .050 * math.cos(a) + .010), m + A(d * .042, math.sin(a) * .090, .060 * math.cos(a) + .004), m + A(d * .062, math.sin(a) * .086, .052 * math.cos(a) - .024)], [.014, .022, .014], [.012, .015, .010], (d, 0, .6), .012)
    # ruff: a plate with a row of loops
    n0 = A(.022, -.012, 1.535); E(n0 + A(0, 0, -.004), (.118, .114, .030), .006); T([n0 + A(0, .01, -.03), n0 + A(0, .015, .05)], .058, k=.01)
    for i in range(26): a = i * math.tau / 26; e = A(math.sin(a), -math.cos(a), -.10 * math.cos(a)); T([n0 + e * .088 + A(0, 0, .024), n0 + e * .128 + A(0, 0, .028), n0 + e * .136 + A(0, 0, .0), n0 + e * .128 + A(0, 0, -.026), n0 + e * .088 + A(0, 0, -.022)], [.0125, .0135, .0110, .0135, .0125], [.0105, .0115, .0095, .0115, .0105], np.cross(e, (0, 0, 1)), .002)
    # puffed breeches with bands, stockings end in low shoes
    for t in 'LR':
        a, k = J('thigh' + t), J('shin' + t); u = k - a; F.add(tube([a - u * .16, a + u * .10, a + u * .34, a + u * .47], [.115, .138, .134, .100], [.110, .140, .134, .100], (0, -1, 0), info=True), .02, disp=lambda X, Y, Z, U: .010 * np.cos(U[1] * 14)); m = a + u * .475; T([m + A(.092 * math.cos(w), .092 * math.sin(w), 0) for w in np.linspace(0, math.tau, 17)], .012, .013, k=.006)
        f, o = J('foot' + t), W(b.to('foot' + t, b.bones['foot' + t][1])); d = unit((o - f) * A(1, 1, 0)); T([f + A(0, 0, .015) + d * -.035, A(f[0], f[1], .040) + d * .05, A(f[0], f[1], .032) + d * .135, A(f[0], f[1], .026) + d * .195], [.046, .047, .049, .030], [.048, .040, .030, .022], (0, 0, 1), .015); T([f + A(.050 * math.cos(w), .056 * math.sin(w), .035 + .012 * math.cos(w * 2)) for w in np.linspace(0, math.tau, 15)], .008, k=.008)
        T([A(f[0], f[1], .006) + d * -.075, A(f[0], f[1], .006) + d * .06, A(f[0], f[1], .006) + d * .20], [.040, .050, .036], [.010] * 3, (0, 0, 1), .004)
    E((.03, -.10, .955), (.040, .05, .06), .03)
    # the long shield in front of his right leg: outline in its own plane, slightly round; castles and the five small shields in low relief
    top, foot = A(-.115, -.255, 1.0), A(-.27, -.315, .012); up = unit(top - foot); no = unit(A(-.12, -1, .02)); no = unit(no - up * (no @ up)); ri = np.cross(up, no) * -1; ri = ri if ri[0] > 0 else -ri; L = np.linalg.norm(top - foot); w0 = [(0, .015), (.05, .105), (.13, .190), (.24, .212), (.50, .228), (.80, .250), (.93, .262), (.99, .262), (1.0, .20)]
    at = lambda x, z, y=0.: foot + up * z * L + ri * x + no * (y - .55 * x * x); hw = lambda z: np.interp(z, *zip(*w0))
    def shield(X, Y, Z):
        q = [X - foot[0], Y - foot[1], Z - foot[2]]; x, y, z = (sum(e * f for e, f in zip(q, v)) for v in (ri, no, up)); y = y + .55 * x * x; e = np.abs(x) - np.interp(z / L, *zip(*w0)); d = np.maximum(np.maximum(e * .93, np.maximum(z - L * (1.0 + .03 * np.cos(x * 11)), -z)), np.abs(y) - .017); return (np.where((e > -.022) & (d < .02), np.maximum(d, np.maximum(e * .93, np.abs(y - .004) - .020)), d)).astype('f4')
    F.add((A(-.62, -.45, -.02), A(.30, -.10, 1.08), shield), .004)
    def flat(x, z, w, h, o=.022, t=.0): T([at(x, z - h / L / 2, o - .004), at(x, z + h / L / 2, o - .004)], w, .011, no, .002)
    for x, z, k in ((-.165, .89, 1.), (.015, .92, 1.), (.175, .88, .9), (-.168, .57, .95), (.165, .60, .95), (-.115, .195, .95), (.105, .21, .95)):
        T([at(x - .055 * k, z - .032, .017), at(x, z - .040, .022), at(x + .055 * k, z - .032, .017)], .016, .010, no, .002); T([at(x - .044 * k, z, .018), at(x + .044 * k, z, .018)], .026, .010, no, .002)
        for d, e in ((-.040, .048), (0, .066), (.040, .048)): T([at(x + d * k, z - .01, .021), at(x + d * k, z + e, .021)], .0135, .011, no, .002); T([at(x + d * k - .018, z + e, .023), at(x + d * k + .018, z + e, .023)], .007, .012, no, .002)
    for x, z in ((0, .74), (0, .56), (0, .38), (-.075, .56), (.075, .56)):
        T([at(x, z + .034, .025), at(x, z - .005, .026), at(x, z - .046, .022)], [.030, .030, .008], .012, no, .002); [E(at(x + p, z + r, .038), .0065, .002) for p, r in ((-.013, .020), (.013, .020), (0, .0), (-.011, -.020), (.011, -.020))]
    T([at(-.115, .80, .015), at(-.122, .55, .015), at(-.085, .36, .015), at(0, .27, .015), at(.085, .36, .015), at(.122, .55, .015), at(.115, .80, .015), at(0, .80, .015), at(-.115, .80, .015)], .005, .010, no, .003)
    # sword: blade before the shield, curved guard, grip in his hand
    hd = W(b.to('middle1R', b.bones['middle1R'][0])); tip = A(-.262, -.385, .0); ax = unit(hd - tip); p = hd + A(.004, -.030, -.05); g0 = p - ax * .06; T([tip, tip + (g0 - tip) * .06, g0], [.006, .017, .021], [.006, .008, .009], no, .003); T([g0, p + ax * .085], .012, k=.004); E(p + ax * .10, .021, .004); T([g0 + A(-.085, -.004, -.030), g0 + A(-.045, -.006, .004), g0, g0 + A(.045, -.006, .004), g0 + A(.085, -.004, .020)], [.012, .008, .010, .008, .012], .009, no, .004)
    return F
def shade(v, f):
    """Tint per point: hollows darker, like mesh.fuse."""
    n = np.zeros_like(v); t = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], t) for i in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); a = np.zeros(len(v)); c = np.zeros(len(v)); d = v[e[:, 1]] - v[e[:, 0]]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    for i, s in ((0, 1), (1, -1)): np.add.at(a, e[:, i], s * (d * n[e[:, i]]).sum(1)); np.add.at(c, e[:, i], 1)
    k = np.clip(1.10 - .40 * np.clip(a / np.maximum(c, 1) * 2.4 + .02, 0, 1.2) - .08 * np.clip(-n[:, 2], 0, 1), .45, 1.12); return np.stack([k, k * .99, k * .97], 1)
def wide(v, k=2.4, r=.17, c=A(.022, -.05, 1.66)):
    """Head blown up before the triangles are thinned, so that the face keeps more of them; k = 1 / 2.4 undoes it."""
    d = v - c; n = np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; return c + d * np.where(n < r, k, (n + r * (k - 1)) / n) if k > 1 else c + d * np.where(n < r / k, k, (n - r * (1 / k - 1)) / n)
def light(v, f):
    v, f = thin(wide(np.asarray(v, float)), f); return wide(np.asarray(v, float), 1 / 2.4), f
def thin(v, f):
    """Fewer triangles: Blender's own tool when it is there."""
    try: import fast_simplification as S; return S.simplify(v.astype('f4'), f.astype('i4'), target_count=TRIS, agg=4)
    except ImportError: pass
    import bpy; me = bpy.data.meshes.new('king'); me.from_pydata(v.tolist(), [], f.tolist()); ob = bpy.data.objects.new('king', me); bpy.context.scene.collection.objects.link(ob); ob.modifiers.new('d', 'DECIMATE').ratio = TRIS / len(f); r = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); r.calc_loop_triangles()
    o = np.array([p.co[:] for p in r.vertices]), np.array([t.vertices[:] for t in r.loop_triangles]); bpy.data.objects.remove(ob); return o
def raw(): v, q = field().mesh(); return v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def keep(v, f): FILE.parent.mkdir(exist_ok=True); np.savez(FILE, v=v, f=f, t=shade(np.asarray(v, float), np.asarray(f)))
def statue():
    """(o, y, z) mesh, feet at 0."""
    from shapes import Mesh
    if not FILE.exists() or FILE.stat().st_mtime < pathlib.Path(__file__).stat().st_mtime: keep(*light(*raw()))
    d = np.load(FILE); m = Mesh(); v = d['v'] * SIZE; m.add(np.stack([-v[:, 1], v[:, 0], v[:, 2]], 1).tolist(), d['f'].tolist(), 'dressed', True, d['t'].tolist()); return m
if __name__ == '__main__':
    if sys.argv[1] == 'raw': v, f = raw(); np.savez(RAW, v=v, f=f); print(len(v), len(f), v.min(0).round(2), v.max(0).round(2))
    else: d = np.load(RAW); keep(*light(d['v'], d['f'])); RAW.unlink(); print(len(np.load(FILE)['f']), 'triangles')
