# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The two cast figures left of the station doors, singer and guitarist (photos 412, 478 and 492: same place and pose on three dates). Pose, dress and guitar as there, no portrait.
Same way as station_doors_king.py: distance field on the body of ../king_jose, light meshes kept in cache/station_fado.npz and made again when this file is newer; outside Blender with Blender's python (openvdb):
station_doors_fado.py raw, then uv run --with numpy --with fast-simplification python station_doors_fado.py light"""
import math, pathlib, sys
import numpy as np
import station_doors_king as king
HERE = pathlib.Path(__file__).resolve().parent; FILE = HERE / 'cache/station_fado.npz'; RAW = HERE / 'cache/station_fado_raw.npz'; TRIS = 8000
A = lambda *p: np.array(p, float)
def kit_():
    sys.path.append(str(HERE.parent / 'king_jose')); import groups as G; return G
def body(F, G, sex, *a): M, b, W = G.posed(sex, 1.0, *a); G.put(F, M); return b, W
FACE = dict(nose=1., big=1.06, socket=.002)
def tools(F, G):
    return lambda p, w, t=None, n=None, k=.02, **q: F.add(G.tube(p, w, t, n, 5), k, **q), lambda c, r, k=.02, R=None, **q: F.add(G.ell(c, r, R), k, **q)
def laid(F, q, off): h = F.hug(np.array(q, float), 0., None); return h + F.grad(h) * off          # points pulled to the surface
def face(F, G, b, W, woman=False):
    """Closed lids, brows, lips and ears laid on the body's own face, a little stronger than in life: they are read from the pavement. Gives the head's own frame."""
    T, E = tools(F, G); R = b.rot_of('head'); H = lambda p: W(b.to('head', np.asarray(p, float) + b.eye)); on = lambda q, w, off, k=.003, **o: T(laid(F, [H(p) for p in q], off), w, k=k, **o); z = b.lips[2] - b.eye[2]
    for d, e in zip((-1, 1), sorted((np.asarray(e, float) - b.eye for e in b.eyec), key=lambda e: e[0])):
        E(H(e + A(0, -.0005 if woman else -.0035, -.001)), (.0150, .0130, .0105), .006 if woman else .004, R); on([e + A(q * .0155, -.018, -.0055 - .0035 * (1 - q * q)) for q in (-1, -.5, 0, .5, 1)], [.0012, .0026, .0030, .0026, .0014], .0005)                     # lid and lashes
        on([e + A(q * .015, -.018, .0085 + .003 * (1 - q * q)) for q in (-1, 0, 1)], .0022, .0002, .001, sub=True)                                               # fold over the lid
        on([e + A(-d * .016, -.025, .0200), e + A(d * .001, -.025, .0250), e + A(d * .014, -.020, .0235), e + A(d * .024, -.012, .0185)], [.0034, .0040, .0034, .0014] if woman else [.0045, .0060, .0052, .0025], .0005, .005)
        T([H((d * .076, .070, .012)), H((d * .083, .088, .020)), H((d * .083, .094, -.002)), H((d * .076, .078, -.030)), H((d * .073, .070, -.010))], [.005, .007, .007, .008, .004], k=.004)
    if not woman: on([(q * .026, -.03, z + .011 - .006 * abs(q)) for q in (-1, -.5, 0, .5, 1)], [.002, .0045, .0040, .0045, .002], .001, .003)                      # moustache
    on([(q * .023, -.03, z + .0015 * abs(q)) for q in (-1, -.5, 0, .5, 1)], .0019, .0, .001, sub=True)
    return H, R
def folds(F, T, p0, p1, p2, r, n, seed, span=(.25, 1.9)):
    """Creases that run half round a sleeve or a trouser leg, closest at the joint; r = radius at the three joints."""
    g = np.random.default_rng(seed); p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2)); unit = lambda q: q / np.linalg.norm(q)
    for i in range(n):
        f = 1 + np.sign(i / (n - 1) - .5) * abs(2 * i / (n - 1) - 1) ** 1.5 * (1 - span[0] if i < n / 2 else span[1] - 1); o, e, l = (p0, p1, f) if f < 1 else (p1, p2, f - 1); u = unit(e - o); m = o + (e - o) * l; c = unit(np.cross(u, A(.13, -1, .2))); w = np.cross(c, u); q = np.interp(f, (0, 1, 2), r) * .955; a0 = g.uniform(0, math.tau)
        T(laid(F, [m + q * (c * math.sin(a) + w * math.cos(a)) + u * (.030 * math.sin(a * 1.3 + i)) for a in np.linspace(-1.6, 1.6, 6) + a0], .001), [.002, .007, .009, .009, .007, .002], None, None, .020)
def singer(h=.0044):
    G = kit_(); F = G.Field((-.50, -.45, -.04), (.50, .40, 1.80), h); T, E = tools(F, G); g = np.random.default_rng(12)
    b, W = body(F, G, 'female', (0, .02, .93), (((0, -1, 0), (0, .02, 1)), ((0, -1, .04), (0, .03, 1)), ((0, -1, .10), (0, .05, 1)), ((.02, -1, .15), (0, .10, 1)), ((.06, -1, .28), (0, .25, 1))),
        {-1: (((-.16, .02, 1.36), (-.27, .05, 1.10), (-.285, -.06, .86), (-.29, -.09, .78)), (.6, .2, -.3), (.4, .5, .5)), 1: (((.16, .02, 1.36), (.25, -.03, 1.10), (.06, -.21, 1.20), (-.02, -.22, 1.23)), (0, 1, 0), (.7, .8, .8))},
        {1: ((.09, .02, .90), (.10, -.03, .48), (.10, .03, .08), (.13, -.12, .02)), -1: ((-.09, .02, .90), (-.10, -.02, .48), (-.10, .03, .08), (-.13, -.12, .02))}, FACE)
    H, R = face(F, G, b, W, True); E(H((0, .100, .055)), (.084, .096, .101), .012, R); E(H((0, .212, .020)), (.048, .044, .050), .010)      # hair combed back into a knot
    for i in range(13): a = -1.45 + 2.9 * i / 12; c = lambda q, r: H(A(0, .100, .055) + A(math.sin(a) * math.sin(q) * .088, -math.cos(q) * .100, math.cos(a) * math.sin(q) * .105) * r); T([c(q, 1.0) for q in (.62 + .25 * abs(a), 1.1, 1.7, 2.3, 2.8)], [.003, .0085, .0095, .008, .004], k=.003)
    for i in range(3): T([H(A(0, .222, .020) + A(math.cos(q) * .040, .016 - .020 * abs(math.cos(q)), math.sin(q) * .042) * (1 - .3 * i)) for q in np.linspace(0, 5.8, 9) + i], .0085, k=.003)
    G.skirt(F, [((0, .01, 1.13), .148, .116), ((0, .02, .92), .195, .165), ((0, .02, .50), .215, .195), ((0, .03, .01), .285, .265)], seed=5, folds=13, amp=.040, width=.026, start=.12, sway=.03, th=.02, k=.014)
    T([(0, .01, 1.40), (0, .0, 1.26), (0, .01, 1.10)], [.150, .160, .136], [.092, .118, .102], (0, -1, 0), .03); T([(.142 * math.sin(a), .010 - .112 * math.cos(a), 1.115 + .006 * math.cos(a * 3)) for a in np.linspace(0, math.tau, 25)], .017, .008, k=.006)
    for i in range(7): x = (i - 3) * .034; T([(x * 1.3, -.088 + abs(x) * .3, 1.29), (x, -.108 + abs(x) * .3, 1.20), (x * .8, -.098 + abs(x) * .3, 1.125)], [.002, .0065, .004], k=.010)
    T(laid(F, [(-.115, -.02, 1.42), (-.085, -.09, 1.365), (0, -.13, 1.315), (.085, -.09, 1.365), (.115, -.02, 1.42)], .004), .012, .006, k=.004)      # neckline
    folds(F, T, (-.16, .02, 1.36), (-.27, .05, 1.10), (-.285, -.06, .86), (.044, .036, .028), 7, 5, (.45, 1.8))
    # shawl: over shoulders and upper arms, its ends crossed in front, long folds, fringe on the lower edge
    for d in (-1, 1):
        q = np.array([(d * .05, .080, 1.43), (d * .155, .035, 1.385), (d * .200, -.050, 1.275), (d * .125, -.135, 1.165), (d * .02, -.165, 1.075), (-d * .055, -.170, .985)]); n = [(0, .6, 1), (d, 0, .8), (d, -.5, .3), (d * .4, -1, .1), (0, -1, 0), (0, -1, 0)]; w = np.array([.075, .100, .100, .075, .045, .030]); T(q, w, [.020, .022, .020, .018, .013, .008], n, .012)
        sd = np.array([np.cross(G.unit(A(*n[i])), G.unit(q[min(i + 1, 5)] - q[max(i - 1, 0)])) for i in range(6)]); sd *= -np.sign(sd[4, 2])                                                  # towards the lower, outer edge
        for e, r in ((-.85, .007), (-.30, .009), (.42, .010)): T(q + sd * (w * e)[:, None] + np.array([G.unit(A(*k)) for k in n]) * .017, [.003, r, r * 1.2, r, r * .8, .003], k=.014)
        for f in np.linspace(2.05, 4.95, 19):
            i = int(f); t = f - i; p = (q + sd * w[:, None] * .92)[i] * (1 - t) + (q + sd * w[:, None] * .92)[min(i + 1, 5)] * t; o = G.unit(A(*n[i])) * (1, 1, 0); l = g.uniform(.085, .115); T([p + (0, 0, .015), p + o * .004 - (0, 0, l * .5), p + (g.uniform(-.008, .008), 0, -l)], [.0060, .0075, .0065], k=.002)
    for x in (-.075, .06): T([(x, -.16, .022), (x * 1.1, -.235, .020), (x * 1.15, -.29, .012)], [.036, .038, .022], [.030, .024, .014], (0, 0, 1), .01)                                             # shoe tips under the hem
    return F
LEGS = {1: ((.10, .05, .49), (.17, -.38, .50), (.16, -.34, .09), (.18, -.50, .02)), -1: ((-.10, .05, .49), (-.17, -.38, .47), (-.20, -.22, .09), (-.22, -.38, .02))}
def guitarist(h=.0050):
    G = kit_(); F = G.Field((-.62, -.72, -.04), (.70, .45, 1.42), h); T, E = tools(F, G); unit = G.unit
    b, W = body(F, G, 'male', (0, .08, .50), (((0, -1, 0), (0, .10, 1)), ((.02, -1, -.10), (0, -.05, 1)), ((.05, -1, -.2), (.02, -.18, 1)), ((.12, -1, -.5), (.05, -.42, 1)), ((.16, -1, -.95), (.10, -.85, 1))),
        {-1: (((-.19, -.02, .98), (-.33, -.08, .72), (-.13, -.28, .70), (-.05, -.30, .68)), (0, 1, 0), (.5, .6, .6)), 1: (((.19, -.02, .98), (.36, -.14, .78), (.42, -.33, .93), (.42, -.37, 1.0)), (-.4, .6, 0), (.8, .9, .9))}, LEGS, FACE)
    J = lambda n: W(b.head_of(n)); H, R = face(F, G, b, W); E(H((0, .090, .050)), (.083, .101, .098), .012, R); g = np.random.default_rng(7)      # short wavy hair with a parting
    for i in range(110):
        z = 1 - 1.35 * (i + .5) / 110; a = i * 2.39996; o = A(math.sqrt(1 - z * z) * math.sin(a), math.sqrt(1 - z * z) * math.cos(a), z)
        if o[1] < -.40 and o[2] < .52 or o[2] < -.10 and o[1] < .15: continue
        u = unit(A(g.uniform(-.2, .2) + .8 * np.sign(o[0] + .4), .5, .1) - o * (A(.8 * np.sign(o[0] + .4), .5, .1) @ o)); c = A(0, .090, .050) + o * A(.085, .103, .100); T([H(c - u * .024), H(c + o * .007), H(c + u * .026)], [.006, .011, .004], [.005, .008, .003], R @ o, .005)
    T([(0, .07, .47), (.01, .06, .66), (.02, .02, .86), (.03, .0, 1.0)], [.17, .165, .185, .12], [.13, .125, .135, .09], (0, -1, 0), .03)                                    # jacket: collar, lapels, back seam, hem
    n0 = J('neck'); T(laid(F, [n0 + A(0, -.09, z) for z in (.02, -.06, -.14, -.22)], .001), [.050, .042, .026, .006], .006, (0, -1, .4), .003); [E(laid(F, [n0 + A(0, -.10, z)], .006)[0], (.007, .005, .007), .002) for z in (-.05, -.10, -.26, -.33)]      # shirt front and buttons
    for d in (1, -1):
        q = [n0 + A(*p) for p in ((0, .085, .015), (d * .070, .040, .010), (d * .085, -.040, -.030), (d * .080, -.090, -.110), (d * .045, -.100, -.190), (d * .008, -.100, -.250))]; q = laid(F, q, .005); T(q, [.020, .026, .034, .036, .022, .005], [.007, .008, .009, .009, .007, .004], F.grad(q), .002)      # collar and lapels
        s, e, w = (A(*p) for p in ((d * .19, -.02, .98), (.36, -.14, .78) if d > 0 else (-.33, -.08, .72), (.42, -.33, .93) if d > 0 else (-.13, -.28, .70))); T([s + (-d * .03, 0, .005), s + (e - s) * .5, e, e + (w - e) * .5, e + (w - e) * .86], [.072, .068, .060, .052, .046], k=.018); folds(F, T, s, e, w, (.070, .062, .044), 11, 20 + d); u = unit(w - e); m = e + (w - e) * .87; e1 = unit(np.cross(u, A(0, 0, 1))); e2 = np.cross(u, e1); T([m + .046 * (e1 * math.cos(a) + e2 * math.sin(a)) for a in np.linspace(0, math.tau, 13)], .008, k=.004); T([m, m + u * .025], .037, k=.004)
        q = LEGS[d]; hip, knee, ank, toe = (A(*p) for p in q); T([hip, knee], [.100, .080], k=.02); T([knee, knee + (ank - knee) * .5, ank + (0, 0, .015)], [.078, .070, .064], k=.02); folds(F, T, hip, knee, ank, (.100, .080, .064), 9, 30 + d, (.15, 1.95)); T([ank + A(.066 * math.cos(a), .070 * math.sin(a), .018 + .010 * math.sin(a * 2)) for a in np.linspace(0, math.tau, 15)], .009, k=.008); T([knee + (0, -.072, -.02), (knee + ank) / 2 + (0, -.070, 0), ank + (0, -.066, .04)], [.003, .008, .004], k=.012)
        f = unit((toe - ank) * (1, 1, 0)); p = ank * (1, 1, 0); T([p - f * .055 + (0, 0, .050), p + f * .04 + (0, 0, .050), p + f * .125 + (0, 0, .036), p + f * .195 + (0, 0, .030)], [.040, .044, .048, .032], [.045, .042, .030, .022], (0, 0, 1), .012); T([p - f * .085 + (0, 0, .010), p + f * .05 + (0, 0, .010), p + f * .215 + (0, 0, .010)], [.040, .050, .036], .010, (0, 0, 1), .003)
        for i in range(4): m = p + f * (.045 + .022 * i) + (0, 0, .092 - .007 * i); x = np.cross(f, (0, 0, 1)); T([m - x * .022, m + (0, 0, .004), m + x * .022], .0045, k=.002)      # laces
    # round Portuguese guitar: body with raised rims, sound hole, bridge, strings, fan of pegs
    g0, g1 = A(-.10, -.30, .66), A(.46, -.40, .98); u = unit(g1 - g0); no = unit(A(0, -1, .1) - u * (A(0, -1, .1) @ u)); x = np.cross(u, no); T([g0 - u * .19, g0 - u * .09, g0 + u * .05, g0 + u * .16], [.075, .165, .150, .045], [.032, .042, .042, .030], no, .006)
    edge = [g0 - u * .235, *[g0 + u * a + x * w for a, w in ((-.18, .095), (-.08, .163), (.05, .146), (.15, .055))]]; rim = edge + [p - 2 * x * ((p - g0) @ x) for p in edge[:0:-1]] + edge[:1]; T([p + no * .036 for p in rim], .0075, k=.003); c = g0 + u * .045 + no * .046; T([c + .050 * (u * math.cos(a) + x * math.sin(a)) for a in np.linspace(0, math.tau, 19)], .0055, k=.002); E(c + no * .004, (.041, .020, .041), .002, sub=True)
    T([g0 - u * .110 - x * .055 + no * .046, g0 - u * .110 + x * .055 + no * .046], .009, .012, no, .003); T([g0 + u * .10 + no * .020, g1 + no * .012], .026, .018, no, .004); [T([g0 + u * f + no * .032 - x * .019, g0 + u * f + no * .032 + x * .019], .0036, k=.002) for f in np.linspace(.19, .56, 9)]
    T([g1 - u * .01, g1 + u * .06, g1 + u * .105], [.024, .060, .052], .013, no, .004); [T([g1 + u * (.055 + .040 * math.cos(a)) + x * .045 * math.sin(a), g1 + u * (.055 + .080 * math.cos(a)) + x * .092 * math.sin(a)], [.005, .008], k=.002) for a in np.linspace(-1.3, 1.3, 6)]
    return F
def patina(v, f):
    """Dark metal, lighter where hands and rain wear it: on edges, knuckles and folds that stand out. The hollows get their shade in work.py."""
    n = np.zeros_like(v); t = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], t) for i in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); d = v[e[:, 1]] - v[e[:, 0]]; d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; a, c = np.zeros(len(v)), np.zeros(len(v))
    for i, s in ((0, -1), (1, 1)): np.add.at(a, e[:, i], s * (d * n[e[:, i]]).sum(1)); np.add.at(c, e[:, i], 1)
    a = np.clip(a / np.maximum(c, 1) * 3.2 + .17 + .10 * n[:, 2], 0, 1)[:, None]; return A(.105, .112, .115) * (1 - a) + A(.31, .325, .33) * a
HEAD = dict(singer=(.003, .032, 1.612, 14), guitarist=(.028, -.139, 1.123, 6))                                  # blown up while the triangles are thinned: the face keeps more of them
def light(k, v, f): king.TRIS = TRIS; *c, w = HEAD[k]; c = A(*c); v, f = king.thin(king.wide(np.asarray(v, float), w, c=c), f); return king.wide(np.asarray(v, float), 1 / w, c=c), f
def raw(F): v, q = F.mesh(); return v, np.vstack([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
def keep(r): FILE.parent.mkdir(exist_ok=True); np.savez(FILE, **{k + n: a for k, (v, f) in r.items() for n, a in (("v", v), ("f", f), ("t", patina(np.asarray(v, float), np.asarray(f))))})
WHO = dict(singer=singer, guitarist=guitarist)
def fado(m, iron=None, glass=None):
    """Dark grey metal, each on its small dark base, on the pavement before the first side arch."""
    from station_base import Mesh, X, box, ground
    if not FILE.exists() or FILE.stat().st_mtime < pathlib.Path(__file__).stat().st_mtime: old = king.TRIS; keep({k: light(k, *raw(f())) for k, f in WHO.items()}); king.TRIS = old
    d = np.load(FILE)
    for k, px, o, a, r in (('singer', 207, 1.75, .10, .30), ('guitarist', 172, 1.95, .35, .36)):
        y = X(px); z = ground(y) + .14; v = d[k + 'v']; c, s = math.cos(a), math.sin(a); x, w = v[:, 0], -v[:, 1]; box(m, o - r, o + r + (.24 if k == 'guitarist' else 0), y - r, y + r, z - .3, z + .004, 'room', .02, tint=(.035, .022, .020))
        if k == 'guitarist':                                                                                                             # wooden stool
            q = Mesh(); box(q, -.30, .10, -.21, .21, .34, .40, 'room', .012, tint=(.045, .026, .018)); [box(q, e, e + .05, g, g + .05, 0, .35, 'room', tint=(.040, .024, .017)) for e in (-.28, .03) for g in (-.19, .14)]; q.v = [(o + e * c - g * s, y + g * c + e * s, z + l) for e, g, l in q.v]; m.join(q)
        m.add(np.stack([o + w * c - x * s, y + x * c + w * s, z + v[:, 2]], 1).tolist(), d[k + 'f'].tolist(), 'room', True, d[k + 't'].tolist())
if __name__ == '__main__':
    if sys.argv[1] == 'raw': r = {k: raw(f()) for k, f in WHO.items()}; np.savez(RAW, **{k + n: a for k, q in r.items() for n, a in zip('vf', q)}); print({k: (len(q[1]), q[0].min(0).round(2), q[0].max(0).round(2)) for k, q in r.items()})
    else: d = np.load(RAW); keep({k: light(k, d[k + 'v'], d[k + 'f']) for k in WHO}); RAW.unlink(); print(FILE)
