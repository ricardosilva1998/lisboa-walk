# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The back half of the east row, from the prow backwards: João de Barros (quill, the sheet of the Décadas), Estêvão da Gama (armour, a broad sword before him), Bartolomeu Dias (cloak, steadies the pillar),
Diogo Cão (seen from behind, raises the stone pillar with the arms of Portugal and a cross = the padrão, made in his function), António de Abreu (behind, only head and shoulders),
Afonso de Albuquerque (long beard, hands on a sword), Francisco Xavier (kneels, prays, looks up), Cristóvão da Gama (kneels behind him, sword at the hip).
One function per figure, called by sculpt.py. MARKS = pixels on photo 1 (1801 wide, the solved camera). On this side the prow-side arm and leg are the RIGHT ones and the camera is in the east."""
from sculpt import *
from hair import bob
from fig_west_back import HEAD, seat, pray, grip, band, crop, robe, drape, mantle, shoe, fill
MARKS = dict(
    barros=dict(head=(731, 1394), handR=(716, 1459), handL=(754, 1514), sheet=(750, 1612)),
    estevao=dict(head=(846, 1431), hands=(834, 1519), pommel=(840, 1459), tip=(831, 1639)),
    dias=dict(head=(885, 1463), handL=(943, 1544), kneeR=(880, 1600)),
    cao=dict(head=(969, 1508), handR=(976, 1477), handL=(990, 1472), top=(923, 1371), block=(934, 1424), shaft=(940, 1525), ankleL=(1050, 1735)),
    abreu=dict(head=(1065, 1517)),
    albuquerque=dict(head=(1131, 1528), handR=(1119, 1621), handL=(1083, 1625), tip=(1123, 1712)),
    xavier=dict(head=(1156, 1598), hands=(1182, 1657)),
    cristovao=dict(head=(1211, 1573), handL=(1247, 1690)))
# Read off photo 1 (pixels, 1801 wide; one pixel = 2.6 cm) for the carving helpers: FOLDS = main valley lines, PANELS = outlines of cloth panels and flat things. First notes, to be made denser beside the photo before carving.
FOLDS = dict(
    barros=[[(752, 1420), (770, 1440), (775, 1480)], [(700, 1440), (712, 1470)], [(760, 1425), (790, 1445), (800, 1480)], [(735, 1525), (738, 1600)], [(765, 1525), (768, 1605)], [(720, 1500), (700, 1540)]],
    estevao=[[(800, 1470), (838, 1470)], [(802, 1500), (830, 1500)], [(815, 1520), (812, 1620)], [(846, 1520), (848, 1625)], [(790, 1560), (775, 1600)], [(808, 1440), (800, 1500)]],
    dias=[[(862, 1500), (858, 1560), (866, 1620)], [(876, 1500), (880, 1560)], [(895, 1495), (912, 1530), (935, 1545)], [(900, 1540), (905, 1600)], [(915, 1550), (925, 1620)], [(870, 1490), (905, 1492)]],
    cao=[[(965, 1585), (1017, 1585)], [(968, 1600), (960, 1700)], [(1000, 1600), (1010, 1690)], [(985, 1535), (990, 1580)], [(1004, 1529), (1024, 1487)], [(940, 1640), (975, 1650), (975, 1720)], [(1020, 1600), (1040, 1680)]],
    abreu=[[(1055, 1540), (1060, 1600)], [(1075, 1545), (1078, 1600)]],
    albuquerque=[[(1118, 1545), (1112, 1590)], [(1126, 1545), (1124, 1600)], [(1070, 1580), (1085, 1610)], [(1100, 1560), (1075, 1575)], [(1095, 1640), (1100, 1700)], [(1058, 1672), (1085, 1680)], [(1135, 1560), (1150, 1590)]],
    xavier=[[(1150, 1640), (1140, 1700), (1120, 1730)], [(1195, 1650), (1210, 1700)], [(1165, 1680), (1150, 1740)], [(1185, 1690), (1180, 1750)], [(1110, 1725), (1160, 1760)], [(1168, 1625), (1180, 1640)]],
    cristovao=[[(1225, 1600), (1245, 1612)], [(1228, 1610), (1238, 1640)], [(1250, 1700), (1262, 1740)]])
PANELS = dict(
    barros=dict(sheet=[(722, 1518), (770, 1512), (772, 1610), (735, 1618), (725, 1560)], sleeve=[(752, 1420), (790, 1432), (800, 1480), (772, 1495), (755, 1470)]),
    estevao=dict(blade=[(822, 1525), (848, 1525), (846, 1625), (831, 1640), (822, 1622)], breast=[(800, 1450), (838, 1455), (836, 1500), (802, 1500)]),
    dias=dict(cloak=[(858, 1492), (905, 1490), (935, 1545), (925, 1620), (866, 1625), (858, 1560)]),
    cao=dict(tabard=[(965, 1590), (1017, 1590), (1040, 1680), (1010, 1700), (960, 1700)], block=[(911, 1394), (958, 1394), (958, 1450), (911, 1450)], back=[(962, 1525), (1004, 1522), (1017, 1585), (965, 1585)]),
    abreu={},
    albuquerque=dict(sleeve=[(1062, 1575), (1100, 1560), (1105, 1610), (1075, 1625)], beard=[(1118, 1540), (1132, 1545), (1126, 1600), (1114, 1590)], skirt=[(1058, 1672), (1110, 1650), (1118, 1712), (1070, 1730)]),
    xavier=dict(cloak=[(1150, 1630), (1195, 1640), (1215, 1700), (1200, 1760), (1110, 1762), (1116, 1723)], sleeve=[(1185, 1650), (1212, 1660), (1210, 1700), (1188, 1690)]),
    cristovao=dict(mail_sleeve=[(1222, 1600), (1248, 1610), (1242, 1640), (1226, 1632)]))

def P(G, px, du=0.): return G.see(px, G.spot['head'][0] + du)      # the point of a pixel, du metres nearer the camera (east, positive) than the head
def plant(G, p, inside=.6, lift=.09):
    """A foot put flat on the ramp and inside its edge."""
    w = G.world(p); w[0] = min(w[0], float(edge(min(w[1], 0))) - inside); q = G.local(w); return A(q[0], q[1], G.ground(q[0], q[1]) + lift)
def back(G, hip, x=.10, y=.08): q = plant(G, hip + A(x, y, 0)); return q, (x, -1, .1), (2 * x, -1, -.1)      # the left leg, which stands behind
def step(G, M, hip, fwd=.30):
    """The right leg, which steps up the ramp: the knee on its pixel when the photo shows it, the sole flat on the ramp under it."""
    h = hip + A(-.092, 0, 0); up = G.way((0, -1, 0)); kn = G.reach(M['kneeR'], h, .404) if 'kneeR' in M else h + up * fwd + A(0, -.12, -.36); an = plant(G, kn + up * .04); return an, kn - (h + an) / 2
def stepper(G, M, turn, S, arms, reach=(), fwd=.30):
    """A standing man with the right foot up the ramp: hip seated from the head pixel, both soles on the ramp. arms(hip) -> the two arms."""
    G.size(4.25, turn); hip = seat(G, M, S); an, pole = step(G, M, hip, fwd); G.body(hip, S, arms(hip), {-1: (an, pole, G.way((0, -1, .46))), 1: back(G, hip)}, reach=reach); return hip
def marks(G, M, **j):
    G.mark('head', M['head'], G.H(HEAD))
    for n, p in j.items(): G.mark(n, M[n], p)
def sheet(G, top, low, hw=.15, th=.016):
    """A written sheet hanging from a hand to the ramp, rolled at both ends, its face to the camera."""
    cam = G.way((1, 0, 0)); x = unit(np.cross(UP, cam)); G.T([top, (top + low) / 2 + cam * .03, low], hw, th, cam, k=.006); [G.T([e - x * hw, e + x * hw], .032, k=.006) for e in (top, low)]

# begin barros
# tools for the three men behind Afonso de Sousa (barros, estevao, dias): the body gives head and neck only, all else is modelled; points are S(x, y, u) = pixel of photo 1 and metres from the axis
def shop(G):
    """S and Ps = points, gr = a point on the ramp, mid; E = to the walker, F = to the prow; keep = where the light mesh stays dense; B = hard-edged small things; skin, tub = cloth and sleeves (see tailor)."""
    from types import SimpleNamespace as Sp
    from fig_east_front import Bits, tailor
    keep = []; S, skin, tub = tailor(G, keep); E, F = G.way((1, 0, 0)), G.way((0, -1, 0)); Ps = lambda *q: [S(*p) for p in q]; hd = lambda *q: [G.H(p) for p in q]; mid = lambda a, b, f=.5: a + (b - a) * f; gr = lambda x, y, u, d=.0: (lambda p: A(p[0], p[1], G.ground(*p[:2]) + d))(S(x, y, u))
    def fall(P, th=.026, n=(8, 5), soft=0):      # cloth in flat planes: hard folds along the columns of P (points as for skin), soft from row to row; soft = how often the edges are rounded a little
        from fig_east_front import board
        P = np.array([[S(*q) for q in r] for r in P]); P = np.stack([spline(P[:, j], n[0]) for j in range(P.shape[1])], 1); x = np.linspace(0, P.shape[1] - 1, (P.shape[1] - 1) * n[1] + 1); i = np.minimum(x.astype(int), P.shape[1] - 2); f = (x - i)[None, :, None]; Q = P[:, i] * (1 - f) + P[:, i + 1] * f
        for _ in range(soft): Q[:, 1:-1] = Q[:, 1:-1] * .5 + (Q[:, :-2] + Q[:, 2:]) * .25
        board(G, Q, th, .0015); keep.extend([Q[-1], *[Q[:, k * n[1]] for k in range(1, P.shape[1] - 1)]]); return Q
    return Sp(fall=fall, S=S, Ps=Ps, hd=hd, skin=skin, tub=tub, mid=mid, gr=gr, E=E, F=F, keep=keep, B=Bits())
def bust(G, px, u, ch, hd_, up, fc, balls, reach, grow=1.06, bend=.15):
    """Head and neck: the middle of the head on its pixel, u metres from the axis; ch = way of the chest, hd_, up = way of the face and of the crown. The body's own trunk and limbs are cut away."""
    from fig_east_front import STONE
    F = G.way((0, -1, 0)); sd = unit(np.cross(UP, ch)); D = ((ch, UP), (ch, UP), (ch, UP), (unit(ch * .5 + hd_), unit(UP + F * bend)), (hd_, unit(up))); b_, W_ = person('male', 1., (0, 0, 1), *D, {}, {}, fc, (), grow)[1:]; hip = A(0, 0, 1) + G.see(px, u) - W_(b_.to('head', b_.eye + A(*HEAD)))
    G.body(hip, D, {s: arm(hip + sd * .24 * s + UP * .05 - ch * .02, tuple(-ch), (0, 0, -1), tuple(-sd * s)) for s in (1, -1)}, {s: (hip + sd * .10 * s - UP * .78, tuple(ch), tuple(ch)) for s in (1, -1)}, grow=grow, fat=STONE, pad=.06, face=fc, reach=reach, balls=balls); G.fine.pop(0); G.skin.pop(1); J = G.J; m = lambda a, b, f: a + (b - a) * f
    for t in 'LR': G.T([J('upper' + t), J('fore' + t), J('hand' + t), G.tip(t)], .085, k=.002, sub=True); G.T([J('thigh' + t), J('shin' + t), J('foot' + t), G.toe(t)], .11, k=.002, sub=True); G.E(J('upper' + t), .125, .004, sub=True)
    G.T([m(J('neck'), J('chest'), .55), J('spine'), J('pelvis'), J('pelvis') - UP * .15], [.20, .24, .26, .26], [.20, .20, .22, .22], ch, k=.002, sub=True)
    N = J('neck'); [G.T([N + sd * s * .13 - UP * .02, N + sd * s * .32 - UP * .06], .085, k=.004, sub=True) for s in (1, -1)]; return N, sd
def visage(G, W, brow=1., smile=0.):
    """Lids, a drawn brow, cheekbones, a closed firm mouth with a crease beside it."""
    hd, keep = W.hd, W.keep; eyes(G); [G.E(G.Q('head', e + A(0, .002, 0)), (.017, .0165, .0105), .005, G.Rh) for e in G.b.eyec]
    for s in (1, -1):
        G.T(hd((s * .006, -.0165, .0085), (s * .024, -.0185, .0165), (s * .043, -.005, .013)), np.array([.0070, .0092, .0060]) * brow, k=.004); G.T(hd((s * .030, -.004, -.020), (s * .048, .010, -.016), (s * .062, .030, -.006)), [.005, .008, .005], k=.012); G.T(hd((s * .018, -.018, -.040), (s * .029, -.012, -.056), (s * .034, -.006, -.074)), [.0018, .0034, .0018], k=.004, sub=True)
    mo = unit(G.H((0, 1, 0)) - G.H((0, 0, 0))); lip = lambda z, xs, o=0.: np.array([(lambda p: p + mo * (G.shoot(p, mo)[0] + o))(G.H((x, -.25, z))) for x in xs]); L1, L2, L3 = lip(-.079, (-.024, -.012, 0, .012, .024)), lip(-.071, (-.014, 0, .014), .001), lip(-.088, (-.012, 0, .012), .001); G.T(L2, [.002, .0036, .002], k=.004); G.T(L3, [.003, .0048, .003], k=.004); G.T(L1, [.003, .005, .005, .005, .003], k=.002, sub=True); keep += [spline(L1, 4), L2, L3]
    keep.append(np.array([p + mo * t for p in (G.H((x, -.25, z)) for x in np.linspace(-.052, .052, 7) for z in np.linspace(-.115, .030, 10)) if np.isfinite(t := G.shoot(p, mo)[0])]))
def page(G, W, strands, hem, free=.050, seed=1, ear=False, wx=(.056, .064, .072, .078, .083, .085, .076), wy=(.076, .086, .094, .097, .099, .099, .088)):
    """The page cut: a smooth crown, then strands = (degrees from the nose, height of the lower end above the eyes, half width), the same on both sides; hem = height of the cut at the nape, free = how far behind the eyes cheek and neck are free, ear = a hole for the ear."""
    hd, keep = W.hd, W.keep; b_ = G.b.big; zs = (.060, .052, .036, .010, -.030, -.075, -.110); G.E(G.H((0, .09, .506)), .4, .03, sub=True)
    def sk(a, z, o=.004): c = np.sqrt(max(1 - max(z - .064, 0) ** 2 / .052 ** 2, 0)); o = (o + .010 * smooth(1.1, .5, abs(a)) * smooth(.10, .05, z)) / max(c, .3); return (np.interp(-z, [-q for q in zs], wx) + o) * b_ * np.sin(a) * c, .092 - (np.interp(-z, [-q for q in zs], wy) + o) * b_ * np.cos(a) * c, z      # a point on the hair, a = radians from the nose
    H_ = G.layer(G.H((0, .08, 0)) - .3, G.H((0, .08, 0)) + .3); z_ = [z for z in zs if z > hem + .012] + [hem]; H_.add(tube([G.H((0, .092, z)) for z in z_], np.interp(-np.array(z_), -np.array(zs), wx) * b_, np.interp(-np.array(z_), -np.array(zs), wy) * b_, G.Rh[:, 1], 5), .01); H_.add(tube(hd((-.3, -.100, -.10), (.3, -.100, -.10)), .150, .150), .004, sub=True); H_.add(tube(hd((-.3, free - .06, -.12), (.3, free - .06, -.12)), .060, .100), .004, sub=True); H_.E(G.H((0, .09, .506)), .4, .02, sub=True)
    if ear: H_.add(tube(hd((-.3, .080, -.014), (.3, .080, -.014)), .034, .034), .003, sub=True)
    H_.E(G.H((0, .092, hem - .3)), .3 , .003, sub=True); G.merge(H_, .004); rr = np.random.default_rng(seed); q = np.linspace(0, 1, 9)
    for s in (1, -1):
        for a, z1, w in strands:
            a = np.radians(a + rr.uniform(-2, 2)); bk = a > 1.15; z = .110 - (.110 - z1) * q ** 1.35; o = lambda x, e=0: e - .015 + .025 * x ** 1.5 + bk * (.018 * x ** 2 - .026 * max(x - .8, 0) / .2 * x); tw = lambda x: s * (a + .06 * np.sin(3 * x) - bk * .10 * x ** 2)
            G.T(hd(*[sk(tw(x), v, o(x)) for x, v in zip(q, z)]), w * b_ * np.array([.42, .62, .80, .95, 1.02, 1.04, 1.02, .96, .60]), k=.0008 if not bk else .0015); keep.append(np.array(hd(*[sk(tw(x), v, o(x, .011)) for x, v in zip(q, z)]))) if s == 1 or a < .8 else None
    return sk
def finger(G, W, w, kn, F, th, p, r=1.):
    """A hand drawn on the photo: w = wrist, kn = its knuckles, F = the ways of the fingers from them, th = the thumb, p = out of its back."""
    from fig_east_front import board
    S, mid, keep = W.S, W.mid, W.keep; kn = [S(*k) for k in kn]; a, b = kn[0], kn[-1]; m = (a + b) / 2; board(G, [[w + (b - a) * .30, w - (b - a) * .30], [mid(w, m, .55) + (b - a) * .43, mid(w, m, .55) - (b - a) * .43], [b, a]], .044, .008)
    for k_, f, r_ in zip(kn, F, (.0140, .0146, .0140, .0126)): f = np.array([k_, *[S(*q) for q in f]]); G.T(f, r * r_ * np.array([1.05, 1.08, 1.0, .86])[:len(f)], k=.001); c = spline(f, 4); keep.append(c + p * .010); keep.append(c + p * .004 + unit(b - a) * .012)
    th = [S(*q) for q in th]; G.T(th, r * np.array([.017, .0155, .0140, .0125][:len(th)]), k=.0025); keep.append(spline(np.array(th), 4) + p * .012)
def puffs(G, W, a, b, r, n, m=6, cut=.016, turn=0.):
    """A slashed sleeve: n puffs in a row from a to b (r = radius at a and at b), each with m long dark slits, `cut` = half their width."""
    ax = unit(b - a); x = unit(W.E - ax * (W.E @ ax)); y = np.cross(ax, x); f = lambda i, q: (i + q) / n; R = lambda q: r[0] + (r[1] - r[0]) * q
    for i in range(n): G.T([W.mid(a, b, f(i, q)) for q in (.06, .30, .62, .94)], [R(f(i, .5)) * e for e in (.70, 1.04, 1.06, .72)], k=.001)
    for i in range(n):
        for w in np.arange(m) * 2 * np.pi / m + turn + i * .25:
            o = x * np.cos(w) + y * np.sin(w); q_ = [W.mid(a, b, f(i, q)) + o * R(f(i, .5)) * e for q, e in ((.12, .88), (.36, 1.06), (.62, 1.08), (.90, .88))]; G.T(q_, [cut * .3, cut, cut, cut * .3], [.024, .036, .036, .024], o, k=.001, sub=True)
            if o @ W.E > .25: W.keep.append(spline(np.array(q_), 3))
def mason(G, W, share):
    """finish(): starts from 8 times the triangles, keeps them near `keep` and most of all on the head (as light() of afonso_sousa), and spends next to none where nobody can look: on the backs and in the hollows behind the cloth."""
    from scipy.spatial import cKDTree
    fin, near, hc = G.finish, np.vstack([np.reshape(k, (-1, 3)) for k in W.keep]), G.H((0, .06, -.03)); eyes_ = [unit(W.E + W.F * a + UP * b) for a, b in ((0, 0), (0, -.5), (.8, -.2), (-.8, -.2), (1.8, -.2), (-1.8, -.2), (0, .6))]
    def seen(v):      # is the way free from a point of the skin to one of these eyes?
        n, out = G.F.grad(v), np.zeros(len(v), bool); s = np.r_[np.linspace(.015, .12, 6), np.linspace(.16, .8, 14)]
        for d in eyes_:
            i = np.nonzero(~out & (n @ d > -.1))[0]
            for k in np.array_split(i, len(i) // 20000 + 1): out[k] = (G.F.at((v[k, None] + n[k, None] * .010 + s[:, None] * d).reshape(-1, 3)).reshape(len(k), -1) > 0).all(1)
        return out
    def light(tris):
        g = fin.__globals__; old = g['slim']; T = cKDTree(near)
        def slim_(v, t, n):
            if n == 2500: return old(v, t, n)      # the light copy for the neighbours
            v, t = old(v, t, 8 * n); ok = seen(v); print('  seen', round(float(ok.mean()), 2)); return thin(v, t, n, np.where(ok, (1 + 40 * smooth(.040, .012, T.query(v)[0])) * (1 + 18 * smooth(.16, .12, np.linalg.norm(v - hc, axis=1))), .03))
        g['slim'] = slim_
        try: return W.B.finish(G, fin, tris, share)
        finally: g['slim'] = old
    G.finish = light

def barros(G):
    """João de Barros, the historian (photo 54 shows the forms, photo 1 the places): page cut and short curled beard, the head bent over his writing; a wide open coat with a turned collar over a buttoned doublet, big slashed sleeves, a long quill in the right hand before his chest, the left hand on the rolled top of the sheet "Décadas da Ásia" that hangs down and curls back at its end;
    the gown drawn over the raised right thigh in two hard folds, the shin in a smooth stocking, a low shoe."""
    from fig_east_front import board, drum
    M = MARKS['barros']; G.size(4.25, 45); W = shop(G); S, Ps, hd, skin, fall, mid, gr, E, F, keep, B = (getattr(W, k) for k in ('S', 'Ps', 'hd', 'skin', 'fall', 'mid', 'gr', 'E', 'F', 'keep', 'B')); hk = -F
    ch = unit(E + F * .45); fc = dict(FACE, nose=1.15, big=1.10, long=.006, hollow=.004, brow=.006, socket=.005, bone=.004, jaww=1.02, chin=.004)
    N, sd = bust(G, M['head'], 5.25, ch, unit(F + E * .42 - UP * .30), UP + F * .30 + E * .10, fc, [(S(735, 1448, 5.45), .455), (S(703, 1570, 5.75), .440)], Ps((640, 1590, 5.6), (822, 1445, 5.2), (822, 1470, 5.2), (790, 1640, 5.0), (690, 1610, 4.5), (720, 1500, 6.3)))
    # head: smooth cap, the fringe in short notches, two broad lobes over the ear; beard of short tufts along the jaw
    visage(G, W); page(G, W, ((5, .036, .0125), (17, .031, .0130), (29, .034, .0130), (41, .027, .0135), (53, .024, .0140), (70, -.030, .0230), (92, -.060, .0270), (118, -.074, .0270), (143, -.078, .0270), (168, -.078, .0260)), -.070, seed=4); r_ = np.random.default_rng(3)
    for s in (1, -1):
        for row, (dz, dy, n) in enumerate(((0, 0, 7), (-.016, .004, 7), (.016, .003, 5))):
            for i in range(n): f = (i + .5 * (row % 2)) / 6.5; p = spline(np.array([(.002, -.016, -.112), (.026, -.010, -.108), (.050, .012, -.092), (.066, .040, -.066), (.074, .056, -.034)]), 8)[int(np.clip(f, 0, 1) * 32)] + (0, dy, dz * (1 - .3 * f)); p = p * (s, 1, 1); G.T(hd(p + (0, .004, .011), p + (s * .003, -.005, -.001), p + (s * .0, .003, -.014)), [.0075, .0105, .005], k=.0012)
        G.T(hd((s * .003, -.026, -.062), (s * .018, -.021, -.067), (s * .031, -.010, -.082), (s * .034, -.002, -.096)), [.006, .0085, .0075, .004], k=.0015)      # moustache
    keep.append(np.array(hd(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((.0, -.024, -.115), (.026, -.018, -.108), (.050, .004, -.094), (.066, .034, -.068), (.074, .05, -.036), (.026, -.016, -.128), (.05, .006, -.112), (.012, -.026, -.068), (.030, -.014, -.08))])))
    nk = S(737, 1424, 5.12); G.T([G.H((0, .080, -.050)), mid(G.H((0, .080, -.050)), nk), nk], [.056, .057, .072], k=.010); [G.T([G.H((s * .056, .070, -.060)), nk + ch * .055 + sd * s * .012], [.013, .012], k=.008) for s in (1, -1)]
    # trunk: doublet with a button line, belt, the skirt of the doublet; thigh and lap
    G.T(Ps((734, 1424, 5.10), (731, 1448, 5.22), (724, 1478, 5.25), (718, 1505, 5.25)), [.15, .175, .160, .170], [.10, .125, .125, .130], ch, k=.01)
    D1 = skin([[(712, 1420, 5.30), (719, 1420, 5.52), (727, 1421, 5.60), (738, 1421, 5.56), (749, 1420, 5.35)], [(710, 1440, 5.45), (717, 1440, 5.68), (726, 1441, 5.77), (739, 1441, 5.72), (752, 1440, 5.50)], [(707, 1465, 5.50), (714, 1465, 5.74), (723, 1466, 5.84), (737, 1466, 5.78), (752, 1465, 5.52)], [(704, 1485, 5.50), (711, 1486, 5.76), (721, 1487, 5.86), (735, 1487, 5.80), (750, 1487, 5.52)]], [(((.0, 2.0), (3, 1.8)), .16, .012)], E, .034, (9, 9))
    Pl = skin([[(698, 1484, 5.45), (708, 1484, 5.76), (720, 1486, 5.88), (735, 1487, 5.84), (752, 1486, 5.55)], [(692, 1498, 5.55), (704, 1500, 5.88), (720, 1503, 6.00), (737, 1503, 5.94), (755, 1502, 5.60)], [(694, 1512, 5.55), (706, 1518, 5.90), (722, 1521, 6.02), (738, 1521, 5.96), (756, 1520, 5.60)]], [(((.0, 1.5), (1.4, .7)), .34, .022), (((.2, 2.7), (2, 2.5)), .22, .020)], E, .034, (9, 10)); keep.append(Pl[0])
    # shirt collar: two pointed leaves; coat: collar standing off the neck, the right side over the shoulder, the broad left front
    for L_ in ([Ps((713, 1415, 5.45), (717, 1417, 5.66), (722, 1420, 5.74)), Ps((716, 1424, 5.60), (719, 1431, 5.80), (724, 1425, 5.80))], [Ps((724, 1420, 5.74), (733, 1417, 5.70), (744, 1409, 5.35)), Ps((729, 1428, 5.84), (738, 1432, 5.86), (749, 1419, 5.55))]): board(G, L_, .022, .0012); keep.append(np.array(L_[1]))
    [G.E(S(x, y, 5.84), .0095, .001) for x, y in ((726.5, 1434), (725.5, 1446))]
    C1 = skin([[(714, 1411, 5.10), (711, 1413, 5.36), (714, 1414, 5.58), (717, 1416, 5.62)], [(704, 1417, 5.00), (705, 1421, 5.44), (712, 1424, 5.68), (718, 1427, 5.72)], [(691, 1424, 4.95), (693, 1432, 5.42), (703, 1437, 5.72), (717, 1440, 5.80)], [(684, 1440, 5.05), (686, 1448, 5.52), (697, 1450, 5.78), (705, 1448, 5.84)]], [], E, .030, (9, 10)); keep += [C1[-1], C1[:, -1]]
    C2 = skin([[(752, 1405, 4.95), (748, 1410, 5.30), (741, 1418, 5.60), (737, 1424, 5.68)], [(757, 1411, 5.00), (755, 1418, 5.44), (747, 1430, 5.78), (737, 1441, 5.86)], [(760, 1432, 5.30), (758, 1440, 5.72), (748, 1452, 5.92), (734, 1460, 5.92)], [(765, 1458, 5.45), (763, 1466, 5.84), (750, 1473, 6.02), (732, 1476, 5.96)], [(770, 1484, 5.55), (768, 1488, 5.90), (756, 1494, 6.08), (741, 1494, 6.00)], [(768, 1500, 5.60), (765, 1504, 5.92), (758, 1508, 6.06), (750, 1506, 6.00)]], [], E, .032, (9, 10)); keep += [C2[:, -1], C2[:, 9]]
    rl = Ps((754, 1405, 4.95), (752, 1411, 5.36), (746, 1423, 5.72), (739, 1437, 5.88), (735, 1455, 5.95)); G.T(rl, [.018, .024, .026, .024, .012], [.03, .034, .036, .034, .02], E, k=.003); keep.append(spline(np.array(rl), 5) + E * .03)      # the rolled edge of the collar
    # right arm: the coat's sleeve ends above the elbow, two slashed puffs, a cuff
    G.T(Ps((703, 1426, 5.12), (693, 1440, 5.30), (686, 1455, 5.44)), [.070, .078, .070], [.075, .08, .075], E, k=.012); eR = S(681, 1469, 5.55); wR = S(711, 1465.5, 5.92)
    puffs(G, W, eR - (wR - eR) * .12, mid(eR, wR, .72), (.074, .072), 2, 7, .008, .2); u_ = unit(wR - eR); drum(G, mid(eR, wR, .74), wR - u_ * .006, [.052, .049], .002); [B.strap(mid(eR, wR, f), mid(eR, wR, f + .06), r_, .006, 14) for f, r_ in ((.77, .051), (.91, .049))]
    finger(G, W, wR, ((722.5, 1451.5, 6.02), (725, 1456, 6.05), (725.5, 1461, 6.05), (725, 1465.5, 6.0)), (((732.5, 1451.5, 6.10), (741, 1455.5, 6.06)), ((734, 1457, 6.12), (740.5, 1460, 6.0)), ((733, 1462.5, 6.10), (738.5, 1465, 5.98)), ((731, 1467, 6.04), (736, 1468.5, 5.95))), ((717, 1456, 5.92), (727, 1450.5, 5.95), (737, 1454.5, 5.97)), E, 1.08)
    qa, qb, qt = S(702, 1444.5, 5.99), S(729, 1451, 6.05), S(756, 1467.5, 6.10); G.T([qa, qb, qt], [.006, .0085, .0055], k=.001); fe = [spline(np.array(Ps(*r)), 4) for r in (((701, 1443.5, 5.98), (706, 1439, 5.98), (716, 1438, 5.99), (726, 1444, 6.01), (731, 1450, 6.03)), ((700.5, 1444.5, 6.00), (707, 1444, 6.02), (717, 1445.5, 6.04), (726, 1449, 6.05), (731, 1451, 6.05)), ((701, 1445.5, 5.98), (707, 1448.5, 5.98), (717, 1452, 5.99), (725, 1453.5, 6.01), (731, 1452, 6.03)))]; board(G, fe, .014, .001); keep += [*fe, np.array([qa, qb, qt])]      # quill and its vane
    # left arm: the coat hangs open at the shoulder (a rim), a wide upper sleeve with a turned hem, two slashed puffs, the hand on the roll
    G.T(Ps((762, 1426, 5.00), (773, 1442, 5.30), (783, 1462, 5.50)), [.085, .095, .088], [.09, .10, .10], E, k=.006); eL = S(784, 1474, 5.60); wL = S(767, 1502, 6.0)
    G.T(Ps((768, 1452, 5.42), (772, 1470, 5.62), (774, 1486, 5.76)), [.060, .070, .060], k=.006)
    U1 = skin([[(756, 1430, 5.10), (761, 1428, 5.44), (772, 1428, 5.64), (783, 1434, 5.52), (788, 1440, 5.1)], [(757, 1448, 5.20), (762, 1450, 5.54), (776, 1446, 5.80), (789, 1449, 5.66), (794, 1454, 5.2)], [(760, 1462, 5.25), (765, 1465, 5.66), (779, 1461, 5.92), (792, 1461, 5.78), (798, 1464, 5.3)], [(768, 1476, 5.35), (771, 1480, 5.82), (783, 1475, 6.02), (795, 1472, 5.88), (800, 1470, 5.35)]], [(((.2, 1.7), (2.2, 1.7)), .40, .022)], E, .042, (9, 9)); keep += [U1[-1], U1[0]]
    puffs(G, W, eL + UP * .015, mid(eL, wL, .84), (.086, .072), 2, 6, .017, .25); u_ = unit(wL - eL); drum(G, mid(eL, wL, .80), wL - u_ * .004, [.054, .052], .002)
    finger(G, W, S(766, 1500, 6.02), ((746.5, 1507, 6.26), (752, 1505.5, 6.31), (757.5, 1505.5, 6.31), (763, 1508, 6.26)), (((743.5, 1512, 6.33), (743, 1519.5, 6.27)), ((748.5, 1512, 6.37), (748.5, 1521, 6.30)), ((754, 1512, 6.37), (754, 1521, 6.30)), ((760, 1513, 6.32), (759, 1519.5, 6.27))), ((760, 1500, 6.05), (748, 1502, 6.12), (739, 1508, 6.12)), E, 1.14)
    ri = Ps((768, 1417, 5.10), (758, 1424, 5.62), (753, 1438, 5.90), (757, 1458, 6.00), (767, 1481, 5.98)); G.T(ri, [.013, .017, .019, .018, .012], [.03, .055, .06, .055, .04], E, k=.002); keep.append(spline(np.array(ri), 5) + E * .05)
    rj = fall([[(762, 1414, 4.90), (766, 1417, 5.38), (770, 1424, 5.42), (770, 1425, 5.1)], [(776, 1416, 4.95), (782, 1424, 5.56), (779, 1432, 5.66), (776, 1433, 5.2)], [(792, 1432, 5.0), (796, 1441, 5.64), (790, 1446, 5.74), (787, 1446, 5.3)], [(804, 1458, 5.05), (803, 1468, 5.62), (797, 1469, 5.68), (795, 1468, 5.3)]], .040, (8, 5), 1)      # the coat's shoulder edge, standing off the sleeve
    # the cloak from his shoulder to the neighbour's, and behind the arm
    K1 = skin([[(750, 1412, 4.70), (768, 1416, 4.90), (788, 1422, 5.05), (808, 1436, 5.10), (826, 1452, 5.10)], [(758, 1416, 5.05), (775, 1420, 5.38), (792, 1431, 5.48), (806, 1446, 5.45), (818, 1460, 5.35)], [(768, 1424, 5.20), (784, 1435, 5.50), (796, 1452, 5.54), (803, 1470, 5.45), (808, 1484, 5.30)]], [], E, .034, (9, 9)); keep.append(K1[-1])
    skin([[(792, 1440, 4.95), (802, 1455, 5.05), (812, 1470, 4.95)], [(790, 1475, 5.05), (799, 1484, 5.18), (806, 1490, 5.0)], [(772, 1505, 5.15), (788, 1510, 5.30), (797, 1514, 5.1)], [(768, 1545, 5.10), (780, 1550, 5.25), (790, 1552, 5.05)]], [], E, .05, (8, 8))
    # the gown over the raised thigh: a hard ridge, a deep valley, a broad plane, the hem turned back
    hp, K, an = S(716, 1506, 5.35), S(665, 1524, 5.58), S(680, 1588, 5.62); G.T([hp, mid(hp, K, .55), K], [.105, .090, .072], k=.01)
    T1 = fall([[(712, 1493, 5.30), (706, 1491, 5.60), (699, 1494, 5.90), (701, 1496, 5.94), (704, 1498, 6.02), (710, 1503, 6.02), (712, 1506, 5.80)], [(678, 1504, 5.35), (675, 1506, 5.72), (684, 1505, 5.98), (690, 1504, 5.76), (700, 1505, 6.08), (714, 1514, 6.14), (715, 1518, 5.86)], [(675, 1522, 5.40), (676, 1525, 5.84), (686, 1526, 6.06), (692.5, 1524, 5.66), (701, 1524, 6.10), (722, 1525, 6.22), (716, 1536, 5.92)], [(684, 1541, 5.40), (685, 1545, 5.84), (691, 1554, 6.08), (697, 1549, 5.62), (706, 1545, 6.06), (729.5, 1535, 6.26), (714, 1563, 6.06)]])
    G.T(Ps((712, 1504, 5.50), (692, 1512, 5.48), (688, 1526, 5.45)), [.06, .055, .045], k=.006)
    T2 = skin([[(686, 1530, 5.20), (698, 1534, 5.60), (712, 1538, 5.74), (724, 1536, 5.60)], [(690, 1550, 5.20), (700, 1557, 5.62), (712, 1562, 5.72), (722, 1560, 5.60)]], [], E, .030, (12, 9)); keep.append(T2[-1])
    # shin in its stocking, a low shoe with a thin sole
    s1 = lambda f, n=0., o=0.: K + (an - K) * f + hk * n + E * o; G.E(K + F * .010 + E * .015, (.062, .060, .068), .016); G.T([K, s1(.18, .010), s1(.40, .020), s1(.62, .012), s1(.84), an], [.070, .070, .080, .066, .050, .050], k=.004); keep += [K + E * .07 + (F * np.cos(a) + UP * np.sin(a)) * .045 for a in np.arange(0, 6.2, .5)]; keep.append(np.array([s1(f, -.03, .07) for f in np.linspace(.1, .9, 9)])); G.T([s1(.10, -.030, .040), s1(.45, -.026, .052), s1(.82, -.012, .028)], [.014, .017, .010], k=.014)
    to = gr(650, 1590, 5.52); a0 = A(an[0], an[1], G.ground(*an[:2])); ft = unit((to - a0) * (1, 1, 0)); z = lambda p, e: A(p[0], p[1], G.ground(*p[:2]) + e); G.T([z(a0 - ft * .060, .040), z(a0, .042), z(mid(a0, to, .45), .040), z(mid(a0, to, .8), .030), z(to, .022)], [.044, .052, .056, .054, .034], [.058, .056, .044, .032, .020], UP, k=.004); G.T([an, z(a0, .05)], [.050, .052], k=.006); drum(G, z(a0, .070), z(a0, .098), [.066, .060], .0015)
    # the sheet: rolled top, a broad face that swings to the prow, the end curling back and up; the words on it
    Q = skin([[(724, 1520, 5.96), (750, 1523, 6.12), (777, 1528, 6.24)], [(714, 1536, 5.98), (742, 1541, 6.14), (769, 1546, 6.28)], [(702, 1560, 6.00), (726, 1566, 6.16), (750, 1571, 6.30)], [(698, 1584, 6.00), (719, 1592, 6.16), (740, 1597, 6.32)], [(705, 1603, 5.92), (725, 1611, 6.08), (744, 1615, 6.28)], [(722, 1606, 5.70), (740, 1613, 5.92), (757, 1616, 6.20)], [(730, 1592, 5.62), (747, 1598, 5.86), (763, 1602, 6.14)], [(730, 1580, 5.60), (747, 1585, 5.84), (763, 1589, 6.12)]], [], E, .042, (7, 8)); keep += [Q[:, 0], Q[:, -1], Q[-1]]
    ra, rb = S(723, 1514.5, 5.98), S(775, 1524, 6.24); drum(G, ra, rb, .040, .002); ro = unit(rb - ra); c = rb + ro * .002; x_ = unit(E - ro * (E @ ro)); y_ = np.cross(ro, x_); sp = [c + (x_ * np.cos(a) + y_ * np.sin(a)) * (.006 + .0046 * a) for a in np.linspace(0, 6.4, 22)]; G.T(sp, .0050, k=.001, sub=True); keep.append(np.array(sp)); keep.append(np.array([rb + (x_ * np.cos(a) + y_ * np.sin(a)) * .04 for a in np.arange(0, 6.3, .5)]))
    v0 = lambda r, c: Q[int(np.clip(round(r * 7), 0, len(Q) - 1)), int(np.clip(round(c * 8), 0, Q.shape[1] - 1))]
    def at(r, c): r, c = r * 7, c * 8; i, j = int(r), int(c); a, b = r - i, c - j; return (Q[i, j] * (1 - a) + Q[i + 1, j] * a) * (1 - b) + (Q[i, j + 1] * (1 - a) + Q[i + 1, j + 1] * a) * b
    AB = dict(D=[((0, 0), (0, 1), (.6, .9), (.7, .2), (0, 0))], e=[((.6, .1), (0, .1), (0, .65), (.55, .5), (0, .35))], c=[((.6, .1), (0, .1), (0, .65), (.55, .6))], a=[((0, .62), (.55, .62), (.55, 0)), ((.55, .3), (0, .25), (0, 0), (.55, .08))], d=[((.1, 1.05), (.6, .6), (.6, 0), (0, 0), (0, .6), (.5, .65))], s=[((.6, .62), (.05, .55), (.55, .15), (0, .0))], A=[((0, 0), (.4, 1.05), (.8, 0)), ((.2, .4), (.65, .4)), ((.45, 1.2), (.65, 1.4))], i=[((.2, 0), (.2, .62)), ((.2, .82), (.2, .92))])
    for word, r0, c0, h in (('Decadas', .42, .17, .36), ('da', 1.20, .55, .36), ('Asia', 1.95, .42, .36)):
        c = c0
        for l in word:
            for q in AB[l]: P_ = np.array([at(r0 + (1 - y) * h + (c + x * .17 - c0) * .10, c + x * .17) for x, y in q]); B.ridge(P_ + E * .020, E, .0062, .009)
            c += .245 if l == 'D' else .27 if l == 'A' else .13 if l == 'i' else .205
    # behind all: the coat's long fall down to the ramp
    board(G, [Ps((700, 1430, 4.75), (735, 1425, 4.60), (775, 1430, 4.70)), Ps((694, 1480, 4.95), (735, 1480, 4.75), (790, 1480, 4.90)), Ps((690, 1530, 5.05), (735, 1530, 4.95), (786, 1530, 4.95)), [gr(x, 1625, u, -.05) for x, u in ((694, 5.10), (735, 5.10), (782, 5.05))]], .06)
    bh = [Ps((694, 1550, 5.25), (715, 1556, 5.42), (745, 1562, 5.40), (778, 1562, 5.30)), [gr(x, 1625, u, -.04) for x, u in ((694, 5.30), (716, 5.40), (746, 5.40), (782, 5.40))]]; board(G, bh, .06)
    G.T(Ps((724, 1500, 5.20), (724, 1540, 5.25), (728, 1590, 5.25)), [.13, .14, .13], [.08] * 3, E, k=.01)
    marks(G, M, handR=S(728, 1458, 6.0), handL=S(753, 1511, 6.28)); mason(G, W, .88)
barros.tris = 13900

def estevao(G):
    """Estêvão da Gama: a knight in plate armour with a page cut, both hands on the grip of a broad sword that stands before him, right foot up the ramp."""
    M = MARKS['estevao']; h = lambda: P(G, M['hands'], .9); top = P(G.size(4.25, 55), M['pommel'], .9); tip = P(G, M['tip'], .9)
    hip = stepper(G, M, 55, stance(.0, G.way((.1, -1, .02))), lambda hip: {1: grip(h() + A(.045, .04, .03), 1, (.7, .3, -.7), (-.75, -.6, 0), (-.6, .75, .1)), -1: grip(h() + A(-.045, .04, -.03), -1, (-.7, .3, -.7), (.75, -.6, 0), (.6, .75, .1))}, reach=[top + UP * .05, tip - UP * .1])
    eyes(G); bob(G, length=.09, fringe=.04, seed=32); plate(G, .035); S, Pv = G.J('spine'), G.J('pelvis'); mail(G, [S, Pv, Pv - UP * .16], [.19, .22, .25], [.15, .17, .19], -G.b.rot_of('pelvis')[:, 1], k=.02)
    for t, d in (('L', 1), ('R', -1)):
        sh, el, wr, hp, kn = G.J('upper' + t), G.J('fore' + t), G.J('hand' + t), G.J('thigh' + t), G.J('shin' + t); lames(G, [sh + UP * .02, (sh + el) / 2, el], .088); G.T([el, (el + wr) / 2, wr], [.078, .068, .058]); G.E(el, (.075, .075, .075), .008)
        G.T([hp, (hp + kn) / 2, kn], [.115, .105, .09], k=.02); G.E(kn + A(0, -.02, 0), (.082, .08, .09), .01); boot(G, t, .95, (.085, .075, .065), 0)
    tip[2] = G.ground(tip[0], tip[1]) + .02; sword(G, top, tip, G.way((0, 1, 0)), w=.065, guard=.15, grip=.14, t=.014); fill(G)
    marks(G, M, hands=(G.fist('L') + G.fist('R')) / 2)

def dias(G):
    """Bartolomeu Dias: page cut, face turned to the walker, wrapped in a long cloak; his left arm reaches back to the foot of the pillar, right foot up the ramp."""
    M = MARKS['dias']; hl = lambda: P(G, M['handL'], .2)
    hip = stepper(G, M, 60, stance(.10, G.way((.8, -.6, -.35)), .15, .2), lambda hip: {1: arm(hl() + A(0, .03, 0), (.3, .6, -.7), (1, -.1, -.2), (0, 0, -1), (.7, .8, .6)), -1: arm(hip + A(-.26, -.10, .12), (-.6, .8, -.2), (.3, -.8, -.4), (1, 0, 0), (.6, .7, .5))})
    eyes(G); bob(G, length=.10, fringe=.035, ear=None, seed=33); trunk(G, .40, .04, (.30, .25), folds=6, depth=.018); [sleeve(G, t, (.10, .095, .08), 1., .012) for t in 'LR']; [boot(G, t, .7) for t in 'LR']
    mantle(G, G.J('neck')[2] - G.ground(0, .2) + .05, (.30, .46), .09, folds=5, amp=.06, seed=9); fill(G, back=.08)
    N = G.J('neck'); R = G.b.rot_of('chest'); G.T([N + R[:, 0] * -.2 - R[:, 1] * .12 - UP * .08, N + R[:, 0] * -.17, N + R[:, 1] * .10 + UP * .02, N + R[:, 0] * .17, N + R[:, 0] * .2 - R[:, 1] * .12 - UP * .08], [.07, .085, .085, .085, .07], .05, UP, k=.02)      # the cloak's thick collar
    marks(G, M, handL=G.fist('L'), kneeR=G.J('shinR'))

def padrao(G, top, foot, hand=None, r=.08):
    """The stone pillar the men set upright (a padrão): a thick square column that stands on the ramp, a rope wound round its neck, the block with the arms of Portugal on its faces, and a thin cross on top.
    top = the top of the cross, foot = a point low on the axis of the column, hand = where the loose end of the rope is pulled."""
    d = unit(foot - top); cam = G.way((1, 0, 0)); x = unit(np.cross(d, cam)); y = np.cross(x, d); c = top + d * .30; hw, hh, ht = .15, .165, .13
    G.T([c + d * hh, foot], r, r * .85, y, k=.004); L = G.layer(c - .4, c + .4); L.add(ell(c, .36), .003)      # column, then the block cut square
    for n, o in ((x, hw), (-x, hw), (d, hh), (-d, hh), (y, ht), (-y, ht)): L.add(ell(c + n * (o + 4.), 4.), .002, sub=True)
    G.merge(L, .004)
    for s in (1, -1):      # on both broad faces: a raised frame, the shield in it, five small shields in a cross
        f = c + y * s * ht; [G.T([f + x * a * (hw - .016) - d * (hh - .016), f + x * a * (hw - .016) + d * (hh - .016)], .014, .012, y, k=.002) for a in (1, -1)]; [G.T([f + d * a * (hh - .016) - x * hw, f + d * a * (hh - .016) + x * hw], .014, .012, y, k=.002) for a in (1, -1)]
        G.T([f - d * .10, f + d * .03, f + d * .115], [.10, .10, .02], .02, y, k=.003); [G.E(f + y * s * .02 + x * a + d * b, (.02, .02, .026), .002) for a, b in ((0, -.06), (0, 0), (0, .06), (-.05, 0), (.05, 0))]
    for q in (.025, .065, .105): ring(G, c + d * (hh + q), d, r * 1.55, .02, .02, k=.003, squash=.9)      # the rope, three turns under the block
    if hand is not None: G.T([c + d * (hh + .09) - x * r * 1.5 * np.sign(x @ (hand - c)) * -1, hand], .016, k=.003)      # its loose end, down to the hand
    G.T([c - d * (hh - .02), c - d * (hh + .17)], .015, .013, y, k=.002); G.T([c - d * (hh + .10) - x * .07, c - d * (hh + .10) + x * .07], .015, .013, y, k=.002)      # the cross on top
    return foot

def cao(G):
    """Diogo Cão, seen from behind: the right arm up over his head pulls the rope of the stone pillar, head turned to the prow under it; a belted tabard to the calves, left leg braced far back."""
    M = MARKS['cao']; G.size(4.25, 128); S = stance(.22, G.way((.5, -1, -.12)), .05); hip = seat(G, M, S); hr, hl = P(G, M['handR'], -.6), P(G, M['handL'], -.75); top = P(G, M['top'], -.95); foot = P(G, M['shaft'], -.95); al = plant(G, P(G, M['ankleL'], .1), lift=.10); d = unit(foot - top); foot = foot + d * .85
    G.body(hip, S, {-1: dict(grip(hr + A(-.04, .05, 0), -1, (-.9, .3, -.3), (.2, -.6, .8), (.8, -.5, 0)), girdle=.8), 1: dict(grip(hl + A(.04, .05, 0), 1, (.9, .3, .3), (-.2, -.6, .8), (-.8, -.5, 0)), girdle=.8)},
        {-1: (plant(G, hip + A(-.12, -.28, 0)), (-.1, -1, .3), (-.2, -1, 0)), 1: (al, (.2, -1, .2), (.3, -1, -.3))}, reach=[top - d * .1 + .2, top - d * .1 - .2, foot + .12, foot - .12])
    eyes(G); bob(G, length=.08, fringe=.03, ear=None, seed=34); robe(G, .62, .05, (.36, .32), folds=5, depth=.028); [sleeve(G, t, (.10, .095, .08), 1., .012) for t in 'LR']; [boot(G, t, .8) for t in 'LR']; drape(G, 'L', (.13, .11, .09), to=.5); fill(G, back=0)
    Sp = G.J('spine'); ring(G, Sp, UP, .215, .028, .02, squash=.82)      # the belt
    padrao(G, top, foot, hr); marks(G, M, handR=G.fist('R'), handL=G.fist('L'))

def abreu(G):
    """António de Abreu in the back row: only head and shoulders show between the others. Long hair to the collar, head bent, a plain gown, arms down."""
    M = MARKS['abreu']; G.size(4.25, 25); S = stance(.05, G.way((.3, -1, -.35)), .2); hip = seat(G, M, S)
    G.body(hip, S, {d: arm(hip + A(d * .26, -.02, -.04), (d * .5, 1, -.2), (0, -.2, -1), (-d, 0, 0)) for d in (1, -1)}, {d: (plant(G, hip + A(d * .10, .02, 0)), (0, -1, .1), (d * .2, -1, 0)) for d in (1, -1)})
    eyes(G); bob(G, length=.14, fringe=.04, ear=None, seed=35); robe(G, hip[2] - G.ground(0, 0) + .05, .05, (.32, .28), folds=5, depth=.024); [sleeve(G, t, (.10, .095, .085)) for t in 'LR']; marks(G, M)
abreu.tris = 9000      # mostly hidden

def albuquerque(G):
    """Afonso de Albuquerque: a long beard to the chest, looks to the prow; a heavy coat with wide sleeves, both hands at the hilt of a sword that stands before him, right knee forward."""
    M = MARKS['albuquerque']; hr = lambda: P(G, M['handR'], 1.0); hl = lambda: P(G, M['handL'], .9)
    hip = stepper(G, M, 50, stance(.0, G.way((.05, -1, .02))), lambda hip: {-1: grip(hr() + A(-.03, .05, .03), -1, (-.7, .4, -.6), (.7, -.6, -.2), (.3, .3, -1)), 1: arm(hl() + A(.06, .05, 0), (.8, .4, -.5), (-.8, -.5, -.1), (0, .2, -1), (.8, .9, .6))}, reach=[P(G, M['tip'], 1.0) - UP * .15])
    eyes(G); bob(G, length=.12, fringe=.05, seed=36); beard(G, .22, .014, strands=7, depth=.007); trunk(G, .40, .035, (.30, .25), folds=6, depth=.018); coat(G, .78, grow=.07, flare=(.38, .32), folds=5, depth=.026, sleeves=(.105, .11, .115), hang=.14, collar=.06); [boot(G, t, .6) for t in 'LR']; fill(G)
    q = G.fist('R'); tip = P(G, M['tip'], 1.0); tip[2] = G.ground(tip[0], tip[1]) + .02; sword(G, q + UP * .06, tip, G.way((0, 1, 0)), w=.04, guard=.12, grip=.11, t=.012)
    marks(G, M, handR=G.fist('R'), handL=G.fist('L'))

def xavier(G):
    """São Francisco Xavier: on both knees, the bearded face lifted to the prow, hands joined before the chest, a cross on the breast; a habit under a wide cloak that lies round him on the ground."""
    M = MARKS['xavier']; G.size(4.25, 65); g = G.ground; S = stance(.05, G.way((.25, -1, .45)), -.25); hip = seat(G, M, S); h = P(G, M['hands'], .85)
    G.body(hip, S, {s: pray(h, s) for s in (1, -1)}, {s: ((s * .11, hip[1] + .50, g(0, hip[1] + .5) + .06), (0, -1, -.3), (0, 1, -.5)) for s in (1, -1)}, reach=[(0, hip[1] + .9, g(0, 0)), (.5, hip[1], g(0, 0)), (-.55, hip[1] - .5, g(0, 0))])
    eyes(G); hair(G, .03, .05, out=.012, flare=0, strands=30, depth=.007, front=.06, seed=37); beard(G, .05, .012); z = hip[2] - g(0, 0); robe(G, z + .05, .05, (.44, .50), folds=6, depth=.03, lean=-.05); G.E((0, hip[1] + .40, g(0, hip[1] + .4) + .10), (.38, .36, .2), .08); [sleeve(G, t, (.10, .10, .10), .9, 0, .10) for t in 'LR']
    mantle(G, G.J('neck')[2] - g(0, hip[1] + .3) + .05, (.30, .50), .09, folds=4, amp=.06, seed=11)
    C = G.J('chest'); fr, sd = -G.b.rot_of('chest')[:, 1], G.b.rot_of('chest')[:, 0]; c = G.hug([C + fr * .3 - UP * .10 + sd * -.08], .0)[0]; [G.T([c - v * q, c + v * q], .016, .012, fr, k=.003) for v, q in ((UP, .06), (sd, .04))]      # the cross on the breast
    marks(G, M, hands=(G.fist('L') + G.fist('R')) / 2)

def cristovao(G):
    """Cristóvão da Gama: kneels behind Xavier, page cut, looks to the prow; plate and mail sleeves under a stiff cape, the left hand on the hilt of a sword that lies back along his stretched left leg."""
    M = MARKS['cristovao']; G.size(4.25, 40); g = G.ground; S = stance(.22, G.way((.15, -1, .0)), 0); hip = seat(G, M, S); hl = P(G, M['handL'], .5); al = plant(G, hip + A(.16, .80, 0), lift=.10); tip = A(al[0] + .12, al[1] + .15, g(al[0], al[1]) + .04)
    G.body(hip, S, {1: grip(hl + A(.02, .05, .06), 1, (.5, .8, .2), (.2, -.3, -1), (-1, 0, 0)), -1: arm(hip + A(-.22, -.22, .10), (-.8, .4, -.5), (.3, -.9, -.2), (0, 0, -1), (.7, .8, .6))},
        {1: (al, (.1, -1, -.2), (.2, .6, -.7)), -1: (plant(G, hip + A(-.12, -.32, 0)), (-.1, -1, .4), (-.15, -1, 0))}, reach=[tip, hl + A(.1, -.1, .1)])
    eyes(G); bob(G, length=.07, fringe=.05, seed=38); plate(G, .035); trunk(G, .26, .04, (.30, .25), folds=6, depth=.014, top=.2)
    for t in 'LR':
        s, e, w, k_ = G.J('upper' + t), G.J('fore' + t), G.J('hand' + t), G.J('shin' + t); mail(G, [s + UP * .02, (s + e) / 2, e], .09, k=.015); G.T([e, (e + w) / 2, w], [.078, .068, .056]); G.E(k_ + A(0, -.02, 0), (.078, .078, .088), .01); boot(G, t, .92, (.082, .072, .062), 0)
    mantle(G, G.J('neck')[2] - g(0, hip[1] + .4) + .05, (.30, .46), .09, folds=3, amp=.05, seed=13); fill(G, back=.1)
    q = G.fist('L'); d = unit(tip - q); sword(G, q - d * .10, tip, G.way((1, 0, 0)), w=.04, guard=.11, grip=.12, t=.012)
    marks(G, M, handL=G.fist('L'))
