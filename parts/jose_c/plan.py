# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline and houses of the piece, from docs/study/test/jose_one.md (map corners, laser heights). Kerbs: city's at the borders, by photos in between."""
import json, pathlib, re
import numpy as np, shapely
from shapely import LineString, Polygon
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; TEXT = (ROOT / 'docs/study/test/jose_one.md').read_text()
OUTLINE = json.loads(re.search(r'`(\[\[.*?\]\])`', TEXT).group(1))
# id: (ring, eave height, top)
RING = dict(
 w47=([(-102.3, 603.4), (-108.9, 600.8), (-112.9, 611.3), (-106.0, 613.7)], 27.2), w53=([(-111.2, 625.9), (-106.0, 613.7), (-112.9, 611.3), (-130.9, 604.8), (-132.9, 610.7), (-124.7, 613.7), (-127.0, 619.7), (-119.7, 622.6)], 28.7),
 w61=([(-111.2, 625.9), (-119.7, 622.6), (-121.3, 626.7), (-112.9, 629.9)], 28.7), w67=([(-115.6, 636.3), (-112.9, 629.9), (-125.2, 625.1), (-127.1, 629.4), (-124.5, 630.5), (-125.2, 632.5)], 24.0),
 w73=([(-125.2, 632.5), (-127.2, 637.6), (-117.6, 641.0), (-115.6, 636.3)], 20.0), p1=([(-129.3, 642.8), (-119.8, 646.1), (-117.6, 641.0), (-127.2, 637.6)], 23.9), p2=([(-131.8, 650.9), (-136.7, 666.5), (-126.0, 669.9), (-121.2, 654.6)], 22.8),
 w93=([(-129.1, 679.9), (-126.0, 669.9), (-136.7, 666.5), (-137.6, 669.5), (-147.2, 666.6), (-148.2, 670.1), (-148.0, 670.8), (-141.1, 673.0), (-141.8, 675.5), (-137.7, 676.9)], 26.1), w99=([(-137.7, 676.9), (-141.6, 690.2), (-132.9, 692.4), (-129.1, 679.9)], 22.0),
 e34=([(-78.9, 618.4), (-97.8, 610.3), (-106.0, 627.5), (-94.6, 633.8), (-87.2, 637.6)], 30.6), t2=([(-96.8, 644.5), (-101.2, 642.2), (-109.3, 638.4), (-111.6, 646.5), (-99.7, 653.5), (-97.4, 646.6)], 28.7),
 t1=([(-97.7, 666.2), (-114.0, 656.4), (-115.5, 661.9), (-99.2, 669.1)], 22.6), e64=([(-100.7, 672.1), (-99.2, 669.1), (-115.5, 661.9), (-116.7, 666.1)], 23.2), e68=([(-116.7, 666.1), (-118.2, 671.4), (-104.7, 676.0), (-103.1, 676.6), (-100.7, 672.1)], 21.5),
 e74=([(-105.6, 679.1), (-104.7, 676.0), (-118.2, 671.4), (-119.4, 675.5)], 20.5), e80=([(-108.3, 687.6), (-105.6, 679.1), (-119.4, 675.5), (-121.5, 682.9)], 20.5), e86=([(-121.5, 682.9), (-125.0, 695.3), (-108.0, 700.9), (-103.8, 689.2), (-108.3, 687.6)], 19.3))
def ccw(r): return r if Polygon(r).exterior.is_ccw else r[::-1]
RING = {k: (ccw(r), z) for k, (r, z) in RING.items()}
PLOT = [(-106.0, 627.5), (-94.6, 633.8), (-96.8, 644.5), (-101.2, 642.2), (-109.3, 638.4)]
SOLID = shapely.union_all([Polygon(r).buffer(.06, join_style='mitre') for r, _ in RING.values()]).buffer(-.06, join_style='mitre')
def inset(wall, wide):      # kerb: the wall line moved to its right by a width that changes from corner to corner
    p = np.array(wall, float); d = np.diff(p, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.c_[d[:, 1], -d[:, 0]]; m = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); m /= np.hypot(*m.T)[:, None]; return [tuple(q) for q in p + m * np.array(wide, float)[:, None]]
# walls in walking direction with the road on the right
WEST_S = inset([(-103.3, 606.2), (-106.0, 613.7), (-108.6, 619.8), (-111.2, 625.9), (-112.9, 629.9), (-115.6, 636.3), (-117.6, 641.0), (-119.8, 646.1)], [1.25, 1.0, .95, .95, .95, 1.0, 1.05, 1.1])
WEST_N = inset([(-121.2, 654.6), (-126.0, 669.9), (-129.1, 679.9), (-130.3, 683.9), (-131.1, 686.5), (-131.7, 688.5), (-132.2, 690.1)], [1.2, 1.15, 1.15, 1.2, 1.65, 2.15, 2.5])
EAST_S = inset([(-111.6, 646.5), (-109.3, 638.4), (-106.0, 627.5), (-102.6, 620.4), (-98.6, 611.9)], [1.35, 1.3, 1.2, 1.2, 1.3])
EAST_N = inset([(-125.0, 695.3), (-121.5, 682.9), (-119.4, 675.5), (-118.2, 671.4), (-116.7, 666.1), (-115.5, 661.9), (-114.0, 656.4)], [1.35, 1.4, 1.4, 1.4, 1.4, 1.4, 1.35])
PRET_S = inset([(-119.8, 646.1), (-129.3, 642.8)][::-1], [-1.42, -1.42])[::-1]; PRET_N = inset([(-131.8, 650.9), (-121.2, 654.6)], [1.05, 1.1]); TELH_N = inset([(-114.0, 656.4), (-104.67, 662.01)], [1.2, 1.17]); TELH_S = inset([(-99.7, 653.5), (-111.6, 646.5)], [2.72, 2.72])
S_W, S_E, N_W, N_E, P_S, P_N, T_N, T_S = (-100.69, 604.09), (-97.11, 605.52), (-129.98, 693.88), (-126.34, 694.94), (-128.68, 644.50), (-130.39, 649.96), (-104.34, 660.80), (-102.63, 654.94)      # the city's kerbs on the outline
out = lambda p, dx, dy: (p[0] + 6 * dx, p[1] + 6 * dy)
def bend(p):      # corners cut twice: a kerb bends in short stones, not in one angle (photo 03)
    for _ in range(2): p = [p[0], *[tuple(np.array(a) * (1 - k) + np.array(b) * k) for a, b in zip(p, p[1:]) for k in (.25, .75)][1:-1], p[-1]]
    return p
ROAD = shapely.union_all([Polygon([out(S_W, .37, -.93), S_W, *WEST_S, *bend([*WEST_N, (-129.8, 692.9), N_W]), out(N_W, -.31, .95), out(N_E, -.31, .95), N_E, *EAST_N[1:], *EAST_S, S_E, out(S_E, .37, -.93)]), Polygon([out(P_S, -.945, -.33), P_S, *PRET_S[:1], TELH_S[1], T_S, out(T_S, .86, .5), out(T_N, .86, .5), T_N, TELH_N[0], PRET_N[1], P_N, out(P_N, -.945, -.33)])])
ROAD = ROAD.buffer(1.7, quad_segs=6).buffer(-1.7, quad_segs=6).simplify(.015)
if __name__ == '__main__':
    print('road', round(ROAD.area), ROAD.is_valid, ROAD.geom_type, 'solid', SOLID.geom_type, round(SOLID.area))
