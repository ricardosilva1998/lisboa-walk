# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone lion lying before the Parliament (São Bento), head high, mouth open, paws over the edge of its block. One shape; the other is its mirror image.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY parts/statues/lion.py [quick]   -> cache/lion_bento{,_far}.npz (v, f, n, col linear): metres, origin = middle of the block's front edge, block top z 0, front towards +x, +y to the viewer's right, body towards -x. No sheet, one draw. Pictures cache/lion_look/
Face, ears, paws and locks are the tools of parts/bandeira/low.py and parts/pombal/lion.py (read only). Photos: sao-bento-244, 245, 246, 297."""
import pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import arch_out as O
sys.path.insert(1, str(HERE.parent / 'bandeira'))
import low as B
from low import *
SZ_ = .545      # metres per unit of the tools
def lion(h):
    F = Field((-1.75, -.85, -.42), (1.75, 6.0, 3.95), h / SZ_); LN.CX = 0.; LN.E0, LN.R = A(-.04, .42, 2.42), frame((-.13, -.985, -.10), (.04, 0, 1)); r = np.random.default_rng(11); L, E0, R = LN.L, LN.E0, LN.R; T, E = LN.tools(F)
    T([(0, 1.25, 1.40), (0, 2.3, 1.25), (0, 3.4, 1.02), (0, 4.5, 1.02), (0, 5.3, .72)], [.80, .84, .70, .74, .46], [1.0, .95, .78, .82, .55], (0, 0, 1), .1); T([(0, 2.2, 2.05), (0, 3.4, 1.72), (0, 4.8, 1.74)], .09, k=.16)
    for q in (1, -1):
        E((q * .72, 1.75, 1.10), (.36, .58, .90), .12); E((q * .70, 4.55, .72), (.42, .88, .80), .10); T([(q * .90, 3.95, .62), (q * 1.00, 3.55, .36), (q * .98, 3.95, .20)], [.25, .22, .18], k=.08); T([(q * .90, 5.0, .24), (q * .96, 4.2, .18), (q * .98, 3.45, .14)], [.21, .18, .18], [.21, .18, .15], (0, 0, 1), .06); B.paw_(F, (q * .97, 3.15, 0), (0, -1, 0), (0, 0, 1), .66)
    # the forelegs: one straight ahead, the other laid across towards it; both paws reach over the edge
    T([(-.82, 1.75, .60), (-.90, 1.05, .30), (-.86, .30, .25), (-.84, .0, .22)], [.33, .27, .22, .24], [.34, .27, .20, .19], (0, 0, 1), .07); B.paw_(F, (-.84, -.12, -.02), (-.06, -1, -.10), (0, -.1, 1), 1.12)
    T([(.86, 1.75, .60), (.96, 1.12, .31), (.45, .52, .27), (-.10, .10, .23)], [.33, .28, .23, .24], [.34, .28, .21, .19], (0, 0, 1), .07); B.paw_(F, (-.20, -.08, -.02), (-.30, -1, -.10), (0, -.1, 1), 1.12)
    calm(F, .012); hug = lambda q: F.hug(np.array(q, float), 0.)
    for q in (1, -1):
        for y in (2.65, 2.92, 3.20): T(hug([(q * .78, y, 1.35), (q * .84, y - .04, 1.0), (q * .84, y - .1, .6)]), [.012, .030, .010], k=.10, sub=True)
        T(hug([(q * .6, 3.95, 1.55), (q * .85, 3.68, 1.05), (q * .95, 3.42, .5)]), [.025, .055, .03], k=.07, sub=True)
    T([(.1, 5.2, .5), (.62, 5.35, .16), (1.12, 4.7, .11), (1.20, 3.9, .11)], [.11, .09, .08, .13], k=.05)
    # mass of the mane: wide round the face, down over the whole chest
    E(L(0, -.78, .04), (.92, .60, .78), .10, R); E((0, 1.15, 1.75), (.98, .72, .95), .14); T([(0, .95, 1.55), (0, .92, .95), (0, 1.0, .42)], [.84, .74, .55], [.55, .46, .40], (0, 1, 0), .12); T([(0, 1.4, 1.9), (0, 2.2, 1.45)], [.88, .78], [.80, .75], (0, 0, 1), .14); LN.face(F); calm(F, .004)
    G = F.like(); G.d = F.d.copy(); side, back = R[:, 0], R[:, 1]; low = lambda a: a[np.argsort(-np.abs(a))]; to = lambda p, c: G.hug(p, 0., np.broadcast_to(c, p.shape), 110); neck = lambda p: A(0, .7, -.8) + X * np.sign(p[:, :1]) * .3
    fall = lambda p: back * .42 - Z * .95 + side * (np.tanh(LN.local(p)[:, :1] * 5) * .50) * smooth(-.4, .3, LN.local(p)[:, 2:])
    for y, n in ((2.55, 11), (2.20, 12), (1.85, 12)): a = low(np.linspace(-1.75, 1.75, n) + r.uniform(-.07, .07, n)); locks_(F, G, to(np.stack([1.7 * np.sin(a), y + r.uniform(-.09, .09, n), 1.2 + 1.8 * np.cos(a)], 1), A(0, y, 1.2)), neck, 1.05, .14, r)
    front = lambda p: -Z + X * (np.tanh(p[:, :1] * 3) * .16)      # over the chest: straight down, a little outwards
    for z, w, n in ((1.02, .72, 9), (1.32, .80, 10), (1.62, .86, 11), (1.90, .90, 11)): x = low(np.linspace(-w, w, n) + r.uniform(-.04, .04, n)); locks_(F, G, to(np.stack([x, -.6 + 0 * x, z + r.uniform(-.09, .09, n)], 1), A(0, 1.4, z)), front, .82, .095, r, .09, .30, .028, .06)
    for f, n, ln, w, m in ((-1.20, 13, 1.3, .150, 2.2), (-.88, 17, 1.35, .140, 2.4), (-.56, 20, 1.25, .125, 2.5), (-.28, 23, 1.0, .100, 2.5)): a = low(np.linspace(-m, m, n) + r.uniform(-.07, .07, n)); locks_(F, G, to(np.array([L(1.7 * np.sin(q), f + r.uniform(-.05, .05), -.10 + 1.7 * np.cos(q)) for q in a]), L(0, f, -.10)), fall, ln, w, r, .055, .36, .040, .085)
    for q in (1, -1): a = np.linspace(-.85, .05, 7); locks_(F, G, to(np.stack([L(q * 1.0, -.10 + r.uniform(-.03, .03), z) for z in a]), L(0, -.12, -.3)), fall, .80, .080, r, .06, .25, .02, .03)
    for f, x, n in ((-.15, .32, 6), (.08, .22, 5)): locks_(F, G, to(np.array([L(q, f, -1.5) for q in np.linspace(-x, x, n)]), L(0, f, -.9)), lambda p: back * .3 - Z, .60, .075, r, .05, .25, .018, .03)
    for f, x, n in ((-.26, .40, 8), (-.08, .32, 7)): locks_(F, G, to(np.array([L(q, f - .5 * q * q, 1.2) for q in np.linspace(-x, x, n)]), L(0, f - .25, 0)), lambda p: back * .8 + R[:, 2] * .6 + side * LN.local(p)[:, :1] * 1.6, .60, .065, r, .07, .25, .016, .02)      # standing up over the brow
    
    for q in (1, -1): E(L(q * .70, -.34, .50), (.17, .11, .17), .05, R); E(L(q * .72, -.23, .49), (.10, .08, .10), .02, R, sub=True); T([L(q * .52, -.24, .62), L(q * .66, -.22, .60), L(q * .76, -.24, .46)], [.03, .055, .02], k=.03)      # round ears standing out of the mane
    F.d = np.maximum(F.d, np.minimum(-F.ax[2][None, None], F.ax[1][None, :, None] - f4(.02))); return F
if __name__ == '__main__':
    quick = 'quick' in sys.argv; F = lion(.024 if quick else .015); v, q = F.mesh(); t = O.tris(q); v, t = O.main_pieces(v, t, .01)[:2]; assert O.closed(t); v = v * SZ_ * (1.16, 1.06, 1); n = O.normals(v, t); a = O.shade(v, t, n, .03); print('box', v.min(0).round(2), v.max(0).round(2), len(t)); blk = np.array([(x, y, z) for x in (-1.12, 1.12) for y in (-.02, 3.7) for z in (-3., 0)], float); bq = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); L_ = HERE / 'cache/lion_look'; L_.mkdir(exist_ok=True)
    col = O.stone(v * .8 + 5.3, n, np.clip(a * .85, 0, 1)); col = np.clip(col * (1.16, 1.13, 1.10), 0, 255); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)
    g = np.linspace(0, 1, 30); bv, bn, bf = [], [], []
    for ax, sg in ((1, -1), (0, -1), (0, 1), (2, 1)):      # the block in the pictures, in fine pieces
        lo, hi = blk[0], blk[-1]; o = [i for i in range(3) if i != ax]; U, W_ = np.meshgrid(g, g, indexing='ij'); P = np.zeros((900, 3)); P[:, ax] = hi[ax] if sg > 0 else lo[ax]; P[:, o[0]] = lo[o[0]] + (hi - lo)[o[0]] * U.ravel(); P[:, o[1]] = lo[o[1]] + (hi - lo)[o[1]] * W_.ravel(); N = np.zeros((900, 3)); N[:, ax] = sg; i = (np.arange(29)[:, None] * 30 + np.arange(29)).ravel() + 900 * len(bv); T_ = np.vstack([np.stack([i, i + 30, i + 31], 1), np.stack([i, i + 31, i + 1], 1)]); bv.append(P); bn.append(N); bf.append(T_ if (ax != 1) == (sg > 0) else T_[:, ::-1])
    bv, bn, bf = map(np.vstack, (bv, bn, bf))
    for k, m in (('', 16000), ('_far', 1200)):
        lv, lf, near = O.reduce(v, t, m); assert O.closed(lf); lc, ln = col[near], n[near]
        if not quick: np.savez_compressed(HERE / f'cache/lion_bento{k}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(ln).astype('f4'), col=((lc / 255) ** 2.2).astype('f4'))
        print('LION', k, len(lf), lv.min(0).round(2), lv.max(0).round(2), flush=True)
        for i, e in enumerate((((-1.2, -12, -4.2), (4.5, -11, -4.2), (-9, -7, 1.), (9, 5, 2.)) if not k else ((-1.2, -12, -4.2),))): O.picture(L_ / f'{i}{k}.png', np.vstack([lv, bv]), np.vstack([lf, bf + len(lv)]), V(*e), V(0, 1.2, .6), 3.6, 700, 1.25, np.vstack([ln, bn]), np.vstack([lc, np.full((len(bv), 3), 190.)]))
