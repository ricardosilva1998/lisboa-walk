# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The woman with the veil on the south pedestal of the Pombal monument (photos 697, 862), fully robed. Same frame and tools as south.py."""
from south import *
def woman(h=.025):
    """Lisbon: a slow S. Weight on her right leg, that hip out and high, her left shoulder high, head bent to her left, the skirt sweeping out at her left foot; both arms hold a blown veil over her head. In the original her chest is bare; here a loose, opaque robe closed at the neck covers her."""
    F = Field((-1.20, -6.0, 54.42), (.95, -3.95, 59.42), h); T = lambda q, w, t=None, n=None, k=.02, **kw: F.add(tube(q, w, t, n, 8), k, **kw); s_ = 2.50
    dirs = [sq(*u) for u in (((-.12, -1, .0), (.15, .02, 1)), ((-.04, -1, .1), (.13, -.22, 1)), ((.04, -1, .1), (-.13, .05, 1)), ((.04, -1, .1), (-.08, .24, 1)), ((.03, -1, -.10), (.20, -.10, 1)))]
    arms = {-1: dict(wrist=(-.62, -5.52, 58.90), pole=(-1, -.25, .0), hand=(.85, -.15, .40), palm=(.2, .75, -.6), curl=(.3, .5, .4), thumb=(.5, .5), girdle=.55), 1: dict(wrist=(-.06, -5.46, 59.00), pole=(1, -.30, .0), hand=(-.90, -.15, .30), palm=(-.1, .75, -.6), curl=(.3, .5, .4), thumb=(.5, .5), girdle=.62)}
    M, b, W = person('female', s_, (-.36, -5.10, 56.58), *dirs, arms, {-1: (A(-.34, -4.96, 54.66), A(-.05, -1, .05), A(-.25, -1, -.25)), 1: (A(.14, -4.86, 54.70), A(.25, -1, .1), A(.35, -1, -.3))}, {**CALM, 'jaww': .93, 'cheekw': .97, 'chin': .004, 'nose': .6, 'big': .92, 'low': .004}, (('upper', .94), ('fore', .92)), .95, lambda q: q.soften(.9)); J = lambda n: W(b.head_of(n))
    for v, f in M: F.solid(v, f, .006, band=.14)
    # robe: loose from both shoulders, closed at the neck; it hangs clear of the body in broad folds that run from her left shoulder to her right hip
    i, j = (int((z - F.lo[2]) / h) for z in (56.3, 58.35)); B = F.d[:, :, i:j]; n = max(1, round(.12 / h)); x, y, z = F.ax[0][:, None, None], F.ax[1][None, :, None], F.ax[2][None, None, i:j]; G, _ = window(F, (F.lo[0], F.lo[1], F.ax[2][i]), (F.ax[0][-1], F.ax[1][-1], F.ax[2][j - 1])); G.d = blur(np.minimum(B, .25), n) - f4(.022); B = F.d[:, :, i:i + G.d.shape[2]]; z = z[..., :B.shape[2]]
    column(G, [(58.02, -.21, -5.06, .17, .15), (57.90, -.21, -5.08, .26, .19), (57.70, -.21, -5.15, .315, .25), (57.42, -.21, -5.20, .305, .30), (57.10, -.25, -5.20, .235, .245), (56.88, -.31, -5.17, .275, .26), (56.60, -.37, -5.14, .37, .30), (56.35, -.38, -5.12, .40, .31)],
        [(.95, -.45, .042, .26, -.4), (.15, -1.05, .030, .22, -.4), (-.55, -1.65, .032, .20, -.2), (1.75, .35, .040, .24, -.3), (2.6, 1.6, .045, .25, -.3), (3.6, 2.7, .045, .25, -.3), (4.5, 3.8, .040, .24, -.3)], .14, 2.1)
    r = np.abs(x + .22); top = 57.90 + .09 * smooth(.02, .27, r) + .10 * (x + .22) + .05 * (y > -5.1) * (1 - smooth(.02, .27, r)); F.d[:, :, i:i + B.shape[2]] = np.minimum(B, np.maximum(G.d + f4(.45) * np.maximum(56.62 - z, 0), z - top).astype(f4)); del G, B
    # skirt: long folds sweep from the right hip across to the hem that trails at her left foot
    legs = [(J('thighR'), J('shinR'), J('footR')), (J('thighL'), J('shinL'), J('footL'))]
    column(F, [(56.95, -.30, -5.18, .25, .25), (56.60, -.38, -5.14, .39, .31), (56.2, -.38, -5.09, .40, .32), (55.7, -.28, -4.99, .36, .31), (55.1, -.13, -4.91, .41, .34), (54.75, .01, -4.82, .52, .44), (54.42, .12, -4.74, .64, .58)],
        [(-1.50, -.35, .050, .22, -.2), (-1.05, .25, .080, .20, -.2), (-.60, .72, .095, .20, -.2), (-.05, 1.18, .085, .18, -.2), (.55, 1.70, .080, .22, -.1), (1.35, 2.35, .075, .26, -.1), (2.4, 3.10, .080, .28, .0), (3.4, 3.95, .065, .28, .1), (-.35, .98, .035, .10, .35)], .05)
    for hp, kn, an in legs: T([hp, (hp + kn) / 2 + A(0, -.03, 0), kn + A(0, -.02, 0), (kn + an) / 2, an], [.20, .19, .155, .14, .12], k=.14)
    # one flat wrap of cloth round the hips, high at her left and behind, low over the right hip
    a = np.arange(40) / 40 * 2 * np.pi; v = np.stack([np.sin(a), -np.cos(a), 0 * a], 1); r = []; t = np.linspace(0, 1, 9)[:, None]; mid = A(-.36, -5.14, 0); z = 56.82 + .15 * np.sin(a) - .10 * np.cos(a) - (.38 + .08 * np.sin(a + 2.6)) * t
    for q in z: c = mid + v * .8 + Z * q[:, None]; r.append(np.linalg.norm((march(F, c, -v) - mid)[:, :2], axis=1))
    r = np.array(r)
    for _ in range(14): r = np.maximum(r, .25 * np.roll(r, 1, 1) + .5 * r + .25 * np.roll(r, -1, 1))      # cloth spans the hollows between the folds under it
    for _ in range(6): r = .25 * np.roll(r, 1, 1) + .5 * r + .25 * np.roll(r, -1, 1)
    r = r + .012 + .022 * np.sin(np.pi * t) ** .5 + sum(H * np.exp(-((t - t0 - k * np.sin(a + o)) / w) ** 2) for t0, k, o, w, H in ((.22, .16, .4, .09, .030), (.50, .20, .9, .10, .034), (.78, .14, 1.5, .09, .028))); g = mid + v * r[..., None] + Z * z[..., None]; cloth(F, np.concatenate([g, g[:, :1], g[:, :1] + .3 * (g[:, 1:2] - g[:, :1])], 1), .018, lines=[], n=5, k=.020, hem=0)
    # veil: one sheet held in both hands, blown back and to her left; its folds run out from the hands
    cloth(F, [[(-.76, -5.46, 58.86), (-.64, -5.56, 59.04), (-.40, -5.58, 59.06), (-.14, -5.56, 59.09), (.06, -5.44, 58.98)],
              [(-.90, -5.26, 58.62), (-.78, -5.30, 58.94), (-.42, -5.30, 59.04), (-.02, -5.28, 59.06), (.24, -5.22, 58.76)],
              [(-.96, -5.00, 58.36), (-.80, -4.96, 58.70), (-.40, -4.92, 58.84), (.08, -4.94, 58.80), (.40, -5.02, 58.48)],
              [(-.86, -4.76, 58.10), (-.70, -4.68, 58.34), (-.34, -4.62, 58.48), (.14, -4.66, 58.42), (.48, -4.84, 58.20)],
              [(-.76, -4.62, 57.88), (-.58, -4.54, 57.98), (-.26, -4.48, 58.06), (.22, -4.52, 58.04), (.52, -4.74, 57.94)],
              [(-.72, -4.56, 57.66), (-.50, -4.44, 57.62), (-.18, -4.40, 57.62), (.32, -4.46, 57.66), (.66, -4.68, 57.72)],
              [(-.60, -4.52, 57.44), (-.40, -4.38, 57.30), (-.06, -4.34, 57.18), (.46, -4.42, 57.28), (.84, -4.66, 57.56)]], .020,
          lines=[(.20, .06, .075, .034, -.3), (.24, .20, .110, .038, -.3), (.29, .33, .085, .034, -.2), (.33, .46, .070, .030, -.1), (.66, .56, .080, .034, -.2), (.70, .68, .110, .036, -.3), (.74, .80, .090, .034, -.3), (.79, .93, .070, .036, -.3)], n=12, crush=.012, creases=12, ripple=.04)
    # round slender arms, and a short wide sleeve that has slid down to each raised shoulder
    for d in 'RL':
        s, e, w = J('upper' + d), J('fore' + d), J('hand' + d); T([s, (s + e) / 2, e, e + (w - e) * .35, w], [.108, .094, .080, .080, .055], k=.05); u = unit(e - s); tubecloth(F, [s, s + u * .14, s + u * .30], [.17, .175, .165], .022, n=16, m=6, seed=ord(d), folds=5, amp=.022, width=.07, k=.05, hem=0)
    nk = J('neck'); up = unit(J('head') - nk); q = np.linspace(0, 2 * np.pi, 15); e1 = unit(np.cross(up, A(0, 1, 0))); c = nk + up * .06 + np.outer(np.cos(q), e1) + np.outer(np.sin(q), np.cross(up, e1)); c = march(F, nk + up * .05 + (c - nk - up * .06) * .30, nk + up * .06 - c, .006); T(c, .034, .022, None, .03)      # rolled edge of the robe round the neck
    hd, R, _ = waves(F, b, W, 11, .010); eyes(F, b, W)
    for d in (1, -1):      # parted hair, swept back over the ears; it falls in long waves behind the neck
        for x, y, z, w, n in ((.0, .0, .0, .085, 6), (-.012, .030, .020, .080, 5), (-.004, .062, .022, .090, 6)): tress(F, [hd(A(d * (q[0] + x), q[1] + y, q[2] + z)) for q in ((.012, .004, .084), (.052, .022, .066), (.080, .060, .022), (.079, .092, -.030), (.070, .118, -.090), (.078, .128, -.160), (.092, .120, -.235))], w, 60 + n + d, n, R @ A(d, .25, .1), .012)
    tress(F, [hd(A(0, .19, .02)), hd(A(.01, .20, -.08)), hd(A(.0, .17, -.18)), hd(A(-.01, .17, -.28))], .24, 60, 9, R @ A(0, 1, 0), .02)
    q = spline([(-.70, -5.54, 58.98), (-.52, -5.60, 59.07), (-.34, -5.60, 59.05), (-.16, -5.58, 59.08), (.0, -5.50, 59.02)], 3); [T(q + np.stack([0 * u, .034 * np.cos(u), .034 * np.sin(u)], 1), .040 + .010 * np.sin(1.7 * u), .034, None, .016) for u in (np.linspace(0, 7, len(q)) + i * 2.1 for i in range(3))]      # the cloth gathered in her hands
    for i, (c, r) in enumerate((((-.66, -4.98, 54.58), (.30, .28, .20)), ((-.68, -4.92, 54.82), (.20, .20, .19)), ((-.86, -4.94, 54.50), (.15, .22, .14)), ((-.60, -5.22, 54.48), (.20, .14, .11)))): stone(F, c, r, 70 + i, k=.09)      # rough rock at her right foot
    rough(F, (-1.1, -5.5, 54.42), (-.42, -4.6, 55.05), .007, 8, 40, 4)
    return F
