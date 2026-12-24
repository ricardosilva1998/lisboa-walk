# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Standing stone figures at eye level, one shared body, everybody fully clothed, faces of nobody.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    $PY -W ignore parts/statues/standing.py [look] [names]    (0.7 GB, may run outside the queue)    -> cache/standing_<name>{,_far}.npz (v, f, n, col linear); look: pictures only
fruit, sheaf: robed women left and right of the portal of the pavilion in Parque Eduardo VII, 2.2 m (parque-30). jug: woman pouring from a jug, 1.75 m, for lake and ponds (parque-103, Belém).
raised, reader: bearded apostles for the niches of the chapel of Necessidades, 2.1 m (102, 122). mother: robed woman on a rock with a small child in a tunic, 1.9 m, for the fountain at Arte Antiga (1, 8). flowers: woman with flowers on a rock, 1.7 m, for Estrela's pond (413). mary: round relief for the arch there, 1.2 m across, origin = middle of its flat back.
shawl, fisher: woman in a big shawl, fisherman with hat and fish beside the museum door in Alcântara, 2.2 m (riverside-714).
Metres; origin = middle under the foot plate, front towards +x, +y to the viewer's right, z up."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, head, rid, stone
from sdf import Field, V, smooth
import arch_out as O
F = np.float32; B = .06      # B: foot plate
def woman_head(who, S, at, turn=0., tilt=0.):
    """Head and neck out of the monument's own clay, as a fine piece. at: where the chin's middle goes."""
    d = np.load(HERE / f'cache/clay_mon_{who}.npz'); v, t = d['v'].astype(float), O.tris(d['q']); top = v[:, 2].max(); m = v[v[:, 2] > top - .30].mean(0); f = Field(m + V(-.26, -.30, -.52), m + V(.26, .30, .36), .0048); f.solid(v, t, .002, .04); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    hx, hy = X - F(m[0]), Y - F(m[1]); r = np.where(Z < F(top - .445), np.hypot(hx, hy - F(.02)) - F(.088), np.sqrt(hx ** 2 + (hy * F(.9)) ** 2) - F(.215)); r = np.maximum(r, np.abs(hx) - F(.215) + np.clip((F(top - .20) - Z) * F(.9), 0, F(.092))); f.d = np.maximum(f.d, np.maximum(r, F(top - .60) - Z)).astype(F)      # neck only below the chin, no shoulders
    v, q = f.mesh(); v, t = O.main_pieces(v, O.tris(q), .002)[:2]; v = (v - V(m[0], m[1], top - .43)) * S; c, s = math.cos(tilt), math.sin(tilt); v = v @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]]); c, s = math.cos(turn), math.sin(turn); return v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1.]]) + V(*at), t
def robed(kind, vox=.0052):
    """Woman in a long gown with a mantle over one shoulder and round the hips; weight on her left leg, right knee forward."""
    f = Field((-.52, -.46, -.01), (.52, .40, 1.92 if kind.startswith('raised') else 1.62), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    cl = lambda n, a, q=0., b=.005: lambda X, Y, Z, U: -F(a) * rid(U[1] * n + U[0] * 3.5 + q + .5 * np.sin(U[0] * 9)) - F(b) * rid(U[1] * 5 + U[0] * 15 + q)
    deep = lambda X, Y, Z, U: -(F(.028) * rid(U[1] * 4.5 + .8 * np.sin(Z * 4)) + F(.007) * rid(U[1] * 11 + Z * 5)) * np.clip((F(B + .92) - Z) * 3, .15, 1)
    t([(.03, .0, B + .98), (.045, .0, B + .84), (.035, .0, B + .55), (.02, .01, B + .25), (.015, .015, B)], [.140, .190, .200, .215, .245], [.110, .145, .150, .165, .195], .02, 14, fold=deep)      # gown
    t([(-.05, -.06, B + .82), (-.085, -.165, B + .52), (-.08, -.12, B + .22), (-.08, -.13, B + .05)], [.085, .078, .070, .085], [.070, .062, .060, .080], .05, 12, fold=lambda X, Y, Z, U: -F(.014) * rid(U[1] * 2 + U[0] * 6) * np.clip(U[0] * 2, 0, 1))      # knee under the cloth
    for s, y in ((-1, -.225), (1, -.175)): t([(s * .085, y + .07, B + .030), (s * .092, y - .010, B + .022)], [.042, .034], [.034, .022], .012)      # shoes under the hem
    t([(.03, .0, B + .90), (.02, .005, B + 1.02), (.01, -.005, B + 1.14), (.0, -.005, B + 1.24), (0, .01, B + 1.33), (0, .015, B + 1.40)], [.158, .132, .148, .160, .125, .062], [.122, .105, .118, .118, .086, .062], .03, 14, fold=lambda X, Y, Z, U: -F(.010) * rid(X * 30 + 1.2 * np.sin(Z * 9)) * (Y < .06) - F(.005) * rid(X * 55 + Z * 8))      # bodice in upright pleats
    t([(-.128, .0, B + 1.03), (-.02, -.118, B + 1.02), (.135, -.02, B + 1.03), (.02, .115, B + 1.03), (-.128, .0, B + 1.03)], [.017] * 5, [.011] * 5, .006)      # girdle
    cape = lambda X, Y, Z, U: -F(.013) * rid(np.sqrt(X ** 2 * 1.1 + (Z - F(B + 1.42)) ** 2) * 42 + .9 * np.sin(X * 9)); e((0, -.005, B + 1.29), (.182, .128, .110), .02, disp=cape)      # folded collar cloth over shoulders and breast
    # mantle: from the left shoulder down the back, round the hips to the front
    t([(.10, .07, B + 1.36), (.12, .12, B + 1.15), (.08, .13, B + .85), (.05, .13, B + .5), (.03, .13, B + .12)], [.09, .16, .20, .21, .22], [.05, .06, .07, .08, .09], .03, 14, up=V(0, 1, 0), fold=cl(3, .022))
    t([(.22, .04, B + .98), (.12, -.13, B + .93), (-.05, -.185, B + .84), (-.20, -.10, B + .76), (-.24, .04, B + .74)], [.055, .085, .100, .095, .07], [.034, .046, .050, .046, .04], .025, 14, fold=cl(2, .024, 1.))
    t([(.13, -.13, B + .95), (.03, -.205, B + .72), (-.04, -.225, B + .50), (-.10, -.215, B + .32)], [.085, .135, .140, .115], [.034, .040, .036, .030], .03, 14, up=V(0, -1, 0), fold=lambda X, Y, Z, U: -F(.026) * rid(U[1] * 3 + X * 14 + 1.) - F(.006) * rid(X * 60 + Z * 9))
    slv = lambda X, Y, Z, U: -F(.017) * rid(U[0] * 13 + U[1] * 1.0 + 1.1 * np.sin(U[1])) - F(.007) * rid(U[1] * 3 + U[0] * 6)
    def arm(s, P, up=None):      # wide sleeve to the elbow, bare forearm, hand as a closed mitt with fingers
        A, E, H = (V(*p) for p in P); t([tuple(A), tuple((A + E) / 2 + V(s * .018, 0, 0)), tuple(E), tuple(E + (H - E) * .18)], [.062, .072, .076, .066], [.062, .072, .074, .064], .02, 14, fold=slv); t([tuple(E), tuple(E + (H - E) * .45), tuple(H)], [.046, .043, .029], k=.008); d = (H - E) / np.linalg.norm(H - E); u = up if up is not None else V(0, 0, 1); n = np.cross(d, u); n /= np.linalg.norm(n); c = H + d * .045; t([tuple(H), tuple(c)], [.030, .038], [.022, .020], .012, up=n)
        for q in range(4): r = c + u * (.026 - .017 * q); t([tuple(r), tuple(r + d * .034 - s * n * .004), tuple(r + d * .052 - s * n * .022)], [.0105, .0100, .0080], k=.004)
        t([tuple(H + u * .022 + d * .012), tuple(H + u * .046 + d * .040)], [.012, .009], k=.006)
    t([(0, .025, B + 1.36), (0, .012, B + 1.46), (0, .006, B + 1.545)], [.062, .053, .050], [.060, .055, .054], .02)      # neck, up into the head
    if kind == 'fruit':
        arm(-1, ((-.142, .01, B + 1.30), (-.245, .02, B + 1.05), (-.215, -.20, B + 1.02))); arm(1, ((.142, .01, B + 1.30), (.265, .03, B + 1.04), (.225, -.17, B + .92)))
        t([(-.27, -.12, B + .97), (-.20, -.24, B + .98), (-.10, -.22, B + 1.0)], [.07, .10, .06], [.045, .06, .04], .02, 14, up=V(0, 0, 1), fold=cl(2, .016)); g = np.random.default_rng(2)
        for i in range(17): e((-.19 + g.uniform(-.075, .075), -.215 + g.uniform(-.05, .05), B + 1.055 + g.uniform(-.02, .045)), (.029,) * 3, .003)      # fruit in the gathered cloth
        t([(.225, -.20, B + .90), (.205, -.21, B + .70), (.19, -.19, B + .45)], [.035, .06, .02], [.02, .03, .012], .015, 12, fold=cl(2, .012))
    if kind == 'sheaf':
        arm(-1, ((-.142, .01, B + 1.30), (-.255, .03, B + 1.05), (-.165, -.20, B + .96))); arm(1, ((.142, .01, B + 1.30), (.26, .0, B + 1.06), (.215, -.21, B + 1.10)))
        t([(.165, -.17, B + .86), (.215, -.215, B + 1.10), (.265, -.19, B + 1.34)], [.030, .038, .070], k=.01, n=14, fold=lambda X, Y, Z, U: -F(.007) * rid(U[1] * 6)); g = np.random.default_rng(4)
        for i in range(22): a, r = g.uniform(0, 6.28), .075 * math.sqrt(g.uniform(0, 1)); p = V(.268 + r * math.cos(a), -.19 + r * math.sin(a), B + 1.34); q = p + V((p[0] - .262) * .7, (p[1] + .19) * .7, .10 + .05 * g.uniform(0, 1)); t([tuple(p - V(0, 0, .04)), tuple((p + q) / 2), tuple(q)], [.010, .018, .005], k=.003)      # ears of corn
        t([(.17, -.21, B + 1.09), (.215, -.262, B + 1.10), (.262, -.215, B + 1.11)], [.018] * 3, [.012] * 3, .004)
    if kind == 'jug':
        arm(-1, ((-.142, .01, B + 1.30), (-.245, -.06, B + 1.08), (-.12, -.27, B + 1.03))); arm(1, ((.142, .01, B + 1.30), (.245, -.06, B + 1.07), (.10, -.27, B + .90)))
        t([(.13, -.31, B + 1.02), (.06, -.32, B + 1.01), (-.04, -.33, B + .985), (-.115, -.335, B + .965), (-.165, -.34, B + .955)], [.040, .078, .088, .046, .058], k=.006, n=14); t([(-.165, -.34, B + .955), (-.21, -.34, B + .945)], [.036, .044], k=.003, sub=True); t([(-.13, -.335, B + 1.01), (-.06, -.33, B + 1.12), (.04, -.32, B + 1.09)], [.013] * 3, k=.006)
    def book(c, w=.078, h=.108):      # closed book, spine outwards, leaning a little
        x, y, z = X - F(c[0]), Y - F(c[1]) + (Z - F(c[2])) * F(.15), Z - F(c[2]); f.d = np.minimum(f.d, np.maximum(np.maximum(np.abs(x) - F(w), np.abs(z) - F(h)), np.abs(y) - F(.026) + F(.007) * ((np.abs(z) < F(h - .007)) & (x < F(w - .010)) & (np.abs(y) < .017)))).astype(F)
    if kind.startswith('raised'):      # apostle, right hand up, cloth gathered in his left
        arm(-1, ((-.150, .01, B + 1.31), (-.300, -.06, B + 1.36), (-.300, -.14, B + 1.62))); arm(1, ((.142, .01, B + 1.30), (.250, .02, B + 1.06), (.120, -.21, B + 1.05)))
        t([(-.235, -.02, B + 1.34), (-.300, .0, B + 1.18), (-.275, .02, B + .95), (-.22, .03, B + .74)], [.075, .080, .070, .03], [.045, .050, .045, .02], .03, 14, up=V(0, -1, 0), fold=cl(2.5, .024)); t([(.12, -.235, B + 1.08), (.15, -.245, B + .92), (.17, -.225, B + .70)], [.055, .075, .045], [.032, .036, .022], .02, 14, fold=cl(2, .018))
    if kind == 'reader':      # apostle with an open mantle, a book on his arm, right hand on his breast
        arm(-1, ((-.142, .01, B + 1.30), (-.265, .0, B + 1.08), (-.075, -.185, B + 1.16))); arm(1, ((.142, .01, B + 1.30), (.265, .0, B + 1.06), (.170, -.215, B + 1.02))); book((.145, -.250, B + 1.11)); t([(.25, -.06, B + 1.02), (.27, -.08, B + .82), (.25, -.06, B + .55)], [.055, .085, .04], [.03, .04, .02], .025, 14, fold=cl(2, .020))
    if kind.startswith('mother'):      # hands gathered at her waist; the small child is added in build()
        arm(-1, ((-.142, .01, B + 1.30), (-.250, .02, B + 1.07), (-.060, -.185, B + 1.00))); arm(1, ((.142, .01, B + 1.30), (.250, .0, B + 1.07), (.110, -.195, B + 1.06)))
    if kind == 'flowers':     # left arm presses flowers to her breast, right arm a little behind her
        arm(1, ((.142, .01, B + 1.30), (.245, -.03, B + 1.08), (.075, -.200, B + 1.13))); arm(-1, ((-.142, .01, B + 1.30), (-.235, .09, B + 1.08), (-.285, .06, B + .86))); g = np.random.default_rng(6)
        for i in range(26): c = V(.115 + g.uniform(-.085, .085), -.205 + g.uniform(-.045, .02), B + 1.25 + g.uniform(-.09, .11)); a = g.uniform(0, 6.28); e(tuple(c), (.030, .026, .030), .004, disp=lambda X, Y, Z, U, c=c, a=a: -F(.007) * rid(np.arctan2(Z - F(c[2]), X - F(c[0])) * 2.5 + a))
        t([(.09, -.21, B + 1.14), (.02, -.215, B + .98)], [.030, .018], [.022, .014], .008)
    if kind in ('mother', 'flowers'):      # rock instead of a plate
        e((0, 0, -.005), (.44, .36, .105), .02, disp=lambda X, Y, Z, U: -F(.022) * rid(X * 13 + 1.6 * np.sin(Y * 11)) - F(.018) * rid(Y * 15 + Z * 12))
    e((0, 0, B * .5 - .02), (.36, .30, .07), .012); f.d = np.maximum(f.d, np.where(Z < B * .2, np.maximum(np.abs(X) - F(.45), np.abs(Y) - F(.40)), f.d)).astype(F); f.d = np.maximum(f.d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def shawled(kind, vox=.0052):
    """Fishwife: big shawl over the head and round the body, hands folded before her, long skirt."""
    f = Field((-.46, -.42, -.01), (.46, .38, 1.84), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    t([(0, .02, B + .80), (0, .02, B + .50), (0, .02, B + .22), (0, .02, B + .05)], [.205, .215, .222, .235], [.155, .165, .172, .182], .02, 14, fold=lambda X, Y, Z, U: -F(.024) * rid(U[1] * 6 + .6 * np.sin(Z * 5)))
    for s in (-1, 1): t([(s * .085, -.10, B + .032), (s * .092, -.205, B + .022)], [.044, .036], [.036, .022], .012)
    fall = lambda X, Y, Z, U: -(F(.022) * rid(X * 11 * np.sign(Y + .5) + Z * 5 + 1.2 * np.sin(Z * 6)) + F(.007) * rid(X * 26 - Z * 13)) * np.clip((F(B + 1.52) - Z) * 4, .1, 1)
    t([(0, .02, B + 1.70), (0, .02, B + 1.60), (0, .025, B + 1.47), (0, .02, B + 1.34), (0, .02, B + 1.12), (0, .02, B + .88), (0, .025, B + .62), (0, .03, B + .50)], [.075, .128, .140, .225, .272, .285, .262, .245], [.090, .140, .132, .160, .190, .200, .190, .180], .02, 16, fold=fall); e((0, .03, B + 1.60), (.128, .150, .135), .03)
    e((0, -.12, B + 1.555), (.082, .115, .118), .02, True)      # opening for the face
    t([(.285, .02, B + .60), (.16, -.165, B + .60), (.0, -.205, B + .54), (-.16, -.165, B + .60), (-.285, .02, B + .62)], [.030] * 5, [.016] * 5, .02, 12)      # hem in front
    for s in (-1, 1): t([(s * .075, -.10, B + 1.66), (s * .105, -.115, B + 1.52), (s * .085, -.145, B + 1.38), (s * .02, -.195, B + 1.22)], [.024, .028, .036, .030], [.016, .020, .026, .022], .015, 12, fold=lambda X, Y, Z, U: -F(.006) * rid(U[1] * 3))      # rolled edge round face and breast
    t([(0, .025, B + 1.36), (0, .012, B + 1.46), (0, .006, B + 1.545)], [.062, .053, .050], [.060, .055, .054], .02)      # neck, up into the head
    slope = lambda s: lambda X, Y, Z, U: -F(.018) * rid(U[1] * 2 + U[0] * 5 + s)
    for s in (-1, 1): t([(s * .235, -.02, B + 1.20), (s * .262, -.09, B + 1.03), (s * .16, -.20, B + .98), (s * .06, -.245, B + 1.0)], [.10, .105, .085, .058], [.09, .095, .070, .048], .035, 14, fold=slope(s))
    t([(-.20, -.10, B + 1.36), (-.02, -.205, B + 1.16), (.15, -.21, B + .84), (.21, -.12, B + .58)], [.06, .10, .11, .06], [.03, .036, .036, .028], .035, 14, fold=slope(2)); e((0, -.262, B + 1.0), (.062, .034, .040), .012)
    for q in range(4): t([(-.040 + .004 * q, -.290, B + 1.026 - .017 * q), (.0, -.302, B + 1.022 - .017 * q), (.040, -.288, B + 1.018 - .017 * q)], [.0100, .0105, .0085], k=.003)
    e((0, 0, B * .5 - .02), (.36, .30, .07), .012); f.d = np.maximum(f.d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def fisherman(kind, vox=.0050):
    """Fisherman: buttoned shirt with collar, long trousers, straw hat in his right hand, a big fish held by the gills in his left."""
    f = Field((-.50, -.40, -.01), (.50, .36, 1.62), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
    leg = lambda q: lambda X, Y, Z, U: -F(.012) * rid(U[1] * 2 + U[0] * 11 + q) - F(.010) * rid(U[0] * 24 + 1.2 * np.sin(U[1])) * np.clip((U[0] - .72) * 5, 0, 1)
    for s, y in ((-1, -.03), (1, .02)):
        t([(s * .080, .0, B + .88), (s * .098, y, B + .66), (s * .104, y - .01, B + .46), (s * .108, y + .02, B + .24), (s * .112, y + .025, B + .06)], [.112, .098, .082, .080, .086], [.118, .102, .088, .086, .094], .03, 12, fold=leg(s)); t([(s * .114, y + .05, B + .035), (s * .122, y - .06, B + .034), (s * .130, y - .15, B + .024)], [.046, .050, .038], [.038, .036, .022], .008)
    t([(0, .0, B + .76), (0, .0, B + .88), (0, .0, B + 1.02), (0, -.005, B + 1.18), (0, .0, B + 1.32), (0, .012, B + 1.40)], [.196, .188, .176, .192, .172, .085], [.142, .136, .126, .134, .108, .076], .02, 14, fold=lambda X, Y, Z, U: -F(.010) * rid(X * 24 + 1.3 * np.sin(Z * 7) + Z * 2) * smooth(B + 1.10, B + .85, Z) - F(.008) * np.exp(-(X / F(.016)) ** 2) * (Y < 0) - F(.009) * rid(np.abs(X) * 26 + Z * 22) * np.clip(np.abs(X) * 9 - .6, 0, 1))      # loose shirt over the trousers
    for z in (.86, .97, 1.08, 1.19, 1.29): y = -.130 if z > 1.0 else -.136; e((0, y - (.006 if z < 1.25 else -.020), B + z), (.011, .010, .011), .002)
    for s in (-1, 1): t([(s * .004, -.098, B + 1.345), (s * .060, -.092, B + 1.375), (s * .088, -.020, B + 1.42), (s * .060, .062, B + 1.44)], [.032, .036, .030, .030], [.012, .013, .014, .014], .006, 10)      # collar
    slv = lambda X, Y, Z, U: -F(.013) * rid(U[0] * 20 + 1.5 * np.sin(U[1])) - F(.005) * rid(U[1] * 3)
    for s, H in ((-1, (-.262, -.09, B + .80)), (1, (.262, -.09, B + .82))):
        t([(s * .165, .012, B + 1.315), (s * .222, .020, B + 1.19), (s * .262, .025, B + 1.06), (s * .268, -.03, B + .95)], [.076, .078, .070, .064], [.078, .078, .070, .062], .02, 14, fold=slv); t([(s * .268, -.02, B + .97), (s * .266, -.06, B + .89), H], [.044, .040, .030], k=.008); e((H[0], H[1] - .015, H[2] - .035), (.028, .040, .045), .010)
        for q in range(4): t([(H[0] + s * .020, H[1] - .040 + .018 * q, H[2] - .055), (H[0] + s * .006, H[1] - .042 + .018 * q, H[2] - .088), (H[0] - s * .016, H[1] - .036 + .018 * q, H[2] - .078)], [.0110, .0105, .0085], k=.004)
    e((-.262, -.135, B + .70), (.168, .017, .200), .004, disp=lambda X, Y, Z, U: -F(.0025) * rid(np.hypot(X + F(.262), Z - F(B + .70)) * 110)); e((-.262, -.165, B + .70), (.088, .062, .102), .014); t([(-.262 + .092 * math.cos(q), -.160, B + .70 + .106 * math.sin(q)) for q in np.linspace(0, 6.284, 13)], [.010] * 13, k=.003, n=3)      # straw hat held by its brim, crown outwards, ribbon
    t([(.262, -.11, B + .76), (.268, -.13, B + .64), (.270, -.135, B + .46), (.262, -.12, B + .28), (.250, -.10, B + .15)], [.030, .062, .072, .045, .018], [.036, .092, .110, .064, .024], .008, 14, up=V(1, 0, 0), fold=lambda X, Y, Z, U: -F(.004) * rid(U[0] * 40 + U[1] * 4) * rid(U[0] * 40 - U[1] * 4)); t([(.250, -.10, B + .17), (.244, -.10, B + .07)], [.012, .012], [.035, .085], .010, 6, up=V(1, 0, 0)); e((.302, -.17, B + .66), (.012, .014, .014), .002)      # fish, tail down
    e((0, 0, B * .5 - .02), (.37, .29, .07), .012); f.d = np.maximum(f.d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def mary(kind, vox=.0040):
    """Round relief: Mary to the waist, veil and cloak, before a flat round ground in a moulded ring. 1.2 m across; the back is flat at y 0."""
    f = Field((-.64, -.30, -.64), (.64, .02, .64), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; R = np.hypot(X, Z)
    e((0, -.02, -.34), (.40, .150, .36), .02, disp=lambda X, Y, Z, U: -F(.020) * rid(X * 15 + 1.4 * np.sin(Z * 9)) - F(.006) * rid(X * 34 + Z * 11)); e((0, -.03, -.10), (.235, .125, .17), .05, disp=lambda X, Y, Z, U: -F(.012) * rid(np.sqrt(X ** 2 + (Z - F(.10)) ** 2) * 36))
    for s in (-1, 1): t([(s * .045, -.03, .365), (s * .135, -.05, .28), (s * .150, -.06, .14), (s * .20, -.06, .0), (s * .30, -.05, -.16)], [.055, .050, .050, .075, .085], [.045, .040, .038, .045, .045], .025, 14, fold=lambda X, Y, Z, U: -F(.011) * rid(U[1] * 2.5 + U[0] * 4))      # veil down to the shoulders
    e((0, -.03, .27), (.140, .080, .135), .03)
    t([(.24, -.06, -.10), (.27, -.13, -.28), (.10, -.185, -.33), (-.05, -.175, -.28)], [.085, .090, .070, .045], [.06, .065, .055, .035], .03, 14, fold=lambda X, Y, Z, U: -F(.014) * rid(U[0] * 14 + 1.4 * np.sin(U[1])))      # her arm under the child
    e((.105, -.165, -.215), (.105, .085, .150), .02, disp=lambda X, Y, Z, U: -F(.013) * rid((X - F(.105)) * 26 + Z * 17) - F(.005) * rid(X * 60 - Z * 21)); t([(.015, -.185, -.09), (.105, -.240, -.115), (.195, -.180, -.085)], [.022, .026, .022], [.014, .016, .014], .012, 12)      # the child is wrapped in a cloth from the breast down
    t([(-.24, -.06, -.10), (-.265, -.13, -.27), (-.16, -.20, -.235), (-.075, -.225, -.195)], [.080, .080, .060, .046], [.06, .065, .05, .038], .03, 14, fold=lambda X, Y, Z, U: -F(.014) * rid(U[0] * 12 + 1.4 * np.sin(U[1]))); e((-.030, -.240, -.180), (.042, .018, .030), .010)
    for q in range(4): t([(-.005, -.252, -.158 - .017 * q), (.040, -.262, -.155 - .018 * q), (.068, -.255, -.158 - .018 * q)], [.0095, .0092, .0075], k=.003)      # hand flat on the cloth
    f.d = np.maximum(f.d, R - F(.535)).astype(F); f.d = np.minimum(f.d, np.maximum(R - F(.56), np.abs(Y + F(.012)) - F(.014))).astype(F); f.d = np.minimum(f.d, np.minimum(np.hypot(R - F(.565), Y + F(.035)) - F(.036), np.hypot(R - F(.515), Y + F(.028)) - F(.014))).astype(F); f.d = np.maximum(f.d, Y).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def mary_all(look):
    hd = woman_head('temperance', .60, (0, -.105, .175), -.18, .12); d = np.load(HERE / 'cache/child.npz'); v = d['v'].astype(float) * .48; v = v - V(v[:, 0].mean(), v[:, 1].mean(), 0); c, q = math.cos(.35), math.sin(.35); kid = v @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]]) + V(.105, -.165, -.42); keep = d['f'].astype(int)
    finish('standing_mary', [(*mary('mary'), 6000, 420), (*hd, 2200, 120), (kid, keep, 2200, 160)], look, 1., stone, ((V(.3, -5, -1.5), V(0, 0, 0), 1.75), (V(-3, -3, .3), V(0, 0, 0), 1.5), (V(0, -5, .0), V(.03, -.1, .1), .75)))
MADE = dict(fruit=('robed', 2.2, 'temperance', .26, .05), sheaf=('robed', 2.2, 'justice', -.22, .05), jug=('robed', 1.75, 'temperance', -.30, .16), shawl=('shawled', 2.2, 'temperance', .12, .06), raised=('robed', 2.1, 'man', -.25, .08), reader=('robed', 2.1, 'man', .22, .05), mother=('robed', 1.9, 'temperance', .35, .06), raised_f=('robed', 1.8, 'temperance', -.30, -.05), mother_f=('robed', 1.8, 'justice', .30, -.12), flowers=('robed', 1.7, 'temperance', .30, .22), fisher=('fisherman', 2.2, '', -.06, 0.))
def build(name, look):
    how, high, who, turn, tilt = MADE[name]; body = globals()[how](name); hd = head('long', .55, False, True, turn, (0, -.034, B + 1.600)) if who == 'man' else head('', .53, False, 'combed', turn, (0, -.030, B + 1.555)) if not who else woman_head(who, .60, (0, -.012, B + 1.475), turn, tilt); s = high / hd[0][:, 2].max(); more = []
    if name == 'mother':      # the small child holds on to her skirt; ours always wears a full tunic
        d = np.load(HERE / 'cache/child.npz'); v = d['v'].astype(float) * .62; v = v - V(v[:, 0].mean(), v[:, 1].mean(), 0); c, q = math.cos(-.5), math.sin(-.5); more = [(v @ np.array([[c, q, 0], [-q, c, 0], [0, 0, 1.]]) + V(-.335, -.06, .055), d['f'].astype(int), 3000, 220)]
    finish('standing_' + name, [(*body, 9000, 560), (*hd, 3500, 160), *more], look, s, stone, ((V(.8, -8, -.2), V(0, 0, high / 2), high * 1.12), (V(-7, -4, .6), V(0, 0, high / 2), high * 1.12), (V(3, 7, .6), V(0, 0, high / 2), high * 1.12), (V(-.5, -5, high * .75), V(0, 0, high * .80), high * .5)))
if __name__ == '__main__':
    look = 'look' in sys.argv
    for n in [a for a in sys.argv[1:] if a in MADE or a == 'mary'] or [*MADE, 'mary']: mary_all(look) if n == 'mary' else build(n, look)
