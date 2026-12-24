# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Patria, the stone group over the east gate of the Museu Militar (figure name `patria`). Brief and state: NOTES-patria.md. Order: parts/museu_militar/ORDERS.md.
A grown woman, 2.4 times life, calling out: helmet, right arm out with an upright sword, left arm up on a leaning flag pole; at her feet a shield, a wreath, laurel and heaped cloth.
SHE IS ALWAYS CLOTHED: the body is born as a dress (high collar, sleeves to the elbow, scale girdle, long skirt), there is no bare body in this file. No children. The face is women.greek_face, invented.
Work frame: metres, she faces -Y, +X is her left, z 0 = the ledge, origin = middle of the foot. place() turns it into the frame of the saved files: front towards +x.
Space taken from parts/museu_militar/museum.py (portal): ledges under |X| > 1.95 only, in the gap between them hangs the cloth, her feet 0.8 m under the ledge inside it; since 23 December 14:05 the attic's face stands at Y .78 and its cornice at Y .48 (ORDERS.md): she stands free before them, see BACK.

PY = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13 (numpy, openvdb; no Blender)
    python3 tools/slot.py PY parts/statues/patria.py clay [voxel mm]   -> cache/patria_clay.npz (v, q: one closed stone skin, work frame), about 1 GB
    PY parts/statues/patria.py look [thin]                             -> cache/patria_look/clay.png: front (394), from below at her left (108), from the other side (176), side, back, bust; thin = at the game's triangle count
    PY parts/statues/patria.py check                                   -> frames, bars, cameras, the clay's box and skin, the thinned count
    python3 parts/statues/q.py && python3 tools/slot.py blender -b --factory-startup -P parts/statues/patria.py -- all
                                                                       -> cache/patria.npz (v, f, uv), tex/patria{,_n,_orm}.webp, cache/patria_test/part.blend, four pictures in cache/patria_look/ (`shots`: only scene and pictures)
    PY parts/statues/patria.py paint                                   -> the textures again from the masks of the last bake
Sword, pole and spear point are plain closed bars added after the bake (a remesh would eat them); their paint lies in two spare squares of the same sheet (cache/patria_spare.json)."""
import sys, pathlib, math, json, os; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import cap      # memory guard
import numpy as np
from sdf import Field, ell, tube, smooth, spline, unit, V
F4 = np.float32; HERE = pathlib.Path(__file__).resolve().parent; LOOK = HERE / 'cache/patria_look'; CLAY = HERE / 'cache/patria_clay.npz'; SPARE = HERE / 'cache/patria_spare.json'
S = 2.4; FACE = S / 1.85      # her size against life (394: chin to girdle, arm, foot .8 m under the ledge); women.greek_face is written at 1.85
BOX = V(-3.2, -.9, -1.3), V(3.2, .75, 6.1)      # the room of the order: 6.4 wide, cloth 1.3 below the foot, pole tip at 6.1; the front 3 cm past the ledges' edge (x .87 in the saved frame), the back as BACK
BACK = -.75, -.45, 2.3, 3.2      # the zone's room, saved frame: nothing further back than x -.75, and than x -.45 between z 2.3 and 3.2 (the cornice behind her head)

# joints, read off 394 at 58 px a metre (her middle at x 606, the ledge at y 343); depth chosen so that the head clears the cornice and the knee stays inside the room
PEL, WAI, CHE = V(0, -.21, 1.44), V(0, -.25, 1.84), V(0, -.33, 2.17)
SR, ER, WR, FR = V(-.37, -.31, 2.40), V(-1.05, -.45, 2.30), V(-1.68, -.55, 2.13), V(-1.95, -.56, 2.21)      # right shoulder, elbow, wrist, fist round the sword
SL, EL, WL, FL = V(.35, -.33, 2.56), V(.43, -.37, 3.42), V(.50, -.35, 4.08), V(.52, -.33, 4.31)      # left, raised; the fist round the pole
EYE = V(-.03, -.56, 3.00); TURN, NOD = 30, -10      # between her eyes; head turned to her left, to the flag arm (394, 108 and 176 agree), chin up
POLE = V(2.20, -.22, .40), FL      # the pole's line: its foot in the heap at her left, her fist; so far forward that the flag's fall fits between it and the cornice
def pole(z): a, b = POLE; return a + (b - a) * (z - a[2]) / (b[2] - a[2])

# ---- cloth: ONE map of heights over the front view (x, z). Every cloth form is pushed out by it, so a fold runs on from the girdle into the fall. Ridges are narrow and sharp, the valley is what is left between them,
# they are born at a point and fan out, widths differ, some die on the way. Never tubes side by side: round 3 read as caterpillars and a barrel -------------------------------------------------------------
_g = lambda ph: (.5 + .5 * np.cos(ph)) ** 2 - .3      # narrow grooves, broad crests (the bodice's few pulled folds only)
MH, M0, MN = .01, (-3.36, -1.46), (673, 762)      # the map: step, corner (x, z), cells
def crest(T, P, hgt, wid, lean=0., sharp=1.6):
    """Raise the map along the line P [(x, z), ...]: a sharp crest hgt high with half width wid (one number or one per point; 0 high = born or dying there). lean > 0: steep on the right hand going along P,
    running out softly on the left; < 0 the other way. hgt < 0 cuts a valley. Where two folds meet the higher one wins."""
    P = np.asarray(P, float); S = spline(P, 10) if len(P) > 2 else np.linspace(P[0], P[1], 11); u = np.linspace(0, 1, len(S)); g = lambda a: np.interp(u, np.linspace(0, 1, max(np.size(a), 2)), np.broadcast_to(np.asarray(a, float), max(np.size(a), 2)))
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; s = np.linspace(0, L[-1], int(L[-1] / .008) + 2); D = np.stack([np.interp(s, L, S[:, k]) for k in (0, 1)], 1); hh, ww = np.interp(s, L, g(hgt)), np.interp(s, L, g(wid))
    t = np.gradient(D, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9; reach = ww.max() * (1 + abs(lean)) + MH; a = np.clip(((D.min(0) - reach - M0) / MH).astype(int), 0, MN); b = np.clip(((D.max(0) + reach - M0) / MH).astype(int) + 2, 0, MN)
    gx, gz = M0[0] + MH * np.arange(a[0], b[0]), M0[1] + MH * np.arange(a[1], b[1]); G = np.stack(np.meshgrid(gx, gz, indexing='ij'), -1).reshape(-1, 2); out = np.empty(len(G)); d2 = (D ** 2).sum(1)
    for i in range(0, len(G), 8000):
        p = G[i:i + 8000]; e2 = (p ** 2).sum(1)[:, None] - 2 * p @ D.T + d2; k = e2.argmin(1); dv = p - D[k]; right = t[k, 0] * dv[:, 1] - t[k, 1] * dv[:, 0] < 0
        out[i:i + 8000] = hh[k] * np.clip(1 - (np.sqrt(np.maximum(e2[np.arange(len(p)), k], 0) + 2e-4) - .014) / (ww[k] * np.where(right == (lean > 0), 1 - .55 * abs(lean), 1 + abs(lean))), 0, 1) ** sharp
    out = out.reshape(len(gx), len(gz)); w = (slice(a[0], b[0]), slice(a[1], b[1])); T[0][w] = np.maximum(T[0][w], out); T[1][w] = np.minimum(T[1][w], out)
def at(T, x, z):
    """The map between its cells (the nearest cell alone made stripes: 10 mm cells against 12 mm voxels)."""
    u, v = np.clip((x - M0[0]) / MH, 0, MN[0] - 1.001), np.clip((z - M0[1]) / MH, 0, MN[1] - 1.001); i, j = u.astype(int), v.astype(int); a, b = (u - i).astype(F4), (v - j).astype(F4)
    return T[i, j] * (1 - a) * (1 - b) + T[i + 1, j] * a * (1 - b) + T[i, j + 1] * (1 - a) * b + T[i + 1, j + 1] * a * b
_T = []
def folds():
    """The map: all of LINES, metres standing out."""
    if not _T:
        T = np.zeros((2, *MN))
        for P, hgt, wid, lean in LINES: crest(T, P, hgt, wid, lean)
        _T.append((T[0] + T[1]).astype(F4))
    return _T[0]
def cloth(X, Y, Z, _=None): return -at(folds(), X, Z) * smooth(.05, -.15, Y)      # for Field.add(disp=): the form is pushed out by the map; not its back, which nobody sees (half the triangles went there)
def drape(poly, front, thick=.06, deep=1., back=.6):
    """Cloth as a solid seen from the front: inside the outline poly [(x, z)], behind its face Y = front(x, z) less the folds; `thick` at the outline (a thin hem), deeper by `deep` a metre inwards, never behind Y = back."""
    p = np.asarray(poly, float); q = np.roll(p, -1, 0)
    def fn(X, Y, Z):
        x, z = X[:, 0, :].astype(float), Z[:, 0, :].astype(float); d2 = np.full(np.broadcast_shapes(x.shape, z.shape), 1e9); ins = np.zeros(d2.shape, bool)
        for a, b in zip(p, q):
            e = b - a; w0, w1 = x - a[0], z - a[1]; t = np.clip((w0 * e[0] + w1 * e[1]) / (e @ e), 0, 1); d2 = np.minimum(d2, (w0 - e[0] * t) ** 2 + (w1 - e[1] * t) ** 2)
            if e[1]: ins ^= ((a[1] <= z) != (b[1] <= z)) & (x < a[0] + e[0] * (z - a[1]) / e[1])
        s = np.sqrt(d2) * np.where(ins, -1, 1); y0 = front(x, z); yf = y0 - at(folds(), x, z); yb = np.minimum(np.maximum(y0 + thick + deep * np.maximum(-s, 0), yf + thick * .6), back)      # the back is plain
        return np.maximum(np.maximum(yf[:, None, :] - Y, Y - yb[:, None, :]), s[:, None, :]).astype(F4)
    return (p[:, 0].min(), -1., p[:, 1].min()), (p[:, 0].max(), back, p[:, 1].max()), fn

# outlines (x, z) of the three sheets. HEM: the cloth over the front edge, 3.4 m wide at the ledge, narrowing to the point in the middle; every fold ends in a tooth, between two teeth the hem jumps up; no foot shows (in a notch at x .17 the smooth leg under the skirt read as a bare one)
HEM = [(-1.74, .12), (-1.70, .0), (-1.40, -.40), (-1.22, -.28), (-.95, -.80), (-.80, -.62), (-.50, -1.12), (-.30, -.98), (-.02, -1.30), (.10, -1.04), (.22, -1.18), (.34, -1.00), (.46, -1.22), (.66, -1.02), (.86, -.90), (1.08, -.50), (1.34, -.56), (1.70, .0), (1.74, .12)]
THROWN = [(-.58, 1.20), (-.66, 1.36), (-.98, 1.47), (-1.43, 1.45), (-1.86, 1.30), (-2.18, 1.02), (-2.32, .80), (-2.33, .34), (-2.20, .40), (-2.06, .66), (-1.86, .84), (-1.58, .98), (-1.25, 1.08), (-.95, 1.13), (-.72, 1.17)]      # thrown over the shield's upper edge: ONE calm slanting hem with a hanging corner (a row of teeth over the boss read as an open mouth)
FLAG = [(-.05, 5.62), (-.34, 5.22), (-.66, 4.72), (-.82, 4.22), (-.80, 3.95), (-.70, 3.50), (-.54, 3.88), (-.38, 3.78), (-.24, 3.96), (-.02, 3.56), (.10, 3.72), (.24, 3.62), (.38, 3.84), (.52, 3.30), (.70, 3.00), (.95, 2.30), (1.22, 1.50), (1.45, .85), (1.80, .62), (2.20, .85),
        (2.00, 1.50), (1.75, 2.30), (1.50, 3.00), (1.34, 3.60), (1.16, 4.20), (.90, 4.75), (.52, 5.25), (.18, 5.58)]      # from the knot under the spear point: the crumpled sail with a torn lower edge behind her head, the long end down along the pole
SHIELD = V(-1.50, -.60, .68), unit(V(-.10, -1, .22)), .65      # middle, axis, radius: 1.3 m, face to the viewer, leaning back on the heap
LINES = [      # (line, height, half width, lean)
    # skirt: from the girdle, fanning out and running on into the fall, each to its tooth; also over the forward leg: folds, no smooth form
    ([(-.33, 1.72), (-.47, 1.25), (-.62, .65), (-.80, .05), (-.95, -.80)], [0, .08, .13, .16, .14], [.07, .12, .16, .20, .15], .6), ([(-.20, 1.72), (-.27, 1.25), (-.36, .65), (-.44, .0), (-.50, -1.12)], [0, .06, .12, .17, .14], [.05, .09, .13, .17, .13], -.5),
    ([(-.05, 1.70), (-.06, 1.20), (-.07, .55), (-.05, -.10), (-.02, -1.30)], [0, .05, .10, .13, .12], [.04, .06, .09, .11, .11], .5), ([(.10, 1.60), (.15, 1.10), (.19, .55), (.21, -.10), (.22, -1.18)], [0, .07, .13, .15, .13], [.05, .08, .11, .12, .10], -.5),
    ([(.10, 1.72), (.07, 1.45), (.06, 1.15)], [0, .05, 0], .06, -.4), ([(.36, .98), (.40, .50), (.43, -.10), (.46, -1.22)], [0, .10, .14, .13], [.06, .10, .13, .11], .6),
    ([(.30, 1.72), (.45, 1.30), (.60, .75), (.74, .10), (.86, -.90)], [0, .08, .13, .16, .13], [.07, .12, .17, .21, .15], -.6), ([(.36, 1.70), (.58, 1.35), (.74, 1.02)], [0, .05, 0], [.05, .09, .10], .4), ([(.12, 1.02), (-.08, 1.30), (-.24, 1.55)], [0, .04, 0], .06, .5),
    # the fall's outer folds, and the V-shaped swags hanging between two folds (steep below)
    ([(-1.52, .15), (-1.48, -.10), (-1.40, -.40)], [.05, .11, .11], [.08, .12, .10], .5), ([(1.44, .15), (1.40, -.15), (1.34, -.56)], [.05, .10, .10], [.08, .11, .09], -.5),
    ([(-1.50, .02), (-1.34, -.12), (-1.20, -.15), (-1.04, -.02), (-.90, .16)], [0, .09, .11, .08, 0], [.08, .11, .12, .10, .08], .7), ([(-1.36, -.14), (-1.22, -.24), (-1.06, -.34), (-.92, -.22)], [0, .06, .08, 0], .07, .7), ([(.72, .02), (.86, -.22), (1.02, -.34), (1.22, -.22), (1.42, .08)], [0, .09, .11, .08, 0], [.08, .12, .13, .10, .08], .7),
    # her right: the cloth thrown over the shield, five slanting folds, each to a tooth of its hem; the heap between skirt and shield; the end trailing on the ledge
    ([(-.68, 1.36), (-.78, 1.24), (-.86, 1.10)], [.04, .08, .08], [.06, .08, .07], -.5), ([(-.83, 1.45), (-.98, 1.22), (-1.10, .98)], [.04, .10, .11], [.07, .10, .09], -.5), ([(-1.13, 1.47), (-1.34, 1.12), (-1.50, .78)], [.04, .12, .12], [.08, .13, .11], -.5),
    ([(-1.50, 1.42), (-1.76, .98), (-1.94, .56)], [.04, .13, .13], [.08, .14, .12], -.5), ([(-1.88, 1.26), (-2.16, .88), (-2.26, .54)], [.04, .11, .11], [.07, .11, .09], -.5),
    ([(-.55, 1.38), (-.68, .90), (-.82, .40), (-.95, .05)], [0, .07, .09, .08], [.06, .10, .12, .12], .5), ([(-2.30, .50), (-2.65, .30), (-3.10, .10)], [0, .10, .07], .10, .6), ([(-2.50, .20), (-2.80, .10), (-3.12, .03)], [0, .07, .04], .07, .6),
    # her left: cloth between the laurel
    ([(.50, 1.36), (.62, .95), (.80, .45), (.98, .05)], [0, .09, .12, .10], [.06, .10, .13, .12], -.5), ([(.95, 1.15), (1.30, .85), (1.75, .55), (2.30, .28)], [0, .10, .12, .07], [.07, .11, .13, .10], .6), ([(1.50, .85), (1.90, .45), (2.40, .20), (3.00, .06)], [0, .09, .10, .05], [.07, .11, .11, .08], .6), ([(1.10, .62), (1.32, .34), (1.50, .06)], [0, .09, .08], [.06, .10, .10], -.5),
    # flag: slanting folds from the knot to the teeth of the torn edge, one dying; the long end in three uneven folds
    ([(-.02, 5.50), (-.30, 5.00), (-.62, 4.45), (-.74, 3.95), (-.70, 3.50)], [.03, .10, .14, .12, .10], [.05, .09, .12, .10, .08], .6), ([(-.02, 5.50), (-.10, 4.90), (-.10, 4.20), (-.02, 3.56)], [.03, .09, .14, .12], [.05, .10, .15, .12], -.5), ([(.0, 5.50), (-.22, 4.95), (-.36, 4.55)], [.02, .07, 0], [.05, .08, .09], .5),
    ([(-.66, 4.38), (-.42, 4.08), (-.22, 4.10), (-.06, 4.36)], [0, .08, .09, 0], [.07, .10, .10, .07], .7), ([(-.60, 4.02), (-.44, 3.86), (-.30, 3.92)], [0, .06, 0], .07, .7), ([(-.38, 5.02), (-.44, 4.62), (-.40, 4.30)], [0, -.09, 0], [.10, .20, .12], 0),      # crumpled: sagging folds between the long ones, a hollow under the knot
    ([(.08, 5.45), (.26, 4.85), (.40, 4.20), (.52, 3.30)], [.03, .09, .13, .11], [.05, .09, .12, .10], -.5), ([(.14, 5.40), (.46, 4.90), (.70, 4.40)], [.02, .06, 0], [.05, .09, .10], .5),
    ([(.30, 5.40), (.72, 4.60), (1.02, 3.60), (1.22, 2.60), (1.48, 1.60), (1.66, .90)], [.02, .08, .09, .09, .09, .07], [.06, .10, .12, .13, .14, .12], .5), ([(.52, 5.25), (1.00, 4.40), (1.32, 3.40), (1.56, 2.40), (1.84, 1.40), (2.00, .80)], [.02, .09, .11, .11, .10, .08], [.06, .13, .17, .19, .20, .16], -.6),
    ([(1.30, 3.60), (1.62, 2.60), (1.90, 1.70), (2.10, .90)], [0, .07, .08, .06], .09, .5),
    # sleeves: two creases each, across the arm
    ([(-.58, 2.54), (-.61, 2.38), (-.66, 2.20)], [0, .035, 0], .05, .5), ([(-.82, 2.52), (-.86, 2.34), (-.92, 2.16)], [0, .04, 0], .06, -.5), ([(.24, 2.96), (.40, 2.90), (.56, 2.98)], [0, .035, 0], .05, .5), ([(.26, 3.22), (.42, 3.15), (.60, 3.24)], [0, .04, 0], .06, -.5)]

def solid_in(f, v, q, k=.02, band=.06):
    """Blend a closed quad mesh into the field inside its own box (Field.solid fills the whole grid: memory)."""
    import openvdb
    sl, _ = f.box(v.min(0), v.max(0), band + .02); lo = f.lo + np.array([s.start for s in sl]) * f.h; g = openvdb.FloatGrid.createLevelSetFromPolygons((v - lo) / f.h, triangles=np.vstack([q[:, :3], q[:, [0, 2, 3]]]).astype(np.uint32), halfWidth=band / f.h)
    d = np.empty(f.d[sl].shape, F4); g.copyToArray(d); d *= F4(f.h); a = f.d[sl]; w = np.maximum(k - np.abs(a - d), 0) / k; f.d[sl] = np.minimum(a, d) - w * w * k / 4

# ---- head: the shared face under a helmet, in the face's own units (1.85 times life, from between the eyes, x her left, y BACK, z up) -------------------
def helmet(f):
    """Round cap with a brow edge that falls to the nape, a thick rim, a low crest from brow to nape, a flap over each ear."""
    import women
    X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; rz = lambda y: .078 - .50 * (y + .07); _, _, cap_ = ell((0, .095, .040), (.184, .202, .165))
    f.d = women._u(f.d, np.maximum(cap_(X, Y, Z), (F4(.078) - F4(.50) * (Y + F4(.07)) - Z) * F4(.9)), .006).astype(F4); R = []
    for a in np.linspace(-np.pi, np.pi, 49):
        s = 1.
        for _ in range(3): y = .095 - .204 * s * math.cos(a); s = math.sqrt(max(1 - ((rz(y) - .04) / .165) ** 2, .05))
        R.append((.186 * s * math.sin(a), y, rz(y)))
    f.add(tube(R, .013, n=3), .008); f.add(tube([(0, -.085, .150), (0, .0, .205), (0, .10, .222), (0, .20, .195), (0, .275, .12)], [.035, .045, .048, .045, .035], .027, V(1, 0, 0), n=8), .008)
    for s in (-1, 1): f.add(tube([(s * .172, .035, .03), (s * .166, .015, -.06), (s * .150, -.01, -.15)], [.06, .058, .035], .02, V(1, 0, 0), n=8), .008)
def head(h=.004):
    import women
    f = Field((-.27, -.15, -.455), (.27, .345, .33), h); women.greek_face(f); women.waves(f, **women.JUSTICE_HAIR); helmet(f); f.add(ell((0, -.058, -.125), (.027, .026, .017)), .006, sub=True)      # calling out: the mouth a little open
    f.d = np.maximum(f.d, F4(-.435) - f.ax[2]).astype(F4); v, q = f.mesh(); return women.held(v, TURN, NOD) * FACE + EYE, q

# ---- the whole group as one field ------------------------------------------------------------------------------------------------------------------
def leaf(f, p, d, n, l=.33, w=.15, lift=.22):
    """A pointed laurel leaf from p along d, lying flat on the normal n, its tip lifted, with a middle rib (the form of crest.leaf)."""
    q = lambda a, b: p + d * (l * a) + n * (l * b); f.add(tube([q(0, 0), q(.35, lift * .5), q(.72, lift * .75), q(1, lift * .45)], np.array([.25, .5, .38, .08]) * w, np.array([.17, .21, .17, .09]) * w, n, n=5), .012)
    f.add(tube([q(.08, lift * .15) + n * .2 * w, q(.45, lift * .6) + n * .23 * w, q(.9, lift * .65) + n * .15 * w], .015, n=4), .006)
def laurel(f, stems, l=.33):
    """Bunches lying on what is there: a stem, pointed leaves by turns left and right of it, one at its end."""
    for j, P in enumerate(stems):
        s = f.hug(spline(np.array(P, float), 6), .03); n = f.grad(s)
        for _ in range(8): n[1:-1] = (n[:-2] + 2 * n[1:-1] + n[2:]) / 4      # the folds under the stem must not turn every leaf another way
        n = unit(n.mean(0)) * .5 + n * .5; n /= np.linalg.norm(n, axis=1, keepdims=True); tn = np.gradient(s, axis=0); tn /= np.linalg.norm(tn, axis=1, keepdims=True) + 1e-9; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]; f.add(tube(s, .03, n=2), .02)
        for m, x in enumerate(np.arange(.06, L[-1], .17)):
            i = min(int(np.searchsorted(L, x)), len(s) - 1); side = unit(np.cross(tn[i], n[i])) * (-1) ** m; d = unit(tn[i] * .8 + side * .62); leaf(f, s[i] + n[i] * .015, d, unit(np.cross(np.cross(d, n[i]), d)), l * (.85 + .1 * ((m + j) % 3)))
        leaf(f, s[-1], tn[-1], unit(np.cross(np.cross(tn[-1], n[-1]), tn[-1])), l * 1.1)
def fist(f, c, a, g):
    """A closed fist round a bar: c its middle, a the forearm's direction, g the bar's. Four fingers lie round the bar, the thumb across the first."""
    e1 = unit(a - g * (a @ g)); e2 = np.cross(g, e1); e2 = e2 * (1 if e2[1] < 0 else -1); f.add(ell(c, (.085, .08, .125), np.stack([e1, e2, g], 1)), .03)      # e2: towards the viewer
    for j in range(4): o = c + g * (j - 1.5) * .06; f.add(tube([o + .072 * (math.cos(q) * e1 + math.sin(q) * e2) for q in np.radians((-30, 30, 90, 150, 200))], .034, n=4), .006)
    f.add(tube([c - e1 * .09 + e2 * .06 + g * .12, c + e2 * .105 + g * .10, c + e1 * .075 + e2 * .085 + g * .045], [.042, .038, .03], n=5), .008)
def clay(h=.012):
    """Everything of stone, one closed skin (v, quads) in the work frame."""
    import women
    f = Field(BOX[0] - (.12, .1, .12), (3.32, 1.0, 5.92), h); B = V(0, 1, 0)
    def t(P, w, th=None, nr=None, k=.08, n=8, info=False, **a): f.add(tube(np.array(P, float), np.array(w, float), None if th is None else np.array(th, float), nr, n=n, info=info), k, **a)
    e = lambda c, r, k=.08, R=None, **a: f.add(ell(c, r, R), k, **a)
    # the cloth hanging in the gap between the ledges: ONE sheet with a thin zigzag hem, its folds are the skirt's (LINES); behind the hem it is hollow, further up solid
    f.add(drape(HEM, lambda x, z: -.66 + .15 * (x / 1.6) ** 2 + .5 * np.maximum(z, 0), .06, 1.2, .55), .08)
    # skirt: one cone from the girdle into that sheet, the forward left knee and the right leg only as soft forms under it
    t([(0, -.22, 1.80), (.02, -.27, 1.10), (.05, -.30, .30), (.05, -.24, -.35)], [.40, .60, .76, .70], [.27, .36, .40, .32], B, disp=cloth)
    t([(.20, -.28, 1.38), (.23, -.44, .92), (.24, -.46, .48), (.22, -.40, .0)], [.27, .27, .26, .22], k=.12, disp=cloth)
    t([(-.20, -.22, 1.38), (-.27, -.16, .92), (-.30, -.08, .48), (-.31, -.02, .10)], [.27, .25, .21, .18], k=.07, disp=cloth)
    # bodice: one calm closed front from girdle to collar, shoulders, a yoke; a few slanting folds drawn to the raised arm
    pull = lambda X, Y, Z, _=None: (.02 * _g((Z - 1.1 * X) * (2 * np.pi / .24)) * smooth(2.5, 2.2, Z) + 0 * Y).astype(F4)
    t([PEL - V(0, 0, .10), WAI, V(0, -.31, 2.12)], [.40, .33, .38], [.29, .24, .27], B, .1); e(CHE, (.40, .28, .38), .1, disp=pull); e(CHE + V(0, -.06, -.02), (.33, .25, .28), .1, disp=pull); e((0, -.33, 2.42), (.45, .24, .14), .1)
    def girdle(X, Y, Z):
        x, y = X - F4(WAI[0]), Y - F4(WAI[1]); q = np.sqrt((x / .375) ** 2 + (y / .285) ** 2); row = np.floor((Z - F4(1.70)) / .095); u = np.arctan2(x, -y) * 9 / np.pi + .5 * row; v = (Z - F4(1.70)) / .095 - row
        return np.maximum((q - 1) * .285 - .022 * (1 - (2 * (u - np.floor(u)) - 1) ** 2) * (1 - .6 * v), np.abs(Z - F4(1.84)) - F4(.14)).astype(F4)      # rows of scales, each thickest at its lower edge
    f.add((V(-.5, -.62, 1.64), V(.5, .14, 2.04), girdle), .012)
    t([V(-.01, -.37, 2.58) + V(.18 * math.sin(a), -.155 * math.cos(a), -.03 * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 13)], [.05] * 13, k=.03, n=3)      # the collar, high
    # arms: a loose sleeve to the elbow, wider to its open hem, one end of it hanging; the forearm tapers to the wrist; a fist with a thumb round sword and pole
    for sh, el, wr, fi, bar, drop in ((SR, ER, WR, FR, unit(V(.10, 0, 2.04)), V(0, 0, -1)), (SL, EL, WL, FL, unit(FL - POLE[0]), unit(V(.75, 0, -.66)))):
        u = unit(el - sh); e(sh, .16, .08); t([sh, (sh + el) / 2, el + u * .03], [.165, .178, .205], k=.06, disp=cloth); t([el - u * .05, el + u * .12], [.165, .19], k=.012, sub=True)
        t([el - u * .10 + drop * .12, el + drop * .30, el + u * .04 + drop * .46], [.15, .11, .03], [.045, .04, .02], B, .04); t([el - u * .14, el + (wr - el) * .3, wr, wr + (fi - wr) * .5], [.105, .116, .078, .075], k=.03); fist(f, fi, unit(fi - wr), bar)
    # heaps: cloth rising steeply to her hip on both sides, low at the ends. Her right: a round shield of 1.3 m, face to the viewer (plain rim, a cross, no letters), a cloth thrown over its upper edge; behind the shield it is solid back into the heap (the open slit there took 2,000 of the thinned triangles)
    for c, r in (((-.70, -.15, .62), (.55, .48, .75)), ((-1.35, -.15, .40), (.60, .48, .55)), ((-2.00, -.17, .15), (.55, .46, .42)), ((-2.60, -.20, .02), (.55, .44, .24)), ((.72, -.15, .60), (.52, .48, .78)), ((1.35, -.15, .38), (.60, .48, .60)), ((2.00, -.17, .14), (.58, .46, .44)), ((2.62, -.20, .02), (.52, .44, .24))): e(c, r, .12, disp=cloth)
    c, ax, r = SHIELD; f.add(women.disc(c - ax * .26, ax, r * .95, .22), .03); f.add(women.disc(c, ax, r, .045, rim=.04, dish=-.045), .02); u_ = unit(np.cross(V(0, 0, 1), ax)); w_ = np.cross(ax, u_); d_ = unit(u_ + .25 * w_), unit(w_ - .25 * u_)
    for q_ in d_: f.add(tube([c + q_ * k * .56 + ax * .015 for k in (-1, 0, 1)], [.085] * 3, [.075] * 3, ax), .012)      # a broad raised cross, a little askew: with a boss the disc under the cloth's hem read as an eye
    f.add(drape(THROWN, lambda x, z: c[1] + (.125 - ax[0] * (x - c[0]) - ax[2] * (z - c[2])) / ax[1], .06, 1.5, .2), .03)
    # the laurel wreath of 70 cm before her knees, leaning on the skirt
    c, ax = V(-.38, -.72, .50), unit(V(-.12, -1, .30)); u = unit(np.cross(ax, V(0, 0, 1))); w = np.cross(u, ax); ring = lambda a, r=.31: c + r * (math.cos(a) * u + math.sin(a) * w); t([ring(a) for a in np.linspace(0, 2 * np.pi, 25)], [.05] * 25, k=.02, n=3)
    for i, a in enumerate(np.linspace(0, 2 * np.pi, 18, endpoint=False)): d = unit(ring(a + .1) - ring(a)); o = unit(ring(a) - c) * (-1) ** i; leaf(f, ring(a) + ax * .03, unit(d + o * .45), unit(ax - o * .2), .24, .11, .15)
    # her left: laurel in four bunches rising to her hip, cloth between them (LINES)
    laurel(f, [[(1.25, -.6, .30), (.95, -.6, .80), (.72, -.55, 1.28)], [(1.95, -.6, .22), (1.60, -.6, .62), (1.28, -.55, .98)], [(2.60, -.6, .10), (2.25, -.6, .38), (1.95, -.55, .62)], [(2.20, -.65, .08), (2.70, -.62, .14), (3.12, -.55, .16)]])
    # flag, all of it BEHIND the pole (the dark pole crosses it in every photo): one crumpled sheet without a rim, its folds slanting from the knot under the spear point, a torn lower edge behind her head,
    # the long end falling along the pole before the cornice and the attic into the heap
    py = lambda z: POLE[0][1] + (POLE[1][1] - POLE[0][1]) * (z - POLE[0][2]) / (POLE[1][2] - POLE[0][2]); f.add(drape(FLAG, lambda x, z: py(z) + .22 * smooth(5.60, 5.0, z) + .10 * np.exp(-((x + .15) / .5) ** 2 - ((z - 4.5) / .6) ** 2) + .15 * (.5 + .5 * np.sin(2.6 * x - 1.3 * z + .5)) * smooth(5.3, 4.6, z), .12, 0, .5), .03)      # it billows: from the side it was a board
    t([pole(z) for z in (5.30, 5.52, 5.72)], [.09, .12, .07], k=.04)
    for i in range(7):      # long hair blown to her right from under the helmet
        a = V(-.17 - .02 * i, -.44 + .035 * i, 2.98 - .045 * i); b = V(-1.02 - .05 * (i % 3), -.24 + .03 * i, 2.86 - .07 * i - .05 * (i % 2)); m = lambda q, o: a + (b - a) * q + V(0, .02, o); t([a, m(.3, .06), m(.65, -.05), b], [.07, .075, .06, .028], k=.02)
    solid_in(f, *head())
    # the room: 3 cm into the ledges (and nothing but the sheet lower than that), free of attic and cornice (BACK), inside the order's box
    X, Y, Z = f.box(f.lo, f.lo + h * (f.n - 1), 0)[1]; lo, hi = BOX
    for d in (np.where(np.abs(X) > 1.72, F4(-.03) - Z, F4(-9)), np.where((Z > BACK[2]) & (Z < BACK[3]), Y + F4(BACK[1]), F4(-9)), np.abs(X) - F4(hi[0]), F4(lo[1]) - Y, Y - F4(hi[1]), F4(lo[2]) - Z): np.maximum(f.d, d, out=f.d)
    v, q = f.mesh(); n = len(q); v, q = women.keep_big(v, q); print('loose quads dropped:', n - len(q), flush=True); return v, q


# ---- bronze: sword, pole, spear point ----------------------------------------------------------------------------------------------------------------
def rod(a, b, ra, rb, n=6, side=None):
    """Closed n-sided bar from a to b (v, triangles facing out). ra, rb: radius, or (wide, thick) with `side` the wide direction."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); s = V(1, 0, 0) if side is None else np.asarray(side, float); x = unit(s - d * (s @ d)); y = np.cross(d, x); th = np.arange(n) * 2 * np.pi / n
    ring = lambda c, r: c + np.outer(np.cos(th), x) * np.broadcast_to(r, 2)[0] + np.outer(np.sin(th), y) * np.broadcast_to(r, 2)[1]; i = np.arange(n); j = (i + 1) % n
    return np.vstack([ring(a, ra), ring(b, rb), a, b]), np.vstack([np.stack([i, j, j + n], 1), np.stack([i, j + n, i + n], 1), np.stack([i * 0 + 2 * n, j, i], 1), np.stack([i * 0 + 2 * n + 1, i + n, j + n], 1)])
def bronze():
    """v, triangles, and per triangle 0 = green bronze (sword, spear point), 1 = the dark pole. Work frame."""
    d = unit(V(.10, 0, 2.04)); p = V(FR[0] - .013, FR[1], 1.95); x = V(1, 0, 0); at = lambda l: p + d * l; tip = (.004, .004)
    P = [(rod(at(0), at(.09), .02, .06), 0), (rod(at(.09), at(.15), .06, .035), 0), (rod(at(.15), at(.42), .036, .036), 0), (rod(at(.41) - x * .27, at(.41) + x * .27, (.035, .03), (.035, .03), 4, V(0, 0, 1)), 0),      # pommel, grip, guard
         (rod(at(.42), at(1.92), (.055, .02), (.035, .014), 4, x), 0), (rod(at(1.92), at(2.08), (.035, .014), tip, 4, x), 0),      # blade, its flat to the front
         (rod(pole(.34), pole(5.74), .04, .034), 1), (rod(pole(5.74), pole(5.80), .06, .06), 0), (rod(pole(5.80), pole(5.90), (.03, .03), (.075, .028), 4, x), 0), (rod(pole(5.90), pole(BOX[1][2] - .004), (.075, .028), tip, 4, x), 0)]
    k = np.cumsum([0] + [len(m[0]) for m, _ in P]); return np.vstack([m[0] for m, _ in P]), np.vstack([m[1] + i for (m, _), i in zip(P, k)]), np.concatenate([np.full(len(m[1]), c) for m, c in P])

# ---- frames --------------------------------------------------------------------------------------------------------------------------------------------
def place(p): p = np.atleast_2d(p); return np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1)      # work frame -> the saved files: front towards +x, her left +y
def unplace(p): p = np.atleast_2d(p); return np.stack([p[:, 1], -p[:, 0], p[:, 2]], 1)
MID = EYE + V(0, .14, 0); HEAD, R0 = 2.0, .42; LIFT, K = V(0, 0, 1.8), 4.      # sculpt.run is made for figures of about 1 m standing on z 0: the group goes in at a quarter, lifted, the head twice as large
def big(p, back=False):
    """The head HEAD times as large, the rest pushed outwards by the same step: thinning and texture then leave the face more; back: undone."""
    d = np.asarray(p, float) - MID; r = np.linalg.norm(d, axis=1, keepdims=True); a = R0 * (HEAD - 1); s = np.where(r < R0 * HEAD, r / HEAD, r - a) if back else np.where(r < R0, HEAD * r, r + a); return MID + d / np.maximum(r, 1e-9) * s
def to_bake(p): return (big(p) + LIFT) / K
def from_bake(p): return big(np.asarray(p, float) * K - LIFT, True)
SIZE = (.0, 14500, 1024); MOST = 15000      # sculpt.run: voxel (unused), triangles of the stone, texture; the order's limit with the bars
def load(): z = np.load(CLAY); return z['v'].astype(float), z['q']
def patria(h):
    """What sculpt.run asks of a figure."""
    import types; v, q = load(); m = (to_bake(v), q); return types.SimpleNamespace(parts=lambda low=False: [m], extra=[], marks={}, fold=(0., 0., 0.))

# ---- paint ----------------------------------------------------------------------------------------------------------------------------------------------
lin = lambda c: ((np.asarray(c, float) / 255 + .055) / 1.055) ** 2.4
GREEN, DARK = lin((62, 104, 84)), lin((34, 32, 30))
def spare(used, n=2):
    """n free squares (x, y, size in texels) of the sheet, well away from every used texel."""
    R = used.shape[0]
    for size, pad in ((28, 10), (16, 9), (8, 6)):
        w = size + 2 * pad; c = np.pad(np.cumsum(np.cumsum(used, 0, dtype=np.int64), 1), ((1, 0), (1, 0))); free = np.argwhere(c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w] == 0); out = []
        for y, x in free:
            if all(abs(y - b) >= w or abs(x - a) >= w for a, b in out): out.append((x, y))
            if len(out) == n: return [(int(x + pad), int(y + pad), size) for x, y in out]
    print('WARNING patria: no free square in the texture, the bronze is painted over its corner', flush=True); return [(4 + 16 * i, 4, 8) for i in range(n)]
def patina(name, ao, mid, line, e60, e130, up, *_):
    """Pale weathered limestone with dirt in the folds and rain runs (arch_out.stone, the arch's lioz); green bronze and the dark pole in two spare squares."""
    import women, tex, arch_out as A
    R = ao.shape[0]; P, at = women.texels(name, R); ss = lambda a, b, q: smooth(a, b, q[at]); hollow = np.clip(.40 * ss(.60, .15, ao) + .75 * ss(.70, .25, mid) + .35 * ss(.75, .30, line), 0, 1); nz = up[at] * 2 - 1; ny = tex.EXTRA.get('ny') if women.BLENDER else None
    c = np.full((R, R, 3), .4, 'f4'); r = np.full((R, R), .9, 'f4'); c[at] = lin(A.stone(from_bake(P) if women.BLENDER else unplace(P), np.stack([0 * nz, 0 * nz if ny is None else ny[at], nz], 1), hollow)); r[at] = np.clip(.86 + .06 * hollow - .04 * np.clip(nz, 0, 1), .8, .95)
    if women.BLENDER: used = np.zeros((R, R), bool); used[at] = True; sq = spare(used); SPARE.write_text(json.dumps(sq))      # outside Blender the saved file holds the bars already: their squares are read back
    else: sq = json.loads(SPARE.read_text())
    for (x, y, s), col, ro in zip(sq, (GREEN, DARK), (.55, .6)): g = np.random.default_rng(x).uniform(.85, 1.15, (s + 8, s + 8, 1)); c[y - 4:y + s + 4, x - 4:x + s + 4] = col * g; r[y - 4:y + s + 4, x - 4:x + s + 4] = ro
    return c, r, np.zeros_like(r)
def paint(): import women; women.patina = lambda name, ao, mid, line, e60, e130, up, *_: patina(name, ao, mid, line, e60, e130, up); women.repaint('patria')

# ---- the build in Blender ------------------------------------------------------------------------------------------------------------------------------
def bake():
    import geo, sculpt, figures
    figures.ELSEWHERE['patria'] = 'patria'; sculpt.run('patria', *SIZE); f = geo.CACHE / 'patria.npz'; d = np.load(f); v, g, uv = place(from_bake(d['v'])), d['f'], d['uv'].reshape(-1, 3, 2); sq = json.loads(SPARE.read_text()); R = SIZE[2]
    bv, bf, kind = bronze(); mid = np.array([[(x + s / 2) / R, 1 - (y + s / 2) / R] for x, y, s in sq])[kind]; buv = mid[:, None] + np.array([(-.25, -.25), (.25, -.25), (0, .25)]) * (sq[0][2] / R)      # each bar triangle: a small triangle inside its square
    v, g, uv = np.vstack([v, place(bv)]), np.vstack([g, bf + len(v)]), np.vstack([uv, buv]); tmp = geo.CACHE / '.patria.tmp.npz'; np.savez_compressed(tmp, v=v.astype('f4'), f=g.astype('i4'), uv=uv.astype('f4')); os.replace(tmp, f)
    mb = (f.stat().st_size + sum((geo.TEX / f'patria{x}.webp').stat().st_size for x in ('', '_n', '_orm'))) / 1e6; print('PATRIA', len(g), 'triangles,', round(mb, 2), 'MB, box', v.min(0).round(2), v.max(0).round(2), '' if len(g) <= MOST and mb < 1.5 else 'OVER THE LIMIT of the order', flush=True)      # no stop here: the pictures are still wanted
# test scene: the group twice in the open middle of Rossio (what tools/render.py shows), each on plain blocks of the gate: A as it stands (front to the east-north-east, in shade in the afternoon), B turned into the sun
UP = 11.7; COPIES = dict(A=((-20., -20., UP + .12), math.degrees(math.atan2(.52, .85))), B=((18., 45., UP + .12), 150.))      # the ledge above the pavement; place and where the front looks (degrees from +x)
STANDIN = [((-3., -6.5, -UP), (-1.01, 6.5, 0.)), ((-1.01, 1.95, -.75), (.87, 5.3, 0.)), ((-1.01, -5.3, -.75), (.87, -1.95, 0.)), ((-1.23, -2.3, 0.), (-.78, 2.3, 2.45)), ((-1.33, -2.55, 2.90), (-.48, 2.55, 3.17))]      # wall, the two ledges, attic, its cornice: frame of the saved file
EYE_Z = 1.7 - UP; SHOTS = dict(A_front394=('A', (42, 1.5, EYE_Z), (0, 0, 2.4), 170, 1), A_below108=('A', (13, 5.5, EYE_Z), (0, .2, 2.0), 68, 1), B_front_sun=('B', (42, 1.5, EYE_Z), (0, 0, 2.4), 170, 0), B_left176_sun=('B', (22, -14, EYE_Z), (0, 0, 2.4), 105, 0))      # copy, eye, aim (frame of the saved file), lens, stops
def world(copy, p): loc, rot = COPIES[copy]; a = math.radians(rot); p = np.asarray(p, float); return np.array([p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a), p[2]]) + loc
def shots():
    g = lambda q: ','.join(f'{x:.3f}' for x in q); return {k: [f'--pos={g(world(c, e))}', f'--look={g(world(c, a))}', '--mm', str(mm), '--res', '1000x1250'] + (['--ev', str(ev)] if ev else []) for k, (c, e, a, mm, ev) in SHOTS.items()}
def test():
    import bpy, geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_patria'); bpy.context.scene.collection.children.link(coll); d = np.load(geo.CACHE / 'patria.npz'); me = geo.mesh('patria', [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180)
    me.materials.append(geo.material('patria', *(geo.load_tex('patria' + x, not x) for x in ('', '_n', '_orm')))); stone = geo.material('patria_standin', color=(.56, .55, .52), rough=.9); Fq = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    for k, (loc, rot) in COPIES.items():
        geo.obj(f'patria_{k}', me, coll, loc=loc, rot=math.radians(rot))
        for i, (lo, hi) in enumerate(STANDIN): c = np.array([(x, y, z) for z in (lo[2], hi[2]) for x, y in ((lo[0], lo[1]), (hi[0], lo[1]), (hi[0], hi[1]), (lo[0], hi[1]))], 'f4'); geo.obj(f'patria_{k}_standin{i}', geo.mesh(f'patria_{k}_standin{i}', [dict(v=c, f=Fq, uv=np.zeros((6, 4, 2)))]), coll, stone, loc, math.radians(rot))
    (HERE / 'cache/patria_test').mkdir(parents=True, exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'cache/patria_test/part.blend'), relative_remap=True)

# ---- pictures of the clay and checks, without Blender ----------------------------------------------------------------------------------------------------
VIEW = dict(front=((.6, -45, -10.1), (0, 0, 2.4), 8.0, 1), below108=((5.5, -13, -10.1), (0, -.1, 2.3), 8.6, 1), left176=((-14, -22, -10.1), (0, 0, 2.4), 8.3, 1), side=((32, -3, -6), (0, -.1, 2.4), 8.0, 1), back=((2, 30, 8), (0, 0, 2.4), 8.0, -1), bust=((-3, -15, -5), (-.4, -.4, 2.9), 3.4, 1))      # eye, aim, metres high, sun from the front or the back
def whole(thin=False):
    """Stone and bars together: v, triangles, sRGB per point; thin: the stone at the game's count (uv's fast-simplification, as arch_out; the build itself thins in Blender)."""
    import arch_out as A
    v, q = load(); f = A.tris(q); bv, bf, kind = bronze()
    if thin: _, f, near = A.reduce(big(v), f, SIZE[1]); v = v[near]; v, f = A.used(v, f); assert A.closed(f), 'the thinned stone is not closed'
    c = np.full((len(v) + len(bv), 3), 176.); c[len(v) + bf[kind == 0]] = (70, 112, 92); c[len(v) + bf[kind == 1]] = (46, 43, 40); return np.vstack([v, bv]), np.vstack([f, bf + len(v)]), c
def sheet(out, thin=False):
    import arch_out as A, women
    v, f, c = whole(thin); im = [A.picture(None, v, f, e, a, m, 640, .833, col=c, sun=(.45, -.60 * s, .66)) for e, a, m, s in VIEW.values()]; im = np.vstack([np.hstack(im[:3]), np.hstack(im[3:])]); out = pathlib.Path(out); out.parent.mkdir(parents=True, exist_ok=True)
    women.png(out, np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])); print('SHEET', out, im.shape[1], 'x', im.shape[0], len(f), 'triangles', flush=True)
def room(p):
    """Points of the work frame: all inside the zone's room behind her (BACK)?"""
    w = place(p); band = w[(w[:, 2] > BACK[2]) & (w[:, 2] < BACK[3]), 0]; assert w[:, 0].min() >= BACK[0] - .012 and band.min() >= BACK[1] - .012, ('behind the room', w[:, 0].min(), band.min()); return w[:, 0].min().round(2), band.min().round(2)
def check():
    import arch_out as A
    p = np.random.default_rng(0).uniform(-3, 6, (9999, 3)); assert np.abs(from_bake(to_bake(p)) - p).max() < 1e-6 and np.abs(big(big(p), True) - p).max() < 1e-6 and np.abs(unplace(place(p)) - p).max() < 1e-12; assert np.allclose(place(V(0, -1, 0)), (1, 0, 0)) and np.allclose(place(V(1, 0, 0)), (0, 1, 0))
    bv, bf, kind = bronze(); assert A.closed(bf) and A.volume(bv, bf) > 0 and (bv >= BOX[0] - 1e-6).all() and (bv <= BOX[1] + 1e-6).all(), (bv.min(0), bv.max(0)); print('bars:', len(bf), 'triangles, closed, box', bv.min(0).round(2), bv.max(0).round(2))
    one = lambda q: np.full((1, 1, 1), q); T = folds(); assert abs(at(T, one(-.44), one(0.)).item() - .17) < .02 and at(T, one(-3.2), one(5.5)).item() == 0, 'fold map: the crest of the second skirt fold, nothing in the empty sky'
    fn = drape(HEM, lambda x, z: 0 * x * z - .6)[2]; g = lambda x, z: fn(one(x), one(-.5), one(z)).item(); assert g(0, -.3) < 0 < g(0, -1.4) and g(.17, -1.25) > 0, 'the fall: inside, under its point, between two teeth'
    assert spare(np.zeros((64, 64), bool))[0][2] == 8 and spare(np.ones((64, 64), bool))[0] == (4, 4, 8); u = np.zeros((1024, 1024), bool); u[:500] = True; u[:, :900] = True; s = spare(u); assert all(not u[y - 10:y + z + 10, x - 10:x + z + 10].any() for x, y, z in s) and s[0][:2] != s[1][:2], s
    L = json.loads((HERE.parents[1] / 'layout.json').read_text())      # every camera: in the open, above the ground, outside the blocks of both copies
    for k, a in shots().items():
        e = np.array([float(x) for x in a[0][6:].split(',')]); assert e[2] > 1.5 and -22 < e[0] < 23 and -74 < e[1] < 73, (k, e); assert not any(b['box'][0] < e[0] < b['box'][1] and b['box'][2] < e[1] < b['box'][3] for b in L['context_blocks']), k
        for c, (loc, rot) in COPIES.items(): r = math.radians(-rot); q = e - loc; q = np.array([q[0] * math.cos(r) - q[1] * math.sin(r), q[0] * math.sin(r) + q[1] * math.cos(r), q[2]]); assert not any((np.array(lo) - .3 < q).all() and (q < np.array(hi) + .3).all() for lo, hi in STANDIN), (k, c)
    print('cameras:', {k: a[0] for k, a in shots().items()})
    if not CLAY.exists(): return print('no clay yet')
    v, q = load(); f = A.tris(q); assert A.closed(f) and A.volume(v, f) > 0, 'clay open or inside out'; assert (v >= BOX[0] - .012).all() and (v <= BOX[1] + .012).all(), (v.min(0), v.max(0)); print('clay:', len(q), 'quads, closed, box', v.min(0).round(2), v.max(0).round(2), 'helmet top', head()[0][:, 2].max().round(2), '; furthest back in the saved frame, everywhere and beside the cornice:', room(np.vstack([v, bv])))
    w, g, _ = whole(True); n = len(g); assert n <= MOST, n; room(w); b = place(w); print('thinned with the bars:', n, 'triangles (limit', MOST, '), saved frame box', b.min(0).round(2), b.max(0).round(2)); print('ok')

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'clay':
        v, q = clay(float(a[1]) / 1000 if len(a) > 1 else .012); e = np.sort(np.stack([q, np.roll(q, -1, 1)], -1).reshape(-1, 2), 1); assert (np.unique(e[:, 0].astype(np.int64) * len(v) + e[:, 1], return_counts=True)[1] == 2).all(), 'open or forked edges'
        np.savez(CLAY, v=v.astype('f4'), q=q.astype('i4')); print('CLAY', len(q), 'quads, closed, box', v.min(0).round(2), v.max(0).round(2), flush=True)
    elif a[0] == 'look': sheet(LOOK / ('clay_thin.png' if 'thin' in a else 'clay.png'), 'thin' in a)
    elif a[0] == 'check': check()
    elif a[0] == 'paint': paint()
    elif a[0] in ('all', 'shots'):      # one job in Blender's queue; the clay must be there
        import patria as me, runpy
        if a[0] == 'all': me.bake()
        me.test(); LOOK.mkdir(parents=True, exist_ok=True)
        for k, args in me.shots().items(): sys.argv = ['blender', '--', '--parts', str(HERE / 'cache/patria_test'), '--out', str(LOOK / f'{k}.png'), *args]; runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__')['lock'].close()      # render.py holds the render lock until closed
    else: sys.exit('clay | look [thin] | check | paint | -- all | -- shots')
