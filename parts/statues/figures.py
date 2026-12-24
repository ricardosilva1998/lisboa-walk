# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The figures: a posed and reshaped base body (body.py) fused in a signed-distance field with sculpted tails, hair, leaves and
attributes (sdf.py). Each function takes the voxel size in metres (and a crop box for close-ups) and returns a Sculpt.
Everything is modelled life size in the figure's own space - facing -Y, +X its left, Z up, origin on the middle of its base - and scaled when meshed."""
import importlib, math, pathlib, sys
import numpy as np
from sdf import Field, ell, tube, frame, unit, smooth, V
import body as body_
from body import body, rot
import tail
FROZEN = str(pathlib.Path(__file__).resolve().parent / 'cache' / 'skin%d.npz')      # the posed skin of a pool figure, left by every run in Blender for quick.py

# Figures in a file of their own, so several people can sculpt at once. Such a file has <name>(h, crop=None, bare=False, like=None) -> Sculpt, test() that writes its own
# test_<file>/part.blend, and if wanted SIZE = {name: (voxel in metres, triangles, texture px)} and patina(...) with the arguments of tex.patina.
ELSEWHERE = dict(child='child', child_b='child', river_god='seated', nymph='seated', mon_justice='women', mon_fortitude='women', mon_prudence='women', mon_temperance='women', north_tympanum='theatre', north_apex='theatre', north_left='theatre', north_right='theatre')
def module(name): return importlib.import_module(ELSEWHERE[name]) if name in ELSEWHERE else sys.modules[__name__]

class Sculpt:
    def __init__(s, lo, hi, h, scale, crop=None):
        if crop is not None: c, r = np.asarray(crop[:3], float) / scale, crop[3] / scale / 2; lo, hi = np.maximum(lo, c - r), np.minimum(hi, c + r)     # crop = x, y, z, size in final metres
        s.scale = scale; s.f = Field(lo, hi, h / scale); s.marks = {}; s.views = {}; s.extra = []; s.hole = None; s.ball = None if crop is None else (c, r)
    def e(s, c, r, R=None, k=.015, **kw): s.f.add(ell(c, r, R), k, **kw)
    def t(s, p, w, t=None, nrm=None, k=.015, n=6, **kw): s.f.add(tube(p, w, t, nrm, n, info=kw.get('disp') is not None), k, **kw)
    def solid(s, meshes, k=.01):
        for v, f in meshes: s.f.solid(v, f, k)
    def view(s, name, c, size, az): s.views[name] = (*(np.asarray(c) * s.scale), size * s.scale, az)
    def mesh(s):
        d0 = s.f.d
        if s.ball or s.hole:      # a ball alone (close-up, fine head), or the figure with that ball left out. Over a band of 4 cm inside the ball both are there, and each sinks 1.2 mm towards its own edge, so no cut line shows
            X = s.f.box(s.f.lo, s.f.lo + s.f.h * (s.f.n - 1), 0)[1]; c, r = s.ball or s.hole; dist = np.sqrt(sum((x - np.float32(k)) ** 2 for x, k in zip(X, c))); t = smooth(r - .04, r, dist).astype(np.float32)
            s.f.d = np.maximum(d0 + np.float32(.0012) * t, dist - np.float32(r)) if s.ball else np.maximum(d0 + np.float32(.0012) * (1 - t) * (dist < r), np.float32(r - .04) - dist)
        v, q = s.f.mesh(); s.f.d = d0; return v * s.scale, q
    def parts(s, low=False):
        """The field's mesh and the explicit meshes that cross it (fish body, leaves, shell, locks); low: the fish body without its scales. A close-up ball has only the field."""
        return [s.mesh()] + ([] if s.ball else [(v * s.scale, q) for v, q in s.extra + [s.plain if low else s.fish]])

THIN = (.10, .75, .74, .34, .04)      # taper of a loose lock (tail.rope)
def strands(n, twist=0., amp=.003): return lambda X, Y, Z, U: amp * np.sin(U[1] * n + U[0] * twist)

def fin(p, up, fw, side, size, lobes, seed=0):
    """Tail fin on the end p of the neck (048, 177 enlarged): separate deep lobes like spoons that grow out of one root, each cupped with a rounded, wavy end that curls over, no two alike.
    up: the way the neck ends; fw: across it, in the plane of the fan; side: the way the lobes are cupped. lobes: (angle from up towards fw in degrees, length and half width as shares of size, how far the end curls
    towards side). Returns the lobes' meshes and the middle of the fan."""
    up = unit(up); fw = unit(fw - up * (fw @ up)); sd = unit(side - up * (side @ up) - fw * (side @ fw)); g = np.random.default_rng(900 + int(seed)); out = []; s = np.linspace(0, 1, 34)[:, None]; t = np.linspace(-1, 1, 25)[None]
    for j, (ang, l, w, curl) in enumerate(lobes):
        a = math.radians(ang); d = math.cos(a) * up + math.sin(a) * fw; ac = -math.sin(a) * up + math.cos(a) * fw; L_ = l * size; W_ = w * size; ph = g.uniform(0, 6.3, 3)
        wd = W_ * (.74 + .26 * smooth(.1, .62, s)) * (1 + .07 * np.sin(9 * s + ph[0] + np.sign(t))); rnd = np.sqrt(np.clip(1 - np.clip((s - .72) / .28, 0, 1) ** 2, .003, 1))      # three quarters as wide at the root, so neighbours lie over each other in their lower half; a round end
        lon = L_ * s * (1 + .05 * np.cos(3 * np.pi * t + ph[1]) * s ** 3) - L_ * .22 * abs(curl) * s ** 4; hgt = L_ * curl * s ** 2.4 + W_ * .55 * t ** 2 * smooth(.1, .6, s) * np.sign(curl) + .0035 * np.cos(3.5 * np.pi * t + ph[2]) * smooth(.1, .5, s) * (1 - .5 * s)      # curls over at the end, cupped across, three or four ribs
        q = p - up * .012 + lon[..., None] * d + (wd * t)[..., None] * ac + ((.004 * (j % 2) + hgt))[..., None] * sd
        n = np.cross(np.gradient(q, axis=0), np.gradient(q, axis=1)); n = tail.unit3(n * np.sign(n @ sd)[..., None] + 1e-7 * sd); q = q + (wd * t * (rnd - 1))[..., None] * ac; th = .0075 * (1 - s) + .0066      # half the thickness, square to the sheet: measured along the fan's axis a steep curled end was 3 mm thin and the remesh tore holes in it
        out.append(tail.closed(np.concatenate([q + th[..., None] * n, (q - th[..., None] * n)[:, ::-1]], 1)))
    return out, p + up * size * .55

def fan(p, up, fw, side, size, lobes, cup=.10, ribs=3.5, seed=0):
    """Tail fin as one upright fan in one plane (177, 048): scalloped lobes side by side, joined in their lower half, with ribs that run up from the tail. up: the way the neck ends; fw: across it, in the plane;
    side: where the hollow faces. lobes: (angle from up towards fw in degrees, length as a share of size, how far its end leans towards side) from one edge to the other. Returns [mesh] and the middle of the fan."""
    up = unit(up); fw = unit(fw - up * (fw @ up)); sd = unit(side - up * (side @ up) - fw * (side @ fw)); g = np.random.default_rng(900 + int(seed)); an, ln, cu = np.array(lobes, float).T; n = len(an); mid = (an[1:] + an[:-1]) / 2
    ed = np.concatenate([[2 * an[0] - mid[0]], mid, [2 * an[-1] - mid[-1]]]); T = np.linspace(0, n, 80 * n + 1); j = np.minimum(T.astype(int), n - 1); f = 2 * (T - j) - 1; th = np.radians(np.interp(T, np.arange(n + 1), ed)); s = np.linspace(0, 1, 220)[:, None]      # f: -1 to 1 across each lobe
    L_ = np.interp(T, np.arange(n) + .5, ln); cl = np.interp(T, np.arange(n) + .5, cu); R = size * L_ * (1 - .40 * np.abs(f) ** 6 + .020 * np.sin(5 * f + g.uniform(0, 6.3, n)[j])); r_ = .012 + (R[None] - .012) * s; u = r_ / (size * L_)[None]; open_ = smooth(.15, 1., u)      # u: the height depends on the distance from the root, not on the share of a lobe's own length, or the borders between lobes stood out as flaps
    h = size * (cup * 2.2 * u ** 2 * (cl / .3)[None] - .09 * open_ * (1 - f[None] ** 2) + .12 * smooth(.6, 1., u) ** 1.5 * (cl / .3)[None]) + np.minimum(.0045, .11 * r_ * math.radians(ed[-1] - ed[0]) / n / ribs * 2) * np.cos(np.pi * ribs * f)[None] * smooth(.08, .3, s)      # each lobe a shallow spoon whose end rolls towards side
    q = p - up * .012 + r_[..., None] * (np.cos(th)[None, :, None] * up + np.sin(th)[None, :, None] * fw) + h[..., None] * sd; t = (.0135 - .0045 * s)[..., None]      # half the thickness, laid along sd: along the normals the two sides folded over each other between the ribs
    return [tail.closed(np.concatenate([q + t * sd, (q - t * sd)[::-1]], 0).swapaxes(0, 1))], p + up * size * .55

def combed(c, R, amp=.006, n=14, wave=1.8):
    """Waves carved into a hair mass centred at c and swept straight back: broad strands from the hairline over the top to the nape, side by side from ear to ear,
    swinging from side to side on the way, with finer strands in them (columns of R: the head's left, back, up)."""
    def d(X, Y, Z, _):
        xi, ph = _combed(X, Y, Z, c, R); xi = xi + .09 * wave * np.sin(3.2 * ph + 2 * xi); return amp * smooth(1.42, 1.05, np.abs(xi)) * (np.sin(n * xi) + .3 * np.sin(3 * n * xi + 1.) + .35 * np.sin(4.5 * ph + 5 * xi))      # fading out towards the ears, where the strands meet
    return d
def cap(c, R, amp=.0045, n=20, wave=.16, fine=0):
    """Hair round c drawn back and gathered at the nape (231, 048): thick waves that start at forehead and temples, swing from side to side on their way over the skull and
    meet at the nape, unequal in width, with a finer strand in each and dark grooves between them (columns of R: the head's left, back, up). fine: that many narrow strands
    of uneven width and depth instead (grooves of 0.5 to 1 cm), over a few slow swells (048: smooth and finely grooved; equal thick strands read as a wound turban)."""
    k = unit(R[:, 1] * .90 - R[:, 2] * .44); e1 = R[:, 0]; e2 = -np.cross(k, e1); c = np.asarray(c, np.float32)      # k: from the middle of the head to the nape; the point opposite, where the waves would meet again, lies in the forehead, which has no hair
    def d(X, Y, Z, _):
        dot = lambda v: (X - c[0]) * np.float32(v[0]) + (Y - c[1]) * np.float32(v[1]) + (Z - c[2]) * np.float32(v[2]); u, w, t = dot(e1), dot(e2), dot(k); az = np.arctan2(u, w); po = np.arctan2(np.sqrt(u * u + w * w), t)
        a2 = az + wave * np.sin(2.6 * po + 2 * az) + .05 * np.sin(7 * po + 3 * az); g = np.sin(n * a2) + .45 * np.sin(round(.6 * n) * a2 + 2.) + .22 * np.sin(3 * n * a2 + 1.)
        if fine: a3 = a2 + .05 * np.sin(3 * po + 5 * az + 1.) + .035 * np.sin(11 * a2 + 2.); g = 1.1 * np.sin(5 * a3 + 1.) + .5 * np.sin(9 * a3 + 2.2 * po) + (.55 + .45 * np.sin(7 * a3 + 1.7 * po)) * np.sin(fine * a3) + .3 * np.sin(round(1.7 * fine) * a3 + 1.)
        return amp * (1 + .6 * np.sin(az) ** 2) * smooth(.22, .65, po) * smooth(2.95, 2.45, po) * (np.abs(g) ** .7 * np.sign(g) - .25) + .003 * np.sin(4 * az + 2.2 * po + 1.)      # crests broad and round, grooves narrow, deeper at the temples
    return d
def _combed(X, Y, Z, c, R):
    q = [(X - np.float32(c[0])) * np.float32(R[0, i]) + (Y - np.float32(c[1])) * np.float32(R[1, i]) + (Z - np.float32(c[2])) * np.float32(R[2, i]) for i in range(3)]
    return np.arctan2(q[0], np.sqrt(q[1] ** 2 + q[2] ** 2) + 1e-6), np.arctan2(q[2], -q[1])      # angle to the side, angle from the front over the top to the back

def eyes(b, B, up=0., wide=1., k=.0015, lid=1., pupil=1.):
    """Open eyes that read from a distance (the head is meshed at 2 mm): the ball brought forward, a clear overhanging upper lid edge with a crease above it, a lighter lower lid and a shallow pupil hollow. up raises the upper lid, wide is the width of the opening (1: 33 mm), lid thickens the upper lid and deepens the crease over it (a lid that throws a shadow at 3 m: 1.35)."""
    for e in B.eyec:
        n = -np.sign(e[0]) * wide; P = lambda pts: [B.to('head', e + V(n * q[0], q[1], q[2])) for q in pts]; b.e(B.to('head', e + V(0, -.0034, -.0003)), .0124 * B.big, None, .002)      # n: towards the nose
        b.t(P([(.015, -.0105, .0072 + up), (0, -.0135, .0130 + up), (-.016, -.007, .0080 + up)]), .0019 * lid, k=.004, n=4, sub=True)
        b.t(P([(.0165, -.0095, -.0012), (.006, -.0142, .0060 + up), (-.005, -.0142, .0064 + up), (-.0165, -.0050, .0010)]), .0026 * lid, .0017 * lid, nrm=B.rot_of('head') @ V(0, -1, .25), k=k, n=5)
        b.t(P([(.0165, -.0095, -.0012), (0, -.0122, -.0070), (-.0165, -.0045, .0010)]), .0015, k=k, n=4)
        b.e(B.to('head', e + V(0, -.0034 - .0124, .0016)), (.0040 * B.big, .0030 * pupil, .0040 * B.big), B.rot_of('head'), .001, sub=True)      # the pupil: a hollow deep enough to hold a shadow at 3 m

def rough(seed, size=.03, amp=.004):
    """Displacement for Sculpt.e and Sculpt.t: lumpy noise about `size` metres across, amp high, without a grain direction."""
    r = np.random.default_rng(int(seed)); K = [(r.normal(size=3) * 4.4 / size, r.normal(size=3) * 4.4 / size, r.uniform(0, 6.3, 2)) for _ in range(5)]
    return lambda X, Y, Z, _: (amp / 2.2 * sum(np.sin(X * a[0] + Y * a[1] + Z * a[2] + p[0]) * np.sin(X * b[0] + Y * b[1] + Z * b[2] + p[1]) for a, b, p in K)).astype(np.float32)

def lips(b, B, full=1., brow=1., line=1., arch=0.):
    """Lips and brows that read at 3 m (231): fuller lips with a clear dark line between them, and a brow ridge over each eye. arch (metres) raises the brow, most at its inner end and middle: a calm face. brow thickens the ridge and hollows the skin under it, so that its edge throws a shadow; line widens the line between the lips. Every piece starts and ends under the skin."""
    P = lambda pts, off: b.f.hug(np.array([B.to('head', B.lips + V(*q)) for q in pts]), np.array(off))
    b.t(P([(-.020, 0, .0046), (-.008, 0, .0070), (0, 0, .0060), (.008, 0, .0070), (.020, 0, .0046)], [-.007, 0, 0, 0, -.007]), [.0015, .0036 * full, .0034 * full, .0036 * full, .0015], k=.005, n=5)
    b.t(P([(-.016, 0, -.0060), (0, 0, -.0080), (.016, 0, -.0060)], [-.007, 0, -.007]), [.0015, .0046 * full, .0015], k=.006, n=5)
    b.t(P([(-.022, 0, .0016 + arch * .3), (-.011, 0, -.0002), (0, 0, .0002), (.011, 0, -.0002), (.022, 0, .0016 + arch * .3)], [.004, .0005, .0005, .0005, .004]), [.0006 * line, .0012 * line, .0012 * line, .0012 * line, .0006 * line], k=.0025, n=5, sub=True)
    for e in B.eyec:
        n = -np.sign(e[0]); b.t(b.f.hug(np.array([B.to('head', e + V(n * q[0], q[1], q[2])) for q in ((.019, -.012, .020 + arch), (.004, -.016, .0245 + arch * .9), (-.014, -.013, .0235 + arch * .5), (-.027, -.004, .0165))]), np.array([-.003, 0, 0, -.003])), [.0025 * brow, .0034 * brow, .0034 * brow, .0025 * brow], k=.008, n=5)
        if brow > 1: b.t(b.f.hug(np.array([B.to('head', e + V(n * q[0], q[1], q[2])) for q in ((.017, -.012, .0135), (.002, -.015, .0165), (-.016, -.011, .0150))]), np.array([.003, .0005, .003])), .0022 * brow, k=.004, n=4, sub=True)      # the hollow between brow and lid

def rock(pl, zb, rng, hgt=.016):
    """Low rough rock covering a square plate of half size pl whose top is at zb."""
    K = [(rng.normal(size=2) * rng.uniform(5, 22), rng.uniform(0, 6.3)) for _ in range(8)]
    def fn(X, Y, Z):
        r = sum(np.abs(np.sin(X * np.float32(k[0]) + Y * np.float32(k[1]) + np.float32(p))) for k, p in K) / len(K); edge = np.maximum(abs(X), abs(Y)) - (pl - .012)
        return np.maximum(np.maximum((Z - zb - hgt * (.15 + 1.5 * r ** 2) * np.clip(-edge / .05, 0, 1) ** .5) * .6, edge), zb - .02 - Z)
    return (-pl, -pl, zb - .02), (pl, pl, zb + hgt * 1.7), fn

def conch(tip, a, out, S, R, bend, cup, wing, dip, seed, ribs_to, twist=.9, wall=.014, depth=.125, nv=168, starts=1, knobs=1., soft=.42):
    """A big sea snail held as a horn (231, 177, 048), one closed mesh: the ringed spire, a shoulder with blunt knobs, then an open cup `cup` metres long with ribs of uneven width and height that wind on
    round it, steps of growth across them, and a thick lip rolled outwards in uneven lobes, on the side `out` drawn up into a wing of `wing` metres and in front `dip` metres lower, so that the deep hollow shows. starts: ribs that wind side by side on the spire (3: twisted like a rope); knobs: height of the shoulder's knobs; soft: how round the lip's lobes are. S, R: distances from the tip along a and the radius there."""
    g = np.random.default_rng(seed); a = unit(a); e1 = unit(np.asarray(out, float) - a * (out @ a)); e2 = np.cross(a, e1); L = S[-1]; s = np.linspace(0, L, 260); r = np.interp(s, S, R); r = np.convolve(np.pad(r, 6, mode='edge'), np.ones(13) / 13, 'valid')
    th = np.linspace(0, 2 * np.pi, nv, endpoint=False); wrap = lambda x: (x + np.pi) % (2 * np.pi) - np.pi; N = np.concatenate([[0], np.cumsum(np.diff(s) / (r[1:] + r[:-1]) * 2 * np.interp(s[1:], np.linspace(0, L, 9), g.uniform(.6, 1.4, 9)))])
    n = 6; c = (np.arange(n) + g.uniform(-.28, .28, n)) * 2 * np.pi / n; w = g.uniform(.15, .38, n); h = g.uniform(.15, .36, n); ln = (np.arange(5) + g.uniform(-.25, .25, 5)) * 2 * np.pi / 5; lh = g.uniform(.4, 1., 5); K = np.cumsum(g.uniform(.4, 1.9, 8)); K = K / K[-1] * 1.05      # K: where growth stopped, as a share of the cup
    up = np.exp(-(wrap(th) / .85) ** 2)[None]; dn = np.exp(-(wrap(th - math.atan2(-e2[1], -e1[1])) / .95) ** 2)[None]; lob = sum(q * np.exp(-(wrap(th - x) / soft) ** 2) for x, q in zip(ln, lh))[None]
    def ring(s, r, N, deep=1.):
        s, r, N = s[:, None], r[:, None], N[:, None]; t = smooth(L - cup - .02, L - .15 * cup, s); u = (s - L) / cup; fr = (N + starts * th[None] / (2 * np.pi)) % 1
        whorl = smooth(ribs_to + .05, ribs_to - .02, s) * .27 * np.clip(.03 / r, .5, 1) * (.4 * (np.sin(np.pi * fr) ** .7 - .62) + .6 * ((1 - fr) ** 1.3 - .45)) * (1 + .25 * np.cos(5 * th[None] + N * 2)) * (1 + .4 * np.sin(N * 2.3))
        a_ = th[None] - twist * u; rib = sum(hh * np.exp(-(wrap(a_ - cc) / ww) ** 2) for cc, ww, hh in zip(c, w, h)) - .12; v = np.clip(1 + u + .05 * np.sin(2 * th[None] + 1.) + .03 * np.sin(5 * th[None]), 0, 1.04); i = np.minimum(np.searchsorted(K, v), 7); k0 = np.concatenate([[0], K])[i]; k1 = K[i]
        step = (.0034 * (.4 + .6 * _r(i)) * (.55 + .45 * np.sin(th[None] * 2 + 2.4 * i))) * ((lambda q: np.minimum(q / .72, (1 - q) / .28))(np.clip((v - k0) / (k1 - k0 + 1e-6), 0, 1)) ** 1.3 - .5) * smooth(0, .2, t)      # each stop of growth is a low step that laps over the next, stronger here, gone there
        knob = .013 * knobs * np.exp(-((s - (L - cup - .004)) / .016) ** 2) * (.45 + .55 * np.cos(6 * a_ + .8 * np.sin(2 * a_)))
        lip = np.clip((s - L + .032) / .032, 0, 1) ** 2; rr = r * (1 + whorl + deep * t * rib) + deep * (step + knob) + lip * (.010 + .012 * lob + .020 * up); return s + t ** 2 * (wing * up - dip * dn + .020 * lob - .012) - lip * .006, rr
    zo, ro = ring(s, r, N); f = np.linspace(0, np.pi, 9)[1:-1, None]; ze = zo[-1] + wall * .75 * np.sin(f); re = ro[-1] - wall / 2 + wall / 2 * np.cos(f)      # the lip: a round edge as thick as the wall
    k = s > L - depth; zi, ri = ring(s[k][::-1], r[k][::-1], N[k][::-1], .6); d = np.linspace(0, 1, k.sum())[:, None]; ri = (ri - wall - (ro[-1] - wall - (ri[0] - wall)) * 0) * np.cos(d * np.pi / 2) ** .45
    z = np.vstack([zo, ze, zi]); rr = np.maximum(np.vstack([ro, re, ri]), 5e-4); x = np.clip(z - (L - .12), 0, None); v = tip + z[..., None] * a + rr[..., None] * (np.cos(th)[None, :, None] * e1 + np.sin(th)[None, :, None] * e2) + np.where(x < .12, x * x / .24, x - .06)[..., None] * np.asarray(bend, float)
    return tail.closed(v)
def _r(i): x = np.sin(np.asarray(i) * 12.9898 + 4.1) * 43758.5453; return x - np.floor(x)

def grasp(B, d, wrist, pole, hand, palm, tip, a, rad, skin=.0095, **kw):
    """Body.arm, with every finger and the thumb bent so that all their bones lie on a round stem (axis from tip along a, radius rad(distance from tip)); skin: half a finger's thickness.
    Prints how far each bone passes from the stem's surface (0: touching, negative: inside). The hand of review 3 hung 5 cm in front of a stem that was thinner than its grip."""
    t = {1: 'L', -1: 'R'}[d]; fs = ('index', 'middle', 'ring', 'little')
    def gap(f, k):      # of bone k of finger f: smallest distance of its line from the surface it should lie on
        n = f'{f}{k + 1}{t}'; h, tl, _ = B.bones[n]; p0 = B.head_of(n); p = p0 + np.linspace(.15, 1, 5)[:, None] * (B.rot_of(n) @ (tl - h)) - tip; s = p @ a; return float((np.linalg.norm(p - s[:, None] * a, axis=1) - rad(s)).min()) - skin
    go = lambda cs, th=(.7, .45): B.arm(d, wrist, pole, hand, palm, curl=cs, thumb=th, **kw); cost = lambda q: sum(abs(x) + 2 * max(-x, 0) for x in q); best = {f: (9, None) for f in fs}; bt = (9, None)
    for c in np.ndindex(12, 12, 6):
        c = (.1 + .12 * c[0], .12 * c[1], .15 * c[2]); go([c] * 4)
        for f in fs: best[f] = min(best[f], (cost([gap(f, k) for k in range(3)]) + .002 * abs(c[1] - c[0]), c))
    cs = [best[f][1] for f in fs]
    for th in np.ndindex(20, 14): th = (-.4 + .1 * th[0], -.2 + .1 * th[1]); go(cs, th); bt = min(bt, (cost([gap('thumb', k) for k in (1, 2)]), th))
    out = go(cs, bt[1]); print('GRASP', t, 'curls', np.round(cs, 2).tolist(), 'thumb', np.round(bt[1], 2), 'cm from the stem', {f: [round(100 * gap(f, k), 1) for k in range(3)] for f in fs + ('thumb',)}, flush=True); return out

def hold(B, d, at, pole, hand, palm, tip, a, rad, past=.010, wrap=1., **kw):
    """grasp() for a hand that closes round the stem (177, 231): the row of knuckles is put on the stem's back of the hand side, `past` metres beyond the axis, so the fingers bend at the knuckle at once and go round behind it.
    at: the point of the axis in the middle of the hand. Prints the joints' bends and how much of the stem, in degrees, each finger goes round: that is the grip, not the distance."""
    t = {1: 'L', -1: 'R'}[d]; fs = ('index', 'middle', 'ring', 'little'); rb = float(rad((at - tip) @ a)) + kw.get('skin', .0095); p = unit(palm); wr = at - p * rb - hand * .09
    for _ in range(4): B.arm(d, wr, pole, hand, palm); wr = wr + at - p * rb + hand * past - np.mean([B.head_of(f + '1' + t) for f in fs], 0)
    out = grasp(B, d, wr, pole, hand, palm, tip, a, rad, **kw); q = lambda f, k: (lambda x: x - a * ((x - at) @ a) - at)(B.head_of(f'{f}{k}{t}')); e = lambda f: (lambda n: (lambda x: x - a * ((x - at) @ a) - at)(B.head_of(n) + B.rot_of(n) @ (B.bones[n][1] - B.bones[n][0])))(f + '3' + t)
    ang = lambda u, v: math.degrees(math.acos(np.clip(unit(u) @ unit(v), -1, 1))); print('HOLD', t, 'degrees round the stem', {f: round(ang(q(f, 1), q(f, 2)) + ang(q(f, 2), q(f, 3)) + ang(q(f, 3), e(f))) for f in fs}, flush=True)
    return out

# ---------- pool figures
HEIGHT, PLATE, PLATE_T = 1.65, .70, .13      # metres: underside of the bronze plate to the top of the hair; the plate's width (may change with the fountain's stone block) and thickness
# Two different people from one base face (Body.face; checked with Body.measure, see NOTES.md). He: young, broad and square, heavy brow and jaw, full cheeks, a big nose.
# She: a calm grown woman (231): a long oval, high cheekbones, SHALLOW sockets (negative: filled), no brow ridge, a straight narrow nose. Deep sockets, a furrow and a heavy ridge made an old frowning man of her (review 3).
FACE = {0: dict(nose=.9, big=1.08, bridge=.05, low=.004, jaww=1.20, bone=.001, socket=-.0010, brow=.001, fold=0., chin=.003, cheek=.005, cord=.002),
        1: dict(nose=.9, big=.98, bridge=.16, long=.002, low=.001, jaww=1.04, bone=.002, hollow=.0008, socket=-.0010, brow=0., fold=0., chin=.001, puff=.001, cord=.002)}
TURN = {0: 30., 1: -25.}      # degrees the plate is turned under the figure: it is square with the fountain's stone block, the figure is not (048, 231; build.py's PLACE turns the figure by 150 and 205)
# The lean measured on the photos (ORIENTATION.md and preview.py's overlays on 231, 177, 048), on top of the upright POSE below: degrees each bone turns towards the side
# the head leans to and forward, on top of the one below, and how far the hips move (to that side, back; metres, life size).
LEAN = {0: dict(shift=(-.05, -.07), spine=(7, 4), chest=(4, 8), neck=(5, 6), head=(3, 0)), 1: dict(shift=(0, -.04), spine=(8, 5), chest=(8, 5), neck=(6, 0), head=(4, 0))}
POSE = {  # front and up of pelvis, spine, chest, neck and head; 0 is the triton, 1 the mermaid
    0: dict(pelvis=((.10, -1, -.04), (-.07, .0, 1)), spine=((-.08, -1, .04), (.07, .04, 1)), chest=((-.18, -1, .12), (.20, .10, 1)), neck=((-.22, -1, .34), (.28, .28, 1)), head=((-.22, -.78, .58), (.34, .54, .78))),
    1: dict(pelvis=((-.14, -1, -.04), (.07, .0, 1)), spine=((.08, -1, .04), (-.07, .04, 1)), chest=((.18, -1, .12), (-.22, .10, 1)), neck=((.22, -1, .34), (-.32, .28, 1)), head=((.22, -.78, .58), (-.38, .54, .78)))}
# The end of the fish body in each figure's own axes, life size above the plate. Hers after review 1, from four views that agree within about 5 cm (231 S front, 230 S, 111 S and 177 S
# from her left, 048 N from her right): it leaves low on her left, hooks out a little past the plate there (the dark crescent of 231 S), comes back along the plate's back edge
# and rises steeply at the back corner, close behind the hip, as a thick swan neck that tapers; its top bends to the back, where the fin stands, middle 0.7 m above the plate.
# His is still the first fit from 177 E and 231 E: out past the plate behind his right hip, then up and in.
TAIL = {0: [(-.08, .30, .09), (-.24, .27, .09), (-.41, .13, .13), (-.455, -.02, .22), (-.440, -.025, .35), (-.375, .035, .44)],
        1: [(.103, .159, .071), (.230, .159, .079), (.318, .195, .103), (.300, .268, .118), (.205, .312, .138), (.115, .325, .200), (.070, .318, .290), (.020, .312, .390), (-.035, .318, .465)]}
NECK = {0: ([.076, .072, .068, .064, .054, .034], [.070, .066, .062, .058, .050, .032]),      # half width across and half thickness along the hint at each point of TAIL
        1: ([.072, .070, .069, .068, .066, .060, .050, .040, .025], [.066, .063, .062, .062, .061, .057, .048, .038, .024])}
FIN = {0: ((-.10, .05, 1), (1, .1, 0), (0, -1, .2), .205, ((-52, .86, .34), (-27, .98, .16), (0, 1.10, .26), (27, 1.0, .14), (52, .84, .34))),
       1: ((-.12, .18, 1), (.35, 1, 0), (1, -.35, 0), .190, ((-50, .80, .42), (-25, .94, .26), (2, 1.06, .34), (29, .95, .22), (54, .78, .46)))}      # the fin: the way the neck ends, across it, the side its hollow faces, size in metres, lobes (fan())
# The fish body from the hip to where TAIL begins, above the plate, x to her left (231 S: outline and crease; 048: how far forward and back), and its half width in the plane of the turn and across it.
COIL = np.array([(-.02, .02, .39), (-.125, -.045, .365), (-.222, -.100, .325), (-.275, -.150, .240), (-.218, -.160, .150), (-.125, -.085, .112), (-.03, .03, .095), (.04, .14, .085)])
COIL_R = [.12, .118, .116, .113, .100, .090, .082, .076], [.11, .118, .122, .120, .106, .092, .082, .074]
# His fold comes forward like a knee and hardly past the plate's edge (177 E, 231 E): what is added to COIL for him
HIS_FOLD = np.array([0, .3, .85, 1, 1, .6, .1, 0])[:, None] * (.105, -.062, 0)
# The leaves (231 S and 177 E enlarged, 230 S, 048, 111): thin crumpled leaf like acanthus or seaweed, each with a midrib and five lengthwise ridges, a wavy edge
# with irregular lobes, and a split tip that curls and lifts 2 to 5 cm off the body (tail.leaf with ridges, wavy, crumple, sheet). Across the front they run
# diagonally in ONE sweep, from the hip on the side away from the fold down towards the fold and the plate, starting close together at different heights and lying
# over each other with dark gaps: from 8 m the eye sees many fine flowing dark lines. On the fold's side and behind they sweep forward over hip and fold and end a hand
# above the coil (048, 230). Tried before: broad torn roof tiles (cracked plaster), round-backed tongues (petals, sausages).
TONGUE = dict(tear=.16, lobes=3., rag=.022, vein=0., keel=.006, tip=.35, crown=.17, th=.0040, ridges=3.3, ridge=.0052, wavy=.10, crumple=.0035, sheet=.72)
HIS_TONGUE = dict(TONGUE, tear=.30, rag=.030, ridges=2.4, ridge=.0045, keel=.0105, crown=.12, wavy=.14, vein=.0016, veins=.035, tip=.15)      # 177: fewer leaves of 5 to 8 cm, each with one midrib and ragged ends; with five ridges each the skirt was gathered cloth
# Laid by rule: angle of the root (0 front, 90 her left, 180 back, 270 her right), how far it sweeps round on the way down (degrees from straight down; positive: to the
# front on her right side, to the back on her left), its length, its greatest half width, how far its end stands off, the root's height and its distance from the hips'
# middle (default: on the hip line), and how far its tip curls up.
RING = ((312, 24, .34, .066, .016), (288, 34, .39, .066, .014), (264, 42, .41, .066, .018), (240, 46, .41, .066, .014), (216, 42, .41, .068, .018), (190, 30, .39, .068, .016), (164, -24, .37, .064, .016), (136, -30, .25, .062, .016),      # the fold's side and the back
        (324, 14, .32, .062, .014, .38, .30), (302, 24, .34, .066, .016, .37, .32), (278, 32, .34, .066, .014, .36, .33), (254, 38, .33, .064, .016, .35, .33), (230, 40, .30, .060, .014, .34, .32),      # lower, on the fold: they lie on it
        (112, -36, .52, .072, .046, .475, .19, .034), (86, -42, .57, .078, .022, .460, .19, .012), (60, -44, .58, .074, .050, .470, .19, .036), (34, -42, .55, .074, .022, .450, .19, .012), (8, -34, .47, .068, .044, .455, .19, .030), (344, -24, .38, .060, .022, .445, .19, .012),      # the front: one diagonal sweep of broad pointed leaves
        (100, -40, .42, .068, .042, .335, .24, .032), (74, -44, .44, .072, .022, .325, .24, .012), (46, -44, .42, .066, .046, .320, .24, .034), (18, -38, .36, .066, .022, .310, .24, .012),      # a second layer of it lower down
        (118, -32, .28, .062, .026, .240, .27, .012), (88, -38, .27, .062, .020, .225, .27), (56, -40, .25, .060, .026, .215, .27, .012), (26, -32, .23, .058, .020, .205, .27),      # and a third near the plate
        (122, -34, .46, .070, .020, .405, .215), (99, -40, .48, .072, .026, .395, .215, .014), (72, -43, .50, .072, .020, .390, .215), (46, -43, .48, .070, .028, .392, .215, .016), (20, -37, .42, .068, .020, .385, .215), (354, -26, .34, .060, .022, .380, .215),      # between the two: no bare skin among them
        (206, 26, .30, .070, .014, .335, .25), (178, -6, .29, .070, .016, .330, .25), (152, -18, .20, .062, .014, .335, .25),      # behind, over the seat
        (92, -40, .20, .042, .010, .505, .17), (52, -40, .18, .046, .011, .500, .17), (14, -32, .19, .040, .010, .502, .17), (322, 20, .19, .044, .011, .500, .17))      # a few short tips over the hip line: skin and leaves have no straight border (231)
KNEE = ((336, 4, .36, .066, .014, .37, .27), (296, 16, .43, .076, .014, .37, .31), (276, 24, .41, .074, .018, .36, .33), (256, 30, .36, .070, .014, .35, .34),
        (326, 8, .27, .064, .016, .26, .36), (310, 2, .36, .070, .016, .37, .33))      # his alone (177 E): long leaves over the front of the fold, lying on it, in two rows
# Under the leaves the body is one mass: the seat, the front under the tongues, and on her left the hip running down into the fish body as one smooth form (231)
FILL = (([(0, .03, .38), (0, .04, .28), (0, .05, .21)], [.19, .19, .13], [.13, .15, .10], (0, 1, 0)),
        ([(.02, -.03, .38), (.02, -.11, .30), (.01, -.16, .18), (.0, -.18, .07)], [.11, .11, .09, .08], [.09, .09, .08, .06], (0, 1, 0)),
        ([(.085, -.01, .41), (.135, -.07, .31), (.155, -.12, .20), (.125, -.15, .09)], [.13, .14, .12, .095], [.11, .11, .09, .07], (0, 1, 0)))
# Large rough lumps of ground on the plate, merging into what lies on them (048, 230): middle (as seen on her, life size above the plate) and radii
LUMPS = (((.17, .16, .0), (.11, .08, .040)), ((.27, .21, .0), (.08, .07, .050)), ((.06, .29, .0), (.12, .07, .055)), ((-.05, .30, .0), (.09, .07, .075)), ((-.20, .10, .0), (.09, .12, .035)),
         ((-.19, -.17, .0), (.10, .08, .035)), ((.02, -.22, .0), (.13, .07, .030)), ((.20, -.15, .0), (.08, .10, .035)), ((-.03, .0, .0), (.15, .15, .04)))

def join(P): n = np.cumsum([0] + [len(v) for v, _ in P]); return np.vstack([v for v, _ in P]), np.vstack([q + k for (_, q), k in zip(P, n)])
unit3 = tail.unit3

def lower(b, sex, root, Z, trunk=()):
    """Lower body, fused into the figure b whose hips are at root and whose plate top is at Z. A smooth fish belly round the hips; out of it swells the fish body, a tail that you can follow
    with the eye (231, 048): from the hip outwards, forward and down, one tight turn back under itself (COIL: the turn's radius is the body's own, so its skin is pressed into a crease), low
    behind the cloth, then TAIL up to the fin. It only gets slimmer. Folds and long leaves (FRONT, BACK) are thin sheets born inside the hip; below them the body stands back, so dark space
    shows between and under them. Returns the fish body's centre line and which way the fin points."""
    m = -1 if sex else 1; X_ = np.array((m, 1, 1)); M = V(-m, 1, 1)      # COIL, FRONT and BACK are written as seen on her (x: her left); he is the mirror image
    A = np.vstack([(COIL + (0 if sex else HIS_FOLD)) * M, TAIL[sex]]) + Z; nC = len(COIL); nA = len(A)
    N = np.vstack([[(0, 1, 0) * M] * nC, [(0, .3, 1)] * 5 + [(.3, 1, 0)] * (nA - nC - 5) if sex else [(0, .3, 1)] * (nA - nC - 3) + [(-1, .4, .4)] * 3]).astype(float)
    W, T = (np.array(list(k) + NECK[sex][i]) for i, k in enumerate(COIL_R)); fu, ff, fs = (V(*x) for x in FIN[sex][:3]); fm, fc = fan(A[-1] - unit(fu) * .015, fu, ff, fs, *FIN[sex][3:], seed=sex); b.extra += fm
    if not b.ball:
        b.t([*trunk, root + V(0, -.010, .03), root + V(0, -.012, -.10)], ([.072, .078, .112, .168], [.110, .126, .183, .205])[sex][2 - len(trunk):], ([.060, .084, .102, .142], [.078, .088, .122, .150])[sex][2 - len(trunk):], V(0, 1, 0), k=.055 + .02 * sex, n=8)      # the trunk goes into the hips without a step (231): a full belly and soft sides from the ribs (trunk: the middle of the body at the lower ribs and at the waist) down, widening into the hips, with a wide blend. Review 1 had a column (40 cm), the build after it a thin tube (31) on a jug
        if sex:      # 231: the waist turns a little: the belly's middle line shifted, a hint of the ribs' edge (a carved fold read as a slit)
            w0 = trunk[1]; b.e(w0 + V(.022, -.062, -.085), (.075, .040, .080), None, .06); b.e(w0 + V(.055, -.048, .055), (.055, .036, .035), None, .05)
        b.e(root + V(-m * .075, -.03, -.10 - .04 * (1 - sex)), (.14 - .025 * (1 - sex), .14, .13), None, .08)      # the hip on the side away from the fold is pushed out (231); less on him      # the belly: nothing human shows below the waist
        b.t(A[:3], W[:3] - .008, T[:3] - .008, N[:3], k=.07, n=8)      # ... and swells into the fish body without a belt line,
        for i, (P_, w_, t_, n_) in enumerate(FILL):      # the seat, the front and the hip that runs down into the fish body. His is a man's: that hip starts lower and is slimmer, so his waist shows (177 E)
            he = i == 2 and not sex; b.t((np.array(P_) - (0, 0, .06 * he)) * M + Z, np.array(w_) * (1 - .2 * he), np.array(t_) * (1 - .15 * he), V(*n_) * M, k=.07, n=8)
        onto = b.f.like(); onto.d = b.f.d.copy(); onto.add(tube(A, W, T, N, 8), .02)      # the skin the leaves lie on: belly and fish body
        def onskin(q):      # where the belly covers the fish body, that body's surface is the skin: the scales ride on it instead of being buried
            for _ in range(3): q = q - b.f.grad(q) * np.minimum(b.f.at(q), 0)[:, None]
            return q
        for j, (c_, r_) in enumerate(LUMPS): b.e(np.array(c_) * M + Z, r_, None, .025, disp=lambda *a, f1=rough(j, .06, .006), f2=rough(j + 50, .022, .0016): f1(*a) + f2(*a))
        bell = onto.like(); bell.d = onto.d.copy(); bell.add(tube(np.array([(0, .03, .38), (0, .045, .25), (0, .05, .13)]) * M + Z, [.19, .185, .16], [.13, .15, .14], V(0, 1, 0), 8), .08)      # what the leaves are pressed on: the skin, carried on downwards behind and at the sides, so a leaf that ends over the hollow does not wrap round the seat's lower edge
        up_ = smooth(.37, .46, bell.ax[2] - Z[2])[None, None].astype(np.float32); bell.d = bell.d * (1 - up_) + onto.d * up_      # at the hip line the leaves start on the skin itself: on the fuller bell their roots stood off the belly as a stiff collar with black gaps
        def walk(p, slant, length, steps=12, swirl=0., ph=0.):      # a line on the bell from p: downhill, turned `slant` degrees round the body (positive: to the front on her right side), swinging by `swirl` degrees on the way
            out = [p]
            for i in range(steps): n = bell.grad(p[None])[0]; dn = unit(V(0, 0, -1) + n * n[2]); sl = math.radians(slant + swirl * math.sin(4.2 * i / steps + ph)); d = dn * math.cos(sl) + np.cross(n, dn) * math.sin(sl); p = bell.hug((p + d * length / steps)[None], 0.)[0]; out.append(p)
            return np.array(out)[::steps // 6]
        ring = []
        knee = 99 if sex else 26
        for j, (ph, sw, ze, wm, l1, *lo) in enumerate(RING if sex else RING[:23] + RING[33:36] + KNEE):      # his without the rows between
            wm *= 1 if sex else 1.18; l1 = l1 if 20 < ph < 200 else l1 * .7; z0, r0, cu = (list(lo) + [.475, .19, 0.][len(lo):]); ze = min(ze, (z0 - .03) / max(.6, math.cos(math.radians(sw)))); a0 = math.radians(ph); p0 = bell.hug(np.array([(root[0] + r0 * math.sin(a0) * M[0], root[1] - r0 * .84 * math.cos(a0), Z[2] + z0)]), 0., toward=root + V(0, 0, z0 - .43))[0]
            q = walk(p0, (sw + 9. * math.sin(2.3 * j + .7)) * M[0], ze, swirl=11., ph=1.9 * j); q = q[:max(3, int(np.argmax(q[:, 2] < Z[2] + .022)) + 1)] if (q[:, 2] < Z[2] + .022).any() else q      # each leaf up to 9 degrees off the sweep, so neighbours differ by 10 to 20; a leaf is no longer than its way down to the plate (cut off at the plate it was a crumb)
            u_ = np.linspace(0, 1, len(q)); ring.append((q, wm * np.interp(u_, [0, .25, .5, .75, 1], [.45, .92, 1., .80, .26]), np.interp(u_, [0, .5, .75, 1], [0, .10 * bool(cu), .15 + .45 * bool(cu), .5 + .5 * bool(cu)]), dict(lift=(-.008, l1) if j < knee and not (sex and j < 13) else (-.003, l1 + .012), seed=20. + j, curl=cu)))
        sk_ = lambda x: (bell.at(x), bell.grad(x)); fr = []
        for P_, w_, free, kw in ring:
            fr.append(tail.leaf(P_ + bell.grad(P_) * (.014 * np.array(free, float))[:, None], w_, sk_, free, **{**(TONGUE if sex else HIS_TONGUE), **kw, 'seed': kw['seed'] + 10 * sex}))      # the free end stands a centimetre off the body
        b.extra += fr; b.plain, b.fish = (tail.sweep(A, W, T, N, around=30, per=10, rows=11, amp=x, zmin=Z[2] + .004, fade=3., lift=onskin, patch=.36 if sex else .14, soft=.022) for x in (0, .58))      # scales run up to the fin on both (048, 177 E), worn away in soft patches
    return A, fc

def pool_figure(h, sex, crop=None, bare=False, like=None):
    """Triton (sex 0) or mermaid (1) kneeling on a heavy folded fish body, leaning to one side with the head thrown back, holding a sea shell as a horn whose flared mouth throws the jet up and back, towards the fountain.
    like: the whole figure this ball belongs to; its locks are laid on the body once and reused, so both meshes agree."""
    m = -1 if sex else 1; rng = np.random.default_rng(7 + sex); rh = np.random.default_rng(70 + sex)      # rh: the hair's own random numbers, the same in the fine ball
    # ---- body: heavier than the base model. He: a bigger head on a shorter, thicker neck. She: a grown woman, head to body about 1 to 7.5, broad ribcage, a slim waist in the skin (factor 1.14; 1.40 was a column) that lower() fills out to a full belly with soft sides; wide hips, the chest flattened and plain
    B = body(sex, frozen=FROZEN % sex); B.fat('spine', 1.14, 1.12 + .02 * sex); B.fat('pelvis', 1.06 + .28 * sex, 1.08 + .08 * sex); B.fat('upper2', 1.10 + .12 * sex); B.fat('upperL', 1.04 + .14 * sex); B.fat('upperR', 1.04 + .14 * sex); B.fat('fore', 1.08 + .10 * sex); B.fat('hand', 1 + .06 * sex); [B.fat(f + n, x) for f in ('index', 'middle', 'ring', 'little') for n, x in (('2', 1.06 + .06 * sex), ('3', 1.12 + .16 * sex))]
    if sex: [B.fat(f + n + 'L', 1.13) for f in ('index', 'middle', 'ring', 'little') for n in '123']
    B.fat('neck', 1.22 - .06 * sex, 1.20 - .04 * sex); B.fat('chest', 1.16 - .02 * (1 - sex), 1.08 + .03 * (1 - sex)); B.fat('clav', 1.12 + .03 * (1 - sex)); B.fat('scap', 1.10)      # he: a broader, deeper chest and shoulders than hers; B.grow(.97 if sex else 1.03); B.long['neck'] = .92 if sex else .86
    if sex: B.soften(1., .125); B.fat('head', .96, 1.); B.face(**FACE[1])
    else: B.face(**FACE[0])
    B.shrink(('thighL', 'shinL', 'footL'), 'thighL'); B.shrink(('thighR', 'shinR', 'footR'), 'thighR'); seat = V(.005 * sex, .06 + .012 * sex, .41 - .05 * sex); B.at = seat      # no legs: the lower body is all fish
    if sex: B.long.update(pelvis=1.2, spine=1.28)      # her hip line lies 6 cm lower than his and her waist is that much longer (measured on 231 S): head, arms and shell stay where they were
    for k, (fr, up) in POSE[sex].items(): B.set(k, frame(V(*fr), V(*up)))
    tp = lambda: B.to('head', B.eye + V(0, .098, .043))[2] + math.sqrt((((B.rot_of('head') * V(.100, .121, .109)) ** 2).sum(1))[2]); top0 = tp()      # top of the hair above the hips
    acc = np.eye(3); hip = V(m * LEAN[sex]['shift'][0], LEAN[sex]['shift'][1], 0)
    for k in ('spine', 'chest', 'neck', 'head'): sd, fw = LEAN[sex][k]; acc = rot(V(0, 1, 0), math.radians(m * sd)) @ rot(V(1, 0, 0), math.radians(fw)) @ acc; B.set(k, acc @ B.rot_of(k))
    # ---- size: one scale for the whole figure, so that the top of the hair of the upright body is HEIGHT above the underside of the plate
    Rh = B.rot_of('head'); lift = top0 - tp(); sc = (HEIGHT - PLATE_T) / top0      # the lean costs height: the seat rises by that much, the body keeps its size (scaling it up made head and fold 8 percent too big against 231)
    pl, zb = PLATE / 2 / sc, PLATE_T / sc
    b = Sculpt((-.66, -.50, -.01), (.66, .58, 1.50), h, sc, crop); Z = V(0, 0, zb); B.at = root = seat + Z + hip + V(0, 0, lift); hz = root[2] - zb; b.marks['seat'] = root
    ca, sa = math.cos(math.radians(TURN[sex])), math.sin(math.radians(TURN[sex])); q = pl * 1.42
    def turned(fn): return lambda X, Y, Z_: fn(X * np.float32(ca) + Y * np.float32(sa), Y * np.float32(ca) - X * np.float32(sa), Z_)      # the plate's own axes
    b.f.add(((-q, -q, 0), (q, q, zb), turned(lambda X, Y, Z_: np.maximum(np.maximum(abs(X) - pl, abs(Y) - pl), np.maximum(-Z_, Z_ - zb)).astype(np.float32))), .005); lo, hi, fn = rock(pl, zb, rng); b.f.add(((-q, -q, lo[2]), (q, q, hi[2]), turned(fn)), .01)
    Rc, Rh = B.rot_of('chest'), B.rot_of('head'); nb0 = B.bones['neck'][0]; C = lambda x, y, z: B.to('chest', nb0 + V(x, y, z)); H = lambda x, y, z: B.to('head', B.eye + V(x, y, z))
    # ---- shell and arms (grips and elbows fitted to 231 S for her, to 177 E and 231 E for him)
    if sex:   # the shell on her left, its ribbed end running down past her left side: the right forearm upright across the chest with the elbow low and tucked in and the hand on the shell, the left elbow out and high with the hand at the shell's mouth
        g1, mouth = C(.12, -.215, -.21), H(.19, -.045, -.01) + V(.07, 0, -.12); a = unit(mouth - g1); tip = g1 - a * .03; g2 = g1 + a * .17; rad = (.20, .040)      # the shell's radius where the lower hand grips it, and how far that is from the tip
        g2 = g1 + a * .125; L0 = float((mouth - tip) @ a) + .015; S_, R_ = [0, .05, .12, .20, L0 - .14, L0 - .11, L0 - .07, L0], [.006, .015, .025, .034, .042, .058, .078, .088]      # the right hand lower on the spire, the left one spread just under the mouth with the forefinger pointing up it (231, 230, 048): two hands that read apart
        rad = lambda q: np.interp(q, S_, R_)
        p = unit(V(.75, .65, 0) - a * (V(.75, .65, 0) @ a)); hd = unit(a * .35 - np.cross(a, p)); elR, wrR = grasp(B, -1, g2 - p * .054 - hd * .095, V(-.25, -.6, -.9), hd, p, tip, a, rad, spread=.07)
        p = unit(V(-.5, .8, 0) - a * (V(-.5, .8, 0) @ a)); hd = np.cross(a, p); elL, wrL = B.arm(1, mouth - a * .165 - p * .062 - hd * .07, V(1, -.1, -.6), unit(hd + a * .35), p, curl=((.08, .12, .08), (.30, .45, .30), (.34, .50, .34), (.55, .75, .50)), spread=.06, thumb=(.5, .3))
    else:     # the shell on his right, nearly upright: the right fist low on it with the elbow out to the side, the left hand above it with the elbow hanging low in front of the body
        g1, mouth = C(-.10, -.225, -.20) + V(.005, .045, .045), H(-.19, -.045, -.01) + V(-.055, 0, -.085); a = unit(mouth - g1); g2 = g1 + a * .075; g1 = g1 - a * .065; tip = g1 - a * .115
        L0 = float((mouth - tip) @ a) + .015; S_, R_ = [0, .03, .08, .12, .17, .25, L0 - .11, L0 - .085, L0 - .05, L0], [.007, .013, .018, .020, .024, .029, .042, .062, .075, .078]; rad = lambda q: np.interp(q, S_, R_)      # 177, 231: thin where the right fist closes round it, thicker in the left hand
        p = unit(V(.35, .9, 0) - a * (V(.35, .9, 0) @ a)); hd = unit(-np.cross(a, p)); elR, wrR = hold(B, -1, g1, V(-.85, .38, -.28), hd, p, tip, a, rad)
        p = unit(V(-.75, .65, 0) - a * (V(-.75, .65, 0) @ a)); hd = unit(a * .2 + np.cross(a, p)); elL, wrL = hold(B, 1, g2, V(.45, -.25, -1), hd, p, tip, a, rad)
    mouth = mouth + a * .015; Ls = float((mouth - tip) @ a)      # the shell: a ribbed spire out of the lower hand, widening fast to a big folded mouth beside the face (177, 231)
    jd = unit(V(.19, .41, .89) if sex else V(-.23, .39, .89)); bend = unit(jd - a * (jd @ a)) * math.tan(min(.62 * math.acos(float(jd @ a)), math.radians(30)))      # the jet's direction as fitted from the photos (ORIENTATION.md), up and back over the shoulder on the shell's side; the cup leans towards it by 0.62 of the angle between them, at most 30 degrees
    horn = conch(tip, a, V(m, .45, 0) if sex else V(-1, -.2, 0), S_[:-1] + [Ls], R_, bend, .125 if sex else .100, .125 if sex else .030, .062 if sex else .038, 11 if sex else 5, .215 if sex else Ls - .10, depth=.125 if sex else .14, starts=1 if sex else 3, knobs=.15, soft=.6)
    jet = mouth - a * .008 + bend * (.112 ** 2 / .24)      # the middle of the mouth, level with the lip. The fountain puts a pipe there, 9 cm back along the jet and 1.6 cm thick: it must lie inside the hollow
    back = jet - jd * .09 / sc; rb = np.linalg.norm(back - tip - a * ((back - tip) @ a) - bend * (max((back - tip) @ a - (Ls - .12), 0) ** 2 / .24)); print('PIPE END', round(rb * sc, 3), 'm from the shell axis; hollow radius there about', round((float(np.interp(Ls - .075, S_, R_)) - .014) * .8 * sc, 3))
    sk = B.skin(); body_.bpy and crop is None and (pathlib.Path(FROZEN).parent.mkdir(exist_ok=True), B.freeze(FROZEN % sex, sk))
    b.solid(sk, .012)
    if not sex: b.e(elL + unit(unit(B.head_of('upperL') - elL) + unit(wrL - elL)) * .040, .026, None, .035)      # his sharply bent left elbow leaves a crack in the skin on its inner side (shot 66): a small mass closes it. On the other elbows the same mass showed as a ball
    eyes(b, B, .0004 if sex else .0010, .98 if sex else 1., lid=1.45 if sex else 1.2, pupil=.6); B.lips is not None and lips(b, B, 1. if sex else .75, .9 if sex else .85, 1.9 if sex else 1.6, .0055 if sex else .0065); skin = b.f.like(); skin.d = b.f.d.copy(); ctr = C(0, .0, -.18)
    if sex:      # what her locks lie on is the trunk without forearms and hands: hugged onto the whole skin they climbed over the wrist
        for sd_, e_, w_ in (('R', elR, wrR), ('L', elL, wrL)): skin.add(tube([e_ + (w_ - e_) * .12, w_, B.head_of('middle2' + sd_)], [.060, .046, .056]), .004, sub=True)
    ropes = iter(like.ropes) if like else None; b.ropes = []
    def lock(pts, w, t, off=.012, k=.014, grooves=(3, .004)):
        """A lock of hair lying on the bare body (before shell and hair are added) along pts."""
        if ropes: rope, nr = next(ropes)
        else: rope = skin.hug(np.array(pts), off, toward=ctr); nr = skin.grad(rope)
        b.ropes.append((rope, nr)); b.t(rope, w, t, nrm=nr, k=k, n=12, disp=strands(grooves[0], 6, grooves[1]))
    if not bare: b.extra.append(horn)
    b.marks['jet'] = jet * b.scale; b.marks['dir'] = jd
    A, fc = lower(b, sex, root, Z, (B.head_of('chest') + Rc @ V(0, -.01, -.03), B.head_of('spine') + V(0, -.01, 0)))
    if not sex:      # 177: a firm collarbone and the edge of the ribs, 3 to 5 mm; the rest of his trunk stays plain
        for sg in (1, -1):
            b.t(b.f.hug(np.array([C(sg * x, y, z) for x, y, z in ((.022, -.07, -.050), (.085, -.075, -.034), (.150, -.04, -.012))]), np.array([-.004, -.003, -.007]), toward=ctr), [.007, .009, .007], k=.022, n=6)
            b.t(b.f.hug(np.array([C(sg * x, y, z) for x, y, z in ((.012, -.12, -.235), (.060, -.12, -.285), (.110, -.09, -.350))]), .004, toward=C(0, 0, -.28)), [.007, .010, .007], k=.030, n=6, sub=True)
    b.view('skirt', V(m * .06, -.02, .27) + Z, .86, ((m * 45, 12), (m * 120, 12), (-m * 50, 12))); b.view('tail', (A[len(COIL) + 3] + A[-1]) / 2 + V(0, -.05, .05), .9, ((-m * 80, 10), (-m * 140, 10), (180, 10)))
    for nm, az in (('vs230', 290), ('vs231', 20), ('vs048', 240)) if sex else (('vs231', 300), ('vs177', 0), ('vs111', 35)): b.view(nm, (0, 0, .70), 1.5, ((az, 5),))      # the angles of photos 230 (near right), 231 (near left; near right), 048, 177 and 111 (near right)
    # ---- hair, the same kind for both: one full mass over the whole scalp, cut off along the hairline and combed back in strand grooves; a thick roll round the
    # face; a few narrow fin leaves on the crown; at the nape a short thick mass and a few thick loose locks (048). The back stays bare.
    # She also has thick locks over each shoulder that cover the whole chest (BRIEF.md, Modesty): a closed mass in the field with wavy locks (tail.rope) on it.
    S = lambda x, y, z: H(x, .076 + y, .015 + z); hc = S(0, .022, .028); main = b.f; b.f = main.like()       # S: from about the middle of the skull
    b.e(hc, (.104, .124, .111), Rh, .014, disp=cap(hc, Rh, .0040 if sex else .0055, 20 if sex else 15, .20 if sex else .26, 46 if sex else 34))      # his is coarser and wilder      # volume: it stands a centimetre and more off the skull
    for sg in (1, -1): b.e(H(sg * .070, .094, -.004), (.032, .058, .064), Rh, .03)      # the hair covers the ears, as part of the mass
    nh = Rh @ V(0, .9, .44); ph = H(0, .012, .080) if sex else H(0, .000, .066)      # the hairline: with the thicker hair of the second round it moved back 1 cm, or the mass hung over the forehead like a bowl cut
    def hairline(X, Y, Z_):      # the face side of a sloping plane, gently waved
        return (X - np.float32(ph[0])) * np.float32(nh[0]) + (Y - np.float32(ph[1])) * np.float32(nh[1]) + (Z_ - np.float32(ph[2])) * np.float32(nh[2]) + np.float32(.004) * np.cos(5 * _combed(X, Y, Z_, hc, Rh)[0] + 1.)
    b.f.add((hc - .16, hc + .16, hairline), .030, sub=True); hair = b.f; b.f = main; b.f.merge(hair, .022)      # wide blends: the hair grows out of the forehead, no wig edge
    E = lambda ps, xi, up: S((.100 + up) * math.sin(xi), .022 - (.121 + up) * math.cos(xi) * math.cos(ps), .028 + (.109 + up) * math.cos(xi) * math.sin(ps))
    def edge(xi):      # where the hairline lies at angle xi to the side
        lo_, hi_ = -.7, 1.3
        for _ in range(20): mid = (lo_ + hi_) / 2; lo_, hi_ = (mid, hi_) if (E(mid, xi, 0) - ph) @ nh < 0 else (lo_, mid)
        return lo_
    if sex:      # hers: uneven waves swept off the brow and the temples over the crown, that lift 1 to 3 cm off the mass and end free behind (231, 048); a band round the head made it a turban
        for ps, xi, ln, wd, up_, sw in ((.52, -.95, .75, .017, .012, .30), (.60, -.55, .95, .021, .018, -.16), (.66, -.12, 1.05, .018, .012, .14), (.62, .30, .90, .022, .021, .20), (.55, .72, .85, .016, .013, -.20), (.30, 1.05, .70, .018, .015, .16), (1.15, -.75, .85, .016, .016, .18), (1.30, .55, .80, .018, .018, -.15), (.16, -1.12, .60, .015, .015, -.18)):
            u = np.linspace(0, 1, 7); q = [E(ps + ln * x, xi + sw * math.sin(3.4 * x), -.006 + up_ * math.sin(math.pi * min(x * 1.15, 1)) ** .8 + .016 * max(x - .8, 0) * 5) for x in u]; b.t(q, [wd * .6, wd, wd, wd * .95, wd * .8, wd * .5, .003], [.006, .009, .011, .010, .008, .006, .003], nrm=[unit(np.array(x) - hc) for x in q], k=.006, n=5, disp=strands(4, 30, .0014))
    for ps, xi, hgt, w in ((1.05, -.14, .018, .021), (1.45, .08, .022, .023), (1.86, -.04, .018, .020)):      # three small fin leaves on the crown (048), leaning back, not horns
        q = [E(ps + .17 * u, xi, -.006 + (hgt + .006) * u ** 1.4) for u in (0, .55, 1)]; b.t(q, [w, w * .7, .003], [.0055, .0045, .0025], nrm=Rh[:, 0], k=.006, n=5)
    if not sex:      # his hair in loose tufts (177 E): short thick locks that stand off the mass at the sides and behind, each its own way, and shorter ones over forehead and temples
        for ps, xi, f_, sl in ((.42, -.95, 1.2, .5), (.56, -.42, .65, -.8), (.50, .08, 1.0, .9), (.60, .62, .8, .4), (.40, .98, 1.1, -.4)):      # each of another size and direction: equal ones were a wreath of petals
            p0 = E(ps, xi, -.011); nr_ = unit(p0 - hc); dn = unit(V(0, 0, -1) - nr_ * (nr_ @ V(0, 0, -1)) + Rh[:, 0] * sl); L_ = .045 * f_
            b.t([p0, p0 + dn * L_ * .5 + nr_ * .012, p0 + dn * L_ + nr_ * .006], [.013 * f_, .016 * f_, .005], [.009, .011, .004], nrm=nr_, k=.006, n=5, disp=strands(5, 50, .0034))
        for i in range(17):      # 3 to 6 cm off the head, of different size, so that his outline is ragged against the sky
            ps = .55 + 1.9 * ((i * .618) % 1); xi = (.15 + 1.05 * ((i * .382 + .2) % 1)) * (1 if i % 2 else -1); p0 = E(ps, xi, -.006); nr_ = unit(p0 - hc); dn = unit(unit(V(0, 0, -1) - nr_ * (nr_ @ V(0, 0, -1))) * rh.uniform(.2, 1.) + Rh[:, 1] * rh.uniform(.3, .9) + Rh[:, 0] * rh.uniform(-.7, .7)); L_ = rh.uniform(.055, .090); o_ = rh.uniform(.010, .022); wd = rh.uniform(.014, .021); cr = np.cross(nr_, dn) * rh.choice((-1., 1.)) * L_
            b.t([p0, p0 + dn * L_ * .40 + nr_ * o_ * .7 + cr * .16, p0 + dn * L_ * .80 + nr_ * o_ + cr * .05, p0 + dn * L_ + nr_ * o_ * .4 - cr * .15], [wd * .9, wd, wd * .75, .004], [wd * .7, wd * .65, wd * .5, .003], nrm=nr_, k=.006, n=6, disp=strands(4, 45, .0018))
    # the hair is gathered at the nape; from there a thick mass lies behind the neck (048: the neck reads twice as thick) and ragged locks of unequal length hang behind the shoulder
    b.e(S(0, .114, -.046), (.052, .036, .040), Rh, .02); b.t([S(0, .100, -.030), S(0, .104, -.085), C(m * .015, .098, .020)], [.050, .058, .050], [.030, .032, .026], nrm=Rh[:, 1], k=.025, n=6)
    lock([S(0, .112, -.05) + Rh @ V(0, 0, -.01), C(m * .02, .105, -.01), C(m * .04, .115, -.06), C(m * .045, .12, -.11)], *(([.055, .078, .076, .050], [.026, .034, .032, .020]) if sex else ([.040, .044, .032, .010], [.022, .024, .016, .006])), k=.02, grooves=(6, .004))      # hers fills the side of the neck too; his is short, three or four loose locks hang over it (one long mass was a flat tongue)
    for i in range(10 if sex else 6):      # hers form one thick mass about 12 cm wide on neck and shoulder (048), not rat-tails with air between
        L = rh.uniform(.13, .22) if sex else rh.uniform(.11, .21); a0 = rh.uniform(0, 6.3); wd = rh.uniform(.022, .032) if sex else rh.uniform(.016, .026); p0 = S((i - (4.5 if sex else 2.5)) * (.0145 if sex else .017), .106 + .020 * (i % 2), -.045 - .004 * abs(i - 4)); u = np.linspace(0, 1, 8)
        P_ = np.array([p0 + V(m * .03 * x, .012 * x - .03 * x * x, -L * x) + (Rh[:, 0] * math.cos(4 * x + a0) + Rh[:, 1] * .5 * math.sin(4 * x + a0)) * .013 * min(3 * x, 1) for x in u])
        if not b.ball: b.extra.append(tail.rope(P_, np.tile(Rh[:, 1], (8, 1)), wd, wd * .8, strands=4 + i % 3, twist=.8 + .5 * rh.random(), wave=.010, rng=np.random.default_rng(90 + i), taper=(.5, .95, 1., .6, .05)))
    if sex:
        for sg in (1, -1):      # locks over each shoulder lie close on the body and together cover the chest from the breastbone round to under the arm, down to the lower ribs (BRIEF.md, Modesty):
            for i in range(4 if sg > 0 else 3):      # under each a thin closed mass that follows the skin (it alone covers); each ends in its own point between the lower ribs and the waist. Her right upper arm lies against that side, so no fourth lock there (it sat on the arm like a handle)
                x = sg * (.028 + (.043 if sg > 0 else .037) * i); wv = lambda k: .011 * math.sin(1.9 * k + 1.7 * i + sg); e = .016 * (i % 2) - .035 * (sg < 0); w = np.array([.03, .034, .038, .038, .038, .034, .026, .012])
                lock([S(sg * .065, .105, -.075), C(sg * (.06 + (.03 if sg > 0 else .022) * i), .03, .035)] + [C(x + wv(k), y + .05 * (i == 3), z) for k, (y, z) in enumerate(((-.06, -.02), (-.11, -.08), (-.125, -.14), (-.125, -.20), (-.12, -.250 - e), (-.116, -.282 - e)))],
                     w * (.8 if i == 3 else 1), [.011] * 5 + [.010, .008, .005], off=.003 + .002 * (i % 2), k=.012, grooves=(5, 0.))      # they end at the lower ribs: below, the trunk is plain (a flap and two lumps sat there)
                if not b.ball:      # on it two or three wavy locks of unequal length that thin out to a point (meshes: a voxel grid at the body's size only gives stripes)
                    rope, nr = b.ropes[-1]; sd = np.cross(np.gradient(rope, axis=0), nr); sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-9; r3 = np.random.default_rng(80 + sg + 7 * i)
                    for o, k in ((-.40, 8 - (i + (sg > 0)) % 2), (.50, 8 - i % 2)):      # two broad ones side by side on the covering mass: three narrow ones with many strands were the pleats of a scarf
                        b.extra.append(tail.rope((rope + sd * (o * w)[:, None] + nr * .004)[:k], nr[:k], w[:k] * (.56 + .20 * r3.random()), .015 + .004 * r3.random(), strands=6, twist=.35 + .4 * r3.random(), wave=.005, rng=r3, taper=(.5, 1., .9, .5, .05)))
    b.head = (H(-m * .09, .05, .04), .31); b.fold = A[3] * sc      # the ball that holds head, hair and the shell's mouth; the middle of the fold (the wettest bronze)
    b.land = dict(head=S(0, 0, 0) * sc, elR=elR * sc, elL=elL * sc, jet=b.marks['jet'], fold=b.fold, tail=A[-3 if sex else len(COIL) + 3] * sc, fin=fc * sc)      # landmarks for preview.py's photo views, metres
    b.view('chest', C(0, -.08, -.17), .52, ((0, 5), (55, 5), (-55, 5), (90, 5), (-90, 5), (0, 40)))
    b.view('face', H(0, .03, -.02), .32, ((15, 38), (80, 25), (-60, 30)) if sex else ((-15, 38), (-80, 25), (60, 30))); b.view('hands', (g1 + g2) / 2, .40, ((0, 10), (-70, 10), (70, 10)))
    print('SCALE', round(sc, 3), 'shell', round(Ls * sc, 3), 'hair top', round((top0 + zb) * sc, 3), 'lift', round(lift * sc, 3), 'hip', (root * sc).round(3), 'jet', b.marks['jet'].round(3), 'grips', (g1 * sc).round(3), (g2 * sc).round(3), 'shoulders', (B.head_of('upperL') * sc).round(3), (B.head_of('upperR') * sc).round(3)); return b

def pool(sex, h, crop, bare, like, fine):
    b = pool_figure(h, sex, crop, bare, like)
    if crop is None and fine:      # the head with its hair again, in a ball at a finer voxel size; the coarse field leaves that ball out
        c, r = b.head; v, q = pool_figure(fine, sex, (*(c * b.scale), 2 * r * b.scale), bare, b).mesh(); b.hole = (c, r); b.extra.append((v / b.scale, q))
    return b

def mermaid(h=.006, crop=None, bare=False, like=None, fine=.0025): return pool(1, h, crop, bare, like, fine)
def triton(h=.006, crop=None, bare=False, like=None, fine=.0025): return pool(0, h, crop, bare, like, fine)
