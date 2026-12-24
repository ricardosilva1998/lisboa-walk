# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The back half of the west row, from the prow backwards: Zurara (quill and chronicle), Nuno Gonçalves (cap, palette, brush), Camões (laurel, ruff, the sheet of verses),
Frei Henrique de Coimbra (cross held up), Frei Gonçalo (praying, looks up), Mendes Pinto (bowed over a staff), Queen Filipa (kneels, prays), Infante D. Pedro (kneels, sword at the chest).
One function per figure, called by sculpt.py. MARKS = pixels on photo 33 (1608 wide, the solved camera); the poses are read off them."""
from sculpt import *
from hair import bob
MARKS = dict(
    zurara=dict(head=(994, 1661), handR=(999, 1714), handL=(1033, 1743), kneeL=(1056, 1790), ankleL=(1064, 1859)),
    nuno_goncalves=dict(head=(934, 1694), handR=(908, 1802), handL=(940, 1786), palette=(961, 1778), kneeL=(999, 1855), ankleL=(983, 1896)),
    camoes=dict(head=(817, 1733), handL=(857, 1714), handR=(827, 1835), kneeL=(882, 1863), ankleL=(905, 1925), ankleR=(773, 1988)),
    henrique_coimbra=dict(head=(683, 1789), hands=(765, 1759), cross=(815, 1668), ankleR=(636, 2046)),
    goncalo=dict(head=(617, 1814), hands=(646, 1860)),
    mendes_pinto=dict(head=(564, 1846), handR=(551, 1869), handL=(542, 1887), kneeL=(573, 2008), ankleL=(564, 2055), staff=(543, 2080)),
    filipa=dict(head=(481, 1906), hands=(485, 1953)),
    pedro=dict(head=(408, 1876), handR=(418, 1932), kneeR=(382, 2027), ankleR=(340, 2063)))
# Read off photo 33 (pixels of its solved camera, 1608 wide) for the carving helpers: FOLDS = the main valley lines of each figure, PANELS = outlines of cloth panels and flat things.
# Photo 33 is small (one pixel = 2.5 cm): lines are good to about 2 pixels. Filipa is half hidden by the lamp sphere there; photos 28 and 118 show her.
FOLDS = dict(
    zurara=[[(1040, 1692), (1068, 1705), (1068, 1731), (1053, 1746)], [(1044, 1694), (1040, 1720), (1048, 1741)], [(1010, 1701), (1001, 1731), (993, 1750)], [(1042, 1769), (1070, 1801)], [(1061, 1806), (1055, 1863)],
        [(1006, 1836), (1010, 1895)], [(1023, 1844), (1027, 1893)], [(1040, 1844), (1040, 1887)], [(1027, 1825), (1050, 1845)], [(1010, 1671), (1040, 1679), (1027, 1701)]],
    nuno_goncalves=[[(931, 1750), (933, 1801), (936, 1836), (943, 1872), (939, 1908)], [(899, 1758), (899, 1823), (911, 1887), (914, 1925)], [(916, 1808), (931, 1844), (942, 1870)], [(948, 1831), (961, 1865), (969, 1908)],
        [(984, 1821), (982, 1855)], [(903, 1724), (896, 1763), (903, 1795)], [(903, 1797), (918, 1801)], [(918, 1844), (916, 1915)], [(933, 1876), (928, 1919)], [(982, 1857), (976, 1898)], [(965, 1818), (991, 1818), (1027, 1846), (980, 1856)]],
    camoes=[[(772, 1818), (767, 1864), (754, 1896)], [(781, 1827), (777, 1873), (767, 1910)], [(763, 1802), (804, 1815)], [(834, 1766), (834, 1809)], [(781, 1763), (797, 1782), (774, 1795)], [(774, 1794), (795, 1799)],
        [(784, 1860), (806, 1873), (784, 1880)], [(790, 1861), (793, 1879)], [(800, 1864), (801, 1880)], [(786, 1882), (774, 1942), (779, 1990)], [(877, 1864), (871, 1896)], [(850, 1766), (877, 1766), (868, 1736)],
        [(859, 1791), (877, 1827), (898, 1855)], [(868, 1798), (896, 1837)]],
    henrique_coimbra=[[(663, 1813), (670, 1849), (670, 1883)], [(702, 1813), (687, 1866)], [(672, 1898), (663, 1958), (675, 2017)], [(682, 1910), (680, 1971), (687, 2014)], [(670, 1893), (716, 1895)], [(709, 1898), (709, 1958), (687, 2017)],
        [(716, 1900), (760, 1934), (770, 1995)], [(721, 1929), (736, 1983), (721, 2014)], [(626, 2043), (651, 2034), (721, 2017), (770, 1997)], [(663, 1895), (643, 1983), (619, 2041)], [(711, 1837), (745, 1820), (774, 1803)],
        [(716, 1786), (760, 1764)], [(740, 1832), (745, 1866), (760, 1849)]],
    goncalo=[[(605, 1895), (634, 1917), (660, 1897)], [(614, 1861), (639, 1890)], [(626, 1920), (617, 1946), (605, 1983), (595, 2019)], [(639, 1920), (646, 1983), (639, 2031)], [(619, 1958), (614, 2043)], [(629, 1970), (626, 2050)],
        [(601, 1842), (600, 1876)], [(597, 2056), (622, 2063)], [(602, 1837), (639, 1832), (648, 1847), (605, 1854)]],
    mendes_pinto=[[(512, 1884), (506, 1906), (525, 1921), (542, 1906)], [(514, 1874), (540, 1880)], [(514, 1940), (544, 1946)], [(523, 1949), (527, 1961)], [(531, 1957), (557, 1979), (585, 1991)], [(523, 1970), (546, 1991), (566, 2002)],
        [(564, 2004), (585, 2011)], [(566, 2013), (557, 2051)], [(506, 1912), (510, 1949), (514, 1983)], [(576, 1891), (585, 1931), (589, 1966)], [(523, 1859), (542, 1852)]],
    filipa=[[(450, 1949), (476, 1940), (489, 1957)], [(484, 1940), (493, 1957)], [(510, 2013), (536, 2034), (546, 2060)], [(506, 2017), (519, 2045), (525, 2066)], [(501, 1983), (504, 2013)], [(420, 2073), (493, 2071), (551, 2062)]],
    pedro=[[(343, 2009), (354, 2002), (369, 2013)], [(373, 1931), (362, 1970), (349, 2004)], [(379, 1949), (373, 1983), (371, 2009)], [(379, 1910), (416, 1914)], [(429, 1914), (426, 1970)], [(390, 2004), (371, 2024)],
        [(364, 2030), (341, 2062), (313, 2071)], [(396, 1983), (394, 2013)], [(409, 1983), (407, 2013)], [(386, 1979), (420, 1979)]])
PANELS = dict(
    zurara=dict(tablet=[(995, 1758), (1040, 1752), (1059, 1758), (1040, 1769), (1027, 1823), (1018, 1836), (997, 1806)], cape_on_arm=[(1040, 1692), (1068, 1705), (1068, 1731), (1053, 1746), (1040, 1720)]),
    nuno_goncalves=dict(palette=[(936, 1767), (954, 1750), (982, 1752), (997, 1780), (988, 1810), (954, 1814), (935, 1797)], cap=[(920, 1668), (939, 1664), (949, 1679), (922, 1690)], coat_flap=[(965, 1818), (991, 1818), (1027, 1846), (980, 1856)],
        collar=[(914, 1715), (931, 1731), (945, 1716), (930, 1706)]),
    camoes=dict(sheet=[(813, 1860), (868, 1860), (868, 1956), (871, 1963), (818, 1965), (816, 1949)], book=[(820, 1809), (875, 1823), (864, 1837), (813, 1823)], ruff=[(802, 1752), (816, 1763), (841, 1763), (829, 1752)],
        cloak=[(770, 1800), (761, 1818), (754, 1896), (777, 1919), (786, 1850), (806, 1814)]),
    henrique_coimbra=dict(hood=[(663, 1813), (702, 1813), (687, 1866), (670, 1883)], near_sleeve=[(706, 1798), (765, 1776), (770, 1796), (721, 1832)], habit=[(670, 1895), (716, 1895), (770, 1995), (721, 2017), (651, 2034), (626, 2043)]),
    goncalo=dict(cowl=[(602, 1837), (639, 1832), (648, 1847), (605, 1854)], sleeve=[(605, 1856), (648, 1876), (660, 1895), (634, 1917), (605, 1895)]),
    mendes_pinto=dict(cloak_behind=[(568, 1878), (585, 1906), (596, 1957), (579, 1970), (574, 1906)], cloak_near=[(504, 1869), (531, 1861), (506, 1910), (512, 1970)], breeches=[(516, 1944), (557, 1953), (594, 1989), (585, 2009), (564, 2004), (519, 1981)]),
    filipa=dict(cape=[(463, 1910), (489, 1906), (501, 1931), (450, 1949), (439, 1959)], skirt=[(501, 2009), (542, 2013), (551, 2062), (493, 2071), (420, 2073)]),
    pedro=dict(cloak=[(377, 1906), (371, 1927), (351, 1991), (343, 2009), (345, 2045), (371, 2009), (381, 1970)], collar_roll=[(377, 1906), (401, 1901), (420, 1912), (401, 1916)], mail_sleeve=[(379, 1921), (396, 1923), (394, 1940), (379, 1940)],
        tunic_skirt=[(386, 1979), (420, 1979), (416, 2013), (386, 2013)]))
HEAD = (0, .085, .02)      # the middle of a head, from between the eyes
SKULL = (0, .092, .0)      # the middle of the skull at eye height

def P(G, px, du=0.): return G.see(px, G.spot['head'][0] + du)      # the point of a pixel, du metres nearer the camera (west, negative) than the head
def seat(G, M, dirs, sex='male'):
    """Where the hip has to be so that the head sits on its pixel: the head hangs on the hip through the trunk directions only."""
    m, b, W = person(sex, 1., (0, 0, 0), *dirs, {}, {}, FACE, (), 1.08); return P(G, M['head']) - W(b.to('head', b.eye + A(*HEAD)))
def plant(G, p, inside=.6, lift=.09):
    """A foot read off the photo, put flat on the ramp of the model and inside its edge (the photo has the feet up to 35 cm higher: the ramp of the model is lower there)."""
    w = G.world(p); w[0] = max(w[0], inside - float(edge(min(w[1], 0)))); q = G.local(w); return A(q[0], q[1], G.ground(q[0], q[1]) + lift)
def fill(G, t=.07, k=.03, back=.06):
    """Cloth hanging between the legs down to the ramp, so no air shows under a figure."""
    a, b = G.J('footL'), G.J('footR'); h = (G.J('thighL') + G.J('thighR')) / 2 + A(0, back, 0); m = (a + b) / 2 + A(0, back, 0); n = np.cross(unit((a - b) * (1, 1, 0)), UP); w = np.linalg.norm((a - b)[:2]) / 2
    G.T([h, (h + m) / 2, (m[0], m[1], G.ground(m[0], m[1]) - .05)], [.16, w * .8 + .08, w + .06], t, n, k=k)
def back(G, x, y=.08): return (x, y, G.ground(x, y) + .09), (x, -1, .1), (2 * x, -1, -.1)      # the leg that stands behind
def step(G, M, hip, t='L', far=False):
    """Knee and ankle of a leg read off the photo: the knee one thigh from the hip, the ankle one shin below it."""
    h = hip + A(.092 if t == 'L' else -.092, 0, 0); kn = G.reach(M['knee' + t], h, .404); an = plant(G, G.reach(M['ankle' + t], kn, .387, far)); return an, kn - (h + an) / 2
def pray(h, d, up=(0, -.35, 1)): return arm(h + A(d * .028, .03, -.07), (d * .8, .3, -.7), up, (-d, 0, 0), (.08, .1, .08), (.2, .2))      # a flat hand, palm against the other one
def grip(w, d, pole, hand, palm): return arm(w, pole, hand, palm, (1.2, 1.4, .9), (.8, .6))      # a closed hand round a pole
def band(G, z, r=(.090, .108), w=.02, t=.012, y=.092, k=.005, n=16, tilt=0., **kw):
    """A band round the skull, in the head's own axes: z above the eyes, r = half width and half depth, w = half height, t = half thickness. Hat band, wreath, crown, the hair ring of a friar."""
    a = np.linspace(0, 2 * np.pi, n + 1); p = [G.H((r[0] * np.sin(q), y - r[1] * np.cos(q), z + tilt * np.cos(q))) for q in a]; return G.add(tube(p, t, w, G.Rh[:, 2], 3, **kw), k)
def crop(G, length=.035, fringe=.035, seed=0, **kw): return hair(G, length, fringe, out=.008, flare=.010, front=.055, depth=.006, seed=seed, **kw)      # page cut that ends at the ear lobe: cheeks and jaw stay free
def robe(G, hem, grow=.03, flare=(.30, .26), folds=5, depth=.022, lean=0., phase=0., k=.03, start=0.):
    """Gown or habit from the shoulders to `hem` below the hips: few deep folds with sharp ridges (round valleys), beginning `start` below the waist."""
    N, C, S = G.J('neck'), G.J('chest'), G.J('spine'); fr = -G.b.rot_of('pelvis')[:, 1]; hp = (G.J('thighL') + G.J('thighR')) / 2; g = grow
    p = [N + (C - N) * .12, (N + C) / 2, C, S, hp, hp - UP * hem * .5 + fr * lean * .5, hp - UP * hem + fr * lean]
    w = [.165 + g, .19 + g, .165 + g, .16 + g, .185 + g, (flare[0] + .185 + g) / 2, flare[0]]; t = [.10 + g, .125 + g, .115 + g, .11 + g, .125 + g, (flare[1] + .125 + g) / 2, flare[1]]; s0 = np.linalg.norm(np.diff(p[:4], axis=0), axis=1).sum() + start
    G.add(tube(p, w, t, fr, 6, info=True), k, disp=lambda X, Y, Z, U: depth * smooth(s0 - .05, s0 + .25, U[0]) * (np.abs(np.sin(folds * U[1] / 2 + phase + .5 * np.sin(U[1] + 1))) - .4))
    for q in 'LR': G.add(tube([(N + C) / 2, G.J('upper' + q)], [.12 + g, .075 + g]), k)
    return p
def drape(G, t, r=(.115, .10, .085), to=1., k=.05):      # cloth lying on a leg that pushes out of a robe
    a, b, c = G.J('thigh' + t), G.J('shin' + t), G.J('foot' + t); e = b + (c - b) * to; G.T([a, (a + b) / 2, b, e], [r[0], r[0], r[1], r[2]], k=k)
def mantle(G, hem=.85, wide=(.24, .36), off=.07, folds=4, amp=.05, th=.022, seed=0, side=0.):
    """A cloak from both shoulders down the back, as real cloth with a few deep folds; side moves its hem to the figure's left."""
    N = G.J('neck'); R = G.b.rot_of('chest'); sd, bk = R[:, 0], R[:, 1]; rows = []
    for i, f in enumerate(np.linspace(0, 1, 4)):
        w = wide[0] + (wide[1] - wide[0]) * f; c = N + bk * (off + .05 * f) - UP * (hem * f - .02) + sd * side * f; rows.append([c + sd * w * q - bk * (.10 * (1 - f) + .03) * q * q for q in (-1, -.5, 0, .5, 1)])
    cloth(G, rows, th, folds=folds, amp=amp, width=.07, seed=seed, k=.015)
    for d in (1, -1): G.T([N + sd * d * .06 + UP * .01 + bk * .02, G.J('upper' + 'RL'[d > 0]) + UP * .045, G.J('upper' + 'RL'[d > 0]) + sd * d * .05 - UP * .06], [.05, .075, .06], [.03, .035, .03], UP, k=.02)      # where it lies on the shoulders
def cut(G, skip=(), th=.018, wd=(.05, .022), only=None):
    """Lay the panels and carve the valleys noted for this figure on photo 33 (PANELS, FOLDS). skip = panel names and numbers of folds to leave out; th, wd = thickness of the panels, (width, depth) of the valleys."""
    for n, q in PANELS[G.name].items():
        if n in skip or (only is not None and n not in only): continue
        try: trace(G, [(q, th, ())])
        except AssertionError as e: print('  panel left out:', n, e)      # the model has no stone under that outline yet
    trace(G, (), [(q,) + tuple(wd) for i, q in enumerate(FOLDS[G.name]) if i not in skip and (only is None or i in only)])
def shoe(G, t): boot(G, t, .22, (.07, .066, .062), 0)
def hood(G, r=.085):
    """The cowl of a friar: a thick roll round the neck and the hood lying on the back."""
    N = G.J('neck'); R = G.b.rot_of('chest'); bk = R[:, 1]; ring(G, N + UP * .005 + bk * .01, UP + bk * .25, .105, .032, .04, k=.012); G.T([N + bk * .09, N + bk * .15 - UP * .14, N + bk * .12 - UP * .30], [.11, .10, .03], [.06, .055, .02], bk, k=.02)
def cord(G, drop=.55, side=1, x=.10):
    """The knotted rope belt of a friar with its end hanging down."""
    S = G.J('spine'); C = G.J('chest'); fr = -G.b.rot_of('pelvis')[:, 1]; sd = G.b.rot_of('pelvis')[:, 0]; c = S + (C - S) * .0; G.T([c + UP * .0, c - UP * .001], .205, .165, fr, k=.004, sub=False) if 0 else ring(G, c, UP, .205, .018, .02, squash=.80)
    a = G.hug([c + sd * side * x + fr * .2], .02)[0]; p = [a, a - UP * drop * .5 + fr * .03, a - UP * drop + fr * .05]; G.add(tube(p, .017, info=True), .004, disp=lambda X, Y, Z, U: -.012 * np.exp(-((U[0] % .16 - .08) / .022) ** 2)); return p
def friar_head(G, seed):      # shaved crown with a ring of hair, ears free
    band(G, .045, (.086, .104), .028, .014, tilt=-.012, info=True, k=.006)

def zurara(G):
    """Gomes Eanes de Zurara, the chronicler: page cut, a quill in the right hand at the chest, the left hand on a written tablet that stands on his lifted left thigh; a thick scarf on the shoulders, short gown, low shoes."""
    M = MARKS['zurara']; G.size(4.25, 62); S = stance(.04, G.way((-.2, -1, -.12)), .08); hip = seat(G, M, S); hr, hl = P(G, M['handR'], -1.0), P(G, M['handL'], -1.15); an, pole = step(G, M, hip)
    G.body(hip, S, {-1: arm(hr + A(-.03, .05, -.04), (-.8, .4, -.6), (.6, -.2, .7), (.1, 1, 0), (1., 1.1, .8)), 1: arm(hl + A(.04, .05, .03), (.8, .4, -.5), (-.5, -.7, -.4), (0, .3, -1), (.6, .7, .5))},
        {1: (an, pole, G.way((0, -1, .46))), -1: back(G, -.11)}, reach=[hl + A(.2, -.1, -.5), hr + A(-.1, -.1, .25)])
    eyes(G); bob(G, length=.08, fringe=.03, seed=11); trunk(G, .42, .04, (.31, .25), folds=5, depth=.02, over=.6); [sleeve(G, t, (.10, .095, .08), 1., .012) for t in 'LR']; [shoe(G, t) for t in 'LR']; fill(G)
    N = G.J('neck'); R = G.b.rot_of('chest'); sd, bk = R[:, 0], R[:, 1]; G.T([N + sd * -.20 - bk * .10 - UP * .10, N + sd * -.17 + UP * .0, N + bk * .10 + UP * .02, N + sd * .17 + UP * .0, N + sd * .16 - bk * .13 - UP * .12, N + sd * .05 - bk * .15 - UP * .30], [.07, .085, .085, .085, .07, .045], .05, UP, k=.02)      # the scarf
    cut(G, ('tablet',), th=.014, wd=(.05, .02))
    cam = G.way((-1, 0, 0)); c = hl + A(0, 0, -.03); G.T([c + UP * .0, c - UP * .22, c - UP * .46], [.15, .16, .13], .022, cam, k=.006); G.T([c + A(-.15, 0, .03), c + A(.15, 0, .03)], .035, k=.008)      # the tablet with the roll on top
    q = G.fist('R'); G.T([q - A(.02, .03, .06), q + A(-.03, -.02, .10), q + A(-.10, .0, .24)], [.008, .022, .012], [.008, .01, .006], cam, k=.004)      # the quill
    G.mark('head', M['head'], G.H(HEAD)); G.mark('hand R', M['handR'], G.fist('R')); G.mark('hand L', M['handL'], G.fist('L')); G.mark('knee L', M['kneeL'], G.J('shinL')); G.mark('ankle L', M['ankleL'], G.J('footL'))

# begin nuno_goncalves
def nuno_goncalves(G):
    """Nuno Gonçalves, the painter (photos 33 and 31): the lean head to the prow under a tall ribbed cap with a turned-up brim, a wide coat whose collar stands off the neck, a pleated shirt tied with knotted cords, the big palette on the left thumb, the long brush in the right hand; the coat's left front lies over the raised thigh.
    All modelled as Zurara: S = pixel of photo 33 and metres west of the axis."""
    from fig_east_front import STONE, Bits, board
    from fig_west_front import chisel
    G.size(4.25, 62); B = Bits(); c_ = chisel(G, B); g, E, F, S, mid, Ps, gr, keep, hd, skin, tub, rope, lock, hand, shoe = (getattr(c_, k) for k in 'g E F S mid Ps gr keep hd skin tub rope lock hand shoe'.split())
    fc = dict(FACE, nose=1.40, chin=.006, jaww=.98, brow=.009, bone=.007, socket=.007, hollow=.006, long=.012)
    ch, hd_ = unit(E + F * .30), unit(F + E * .24 + UP * .15); D = ((ch, UP), (ch, UP), (ch, UP), (unit(ch * .4 + F), unit(UP + F * .12)), (hd_, unit(UP - F * .15))); b_, W_ = person('male', 1., (0, 0, 1), *D, {}, {}, fc, (), 1.02)[1:]; hip = A(0, 0, 1) + S(949.5, 1691.5, 5.62) - W_(b_.to('head', b_.eye)); sd = np.cross(UP, ch); sd = sd * np.sign(sd @ F)
    G.body(hip, D, {s: arm(hip + sd * .24 * s + UP * .05 - ch * .02, tuple(-ch), (0, 0, -1), tuple(-sd * s)) for s in (1, -1)}, {s: (hip + sd * .10 * s - UP * .78, tuple(ch), tuple(ch)) for s in (1, -1)}, grow=1.02, fat=STONE, pad=.10, face=fc,
        reach=Ps((872, 1690, 5.0), (1030, 1850, 6.2), (900, 1925, 6.3), (1018, 1890, 5.4), (935, 1655, 5.5)), balls=[(S(938, 1732, 5.95), .43), (S(962, 1845, 5.95), .43)]); G.fine.pop(0); G.skin.pop(1)      # two wide fine fields that just touch at the palette
    J = G.J; print('  head u', G.spot['head'][0], 'joints', {n: G.px(J(n)).round(0).tolist() + [round(-float(G.world(J(n))[0]), 2)] for n in ('head', 'neck', 'chest', 'pelvis', 'upperL', 'upperR')}, 'eye, nose, chin, crown', [G.px(G.H(p)).round(0).tolist() for p in ((0, 0, 0), (0, -.03, -.03), (0, -.01, -.115), (0, .09, .13))])
    for t in 'LR':      # the body's own limbs go: they are built from the photo
        G.T([J('upper' + t), J('fore' + t), J('hand' + t), G.tip(t)], .085, k=.002, sub=True); G.T([J('thigh' + t), J('shin' + t), J('foot' + t), G.toe(t)], .11, k=.002, sub=True); G.E(J('upper' + t), .125, .004, sub=True)
    G.T([mid(J('neck'), J('chest'), .45), J('spine'), J('pelvis'), J('pelvis') - UP * .15], [.20, .24, .26, .26], [.20, .20, .22, .22], E, k=.002, sub=True)
    # head: short hair below the cap, the ear free
    for s in (1, -1):
        for q, z1, w in ((129, -.054, .013), (141, -.060, .015), (155, -.064, .015), (170, -.066, .015)): lock((s * (q - 4), s * q, s * (q - 3), s * (q - 9)), [.082, .092, .094, .085], [.040, .010, mid(-.0, z1, .6), z1], [.012, w, w, w * .6], [.012, .015, .017, .010])
        for p0, p1, z1, w in ((74, 62, .020, .0085), (60, 50, .028, .008)): lock((s * p0, s * p0, s * p1), [.086, .094, .096], [.060, mid(.060, z1), z1], [.008, w, w * .7], [.006, .009, .006])      # short strands swept out from under the brim
        ed = lambda *q: [G.H((x + s * .008, y - .004, (z - .012) * 1.12)) for x, y, z in q]; G.E(ed((s * .084, .094, -.010))[0], (.016, .023, .038), .006, G.Rh); G.T(ed((s * .092, .070, -.022), (s * .099, .070, .008), (s * .105, .084, .029), (s * .110, .104, .025), (s * .110, .115, .000), (s * .104, .106, -.026), (s * .097, .089, -.046), (s * .091, .075, -.048)), [.0055, .0068, .0082, .0086, .0082, .0074, .0090, .0060], k=.0015); G.T(ed((s * .110, .088, .010), (s * .107, .093, -.010), (s * .101, .083, -.024)), [.013, .015, .009], k=.001, sub=True)      # ear: rim, bowl, lobe
        e = G.b.eyec[0 if (G.b.eyec[0][0] > G.b.eyec[1][0]) == (s > 0) else 1]; at = lambda x, y, z: G.Q('head', e + A(s * x, y, z)); G.E(at(0, -.002, .010), (.020, .014, .0065), .003, G.Rh, sub=True); G.E(at(0, -.0035, 0), .0150, .001)      # eye: a hollow under the brow, the ball, two lids standing off it, a drilled pupil
        G.T([at(-.020, -.011, .000), at(-.008, -.0180, .0122), at(.006, -.0175, .0126), at(.022, -.006, .004)], [.0034, .0048, .0048, .0034], k=.001); G.T([at(-.018, -.012, -.005), at(0, -.0165, -.0125), at(.020, -.006, -.005)], [.0030, .0040, .0030], k=.001); G.E(at(-.001, -.0195, .0005), (.0058, .0060, .0062), .001, sub=True)
        G.T(hd((s * .008, -.023, .013), (s * .025, -.024, .0235), (s * .043, -.013, .0265), (s * .058, .005, .017)), [.0070, .0085, .0080, .005], k=.003)      # brow
        G.T(hd((s * .015, -.028, -.040), (s * .029, -.019, -.058), (s * .034, -.008, -.080)), [.0035, .0052, .0035], k=.004, sub=True); G.T(hd((s * .060, .022, -.050), (s * .050, .010, -.072), (s * .042, .004, -.092)), [.004, .009, .004], k=.010, sub=True)      # the furrow beside the mouth, a lean cheek
    G.T(hd((-.023, -.010, -.0765), (-.010, -.022, -.0745), (0, -.026, -.0745), (.010, -.022, -.0745), (.023, -.010, -.0765)), .0036, k=.001, sub=True); G.T(hd((-.020, -.012, -.0845), (0, -.0255, -.0860), (.020, -.012, -.0845)), [.0040, .0080, .0040], k=.002); G.T(hd((-.021, -.012, -.0705), (0, -.0275, -.0675), (.021, -.012, -.0705)), [.0035, .0058, .0035], k=.002)      # a firm closed mouth
    G.E(G.H((0, -.013, -.123)), (.024, .018, .017), .013, G.Rh); [(G.T(hd((s * .073, .066, -.076), (s * .054, .030, -.112), (s * .022, .002, -.127)), [.010, .012, .012], k=.016), G.E(G.H((s * .054, .008, -.034)), (.017, .013, .009), .012, G.Rh)) for s in (1, -1)]      # chin, jaw, cheekbones
    # cap: a tall dome with ribs that meet at the top, leaning back; the brim a thick band turned up all round, open at the brow
    ca, cb_ = S(934, 1690, 5.53), S(926, 1665.5, 5.46); cu = unit(cb_ - ca); cx = unit(F - cu * (F @ cu)); cy = np.cross(cu, cx); L_ = np.linalg.norm(cb_ - ca); an = lambda X, Y, Z: np.arctan2((X - ca[0]) * cy[0] + (Y - ca[1]) * cy[1] + (Z - ca[2]) * cy[2], (X - ca[0]) * cx[0] + (Y - ca[1]) * cx[1] + (Z - ca[2]) * cx[2])
    rib = lambda X, Y, Z, U: -.004 + .010 * np.exp(-(np.sin(5.5 * (an(X, Y, Z) + .25)) / .22) ** 2) * smooth(1.0, .75, ((X - ca[0]) * cu[0] + (Y - ca[1]) * cu[1] + (Z - ca[2]) * cu[2]) / L_)
    G.add(tube([ca - cu * .01, ca + cu * L_ * .35, ca + cu * L_ * .62, ca + cu * L_ * .82 - cx * .006, ca + cu * L_ * .95 - cx * .012], [.103, .101, .086, .062, .030], [.100, .098, .084, .060, .028], cx), .004, disp=rib)
    a = np.linspace(0, 2 * np.pi, 49); vv = .012 * np.exp(-((a - np.pi) / .35) ** 2); ringp = lambda r, z: np.array([ca + (cx * -np.cos(q) + cy * np.sin(q) * .97) * (r - (.006 if abs(q - np.pi) < .2 else 0)) + cu * (z + v) for q, v in zip(a, vv)]); board(G, np.array([ringp(.107, -.026), ringp(.117, .000), ringp(.126, .030)]), .024, .002); keep += [ringp(.134, .032), ringp(.115, -.028), ringp(.114, .032)]; zz = np.array([.12, .30, .46, .60, .72, .82, .90, .96])
    for q in np.arange(11) * np.pi / 5.5 - .25: rr = np.interp(zz, (0, .35, .62, .82, .95, 1.), (.102, .100, .086, .062, .033, .012)) + .0035; n_ = cx * np.cos(q) + cy * np.sin(q); P_ = np.array([ca + n_ * r + cu * L_ * z - cx * .012 * smooth(.6, 1, z) for r, z in zip(rr, zz)]); B.ridge(P_, unit(n_ + cu * .5), .0062, .0095); keep.append(P_)
    # neck with its cords, sunk cheeks of the collar
    G.T([G.H((0, .088, -.05)), S(934, 1716, 5.50), S(934, 1730, 5.50)], [.056, .058, .085], k=.008); [G.T(P, [.014, .013, .009], k=.010) for P in ([G.H((-.066, .080, -.055)), S(934, 1712, 5.76), S(938, 1722, 5.80)], [G.H((.062, .072, -.06)), S(944, 1712, 5.62), S(941, 1722, 5.76)])]
    # the stone behind it all, down to the ramp
    G.T(Ps((935, 1732, 5.42), (936, 1750, 5.52), (938, 1775, 5.58), (942, 1800, 5.58), (946, 1822, 5.55)), [.17, .20, .20, .20, .19], [.10, .12, .12, .12, .11], E, k=.006); G.T([S(940, 1815, 5.40), S(940, 1860, 5.36), gr(940, 1920, 5.30)], [.21, .20, .20], .10, E, k=.006)
    G.T(Ps((900, 1744, 5.40), (914, 1731, 5.42), (934, 1728, 5.30), (958, 1728, 5.36), (974, 1738, 5.36)), [.058, .064, .060, .062, .058], [.08, .09, .085, .09, .08], E, k=.008)
    # shirt: small standing pleats between the collar and a band
    n = 23; xs = np.linspace(919, 952, n); z_ = np.where(np.arange(n) % 2, .030, -.030); Sh = np.array([[S(934.5 + (x - 934.5) * f, y - .010 * (x - 934.5) ** 2, w - .0011 * (x - 934.5) ** 2 + q) for x, q in zip(xs, z_)] for y, w, f in ((1727, 5.88, .86), (1734, 5.96, .93), (1746, 6.02, 1.))]); board(G, Sh, .026, .0015); keep += [Sh[:, j] for j in range(1, n, 2)]
    G.T(Ps((922, 1748, 5.93), (930, 1747.5, 6.02), (939, 1745, 6.05), (948, 1741, 6.02)), .0105, k=.0015); skin([[(920, 1747, 5.92), (932, 1748, 6.00), (944, 1745, 6.00), (956, 1741, 5.92)], [(920, 1775, 5.96), (932, 1776, 6.04), (944, 1776, 6.04), (956, 1776, 5.96)], [(920, 1808, 5.90), (932, 1808, 6.0), (946, 1808, 6.02), (962, 1808, 5.96)]], [], .03, (6, 6), hem=False)
    # its standing collar, open like a cup round the neck
    q = np.linspace(-np.pi, np.pi, 33); cup = np.array([[S(934.5 + (r * np.sin(b)), y + d * np.cos(b), 5.56 + r / 40 * np.cos(b)) for b in q] for r, y, d in ((14.8, 1719.5, 9.5), (13.8, 1714.8, 9.8))]); board(G, cup, .021, .002); keep += [cup[0], cup[1]]
    # coat, right front: from the shoulder in one fall to a pointed corner
    Rf = skin([[(888, 1744, 5.36), (895, 1733, 5.60), (904, 1726, 5.72), (913, 1720, 5.74), (921, 1722, 5.78)], [(887, 1757, 5.62), (896, 1753, 5.88), (908, 1749, 6.02), (920, 1746, 6.04), (931, 1745, 6.00)], [(890, 1776, 5.78), (898, 1776, 5.98), (909, 1775, 6.12), (921, 1774, 6.12), (932.5, 1772, 6.06)], [(897, 1797, 5.84), (904, 1798, 6.00), (912, 1799, 6.12), (921, 1799, 6.12), (930, 1798, 6.04)],
        [(899, 1824, 5.84), (906, 1826, 6.00), (914, 1828, 6.12), (923, 1829, 6.12), (933, 1829, 6.02)], [(901, 1852, 5.88), (908, 1855, 6.06), (918, 1857, 6.22), (928, 1854, 6.22), (939.5, 1850, 6.12)], [(904, 1882, 5.92), (911, 1887, 6.12), (918, 1888, 6.30), (931, 1880, 6.30), (946, 1871, 6.20)]],
        [(((.5, 1.2), (2, 1.35), (4, 1.3), (6, 1.5)), .55, .052), (((.8, 2.5), (2, 2.6), (3.2, 2.9)), .45, .040), (((2.8, 2.35), (4.4, 2.5), (6, 2.9)), -.42, .046), (((1.2, .5), (3, .6)), .40, .030)], .034, (8, 9)); keep.append(Rf[:, -1]); keep.append(Rf[:, 0]); keep.append(Rf[-4])
    # its hem turns under and rolls out again behind the corner
    skin([[(903, 1872, 5.90), (912, 1878, 6.06), (924, 1882, 6.12), (937, 1884, 6.06)], [(903, 1888, 5.92), (912, 1892, 6.10), (925, 1897, 6.18), (938.5, 1896, 6.10)], [(903, 1906, 5.94), (912, 1907, 6.08), (924, 1906, 6.10), (937, 1902, 6.02)], [(903, 1924, 5.96), (912, 1924, 6.08), (921, 1922, 6.08), (930, 1916, 5.98)]], [(((.3, 1.6), (3, 1.3)), .5, .040)], .032, (7, 8), hem=True)
    # right sleeve, a stiff cuff, half behind the neighbour's arm
    tub(Ps((896, 1742, 5.52), (889, 1762, 5.72), (886, 1782, 5.92), (888, 1794, 6.10)), [.075, .095, .095, .080], [.075, .095, .095, .080], [(((.4, 20), (.7, 0), (.95, 30)), .05, .036)], .006); tub(Ps((886, 1794, 6.02), (893, 1799, 6.18), (900, 1801, 6.30)), [.078, .076, .072], [.074, .070, .066], [(((.1, -50), (.4, 0), (.3, 50)), .035, .026)])
    a0, a1 = S(896, 1799.8, 6.24), S(903, 1801.5, 6.36); tub([a0, mid(a0, a1), a1], [.070, .073, .076], [.064, .067, .070], (), .0015, 36, 3, .020)
    # coat, left front: over the shoulder and the arm that carries the palette
    Lf = skin([[(953, 1722, 5.62), (962, 1719, 5.52), (971, 1724, 5.38), (978, 1731, 5.18)], [(950.5, 1731, 5.94), (962, 1732, 5.92), (976, 1737, 5.74), (986, 1744, 5.36)], [(950, 1748, 6.00), (964, 1751, 6.00), (981, 1757, 5.86), (992, 1763, 5.46)], [(951, 1770, 6.00), (968, 1775, 6.02), (985, 1781, 5.92), (997, 1788, 5.52)], [(954, 1797, 5.96), (972, 1800, 6.00), (988, 1804, 5.92), (1000, 1808, 5.60)]], [(((.6, 2.3), (2, 2.25), (4, 2.5)), .40, .040), (((.8, 1.1), (3, 1.3)), .35, .030)], .034, (8, 9)); keep.append(Lf[:, 0])
    G.T(Ps((972, 1738, 5.44), (978, 1765, 5.58), (980, 1792, 5.62)), .085, k=.008)
    # collar: a band standing off the neck, turned over on both fronts
    C1 = skin([[(905, 1723, 5.40), (904, 1727, 5.66), (909, 1735, 5.96), (918, 1744, 6.10), (923, 1758, 6.15), (924, 1778, 6.15)], [(909.5, 1713, 5.36), (908, 1717, 5.66), (914, 1728, 5.96), (924, 1739, 6.09), (928.5, 1753, 6.13), (929, 1778, 6.13)], [(918.5, 1704, 5.30), (914.5, 1708, 5.60), (917.5, 1721, 5.92), (928, 1733, 6.08), (933, 1748, 6.11), (933.5, 1778, 6.10)]], [], .030, (6, 8)); keep += [C1[0], C1[-1]]
    C2 = skin([[(960, 1711, 5.16), (961, 1718, 5.48), (963, 1728, 5.92), (963, 1738, 6.08), (962, 1753, 6.10)], [(956.5, 1707, 5.18), (956, 1715, 5.52), (955, 1727, 5.98), (955, 1738, 6.12), (955, 1753, 6.12)], [(953, 1703, 5.12), (950.5, 1712, 5.48), (947, 1725.5, 5.97), (947, 1737, 6.10), (948.5, 1753, 6.11)]], [], .030, (6, 8)); keep += [C2[0], C2[-1]]
    B.ridge(C1[-1][3::3] + E * .013, E, .0070, .011)      # a hard rim
    C3 = skin([[(909.5, 1713, 5.36), (918, 1713, 5.02), (935, 1712, 4.92), (951, 1710, 4.98), (957, 1708, 5.14)], [(918.5, 1704, 5.30), (922, 1703, 5.10), (935, 1701, 5.04), (946, 1702, 5.02), (953, 1703, 5.12)]], [], .030, (5, 8), out=-E); keep.append(C3[-1])
    # cords with knots that tie the coat
    rope(Ps((931, 1751, 6.10), (936, 1753, 6.14), (942, 1750, 6.16), (949, 1746, 6.12)), .0095); rope(Ps((932, 1748, 6.10), (939, 1748.5, 6.15), (948, 1741.5, 6.12)), .0085)
    for x, y, w, r in ((941, 1750, 6.18, .019), (945, 1747, 6.18, .018), (943.5, 1753.5, 6.17, .014), (924.5, 1752, 6.21, .017), (923, 1757, 6.21, .015), (955, 1738, 6.13, .017), (958, 1742, 6.13, .017)): G.E(S(x, y, w), (r, r, r * .8), .002)
    rope(Ps((924, 1756, 6.20), (922, 1763, 6.20)), .0105); rope(Ps((956.5, 1740, 6.12), (961, 1744, 6.12)), .0105); rope(Ps((943.5, 1754, 6.17), (944, 1760, 6.15)), .0105)
    # palette: an oval plate with a flat side, its thumb hole; brush strokes of paint are left out
    Po = np.array(Ps(*[(x, y, 6.24 + (y - 1778) * .0022 - (x - 960) * .0024 ) for x, y in spline(np.array([(934.5, 1772), (938, 1761), (946, 1751), (957, 1744), (970, 1741), (982, 1744), (990, 1752), (993, 1764), (992, 1778), (986, 1791), (977, 1803), (965, 1812), (952, 1816), (942, 1814), (936, 1807), (935.5, 1799), (940.5, 1792), (935.5, 1786), (934, 1779), (934.5, 1772)], float), 5)[:-1]])); pc = S(962, 1778, 6.245); pn = unit(np.cross(Po[30] - pc, Po[5] - pc)); pn = pn * np.sign(pn @ E); m = len(Po); Ro = [np.array([mid(pc, p, f) + pn * o for p in Po]) for f, o in ((.5, .013), (.97, .013), (1., .009), (1., -.009), (.97, -.013), (.5, -.013))]
    V = np.vstack(Ro + [pc + pn * .013, pc - pn * .013]); i = np.arange(6 * m).reshape(6, m); j = np.roll(i, -1, 1); T3 = np.vstack([tri(np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)), np.c_[j[0], i[0], np.full(m, 6 * m)][:, ::-1] * 1, np.c_[i[-1], j[-1], np.full(m, 6 * m + 1)][:, ::-1] * 1]); G.solid(V, T3 if volume(V, T3) > 0 else T3[:, ::-1], .002); keep += [Ro[1], Ro[4]]
    Rp = np.stack([unit(np.cross(UP, pn)), np.cross(pn, unit(np.cross(UP, pn))), pn], 1); hc = S(944.5, 1779, 6.28); G.E(hc, (.030, .034, .05), .002, Rp, sub=True); keep.append(np.array([hc + Rp[:, 0] * .031 * np.cos(b) + Rp[:, 1] * .035 * np.sin(b) for b in q]))
    G.T(Ps((935, 1790.5, 6.22), (939.5, 1785, 6.35), (943.8, 1777.5, 6.39)), [.017, .0165, .0135], k=.002)      # the thumb over the edge
    for a_, b_1, c1 in (((940, 1789, 6.12), (931.5, 1787, 6.20), (928.5, 1790, 6.22)), ((940, 1793, 6.12), (932.5, 1792, 6.20), (929.8, 1795, 6.20)), ((940, 1797, 6.12), (934, 1797, 6.18), (932, 1799, 6.18))): G.T(Ps(a_, b_1, c1), [.013, .0135, .0105], k=.0015)      # finger ends behind the plate
    # brush: handle, ferrule, flat bristles
    b0, b1, b2, b3 = Ps((880, 1776.5, 6.44), (943, 1804.5, 6.47), (948.5, 1807, 6.46), (957, 1811, 6.44)); G.T([b0, mid(b0, b1, .5), b1], [.010, .0125, .0155], k=.002); bd = unit(b3 - b1); bs = unit(np.cross(bd, E)); G.T([b1, b2, b3], [.0175, .021, .026], [.0165, .014, .010], E, k=.002); [G.T([b2 + bs * o * .7, b3 + bs * o + bd * .01], .0035, k=.001, sub=True) for o in (-.012, 0, .012)] if 0 else None; keep += [np.array([mid(b0, b1, f) for f in np.linspace(0, 1, 20)]) + E * .012, np.array([b1, b2, b3, b3 + bs * .02, b3 - bs * .02])]
    # hand on the brush: its back to the walker, four fingers closed round the handle, the thumb along it
    hand((899, 1801, 6.33), (907.5, 1799.5, 6.40), ((911, 1793.5, 6.50), (912.5, 1798, 6.50), (912, 1802.6, 6.48), (909.5, 1806.8, 6.44)), ((917.5, 1794.5, 6.54), (919, 1799.2, 6.52), (918, 1804, 6.49), (915, 1808, 6.45)), ((920.5, 1798, 6.44), (921.5, 1802.5, 6.42), (920.2, 1806.8, 6.40), (917, 1810, 6.37)), ((904, 1794, 6.42), (911, 1789.5, 6.46), (918.5, 1792, 6.50)), .0, .0150)
    # tunic below the palette
    Tu = skin([[(918, 1798, 5.86), (934, 1802, 5.98), (952, 1804, 6.00), (978, 1808, 5.90)], [(921, 1820, 5.86), (937, 1822, 6.02), (954, 1819, 6.02), (978, 1822, 5.90)], [(926, 1838, 5.84), (942, 1836.5, 6.04), (956, 1829.5, 6.02), (979, 1836, 5.88)]], [(((0, 1.6), (2, 1.9)), .5, .036)], .030, (8, 9))
    # the raised thigh; the coat's left front thrown over it in two layers
    G.T(Ps((952, 1806, 5.45), (978, 1816, 5.66), (999, 1828, 5.80)), [.090, .092, .076], [.09, .09, .076], k=.008)
    T0 = skin([[(973, 1818, 5.94), (980, 1818, 6.00), (988, 1818, 6.0)], [(973.5, 1836, 5.90), (979, 1838, 5.96), (987, 1838, 5.98)], [(979, 1847, 5.90), (982, 1851, 5.94), (988, 1851, 5.96)]], [], .028, (6, 5)); keep.append(T0[:, 0])
    T1 = skin([[(998, 1799, 5.80), (987, 1799, 5.98), (976, 1804, 6.04), (968, 1809, 6.02)], [(1000, 1809, 5.98), (989, 1810, 6.10), (977, 1813, 6.12), (964, 1817, 6.08)], [(1000, 1819, 6.02), (989, 1821, 6.08), (978, 1821, 6.08), (966, 1819.5, 6.06)]], [(((.4, 1.4), (2, 1.2)), .4, .024)], .030, (7, 7)); keep.append(T1[:, -1]); keep.append(T1[8])
    Kf = skin([[(987, 1808, 5.86), (995, 1803, 5.72), (1004, 1807, 5.66), (1012, 1815, 5.62)], [(987, 1815, 6.10), (997, 1811, 6.10), (1008, 1816, 6.08), (1017, 1826, 5.98)], [(984, 1833, 6.16), (995, 1831, 6.20), (1009, 1831, 6.22), (1022, 1838, 6.12)], [(980.3, 1856, 6.15), (993, 1852, 6.24), (1008, 1846.5, 6.28), (1027.5, 1852, 6.16)]], [(((.7, 2.1), (3, 2.5)), .40, .040)], .034, (9, 9)); keep.append(Kf[:, 0]); keep.append(Kf[:, -1]); keep.append(Kf[-4])
    Tl = skin([[(1003, 1845, 5.74), (1011, 1845, 5.88), (1019, 1846, 5.98), (1025, 1849, 5.98)], [(1000, 1860, 5.66), (1006, 1862, 5.82), (1012, 1864, 5.90), (1018.5, 1866, 5.90)], [(996, 1882, 5.62), (1000, 1880, 5.70), (1004, 1877, 5.76), (1009, 1873, 5.76)]], [(((0, 1.6), (2, 1.4)), .45, .036)], .030, (8, 7)); keep.append(Tl[:, -1])      # the end that hangs behind the knee
    # the leg in its hose, a low shoe with a tongue
    G.T(Ps((997, 1834, 5.84), (993, 1853, 5.84), (988.5, 1870, 5.81), (985, 1884, 5.79), (982.5, 1894, 5.77), (981, 1902, 5.76)), [.074, .072, .062, .050, .043, .046], [.074, .072, .062, .050, .044, .046], E, k=.006); G.T(Ps((1003, 1850, 5.96), (997, 1870, 5.96), (990, 1888, 5.90)), [.012, .014, .010], k=.014)
    fp = ((974, 1911, 5.75), (982, 1908, 5.76), (992, 1904, 5.77), (1003, 1899, 5.72), (1013, 1895, 5.67)); shoe(fp, [.040, .046, .049, .046, .026], [.056, .060, .046, .032, .020], (.066, .072, .058, .044, .034)); shoe(fp, [.044, .051, .054, .051, .031], .012, (.012,) * 5)
    To = Ps((977, 1897, 5.93), (984, 1896, 5.98), (991, 1889.5, 5.92)); G.T(To, [.010, .014, .007], k=.002); keep.append(np.array(To))
    # robe behind the legs: broad flat pleats down to the ramp
    xs, ws = (902, 911, 914, 925, 929, 938, 941, 951, 953, 961, 964, 973, 976, 985, 988, 998, 1004), (5.62, 5.80, 5.60, 5.80, 5.66, 5.84, 5.58, 5.82, 5.70, 5.84, 5.60, 5.80, 5.42, 5.52, 5.36, 5.48, 5.34); Rb = np.array([[S(x + (y - 1850) * .07 * np.sin((x - 902) / 102 * np.pi), y, w + (y - 1810) * .0026 + (w - 5.72) * (y - 1810) * .004) for x, w in zip(xs, ws)] for y in np.linspace(1812, 1900, 7)] + [[gr(x + 4 * np.sin((x - 902) / 102 * np.pi), 1915, w + .24 + (w - 5.72) * .4) for x, w in zip(xs, ws)]]); Rb[:, :, 2] = np.maximum(Rb[:, :, 2], np.array([[g(*p[:2]) - .03 for p in r] for r in Rb])); i_ = np.linspace(0, len(xs) - 1, 81); Rb = np.array([[np.interp(i_, range(len(xs)), r[:, d]) for d in range(3)] for r in Rb]).transpose(0, 2, 1); board(G, Rb, .034, .002); keep.extend(Rb[:, 5 * j] for j in range(1, 16))
    # the long cloth that swings behind his head, from the chronicler's shoulder to the poet's hand
    skin([[(872, 1706, 4.60), (895, 1693, 4.75), (918, 1682, 4.86), (940, 1684, 4.90), (957, 1690, 4.95), (975, 1684, 4.80)], [(873, 1716, 4.74), (896, 1702, 4.90), (919, 1692, 5.00), (940, 1694, 5.04), (958, 1699, 5.08), (976, 1694, 4.92)], [(876, 1732, 4.72), (899, 1719, 4.86), (921, 1707, 4.96), (942, 1706, 5.00), (960, 1709, 5.02), (976, 1705, 4.88)]], [(((1.2, 0), (1.2, 5)), .4, .024)][:0], .034, (7, 7)); G.T(Ps((874, 1722, 4.5), (900, 1708, 4.6), (925, 1700, 4.7), (958, 1700, 4.75)), .06, k=.01)
    M = dict(head=(934, 1694), handR=(910, 1801), handL=(938, 1787), kneeL=(1000, 1838)); G.mark('head', M['head'], G.H(HEAD)); G.mark('hand R', M['handR'], S(910, 1801, 6.42)); G.mark('hand L', M['handL'], S(938, 1787, 6.2))
    c_.finish(hd(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((.032, -.012, 0), (.020, -.016, .003), (.044, -.004, 0), (.024, -.025, .020), (.044, -.013, .023), (0, -.03, -.03), (.010, -.02, -.04), (0, -.026, -.072), (.012, -.022, -.074), (.022, -.012, -.076), (0, -.015, -.10), (0, -.02, -.122), (.03, 0, -.125), (.098, .090, 0), (.098, .100, -.02))])); print('  bits', sum(len(b[1]) for b in B), 'triangles')
nuno_goncalves.tris = 15600

# begin camoes
def camoes(G):
    """Luís de Camões as photos 33 and 189 show him (no armour there: a buttoned doublet with shoulder wings, a ruff, short paned breeches, hose, a cloak over the right forearm and down the back): chest to the walker, the bearded head with curls and laurel in profile to the prow and lifted,
    the left hand raised open, the right hand flat on the rolled top of the long sheet of verses that hangs before the raised left leg. All modelled as Jácome: S(x, y, f) = pixel of photo 33 and figure units nearer the walker than the middle of the head (1 unit = 4.25 m = 170 pixels)."""
    from scipy.spatial import cKDTree
    from fig_east_front import STONE, Bits, block_hand, board, drum
    M = MARKS['camoes']; G.size(4.25, 68); g = G.ground; E, F = G.way((-1, 0, 0)), G.way((0, -1, 0)); uh = G.spot['head'][0]; S = lambda x, y, f: G.see((x, y), uh - f * G.k); mid = lambda a, b, f=.5: a + (b - a) * f; Ps = lambda *q: [S(*p) for p in q]; gr = lambda x, y, f, d=.03: (lambda p: A(p[0], p[1], g(*p[:2]) - d))(S(x, y, f))
    fc = dict(FACE, nose=1.35, chin=.004, jaww=1.0, brow=.007, bone=.004, socket=.005, hollow=.002, long=.010)
    ch, hd_ = unit(E + F * .35), unit(F + E * .18 + UP * .26); D = ((ch, UP), (ch, UP), (ch, UP), (unit(ch * .4 + F), unit(UP + F * .1)), (hd_, unit(UP - F * .26))); b_, W_ = person('male', 1., (0, 0, 1), *D, {}, {}, fc, (), 1.02)[1:]; hip = A(0, 0, 1) + S(833, 1730, .02) - W_(b_.to('head', b_.eye)); sd = np.cross(UP, ch); sd = sd * np.sign(sd @ F)
    G.body(hip, D, {s: arm(hip + sd * .24 * s + UP * .05 - ch * .02, tuple(-ch), (0, 0, -1), tuple(-sd * s)) for s in (1, -1)}, {s: (hip + sd * .10 * s - UP * .78, tuple(ch), tuple(ch)) for s in (1, -1)}, grow=1.02, fat=STONE, pad=.10, face=fc,
        reach=Ps((752, 1700, -.2), (912, 1700, .3), (760, 1995, .0), (910, 1950, .40), (840, 1880, .45)), balls=[(S(835, 1752, .10), .43), (S(835, 1896, .20), .42)]); G.fine.pop(0); G.skin.pop(1)      # two wide fine fields that just touch at the hand on the roll
    J = G.J; B = Bits(); keep = []; hd = lambda *q: [G.H(p) for p in q]; print('  k', G.k, 'head u', uh, 'joints', {n: G.px(J(n)).round(0).tolist() for n in ('head', 'neck', 'chest', 'pelvis')}, 'eye, nose, chin, crown', [G.px(G.H(p)).round(0).tolist() for p in ((0, 0, 0), (0, -.03, -.03), (0, -.01, -.115), (0, .09, .13))])
    for t in 'LR':      # the body's own limbs go: they are built from the photo
        G.T([J('upper' + t), J('fore' + t), J('hand' + t), G.tip(t)], .085, k=.002, sub=True); G.T([J('thigh' + t), J('shin' + t), J('foot' + t), G.toe(t)], .11, k=.002, sub=True); G.E(J('upper' + t), .115, .004, sub=True)
    G.T([mid(J('neck'), J('chest'), .55), J('spine'), J('pelvis'), J('pelvis') - UP * .15], [.20, .24, .26, .26], [.20, .20, .22, .22], E, k=.002, sub=True)
    crease = lambda D, w, h, v=.8: h * (np.where(D < 0, np.exp(-(D / w) ** 2), np.exp(-(D / (.32 * w)) ** 2)) - v * np.exp(-((D - .5 * w) / (.28 * w)) ** 2))      # a fold as at Magalhaes: rises gently, breaks off sharply, a valley right behind the edge
    def skin(P, folds=(), th=.026, n=(8, 8), turn=False, out=E, hem=True):      # cloth through a few points (rows x columns x pixel, pixel, metres); folds = [((row, column), ...), width, height] in rows and columns of P; turn = they run along the rows instead
        P = np.array([[S(*q) for q in r] for r in P]); P = P.transpose(1, 0, 2) if turn else P; m, c = P.shape[:2]; P = np.array([spline(r, n[1]) for r in P]); P = np.stack([spline(P[:, j], n[0]) for j in range(P.shape[1])], 1); v, s = np.meshgrid(np.linspace(0, m - 1, P.shape[0]), np.linspace(0, c - 1, P.shape[1]), indexing='ij')
        N_ = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N_ /= np.linalg.norm(N_, axis=2, keepdims=True) + 1e-9; N_ *= np.sign((N_ @ out).mean()); d = 0 * v
        for q, w, h in folds: q = np.array(q, float); f = np.interp(v, q[:, 0], q[:, 1]); d = d + crease((s - f) * np.sign(w), abs(w), h) * smooth(q[0, 0] - .4, q[0, 0] + .4, v) * smooth(q[-1, 0] + .4, q[-1, 0] - .4, v); r = np.unique(np.linspace(*np.searchsorted(v[:, 0], q[[0, -1], 0]).clip(0, len(v) - 1), 24).astype(int)); keep.append(P[r, np.rint((f[r, 0] + .3 * w) * n[1]).astype(int).clip(0, P.shape[1] - 1)])
        P = P + N_ * d[..., None]; board(G, P, th, .002); keep.extend([P[:, -1] if turn else P[-1]] if hem else []); return P
    def tub(C, r, t, folds=(), k=.004, m=40, n=6, open_=0.):      # a sleeve: rings round the line C, r wide and t deep towards the walker; folds = [((share of the way, degrees), ...), width, height], 0 = towards the walker, 90 = below; open_ = a hollow wall that thick
        C = spline(np.asarray(C, float), n); L = len(C); q = np.linspace(0, 1, L); r, t = (np.interp(q, np.linspace(0, 1, np.size(x)), np.ravel(x)) for x in (r, t)); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); f = E - T_ * (T_ @ E)[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True); o = np.cross(T_, f); o *= np.where(o @ (UP * -1. + F * .3) < 0, -1, 1)[:, None]
        a = np.linspace(0, 2 * np.pi, m, endpoint=False); ln = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; d = np.zeros((L, m)); Q_, A_ = np.meshgrid(ln, a, indexing='ij'); rm = float(np.mean(r))
        for p, w, h in folds:
            p = np.array([(np.interp(x, q, ln), np.radians(y) * rm) for x, y in p]); best = np.full(d.shape, 9.); D_ = np.zeros(d.shape); H = np.zeros(d.shape); ll = np.linspace(0, 1, 40); pp = np.stack([np.interp(ll, np.linspace(0, 1, len(p)), p[:, i]) for i in (0, 1)], 1); tt = np.gradient(pp, axis=0); tt /= np.linalg.norm(tt, axis=1, keepdims=True)
            for (x, y), (tx, ty), l in zip(pp, tt, ll): dy = (A_ * rm - y + np.pi * rm) % (2 * np.pi * rm) - np.pi * rm; e = np.hypot(Q_ - x, dy); i = e < best; best[i] = e[i]; D_[i] = ((Q_ - x) * -ty + dy * tx)[i]; H[i] = np.sin(np.pi * np.clip(l, .06, .94)) ** .5
            d += crease(D_, w, h) * H * smooth(2.2 * w, w, best - np.abs(D_)); i = [np.abs(ln - x).argmin() for x in pp[::3, 0]]; keep.append(np.array([C[j] + f[j] * np.cos(y / rm) * t[j] + o[j] * np.sin(y / rm) * r[j] for j, y in zip(i, pp[::3, 1])]))
        sq = (np.abs(np.cos(a)) ** 2.6 + np.abs(np.sin(a)) ** 2.6) ** (-1 / 2.6); P = C[:, None] + (np.cos(a) * sq * (t[:, None] * .96 + d))[..., None] * f[:, None] + (np.sin(a) * sq * (r[:, None] * .96 + d))[..., None] * o[:, None]
        if open_: board(G, np.concatenate([P, P[:, :1]], 1), open_, .0015); keep.append(P[-1]); return P
        V = np.vstack([P.reshape(-1, 3), C[:1], C[-1:]]); i = np.arange(L * m).reshape(L, m); j = np.roll(i, -1, 1); T3 = tri(np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)); T3 = np.vstack([T3, np.c_[i[0], j[0], np.full(m, L * m)], np.c_[j[-1], i[-1], np.full(m, L * m + 1)]]); G.solid(V, T3 if volume(V, T3) > 0 else T3[:, ::-1], k); return P
    # head: short thick curls, a laurel wreath, a pointed beard and a moustache; the face as Jácome's
    r_ = np.random.default_rng(5); cu = lambda p, z, o=0.: G.H(((.092 + o) * np.sin(p) * np.sqrt(max(1 - ((z - .04) / .10) ** 2, .05)), .095 - (.112 + o) * np.cos(p) * np.sqrt(max(1 - ((z - .04) / .10) ** 2, .05)), z))
    for i in range(80):
        z = -.035 + .165 * (i + .5) / 80; p = i * 2.39996 % (2 * np.pi) - np.pi
        if abs(p) < 1.15 and z < .062 or abs(p) < 1.9 and z < .0: continue      # face, temple and ear stay free
        G.E(cu(p, z, .004), .020 + r_.uniform(-.003, .003), .0025)
    for s in (1, -1):
        for i in range(9):      # laurel: two rows of pointed leaves from the nape to the brow
            for z0, dz in ((.050, .020), (.074, -.006)): p = s * (2.9 - i * .31); a, m_, b = cu(p, z0 + i * .004, .026), cu(p - s * .17, z0 + dz * .5 + i * .004, .046), cu(p - s * .36, z0 + dz + i * .004, .040); G.T([a, m_, b], [.009, .021, .005], [.007, .008, .004], unit(m_ - G.H((0, .095, .04))), k=.001)
        G.T(hd((s * .086, .088, -.030), (s * .092, .090, -.052), (s * .090, .084, -.070)), [.011, .014, .010], .010, G.Rh[:, 0], k=.002)      # ear
        e = G.b.eyec[0 if (G.b.eyec[0][0] > G.b.eyec[1][0]) == (s > 0) else 1]; at = lambda x, y, z: G.Q('head', e + A(s * x, y, z)); G.E(at(0, -.002, .012), (.020, .014, .0065), .003, G.Rh, sub=True); G.E(at(0, -.0035, 0), .0150, .001)      # eye: a hollow under the brow, the ball, two lids standing off it, a drilled pupil
        G.T([at(-.020, -.011, .000), at(-.008, -.0180, .0128), at(.006, -.0175, .0130), at(.022, -.006, .004)], [.0034, .0046, .0046, .0034], k=.001); G.T([at(-.018, -.012, -.005), at(0, -.0165, -.0125), at(.020, -.006, -.005)], [.0030, .0038, .0030], k=.001); G.E(at(-.001, -.0195, .0010), (.0070, .0070, .0078), .001, sub=True)
        G.T(hd((s * .008, -.021, .011), (s * .025, -.023, .0225), (s * .043, -.013, .0255), (s * .056, .005, .017)), [.0065, .0085, .0080, .005], k=.003)      # brow
        G.T(hd((s * .015, -.028, -.042), (s * .027, -.020, -.057), (s * .032, -.010, -.074)), [.003, .0042, .003], k=.005, sub=True)      # the furrow beside the mouth
        for a, w in (((s * .070, .060, -.070), .016), ((s * .058, .030, -.092), .017), ((s * .040, .004, -.108), .017), ((s * .018, -.016, -.116), .016)): G.T(hd(a, ((a[0] + s * .012) * .75, a[1] - .012, a[2] - .040), (s * .005, -.038, -.162)), [w, w * .9, .006], k=.002); keep.append(np.array(hd(a, (s * .005, -.038, -.162))))      # beard: thick strands that meet in a point before the ruff
        G.T(hd((s * .004, -.034, -.064), (s * .022, -.028, -.072), (s * .042, -.010, -.088)), [.008, .0095, .004], k=.002)      # moustache
    G.E(G.H((0, -.010, -.121)), (.023, .017, .016), .014, G.Rh); [(G.T(hd((s * .073, .066, -.080), (s * .052, .030, -.113), (s * .022, .002, -.126)), [.010, .012, .012], k=.018), G.E(G.H((s * .053, .010, -.036)), (.016, .013, .009), .016, G.Rh)) for s in (1, -1)]      # chin, jaw, cheekbones
    # neck and ruff: a band of deep flutes standing off the neck
    N = S(825, 1760, .0); G.T([G.H((0, .085, -.05)), N + UP * .03, N - UP * .04], [.058, .060, .08], k=.008); a = np.linspace(0, 2 * np.pi, 17); gz = lambda X, Y, Z, U: .010 * np.sin(26 * np.arctan2(X - N[0], Y - N[1]))
    G.add(tube([N + UP * .012 + sd * (.118 * np.sin(q)) + ch * (.020 + .118 * np.cos(q)) + UP * (-.014 * np.cos(q)) for q in a], .034, .030, UP, 3), .002, disp=gz); keep.append(np.array([N + UP * .012 + sd * (.16 * np.sin(q)) + ch * (.02 + .16 * np.cos(q)) for q in a]))
    # doublet: chest to the walker, narrow waist, a hem that flares over the breeches; a row of buttons on a raised edge; wings on the shoulders
    G.T(Ps((825, 1768, .0), (826, 1782, .02), (824, 1797, .02), (822, 1808, .02)), [.150, .178, .150, .128], [.10, .125, .125, .115], ch, k=.006); G.T(Ps((822, 1806, .02), (821, 1816, .02)), [.135, .165], [.125, .150], ch, k=.002)
    bt = [S(831 + .06 * (y - 1771), y, .140 + .0003 * (y - 1771)) for y in np.linspace(1772, 1806, 8)]; B.ridge(np.array(bt) + ch * .004, ch, .006, .005); [G.E(p + ch * .012, .0135, .001) for p in bt[:-1]]; a = np.linspace(0, 2 * np.pi, 25); c_ = S(822, 1808, .02); G.add(tube([c_ + sd * (.136 * np.sin(q)) + ch * (.122 * np.cos(q)) for q in a], .013, .011, UP, 3), .002)      # buttons on a raised edge, a belt; keep.append(np.array(bt))
    for q in (((794, 1763, .05), (787, 1768, .08), (784, 1778, .08), (786, 1786, .05)), ((845, 1763, .06), (853, 1767, .06), (857, 1776, .04), (855, 1784, .0))): G.add(tube(Ps(*q), [.034, .048, .048, .030], info=True), .003, disp=lambda X, Y, Z, U: .008 * np.sin(U[0] * 2 * np.pi / .034)); keep.append(spline(np.array(Ps(*q)), 5) + E * .04)      # the wings: ribbed rolls
    # his right arm: down to the elbow, the forearm across to the roll; a cuff, the hand flat on the roll, its back to the walker
    tub(Ps((791, 1772, .03), (786, 1795, .05), (786, 1822, .10)), [.066, .062, .060], [.066, .062, .060], [(((.55, -40), (.8, 0), (.95, 50)), .045, .022)])
    tub(Ps((786, 1823, .10), (798, 1830, .16), (811, 1833, .22)), [.060, .055, .046], [.058, .052, .044], [(((.1, -60), (.3, 0), (.25, 60)), .04, .022)])
    wR = S(814, 1833.5, .235); hR = unit(S(842, 1835, .265) - wR); drum(G, wR - hR * .045, wR - hR * .005, .052, .002); block_hand(G, wR, hR, unit(-E - UP * .25), UP, (.12, .30))
    # his left arm: out to the prow, the forearm lifted, the open hand held up
    tub(Ps((850, 1771, .02), (870, 1775, .04), (890, 1779, .06)), [.066, .062, .058], [.066, .062, .058], [(((.5, 60), (.8, 0), (.95, -50)), .045, .022)])
    tub(Ps((891, 1779, .06), (879, 1756, .08), (867.5, 1735, .10)), [.058, .052, .043], [.056, .050, .042], [(((.1, 60), (.3, 0), (.25, -60)), .04, .020)])
    wL = S(866, 1731, .10); hL = unit(S(853, 1703, .10) - wL); drum(G, wL - hL * .05, wL - hL * .005, .050, .002); block_hand(G, wL, hL, unit(E * .8 - F * .6), unit(-F * .8 - E * .6), (.08, .18))
    # breeches in panes, hose: the right leg stands straight, the left is raised on the ramp behind the sheet
    pane = lambda X, Y, Z, U: .014 * np.abs(np.sin(5 * U[1]))
    G.add(tube(Ps((797, 1814, .04), (791, 1838, .07), (790, 1862, .06)), [.10, .135, .095], info=True), .008, disp=pane); G.add(tube(Ps((838, 1816, .03), (850, 1836, .07), (862, 1850, .10)), [.10, .13, .095], info=True), .008, disp=pane)
    G.T(Ps((790, 1856, .06), (790, 1885, .07), (790, 1912, .07), (786, 1936, .04), (781, 1962, .02), (778, 1984, .02)), [.086, .076, .060, .069, .050, .040], k=.006); G.E(S(790, 1912, .105), (.042, .040, .046), .010)
    kn = S(884, 1866, .15); G.T([S(858, 1846, .09), kn], [.080, .064], k=.006); G.E(kn, .066, .004); G.E(kn + E * .035, (.046, .040, .046), .010); G.T([kn, S(884, 1890, .14), S(883, 1915, .11), S(882, 1936, .09)], [.062, .068, .050, .040], k=.006)
    def shoe(pts, hw, hh, off): P = [S(*q) for q in pts]; z = max(g(*p[:2]) for p in P); G.T([A(P[0][0], P[0][1], z + .03), A(P[0][0], P[0][1], g(*P[0][:2]) - .05)], .042, k=.004); return G.T([A(p[0], p[1], z + o) for p, o in zip(P, off)], hw, hh, UP, k=.004)      # a level foot at the height of the ramp under its toe, stone under the heel
    shoe(((778, 1988, -.03), (778, 1992, .03), (778, 1996, .09), (778, 1999, .13)), [.040, .047, .047, .030], [.050, .046, .032, .018], (.046, .044, .032, .020)); shoe(((876, 1942, .06), (886, 1944, .07), (897, 1945, .08), (906, 1946, .085)), [.040, .047, .047, .030], [.050, .046, .032, .018], (.046, .044, .032, .020))
    # the sheet: a rolled top under the hand, a long flat fall with a curled edge to the prow and a curled end, the verses as shallow lines
    G.T(Ps((817, 1813, .18), (845, 1820, .20), (873, 1827, .21)), [.040, .046, .040], k=.003); G.T(Ps((819, 1822, .205), (846, 1829, .225), (871, 1836, .225)), [.030, .034, .030], k=.003)
    c0, c1, c2, c3 = Ps((814, 1826, .30), (868, 1838, .32), (869, 1957, .27), (816, 1960, .25)); Sh = skin([[(814, 1826, .22), (841, 1832, .24), (868, 1838, .235)], [(814, 1890, .21), (841, 1894, .23), (868, 1897, .22)], [(816, 1960, .19), (843, 1960, .205), (869, 1957, .185)]], [], .022, (10, 8)); keep.append(Sh[:, 0]); keep.append(Sh[:, -1])
    tub(Ps((869, 1836, .225), (870.5, 1897, .21), (871, 1958, .18)), [.018, .024, .028], [.022, .028, .030], (), .002); tub(Ps((815, 1961, .19), (843, 1962, .21), (871, 1959, .185)), .020, .022, (), .002)
    for y in np.linspace(1850, 1930, 9): P_ = np.array([Sh[int(round((y - 1826) / 133 * (len(Sh) - 1))), j] for j in range(2, Sh.shape[1] - 2 - (3 if y > 1925 else 0))]); B.ridge(P_ + E * .012, E, .0045, .005); keep.append(P_)
    # the cloak: stone down the back to the ramp, a fall over the right forearm with one deep fold, a strip behind the left arm
    G.T([S(815, 1775, -.10), S(806, 1850, -.12), gr(800, 1965, -.13)], [.17, .22, .24], [.07, .08, .08], E, k=.01); G.T([S(862, 1778, -.08), S(870, 1840, -.06), gr(874, 1925, -.06)], [.10, .12, .12], .07, E, k=.01)
    Ck = skin([[(771, 1797, .0), (780, 1803, .12), (792, 1812, .15), (803, 1818, .12)], [(762, 1832, .0), (773, 1838, .15), (788, 1842, .18), (800, 1840, .10)], [(756, 1872, -.02), (767, 1877, .13), (780, 1876, .14), (790, 1868, .05)], [(752, 1908, -.04), (765, 1915, .09), (776, 1910, .08), (784, 1900, .0)], [(750, 1936, -.05), (761, 1942, .05), (771, 1938, .05), (779, 1926, -.03)]], [(((.3, 1.5), (4, 1.3)), .5, .040), (((.8, 2.5), (4, 2.3)), .4, .030), (((1.5, .6), (4, .5)), .35, .022)], .026, (8, 8)); keep.append(Ck[:, -1])
    tub(Ps((772, 1797, .04), (783, 1806, .13), (796, 1815, .17), (806, 1821, .15)), [.026, .034, .034, .024], [.030, .038, .038, .026], [(((.1, 30), (.5, 0), (.9, 30)), .022, .010)], .002)      # its gathered edge on the forearm
    G.mark('head', M['head'], G.H(HEAD)); G.mark('hand R', M['handR'], wR + hR * .06); G.mark('hand L', M['handL'], wL + hL * .09); G.mark('ankle R', M['ankleR'], S(778, 1984, .0))
    fa = cKDTree(np.array(hd(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((.032, -.012, 0), (.020, -.016, .003), (.044, -.004, 0), (.024, -.023, .024), (.044, -.012, .021), (0, -.03, -.03), (.010, -.02, -.04), (0, -.026, -.072), (.012, -.022, -.074), (.022, -.012, -.076), (0, -.015, -.10), (0, -.02, -.122), (.03, 0, -.125))])))
    T_ = cKDTree(np.vstack(keep))
    def finish(tris, fin=G.finish):      # as keen(), and the face keeps even more of its triangles than the edges of the cloth
        g_ = fin.__globals__; old = g_['slim']; g_['slim'] = lambda v, t, n: old(v, t, n) if n < 3000 else (lambda v, t: thin(v, t, n, 1 + 40 * smooth(.040, .012, T_.query(v)[0]) + 400 * smooth(.026, .010, fa.query(v)[0])))(*old(v, t, 3 * n))
        try: return B.finish(G, fin, tris, .80)
        finally: g_['slim'] = old
    G.finish = finish; print('  bits', sum(len(b[1]) for b in B), 'triangles')
    print('  bits', sum(len(b[1]) for b in B), 'triangles')
camoes.tris = 15000

# begin henrique_coimbra
def monk(G, eye, w, tilt, D, rim, reach, balls):
    """The two friars of photo 33: seats the kit's head by the pixel between the eyes (w = metres west of the axis, tilt = how far it is thrown back), cuts the kit's body away, models hair ring, face and short beard, and gives the tools for the rest.
    S(x, y, w) = pixel of photo 33 and metres WEST of the axis; cloth = a sheet (or, with `back`, a solid down to that depth) through a few points, tub = a sleeve; folds = [(pixels of the line, width in pixels, height in metres)]: > 0 a ridge that breaks off sharply (to the right of its way; width < 0: to the left), < 0 a sharp valley."""
    from types import SimpleNamespace; from scipy.spatial import cKDTree; from fig_east_front import STONE, Bits, block_hand, board
    E, F = G.way((-1, 0, 0)), G.way((0, -1, 0)); S = lambda x, y, w: G.see((x, y), -w); Ps = lambda *q: np.array([S(*p) for p in q]); mid = lambda a, b, f=.5: a + (b - a) * f; g = G.ground; px = lambda P: project(cam(33), G.world(P), SIZE[33]); pk = .0252 / G.k      # one pixel, in figure units
    fc = dict(FACE, nose=1.35, chin=.004, jaww=1.05, brow=.007, bone=.005, socket=.005, hollow=.004, long=.012); hd_ = unit(F * np.cos(tilt) + UP * np.sin(tilt) + E * D[1]); up_ = unit(UP * np.cos(tilt) - F * np.sin(tilt)); ch = unit(F + E * D[0]); D_ = ((ch, UP), (ch, UP), (ch, UP), (unit(ch + hd_), unit(UP + up_)), (hd_, up_))
    b_, W_ = person('male', 1., (0, 0, 1), *D_, {}, {}, fc, (), 1.02)[1:]; hip = A(0, 0, 1) + S(*eye, w) - W_(b_.to('head', b_.eye)); sd = unit(np.cross(UP, ch)); sd = sd * np.sign(sd @ A(1, 0, 0) or 1)
    G.body(hip, D_, {s: arm(hip + sd * .24 * s + UP * .05, tuple(-ch), (0, 0, -1), tuple(-sd * s)) for s in (1, -1)}, {s: (hip + sd * .10 * s - UP * .78, tuple(ch), tuple(ch)) for s in (1, -1)}, grow=1.02, fat=STONE, pad=.08, face=fc, reach=Ps(*reach), balls=[(S(*c), r) for c, r in balls])
    J = G.J; B = Bits(); keep = []; hd = lambda *q: [G.H(p) for p in q]
    for t in 'LR': G.T([J('upper' + t), J('fore' + t), J('hand' + t), G.tip(t)], .085, k=.002, sub=True); G.T([J('thigh' + t), J('shin' + t), J('foot' + t), G.toe(t)], .11, k=.002, sub=True); G.E(J('upper' + t), .115, .004, sub=True)
    G.T([mid(J('neck'), J('chest'), .55), J('spine'), J('pelvis'), J('pelvis') - UP * .15], [.20, .24, .26, .26], [.20, .20, .22, .22], E, k=.002, sub=True)
    def dent(P, N, folds):
        q = px(P.reshape(-1, 3)).reshape(P.shape[:-1] + (2,)); d = np.zeros(P.shape[:-1])
        for c, w, h in folds:
            c = spline(np.array(c, float), 6); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); r = q[..., None, :] - c; i = (r ** 2).sum(-1).argmin(-1); r = np.take_along_axis(r, i[..., None, None], -2)[..., 0, :]; a = (r * t[i]).sum(-1); D = (r[..., 1] * t[i][..., 0] - r[..., 0] * t[i][..., 1]) * -np.sign(w); w = abs(w); l = i / (len(c) - 1)
            H = np.sin(np.pi * l) ** .6 * np.exp(-(np.abs(a) / (.6 * w)) ** 2) * ((N @ E) > -.15); keep.append(P[np.linalg.norm(q[..., None, :] - c[::3], axis=-1).min(-1) < .35 * w][::3])
            d += h / G.k * H * ((np.where(D < 0, np.exp(-(D / w) ** 2), np.exp(-(D / (.28 * w)) ** 2)) - .8 * np.exp(-((D - .5 * w) / (.28 * w)) ** 2)) if h > 0 else np.exp(-np.abs(D / (.55 * w)) ** 1.3) - .35 * np.exp(-((np.abs(D) - 1.1 * w) / (.5 * w)) ** 2))
        return P + N * d[..., None]
    def cloth(P, folds=(), back=None, th=.026, n=(9, 9), k=.003, edge=True):
        P = np.array([Ps(*r) for r in P]); P = np.array([spline(r, n[1]) for r in P]); P = np.stack([spline(P[:, j], n[0]) for j in range(P.shape[1])], 1); N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-9; N *= np.sign((N @ E).mean()); P = dent(P, N, folds)
        if edge: keep.extend([P[-1], P[:, 0], P[:, -1]])
        if back is None: board(G, P, th, .002); return P
        e0 = S(700, 1900, back) @ E; Q = P + E * (e0 - P @ E)[..., None]; m, c = P.shape[:2]; K = m * c; i = np.arange(K).reshape(m, c); a = tri(np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)); r = np.r_[i[0, :-1], i[:-1, -1], i[-1, :0:-1], i[:0:-1, 0]]; x = np.roll(r, -1); V = np.vstack([P.reshape(-1, 3), Q.reshape(-1, 3)]); f = np.vstack([a, a[:, ::-1] + K, np.c_[r, x, x + K], np.c_[r, x + K, r + K]]); G.solid(V, f if volume(V, f) > 0 else f[:, ::-1], k); return P
    def tub(C, r, t, folds=(), k=.004, m=44, n=8, open_=0.):      # r = half width across, t = half depth towards the walker
        C = spline(np.asarray(C, float), n); L = len(C); q = np.linspace(0, 1, L); r, t = (np.interp(q, np.linspace(0, 1, np.size(x)), np.ravel(x)) for x in (r, t)); T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); f = E - T_ * (T_ @ E)[:, None]; f /= np.linalg.norm(f, axis=1, keepdims=True); o = np.cross(T_, f); a = np.linspace(0, 2 * np.pi, m, endpoint=False); sq = (np.abs(np.cos(a)) ** 2.5 + np.abs(np.sin(a)) ** 2.5) ** (-1 / 2.5)
        N = np.cos(a)[None, :, None] * f[:, None] + np.sin(a)[None, :, None] * o[:, None]; P = dent(C[:, None] + (np.cos(a) * sq)[None, :, None] * (f * t[:, None])[:, None] + (np.sin(a) * sq)[None, :, None] * (o * r[:, None])[:, None], N, folds); keep.append(P[-1])
        if open_: board(G, np.concatenate([P, P[:, :1]], 1), open_, .0015); return P
        V = np.vstack([P.reshape(-1, 3), C[:1], C[-1:]]); i = np.arange(L * m).reshape(L, m); j = np.roll(i, -1, 1); T3 = tri(np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4)); T3 = np.vstack([T3, np.c_[i[0], j[0], np.full(m, L * m)], np.c_[j[-1], i[-1], np.full(m, L * m + 1)]]); G.solid(V, T3 if volume(V, T3) > 0 else T3[:, ::-1], k); return P
    def on(*q, up=.008): return np.array([G.hit(p) + E * up for p in q])      # points lying on what is modelled so far
    def rope(P, r, n=6):      # a twisted cord with hard edges
        P = spline(np.array(P), n); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = max(int(l[-1] / (r * 1.3)), 4); P = np.stack([np.interp(np.linspace(0, l[-1], m), l, P[:, d]) for d in range(3)], 1); T_ = np.gradient(P, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); x = np.cross(T_, E * .9 + UP * .3 + F * .2); x /= np.linalg.norm(x, axis=1, keepdims=True); y = np.cross(T_, x); a = np.arange(6) * np.pi / 3
        B.loft([p + (np.cos(a + i * .55)[:, None] * u + np.sin(a + i * .55)[:, None] * v) * (r * np.where(np.arange(6) % 2, .78, 1.14))[:, None] for i, (p, u, v) in enumerate(zip(P, x, y))], True, ends=True)
    # hair: a smooth cap cut off by one slanting plane (rim = its front and back end, in the head's y, z), the thick edge notched
    (y0, z0), (y1, z1) = rim; pn = unit(A(0, z0 - z1, y1 - y0)); H0 = G.H((0, 0, 0)); L = G.layer(G.H((0, .09, .02)) - .19, G.H((0, .09, .02)) + .19)
    def notch(X, Y, Z, U):
        x, y, z = ((X - H0[0]) * c[0] + (Y - H0[1]) * c[1] + (Z - H0[2]) * c[2] for c in G.Rh.T); a = np.arctan2(x, y - .092); h = (y - y0) * pn[1] + (z - z0) * pn[2]; v = 1 - np.abs(np.sin(13 * a + .5 * np.sin(5 * a))); return (.024 * v ** 1.5 + .002) * smooth(.062, .004, h) - .006 * smooth(.05, .02, h)
    L.add(ell(G.H((0, .094, .034)), (.099, .121, .106), G.Rh), .002, disp=notch); c = G.H((0, (y0 + y1) / 2, (z0 + z1) / 2)); n_ = unit(G.Rh @ pn); L.add(ell(c - n_ * 1.5, 1.5), .002, sub=True); G.merge(L, .002); a = np.linspace(0, 2 * np.pi, 40); keep.append(np.array([G.H((.095 * np.sin(q), .094 + .112 * np.cos(q), z0 + (.094 + .112 * np.cos(q) - y0) * (z1 - z0) / (y1 - y0))) for q in a]))
    for s in (1, -1):
        G.T(hd((s * .086, .090, -.020), (s * .091, .092, -.040), (s * .088, .084, -.054)), [.010, .013, .010], .009, G.Rh[:, 0], k=.003)      # ear
        e = G.b.eyec[0 if (G.b.eyec[0][0] > G.b.eyec[1][0]) == (s > 0) else 1]; at = lambda x, y, z: G.Q('head', e + A(s * x, y, z)); G.E(at(0, -.002, .012), (.020, .014, .0065), .003, G.Rh, sub=True); G.E(at(0, -.0035, 0), .0150, .001)
        G.T([at(-.020, -.011, .000), at(-.008, -.0180, .0128), at(.006, -.0175, .0130), at(.022, -.006, .004)], [.0034, .0046, .0046, .0034], k=.001); G.T([at(-.018, -.012, -.005), at(0, -.0165, -.0125), at(.020, -.006, -.005)], [.0030, .0038, .0030], k=.001); G.E(at(-.001, -.0195, .0010), (.0070, .0070, .0078), .001, sub=True)
        G.T(hd((s * .008, -.021, .011), (s * .025, -.023, .0225), (s * .043, -.013, .0255), (s * .056, .005, .017)), [.0065, .0085, .0080, .005], k=.003); G.T(hd((s * .015, -.028, -.042), (s * .027, -.020, -.057), (s * .032, -.010, -.074)), [.003, .0042, .003], k=.005, sub=True); G.E(G.H((s * .053, .010, -.036)), (.016, .013, .009), .016, G.Rh)
        for i, (x, y, z) in enumerate(((.077, .064, -.050), (.074, .050, -.064), (.068, .036, -.076), (.059, .022, -.086), (.047, .008, -.093), (.033, -.006, -.097), (.018, -.016, -.099), (.006, -.021, -.100))): G.T(hd((s * x * .97, y + .002, z + .004), (s * x, y - .006, z - .012), (s * x * .86, y - .001, z - .026 - .004 * (i % 2))), [.0080, .0105, .0060], k=.0020); keep.append(np.array(hd((s * x, y - .008, z - .02))))      # a short beard in thick strands along the jaw
        G.T(hd((s * .004, -.034, -.064), (s * .022, -.028, -.072), (s * .042, -.010, -.090)), [.007, .0085, .004], k=.002)      # moustache
    G.T(hd((-.018, -.024, -.0805), (0, -.029, -.0815), (.018, -.024, -.0805)), .0034, k=.001, sub=True)
    fa = cKDTree(np.array(hd(*[(s * x, y, z) for s in (1, -1) for x, y, z in ((.032, -.012, 0), (.020, -.016, .003), (.044, -.004, 0), (.024, -.023, .024), (.044, -.012, .021), (0, -.03, -.03), (.010, -.02, -.04), (0, -.026, -.072), (.022, -.012, -.076), (0, -.015, -.10), (0, -.02, -.122), (.03, 0, -.125), (.09, .095, -.02))])))
    def finish(tris, fin=G.finish):      # the edges of the cloth and still more the face keep their triangles
        T_ = cKDTree(np.vstack([k.reshape(-1, 3) for k in keep])); g_ = fin.__globals__; old = g_['slim']; g_['slim'] = lambda v, t, n: old(v, t, n) if n < 3000 else (lambda v, t: thin(v, t, n, 1 + 45 * smooth(.046, .014, T_.query(v)[0]) + 300 * smooth(.026, .010, fa.query(v)[0])))(*old(v, t, 3 * n))
        try: return B.finish(G, fin, tris, .54)
        finally: g_['slim'] = old
    G.finish = finish; G.mark('head', MARKS[G.name]['head'], G.H(HEAD)); print('  eye, nose, chin, crown', px(np.array(hd((0, 0, 0), (0, -.03, -.03), (0, -.01, -.115), (0, .09, .13)))).round(0).tolist(), 'ramp', g(0, 0))
    return SimpleNamespace(E=E, F=F, S=S, Ps=Ps, mid=mid, cloth=cloth, tub=tub, on=on, rope=rope, B=B, keep=keep, hd=hd, hand=block_hand, board=board, pk=pk)

def henrique_coimbra(G):
    """Frei Henrique de Coimbra as photos 33 and 118 show him: seen from behind, striding up the ramp, both long arms stretched up to the prow with the cross between his flat hands; hood and scapular lie flat on his back, a rope belt with a long knotted end, one huge calm skirt."""
    G.size(4.25, 0); M = monk(G, (700, 1792), 7.16, .28, (.0, -.06), ((-.013, .088), (.178, -.062)), ((614, 2072, 8.3), (822, 1655, 5.7), (770, 2000, 6.2), (690, 1900, 8.4)), [((774, 1754, 6.75), .19), ((690, 1850, 7.50), .35)]); E, F, S, Ps, mid, cloth, tub, on, rope, B = M.E, M.F, M.S, M.Ps, M.mid, M.cloth, M.tub, M.on, M.rope, M.B
    # neck and the trunk seen from its back
    G.T([G.H((0, .085, -.05)), S(684, 1812, 7.16), S(688, 1830, 7.16)], [.060, .064, .10], k=.008); G.T(Ps((672, 1819, 7.05), (690, 1818, 7.1), (712, 1818, 7.15)), [.05, .055, .07], [.06, .07, .08], E, k=.01)
    cloth([[(665, 1817, 6.9), (672, 1813, 7.25), (690, 1812, 7.40), (706, 1811, 7.42), (719, 1812, 7.2)], [(658, 1842, 7.0), (668, 1842, 7.5), (688, 1842, 7.70), (706, 1842, 7.66), (721, 1838, 7.2)], [(661, 1870, 7.0), (670, 1870, 7.5), (688, 1870, 7.72), (704, 1870, 7.66), (719, 1868, 7.15)], [(668, 1895, 7.0), (675, 1895, 7.45), (690, 1895, 7.65), (704, 1895, 7.6), (715, 1895, 7.2)]], [([(714, 1834), (708, 1862), (698, 1892)], 6, -.12), ([(719, 1838), (715, 1862), (709, 1892)], 5, -.10)], 6.5)
    cloth([[(667, 1817, 7.50), (692, 1815, 7.62), (719, 1819, 7.56)], [(667, 1838, 7.66), (686, 1838, 7.88), (707, 1839, 7.86)], [(668, 1864, 7.66), (679, 1864, 7.86), (692, 1865, 7.88)], [(669, 1893, 7.54), (671, 1894, 7.60), (675, 1893, 7.64)]], (), None, .030)      # the scapular
    cloth([[(666, 1814, 7.62), (685, 1813, 7.76), (704, 1811, 7.72)], [(668, 1833, 7.80), (678, 1832, 7.94), (689, 1830, 7.92)], [(669, 1851, 7.80), (671, 1852, 7.86), (673, 1851, 7.88)]], (), None, .040)      # the hood laid flat over it
    # skirt: a long fold down the back, then one calm fall; the right calf pushes out of it
    cloth([[(668, 1897, 7.0), (672, 1897, 7.3), (678, 1897, 7.4)], [(655, 1932, 7.0), (662, 1932, 7.28), (670, 1932, 7.2)], [(642, 1970, 7.2), (649, 1970, 7.42), (658, 1970, 7.3)], [(629, 2005, 7.4), (637, 2005, 7.62), (646, 2005, 7.4)], [(616, 2045, 7.6), (624, 2046, 7.88), (636, 2043, 7.6)]], (), 6.5)
    Sk = cloth([[(670, 1896, 7.15), (675, 1895, 7.55), (684, 1894, 7.70), (694, 1893, 7.75), (704, 1893, 7.70), (712, 1893, 7.45), (716, 1895, 7.15), (715, 1896, 6.7)], [(662, 1915, 7.42), (669, 1915, 7.72), (681, 1915, 7.82), (695, 1915, 7.90), (709, 1915, 7.90), (724, 1912, 7.65), (735, 1908, 7.32), (733, 1910, 6.7)], [(653, 1945, 7.62), (661, 1945, 7.88), (677, 1945, 7.90), (695, 1945, 8.02), (713, 1945, 8.02), (737, 1940, 7.86), (757, 1928, 7.42), (755, 1930, 6.7)],
        [(645, 1975, 7.80), (655, 1975, 8.10), (675, 1975, 7.95), (695, 1975, 8.12), (715, 1970, 8.05), (742, 1965, 7.93), (767, 1951, 7.48), (765, 1953, 6.7)], [(638.5, 2003, 7.95), (652, 2003, 8.22), (674, 2005, 8.10), (695, 2004, 8.18), (716, 1995, 8.05), (744, 1985, 7.93), (769, 1973, 7.50), (767, 1974, 6.7)], [(633, 2029, 8.08), (650, 2034, 8.36), (672, 2037, 8.42), (694, 2033, 8.32), (716, 2021, 8.12), (744, 2001, 7.96), (770, 1993, 7.54), (768, 1994, 6.7)]],
        [([(644, 1972), (654, 1967), (664, 1974), (672, 1992), (677, 2010), (686, 2021)], 9, -.22), ([(681, 1902), (686, 1935), (684, 1965), (687, 1995), (689, 2014)], 15, .20), ([(686, 1912), (694, 1935), (706, 1964)], 9, -.15), ([(686, 1960), (691, 1978), (699, 1996)], 9, -.15), ([(641, 2019), (672, 2024), (702, 2013), (732, 1995)], 12, -.10), ([(730, 1945), (733, 1975), (731, 2010)], 10, -.08)], 6.5, n=(12, 10))
    G.T(Ps((655, 1982, 7.95), (654, 2003, 8.10), (650, 2020, 8.12)), [.055, .075, .07], [.07, .075, .06], E, k=.045)      # the calf in the cloth
    G.T(Ps((700, 1980, 7.0), (690, 2020, 7.4), (680, 2050, 7.5)), [.20, .22, .22], .10, E, k=.01); G.T(Ps((742, 1970, 6.9), (738, 2000, 7.1), (730, 2025, 7.2)), [.13, .14, .14], .08, E, k=.01)      # stone under the hem
    # shoes: the hind foot stands on its toes with the sole to the walker, the other lies flat on the ramp under the hem
    a, b, c = Ps((640, 2036, 8.05), (634, 2052, 8.30), (622, 2068, 8.35)); n_ = unit(E * .8 + F * .5 + UP * .2); G.T([a - unit(b - a) * .03, a, b, c], [.046, .050, .056, .036], [.05, .05, .036, .026], n_, k=.004); G.T([a + n_ * .046, b + n_ * .032, c + n_ * .020], [.036, .042, .026], .016, n_, k=.001)
    G.T(Ps((629, 2043, 8.12), (635, 2040, 8.26), (642, 2040, 8.30), (648, 2044, 8.18)), .013, k=.002)      # the edge of the shoe
    a, b, c = Ps((727, 2017, 7.72), (747, 2009, 7.70), (765, 2003, 7.66)); G.T([a, b, c], [.050, .055, .030], [.040, .038, .022], UP, k=.004); G.T([a - UP * .025, b - UP * .026, c - UP * .016], [.056, .060, .036], .011, UP, k=.001)
    # belt and the long end with its knots
    bl = on((670, 1894), (680, 1892), (692, 1891.5), (704, 1891.5), (713, 1893)); rope(np.vstack([bl[0] - E * .10, bl, bl[-1] - E * .12]), .0145); rope(on((698, 1893), (704, 1895), (711, 1895), (715, 1891), up=.020), .0135); ln = on((711, 1896), (712, 1910), (711, 1930), (709, 1950), (706, 1970), (700, 1988), (692, 2004), (685, 2016), up=.010); rope(ln, .0125)
    for x, y, m in ((711, 1927, 4), (708.5, 1951, 4), (701, 1984, 4), (690, 2007, 3)): i = np.abs(M.pk * 0 + np.array([G.px(p)[1] for p in spline(ln, 8)]) - y).argmin(); q = spline(ln, 8); t = unit(q[min(i + 3, len(q) - 1)] - q[i - 3]); [B.turned(q[i] + t * (j - m / 2) * .015, q[i] + t * (j + 1 - m / 2) * .015, [(0, .015), (.25, .024), (.75, .024), (1, .015)], 9) for j in range(m)]
    # arms: wide sleeves with a few hard creases, turned cuffs, flat hands with the cross between them
    tub(Ps((707, 1806, 6.75), (722, 1794, 6.72), (738, 1780, 6.65), (753, 1769, 6.60)), [.070, .070, .062, .052], [.075, .075, .066, .056], [([(711, 1788), (718, 1791), (721, 1800)], 5, .09), ([(721, 1781), (728, 1784), (731, 1793)], 5, .09)]); tub(Ps((740, 1778, 6.62), (757, 1766.5, 6.58)), .060, .062)
    tub(Ps((708, 1822, 7.25), (725, 1816, 7.40), (742, 1804, 7.35), (757, 1792, 7.20), (767, 1779, 7.05)), [.085, .088, .088, .080, .056], [.10, .095, .090, .080, .058], [([(728, 1800), (738, 1806), (741, 1816), (738, 1828)], 7, .12), ([(742, 1786), (750, 1791), (754, 1800), (753, 1814)], 7, .12)]); tub(Ps((762, 1787, 7.12), (769.5, 1775, 7.0)), .064, .064)
    G.T(Ps((766, 1779, 7.04), (776, 1762, 6.93)), [.042, .036], k=.004); wR = S(777, 1760, 6.92); M.hand(G, wR, S(800, 1741, 6.84) - wR, -E, unit(UP - F * .7), (.10, .12)); G.T(Ps((753, 1768, 6.60), (761, 1761, 6.58)), [.040, .035], k=.004); wL = S(761, 1761, 6.58); M.hand(G, wL, S(784, 1737, 6.55) - wL, unit(E * .8 + F * .4), unit(UP - F * .9), (.12, .15))
    lo, hi = S(784, 1746, 6.80), S(819, 1664, 5.95); d = unit(hi - lo); at = lambda y: mid(lo, hi, (1746 - y) / 82.); x = S(817, 1684, 6.65) - S(801, 1697, 5.75); x = unit(x - d * (x @ d)); G.T([lo, at(1725), at(1696), at(1670)], [.020, .021, .019, .017], k=.002); G.E(at(1727), .030, .003); c = at(1690); G.T([c - x * .10, c + x * .10], .017, k=.002)
    for p, u in ((c - x * .115, -x), (c + x * .115, x), (at(1668), d)): s = d if abs(u @ x) > .5 else x; [G.E(p + q, .0195, .002) for q in (u * .018, s * .022, -s * .022)]      # the ends of the cross in three buds
    G.mark('hands', (786, 1750), wR + unit(S(800, 1741, 6.84) - wR) * .06)
henrique_coimbra.tris = 15400

# begin goncalo
def goncalo(G):
    """Frei Gonçalo de Carvalho as photos 33 and 118 show him: upright behind Frei Henrique, the head thrown back, a high open collar on the cowl, the right hand on his chest, the left one raised open behind Henrique's head (the hand at 663,1765 is his), a long rosary at the belt, a straight habit. Tools: monk()."""
    G.size(4.2, 0); M = monk(G, (634, 1806), 7.16, .68, (.15, .0), ((.024, .094), (.189, -.030)), ((574, 2082, 8.5), (672, 1746, 6.3), (660, 1900, 8.4)), [((661, 1768, 6.65), .14), ((637, 1868, 7.60), .25)]); E, F, S, Ps, mid, cloth, tub, on, rope, B = M.E, M.F, M.S, M.Ps, M.mid, M.cloth, M.tub, M.on, M.rope, M.B
    # neck with its cords, trunk, the high collar standing open round it
    G.E(S(622, 1908, 7.16), .35, .004, sub=True); G.T([G.H((0, .085, -.05)), S(624, 1834, 7.14), S(622, 1854, 7.10)], [.062, .058, .062], k=.008); [G.T(P, [.013, .013, .009], k=.012) for P in ([G.H((-.066, .078, -.055)), S(627, 1833, 7.40), S(630, 1845, 7.42)], [G.H((-.050, .030, -.105)), S(635, 1833, 7.32), S(634, 1845, 7.38)])]
    cloth([[(599, 1853, 6.85), (606, 1854, 7.25), (620, 1855, 7.42), (634, 1854, 7.30), (643, 1851, 6.85)], [(597, 1880, 6.9), (604, 1880, 7.4), (620, 1880, 7.60), (640, 1880, 7.5), (655, 1880, 6.9)], [(600, 1916, 6.9), (606, 1916, 7.45), (620, 1917, 7.65), (638, 1918, 7.6), (655, 1918, 6.9)]], [([(641, 1868), (645, 1890), (642, 1912)], 6, -.10)], 6.4)
    a = np.radians(np.arange(0, 361, 12)); C = S(621, 1840, 7.14); u = M.pk; Cl = np.array([[C + F * R * 21.5 * u * np.cos(q) + E * R * 21 * u * np.sin(q) - UP * (dy + sl * np.sin(q)) * u for q in a] for R, dy, sl in ((.93, 11.5, 0), (.99, 6, 2.5), (1.05, -3.5, 6.5))]); M.board(G, Cl, .026, .002); M.keep.extend([Cl[0], Cl[2]])
    cloth([[(599, 1853, 6.85), (606, 1853, 7.30), (616, 1855, 7.54), (629, 1855, 7.50), (642, 1853, 7.10)], [(597, 1858, 6.95), (603, 1855, 7.58), (614, 1854, 7.88), (628, 1860, 7.92), (640, 1866, 7.45)], [(597, 1868, 7.0), (602, 1860, 7.62), (612, 1857, 7.95), (625, 1862, 8.0), (636, 1877, 7.80)]], [([(625, 1852), (628, 1857), (631, 1862)], 2.5, -.06)], None, .030)      # the cowl on the shoulders
    cloth([[(597, 1856, 6.9), (601, 1857, 7.35), (608, 1860, 7.6)], [(593, 1885, 6.9), (599, 1885, 7.42), (608, 1885, 7.6)], [(591, 1915, 6.9), (598, 1915, 7.38), (610, 1915, 7.6)], [(588, 1950, 6.85), (595, 1950, 7.25), (606, 1950, 7.4)]], [([(603, 1866), (602, 1890), (603, 1912)], 4, -.10)], 6.3)      # it hangs on down his back
    # habit: straight, with a few long folds; the belt
    cloth([[(600, 1915, 6.9), (605, 1914, 7.45), (615, 1915, 7.68), (628, 1917, 7.72), (641, 1917, 7.5), (656, 1917, 7.0)], [(592, 1940, 6.9), (600, 1940, 7.55), (612, 1940, 7.82), (628, 1940, 7.92), (645, 1940, 7.62), (660, 1938, 7.0)], [(582, 1972, 6.95), (592, 1973, 7.65), (606, 1975, 7.95), (624, 1975, 8.08), (640, 1975, 7.55), (654, 1972, 7.0)],
        [(578, 2008, 7.0), (588, 2008, 7.75), (602, 2010, 8.05), (618, 2010, 8.08), (632, 2010, 7.6), (642, 2008, 6.9)], [(578, 2040, 7.1), (587, 2040, 7.85), (600, 2040, 8.12), (612, 2040, 8.10), (624, 2040, 7.65), (636, 2036, 6.9)], [(577, 2060, 7.1), (586, 2062, 7.95), (598, 2064, 8.22), (609, 2060, 8.22), (619, 2058, 7.75), (632, 2054, 6.9)]],
        [([(610, 1914), (604, 1938), (597, 1964), (592, 1995)], 7, -.24), ([(625, 1930), (617, 1962), (613, 1987), (605, 2012), (602, 2036), (600, 2066)], 9, -.26), ([(640, 1930), (636, 1965), (627, 1998), (618, 2024), (614, 2062)], 8, -.24), ([(618, 1998), (610, 2025), (607, 2062)], -7, .13), ([(588, 2015), (592, 2040), (591, 2066)], 5, -.12)], 6.4, n=(12, 12))
    G.T(Ps((604, 2030, 7.3), (604, 2060, 7.4), (604, 2082, 7.45)), [.13, .14, .14], .12, E, k=.01); bl = on((601, 1912), (607, 1911), (618, 1912), (630, 1914), (642, 1914), up=.0); G.T(np.vstack([bl[0] - E * .1, bl, bl[-1] - E * .1]), .024, .012, UP, k=.002) if 0 else G.add(tube(np.vstack([bl[0] - E * .1, bl, bl[-1] - E * .1]), .016, .024, UP), .002)
    a, b, c = Ps((611, 2066, 7.95), (606, 2071, 8.22), (596, 2075, 8.50)); G.T([a, b, c], [.050, .056, .034], [.050, .044, .026], UP, k=.004); G.T([a - UP * .030, b - UP * .030, c - UP * .018], [.056, .062, .040], .012, UP, k=.001)
    # right arm: a wide sleeve, the heavy bag at the elbow, the forearm back up, the hand flat on the chest; the end of the sleeve hangs behind it
    cloth([[(644, 1876, 7.6), (651, 1877, 7.65), (657, 1881, 7.35)], [(645, 1895, 7.6), (657, 1895, 7.76), (666, 1897, 7.42)], [(644, 1915, 7.6), (657, 1915, 7.74), (667, 1911, 7.40)], [(641, 1945, 7.55), (651, 1944, 7.68), (662, 1938, 7.1)]], [([(655, 1882), (658, 1900), (651, 1940)], 5, .10)], 6.5)
    tub(Ps((610, 1862, 7.55), (614, 1876, 7.80), (622, 1892, 8.0), (633, 1905, 8.10), (641, 1908, 8.04)), [.055, .082, .102, .104, .072], [.07, .085, .095, .095, .07], [([(620, 1868), (623, 1882), (632, 1894)], 7, .10), ([(641, 1882), (634, 1892), (635, 1906)], 6, -.10)])
    tub(Ps((639, 1908, 8.06), (643, 1896, 8.04), (645, 1886, 7.94), (646, 1879, 7.84)), [.090, .085, .070, .058], [.085, .075, .062, .055], [([(650, 1884), (644, 1892), (643, 1906)], 5, .10)]); tub(Ps((644, 1890, 7.95), (646, 1877, 7.84)), [.070, .070], [.066, .063])
    G.T(Ps((646, 1884, 7.88), (646, 1869, 7.74)), [.036, .033], k=.004); w = S(646, 1870, 7.74); M.hand(G, w, S(644.5, 1842, 7.60) - w, unit(-E * .8 - F * .6), -F, (.16, .32))
    # left arm, raised behind Frei Henrique's head: a short wide sleeve, the bare forearm, the open hand with its palm to the walker
    tub(Ps((638, 1856, 6.85), (650, 1838, 6.90), (658, 1822, 6.88), (661, 1812, 6.85)), [.08, .080, .062, .050], [.075, .070, .058, .050]); tub(Ps((661.5, 1815, 6.85), (660, 1808, 6.84), (658.5, 1801, 6.83)), [.058, .070, .078], [.058, .070, .078], open_=.024)
    G.T(Ps((661, 1812, 6.84), (660.5, 1796, 6.80), (661, 1782, 6.74)), [.044, .042, .033], k=.004); w = S(661, 1782, 6.73); M.hand(G, w, S(666, 1752, 6.64) - w, unit(E + F * .1), -F, (.06, .12))
    # rosary: two strings and a loop from the belt, one string to the cross
    def beads(q, r=.0098, step=.0185, big=9):
        P = spline(on(*q, up=.010), 6); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda x: np.array([np.interp(x, l, P[:, i]) for i in range(3)])
        for i in range(int(l[-1] / step)): x = i * step; f = 1.45 if i % big == big - 1 else 1.; B.turned(at(x), at(min(x + step, l[-1])), [(0, r * .45), (.5, r * 1.12 * f), (1, r * .45)], 6)
    beads(((618, 1917), (615, 1930), (611, 1943), (607, 1956), (603, 1973), (600, 1988), (597, 2000), (593.5, 2016))); beads(((621, 1919), (618, 1933), (614.5, 1946), (611.5, 1960), (608, 1975), (605, 1990), (600.5, 2002), (595.5, 2016))); beads(((622, 1920), (626, 1929), (631.5, 1934), (635, 1930), (633, 1922))); beads(((594, 2019), (591.5, 2030), (589, 2041)))
    c = on((588.5, 2043), (587, 2050), (585.5, 2060), up=.012); G.T(c, .011, k=.0015); x = unit(np.cross(c[2] - c[0], E)); G.T([c[1] - x * .032, c[1] + x * .032], .010, k=.0015)
    G.mark('hand L', (663, 1766), S(661, 1782, 6.73) + unit(S(666, 1752, 6.64) - S(661, 1782, 6.73)) * .09)
goncalo.tris = 15400

def mendes_pinto(G):
    """Fernão Mendes Pinto: bowed over a pilgrim's staff that he holds with both hands at his right shoulder; page cut, beard, a cloak on the back, belted jerkin, breeches to the knee, left foot up."""
    M = MARKS['mendes_pinto']; G.size(4.25, 40); S = stance(.24, G.way((-.2, -1, -.5)), .4); hip = seat(G, M, S); hr, hl = P(G, M['handR'], -.75), P(G, M['handL'], -.8); an, pole = step(G, M, hip); f = P(G, M['staff'], -.8); d = unit(hr - f); top = hr + d * .14
    G.body(hip, S, {-1: grip(hr + A(-.05, .04, 0), -1, (-.8, .3, -.6), (.8, -.4, .3), (.5, .8, 0)), 1: grip(hl + A(.05, .03, 0), 1, (.7, .2, -.7), (-.8, -.4, .3), (-.5, .8, 0))},
        {1: (an, pole, (.2, -1, 0)), -1: ((-.12, hip[1] + .62, G.ground(-.12, hip[1] + .62) + .11), (-.1, -1, .3), (-.2, -1, -.5))}, reach=[top, f])
    eyes(G); bob(G, length=.10, fringe=.03, ear=None, seed=16); beard(G, .05, .012); trunk(G, .24, .04, (.29, .24), folds=7, depth=.012); [sleeve(G, t, (.095, .09, .075), 1., .014) for t in 'LR']
    for t in 'LR': h, k_ = G.J('thigh' + t), G.J('shin' + t); G.T([h, (h + k_) / 2, k_ + (k_ - h) * .08], [.13, .15, .11], k=.03); G.T([k_ + (k_ - h) * .05, k_ + (k_ - h) * .16], .078, k=.004); shoe(G, t)      # breeches with a band under the knee
    mantle(G, G.J('neck')[2] - G.ground(0, .3) + .05, (.29, .44), .09, folds=4, amp=.055, seed=5); fill(G, back=.1)
    cut(G, (), th=.014, wd=(.05, .02))
    G.add(tube([f, top], .02, info=True), .004, disp=lambda X, Y, Z, U: -.010 * np.exp(-((U[0] % .30 - .15) / .02) ** 2)); G.E(top, .032, .004)      # the staff with its rings and knob
    G.mark('head', M['head'], G.H(HEAD)); G.mark('hand R', M['handR'], G.fist('R')); G.mark('hand L', M['handL'], G.fist('L')); G.mark('knee L', M['kneeL'], G.J('shinL'))

def filipa(G):
    """Queen Filipa de Lencastre: on both knees, hands joined before the chin, a crown on hair gathered at the nape, a cape with a broad border over a wide skirt that spreads on the ground."""
    M = MARKS['filipa']; G.size(4.6, 22); h = P(G, M['hands'], -.2); g = G.ground; S = stance(.16, (0, -1, .12), 0); hip = seat(G, M, S, 'female')
    G.body(hip, S, {s: pray(h, s) for s in (1, -1)}, {s: ((s * .11, .62, g(0, .6) + .06), (0, -1, -.3), (0, 1, -.5)) for s in (1, -1)}, sex='female', reach=[(0, .95, g(0, .9)), (.5, 0, g(0, 0)), (-.6, -.6, g(0, 0)), (.6, 1.05, g(0, 0)), (0, .1, G.top + .3)])
    eyes(G); R = G.Rh; G.E(G.H((0, .10, .035)), (.088, .105, .085), .01, R); G.E(G.H((0, .20, -.03)), (.07, .065, .075), .015, R)      # hair drawn back into a knot in a net
    band(G, .085, (.082, .098), .028, .010, k=.003)
    for q in np.linspace(0, 2 * np.pi, 9)[:-1]: c = G.H((.082 * np.sin(q), .092 - .098 * np.cos(q), .115)); G.T([c, c + R[:, 2] * .05], [.016, .006], k=.004)      # the points of the crown
    z = hip[2] - g(0, 0); robe(G, z + .05, .05, (.52, .60), folds=6, depth=.035, lean=-.06, start=.05); G.E((0, .45, g(0, .45) + .12), (.42, .42, .24), .08); G.E((0, -.26, g(0, -.26) + .10), (.36, .24, .20), .08); [sleeve(G, t, (.085, .08, .066), 1., .012) for t in 'LR']
    N = G.J('neck'); bk = G.b.rot_of('chest')[:, 1]; G.T([N - UP * .02 + bk * .03, N - UP * .16 + bk * .07, N - UP * .40 + bk * .12, N - UP * .62 + bk * .18], [.17, .30, .35, .38], [.10, .13, .15, .17], bk, k=.02); a = np.linspace(.9, 2 * np.pi - .9, 9); c = N - UP * .62 + bk * .12
    G.T([c + A(.38 * np.sin(q), -.24 * np.cos(q) * bk[1], 0) for q in a], .014, .035, UP, k=.004)      # the cape and its border
    cut(G, ('cape', 0, 1), th=.014, wd=(.05, .02)); G.mark('head', M['head'], G.H(HEAD)); G.mark('hands', M['hands'], (G.fist('L') + G.fist('R')) / 2)      # her cape lines were read behind the lamp sphere of photo 33 and land on the head: left out until read off photo 28

def pedro(G):
    """Infante D. Pedro: kneels low, right leg stretched back, the right hand flat on the chest, the left holds a sheathed sword upright before him; page cut with a band, mail on the arms, a long cloak."""
    M = MARKS['pedro']; G.size(4.25, 45); g = G.ground; S = stance(.26, G.way((-.25, -1, .0)), -.1); hip = seat(G, M, S); hr = P(G, M['handR'], -.9); ar = plant(G, P(G, M['ankleR'], -.5), lift=.11); kn = G.reach(M['kneeR'], hip + A(-.092, 0, 0), .404); sw = hr + A(.14, -.06, -.02)
    G.body(hip, S, {-1: arm(hr + A(-.06, .05, -.04), (-.8, .3, -.7), (.8, -.1, .55), (0, 1, 0), (.15, .2, .15), (.3, .3)), 1: grip(sw + A(.04, .05, -.12), 1, (.8, .3, -.6), (-.8, -.5, .2), (-.5, .8, 0))},
        {-1: (ar, kn - (hip + ar) / 2, (0, 1, -.6)), 1: ((.13, -.30, g(.13, -.3) + .09), (.1, -1, .4), (.15, -1, 0))}, reach=[sw + A(0, 0, .15), (sw[0], sw[1], g(0, 0))])
    eyes(G); bob(G, length=.13, fringe=.04, ear=None, seed=18); band(G, .06, (.094, .112), .012, .008, k=.003); plate(G, .035); trunk(G, .28, .04, (.30, .25), folds=6, depth=.014, top=.2)
    for t in 'LR':
        s, e, w, hp, k_ = G.J('upper' + t), G.J('fore' + t), G.J('hand' + t), G.J('thigh' + t), G.J('shin' + t); mail(G, [s + UP * .02, (s + e) / 2, e], .09, k=.015); G.T([e, (e + w) / 2, w], [.078, .068, .056]); G.E(e, (.07, .07, .07), .008); G.E(k_ + A(0, -.02, 0), (.075, .075, .085), .01); boot(G, t, .92, (.078, .07, .06), 0)
    mantle(G, G.J('neck')[2] - g(0, .4) + .05, (.29, .50), .09, folds=4, amp=.06, seed=7); fill(G, back=.1)
    cut(G, (), th=.014, wd=(.05, .02))
    sword(G, sw + A(0, 0, .12), (sw[0] + .03, sw[1] - .05, g(0, 0) + .02), G.b.rot_of('chest')[:, 0], w=.034, guard=.10, grip=.12, t=.014)
    G.mark('head', M['head'], G.H(HEAD)); G.mark('hand R', M['handR'], G.fist('R')); G.mark('knee R', M['kneeR'], G.J('shinR')); G.mark('ankle R', M['ankleR'], G.J('footR'))
