# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The avenue's second ornament: the star with swirls (Wikimedia photos av1, av4, av5; place by av3: at the stairs of the metro station Avenida). Points were read off photo av1 by eye, on a sheet of 1920 x 1404, and squared: the star is as long as it is wide, 3.9 m (photo av3).
Same tile as avenida's `rosette` (10 x 7 m, 2048 x 2048, same band and bars), so `star_c/_n/_r` go wherever `rosette_c/_n/_r` lie, with the same uv.   uv run -q --with numpy --with pillow --with scipy python parts/calcada_square/kit/star.py [--small]"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / 'parts/avenida')); import tex as T
U = lambda P: [((x - 962) * .415, (y - 657) * .605) for x, y in P]          # sheet to the avenue's units (185 a metre), middle of the star = 0
S = lambda p, w: T.stroke(U(p), [v + 1.3 for v in w])
FRAME = [T.stroke([(-70, -70), (-38, -69), (0, -75), (38, -69), (70, -70)], [11, 10, 10, 10, 11]), T.curve([(-7, -148), (7, -148), (6, -124), (9, -98), (24, -80), (-24, -80), (-9, -98), (-6, -124)]), T.ell(-19, -110, 11, 10), T.ell(19, -110, 11, 10), T.ell(0, -108, 14, 7),
         T.curve([(0, -58), (8, -44), (7, -20), (0, 0), (-7, -20), (-8, -44)]), [(-4, -8), (-14, -41), (-42, -42), (-41, -14), (-8, -4)]]
SWIRL = [S([(1078, 270), (1052, 245), (1005, 226), (945, 230), (908, 252), (893, 285)], [5, 9, 11, 10, 9, 7]), S([(895, 290), (866, 325), (893, 362), (962, 384), (1035, 366), (1072, 325)], [6, 7, 9, 10, 9, 7]),      # the open ring
         S([(885, 290), (930, 277), (980, 288), (995, 315), (975, 342)], [6, 7, 8, 8, 6]), S([(900, 292), (942, 297)], [8, 4]), S([(962, 330), (962, 362)], [5, 6]), T.ell(48, -218, 9, 11),
         S([(1000, 226), (978, 196), (946, 160), (945, 125), (962, 95), (985, 66)], [9, 10, 8, 7, 8, 5]), S([(985, 192), (1015, 192), (1044, 180)], [9, 7, 2]), S([(980, 82), (1000, 94), (1010, 106)], [5, 7, 8])]                                    # its tail
SPRAY = [S([(1122, 542), (1140, 502), (1178, 462), (1222, 425), (1262, 386), (1286, 340), (1312, 311), (1350, 303), (1405, 311)], [10, 8, 8, 9, 10, 10, 8, 6, 2]), S([(1300, 325), (1322, 348), (1352, 350), (1362, 333)], [7, 7, 7, 5]),
         T.curve(U([(1204, 345), (1232, 338), (1250, 318), (1285, 324), (1285, 350), (1262, 392), (1240, 356)])), S([(1196, 446), (1222, 400), (1205, 366), (1168, 356), (1138, 374), (1130, 400)], [7, 7, 7, 7, 7, 8]),
         T.curve(U([(1102, 340), (1124, 362), (1150, 388), (1146, 418), (1176, 424), (1150, 450), (1122, 452), (1118, 490), (1076, 488), (1090, 456), (1066, 430), (1074, 378)]))]
def each(g, f): return (T.np.array([f(p) for p in g[0]]), g[1]) if isinstance(g, tuple) else [f(p) for p in g]
def star():
    G = []
    for k in range(4): G += [T.turned(g, k) for g in FRAME] + [T.turned(h, k) for g in SPRAY for h in (g, each(g, lambda p: (-p[1], -p[0])))]
    for m in (1, -1):          # the ring's gap lies right on the upper arm, below on the left one: turned about, not round
        for g in SWIRL: G += [each(g, f) for f in (lambda p: (m * p[0], m * p[1]), lambda p: (m * p[1], m * p[0]))]
    return G
def tile(): return T.edge() + star() + T.bars(0, T.P / 2 * T.PX, 0) + [s for x in (-T.ROW, T.ROW) for s in T.bars(x * T.PX, 0, 1, 1.12)]
if __name__ == '__main__':
    n = 1024 if '--small' in sys.argv else 2048; T.TEX = HERE; T.paint('star', tile(), T.W, T.P, n, n)
