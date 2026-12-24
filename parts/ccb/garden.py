# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The garden of the Praça do Império, the tunnel to the river side and the ground round the CCB, as data. Adds its blocks to plan.py's list; build.py makes both.
Read from the city's survey plan (study/plan_fit.json: middle of the fountain, 0.113 m per picture point) and the laser. The survey is turned 0.26 degrees, at most 0.4 m over the whole garden: built square.
python3 parts/ccb/garden.py checks the heights against the laser (needs numpy)."""
import json, math, pathlib
import numpy as np
import plan
CX, CY = -6114.93, -72.72; F = -7.6                       # middle of the fountain, floor of the sunken square
def lev(dy): return -6.33 + .0019 * dy                    # the garden falls gently towards the river
def g(x0, x1, y0, y1, kind, up=0.): plan.b(CX + x0, CX + x1, CY + y0, CY + y1, lev(y0) + up, kind, lev(y1) + up)
def f(x0, x1, y0, y1, z, kind, z2=None, axis='y'): plan.b(CX + x0, CX + x1, CY + y0, CY + y1, z, kind, z2, axis)
W_, H_ = .6, .8                                          # clipped myrtle hedge round every lawn
def lawn(x0, x1, y0, y1, sides='nsew'):
    g(x0, x1, y0, y1, 'lawn', .02)
    for s in sides: g(*dict(n=(x0, x1, y1 - W_, y1), s=(x0, x1, y0, y0 + W_), e=(x1 - W_, x1, y0, y1), w=(x0, x0 + W_, y0, y1))[s], 'hedge', H_)
g(-87.6, 87, -87.2, 88.6, 'street'); g(-86, 85.4, -82.3, 82, 'path')
# lawns, from north to south, west to east
lawn(-86, -69.7, 61.9, 82); lawn(-86, -69.7, 10.7, 57.2); lawn(-86, -69.7, -57.9, -11.5); lawn(-86, -69.7, -82.3, -62.6)
lawn(-64.7, -38, 62.4, 82, 'nsw'); lawn(-38.6, -9.7, 75, 82, 'nse'); g(-38.6, -38, 62.4, 75.6, 'hedge', H_); g(-38.6, -38, 75.6, 81.4, 'lawn', .02)
lawn(-5.5, 4.4, 75, 82); lawn(8.1, 37.4, 75.3, 82, 'nsw'); lawn(36.8, 63.5, 62.7, 82, 'nse'); g(36.8, 37.4, 62.7, 75.9, 'hedge', H_); g(36.8, 37.4, 75.9, 81.4, 'lawn', .02)
lawn(-64.7, -52.4, 10.7, 57.2); lawn(51.6, 64.3, 11.3, 57.9); lawn(-64.2, -52, -50.7, -11.5); lawn(52, 64.8, -49.6, -10.4)
lawn(69.7, 85.4, 62.4, 82); lawn(69.7, 85.4, 11.5, 58); lawn(70.2, 85.4, -56.8, -10.4); lawn(70.2, 85.4, -80.9, -61.7)
SQUARES = ((-33.4, -22.7), (-19.1, -9.2), (-5.5, 4.4), (8, 18.2), (21.7, 32.3))
for x0, x1 in SQUARES:      # five squares of grass with a low hedge round their cycads (photo 642)
    g(x0, x1, 51.2, 68.9, 'lawn', .02); g(x0 + 1.8, x1 - 1.8, 53, 67.1, 'hedge', .4); g(x0 + 2.4, x1 - 2.4, 53.6, 66.5, 'lawn', .02)
g(-48.9, -38, 51.4, 57.4, 'lawn', .02); g(36.8, 47.5, 52, 58, 'lawn', .02)
lawn(-63.4, -10.8, -81.5, -69.7); lawn(11.4, 64.7, -81.3, -69.7)
# squares at the four corners
for x0, x1, y0, y1, a, c in ((-76.8, -58, 49.8, 69, -67.4, 59.4), (56.8, 75.9, 50.7, 70.1, 66.4, 60.2)): g(x0, x1, y0, y1, 'pat'); g(a - 5.2, a + 5.2, c - 5.2, c + 5.2, 'hedge', H_); g(a - 4.6, a + 4.6, c - 4.6, c + 4.6, 'lawn', .06); g(a - 3.3, a + 3.3, c - 3.3, c + 3.3, 'roses', .5)
# west and east approach
g(-87.6, -48, -11.5, 10.5, 'street'); g(48, 87, -10.4, 11.3, 'street'); g(-76.2, -57.5, -11.5, 10.2, 'pat'); g(57.5, 76.4, -10.1, 11, 'pat'); g(-52, -47.9, -11.2, 10.2, 'slab'); g(47.9, 52, -10.1, 11, 'slab')
# south side: plaza, two long basins, pools of the horses
g(-10.5, 11.2, -87.2, -69.4, 'street'); g(-10.5, 11.2, -69.4, -48, 'street'); lawn(-5.4, 6.4, -81.8, -70, ''); pass
g(-76.4, -51.5, -69.6, -50.8, 'pat'); g(52.4, 77.3, -69.1, -49.7, 'pat')
def basin(x0, x1, y0, y1, open_=''):
    g(x0, x1, y0, y1, 'ledge', .32); f(x0 + (.9 if 'w' not in open_ else 0), x1 - (.9 if 'e' not in open_ else 0), y0 + .9, y1 - .9, lev(y0) - .02, 'water')
for x0, x1, y0, y1 in ((-47.6, -10.6, -57, -63.2), (11.3, 48.5, -56.6, -62.6)): lawn(x0, x1, y1 - 2.4, y0 + 2.8); basin(x0, x1, y1, y0)
basin(-71.6, -51.5, -65.4, -55); basin(52.7, 73, -64.4, -53.7)
for x, y in ((-66.5, -60.5), (67.6, -59.3)): g(x - 1.7, x + 1.7, y - 1.7, y + 1.7, 'ledge', 2.8)            # plinths of the horses
# sunken square: slopes, stairs, pool with the raised basin
R0, R1 = 40.2, 48.2
plan.B.append((CX - R1, CX + R1, CY - R1, CY + R1, F, 'funnel', lev(0), 'c'))
for s in ((-R1 - .3, -R1 + .3, -R1, R1), (R1 - .3, R1 + .3, -R1, R1), (-R1, R1, -R1 - .3, -R1 + .3), (-R1, R1, R1 - .3, R1 + .3)): g(*s, 'hedge', .5)
for x0, x1, a, up in ((-R1 - .3, -R0, 'x', 0), (R0, R1 + .3, 'x', 1)):
    z = (F, lev(0)) if up else (lev(0), F); f(x0, x1, -10.5, 10.5, z[0], 'stairs', z[1], a)
    for y0, y1 in ((9.4, 10.5), (2.6, 3.7), (-4.1, -3), (-10.5, -9.4)): f(x0, x1, y0, y1, z[0] + .25, 'ledge', z[1] + .25, a)
f(-10.5, 10.5, -R1 - .3, -R0, lev(-48), 'stairs', F)
for x0, x1 in ((-10.5, -9.4), (-4.1, -3), (2.6, 3.7), (9.4, 10.5)): f(x0, x1, -R1 - .3, -R0, lev(-48) + .25, 'ledge', F + .25)
f(-10.5, 10.5, R0, R1 + .3, F, 'slab', lev(48))
for x0 in (-10.5, 10): f(x0, x0 + .5, R0, R1 + .3, F + .25, 'ledge', lev(48) + .25)
f(-R0, R0, -R0, R0, F, 'pat'); f(-30.2, 30.2, -30.2, 30.2, F, 'stripe'); f(-29.9, 29.9, -29.9, 29.9, F, 'pat'); f(-29.65, 29.65, -29.65, 29.65, F, 'stripe'); f(-29.45, 29.45, -29.45, 29.45, F, 'pat'); f(-29.25, 29.25, -29.25, 29.25, F, 'stripe'); f(-29, 29, -29, 29, F, 'pat'); f(-23.4, 23.4, -23.4, 23.4, F + .68, 'coping'); f(-22.8, 22.8, -22.8, 22.8, F + .42, 'pool')
FOUNTAIN = (CX, CY, 15.1, F + .42, -4.95)                 # raised basin: middle, outer radius, water round it, rim
# ---- south of the garden: planted strip over the former road, tunnel --------------------------------------------------
def road(x, s):                                           # lines along the avenues: y at x for a line numbered s (fitted to the kerbs in the laser)
    u = (x + 6240) / 100; return s - 9.5 * u + .3 * u * u
TUNNEL = ((-6144.9, -6142.3, -181.7), (-6149.2, -6146.6, -224.9), -9.5, -7.3)      # north mouth (x, x, y), south mouth, floor, ceiling: it crosses square to the road, so 4.3 m to the west
PITS = []
def pit(x0, x1, y0, y1, zt, mouth, side):
    """Open stairs from the west down to the tunnel at the east end, with a stone parapet on three sides."""
    PITS.append((x0, x1, y0, y1, zt)); e = .3; plan.b(x0 - e, x1 + e, y0 - e, y1 + e, zt + 1.05, 'post'); plan.b(x0 - e, x0, y0, y1, zt, 'slab'); plan.b(x0, mouth[0], y0, y1, zt, 'stairs', TUNNEL[2], 'x'); plan.b(mouth[0], x1, y0, y1, TUNNEL[2], 'slab')
    a, c = (y0 - e, y0) if side < 0 else (y1, y1 + e); plan.b(mouth[0], mouth[1], a, c, TUNNEL[2], 'slab'); plan.D.append((mouth[0], mouth[1], a, c, TUNNEL[3], zt + 1.05, 'post'))
pit(-6149.9, -6142.3, -181.4, -177.4, -6.55, TUNNEL[0], -1); pit(-6154.2, -6146.6, -228.8, -225.2, -6.5, TUNNEL[1], 1)      # the Padrão's paving stands at -6.48 to -6.53 there
# ---- ground outside the blocks: what lies at (x, y) -------------------------------------------------------------------
NORTH = 31.; X0, X1 = -6462., -6012.; S_SOUTH = -214.5
OUTLINE = [(X0, NORTH), (X1, NORTH), *[(x, round(road(x, S_SOUTH), 2)) for x in (X1, -6050, -6100, -6150, -6200, -6260, -6320, -6380, -6420, X0)]]
OSM = json.loads((pathlib.Path(__file__).resolve().parent / 'data/osm.json').read_text())
def beside(L, d):
    """The line L moved d metres to its left."""
    L = np.array(L); t = np.gradient(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return L + np.stack([-t[:, 1], t[:, 0]], 1) * d
def trams():
    """Middle lines of the two tram tracks inside our border, a point every 3 m."""
    out = []
    for L in OSM['trams']:
        L = np.array(sorted(L)); xs = np.arange(X0, X1 + .1, 3.); ys = np.interp(xs, L[:, 0], L[:, 1]); ok = ys < NORTH - 1.4; cut = np.flatnonzero(np.diff(ok.astype(int))) + 1; out += [np.stack([a, b], 1) for a, b, k in zip(np.split(xs, cut), np.split(ys, cut), np.split(ok, cut)) if k[0] and len(a) > 1]
    return out
TRAMS = trams(); SETT = 1.75, -6204.      # half width of the cobbled bed of the tracks, east end of it (photo 9)
def isles():
    """Southern kerbs of the two islands in the northern avenue, up to a little beyond our border: outer and inner edge of the kerb.
    Curves of parts/jeronimos/ground.py (ISLES, in its turned frame), so that both halves meet; the west end is OpenStreetMap's."""
    A = math.radians(-.28); W = lambda u, v: (-6156.4 + u * math.cos(A) - v * math.sin(A), 87.3 + u * math.sin(A) + v * math.cos(A)); T = np.linspace(0, math.pi / 2, 7)
    end = lambda u, s, v0, r=6.: [W(u + s * r * (math.sin(t) - 1), v0 + r - r * math.cos(t)) for t in T]
    west = [(-6286.9, 32.2), (-6285.5, 31.1), (-6284.8, 30.6), (-6283.9, 30.2), (-6283.1, 29.9), (-6281.6, 29.6)]
    out = [np.array(west + end(-65.3, 1, -58.4)), np.array(end(-45.2, -1, -58.2)[::-1] + end(130.7, 1, -58.2))]
    return [(e, beside(e, .3)) for e in out]
ISLES = isles()
def lines():
    """Border lines between kinds of ground, for clean edges in the mesh: lists of points."""
    xs = [X0 + (X1 - X0) * i / 30 for i in range(31)]; L = [[(x, road(x, s)) for x in xs] for s in (-175.5, -175.2, -180.3, -180.0, -190.9, -191.2, -201.4, -201.7, -213.4, -213.7)]
    L += [[(-6199, -165.5), (-6174, -165.5)], [(-6174, -165.5), (-6174, -178)], [(-6143, -161), (-6143, -178)], [(-6143, -161), (-6034, -161)], [(-6034, -161), (-6034, -190)], [(-6199, -165.5), (-6199, -178)], [(x, road(x, -174.0)) for x in xs]]
    L += [[tuple(p) for p in c] for I in ISLES for c in I] + [[(X0, 16), (X1, 16)], [(X0, 16.3), (X1, 16.3)], [(-6453, 40), (-6453, -190)], [(-6453.3, 40), (-6453.3, -190)]] + [[(x, 28), (x, -190)] for x in (-6229.6, -6229.3, -6217.6, -6217.3, -6211.5, -6211.2, -6204.1, -6203.8, -6027.1, -6026.8)]
    for T in TRAMS:
        T = T[T[:, 0] <= SETT[1]]
        if len(T) > 1: L += [[tuple(p) for p in beside(T, d)] for d in (-SETT[0], SETT[0])]
    return L
def ground(x, y):
    """Kind of ground outside the blocks."""
    u = (x + 6240) / 100; s = y + 9.5 * u - .3 * u * u; kerb = lambda v, a: abs(v - a - .15) < .16
    if s < -213.4: return 'kerb' if s > -213.75 else 'street'
    if s < -201.7: return 'asphalt'
    if s < -201.4 or -191.2 < s < -190.9: return 'kerb'
    if s < -191.2: return 'ballast'
    own = -6203.8 < x < -6027.1      # in front of the garden the pavement is 5 m wider
    if s < (-180.3 if own else -175.5): return 'asphalt'
    if s < -180.0: return 'kerb'
    if own and y < -99: return 'park' if s > -174 and (-6199 < x < -6174 and y < -165.5 or -6143 < x < -6034 and y < -161) else 'street'      # two lawns with the open square of the tunnel between them (photo 636)
    if s < -175.2 and not -6229.3 < x < -6204.1: return 'kerb'
    if y > 28:
        for edge, inner in ISLES:
            if y > np.interp(x, *edge.T, left=99, right=99): return 'street' if y > np.interp(x, *inner.T, left=99, right=99) else 'kerb'
    if y > 16.3 and x < SETT[1] and min(float(np.hypot(*(T - (x, y)).T).min()) if T[0, 0] - 2 < x < T[-1, 0] + 2 else 9 for T in TRAMS) < SETT[0] + .35: return 'sett'
    if y > 16.3 and x > -6340: return 'asphalt'
    if y > 16 and x > -6340 and not -6217.3 < x < -6211.5: return 'kerb'
    if x < -6453.3: return 'asphalt'
    if x < -6453: return 'kerb'
    if x > -6026.8: return 'asphalt'
    if x > -6027.1: return 'kerb'
    if -6229.3 < x < -6217.6 or -6211.2 < x < -6204.1: return 'asphalt'
    if -6229.6 < x < -6229.3 or -6217.6 < x < -6217.3 or -6211.5 < x < -6211.2 or -6204.1 < x < -6203.8: return 'kerb'
    return 'street'
def bollards():
    """Low stone posts along the pavements of the CCB, about 2.2 m apart (photos 9, 10, 309): (x, y, height)."""
    import heights
    P = [(x, 17.) for x in frange(-6338, -6232, 2.2)] + [(-6230.2, y) for y in frange(-150, 14, 2.2) if not -76 < y < -60] + [(x, road(x, -174.4)) for x in frange(-6440, -6232, 2.2)] + [(x, road(x, -166.5)) for x in frange(-6264, -6236, 2.2)]
    return [(x, y, float(heights.level(x, y))) for x, y in P]
def masts():
    """Green masts of the tram wires on the CCB side of the avenue (photo 9): (x, y, height of the pavement)."""
    import heights
    return [(x, 15.4, float(heights.level(x, 15.4))) for x in (-6290., -6262., -6234., -6200., -6167., -6133., -6099., -6065., -6030.)]
def frange(a, b, d): return [a + d * i for i in range(int((b - a) / d) + 1)]
if __name__ == '__main__':
    import numpy as np; L = np.load(pathlib.Path(__file__).parent / 'cache/laser.npz'); i = (L['x'] > -6202) & (L['x'] < -6029); j = (L['y'] > -158) & (L['y'] < 14); X, Y = np.meshgrid(L['x'][i], L['y'][j]); z = np.full(X.shape, np.nan)
    for x0, x1, y0, y1, a, kind, c, ax in plan.B:
        q = (X >= x0) & (X < x1) & (Y >= y0) & (Y < y1)
        if not q.any(): continue
        t = np.clip((np.maximum(abs(X[q] - CX), abs(Y[q] - CY)) - R0) / (R1 - R0), 0, 1) if ax == 'c' else (X[q] - x0) / (x1 - x0) if ax == 'x' else (Y[q] - y0) / (y1 - y0); z[q] = a + (c - a) * t if kind in ('path', 'pat', 'street', 'slab', 'stairs', 'funnel', 'lawn') else np.nan
    e = (z - L['ground'][np.ix_(j, i)]).ravel(); e = e[np.isfinite(e)]; print(len(plan.B), 'blocks; ground against laser: median', round(float(np.median(e)), 2), 'typical', round(float(np.median(np.abs(e))), 2), 'worst 1 %', round(float(np.percentile(np.abs(e), 99)), 2)); assert np.median(np.abs(e)) < .12
