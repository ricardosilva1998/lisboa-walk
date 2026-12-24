# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos down Rua dos Sapateiros and back to the arch, all solved together with the arch's unknown measures.
uv run --with numpy --with scipy --with pillow python parts/sapateiros/cameras.py <out folder> [photo numbers to draw]
Prints tools/render.py arguments (parts/south/preview.py has --roll) and writes solved.json; draws the measured outline over the photos.
Flat street as in the model: z = height above the pavement in front of the wall + 0.12. The street's fall sits in the pitch.
shift = picture centre moved (share of width, height): 1016 and 1949 were straightened or cropped by their photographers."""
import json, pathlib, sys
import numpy as np
from scipy.optimize import least_squares
REFS = pathlib.Path(__file__).resolve().parents[2] / 'reference/refs'
# unknown: (start, how far it may move). Fixed by other parts: front arch, urn (parts/south), king (parts/king_jose)
F = dict(yr=(-112.5, .1), W0=(-3.6, .6), E0=(4.3, .6), yL=(-3.1, .6), yR=(3.8, .6), jL=(-1.7, .6), jR=(2.6, .6), pL=(-2.2, .6), pR=(3.1, .6), zc=(5.1, .5), zi1=(3.7, .5), zi0=(3.4, .5),
 ze=(15.3, 1), zy=(14.8, 1), w0=(-.6, .6), w1=(1.5, .6), zw=(10.5, 1), e0=(-1, .6), e1=(2, .6), u0=(-.4, .6), u1=(1.4, .6), zu=(14.5, 1), v0=(-.7, .6), v1=(1.6, .6),
 st=(6, 1), sb=(5.8, 1), s0=(-2.5, .6), s1=(3.4, .6), rl=(7, 1), tt=(11.9, 1), tb=(11.7, 1), t0=(-1.2, .6), t1=(2.1, .6), ru=(12.9, 1), ds=(.75, .12), du=(.7, .12),
 f0=(-1.1, .04), f1=(2.19, .04), fc=(4.78, .05), ux=(.6, .06), uz=(20.65, .1), uy=(-102.3, .3), kz=(28.3, .15), g=(.12, .05), rv=(-103, .3),
 E1x=(2.9, 1), E1y=(-122, 6), E1z=(7.3, 1.5), E2x=(2.6, 1), E2y=(-139, 8), E2z=(7.3, 1.5), E3x=(2.3, 1), E3y=(-155, 10), E3z=(7, 1.5),
 L1x=(-2.1, 1), L1y=(-131, 6), L1z=(7.3, 1.5), L2x=(-2.4, 1), L2y=(-145, 8), L2z=(7, 1.5), L3x=(-2.7, 1), L3y=(-163, 10), L3z=(7, 1.5), ry=(-173.5, .4),
 Es=(.0197, .003), Ws=(.0197, .003), jE1=(-124.3, .5), jE2=(-135.8, .5), jW1=(-124.4, .5), jW2=(-143., .5), cx=(3.1, 1), cz=(13.4, 1.5))   # Es, Ws: how the walls drift per metre; j = joints between houses, from the map
N = list(F)
class V(dict): __getattr__ = dict.__getitem__
def points(v):                                                        # z None = an upright edge, only its x in the picture counts
    e = lambda x: (x, v.yr, None); a = lambda z: (.5, v.yr, z); s = v.yr - v.ds; t = v.yr - v.du
    E = lambda y: (v.E0+v.Es*(y-v.yr), y, None); W = lambda y: (v.W0+v.Ws*(y-v.yr), y, None)   # bays: E100.. house E2, E110.. from house E3 on, W1.. house W2
    return dict(W0=e(v.W0), E0=e(v.E0), yL=e(v.yL), yR=e(v.yR), jL=e(v.jL), jR=e(v.jR), pL=e(v.pL), pR=e(v.pR), w0=e(v.w0), w1=e(v.w1), e0=e(v.e0), e1=e(v.e1), u0=e(v.u0), u1=e(v.u1), v0=e(v.v0), v1=e(v.v1),
     crown=(.45, v.yr, v.zc), i1=(3, v.yr-.08, v.zi1), i0=(3, v.yr-.08, v.zi0), ze=(.6, v.yr-.55, v.ze), zy=a(v.zy), zw=a(v.zw), zu=a(v.zu),
     st=(.5, s, v.st), sb=(.5, s, v.sb), s0=(v.s0, s, 5.9), s1=(v.s1, s, 5.9), rl=(.5, s, v.rl), tt=(.5, t, v.tt), tb=(.5, t, v.tb), t0=(v.t0, t, 11.8), t1=(v.t1, t, 11.8), ru=(.5, t, v.ru),
     f0=(v.f0, -101.9, None), f1=(v.f1, -101.9, None), fc=(.54, -101.9, v.fc), b0=(v.f0, v.rv, None), b1=(v.f1, v.rv, None), bc=(.54, v.rv, v.fc), urn=(v.ux, v.uy, v.uz), king=(0, 0, v.kz),
     g=(3.1, v.yr, v.g), gl=(v.jL, v.yr, v.g), gr=(v.jR, v.yr, v.g), road=(0, v.ry, 0.), corner=(v.cx, v.ry, v.cz), jE1=E(v.jE1), jE2=E(v.jE2), jW1=W(v.jW1), jW2=W(v.jW2),
     **{f'E{100+i}': E(v.jE1-(i+.5)*(v.jE1-v.jE2)/4) for i in range(4)}, **{f'E{110+i}': E(v.jE2-1.8-3*i) for i in range(4)}, **{f'W{i}': W(v.jW1-(i-.5)*(v.jW1-v.jW2)/6) for i in range(1, 7)}, **{k: (v[k+'x'], v[k+'y'], v[k+'z']) for k in ('E1', 'E2', 'E3', 'L1', 'L2', 'L3')})
# photo: size, start (x, y, eye z, 0 looking north / 180 south, focal px), noise px, how free the shift is, points (name, px or None, py or None)
D = {
1016: ((1920, 2872), (.1, -186, 1.7, 0, 7500), 2.5, (.05, .25), [('W0', 574, 1200), ('E0', 1386, 1200), ('yL', 622, 992), ('yR', 1333, 992), ('yL', 629, 1500), ('yR', 1334, 1500), ('jL', 761, 1950), ('jR', 1208, 1950), ('pL', 714, 1950), ('pR', 1255, 1950), ('crown', None, 1689), ('i1', None, 1825), ('i0', None, 1859),
 ('ze', None, 642), ('zy', None, 703), ('w0', 870, 1300), ('w1', 1089, 1300), ('zw', None, 1125), ('e0', 826, 1180), ('e1', 1132, 1180), ('u0', 890, 850), ('u1', 1066, 850), ('zu', None, 723), ('v0', 862, 740), ('v1', 1092, 740), ('st', None, 1593), ('sb', None, 1613), ('s0', 677, None), ('s1', 1285.5, None), ('rl', None, 1488),
 ('tt', None, 984.5), ('tb', None, 1008), ('t0', 808, None), ('t1', 1148, None), ('ru', None, 883), ('f0', 841, 2000), ('f1', 1145, 2000), ('fc', None, 1755), ('urn', 980, 355), ('g', None, 2213), ('E1', 1272, 1378), ('E2', 1498, 737), ('L1', 517, 1145),
 ('jE1', 1479, 650), ('jE2', 1624, 700), ('E100', 1493, 1250), ('E101', 1528, 1190), ('E102', 1562, 1130), ('E103', 1602, 1050), ('E110', 1647, 1250), ('E111', 1694, 1200), ('E112', 1759, 1100), ('E113', 1836, 1050),
 ('jW1', 450, 900), ('jW2', 85, 500), ('W6', 132, 380), ('W5', 218, 620), ('W4', 286, 650), ('W3', 344, 750), ('W2', 392, 850), ('W1', 434, 930)]),
1949: ((1920, 1920), (0, -187, 1.7, 0, 6700), 2.5, (.05, .3), [('W0', 667, 1000), ('E0', 1364, 800), ('yL', 707, 1000), ('yR', 1325, 1000), ('jL', 826, 1500), ('jR', 1211, 1500), ('pL', 783.5, 1500), ('pR', 1258, 1500), ('crown', None, 1241), ('i1', None, 1359), ('i0', None, 1388.5),
 ('ze', None, 329), ('zy', None, 380.7), ('w0', 919, 1000), ('w1', 1109, 1000), ('zw', None, 745.5), ('e0', 880, 790), ('e1', 1147.5, 790), ('u0', 936, 480), ('u1', 1089, 480), ('zu', None, 398), ('v0', 911.5, 420), ('v1', 1112, 420), ('st', None, 1156), ('sb', None, 1173), ('s0', 750, None), ('s1', 1286.5, None), ('rl', None, 1062.5),
 ('tt', None, 625), ('tb', None, 643), ('t0', 865.6, None), ('t1', 1161, None), ('ru', None, 535.5), ('f0', 891, 1500), ('f1', 1158, 1500), ('fc', None, 1297), ('urn', 1013, 75.5), ('g', None, 1700), ('E1', 1275, 966), ('E2', 1478, 494), ('L1', 636, 790),
 ('jE1', 1447, 400), ('jE2', 1590, 1000), ('jW2', 300, 250), ('W6', 335, 250), ('W5', 391, 420), ('W4', 440, 440), ('W3', 483, 520), ('W2', 517, 590), ('W1', 549, 650)]),
1951: ((1280, 1877), (-.8, -345, 1.2, 0, 5050), 1., (.01, .02), [('yL', 607.7, 962), ('yR', 758.3, 962), ('jL', 636.3, 1115), ('jR', 728.4, 1115), ('pL', 625.8, 1115), ('pR', 738, 1115), ('crown', None, 1080.7), ('ze', None, 857.6), ('zy', None, 869.3), ('w0', 659.8, 1000), ('w1', 705.2, 1000), ('zw', None, 960), ('u0', 665.8, 900), ('u1', 701.7, 900), ('zu', None, 875),
 ('st', None, 1061), ('s0', 617, None), ('s1', 746, None), ('rl', None, 1037), ('tt', None, 933), ('t0', 647, None), ('t1', 719, None), ('ru', None, 910), ('f0', 648.3, 1115), ('f1', 718.3, 1115), ('fc', None, 1087.4), ('urn', 685.8, 761.6), ('king', 669, 775)]),
1029: ((1920, 2868), (1, -96, 1.7, 180, 4270), 3, (.01, .02), [('jL', 1634, 995), ('jR', 524, 995), ('crown', None, 304), ('gl', None, 1608), ('gr', None, 1595), ('E1', 706, 426), ('E2', 850, 783), ('E3', 907, 912), ('L1', 1314, 669), ('L2', 1219, 849), ('L3', 1159.5, 973), ('road', None, 1302), ('corner', 850, 475)]),
1025: ((3840, 2880), (1.4, -105, 1.7, 180, 3800), 5, (.01, .02), [('jL', 3315, 1800), ('jR', 1122, 1500), ('crown', None, 67), ('gl', None, 2597), ('E1', 1384, 572), ('E2', 1552, 1197), ('E3', 1613, 1394), ('L1', 2245, 1003), ('L2', 2055, 1293), ('L3', 1945, 1453), ('road', None, 1919.5), ('corner', 1525, 804), ('E102', 1180, 1500), ('E103', 1234, 1750), ('E110', 1278, 1750), ('E111', 1311, 1750), ('E112', 1342, 1750), ('E113', 1366, 1750)]),
1018: ((1280, 1920), (1.2, -92, 1.7, 180, 2950), 2., (.05, .05), [('b1', 219, 872), ('b0', 1116, 872), ('bc', None, 385), ('fc', None, 289), ('jR', 284, 1020), ('jL', 903, 1020), ('crown', None, 721), ('E2', 423, 959), ('E3', 451, 1020), ('L1', 697, 905), ('L2', 637, 991.5), ('L3', 599, 1061.5)]),
1019: ((3840, 2881), (.9, -80, 1.7, 180, 8600), 4., (.02, .05), [('b1', 1298, 2360), ('b0', 2555.5, 2360), ('fc', None, 820), ('crown', None, 991), ('E2', 1588, 1222), ('E3', 1683, 1400), ('L1', 2359, 1083), ('L2', 2261, 1300), ('L3', 2179, 1467)]),
}
def proj(c, X, wh):
    """c = x, y, z, yaw from north towards east, pitch, roll (radians), focal length in px, shift x, y"""
    x, y, z, h, p, r, f, sx, sy = c; fw = np.array([np.sin(h)*np.cos(p), np.cos(h)*np.cos(p), np.sin(p)]); rt = np.array([np.cos(h), -np.sin(h), 0]); up = np.cross(rt, fw)
    rt, up = rt*np.cos(r)+up*np.sin(r), up*np.cos(r)-rt*np.sin(r); d = np.asarray(X, float)-[x, y, z]; w = d@fw
    return np.stack([wh[0]/2+sx*wh[0]+f*(d@rt)/w, wh[1]/2+sy*wh[1]-f*(d@up)/w], -1)
def ray(c, u, wh):
    x, y, z, h, p, r, f, sx, sy = c; fw = np.array([np.sin(h)*np.cos(p), np.cos(h)*np.cos(p), np.sin(p)]); rt = np.array([np.cos(h), -np.sin(h), 0]); up = np.cross(rt, fw)
    rt, up = rt*np.cos(r)+up*np.sin(r), up*np.cos(r)-rt*np.sin(r); return fw+rt*(u[0]-wh[0]/2-sx*wh[0])/f-up*(u[1]-wh[1]/2-sy*wh[1])/f
def solve(use=tuple(D)):
    n = len(N); S = np.array([1.]*6+[1000., 1, 1])
    def split(q): return V(zip(N, q[:n])), {k: q[n+9*i:n+9*i+9]*S for i, k in enumerate(use)}
    def res(q, errors=False):
        v, C = split(q); P = points(v); r = []; E = {}
        for k in use:
            wh, _, sg, sh, obs = D[k]; c = C[k]; E[k] = []
            for nm, a, b in obs:
                X = P[nm]
                if X[2] is None:
                    A, B = proj(c, [(*X[:2], 0.), (*X[:2], 15.)], wh); e = [A[0]+(b-A[1])/(B[1]-A[1])*(B[0]-A[0])-a]
                else:
                    u = proj(c, X, wh); e = ([u[0]-a] if a is not None else [])+([u[1]-b] if b is not None else [])
                E[k].append((nm, *np.round(e, 1))); r += [x/sg for x in e]
            r += [(c[2]-(1.7 if k != 1951 else 1.2))/.4, c[7]/sh[0], c[8]/sh[1], c[5]/.02]
        r += [(v[k]-F[k][0])/F[k][1] for k in N]
        return E if errors else r
    q = [F[k][0] for k in N]
    for k in use: s = D[k][1]; q += [*s[:3], np.radians(s[3]), .05, 0, s[4]/1000, 0, 0]
    s = least_squares(res, q, x_scale='jac', max_nfev=300, loss='soft_l1', f_scale=2.)
    sd = np.sqrt(np.diag(np.linalg.pinv(s.jac.T@s.jac))); v, C = split(s.x)
    return v, C, res(s.x, True), V(zip(N, sd[:n])), {k: sd[n+9*i:n+9*i+9]*S for i, k in enumerate(use)}
def report(v, C, E, sv, sC):
    print('  '.join(f'{k} {v[k]:.2f}+-{sv[k]:.2f}' for k in N))
    for k, c in C.items():
        wh = D[k][0]; e = np.array([x for t in E[k] for x in t[1:]]); rms = float(np.sqrt((e**2).mean())); h, p = c[3:5]; l = c[:3]+40*np.array([np.sin(h)*np.cos(p), np.cos(h)*np.cos(p), np.sin(p)])
        print(f'{k}: --pos={c[0]:.2f},{c[1]:.2f},{c[2]:.2f} --look={l[0]:.2f},{l[1]:.2f},{l[2]:.2f} --mm {c[6]*36/max(wh):.1f}  roll {np.degrees(c[5]):.1f}  size {wh[0]}x{wh[1]}  shift {c[7]:.3f},{c[8]:.3f}  rms {rms:.1f} px max {abs(e).max():.1f}  sd xyz {np.round(sC[k][:3], 1)}')
        print('    worst', [t for t in E[k] if max(map(abs, t[1:])) > 1.6*rms])
if __name__ == '__main__':
    out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
    v, C, E, sv, sC = solve(); report(v, C, E, sv, sC)
    for k in map(int, sys.argv[2:]):
        from PIL import Image, ImageDraw
        c, wh = C[k], D[k][0]; name = REFS/f'{k}.jpg'; im = Image.open(name if name.exists() and Image.open(name).size == wh else REFS/f'{k}_3840.jpg').convert('RGB'); d = ImageDraw.Draw(im); E_ = lambda y, z: (v.E0+v.Es*(y-v.yr), y, z); W_ = lambda y, z: (v.W0+v.Ws*(y-v.yr), y, z); L = []
        for w, ys in ((E_, (v.jE1, v.jE2, -145.3, -173.5)), (W_, (v.jW1, v.jW2, -158.4, -173.4))):
            L += [(w(v.yr, z), w(-173.5, z)) for z in (.12, 14.6)]+[(w(y, .12), w(y, 14.6)) for y in ys]
        r = lambda a, b, p, q, y: [((a, y, p), (b, y, p)), ((b, y, p), (b, y, q)), ((b, y, q), (a, y, q)), ((a, y, q), (a, y, p))]
        L += r(v.w0, v.w1, v.st, v.zw, v.yr)+r(v.u0, v.u1, v.tt, v.zu, v.yr)+r(v.jL, v.jR, .12, v.zc, v.yr)+r(v.s0, v.s1, v.st, v.rl, v.yr-v.ds)+r(v.W0, v.E0, .12, v.ze, v.yr)
        for a, b in L:
            P = np.linspace(a, b, 40); P = P[(P-c[:3])@np.array([np.sin(c[3]), np.cos(c[3]), 0]) > 2]
            if len(P) > 1: d.line([tuple(u) for u in proj(c, P, wh)], fill=(255, 0, 60), width=max(2, wh[0]//900))
        im.save(out/f'outline-{k}.jpg')
    (out/'solved.json').write_text(json.dumps(dict(measures={k: float(x) for k, x in v.items()}, cameras={k: [float(x) for x in c] for k, c in C.items()})))
