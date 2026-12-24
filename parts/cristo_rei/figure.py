# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The figure as distance fields (numpy, no Blender): shapes(h) -> [(name, corners, triangles)].
u = right as seen from the front (west), y = front (north), z = metres above the platform edge. Corners come out as x = -u, y, z.
Every number is read off photos 28 (straight from the front), 33, 35, 292 and 325, see NOTES.md."""
import numpy as np
from skimage.measure import marching_cubes

from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
def lerp(x, xs, ys, soft=.25):
    """A smooth line near the points, flat outside them; soft: how far corners are rounded, metres."""
    t = np.linspace(xs[0] - 1, xs[-1] + 1, 1200); y = gaussian_filter1d(PchipInterpolator(xs, ys)(np.clip(t, xs[0], xs[-1])), soft/(t[1] - t[0]), mode='nearest'); return np.interp(x, t, y).astype(np.float32)
def smooth(a, b, x): t = np.clip((x - a)/(b - a), 0, 1); return t*t*(3 - 2*t)
def join(a, b, k): h = np.maximum(k - abs(a - b), 0)/k; return np.minimum(a, b) - h*h*k/4
def cut(a, b, k): return -join(-a, b, k)                                                   # a without b
def ell(p, c, r):
    q = [(p[i] - c[i])/r[i] for i in range(3)]; k = np.sqrt(sum(v*v for v in q)) + 1e-6
    g = np.sqrt(sum((q[i]/r[i])**2 for i in range(3))) + 1e-6; return k*(k - 1)/g
def rod(p, a, b, ra, rb):
    d = [b[i] - a[i] for i in range(3)]; w = [p[i] - a[i] for i in range(3)]
    t = np.clip(sum(w[i]*d[i] for i in range(3))/sum(v*v for v in d), 0, 1); return np.sqrt(sum((w[i] - t*d[i])**2 for i in range(3))) - (ra + (rb - ra)*t)
def chain(p, pts, k=.12):
    f = None
    for (a, ra), (b, rb) in zip(pts, pts[1:]): g = rod(p, a, b, ra, rb); f = g if f is None else join(f, g, k)
    return f
def oval(a, b, ra, rb, n):
    """Distance to a superellipse in the plane (a, b)."""
    r = np.sqrt(a*a + b*b) + 1e-6; k = (abs(a/ra)**n + abs(b/rb)**n)**(1/n) + 1e-6; return r*(1 - 1/k)
def groove(a, b, pts, w):
    """1 on a line of points in the plane (a, b), 0 far from it."""
    d = np.full(np.broadcast(a, b).shape, 1e3, np.float32)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        t = np.clip(((a - x0)*(x1 - x0) + (b - y0)*(y1 - y0))/((x1 - x0)**2 + (y1 - y0)**2), 0, 1); d = np.minimum(d, np.hypot(a - x0 - t*(x1 - x0), b - y0 - t*(y1 - y0)))
    return np.exp(-(d/w)**2)

# fold valleys of the robe, all round: degrees from the front towards larger u, depth, width towards smaller and larger u
FOLDS = [(-172, .32, .42, .4), (-151, .36, .4, .42), (-131, .32, .4, .4), (-111, .36, .42, .4), (-91, .34, .4, .42), (-72, .38, .4, .42), (-53, .42, .38, .42), (-35, .4, .36, .4), (-17, .44, .38, .4), (1, .4, .36, .4), (19, .44, .38, .42), (38, .4, .38, .4), (57, .42, .4, .4), (76, .36, .42, .4), (96, .34, .4, .42), (116, .36, .4, .42), (137, .32, .42, .4), (160, .36, .4, .42)]
def robe(p):
    u, y, z = p; a = lerp(z, [0, 6.4, 11.8, 14.6, 15.9, 17, 18.5], [2.96, 2.9, 2.82, 2.74, 2.62, 2.42, 2.3]); b = a*lerp(z, [0, 13, 16.5], [.94, .93, .82])
    d = oval(u, y, a, b, 2.25); turn = np.arctan2(u/a, y/b); f = 0
    for at, deep, wl, wr in FOLDS:
        s = turn - np.radians(at) - .022*np.sin(z*.42 + at*.06); s = (s - 2*np.pi*np.round(s/(2*np.pi)))*2.6
        f = np.maximum(f, deep*np.exp(-np.sqrt(np.where(s < 0, s/wl, s/wr)**2*1.6 + .16) + .4))
    d = d + f*1.3*lerp(z, [0, 13, 16.6, 17.4], [1.1, 1, .55, .3])
    hem = 1.02 + .24*f/.3
    return np.maximum(d, hem - z)
def belt(p): u, y, z = p; return np.maximum(oval(u, y, 2.42, 2.08, 2.3), abs(z - 16.62) - .13) - .03

# sleeve folds in front, picture 28: (|u|, z) from outside above to inside below
BACK_CHEST = lambda z: lerp(z, [17.6, 18.6, 19.5, 20.5, 21.5, 22.4], [0, .14, .34, .66, 1.17, 1.4])
LEFT = [((-6, 21.4), (-4.9, 20.7), (-3.9, 19.7)), ((-7.1, 21.1), (-5.6, 20.1), (-4.2, 18.9)), ((-7.9, 20.7), (-6.7, 19.5), (-5.6, 18.2)), ((-8.1, 19.6), (-7.3, 18.5), (-6.8, 17.7))]
RIGHT = [((6.6, 21.4), (5.2, 20.4), (3.9, 19.1)), ((4.9, 21.8), (3.9, 20.8), (3.4, 19.2)), ((7.6, 20.9), (6.3, 19.4), (5.5, 18.1)), ((8.1, 19.6), (7.4, 18.3), (7, 17.7))]
DRAPE = [[(s*t, z0 + (z1 - z0)*(1 - ((t - 2)/7)**1.6)) for t in np.linspace(2, 9, 8)] for s in (1, -1) for z0, z1 in ((21.2, 20.2), (20.6, 18.9), (19.6, 17.9))]
def blouse(p):
    u, y, z = p; m = abs(u)
    top = lerp(m, [0, 1.5, 2.8, 3.9, 5, 5.5, 6.6, 7.7, 9.6], [22.5, 22.6, 22.55, 22.25, 21.85, 21.7, 21.5, 21.4, 21.35])
    low = np.where(m < 3.35, lerp(u, [-3.35, -2.9, -2.3, -1, .1, 1, 2.1, 2.7, 3.35], [17.43, 16.72, 16.55, 16.66, 16.78, 16.7, 16.45, 16.36, 17.43], .12), 17.43)
    deep = lerp(m, [0, 2, 3, 3.8, 5, 9.6], [2.72, 2.62, 2.1, 1.45, 1.12, 1.05]); lean = lerp(m, [0, 2.5, 4.5], [.12, .1, 0])*smooth(22, 18, z)
    y = y + BACK_CHEST(z)*smooth(4.4, 2.2, m)*smooth(-.5, .5, y)                                                # from the belly up the breast leans back and leaves the neck free: photos 276, 82, 292
    d = oval(y - lean, z - (top + low)/2, deep, (top - low)/2, lerp(m, [0, 2, 4], [3.1, 3, 2.9]))
    front = smooth(-.1, .4, y + .3); f = 0
    for g, w in zip(LEFT + RIGHT, (.42, .46, .42, .3)*2): f = np.maximum(f, .19*groove(u, z, g, w)*front)
    for g in DRAPE: f = np.maximum(f, .2*groove(u, z, g, .26)*(1 - front))
    for g in (((-3.3, 18.6), (-2, 17.9), (.1, 17.85)), ((3.4, 18.4), (1.8, 17.9), (.3, 18.2)), ((-3.6, 19.2), (-2.6, 18.5), (-1.2, 18.35))): f = np.maximum(f, .13*groove(u, z, g, .2)*front)
    r = 0                                                                                              # the cloth sags over the belt in long folds that cross, photos 28 and 22
    for g, w, k in ((((-3.2, 18.3), (-2, 17.45), (-.6, 17.3), (.4, 17.75)), .24, .2), (((3.3, 18.7), (2.2, 17.6), (.9, 17.2), (-.5, 17.05)), .28, .26), (((3.4, 17.9), (2.6, 17.05), (1.4, 16.85)), .2, .16)): r = np.maximum(r, k*groove(u, z, g, w)*front)
    d = np.maximum(d + f - r, m - 9.3)
    for x, zz in ((-2.7, 17.3), (2.85, 17.22)): d = join(d, ell(p, (x, .35, zz), (.6, 1.5, .36)), .4)      # the cloth hangs over the belt at the hips
    # the V of the collar
    d = d + .2*smooth(1.25, 1.05, abs(u) + (22.6 - z)*1.1)*smooth(.5, 1.1, y)
    return d
def heart(p):
    """The heart in its rays, raised out of the breast."""
    u, y, z = p; w = np.linspace(.2, 3.4, 161, dtype=np.float32); front = blouse(np.meshgrid(u.ravel(), w, z.ravel(), indexing='ij', sparse=True)); k = np.maximum(np.argmax(front > 0, 1), 1)[:, None]; f1, f0 = np.take_along_axis(front, k, 1), np.take_along_axis(front, k - 1, 1); skin = w[k] - (w[1] - w[0])*np.clip(f1/(f1 - f0 + 1e-9), 0, 1)
    du, dz = u - HEART[0], z - HEART[1]; skin = skin + PLATE(z)
    x, v = abs(du)/1.0, (dz + .17)/.82; q = x*x + (v - .5*np.sqrt(np.minimum(x, 1.2)))**2; dome = .34*np.sqrt(np.maximum(1 - q, 0))
    for s in (.09, -.09): dome = dome + .06*np.exp(-((dz - .12 + .16*x*x - s*np.sin(du*8.2))/.045)**2)*(q < .93)                        # the crown of thorns, two twigs
    for x0, z0, z1 in ((-.52, -.12, -.33), (-.4, -.22, -.62), (-.24, -.26, -.68)): dome = dome + .07*np.exp(-((du - x0)/.055)**4)*smooth(z1 - .03, z1 + .03, dz)*smooth(z0 + .03, z0 - .03, dz)     # drops
    dome = np.where(q < 1, dome + .06, 0); neck = np.where((abs(du) < .22 - .1*(dz - .6)) & (dz > .4) & (dz < .92), .22, 0)
    c = np.hypot(du/.6, (dz - 1.14)/.36); crown = np.where(c < 1, .44*np.sqrt(np.maximum(1 - c*c, 0)) + .1*np.cos(np.arcsin(np.clip(du/.61, -1, 1))*9), 0)
    up = np.maximum.reduce([dome, neck, crown]); up = np.where(up > .02, up, -.6); return np.maximum(y - skin - up, skin - PLATE(z) - .1 - y)*.5
PLATE = lambda z: .1 + .3*smooth(20, 22.4, z)      # the rays are one flat plate, its upper edge stands off the breast: photo 22
HEART = .02, 20.02; FANS = [(27, 61, 5, 2.2, 1.95), (77, 112, 5, 2.62, 2.4), (122, 151, 4, 2.42, 2.2), (165, 195, 5, 2.42, 2.25), (208, 239, 5, 2.42, 2.15), (249, 284, 5, 2.55, 2.35), (299, 333, 5, 2.25, 2.0)]     # from, to in degrees clockwise from the top, bars, longest, shortest: photo 28
def bars():
    """The rays round the heart and the flames on its crown: straight bars that lie on the breast, each side with its own corners."""
    w = np.linspace(.2, 3.4, 641, dtype=np.float32)
    def skin(u, z): return np.array([w[np.argmax(blouse((np.float32(a), w, np.float32(b))) > 0)] for a, b in zip(u, z)])
    V, T, rng = [], [], np.random.default_rng(3)
    def bar(a, r0, r1, half0, half1, high, at=(0, 0)):
        d = np.array([np.sin(a), np.cos(a)]); e = np.array([d[1], -d[0]]); R = np.linspace(r0, r1, 6); h = np.linspace(half0, half1, 6); m = np.array(HEART) + at + R[:, None]*d; y = skin(*m.T)
        off = PLATE(m[:, 1]); ring = [(-1, None), (-.9, high*.8), (-.45, high), (.45, high), (.9, high*.8), (1, None)]; P = [np.column_stack([m[:, 0] + e[0]*k*h, y - .06 if o is None else y + off + o, m[:, 1] + e[1]*k*h]) for k, o in ring]
        for A, B in zip(P, P[1:]):
            n = len(V) and sum(map(len, V)); V.append(np.vstack([A, B])); T.extend([(n + i, n + i + 1, n + 7 + i) for i in range(5)] + [(n + i, n + 7 + i, n + 6 + i) for i in range(5)])
        for i, turn in ((0, 1), (5, -1)): n = sum(map(len, V)); V.append(np.array([q[i] for q in P])); T.extend([(n, n + j, n + j + 1)[::turn] for j in range(1, 5)])
    for a0, a1, n, far, near in FANS:
        for i, a in enumerate(np.linspace(a0, a1, n)): pitch = np.radians((a1 - a0)/(n - 1)); end = far - (far - near)*abs(2*i/(n - 1) - 1)**1.5 - .06*(i % 2) + rng.uniform(-.03, .03); bar(np.radians(a), 1.08, end, 1.08*pitch*.36, end*pitch*.39, .3)
    for i in range(7): x = (i - 3)*.16; bar(x*.5, 0, .7 - .18*(i % 2) - .3*abs(x), .08, .04, .38, (x, 1.45 - .4*x*x))
    v = np.vstack(V); t = np.array(T)[:, ::-1]; v[:, 0] *= -1; f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); print('bars', len(t)); return v, t
def cuff(p):
    u, y, z = p; m = abs(u); t = (z - 17)/4.5; ins, out = 7.6 + 1.28*t, 9.1 + .9*t
    d = oval(y, z - 19.27, 1.28, 2.32, 3.4); slab = np.maximum(ins - m, m - out)*.96
    d = join(np.maximum(d, slab), 9, .01); hole = np.maximum(oval(y, z - 19.27, 1.0, 2.02, 3), out - .75 - m)
    return cut(d, hole, .06) - .02
def hand(p):
    u, y, z = p; p = (abs(u), y, z)
    d = ell(p, (10.75, .05, 20.52), (.95, .4, .74)); d = join(d, rod(p, (9.3, 0, 20.55), (10.4, 0, 20.55), .62, .6), .4)
    for z0, z1, long in ((20.98, 20.8, 2.75), (20.72, 20.56, 2.97), (20.45, 20.33, 2.93), (20.2, 20.12, 2.66)):
        d = join(d, chain(p, [((11.2, .12, z0), .22), ((11.95, .3, (z0 + z1)/2), .19), ((9.99 + long - .1, .78, z1), .13)], .05), .06)
    return join(d, chain(p, [((10.3, .25, 20.95), .32), ((11, .55, 21.18), .23), ((11.75, .8, 21.25), .16)], .1), .16)
def head(p, locks=5, beard=True, lid=24.98):
    """locks: strands to the shoulders, 0 = hair to the neck; lid: lower edge of the upper eyelid (saints.py uses it too)."""
    u, y, z = p; m = abs(u); q = (m, y, z); Y = .62                                      # Y: middle of the head, it bends forward over the breast
    f = ell(q, (0, Y + .1, 25.2), (1.1, 1.45, 1.75)); f = join(f, rod(q, (0, Y + .42, 24.5), (0, Y + .84, 23.5), .9, .62), .4)                     # skull, jaw
    f = join(f, rod(q, (0, .0, 21.9), (0, Y - .1, 24), 1.05, .92), .3)                                                                    # neck
    f = join(f, ell(q, (.58, Y + 1.05, 24.66), (.36, .36, .34)), .4)                                                                      # cheek bones
    f = join(f, chain(q, [((.1, Y + 1.58, 25.17), .14), ((.5, Y + 1.55, 25.23), .16), ((.96, Y + 1.02, 25.17), .07)], .1), .16)                                                       # brow
    f = cut(f, ell(q, (.5, Y + 1.64, 25.02), (.46, .4, .25)), .12); f = join(f, ell(q, (.5, Y + 1.08, 24.99), (.36, .3, .23)), .04)      # hollows, eyeballs
    f = join(f, np.maximum(ell(q, (.5, Y + 1.09, 24.99), (.41, .36, .28)), lid - .1*(m - .5)**2 - z), .02)      # upper lid, nearly closed: they look down
    f = cut(f, rod(q, (.075, Y + 1.8, 25.2), (.1, Y + 1.72, 25.5), .03, .015), .06)      # frown
    f = join(f, chain(q, [((.2, Y + 1.38, 24.95), .035), ((.42, Y + 1.37, 24.82), .04), ((.62, Y + 1.3, 24.82), .04), ((.82, Y + 1.15, 24.92), .035)], .03), .03)
    f = join(f, chain(q, [((0, Y + 1.52, 25.4), .16), ((0, Y + 1.78, 24.75), .17), ((0, Y + 1.86, 24.36), .19)], .1), .12); f = join(f, ell(q, (.18, Y + 1.62, 24.33), (.12, .2, .11)), .08)    # nose
    f = cut(f, rod(q, (.3, Y + 1.7, 24.3), (.62, Y + 1.38, 23.95), .08, .06), .16); f = cut(f, ell(q, (1.0, Y + 1.2, 24.05), (.3, .4, .42)), .3)                                                        # fold beside the mouth, hollow cheeks
    if beard: f = join(f, rod(q, (.05, Y + 1.5, 24.1), (.46, Y + 1.24, 23.88), .11, .06), .12)                                                      # moustache
    f = join(f, rod(q, (0, Y + 1.52, 23.86), (.28, Y + 1.41, 23.8), .1, .05), .06); f = cut(f, rod(q, (0, Y + 1.7, 23.97), (.42, Y + 1.44, 23.82), .045, .035), .05)
    for a, b, r in () if not beard else (((.15, Y + 1.3, 23.42), (.2, Y + 1.28, 23.0), .2), ((.42, Y + 1.12, 23.42), (.43, Y + 1.12, 23.03), .19), ((.66, Y + .84, 23.7), (.6, Y + .88, 23.28), .15)):   # short parted beard, three curls a side
        l = rod(q, a, b, r, r*.62); f = join(f, l + .03*np.sin(np.arctan2(m - a[0], y - a[1])*3 + z*9), .1)
    a = np.arctan2(m, y - Y); s = .035*np.sin(z*11 + a*7 + 1.5*np.sin(a*5 + z*2))*smooth(.1, .5, m)                                         # combed from the parting to the sides
    h = ell(q, (0, Y - .25, 25.62), (1.46, 1.72, 1.7)) + s; h = cut(h, ell(q, (0, Y + 1.9, 24.35), (1.08, 1.45, 1.86)), .1)
    h = join(h, chain(q, [((.06, Y + 1.3, 26.42), .17), ((.5, Y + 1.22, 26.2), .2), ((.95, Y + .86, 25.72), .21), ((1.2, Y + .5, 25), .22)], .2) + s, .22); h = h + .12*np.exp(-(m/.07)**2)*smooth(25.8, 26.3, z)      # the wave over the forehead, parting
    for i, (x, yy, r) in enumerate(((1.16, .62, .34), (1.24, .2, .38), (1.18, -.3, .42), (.9, -.8, .5), (.35, -1.05, .5))[:locks]):                   # locks to the shoulders
        flare = (.72, .84, .66, .35, .12)[i]; back = (.1, -.05, -.25, -.35, -.35)[i]
        l = chain(q, [((x*.6, Y + yy*.8 - .15, 26.4), r*.6), ((x*.93, Y + yy - .1, 25.4), r*.78), ((x*1.05, Y + yy - .1, 24.3), r*.88), ((x + flare*.5, Y + yy + back - .15, 23.45), r*1.05), ((x + flare, Y + yy + back - .1, 22.78), r*1.02), ((x + flare*.72, Y + yy + back, 22.45), r*.55)], .3)
        g = np.arctan2(m - x - flare*smooth(24.6, 22.8, z), y - Y - yy - back); h = join(h, l + .06*np.sin(g*4 + z*1.6 + i), .1)
    return np.minimum(join(f, h, .03), h)

def bowed(p):
    """The head bends 12 degrees over the breast and looks down to the river, photos 276, 82 and 320; the hair on the shoulders stays."""
    u, y, z = p; a = np.radians(12)*smooth(22.2, 23.9, z); y, z = y - .45, z - 23.05; return head((u, y*np.cos(a) - z*np.sin(a) + .7, y*np.sin(a) + z*np.cos(a) + 22.95))
PARTS = dict(robe=(robe, (-3.3, -3.1, .7), (3.3, 3.1, 17.9), 1), belt=(belt, (-2.9, -2.6, 16.6), (2.9, 2.6, 17.5), 1), blouse=(blouse, (-9.6, -3, 16.2), (9.6, 3.6, 23), 1), heart=(heart, (-2.5, .2, 17.7), (2.5, 3.6, 22.5), .4), cuffs=(cuff, (-10.4, -1.7, 16.6), (10.4, 1.7, 21.9), 1),
             hands=(hand, (-13.2, -.9, 19.4), (13.2, 1.2, 21.7), .6), head=(bowed, (-2.9, -2.1, 21.3), (2.9, 3.9, 27.9), .6))
def shapes(h, names=PARTS):
    out = []
    for name in names:
        fn, lo, hi, fine = PARTS[name]; k = h*fine; ax = [np.arange(lo[i], hi[i] + k, k, dtype=np.float32) for i in range(3)]
        d = fn(np.meshgrid(*ax, indexing='ij', sparse=True)); d = np.broadcast_to(d, [len(a) for a in ax]).astype(np.float32)
        d = np.pad(d, 1, constant_values=1.); v, t, _, _ = marching_cubes(d, 0., spacing=(k,)*3); v = v + np.array(lo) - k; v[:, 0] *= -1
        if vol(v, t) < 0: t = t[:, ::-1]
        out.append((name, v, t))
    return out
def vol(v, t): a, b, c = (v[t[:, i]] for i in range(3)); return float((np.cross(a, b)*c).sum()/6)

def hollow(v, t):
    """How much of the sky each corner sees, 0 to 1, from the distance to the whole figure along its normal: dark folds, dark under the sleeves."""
    n = np.zeros_like(v); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(n, t[:, i], f) for i in range(3)]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; shade = np.ones(len(v))
    for step, part in ((.12, .3), (.3, .35), (.7, .35), (1.6, .3)):
        q = v + n*step; q = (-q[:, 0], q[:, 1], q[:, 2]); d = np.minimum.reduce([np.maximum.reduce([fn(q)] + [m for i in range(3) for m in (lo[i] - q[i], q[i] - hi[i])]) for fn, lo, hi in (PARTS[k][:3] for k in ('robe', 'belt', 'blouse', 'cuffs', 'head'))]); shade *= 1 - part*np.clip(1.6*(1 - d/step) - .2, 0, 1)
    return shade.astype(np.float32)

if __name__ == '__main__':
    """uv run -q --with numpy --with scipy --with scikit-image --with fast-simplification python parts/cristo_rei/figure.py      writes cache/figure.npz for build.py"""
    import pathlib
    from concurrent.futures import ProcessPoolExecutor
    from fast_simplification import simplify
    WANT = dict(robe=22000, belt=1500, blouse=28000, heart=12000, cuffs=7000, hands=12000, head=36000); out = {}
    with ProcessPoolExecutor(3) as ex: made = list(ex.map(shapes, [.05]*len(PARTS), [[n] for n in PARTS]))
    for ((name, v, t),) in made:
        assert vol(v, t) > 0; n = len(t); v, t = simplify(v.astype(np.float32), t.astype(np.int32), target_count=WANT[name], agg=5 if name == 'cuffs' else 3); out[name + '_v'], out[name + '_t'], out[name + '_a'] = v, t, hollow(v, t); print(name, n, '->', len(t), 'light', np.percentile(out[name + '_a'], (5, 50, 95)).round(2))
    v, t = bars(); out.update(bars_v=v, bars_t=t, bars_a=hollow(v, t))
    p = pathlib.Path(__file__).resolve().parent/'cache'; p.mkdir(exist_ok=True); np.savez(p/'figure.npz', **out)
