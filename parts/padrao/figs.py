# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The 33 figures: who stands where (read off photos 33 and 1 with the solved cameras) and their simple masses for the far version.
python with numpy and openvdb (far.py says which)."""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import importlib.util, json, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE / 'measure')]
from shape import *
from model import edge, box, hull8, tidy, join
_s = importlib.util.spec_from_file_location('statue_sdf', HERE.parent / 'statues/sdf.py'); sdf = importlib.util.module_from_spec(_s); _s.loader.exec_module(sdf); Field, ell, tube, unit = sdf.Field, sdf.ell, sdf.tube, sdf.unit
S = 7.0                                            # body height of a standing figure in metres (Henry 8.4)
# side (W -1, E 1), name, pixel of the middle of the head, row (0 at the edge, 1 behind), what the body does, turned outwards (degrees), arms
W = [('fernando', (1415, 1572), 0, 'kneel', 10, 'pray'), ('zarco', (1290, 1522), 0, 'step', 30, 'sword'), ('gil_eanes', (1238, 1518), 1, 'stand', 10, 'down'), ('alenquer', (1233, 1560), .7, 'stand', 25, 'hold'), ('nunes', (1190, 1580), 0, 'step', 25, 'hold'), ('escobar', (1140, 1580), 1, 'stand', 10, 'down'),
     ('jacome', (1108, 1612), 0, 'step', 35, 'down'), ('covilha', (1030, 1637), .8, 'stand', 20, 'flag'), ('zurara', (997, 1660), 0, 'step', 25, 'chin'), ('nuno_goncalves', (936, 1685), 0, 'step', 25, 'hold'), ('camoes', (820, 1732), 0, 'step', 35, 'hold'), ('henrique_coimbra', (690, 1790), 0, 'robe', -15, 'up'),
     ('goncalo', (622, 1812), .3, 'robe', 10, 'pray'), ('mendes_pinto', (567, 1846), 0, 'step', 5, 'staff'), ('filipa', (485, 1908), 0, 'kneel', 20, 'pray'), ('pedro', (408, 1878), .2, 'kneel', 25, 'pray')]
E = [('afonso_v', (302, 1283), 0, 'kneel', 20, 'sword'), ('gama', (398, 1258), .3, 'step', 30, 'sword'), ('baldaia', (459, 1266), 1, 'stand', 5, 'down'), ('cabral', (465, 1296), .5, 'step', 25, 'hold'), ('magalhaes', (503, 1303), 0, 'step', 25, 'hold'), ('coelho', (553, 1287), 1, 'robe', 5, 'flag'),
     ('corte_real', (577, 1330), 0, 'step', 25, 'hold'), ('afonso_sousa', (681, 1367), .7, 'step', 20, 'pole'), ('barros', (730, 1393), 0, 'step', 30, 'hold'), ('estevao', (845, 1433), .3, 'step', 30, 'sword'), ('dias', (885, 1464), 0, 'step', 60, 'back'), ('cao', (965, 1510), 0, 'step', 130, 'up'),
     ('abreu', (1062, 1521), 1, 'stand', 20, 'hold'), ('albuquerque', (1130, 1530), .5, 'sit', 30, 'sword'), ('xavier', (1160, 1597), 0, 'kneel', 25, 'pray'), ('cristovao', (1213, 1577), .6, 'kneel', 15, 'sword')]

def inside(v): return max(half(n, 4.) for n in (1, 2, 3) if v > min(p[0] for p in EDGE[n])) if v > -14.5 else 0      # half width of the wall behind the figures
def spots():
    """name -> dict(side, head (u, v, z), foot z, ...) in metres, with the ray of the photo cut at the depth of the row."""
    from curves import on
    out = {}
    for s, photo, rows in ((-1, 33, W), (1, 1, E)):
        for name, px, row, pose, turn, arms in rows:
            v = 0.
            for _ in range(4): u = edge(min(v, 0)) - 1.25 - row * 1.25; p = on(photo, px, 'u', s * u); v = p[1]
            out[name] = dict(side=s, head=p, base=float(deck(v)), pose=pose, turn=turn, arms=arms, h=S)
    out['henrique'] = dict(side=1, head=np.array([0, -20.9, 14.05]), base=6.6, pose='robe', turn=0, arms='hold', h=8.4); return out

def rough(f, h=.085):
    """One figure as a blended mass: robe, chest, head with hair, arms, a leg stepping up the ramp."""
    H, c, s = f['h'], np.array(f['head'], float), f['side']; a = np.radians(f['turn']); fr = np.array([s * np.sin(a), -np.cos(a), 0]); sd = np.array([-fr[1], fr[0], 0]); up = np.array([0, 0, 1.]); R = np.stack([sd, -fr, up], 1); r = lambda x, y, z: c + (sd * x + fr * y + up * z) * H      # x to its left, y forward, z up; measured from the head in body heights
    F = Field(c - (.42 * H, .42 * H, 1.0 * H), c + (.42 * H, .42 * H, .28 * H), h); hz = max(.40, (.0)); base = (f['base'] - c[2]) / H; low = {'kneel': .60, 'sit': .72}.get(f['pose'], .5); hip = r(0, -.03, max(-.43, base + .12)); G = lambda x, y: (lambda p: np.array([p[0], p[1], float(deck(min(p[1], 0)))]))(r(x, y, 0)) - (0, 0, .15)
    F.add(ell(r(0, .012, .0), np.array([.052, .062, .072]) * H, R), .02); F.add(ell(r(0, -.012, .012), np.array([.066, .066, .074]) * H, R), .06); F.add(tube([r(0, -.005, -.04), r(0, -.015, -.12)], [.036 * H, .045 * H]), .1)
    F.add(tube([r(0, -.015, -.115), r(0, -.01, -.20), r(0, -.015, -.30), hip], np.array([.085, .125, .10, .11]) * H, np.array([.055, .08, .075, .085]) * H, fr), .2)
    robe = f['pose'] in ('robe', 'stand', 'kneel'); wide = (.15 if f['pose'] == 'kneel' else .125) if robe else .10
    F.add(tube([hip, (hip + G(0, -.06)) / 2 + fr * 0, G(0, -.07)], np.array([.105, wide, wide * 1.12]) * H, np.array([.085, .10, .12]) * H, fr), .25)
    if not robe: k = (hip + r(.06, .17, 0) * [1, 1, 0] + [0, 0, hip[2] - .02 * H]) / 1; k = np.array([*(r(.055, .15, 0)[:2]), hip[2] - .06 * H]); g = G(.06, .15); F.add(tube([hip + sd * .05 * H, k, g + up * .05 * H], np.array([.075, .055, .036]) * H), .12); F.add(tube([g + up * .06 * H, g + up * .05 * H + fr * .09 * H], [.036 * H, .026 * H]), .08)
    F.add(tube([r(.10, -.05, -.15), r(.06, -.10, -.35), r(.0, -.13, max(base + .12, -.62))], np.array([.07, .12, .12]) * H, np.array([.035, .04, .035]) * H, fr), .2)      # cloak
    for x in (1, -1):
        sh = r(.115 * x, -.015, -.145); el, ha = {'pray': (r(.12 * x, .05, -.29), r(.012 * x, .12, -.21)), 'up': (r(.13 * x, .10, -.10), r(.06 * x, .24, .04)), 'down': (r(.145 * x, .02, -.30), r(.09 * x, .10, -.40))}.get(f['arms'], (r(.15 * x, .03, -.29), r(.035 * x, .13, -.30 + .03 * x))); F.add(tube([sh, el, ha], np.array([.046, .038, .027]) * H), .1)
    if f['side'] and f['h'] > 8: F.add(tube([r(-.11, 0, .045), r(0, .02, .055), r(.11, 0, .045)], [.05 * H, .11 * H, .05 * H], [.012 * H] * 3, up), .05); F.add(ell(r(0, -.03, .085), np.array([.06, .06, .04]) * H, R), .05); F.add(ell(r(0, .20, -.27), np.array([.05, .10, .035]) * H, R), .03); F.add(tube([r(0, .20, -.25), r(0, .19, -.14)], [.06 * H, .02 * H], [.02 * H, .015 * H], sd), .03)      # hat and caravel
    v, t = F.mesh(); k = 1 + .30 * np.clip((c[2] - .11 * H - v[:, 2]) / (.14 * H), 0, 1); return np.column_stack([c[0] + (v[:, 0] - c[0]) * k, c[1] + (v[:, 1] - c[1]) * k, v[:, 2]]), t      # broad robes: the group reads as one mass

def things():
    """Flags, poles, scrolls, the stone pillar: boxes and slabs."""
    from curves import on
    def bar(n, s, u, a, b, r): p, q = on(n, a, 'u', s * u), on(n, b, 'u', s * u); d = unit(q - p); x = np.array([1., 0, 0]); y = np.cross(d, x); k = [x * i + y * j for i, j in ((-r, -r), (r, -r), (r, r), (-r, r))]; return hull8([p + o for o in k], [q + o for o in k])
    def plate(n, s, u, pts, t=.12): P = [on(n, p, 'u', s * u) for p in pts]; return hull8([p - (t, 0, 0) for p in P], [p + (t, 0, 0) for p in P])
    o = [bar(33, -1, 3.4, (1070, 1640), (1072, 1532), .07), plate(33, -1, 3.3, [(955, 1595), (1068, 1540), (1068, 1595), (955, 1640)]), bar(33, -1, 6.6, (545, 2078), (545, 1868), .07), plate(33, -1, 6.9, [(815, 1845), (872, 1852), (868, 1955), (817, 1938)]), bar(33, -1, 6.3, (798, 1745), (818, 1665), .07), plate(33, -1, 6.6, [(925, 1770), (960, 1728), (990, 1765), (950, 1805)])]
    o += [bar(1, 1, 3.3, (606, 1290), (582, 1190), .07), plate(1, 1, 3.3, [(590, 1218), (632, 1252), (620, 1330), (612, 1322)]), bar(1, 1, 4.6, (660, 1590), (638, 1255), .08), bar(1, 1, 5., (925, 1455), (918, 1375), .06), plate(1, 1, 5., [(912, 1398), (945, 1392), (957, 1444), (922, 1450)], .35), plate(1, 1, 4., [(652, 1290), (702, 1305), (690, 1350), (652, 1330)], .3), plate(1, 1, 6.4, [(815, 1530), (850, 1530), (850, 1650), (822, 1635)], .1), plate(1, 1, 6.6, [(722, 1512), (775, 1510), (752, 1618), (700, 1600)], .1)]
    return join([tidy(*m) for m in o])
if __name__ == '__main__':
    for n, f in spots().items(): print(f"{n:17s} {f['side']:2d} head {np.round(f['head'], 1)} foot {f['base']:.1f} so {f['head'][2] - f['base'] + .5:.1f} m tall, {f['pose']}")
