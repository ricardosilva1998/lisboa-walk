# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What grows in the paving beds: ragged low ground cover and one or two thin oleanders with long narrow leaves, some in flower (photos 138, 140, 141). bed(shape, mid) -> corners, faces, colours; plain leaves of four corners, no picture. Runs without Blender."""
import math
import numpy as np
def bed(shape, mid=False):
    r = np.random.default_rng(40 + shape); V, C = [], []; every, fat = (4, 2.) if mid else (1, 1.)
    def leaf(p, d, L, w, col):
        d = d/np.linalg.norm(d); s = np.cross(d, r.normal(size=3)); s /= np.linalg.norm(s) + 1e-9; V.append([p, p + d*L*.5 + s*w/2, p + d*L - np.array([0, 0, .12*L]), p + d*L*.5 - s*w/2]); C.append([np.clip(np.array(col)*r.uniform(.7, 1.3), 0, 1)]*4)
    for k in range(900):      # ground cover: thick in patches, open at two corners
        x, y = r.uniform(-.95, .95, 2); q = math.sin(3.1*x + shape) + math.cos(2.7*y + 2*shape); h = .05 + .13*max(0, q + .9)*r.uniform(.4, 1)
        if q < -1.05 or k % every: continue
        leaf(np.array([x, y, r.uniform(0, .5)*h]), np.array([*r.normal(0, .8, 2), r.uniform(.25, 1.)]), .10*fat*r.uniform(.7, 1.4), .035*fat, (.045, .085, .022) if r.random() < .85 else (.13, .10, .045))
    n = 0
    for c, tall, stems in (((-.25, .1), (1.25, .95, .75)[shape], 9), ((.45, -.35), (.7, .5, 1.05)[shape], 6)):
        for k in range(stems):
            a = r.uniform(0, math.tau); lean = r.uniform(.12, .75); H = tall*r.uniform(.65, 1.); p = np.array([c[0], c[1], 0.]) + np.r_[r.normal(0, .05, 2), 0]; out = np.array([math.cos(a), math.sin(a), 0]); at = lambda t: p + out*lean*H*t*t + np.array([0, 0, H*t*(1 - .18*t)])
            for t0, t1 in zip(np.linspace(0, .85, 4), np.linspace(0, .85, 4)[1:]): q0, q1 = at(t0), at(t1); s = np.cross(q1 - q0, out + [0, 0, .01]); s /= np.linalg.norm(s) + 1e-9; V.append([q0 - s*.007, q0 + s*.007, q1 + s*.006, q1 - s*.006]); C.append([np.array([.12, .10, .06])]*4)
            for t in np.linspace(.25, 1, 11):
                for j in range(3):
                    n += 1
                    if n % (2 if mid else 1): continue
                    b = r.uniform(0, math.tau); leaf(at(t), np.array([math.cos(b), math.sin(b), r.uniform(.3, 1.3)]), .17*r.uniform(.7, 1.2)*(1.25 if mid else 1), .026*(1.7 if mid else 1), (.075, .125, .035))
            if shape != 1 and k % 3 == 0:
                for j in range(5 if mid else 12): leaf(at(1.) + r.normal(0, .035, 3), r.normal(size=3), .05, .045, (.80, .78, .74) if shape == 0 else (.72, .28, .36))
    V, C = np.array(V, float).reshape(-1, 3), np.array(C, float).reshape(-1, 3); return V, np.arange(len(V)).reshape(-1, 4), C
if __name__ == '__main__':
    for i in range(3):
        for m in (0, 1): v, f, c = bed(i, m); assert v[:, 2].min() > -.1 and abs(v[:, :2]).max() < 1.9 and np.isfinite(v).all(); print(i, m, 2*len(f), 'triangles', v.max(0).round(2))
