# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Duke of Terceira, bronze on the pedestal of pink.py: marshal's tunic, boots, sash, cords, cocked hat under his left arm, sabre, a tube in his right hand. No cloak (photos c244, c478, c484, c485, c158, c159).
Made as King Pedro (parts/monument/king.py, imported, never changed): posed CC0 body -> distance field -> clothes sculpted on it here -> mesh, bake, paint. One step per call, from the project folder:
  B="python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/cais_do_sodre/duke.py --"
  $B body        cache/duke/king_body.npz (20 s)          uv run -q --with numpy --with pillow python parts/cais_do_sodre/duke.py look <out.jpg> [names]      grey views of the dressed field, no Blender
  $B mesh bake   the light mesh and its masks (6 min)      uv run -q --with numpy --with pillow python parts/cais_do_sodre/duke.py paint                        tex/duke{,_n,_orm}.webp, cache/duke/duke.npz (10 s)
  $B far         cache/duke/duke_far.npz (after paint)     build.py -- --only duke, then tools/render.py -- --parts cais_do_sodre/cache/duke ...          Blender pictures on the pedestal
build.py calls pieces(). Own frame: metres, x = his left, he faces -y, z 0 = top of the stone; files keep the king's names because his code writes them."""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; KING = HERE.parent / 'monument'; sys.path.insert(0, str(KING)); sys.dont_write_bytecode = True
CACHE = HERE / 'cache/duke'; TEX = HERE / 'tex'
import king_form as KF
from king_form import Body, blur, dot, knobs, mx, noise, seg, smin      # noqa: F401  (Body is read by king.py)
from sdf import F, Field, V, ell, smooth, tube, unit      # noqa: F401
# what king.py reads from its form module
Z_SOLE, Z_PLATE, Z_TOP = .19, 0., 3.24      # soles, stone, top of the hair: 3.05 m tall (cameras fitted to the pedestal in c484, c159, c478, c244)
LO, HI, H = V(-.86, -.98, -.03), V(.84, .74, 3.30), .0055
HEAD_R, HH, BAND = .36, .0026, .14
DOME = dict(c=V(0, 0, Z_SOLE - 1000), r=1000., top=Z_SOLE)      # flat ground for the king's feet solver
BASE, EDGE = .585, .115      # half width of the bronze plate, height of its straight edge
POSE = dict(
    pelvis=dict(yaw=-6, tilt=-8, pitch=-1), spine=dict(yaw=-4, tilt=0, pitch=-3), chest=dict(yaw=-3, tilt=2, pitch=-6), neck=dict(yaw=-13, tilt=0, pitch=6), head=dict(yaw=-24, tilt=0, pitch=5),
    root=(.005, .020), ankleL=(.070, .038), toeL=14, ankleR=(-.150, -.068), toeR=-22, straight=.994,
    wristR=(-.285, -.045, .845), poleR=(-.35, 1, .2), handR=(.0, .28, -1), palmR=(1, -.10, .0), curlR=(1.0, 1.25, .9), thumbR=(.9, .6),
    wristL=(.240, -.160, .960), poleL=(1, .60, -.35), handL=(-.60, -.70, -.40), palmL=(-.45, .30, -.80), curlL=(.75, .95, .7), thumbL=(.5, .5),
    fat=dict(pelvis=(.86, .92), spine=(.84, .92), chest=(.91, .98), thigh=(.88, .92), clav=(.92, .95), upper=(.88, .90)), long=dict(shinL=1.05, shinR=1.075, thighR=1.05), grow=.95, centre=(-.045, .0),
    face=dict(nose=1., big=1.15, brow=.005, socket=.005, bone=.004, hollow=.006, long=.002, low=.003, fold=.003))

def form(B, log=print):
    f, fh = B.f, B.fh
    for g in (f, fh): g.n = np.array(g.d.shape); g.ax = [q[:n] for q, n in zip(g.ax, g.n)]      # rounding in Body can count one voxel too many
    h = f.h; J = B.head; bd = f.d.copy(); vox = lambda m: max(int(round(m / h)), 1); tall = Z_TOP - Z_SOLE; at = lambda q: Z_SOLE + q * tall      # share of his height -> z
    sh = {t: J['upper' + t] for t in 'LR'}; el = {t: J['fore' + t] for t in 'LR'}; wr = {t: J['hand' + t] for t in 'LR'}; kn = {t: J['shin' + t] for t in 'LR'}; an = {t: J['foot' + t] for t in 'LR'}; hipj = {t: J['thigh' + t] for t in 'LR'}
    root, rib, nb = J['pelvis'], J['chest'], J['neck']; zw, zh = at(.640), at(.445); cx = lambda z: np.interp(z, [root[2], rib[2], nb[2]], [root[0], rib[0], nb[0]]); cy = lambda z: np.interp(z, [root[2], rib[2], nb[2]], [root[1], rib[1], nb[1]])
    f.d = np.maximum(f.d, (F(max(an['L'][2], an['R'][2]) - .02) - f.ax[2])[None, None, :]); bd = f.d.copy()      # the bare feet go: shoes stand in their place
    def put(sl, d, k=0.): f.d[sl] = smin(f.d[sl], d.astype(F), k)
    def layer(lo, hi, off, reg, r=.010, k=0.): sl, X = f.box(lo, hi, 0); b = blur(f.d[sl], vox(r)); put(sl, np.maximum(b - off(X), reg(X)), k)
    # ---- breeches: tight cloth over blurred legs
    lo, hi = V(-.50, -.60, min(kn['L'][2], kn['R'][2]) - .15), V(.52, .45, zw); sl, X = f.box(lo, hi, 0); b = blur(bd[sl], vox(.024)); reg = seg(X, root + V(0, 0, .22), root)[0] - F(.27); off = F(.008) + F(.004) * noise(X, .11, 41)
    for t in 'LR':
        u = unit(kn[t] - hipj[t]); d_, _ = seg(X, hipj[t], kn[t] + u * .1); reg = np.minimum(reg, d_ - F(.19)); s = dot(X, hipj[t], u); fw = B.G['thigh' + t] @ V(0, -1, 0); n = 1 if t == 'L' else -1
        off += F(.0035) * np.cos((s * F(1.) + F(.55 * n) * X[0]) * F(2 * np.pi / .085) + F(3) * noise(X, .2, 43)) * (d_ < .19) * smooth(.05, .20, s).astype(F)      # slanting pull folds down the thigh
        Lk = np.linalg.norm(kn[t] - hipj[t]); cr = np.sin(s * F(2 * np.pi / .064) + F(4.5) * noise(X, .12, 45 + n) + F(7. * n) * X[0]); off += F(.0060) * np.sign(cr) * np.abs(cr) ** F(.7) * (d_ < .19) * smooth(Lk - .52, Lk - .30, s).astype(F) * np.clip(F(.75) + F(.6) * noise(X, .16, 47 + n), .2, 1.2)      # crushed rings of cloth above the knee, where the boot holds it (c484)
    put(sl, mx([b - off, reg])); del b, reg, off
    # ---- tunic: trunk and sleeves
    lo, hi = V(-.72, -.55, min(wr['L'][2], wr['R'][2]) - .06), V(.80, .55, nb[2] + .09); sl, X = f.box(lo, hi, 0); trunk = np.maximum(bd[sl], X[2] - F(nb[2] + .05)); trunk = smin(trunk, ell(rib + V(0, -.07, .19), (.215, .135, .22))[2](*X), .09); b = blur(trunk, vox(.018)); del trunk
    reg = F(zw - .05) - X[2] + 0 * X[0] * X[1]; off = np.full(b.shape, .024, F); front = smooth(0, -.06, X[1] - F(rib[1])).astype(F); lx = X[0] - F(rib[0])
    off += F(.006) * np.cos((X[2] - F(.35) * lx) * F(2 * np.pi / .058) + F(2.5) * noise(X, .16, 51)) * front * smooth(.02, .13, lx).astype(F) * smooth(zw + .33, zw + .16, X[2]).astype(F)      # creases from his left armpit to the waist (c484)
    for t in 'LR':
        du, tu = seg(X, sh[t], el[t]); df, tf = seg(X, el[t], wr[t]); e = unit(wr[t] - el[t]); cut = dot(X, wr[t], e) + F(.004); arm = np.minimum(du - F(.17), df - F(.145)); reg = np.minimum(reg, np.maximum(arm, cut)); isarm = (arm < 0) & ((tu > .30) | (df < .13))
        sleeve = F(.021) + F(.0065) * np.cos(dot(X, el[t], unit(el[t] - sh[t])) * F(2 * np.pi / .075) + F(3.) * noise(X, .13, 52)) * smooth(.95, .15, np.abs(tu - 1) * 1.6).astype(F) + F(.004) * noise(X, .07, 53)
        de = np.sqrt(sum((X[i] - F(el[t][i])) ** 2 for i in range(3))); sleeve = sleeve + F(.009) * np.cos(de * F(2 * np.pi / .050) + F(1.)) * np.exp(-(de / F(.12)) ** 2)
        cuff = (df < .145) & (tf > .70) & (tf < 1.2); sleeve = np.where(cuff, F(.026) + F(.019) * np.minimum(np.abs(noise(X, .028, 32)), F(.6)), sleeve); off = np.where(isarm, sleeve.astype(F), off)
    # the front: an embroidered pointed flap in the middle and the coat's own edge running from it to his left hip (c484)
    z = X[2]; zap = zw + .10; flap = np.minimum((z - F(zap)) * F(.66) - np.abs(lx + F(.03)) * F(.75), F(nb[2] - .02) - z); flap = np.minimum(flap, F(.17) - np.abs(lx + F(.03))); off += front * (F(.013) * smooth(0, .006, flap).astype(F) + F(.022) * np.minimum(np.abs(noise(X, .034, 31)), F(.5)) * (flap > .012))
    edge = (z - F(zw)) * F(.80) + (lx - F(.20)) * F(.60); off += front * F(.014) * smooth(0, .006, edge).astype(F) * (z > zw) * smooth(-.09, -.05, lx).astype(F)
    put(sl, np.maximum(b - off, reg)); del b, reg, off, arm, sleeve, front, flap, edge
    log('trunk'); skirt(f, B, zw, zh)
    # sash: three wound bands
    ax = unit(rib - root); c0 = V(cx(zw), cy(zw), zw)
    def bands(X): s = dot(X, c0, ax); c_ = np.cos((s + F(.006) * np.sin(3 * np.arctan2(X[0] - F(c0[0]), F(c0[1]) - X[1]))) * F(2 * np.pi / .038)); return F(.014) + F(.007) * np.sign(c_) * np.abs(c_) ** F(.6)
    layer(V(-.36, -.42, zw - .13), V(.42, .36, zw + .13), bands, lambda X: np.maximum(np.abs(dot(X, c0, ax)) - F(.056), seg(X, root, rib + ax * .2)[0] - F(.31)))
    for t in 'LR': boot(f, B, bd, t, blur, vox, log)
    # ---- collar, epaulettes, shoulder boards
    c = J['head'] + V(.004, -.042, -.030); a = np.radians(np.linspace(13, 347, 19)); pts = np.array([c + V(.128 * np.sin(q), -.142 * np.cos(q), -.020 * np.cos(q)) for q in a]); f.add(tube(pts, .054, .013, nrm=pts - c, n=4), k=.012, disp=lambda X, Y, Z, U: F(-.015) * np.minimum(np.abs(noise([X, Y, Z], .026, 35)), F(.5)))
    for t, g in (('L', 1), ('R', -1)): epaulette(f, sh[t], nb, g)
    chest(f, B, zw); log('epaulettes, cords, medals')
    hat(f, B); held(f, B); log('hat, sabre, tube')
    # ---- the bronze ground: a square plate with a rough mound
    sl, X = f.box(V(-.62, -.62, -.03), V(.62, .62, Z_SOLE + .03), 0); e = F(BASE) - np.maximum(np.abs(X[0]), np.abs(X[1])); top = F(EDGE) + F(Z_SOLE + .010 - EDGE) * smooth(0, .26, e).astype(F) + (F(.010) * noise([X[0], X[1], F(1.) + 0 * X[0]], .11, 61) + F(.004) * noise([X[0], X[1], F(1.) + 0 * X[0]], .035, 62)) * smooth(0, .05, e).astype(F)
    put(sl, mx([(X[2] - top) * F(.9), -e, F(-.012) - X[2]]), .010)
    # ---- the fine head, with whatever of the figure reaches into its box
    sl, X = fh.box(fh.lo, fh.lo + fh.h * (fh.n - 1), 0); c = fh.lo + fh.h * (fh.n - 1) / 2; g = np.empty(fh.n, F)
    for i in range(0, fh.n[0], 16): g[i:i + 16] = f.at(np.stack(np.broadcast_arrays(X[0][i:i + 16], X[1], X[2]), -1).reshape(-1, 3)).reshape(-1, fh.n[1], fh.n[2])
    far = np.sqrt(sum((X[i] - F(c[i])) ** 2 for i in range(3))); g += F(.02) * (1 - smooth(.10, .16, far)).astype(F); head(fh, B, X); fh.d = np.minimum(fh.d, g); log('head'); return f, fh

def skirt(f, B, zw, zh):
    """The tunic's skirt: cloth that hangs from the waist over the hips to mid-thigh, open below; his left front lies over the right (edge at 27 degrees to his right); box pleats behind. After skirts() of king_form.py."""
    J = B.head; h = f.h; root = J['pelvis']; xs, ys = root[0], root[1] + .01; NB = 360; TH = max(.023, 2.4 * h); vox = lambda m: max(int(round(m / h)), 1)
    sl, X = f.box(V(xs - .50, ys - .50, zh - .09), V(xs + .50, ys + .50, zw + .01), 0); x = X[0] - F(xs); y = X[1] - F(ys); zs = f.ax[2][sl[2]].astype(float); rho = np.sqrt(x * x + y * y)[..., 0]; ph = np.arctan2(x, -y)[..., 0]
    arms = mx([-(seg(X, J['fore' + t], J['hand' + t] + unit(J['hand' + t] - J['fore' + t]) * .22)[0] - F(.105)) for t in 'LR'])
    ix, iy, iz = np.nonzero((np.maximum(f.d[sl], arms) < 0) & (rho[..., None] < .33)); bn = np.minimum(((ph + np.pi) / (2 * np.pi) * NB).astype(int), NB - 1); hull = np.zeros((len(zs), NB), F); np.maximum.at(hull, (iz, bn[ix, iy]), rho[ix, iy])
    for ax_, r_, md in ((1, 8, 'wrap'), (0, vox(.02), 'edge')):
        for _ in range(2): c = np.cumsum(np.pad(hull, [(r_ + 1, r_) if i == ax_ else (0, 0) for i in (0, 1)], mode=md), ax_, dtype='f8'); n = hull.shape[ax_]; hull = ((np.take(c, range(2 * r_ + 1, 2 * r_ + 1 + n), ax_) - np.take(c, range(n), ax_)) / (2 * r_ + 1)).astype(F)
    D = np.maximum.accumulate(hull[::-1], 0)[::-1]; fb = (ph + np.pi) / (2 * np.pi) * NB - .5; i0 = np.floor(fb).astype(int); tb = (fb - i0).astype(F); i1 = (i0 + 1) % NB; i0 = i0 % NB; zz = zs[None, None, :]; u = np.clip((zw - zz) / (zw - zh), 0, 1); p = ph[..., None]
    back = smooth(1.7, 2.3, np.abs(p)); w = u ** 1.2
    R = np.moveaxis(D[:, i0] * (1 - tb) + D[:, i1] * tb, 0, -1) + .010 + .032 * w + w * (.0045 * np.cos(4.3 * p + 1. + 1.5 * u) + .004 * np.cos(9. * p + 2.) * smooth(.6, 1.2, np.abs(p)) + .020 * back * np.cos(13. * p)) + .014 * smooth(0, .02, p + .47) * (p < 2.2)      # the last term: the overlapping front
    R = R + F(.009) * noise([X[0], X[1], X[2] * F(.6)], .13, 71); e = rho[..., None] - R; hem = zh + .025 * smooth(1.2, 0, np.abs(p)) - .035 * back + .006 * np.cos(5 * p)
    d = mx([(np.abs(e) - TH / 2) * .85, hem - zz, zz - zw]); f.d[sl] = smin(f.d[sl], d.astype(F), .008)

def boot(f, B, bd, t, blur, vox, log):
    """Riding boot: a stiff smooth shaft over the knee, higher in front, an edge at mid-calf and below it five to seven heavy rings of soft leather (c484, c478)."""
    J = B.head; K_, A, Hj = J['shin' + t], J['foot' + t], J['thigh' + t]; g = 1 if t == 'L' else -1; u = unit(A - K_); u2 = unit(K_ - Hj); fw = B.G['foot' + t] @ V(0, -1, 0); fl = unit(V(fw[0], fw[1], 0)); side = unit(np.cross(u, fw)); fr = np.cross(side, u); L = np.linalg.norm(A - K_)
    toe = A + fl * .272; toe[2] = Z_SOLE + .040; heel = A - fl * .070; heel[2] = Z_SOLE + .050; mid = A + fl * .085; mid[2] = Z_SOLE + .054
    lo = np.minimum(np.minimum(K_, toe), heel) - .24; hi = np.maximum(np.maximum(K_, toe), heel) + .24; lo[2] = Z_SOLE - .02; sl, X = f.box(lo, hi, 0); ds, _ = seg(X, K_, A); dt, _ = seg(X, K_ - u2 * .25, K_); s = dot(X, K_, u)
    b = blur(smin(bd[sl], ell(K_ + u * L * .22 - fr * .012, (.086, .090, .26), np.stack([side, fr, u], 1))[2](*X), .05), vox(.024)); b = smin(b, tube([K_ - unit(u + u2) * .16, K_ + u * L * .10, K_ + u * L * .50], (.080, .077, .064))[2](*X), .03); n = unit(unit(u + u2) + .30 * fr); top = dot(X, K_ - unit(u + u2) * .115, n)      # > 0 below the slanting upper edge
    ang = np.arctan2(dot(X, K_, side), dot(X, K_, fr)); soft = smooth(.47 * L, .53 * L, s).astype(F) * (1 - smooth(L - .05, L + .03, s).astype(F)); nz = noise(X, .13, 3 + g); cr = np.sin(s * F(2 * np.pi / .072) + F(3.) * nz + F(1.9) * np.sin(ang + F(1.3 * g))); cr = np.sign(cr) * np.abs(cr) ** F(.7)
    off = F(.030) - F(.004) * soft + soft * (F(.002) + F(.0155) * cr * np.clip(F(.6) + F(1.1) * noise(X, .11, 9 + g), .15, 1.1)) + F(.011) * np.exp(-((top - F(.014)) / F(.011)) ** 2) + F(.004) * np.exp(-((s - F(.46 * L)) / F(.010)) ** 2) + F(.003) * noise(X, .06, 5 + g)
    f.d[sl] = smin(f.d[sl], np.maximum(b - off, np.maximum(-top, np.maximum(np.minimum(ds, dt) - F(.21), s - F(L + .035)))).astype(F), 0)
    f.add(tube([heel, mid, toe], (.062, .072, .058), (.062, .062, .040), nrm=V(0, 0, 1), n=5), k=.03); f.add(tube([A + V(0, 0, .04), A + fl * .02 + V(0, 0, -.05), mid + V(0, 0, .02)], (.066, .066, .058), n=5), k=.04); f.add(tube([heel + V(0, 0, -.032), mid + V(0, 0, -.036), toe + fl * .006 + V(0, 0, -.028)], (.064, .074, .060), .011, nrm=V(0, 0, 1), n=5), k=.004)

def epaulette(f, s, nb, g):
    """A domed pad with a crescent roll and thick bullion cords hanging round its outer end, and the board that runs from it to the collar."""
    e0 = s + V(g * .052, .0, .108); c = e0 + V(g * .026, 0, -.018); f.add(ell(e0 + V(-g * .030, 0, 0), (.100, .090, .026)), k=.012); f.add(tube([e0, (e0 + nb) / 2 + V(0, .0, .066), nb + V(g * .115, .01, .055)], .042, .013, nrm=V(0, 0, 1), n=5), k=.008)
    lo, hi = c - V(.17, .17, .20), c + V(.17, .17, .06); sl, X = f.box(lo, hi, 0); x, y, z = (X[0] - F(c[0])) * g, X[1] - F(c[1]), X[2] - F(c[2]); q = np.sqrt((x / F(.100)) ** 2 + (y / F(.130)) ** 2); a = np.arctan2(y, x)
    rib = F(.015) * (np.abs(np.cos(a * 8)) ** F(.6) - F(.5)) * (F(.72) + F(.28) * np.cos(z * F(2 * np.pi / .020))) * (z < F(-.012)); d = mx([(q - 1) * F(.100) - rib - F(.10) * np.clip(-z, 0, .2), (F(.50) - q) * F(.100), -x - F(.035), F(-.135) - F(.006) * np.cos(a * 16) - z, z - F(.018)])
    f.d[sl] = smin(f.d[sl], d.astype(F), .008); a = np.radians(np.linspace(-112, 112, 11)); f.add(tube([c + V(g * .104 * np.cos(q), .134 * np.sin(q), .006) for q in a], .019, n=4, info=True), k=.006, disp=lambda X, Y, Z, U: F(.003) * np.cos(U[0] * F(2 * np.pi / .022) + U[1]))

def chest(f, B, zw):
    """Cords from the right shoulder, their two metal ends, orders on his left breast."""
    J = B.head; nb = J['neck']; sR = J['upperR']; cy0 = nb[1] - .30; P = lambda x, z: V(nb[0] + x, cy0, nb[2] + z); hug = lambda pts, o: f.hug(np.array(pts, float), o, toward=nb + V(0, .02, -.25))
    braid = lambda X, Y, Z, U: F(.0055) * np.cos(U[0] * F(2 * np.pi / .034)) * np.cos(U[1]) + F(.003) * np.cos(U[0] * F(4 * np.pi / .034))
    o = lambda *a: np.array(a, float); a0 = P(-.075, .00)
    outer = hug([a0, P(-.150, -.095), P(-.205, -.215)], .014); loop = [*outer, sR + o(-.045, -.155, -.225), sR + o(-.130, -.085, -.215), sR + o(-.150, .000, -.130)]      # the loop hangs clear of the arm
    inner = [*hug([P(-.060, -.005), P(-.110, -.120), P(-.150, -.240), P(-.205, -.355)], .014), V(sR[0] + .055, sR[1] - .075, zw + .075)]
    for q, r, br in ((loop, .019, 1), (inner, .020, 1)): f.add(tube(q, r, n=8, info=True), k=.004, disp=braid)
    f.add(tube([*hug([P(-.050, .0), P(-.080, -.130), P(-.115, -.260), P(-.170, -.385)], .012), V(sR[0] + .075, sR[1] - .070, zw + .05)], .0075, n=8), k=.003); f.add(tube([p + o(.012, -.004, .034) for p in loop], .0075, n=8), k=.003)
    for x0, x1, z1 in ((-.045, -.062, -.170), (-.012, -.034, -.255)):
        a, m, b_ = hug([P(x0, -.02), P((x0 + x1) / 2, z1 * .55), P(x1, z1)], .013); f.add(tube([a, m], .007), k=.003); f.add(tube([m, b_], (.0085, .012)), k=.003); f.add(ell(m, (.015, .013, .012)), k=.003); f.add(ell(b_, (.016, .013, .010)), k=.003)
    for i, (x, z, r) in enumerate(((.070, -.085, .034), (.140, -.080, .030), (.062, -.165, .040), (.128, -.165, .036), (.190, -.125, .030), (.178, -.215, .042), (.100, -.235, .024))):
        q = hug([P(x, z)], .004)[0]; n = -f.grad(q[None])[0]; R = np.stack([unit(np.cross(n, V(0, 0, 1))), n, unit(np.cross(np.cross(n, V(0, 0, 1)), n))], 1)
        f.add(tube(hug([q + V(0, -.02, r), q + V(0, -.02, r + .030)], .003), .014, .009, nrm=n), k=.003); f.add(ell(q, (r, .017, r), R), k=.003, disp=lambda X, Y, Z, U, q=q, r=r, i=i: F(.0035) * np.cos((8 if i % 2 else 12) * np.arctan2(Z - F(q[2]), X - F(q[0])))); f.add(ell(q + n * .013, (r * .42, .010, r * .42), R), k=.002)

def hat(f, B):
    """Cocked hat under the left arm, worn-way up: one point in front under the hand, the other low behind the hip, the crown between arm and ribs (c484 front, c159 the front point, c158 from behind, c485)."""
    p0, p1 = V(.36, -.52, 1.80), V(.45, .26, 1.50); a = unit(p1 - p0); L = np.linalg.norm(p1 - p0) / 2; c = (p0 + p1) / 2; top = .70; b = V(-.06, -.55, 1.); b = unit(b - a * (b @ a)); n = np.cross(a, b); n = n if n[0] > 0 else -n
    sl, X = f.box(c - .60, c + .60, 0); u, v, w = dot(X, c, a), dot(X, c, b), dot(X, c, n); w = w - F(.05) * (F(1) - (u / F(L)) ** 2); q = np.clip(np.abs(u) / F(L), 0, 1.5); edge = F(top) * (1 - q ** F(1.35)) - v      # > 0 inside the outline: points at both ends, high in the middle, the lower edge arched
    rim = smooth(.075, .045, edge).astype(F); th = (F(.090) - F(.050) * np.minimum(q, 1) - F(.030) * np.clip(v / F(top), 0, 1)) * np.sqrt(np.clip(edge / F(.13), .05, 1)) + rim * (F(.006) + F(.030) * np.minimum(np.abs(noise(X, .034, 81)), F(.6))) + F(.004) * np.abs(noise(X, .045, 83))
    f.d[sl] = smin(f.d[sl], (mx([np.abs(w) - th, -edge * F(.62), F(.20) * (F(1) - q * q) - F(.045) - v - F(.012) * np.abs(noise(X, .03, 82)), q * F(L) - F(L * .96)]) * F(.85)).astype(F), .006)
    face = lambda u_, v_: c + a * u_ + b * v_ + n * (.05 * (1 - (u_ / L) ** 2) + .070 - .05 * v_); cord = lambda X, Y, Z, U: F(.005) * np.cos(U[0] * F(2 * np.pi / .026))
    for du in (-.022, .022): f.add(tube([face(-L * .56 + du, .10), face(-L * .46 + du, .19), face(-L * .34 + du, .30)], .014, n=5, info=True), k=.004, disp=cord)      # corded loop on the outer face

def held(f, B):
    """Tube in the right fist, sabre with slings at the left hip."""
    J = B.head; w, tl = J['handR'], B.tail['handR']; hd = unit(tl - w); pm = B.G['handR'] @ V(1, 0, 0); pm = unit(pm - hd * (pm @ hd)); c = tl + pm * .036 + hd * .016; ax = unit(V(-.26, -.90, -.32))
    f.add(tube([c - ax * .33, c - ax * .10, c + ax * .10], (.031, .031, .031)), k=.004); f.add(tube([c - ax * .345, c - ax * .30], (.047, .036)), k=.006); f.add(tube([c + ax * .09, c + ax * .40], .037), k=.004)
    for q, r in ((.10, .043), (.30, .042), (.40, .046)): f.add(ell(c + ax * q, (r, .014, r), np.stack([unit(np.cross(ax, V(0, 0, 1))), ax, unit(np.cross(np.cross(ax, V(0, 0, 1)), ax))], 1)), k=.004)
    f.add(tube([c + ax * .40, c + ax * .47], (.036, .044), info=True), k=.004, disp=lambda X, Y, Z, U: F(.007) * np.cos(U[1] * 5)); f.add(ell(c + ax * .49, .020), k=.004)
    p0, gd, mid, tip = V(.515, -.270, 1.650), V(.470, -.155, 1.390), V(.415, .055, .820), V(.225, .400, .150); d = unit(gd - p0); fwd = unit(V(.35, -1, -.42))
    f.add(ell(p0, (.034, .036, .032)), k=.006); f.add(ell(p0 + V(0, 0, .036), .014), k=.004); f.add(tube([p0, (p0 + gd) / 2, gd], (.024, .029, .025), info=True, n=5), k=.004, disp=lambda X, Y, Z, U: F(.004) * np.cos(U[0] * F(2 * np.pi / .022)))
    f.add(tube([gd - fwd * .075, gd, gd + fwd * .10], (.017, .024, .015), n=4), k=.005); f.add(ell(gd - fwd * .085, .022), k=.004)
    for o in (V(0, 0, 0), V(.040, .0, 0), V(-.030, -.015, 0)): f.add(tube([gd + fwd * .085 + o * .7, gd + (p0 - gd) * .32 + fwd * .125 + o * 1.5, gd + (p0 - gd) * .75 + fwd * .085 + o, p0 + fwd * .025 + o * .3], .0105, n=6), k=.004)      # three bars of the guard
    f.add(ell(gd + fwd * .055 + V(.02, 0, .005), (.055, .060, .012)), k=.005); f.add(tube([gd + fwd * .10, gd + fwd * .11 + V(.01, 0, -.10)], .0105), k=.003); f.add(ell(gd + fwd * .11 + V(.01, 0, -.135), (.022, .022, .034)), k=.004)      # shell and hanging knot
    f.add(tube([gd, mid, tip], (.029, .026, .021), (.020, .019, .016), nrm=V(1, 0, 0), n=10), k=.003)
    for q in (.04, .24, .46, .95): c_ = (1 - q) * (1 - 2 * q) * gd + 4 * q * (1 - q) * mid + q * (2 * q - 1) * tip; f.add(ell(c_, (.027, .036, .022)), k=.004)
    belt = V(.255, .13, 1.62); f.add(tube([belt, V(.300, .27, 1.32), V(.310, .31, 1.08), V(.360, .20, .86), V(.410, .08, .92)], .021, .010, nrm=V(1, .2, 0), n=8), k=.003); f.add(tube([V(.33, -.09, 1.62), V(.420, -.16, 1.50), gd + (mid - gd) * .06], .016, .010, nrm=V(1, .2, 0), n=5), k=.003)      # long and short sling

def head(fh, B, X):
    """High bald forehead, short curls at the sides and behind, moustache, tuft under the lip, creased brow. q = (to his left, back, up) from the middle between the eyes."""
    G = B.G['head']; k_ = .87; E = (B.mark['eyeR'] + B.mark['eyeL']) / 2; q = [dot(X, E, G[:, i]) / F(k_) for i in range(3)]; M = {k: (v - E) @ G / k_ for k, v in B.mark.items()}; W = lambda p: E + G @ (np.asarray(p, float) * k_)      # q in the king's head size, so that his numbers can be used
    for g, e in ((1, M['eyeL']), (-1, M['eyeR'])):
        s0 = fh.hug(np.array([W(e + V(0, -.05, 0))]), 0.)[0]; bp = fh.hug(np.array([W(e + V(g * a, -.05, c)) for a, c in ((-.038, .028), (-.004, .040), (.040, .030))]), .001)
        fh.add(ell(s0 + G @ V(0, 0, .003), (.034, .016, .016), G), k=.009, sub=True); fh.add(ell(s0 + G @ V(0, .019, -.001), (.025, .017, .011), G), k=.002); fh.add(tube([s0 + G @ V(-.027, .012, .003), s0 + G @ V(0, .003, .0135), s0 + G @ V(.027, .012, .003)], .004, n=5), k=.003); fh.add(tube(bp, (.008, .012, .006), (.007, .010, .005), nrm=G @ V(0, -1, 0), n=5), k=.010, disp=lambda X_, Y_, Z_, U: F(-.003) * noise([X_, Y_, Z_], .016, 6))
        fh.add(tube(fh.hug(np.array([W(e + V(g * a, -.05, c)) for a, c in ((-.018, -.030), (.008, -.036), (.030, -.026))]), 0.), .004, n=4), k=.006, sub=True)      # bag under the eye
    for g in (1, -1):      # hollow temples, the bone over each eye, a soft dip between
        fh.add(ell(fh.hug(np.array([W(V(g * .118, -.02, .060))]), 0.)[0], (.022, .040, .045), G), k=.014, sub=True); fh.add(ell(fh.hug(np.array([W(V(g * .046, -.10, .118))]), -.015)[0], (.034, .016, .028), G), k=.016)
    for z_ in (.070, .089, .108): fh.add(tube(fh.hug(np.array([W(V(a, -.10, z_ + .010 * np.cos(a * 30))) for a in (-.055, -.02, .02, .055)]), .001), .0055, n=4), k=.006, sub=True)      # creases of the brow
    near = (np.abs(fh.d) < .07) & (q[2] > -.30); P_ = np.stack([np.broadcast_to(q[i], fh.d.shape)[near] for i in range(3)], -1); curl = np.zeros(fh.d.shape, F); curl[near] = knobs(P_ / [1, 1, 1.25], .031, 5); b = blur(fh.d, 2)
    line = np.interp(q[2], [-.10, .0, .06, .12, .17, .22], [.150, .100, .075, .085, .120, .175]).astype(F) - F(.06) * np.clip(np.abs(q[0]) / F(.09) - 1, 0, 1)      # how far back the hair begins at each height: high bald temples and crown
    low = np.interp(q[1], [.08, .13, .17, .21, .30], [-.045, -.050, .030, -.030, -.115]).astype(F)      # over the ear, short at the nape
    w = (smooth(0, .035, q[1] - line) * smooth(0, .03, q[2] - low)).astype(F); fh.d = smin(fh.d, fh.d + (b - fh.d) * w - (F(.009) + F(.0115) * curl + F(.003) * noise(X, .03, 5)) * w, .006)
    hair = lambda X_, Y_, Z_, U: F(-.009) * np.abs(noise([X_, Y_, Z_ * F(.6)], .018, 7)); sub, chin = M['sub'], M['chin']; lip = (sub[2] + chin[2]) / 2
    ys = np.linspace(-.17, .12, 146)
    def on(pts, o):      # straight back onto the face: fh.hug goes to the nearest surface and pulled every strand onto the lips
        P = np.array([[W(V(x_, y_, z_)) for y_ in ys] for x_, z_ in pts]); d = fh.at(P.reshape(-1, 3)).reshape(len(pts), -1); return P[np.arange(len(pts)), np.argmax(d < o, 1)]
    out = G @ V(0, -1, 0); lp = on([(0, lip)], 0.)[0]; fh.add(ell(lp, (.036, .010, .004), G), k=.003, sub=True)      # the line of the mouth
    fh.add(ell(on([(0, lip - .013)], .001)[0], (.023, .008, .008), G), k=.005); fh.add(ell(on([(0, lip - .030)], 0.)[0], (.024, .007, .0065), G), k=.005, sub=True)      # lower lip, and the hollow between it and the chin
    for g in (1, -1): fh.add(tube(on([(g * .005, sub[2] - .017), (g * .026, sub[2] - .021), (g * .047, sub[2] - .036), (g * .060, sub[2] - .062)], .002), (.0095, .0115, .0100, .0055), (.0075, .0085, .0075, .0050), nrm=out, n=5), k=.003, disp=hair)      # moustache: two flat strands that part under the nose and hang past the corners of the mouth
    fh.add(tube(on([(x_, chin[2] - .017 - .014 * (1 - (x_ / .058) ** 2)) for x_ in (-.058, -.030, 0, .030, .058)], .002), (.015, .026, .033, .026, .015), (.006, .009, .010, .009, .006), nrm=out, n=5), k=.004, disp=hair)      # short beard across the chin only, flat on it (c484)

# ---------------------------------------------------------------- steps
import types      # noqa: E402
ME = sys.modules[__name__]
def king():
    """king.py, working on this figure: its constants, pose and folder are ours."""
    import king as M; M.K = ME; M.POSE = POSE; M.CACHE = CACHE; CACHE.mkdir(parents=True, exist_ok=True); return M

LOOKC = {k: np.array(v, 'f4') for k, v in dict(patina=(.036, .060, .054), umber=(.018, .026, .023), veil=(.095, .150, .125), dark=(.006, .008, .007), rust=(.075, .100, .084), green=(.115, .205, .165), drop=(.300, .420, .350), ball=(.10, .16, .13)).items()}      # near black with grey-green light (c244, 2022), greener on what faces the rain (c484, c478)
def paint():
    import king_tex as T
    k = 3.53 / (Z_TOP - Z_SOLE); T.K = types.SimpleNamespace(LO=LO * k, HI=HI * k, Z_SOLE=Z_SOLE * k, DOME=dict(c=V(0, 0, -99), r=1.), noise=noise); T.TEX = TEX      # the king's paint reads heights in his size
    m = dict(np.load(CACHE / 'king_masks.npz')); col, rough, metal, occ = T.paint(m, LOOKC); z = m['d'][..., 2].astype('f4') * (HI - LO)[2] + LO[2]; up = m['g'][..., 2].astype('f4') * 2 - 1; ao = m['o'][..., 0].astype('f4'); pos = m['d'].astype('f4') * (HI - LO).astype('f4') + LO.astype('f4'); n = noise([pos[..., i] * k for i in range(3)], .12, 91)
    g = (1 - smooth(Z_SOLE - .02, Z_SOLE + .02, z)) * (z > -.5) + .55 * smooth(2.98, 3.10, z) * smooth(.1, .7, up); g = np.clip(g * (.75 + .5 * n) * smooth(.3, .8, ao), 0, 1)[..., None]; mid = m['o'][..., 1].astype('f4'); pt = m['e'][..., 0].astype('f4')
    wash = np.clip(smooth(-.35, .75, up + .45 * n + .8 * smooth(.50, .60, pt)) * smooth(.45, .9, ao) * smooth(.45, .9, mid) * .9, 0, 1)[..., None]; col = col * (1 - wash) + wash * np.array((.135, .225, .200), 'f4') * (1 + .3 * noise([pos[..., i] * k for i in range(3)], .035, 92))[..., None]      # a thin pale skin on everything the rain reaches, clear of the hollows: it draws the relief
    col = col * (1 - g) + g * np.array((.150, .235, .185), 'f4') * (1 + .25 * n)[..., None]      # verdigris on the ground plate and the crown of his head (c244, c484)
    rough = np.clip(rough + .20, 0, .92)      # a chalky skin, no satin sheen (c484)
    orm = np.stack([occ, rough, metal], -1); s = orm.shape[0] // 2; orm = orm.reshape(s, 2, s, 2, 3).mean((1, 3)); sz = [T.save('duke', col, True, 88), T.save('duke_n', m['n'].astype('f4'), False, 86), T.save('duke_orm', orm, False, 80)]
    low = np.load(CACHE / 'king_low.npz'); uv = low['uv']; mid = uv.mean(1); px = col.shape[0]; at = lambda a: (np.clip((mid[:, 0] * px).astype(int), 0, px - 1), np.clip(((1 - mid[:, 1]) * px).astype(int), 0, px - 1)); i, j = at(0)
    np.savez_compressed(CACHE / 'duke.npz', v=low['v'].astype('f4'), f=low['f'].astype('i4'), uv=uv.astype('f4'), col=col[j, i].astype('f4')); used = m['d'].max(-1) > 1e-4; print('DUKE painted, MB', [round(a / 1e6, 2) for a in sz], 'triangles', len(low['f']), 'colour 5/50/95 %', np.percentile(col[used], [5, 50, 95], 0).round(3).tolist())

def far(tris=1000):
    """The light figure: the light mesh thinned to about 1,000 triangles, one colour per corner."""
    import bpy
    z = np.load(CACHE / 'duke.npz'); bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('d'); me.from_pydata(z['v'].tolist(), [], z['f'].tolist()); o = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = tris / len(z['f']); bpy.ops.object.modifier_apply(modifier='d'); me = o.data; me.calc_loop_triangles(); v = np.array([p.co[:] for p in me.vertices]); f = np.array([t.vertices[:] for t in me.loop_triangles]); c = z['v'][z['f']].mean(1)
    col = np.array([z['col'][np.argsort(((c - p) ** 2).sum(1))[:24]].mean(0) for p in v]); np.savez_compressed(CACHE / 'duke_far.npz', v=v.astype('f4'), f=f.astype('i4'), col=col.astype('f4')); print('DUKE far', len(f), 'triangles')

def pieces(b):
    """For build.py: him on the pedestal of pink.py."""
    import bpy, mats, pink
    from base import FAR
    z = np.load(CACHE / ('duke_far.npz' if FAR else 'duke.npz')); x, y, _, w = pink.DUKE; a = math.radians(w); c, s = math.cos(a), math.sin(a); v = z['v'].astype(float) @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]) + (x, y, pink.PEDESTAL_TOP); f = z['f']
    me = bpy.data.meshes.new('cds_duke'); me.from_pydata(v.tolist(), [], f.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new('cds_duke', me); b.top.objects.link(o)
    if FAR: me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.c_[z['col'], np.ones(len(v))].astype('f4').ravel()); me.materials.append(b.M['plain'])
    else: me.uv_layers.new(name='UVMap').uv.foreach_set('vector', z['uv'].ravel()); me.materials.append(mats._material('cds_duke', img='duke', rough=.6, figures=TEX))
    b.tris['duke'] = [len(f), 1]
    if b.name == 'duke': b.piece('duke_pedestal', pink.pedestal, cell=1.0)      # alone (--only duke) he needs something to stand on

# ---------------------------------------------------------------- looking
# cameras fitted to the pedestal in the photos: position, look-at, focal length in picture widths, size (own frame)
VIEWS = dict(eye=((-2.2, -11.5, -4.3), (-.02, -.04, 2.80), 17., (620, 620)), legs=((-.71, -14.2, -4.3), (.05, 0, 1.25), 11., (620, 620)), c484=((-.71, -14.2, -4.9), (.02, 0, 1.66), 8.9, (480, 860)), c485=((8.2, -9.0, -4.9), (.0, 0, 1.6), 7.3, (480, 860)), c159=((-11.2, .25, -4.0), (.05, .0, 1.66), 6.9, (480, 860)), c158=((.4, 13., -4.4), (.02, 0, 1.60), 7.6, (480, 860)),
             front=((0, -20, 1.7), (0, 0, 1.66), 11.2, (480, 860)), left=((20, 0, 1.7), (0, 0, 1.66), 11.2, (480, 860)), head=((-1.2, -5, 2.2), (-.02, -.04, 2.78), 7.5, (620, 620)), chest=((-1.2, -6, 1.0), (0, -.1, 2.3), 5.6, (700, 700)), like244=((0, -20, -4.0), (0, 0, 1.66), 11.4, (480, 860)))
def look(out, names='c484,c485,c159,c158', coarse=2):
    import view
    from PIL import Image
    B = Body(CACHE / 'king_body.npz', int(coarse)); f, fh = form(B); lo, hi = fh.lo + 3 * fh.h, fh.lo + (fh.n - 4) * fh.h
    def s(P):
        d = f.at(P); m = ((P > lo) & (P < hi)).all(1)
        if m.any(): d[m] = fh.at(P[m])
        return d
    ims = []
    for n in names.split(','): p, l, fo, r = VIEWS[n]; fw = unit(V(*l) - V(*p)); rt = unit(np.cross(fw, (0, 0, 1.))); ims.append(view.render(s, LO, HI, p, l, fo, r, step=.03, eps=.003, sun=unit(-fw * .7 - rt * .8 + V(0, 0, .9))))
    o = Image.new('L', (sum(i.width for i in ims), max(i.height for i in ims))); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width
    o.save(out, quality=88); print('wrote', out, o.size)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'look': look(*a[1:])
    elif a[0] == 'paint': paint()
    else:
        for n in a: far() if n == 'far' else getattr(king(), 'step_' + n)(*([19000] if n == 'mesh' else []))
