# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The four evangelists on the corners of the base, white marble, as distance fields like figure.py. No Blender. After photo 65 (Luke); nobody published the other three close up, they follow the usual signs: lion, angel, eagle.
uv run -q --with numpy --with scipy --with scikit-image --with fast-simplification python parts/cristo_rei/saints.py      writes cache/saints.npz for build.py
u = right as seen from the front, y = front, z = up from the plinth's marble step, metres; corners come out as x = -u."""
import pathlib
import numpy as np
from skimage.measure import marching_cubes
from fast_simplification import simplify
from figure import cut, chain, ell, groove, head, join, lerp, oval, rod, smooth, vol
K = .0655                                                                       # size of a head in metres per unit of figure.head
# flip: mirrored stance; turn, nod: of the head; arms: (elbow, wrist, way the fingers point), first the one on the left of the picture
SAINTS = dict(
    lucas=dict(flip=1, turn=.35, nod=-.16, locks=0, beard=True, seed=0., sign='ox', book=(-.0, 1.06, .5), arms=(((-.3, .04, 1.17), (-.07, .225, 1.17), (.7, .25, -.45)), ((.29, .05, 1.17), (.17, .17, 1.33), (-.75, .35, .3)))),
    marcos=dict(flip=-1, turn=-.3, nod=.05, locks=2, beard=True, seed=2.1, sign='lion', book=(.02, 1.1, -.35), arms=(((-.3, .02, 1.16), (-.1, .22, 1.06), (.9, .2, 0)), ((.31, .03, 1.18), (.2, .24, 1.2), (-.6, .3, .5)))),
    mateus=dict(flip=1, turn=-.2, nod=.2, locks=0, beard=True, seed=4.4, sign='angel', book=(.03, 1.08, .15), arms=(((-.29, .06, 1.15), (-.1, .24, 1.02), (.9, .1, .1)), ((.3, .04, 1.16), (.15, .25, 1.16), (-.8, .2, -.3)))),
    joao=dict(flip=-1, turn=.25, nod=-.22, locks=4, beard=False, seed=6.3, sign='eagle', book=(-.03, 1.04, -.2), arms=(((-.31, .0, 1.18), (-.14, .2, 1.05), (.85, .25, .1)), ((.27, .08, 1.2), (.08, .2, 1.36), (-.5, .2, .75)))))
def animal(kind, p):
    u, y, z = p
    if kind == 'ox':
        q = (u + .3, y - .13, z - .33); m = (abs(q[0]), q[1], q[2]); d = join(ell(q, (0, 0, 0), (.1, .13, .12)), rod(q, (0, .08, -.03), (0, .15, -.15), .083, .074), .05); d = join(d, rod(q, (0, -.06, -.02), (.06, -.1, -.3), .11, .16), .06)
        d = join(d, chain(m, [((.07, .02, .07), .033), ((.17, .03, .06), .029), ((.26, .06, .08), .022), ((.3, .08, .14), .014), ((.29, .08, .19), .006)], .01), .015); d = join(d, rod(m, (.08, -.01, .02), (.16, .0, -.01), .026, .012), .02); d = join(d, rod(m, (.05, .1, .035), (.075, .085, .035), .022, .018), .015)
        return join(cut(cut(cut(d, ell(m, (.034, .205, -.165), (.017, .024, .015)), .006), rod(m, (0, .196, -.205), (.06, .160, -.190), .011, .008), .006), ell(m, (.075, .092, .012), (.028, .024, .021)), .008), ell(m, (.070, .083, .011), (.02, .02, .016)), .002)
    if kind == 'lion':
        q = (u + .27, y - .13, z - .3); m = (abs(q[0]), q[1], q[2]); a = np.arctan2(q[0], q[2]); d = ell(q, (0, -.04, -.02), (.17, .14, .2)) + .01*abs(np.sin(a*4.5 + 9*q[1] + 1.2*np.sin(q[2]*22))) + .005*np.sin(a*15 + q[1]*30)
        d = join(d, ell(q, (0, .085, .01), (.1, .1, .115)), .02); d = join(d, ell(q, (0, .13, -.04), (.06, .07, .05)), .03); d = join(d, rod(q, (0, .13, .04), (0, .2, -.015), .025, .03), .02); d = join(d, ell(m, (.1, .02, .11), (.035, .025, .035)), .02)
        d = join(cut(d, ell(m, (.05, .16, .035), (.022, .02, .014)), .015), ell(m, (.05, .14, .034), (.018, .016, .013)), .003); d = cut(d, rod(m, (0, .2, -.06), (.045, .17, -.07), .006, .005), .01)
        d = join(d, ell(m, (.022, .195, -.045), (.030, .028, .026)), .008); d = join(cut(d, rod(q, (0, .215, -.02), (0, .225, -.07), .006, .006), .006), ell(q, (0, .218, -.012), (.022, .014, .013)), .003)                          # lips, nose
        d = join(join(d, rod(q, (.02, -.06, -.05), (.05, -.08, -.3), .13, .15), .05), rod(m, (.075, .08, -.255), (.08, .175, -.268), .048, .044), .03)
        for k in (-1.5, -.5, .5, 1.5): d = join(d, ell(m, (.08 + k*.022, .212, -.275), (.0135, .026, .022)), .004)
        return d
    if kind == 'eagle':
        q = (u + .28, y - .12, z - .27); m = (abs(q[0]), q[1], q[2]); d = ell(q, (0, 0, 0), (.095, .09, .17)) + .004*np.sin(q[2]*110 + 3*np.sin(q[0]*60)); d = join(d, rod(q, (0, .01, .13), (0, .04, .25), .055, .045), .05); d = join(d, chain(q, [((0, .07, .255), .026), ((0, .115, .245), .018), ((0, .125, .215), .007)], .01), .015)
        w = ell(m, (.125, -.03, .0), (.04, .1, .27)) + .003*np.sin(q[2]*70 - q[1]*60); d = join(d, w, .02); d = cut(d, ell(m, (.035, .085, .265), (.012, .012, .01)), .008)
        return join(join(d, rod(m, (.05, .03, -.14), (.055, .06, -.2), .03, .025), .02), ell(q, (0, 0, -.27), (.19, .16, .1)) + .01*np.sin(q[0]*35 + 2)*np.sin(q[1]*30), .02)
    q = (u + .29, y - .1, z); m = (abs(q[0]), q[1], q[2]); a = np.arctan2(q[0], q[1]); r = lerp(z, [0, .25, .42, .5], [.125, .1, .085, .04], .02); d = np.maximum((np.hypot(q[0], q[1]*1.15) - r + .01*abs(np.sin(a*4 + 2*z)))*.8, z - .5)
    k = .042; d = np.minimum(d, head((q[0]/k, (q[1] - .0)/k + .4, (z - .5)/k + 22.9), 0, False)*k); d = join(d, chain(m, [((.08, .01, .43), .032), ((.1, .07, .33), .026), ((.015, .12, .36), .02)], .02), .02)
    f = ell(m, (.13, -.09, .44), (.1, .028, .2)) + .006*np.sin(m[0]*70 + z*45); return join(d, f, .02)
DROPS = [([(.11, .97), (.075, .64), (.03, .3), (.0, -.02)], .044, .062), ([(.19, .92), (.175, .62), (.185, .3), (.16, -.02)], .038, .048), ([(-.22, .93), (-.10, .72), (.05, .58), (.12, .53)], .042, .036), ([(-.10, .56), (-.11, .3), (-.15, -.02)], .042, .055), ([(-.03, .46), (-.045, .2), (-.07, -.02)], .03, .036), ([(-.20, .6), (-.2, .3), (-.215, .0)], .03, .035)]     # valleys in front: (u, z) from above, width, depth
# the cloak on the chest, photo 65: hold = where the hand gathers it (u, z); each line runs from there to (u, z) on the far shoulder and sags by the third number
CLOAK = dict(lucas=dict(hold=(.15, 1.36), neck=(-.09, 1.5, .012), edge=(-.25, 1.32, .05), folds=((-.17, 1.48, .05, .026), (-.24, 1.4, .06, .03), (-.1, 1.31, .012, .02))),
             marcos=dict(hold=(.17, 1.25), neck=(-.08, 1.5, .0), edge=(-.25, 1.24, .03), folds=((-.17, 1.5, .02, .024), (-.24, 1.39, .035, .03), (-.12, 1.27, .01, .018))),
             mateus=dict(hold=(.17, 1.2), neck=(-.07, 1.51, .03), edge=(-.25, 1.3, .06), folds=((-.18, 1.47, .055, .026), (-.24, 1.38, .05, .026), (-.06, 1.27, .012, .018))),
             joao=dict(hold=(.11, 1.39), neck=(-.1, 1.49, .02), edge=(-.25, 1.25, .035), folds=((-.17, 1.5, .04, .022), (-.24, 1.38, .045, .03), (-.12, 1.28, .01, .018))))
for name, c in CLOAK.items(): SAINTS[name]['cloak'] = c
def cloak(u, z, c):
    """Height of one thin cloth over the shirt: a clear edge above and below, and a few sharp folds that fan out from the hand; and the round collar of the shirt."""
    U, Z = c['hold']; line = lambda x, zz, sag: lerp(u, [x, (x + U)/2, U], [zz, (zz + Z)/2 - sag, Z], .012); on = smooth(U + .02, U - .01, u)
    h = .018*smooth(-.007, .007, z - line(*c['edge']))*smooth(.022, -.022, z - line(*c['neck']))*on + .009*smooth(.012, -.012, z - 1.445 - 4.5*u*u)
    for x, zz, sag, k in c['folds']: t = z - line(x, zz, sag); h = h + k*np.where(t > 0, np.exp(-(abs(t)/.03)**1.3), np.exp(-(t/.011)**2))*on*smooth(x - .02, x + .07, u)      # soft above, steep below
    a = u - U + .02 + .12*(Z - z); tail = smooth(-.04, -.026, a)*smooth(.05, .036, a)*smooth(1.0, 1.01, z - .5*a)*smooth(Z + .02, Z - .01, z)      # its end hangs down from the hand
    return h + tail*(.014 + .012*np.where(a > 0, np.exp(-(abs(a)/.025)**1.3), np.exp(-(a/.01)**2)))
def body(p, s):
    u, y, z = p; u = u*s['flip']; U = u - lerp(z, [0, .5, .95, 1.4, 1.8], [0, .015, .035, -.005, 0], .05); w = s['seed']
    a = lerp(z, [0, .3, .65, .95, 1.12, 1.32, 1.44, 1.5, 1.56], [.29, .265, .265, .25, .215, .235, .22, .13, .065], .02); b = lerp(z, [0, .3, .65, .95, 1.12, 1.32, 1.46, 1.56], [.235, .2, .185, .165, .142, .155, .122, .06], .02); g = np.arctan2(U/a, y/b)
    d = oval(U, y, a, b, 2.2); valley = lambda x: np.exp(-(np.arcsin(np.clip(np.sin(x), -1, 1))/.42)**2)
    knee = np.exp(-((U - .085)/.075)**2 - ((z - .55)/.2)**2)*(y > 0); deep = lerp(z, [0, .4, .9, 1.1, 1.5], [.022, .018, .014, .012, .012], .04)*(1 - .8*knee)
    d = d + deep*valley(g*4.2 + .8*np.sin(z*3.1 + w) + w)*(1 - .75*smooth(-.03, .04, y)) - .04*knee; sway = U + .02*np.sin(z*5 + w*3)                        # one robe down to the feet; a few long deep folds hang from hip and knee, photo 65
    for line, w_, k in DROPS: d = d + k*groove(sway, z, line, w_)*smooth(-.02, .05, y)*smooth(1.02, .9, z) - .4*k*groove(sway - 1.9*w_, z, line, w_)*smooth(-.02, .05, y)*smooth(1.02, .9, z)
    top = 1.03 + .1*np.sin(g + .7 + w*.2); low = .3 + .2*np.sin(g*1.0 + 1.1 + w); on = smooth(low - .012, low + .012, z)*smooth(top + .02, top - .02, z)      # the mantle round the hips, gathered in slanting folds
    d = d - on*(.016 - .02*valley(g*1.7 + z*(6 + np.sin(w)) + .9*np.sin(g*1.5 + w) + w)*(1 - .6*knee)) - .024*np.exp(-((z - top)/.035)**2)*(1 - .45*valley(g*3 + z*38))
    d = d - .026*groove(U, z, ((.2, 1.02), (.13, 1.3), (.15, 1.5)), .075)*smooth(.02, -.02, y)*(1 - .5*valley((U + z*.25)*42 + w))           # and up the back over one shoulder
    d = d - cloak(U, z, s['cloak'])*smooth(-.02, .05, y)
    d = np.maximum(d, .012 - z)
    for x, t in ((-.09, -.2), (.105, .25)): 
        d = d + .05*np.exp(-((U - x - t*.1)/.06)**2)*smooth(.11, .04, z)*(y > .12); F = (u, y, z); d = join(d, rod(F, (x, .08, .05), (x + t*.11, .235, .026), .05, .034), .008)                 # the hem lifts over a bare foot
        for j, (long, thick) in enumerate(((.030, .0155), (.032, .012), (.027, .0115), (.020, .011), (.010, .0105))): o = x + t*.11 + (j - 1.7)*.0195*np.sign(-t); d = join(d, rod(F, (o, .235, .020), (o + t*.25*long, .262 + long, .012), thick, thick*.92), .003)
    d = join(d, rod((u, y, z), (0, -.005, 1.46), (0, .02, 1.62), .062, .056), .03)
    c, zz, tilt = s['book']; bu, bz = (u - c)*np.cos(tilt) + (z - zz)*np.sin(tilt), (z - zz)*np.cos(tilt) - (u - c)*np.sin(tilt); by = y - .195
    box = lambda hx, hy, hz: np.maximum.reduce(np.broadcast_arrays(abs(bu) - hx, abs(by) - hy, abs(bz) - hz)); d = np.minimum(d, np.minimum(np.maximum(box(.1, .026, .135), -box(.2, .017, .2)), box(.094, .02, .129)) - .003)
    return arms(join(d, animal(s['sign'], (u, y, z)), .02), (u, y, z), s)
def arms(d, q, s, only=False):
    """Sleeves, forearms and hands joined to d; only: just the hands with their wrists, for a finer mesh."""
    u, y, z = q; w = s['seed']; valley = lambda x: np.exp(-(np.arcsin(np.clip(np.sin(x), -1, 1))/.42)**2)
    for i, (elbow, wrist, way) in enumerate(s['arms']):
        x = -1 if i == 0 else 1; way = np.array(way)/np.linalg.norm(way); W = np.array(wrist)
        if only: d = np.minimum(d, hand(q, W, way, tuple(np.array(elbow)*.45 + W*.55))); continue
        sleeve = chain(q, [((x*.18, 0, 1.43), .074), ((x*.25, .01, 1.32), .074), (tuple(np.array((x*.25, .01, 1.32))*.35 + np.array(elbow)*.65), .07)], .03) + .012*valley(z*24 + x*u*42 + 2*np.sin(y*14 + w)); d = join(d, sleeve, .03)
        d = join(d, chain(q, [((x*.25, .01, 1.3), .05), (elbow, .048), (wrist, .03)], .02), .012)
    return d
def hand(q, W, way, arm):
    """A flat palm and four bent fingers with gaps between them, a little larger than life as in photo 65."""
    side = np.cross(way, (0, 1, 0)); side /= np.linalg.norm(side); P = lambda v: tuple(np.asarray(v))
    d = join(rod(q, arm, P(W), .037, .028), rod(q, P(W + way*.03 - side*.014), P(W + way*.075 - side*.016), .026, .023), .02); d = join(d, rod(q, P(W + way*.03 + side*.016), P(W + way*.073 + side*.018), .025, .022), .015)
    for j in range(4):
        o = W + way*(.088 - .004*abs(j - 1.3)) + side*(j - 1.5)*.0225; e = o + way*(.036 - .004*abs(j - 1.3)) + side*(j - 1.5)*.003 + np.array((0, .004, 0)); t = e + way*.03 + np.array((0, -.016, -.006)); k = t + way*.012 + np.array((0, -.02, -.01)); d = join(d, chain(q, [(P(o - way*.03), .011), (P(o), .0125), (P(e), .0115), (P(t), .0105), (P(k), .008)], .003), .004)
    o = W + way*.03 + side*.034; return join(d, chain(q, [(P(o), .016), (P(o + way*.032 + side*.02), .0135), (P(o + way*.062 + side*.022), .0095)], .004), .008)
def curls(q, d):
    """A full beard from ear to ear, a heap of small drilled curls."""
    m = abs(q[0]); Y = .62; rng = np.random.default_rng(5)
    for row, (z, far, n, y0) in enumerate(((23.9, .82, 3, .56), (23.54, .85, 4, .6), (23.22, .74, 4, .68), (22.93, .5, 3, .66))):
        for i in range(n):
            r = rng.uniform(.17, .26) if row else .15; g = np.radians((i + .5*(row % 2))*(90/n) + rng.uniform(-6, 6)) if row else np.radians(58 + i*16); c = (far*np.sin(g), Y + y0 + .72*np.cos(g), z + rng.uniform(-.07, .07)); p = (m, q[1], q[2]); out = np.array((np.sin(g), np.cos(g), 0))
            a = rng.uniform(0, 6.3); w = np.array((np.cos(g)*np.cos(a), -np.sin(g)*np.cos(a), np.sin(a)))*r*.55
            d = join(d, cut(ell(p, c, (r, .22, r)), rod(p, tuple(c + out*.2 - w), tuple(c + out*.2 + w), .02, .075), .05), .05)      # each curl has a slanting drilled cut
    return d
def face(p, s):
    u, y, z = p; u, y, z = u, y - .02, z - 1.56; y, z = y*np.cos(s['nod']) - z*np.sin(-s['nod'])*-1, z*np.cos(s['nod']) + y*np.sin(s['nod']); t = s['turn']; u, y = u*np.cos(t) - y*np.sin(t), y*np.cos(t) + u*np.sin(t)
    q = (u/K, y/K + .35, z/K + 22.95); d = head(q, s['locks'], s['beard'], 25.1)
    if s['beard']: d = curls(q, d)
    if s['locks'] < 3: d = join(d, ell((abs(q[0]), q[1], q[2]), (.55, -.55, 24.1), (.75, .75, 1.25)) + .05*np.sin(np.arctan2(q[0], q[1])*13 + q[2]*2), .25)      # hair in the neck
    return np.maximum(d, 22.4 - q[2])*K
def mesh(fn, lo, hi, h, want, whole):
    ax = [np.arange(lo[i], hi[i] + h, h, dtype=np.float32) for i in range(3)]; d = np.broadcast_to(fn(np.meshgrid(*ax, indexing='ij', sparse=True)), [len(a) for a in ax]).astype(np.float32); v, t, _, _ = marching_cubes(np.pad(d, 1, constant_values=1.), 0., spacing=(h,)*3); v = v + np.array(lo) - h; v[:, 0] *= -1
    if vol(v, t) < 0: t = t[:, ::-1]
    v, t = simplify(v.astype(np.float32), t.astype(np.int32), target_count=want, agg=3); n = np.zeros_like(v); f = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); [np.add.at(n, t[:, i], f) for i in range(3)]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; a = np.ones(len(v))
    for step, part in ((.012, .22), (.035, .3), (.09, .3)): q = v + n*step; a *= 1 - part*np.clip(1.6*(1 - whole((-q[:, 0], q[:, 1], q[:, 2]))/step) - .2, 0, 1)
    return v, t, a.astype(np.float32)
def one(name):
    s = SAINTS[name]; whole = lambda p: np.minimum(np.minimum(body(p, s), face(p, s)), arms(1e3, (p[0]*s['flip'], *p[1:]), s, True)); return name, mesh(lambda p: body(p, s), (-.62, -.32, -.02), (.62, .42, 1.66), .0055, 16000, whole), mesh(lambda p: face(p, s), (-.24, -.26, 1.5), (.24, .3, 1.95), .0024, 7000, whole), mesh(lambda p: arms(1e3, (p[0]*s['flip'], *p[1:]), s, True), (-.45, -.05, .85), (.45, .42, 1.6), .003, 5000, whole)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    out = {}
    with ProcessPoolExecutor(2) as ex:
        for name, *parts in ex.map(one, SAINTS):
            for part, (v, t, a) in zip(('body', 'face', 'hands'), parts): out.update({f'{name}_{part}_v': v, f'{name}_{part}_t': t, f'{name}_{part}_a': a}); print(name, part, len(t), v.min(0).round(2), v.max(0).round(2))
    np.savez(pathlib.Path(__file__).resolve().parent/'cache/saints.npz', **out)
