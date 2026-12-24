# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The front half of the east row, from the prow backwards: one function per figure, called by sculpt.py.
MARKS = pixels on photo 1 (1801 wide, the solved camera) of head, hands, knees and things; the poses are read off them with G.see(pixel, metres from the axis).
On this side the chests are turned to the east, so the leg that steps up the ramp is the RIGHT one and the arm on the prow side is the right one."""
from sculpt import *
import drape
from hair import bob      # the shared page cut: smooth crown, notched fringe, ear free
MARKS = dict(afonso_v=dict(head=(305, 1282), handR=(292, 1335), handL=(297, 1368), pommel=(296, 1302), tip=(301, 1442), hip=(303, 1392), kneeL=(331, 1386), ankleL=(333, 1434), kneeR=(240, 1399), shield=((240, 1308), (282, 1306), (250, 1400))),
    gama=dict(head=(398.5, 1257.5), handL=(402, 1346), handR=(365, 1364)), baldaia=dict(head=(462, 1260.5)),
    cabral=dict(head=(468.5, 1288), handR=(458, 1362), kneeR=(400, 1419), ankleR=(411, 1476)), magalhaes=dict(head=(500, 1298), handR=(481, 1383), handL=(496, 1394), ring=(498, 1374), kneeR=(445, 1430), ankleR=(431, 1481)),
    coelho=dict(head=(552, 1286), handL=(594, 1271), poletop=(581, 1188), polelow=(606, 1330), flag=(636, 1246)), corte_real=dict(head=(574, 1327), handR=(565, 1379), handL=(575, 1390), kneeR=(513, 1462), ankleR=(533, 1524)),
    afonso_sousa=dict(head=(681, 1369), handR=(647, 1410), handL=(661, 1452), kneeR=(605, 1497), ankleR=(597, 1556)))
# Read off photo 1 for the carving helpers (pixels, 1801 wide): folds = valley lines, panels = outlines of cloth panels. Not used yet: waits for "CARVE READY" in figures-brief.md.
CARVE = dict(
    afonso_v=dict(folds=[[(345, 1380), (362, 1418)], [(355, 1378), (374, 1412)], [(336, 1392), (352, 1420), (380, 1420)], [(322, 1318), (338, 1320)], [(322, 1323), (338, 1325)], [(322, 1328), (338, 1330)], [(323, 1333), (338, 1335)], [(296, 1296), (322, 1298)], [(266, 1398), (298, 1398)], [(318, 1366), (322, 1372)]],
        panels=dict(skirt=[(322, 1378), (345, 1372), (372, 1380), (380, 1420), (352, 1420), (336, 1392)], shield=[(238, 1308), (282, 1306), (284, 1360), (262, 1400), (240, 1392)], mail=[(283, 1350), (300, 1350), (300, 1398), (266, 1398)])),
    gama=dict(folds=[[(414, 1294), (410, 1315), (412, 1335)], [(418, 1300), (420, 1330)], [(424, 1297), (428, 1318), (424, 1338)], [(374, 1293), (366, 1322)], [(381, 1372), (380, 1420)], [(390, 1375), (392, 1400), (388, 1420)], [(385, 1295), (387, 1330)], [(382, 1345), (432, 1338)], [(350, 1325), (368, 1368)], [(396, 1372), (400, 1405), (398, 1425)], [(404, 1310), (408, 1338)]],
        panels=dict(lapel=[(372, 1292), (383, 1288), (380, 1330), (372, 1350), (358, 1345), (362, 1322)], sleeve=[(410, 1290), (432, 1296), (440, 1330), (428, 1345), (408, 1338), (404, 1310)], skirt=[(382, 1368), (400, 1368), (402, 1405), (398, 1425), (380, 1422)], collar=[(388, 1278), (402, 1282), (400, 1290), (386, 1287)])),
    baldaia=dict(folds=[[(452, 1280), (476, 1282)]], panels={}),
    cabral=dict(folds=[[(430, 1388), (412, 1405), (398, 1420)], [(440, 1392), (425, 1412), (410, 1432)], [(448, 1395), (436, 1415), (426, 1438)], [(395, 1420), (425, 1440)], [(455, 1330), (455, 1350)], [(449, 1338), (461, 1338)], [(432, 1385), (462, 1385)], [(432, 1350), (422, 1378)], [(437, 1332), (437, 1338)], [(447, 1334), (447, 1341)], [(471, 1338), (471, 1345)]],
        panels=dict(skirt=[(432, 1385), (455, 1392), (440, 1412), (425, 1440), (395, 1420), (402, 1402)], chest=[(432, 1325), (470, 1322), (480, 1345), (462, 1385), (432, 1385), (428, 1350)], sleeve=[(422, 1378), (432, 1350), (452, 1358), (440, 1385)])),
    magalhaes=dict(folds=[[(470, 1412), (480, 1440), (478, 1462)], [(486, 1415), (500, 1445), (508, 1462)], [(520, 1350), (538, 1352)], [(505, 1405), (512, 1440), (520, 1480)], [(525, 1400), (532, 1440), (535, 1470)], [(492, 1330), (495, 1360)], [(538, 1378), (528, 1388)], [(447, 1425), (462, 1450)], [(455, 1408), (485, 1412)], [(445, 1440), (470, 1465), (510, 1465)]],
        panels=dict(chest=[(480, 1328), (505, 1320), (535, 1340), (540, 1385), (510, 1395), (482, 1350)], cap=[(512, 1325), (535, 1335), (538, 1352), (520, 1350)], sleeve=[(520, 1350), (540, 1352), (545, 1385), (512, 1395), (508, 1385), (528, 1378)], knee=[(455, 1408), (485, 1412), (500, 1440), (510, 1465), (470, 1465), (445, 1440)], skirt=[(500, 1400), (540, 1395), (545, 1440), (530, 1485), (505, 1455)])),
    coelho=dict(folds=[[(590, 1225), (606, 1262)], [(600, 1228), (622, 1270)], [(615, 1238), (634, 1262)], [(596, 1282), (612, 1326)]],
        panels=dict(flap=[(553, 1270), (568, 1270), (569, 1308), (556, 1310)], sleeve=[(592, 1278), (606, 1282), (622, 1325), (606, 1332)], flag=[(583, 1215), (600, 1222), (637, 1250), (636, 1262), (612, 1290), (596, 1268)])),
    corte_real=dict(folds=[[(558, 1398), (552, 1440), (550, 1488)], [(566, 1400), (562, 1445), (560, 1480)], [(598, 1366), (605, 1400), (600, 1430)], [(612, 1375), (620, 1410), (612, 1436)], [(592, 1436), (600, 1450), (612, 1442)], [(586, 1452), (598, 1468), (610, 1462)], [(572, 1392), (578, 1440)], [(575, 1445), (572, 1490)], [(569, 1402), (577, 1402)], [(570, 1414), (578, 1414)], [(548, 1492), (566, 1478)]],
        panels=dict(front=[(556, 1392), (572, 1398), (570, 1440), (566, 1478), (548, 1492), (545, 1450), (550, 1415)], sleeve=[(592, 1362), (618, 1372), (628, 1420), (615, 1440), (595, 1432), (588, 1400)], drop=[(590, 1432), (612, 1440), (608, 1470), (585, 1478), (580, 1450)], collar=[(575, 1348), (598, 1352), (590, 1368), (578, 1362)], skirt=[(582, 1478), (610, 1470), (615, 1500), (580, 1500)])),
    afonso_sousa=dict(folds=[[(662, 1398), (700, 1395)], [(664, 1404), (702, 1402)], [(668, 1418), (690, 1452)], [(672, 1505), (678, 1540)], [(688, 1502), (694, 1545)], [(662, 1410), (662, 1440)], [(628, 1482), (655, 1480)], [(630, 1500), (655, 1500)], [(668, 1530), (680, 1560), (705, 1545)], [(680, 1470), (700, 1450)]],
        panels=dict(chest=[(662, 1410), (700, 1408), (700, 1450), (680, 1470), (662, 1440)], scarf=[(658, 1392), (700, 1388), (705, 1408), (662, 1410)], drop=[(662, 1505), (700, 1500), (705, 1545), (680, 1560), (668, 1530)], mail=[(628, 1482), (655, 1480), (655, 1500), (630, 1500)], banner=[(648, 1292), (700, 1306), (690, 1352), (653, 1334)])))
FACES = dict(afonso_v=dict(nose=.8, big=.94, brow=.005, socket=.004, cheek=.002, bone=.004, jaww=1.1, chin=.005, fold=.002), gama=dict(nose=1., big=1.2, long=.004, hollow=.003, brow=.006, socket=.004), baldaia=dict(nose=1., big=1., jaww=1.08, chin=.005, brow=.004, socket=.003, bone=.003, hollow=.002), cabral=dict(nose=1.05, long=.005, low=.006, big=.97, hollow=.004, brow=.005, socket=.003),
    magalhaes=dict(nose=1.05, brow=.006, socket=.002, big=.94, jaww=1.12, fold=.001, chin=.005, bone=.003, hollow=.001, long=.003), coelho=dict(hollow=.004, bone=.005, big=1.1, cheekw=.96), corte_real=dict(nose=1.05, long=.004, low=.003, jaww=1.02, big=.98, brow=.005, socket=.003, bone=.004, hollow=.003, chin=.004), afonso_sousa=dict(nose=1.0, low=.004, jaww=1.06, big=.92, brow=.006, socket=.003, bone=.005, hollow=.002, chin=.005, fold=.002))      # each man his own face: age, nose, jaw
def face(G): return dict(FACE, **FACES[G.name])
HEAD = (0, .085, .02)      # the middle of a head, from between the eyes
GRIP = (1.2, 1.4, .9)      # fingers closed round a grip

DU = dict(afonso_v=-.35, gama=-.1, baldaia=.35, cabral=.75, magalhaes=.3, coelho=.55, corte_real=.05, afonso_sousa=.5)      # metres nearer the east than figs.py guessed: the feet stand near the edge of the ramp
def seat(G, M, dirs):
    """Where the hips have to be so that the middle of the head lands on its pixel of the photo, and how far from the axis the head then is (metres)."""
    u = G.spot['head'][0] + DU[G.name]; b, W = person('male', 1., (0, 0, 1), *dirs, {}, {}, FACE, (), 1.08)[1:]; return A(0, 0, 1) + G.see(M['head'], u) - W(b.to('head', b.eye + A(*HEAD))), u
def inside(G, p, m=.45):
    """The point moved inwards until it is m metres inside the edge of the ramp: no foot or knee hangs over it."""
    P = G.world(p); P[0] = min(P[0], edge(min(P[1], 0)) - m); return G.local(P)
def step(G, M, hip, t='R', fwd=0., pick=None, inw=None):
    """The leg that steps up: the knee one thigh from the hip on its pixel, the sole flat on the ramp under it (fwd further up the ramp) and inside the edge. The ankle is read off the photo where its pixel is marked and meets the ramp."""
    h = hip + A(.092 if t == 'L' else -.092, 0, 0)
    import os
    if os.environ.get('FIG_DBG') and 'ankle' + t in M:
        for nk in (True, False):
            k_ = G.reach(M['knee' + t], h, .404, nk)
            for na in (True, False): a_ = G.reach(M['ankle' + t], k_, .387, na); P = G.world(a_); print(f'  knee near {nk}, ankle near {na}: ankle {P[2] - deck(min(P[1], 0)):.2f} m above the ramp, {edge(min(P[1], 0)) - P[0]:.2f} inside; knee {edge(min(G.world(k_)[1], 0)) - G.world(k_)[0]:.2f} inside')
    if pick: kn = G.reach(M['knee' + t], h, .404, pick[0]); an = G.reach(M['ankle' + t], kn, .387, pick[1]); an[2] = max(an[2], G.ground(an[0], an[1]) + .095); return an, kn - (h + an) / 2      # knee and ankle both on their pixels: pick = which of the two depths of each (nearer the camera or not); FIG_DBG=1 prints the four choices
    kn = G.reach(M['knee' + t], h, .404); an = foot(G, M['ankle' + t]) if 'ankle' + t in M and inw is None else None; an = kn + G.way((-1, 0, 0)) * inw if inw else an;      # inw: the foot stands that far further in than the knee (the shin slants), where the ankle pixel would put the foot inside the neighbour
    an = inside(G, kn + G.way((0, -1, 0)) * fwd if an is None else an + G.way((0, -1, 0)) * fwd * bool(inw), .3); an[2] = G.ground(an[0], an[1]) + .095; return an, kn - (h + an) / 2
def foot(G, px, lift=.095):
    """Where the ankle of a pixel stands on the ramp: the point of its ray that is one ankle height above the ramp, or None when the ray never comes that low inside the edge."""
    us = np.arange(0, 7, .05); P = np.array([G.world(G.see(px, u)) for u in us]); f = P[:, 2] - deck(np.minimum(P[:, 1], 0)) - lift * G.k; i = np.nonzero((np.diff(np.sign(f)) != 0) & (us[:-1] < edge(np.minimum(P[:-1, 1], 0))))[0]; return G.see(px, us[i[0]]) if len(i) else None
def back(G, x, y=.08): return A(x, y, G.ground(x, y) + .09), (x, -1, .1), (2 * x, -1, -.1)      # the leg that stands behind
def tunic(G, hem=.42, grow=.022, flare=(.26, .21), t=None, belt=True, k=.03):
    """Tunic with a crisp, undercut hem instead of a bag: trunk() shaped on its own and cut straight. t = the leg that steps up ('L' or 'R'): the cloth fans from that hip over the thigh and hangs from it, down to the hem."""
    c = (G.J('thighL') + G.J('thighR')) / 2; L = G.layer(c - A(.75, .75, hem + .3), G.J('neck') + A(.75, .75, .15)); trunk(G, hem + .1, grow, flare, 0, 0., belt, 0., k, L=L, over=0); L.add(ell(c - UP * (hem + .5), (.7, .7, .5)), .004, sub=True)
    if t:
        hp, kn = G.J('thigh' + t), G.J('shin' + t); u = unit(kn - hp); e0 = kn - u * .02; e1 = c - UP * (hem - .03) + (hp - c) * 1.4
        for q in np.linspace(0, 1, 4): e = e0 + (e1 - e0) * q; L.add(tube([hp - u * .03 + UP * .02, (hp + e) / 2, e + unit(e - hp) * .1], [.075 + grow, .07 + grow, .068 + grow]), .02)
    return G.merge(L, .012)
def mass(G, w=.24, t=.17):
    """Stone under the figure, from the hips to the ramp, set back behind the legs: no air under a figure, the row is one block."""
    c = (G.J('thighL') + G.J('thighR')) / 2 + G.way((-1, 0, 0)) * .06; return G.T([c, (c[0], c[1], (c[2] + G.ground(c[0], c[1])) / 2), (c[0], c[1], G.ground(c[0], c[1]) - .05)], [w * .8, w, w * 1.1], [t * .8, t, t * 1.1], G.way((1, 0, 0)), k=.03)
def arms5(G, c, x, y, n, d=.075, r=.03, rim=None):
    """The arms of Portugal as simple relief that reads from 10 m: five small shields in a cross on the face of a board (c = middle of the face, x and y across and up it, n out of it); rim = (half width, half height) of a raised border."""
    c, x, y, n = A(*c), unit(x), unit(y), unit(n)
    for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): q = c + x * i * d + y * j * d * 1.15; G.T([q + y * r * .5, q - y * r * .2, q - y * r * .9], [r, r, r * .35], .014, n, k=.003)
    if rim:
        w, h = rim; K = [c + x * a * w + y * b * h for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; [G.T([K[i], K[(i + 1) % 4]], .016, .012, n, k=.003) for i in range(4)]
def sheet(G, t='R', th=.085, k=.02):
    """The big sheet of cloth that hangs from the thigh that steps up, back and down to the foot behind: no gap between the legs."""
    hp, kn = G.J('thigh' + t), G.J('shin' + t); b = G.J('foot' + ('L' if t == 'R' else 'R')); a = (hp + kn) / 2; L = np.linalg.norm(kn - hp); return G.T([a, (a + b) / 2, b], [L * .5, L * .42, .15], th, unit(np.cross(kn - hp, b - a)), k=k)
def sole(G, t):
    """A thick sole under a foot that the photo puts a little above the ramp of the model (up to 15 cm)."""
    a, b = G.J('foot' + t), G.toe(t); d = unit((b - a) * (1, 1, 0)); g = G.ground(*((a + b) / 2)[:2]); z = a[2] - .08
    if z - g > .015: G.T([A(a[0], a[1], (z + g) / 2) - d * .05, A(b[0], b[1], (z + g) / 2) + d * .03], .058, (z - g) / 2 + .012, UP, k=.006)
def gown(G, hip, grow=.03, flare=(.27, .21), t='R'):
    """The plain mass the cloth is carved from: a slim body of cloth from the shoulders down to the ramp, tight over the thigh that steps up, and the sheet between the legs."""
    trunk(G, hip[2] - G.ground(hip[0], hip[1] + .1) + .03, grow, flare, depth=0, belt=False, lean=.02, k=.012)
    if t: sheet(G, t)
def cloths(G, th={}, fade={}, wd={}, skip=()):
    """Lay the panels and carve the valleys traced on photo 1 (CARVE): th = thickness by panel name (default .018), fade = sides that die away by panel name, wd = (width, depth, taper) by number of the fold."""
    C = CARVE[G.name]
    for n, q in C['panels'].items():
        if n in skip: continue
        try: G.lay(q, th.get(n, .018), fade.get(n, ()))
        except AssertionError as e: print('  lay leaves out', n, e, flush=True)
    trace(G, (), [(q,) + tuple(wd.get(i, (.05, .022))) for i, q in enumerate(C['folds']) if ('f%d' % i) not in skip])
def ragged(G, length, n=9, seed=0):
    """Uneven ends for combed hair: small bites out of its lower edge, so it is no helmet."""
    r = np.random.default_rng(seed)
    for a in np.linspace(-1.9, 1.9, n): G.E(G.H((.105 * np.sin(a), .095 + .1 * np.cos(a), -length - r.uniform(-.002, .012))), (.012, .012, r.uniform(.01, .022)), .004, G.Rh, sub=True)      # only at the sides and the back
def hang(G, lines, w=.035, h=.022, low=(0, 0, -1)): [fold(G, q, w, h, low) for q in lines]      # several carved folds
def marks(G, M, **j):
    G.mark('head', M['head'], G.H(HEAD))
    for n, p in j.items(): G.mark(n, M[n], p)
    import os
    if os.environ.get('FIG_DBG'):      # where the feet and the hips are: metres inside the edge of the ramp, metres above it
        for n in ('pelvis', 'footL', 'footR', 'shinL', 'shinR'): P = G.world(G.J(n)); print(f'  {n}: u {P[0]:.2f}, {edge(min(P[1], 0)) - P[0]:.2f} inside the edge, {P[2] - deck(min(P[1], 0)):.2f} above the ramp')
def fold(G, pts, w=.03, h=.02, low=(0, 0, -1), v=.6, n=10, reach=.07):
    """One carved fold as relief in the surface that is there (no tube laid on it): along pts (pulled onto the surface) the stone rises by h over a half width w,
    gently on one side, steeply on the side that faces `low`, with a valley v * h deep right beside the crest: the dark line that makes a fold read from far. It starts and ends at nothing."""
    f4 = np.float32; Q = G.hug(spline(np.asarray(pts, float), n), 0.); N = G.grad(Q); T = np.gradient(Q, axis=0); S = np.cross(T, N); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; S *= np.where(S @ unit(A(*low)) < 0, -1, 1)[:, None]
    t = np.linspace(0, 1, len(Q)); H = (np.interp(t, np.linspace(0, 1, np.size(h)), np.ravel(h)) * np.sin(np.pi * t) ** .5).astype(f4); W = np.interp(t, np.linspace(0, 1, np.size(w)), np.ravel(w)).astype(f4)
    for g in [G.F] + [q[2] for q in G.fine]:
        sl, X = g.box(Q.min(0), Q.max(0), 3.2 * float(W.max()) + .01); d = g.d[sl]
        if 0 in d.shape: continue
        best = np.full(d.shape, 1e9, f4); idx = np.zeros(d.shape, np.int16)
        for i, q in enumerate(Q): r2 = (X[0] - f4(q[0])) ** 2 + (X[1] - f4(q[1])) ** 2 + (X[2] - f4(q[2])) ** 2; k = r2 < best; best[k] = r2[k]; idx[k] = i
        rel = [X[c] - Q[:, c].astype(f4)[idx] for c in range(3)]; a = sum(rel[c] * S[:, c].astype(f4)[idx] for c in range(3)) / W[idx]; bn = sum(rel[c] * N[:, c].astype(f4)[idx] for c in range(3))
        d -= (H[idx] * (np.where(a < 0, np.exp(-(a / 1.5) ** 2), np.exp(-(a / .6) ** 2)) - v * np.exp(-((a - 1.15) / .55) ** 2)) * smooth(reach, reach * .5, np.abs(bn))).astype(f4)
def slab(G, c, x, y, hw, hh, t=.03, k=.004, **kw):
    """A flat board: centre c, half width hw along x, half height hh along y, half thickness t."""
    c, x, y = A(*c), unit(x), unit(y); return G.T([c - y * (hh - hw * .0), c + y * hh], hw, t, np.cross(x, y), k=k, **kw)

def heed(G, want):
    """Where the light mesh keeps its triangles: want = [(centre, radius, 0 to 1)], written as a slope into the field that finish() reads its weights from."""
    for c, r, s in want: c = A(*c); sl, X = G.W_.box(c - r, c + r, 0); G.W_.d[sl] += (.6 * s * (X[2] - c[2]) * smooth(r, r * .75, np.sqrt(sum((x - q) ** 2 for x, q in zip(X, c))))).astype(np.float32)
class Bits(list):
    """Small hard-edged things (straps, overlapping plates, relief) as light meshes of their own, sunk into the figure: the grid would round them and the light mesh would lose them. Each = (corners, triangles, normals, shade factor), figure units."""
    def loft(s, R, soft=True, dark=None, ends=False):
        """Skin over rings of points (rings x points x 3), a hard edge at every ring; soft = round along the rings, else flat facets. dark = shade factor per strip between two rings."""
        R = np.asarray(R, float); k, m = R.shape[:2]; c = R.mean(1)[:, None]; R1 = np.roll(R, -1, 1); C = np.cross(R1[1:] - R[:-1], R1[:-1] - R[1:]); C *= np.sign((C * (R[1:] + R[:-1] + R1[1:] + R1[:-1] - 2 * c[1:] - 2 * c[:-1])).sum())      # one side for the whole skin: outwards
        for i in range(k - 1):
            a, b, a1, b1 = R[i], R[i + 1], R1[i], R1[i + 1]; n = C[i] / (np.linalg.norm(C[i], axis=1, keepdims=True) + 1e-12)
            if soft: q = n + np.roll(n, 1, 0); q /= np.linalg.norm(q, axis=1, keepdims=True) + 1e-12; V = np.vstack([a, b]); Nn = np.vstack([q, q]); j = np.arange(m); jn = (j + 1) % m; F = np.vstack([np.c_[j, jn, jn + m], np.c_[j, jn + m, j + m]])
            else: V = np.stack([a, a1, b1, b], 1).reshape(-1, 3); Nn = np.repeat(n, 4, 0); o = 4 * np.arange(m)[:, None]; F = np.vstack([o + (0, 1, 2), o + (0, 2, 3)])
            s.put(V, F, Nn, 1 if dark is None else dark[i])
        if ends:
            for q, o in ((R[0], R[1]), (R[-1], R[-2])): n = np.cross(q[1] - q[0], q[2] - q[0]); n = unit(n) * np.sign(n @ (q.mean(0) - o.mean(0))); s.put(q, np.array([(0, x, x + 1) for x in range(1, m - 1)]), np.repeat(n[None], m, 0), 1)
        return s
    def put(s, V, F, N, w):      # every triangle turned to the side its normals show
        T = V[F]; g = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * N[F].sum(1)).sum(1) < 0; F = F.copy(); F[g] = F[g][:, ::-1]; s.append((V, F, N, w))
    def turned(s, a, b, prof, n=18, dark=None):
        """A turned band round the line a to b: prof = (share of the way, radius) from ring to ring."""
        a, b = A(*a), A(*b); x = unit(np.cross(b - a, (.3, .2, 1.))); y = np.cross(unit(b - a), x); w = np.linspace(0, 2 * np.pi, n, endpoint=False); C = np.cos(w)[:, None] * x + np.sin(w)[:, None] * y; return s.loft([a + (b - a) * q + C * r for q, r in prof], True, dark)
    def strap(s, a, b, r, h=.010, n=18): return s.turned(a, b, [(0, r - .012), (0, r + h), (1, r + h), (1, r - .012)], n, [.55, 1, .55])
    def lames(s, a, b, r, m, h=.014, n=18):
        """m plates that overlap like tiles: each rises to its lower edge, then a dark step. r = radius at a and at b."""
        P = []; R = lambda q: r[0] + (r[1] - r[0]) * q
        for i in range(m): P += [(i / m, R(i / m)), ((i + .82) / m, R((i + .82) / m) + h), ((i + 1) / m, R((i + 1) / m) + h * .75), ((i + 1) / m, R((i + 1) / m) - (0 if i < m - 1 else .02))]
        P = [(0, R(0) - .025), P[0]] + [q for i in range(m) for q in P[4 * i + 1:4 * i + 4]]; return s.turned(a, b, P, n, [.6] + [1, .8, .4] * m)
    def ridge(s, P, n, w, h):
        """A chiselled ridge along points on a face with normal n: w = half width, h = height (one number or one per point)."""
        P = np.asarray(P, float); T = np.gradient(P, axis=0); n = unit(n); w, h = (np.broadcast_to(q, len(P)) for q in (w, h)); R = [[p - unit(np.cross(n, t)) * a - n * .012, p + n * b, p + unit(np.cross(n, t)) * a - n * .012] for p, t, a, b in zip(P, T, w, h)]; return s.loft(R, False, ends=True)
    def block(s, O, n, h, top=.8):
        """A raised block: its outline on the face, h high along n, the top smaller than the foot."""
        O = np.asarray(O, float); n = unit(n); c = O.mean(0); return s.loft([O - n * .015, c + (O - c) * top + n * h], False, [.8], True)
    def finish(s, G, fin, tris, share=.45):
        """G.finish, then these pieces are added to its file, shaded like the stone next to them. Its first, unweighted lightening stops at three times as many triangles, so that thin edges are still there when the weights of heed() decide."""
        from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
        g = fin.__globals__; old = g['slim']; g['slim'] = lambda v, t, n: old(v, t, 3 * n if n > 15000 else n); k = sum(len(b[1]) for b in s)
        try: _, raw = fin(tris - k, share)
        finally: g['slim'] = old
        p = g['HERE'] / f'cache/fig_{G.name}.npz'; d = dict(np.load(p)); _, l = np.unique(d['v'].round(4), axis=0, return_inverse=True); q = l.ravel()[d['f']]; l = connected_components(coo_matrix((np.ones(2 * len(q)), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(l.max() + 1,) * 2))[1]; d['f'] = d['f'][np.bincount(l[q[:, 0]])[l[q[:, 0]]] > 40]; off = np.cumsum([len(d['v'])] + [len(b[0]) for b in s]); V = np.vstack([b[0] for b in s]); V[:, 2] = np.maximum(V[:, 2], [G.ground(*q[:2]) - .012 for q in V]); V = G.world(V); N = np.vstack([b[2] for b in s]) @ G.R.T; w = np.concatenate([np.full(len(b[0]), b[3]) for b in s]); i = cKDTree(d['v']).query(V + N * .06, 4)[1]
        d.update(v=np.vstack([d['v'], V]).astype(np.float32), n=np.vstack([d['n'], N]).astype(np.float32), ao=np.r_[d['ao'], np.clip(np.maximum(d['ao'][i].mean(1), .45) * w, 0, 1)].astype(np.float32), f=np.vstack([d['f']] + [b[1] + o for b, o in zip(s, off)]).astype(np.uint32)); assert np.isfinite(d['v']).all(); np.savez_compressed(p, **d); return len(d['f']), raw
def afonso_v(G):
    """King Afonso V: a young knight in plate armour on his knees towards the prow, both hands on a great sword that stands before him;
    the tall curved shield behind his right arm carries the arms of Portugal, Prince Henry's left hand lies on its rim."""
    from functools import partial
    M = MARKS['afonso_v']; G.size(4.2, 57); g, S = G.ground, G.see; E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); Nw = -Pw; mid = lambda a, b, f=.5: a + (b - a) * f; w_ = lambda u, v, z: G.local((u, v, z))      # E = towards the walker, Pw = the prow, Nw = away from it; w_ = a point of the monument
    D = stance(-.05, G.way((.10, -1, -.02)), .06, .12); D = D[:3] + ((D[3][0], UP + Nw * .45),) + D[4:]; hip, u = seat(G, M, D); top, tip = S((294.5, 1303), u + .95), S((306, 1443), u + 1.05); tip[2] = g(*tip[:2]) - .01; d = unit(tip - top); bl = lambda y: mid(top, tip, (y - 1303) / 140.)      # the sword, by the height in the photo
    flat = lambda q: unit(q - d * (q @ d)); hR, hL, pR = flat(Nw + E * .10), flat(Pw + E * .22), flat(-E); pL = unit(np.cross(hL, d)); pL = pL * np.sign(pL @ -E); wR, wL = bl(1337) - hR * .098 - pR * .044, bl(1368) - hL * .098 - pL * .046
    R, L = hip + A(-.092, 0, 0), hip + A(.092, 0, 0); kr = S((224, 1398), 1.72); kr[2] = g(*kr[:2]) + .088; ar = kr + G.way((.16, 1, -.446)) * .42; ar[2] = g(*ar[:2]) + .066
    al = ar - E * .13; al[2] = g(*al[:2]) + .066      # his left leg lies behind the right one, under the skirt of mail; the leg with the greave beside him is Gama's
    G.body(hip, D, {-1: arm(wR, Pw * .8 - UP * .8 + E * .25, hR, pR, (0, 0, 0), (0, 0)), 1: arm(wL, Nw * .8 - UP * .7 + E * .3, hL, pL, (0, 0, 0), (0, 0))}, {1: (al, kr - (R + ar) / 2, G.way((0, 1, -.5))), -1: (ar, kr - (R + ar) / 2, G.way((0, 1, -.5)))},
        grow=1.08, fat=STONE, pad=.10, reach=[top + UP * .05, tip - UP * .05, w_(1., -21.65, 9.9), w_(1.6, -21.6, 6.3), w_(2.3, -17.5, 6.)], face=face(G), balls=[(mid(wR, wL) + (hR + hL) * .0 + Nw * .0 + pR * .03, .185), (S(M['head'], u) - UP * .015 + Nw * .02, .20)]); G.fine.pop(0); G.skin.pop(1)
    B = Bits(); J = G.J; print('  joints', {k: G.px(J(k)).round(0).tolist() + [round(float(G.world(J(k))[0]), 2)] for k in ('upperL', 'foreL', 'handL', 'upperR', 'foreR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR', 'neck', 'spine')}, f"wrists off {np.linalg.norm(J('handR') - wR):.3f} {np.linalg.norm(J('handL') - wL):.3f}")
    [G.E(w + h * .10, .092, .002, sub=True) for w, h in ((wR, hR), (wL, hL))]; N, C, S_, P = J('neck'), J('chest'), J('spine'), J('pelvis'); cf, sd = -G.b.rot_of('chest')[:, 1], G.b.rot_of('chest')[:, 0]; pf = -G.b.rot_of('pelvis')[:, 1]
    G.T([mid(J('thighR'), J('shinR'), .35), J('shinR')], .12, k=.002, sub=True); G.T([J('shinR'), J('footR'), G.toe('R')], .11, k=.002, sub=True); G.T([mid(J('thighL'), J('shinL'), .3), J('shinL'), J('footL'), G.toe('L')], .12, k=.002, sub=True)      # his right leg is longer than a man's: the body's own goes
    # head: calm full lids, the long page cut, a standing collar of steel
    eyes(G); [G.E(G.Q('head', e + A(0, .002, 0)), (.017, .0165, .010), .006, G.Rh) for e in G.b.eyec]; bob(G, length=.128, fringe=.045, side=.005, ear=(64, 96), out=.007, notch=.021, n=24, comb=2.2, seed=11)
    ax = unit(UP + cf * .15 + Nw * .1); f_ = unit(cf - ax * (cf @ ax)); s_ = np.cross(ax, f_); band = lambda z, r: [N + cf * .012 + ax * z + r * (f_ * np.cos(a) + s_ * np.sin(a)) - ax * .03 * np.cos(a) for a in np.radians(np.linspace(14, 346, 25))]; board(G, [band(-.02, .128), band(.05, .112), band(.105, .122)], .024)      # the standing collar, open at the throat
    # trunk: breastplate, waist, a skirt of small rows with a scalloped edge
    G.T([N + (C - N) * .28, mid(N, C, .62), C + (N - C) * .02, mid(C, S_, .7), S_ - UP * .02], [.135, .185, .180, .160, .155], [.095, .135, .142, .125, .120], cf, k=.006); G.T([mid(N, C, .35) + cf * .105, mid(N, C, .8) + cf * .142, C + cf * .148, S_ + cf * .118], .012, k=.02)
    zh = hip[2] - .115; q0, q1 = S_ - UP * .01, A(hip[0], hip[1], zh - .12) + pf * .02; La = G.layer(A(hip[0], hip[1], zh) - .36, S_ + .30); La.add(tube([q0, mid(q0, q1, .45), q1], [.165, .205, .235], [.130, .165, .195], pf, info=True), .002, disp=lambda X, Y, Z, U: -.008 * ((U[0] / .040) % 1)); La.add(ell(A(hip[0], hip[1], zh - .8), .8), .002, sub=True); G.merge(La, .004)
    c = hip + Nw * .13 - E * .05; G.T([c - UP * .02, A(c[0], c[1], g(*c[:2]) - .03)], [.15, .17], .12, E, k=.01)      # stone under his seat, where Gama's leg used to close the gap
    ps = unit(np.cross(UP, pf)); f = (q0[2] - zh) / (q0[2] - q1[2]); c_ = mid(q0, q1, f)
    for a in np.radians(np.arange(-120, 121, 12)): o = unit(ps * np.sin(a) / .222 + pf * np.cos(a) / .184); p = c_ + ps * np.sin(a) * .218 + pf * np.cos(a) * .180; p[2] = zh; e = unit(np.cross(o, UP)) * .021; B.block([p - e + UP * .03, p + e + UP * .03, p + e - UP * .006, p - UP * .040, p - e - UP * .006], o, .010, .85)      # its scalloped edge
    drum(G, S_ + UP * .012, S_ - UP * .030, .001); G.T([S_ + UP * .006, S_ - UP * .024], .170, .134, cf, k=.003); mass(G, .17, .15)
    c = G.hit((315, 1314)); G.E(c, (.026, .012, .007), .002, R=np.stack([sd, cf, unit(np.cross(sd, cf))], 1), sub=True)      # the slot in the plate on his chest
    # arms: cap, four lames, a smooth upper arm, the pointed elbow piece, a forearm that flares, a ring at the wrist
    for t, s in (('L', 1), ('R', -1)):
        sh, el, wr = J('upper' + t), J('fore' + t), J('hand' + t); a, f = unit(el - sh), unit(wr - el); q = lambda x: mid(sh, el, x)
        G.E(sh + UP * .028 - sd * s * .028, (.092, .090, .082), .012); G.T([sh + UP * .02, q(.55), q(.85), el], [.074, .068, .066, .062], k=.006)
        G.T([q(.26), q(.72)], [.084, .074], k=.003); B.lames(q(.20), q(.76), (.093, .083), 4, .010)
        G.T([el - a * .03, el, el + f * .03], [.064, .070, .066], k=.004); drum(G, el - f * .012, el + f * .05, [.088, .076], .002); o = unit(a - f); G.T([el - o * .01, el + o * .060], [.068, .020], k=.004); L2 = np.linalg.norm(wr - el); drum(G, el + f * .035, el + f * (L2 - .035), [.074, .050], .003); B.strap(el + f * (L2 - .055), el + f * (L2 - .036), .049, .008, 14); B.turned(el - f * .014, el + f * .03, [(0, .060), (0, .093), (1, .080), (1, .055)], 16, [.6, 1, .6]); drum(G, wr - f * .03, wr + f * .012, [.040, .046], .003)
        if s > 0: pf_ = sh - sd * .085 + cf * .055 + UP * .02; board(G, G.hug(np.array([sh * .35 + N * .65 + UP * .035 + cf * .03, sh + UP * .08 + cf * .02, sh * .45 + C * .55 + cf * .13 + UP * .10, sh - UP * .05 + cf * .10 - sd * .02]), .008, C).reshape(2, 2, 3), .022)
    # right leg along the ramp: narrow ribs on the thigh between two straps, a round knee piece, the shin lying on the stone
    hp, kn, an = J('thighR') + E * .07, kr, ar; q = lambda x: mid(hp, kn, x); G.T([hp, q(.5), q(.98)], [.084, .082, .080], k=.004); B.lames(q(.14), q(.50), (.086, .086), 7, .009, 16); B.strap(q(.51), q(.56), .086, .014); B.lames(q(.57), q(.74), (.086, .086), 3, .009, 16); B.turned(q(.75), q(.95), [(0, .07), (0, .098), (.12, .098), (.12, .092), (1, .099), (1, .07)], 18, [.5, 1, .6, 1, .6]); G.E(kn, (.094, .094, .092), .004); a = unit(an - kn)
    hR_ = hp; G.T([kn, mid(kn, an, .3), mid(kn, an, .75), an], [.080, .078, .064, .060], k=.004); B.strap(kn + a * .095, kn + a * .112, .080, .008); B.strap(kn + a * .165, kn + a * .180, .078, .007); bk = G.way((.10, 1, -.446)); G.T([an, an + bk * .07 - UP * .005, an + bk * .17 - UP * .012, an + bk * .24 - UP * .012], [.054, .056, .052, .026], [.052, .048, .036, .022], UP, k=.006); B.strap(an - bk * .02, an - bk * .002, .060, .007, 14)
    # the sword: a round pommel with a rim, a fluted grip, two short bent guards, the broad blade with its ridge
    G.E(top, .026, .002); B.turned(top - E * .020, top + E * .026, [(0, .0), (0, .034), (1, .034), (1, .025), (.75, .022), (.75, .0)], 16, [1, 1, 1, .5, .8]); gx = flat(Nw); G.T([bl(1307), bl(1318), bl(1327)], [.016, .026, .034], [.016, .022, .026], pR, k=.003); [G.T([bl(1308) - pR * .016 + gx * e * .010, bl(1317) - pR * .024 + gx * e * .020, bl(1327) - pR * .026 + gx * e * .030], .0065, k=.0015) for e in (-1, -.33, .33, 1)]
    [B.loft([[bl(1322) + gx * s * x + d * (.75 * x + y) - pR * z for y, z in ((-.024, .034), (.018, .030), (.018, -.004), (-.024, -.004))] for x in (.010, .055, .092)], False, ends=True) for s in (1, -1)]
    B.loft([[bl(y) - gx * w, bl(y) + gx * w * .35 - pR * .030, bl(y) + gx * w * 1.05 + pR * .012, bl(y) + pR * .022] for y, w in ((1325, .024), (1345, .027), (1380, .035), (1415, .043), (1444, .048))], False)
    G.T([bl(1324), bl(1441)], .013, k=.002)
    block_hand(G, wR, hR, pR, -d, (.25, 1.35)); block_hand(G, wL, hL, pL, -d, (.25, 1.35))
    # the shield, in metres of the monument: v along the ramp, z = its rim there, u = how far east its face lies at each height
    rim = ((-21.68, 9.80), (-21.52, 9.68), (-21.38, 9.58), (-21.22, 9.64), (-21.06, 9.86), (-20.95, 9.97), (-20.85, 9.97), (-20.72, 9.66), (-20.48, 9.34), (-20.22, 9.14)); vs = np.array([r[0] for r in rim]); ff, rz = spline(np.array(rim), 3).T
    def face_(v, z): s = (v - vs[0]) / (vs[-1] - vs[0]); return np.interp(z, (6.2, 7., 8., 8.6, 9.0, 9.3, 9.6, 9.95), (1.40, 1.36, 1.32, 1.29, 1.22, 1.10, .90, .93)) + .20 * np.sin(np.pi * np.clip(s * .8 + .1, 0, 1)) * np.clip((9.7 - z) / .8, 0, 1) - .10 + .05 * np.clip((z - 9.55) / .42, 0, 1) ** 2 * np.exp(-((v + 20.9) / .17) ** 2)
    pt = lambda v, z, o=0.: w_(face_(v, z) + o, v, z); foot_ = lambda v: float(deck(v)) - .06; board(G, [[pt(v, z0 + (foot_(v) - z0) * t) for v, z0 in zip(ff, rz)] for t in np.linspace(0, 1, 14)], .034)
    G.T([pt(v, z, .0) for v, z in zip(ff, rz)], .018, k=.003); G.T([pt(vs[0], z) for z in np.linspace(9.88, foot_(vs[0]), 9)], .023, k=.003)
    fn = lambda v, z: unit(np.cross(pt(v + .05, z) - pt(v - .05, z), pt(v, z + .05) - pt(v, z - .05))); fn_ = lambda v, z: fn(v, z) * np.sign(fn(v, z) @ E); o_ = .068      # the face itself lies .07 m in front of the board's middle
    tile = lambda v, z, O, h=.016, top=.8: B.block([pt(v + a, z + b, o_) for a, b in O], fn_(v, z), h, top); vine = lambda O, w, h=.013: B.ridge([pt(v, z, o_) for v, z in O], fn_(*O[len(O) // 2]), w, h); cv, cz = -20.90, 8.52
    Rm = np.array([pt(v, z) for v, z in zip(ff, rz)]); Rm = np.vstack([[pt(vs[0], z) for z in np.linspace(foot_(vs[0]), rz[0] - .15, 6)], Rm]); Tm = np.gradient(Rm, axis=0); Tm /= np.linalg.norm(Tm, axis=1)[:, None]; nm = np.array([unit(E - q * (q @ E)) for q in Tm]); im = np.cross(Tm, nm); im = im * np.sign(im[10] @ -UP)
    B.loft([[p + n * .031 - i * .014, p + n * .031 + i * .024, p - n * .026 + i * .024, p - n * .026 - i * .014] for p, n, i in zip(Rm, nm, im)], False)      # the thick rim, square cut
    [tile(cv + i * .34, cz + j * .43, [(-.13, .17), (.13, .17), (.13, -.03), (.07, -.13), (0, -.19), (-.07, -.13), (-.13, -.03)], .018, .85) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]      # the arms of Portugal: five small shields in a cross
    vine([(-21.44, z) for z in np.linspace(9.35, 6.8, 9)], .010); vine([(v, 9.35 - .10 * ((v + 21.) / .44) ** 2) for v in np.linspace(-21.44, -20.55, 7)], .010)
    [tile(-21.545, z, [(-.055, -.10), (.055, -.10), (.055, .10), (.02, .10), (.02, .05), (-.02, .05), (-.02, .10), (-.055, .10)], .014, .85) for z in np.arange(7.1, 9.4, .36)]      # castles on the border
    for (v, z), s in (((-21.24, 7.80), 1), ((-20.56, 7.80), -1), ((-21.20, 9.08), 1), ((-20.62, 9.08), -1)):      # curling leaves of the mantling
        for Q, w in ((((-.12, -.30), (-.10, -.12), (.0, .02), (.11, .02), (.12, -.10), (.04, -.12)), .017), (((-.10, -.12), (-.13, .04), (-.06, .15), (.05, .16)), .015)): S2 = spline(np.array([(v + s * a, z + b) for a, b in Q]), 3); vine(S2, w * np.interp(np.linspace(0, 1, len(S2)), [0, .3, .7, 1], [.4, 1, 1, .35]))
    marks(G, M, handR=G.fist('R'), handL=G.fist('L')); G.finish = partial(B.finish, G, G.finish)
    heed(G, [(w_(1.4, -20.95, 8.3), .33, .5), (w_(1.1, -21.1, 9.7), .14, .6), (mid(J('upperL'), J('foreL'), .4), .16, .8), (J('foreL'), .10, .5), (mid(hR_, kr, .75), .20, .8), (A(hip[0], hip[1], zh) + pf * .16, .16, .6), (ar, .10, .3)])
afonso_v.tris = 15700

def gama(G):
    """Vasco da Gama, the tallest of the front group: chest half towards the walker, stern bearded head in profile to the prow; a wide open coat to the ramp with a broad collar and one big slashed sleeve, under it a laced doublet with a cross on a chain and a skirt to the knee.
    His right leg steps up the ramp in an ornamented greave, the right hand lies open on the cloth over that thigh; the left fist holds the great sword that hangs upright before him. All modelled; nearly every point is a pixel of photo 1 and its metres from the axis."""
    from functools import partial
    M = MARKS['gama']; G.size(4.25, 55); g, S = G.ground, lambda x, y, u: G.see((x, y), u); E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); Nw = -Pw; mid = lambda a, b, f=.5: a + (b - a) * f; Ps = lambda *q: [S(*p) for p in q]
    D = stance(-.03, G.way((.06, -1, .0)), .02, 0.); D = D[:3] + ((D[3][0], UP + Nw * .12),) + D[4:]; hip, u = seat(G, M, D); uk = 2.74
    R, L = hip + A(-.092, 0, 0), hip + A(.092, 0, 0); kn, an = S(335, 1387, uk), S(337.5, 1449, uk - .12); an[2] = g(*an[:2]) + .095; al = S(389, 1456, 2.62); al[2] = g(*al[:2]) + .095
    wL, wR = S(411, 1348.5, 3.02), S(358, 1353, 2.66); hL, pL = unit(S(392, 1345, 3.10) - wL), unit(-E - UP * .15); hR = unit(S(374.5, 1374.5, 2.92) - wR); pR = unit(-UP * .75 - E * .55 + Nw * .1)
    G.body(hip, D, {-1: arm(wR, Pw * .9 - UP * .3 - E * .2, hR, pR, (0, 0, 0), (0, 0)), 1: arm(wL, Nw * .8 - UP * .5 - E * .2, hL, pL, (0, 0, 0), (0, 0))}, {-1: (an, kn - (R + an) / 2, G.way((-.10, -1, .43))), 1: (al, A(0, -1, 0), G.way((.75, -.6, -.1)))},
        grow=1.08, fat=STONE, pad=.10, reach=Ps((335, 1490, 3.1), (350, 1450, 1.0), (445, 1470, 1.0), (448, 1300, 1.2), (394, 1484, 3.3)), face=face(G), balls=[(S(384, 1356, 2.9), .205), (S(396, 1261, u), .215)]); G.fine.pop(0); G.skin.pop(1)
    B = Bits(); J = G.J; N, C, S_, P = J('neck'), J('chest'), J('spine'), J('pelvis'); cf, sd = -G.b.rot_of('chest')[:, 1], G.b.rot_of('chest')[:, 0]
    print('  joints', {k: G.px(J(k)).round(0).tolist() + [round(float(G.world(J(k))[0]), 2)] for k in ('neck', 'chest', 'spine', 'pelvis', 'upperL', 'foreL', 'handL', 'upperR', 'foreR', 'handR', 'thighL', 'shinL', 'footL', 'thighR', 'shinR', 'footR')}, 'eye', G.px(G.H((0, 0, 0))).round(1), 'chin', G.px(G.H((0, 0, -.11))).round(1))
    [G.E(w + h * .10, .092, .002, sub=True) for w, h in ((wR, hR), (wL, hL))]
    G.T([L - UP * .10, J('shinL'), J('footL'), G.toe('L')], .115, k=.002, sub=True)      # the body's own standing leg goes: it bends out of the cloth
    # head: high forehead, brows, thick strands from the crown, a square beard of separate locks
    eyes(G); hd = lambda *q: [G.H(p) for p in q]; bob(G, length=.076, fringe=.058, side=.03, ear=(62, 100), out=.013, notch=.024, n=18, comb=2.0, seed=12)
    G.T(hd((0, .034, -.075), (0, .016, -.108), (0, .002, -.142), (0, .000, -.168)), [.060, .054, .040, .018], [.046, .040, .032, .016], G.H((0, -1, 0)) - G.H((0, 0, 0)), k=.004)
    for q in np.radians((-160, -125, -95, -60, 60, 95, 125, 160)): G.carve([G.H((r_ * np.sin(q), .092 - 1.15 * r_ * np.cos(q), z + .012)) for r_, z in ((.032, .096), (.062, .080), (.084, .050), (.092, .02 if abs(q) > 1.8 else .040))], .022, .013, (.25, .05), .3)
    for s in (1, -1): [G.T(hd(*[(s * x, y, z) for x, y, z in q]), [.010, .017, .018, .009], k=.0015) for q in (((.080, .098, .030), (.090, .104, -.012), (.088, .096, -.036), (.078, .078, -.056)), ((.080, .124, .035), (.090, .130, -.015), (.086, .124, -.048), (.074, .106, -.074)), ((.070, .150, .035), (.080, .155, -.020), (.076, .150, -.058), (.062, .132, -.086)))]      # the locks that sweep down and forward behind the ear
    for s in (1, -1):
        G.T(hd((s * .070, .078, .004), (s * .068, .068, -.035), (s * .060, .050, -.075), (s * .044, .036, -.112)), [.014, .020, .022, .013], k=.002); G.T(hd((s * .058, .052, -.045), (s * .054, .032, -.080), (s * .040, .016, -.115), (s * .026, .008, -.155)), [.012, .019, .018, .009], k=.0015)
        G.T(hd((s * .036, .006, -.075), (s * .030, -.004, -.100), (s * .020, -.008, -.140), (s * .012, -.006, -.176)), [.013, .017, .016, .008], k=.0015); G.T(hd((s * .003, -.024, -.046), (s * .020, -.018, -.054), (s * .034, -.002, -.072), (s * .040, .006, -.094)), [.007, .010, .010, .005], k=.0015)
        G.T(hd((s * .008, -.014, .012), (s * .024, -.014, .019), (s * .042, -.002, .016)), [.006, .008, .005], k=.004)
    G.T(hd((0, -.012, -.082), (0, -.016, -.105), (0, -.014, -.145), (0, -.008, -.182)), [.008, .013, .012, .005], k=.0015)
    G.T(Ps((397, 1288, 2.02), (392, 1300, 2.15), (389.5, 1322, 2.30), (389, 1344, 2.32), (391, 1360, 2.28)), [.075, .115, .118, .100, .110], [.075, .092, .100, .098, .105], E, k=.008)      # the doublet, flat in front
    G.T([mid(N, C, .10), mid(N, C, .45), C, mid(C, S_, .6), S_ - UP * .04], [.120, .172, .172, .152, .150], [.085, .122, .132, .122, .122], cf, k=.008)
    c = hip - E * .10; G.T([c, A(c[0], c[1], g(*c[:2]) - .04)], [.12, .14], [.10, .10], E, k=.02)      # stone under him, behind the legs
    # the coat below the shoulders: rings at eight heights of the photo, from the right front edge round the back to the left one
    rows = [(1298, ((372, 2.30), (366, 2.15), (366, 1.90), (375, 1.62), (392, 1.48), (410, 1.48), (424, 1.62), (430, 1.88), (425, 2.20), (414, 2.42), (405, 2.55))),
            (1322, ((376, 2.55), (367, 2.35), (364, 2.00), (371, 1.60), (388, 1.38), (408, 1.36), (424, 1.55), (431, 1.90), (426, 2.30), (414, 2.52), (404, 2.62))),
            (1346, ((377, 2.55), (368, 2.40), (362, 2.05), (367, 1.60), (386, 1.30), (408, 1.28), (426, 1.50), (433, 1.95), (427, 2.45), (417, 2.68), (408, 2.80))),
            (1372, ((376, 2.35), (366, 2.25), (356, 2.02), (358, 1.55), (380, 1.20), (406, 1.17), (428, 1.40), (437, 1.95), (429, 2.52), (417, 2.80), (405.5, 2.94))),
            (1405, ((375, 2.25), (364, 2.22), (350, 2.08), (350, 1.55), (375, 1.12), (405, 1.08), (430, 1.33), (441, 1.95), (432, 2.60), (415, 2.90), (398.5, 3.04))),
            (1440, ((375, 2.30), (363, 2.28), (348, 2.14), (345, 1.55), (372, 1.05), (405, 1.02), (433, 1.28), (445, 1.95), (435, 2.65), (416, 2.92), (398, 3.05)))]
    K_ = np.array([[S(x, y, q) for x, q in r] for y, r in rows]); low = K_[-1].copy(); low[:, 2] = [g(*q[:2]) + e for q, e in zip(low, (.085, .070, .04, -.03, -.03, -.03, -.03, -.03, -.03, -.02, -.02))]; K_ = np.concatenate([K_, low[None]]); n_ = 61; t = np.linspace(0, 10, n_)
    W_ = np.array([spline(r, 6) for r in K_]); assert W_.shape[1] == n_; W_ = np.stack([spline(W_[:, j], 4) for j in range(n_)], 1); f = np.linspace(0, 1, len(W_))[:, None]; c_ = W_.mean(1, keepdims=True); out = (W_ - c_) * (1, 1, 0); out /= np.linalg.norm(out, axis=2, keepdims=True)
    deep = sum(-d * np.exp(-((t - a) / w) ** 2 * np.where(t < a, 1, 3)) for a, w, d in ((.9, .30, .045), (1.75, .30, .055), (2.7, .4, .06), (3.7, .4, .05), (5., .45, .06), (6.2, .4, .05), (7.3, .4, .06), (8.3, .35, .045), (9.15, .25, .02)))      # valleys: gentle on one side, steep on the other
    W_ = W_ + out * (deep[None] * smooth(.25, .8, f))[..., None]; board(G, W_, .032)
    G.T(W_[:, 0], .020, k=.003); G.T(W_[:, -1], .021, k=.003)
    # raised thigh and the skirt over it: far side, lap, ridge, half way, hem
    G.T([R + UP * .02, mid(R, kn, .5), kn + UP * .0], [.085, .080, .070], k=.01); G.T([hip + UP * .03, S(391, 1385, 2.5)], [.17, .16], [.13, .12], cf, k=.01)
    hem = Ps((325.5, 1382, uk + .02), (330.5, 1377.8, uk + .22), (336.5, 1382, uk + .34), (344, 1393, uk + .38), (352, 1405, uk + .37), (362, 1415.5, uk + .33), (371, 1422, uk + .30), (381, 1425.5, uk + .28), (391, 1425.5, 2.98), (402, 1424, 2.90), (413, 1421, 2.66), (422, 1418, 2.25))
    rid = Ps((328, 1378.5, uk - .16), (331.5, 1375.2, uk - .04), (338, 1373, uk + .08), (346, 1372, uk + .14), (354, 1371.8, uk + .15), (364, 1373, uk + .13), (374, 1372, uk + .10), (382, 1369, 2.80), (391, 1367, 2.84), (401, 1366, 2.78), (411, 1365, 2.58), (419, 1364, 2.20))
    lap = Ps((331, 1378, uk - .46), (335, 1375, uk - .44), (341, 1372, uk - .46), (349, 1369.5, uk - .48), (358, 1366, 2.22), (367, 1361, 2.26), (376, 1356.5, 2.46), (383, 1354, 2.62), (391, 1353, 2.66), (400, 1353, 2.60), (409, 1353, 2.42), (416, 1353, 2.15))
    far = [p - UP * d for p, d in zip(lap, (.10, .11, .12, .13, .12, .10, .02, -.01, -.01, -.01, -.01, -.01))]
    H, R_, Lp, Fr = (spline(np.array(v), 4) for v in (hem, rid, lap, far)); m1 = mid(R_, H, .35) + E * .012; m2 = mid(R_, H, .70) + E * .004; i = np.arange(len(H)) / 4; dent = -E * (.030 * np.exp(-((i - 4.6) / .35) ** 2) + .022 * np.exp(-((i - 2.9) / .3) ** 2))[:, None]
    board(G, np.stack([Fr, Lp, mid(Lp, R_) + UP * .006, R_, m1 + dent * .5, m2 + dent, H], 0), .034); G.T(H, [.021] * len(H), k=.0015); G.T(H[3:] * .86 + (R_ * .14)[3:] + E * .010, .010, k=.0015)
    # the flat pleat beside the scabbard
    pl = np.array([[S(x + dx * (1 + .012 * (y - 1366)), y, 2.99 + q + .0015 * (y - 1366)) for dx, q in ((-5.2, -.10), (-4.4, .05), (-2.2, .10), (0, .04), (2.2, .10), (4.4, .05), (5.2, -.10))] for x, y in ((384.5, 1366), (384, 1385), (383.7, 1405), (383.8, 1426))]); board(G, pl, .034)
    greave(G, B, kn, an, E, 'R')
    G.T([L, S(390, 1410, 2.55), S(389.5, 1432, 2.58), S(388.5, 1444, 2.6), S(389, 1458, 2.62)], [.09, .068, .060, .066, .046], k=.004); G.T([al + UP * .02, al - UP * .03], [.050, .056], k=.004); toe = G.toe('L'); ft = unit(toe - al); G.T([A(q[0], q[1], g(*q[:2]) + e) for q, e in ((al - ft * .05, .045), (mid(al, toe), .045), (toe + ft * .03, .028))], [.054, .058, .034], [.05, .045, .028], UP, k=.006)
    # left: the big slashed sleeve, a gathered puff below the elbow, a plain cuff
    G.T(Ps((423, 1296, 2.00), (426, 1306, 2.08), (428, 1318, 2.18), (430, 1328, 2.36), (428, 1337, 2.56)), [.078, .100, .105, .085, .06], [.075, .095, .10, .085, .06], E, k=.006)
    for q, w in ((((420, 1293, 2.14), (415.5, 1305, 2.34), (414, 1318, 2.47), (416, 1330, 2.64), (426, 1337, 2.70)), (5, 8, 9, 7.5, 4)), (((420.5, 1291, 2.12), (425, 1303, 2.40), (428, 1314, 2.55), (432, 1324, 2.62), (434, 1333, 2.62)), (3, 4.8, 5.2, 4, 3)), (((427, 1289.5, 1.92), (437, 1300, 2.14), (440, 1313, 2.28), (438.5, 1325, 2.40), (435, 1334, 2.48)), (6, 8, 8.5, 7, 4))): G.T(Ps(*q), A(*w) / 155, A(*w) / 135, E, k=.002)      # three lobes with deep slits between them
    G.T([S(428, 1338, 2.60), S(423, 1347, 2.86), S(415, 1348.6, 2.99)], [.055, .050, .044], k=.004)
    for q in np.linspace(0, 2 * np.pi, 9)[:-1]: a = S(429, 1346, 2.76); b = S(417.5, 1348.5, 2.97); x = unit(np.cross(b - a, UP)); y = np.cross(unit(b - a), x); o = x * np.cos(q) + y * np.sin(q); G.T([a + o * .038, mid(a, b) + o * .060, b + o * .042], [.012, .022, .012], k=.001)
    drum(G, S(417.5, 1348.5, 2.97), S(410.2, 1348.3, 3.03), [.054, .050], .002); drum(G, S(411, 1348.3, 3.02), S(406, 1347.5, 3.05), [.040, .038], .002)
    G.carve(((405, 1312), (411, 1322), (421, 1331)), .055, .026, (.15, .06), .45)
    # right: in the shade, elbow towards the prow
    G.T([S(379, 1299, 1.80), S(374, 1311, 1.80), S(363, 1326, 1.88), S(355, 1338, 2.06), S(354.5, 1348, 2.36)], [.055, .062, .072, .070, .056], [.07, .075, .08, .075, .056], E, k=.006); drum(G, S(354, 1346.5, 2.40), S(357.5, 1353, 2.55), [.056, .050], .002)
    # broad collar: from the nape over the left shoulder, down beside the lace; its outer edge stands off the sleeve
    rim = lambda *q: spline(np.array(Ps(*q)), 4); ci = rim((415, 1281, 1.50), (415, 1283, 1.92), (405, 1290, 2.34), (397.5, 1301, 2.60), (395, 1317, 2.72), (396.5, 1336, 2.76)); co = rim((437, 1295, 1.42), (433.5, 1286.5, 1.90), (417, 1287.5, 2.42), (407.5, 1299, 2.70), (401.5, 1315, 2.84), (402.5, 1333, 2.86)); board(G, np.stack([ci, mid(ci, co) + UP * .012 + E * .012, co, co - E * .045 - UP * .012]), .038); G.T(co[4:], .021, k=.002)
    ri = rim((404, 1278, 1.64), (391, 1281, 1.86), (383, 1286, 2.20), (380.2, 1300, 2.60), (378.5, 1318, 2.78), (374.5, 1339, 2.82)); ro = rim((396, 1290, 1.60), (381, 1289, 1.84), (371, 1291, 2.12), (364.5, 1305, 2.48), (363.5, 1321, 2.60), (373, 1339, 2.80)); board(G, np.stack([ri - E * .06, ri, mid(ri, ro) + E * .004, ro, ro - E * .06]), .034); G.T(ri, .021, k=.002)
    G.T([S(361.5, 1318, 2.54), S(367, 1319.5, 2.66)], .020, k=.003)
    G.T(ro[4:-2], .019, k=.002); [G.T(Ps(*q), A(*w) / 155, A(*w) / 140, E, k=.002) for q, w in ((((376, 1303, 1.62), (363, 1320, 1.62), (353, 1337, 1.84), (353, 1347, 2.2)), (5, 8, 7, 3)), (((374, 1306, 2.02), (364, 1323, 2.10), (357, 1338, 2.24), (356, 1347, 2.42)), (4, 7, 6, 3)))]; [G.carve(Ps(*q), .075, .036, (.15, .1), .4) for q in (((366, 1307, 1.75), (353, 1323, 1.80), (349, 1337, 2.02)), ((370, 1307, 1.40), (357, 1324, 1.45), (348, 1340, 1.80)))]      # two lobes of the right sleeve
    board(G, [Ps((375.5, 1432, 2.34), (375, 1447, 2.40), (374.5, 1461, 2.42)), Ps((370, 1438, 2.48), (364, 1446, 2.52), (371.5, 1460, 2.46))], .034)      # the corner of the coat turned back behind the raised leg
    ax = unit(UP + cf * .10 + Pw * .06); f_ = unit(Pw + E * .5); f_ = unit(f_ - ax * (f_ @ ax)); s_ = np.cross(ax, f_); band = lambda z, r: [N + ax * (z + .008) + r * (f_ * np.cos(a) + s_ * np.sin(a)) for a in np.radians(np.linspace(22, 338, 25))]; board(G, [band(-.02, .122), band(.04, .110), band(.082, .120)], .024)
    # chain with a cross, eyelets of the lace, the seam below
    pt = lambda x, y: G.hit((x, y)); xs = unit(S(398, 1320, 2.6) - S(384, 1320, 2.6)); fr = unit(np.cross(xs, UP)); fr = fr * np.sign(fr @ E)
    for q in (((381.5, 1291), (384, 1299), (386.5, 1307), (388, 1312)), ((396, 1291), (394, 1299), (391, 1307), (388.8, 1312))): B.ridge(spline(np.array([pt(*v) for v in q]), 3) + fr * .003, fr, .0085, .015)
    c = pt(388, 1318.5) + fr * .004; [B.block([c + xs * a + UP * b for a, b in o], fr, .020, .9) for o in (((-.010, .042), (.010, .042), (.010, -.050), (-.010, -.050)), ((-.032, .016), (.032, .016), (.032, -.004), (-.032, -.004)))]
    B.ridge(np.array([pt(x, y) for x, y in ((388.3, 1327), (388.7, 1334), (389, 1341))]) + fr * .002, fr, .007, .012); [B.ridge(np.array([pt(x + s * o, y - o * .5) for o in (0, 2, 4)]) + fr * .002, fr, .006, .012) for x, s in ((386, -1), (391.5, 1)) for y in (1298, 1303, 1328, 1333, 1338)]
    drum(G, S_ + UP * .025, S_ - UP * .02, .001)
    block_hand(G, wL, hL, pL, UP, (.45, 1.25)); block_hand(G, wR, hR, pR, unit(np.cross(hR, pR)) * np.sign(np.cross(hR, pR) @ E), (.10, .15))
    # buckle of the belt; the sword: grip through the fist, a guard of two S-curves over two volutes, a scabbard with scalloped edges
    c = pt(381, 1346) + fr * .002; B.block([c + xs * a + UP * b for a, b in ((-.020, .032), (.022, .032), (.022, -.032), (-.020, -.032))], fr, .018, .85); [B.block([c + xs * a + UP * b for a, b in ((-.026, z + .006), (.028, z + .006), (.028, z - .006), (-.026, z - .006))], fr, .030, .8) for z in (.026, .0, -.026)]; w = np.linspace(-.6, 4.6, 9); c = pt(381, 1337.5); G.T([c + (xs * np.cos(q) + UP * np.sin(q)) * .020 + fr * .002 for q in w], .008, k=.001)
    gc = wL + hL * .100 + pL * .036 + E * .012; tip = S(394.3, 1482, 3.30); d = unit(tip - gc); top = gc - d * .085; gx = unit(Nw - d * (Nw @ d)); fo = np.cross(gx, d); fo = fo * np.sign(fo @ E); y0, y1 = G.px(gc)[1], 1482.; bl = lambda y, x=0., o=0.: gc + (tip - gc) * ((y - y0) / (y1 - y0)) + gx * x / 155.7 + fo * o
    G.T([top, bl(1356)], .017, k=.002); G.E(top, .030, .002)
    G.T(spline(np.array([bl(y, x, .035 + .01 * (abs(x) < 6)) for x, y in ((-15.5, 1357.8), (-13, 1360.4), (-8.5, 1359.2), (-4, 1356.6), (0, 1357.6), (4, 1355.6), (8.5, 1354.8), (13, 1357.6), (17, 1358.8), (20, 1356.8))]), 4), .0125, k=.0015)
    for s in (1, -1): w = np.linspace(0, 1, 15); rr = 4.6 - 3.0 * w; an_ = 1.9 - 7.2 * w; G.T([bl(1357.5, s * .6, .036)] + [bl(1364 - r_ * np.sin(q), s * (6 - r_ * np.cos(q) * 1.), .036) for r_, q in zip(rr, an_ + np.pi * .0)], .0088, k=.001)
    G.T([bl(1358, 0, .030), bl(1364, 0, .036), bl(1370, 0, .024)], [.018, .024, .012], .014, fo, k=.002)
    ys = np.arange(1366, 1481.6, 1.5); B.loft([[bl(y, 155.7 * w * a, o + .022) for a, o in ((-1, .0), (-.72, .026), (-.25, .012), (0, .024), (.25, .012), (.72, .026), (1, .0), (.9, -.05), (-.9, -.05))] for y, w in zip(ys, (.0315 - .005 * (ys - 1366) / 116) * (1 + .16 * (np.abs(np.sin((ys - 1366) / 6. * np.pi)) - .6)))], False)
    heed(G, [(S(384, 1261, 2.3), .10, .8), (S(388, 1350, 3.0), .16, .6), (S(367, 1366, 2.7), .11, .5), (S(425, 1312, 2.6), .16, .4), (mid(kn, an, .1), .12, .6), (S(388, 1312, 2.6), .12, .6)])
    marks(G, M, handR=G.fist('R'), handL=G.fist('L')); G.finish = partial(B.finish, G, G.finish, share=.58)
gama.tris = 15700
def greave(G, B, kn, an, E, t):
    """The ornamented greave of the raised leg: scalloped top, bands, two rows of small tiles, a flat pointed shoe."""
    mid = lambda a, b, f=.5: a + (b - a) * f; g = G.ground; toe = G.toe(t); G.T([an - UP * .02, toe + unit(toe - an) * .03], .086, k=.002, sub=True)
    a = unit(an - kn); G.E(kn, .080, .004); q = lambda x: mid(kn, an, x); G.T([kn, q(.25), q(.5), q(.8), q(.97)], [.072, .066, .068, .054, .050], k=.004)
    B.turned(q(.07), q(.21), [(0, .06), (0, .088), (1, .083), (1, .06)], 16, [.7, 1, .5]); x = unit(np.cross(a, E)); y = np.cross(a, x); y = y * np.sign(y @ E); on = lambda f, b, r: q(f) + (x * np.cos(b) + y * np.sin(b)) * r; bs = lambda *v: [(b, x * np.cos(b) + y * np.sin(b)) for b in np.radians(np.arange(*v))]
    [B.block([on(.08, b - .17, .083), on(.02, b - .17, .082), on(-.035, b, .082), on(.02, b + .17, .082), on(.08, b + .17, .083)], o, .012, .8) for b, o in bs(-25, 206, 28)]      # the points of the knee piece
    B.strap(q(.31), q(.335), .070, .010, 16); B.strap(q(.52), q(.545), .068, .010, 16); [B.block([on(f - .03, b - .10, .067), on(f + .03, b - .10, .067), on(f + .03, b + .10, .067), on(f - .03, b + .10, .067)], o, .011, .75) for f in (.385, .47) for b, o in bs(-10, 191, 25)]; ft = unit(toe - an); B.strap(q(.84), q(.88), .054, .010, 14)
    G.T([q(.9), an - UP * .03], .052, k=.004); G.T([an - ft * .035 - UP * .045, mid(an, toe) - UP * .030, toe - UP * .012, toe + ft * .045 - UP * .008], [.052, .056, .046, .014], [.055, .042, .024, .012], UP, k=.012); G.T([A(p[0], p[1], g(p[0], p[1]) + .010) for p in (an - ft * .04, mid(an, toe), toe + ft * .035)], [.054, .058, .030], [.034, .034, .024], UP, k=.012)

def baldaia(G):
    """Afonso Baldaia in the back row: head in profile to the prow, clean-shaven, smooth crown with a lip over the forehead and long page hair in broad separate strands swept back over the ear to below the jaw; a gown with a standing collar and a few folds from the neck,
    plain down to the ramp. Seen between Gama and Cabral only down to the shoulders (photo 1; photo 54 shows the head from his front)."""
    from functools import partial
    M = MARKS['baldaia']; G.size(4.25, 30); D = stance(0, G.way((.05, -1, .0)), .13); hip, u = seat(G, M, D); g, S = G.ground, lambda x, y, q: G.see((x, y), q); b = {d: hip + A(d * .09, .03, 0) for d in (1, -1)}
    legs = {d: (A(p[0], p[1], g(*p[:2]) + .095), (0, -1, .1), (d * .2, -1, 0)) for d, p in b.items()}
    G.body(hip, D, {d: arm(hip + A(d * .20, -.02, -.03), (d * .5, 1, -.2), (0, -.2, -1), (-d, 0, 0)) for d in (1, -1)}, legs, face=face(G), balls=[(S(460, 1273, u), .36)], fat=(('neck', 1.1),), pad=.10); G.fine.pop(0); G.skin.pop(1); print('  u %.2f' % u)
    N = G.J('neck'); hh = G.H((0, .085, 0)); print('  neck px', G.px(N).round(1), 'shoulder px', G.px(G.J('upperL')).round(1), 'eyes px', G.px(G.H((0, 0, 0))).round(1), 'z above ramp %.2f' % (N[2] - g(*N[:2])))
    ax = unit(UP + (hh - N) * (.5, .5, 0)); c0 = N + UP * .035 + unit((hh - N) * (1, 1, 0)) * .012; ck = lambda X, Y, Z: (lambda q: np.maximum(np.abs(sum(q[i] * ax[i] for i in range(3)) - .010) - .032, .066 - np.sqrt(np.maximum(sum(c * c for c in q) - sum(q[i] * ax[i] for i in range(3)) ** 2, 1e-9))))((X - c0[0], Y - c0[1], Z - c0[2])); G.add((c0 - .3, c0 + .3, lambda X, Y, Z: np.maximum(ck(X, Y, Z), np.sqrt((X - c0[0]) ** 2 + (Y - c0[1]) ** 2 + (Z - c0[2]) ** 2) - .28)), .008, sub=True)      # room for the collar
    # face: full lids, a hard brow, a firm closed mouth
    G.E(G.H((0, .09, .092 + .4)), .4, .02, sub=True); print('  crown px', G.px(G.H((0, .09, .1))).round(1), 'chin px', G.px(G.H((0, .0, -.115))).round(1)); eyes(G); hd = lambda *q: [G.H(p) for p in q]; b_ = G.b.big
    for s in (1, -1): G.T(hd((s * .010, -.012, .013), (s * .026, -.013, .019), (s * .045, .000, .015)), [.005, .007, .004], k=.005)
    # hair: a low core, a lip over the forehead, broad strands from the crown swept back behind the cheek
    zs, wx, wy = (.047, .010, -.030, -.080, -.130, -.165), (.069, .071, .073, .077, .081, .080), (.096, .097, .097, .098, .100, .098)
    def sk(a, z, o=.004): c = np.sqrt(max(1 - max(z - .047, 0) ** 2 / .060 ** 2, 0)); x, y = (np.interp(-min(z, .047), [-q for q in zs], w) * c + o * max(c, .3) for w in (wx, wy)); return x * b_ * np.sin(a), .092 - y * b_ * np.cos(a), z + o * (1 - c)      # a point on the hair, a = radians from the nose
    H_ = G.layer(hh - .33, hh + .33); H_.add(tube([G.H((0, .092, z)) for z in zs], A(*wx) * b_, A(*wy) * b_, G.Rh[:, 1], 5), .01); H_.E(G.H((0, .09, .503)), .4, .03, sub=True)
    for y, z, w, h in ((-.105, -.10, .152, .150), (-.02, -.13, .085, .115), (.01, -.20, .095, .10)): H_.add(tube(hd((-.3, y, z), (.3, y, z)), h, w, G.H((0, 1, 0)) - G.H((0, 0, 0))), .004, sub=True)      # forehead, cheek, jaw and throat stay free
    G.merge(H_, .004)
    Rt = G.Rh; q = np.linspace(0, 1, 11); cuts = []
    for s in (1, -1):
        for a0, a1, z1 in ((.86, 1.71, -.15), (1.25, 1.93, -.17), (1.72, 2.19, -.18), (2.17, 2.47, -.18), (2.62, 2.77, -.18)): z = .085 - (.085 - z1) * q ** 1.15; a = a0 + (a1 - a0) * smooth(0, .95, q); cuts.append((s, [G.H(sk(s * v, zz, .021)) for v, zz, p in zip(a, z, q)]))      # the valleys between the strands
        for a0, a1, z1, w, o in ((.32, 1.46, -.100, .0175, .013), (.68, 1.62, -.130, .0165, .008), (1.02, 1.80, -.146, .0175, .016), (1.50, 2.06, -.156, .0185, .015), (1.93, 2.32, -.162, .0175, .008), (2.40, 2.62, -.166, .0195, .017), (2.85, 2.92, -.168, .021, .009)):
            z = .100 - (.100 - z1) * q ** 1.25; a = a0 + (a1 - a0) * smooth(.12, .95, q); P = np.array([sk(s * v, zz, (o + .004) * smooth(.1, .6, p) - .004) for v, zz, p in zip(a, z, q)]); n = np.array([Rt @ A(s * np.sin(v), -np.cos(v), .8 * smooth(.05, .11, zz)) for v, zz in zip(a, z)])
            G.T([G.H(p) for p in P], w * b_ * np.array([.6, .85, 1, 1.05, 1.05, 1.05, 1.05, 1.05, 1., .85, .5]), b_ * np.array([.008, .010, .011, .012, .013, .014, .014, .014, .013, .011, .007]), n, k=.0015)
    for s, P in cuts: G.T(P, np.array([.003, .006, .009, .010, .011, .011, .011, .011, .011, .011, .011]), k=.002, sub=True)
    lip = [sk(v, z, .009) for v, z in ((-.95, .010), (-.75, .032), (-.5, .046), (-.25, .054), (0, .056), (.25, .054), (.5, .046), (.75, .032), (.95, .010))]; G.T([G.H(p) for p in lip], .015 * b_, .012 * b_, G.Rh[:, 1], k=.012)
    # collar: a closed standing band
    f_ = unit(A(.2, -1, 0) - ax * (A(.2, -1, 0) @ ax)); s_ = np.cross(ax, f_); band = lambda z, r: [c0 + ax * z + r * (f_ * np.cos(a) + s_ * np.sin(a)) for a in np.radians(np.linspace(0, 360, 29))]; board(G, [band(-.04, .100), band(.004, .096), band(.040, .102)], .021, .002)
    # gown: rings from the collar over the shoulders to the ramp, folds that break off sharply below the neck
    t = np.radians(np.linspace(0, 360, 73)); Rg = [(-.004, .092, .092, .078), (-.022, .135, .112, .104), (-.050, .205, .135, .125), (-.115, .262, .150, .140), (-.23, .280, .160, .155), (-.45, .270, .165, .165), (-.80, .275, .175, .175)]
    W_ = np.array([[N + A(h * np.sin(v), .012 - (f if np.cos(v) > 0 else k) * np.cos(v), z) for v in t] for z, h, f, k in Rg]); lo = W_[-1] + (W_[-1] - N) * (.10, .10, 0); lo[:, 2] = [g(*p[:2]) - .015 for p in lo]; W_ = np.concatenate([W_, lo[None]]); W_ = np.stack([spline(W_[:, j], 5) for j in range(W_.shape[1])], 1); r_ = np.linspace(0, 7, len(W_))[:, None]
    out = (W_ - N) * (1, 1, 0); out /= np.linalg.norm(out, axis=2, keepdims=True) + 1e-9; e_ = lambda d, w: np.where(d < 0, np.exp(-(d / w) ** 2), np.exp(-(d / (.3 * w)) ** 2)); dg = lambda a: (np.degrees(t)[None] - a + 180) % 360 - 180
    bow = sum(h * e_(sg * dg(a + b * (r_ - 1)), 26.) * smooth(.8, 2.2, r_) * smooth(end, end - 2, r_) for a, b, h, end, sg in ((38, 5, .050, 6, 1), (78, 4, .052, 5, 1), (125, -3, .050, 6, -1), (170, 0, .028, 6, 1), (-38, -5, .050, 6, -1), (-82, -4, .052, 5, -1), (-125, 3, .050, 6, 1))); W_ = W_ + out * bow[..., None]
    G.T([N - UP * z for z in (.17, .20, .25, .5, .8, 1.1)], [.225, .25, .268, .258, .264, .28], [.12, .135, .15, .16, .168, .172], A(0, 1, 0), k=.03); board(G, W_, .034)
    B = Bits(); p = c0 + f_ * .098; B.turned(p, p + f_ * .024, [(0, .013), (.8, .013), (1, .008), (1, .001)], 10)      # the button of the collar
    marks(G, M); fe = np.array(hd((.032, -.004, .0), (-.032, -.004, .0), (.032, -.008, .012), (-.032, -.008, .012), (0, -.03, -.03), (0, -.02, -.05))); fe = np.vstack([fe] + [spline(np.array(P), 4) for s, P in cuts if s > 0]); G.finish = partial(keen, G, B, G.finish, fe, .68)
baldaia.tris = 8000

def stepper(G, M, turn, D, arms, fwd=0., reach=(), pick=None, inw=None, size=4.25, rear=(.10, .08), **kw):
    """The body of a man with his right foot up the ramp: seated by the head, the knee on its pixel, both soles on the ramp and inside its edge. arms(hip, u) -> the two arms; rear = where the foot behind stands, from the hips."""
    G.size(size, turn); hip, u = seat(G, M, D); an, pole = step(G, M, hip, 'R', fwd, pick, inw); b = back(G, hip[0] + rear[0], hip[1] + rear[1]); G.body(hip, D, arms(hip, u), {-1: (an, pole, G.way((0, -1, .46))), 1: (inside(G, b[0]),) + b[1:]}, reach=[r(u) for r in reach], face=face(G), **{k: v(u) if callable(v) else v for k, v in kw.items()}); return hip, u      # kw = more for G.body (grow, fat, balls, pad); a function is asked with u

def cabral(G):
    """Pedro Álvares Cabral: head in profile to the prow, page cut, a long beard in strands down to the chest; a tunic to the knee with a standing collar and a round yoke whose lower edge is cut like battlements, full plain sleeves with a cuff,
    a flat book held to the chest in the right hand, right leg up the ramp, bare below the skirt, in a low shoe with a high pointed heel. All modelled; nearly every point is a pixel of photo 1 and its metres from the axis (photos 52 and 54 show the rest)."""
    from functools import partial
    M = MARKS['cabral']; G.size(4.25, 60); g, S = G.ground, lambda x, y, u: G.see((x, y), u); E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); Nw = -Pw; mid = lambda a, b, f=.5: a + (b - a) * f; Ps = lambda *q: [S(*p) for p in q]; sp = lambda q, n=4: spline(np.array(Ps(*q)), n)
    D = stance(.02, G.way((.07, -1, .0)), .0); hip, u = seat(G, M, D); R, L = hip + A(-.092, 0, 0), hip + A(.092, 0, 0)
    kn, an = S(400, 1419, 3.40), S(411, 1476, 3.36); an[2] = max(an[2], g(*an[:2]) + .085); al = S(452, 1478, 2.8); al[2] = g(*al[:2]) + .095
    wR = S(450.5, 1367.5, 3.72); hR = unit(S(466, 1357.5, 3.80) - wR); pR = -E; wL = S(480, 1386, 3.05)
    print('  thigh %.3f shin %.3f' % (np.linalg.norm(kn - R), np.linalg.norm(an - kn)), 'hip px', G.px(hip).round(0), 'u %.2f' % u)
    G.body(hip, D, {-1: arm(wR, Pw * .9 - UP * .4, hR, pR, (0, 0, 0), (0, 0)), 1: arm(wL, Nw * .8 - UP * .5, unit(Pw + E * .2), -E, (0, 0, 0), (0, 0))}, {-1: (an, kn - (R + an) / 2, G.way((.02, -1, .43))), 1: (al, A(0, -1, 0), G.way((.3, -1, .4)))},
        grow=1.08, fat=STONE, pad=.10, reach=Ps((380, 1480, 3.4), (420, 1400, 3.95), (498, 1330, 2.6), (425, 1492, 2.7), (490, 1480, 2.8)), face=face(G), balls=[(S(458, 1327, 3.30), .42), (S(417, 1444, 3.4), .325)]); G.fine.pop(0); G.skin.pop(1)      # two wide fine fields that just touch at the lap: the whole visible figure is crisp
    B = Bits(); J = G.J; G.E(wR + hR * .10, .092, .002, sub=True); G.T([mid(L, J('shinL'), .35), J('shinL'), J('footL'), G.toe('L')], .125, k=.002, sub=True)      # the soft right hand and the hidden left leg of the body go
    ax = unit(UP + Pw * .42 + E * .05); N = S(478, 1320, 3.02); ck = lambda X, Y, Z: (lambda q: np.maximum(np.abs(sum(q[i] * ax[i] for i in range(3)) - .040) - .055, .062 - np.sqrt(np.maximum(sum(c * c for c in q) - sum(q[i] * ax[i] for i in range(3)) ** 2, 1e-9))))((X - N[0], Y - N[1], Z - N[2])); G.add((N - .34, N + .34, lambda X, Y, Z: np.maximum(ck(X, Y, Z), np.sqrt((X - N[0]) ** 2 + (Y - N[1]) ** 2 + (Z - N[2]) ** 2) - .32)), .008, sub=True)      # the body's sloping shoulders make room for the collar
    # head: a low crown, thick strands from the crown down, a swept fringe, long strands before the ear, a heavy lock behind it
    G.E(G.H((0, .09, (.104 + .4))), .4, .03, sub=True); eyes(G); hd = lambda *q: [G.H(p) for p in q]; b_ = G.b.big; zs, wx, wy = (.060, .052, .036, .010, -.030, -.085, -.112), (.056, .064, .072, .077, .079, .080, .070), (.076, .086, .095, .099, .097, .092, .080)
    def sk(a, z, o=.004): c = np.sqrt(max(1 - max(z - .064, 0) ** 2 / .052 ** 2, 0)); o = (o + .010 * smooth(1.1, .5, abs(a)) * smooth(.10, .05, z)) / max(c, .3); return (np.interp(-z, [-q for q in zs], wx) + o) * b_ * np.sin(a) * c, .092 - (np.interp(-z, [-q for q in zs], wy) + o) * b_ * np.cos(a) * c, z      # a point on the hair, a = radians from the nose
    H_ = G.layer(G.H((0, .08, 0)) - .3, G.H((0, .08, 0)) + .3); H_.add(tube([G.H((0, .092, z)) for z in zs], A(*wx) * b_, A(*wy) * b_, G.Rh[:, 1], 5), .01); H_.add(tube(hd((-.3, -.105, -.10), (.3, -.105, -.10)), .150, .150), .004, sub=True); H_.add(tube(hd((-.3, .055, -.165), (.3, .055, -.165)), .058, .120), .004, sub=True); H_.E(G.H((0, .09, .504)), .4, .02, sub=True); G.merge(H_, .004)      # face, cheeks and the sides of the neck stay free
    rr = np.random.default_rng(5)
    for s in (1, -1):
        for a, z1, w in ((4, .046, .010), (14, .040, .011), (24, .046, .011), (34, .036, .012), (45, .030, .012), (55, .000, .012), (65, -.034, .013), (77, -.026, .013), (112, -.060, .014), (126, -.100, .016), (141, -.108, .016), (156, -.104, .016), (172, -.108, .016)):
            a = np.radians(a + rr.uniform(-2, 2)); z = .110 - (.110 - z1) * np.linspace(0, 1, 9) ** 1.35; G.T(hd(*[sk(s * (a + .10 * np.sin(3 * q)) , v, .001 + .006 * q) for q, v in zip(np.linspace(0, 1, 9), z)]), w * b_ * np.array([.5, .7, .85, 1, 1.05, 1.1, 1.05, .85, .4]), k=.0012)
        G.T(hd(sk(s * 1.60, .045, .004), sk(s * 1.72, .010, .012), sk(s * 1.78, -.035, .016), sk(s * 1.80, -.080, .014), sk(s * 1.66, -.108, .014)), A(.010, .018, .021, .019, .008), k=.002); G.T(hd(sk(s * 1.42, .040, .004), sk(s * 1.50, .012, .012), sk(s * 1.50, -.014, .013), sk(s * 1.58, -.030, .018)), A(.009, .014, .014, .007), k=.002)      # the lock behind the ear and the one over it: only the lobe shows
    # beard: a core, and round it wavy separate strands of unequal length
    bz = (.0, .04, .07, .115, .165, .215, .27); bl, by, bc = (lambda z, q=q: np.interp(-z, bz, q) for q in ((.072, .067, .060, .054, .048, .039, .028), (.034, .036, .042, .046, .046, .043, .034), (.062, .050, .034, .030, .032, .036, .040)))      # half width, half depth and middle of the beard at a height
    G.T(hd(*[(0, bc(z), z) for z in (-.050, -.075, -.115, -.165, -.215)]), [bl(z) - .003 for z in (-.050, -.075, -.115, -.165, -.215)], [by(z) - .003 for z in (-.050, -.075, -.115, -.165, -.215)], G.H((0, -1, 0)) - G.H((0, 0, 0)), k=.004)
    for n, (f, z0, z1) in enumerate(((0, -.074, -.252), (11, -.074, -.232), (22, -.070, -.258), (33, -.062, -.238), (44, -.054, -.262), (55, -.044, -.240), (66, -.034, -.256), (78, -.026, -.236), (90, -.018, -.254), (102, -.010, -.230), (115, -.010, -.246), (130, -.030, -.232))):
        for s in (1, -1)[:1 if n == 0 else 2]:
            q = np.linspace(0, 1, 13); a = s * (np.radians(f) + .10 * np.sin(9 * q + 1.7 * n) * smooth(0, .3, q)); z = z0 + (z1 - z0) * q; o = 1 + (.09, .0)[n % 2] * smooth(.1, .5, q); G.T([G.H((bl(v) * m * np.sin(w), bc(v) - by(v) * m * np.cos(w), v)) for w, v, m in zip(a, z, o)], (.0105, .0088)[n % 2] * np.interp(q, (0, .15, .8, 1), (.5, 1, 1, .3)), k=.0006)
    for s in (1, -1):
        G.T(hd((s * .003, -.024, -.046), (s * .020, -.018, -.054), (s * .036, -.002, -.074), (s * .044, .008, -.110)), [.007, .010, .010, .005], k=.0015); G.T(hd((s * .008, -.014, .012), (s * .024, -.014, .019), (s * .042, -.002, .016)), [.006, .008, .005], k=.004)
    # tunic from the shoulders to the lap: a core and a front skin with a pleat beside the sleeve
    G.T(Ps((470, 1341, 2.97), (467, 1350, 2.99), (466, 1362, 3.0), (466, 1384, 3.0), (464, 1402, 2.98)), [.10, .160, .152, .145, .15], [.07, .112, .118, .098, .10], E, k=.01)
    rows = [(1331, ((439, 2.72), (438, 3.0), (442, 3.30), (448, 3.49), (456, 3.585), (465, 3.61), (475, 3.58), (485, 3.38), (491, 3.14), (492, 2.85))), (1360, ((442, 2.72), (439, 3.0), (441, 3.27), (447, 3.45), (455, 3.55), (464, 3.58), (474, 3.55), (484, 3.40), (490, 3.15), (491, 2.85))),
            (1377, ((443, 2.72), (440, 3.0), (442, 3.23), (448, 3.38), (456, 3.46), (465, 3.48), (475, 3.45), (484, 3.32), (489, 3.10), (490, 2.85))), (1396, ((445, 2.72), (441, 3.0), (442, 3.24), (448, 3.38), (456, 3.45), (465, 3.46), (475, 3.42), (484, 3.28), (489, 3.08), (490, 2.85)))]
    W_ = np.array([sp([(x, y, q) for x, q in r], 6) for y, r in rows]); W_ = np.stack([spline(W_[:, j], 5) for j in range(W_.shape[1])], 1); t = np.linspace(0, 9, W_.shape[1]); out = (W_ - W_.mean(1, keepdims=True)) * (1, 1, 0); out /= np.linalg.norm(out, axis=2, keepdims=True)
    W_ = W_ + out * sum(d * np.exp(-((t - a) / w) ** 2 * np.where(t < a, 1, m_)) for a, w, d, m_ in ((2.05, .3, -.030, 1), (2.65, .30, .022, 1), (3.12, .30, -.034, 4), (6.3, .4, -.028, 3), (7.2, .4, -.03, 2)))[None, :, None]; board(G, W_, .032)
    # yoke: from the collar over the shoulders, its edge cut like battlements
    a_ = np.radians((200, 170, 140, 118, 102, 88, 70, 40, 5, -30))
    y0 = [(478 + 10 * np.cos(a), 1320 + 2. * np.sin(a) - 2.5 * np.cos(a), 3.02 + .27 * np.sin(a)) for a in a_]
    y2 = ((435, 1331, 2.72), (433, 1331.5, 3.02), (437, 1332, 3.32), (445, 1333, 3.52), (454, 1334, 3.62), (464, 1334.8, 3.65), (475, 1334.6, 3.62), (486, 1333, 3.48), (494, 1331, 3.20), (495, 1330, 2.85))
    I, O = sp(y0, 8), sp(y2, 8); ox = np.array([G.px(p)[0] for p in O]); k0 = 8 + int(np.argmin(ox[:14])); k0 = int(np.argmin(ox[:14])); cuts = ((433.6, 438.4), (441, 446.4), (450.4, 457.6), (462, 468), (473, 479), (483.5, 488))      # the teeth, from x to x
    at_ = lambda x: np.interp(x, ox[k0:-10], np.arange(k0, len(ox) - 10)); jj = np.r_[np.arange(0, k0 + .5), [at_(x + e) for c in cuts for x, e in ((c[0], -.12), (c[0], .12), ((c[0] + c[1]) / 2, 0), (c[1], -.12), (c[1], .12))], np.arange(int(at_(489)) + 1, len(O))]; dn = np.r_[np.zeros(k0 + 1), np.tile((0, 1, 1, 1, 0), len(cuts)), np.zeros(len(jj) - k0 - 1 - 5 * len(cuts))]
    row = lambda P: np.stack([np.interp(jj, np.arange(len(P)), P[:, i]) for i in range(3)], 1); I, O = row(I), row(O); up = lambda f, h: mid(I, O, f) + UP * h; board(G, np.stack([I, up(.25, .003), up(.5, .008), up(.75, .010), O + UP * .012, O - UP * .010], 0), .036, .002)
    for c in cuts:
        a, b = (np.array([np.interp(at_(x), jj, O[:, i]) for i in range(3)]) for x in c); n = unit(np.cross(b - a, UP)); n = n * np.sign(n @ (E + Pw * .3)); B.block([a + UP * .008, b + UP * .008, b - UP * .040, a - UP * .040], n, .020, .985); B.block([a - UP * .010 - n * .012, b - UP * .010 - n * .012, b - UP * .040 - n * .012, a - UP * .040 - n * .012], n, .02, 1.)
    # collar: a low standing band, open towards the walker
    f_ = unit(E + Pw * .35); f_ = unit(f_ - ax * (f_ @ ax)); s_ = np.cross(ax, f_); band = lambda z, r: [N + ax * z + r * (f_ * np.cos(a) + s_ * np.sin(a)) for a in np.radians(np.linspace(12, 348, 25))]; board(G, [band(-.03, .092), band(.016, .087), band(.054, .092)], .021, .002)
    # right arm: full sleeve, elbow towards the prow, forearm across the chest, a thin cuff; left arm: behind the next man
    G.T(Ps((441, 1334, 3.02), (436.5, 1345, 3.08), (433, 1358, 3.16), (429.5, 1370, 3.30), (428.5, 1378, 3.38)), [.058, .062, .066, .064, .054], [.075, .085, .09, .085, .06], E, k=.004)
    G.T(Ps((428.5, 1376.5, 3.36), (434, 1375.5, 3.46), (442, 1371, 3.62), (448, 1368, 3.70)), [.066, .068, .053, .042], k=.004); drum(G, S(441.5, 1370.8, 3.62), S(449, 1367.6, 3.705), [.056, .052], .002)
    G.T(Ps((445, 1340, 3.18), (443.5, 1354, 3.24), (442, 1366, 3.32)), [.05, .055, .05], [.07, .075, .07], E, k=.006); G.carve(((421, 1371), (426.5, 1367.5), (431.5, 1366)), .045, .028, (.1, .2), .1); G.carve(((424, 1351), (428, 1356), (432, 1360)), .045, .026, (.1, .2), .1)
    G.T(Ps((491, 1334, 2.95), (494, 1350, 2.95), (493, 1368, 3.02), (482, 1385, 3.10), (474, 1388, 3.2)), [.055, .065, .065, .055, .045], k=.006)
    block_hand(G, wR, hR, pR, UP, (.10, .25))
    # the book: a flat board with a raised frame
    bk = Ps((465, 1337.5, 3.70), (481, 1335, 3.70), (483, 1356, 3.76), (468.5, 1359, 3.76)); X_, Y_ = unit(bk[1] - bk[0]), unit(bk[0] - bk[3]); n = np.cross(X_, Y_); n = n * np.sign(n @ E); q_ = lambda a, b: mid(mid(bk[0], bk[1], a), mid(bk[3], bk[2], a), b); board(G, [[q_(a, b) for a in (0, .5, 1)] for b in (0, .5, 1)], .034, .001)
    for a0, a1, b0, b1 in ((0, .16, 0, 1), (.84, 1, 0, 1), (.16, .84, 0, .14), (.16, .84, .86, 1), (.32, .68, .28, .72)): B.block([q_(a0, b0) + n * .015, q_(a1, b0) + n * .015, q_(a1, b1) + n * .015, q_(a0, b1) + n * .015], n, .022, .94)
    # skirt over the raised thigh
    G.T([R + UP * .01, mid(R, kn, .5), kn], [.095, .085, .066], k=.01)
    far = sp(((394, 1417, 3.02), (398, 1415, 2.98), (404, 1413, 2.96), (411, 1410, 2.94), (419, 1407, 2.92), (427, 1403, 2.90), (436, 1399, 2.86), (446, 1395, 2.84), (456, 1392, 2.82), (467, 1391, 2.82), (479, 1391, 2.82)))
    rid = sp(((393, 1410.5, 3.14), (398, 1407.5, 3.26), (404, 1404, 3.32), (411, 1399.8, 3.35), (419, 1396, 3.36), (427, 1393, 3.36), (436, 1390, 3.35), (446, 1386.5, 3.34), (456, 1384, 3.32), (467, 1383, 3.28), (479, 1384, 3.14)))
    hem = sp(((390.8, 1413, 3.26), (393.5, 1411, 3.46), (398.5, 1411.8, 3.62), (404.5, 1418, 3.68), (411.5, 1427, 3.68), (419, 1435, 3.64), (428, 1441, 3.57), (438, 1445, 3.47), (449, 1447.5, 3.38), (461, 1447.5, 3.26), (474, 1445, 3.06)))
    v = np.linspace(0, 1, 41); i = np.linspace(0, 10, len(hem)); Sk = rid[None] * (1 - v)[:, None, None] + hem[None] * v[:, None, None]; bow = np.sin(np.pi * v ** .8)[:, None] * np.interp(i, (0, 2, 5, 10), (.010, .030, .045, .03))[None]
    edge_ = lambda d, w: np.where(d < 0, np.exp(-(d / w) ** 2), np.exp(-(d / (.28 * w)) ** 2)); V, I_ = v[:, None], i[None]      # a fold that rises gently and breaks off sharply
    bow += .036 * edge_(V - np.interp(i, (3, 5, 7), (.02, .30, .58))[None], .22) * smooth(2.6, 3.4, I_) * smooth(6.2, 5.2, I_) - .014 * np.exp(-((V - np.interp(i, (3, 5, 7), (.10, .37, .65))[None]) / .05) ** 2) * smooth(2.8, 3.6, I_) * smooth(6.2, 5.2, I_)      # the fold from the top of the thigh to the hem
    bow += .026 * smooth(.76, .84, V); bow += .030 * edge_(6.5 - I_, .6) * smooth(.95, .5, V) - .026 * np.exp(-((I_ - 7.5) / .22) ** 2) * smooth(1, .5, V) - .03 * np.exp(-((I_ - 8.6) / .3) ** 2)      # the band along the hem; upright folds at the lap
    nS = np.cross(np.gradient(Sk, axis=0), np.gradient(Sk, axis=1)); nS /= np.linalg.norm(nS, axis=2, keepdims=True) + 1e-9; nS *= np.sign((nS @ E).mean()); board(G, np.concatenate([far[None], mid(far, rid)[None] + UP * .012, Sk + nS * bow[..., None]]), .034); Sf = Sk + nS * bow[..., None]; G.T(Sf[-1], .020, k=.0015); G.T((Sf + nS * .020)[31, 2:], .019, k=.001, sub=True)
    eye_ = np.array(hd((.032, -.004, .0), (-.032, -.004, .0), (.032, -.008, .012), (-.032, -.008, .012), (0, -.03, -.03), (0, -.02, -.05)))
    # what falls behind the raised leg: a longer cloth with its own hem, stone to the ramp behind it
    lo0 = sp(((390.5, 1428, 3.45), (398, 1428, 3.46), (406, 1430, 3.30), (415, 1432, 3.22), (425, 1436, 3.24), (434, 1440, 3.12), (446, 1442, 3.0), (460, 1443, 2.9))); lo1 = sp(((390, 1459, 3.45), (398, 1461, 3.46), (406, 1461, 3.32), (415, 1458, 3.24), (424, 1455.5, 3.30), (434, 1456, 3.18), (446, 1459, 3.02), (460, 1461, 2.9)))
    board(G, [lo0, mid(lo0, lo1), lo1], .034); G.T(lo1, .021, k=.002)
    G.T([S(458, 1398, 2.88), S(452, 1430, 2.70), S(447, 1465, 2.62), S(445, 1492, 2.62)], [.16, .165, .15, .15], [.10, .09, .07, .07], E, k=.01); G.T(Ps((427, 1448, 2.84), (425, 1470, 2.84), (425, 1492, 2.84)), [.07, .07, .075], k=.006)
    # the bare leg: knee cap, strong calf, thin ankle; the low shoe
    G.E(S(398, 1418.5, 3.47), (.058, .058, .062), .02); G.T([kn, S(402, 1431, 3.41), S(408, 1445, 3.38), S(410.5, 1459, 3.36), S(411, 1470, 3.36), an], [.068, .066, .080, .064, .044, .043], k=.004); G.T(Ps((396.5, 1428, 3.52), (400.5, 1445, 3.50), (406, 1462, 3.45)), [.020, .024, .014], k=.02)
    to = S(384, 1479, 3.36); to[2] = g(*to[:2]) + .02; ft = unit(to - an); hl = an - unit(ft * (1, 1, 0)) * .035; z = lambda p, e: A(p[0], p[1], g(*p[:2]) + e)
    G.T([z(hl, .026), z(mid(an, to, .30), .030), z(mid(an, to, .68), .024), z(to, .014)], [.046, .052, .050, .030], [.046, .042, .030, .016], UP, k=.004); drum(G, an - UP * .055, an - UP * .010, [.056, .050], .002); G.T([an + UP * .0 - ft * .045, an + UP * .035 - ft * .062, an + UP * .055 - ft * .075], [.028, .020, .008], [.014, .012, .006], ft, k=.004)
    marks(G, M, handR=G.fist('R'), kneeR=kn, ankleR=an); G.finish = partial(keen, G, B, G.finish, np.vstack([Sf[31, 2:], Sf[-1], Sf[np.rint(np.interp(i[12:27], (3, 5, 7), (.05, .33, .60)) * 40).astype(int), np.arange(12, 27)], O, lo1, eye_]), .88)
cabral.tris = 16000
def keen(G, B, fin, lines, share, tris):
    """B.finish, but the fine fields too are made light in two steps, and near `lines` (points in the figure frame) the mesh stays dense: one plain step would wipe out a groove 5 cm deep."""
    from scipy.spatial import cKDTree
    g = fin.__globals__; old = g['slim']; T = cKDTree(lines)
    def slim_(v, t, n):
        if n < 3000: return old(v, t, n)      # the light copy for the neighbours
        v, t = old(v, t, 3 * n); return thin(v, t, n, 1 + 40 * smooth(.040, .012, T.query(v)[0]))
    g['slim'] = slim_
    try: return B.finish(G, fin, tris, share)
    finally: g['slim'] = old

def drum(G, a, b, r, k=.005):
    """A round band from a to b with flat cut ends (cuff, shoulder cap): a tube's own ends are round. r = one radius or one per end."""
    a, b = A(*a), A(*b); u = unit(b - a); m = np.max(r) + .06; L = G.layer(np.minimum(a, b) - m, np.maximum(a, b) + m); L.add(tube([a - u * .04, b + u * .04], r), .004)
    for p, d in ((a, -u), (b, u)): L.add(ell(p + d * .6, .6), .002, sub=True)
    return G.merge(L, k)
STONE = tuple((n, 1.3) for n in ('thumb', 'index', 'middle', 'ring', 'little')) + (('hand', 1.2), ('neck', 1.12), ('spine', 1.1))      # stone hands are blocks with thick fingers; neck and waist heavier than a living man's
def girth(G, p, out, far=.4):
    """How far the stone reaches from point p towards `out` (the radius of a sleeve round its arm), looked at from outside."""
    out = unit(out); t = G.shoot(A(*p) + out * far, -out)[0]; return far - t if np.isfinite(t) else .09

def board(G, P, th, k=.003, F=None):
    """A stiff sheet of stone through a grid of points (rows x columns x 3), th thick, with flat faces, hard edges where the grid bends and square cut rims."""
    P = np.asarray(P, float); m, n = P.shape[:2]; du, dv = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(dv, du); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; V = np.vstack([(P + N * th / 2).reshape(-1, 3), (P - N * th / 2).reshape(-1, 3)]); i = np.arange(m * n).reshape(m, n); K = m * n
    a = tri(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); rim = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]; nx = np.roll(rim, -1); f = np.vstack([a, a[:, ::-1] + K, np.c_[rim, nx, nx + K], np.c_[rim, nx + K, rim + K]])
    return (F or G).solid(V, f if volume(V, f) > 0 else f[:, ::-1], k)
def block_hand(G, w, h, p, s, bend=(.5, 1.), k=.0015):
    """A hand as stone carvers make it: a block for its back, four clear fingers side by side, a thumb. w = wrist, h = way of the hand, p = out of the palm, s = towards the thumb; bend = knuckle and middle joint, radians."""
    h, s = unit(h), unit(s); p = unit(p - h * (h @ p)); L = G.layer(w - .22, w + .22); way = lambda b: h * np.cos(b) + p * np.sin(b); L.add(tube([w - h * .03, w + h * .045, w + h * .088], [.034, .045, .049], [.027, .023, .019], p), .003)
    for i, q in enumerate((.0375, .0125, -.0125, -.0375)): l = (.92, 1., .95, .8)[i]; a = w + h * .085 + s * q; b = a + way(bend[0]) * .05 * l; L.add(tube([a - h * .01, a, b, b + way(sum(bend)) * .042 * l], [.0108, .0112, .0108, .0098], n=3), k)
    L.add(tube([w + h * .02 + s * .030, w + h * .062 + s * .056 + p * .016, w + h * .112 + s * .052 + p * .030], [.016, .0145, .0125]), .003); return G.merge(L, .002)

def fields(G): return [G.F] + [q[2] for q in G.fine]
def bare(G, old, *prims):
    """Takes the cloth away inside some shapes: there the stone is again what it was in `old` (copies of the fields), the body is never cut."""
    for g, d0 in zip(fields(G), old):
        for lo, hi, fn in prims:
            sl, X = g.box(lo, hi, 0); a = g.d[sl]
            if 0 not in a.shape: a[:] = np.minimum(d0[sl], np.maximum(a, -fn(*X)))
def magalhaes(G):
    """Fernão de Magalhães: page cut in strands from the crown, short full beard, the head in profile towards the prow and bent down; a coat with a stiff open collar, laced with a chain and a cord, shoulder caps, folds from the shoulder to the belt; a ring (the way round the world) held in both hands before him,
    right foot up the ramp in a turned-down boot, one broad cloth over the right forearm, twisted on the lap, over the thigh and down to the ramp in folds with thin edges. All modelled (photos 54 and 52 show the forms, photo 1 the places); points are S(x, y, u) = pixel of photo 1 and metres from the axis."""
    from functools import partial
    M = MARKS['magalhaes']; G.size(4., 60); R_ = .083; c0 = lambda u: G.see(M['ring'], u + .95); E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); e1 = -Pw      # E = towards the walker in the east, Pw = towards the prow; the ring stands in the plane of e1 and UP
    clock = lambda c, deg, r=R_: c + r * (np.cos(np.radians(deg)) * e1 + np.sin(np.radians(deg)) * UP)      # a point on the ring: 0 = towards the north, 90 = top, 180 = towards the prow
    hR, pR = unit(e1 * .85 + E * .5), unit(e1 * .5 - E * .85); hL, pL = unit(-e1 + E * .15), unit(-E - e1 * .15)      # right hand: closed round the rim on the prow side; left hand: a fist under the ring, which rests between its thumb and fingers
    wR, wL = lambda c: clock(c, 184) - hR * .108 - pR * .027, lambda c: clock(c, 270) - UP * .060 - hL * .095 - pL * .012
    arms = lambda hip, u: {-1: arm(wR(c0(u)), (-.8, .4, -.6), hR, pR, (0, 0, 0), (0, 0)), 1: arm(wL(c0(u)), (.8, .3, -.6), hL, pL, (0, 0, 0), (0, 0))}
    hip, u = stepper(G, M, 60, stance(.06, G.way((-.12, -1, -.14)), .12), arms, 0., [lambda u: c0(u) + .12, lambda u: c0(u) - .12], inw=.12, size=4., rear=(-.12, -.06), grow=1.08, fat=STONE, pad=.2, balls=lambda u: [(G.see((499, 1344), 4.10), .45), (G.see((487, 1458), 4.15), .315)])
    G.fine.pop(0); G.skin.pop(1)      # two wide fine fields that just touch at the lap instead of the kit's narrow one round the head: two that overlap draw the skin twice
    J = G.J; c = c0(u); K = J('shinR'); at = lambda x, z, e: K + e1 * x + UP * z + E * e; mid = lambda a, b, f=.5: a + (b - a) * f      # at = a point from the raised knee: x north, z up, e towards the walker
    print(f"  wrists off by {np.linalg.norm(J('handR') - wR(c)):.3f} and {np.linalg.norm(J('handL') - wL(c)):.3f}"); [G.E(w + h * .10, .092, .002, sub=True) for w, h in ((wR(c), hR), (wL(c), hL))]      # the body's own soft hands make room for blocks
    S = lambda x, y, u: G.see((x, y), u); Ps = lambda *q: [S(*p) for p in q]; sp = lambda q, n=4: spline(np.array(Ps(*q)), n); B = Bits(); keep = []; uR, eR, wr = J('upperR'), J('foreR'), J('handR'); hd = lambda *q: [G.H(p) for p in q]
    print('  right arm px', G.px(uR).round(1), G.world(uR)[0].round(2), G.px(eR).round(1), G.world(eR)[0].round(2), G.px(wr).round(1), 'neck', G.px(J('neck')).round(1), G.world(J('neck'))[0].round(2))
    crease = lambda D, w, h, v=.7: h * (np.where(D < 0, np.exp(-(D / w) ** 2), np.exp(-(D / (.32 * w)) ** 2)) - v * np.exp(-((D - .5 * w) / (.28 * w)) ** 2))      # a fold: rises gently, breaks off sharply, a valley right behind the edge (D < 0 = the gentle side)
    def skin(P, folds, out, th, n=(8, 9)):      # cloth through a few points (rows x columns x pixel, pixel, metres), with folds = [((row, column), ...), width, height] on it, in rows and columns of P
        P = np.array([[S(*q) for q in r] for r in P]); m, c = P.shape[:2]; P = np.array([spline(r, n[1]) for r in P]); P = np.stack([spline(P[:, j], n[0]) for j in range(P.shape[1])], 1); v, s = np.meshgrid(np.linspace(0, m - 1, P.shape[0]), np.linspace(0, c - 1, P.shape[1]), indexing='ij')
        N_ = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N_ /= np.linalg.norm(N_, axis=2, keepdims=True) + 1e-9; N_ *= np.sign((N_ @ out).mean()); d = 0
        for q, w, h in folds: q = np.array(q, float); f = np.interp(v, q[:, 0], q[:, 1]); d = d + crease(s - f, w, h) * smooth(q[0, 0] - .5, q[0, 0] + .3, v) * smooth(q[-1, 0] + .5, q[-1, 0] - .3, v); r = np.unique(np.linspace(*np.searchsorted(v[:, 0], q[[0, -1], 0]).clip(0, len(v) - 1), 24).astype(int)); keep.append(P[r, np.rint((f[r, 0] + .3 * w) * n[1]).astype(int).clip(0, P.shape[1] - 1)])
        P = P + N_ * np.broadcast_to(d, v.shape)[..., None]; board(G, P, th, .002); return P
    def tub(C, r, t, folds=(), k=.004, m=40, n=5):      # a sleeve: rings round the line C, r wide and t deep towards the walker; folds = [((share of the way, degrees), ...), width, height], 0 = towards the walker, 90 = below
        C = spline(np.asarray(C, float), n); L = len(C); q = np.linspace(0, 1, L); r, t = (np.interp(q, np.linspace(0, 1, np.size(x)), np.ravel(x)) for x in (r, t)); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); f = E - T_ * (T_ @ E)[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True); o = np.cross(T_, f); o *= np.where(o @ (UP * -1. + Pw * .3) < 0, -1, 1)[:, None]
        a = np.linspace(0, 2 * np.pi, m, endpoint=False); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d = np.zeros((L, m)); Q_, A_ = np.meshgrid(ln, a, indexing='ij'); rm = float(np.mean(r))
        for p, w, h in folds:
            p = np.array([(np.interp(x, q, ln), np.radians(y) * rm) for x, y in p]); best = np.full(d.shape, 9.); D = np.zeros(d.shape); H = np.zeros(d.shape); ll = np.linspace(0, 1, 40); pp = np.stack([np.interp(ll, np.linspace(0, 1, len(p)), p[:, i]) for i in (0, 1)], 1); tt = np.gradient(pp, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True)
            for (x, y), (tx, ty), l in zip(pp, tt, ll): dy = (A_ * rm - y + np.pi * rm) % (2 * np.pi * rm) - np.pi * rm; e = np.hypot(Q_ - x, dy); i = e < best; best[i] = e[i]; D[i] = ((Q_ - x) * -ty + dy * tx)[i]; H[i] = np.sin(np.pi * np.clip(l, .06, .94)) ** .5
            d += crease(D, w, h) * H * smooth(2.2 * w, w, best - np.abs(D) + np.abs(D) * .0)
        sq = (np.abs(np.cos(a)) ** 2.7 + np.abs(np.sin(a)) ** 2.7) ** (-1 / 2.7); P = C[:, None] + (np.cos(a) * sq * (t[:, None] * .96 + d))[..., None] * f[:, None] + (np.sin(a) * sq * (r[:, None] * .96 + d))[..., None] * o[:, None]; V = np.vstack([P.reshape(-1, 3), C[:1], C[-1:]]); i = np.arange(L * m).reshape(L, m); j = np.roll(i, -1, 1); F = tri(np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)); F = np.vstack([F, np.c_[j[0], i[0], np.full(m, L * m)][:, [1, 0, 2]] * 1, np.c_[j[-1], i[-1], np.full(m, L * m + 1)]]); G.solid(V, F if volume(V, F) > 0 else F[:, ::-1], k)
        for p, w, h in folds[:1]: x = np.linspace(p[0][0], p[-1][0], 14); y = np.interp(x, *zip(*p)); keep.append(P[np.rint(x * (L - 1)).astype(int), np.rint(y / 360 * m).astype(int) % m])
    # neck and collar: the body's sloping shoulders make room, a neck with its two cords, one stiff band standing open
    N, S_ = J('neck'), J('spine'); cf = -G.b.rot_of('chest')[:, 1]; sd = G.b.rot_of('chest')[:, 0]; g = unit((G.H((0, 0, -.12)) - N) * (1, 1, 0)); ax = unit(UP + unit(g + cf) * .45); f_ = unit(cf - ax * (cf @ ax)); s_ = np.cross(ax, f_); s_ *= np.sign(s_ @ sd); c_ = N + unit(g + cf) * .03
    ck = lambda X, Y, Z: (lambda q: np.maximum(np.abs(sum(q[i] * ax[i] for i in range(3)) - .020) - .036, .072 - np.sqrt(np.maximum(sum(c * c for c in q) - sum(q[i] * ax[i] for i in range(3)) ** 2, 1e-9))))((X - c_[0], Y - c_[1], Z - c_[2])); G.add((c_ - .3, c_ + .3, lambda X, Y, Z: np.maximum(ck(X, Y, Z), np.sqrt((X - c_[0]) ** 2 + (Y - c_[1]) ** 2 + (Z - c_[2]) ** 2) - .27)), .008, sub=True)
    G.T([G.H((0, .080, -.060)), (G.H((0, .080, -.060)) + c_) / 2, c_ - ax * .03], [.056, .058, .066], k=.012)
    for s in (1, -1): G.T([G.H((s * .060, .075, -.055)), (G.H((s * .060, .075, -.055)) + c_ + f_ * .058 + s_ * s * .014) / 2 + s_ * s * .010, c_ + f_ * .062 + s_ * s * .012 - ax * .02], [.015, .017, .013], k=.010)      # the two cords of the neck
    # head: strands from the crown down, a notched fringe that stands off the forehead, ear free, a heavy flared tail behind it
    eyes(G); [G.E(G.Q('head', e + A(0, .002, 0)), (.017, .0165, .0105), .005, G.Rh) for e in G.b.eyec]
    G.E(G.H((0, .09, .506)), .4, .03, sub=True); b_ = G.b.big; zs, wx, wy = (.060, .052, .036, .010, -.030, -.085, -.112), (.056, .064, .072, .077, .080, .083, .074), (.076, .086, .095, .099, .099, .098, .086)
    def sk(a, z, o=.004): c = np.sqrt(max(1 - max(z - .064, 0) ** 2 / .052 ** 2, 0)); o = (o + .010 * smooth(1.1, .5, abs(a)) * smooth(.10, .05, z)) / max(c, .3); return (np.interp(-z, [-q for q in zs], wx) + o) * b_ * np.sin(a) * c, .092 - (np.interp(-z, [-q for q in zs], wy) + o) * b_ * np.cos(a) * c, z      # a point on the hair, a = radians from the nose
    H_ = G.layer(G.H((0, .08, 0)) - .3, G.H((0, .08, 0)) + .3); H_.add(tube([G.H((0, .092, z)) for z in zs], A(*wx) * b_, A(*wy) * b_, G.Rh[:, 1], 5), .01); H_.add(tube(hd((-.3, -.105, -.10), (.3, -.105, -.10)), .150, .150), .004, sub=True); H_.add(tube(hd((-.3, .055, -.165), (.3, .055, -.165)), .058, .120), .004, sub=True); H_.E(G.H((0, .09, .506)), .4, .02, sub=True); G.merge(H_, .004)
    rr = np.random.default_rng(8)
    for s in (1, -1):
        for a, z1, w in ((5, .052, .0125), (18, .047, .0135), (32, .050, .0135), (46, .043, .0135), (60, .034, .0135), (74, .030, .013), (90, .026, .013), (120, -.098, .0185), (138, -.106, .0185), (156, -.102, .0185), (174, -.108, .018)):
            a = np.radians(a + rr.uniform(-2, 2)); z = .110 - (.110 - z1) * np.linspace(0, 1, 9) ** 1.35; G.T(hd(*[sk(s * (a + .10 * np.sin(3 * q)), v, .001 + .008 * q + .012 * (a > 1.7) * q ** 3) for q, v in zip(np.linspace(0, 1, 9), z)]), w * b_ * np.array([.42, .62, .80, .95, 1.05, 1.1, 1.08, .92, .5]), k=.0008); keep.append(np.array(hd(*[sk(s * (a + .10 * np.sin(3 * q)), v, .012) for q, v in zip(np.linspace(0, 1, 9), z)]))) if s == 1 else None
        G.T(hd(sk(s * 1.76, .046, .004), sk(s * 1.88, .010, .012), sk(s * 1.93, -.035, .018), sk(s * 1.95, -.075, .022), sk(s * 1.84, -.100, .020)), A(.010, .017, .019, .017, .008), k=.0015)
        G.E(G.H(sk(s * 1.60, -.008, .010)), (.022, .030, .034), .004, G.Rh, sub=True); G.T(hd(*[sk(s * a, z, .008) for a, z in ((1.44, -.004), (1.46, .014), (1.60, .023), (1.73, .012), (1.72, -.010), (1.60, -.026), (1.52, -.036))]), A(.0055, .007, .0075, .0075, .007, .0075, .0085), k=.002); G.E(G.H(sk(s * 1.52, -.010, .000)), (.012, .016, .020), .006, G.Rh)      # the ear
    # a short full beard: a core and wavy strands round jaw and chin, a moustache that turns down
    G.T(hd((0, .030, -.066), (0, .018, -.095), (0, .014, -.122), (0, .018, -.142)), [.058, .054, .043, .024], [.044, .041, .034, .018], G.H((0, -1, 0)) - G.H((0, 0, 0)), k=.006)
    for n, (f, z0, z1) in enumerate(((0, -.074, -.156), (16, -.072, -.146), (32, -.062, -.150), (48, -.050, -.136), (64, -.038, -.134), (80, -.028, -.104), (97, -.012, -.082))):
        for s in (1, -1)[:1 if n == 0 else 2]:
            q = np.linspace(0, 1, 9); a = s * (np.radians(f) - .10 * q + .08 * np.sin(6 * q + 1.7 * n) * q); z = z0 + (z1 - z0) * q; wd, dp, my = (np.interp(-z, (0, .05, .09, .125, .155), x) for x in ((.073, .072, .060, .046, .022), (.044, .050, .050, .045, .028), (.066, .048, .024, .018, .020)))
            pp_ = np.array([G.H((x * np.sin(w), y - d * np.cos(w), v)) for x, y, d, w, v in zip(wd, my, dp, a, z)]); keep.append(pp_)
            G.T([G.H((x * np.sin(w), y - d * np.cos(w), v)) for x, y, d, w, v in zip(wd, my, dp, a, z)], .0098 * np.interp(q, (0, .2, .75, 1), (.45, 1, 1, .35)), k=.0008)
    for s in (1, -1): G.T(hd((s * .056, .062, -.062), (s * .046, .034, -.084), (s * .024, .012, -.108), (0, .006, -.118)), [.020, .024, .026, .024], k=.008)      # the beard under the jaw: no gap between it and the throat
    for s in (1, -1):
        G.T(hd((s * .003, -.024, -.046), (s * .020, -.018, -.054), (s * .036, -.003, -.074), (s * .042, .004, -.098)), [.007, .0095, .0095, .005], k=.0015)      # moustache
        G.T(hd((s * .006, -.0165, .0085), (s * .024, -.0175, .0185), (s * .043, -.004, .017)), [.0075, .0095, .006], k=.004); G.T(hd((s * .030, -.004, -.018), (s * .048, .010, -.014), (s * .062, .030, -.004)), [.006, .009, .005], k=.012)      # drawn brow, cheekbone
    lo = sp(((499, 1318, 3.25), (494, 1325, 3.40), (491, 1332, 3.60), (491.5, 1334.5, 3.80), (494, 1337, 3.99), (497, 1339, 4.10)), 5), sp(((503, 1331, 4.24), (507, 1328.5, 4.17), (512, 1325.5, 4.06), (518, 1322, 3.95), (524, 1319.5, 3.83), (529, 1318, 3.66), (531, 1317, 3.45), (527, 1316, 3.25)), 5)
    hi = sp(((498, 1312, 3.20), (492, 1317, 3.36), (487.5, 1325.5, 3.56), (487, 1328.5, 3.82), (490, 1330, 4.08), (495.5, 1330, 4.22)), 5), sp(((504.5, 1322.5, 4.31), (509, 1319.5, 4.21), (514, 1316.5, 4.08), (520, 1313, 3.95), (526, 1310.5, 3.81), (531, 1309.5, 3.62), (533, 1309.5, 3.42), (528, 1309.5, 3.20)), 5)
    for a, b in zip(lo, hi): board(G, [a - UP * .03, mid(a, b, .5) - unit(b.mean(0) - a.mean(0)) * 0 - E * .004, b], .020, .0015); keep.append(b)
    # the coat: two fronts that stand open over the shirt, folds from the shoulder to the belt; below the belt long calm folds
    G.T([(J('chest') + N) / 2 - cf * .03, S_ - cf * .03, (J('thighL') + J('thighR')) / 2 - cf * .02], [.150, .165, .165], [.085, .100, .100], cf, k=.02)
    Lf = [[(503, 1328, 4.12), (507, 1326.5, 4.06), (512, 1324, 3.98), (518, 1321, 3.90), (524, 1319, 3.84), (530, 1320.5, 3.80), (536, 1325, 3.74), (541, 1330, 3.62), (544, 1335, 3.45)],
        [(503, 1332, 4.26), (508, 1332, 4.33), (514, 1332, 4.33), (520, 1331, 4.30), (526, 1331, 4.24), (532, 1331, 4.16), (538, 1333, 4.05), (543, 1335, 3.86), (545, 1338, 3.6)],
        [(504, 1350, 4.34), (508, 1350, 4.42), (514, 1350, 4.42), (520, 1350, 4.40), (526, 1350, 4.33), (532, 1350, 4.24), (538, 1350, 4.10), (543, 1350, 3.88), (545, 1350, 3.6)],
        [(504, 1372, 4.33), (508, 1372, 4.40), (514, 1372, 4.40), (520, 1372, 4.37), (526, 1372, 4.32), (532, 1372, 4.23), (538, 1372, 4.08), (542, 1372, 3.86), (544, 1372, 3.6)],
        [(503, 1394, 4.25), (507, 1394, 4.31), (513, 1394, 4.31), (519, 1394, 4.28), (525, 1394, 4.23), (531, 1394, 4.15), (536, 1394, 4.02), (540, 1394, 3.82), (542, 1394, 3.55)]]
    Lk = [[(503, 1392, 4.28), (507, 1392, 4.35), (513, 1392, 4.35), (519, 1392, 4.32), (525, 1392, 4.27), (531, 1392, 4.19), (537, 1392, 4.06), (541, 1392, 3.84), (543, 1392, 3.55)],
        [(506, 1418, 4.36), (510, 1418, 4.43), (516, 1418, 4.43), (522, 1418, 4.41), (528, 1418, 4.35), (534, 1418, 4.26), (540, 1418, 4.10), (545, 1418, 3.87), (546, 1418, 3.55)],
        [(512, 1448, 4.45), (515, 1448, 4.53), (520, 1448, 4.53), (525, 1448, 4.50), (531, 1448, 4.44), (537, 1448, 4.33), (543, 1448, 4.15), (548, 1448, 3.89), (549, 1448, 3.55)],
        [(517, 1480, 4.52), (520, 1480, 4.60), (524, 1480, 4.60), (529, 1480, 4.57), (534, 1480, 4.50), (540, 1480, 4.38), (546, 1480, 4.18), (550, 1480, 3.9), (550, 1480, 3.55)]]
    skin(Lf, [(((1.2, 4.6), (2.4, 3.8), (3.9, 2.5)), 1.2, .034), (((1.7, 2.7), (2.6, 2.1), (3.6, 1.4)), 1.0, .022)], E, .032)
    skin(Lk, [(((.7, 2.2), (1.8, 2.5), (3, 2.5)), 1.5, .030), (((.1, 4.4), (1.5, 4.8), (3, 5.0)), 1.5, .034)], E, .032)
    Rf = [[(497, 1333, 3.96), (494, 1332, 3.82), (491, 1332, 3.66), (487, 1333, 3.52), (484, 1336, 3.35)], [(497, 1338, 4.10), (493, 1338, 4.01), (489, 1338, 3.88), (485, 1335, 3.76), (482, 1338, 3.5)], [(496, 1350, 4.32), (492, 1350, 4.27), (488, 1350, 4.13), (484, 1350, 3.93), (481, 1350, 3.6)], [(496, 1372, 4.32), (492, 1372, 4.27), (488, 1372, 4.12), (484, 1372, 3.9), (481, 1372, 3.6)], [(496, 1396, 4.27), (492, 1396, 4.22), (488, 1396, 4.08), (484, 1396, 3.88), (481, 1396, 3.6)]]
    skin(Rf, [(((1.0, 2.8), (2.4, 1.9), (3.8, 1.1)), .9, .026)], E, .032)
    board(G, [Ps((494, y, u), (500, y, u + .04), (507, y, u)) for y, u in ((1336, 4.06), (1350, 4.23), (1372, 4.23), (1398, 4.16))], .032)      # the shirt in the opening
    skin([[(484, 1400, 4.08), (488, 1400, 4.20), (492, 1400, 4.10), (496, 1400, 4.24), (500, 1400, 4.12), (505, 1400, 4.22)], [(484, 1432, 4.10), (490, 1432, 4.26), (495, 1432, 4.12), (500, 1432, 4.34), (504, 1432, 4.18), (511, 1432, 4.30)], [(486, 1470, 4.12), (494, 1470, 4.30), (501, 1470, 4.14), (508, 1470, 4.42), (512, 1470, 4.22), (520, 1470, 4.38)]], [], E, .034, (4, 3))      # the pleats inside the open skirt
    # sleeves with their shoulder caps: folds pulled from the cap to the elbow, a doubled fold in the bend, a plain forearm and a thin cuff
    sL, eL, wL_ = J('upperL'), J('foreL'), J('handL'); aL = Ps((538.5, 1335, 3.98), (539, 1350, 4.08), (539.5, 1364, 4.18), (540, 1376, 4.25), (541, 1385, 4.24))
    tub(aL, [.070, .078, .084, .084, .066], [.074, .086, .092, .094, .074], [(((.38, -75), (.60, -15), (.86, 45)), .085, .028), (((.80, -60), (.90, 0), (.86, 60)), .050, .014)])
    tub([*Ps((543, 1384, 4.20), (539, 1389.5, 4.30), (529, 1393, 4.42), (520, 1395, 4.49)), wL_ + (S(520, 1395, 4.49) - wL_) * .18], [.055, .066, .062, .054, .048], [.060, .070, .062, .054, .048], [(((.18, -70), (.5, -20), (.8, 30)), .06, .016)])
    tub([sL + UP * .012 - (eL - sL) * .16, sL + (eL - sL) * .02, *Ps((538.5, 1343, 4.02), (539, 1351, 4.08))], [.054, .078, .090, .097], [.054, .084, .099, .108], (), .0015)
    mR = uR + (eR - uR) * .5; tub([uR + (eR - uR) * .1, mR, eR + (mR - eR) * .12, eR + (wr - eR) * .06], [.068, .072, .072, .058], [.070, .076, .078, .062], [(((.45, -70), (.7, 0), (.9, 60)), .06, .024)])
    tub([eR - (wr - eR) * .05, eR + (wr - eR) * .4, eR + (wr - eR) * .93], [.060, .060, .046], [.060, .058, .046], [(((.1, -50), (.5, 0), (.8, 40)), .035, .014)]); tub([uR + UP * .012 - (eR - uR) * .16, uR, uR + (eR - uR) * .28, uR + (eR - uR) * .52], [.050, .078, .088, .092], [.050, .080, .090, .096], (), .003)
    for e_, w_, r_ in ((S(520, 1395, 4.49), wL_, .052), (eR, wr, .050)): u_ = unit(w_ - e_); drum(G, w_ - u_ * .050, w_ - u_ * .008, [r_ + .004, r_ + .010], .0015)
    # chain and cord
    ch = sp(((499.5, 1330, 4.32), (498.5, 1337, 4.36), (499, 1344, 4.36), (501, 1350, 4.34)), 6); [G.E(p, .0085, .001) for p in ch[::2]]; G.E(S(501.2, 1353.5, 4.34), (.018, .018, .021), .001)
    cd = sp(((505, 1337, 4.50), (508, 1335.5, 4.54), (510.3, 1339, 4.56), (509.5, 1345, 4.56), (507.5, 1350, 4.55), (508, 1354, 4.54)), 9); G.T(cd, .0085, k=.0015); w_ = np.arange(len(cd)) * .75; q_ = np.cross(np.gradient(cd, axis=0), E); q_ /= np.linalg.norm(q_, axis=1, keepdims=True)
    [G.T(cd + (q_ * np.cos(w_ + f)[:, None] + E * np.sin(w_ + f)[:, None]) * .006, .0062, k=.0008) for f in (0, np.pi)]; G.E(cd[-1], .0135, .001); G.E(cd[0], .0125, .001)
    # the raised knee, the cloth over the thigh, the boots (unchanged)
    hp = J('thighR'); q = lambda f: hp + (K - hp) * f; G.T([q(.6), K + unit(K - hp) * .005, K - UP * .06], [.080, .072, .066], k=.01); drum(G, q(.05), q(.80), [.122, .098], .012); drum(G, q(.74), q(.81), .108, .002)
    boot(G, 'R', .8, (.072, .069, .062), 0); an = J('footR'); s1 = lambda f: an + (K - an) * f; drum(G, s1(.93), s1(.72), [.088, .083], .003); boot(G, 'L'); [sole(G, t) for t in 'RL']
    # the big cloth. From the right forearm down to the lap
    skin([[(480, 1370, 4.30), (476, 1367, 4.50), (471, 1366, 4.66), (466, 1368, 4.62), (461, 1371, 4.50), (458, 1373, 4.28)], [(480, 1384, 4.30), (475, 1384, 4.60), (471, 1384, 4.38), (466, 1384, 4.70), (461, 1383, 4.46), (456, 1383, 4.40)], [(482, 1398, 4.28), (477, 1398, 4.54), (472, 1398, 4.24), (467, 1398, 4.56), (462, 1397, 4.30), (456, 1396, 4.34)], [(485, 1409, 4.22), (479, 1409, 4.36), (473, 1409, 4.22), (468, 1409, 4.34), (462, 1408, 4.18), (457, 1406, 4.20)]], [], E, .026, (5, 5))
    # twisted on the lap: two leaves that cross and a tip towards the prow
    for q_, r_, t_ in ((((455, 1404, 4.18), (461, 1409, 4.34), (469, 1409, 4.46), (478, 1406.5, 4.52), (487, 1407, 4.44)), (.012, .034, .040, .034, .016), (.012, .034, .044, .040, .02)), (((459, 1413, 4.14), (466, 1413, 4.34), (475, 1412.5, 4.46), (484, 1411.5, 4.48), (491, 1413, 4.36)), (.010, .026, .032, .030, .012), (.010, .034, .044, .040, .016))): tub(sp(q_, 1), r_, t_, [(((.12, 10), (.5, 35), (.9, 5)), .035, .014)], .0015)
    # over the thigh and down: the side that falls behind the shin, a clear edge, the broad front, and its return on the north
    A_ = [[(464, 1414, 3.80), (464.5, 1412.5, 3.98), (465, 1411.5, 4.12), (466, 1411, 4.22), (470, 1411, 4.29), (474, 1411, 4.35), (478, 1411, 4.4), (482, 1411, 4.43), (485, 1412, 4.44), (488, 1412, 4.3), (486, 1412, 4.12)],
        [(462.5, 1429, 3.74), (463.5, 1428.5, 3.97), (465, 1428, 4.18), (467, 1428, 4.32), (472, 1428, 4.36), (477, 1428, 4.46), (482, 1428, 4.46), (487, 1429, 4.54), (491, 1430, 4.56), (494, 1430, 4.4), (491, 1430, 4.2)],
        [(460, 1444, 3.68), (462.3, 1443.5, 3.94), (465.5, 1443, 4.2), (469, 1443, 4.38), (474.5, 1444, 4.36), (480, 1445, 4.53), (486, 1446, 4.46), (492, 1448, 4.63), (498, 1449, 4.66), (501, 1449, 4.48), (497, 1449, 4.28)],
        [(459, 1455, 3.64), (462, 1455, 3.91), (466, 1455, 4.2), (470, 1456, 4.42), (475.5, 1461, 4.34), (481, 1457.5, 4.6), (487.5, 1466, 4.45), (494, 1461.5, 4.74), (506, 1473, 4.76), (510, 1470, 4.54), (505, 1467, 4.34)]]
    Fr = skin(A_, [(((1.2, 1.5), (3, 1.7)), .6, .030)], E, .026, (7, 5)); keep.append(Fr[-1]); keep.append(Fr[14:, 15])
    gr = lambda x, y, u: (lambda p: A(p[0], p[1], G.ground(*p[:2]) - .03))(S(x, y, u)); Sd = skin([[(459, 1452, 3.64), (462, 1452, 3.91), (466, 1452, 4.20), (469.5, 1453, 4.40)], [(458.5, 1464, 3.62), (461, 1464, 3.89), (464, 1464, 4.13), (466.5, 1463, 4.32)], [(458.5, 1480, 3.60), (460.5, 1480, 3.86), (463, 1480, 4.08), (465.5, 1479, 4.24)], [(458.5, 1512, 3.6), (460.5, 1512, 3.80), (463, 1512, 3.95), (466, 1512, 4.06)]], [(((.0, 1.7), (3, 1.3)), .6, .030)], E, .036, (6, 6)); keep.append(Sd[:, -1])
    G.T([*Ps((480, 1425, 3.92), (480, 1460, 3.95), (479, 1495, 3.97)), gr(479, 1512, 3.97)], [.075, .078, .080, .082], k=.01); G.T([*Ps((468, 1452, 3.86), (467, 1490, 3.86)), gr(467, 1505, 3.86)], [.05, .055, .055], k=.01)      # the cloth round the standing leg and the floor of the hollow beside it
    Dr = skin([[(484, 1440, 4.12), (487, 1440, 4.24), (493, 1440, 4.30), (500, 1440, 4.36), (505, 1440, 4.30), (506, 1440, 4.14), (502, 1440, 4.10), (507, 1440, 4.0)], [(485, 1466, 4.12), (488, 1466, 4.34), (495, 1466, 4.42), (503, 1466, 4.52), (509, 1466, 4.44), (510, 1466, 4.24), (505, 1466, 4.20), (511, 1466, 4.06)], [(485, 1489, 4.12), (488, 1490, 4.42), (495, 1489, 4.50), (504, 1490, 4.64), (511, 1492, 4.52), (511, 1493, 4.30), (504, 1494, 4.28), (511, 1498, 4.10)]], [(((.4, 2.3), (2, 2.2)), .5, .022)], E, .026, (8, 6)); keep.append(Dr[-1])      # the second fall: its end doubles back on itself
    G.T(Ps((498, 1445, 3.95), (499, 1470, 4.0), (500, 1486, 4.0)), [.07, .075, .07], k=.01)
    block_hand(G, wR(c), hR, pR, UP, (.35, 1.5)); block_hand(G, wL(c), hL, pL, UP, (.25, 1.2)); ring(G, c, E, R_, .0115, .0135, .002); marks(G, M, handR=G.fist('R'), handL=G.fist('L'), kneeR=J('shinR'), ankleR=J('footR')); keep.append(np.array([clock(c, w) for w in range(0, 360, 6)])); keep.append(cd); keep.append(ch); keep.append(np.array(hd((.032, -.004, .0), (-.032, -.004, .0), (.032, -.008, .012), (-.032, -.008, .012), (0, -.03, -.03), (0, -.02, -.05), (.018, -.012, .018), (-.018, -.012, .018), (0, -.022, -.015), (.04, -.004, .014), (-.04, -.004, .014), (.02, -.018, -.055), (-.02, -.018, -.055), (.045, .005, -.02), (-.045, .005, -.02), (.05, .02, -.035), (-.05, .02, -.035)))); B.block([S(501.2, 1353.5, 4.34) + d for d in (A(0, 0, 0), A(.01, 0, 0), A(.01, .01, 0))], UP, .004)
    G.finish = partial(keen, G, B, G.finish, np.vstack(keep), .80)
magalhaes.tris = 18200


def coelho(G):
    """Nicolau Coelho in the back row: a head cloth with a flap down each side, bearded, the left arm raised on the pole of a flag that hangs behind him."""
    M = MARKS['coelho']; G.size(4.25, 40); D = stance(0, G.way((-.35, -1, .0))); hip, u = seat(G, M, D); g = G.ground(hip[0], hip[1]); U = u + .25; hl, pt, pl, fl = (G.see(M[n], U) for n in ('handL', 'poletop', 'polelow', 'flag'))
    G.body(hip, D, {1: arm(hl + A(-.02, .0, -.06), (.8, .2, -.8), (0, 0, 1), (-.3, .9, 0), GRIP, girdle=.5), -1: arm(hip + A(-.25, -.02, -.06), (-.5, 1, -.2), (0, -.2, -1), (1, 0, 0))},
        {d: (hip + A(d * .10, .02, -.79), (0, -1, .1), (d * .2, -1, 0)) for d in (1, -1)}, reach=[pt, pl + (pl - pt) * .6, fl, fl - UP * .5], face=face(G))
    eyes(G); beard(G, .06, .012); trunk(G, hip[2] - g + .05, .035, (.28, .23), depth=0, over=0); [sleeve(G, t, (.078, .07, .064), to=.85, cuff=.012) for t in 'LR']; cloths(G, dict(sleeve=.02), skip=('flag', 'flap', 'f0', 'f1', 'f2'))
    G.E(G.H((0, .085, .05)), (.098, .115, .10), .01, G.Rh); [G.T([G.H((d * .085, .10, .10)), G.H((d * .10, .11, -.05)), G.H((d * .105, .12, -.17))], .07, .016, G.Rh[:, 0], k=.006) for d in (1, -1)]      # the cloth on the skull and its flaps
    flag(G, pl + (pl - pt) * .6, pt, fl, .42, r=.02, seed=16); marks(G, M, handL=G.fist('L'))
coelho.tris = 11000

def tailor(G, keep):
    """Cloth as hand-modelled for Magalhães, for other figures: S(x, y, u) = pixel of photo 1 and metres from the axis; skin = a sheet through a few points with folds on it; tub = a sleeve with folds. Points where the light mesh stays dense are added to `keep`."""
    E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); S = lambda x, y, u: G.see((x, y), u)
    crease = lambda D, w, h, v=.7: h * (np.where(D < 0, np.exp(-(D / w) ** 2), np.exp(-(D / (.32 * w)) ** 2)) - v * np.exp(-((D - .5 * w) / (.28 * w)) ** 2))      # a fold: rises gently, breaks off sharply, a valley right behind the edge (D < 0 = the gentle side)
    def skin(P, folds, out, th, n=(8, 9)):      # cloth through a few points (rows x columns x pixel, pixel, metres), with folds = [((row, column), ...), width, height] on it, in rows and columns of P
        P = np.array([[S(*q) for q in r] for r in P]); m, c = P.shape[:2]; P = np.array([spline(r, n[1]) for r in P]); P = np.stack([spline(P[:, j], n[0]) for j in range(P.shape[1])], 1); v, s = np.meshgrid(np.linspace(0, m - 1, P.shape[0]), np.linspace(0, c - 1, P.shape[1]), indexing='ij')
        N_ = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N_ /= np.linalg.norm(N_, axis=2, keepdims=True) + 1e-9; N_ *= np.sign((N_ @ out).mean()); d = 0
        for q, w, h in folds: q = np.array(q, float); f = np.interp(v, q[:, 0], q[:, 1]); d = d + crease(s - f, w, h) * smooth(q[0, 0] - .5, q[0, 0] + .3, v) * smooth(q[-1, 0] + .5, q[-1, 0] - .3, v); r = np.unique(np.linspace(*np.searchsorted(v[:, 0], q[[0, -1], 0]).clip(0, len(v) - 1), 24).astype(int)); keep.append(P[r, np.rint((f[r, 0] + .3 * w) * n[1]).astype(int).clip(0, P.shape[1] - 1)])
        P = P + N_ * np.broadcast_to(d, v.shape)[..., None]; board(G, P, th, .002); return P
    def tub(C, r, t, folds=(), k=.004, m=40, n=5):      # a sleeve: rings round the line C, r wide and t deep towards the walker; folds = [((share of the way, degrees), ...), width, height], 0 = towards the walker, 90 = below
        C = spline(np.asarray(C, float), n); L = len(C); q = np.linspace(0, 1, L); r, t = (np.interp(q, np.linspace(0, 1, np.size(x)), np.ravel(x)) for x in (r, t)); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); f = E - T_ * (T_ @ E)[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True); o = np.cross(T_, f); o *= np.where(o @ (UP * -1. + Pw * .3) < 0, -1, 1)[:, None]
        a = np.linspace(0, 2 * np.pi, m, endpoint=False); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d = np.zeros((L, m)); Q_, A_ = np.meshgrid(ln, a, indexing='ij'); rm = float(np.mean(r))
        for p, w, h in folds:
            p = np.array([(np.interp(x, q, ln), np.radians(y) * rm) for x, y in p]); best = np.full(d.shape, 9.); D = np.zeros(d.shape); H = np.zeros(d.shape); ll = np.linspace(0, 1, 40); pp = np.stack([np.interp(ll, np.linspace(0, 1, len(p)), p[:, i]) for i in (0, 1)], 1); tt = np.gradient(pp, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True)
            for (x, y), (tx, ty), l in zip(pp, tt, ll): dy = (A_ * rm - y + np.pi * rm) % (2 * np.pi * rm) - np.pi * rm; e = np.hypot(Q_ - x, dy); i = e < best; best[i] = e[i]; D[i] = ((Q_ - x) * -ty + dy * tx)[i]; H[i] = np.sin(np.pi * np.clip(l, .06, .94)) ** .5
            d += crease(D, w, h) * H * smooth(2.2 * w, w, best - np.abs(D) + np.abs(D) * .0)
        sq = (np.abs(np.cos(a)) ** 2.7 + np.abs(np.sin(a)) ** 2.7) ** (-1 / 2.7); P = C[:, None] + (np.cos(a) * sq * (t[:, None] * .96 + d))[..., None] * f[:, None] + (np.sin(a) * sq * (r[:, None] * .96 + d))[..., None] * o[:, None]; V = np.vstack([P.reshape(-1, 3), C[:1], C[-1:]]); i = np.arange(L * m).reshape(L, m); j = np.roll(i, -1, 1); F = tri(np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)); F = np.vstack([F, np.c_[j[0], i[0], np.full(m, L * m)][:, [1, 0, 2]] * 1, np.c_[j[-1], i[-1], np.full(m, L * m + 1)]]); G.solid(V, F if volume(V, F) > 0 else F[:, ::-1], k)
        for p, w, h in folds[:1]: x = np.linspace(p[0][0], p[-1][0], 14); y = np.interp(x, *zip(*p)); keep.append(P[np.rint(x * (L - 1)).astype(int), np.rint(y / 360 * m).astype(int) % m])
    return S, skin, tub

def corte_real(G):
    """Gaspar Corte-Real, the man right behind Magalhães: young, shaven, a smooth page cut with a notched fringe and a square lock before the ear, the head bent towards the prow; both hands before his chest on the hilt of a sheathed sword (round pommel, corded grip, a guard that bends down), a coat with a wide turned collar and short sleeves over slim ones,
    a cloak gathered over the left forearm in one big swag, its two fronts falling in deep folds with thin hems, the skirt drawn over the raised bare leg, low shoes. All modelled (photo 54 shows the forms, photo 1 the places); points are S(x, y, u) = pixel of photo 1 and metres from the axis."""
    from functools import partial
    M = MARKS['corte_real']; G.size(4.25, 55); keep = []; S, skin, tub = tailor(G, keep); E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); e1 = -Pw; Ps = lambda *q: [S(*p) for p in q]; sp = lambda q, n=4: spline(np.array(Ps(*q)), n); mid = lambda a, b, f=.5: a + (b - a) * f; B = Bits()
    hR, pR = unit(e1 * .50 + UP * .87 + E * .05), unit(-E * .8 + e1 * .5); hL, pL = unit(-e1 * .84 + UP * .52 + E * .1), unit(-E - e1 * .1); wR, wL = S(556.5, 1394, 4.68), S(586, 1399, 4.78)      # right hand upright on the grip, the left across it below
    arms = lambda hip, u: {-1: arm(wR, (-.8, .4, -.6), hR, pR, (0, 0, 0), (0, 0)), 1: arm(wL, (.8, .3, -.6), hL, pL, (0, 0, 0), (0, 0))}
    hip, u = stepper(G, M, 55, stance(.10, G.way((.10, -1, -.12)), .06), arms, 0., [], rear=(-.13, -.10), grow=1.06, fat=STONE, pad=.2, balls=lambda u: [(S(578, 1364, 4.66), .45), (S(565, 1482, 4.80), .380)])
    G.fine.pop(0); G.skin.pop(1); J = G.J; [G.T([mid(J('thigh' + s), J('shin' + s), .3), J('shin' + s), J('foot' + s), G.toe(s)], .135, k=.002, sub=True) for s in 'RL']; hd = lambda *q: [G.H(p) for p in q]; [G.E(w + h * .10, .092, .002, sub=True) for w, h in ((wR, hR), (wL, hL))]      # two wide fine fields that just touch; the body's own soft hands make room for blocks
    # neck and collar: the sloping shoulders make room, a neck with its two cords, a stiff band behind it and a wide turned leaf
    N, S_ = J('neck'), J('spine'); cf = -G.b.rot_of('chest')[:, 1]; sd = G.b.rot_of('chest')[:, 0]; g = unit((G.H((0, 0, -.12)) - N) * (1, 1, 0)); ax = unit(UP + unit(g + cf) * .45); f_ = unit(cf - ax * (cf @ ax)); s_ = np.cross(ax, f_); s_ *= np.sign(s_ @ sd); c_ = N + unit(g + cf) * .03
    ck = lambda X, Y, Z: (lambda q: np.maximum(np.abs(sum(q[i] * ax[i] for i in range(3)) - .020) - .036, .072 - np.sqrt(np.maximum(sum(c * c for c in q) - sum(q[i] * ax[i] for i in range(3)) ** 2, 1e-9))))((X - c_[0], Y - c_[1], Z - c_[2])); G.add((c_ - .3, c_ + .3, lambda X, Y, Z: np.maximum(ck(X, Y, Z), np.sqrt((X - c_[0]) ** 2 + (Y - c_[1]) ** 2 + (Z - c_[2]) ** 2) - .27)), .008, sub=True)
    G.T([G.H((0, .080, -.060)), (G.H((0, .080, -.060)) + c_) / 2, c_ - ax * .03], [.054, .055, .064], k=.012)
    for s in (1, -1): G.T([G.H((s * .060, .075, -.055)), (G.H((s * .060, .075, -.055)) + c_ + f_ * .058 + s_ * s * .014) / 2 + s_ * s * .010, c_ + f_ * .062 + s_ * s * .012 - ax * .02], [.013, .015, .012], k=.008)      # the two cords of the neck
    # head: a smooth cap of broad strands, a fringe in clear notches, a square lock before the ear, the page cut full behind it
    eyes(G); [G.E(G.Q('head', e + A(0, .002, 0)), (.017, .0165, .0105), .005, G.Rh) for e in G.b.eyec]
    G.E(G.H((0, .09, .506)), .4, .03, sub=True); b_ = G.b.big; zs, wx, wy = (.060, .052, .036, .010, -.030, -.085, -.125), (.056, .064, .072, .077, .080, .084, .078), (.076, .086, .095, .099, .101, .104, .094)
    def sk(a, z, o=.004): c = np.sqrt(max(1 - max(z - .064, 0) ** 2 / .052 ** 2, 0)); o = (o + .010 * smooth(1.1, .5, abs(a)) * smooth(.10, .05, z)) / max(c, .3); return (np.interp(-z, [-q for q in zs], wx) + o) * b_ * np.sin(a) * c, .092 - (np.interp(-z, [-q for q in zs], wy) + o) * b_ * np.cos(a) * c, z      # a point on the hair, a = radians from the nose
    H_ = G.layer(G.H((0, .08, 0)) - .3, G.H((0, .08, 0)) + .3); H_.add(tube([G.H((0, .092, z)) for z in zs], A(*wx) * b_, A(*wy) * b_, G.Rh[:, 1], 5), .01); H_.add(tube(hd((-.3, -.105, -.10), (.3, -.105, -.10)), .150, .150), .004, sub=True); H_.add(tube(hd((-.3, .050, -.175), (.3, .050, -.175)), .056, .120), .004, sub=True); H_.E(G.H((0, .09, .506)), .4, .02, sub=True); G.merge(H_, .004)
    rr = np.random.default_rng(5); q = np.linspace(0, 1, 9)
    for s in (1, -1):
        for a, z1, w in ((6, .040, .0140), (20, .034, .0145), (34, .038, .0145), (48, .030, .0145), (62, .026, .0145), (76, .022, .0145), (132, -.128, .021), (148, -.134, .021), (164, -.130, .021), (179, -.134, .018)):
            a = np.radians(a + rr.uniform(-2, 2)); z = .110 - (.110 - z1) * q ** 1.35; L_ = hd(*[sk(s * (a + .06 * np.sin(3 * x)), v, .001 + .006 * x + .016 * (a > 1.7) * x ** 2) for x, v in zip(q, z)]); G.T(L_, w * b_ * np.array([.42, .62, .80, .95, 1.05, 1.1, 1.12, 1.08, .62]), k=.0008 if a < 1.7 else .003); keep.append(np.array(hd(*[sk(s * (a + .06 * np.sin(3 * x)), v, .012) for x, v in zip(q, z)]))) if s == 1 else None
        lk = [[G.H(sk(s * a, z, .004 + .024 * smooth(.075, -.01, z))) for a in (1.58, 1.70, 1.84, 1.98, 2.10)] for z in (.075, .050, .020, -.015, -.045, -.066)]; board(G, lk, .026, .0015); keep.append(np.array(lk[-1])); keep.append(np.array([r[0] for r in lk]))      # the square lock
        G.E(G.H(sk(s * 1.66, -.078, -.004)), (.010, .013, .018), .004, G.Rh)      # the lobe of the ear below it
        G.T(hd((s * .006, -.0165, .0085), (s * .024, -.0175, .0175), (s * .043, -.004, .015)), [.0065, .0085, .0055], k=.004); G.T(hd((s * .030, -.004, -.020), (s * .048, .010, -.016), (s * .062, .030, -.006)), [.005, .008, .005], k=.012)      # drawn brow, cheekbone
    mo = unit(G.H((0, 1, 0)) - G.H((0, 0, 0))); lip = lambda z, xs, o=0.: np.array([(lambda p: p + mo * (G.shoot(p, mo)[0] + o))(G.H((x, -.25, z))) for x in xs]); L1, L2, L3 = lip(-.079, (-.024, -.012, 0, .012, .024)), lip(-.071, (-.016, 0, .016), .003), lip(-.089, (-.013, 0, .013), .003); G.T(L2, [.003, .0055, .003], k=.004); G.T(L3, [.004, .0065, .004], k=.004); G.T(L1, [.003, .005, .005, .005, .003], k=.002, sub=True); keep += [spline(L1, 4), L2, L3]      # a closed firm mouth
    # trunk, coat front and its fall behind the cloak
    G.T([(J('chest') + N) / 2 - cf * .03, S_ - cf * .03, (J('thighL') + J('thighR')) / 2 - cf * .02], [.140, .155, .160], [.080, .095, .100], cf, k=.02)
    skin([[(563, 1362, 3.95), (568, 1361, 4.16), (575, 1360, 4.32), (584, 1359, 4.40), (593, 1358, 4.40), (600, 1358, 4.30), (605, 1360, 4.00)], [(561, 1385, 4.05), (567, 1385, 4.30), (575, 1385, 4.44), (585, 1385, 4.50), (593, 1385, 4.52), (599, 1385, 4.42), (604, 1385, 4.00)],
        [(560, 1412, 4.05), (567, 1412, 4.28), (575, 1412, 4.41), (585, 1412, 4.46), (596, 1412, 4.45), (608, 1412, 4.35), (618, 1412, 4.05)], [(560, 1445, 4.05), (567, 1445, 4.28), (575, 1445, 4.40), (585, 1445, 4.45), (597, 1445, 4.44), (612, 1445, 4.34), (624, 1445, 4.0)]], [(((.0, 4.5), (1.0, 4.0), (1.8, 3.2)), .8, .030)], E, .032)
    skin([[(560, 1443, 4.05), (567, 1443, 4.30), (575, 1443, 4.42), (586, 1443, 4.47), (600, 1443, 4.46), (614, 1443, 4.34), (625, 1443, 3.95)], [(566, 1484, 4.02), (572, 1484, 4.24), (580, 1484, 4.34), (590, 1484, 4.38), (604, 1484, 4.36), (618, 1482, 4.24), (629, 1480, 3.95)], [(572, 1524, 4.20), (576, 1527, 4.42), (583, 1530, 4.54), (594, 1533, 4.58), (607, 1535, 4.52), (621, 1536, 4.36), (632, 1536, 4.05)]], [(((.4, 4.3), (2, 4.4)), .9, .034), (((.8, 2.9), (2, 2.5)), .7, .028)], E, .046, (12, 9))
    # the skirt over the raised thigh, and the longer hem that slants behind it
    Th = skin([[(515, 1452, 4.40), (530, 1446, 4.35), (547, 1440, 4.20), (563, 1430, 4.10)], [(512.5, 1451, 4.78), (529, 1443, 4.74), (547, 1437, 4.58), (564, 1425, 4.40)], [(515.5, 1453, 5.03), (530, 1452, 4.99), (548, 1451, 4.86), (567, 1446, 4.68)], [(523, 1464, 5.04), (535, 1470, 5.02), (550, 1475, 4.92), (569, 1475, 4.72)], [(532, 1479, 4.98), (541, 1494, 4.98), (554, 1502.5, 4.90), (571, 1505, 4.72)]], [], E, .026, (9, 12)); keep += [Th[:, 0], Th[-1]]
    Un = skin([[(541, 1478, 4.25), (556, 1484, 4.40), (572, 1492, 4.55), (584, 1498, 4.64)], [(541, 1487, 4.25), (556, 1498, 4.42), (573, 1512, 4.58), (586, 1518, 4.68)], [(541, 1496, 4.25), (557, 1512, 4.44), (575, 1527, 4.62), (588, 1532, 4.72)]], [], E, .030, (8, 10)); keep.append(Un[-1])
    # the right front of the cloak: a gathered strip and before it one broad box fold with an open hem
    A1 = skin([[(553, 1406, 4.10), (555, 1406, 4.34), (558, 1406, 4.44), (561, 1406, 4.40)], [(548, 1430, 4.30), (550.5, 1430, 4.60), (553.5, 1430, 4.68), (557.5, 1430, 4.42)], [(543.5, 1465, 4.55), (546.5, 1465, 4.92), (550, 1465, 4.98), (555, 1465, 4.62)], [(539.5, 1491, 4.65), (543.5, 1494, 5.00), (548.5, 1499, 5.06), (556, 1503, 4.74)]], [], E, .030, (9, 8)); keep += [A1[-1], A1[:, 16]]
    A2 = skin([[(559, 1404, 4.30), (558, 1404, 4.52), (560.5, 1403, 4.62), (563.5, 1403, 4.64), (566, 1404, 4.60), (567, 1405, 4.48), (566, 1405, 4.36)], [(557, 1430, 4.44), (555.5, 1430, 4.70), (559, 1430, 4.86), (565, 1430, 4.88), (570, 1430, 4.84), (571.5, 1430, 4.66), (570, 1430, 4.50)], [(556, 1460, 4.60), (554, 1460, 4.86), (558.5, 1460, 5.05), (565.5, 1460, 5.07), (571.5, 1460, 5.01), (573, 1460, 4.80), (570.5, 1460, 4.62)], [(557, 1500, 4.64), (553.5, 1485, 4.92), (559, 1482, 5.15), (566, 1481, 5.17), (573, 1480, 5.10), (574.5, 1489, 4.86), (571.5, 1493, 4.68)]], [], E, .026, (9, 8)); keep += [A2[-1], A2[:, 8], A2[:, 34]]
    G.T(Ps((562, 1406, 4.42), (563, 1430, 4.60), (563.5, 1452, 4.72)), [.030, .046, .046], [.030, .036, .036], E, k=.004); G.T(Ps((592, 1404, 4.62), (592, 1430, 4.64), (593, 1448, 4.66)), [.034, .050, .056], [.030, .034, .034], E, k=.004)      # both fronts are solid where the two fine fields meet: a thin sheet has gaps there
    # the left front over the forearm: a fall that widens to a point, below it the hem doubles back in a snake
    B1 = skin([[(588, 1402, 4.5), (586.5, 1402, 4.70), (588.5, 1401, 4.84), (592, 1401, 4.90), (596, 1402, 4.92), (599, 1404, 4.88), (599, 1406, 4.66), (597, 1406, 4.5)], [(585, 1430, 4.5), (582.5, 1430, 4.70), (586, 1430, 4.84), (591, 1430, 4.90), (596.5, 1430, 4.94), (600.5, 1430, 4.94), (599, 1432, 4.68), (595, 1432, 4.52)], [(584, 1452, 4.5), (581, 1452, 4.70), (585.5, 1451, 4.86), (592, 1449, 4.92), (599, 1447, 4.97), (604.5, 1445, 5.0), (602, 1449, 4.70), (597, 1452, 4.54)], [(585, 1482, 4.5), (579.5, 1474, 4.70), (585, 1469.5, 4.87), (591.5, 1466, 4.94), (599, 1462, 5.0), (606.5, 1458, 5.03), (604, 1465, 4.72), (597, 1476, 4.54)]], [], E, .022, (9, 8)); keep += [B1[-1], B1[:, 8], B1[:, 40]]
    B2 = skin([[(591, 1460, 4.66), (588, 1460, 4.86), (600, 1460, 4.86), (613, 1460, 4.86)], [(588, 1477, 4.66), (584, 1478, 4.89), (598, 1476, 4.88), (614, 1474, 4.87)], [(593, 1488, 4.66), (589.5, 1488, 4.90), (602, 1486, 4.89), (615, 1484, 4.88)], [(591, 1498, 4.66), (587, 1499, 4.92), (602, 1496, 4.90), (617, 1492, 4.89)], [(601, 1511, 4.66), (598, 1511, 4.93), (608, 1506, 4.92), (619, 1500, 4.90)]], [], E, .030, (8, 9)); keep += [B2[-1], B2[:, 0], B2[:, 9]]; G.T(Ps((602, 1462, 4.62), (603, 1476, 4.62), (605, 1490, 4.62)), [.055, .055, .050], [.03] * 3, E, k=.004)
    # sleeves: a short wide one with a cut hem and a deep armhole seam, a slim one from it, thin cuffs
    sL, eL, sR, eR = J('upperL'), J('foreL'), J('upperR'), J('foreR'); aL = eL - sL
    Cp = skin([[(606, 1362, 4.30), (609, 1360, 4.42), (613, 1360, 4.42), (617, 1362, 4.36), (620, 1365, 4.15)], [(603, 1371, 4.44), (606.5, 1370, 4.68), (612, 1370, 4.74), (617.5, 1371, 4.66), (621, 1373, 4.35)], [(601.5, 1384, 4.50), (605.5, 1384, 4.80), (611.5, 1384, 4.88), (618, 1384.5, 4.80), (622, 1385, 4.45)]], [], E, .030, (10, 8)); keep += [Cp[-1], Cp[:, 0], Cp[:, 8]]; G.T(Ps((612, 1374, 4.44), (611, 1384, 4.50), (610, 1393, 4.54), (607, 1404, 4.58)), [.062, .062, .060, .056], k=.002)
    tub([sR, mid(sR, eR), eR + (sR - eR) * .06], [.066, .066, .056], [.066, .066, .056]); tub([eR - (wR - eR) * .06, mid(eR, wR), wR - unit(wR - eR) * .03], [.056, .056, .043], [.056, .054, .043], [(((.1, -50), (.5, 0), (.85, 40)), .04, .014)])
    for e_, w_, r_ in ((eL, wL, .044), (eR, wR, .044)): u_ = unit(w_ - e_); drum(G, w_ - u_ * .052, w_ - u_ * .006, [r_ + .009, r_ + .018], .0015)
    # the cloak over the forearm: a core, a sharp upper edge from the cuff to the elbow, the plane behind it, one big swag round the elbow from the shoulder
    G.T([wL - unit(wL - eL) * .07, *Ps((602, 1411, 4.60), (613, 1420, 4.55))], [.042, .050, .060], k=.004)
    G.T(Ps((592, 1416, 4.66), (599, 1430, 4.76), (606, 1438, 4.74)), [.034, .040, .036], k=.004)
    G.E(S(599, 1432, 4.80), (.034, .034, .030), .004); G.T(Ps((629, 1392, 4.46), (632, 1411, 4.60), (626, 1428, 4.74)), [.040, .046, .044], k=.004)
    W1 = skin([[(594, 1394, 4.60), (602, 1396, 4.58), (610, 1408, 4.60), (617, 1424, 4.68)], [(591, 1394, 4.90), (599, 1398, 4.98), (607, 1411, 5.03), (614, 1428, 5.05)], [(587, 1404, 4.92), (595, 1410, 5.00), (602, 1422, 5.04), (609, 1434, 5.05)], [(587, 1412, 4.76), (594, 1419, 4.84), (601, 1430, 4.90), (607, 1438, 4.92)]], [(((.9, 1.2), (2.6, 1.6)), .5, .020)], E, .024, (9, 9)); keep += [W1[9], W1[:, 0]]
    skin([[(600, 1393, 4.40), (611, 1397, 4.38), (622, 1405, 4.32)], [(605, 1404, 4.52), (615, 1409, 4.50), (626, 1416, 4.42)], [(611, 1424, 4.66), (620, 1427, 4.66), (630, 1430, 4.55)]], [], E, .028, (8, 9))
    W2 = skin([[(617, 1364, 4.30), (621, 1361, 4.42), (626, 1364, 4.36), (629, 1369, 4.15), (629, 1373, 3.80)], [(621, 1384, 4.42), (628, 1380, 4.66), (636, 1381, 4.58), (640, 1385, 4.32), (637, 1389, 3.85)], [(622, 1405, 4.62), (631, 1404, 4.86), (640, 1404, 4.78), (646, 1405, 4.44), (641, 1406, 3.95)], [(618, 1420, 4.80), (626, 1424, 5.02), (634, 1430, 4.92), (640, 1434, 4.55), (636, 1433, 4.1)], [(610, 1427, 4.96), (615, 1433, 5.18), (621, 1440, 5.06), (625, 1446, 4.68), (626, 1444, 4.2)], [(599, 1427, 5.00), (602.5, 1432, 5.18), (607, 1438, 5.08), (612, 1443, 4.72), (614, 1441, 4.35)]],
        [(((.3, 1.7), (2, 1.8), (4.6, 1.7)), .40, .046), (((.8, 2.7), (2.4, 2.75), (4.2, 2.6)), .34, .030)], E, .026, (9, 9)); keep += [W2[:, 0], W2[:, 9], W2[:, 28]]
    gr = lambda x, y, u: (lambda p: A(p[0], p[1], G.ground(*p[:2]) + .02))(S(x, y, u)); bk = lambda *q: [S(*p) for p in q]; board(G, [bk((604, 1352, 3.75), (616, 1358, 3.85), (627, 1370, 3.80)), bk((606, 1385, 3.70), (624, 1385, 3.80), (638, 1388, 3.80)), bk((606, 1420, 3.65), (626, 1420, 3.80), (640, 1420, 3.85)), bk((606, 1450, 3.65), (622, 1450, 3.75), (630, 1448, 3.90)), bk((604, 1536, 3.6), (622, 1536, 3.7), (633, 1536, 3.85)), [gr(x, 1560, 3.75) - UP * .05 for x in (604, 620, 632)]], .05)      # the cloak on his back closes the hollows
    # the collar: a stiff band round the neck, its left front turned out in one wide leaf with a notch
    lo = sp(((566, 1364, 3.75), (567, 1366, 4.05), (571, 1368, 4.32), (578, 1369, 4.34), (586, 1365, 4.36), (594, 1361, 4.29), (601, 1357, 4.22), (605, 1354, 3.90), (601, 1352, 3.60)), 5); hi = sp(((565, 1352, 3.70), (565, 1354, 4.02), (570, 1357, 4.30), (577, 1358, 4.35), (584, 1352, 4.42), (592, 1349, 4.39), (600, 1348, 4.28), (605, 1346, 3.92), (600, 1344, 3.60)), 5)
    board(G, [lo, mid(lo, hi), hi], .020, .0015); keep.append(hi); lf = [Ps((578, 1358, 4.44), (584, 1352, 4.52), (592, 1349, 4.50), (600, 1348.5, 4.32)), Ps((579, 1367, 4.55), (586, 1360, 4.61), (593, 1359, 4.59), (600.5, 1355, 4.41)), Ps((580, 1379, 4.66), (588, 1368, 4.70), (593, 1371, 4.68), (601, 1361, 4.50))]; board(G, lf, .020, .0015); keep += [spline(np.array(lf[2]), 5), spline(np.array(lf[0]), 5), np.array([r[0] for r in lf]), np.array([r[-1] for r in lf])]
    # the raised leg, bare below the skirt: flat knee cap, shin edge, strong calf, thin ankle; low shoes with a turned tongue
    hp, K, an, aL = J('thighR'), S(513.5, 1463, 4.74), S(533, 1522, 4.36), gr(564, 1541, 4.10) + UP * .075; s1 = lambda f, n=0., o=0.: K + (an - K) * f + e1 * n + E * o; G.T([mid(hp, K, .1), mid(hp, K, .55), K], [.105, .090, .070], k=.012); G.E(K + Pw * .012 + E * .022, (.056, .056, .062), .018)
    G.T([K, s1(.18, .012), s1(.40, .022, .006), s1(.62, .012, .004), s1(.82), an], [.066, .066, .078, .064, .045, .045], k=.004); G.T([s1(.14, -.030, .030), s1(.45, -.026, .040), s1(.80, -.012, .024)], [.018, .022, .012], k=.018); G.T([s1(.18, .046, .044), s1(.40, .054, .052), s1(.62, .034, .030)], [.016, .026, .010], k=.014)
    def shoe(an, to):
        z = lambda p, e: A(p[0], p[1], G.ground(*p[:2]) + e); ft = unit((to - an) * (1, 1, 0)); G.T([z(an - ft * .045, .030), z(mid(an, to, .30), .034), z(mid(an, to, .70), .028), z(to + ft * .02, .022)], [.046, .052, .052, .036], [.050, .046, .036, .024], UP, k=.004); drum(G, an - UP * .055, an + UP * .004, [.060, .055], .002)
        for d, l in ((1, .042), (-1, .038)): G.T([an + ft * d * .045 - UP * .01, an + ft * d * .062 + UP * .018, an + ft * d * .078 + UP * (l - .02)], [.036, .032, .020], [.012, .010, .007], ft, k=.003)      # tongue and heel stand up
    shoe(an, gr(508, 1529, 4.32)); shoe(aL, gr(549, 1546, 4.14)); G.T([J('thighL'), S(577, 1500, 4.16), aL + UP * .1, aL], [.10, .075, .05, .047], k=.01)
    # hands, sword
    def fingers(w, kn, F, th, p):      # a hand drawn on the photo: w = wrist, kn = its knuckles, F = the ways of the fingers from them, th = the thumb, p = out of its back
        a, b = np.array(kn[0]), np.array(kn[-1]); m = (a + b) / 2; hw = np.linalg.norm(a - b) / 2 + .010; board(G, [[w + (b - a) * .30, w - (b - a) * .30], [mid(w, m, .55) + (b - a) * .43, mid(w, m, .55) - (b - a) * .43], [b, a]], .040, .008)
        for f, r_ in zip(F, (.0130, .0134, .0130, .0116)): f = np.array(f); G.T(f, r_ * np.array([1.05, 1.08, 1.0, .82])[:len(f)], k=.0012); c = spline(f, 4); keep.append(c + p * .010); keep.append(c + p * .004 + unit(b - a) * .012)
        G.T(th, [.017, .0150, .0125, .010][:len(th)], k=.0025)
    Rk = Ps((557.5, 1373, 4.84), (561, 1377, 4.87), (564, 1381, 4.88), (567, 1385.5, 4.87)); fingers(wR, Rk, [[k, S(*a), S(*b)] for k, a, b in zip(Rk, ((565, 1366, 4.90), (568, 1370.3, 4.92), (570, 1375, 4.92), (571.5, 1380, 4.90)), ((573, 1363.5, 4.80), (575.5, 1368, 4.82), (576, 1373, 4.82), (576, 1378.5, 4.80)))], Ps((555.5, 1384, 4.74), (557, 1370, 4.70), (562, 1360, 4.68)), E)
    Lk_ = Ps((580, 1383, 4.98), (577.5, 1387.5, 5.00), (576, 1392, 5.00), (576, 1396.5, 4.98)); fingers(wL, Lk_, [[k, S(*a), S(*b)] for k, a, b in zip(Lk_, ((572, 1380.5, 4.94), (569.5, 1385, 4.95), (568.5, 1389.5, 4.95), (569, 1394, 4.93)), ((567, 1383.5, 4.76), (565, 1388, 4.76), (564.5, 1392, 4.76), (565.5, 1396, 4.76)))], Ps((587, 1393, 4.88), (583, 1386, 4.94), (577.5, 1381.5, 4.93)), E)
    h0, h1 = S(569.5, 1354, 4.62), S(574, 1379, 4.60); t0, t1 = S(566.5, 1392, 4.62), S(569.5, 1516, 4.94)
    G.E(h0, (.036, .036, .036), .001); keep.append(h0 + .036 * np.array([(np.cos(a), np.sin(a) * np.cos(b), np.sin(a) * np.sin(b)) for a in (.6, 1.2, 1.8, 2.4) for b in np.arange(0, 6.2, .8)])); G.T([h0 - (h1 - h0) * -.10, h1], [.022, .017], k=.002); an_ = unit(np.cross(h1 - h0, E)); cw = np.linspace(0, 1, 28); [G.T([h0 + (h1 - h0) * (.16 + .75 * c) + (an_ * np.cos(c * 16 + f) + E * np.sin(c * 16 + f)) * .0225 for c in cw], .0075, k=.0008) for f in (0, np.pi)]      # pommel and corded grip
    gd = [Ps((574, 1373, 4.74), (579, 1370.5, 4.92), (585, 1373.5, 5.0), (591.5, 1381, 5.0)), Ps((574, 1380, 4.74), (580, 1379, 4.92), (584, 1382, 5.0), (587, 1386.5, 5.0))]; board(G, gd, .030, .002); keep += [np.array(q) for q in gd]      # the guard bends down like a leaf
    tx = unit(t1 - t0); ty = unit(np.cross(tx, E)); tz = unit(np.cross(ty, tx)); tz *= np.sign(tz @ E); board(G, [[p + ty * w for w in (-.030, 0, .030)] for p in (t0, mid(t0, t1, .5), t1 - tx * .03)], .034, .002); board(G, [[t1 - tx * .035 + ty * w for w in (-.030, 0, .030)], [t1 + ty * w + tx * o for w, o in ((-.018, 0), (0, .012), (.018, 0))]], .032, .002)
    for f in (.055, .115, .175, .235): p = t0 + (t1 - t0) * f; B.block([p + ty * w + tx * v + tz * .017 for w, v in ((-.034, -.017), (.034, -.010), (.034, .012), (-.034, .005))], tz, .012, .92); keep.append(np.array([p + ty * w + tz * .017 for w in (-.03, 0, .03)]))
    G.T(Ps((572, 1418, 4.60), (577, 1426, 4.54), (583, 1434, 4.52)), [.017, .017, .017], [.007] * 3, E, k=.0015); B.block(Ps((578, 1424, 4.58), (584, 1423, 4.58), (585, 1434, 4.58), (579, 1435, 4.58)), E, .014, .85)      # the strap to the belt and its buckle
    G.T(Ps((575, 1418, 4.46), (584, 1420, 4.50), (596, 1420, 4.50)), [.016] * 3, [.010] * 3, E, k=.002)
    marks(G, M, handR=G.fist('R'), handL=G.fist('L'), kneeR=K, ankleR=an); keep.append(np.array(hd((.032, -.004, .0), (-.032, -.004, .0), (.032, -.008, .012), (-.032, -.008, .012), (0, -.03, -.03), (0, -.02, -.05), (.018, -.012, .018), (-.018, -.012, .018), (0, -.022, -.015), (.04, -.004, .014), (-.04, -.004, .014), (.018, -.012, -.062), (-.018, -.012, -.062), (0, -.016, -.062), (.045, .005, -.02), (-.045, .005, -.02), (0, -.03, 0), (0, -.034, -.02), (0, -.036, -.036), (0, -.020, -.08), (0, -.014, -.10), *[(s * x, y, z) for s in (1, -1) for x, y, z in ((.060, .045, -.07), (.045, .020, -.092), (.022, -.002, -.106), (.050, .012, -.045), (.040, .004, -.065), (.062, .030, -.012), (.022, -.014, -.030), (.014, -.022, -.044), (.030, -.004, -.05))])))
    G.finish = partial(keen, G, B, G.finish, np.vstack(keep), .78); heed(G, [(S(*p), .13, 1.) for p in ((553, 1427, 4.7), (596, 1432, 4.85), (612, 1441, 4.95), (598, 1492, 4.65), (597, 1470, 4.8), (606, 1515, 4.6), (634, 1390, 4.65), (638, 1412, 4.75), (630, 1436, 4.85))])
corte_real.tris = 14300

def afonso_sousa(G):
    """Martim Afonso de Sousa, behind Corte-Real: stern and shaven, a smooth page cut with broad strands at the nape, a scarf knotted on his right breast and drawn over the left shoulder, a plain breastplate with a slanting strap, a skirt of mail with a looped hem over the raised right leg in plate (thigh plate, knee with overlapping lames, greave, plated shoe with spur), the leg behind in hose, a flat scabbard down to the ramp;
    both hands on a tall staff with turned rings, knob and cross, from which a stiff folded banner of castles and shields flies back. All modelled (photo 54 shows the forms, photo 1 the places); points are S(x, y, u) = pixel of photo 1 and metres from the axis."""
    from functools import partial
    HD = (.32, -1, -.10); M = MARKS['afonso_sousa']; G.size(4.25, 50); keep = []; S, skin, tub = tailor(G, keep); E, Pw = G.way((1, 0, 0)), G.way((0, -1, 0)); e1 = -Pw; Ps = lambda *q: [S(*p) for p in q]; mid = lambda a, b, f=.5: a + (b - a) * f; B = Bits(); us = lambda y: 5.10 - (y - 1430) * .00075      # us = the staff, metres from the axis
    wR, wL = S(646, 1428, 5.06), S(673, 1455.5, 5.10); hR, hL = unit(UP * .95 - e1 * .2 + E * .1), unit(-e1 * .95 + UP * .25 + E * .05); axis = lambda y: S(637 + (y - 1258) * .0755, y, us(y))      # the way of the staff
    arms = lambda hip, u: {-1: arm(wR, (-.8, .4, -.6), hR, unit(E * .3 + e1), (0, 0, 0), (0, 0)), 1: arm(wL, (.8, .3, -.6), hL, unit(-E - e1 * .1), (0, 0, 0), (0, 0))}
    hip, u = stepper(G, M, 50, stance(.06, G.way(HD), .06), arms, 0., [lambda u: axis(1246), lambda u: axis(1592), lambda u: S(706, 1300, 4.5), lambda u: S(640, 1284, 5.0), lambda u: S(556, 1552, 4.6)], rear=(-.10, -.10), grow=1.06, fat=STONE, pad=.1, balls=lambda u: [(S(674, 1402, 4.66), .45), (S(625, 1521, 4.74), .385)])
    G.fine.pop(0); G.skin.pop(1); J = G.J; [G.T([mid(J('thigh' + s), J('shin' + s), .25), J('shin' + s), J('foot' + s), G.toe(s)], .135, k=.002, sub=True) for s in 'RL']; [G.E(w + h * .10, .092, .002, sub=True) for w, h in ((wR, hR), (wL, hL))]; hd = lambda *q: [G.H(p) for p in q]      # the body's own legs and soft hands make room
    # neck: free above the scarf, with its two cords
    N, S_ = J('neck'), J('spine'); cf = -G.b.rot_of('chest')[:, 1]; sd = G.b.rot_of('chest')[:, 0]; g = unit((G.H((0, 0, -.12)) - N) * (1, 1, 0)); ax = unit(UP + unit(g + cf) * .45); f_ = unit(cf - ax * (cf @ ax)); s_ = np.cross(ax, f_); s_ *= np.sign(s_ @ sd); c_ = N + unit(g + cf) * .03
    G.T([G.H((0, .080, -.060)), (G.H((0, .080, -.060)) + c_) / 2, c_ - ax * .03], [.054, .055, .064], k=.012)
    for s in (1, -1): G.T([G.H((s * .060, .075, -.055)), (G.H((s * .060, .075, -.055)) + c_ + f_ * .058 + s_ * s * .014) / 2 + s_ * s * .010, c_ + f_ * .062 + s_ * s * .012 - ax * .02], [.013, .015, .012], k=.008)
    # head: a smooth crown, a short notched fringe, from the temple back broad deep strands that turn in at the nape
    eyes(G); [G.E(G.Q('head', e + A(0, .002, 0)), (.017, .0165, .0105), .005, G.Rh) for e in G.b.eyec]
    G.E(G.H((0, .09, .506)), .4, .03, sub=True); b_ = G.b.big; zs, wx, wy = (.060, .052, .036, .010, -.030, -.075, -.110), (.056, .064, .072, .078, .083, .085, .076), (.076, .086, .094, .097, .099, .099, .088)
    def sk(a, z, o=.004): c = np.sqrt(max(1 - max(z - .064, 0) ** 2 / .052 ** 2, 0)); o = (o + .010 * smooth(1.1, .5, abs(a)) * smooth(.10, .05, z)) / max(c, .3); return (np.interp(-z, [-q for q in zs], wx) + o) * b_ * np.sin(a) * c, .092 - (np.interp(-z, [-q for q in zs], wy) + o) * b_ * np.cos(a) * c, z      # a point on the hair, a = radians from the nose
    H_ = G.layer(G.H((0, .08, 0)) - .3, G.H((0, .08, 0)) + .3); H_.add(tube([G.H((0, .092, z)) for z in zs], A(*wx) * b_, A(*wy) * b_, G.Rh[:, 1], 5), .01); H_.add(tube(hd((-.3, -.100, -.10), (.3, -.100, -.10)), .150, .150), .004, sub=True); H_.add(tube(hd((-.3, .040, -.165), (.3, .040, -.165)), .050, .100), .004, sub=True); H_.E(G.H((0, .09, .506)), .4, .02, sub=True); G.merge(H_, .004)
    rr = np.random.default_rng(18); q = np.linspace(0, 1, 9)
    for s in (1, -1):
        for a, z1, w in ((5, .034, .0125), (17, .027, .0135), (30, .032, .0130), (42, .022, .0140), (55, .026, .0135), (68, .006, .0150), (82, -.052, .0170), (97, -.088, .0195), (113, -.094, .0200), (129, -.106, .0200), (145, -.110, .0205), (161, -.116, .0205), (177, -.114, .018)):
            a = np.radians(a + rr.uniform(-2, 2)); bk = a > 1.35; z = .110 - (.110 - z1) * q ** 1.35; o = lambda x, e=0: e - .007 + .014 * x + bk * (.020 * x ** 2 - .030 * max(x - .8, 0) / .2 * x); tw = lambda x: s * (a + .06 * np.sin(3 * x) - bk * .10 * x ** 2)
            G.T(hd(*[sk(tw(x), v, o(x)) for x, v in zip(q, z)]), w * b_ * np.array([.42, .62, .80, .95, 1.02, 1.04, 1.02, .96, .60]), k=.0008 if not bk else .0015); keep.append(np.array(hd(*[sk(tw(x), v, o(x, .011)) for x, v in zip(q, z)]))) if s == 1 or a < .8 else None
        G.T(hd((s * .006, -.0165, .0085), (s * .024, -.0180, .0165), (s * .043, -.004, .013)), [.0070, .0090, .0055], k=.004); G.T(hd((s * .030, -.004, -.020), (s * .048, .010, -.016), (s * .062, .030, -.006)), [.005, .008, .005], k=.012)      # drawn brow, cheekbone
        G.T(hd((s * .018, -.018, -.040), (s * .029, -.012, -.056), (s * .034, -.006, -.074)), [.0015, .0028, .0015], k=.004, sub=True)      # the crease beside the mouth
    mo = unit(G.H((0, 1, 0)) - G.H((0, 0, 0))); lip = lambda z, xs, o=0.: np.array([(lambda p: p + mo * (G.shoot(p, mo)[0] + o))(G.H((x, -.25, z))) for x in xs]); L1, L2, L3 = lip(-.079, (-.024, -.012, 0, .012, .024)), lip(-.071, (-.014, 0, .014), .001), lip(-.088, (-.012, 0, .012), .001); G.T(L2, [.002, .0036, .002], k=.004); G.T(L3, [.003, .0048, .003], k=.004); G.T(L1, [.003, .005, .005, .005, .003], k=.002, sub=True); keep += [spline(L1, 4), L2, L3]
    keep.append(np.array([p + mo * G.shoot(p, mo)[0] for p in (G.H((x, -.25, z)) for x in np.linspace(-.052, .052, 7) for z in np.linspace(-.115, .030, 10)) if np.isfinite(G.shoot(p, mo)[0])]))
    # trunk and breastplate: one plain swelling plane that breaks at the waist
    hp, K, an = S(664, 1492, 4.26), S(605.5, 1497, 4.90), S(598, 1555, 4.66); G.T([(J('chest') + N) / 2 - cf * .03, S_ - cf * .03, (J('thighL') + J('thighR')) / 2 - cf * .02], [.140, .150, .155], [.080, .095, .100], cf, k=.02)
    skin([[(660.5, 1398, 4.00), (662, 1398, 4.28), (668, 1398, 4.52), (678, 1397, 4.64), (690, 1396, 4.64), (702, 1396, 4.50), (712, 1396, 4.1)], [(661, 1418, 4.05), (661.5, 1418, 4.36), (667, 1418, 4.68), (678, 1418, 4.84), (691, 1418, 4.84), (704, 1418, 4.68), (714, 1418, 4.2)],
        [(661.5, 1436, 4.05), (663, 1436, 4.38), (668.5, 1436, 4.68), (679, 1436, 4.83), (692, 1436, 4.82), (704, 1436, 4.66), (713, 1436, 4.2)], [(665, 1455, 4.05), (667, 1455, 4.36), (671.5, 1455, 4.60), (680, 1455, 4.71), (691, 1455, 4.70), (701, 1455, 4.56), (709, 1455, 4.2)]], [], E, .036, (9, 9))
    bl = [[S(x, y, u) for x, y, u in r] for r in (((664.5, 1452, 4.30), (669, 1452, 4.60), (679, 1452, 4.74), (692, 1452, 4.73), (703, 1452, 4.55)), ((664, 1459, 4.30), (668.5, 1459, 4.62), (679, 1459, 4.77), (692, 1459, 4.76), (703, 1459, 4.57)))]; board(G, bl, .030, .0015); keep += [np.array(r) for r in bl]      # belt
    # arms: the right one hangs from the shoulder to a wide sleeve below the staff, the left comes from behind Barros
    sR, eR, sL, eL = S(668, 1408, 4.15), S(643.5, 1467, 4.66), S(704, 1412, 4.45), S(699, 1458, 4.84); G.T([sR, mid(sR, eR), eR], [.070, .060, .056], k=.006); G.T([sL, mid(sL, eL), eL], [.078, .072, .062], k=.006)
    sl = skin([[(640, 1430, 4.90), (645, 1430, 5.10), (650, 1431, 5.02), (652, 1431, 4.80)], [(638, 1448, 4.72), (643, 1448, 4.98), (650, 1448, 4.88), (653, 1448, 4.66)], [(636, 1466, 4.52), (641, 1468, 4.84), (649, 1467, 4.82), (654, 1465, 4.55)], [(639, 1478, 4.45), (643, 1478.5, 4.66), (650, 1477, 4.68), (655, 1476, 4.48)]], [(((.5, 2.2), (2.4, 1.2)), .5, .022)], E, .036, (9, 9)); keep += [sl[0], sl[:, 9]]; G.T([eR, wR - UP * .02], [.050, .036], k=.004)
    tub([eL, mid(eL, wL), wL + unit(eL - wL) * .035], [.062, .058, .050], [.060, .056, .048], [(((.15, -60), (.5, 10), (.8, 60)), .05, .014)]); u_ = unit(wL - eL); drum(G, wL - u_ * .070, wL - u_ * .012, [.054, .060], .0015); drum(G, wR - UP * .055, wR - UP * .004, [.040, .045], .0015)
    # scarf: a flat turned mass on his right breast, a knot, from it four hard folds that fan out over the left shoulder; its upper edge stands off the neck
    A1 = skin([[(662, 1383, 4.10), (664, 1386, 4.40), (668, 1391, 4.60), (674, 1395, 4.74), (677, 1396, 4.74)], [(657, 1392, 4.14), (661, 1393, 4.56), (666, 1396, 4.80), (672, 1399, 4.92), (677, 1400, 4.88)], [(656, 1402, 4.14), (659.5, 1402, 4.60), (665, 1403, 4.86), (672, 1404, 4.95), (677, 1404, 4.88)], [(659, 1408, 4.12), (662, 1408.5, 4.52), (667, 1409, 4.72), (673, 1409, 4.80), (677, 1407, 4.78)]], [(((1.1, .6), (1.5, 3.9)), .35, .010)], E, .030, (9, 9)); keep += [A1[0], A1[-1], A1[:, 9]]
    A2 = skin([[(677, 1395.5, 4.74), (684, 1391, 4.74), (695, 1388.5, 4.62), (707, 1387, 4.40), (718, 1384, 4.05)], [(677, 1399, 4.86), (685, 1397, 4.92), (696, 1396, 4.86), (709, 1394, 4.66), (721, 1391, 4.25)], [(677, 1403, 4.86), (685, 1405, 4.95), (696, 1407, 4.92), (709, 1407, 4.74), (721, 1405, 4.30)], [(677, 1407, 4.80), (685, 1411, 4.86), (694, 1415, 4.84), (704, 1417.5, 4.72), (716, 1418, 4.40)]], [], E, .028, (9, 9)); keep += [A2[0], A2[-1]]
    for a, b, h in (((678, 1398, 4.93), (712, 1391.5, 4.66), .034), ((678, 1401, 4.95), (713, 1399.5, 4.74), .040), ((678, 1404, 4.94), (711, 1407.5, 4.80), .038), ((678, 1407, 4.88), (704, 1414, 4.82), .030)):      # each fold: a soft back and a hard lower edge over a cut
        a, b = S(*a), S(*b); m_ = mid(a, b) + E * .006; w = unit(np.cross(b - a, E)); w = w * np.sign(w @ UP); G.T([a, m_, b], [.013, .020, .024], [h * .45] * 3, E, k=.003); G.T([p - w * o + E * .014 for p, o in ((a, .015), (m_, .022), (b, .026))], [.0035, .0055, .0065], [.020] * 3, E, k=.001, sub=True); keep += [spline(np.array([p - w * o + E * .008 for p, o in ((a, .012), (m_, .018), (b, .021))]), 6), spline(np.array([p - w * o - E * .008 for p, o in ((a, .015), (m_, .022), (b, .026))]), 6)]
    kn_ = Ps((673.5, 1396, 4.93), (678, 1395, 4.98), (680, 1401, 5.00), (678, 1407.5, 4.95), (673.5, 1407, 4.92)); G.T(kn_[1:4], [.013, .016, .014], [.018, .022, .018], E, k=.002); keep.append(spline(np.array(kn_[1:4]), 5) + E * .02); G.T(Ps((674.5, 1394, 4.98), (674.8, 1401, 5.03), (674, 1408.5, 4.95)), .0035, .016, E, k=.001, sub=True)
    ed = [Ps((663, 1383, 4.10), (657, 1391, 4.10), (654.5, 1401, 4.05)), Ps((660, 1382, 4.00), (654.5, 1390, 3.95), (653, 1401, 3.90))]; board(G, ed, .022, .0015); keep += [np.array(r) for r in ed]; G.T(Ps((683, 1392, 4.40), (690, 1390, 4.10), (697, 1386, 3.75)), [.030, .034, .034], k=.006)      # the far side of the scarf and its roll behind the neck
    # the strap across the plate, its buckle and the loose end
    ht = lambda *q: np.array([G.hit(p) for p in q]); e_ = [ht((666, 1411), (670, 1422), (675.5, 1434), (683, 1448)), ht((671.5, 1411), (675, 1420), (680.5, 1432), (688, 1446))]; board(G, [e_[0] + E * .006, e_[1] + E * .006], .024, .001); keep += [e_[0] + E * .018, e_[1] + E * .018]
    [B.block([a + E * .018 + o for a, o in ((mid(e_[0][1], e_[0][2], f), -e1 * .004), (mid(e_[1][1], e_[1][2], f), e1 * .004), (mid(e_[1][1], e_[1][2], f + .22), e1 * .004), (mid(e_[0][1], e_[0][2], f + .22), -e1 * .004))], E, .012, .85) for f in (-.1, .35)]; le = [ht((671, 1426), (673.5, 1436), (676.5, 1445)), ht((674, 1425), (677, 1435), (680, 1444))]; board(G, [r + E * .016 for r in le], .022, .001); keep += [r + E * .02 for r in le]
    # raised leg in plate: thigh, knee, greave; hp, K, an = hip, knee, ankle
    G.T([hp, mid(hp, K, .5), K], [.098, .090, .078], k=.004); G.E(K, (.090, .092, .092), .004); ld = unit(an - K); td = unit(hp - K); s1 = lambda f, n=0., o=0.: K + (an - K) * f + e1 * n + E * o; G.T([K, s1(.20, .022), s1(.36, .034), s1(.55, .026), s1(.72, .012), s1(.88, .003), an], [.082, .088, .091, .085, .074, .056, .048], k=.004)
    def ringed(a, b, r0, r1, lo=0., bk=.0, n=20, cut=.030):      # a plate round the leg from a to b with a hard lower rim; lo = how far a point in front hangs down, bk = how far it is cut up behind
        t = unit(b - a); x = unit(-e1 - t * (-e1 @ t)); y = np.cross(t, x); w = np.linspace(0, 2 * np.pi, n, endpoint=False); C = np.cos(w)[:, None] * x + np.sin(w)[:, None] * y; z = (lo * np.maximum(np.cos(w), 0) ** 3 - bk * np.maximum(-np.cos(w), 0))[:, None] * t; B.loft([a + C * (r0 - .02), a + C * r0, b + z + C * r1, b + z + C * (r1 - cut)], True, [.7, 1, .45])
    ringed(K + td * .155, K + td * .090, .094, .106); ringed(K + td * .110, K + td * .045, .096, .106); ringed(K + ld * .005 + e1 * .004, K + ld * .040 + e1 * .008, .092, .103, .006, .02); ringed(K + ld * .030 + e1 * .008, K + ld * .070 + e1 * .012, .092, .103, .010, .02); ringed(K + ld * .058 + e1 * .012, K + ld * .100 + e1 * .016, .094, .105, .036, .03)
    B.ridge([s1(f, .026 - .02 * f, 0) + E * r for f, r in ((.36, .092), (.6, .083), (.84, .060))], E, .004, .004); [B.block([s1(f, .064 - .04 * f, r) + e1 * x + UP * y for x, y in ((-.010, -.012), (.010, -.012), (.010, .012), (-.010, .012))], unit(E + e1 * .3), .014, .8) for f, r in ((.42, .080), (.84, .052))]      # seam and hinges of the greave
    cq = np.radians(np.linspace(-72, 128, 9)); ta = unit(K - hp); vx = unit(E - ta * (E @ ta)); vy = np.cross(ta, vx); vy *= np.sign(vy @ UP); pl = [[p + (vx * np.cos(a) + vy * np.sin(a)) * r for a in np.linspace(np.radians(-8), np.radians(150), 9)] for p, r in ((mid(hp, K, .30), .100), (mid(hp, K, .55), .100), (mid(hp, K, .84), .094))]; board(G, pl, .024, .001); keep += [np.array([r[0] for r in pl]), np.array(pl[-1])]      # the thigh plate, cut off along the side
    B.block([p + (vx * np.cos(a) + vy * np.sin(a)) * r for p, a, r in ((mid(hp, K, .66), .16, .110), (mid(hp, K, .72), .16, .110), (mid(hp, K, .72), -.85, .094), (mid(hp, K, .66), -.85, .094))], unit(vx - vy * .3), .014, .9)      # strap
    # plated shoe with spur; the shoe and hose of the leg behind
    gr = lambda x, y, u, o=.02: (lambda p: A(p[0], p[1], G.ground(*p[:2]) + o))(S(x, y, u)); to = gr(563, 1549, 4.52); a0 = gr(598, 1557, 4.66, .05); ft = unit((to - a0) * (1, 1, 0)); z = lambda p, e: A(p[0], p[1], G.ground(*p[:2]) + e)
    G.T([z(a0 - ft * .050, .032), z(a0, .036), z(mid(a0, to, .5), .034), z(mid(a0, to, .85), .028), z(to, .024)], [.046, .052, .054, .052, .040], [.060, .058, .046, .036, .026], UP, k=.004); G.T([an, z(a0, .05)], [.050, .054], k=.006)
    def across(p, w, h, r=.007, hh=.012): sd_ = np.cross(UP, ft); c = [z(p, .01) + sd_ * w * np.cos(a) + UP * h * np.sin(a) - ft * .012 * np.sin(a) for a in np.linspace(.15, np.pi - .15, 9)]; B.loft([[q - ft * .016 for q in c] , [q + unit(q - z(p, .01)) * hh + ft * .008 for q in c], [q + ft * .010 - unit(q - z(p, .01)) * .02 for q in c]], True)
    [across(mid(a0, to, f), w, h) for f, w, h in ((.22, .058, .092), (.34, .058, .086), (.46, .057, .080), (.78, .055, .064))]; sp_ = [z(a0 - ft * .085, .125), z(a0 - ft * .070, .075) + E * .05, z(a0, .045) + E * .068, z(mid(a0, to, .25), .075) + E * .058, z(mid(a0, to, .30), .115) + E * .02]; G.T(sp_, .0085, k=.002); keep.append(spline(np.array(sp_), 5))
    kb, ab = S(626.5, 1507, 4.36), S(626.5, 1564, 4.34); G.T([mid(J('thighL'), kb, .4), kb, mid(kb, ab, .35) + e1 * .006, mid(kb, ab, .7), ab], [.090, .060, .058, .044, .040], k=.005); drum(G, S(626, 1521, 4.36), S(626.3, 1529, 4.36), [.060, .068], .0015); bt = gr(618, 1577, 4.62); bh = z(ab, 0); G.T([z(bh - unit(bt - bh) * .03, .035), z(mid(bh, bt), .038), z(bt, .024)], [.046, .052, .040], [.055, .048, .024], UP, k=.004); drum(G, ab - UP * .045, ab + UP * .012, [.056, .050], .002); G.T([ab, z(bh, .03)], .042, k=.004)
    # skirt of mail: over the thigh its hem runs down slanting, behind it hangs lower
    M1 = skin([[(653, 1455, 4.36), (659, 1456, 4.54), (666, 1457, 4.66), (675, 1458, 4.72), (684, 1458, 4.71), (694, 1458, 4.55)], [(645, 1469, 4.40), (651, 1474, 4.69), (658, 1484, 4.76), (667, 1492, 4.76), (677, 1494, 4.72), (690, 1492, 4.56)], [(636, 1479, 4.50), (640.5, 1489, 4.93), (648, 1501, 4.86), (656, 1513, 4.70), (669, 1521, 4.64), (686, 1520, 4.52)]], [], E, .030, (10, 8)); M2 = skin([[(642, 1505, 4.15), (651, 1507, 4.38), (661, 1509, 4.48), (674, 1510, 4.44)], [(643.5, 1523, 4.20), (653, 1529, 4.46), (663, 1530, 4.54), (676, 1524, 4.50)]], [], E, .030, (12, 9))
    def rings(P, o, m, c1, h=.0065):      # chain mail: a light sheet of its own over the grid P, its rows standing up and down in turn, the rims sunk
        P = np.asarray(P, float); y, x = np.meshgrid(np.linspace(0, len(P) - 1, m), np.linspace(0, c1 * (P.shape[1] - 1), 15), indexing='ij'); at = lambda Q: np.stack([map_(Q[..., k], y, x) for k in range(3)], -1); Nn = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True) + 1e-9; Nn *= np.sign((Nn @ E).mean()); i, j = np.indices(y.shape); d = o + h * (-1.) ** i + .35 * h * (-1.) ** (j + i // 2); d[0] = d[-1] = o - .014; d[:, 0] = d[:, -1] = o - .014
        Q = at(P) + at(Nn) * d[..., None]; q = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); q = q / (np.linalg.norm(q, axis=2, keepdims=True) + 1e-9); q *= np.sign((q * at(Nn)).sum(2, keepdims=True)); k = np.arange(y.size).reshape(y.shape); B.put(Q.reshape(-1, 3), tri(np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)), unit(q + at(Nn) * .6).reshape(-1, 3), .95)
    from scipy.ndimage import map_coordinates; map_ = lambda q, y, x: map_coordinates(q, [y, x], order=1); rings(M1, .022, 24, .80); rings(M2, .022, 9, .9, .005)
    rings([[p + (vx * np.cos(a) + vy * np.sin(a)) * .088 for p in (mid(hp, K, f) for f in (.34, .45, .56, .74))] for a in np.radians(np.linspace(-6, -80, 6))], .006, 10, 1., .005)
    for P, c1 in ((M1, .80), (M2, .95)):      # the looped hem
        h_ = P[-1, :int(c1 * P.shape[1])]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h_, axis=0), axis=1))]; dn = unit((P[-1] - P[-3]).mean(0)); m_ = int(l[-1] / .029)
        for x in (np.arange(m_) + .5) / m_ * l[-1]: p = A(*[np.interp(x, l, h_[:, k]) for k in range(3)]) + dn * .010; al = unit(h_[-1] - h_[0]); n = unit(np.cross(al, dn)); n = n if n @ E > 0 else -n; B.block([p + n * .012 + (al * np.cos(w) + dn * np.sin(w)) * .0155 for w in np.arange(6) * np.pi / 3], n, .016, .7)
    # flat scabbard behind the legs, and the cloak behind him that closes the hollows
    sc = [[S(642.5, 1508, 4.20), S(644, 1508, 4.38), S(657, 1508, 4.42), S(660, 1508, 4.30)], [S(642.5, 1538, 4.26), S(644.5, 1538, 4.44), S(658.5, 1537, 4.50), S(661.5, 1537, 4.36)], [S(645.5, 1576, 4.30), S(647.5, 1577, 4.48), S(660.5, 1581, 4.56), S(663, 1582, 4.42)]]; board(G, sc, .040, .0015); keep += [np.array(sc[-1]), np.array([r[1] for r in sc]), np.array([r[2] for r in sc])]
    lw = lambda x, u: gr(x, 1590, u, -.05); board(G, [Ps((664, 1392, 3.75), (684, 1390, 3.70), (712, 1392, 3.75)), Ps((652, 1425, 3.80), (684, 1425, 3.70), (716, 1425, 3.80)), Ps((640, 1470, 3.90), (684, 1470, 3.75), (712, 1470, 3.80)), Ps((632, 1520, 3.95), (676, 1520, 3.80), (704, 1520, 3.85)), [lw(628, 3.95), lw(668, 3.85), lw(700, 3.9)]], .05); G.T(Ps((684, 1410, 4.1), (684, 1455, 4.1), (680, 1505, 4.05)), [.12, .12, .11], [.09] * 3, E, k=.01)
    # staff: turned, thicker above the banner's foot, with rings, a neck, a knob and a cross
    pf = [(1606, .0168), (1337.5, .0168), (1337, .029), (1333.5, .029), (1333, .0205), (1320.5, .0205), (1320, .027), (1317.5, .027), (1317, .0205), (1304.5, .0205), (1304, .027), (1301.5, .027), (1301, .0205), (1288.5, .0205), (1288, .029), (1285, .029), (1284.5, .0205), (1279, .018), (1278, .028), (1275.5, .030), (1273.5, .024), (1272.5, .016), (1271, .023), (1268, .028), (1265, .022), (1263.5, .010), (1262, .008)]
    a, b = axis(1606), axis(1262); wy_ = lambda y: float((axis(y) - a) @ (b - a) / ((b - a) @ (b - a))); B.turned(a, b, [(wy_(y), r) for y, r in pf], 10); cr = axis(1257.5); [B.loft([[c + unit(x_) * a + E * b for a, b in ((-w0, -.008), (w0, -.008), (w0, .008), (-w0, .008))] for c, w0 in ((p, .010), (mid(p, q_), .006), (q_, .011))], False, ends=True) for p, q_, x_ in ((cr - e1 * .036, cr + e1 * .036, UP), (cr - UP * .040, cr + UP * .042, e1))]
    # banner: hard folds, the last strip a thick fringed hem; castles along the folds, five shields between
    fx = ((639.5, 645, 5.18), (647.5, 650, 5.10), (655, 654.5, 5.02), (657.5, 656, 4.66), (663, 657.5, 4.58), (666, 659.5, 4.74), (672.5, 664, 4.68), (679, 669, 4.48), (681.5, 672, 4.12), (690, 678, 3.98), (693.5, 681, 4.08)); dU = 0; ty = (1287, 1287.5, 1289, 1291, 1293, 1293, 1294, 1297, 1300, 1303, 1303.5); by = (1339, 1341, 1343, 1344.5, 1345.5, 1347, 1350, 1354, 1356, 1358, 1358); fl = [[S(a + (b - a) * f, y0 + (y1 - y0) * f, w + dU - .10 * f) for (a, b, w), y0, y1 in zip(fx, ty, by)] for f in (0, .5, 1)]; board(G, fl, .020, .0012); board(G, [[S(a + (b - a) * f, y0 + (y1 - y0) * f, w + dU - .10 * f) for a, b, w, y0, y1 in ((693, 680, 4.08, 1302.5, 1358), (703.5, 691, 4.10, 1305, 1359.5))] for f in (0, .5, 1)], .040, .001); keep += [np.array(r) for r in fl]
    dn = unit(fl[2][6] - fl[0][6])
    def on(x, y, w, sh):      # small relief on the banner: each outline in half widths, x to the right, y up
        try: p = G.hit((x, y))
        except AssertionError: return
        n = unit(G.grad(p[None])[0]); n = n if n @ E > 0 else -n; r = unit(np.cross(n, dn)); r = r * np.sign(r @ e1); [B.block([p + r * a * w - dn * b * w for a, b in o], n, h, .85) for o, h in sh]
    q_ = lambda x0, y0, x1, y1: ((x0, y0), (x1, y0), (x1, y1), (x0, y1)); castle = [(q_(-1, -1.1, 1, .1), .014), (q_(-.5, .1, .5, .8), .012), *[(q_(x - .2, .8, x + .2, 1.25), .012) for x in (-.4, .4)]]; shield = [(((-1, 1), (1, 1), (1, -.4), (0, -1.2), (-1, -.4)), .012)]
    [on(x, y, .015, castle) for x, y in ((652, 1297), (651.6, 1309), (651.5, 1321), (651.5, 1333), (668.5, 1299), (677, 1303), (674.5, 1317), (671.5, 1331), (661.5, 1340), (687, 1312), (684, 1326), (680.5, 1340))]; [on(x, y, .013, shield) for x, y in ((671.5, 1307), (669.8, 1314.5), (668, 1322), (664.3, 1316), (666, 1330))]
    [B.ridge([S(a + (b - a) * f + x, y0 + (y1 - y0) * f, 4.175 - .10 * f) for x in (0, 3.2)], E, .003, .006) for f in np.linspace(.03, .97, 20) for a, b, y0, y1 in ((694, 681, 1303, 1358),)]      # the fringe at the hem
    # hands: knuckles, ways of the fingers and thumbs drawn on the photo, bent round the staff
    def fingers(w, kn, F, th, p):
        a, b = np.array(kn[0]), np.array(kn[-1]); m = (a + b) / 2; hw = np.linalg.norm(a - b) / 2 + .010; board(G, [[w + (b - a) * .30, w - (b - a) * .30], [mid(w, m, .55) + (b - a) * .43, mid(w, m, .55) - (b - a) * .43], [b, a]], .040, .008)
        for f, r_ in zip(F, (.0140, .0146, .0140, .0126)): f = np.array(f); G.T(f, r_ * np.array([1.05, 1.08, 1.0, .86])[:len(f)], k=.001); c = spline(f, 4); keep.append(c + p * .010); keep.append(c + p * .004 + unit(b - a) * .012)
        G.T(th, [.017, .0155, .0140, .0125][:len(th)], k=.0025)
    Rk = Ps((643, 1401, 5.13), (641.8, 1405.8, 5.14), (642, 1410.8, 5.14), (643.3, 1415.5, 5.13)); fingers(wR, Rk, [[k, S(*a), S(*b)] for k, a, b in zip(Rk, ((648, 1399.5, 5.23), (648, 1404, 5.24), (648.3, 1409.3, 5.24), (649.3, 1414.3, 5.23)), ((654, 1400.5, 5.13), (654.8, 1405.6, 5.14), (654.6, 1411, 5.14), (653.8, 1416, 5.12)))], Ps((647, 1422, 4.99), (645.5, 1410, 4.97), (646, 1398, 4.97)), E)
    Lk_ = Ps((663.5, 1445.5, 5.19), (665, 1450, 5.21), (665.3, 1454.8, 5.21), (664, 1459.3, 5.18)); fingers(wL, Lk_, [[k, S(*a), S(*b)] for k, a, b in zip(Lk_, ((655.5, 1441.5, 5.23), (655.5, 1446.3, 5.24), (655.7, 1451.3, 5.24), (656.2, 1456.3, 5.23)), ((648.8, 1443.5, 5.13), (648.6, 1448.4, 5.13), (649, 1453.4, 5.13), (650, 1458.2, 5.12)))], Ps((669, 1450, 5.07), (662, 1442, 5.03), (658.5, 1434.5, 5.01)), E)
    marks(G, M, handR=S(647, 1410, 5.02), handL=S(661, 1452, 5.05), kneeR=K, ankleR=an); keep.append(np.array(hd((.032, -.004, .0), (-.032, -.004, .0), (.032, -.008, .012), (-.032, -.008, .012), (0, -.03, -.03), (0, -.02, -.05), (.018, -.012, .018), (-.018, -.012, .018), (0, -.022, -.015), (.04, -.004, .014), (-.04, -.004, .014), (.018, -.012, -.062), (-.018, -.012, -.062), (0, -.016, -.062), (.045, .005, -.02), (-.045, .005, -.02), (0, -.03, 0), (0, -.034, -.02), (0, -.036, -.036), (0, -.020, -.08), (0, -.014, -.10), *[(s * x, y, z) for s in (1, -1) for x, y, z in ((.060, .045, -.07), (.045, .020, -.092), (.022, -.002, -.106), (.050, .012, -.045), (.040, .004, -.065), (.062, .030, -.012), (.022, -.014, -.030), (.014, -.022, -.044), (.030, -.004, -.05))])))
    fin, share, near, hc = G.finish, .82, np.vstack([np.reshape(k, (-1, 3)) for k in keep]), G.H((0, .06, -.03))
    def light(tris):      # like keen(), but it starts from more triangles and the head counts most: its forms are ten times finer than the cloth's
        from scipy.spatial import cKDTree
        g = fin.__globals__; old = g['slim']; T = cKDTree(near)
        def slim_(v, t, n): return old(v, t, n) if n == 2500 else thin(*(q := old(v, t, 8 * n)), n, (1 + 40 * smooth(.040, .012, T.query(q[0])[0])) * (1 + 24 * smooth(.16, .12, np.linalg.norm(q[0] - hc, axis=1))))      # 2500 = the light copy for the neighbours
        g['slim'] = slim_
        try: return B.finish(G, fin, tris, share)
        finally: g['slim'] = old
    G.finish = light; heed(G, [(S(*p), .13, 1.) for p in ((637, 1262, 5.2), (650, 1300, 4.9), (668, 1300, 4.9), (668, 1330, 4.8), (692, 1330, 4.6), (649, 1335, 4.9))])
afonso_sousa.tris = 13950
