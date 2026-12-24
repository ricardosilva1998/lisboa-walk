# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Fish body, leaves and folds, shell and locks of the pool figures as explicit meshes (vertices, quads), kept beside the distance-field mesh instead of
being blended into it: a voxel grid is too coarse for crisp scales and thin edges. Pure numpy. Life size, the figure's own axes."""
import numpy as np
from sdf import spline, unit, smooth

def scale_h(u, v):
    """Height 0..1 of round fish scales laid like roof tiles: u counts rows towards the tail, v counts scales round the body. Each scale is a nearly flat
    plate that rises to its free round edge and laps over the next row."""
    h = 0
    for back in (0, 1):
        row = np.floor(u) - back; du = u - row; dv = v - .5 * (row % 2); dv = dv - np.round(dv)
        h = np.maximum(h, np.clip((1 - (dv / .6) ** 2 - (du - 1.02) ** 2) * 3.5, 0, 1) ** .5 * (.25 + .375 * du))
    return h

def grid(nu, nv, wrap=False, flip=False):
    """Quads of an nu x nv vertex grid (row major), optionally closed round v."""
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing='ij'); j2 = (j + 1) % nv
    q = np.stack([i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j2, i * nv + j2], -1).reshape(-1, 4); return q[:, ::-1] if flip else q

def _rnd(a, b, k=0.): x = np.sin(a * 12.9898 + b * 78.233 + k * 37.719) * 43758.5453; return x - np.floor(x)

def frond(P, N, W, th=.0085, gut=.35, ribs=3.5, rib=.0036, notch=.22, lobes=4., curl=0., blunt=.35, scallop=0., seed=0., nt=30, glue=None, skin=None):
    """One fold of cloth or long leaf as a closed sheet (vertices, quads): it runs along P with its outer side towards N, half width W at each point. Its section is a gutter
    turned over (gut x half width high), so its edges hang towards the body and throw a dark line; th is half its thickness in the middle, blunt the share of that left at the
    edges: thin, never a rounded finger. Fine ribs run along it; the edges are cut into `lobes` uneven leaf lobes that point to the tip and are deepest in the lower half;
    curl (metres) lifts the last fifth outwards; scallop (metres) lets the end run out further under each rib. Points inside the body bury its root.
    Where glue (0 to 1, one number per point of P) says so its edges are pressed onto the body; skin(points) gives distance and outward direction."""
    S = spline(np.column_stack([P, N, W]), 26); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S[:, :3], axis=0), axis=1))]); m = max(24, int(L[-1] / .0022)); s = np.linspace(0, 1, m)
    S = np.column_stack([np.interp(s * L[-1], L, c) for c in S.T]); c, w = S[:, :3], np.maximum(S[:, 6], .0015); tg = unit3(np.gradient(c, axis=0)); n = unit3(S[:, 3:6] - tg * (S[:, 3:6] * tg).sum(1, keepdims=True)); sd = np.cross(tg, n)
    def side(k):      # half width of one edge: slow swings and lobes, each widening to its point and then falling back over a tenth of its length
        u = s * lobes * (.85 + .3 * _rnd(seed, k)) + _rnd(seed, k, 1.); i = np.floor(u); f = u - i; saw = np.minimum(f / .86, (1 - f) / .14); return w * (1 - notch * (.45 + 1.1 * _rnd(i, seed, k)) * (1 - saw) * smooth(.15, .6, s) + .07 * np.sin(9 * s + 6 * _rnd(seed, k, 2.)))
    t = np.linspace(-1, 1, nt)[None]; wd = t * w[:, None] - np.sign(t) * smooth(.4, 1, np.abs(t)) * (w[:, None] - np.where(t < 0, side(0.)[:, None], side(3.)[:, None])); g = gut * (.8 + .5 * _rnd(seed, 5.)); sk = .35 * np.sin(4 * s + 6 * _rnd(seed, 8.))[:, None]      # sk: the crest wanders to one side
    mid = g * w[:, None] * (1 - np.abs(t - sk * (1 - t * t)) ** 1.7) + (curl * smooth(.75, 1., s) ** 1.3)[:, None] + rib * np.cos(np.pi * ribs * t + 1.2 * np.sin(5 * s[:, None] + seed)) * (1 - t ** 4) * smooth(0, .2, s)[:, None] * np.clip(w[:, None] / .02, 0, 1)
    h = th * (blunt + (1 - blunt) * (1 - t * t)) * (1 - .45 * smooth(.6, 1., s))[:, None]; q = c[:, None] + wd[..., None] * sd[:, None] + (scallop * (np.cos(np.pi * ribs * t) + (2.4 * _rnd(seed, 9.) - 1.2) * t) * s[:, None] ** 4)[..., None] * tg[:, None]; a, b = q + (mid + h)[..., None] * n[:, None], q + (mid - h)[..., None] * n[:, None]
    if skin:
        d, g = skin(b.reshape(-1, 3)); d = (np.clip(d.reshape(b.shape[:2]) + .003, 0, .05) * np.abs(t) ** 1.5 * np.interp(s, np.linspace(0, 1, len(glue)), glue)[:, None])[..., None] * g.reshape(b.shape); a, b = a - d, b - d
    v = np.concatenate([a, b[:, ::-1]], 1); return closed(v)

def leaf(P, W, skin, free=None, lift=(-.006, .02), th=.0035, crown=.16, keel=.0045, veins=.05, tear=.35, lobes=3., rag=.035, curl=0., seed=0., nt=44, vein=.0008, tip=0., ridges=0., ridge=.003, wavy=0., crumple=0., sheet=0.):
    """One broad leaf pressed onto a body, as a closed mesh (vertices, quads): it runs along the points P (on or near the skin) with half width W at each. skin(points) gives
    distance and outward direction; the whole leaf is moved onto it, except where free (one number per point of P, 1 = hangs free and keeps the course of P).
    Like a roof tile it rises along its length: its top stands lift[0] off the skin at the root (negative: buried) and lift[1] at the end, so the end stands proud of whatever
    lies under it. The middle is solid down into the body; the edges and the end are thin (2 x th) and undercut, which gives the dark line. Crowned section (crown x half width)
    with a raised midrib (keel) and shallow veins every `veins` metres that run out towards the tip. The edges are torn into `lobes` uneven notches (tear deep) that point to the
    tip, more so lower down; the end is ragged by `rag` metres; curl lifts the last fifth outwards. vein: depth of the veins. tip (0 to 1): the end is rounded
    off like a tongue over that share of the last half width's length, and the crown grows in over the first third (the leaf rises out of the body without a step).
    A tongue (round back, a rounded tip) is tear=0, rag=0, vein=0, keel=0, tip=1 and a crown of .3 or more: it read as a petal or a sausage.
    Thin crumpled leaf like acanthus or seaweed (177, 231): ridges = how many lengthwise ridges (4 to 6), `ridge` high; wavy = how far the edge swings in and out in
    irregular lobes (share of the half width); crumple = metres of slow buckling of the whole sheet; sheet = the share of its length after which it is a free thin
    sheet all across (2 x th thick, 3 x th along the middle) that can lift off the body, so leaves lie over each other with dark gaps."""
    P = np.asarray(P, float); free = np.zeros(len(P)) if free is None else np.asarray(free, float); S = spline(np.column_stack([P, W, free]), 26); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S[:, :3], axis=0), axis=1))])
    m = max(30, int(L[-1] / .0022)); s = np.linspace(0, 1, m); S = np.column_stack([np.interp(s * L[-1], L, c) for c in S.T]); c, w, fr = S[:, :3], np.maximum(S[:, 3], .002), np.clip(S[:, 4], 0, 1); tg = unit3(np.gradient(c, axis=0))
    n = unit3(skin(c)[1]); n = unit3(n - tg * (n * tg).sum(1, keepdims=True))
    for i in range(1, m):      # where it hangs free the outer side is carried along the leaf, not taken from a skin that is far away
        if fr[i] > 0: k = n[i - 1] - tg[i] * (n[i - 1] @ tg[i]); k = k / (np.linalg.norm(k) + 1e-9); n[i] = unit3(n[i] * (1 - fr[i]) + k * fr[i]); n[i] = unit3(n[i] - tg[i] * (n[i] @ tg[i]))
    sd = np.cross(tg, n)
    def side(k):
        u = s * lobes * (.8 + .4 * _rnd(seed, k)) + _rnd(seed, k, 1.); i = np.floor(u); f = u - i; saw = np.minimum(f / .8, (1 - f) / .2); return w * (1 - tear * (.3 + 1.2 * _rnd(i, seed, k)) * (1 - saw) * smooth(.2, .7, s) + .06 * np.sin(7 * s + 6 * _rnd(seed, k, 2.))
                    + wavy * smooth(.05, .3, s) * (.6 * np.sin(2 * np.pi * (3.5 + 2 * _rnd(seed, k, 3.)) * s + 6.3 * _rnd(seed, k, 4.)) + .4 * np.sin(2 * np.pi * (7 + 3 * _rnd(seed, k, 5.)) * s + 6.3 * _rnd(seed, k, 6.))))
    t = np.linspace(-1, 1, nt)[None]; wd = t * w[:, None] - np.sign(t) * smooth(.35, 1, np.abs(t)) * (w[:, None] - np.where(t < 0, side(0.)[:, None], side(3.)[:, None]))
    if tip: e = min(.3, 1.3 * w[int(m * .8)] / L[-1]) * tip; wd = wd * np.sqrt(np.clip(1 - (np.clip(s - (1 - e), 0, None) / e) ** 2, .0004, 1))[:, None]      # a half round end
    end = rag * (np.cos(np.pi * (1.5 + _rnd(seed, 6.)) * t + 6.3 * _rnd(seed, 7.)) + (2 * _rnd(seed, 9.) - 1) * t) * s[:, None] ** 4; q = c[:, None] + wd[..., None] * sd[:, None] + end[..., None] * tg[:, None]; pr = (1 - fr)[:, None, None]
    near = lambda d: smooth(.035, .012, np.abs(d))      # further than 3.5 cm from the skin its distance and direction mean nothing: the pull fades out before that
    for _ in range(3): d, g = skin(q.reshape(-1, 3)); q = q - (g * (d * near(d))[:, None]).reshape(q.shape) * pr
    d, g = skin(q.reshape(-1, 3)); pr = pr * near(d).reshape(q.shape[:2])[..., None]; nn = unit3(g.reshape(q.shape) * pr + n[:, None] * (1 - pr)); sv = s[:, None]
    top = lift[0] + (lift[1] - lift[0]) * sv ** 1.4 + crown * w[:, None] * (1 - t * t) * (smooth(0, .3, sv) if tip else 1.) + keel * np.exp(-(t / .11) ** 2) * np.sin(np.pi * np.clip(sv * 1.12, 0, 1)) ** .5 + curl * smooth(.75, 1., sv) ** 1.3 \
        - vein * (1 + np.cos(2 * np.pi * (sv * L[-1] / veins - 1.3 * np.abs(t)) + 2 * np.sin(9 * sv + seed))) * smooth(.1, .3, np.abs(t)) * (1 - t ** 4)
    if ridges: top = top + ridge * (1.6 * np.exp(-(t / .14) ** 2) * smooth(1., .6, sv) + (.3 + .5 * _rnd(seed, 21.) * (1 + np.sin(2.6 * t + 6.3 * _rnd(seed, 22.)))) * smooth(1., .35 + .4 * _rnd(seed, 23.), sv)
                                 * np.cos(np.pi * ridges * (.8 + .4 * _rnd(seed, 24.)) * t + 1.2 * np.sin(5 * sv + seed))) * (1 - t ** 4) * smooth(0, .15, sv) * np.clip(w[:, None] / .02, 0, 1)      # one strong midrib; side ribs weaker, unequal, of another count on each leaf, fading out towards the tip (equal ridges read as corduroy)
    if crumple: top = top + crumple * (np.sin(6.5 * sv + 6.3 * _rnd(seed, 11.)) * np.sin(2.2 * t + 6.3 * _rnd(seed, 12.)) + .5 * np.sin(13 * sv + 6.3 * _rnd(seed, 13.)) * np.cos(3.5 * t)) * smooth(.1, .4, sv)
    free_ = smooth(sheet - .15, sheet + .1, sv) if sheet else 0.; sheet = top - 2 * th * (1 + (.5 if sheet else 1.3) * (1 - t * t)); u = np.maximum(np.maximum(smooth(.45, .9, np.abs(t)) * smooth(.04, .18, sv), free_), np.maximum(fr[:, None], smooth(.8, .95, sv))); bot = np.minimum(sheet, -.012) * (1 - u) + sheet * u
    return closed(np.concatenate([q + top[..., None] * nn, (q + bot[..., None] * nn)[:, ::-1]], 1))

def closed(v):
    """A closed mesh from rings of vertices (rows x points round, an even number), with a fan of quads at each end, its faces turned outwards."""
    nu, nv = v.shape[:2]; v = np.vstack([v.reshape(-1, 3), v[:1].mean(1), v[-1:].mean(1)]); a = np.arange(0, nv, 2); b = (a + 2) % nv; e = (nu - 1) * nv; k = a * 0 + nu * nv
    q = np.vstack([grid(nu, nv, True), np.stack([a, a + 1, b, k], 1), np.stack([e + b, e + a + 1, e + a, k + 1], 1)]); p = v[q] - v.mean(0)
    vol = (np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])) + np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 2], p[:, 3]))).sum(); return v, q if vol > 0 else q[:, ::-1]

def sweep(P, W, T, N, around=11, per=24, rows=18, amp=.10, zmin=None, fade=0., lift=None, patch=0., upto=None, soft=0.):
    """One body swept along the centre line P: half width W across, half thickness T along the hint N at each point. Its surface carries a shallow, worn net of scales (amp: its height
    as a share of a scale's size; patch (0 to 1): how much of the body has lost its scales, in soft patches; upto: length along P in metres after which they fade out). Rows follow its length and stand square to it, so they fan out round a bend; their number round the body is fixed, so they shrink with it. The first
    `fade` rows rise out of the skin. lift(points) moves the smooth surface before the scales are added: figures.py puts it on the field's skin where that covers the body, so skin and
    scales are one surface. soft: metres over which the scales sink away where lift() moves the surface, instead of stopping at an edge. Nothing goes below zmin. Returns (vertices, quads)."""
    S = spline(np.column_stack([P, W, T, N]), 24); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S[:, :3], axis=0), axis=1))])
    rad = np.sqrt((S[:, 3] ** 2 + S[:, 4] ** 2) / 2); size = 2 * np.pi * rad / around; tg = np.gradient(S[:, :3], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    bend = 1 + .8 * rad * np.linalg.norm(np.gradient(tg, axis=0), axis=1) / np.maximum(np.gradient(L), 1e-6)      # rows are counted on the outside of a bend, which is longer than the centre line: scales there keep their shape
    U = np.concatenate([[0], np.cumsum(np.diff(L) * (bend[1:] + bend[:-1]) / (size[1:] + size[:-1]))])
    u = np.linspace(0, U[-1], int(U[-1] * rows)); S = np.column_stack([np.interp(u, U, c) for c in S.T]); size = np.interp(u, U, size); p, w, t = S[:, :3], S[:, 3:4], S[:, 4:5]
    tg = np.gradient(p, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); n = S[:, 5:] - tg * (S[:, 5:] * tg).sum(1, keepdims=True); n /= np.linalg.norm(n, axis=1, keepdims=True); s = np.cross(tg, n)
    th = np.linspace(0, 2 * np.pi, around * per, endpoint=False); c, sn = np.cos(th)[None, :, None], np.sin(th)[None, :, None]
    out = c / w[:, None] * s[:, None] + sn / t[:, None] * n[:, None]; out /= np.linalg.norm(out, axis=2, keepdims=True)
    worn = .45 + .55 * smooth(.25, .6, .5 + .25 * (np.sin(1.3 * u[:, None] + 2 * th[None]) + np.sin(.7 * u[:, None] - 3 * th[None] + 1.)))
    if patch: worn = worn * smooth(patch - .25, patch + .25, .5 + .22 * (np.sin(.31 * u[:, None] + 1.1 * th[None] + 1.7) + np.sin(.17 * u[:, None] - 2 * th[None] + .4) + .6 * np.sin(.53 * u[:, None] + 3 * th[None])))
    if upto: worn = worn * smooth(upto + .08, upto - .04, np.interp(u, U, L))[:, None]
    d = amp * size[:, None] * (scale_h(u[:, None], th[None] / (2 * np.pi) * around) - .4) * np.clip((u[:, None] - fade) / 2.5, 0, 1) * worn      # the first rows fade in: skin runs into scales
    v = p[:, None] + c * w[:, None] * s[:, None] + sn * t[:, None] * n[:, None]
    if lift is not None: v0 = v; v = lift(v.reshape(-1, 3)).reshape(v.shape); mv = np.abs(v - v0).max(2); d = d * smooth(soft, 0., mv) - .003 * smooth(0., soft / 2, mv) if soft else d - .002 * (mv > 1e-5)      # where it rides on the skin it starts 2 mm under it: two surfaces in one place show as a toothed line
    v = v + out * d[..., None]
    if zmin is not None: v[..., 2] = np.maximum(v[..., 2], zmin)
    return closed(v)

def rope(p, n, w, t, strands=6, twist=3., wave=0., rng=None, per=8, around=36, taper=(.6, 1, 1, .6, .06)):
    """A thick lock of hair as a closed mesh along the points p that lie on a surface with normals n: half width w, half thickness t (numbers or one per point),
    round strands wound round it, swinging from side to side by wave metres, pointed at the end (taper: its size at 0, .06, .7, .92 and 1 of its length). A voxel grid is too coarse for this away from the head."""
    m = len(p); S = spline(np.column_stack([p, n, np.broadcast_to(w, m), np.broadcast_to(t, m)]), per); c, nr = S[:, :3], unit3(S[:, 3:6]); s = np.linspace(0, 1, len(c))
    tg = unit3(np.gradient(c, axis=0)); nr = unit3(nr - tg * (nr * tg).sum(1, keepdims=True)); sd = np.cross(tg, nr); ph = rng.uniform(0, 6.3) if rng is not None else 0.
    c = c + sd * (wave * np.sin(s * 9.5 + ph) * np.clip(s * 4, 0, 1))[:, None]; pr = np.interp(s, [0, .06, .7, .92, 1], taper); th = np.linspace(0, 2 * np.pi, around, endpoint=False)[None]
    r = .72 + .28 * np.abs(np.sin(strands / 2 * (th + twist * 2 * np.pi * s[:, None] + ph))) ** .6
    v = c[:, None] + (np.cos(th) * r * (S[:, 6] * pr)[:, None])[..., None] * sd[:, None] + (np.sin(th) * r * (S[:, 7] * pr)[:, None])[..., None] * nr[:, None]
    return closed(v)

def unit3(a): return a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)

def shell(tip, a, out, S, R, rng, lobe=.55, wall=.012, depth=.10, flare=.11, nu=220, nv=120, pitch=1.5, sharp=0., flute=0., bend=None, wavy=1., ribs_to=None):
    """A sea shell held as a horn, one closed mesh: a spire of whorls from the pointed tip (each a rounded rib with a sharp seam, wound as a spiral and growing
    with the shell; no two are equally long or high), widening fast to an open mouth whose big thin lip is wavy, folded in at one place, flares out on the side
    `out` and is rolled back there. S, R: distances from the tip along the axis a and the radius at each; the last is the mouth. pitch: a whorl's length in radii; sharp (0 to 1):
    each whorl ends in a sharp ring instead of a round rib; flute: radial ribs on the cup, as a share of its radius; bend (a vector across a): the last 12 cm lean that way,
    its tangent at the mouth is a + bend. wavy: how uneven the lip is (1: wavy and folded in at one place; 0.2: one smooth scoop, higher on the side `out`);
    ribs_to: distance from the tip after which the whorls die away (231: ribs only on the thin end below the hand). Returns (vertices, quads)."""
    a = unit(a); e1 = unit(np.asarray(out, float) - a * (out @ a)); e2 = np.cross(a, e1); L = S[-1]; s = np.linspace(0, L, nu); r = np.interp(s, S, R); ph = rng.uniform(0, 6.3)
    r = np.convolve(np.pad(r, 6, mode='edge'), np.ones(13) / 13, 'valid'); th = np.linspace(0, 2 * np.pi, nv, endpoint=False)
    N = np.concatenate([[0], np.cumsum(np.diff(s) / (pitch * (r[1:] + r[:-1]) / 2) * np.interp(s[1:], np.linspace(0, L, 9), rng.uniform(.6, 1.5, 9)))])      # a whorl is about 0.75 of its width long, some longer, some shorter
    def ring(s, r, N, inner):
        s, r, N = s[:, None], r[:, None], N[:, None]; t = np.clip((s - L + flare) / flare, 0, 1) ** 2; t2 = np.clip((s - L + .025) / .025, 0, 1); lb = np.exp(-((np.abs((th + np.pi) % (2 * np.pi) - np.pi)) / 1.1) ** 2)[None]
        fr = (N + th[None] / (2 * np.pi)) % 1; rib = (1. if ribs_to is None else smooth(ribs_to + .05, ribs_to - .02, s)) * (.27 - .19 * t) * np.clip(.03 / r, .5, 1) * ((1 - sharp) * (np.sin(np.pi * fr) ** .7 - .62) + sharp * ((1 - fr) ** 1.3 - .45)) * (1 + .25 * np.cos(5 * th[None] + N * 2)) * (1 + .4 * np.sin(N * 2.3 + ph))      # the ribs flatten into the body whorl; soft knobs along them
        rr = r * (1 + rib + t * (lobe * lb + flute * np.cos(11 * th[None] + 1.3 * np.sin(2 * th[None])) + wavy * (.16 * np.sin(3 * th[None] + 1.) + .09 * np.sin(5 * th[None] + .5) - .25 * np.exp(-((th[None] - 2.2) / .35) ** 2)))) + t2 * .012 * (.4 + lb) - inner
        z = s + t * (.155 * lobe * lb + wavy * .012 * np.sin(4 * th[None] + 2.) - .015) - t2 ** 2 * .018 * lb; return z, rr
    zo, ro = ring(s, r, N, 0); k = s > L - depth; zi, ri = ring(s[k][::-1], r[k][::-1], N[k][::-1], wall); d = np.linspace(0, 1, k.sum())[:, None]; ri = ri * np.cos(d * np.pi / 2) ** .5; zi = zi - d ** 2 * .02      # the inside closes to a point
    z = np.vstack([zo, zi]); rr = np.maximum(np.vstack([ro, ri]), 5e-4); v = tip + z[..., None] * a + rr[..., None] * (np.cos(th)[None, :, None] * e1 + np.sin(th)[None, :, None] * e2)
    if bend is not None: v = v + (np.clip(z - (L - .12), 0, None) ** 2 / .24)[..., None] * np.asarray(bend, float)
    m, n = v.shape[:2]; v = np.vstack([v.reshape(-1, 3), tip - a * .004, tip + a * (zi[-1].mean() - .004)]); i = np.arange(0, n, 2); j = (i + 2) % n; e = (m - 1) * n; c = i * 0 + m * n
    q = np.vstack([grid(m, n, True), np.stack([i, i + 1, j, c], 1), np.stack([e + j, e + i + 1, e + i, c + 1], 1)])
    p = v[q]; vol = (np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])) + np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 2], p[:, 3]))).sum(); return v, q if vol > 0 else q[:, ::-1]

if __name__ == '__main__':      # self-check, python3 tail.py: sheets are closed, face outwards and are 5 to 10 mm thick at the edge (life size 4 to 8); scales never fold over
    P = np.array([(0, 0, .5 - .1 * i) for i in range(5)]); N = np.tile((0., -1, 0), (5, 1)); vol = lambda v, q: np.einsum('ij,ij->', v[q[:, 0]], np.cross(v[q[:, 1]], v[q[:, 2]]) + np.cross(v[q[:, 2]], v[q[:, 3]]))
    v, q = frond(P, N, [.03, .04, .04, .03, .004]); g = v[:-2].reshape(-1, 60, 3); e = np.linalg.norm(g[:, 0] - g[:, -1], axis=1); assert vol(v, q) > 0 and .003 < e.min() and e.max() < .008, (e.min(), e.max())
    B = (np.array([(0, 0, 1 - .1 * i) for i in range(6)]), [.13] * 6, [.11] * 6, [(0, -1, 0)] * 6); nr = lambda g: np.cross(np.roll(g, -1, 1)[:-1] - g[:-1], g[1:] - g[:-1])
    g0, g = (sweep(*B, around=24, per=12, rows=13, amp=a)[0][:-2].reshape(-1, 288, 3) for a in (0, .2)); assert ((nr(g) * nr(g0)).sum(2) > 0).all(); print('ok')
