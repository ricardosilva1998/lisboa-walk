# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The king's clothes and things, sculpted with plain numpy on top of the posed body's distance field (cache/king_body.npz, made by king.py -- body).
Runs inside Blender for the final mesh and outside it for quick looks (king_look.py), also at a coarser grid.
Frame: metres, monument axes (x east = the king's left, he faces -y), z = height above the monument's foot."""
import numpy as np
from sdf import Field, ell, tube, smooth, unit, V, F

Z_SOLE, Z_PLATE, Z_TOP = 23.94, 23.90, 27.50      # top of the flat plate he stands on, its underside (sunk in the dome), top of the laurel wreath
LO, HI, H = V(-1.08, -0.86, 23.74), V(1.00, 0.90, 27.56), .006      # box and voxel of the figure's field
HEAD_R, HH = .46, .003      # the head again, finer: half size of its box, voxel
DOME = dict(c=V(0, 0, 23.34), r=.672, top=23.93)
BAND = .16
SHEET = {}      # the charter's sheet: middle, axes along the roll, down and out of the face (filled by held)

class Body:
    """The posed body as saved by king.py -- body: field d (figure), dh (head box), joints and bone turns."""
    def __init__(s, path, coarse=1):
        z = np.load(path, allow_pickle=False); s.S = float(z['S']); s.names = [str(n) for n in z['names']]; s.head = dict(zip(s.names, z['head'])); s.tail = dict(zip(s.names, z['tail'])); s.G = dict(zip(s.names, z['G']))
        s.mark = dict(zip([str(n) for n in z['marks']], z['mark'])); c = coarse
        s.f = Field(z['lo'], z['lo'] + (np.array(z['d'].shape) - 1) * float(z['h']), float(z['h'])); s.f.d = z['d'].astype(F)
        if c > 1: s.f = thin(s.f, c)
        s.fh = Field(z['loh'], z['loh'] + (np.array(z['dh'].shape) - 1) * float(z['hh']), float(z['hh'])); s.fh.d = z['dh'].astype(F)
        if c > 1: s.fh = thin(s.fh, c)

def ball(p, up=0.):
    """Height of the ball's surface under a point (plus up)."""
    return DOME['c'][2] + float(np.sqrt(max(DOME['r'] ** 2 - p[0] ** 2 - p[1] ** 2, .01))) + up

def thin(f, c):
    """Every c-th voxel of a field."""
    g = object.__new__(Field); g.lo = f.lo; g.h = f.h * c; g.d = np.ascontiguousarray(f.d[::c, ::c, ::c]); g.n = np.array(g.d.shape); g.ax = [a[::c] for a in f.ax]; return g

# ---------------------------------------------------------------- tools
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(F(k) - np.abs(a - b), 0) / F(k); return np.minimum(a, b) - h * h * F(k / 4)
def blur(a, r):
    """Three box blurs of r voxels each way (close to a Gaussian): takes the muscles out of a body before cloth is laid on it."""
    if r < 1: return a
    for _ in range(3):
        for ax in range(3): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode='edge'), ax, dtype='f8'); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype(F)
    return a
def seg(X, a, b):
    """Distance to the stretch a-b, how far along it (0..1, not clipped), and the offset vector's parts."""
    e = np.asarray(b, float) - a; l2 = e @ e; x, y, z = (X[i] - F(a[i]) for i in range(3)); t = (x * F(e[0]) + y * F(e[1]) + z * F(e[2])) / F(l2); c = np.clip(t, 0, 1)
    return np.sqrt((x - c * F(e[0])) ** 2 + (y - c * F(e[1])) ** 2 + (z - c * F(e[2])) ** 2), t
def mx(a): import functools; return functools.reduce(np.maximum, a)
def mn(a): import functools; return functools.reduce(np.minimum, a)
def dot(X, o, n): return (X[0] - F(o[0])) * F(n[0]) + (X[1] - F(o[1])) * F(n[1]) + (X[2] - F(o[2])) * F(n[2])
def noise(X, size, seed=0):
    """Smooth value noise, -1..1, lumps of about `size` metres."""
    r = np.random.default_rng(seed); out = 0
    for o in range(2):
        s = size / (1 + o * .9); g = []
        for i in range(3): q = X[i] / F(s) + F(r.uniform(0, 50)); i0 = np.floor(q).astype(np.int64); t = (q - i0).astype(F); g.append((i0, t * t * (3 - 2 * t)))
        T = r.uniform(-1, 1, 4096).astype(F); h = lambda a, b, c: T[(a * 73856093 ^ b * 19349663 ^ c * 83492791) & 4095]; (ix, tx), (iy, ty), (iz, tz) = g; acc = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1): acc = acc + h(ix + dx, iy + dy, iz + dz) * (tx if dx else 1 - tx) * (ty if dy else 1 - ty) * (tz if dz else 1 - tz)
        out = out + acc * F(.65 if o == 0 else .35)
    return out

def knobs(P, size, seed):
    """Curls at points P (n, 3): a round knob in every cell of about `size` metres with a faint coil in it; about -.6 between them to 1.1 on top."""
    r = np.random.default_rng(seed); T = r.uniform(.15, .85, (4096, 3)).astype(F); out = np.empty(len(P), F)
    for a in range(0, len(P), 1 << 20):
        p = (P[a:a + (1 << 20)] / size + 50).astype(F); i0 = np.floor(p).astype(np.int64); m = np.full(len(p), 9., F)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1): c = i0 + (dx, dy, dz); m = np.minimum(m, ((c + T[(c[:, 0] * 73856093 ^ c[:, 1] * 19349663 ^ c[:, 2] * 83492791) & 4095] - p) ** 2).sum(1))
        m = np.sqrt(m); out[a:a + (1 << 20)] = 1 - 1.9 * np.minimum(m, .95) ** 2 + .10 * np.cos(m * F(2 * np.pi * 2.2))
    return out

# ---------------------------------------------------------------- the figure
def form(B, log=print):
    f = B.f; fh = B.fh; h = f.h; J = B.head; bd = f.d.copy(); vox = lambda m: max(int(round(m / h)), 1)
    sh = {t: J['upper' + t] for t in 'LR'}; el = {t: J['fore' + t] for t in 'LR'}; wr = {t: J['hand' + t] for t in 'LR'}; kn = {t: J['shin' + t] for t in 'LR'}; an = {t: J['foot' + t] for t in 'LR'}
    root, waist, rib, nb, skull = J['pelvis'], J['spine'], J['chest'], J['neck'], J['head']; zw = waist[2] + .15      # middle of the sash: high, at the lowest ribs (237)
    def put(sl, d, k=0.): f.d[sl] = smin(f.d[sl], d.astype(F), k)

    # ---- breeches: tight cloth, not skin: the lower body blurred (no muscles, no groin), a fall front with its flap edge, the waistcoat's point under the sash,
    # short pull folds from the crotch and behind the knees, a seam down the outside of each thigh
    hipj = {t: J['thigh' + t] for t in 'LR'}; lo, hi = V(-.62, -.52, min(kn['L'][2], kn['R'][2]) - .22), V(.78, .56, zw + .02); sl, X = f.box(lo, hi, 0)
    b = blur(smin(bd[sl], ell(root + V(0, -.085, -.13), (.15, .075, .15))[2](*X), .10), vox(.03)); z = X[2]; xx = X[0] - F(root[0]); frontal = smooth(-.02, -.10, X[1] - F(root[1])).astype(F)
    reg = seg(X, root + V(0, 0, .30), root)[0] - F(.36); off = F(.018) + F(.005) * noise(X, .13, 41) + F(.003) * noise(X, .05, 42); c0 = root + V(0, -.10, -.19); rr = np.sqrt((X[0] - F(c0[0])) ** 2 + (z - F(c0[2])) ** 2); aa = np.arctan2(z - F(c0[2]), X[0] - F(c0[0]))
    off += (F(.007) * np.cos(9 * aa + F(.6) + F(4.) * rr) + F(.004) * np.cos(17 * aa + F(9.) * rr)) * smooth(.03, .09, rr).astype(F) * (1 - smooth(.22, .42, rr)).astype(F) * frontal * (aa < .5) * (aa > -3.6)      # pull folds from the crotch, across the thighs
    for t, sg in (('L', 1), ('R', -1)):
        u = unit(kn[t] - hipj[t]); d_, _ = seg(X, hipj[t], kn[t] + u * .12); reg = np.minimum(reg, d_ - F(.27)); fw = B.G['thigh' + t] @ V(0, -1, 0); fw = unit(fw - u * (fw @ u)); sd = np.cross(u, fw) * (1 if (np.cross(u, fw))[0] * sg > 0 else -1)
        sk = dot(X, kn[t], u); near = (d_ < .27); off += F(.009) * np.cos(sk * F(2 * np.pi / .06) + F(9.) * dot(X, kn[t], sd)) * np.exp(-((sk + F(.06)) / F(.08)) ** 2) * (dot(X, kn[t], fw) < .04) * near      # creases behind and beside the knee
        off += F(.005) * np.exp(-(dot(X, hipj[t], fw) / F(.013)) ** 2) * (dot(X, hipj[t], sd) > .06) * near      # side seam
    off += F(.0035) * smooth(.135, .125, np.abs(xx)).astype(F) * smooth(zw - .40, zw - .385, z).astype(F) * (z < zw - .07) * frontal      # the fall front: its edge nearly flush
    off -= F(.008) * np.exp(-((np.abs(xx) - F(.125)) / F(.008)) ** 2) * smooth(zw - .42, zw - .38, z).astype(F) * (z < zw - .07) * frontal      # the fall front's two seams, cut in (215)
    off += F(.009) * (np.abs(np.abs(xx) - F(.205)) < .024) * (np.abs(z - F(zw - .15)) < .055) * frontal + F(.006) * smooth(zw - .10, zw - .088, z).astype(F) * frontal      # two strap tabs, the waistband under the sash
    off -= F(.006) * np.exp(-(xx / F(.007)) ** 2) * (z < zw - .40) * (z > zw - .58) * frontal      # the seam below the fall
    put(sl, mx([b - off, reg, z - F(zw)])); del b, reg, off
    # ---- coat: the blurred body pushed out, above the sash; sleeves with cuffs
    lo, hi = V(-.86, -.55, 25.55), V(.95, .62, nb[2] + .06); sl, X = f.box(lo, hi, 0); b = blur(smin(np.maximum(f.d[sl], X[2] - F(nb[2] + .05)), ell(rib + V(0, -.10, .22), (.27, .17, .26))[2](*X), .10), vox(.018))      # without the head, with a fuller chest
    reg = F(zw - .03) - X[2] + 0 * X[0] * X[1]; off = np.full(b.shape, .034, F)
    for t in 'LR':
        du, _ = seg(X, sh[t], el[t]); df, tf = seg(X, el[t], wr[t]); e = unit(wr[t] - el[t]); cut = dot(X, wr[t], e) - F(.012)      # the sleeve ends just past the wrist
        arm_ = np.minimum(du - F(.23), df - F(.19)); reg = np.minimum(reg, np.maximum(arm_, cut)); off = np.where((arm_ < 0) & (du > .16), F(.024), off); cuff = (df < .19) & (tf > .72) & (tf < 1.2); off = np.where(cuff, F(.042), off)
        de = np.sqrt(sum((X[i] - F(el[t][i])) ** 2 for i in range(3))); off = off + F(.007) * np.cos(de * F(2 * np.pi / .06) + F(1.)) * np.exp(-(de / F(.16)) ** 2) * (arm_ < 0)      # folds at the elbow
    emb = (smooth(.02, -.06, X[1] - F(rib[1])) * smooth(zw + .06, zw + .14, X[2]) * smooth(.30, .24, np.abs(X[0] - F(rib[0])))).astype(F) + 0 * off; mk_ = emb > .02; emb[mk_] *= np.clip(knobs(np.stack([np.broadcast_to(X[i], off.shape)[mk_] for i in range(3)], -1) / [1, 1, 1.7], .042, 31), -.3, 1); emb[~mk_] = 0; off = off + F(.012) * emb + F(.008) * np.abs(noise(X, .03, 32)) * (off > .05)      # embroidered chest and cuffs: a low relief
    put(sl, np.maximum(b - off, reg)); del b, reg, off, emb
    skirts(f, B, zw)
    log('coat')
    # ---- boots: tall and loose, a clear top edge just under the knee, five to seven heavy uneven wrinkles from mid-calf to the ankle (212, 242, 288); the foot follows the ball
    for t, sgn in (('L', 1), ('R', -1)):
        K_, A = kn[t], an[t]; u = unit(A - K_); fw = B.G['foot' + t] @ V(0, -1, 0); fh_ = unit(V(fw[0], fw[1], 0)); toe = A + fh_ * .40; toe[2] = ball(toe, .050); heel = A - fh_ * .13; heel[2] = ball(heel, .060); mid = A + fh_ * .10; mid[2] = ball(mid, .058)
        lo = np.minimum(np.minimum(K_, toe), heel) - .28; hi = np.maximum(np.maximum(K_, toe), heel) + .28; lo[2] = 23.80; sl, X = f.box(lo, hi, 0); side = unit(np.cross(u, fw)); fr = np.cross(side, u); L = np.linalg.norm(A - K_)
        b = blur(smin(bd[sl], ell(K_ + u * L * .30 - fr * .035, (.078, .082, .21), np.stack([side, fr, u], 1))[2](*X), .06), vox(.014))      # the calf: the lengthened shin has lost it
        ds, ts = seg(X, K_, A); s = dot(X, K_, u); dfoot, _ = seg(X, A, toe); ang = np.arctan2(dot(X, K_, side), dot(X, K_, fr)); top = F(.06) + F(.30) * dot(X, K_, fr)      # the top edge stands higher in front
        nz = noise(X, .15, 3 + sgn); env = (smooth(.45 * L, .68 * L, s) * (1 - .5 * smooth(L - .02, L + .08, s))).astype(F); ph = s * F(2 * np.pi / .095) + F(4.6) * nz + F(3.6) * np.sin(ang + F(1.3 * sgn)) + F(1.7) * np.sin(2 * ang + F(.6) + F(7.) * s); cr = np.sin(ph); cr = np.sign(cr) * np.abs(cr) ** F(.65)
        Q = [dot(X, K_, side), dot(X, K_, fr), s * F(3.)]; wr_ = F(.021) * env * cr * np.clip(F(.55) + F(1.1) * noise(X, .12, 9 + sgn), .1, 1.1) + F(.005) * noise(Q, .08, 5 + sgn) * (F(.3) + env)
        off = F(.034) + F(.008) * env + wr_ * (s > top) + F(.010) * np.exp(-((s - top - F(.02)) / F(.022)) ** 2)
        reg = np.maximum(np.minimum(ds - F(.27), dfoot - F(.21)), top - s); put(sl, np.maximum(b - off, reg))
        f.add(tube([heel, mid, toe], (.070, .084, .050), (.066, .058, .034), nrm=V(0, 0, 1), n=5), k=.035); f.add(tube([heel + V(0, 0, -.035), mid + V(0, 0, -.04), toe + V(0, 0, -.022)], (.074, .090, .056), .014, nrm=V(0, 0, 1), n=5), k=.004); f.add(tube([heel + V(0, 0, -.04), heel + fh_ * .09 + V(0, 0, -.045)], .060, .026, nrm=V(0, 0, 1)), k=.01)      # shoe and heel
    log('boots')
    things(f, B, bd, log)
    # ---- the top of the ball: his boots stand directly on it (212, 242, 288). model.py cuts its dome flat at 23.93; this cap closes it and lies 4 mm outside the dome's own ball so the two never fight
    sl, X = f.box(V(-.5, -.5, 23.80), V(.5, .5, 24.04), 0); d_ = np.sqrt(X[0] ** 2 + X[1] ** 2 + (X[2] - F(DOME['c'][2])) ** 2) - F(DOME['r'] + .004); put(sl, np.maximum(d_, F(23.84) - X[2]))
    cloak(f, B, log); drape_left(f, B, log); held(f, B, log)
    # ---- head box: the fine head, with whatever of the figure reaches into it
    sl, X = fh.box(fh.lo, fh.lo + fh.h * (fh.n - 1), 0); c = fh.lo + fh.h * (fh.n - 1) / 2; g = np.empty(fh.n, F)
    for i in range(0, fh.n[0], 16): g[i:i + 16] = f.at(np.stack(np.broadcast_arrays(X[0][i:i + 16], X[1], X[2]), -1).reshape(-1, 3)).reshape(-1, fh.n[1], fh.n[2])      # in slabs: the whole box at once takes 2 GB
    far = np.sqrt(sum((X[i] - F(c[i])) ** 2 for i in range(3))); g += F(.06) * (1 - smooth(.26, .34, far)).astype(F); head(fh, B, X, log); fh.d = np.minimum(fh.d, g)      # the coarse head lies 6 cm inside the fine one: at 2 cm it filled the eye sockets and the sides of the nose again
    return f, fh

def things(f, B, bd, log=print):
    """Sash, ribbon, collar, epaulette, cords, scroll and sabre."""
    J = B.head; h = f.h; vox = lambda m: max(int(round(m / h)), 1); root, waist, rib, nb = J['pelvis'], J['spine'], J['chest'], J['neck']; shR, shL = J['upperR'], J['upperL']; zw = waist[2] + .15
    def layer(lo, hi, off, reg, r=.012, k=0.):
        sl, X = f.box(lo, hi, 0); b = blur(f.d[sl], vox(r)); f.d[sl] = smin(f.d[sl], np.maximum(b - off(X), reg(X)).astype(F), k)
    # sash of wound cords round the waist
    ax = unit(rib - root)
    def sash_off(X): s = dot(X, waist, ax); a = np.arctan2(X[0] - F(waist[0]), -(X[1] - F(waist[1]))); c_ = np.cos((s + F(.010) * a + F(.012) * np.sin(2 * a)) * F(2 * np.pi / .038)); return F(.027) + F(.013) * np.sign(c_) * np.abs(c_) ** F(.5)      # four to five tight bands with sharp grooves between
    def sash_reg(X): s = dot(X, waist, ax) - F(.15); d, _ = seg(X, root, rib + (rib - root)); return np.maximum(np.abs(s + F(.03) * (X[0] - F(waist[0]))) - F(.082), d - F(.40))
    layer(V(-.4, -.5, zw - .2), V(.65, .55, zw + .2), sash_off, sash_reg)
    # ribbon of the order from the right shoulder to the left hip
    p1 = V(shR[0] + .09, 0, nb[2] - .03); p2 = V(waist[0] + .30, 0, zw + .06); n2 = unit(V(-(p2 - p1)[2], 0, (p2 - p1)[0]))
    layer(V(-.35, -.5, zw), V(.6, .2, nb[2]), lambda X: F(.014), lambda X: np.maximum(np.abs(dot(X, p1, n2)) - F(.085), X[1] - F(waist[1] + .04)) + 0 * X[2], r=.006)
    # standing collar of the coat, open under the beard
    c = nb + V(0, -.03, .075); a = np.radians(np.linspace(35, 325, 13)); pts = np.array([c + V(.155 * np.sin(q), -.165 * np.cos(q), .035 * np.cos(q)) for q in a]); f.add(tube(pts, .06, .02, nrm=pts - c, n=4), k=.02)
    # right epaulette: a domed pad, a crescent roll and thick bullion fringe hanging round its outer end
    e0 = shR + V(-.085, .0, .135); tl_ = .18; R = np.array([[np.cos(tl_), 0, np.sin(tl_)], [0, 1, 0], [-np.sin(tl_), 0, np.cos(tl_)]]); f.add(ell(e0 + V(.06, 0, -.008), (.17, .115, .030), R), k=.03)      # the pad lies on the shoulder (tilted more, its inner end stood up like a blade)
    c = e0 + V(-.050, 0, -.045); lo, hi = c - V(.20, .20, .24), c + V(.20, .20, .08); sl, X = f.box(lo, hi, 0); x, y, z = X[0] - F(c[0]), X[1] - F(c[1]), X[2] - F(c[2]); q = np.sqrt((x / F(.135)) ** 2 + (y / F(.145)) ** 2); a = np.arctan2(y, -x)
    rc = np.cos(a * 17); rib_ = F(.011) * np.sign(rc) * np.abs(rc) ** F(.5) * (z < F(-.01));      # separate fringe cords
    d = mx([(q - 1) * F(.135) - rib_, (F(.50) - q) * F(.135), x - F(.04), F(-.165) - F(.010) * np.cos(a * 17 + 1.) - z, z - F(.03)])
    f.d[sl] = smin(f.d[sl], d.astype(F), .012); a = np.radians(np.linspace(-100, 100, 9)); f.add(tube([c + V(-.13 * np.cos(q), .14 * np.sin(q), .008) for q in a], .026, n=4), k=.012)
    # cord with a tassel on the right chest, chain with the order's badge
    g = lambda pts: f.hug(np.array(pts, float), .012)
    pts = g([shR + V(.02, -.16, .06), shR + V(.06, -.24, -.08), shR + V(.09, -.26, -.20)]); f.add(tube(pts, .022, n=4), k=.01); tassel(f, pts[-1] + V(-.036, -.012, -.035), .125, .034); tassel(f, pts[-1] + V(.040, -.012, -.075), .125, .034)
    for i in range(5): c_ = g([V(rib[0] + .005, rib[1] - .30, zw + .13 + i * .105)])[0]; f.add(ell(c_, .024), k=.004)      # the row of buttons down the front
    pts = g([shR + V(.03, -.15, .08), shR + V(.16, -.26, -.10), V(nb[0], nb[1] - .30, nb[2] - .30), V(nb[0] + .16, nb[1] - .28, nb[2] - .13), shL + V(-.08, -.14, .08)])
    f.add(tube(pts, .016, n=6, info=True), k=.008, disp=lambda X, Y, Z, U: .004 * np.cos(U[0] * (2 * np.pi / .05))); f.add(ell(pts[2] + V(0, -.012, -.06), (.05, .025, .06)), k=.012)
    for c_, r_ in ((V(nb[0] + .10, nb[1] - .30, nb[2] - .36), .075), (V(nb[0] - .12, nb[1] - .30, nb[2] - .40), .055)): c_ = g([c_])[0]; f.add(ell(c_, (r_, .02, r_)), k=.008, disp=lambda X, Y, Z, U, c_=c_: .006 * np.cos(8 * np.arctan2(Z - c_[2], X - c_[0])))
    # knot of the sash at the left hip, two cords with tassels
    kx = g([V(waist[0] + .27, waist[1] - .22, zw - .02)])[0]; f.add(ell(kx, (.065, .05, .06)), k=.02)
    for i, (dx, zz) in enumerate(((-.02, 25.40), (.05, 25.27))):
        pts = np.array([kx, kx + V(dx * .5, -.02, -.22), V(kx[0] + dx, kx[1] - .03, zz + .18)]); pts[1:] = f.hug(pts[1:], .03); pts[2, 2] = zz + .18
        f.add(tube(pts, .021, n=5, info=True), k=.008, disp=lambda X, Y, Z, U: .005 * np.cos(U[0] * 90 + 2 * U[1])); tassel(f, pts[-1], .17, .042)
    log('sash, ribbon, epaulette, cords')

def tassel(f, top, L, r, k=.008):
    """A tassel: a knob, a waist and a fringed skirt below it."""
    f.add(ell(top, r * .78), k=k); c = top + V(0, 0, -r * .7); f.add(tube([c, c + V(0, 0, -L)], (r * .72, r * 1.12), info=True), k=k, disp=lambda X, Y, Z, U: .005 * np.cos(U[1] * 9))

def crest(f, pts, r, toward, k=.035, lift=.25, sub=False):
    """A fold: a round ridge (or with sub a valley) along points that are first laid on the surface; r per point; toward: where stray points walk to (one point or one per point)."""
    pts = np.array(pts, float); r = np.broadcast_to(np.asarray(r, float), len(pts)); p = f.hug(pts, 0., toward=np.broadcast_to(np.asarray(toward, float), pts.shape)); g = f.grad(p); g = g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)
    f.add(tube(p + g * (r * lift)[:, None], r, n=5), k=k, sub=sub)

def held(f, B, log=print):
    """What he holds, added after the cloak so that the cloth does not hang round it."""
    J = B.head
    # ---- the charter in his right fist: a roll with the sheet hanging down from it
    w, tl = J['handR'], B.tail['handR']; hd = unit(tl - w); pm = B.G['handR'] @ V(1, 0, 0); pm = unit(pm - hd * (pm @ hd)); pm = pm if pm[1] > 0 else -pm; ax = unit(np.cross(hd, pm)); ax = ax if ax[0] > 0 else -ax
    c = tl + pm * .045 + hd * .02; f.add(tube([c - ax * .19, c + ax * .135], .052), k=.006)
    for e_ in (c - ax * .245, c + ax * .19): f.add(tube([e_, e_ + (c - e_) * .12], .033), k=.004, sub=True); f.add(tube([e_, e_ + (c - e_) * .2], .012), k=.003)      # rolled ends: a hollow with the core in it
    dn = unit(V(0, -.10, -1)); nn = unit(np.cross(ax, dn)); c0 = c - ax * .03 + dn * .265 + nn * .0; SHEET.update(c=c0.tolist(), ax=ax.tolist(), dn=dn.tolist(), nn=nn.tolist()); sl, X = f.box(c0 - .42, c0 + .42, 0); qa, qd, qn = dot(X, c0, ax), dot(X, c0, dn), dot(X, c0, nn)
    qn = qn - F(.03) * (qa / F(.17)) ** 2 + F(.03) * smooth(.08, .20, qd).astype(F) ** 2; d = mx([np.abs(qa) - F(.165), np.abs(qd) - F(.24) - F(.02) * np.cos(qa * F(np.pi / .165)) * (qd > 0), np.abs(qn) - F(.013)]); f.d[sl] = smin(f.d[sl], d.astype(F), .008)
    # ---- sabre under his left hand: pommel, grip, guard with knuckle bow, scabbard down to the ball
    w, tl = J['handL'], B.tail['handL']; hd = unit(tl - w); p0 = w + hd * .15 + V(0, 0, -.075); fwL = B.G['footL'] @ V(0, -1, 0); tip = J['footL'] + fwL * .36 + np.cross(fwL, V(0, 0, 1)) * -.17; tip[2] = DOME['c'][2] + np.sqrt(max(DOME['r'] ** 2 - tip[0] ** 2 - tip[1] ** 2, .01)) - .03; mid = (p0 + tip) / 2 + V(.075, -.02, 0); gd = p0 + unit(mid - p0) * .30      # the tip rests on the ball beside the left toes (201), the scabbard bows outwards
    f.add(ell(p0, (.055, .055, .05)), k=.01); f.add(tube([p0, gd], .032, info=True), k=.006, disp=lambda X, Y, Z, U: .005 * np.cos(U[0] * (2 * np.pi / .035)))
    f.add(ell(gd, (.11, .045, .024)), k=.006); f.add(tube([gd + V(0, -.10, 0), (p0 + gd) / 2 + V(0, -.135, 0), p0 + V(0, -.05, -.01)], .017, n=5), k=.008)
    f.add(tube([gd, mid, tip], (.017, .016, .012), (.031, .029, .021), nrm=V(1, 0, 0), n=8), k=.004)
    for q in (.10, .36, .93): c = gd + (tip - gd) * q + V(.075, -.02, 0) * (1 - (2 * (.5 + (q - .5) * .82) - 1) ** 2) * .9; f.add(ell(c, (.040, .026, .022 if q < .9 else .06)), k=.003)
    pts = np.array([gd + V(.02, -.06, .02), gd + V(.07, -.03, -.16), gd + V(.05, .0, -.30)]); f.add(tube(pts, .016, n=4), k=.006); tassel(f, pts[-1], .12, .032)
    log('scroll, sabre'); import json, pathlib; (pathlib.Path(__file__).resolve().parent / 'cache' / 'king_sheet.json').write_text(json.dumps(SHEET))      # for the lettering in king_tex.py

def skirts(f, B, zw):
    """The open coat's skirts: thin cloth that falls from the waist round hips and back to the knees, cut away in front, so that its hem frames both thighs (242, 201, 212)."""
    J = B.head; h = f.h; vox = lambda m: max(int(round(m / h)), 1); root = J['pelvis']; xs, ys = root[0], root[1] + .03; Z0 = zw - .02; Z1 = min(J['shinL'][2], J['shinR'][2]) + .05; NB = 360; TH = max(.026, 2.4 * h)
    sl, X = f.box(V(xs - .62, ys - .56, Z1 - .06), V(xs + .62, ys + .62, Z0 + .01), 0); x = X[0] - F(xs); y = X[1] - F(ys); zs = f.ax[2][sl[2]].astype(float); rho = np.sqrt(x * x + y * y)[..., 0]; ph = np.arctan2(x, -y)[..., 0]
    ix, iy, iz = np.nonzero((f.d[sl] < 0) & (rho[..., None] < .40)); bn = np.minimum(((ph + np.pi) / (2 * np.pi) * NB).astype(int), NB - 1); hull = np.zeros((len(zs), NB), F); np.maximum.at(hull, (iz, bn[ix, iy]), rho[ix, iy])
    for s_ in (1, -1): hull = np.maximum(hull, np.roll(hull, s_, 1))
    for ax_, r_, md in ((1, 4, 'wrap'), (0, vox(.02), 'edge')):
        for _ in range(2): c = np.cumsum(np.pad(hull, [(r_ + 1, r_) if i == ax_ else (0, 0) for i in (0, 1)], mode=md), ax_, dtype='f8'); n = hull.shape[ax_]; hull = ((np.take(c, range(2 * r_ + 1, 2 * r_ + 1 + n), ax_) - np.take(c, range(n), ax_)) / (2 * r_ + 1)).astype(F)
    D = np.maximum.accumulate(hull[::-1], 0)[::-1]; fb = (ph + np.pi) / (2 * np.pi) * NB - .5; i0 = np.floor(fb).astype(int); tb = (fb - i0).astype(F); i1 = (i0 + 1) % NB; i0 = i0 % NB
    zz = zs[None, None, :]; u = np.clip((Z0 - zz) / (Z0 - Z1), 0, 1); Dk = np.moveaxis(D[:, i0] * (1 - tb) + D[:, i1] * tb, 0, -1); pa = np.abs(ph)[..., None]
    R = Dk + .028 + .065 * u ** 1.3 + .016 * u * np.cos(5.3 * ph[..., None] + 1.) + .010 * u * np.cos(11. * ph[..., None]); e = rho[..., None] - R
    edge = np.radians(np.interp(u, [0, .12, .45, 1], [72., 76., 84., 96.]))      # only tails: from the front nothing of them lies over the hips (242, 288)
    hem = Z1 + .05 * np.cos(3. * ph[..., None] + .5) + .03 * (pa < 2.2)
    d = mx([(np.abs(e) - TH / 2 * (1 - .3 * smooth(.25, 0, zz - hem))) * .8, (edge - pa) * rho[..., None], hem - zz, zz - Z0]); f.d[sl] = smin(f.d[sl], d.astype(F), .010)

def cloak(f, B, log=print):
    """The cloak as cloth that falls: round the body's axis, at every angle and height, it lies 4.5 cm outside the outermost thing above it (shoulder, elbow, forearm) and hangs straight
    down from there, flaring and folding on the way. Where it lies on the body the same surface is made a second time as the blurred body pushed out, which also covers the shoulder tops.
    It runs from its front edge (neck, left chest, left wrist) over the left arm and round the back to its other edge behind the right shoulder and beside the right arm."""
    J = B.head; h = f.h; vox = lambda m: max(int(round(m / h)), 1); nb = J['neck']; root = J['pelvis']; sh, el, wr = J['upperL'], J['foreL'], J['handL']; shR, elR, wrR = J['upperR'], J['foreR'], J['handR']
    xc, yc = root[0] - .04, root[1] + .02; ZH = 24.17; ZT = nb[2] + .12;      # the hem hangs at the low calf (201: 0.35 to 0.45 m above the soles)
    TH = max(.030, 2.4 * h); NB = 720; CL = .034; rad = np.radians
    RIDGE = [(58, 4, .060, 3), (72, 8, .100, -3), (90, 5, .070, 3), (106, 11, .130, -4), (128, 6, .080, 4), (146, 12, .120, -3), (170, 5, .070, 3), (186, 10, .120, -4), (208, 7, .100, 3), (226, 11, .100, -3), (248, 6, .090, -2)]      # folds: where (degrees round him), half width, depth, drift on the way down. Few, broad and unequal, 5 to 12 cm deep (narrower ones read as a curtain; 288; 212: long upright folds down the back)
    sl, X = f.box(V(-1.06, -.84, ZH - .04), V(.98, .88, ZT + .02), 0); x = X[0] - F(xc); y = X[1] - F(yc); z = X[2]; zs = f.ax[2][sl[2]].astype(float)
    rho = np.sqrt(x * x + y * y)[..., 0]; ph = np.mod(np.arctan2(x, -y)[..., 0], 2 * np.pi)      # 0 front, 90 degrees his left, 180 back, 270 his right
    armR = np.minimum(seg(X, shR, elR)[0] - F(.19), seg(X, elR, wrR + (wrR - elR) * .7)[0] - F(.17))
    src = mx([f.d[sl], -armR, z - F(nb[2] + .06) + F(.6) * (F(nb[1]) - X[1])])      # what the cloth lies on: the dressed body without its head and right arm
    ix, iy, iz = np.nonzero(src < 0); bn = np.minimum((ph / (2 * np.pi) * NB).astype(int), NB - 1); hull = np.zeros((len(zs), NB), F); np.maximum.at(hull, (iz, bn[ix, iy]), rho[ix, iy])
    for s_ in (1, -1, 2, -2): hull = np.maximum(hull, np.roll(hull, s_, 1))
    def box(a, r, ax, wrap):
        for _ in range(2): c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], mode='wrap' if wrap else 'edge'), ax, dtype='f8'); n = a.shape[ax]; a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype(F)
        return a
    hull = box(box(hull, NB // 100, 1, True), vox(.02), 0, False); D = np.maximum.accumulate(hull[::-1], 0)[::-1]; D = box(D, NB // 50, 1, True)
    for i in range(1, int(np.searchsorted(zs, sh[2] - .06))): D[i] = np.maximum(D[i], D[i - 1] - F(.5 * (zs[i] - zs[i - 1])))      # from the shoulder down to the elbow and forearm the cloth is stretched, not a ledge
    pw = np.mod(np.arctan2(wr[0] - xc, -(wr[1] - yc)), 2 * np.pi); pe = np.mod(np.arctan2(el[0] - xc, -(el[1] - yc)), 2 * np.pi); PSI0 = pw - rad(3.); deg = np.degrees(ph - PSI0); qw, qe = 3., np.degrees(pe - PSI0); qb = qe + 38
    phi0 = np.interp(zs, [wr[2] - .02, wr[2] + .14, sh[2], nb[2] + .04], [pw - rad(3.), pw - rad(9.), rad(15.), rad(3.)]) + rad(5.) * np.sin(zs * 9.) * (zs < wr[2] - .05); phi1 = np.interp(zs, [25.3, 26.15, 26.55], [rad(274.), rad(262.), rad(216.)])
    st = lambda v, n: (np.floor(v * n) + smooth(.55, 1., v * n - np.floor(v * n))) / n      # a stair: the hem of a hanging edge falls in steps (zigzag folds)
    zl = np.clip(1 - deg / (qb - 8), 0, 1); zr = np.clip((deg + np.degrees(PSI0) - 222) / 40, 0, 1); psi = ph - PSI0
    pd = np.degrees(ph); hang = sum(dp * np.cos(np.clip((pd - a0_) / w_, -1, 1) * np.pi / 2) ** 2 for a0_, w_, dp, _ in RIDGE)      # a fold that stands out also hangs lower: the hem goes up and down
    zhem = (ZH + .26 * st(zl, 4) + .30 * st(zr, 3) + (.03 * np.sin(psi * 7. + 1.) - 1.1 * hang + .05) * (zl == 0) * (zr == 0)).astype(F); zsup = np.interp(deg, [0, qw, qe, qb], [wr[2], wr[2], el[2], 26.35]); ztop = np.interp(deg, [0, qw, qw + 8], [wr[2] + .05, wr[2] + .07, ZT]).astype(F)      # in front of the elbow the sheet starts on the forearm
    right = smooth(205., 250., np.degrees(ph)); fb = ph / (2 * np.pi) * NB - .5; i0 = np.floor(fb).astype(int); tb = (fb - i0).astype(F); i1 = (i0 + 1) % NB; i0 = i0 % NB
    out = np.empty((rho.shape[0], rho.shape[1], len(zs)), F); ang = np.empty_like(out); fo = np.empty_like(out); p = psi[..., None]; ed = np.maximum(zl, zr)[..., None]; r3 = rho[..., None]
    for k0 in range(0, len(zs), 48):
        k1 = min(k0 + 48, len(zs)); zz = zs[k0:k1][None, None, :]; u = np.clip((26.6 - zz) / (26.6 - 24.03), 0, 1); Dk = np.moveaxis(D[k0:k1][:, i0] * (1 - tb) + D[k0:k1][:, i1] * tb, 0, -1)
        flare = u * (.035 + .07 * right[..., None]) + .02 * right[..., None] * np.clip(u * 5, 0, 1); amp = np.clip((zsup[..., None] - zz) / .32, 0, 1) ** 1.1
        q3 = 17. * p + 1.5 * zz; fold = amp * .024 * ed * np.cos(q3) - .012 * amp; slope = amp * .41 * ed * np.sin(q3)
        for i_, (a0_, w_, dp, dr) in enumerate(RIDGE): xr = np.clip((pd[..., None] - a0_ - dr * (u - .4) * 1.6) / w_, -1, 1); g_ = amp * dp * (.8 + .2 * np.sin(2.6 * zz + i_)) * (1 if i_ % 3 == 0 else smooth(.22, .6, u) if i_ % 3 == 1 else 1 - .85 * smooth(.5, .85, u)); fold = fold + g_ * np.cos(xr * np.pi / 2) ** 2; slope = slope + g_ * np.abs(np.sin(xr * np.pi)) * (90. / w_)
        slope = slope / np.maximum(r3, .2)
        al = np.arctan2(zz - (wr[2] + .05), (p - rad(qw)) * r3 + .08); dw = np.hypot(zz - wr[2], (p - rad(qw)) * r3)      # above the forearm the cloth is pulled up: folds fan out from the wrist
        fold = fold + (.022 * np.cos(13. * al + 1. + 2. * dw) + .008 * np.cos(29. * al + 4. * dw)) * smooth(.10, .30, dw) * (1 - smooth(.8, 1.3, dw)) * smooth(.15, .45, np.sin(al)) * smooth(zsup[..., None] - .02, zsup[..., None] + .28, zz) * (1 - smooth(qb - 12, qb + 10, deg))[..., None]
        fo[..., k0:k1] = fold; R = np.maximum(Dk + .022, Dk + CL + flare + fold); e = r3 - R; th = TH / 2 * np.minimum(np.sqrt(1 + slope ** 2), 3.4); a0 = phi0[k0:k1][None, None, :]; a1 = phi1[k0:k1][None, None, :]; pp = ph[..., None]      # th: a steep fold would come out thin, measured along the radius
        band = .03 * np.exp(-(((pp - a0) * r3) / .075) ** 2) * smooth(wr[2], wr[2] + .20, zz)      # the turned-over band along the front edge
        ang[..., k0:k1] = np.maximum(a0 - pp, pp - a1) * r3
        out[..., k0:k1] = mx([np.maximum(e - th - band, -e - th) * .75, ang[..., k0:k1], zhem[..., None] - zz, zz - ztop[..., None]])
    topR = np.where(X[0] < F(nb[0] - .02), z - F(shR[2] + .05) - F(.25) * (X[0] - F(shR[0])), F(-1)) + 0 * X[1]; out = np.maximum(out, topR)      # on his right the cloak's top edge runs from the collar down behind the shoulder: nothing stands up over the epaulette
    log('cloak sheet'); b = blur(src, vox(.03))
    wm = (smooth(el[2] - .14, el[2] + .12, zs)[None, None, :] * (1 - smooth(rad(120.), rad(150.), ph)[..., None] * (1 - smooth(sh[2] - .40, sh[2] - .05, zs)[None, None, :]))).astype(F)      # it thins out towards its lower edge, under the sheet (no ledge), and behind already below the shoulder blades (no lumps)
    man = mx([b - (F(.055) + np.clip(fo, -.035, .07)) * wm, ang, F(el[2] - .14) - z, topR]); del b, ang, fo, wm
    f.d[sl] = smin(f.d[sl], smin(man, out, .06), .012); log('mantle')

def drape_left(f, B, log=print):
    """The cloak on his left as in 215 and 288: wound over the forearm, a heavy bunch hanging under it with nested loops, long folds from the shoulder that run together at the
    forearm, and below the bunch pipe folds of unequal length (a zigzag hem). All as ridges laid on the calm mass, the highest wins."""
    J = B.head; S, E, W = J['upperL'], J['foreL'], J['handL']; M = (E + W) / 2; ua = unit(E - S); back = unit(V(0, 1, 0) - ua * ua[1]); out = np.cross(back, ua); out = out if out[0] > 0 else -out
    f.add(tube([E + V(.05, .08, -.08), M + V(.09, .0, -.19), W + V(.05, .05, -.13)], (.15, .19, .12), (.10, .125, .095), nrm=V(1, 0, 0), n=6), k=.06)      # the bunch
    for i, (sag, r) in enumerate(((.09, .028), (.17, .036), (.26, .042), (.36, .036))):      # loops from the wrist round the outside and up to the elbow
        t = np.linspace(0, 1, 9); a = W + V(.0, -.02 + .02 * i, .07 - .01 * i); b = E + V(.08, .03 * i, .04 - .04 * i)
        pts = a + (b - a) * t[:, None] + V(.16, -.03, 0) * (np.sin(np.pi * t) ** .7)[:, None] + V(0, 0, -1) * (sag * np.sin(np.pi * t ** .8) ** .9)[:, None]
        crest(f, pts, r * (1 - .4 * (2 * t - 1) ** 2), M + V(.06, 0, -.16), k=.03)
    for i, (a_, r, te) in enumerate(((-1.25, .028, .80), (-.75, .040, .62), (-.2, .032, .42), (.35, .044, .22), (.95, .034, .02))):      # from the shoulder to the forearm: front ... outside ... behind
        c = lambda q: out * np.cos(q) + back * np.sin(q); e_ = E + (W - E) * te; p = [S + V(0, 0, .05) + c(a_) * .13, S + (E - S) * .5 + c(a_ * .85) * .20, E + (e_ - E) * .5 + (S - E) * .12 + c(a_ * .6) * .20, e_ + V(.05, 0, .07)]
        crest(f, p, (r * .5, r, r, r * .7), [S, (S + E) / 2, E, e_], k=.035)
    for i, (ty, zb, r) in enumerate(((.02, 24.66, .050), (.27, 24.42, .070), (.52, 24.30, .058), (.78, 24.52, .078), (1.05, 24.36, .062))):      # pipe folds under the bunch
        top = W + (E - W) * ty + V(.10, 0, -.28); bot = V(top[0] + .03, top[1] + .025 * (i - 2), zb); p = np.array([top, (top + bot) / 2 + V(.02 * (-1) ** i, 0, 0), bot])
        crest(f, p, (r * .45, r * .8, r), np.column_stack([np.full(3, .30), np.full(3, .15), p[:, 2]]), k=.03, lift=.6)
    log('drape on the left')

def head(fh, B, X, log=print):
    """Hair, beard and moustache as curly masses on the fine head, and the laurel wreath. Head axes: q = (to his left, back, up) from the middle between the eyes."""
    G = B.G['head']; E = (B.mark['eyeR'] + B.mark['eyeL']) / 2; q = [dot(X, E, G[:, i]) for i in range(3)]; M = {k: (v - E) @ G for k, v in B.mark.items()}; W = lambda p: E + G @ np.asarray(p, float)
    # eyes read from the square: a deep hollow under a heavy brow, the lids as an almond in it
    for sg, e in ((1, M['eyeL']), (-1, M['eyeR'])):
        s0 = fh.hug(np.array([W(e + V(0, -.05, 0))]), 0.)[0]; bp = [W(e + V(sg * a, -.05, c)) for a, c in ((-.040, .030), (-.005, .044), (.040, .034))]; bp = fh.hug(np.array(bp), .001)
        fh.add(ell(s0 + G @ V(0, .012, .002), (.043, .030, .024), G), k=.012, sub=True); fh.add(ell(s0 + G @ V(0, .040, 0), (.030, .024, .021), G), k=.003); fh.add(ell(s0 + G @ V(-.003 * sg, .016, .001), .010), k=.002, sub=True)
        fh.add(tube([s0 + G @ V(-.033, .024, .003), s0 + G @ V(0, .011, .019), s0 + G @ V(.033, .024, .003)], .0065, n=5), k=.003); fh.add(tube([s0 + G @ V(-.031, .024, -.004), s0 + G @ V(0, .017, -.017), s0 + G @ V(.031, .024, -.004)], .005, n=5), k=.003); fh.add(tube(bp, (.010, .015, .007), (.009, .012, .006), nrm=G @ V(0, -1, 0), n=5), k=.012)
    for sg in (1, -1): fh.add(ell(W(M['tip'] + V(sg * .048, .032, .034)), (.022, .030, .074), G), k=.016, sub=True)      # the nose a quarter narrower
    b = blur(fh.d, 3); sub, chin, men = M['sub'], M['chin'], M['men']; nz = noise(X, .09, 5)
    near = (np.abs(fh.d) < .09) & (q[2] > -.45); P_ = np.stack([np.broadcast_to(q[i], fh.d.shape)[near] for i in range(3)], -1)
    def curls(size, seed, st=1.): a = np.zeros(fh.d.shape, F); a[near] = knobs(P_ / [1, 1, st], size, seed); return a
    curl = F(.016) * curls(.036, 5) + F(.007) * curls(.019, 6) + F(.004) * nz      # short thick curls (212, 242, 288)
    lockb = F(.015) * curls(.030, 8, 1.3) + F(.008) * curls(.017, 9) + F(.004) * nz      # beard: full curls drawn a little downwards
    hl = np.interp(q[1], [0, .08, .13, .20, .26, .34], [.100, .095, .03, -.07, -.12, -.17]).astype(F)      # hairline: over the brow, down past the temple, over the ear, short at the nape (it must not hang to the shoulders)
    w = (smooth(0, .03, q[2] - hl) * smooth(.33, .27, np.sqrt(q[0] ** 2 + (q[1] - F(.16)) ** 2 + (q[2] - F(.06)) ** 2))).astype(F); thick = F(.034) - F(.024) * smooth(.10, .23, q[2]).astype(F)      # thinner over the crown (201: the eye line lies only 6.5 % under the top)
    fh.d = smin(fh.d, fh.d + (b - fh.d) * w - (thick + curl) * w, .012)      # the mass thins out to nothing at the hairline: no ledge, and the bare face keeps its own form
    bz = np.interp(q[1], [-.02, .05, .12, .17, .21], [sub[2] - .035, -.11, -.07, -.02, .02]).astype(F)      # beard: below this line, from the ear down the cheek to the corner of the mouth
    w = (smooth(0, .075, bz - q[2]) * smooth(men[2] - .17, men[2] - .09, q[2]) * smooth(.27, .21, q[1]) * smooth(.21, .17, np.abs(q[0]))).astype(F); fh.d = smin(fh.d, fh.d + (b - fh.d) * w - (F(.024) + lockb) * w, .012)      # only on cheeks, jaw and chin, not down the neck
    sl, Xb = fh.box(W(men) - .4, W(men) + .4, 0); c = W(V(0, .02, -.215))
    d = ell(c, (.14, .115, .135), G)[2](*Xb) - (lockb * F(1.2))[sl]; fh.d[sl] = smin(fh.d[sl], d.astype(F), .03)      # the beard's block under the chin
    for sg in (1, -1): fh.add(tube([W(V(sg * .012, -.074, -.118)), W(V(sg * .060, -.064, -.134)), W(V(sg * .108, -.030, -.188))], (.026, .032, .014), n=5), k=.006, disp=lambda X_, Y_, Z_, U: F(-.010) * noise([X_, Y_, Z_], .035, 7))
    fh.add(ell(W(V(0, -.068, -.158)), (.056, .026, .010), G), k=.006, sub=True)      # the mouth: a dark line that parts the moustache from the beard
    # laurel wreath: separate leaves in two overlapping rows, hardly wider than the head (212, 242, 288). No band.
    a_, b_, yc_ = .176, .216, .160; ring = lambda th, sg, up=0.: V(sg * a_ * np.sin(th), yc_ - b_ * np.cos(th), .112 + up + .03 * np.cos(th)); rng = np.random.default_rng(4)
    # Each leaf lies flat on the head, its tip towards the back over the root of the next one; the tip bends in with the head's curve, so nothing stands out of the outline.
    # Each leaf lies nearly flat on the head and points to the back; the upper row slants a little up, the lower one a little down, the tips are drawn in, so nothing stands out of the outline.
    for sg in (1, -1):
        for i, (dg, row) in enumerate([(3 + 15.5 * k, -1) for k in range(11)] + [(9 + 15.5 * k, 1) for k in range(11)]):
            L = .098 * rng.uniform(.85, 1.1); rise = row * (.034 + rng.uniform(-.010, .010)); g_ = lambda t: ring(np.radians(dg) + t * L / .20, sg, .006 * row + t * rise); p = [g_(t) for t in (0, .5, 1.)]; n_ = [unit(V(a[0] / a_ ** 2, (a[1] - yc_) / b_ ** 2, 6. * row)) for a in p]
            c_ = [p[0] - n_[0] * .006, p[1] + n_[1] * .014, p[2] + n_[2] * .030]; nl = unit(G @ (n_[1] + V(0, 0, rng.uniform(-.25, .25)))); fh.add(tube([W(a) for a in c_], (.008, .0215, .004), (.006, .006, .004), nrm=nl, n=6), k=.0015); fh.add(tube([W(c_[0] + n_[0] * .005), W(c_[1] + n_[1] * .006), W(c_[2])], .0035, n=4), k=.002)      # with a midrib
    log('head')
