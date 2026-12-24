# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The hair of this monument, one cut for nearly all heads (photo 1, enlarged): a calm smooth crown, short deep notches only near the lower edge of the fringe, the ear quite free, a heavy square lock behind it.
bob(G, length, fringe, ...) instead of hair() + locks() + ragged()."""
import numpy as np
from sculpt import tube, smooth, A

def bob(G, length=.10, fringe=.035, side=.0, out=.014, notch=.019, n=26, ear=(66, 108), seed=0, comb=.25, k=.004):
    """All lengths in metres of a normal head, from between the eyes: fringe = its edge above the eyes, side = lower end of the lock in front of the ear (+ above the eyes), length = lower end of the hair at the nape (below the eyes, .06 short, .10 usual, .14 long).
    out = thickness, notch = depth of the notches, n = their number round the head, ear = the free part in degrees from the nose (None: the hair covers the ears), comb = how much of a notch runs on up the crown."""
    R, B, O, r = G.Rh, G.b.big, G.H((0, 0, 0)), np.random.default_rng(seed)
    a = np.linspace(-180, 180, n, endpoint=False) + r.uniform(-.38, .38, n) * 360 / n; deep, drop = r.uniform(.55, 1.15, n), r.uniform(-.007, .007, n)
    e0, e1 = ear or (74, 76); hem = ([0, e0 - 22, e0 - 8, e0, e0 + 3, e1 - 3, e1, e1 + 14, 180], [fringe, fringe - .002, side + .3 * (fringe - side), side, .012, .012, -length * .92, -length, -length] if ear else [fringe, fringe - .002, fringe - .01, -.02, -.05, -.06, -length * .92, -length, -length])
    zs = np.array([.078, .068, .048, .015, -.02, -length, -length - .03]); wx = (np.array([.040, .058, .071, .078, .079, .083, .080]) + out) * B; wy = (np.array([.052, .078, .094, .102, .100, .094, .086]) + out) * B
    def cut(X, Y, Z, U):
        P = np.stack(np.broadcast_arrays(X - O[0], Y - O[1], Z - O[2]), -1) @ R / B; q = np.degrees(np.arctan2(P[..., 0], .092 - P[..., 1])); z = P[..., 2]
        d = (q[..., None] - a + 180) % 360 - 180; i = np.abs(d).argmin(-1); w = np.abs(np.take_along_axis(d, i[..., None], -1)[..., 0]); s = (np.sort(a)[np.searchsorted(np.sort(a), q) % n] * 7.3) % 1      # nearest notch, and one number per lock between two notches
        h = np.interp(np.abs(q), *hem) + .011 * (s - .5); up = z - h
        g = deep[i] * np.clip(1 - w / 4.2, 0, 1) * (np.clip(1 - up / (.034 + .02 * s), 0, 1) ** .6 + comb * smooth(.075, .03, z) * .5)
        return B * (notch * g + (.05 + .09 * smooth(-.02, -.05, z)) * smooth(.002, -.002, up) - .006 * smooth(70, 30, np.abs(q)) * smooth(.07, .045, z))
    L = G.layer(G.H((0, .08, 0)) - .32, G.H((0, .08, 0)) + .32); L.add(tube([G.H((0, .092 + (.012 if z < -.05 else -.004 if z > .06 else 0), z)) for z in zs], wx, wy, R[:, 1], 5, info=True), .01, disp=cut); return G.merge(L, k)
