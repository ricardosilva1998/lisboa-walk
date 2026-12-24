# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The arch as meshes, in its own frame (u east, v north, z up from the pavement, origin in the middle of the passage). fine=False is the light far version. Sizes: solve.py and the straightened photos, see NOTES.md."""
import math, types, numpy as np
from geo import *
import relief
TURN = math.radians(1.0); ORIGIN = (26.37, -633.75)          # to the world: x = 26.37 + u cos + v sin, y = -633.75 - u sin + v cos
def world(p): c, s = math.cos(TURN), math.sin(TURN); return np.c_[ORIGIN[0] + p[:, 0] * c + p[:, 1] * s, ORIGIN[1] - p[:, 0] * s + p[:, 1] * c, p[:, 2]]
FOOT, POD, NECK, CAP, COR = -.9, 2.23, 12.16, 13.0, 15.78     # wall foot, top of the pedestals, top of the shafts, underside of the architrave, top of the main cornice
ATT, PED, UP0, UP, PAR = 15.95, 19.02, 27.9, 29.32, 31.38      # start of the attic, cap of the statue pedestals, upper cornice from/to, parapet
R, SPRING = 4.45, 16.8; VS, VN = -7.04, 6.75                  # arch opening; south and north field
END, WV = 16.5, -4.2                                          # joint with parts/comercio, which builds all yellow bays from there on; plane of the wing fronts
THICK, BACK, PIL, SPR = 1.25, -5.66, .28, 5.05                # arcade, agreed with parts/comercio (o in front of the wing): pier, back wall, how far a pilaster stands out, spring of the vaults
PALE, WORN, SOOT, SHADE = (1, 1, 1), (.93, .92, .90), (.62, .60, .57), (.86, .85, .83)

# plans of the eastern half, solid on the left
ENT = [(5.26, -9.05), (8.48, -9.05), (8.48, -6.51), (11.28, -6.51), (11.28, -2), (10.1, -2), (10.1, 7.05), (5.22, 7.05), (5.22, 6.6), (4.49, 6.6), (4.49, 3.42), (5.25, 3.42), (5.25, 2.85), (7, 2.85), (7, -3.05), (5.25, -3.05), (5.25, -3.75), (4.43, -3.75), (4.43, VS), (5.26, VS)]
WALL = [[(7.2, -1.72), (7, -1.72), (7, -3.05), (5.25, -3.05), (5.25, -3.75), (4.43, -3.75), (4.43, VS), (9.0, VS), (9.0, -4.75), (11.2, -4.75), (11.2, -4.2)], [(10.1, 2.4), (10.1, 6.88), (5.22, 6.88), (5.22, 6.6), (4.49, 6.6), (4.49, 3.42), (5.25, 3.42), (5.25, 2.85), (7, 2.85), (7, 1.72), (7.2, 1.72)]]
PODE = [[(7.05, -1.72), (6.8, -1.72), (6.8, -2.86), (5.04, -2.86), (5.04, -3.56), (4.24, -3.56), (4.24, -7.22), (5.04, -7.22), (5.04, -9.16), (8.67, -9.16), (8.67, -7.0), (11.1, -7.0), (11.1, -4.2)], [(10.2, 2.4), (10.2, 7.2), (5.04, 7.2), (5.04, 6.80), (4.29, 6.80), (4.29, 3.23), (5.04, 3.23), (5.04, 2.66), (6.8, 2.66), (6.8, 1.72), (7.05, 1.72)]]          # south pier, north pier
east = [(5.37, -7.04), (5.37, -7.49), (8.46, -7.49), (8.46, -7.04), (8.95, -7.04), (8.95, -5.1), (11.26, -5.1), (11.26, -2), (10.1, -2), (10.1, 6.95), (8.61, 6.95), (8.61, 7.1), (5.47, 7.1), (5.47, VN)]
ATTIC = east + [(-u, v) for u, v in east[::-1]]; FIELDS = (len(east) - 1, 2 * len(east) - 1)        # closed; these two edges hold the arches

def entablature(f):
    if not f: return [(-.3, CAP + .004), (0, CAP), (.06, 13.45), (.14, 13.62), (0, 13.66), (0, 14.72), (.10, 14.8), (.32, 15.02), (.58, 15.06), (.60, 15.36), (.78, 15.66), (.78, COR), (0, ATT)]
    return [(-.3, CAP + .004), (0, CAP), (0, 13.16), (.025, 13.17), (.025, 13.36), (.05, 13.37), *ovolo(.05, 13.42, .11, 13.50), (.14, 13.51), (.14, 13.62), (.02, 13.66), (0, 13.70), (0, 14.70), (.04, 14.71), (.04, 14.76), *ogee(.05, 14.78, .20, 14.93), (.22, 14.94), *ovolo(.22, 14.96, .32, 15.05), (.54, 15.05), (.56, 15.07), (.58, 15.05), (.60, 15.07), (.60, 15.34), (.62, 15.35), (.62, 15.39), *ogee(.63, 15.40, .77, 15.66), (.78, 15.67), (.78, COR), (0, ATT)]
def upper(f):
    if not f: return [(0, UP0), (.08, 28.08), (0, 28.1), (0, 28.45), (.30, 28.75), (.55, 28.8), (.56, 29.02), (.73, 29.25), (.73, UP), (0, 29.45)]
    return [(0, UP0), (.03, 27.91), (.03, 27.96), *ovolo(.03, 27.98, .09, 28.06), (.10, 28.07), (.10, 28.11), (0, 28.14), (0, 28.46), (.03, 28.47), *ogee(.04, 28.50, .20, 28.68), (.22, 28.69), *ovolo(.22, 28.71, .31, 28.79), (.52, 28.79), (.53, 28.81), (.55, 28.79), (.56, 28.81), (.56, 29.02), (.58, 29.03), *ogee(.59, 29.05, .72, 29.23), (.73, 29.24), (.73, UP), (0, 29.45)]
def parapet(f): return [(-.02, 29.4), (.05, 29.42), (.05, 29.72), (.0, 29.78), (0, 31.02), (.03, 31.03), (.05, 31.08), (.10, 31.12), (.10, 31.24), (.06, PAR), (-.03, PAR)] if f else [(.04, 29.4), (.04, 29.75), (0, 29.78), (0, 31.05), (.10, 31.12), (.10, 31.27), (-.03, PAR)]
def podium(f): return [(.07, FOOT), (.07, .46), (0, .52), (0, 1.95), (.03, 1.96), (.03, 1.99), (.09, 2.03), (.09, 2.215), (.075, POD), (-.45, POD)] if f else [(.07, FOOT), (.07, .48), (0, .52), (0, 2.0), (.08, 2.07), (.08, 2.19), (-.45, POD)]
def wallbase(f): return [(.14, POD - .03), (.14, POD), (.14, 2.33), (.15, 2.335), (.165, 2.36), (.165, 2.42), (.15, 2.445), (.105, 2.45), (.105, 2.475), (.075, 2.50), (.07, 2.53), (.09, 2.56), (.10, 2.565), (.115, 2.59), (.115, 2.62), (.10, 2.645), (.04, 2.65), (.04, 2.68), (0, 2.74)] if f else [(.15, POD - .03), (.15, POD), (.15, 2.43), (.10, 2.47), (.10, 2.64), (0, 2.75)]

def panel(m, o, y0, y1, z0, z1, f, d=.05, w=.10, mat='stone', tint=PALE):
    """Sunk panel with a moulded border, laid on a wall at o: the border stands a little proud, the field lies on the wall."""
    a = [(y0, z0), (y1, z0), (y1, z1), (y0, z1)]; w *= 1.5; P = [(0, 0), (d * .7, w * .16), (d * .8, w * .34), (d * .55, w * .5), (d * .4, w * .72), (.004, w)] if f else [(.004, 0), (.012, w * .5), (.004, w)]
    L = [[(o + h, y, z) for y, z in inset(a, s)] for h, s in P]
    for i, (p, q) in enumerate(zip(L, L[1:])): strip(m, p + p[:1], q + q[:1], mat, False, tuple(t * (.80 if not f else .74 if i > 2 else 1) for t in tint))          # soot sits in the inner corner; far away that dark line is all one sees of the frame
    m.add([(o + .004, y, z) for y, z in inset(a, w)], [[0, 1, 2, 3]], mat, tint=tuple(.90 * t for t in tint))
def column(m, u, v, f):
    """Shaft with base; the capital is an object of its own. The near version places one shared mesh (columns)."""
    if f and (u or v): return
    n = 32 if f else 14; r = .55; cube(m, u - .72, u + .72, v - .72, v + .72, POD, POD + .19, 'stone', bottom=False)
    base = [(.72, .19), *[(.66 + .06 * math.cos(t), .285 + .095 * math.sin(t)) for t in np.linspace(-1.2, 1.5, 6)], (.62, .40), (.605, .45), (.62, .50), *[(.60 + .045 * math.cos(t), .555 + .055 * math.sin(t)) for t in np.linspace(-1.2, 1.5, 5)], (.575, .64), (r, .72)] if f else [(.72, .19), (.72, .36), (.62, .42), (.64, .58), (r, .70)]
    top = NECK - POD; body = [(r * (1 - .14 * max(0, t - .25) ** 1.4 / .75 ** 1.4), .72 + (top - .80) * t) for t in np.linspace(0, 1, 9 if f else 4)]; lathe(m, base + body[1:] + ([(.475, top - .07), (.52, top - .05), (.52, top - .01), (.47, top)] if f else [(.50, top)]), (u, v, POD), 'shaft' if f else 'stone', n)
HC = CAP - NECK
def sheet(m, P, t=1., smooth=True, flip=False, mat='stone'):
    """Grid of points P[i, j]; its front looks along (step in i) x (step in j). t: grey per point, soot in the hollows."""
    a, b = P.shape[:2]; t = np.broadcast_to(np.asarray(t, float), (a, b)).ravel(); F = [[i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1] for i in range(a - 1) for j in range(b - 1)]
    return m.add(P.reshape(-1, 3).tolist(), [q[::-1] for q in F] if flip else F, mat, smooth, np.stack([t, t * .985, t * .96], -1).tolist())
def carved_leaf(m, c, d, out, L, w, curl=.05, back=True):
    """Leaf from its foot c along d, lying on a face that looks along out: folded rib, raised halves, edges bent back to the ground, tip lifted a little."""
    c, d, out = (np.asarray(q, float) for q in (c, d, out)); d = d / np.linalg.norm(d); s = np.cross(out, d); u = np.array([0, .30, .68, 1]); e = np.array([.45, 1, .85, .06]) * w; v = np.array([-1, -.45, 0, .45, 1]); h = np.array([-.55, .42, .05, .42, -.55]) * w
    P = c + (u * L)[:, None, None] * d + (e[:, None] * v)[..., None] * s + ((e / w)[:, None] * h + (curl * u ** 2)[:, None])[..., None] * out; sheet(m, P, np.array([.60, 1, .55, 1, .60]))
    if back: sheet(m, P[1:, [0, 4]], .5, flip=True)          # seen from below
def capital_side(f, half):
    """The right half of one face, y > 0, front to +o, made for a pilaster or shaft 1.02 wide (photo 1439): scroll with its arm, eggs, beads, half of the shell and of the garland."""
    m = Mesh(); R, zc, at, eye = .235, .49, .43, .050; turns, n = (2.75, 17) if f else (1.6, 8); tilt = math.radians(14 if half else 27); o0 = .27 if half else .54; k = math.log(R / eye) / (turns - .5) / math.tau; arm = 5 if f else 2
    a = np.r_[np.zeros(arm), np.linspace(0, turns * math.tau, round(turns * n) + 1)]; x = np.r_[np.linspace(-at / math.cos(tilt), 0, arm, endpoint=False), np.zeros(len(a) - arm)]; r = np.maximum(R * np.exp(-k * a), eye); q = np.maximum(R * np.exp(-k * (a + math.tau)), eye * .75); dip = .045 * (x * math.cos(tilt) / at) ** 2; q = np.where(x < 0, r - .05 - (r - q - .05) * (1 + x * math.cos(tilt) / at) ** 2, q)
    prof = np.array([(0, -.035), (0, .010), (.10, .022), (.24, .012), (.32, -.022), (1, -.030)] if f else [(0, .02), (.45, .02), (1, .02)]); grey = np.array([.5, 1, 1, .92, .45, .60] if f else [1, .95, .22]); rr = r[:, None] + (q - r)[:, None] * prof[:, 0]
    def place(x, z, h):                                               # the scroll is turned: its outer edge stands forward, as the slab's corners do
        x, z, h = np.broadcast_arrays(x, z, h); return np.stack([o0 + math.sin(tilt) * np.maximum(x, -.6 * R) + math.cos(tilt) * h, at + math.cos(tilt) * x - math.sin(tilt) * np.where(x < -.6 * R, 0, h), z], -1)
    X = x[:, None] + rr * np.sin(a)[:, None]; Z = zc + rr * np.cos(a)[:, None] - dip[:, None]; rise = lambda q: .055 * (1 - q / R) * (x[:, None] >= 0); sheet(m, place(X, Z, prof[:, 1] * np.clip(rr / R * 1.8, .4, 1) + rise(rr)), grey, flip=True)
    b = np.linspace(0, math.tau, 11 if f else 6)[:-1]; e = place(eye * 1.05 * np.sin(b), zc + eye * 1.05 * np.cos(b), .035 if f else .058); i = len(b)
    if not f: m.add(np.vstack([e, place(0, zc, .105)[None]]).tolist(), [[j, i, (j + 1) % i] for j in range(i)], 'stone', True)
    else: m.add(np.vstack([e, place(eye * .6 * np.sin(b), zc + eye * .6 * np.cos(b), .080), place(0, zc, .092)[None]]).tolist(), [[j, i + j, i + (j + 1) % i, (j + 1) % i] for j in range(i)] + [[i + j, 2 * i, i + (j + 1) % i] for j in range(i)], 'stone', True, (.78, .77, .75))
    j = slice(0, arm + n + 1); deep = np.array([(.012, 1), (-.07, .90), (-.10, .955), (-.34, .95)] if f else [(.02, 1), (-.34, .93)]); X = x[j, None] + (r * np.sin(a))[j, None] * deep[:, 1]; Z = zc + (r * np.cos(a) - dip)[j, None] * deep[:, 1]; cut = 1 if half else np.clip((o0 - at - (math.cos(tilt) - math.sin(tilt)) * X) / (math.cos(tilt) + math.sin(tilt)), .004, .34) / .34          # on a shaft it ends where it meets the scroll of the next side, or it hides that one's spiral
    sheet(m, place(X, Z, np.where(deep[:, 0] < 0, deep[:, 0] * cut, deep[:, 0] + rise(r[:, None])[j])), np.array([1, .6, .95, .6] if f else [.9, .5]))          # its flank, hollowed like a roll of leather
    I = x[:arm + 1, None] + (q * np.sin(a))[:arm + 1, None] * (1, 1); sheet(m, place(I, (zc + q * np.cos(a) - dip)[:arm + 1, None] * (1, 1), rise(q[:, None])[:arm + 1] * (1, 0) + ((-.03, -.24) if f else (.02, -.24))), .5, flip=True)          # underside of the arm
    base = .17 if half else .47; band = lambda y: base + .02 if half else math.sqrt(max((base + .03) ** 2 - y * y, .01))
    top = .36 if half else .53; p = np.linspace(0, math.pi / 2, 7 if f else 3); go = lambda y: (.20 + .10 * (y / .33) ** 2) if half else (.50 - .02 * (y / .33) ** 2); K = np.array([(go(.33 * math.cos(t)), .33 * math.cos(t), .325 - .235 * math.sin(t)) for t in p]); T = np.gradient(K, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; T[-1] = (0, -1, 0); out = np.array([.993, 0, -.12]); S = np.cross(out, T)
    if not f:
        y = np.array([0, .05, .105, .16, .22, .30]); P = np.stack([np.stack([np.array([band(q) + d for q in y]), y, np.full(6, z)], -1) for d, z in ((-.06, .50), (.05, .66))], 1); sheet(m, P, np.where(np.arange(6) % 2, .45, 1)[:, None] * (.6, 1))          # eggs
        sheet(m, np.array([[(top, 0, .64)] * 3, [(top + .07, .16 * math.sin(t), .64 + .17 * math.cos(t)) for t in p]]), np.array([[.5] * 3, [1, .7, 1]]), flip=True)          # shell
        w = np.array([.05, .085, .06, .095, .07])[:, None, None]; t = np.linspace(0, math.pi / 2, 5); L = np.array([[np.interp(q, p, K[:, k]) for k in range(3)] for q in t]); S = np.array([[np.interp(q, p, S[:, k]) for k in range(3)] for q in t]); sheet(m, np.stack([L - w[:, 0] * S - .04 * out, L + .06 * out, L + w[:, 0] * S - .04 * out], 1), np.array([.5, 1, .5]) * np.array([1, .6, 1, .6, 1])[:, None]); return m          # garland, its edge jagged by the leaves
    for y, w in ((0, .5), (.105, 1), (.21, 1)):                       # eggs; the one in the middle is shared by both halves
        t = np.linspace(0 if w < 1 else -1, 1, 3 if w < 1 else 5) * math.pi / 2; g = np.linspace(-1, .85, 4) * math.pi / 2
        sheet(m, np.array([[(band(y) - .01 + .062 * math.cos(p) * math.cos(s), y + .043 * math.sin(s) * math.cos(p), .598 + .062 * math.sin(p)) for p in g] for s in t]), np.linspace(.55, 1, 4))
    for y in np.arange(.022, .25, .045): t = np.linspace(-1, 1, 4) * math.pi / 2; sheet(m, np.array([[(band(y) - .012 + .026 * math.cos(p) * math.cos(s), y + .017 * math.sin(s) * math.cos(p), .515 + .015 * math.sin(p)) for p in (-1.4, 0, 1.4)] for s in t]))
    for s, l in ((.95, .10), (1.75, .11), (2.7, .10), (3.5, .085)): c = place(R * .74 * math.sin(s), zc + R * .74 * math.cos(s), -.012); carved_leaf(m, c, place(R * .70 * math.sin(s + .5), zc + R * .70 * math.cos(s + .5), -.012) - c, (math.cos(tilt), -math.sin(tilt), 0), l, .026, .012, False)          # the tendril in the outer winding
    c = place(-.30, .655, 0); [carved_leaf(m, c, (.02, -.6, z), (1, 0, .25), .11, .024, .03) for z in (.25, -.2, -.65)]          # tuft at the end of the arm
    c = np.linspace(0, math.pi / 2, 8); l = np.linspace(.02, 1, 4); fold = np.where(np.arange(8) % 2, 1, 0.); P = np.stack([top + .075 * l[:, None] ** 1.5 * np.ones(8) + .020 * l[:, None] * (fold - .5), l[:, None] * (.165 + .012 * fold) * np.sin(c), .645 + l[:, None] * (.165 + .012 * fold) * np.cos(c)], -1); sheet(m, P, .55 + .45 * fold, flip=True); sheet(m, np.stack([P[-1], P[-1] * (0, 1, 1) + (top - .10, 0, 0)]), .7); sheet(m, np.stack([P[:, -1], P[:, -1] * (0, 1, 1) + (top - .10, 0, 0)]), .5)          # half of the shell on the slab, and its rim
    wide = np.linspace(.045, .070, 7); w = np.linspace(-.35, .35, 5) * math.tau; sheet(m, K[:, None] - .035 * out + wide[:, None, None] * (np.cos(w)[:, None] * out * .8 + np.sin(w)[:, None] * S[:, None]), .45)
    for i in range(6):                                                # leaves that overlap like scales down to the middle, all lying close: free ones hang like icicles for who stands below
        for g in (1, -1, 0): carved_leaf(m, K[i] + S[i] * g * wide[i] * .55 + out * (.010 if g else .026), T[min(i + 1, 6)] + S[i] * g * (.75 if i % 2 else .5), out + S[i] * g * .30, .13 + .015 * (i % 3), .056 if g else .046, .040)
    for i in (3, 6): ball(m, tuple(K[i] + out * .040), (.032, .042, .042), 'stone', 8, 5, (.72, .71, .69))
    c = place(R * .36, zc - R * .42, -.13 if half else -.05); [carved_leaf(m, c, (.10 * g, .02, -1), (.8, .6, .1), .17 - .02 * abs(g), .036, .02) for g in (-2, 0, 2)]; return m          # the leaves that hang on the flank
def capital(f, w=1.02, half=False):
    """Scamozzi's Ionic capital on a shaft whose top is at z 0, front to +o; w: width of the shaft. half: for pilasters, one face on a block that stands out of the wall; else four faces that meet at the corners. Built from single clean pieces: a height picture (until 23 December) could hold neither the spiral nor free leaves."""
    m = Mesh(); g = w / 1.02; F, B = (paste(paste(Mesh(), s, lambda p: p), s, lambda p: p * (1, -1, 1), True) for s in (capital_side(f, half), capital_side(False, half))); y = lambda p: p[:, 1] * (g if g < 1 else 1)          # scrolls keep their size on the wide pilasters (photo 1402)
    e, a = (.42, .70) if half else (.72, .67); t = np.linspace(-1, 1, 7 if f else 3); hollow = .10 * (1 - t ** 2); slab = [(-.10, .715), (-.095, .735), (-.05, .755), (-.045, .762), (-.045, .772), (-.012, .785), (0, .800), (0, .825), (-.02, HC)] if f else [(-.10, .71), (0, .785), (0, HC)]
    side = lambda d: [(e + d - h, (a + d * .5) * q) for h, q in zip(hollow, t)]; tint = [(q, q * .985, q * .96) for q in (np.interp(np.arange(len(slab)), [0, 2, 5] if f else [0, 1, 2], [.55, .75, 1]))]
    if half:
        s = min(g, 1); box(m, -.06, .13, -.51 * g, .51 * g, .045, .54, 'stone'); L = [[(-.06, -(a + d * .5) * s, z)] + [(o, b * s, z) for o, b in side(d)] + [(-.06, (a + d * .5) * s, z)] for d, z in slab]
        if f: run(m, [(-.06, .53), (.15, .53), (.17, .545), (.17, .655), (.19, .67), (.19, .72)], -.46 * g if g < 1 else -.50, .46 * g if g < 1 else .50, 'stone', SHADE)
        run(m, [(-.06, -.03), (.135, -.03), (.165, -.005), (.165, .02), (.135, .045), (-.06, .046)] if f else [(-.06, -.03), (.165, -.005), (-.06, .046)], -.545 * g, .545 * g, 'stone')
        m.join(paste(Mesh(), F, lambda p: np.c_[p[:, 0], y(p), p[:, 2]]))
    else:
        L = [[(c * o - s_ * b, s_ * o + c * b, z) for c, s_ in ((1, 0), (0, 1), (-1, 0), (0, -1)) for o, b in side(d)] for d, z in slab]; L = [l + l[:1] for l in L]
        lathe(m, [(.475, 0), (.475, .52), (.49, .545), (.50, .66), (.52, .72)] if f else [(.475, 0), (.52, .70)], (0, 0, 0), 'stone', 24 if f else 8, SHADE)
        for c, s_, k in ((1, 0, F), (0, 1, F), (0, -1, F)) + ((-1, 0, B),) * f: m.join(paste(Mesh(), k, lambda p: np.c_[c * p[:, 0] - s_ * p[:, 1], s_ * p[:, 0] + c * p[:, 1], p[:, 2]]))          # the back looks at the wall: the far shape near, nothing far
        m = paste(Mesh(), m, lambda p: p * (g, g, 1)); L = [[(o * g, b * g, z) for o, b, z in l] for l in L]
    for p, q, c, d in zip(L, L[1:], tint, tint[1:]): strip(m, p, q, 'stone', False, [c] * len(p) + [d] * len(q))
    k = len(L[0]); m.add(L[0] + [(-.06 if half else 0, 0, L[0][0][2])], [[i + 1, i, k] for i in range(k - 1)], 'stone', tint=SOOT); return m
def pilaster(m, y, w, z0, z1, d, f, ledge=.30):
    """Tall slabs, four or five in the whole height, each a little different (photo 1439), edges knocked off in the lower 10 m (photos 22, 438). The base moulding of the wall runs round its foot, as far as the plinth is wide (ledge)."""
    out = max(.03, min(.16, ledge - d)) / .16; low = z0 < 3; foot = [(e * out, z) for e, z in wallbase(f)[1:]]
    if low and f: sweep(m, [(-.02, y - w / 2), (d, y - w / 2), (d, y + w / 2), (-.02, y + w / 2)], foot, 'stone', False)
    if low: z0 = 2.70 if f else 2.45
    if not f: box(m, 0, d, y - w / 2, y + w / 2, z0, z1, 'wall'); return
    r = random.Random(int(abs(y) * 100 + w * 1000)); n = max(1, round((z1 - z0) / 2.2)); e = [z0 + (z1 - z0) * (i + (r.uniform(-.18, .18) if 0 < i < n else 0)) / n for i in range(n + 1)]
    for a, b in zip(e, e[1:]):
        t = r.uniform(.83, 1.0); hue = r.uniform(-.014, .030); tint = (t, t * (.99 - hue), t * (.975 - 1.6 * hue))
        if a > 10: box(m, 0, d, y - w / 2, y + w / 2, a, b, 'slab', .007, tint=tint); continue
        E = []; L = []
        for _ in (0, 1):                                                 # each edge a straight line, its chips short and sharp, most of them at the joints: one bend every 24 cm looked molten
            q = [(a, .009)]; z = a + .03
            while z < b - .16:
                near = min(z - a, b - z) < .30; l = r.uniform(.03, .11)
                if r.random() < (.55 if near else .16) * min(1, (12 - z) / 6): q += [(z, .009), (z + l * r.uniform(.25, .75), r.uniform(.018, .045)), (z + l, .009)]
                z += l + r.uniform(.08, .22)
            E.append(q + [(b, .009)])
        zs = sorted({round(z, 4) for q in E for z, _ in q} | {round(a, 4), round(b, 4)})
        for i, z in enumerate(zs):
            c = [min(float(np.interp(z, *zip(*q))), d * .7) for q in E]; h = .005 if i in (0, len(zs) - 1) else 0
            L.append([(0, y - w / 2 + h, z), (d - c[0] - h, y - w / 2 + h, z), (d - h, y - w / 2 + c[0] * 1.2 + h, z), (d - h, y + w / 2 - c[1] * 1.2 - h, z), (d - c[1] - h, y + w / 2 - h, z), (0, y + w / 2 - h, z)])
        for p, q in zip(L, L[1:]): strip(m, p, q, 'slab', False, tint)

def folded(N):
    """Grid of a cross vault, seen from below: triangles whose long side runs with the groins, or the fold comes out as a saw."""
    F = []
    for i in range(N - 1):
        for j in range(N - 1): a, b, c, d = i * N + j, i * N + j + 1, (i + 1) * N + j + 1, (i + 1) * N + j; F += [[a, b, c], [a, c, d]] if (2 * i + 1 - N + 1) * (2 * j + 1 - N + 1) > 0 else [[a, b, d], [b, c, d]]
    return F
def vault(m, f):
    """Two arches with sunk squares, the cross vault between them and the two side niches."""
    n = 40 if f else 14; zs = SPRING; H = 21.5; a, b = 5.25, 3.6; t = np.linspace(math.pi, 0, n + 1)
    for v0, v1 in ((VS, -3.75), (3.42, VN)):
        L = lambda v, r=R: [(-r, v, ATT)] + [(r * math.cos(q), v, zs + r * math.sin(q)) for q in t] + [(r, v, ATT)]; strip(m, L(v1), L(v0), 'vault', True) if not f else soffit(m, R, 0, v0, v1, [(.28, .92), (abs(v1 - v0) - 1.20, .92)], 13, lambda x, d, t: (x * 0 + d * np.cos(t), x, zs + d * np.sin(t)), ATT)
        for v in (v0, v1):                                               # the wall over the cornice beside the higher crossing
            if abs(v) < 5: g = 1 if v < 0 else -1; q = [(R * math.cos(x), zs + R * math.sin(x)) for x in t]; P = [(-R, v, ATT)] + [(x, v, z) for x, z in q] + [(R, v, ATT)]; Q = [(-5.4, v, ATT)] + [(x * 5.4 / R, v, z + .55) for x, z in q] + [(5.4, v, ATT)]; strip(m, *((P, Q) if g < 0 else (Q, P)), 'vault', False)
    k = 24 if f else 8; w = -np.cos(np.linspace(0, math.pi, 2 * k + 1)); U, V = a * w, (b + .15) * w; X, Y = np.meshgrid(U, V, indexing='ij'); p, q = np.abs(X) / a, np.abs(Y) / (b + .15)
    ns = np.sqrt(np.maximum(1 - np.minimum(p, .999) ** 2, 0)) * (H - zs); s = np.maximum(p, 1e-3); C = (H - zs) - ((H - zs) - 3.95) * s ** 2 * np.clip(1 - q / s, 0, 1); ew = np.sqrt(np.maximum(1 - np.minimum(q, .999) ** 2, 0)) * C
    Z = zs + np.where(q > p, ns, ew); N = 2 * k + 1; m.add(np.c_[X.ravel(), Y.ravel(), Z.ravel()].tolist(), folded(N), 'vault', True)
    for g in (-1, 1):                                                     # niches: ribbed arch, then the flat field with a rose
        c, r = -.1, 3.0; T_ = np.linspace(0, math.pi, n + 1); L = lambda u, r_: [(g * u, c - g * r_, ATT)] + [(g * u, c - g * r_ * math.cos(q), zs + r_ * math.sin(q)) for q in T_] + [(g * u, c + g * r_, ATT)]
        strip(m, L(5.2, r), L(6.2, r), 'vault', True) if not f else soffit(m, r, 0, 5.2, 6.2, [(.12, .76)], 9, lambda x, d, t, g=g: (g * x, c - g * d * np.cos(t), zs + d * np.sin(t)), ATT); strip(m, L(6.2, r + .25), L(7.0, r + .25), 'vault', True); strip(m, L(6.2, r), L(6.2, r + .25), 'vault'); strip(m, L(5.2, r + 1.0), L(5.2, r), 'vault')
        m.add(L(7.0, r + .25), [list(range(n + 3))], 'vault')
    if f: m.add([(g * 7.4, v, z) for g in (-1, 1) for v in (-7., 6.7) for z in (ATT - .1, 22.4)], [[0, 1, 3, 2], [4, 6, 7, 5], [1, 5, 7, 3]], 'wall')          # a dark lining behind it: hairline gaps between the stones showed the sky
    if f: vault_lines(m, a, b, zs, H, Z, U, V); rosette(m, 1.48, .40, lambda x, y, h: (x, y, H - .02 - h), 8, 36, 200); 
    if f:
        for g in (-1, 1):
            rosette(m, .84, .20, lambda x, y, h, g=g: (g * (6.98 - h), c - g * x, zs + 1.62 + y), 8, 22, 144); t = np.linspace(0, math.tau, 49); L = [[(g * (7.01 - h), c - g * q * math.cos(a), zs + 1.62 + q * math.sin(a)) for a in t] for q, h in ((.83, .0), (.87, .07), (.93, .09), (.96, .045), (1.05, .045), (1.09, .10), (1.16, .08), (1.19, .0))]          # in a moulded ring (photo 22)
            for p, q in zip(L, L[1:]): strip(m, q, p, 'stone', True)
            for h in (-1, 1): e = [(1.50, 1.05), (1.50, .1), (1.42, -.5), (2.45, -.5), (2.30, .28), (1.95, .80), (1.50, 1.05)]; tube(m, [(g * 6.98, c + h * a, zs + 1.62 + b) for a, b in e], .035, 'stone', 6, up=(1, 0, 0))
        return m
    rose = [(1.28, 0), (1.28, .12), (1.12, .20), (1.0, .12), (.86, .10), (.6, .22), (.35, .30), (.12, .42), (.0, .44)]; lathe(m, [(r, -h) for r, h in rose[::-1]], (0, 0, H - .02), 'vault', 32 if f else 14, SHADE)
    return m
def soffit(m, r, _, x0, x1, rows, n, at, foot):
    """Underside of an arch: x across it from x0 to x1, angle along it. rows = [(start, width)...] of sunk squares with a flower, n squares each, the one in the middle a plain block."""
    P = lambda x, d, t: np.stack(np.broadcast_arrays(*at(np.asarray(x, float), np.asarray(d, float), np.asarray(t, float))), -1).reshape(-1, 3); k = Mesh(); side = {}; block = {}; W = x1 - x0; tt = np.linspace(0, math.pi, 4 * n + 1)
    def band(a, b, d0, d1, ts, mat='stone'): N = len(ts); k.add(np.vstack([P(np.full(N, a), np.full(N, d0), ts), P(np.full(N, b), np.full(N, d1), ts)]).tolist(), [[i, i + 1, N + i + 1, N + i] for i in range(N - 1)], mat, True)
    e = 0.
    for s, w in rows:
        band(x0 + e, x0 + s, r, r, tt); n0 = len(k.f); band(x0 + s, x0 + s, r, r + .05, tt); n1 = len(k.f); band(x0 + s + w, x0 + s + w, r + .05, r, tt); side.update({j: 1 if j < n1 else -1 for j in range(n0, len(k.f))}); dt = math.pi / n; q = .085; g = q * w / (r * dt) / w * 1.0
        for i in range(n):
            t0 = i * dt; c = (x0 + s + w / 2, t0 + dt / 2)
            if i == n // 2:                                              # keystone piece: a console leaf hanging a little lower
                L = [(-1, .05), (-1, -.10), (1, -.10), (1, .05)]; A = [P(c[0] + w / 2 * .98, r + d, c[1] + a * dt * .36)[0] for a, d in L]; B = [P(c[0] - w / 2 * .98, r + d, c[1] + a * dt * .36)[0] for a, d in L]; n_ = len(k.f); strip(k, [tuple(p) for p in A], [tuple(p) for p in B], 'stone'); block.update({j: np.mean(A + B, 0) for j in range(n_, len(k.f))}); side.update({len(k.f): 1, len(k.f) + 1: -1}); k.add([tuple(p) for p in A], [[0, 1, 2, 3]], 'stone'); k.add([tuple(p) for p in B], [[3, 2, 1, 0]], 'stone')
                if s == rows[0][0]:                                         # the raised band that runs across all rows (photos 489, 1439)
                    L = [(-1, .02), (-1, -.055), (1, -.055), (1, .02)]; A = [P(x1 - .04, r + d, c[1] + a * dt * .27)[0] for a, d in L]; B = [P(x0 + .04, r + d, c[1] + a * dt * .27)[0] for a, d in L]; n_ = len(k.f); strip(k, [tuple(p) for p in A], [tuple(p) for p in B], 'stone'); block.update({j: np.mean(A + B, 0) for j in range(n_, len(k.f))}); side.update({len(k.f): 1, len(k.f) + 1: -1}); k.add([tuple(p) for p in A], [[0, 1, 2, 3]], 'stone'); k.add([tuple(p) for p in B], [[3, 2, 1, 0]], 'stone')
                rosette(k, 1, .12, lambda x, y, d, c=c: P(c[0] + x * w * .44, r - .095 - d, c[1] + y * dt * .33).T, 8, 5, 48)
            rings = [(1, .05), (1 - 2 * q, .05), (1 - 2 * q - .015, .03), (1 - 2 * q - .055, .03), (1 - 2 * q - .065, .07), (1 - 2 * q - .085, .17), (.02, .17)] if i != n // 2 else [(1, .05), (.02, .05)]
            C = [P([c[0] + a * w / 2 * f_ for a in (-1, 1, 1, -1)], [r + d] * 4, [c[1] + b * dt / 2 * f_ for b in (-1, -1, 1, 1)]) for f_, d in rings]
            for A, B in zip(C, C[1:]): n_ = len(k.v); strip(k, [tuple(p) for p in B] + [tuple(B[0])], [tuple(p) for p in A] + [tuple(A[0])], 'stone'); k.t[n_:] = [(.74, .68, .58)] * (len(k.v) - n_) if i != n // 2 and B is C[-1] else k.t[n_:]      # old dust in the ground behind the flower
            if i != n // 2: h = min(w, r * dt) * .385; wide = w * .385 / h; rosette(k, h, .15, lambda x, y, d, c=c: P(c[0] + x * wide, r + .17 - d, c[1] + y / r).T, (4, 12, 5, 8)[(i + int(10 * s)) % 4], 6, 48)
        e = s + w
    band(x0 + e, x1, r, r, tt)
    for t, sg in ((0., 1), (math.pi, -1)): A, B = P(x0, r, t)[0], P(x1, r, t)[0]; k.add([(A[0], A[1], foot), (B[0], B[1], foot), tuple(B), tuple(A)], [[0, 1, 2, 3]], 'stone')
    # every face must look to the middle of the opening
    v = np.array(k.v); mid = P((x0 + x1) / 2, 0, 0)[0]; ax = P(x1, 0, 0)[0] - P(x0, 0, 0)[0]; ax /= np.linalg.norm(ax)
    for i, f_ in enumerate(k.f):
        p = v[f_]; nn = sum(np.cross(p[j] - p[0], p[j + 1] - p[0]) for j in range(1, len(p) - 1)); to = mid - p.mean(0); to -= ax * (to @ ax); to = p.mean(0) - block[i] if i in block else to
        if (side[i] * (nn @ ax) if i in side else nn @ to) < 0: k.f[i] = f_[::-1]
    return m.join(k)
def rosette(m, r, h, at, petals=8, nr=26, na=128):
    """Round flower as a height picture on a disc: at(x, y, height) puts it on its ground."""
    big = nr > 8; q = np.linspace(0, 1, nr + 1)[1:]; w = np.arange(na) * math.tau / na; Q, A = np.meshgrid(q, w, indexing='ij')
    def leaves(n, r0, r1, ph, lobes, tip):
        """n leaves round the middle: lobed edge, sunk rib, the tip curls up."""
        x = (Q - r0) / (r1 - r0); d = np.abs((A * n / math.tau + ph) % 1 - .5) * 2; wide = np.sin(np.pi * np.clip(x, 0, 1) ** .62) ** .7 * (.82 + (.26 * np.cos(x * math.tau * lobes) if lobes else 0)); e = d / np.maximum(wide, 1e-3)
        return np.where((x > 0) & (x < 1) & (e < 1), np.sqrt(np.maximum(1 - e ** 3, 0)) * (.55 + tip * x ** 2) * (1 - .30 * np.exp(-(d / .10) ** 2)), 0)
    if big:                                                              # photos 30, 489: rings of eight, eight and sixteen acanthus leaves, a plain ring, a wreath of oak leaves and acorns, a plain rim
        def acanthus(n, r0, r1, ph, h0, h1, lobes):
            """Ring of n leaves with notched edges and a raised rib; the tips curl up and stand over the next ring."""
            x = (Q - r0) / (r1 - r0); d = np.abs((A * n / math.tau + ph) % 1 - .5) * 2; wide = np.sin(np.pi * np.clip(x, 0, 1) ** .75 * .80 + .45) ** .5; e = d / np.maximum(wide, 1e-3); notch = np.abs(np.sin(np.pi * lobes * (x - .20 * e))); q = np.clip((e - .45) / .4, 0, 1) * (1 - notch) ** 1.5
            return np.where((x > 0) & (x < 1) & (e < 1), (h0 + (h1 - h0) * np.clip(x, 0, 1) ** 1.6) * np.sqrt(np.maximum(1 - .75 * e ** 2, 0)) * (1 - .8 * q) + .07 * np.exp(-(e / .12) ** 2), 0)
        leaf = np.maximum(acanthus(8, .07, .27, 0, .62, .98, 3), acanthus(8, .16, .45, .5, .34, .78, 4)); fan = acanthus(16, .34, .645, 0, .20, .58, 4); fan = np.where(leaf > 0, 0, fan)
        rnd = random.Random(7); wreath = np.where((Q > .735) & (Q < .93), .12, 0)
        for _ in range(280):                                             # leaves and acorns lying across each other
            a0, q0, t, l, b, h_ = rnd.uniform(0, math.tau), rnd.uniform(.765, .90), rnd.uniform(-.9, .9), rnd.uniform(.045, .085), rnd.uniform(.018, .032), rnd.uniform(.5, 1.); X_ = ((A - a0 + math.pi) % math.tau - math.pi) * q0; Y_ = Q - q0; p_, q_ = X_ * math.cos(t) + Y_ * math.sin(t), -X_ * math.sin(t) + Y_ * math.cos(t); R_ = (p_ / l) ** 2 + (q_ / (b * (1 + .3 * np.cos(p_ / l * 9)))) ** 2
            wreath = np.maximum(wreath, np.where(R_ < 1, h_ * np.sqrt(np.maximum(1 - R_, 0)) ** .6 * (1 - .25 * np.exp(-(q_ / .005) ** 2)), 0))
        H = np.maximum.reduce([.05 * (Q < .985), .16 * (Q < .645), leaf, fan, .50 * ((Q > .645) & (Q < .72)), wreath, .34 * (Q > .94), 1.0 * np.sqrt(np.clip(1 - (Q / .10) ** 2, 0, 1)) * (1 - .15 * np.abs(np.sin(A * 6)))])
    else:                                                             # four kinds (photo 30); Q reaches 1.32 in the corners, where a leaf fills the square
        Q = Q * np.minimum(1 / np.maximum(np.abs(np.cos(A)), np.abs(np.sin(A))), 1.32); knob = np.sqrt(np.clip(1 - (Q / .24) ** 2, 0, 1)); corner = np.where(Q > .80, .50 * np.clip(1 - np.abs((A * 4 / math.tau + .5) % 1 - .5) * 2 * 2.6, 0, 1) ** .5, 0)
        if petals == 4: H = np.maximum.reduce([.62 * leaves(4, .22, 1.30, 0, 0, .5), .85 * leaves(4, .1, .95, .5, 0, .3), knob])
        elif petals == 5: H = np.maximum.reduce([.80 * leaves(5, .12, .98, 0, 0, .6), .45 * leaves(5, .3, 1.06, .5, 0, .2), corner, knob])
        elif petals == 8: H = np.maximum.reduce([.60 * leaves(8, .42, 1.0, 0, 0, .5), .80 * leaves(8, .12, .60, .5, 0, .6), corner, knob])
        else: H = np.maximum.reduce([.66 * leaves(12, .34, .98, 0, 0, .5), .62 * (np.abs(Q - .40) < .10), corner, .95 * knob])
    H[-1] = 0
    X, Y, D = (np.r_[0, (Q * np.cos(A) * r).ravel()], np.r_[0, (Q * np.sin(A) * r).ravel()], np.r_[h * .85, (H * h).ravel()]); V = np.stack(np.broadcast_arrays(*at(X, Y, D)), 1); F = [[0, 1 + j, 1 + (j + 1) % na] for j in range(na)] + [[1 + i * na + j, 1 + (i + 1) * na + j, 1 + (i + 1) * na + (j + 1) % na, 1 + i * na + (j + 1) % na] for i in range(nr - 1) for j in range(na)]
    P0, P1, P2 = V[0], V[1], V[1 + na // 4]; T_ = np.stack(np.broadcast_arrays(*at(np.zeros(2), np.zeros(2), np.array([0., 1.]))), 1); out = T_[1] - T_[0]
    if np.cross(P1 - P0, P2 - P0) @ out < 0: F = [f[::-1] for f in F]
    k = (.46 if big else .50) + (.54 if big else .50) * np.clip(np.r_[1, H.ravel()] * 1.7, 0, 1); return m.add(V.tolist(), F, 'stone', True, np.c_[k, k * .965, k * .90].tolist())
def vault_lines(m, a, b, zs, H, Z, U, V):
    """Raised borders of the four fields of the cross vault."""
    def z(u, v): i, j = np.clip(np.interp(u, U, np.arange(len(U))), 0, len(U) - 1.001), np.clip(np.interp(v, V, np.arange(len(V))), 0, len(V) - 1.001); p, q = i.astype(int), j.astype(int); s, t = i - p, j - q; return Z[p, q] * (1 - s) * (1 - t) + Z[p + 1, q] * s * (1 - t) + Z[p, q + 1] * (1 - s) * t + Z[p + 1, q + 1] * s * t
    def line(P, r): Q = np.concatenate([np.linspace(p, q, max(2, int(np.hypot(*(np.array(q) - p)) / .22)), endpoint=False) for p, q in zip(P, P[1:])] + [np.array(P[-1:], float)]); tube(m, np.c_[Q, z(Q[:, 0], Q[:, 1]) - .01].tolist(), r, 'stone', 6, up=(0, 0, 1))
    for g in (-1, 1):
        w = np.linspace(-.52, .52, 7); c = [(2.0 * math.sin(t), g * 2.0 * math.cos(t)) for t in w]; line([(-3.75, g * 3.2), (3.75, g * 3.2), *c[::-1], (-3.75, g * 3.2)], .045)
        c = [(g * 2.05 * math.cos(t), 2.05 * math.sin(t)) for t in np.linspace(-.40, .40, 7)]; line([(g * 4.85, -2.75), (g * 4.85, 2.75), *c[::-1], (g * 4.85, -2.75)], .045)
def fronts(m, f, step=None):
    """Both arch rings, the ornament fields and the keystones. step: grid of the ornament in metres."""
    n = 48 if f else 18
    prof = [(0, -.12), (0, .03), (.24, .03), (.25, .07), (.50, .07), (.51, .11), (.68, .11), (.72, .17), (.82, .20), (.88, .20), (.90, .14), (.90, -.12)] if f else [(0, -.1), (0, .05), (.5, .09), (.7, .12), (.85, .20), (.90, .18), (.90, -.1)]
    for face, v, w0 in (('S', VS, 5.37), ('N', VN, 5.47)):
        A = Mesh(); line = lambda r: [(-R - r, ATT - .1), *arc_pts(0, SPRING, R + r, n), (R + r, ATT - .1)]; ring(A, line, prof, tint=PALE, smooth=False)
        g_ = step or (.05 if f else .32); H, us, zs = relief.picture(face == 'N'); ks = np.arange(0, len(us), max(1, round(g_ / .01))); kz = np.arange(0, len(zs), max(1, round(g_ / .01)))
        X = np.r_[-w0, us[ks][1:-1], w0]; Z = np.r_[ATT, zs[kz][1:-1], UP0 + .02]; sg = 1 if face == 'S' else -1; D = np.zeros((len(X), len(Z))); w = max(1, round(g_ / .02)); blur = H; Gx, Gz = np.meshgrid(X, Z, indexing='ij')
        if g_ <= .1: blur, dx, dz = relief.carve(H, .01)
        else: c = np.cumsum(np.cumsum(np.pad(H, ((w + 1, w), (w + 1, w))), 0), 1); q = 2 * w + 1; blur = (c[q:, q:] - c[:-q, q:] - c[q:, :-q] + c[:-q, :-q]) / q ** 2 * 1.25
        zi = np.clip(((Z[1:-1] - relief.Z0) / .01).astype(int), 0, H.shape[0] - 1); D[1:-1, 1:-1] = blur[np.ix_(zi, ks[1:-1])].T * (Z[1:-1] < 29)
        if f:
            c = np.ix_(zi, ks[1:-1]); Gx[1:-1, 1:-1] += dx[c].T; Gz[1:-1, 1:-1] += dz[c].T
        keep = lambda i, j: math.hypot(max(abs(X[i:i + 2]).min(), 0), max(Z[j + 1] - SPRING, 0)) > R + .3 or (abs(X[i:i + 2]).max() > R + .5 and Z[j + 1] < SPRING)
        N = len(Z); up = D.max() + 1e-6; A.add([(D[i, j], Gx[i, j], Gz[i, j]) for i in range(len(X)) for j in range(N)], [[i * N + j, (i + 1) * N + j, (i + 1) * N + j + 1, i * N + j + 1] for i in range(len(X) - 1) for j in range(N - 1) if keep(i, j)], 'ornament', f, [tuple(np.array(PALE) * (.90 + .10 * min(1, D[i, j] / (.12 if f else .2)))) for i in range(len(X)) for j in range(N)])
        keystone(A, f); put(m, A, (0, v, 0), face)
    return m
def keystone(A, f):
    """Console with an acanthus leaf, scroll above and below (photos 434, 407), as a height picture laid over a curved block."""
    n, k = (24, 60) if f else (2, 5); t = np.linspace(0, 1, k + 1); q = np.linspace(-1, 1, n + 1); z = 22.80 - 1.62 * t; w = .47 - .15 * t; o = .40 + .15 * np.cos(t * math.pi) + .06 * np.sin(t * math.tau); D = np.zeros((k + 1, n + 1))
    if f: H, us, zs = relief.console(); D = H[np.ix_(np.clip(((1 - t) * (len(zs) - 1)).round().astype(int), 0, len(zs) - 1), np.clip(((q + 1) / 2 * (len(us) - 1)).round().astype(int), 0, len(us) - 1))]
    P = [(o[i] + D[i, j], w[i] * q[j], z[i]) for i in range(k + 1) for j in range(n + 1)]; N = n + 1; c = [tuple([.70 + .30 * min(1, D[i, j] / .10)] * 3) if f else PALE for i in range(k + 1) for j in range(N)]
    A.add(P, [[(i + 1) * N + j, (i + 1) * N + j + 1, i * N + j + 1, i * N + j] for i in range(k) for j in range(n)], 'stone', True, c)
    for g in (-1, 1): strip(A, *((lambda p, r: (r, p) if g < 0 else (p, r))([(a, g * b, c) for a, b, c in zip(o, w, z)], [(-.1, g * b, c) for b, c in zip(w, z)])), 'stone')
    box(A, -.1, .66, -.56, .56, 22.80, 22.92, 'stone', .03 if f else 0, back=True); A.add([(o[-1], -w[-1], z[-1]), (o[-1], w[-1], z[-1]), (-.1, w[-1], z[-1]), (-.1, -w[-1], z[-1])], [[3, 2, 1, 0]], 'stone')

# ---- the wings ----
def pane(m, y, z0, z1, w, f, o=-.22, rise=0.):
    """Window: dark glass behind a white frame; near by, the joinery and the rooms of the shared kit."""
    if f:
        import elements as E; k = types.SimpleNamespace(glass=Mesh(), last=-1); J, P = E.sash(round(w, 3), round(z1 - z0, 3), 0, 2, 3 if z1 - z0 > 2 else 2, .30, .5 if z1 - z0 > 3 else 0, 'white'); E.glaze(k, 0, 0, w, z1 - z0, P, int(abs(y * 7 + z0 * 3)) % 16); m.join(J, (o + .17, y, z0)); m.join(k.glass, (o + .17, y, z0)); box(m, o - .1, .002, y - w / 2, y + w / 2, z0 - .02, z0 + .002, 'stone'); return m
    box(m, o - .05, o, y - w / 2, y + w / 2, z0, z1, 'pane')
    e = min(.07, .055 * w)          # bars: thin ones for a small window
    for a, b, c, d in ((y - w / 2, y - w / 2 + e, z0, z1), (y + w / 2 - e, y + w / 2, z0, z1), (y - .7 * e, y + .7 * e, z0, z1), (y - w / 2, y + w / 2, z1 - 1.15 * e, z1), (y - w / 2, y + w / 2, z0 + (z1 - z0) * .60, z0 + (z1 - z0) * .60 + 1.3 * e)): box(m, o, o + .05, a, b, c, d, 'white')
def surround(m, y, z0, z1, w, t, f, d=.07):
    """Moulded stone frame round an opening, open at the foot."""
    P = [(y - w / 2, z0), (y - w / 2, z1), (y + w / 2, z1), (y + w / 2, z0)]; Q = lambda s: [(y - w / 2 - s, z0), (y - w / 2 - s, z1 + s), (y + w / 2 + s, z1 + s), (y + w / 2 + s, z0)]
    L = [(0, -.22), (0, d * .7), (t * .55, d * .7), (t * .6, d), (t, d), (t, 0)] if f else [(0, -.22), (0, d), (t, d), (t, 0)]
    for (r0, o0), (r1, o1) in zip(L, L[1:]): strip(m, [(o0, a, b) for a, b in Q(r0)], [(o1, a, b) for a, b in Q(r1)], 'stone')
def holes(m, y0, y1, z0, z1, H, mat, tint=PALE):
    """Wall at o = 0 with rectangular openings."""
    ys = sorted({y0, y1, *[h[i] for h in H for i in (0, 1)]}); zs = sorted({z0, z1, *[h[i] for h in H for i in (2, 3)]})
    for a, b in zip(ys, ys[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] < (a + b) / 2 < h[1] and h[2] < (c + d) / 2 < h[3] for h in H): m.add([(0, a, c), (0, b, c), (0, b, d), (0, a, d)], [[0, 1, 2, 3]], mat, tint=tint)
def railbox(m, y, w, z, h, f, o=.55):
    box(m, 0, o + .05, y - w / 2 - .1, y + w / 2 + .1, z - .16, z, 'stone', back=True)
    if not f:
        for a in (z + .02, z + h - .06): box(m, .02, o, y - w / 2, y + w / 2, a, a + .05, 'iron')
        for i in range(12): c = y - w / 2 + (i + .5) * w / 12; box(m, o - .03, o, c - .018, c + .018, z, z + h, 'iron')
    else: import elements as E; E.railing(m, [(.02, y - w / 2), (o, y - w / 2), (o, y + w / 2), (.02, y + w / 2)], z, h, 'turned', gap=.12); box(m, 0, o - .06, y - w / 2, y + w / 2, z - .30, z - .16, 'stone', back=True)
def moulding(m, y0, y1, prof, mat='stone'): run(m, prof, y0, y1, mat, step=50)
IMPOST = [(0, 4.78), (.025, 4.80), (.025, 4.95), (.04, 4.97), *ogee(.04, 4.98, .13, 5.13), (.15, 5.14), (.15, 5.24), (.13, 5.27), (0, 5.27)]          # as parts/comercio/bay.py, or the moulding jumps at the joint
def white(m, f):
    """The white bay beside the arch, for the right wing: arch, window with balcony, pilaster at its outer end, main cornice, attic."""
    c = 12.85; a, b = 10.9, END; r = 1.57; zs = 5.13; n = 28 if f else 10; W = Mesh(); arched_wall(W, a, b, FOOT, 7.6, c, r, zs, 'wall', n, deep=THICK); B = Mesh(); arched_wall(B, a, b, FOOT, 7.2, c, r, zs, 'wall', n); paste(W, B, lambda p: p - (THICK, 0, 0), True); m.join(W)
    line = lambda q: arc_pts(c, zs, r + q, n); ring(m, line, [(0, -.05), (0, .05), (.17, .05), (.18, .08), (.27, .08), (.30, 0)] if f else [(0, 0), (0, .06), (.30, .07), (.30, 0)], smooth=False); moulding(m, c + r, b, IMPOST if f else IMPOST[::3] + IMPOST[-1:]); box(m, 0, .05, c + r, b, FOOT, .35, 'stone')
    moulding(m, a, b, [(0, 7.55), (.10, 7.62), (.10, 7.86), (0, 7.92)]); holes(m, a, b, 7.9, CAP + .02, [(c - .72, c + .72, 7.98, 11.2)], 'wall'); pane(m, c, 7.98, 11.2, 1.44, f); surround(m, c, 7.98, 11.2, 1.44, .34, f); box(m, 0, .10, c - 1.05, c + 1.05, 11.62, 12.05, 'stone'); box(m, 0, .30, c - 1.3, c + 1.3, 12.12, 12.32, 'stone', back=True); railbox(m, c, 2.35, 7.98, .92, f)
    p = 15.65; pilaster(m, p, 1.2, FOOT, 12.45, .14, f); box(m, 0, .26, p - .72, p + .72, FOOT, POD - .1, 'stone')
    for o, w, z0, z1 in ((.33, .79, FOOT, .46), (.30, .76, .46, .53), (.30, .76, 1.93, 2.0), (.34, .80, 2.0, 2.13), (.27, .73, 2.13, 2.30), (.25, .71, 2.32, 2.44), (.20, .66, 2.46, 2.56))[:7 if f else 0]: box(m, 0, o, p - w, p + w, z0, z1, 'stone', .025 if f else 0)
    m.join(paste(Mesh(), capital(f, 1.12, True), lambda q: q + (.02, p, NECK))); e = entablature(f); moulding(m, a, b, e, 'cornice'); m.add([(o, b, z) for o, z in e], [list(range(len(e)))], 'cornice')          # one main cornice for the arch and this bay (photo 488), and its end
    box(m, -1.6, -.12, a, b, 15.9, 19.44, 'stone', back=True); moulding(m, a, b, [(-.12, 19.0), (.05, 19.2), (.08, 19.36), (-.12, 19.45)]); box(m, -.12, 0, a, b, 15.9, 16.5, 'stone'); panel(m, -.12, 11.3, 15.9, 16.75, 18.8, f)
def gallery(m, f):
    """The arcade behind it: narrower through the arch itself, then a groined bay up to the joint, where half a pilaster and half a cross arch meet those of parts/comercio."""
    y0, y1 = 11.28, END - .38; c = (BACK - THICK) / 2; half = (-THICK - BACK) / 2; n = 24 if f else 6; t = np.linspace(0, math.pi, n + 1); bow = lambda q, o, y: [(o + q * math.cos(x), y, SPR + q * math.sin(x)) for x in t]
    m.add([(BACK, 7, FOOT), (BACK, END, FOOT), (BACK, END, 7.3), (BACK, 7, 7.3)], [[0, 1, 2, 3]], 'field', tint=(.92, .9, .88)); s_ = -2.1; r = (s_ - BACK) / 2; k = (s_ + BACK) / 2          # through the arch
    m.add([(s_, 7, FOOT), (s_, y0, FOOT), (s_, y0, SPR), (s_, 7, SPR)], [[3, 2, 1, 0]], 'wall'); strip(m, bow(r, k, 7), bow(r, k, y0), 'plaster', True)
    m.add([(-THICK, y0, FOOT), (s_, y0, FOOT), (s_, y0, SPR), (-THICK, y0, SPR)], [[0, 1, 2, 3]], 'wall'); V = bow(r, k, y0); w = np.linspace(-THICK, BACK, n + 1); m.add(V + [(o, y0, 7.3) for o in w], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], 'wall'); m.add([(-THICK, y0, SPR), (s_, y0, SPR), (-THICK, y0, 7.3)], [[0, 1, 2]], 'wall')
    g = -np.cos(np.linspace(0, math.pi, n + 1)); A, B = np.meshgrid(g, g, indexing='ij'); q = (y1 - y0 + .18) / 2; m.add(np.c_[(c + half * A).ravel(), (y1 - q + q * B).ravel(), (SPR + 2.08 * np.sqrt(np.maximum(1 - np.minimum(abs(A), abs(B)) ** 2, 0))).ravel()].tolist(), folded(n + 1), 'plaster', True)
    strip(m, bow(1.925, c, y1), bow(1.925, c, END), 'wall', True); strip(m, bow(2.2, c, y1), bow(1.925, c, y1), 'wall')
    for o0, o1, sg in ((-THICK, -THICK - PIL, 1), (BACK, BACK + PIL, -1)):                                          # half a pilaster on both sides
        path = [(o1, END), (o1, y1), (o0, y1)][::sg]; sweep(m, path, [(.05, FOOT), (.05, .95), (0, 1.02), (0, 4.78)], 'wall', False); sweep(m, path, IMPOST, 'stone', False)
    y = 12.85; W = Mesh(); zs = 5.0; a = .72; n = 16 if f else 6; [box(W, 0, .07, q0, q1, FOOT, .85, 'wall') for q0, q1 in ((8.5, y - .99), (y + .99, y1))]          # stone round the yellow: foot, strips, impost and an arch over the window (photo 488)
    for q0, q1 in ((8.2, 8.5), (10.98, 11.28), (14.42, 14.72)): box(W, 0, .06, q0, q1, FOOT, 7.2 if q1 < 11 else 4.9, 'wall')
    for q0, q1 in ((8.5, y - .97), (y + .97, y1)): box(W, 0, .08, q0, q1, 4.78, 5.02, 'stone')
    ring(W, lambda r: arc_pts(y, SPR, 1.57 + r, 2 * n), [(0, 0), (0, .06), (.30, .06), (.30, 0)], 'wall', smooth=False)
    if not f:
        W.add([(.09, y - .75, .85), (.09, y + .75, .85), (.09, y + .75, 2.95), (.09, y - .75, 2.95), (.09, y - .75, FOOT), (.09, y + .75, FOOT)], [[4, 5, 2, 3]], 'door'); box(W, 0, .08, y - .99, y + .99, FOOT, 3.2, 'stone'); box(W, 0, .20, y - 1.05, y + 1.05, 3.40, 3.60, 'stone')
        for r, o, k in ((.24, .05, 'stone'), (0, .08, 'white'), (-.07, .10, 'pane')): G = [(o, y - a - r, 3.62), (o, y + a + r, 3.62)] + [(o, q, z) for q, z in arc_pts(y, zs, a + r, n)[::-1]]; W.add(G, [list(range(len(G)))], k)
        for p, q, c_, d in ((-.03, .03, 3.62, zs + a), (-a, a, zs - .05, zs + .03), (-a, a, 4.27, 4.33)): box(W, .10, .12, y + p, y + q, c_, d, 'white')
        m.join(paste(Mesh(), W, lambda p: p + (BACK, 0, 0))); return
    box(W, 0, .02, y - .75, y + .75, FOOT, 2.95, 'door'); [box(W, .02, .05, e - .27, e + .27, q, r, 'door', .02) for e in (y - .37, y + .37) for q, r in ((.18, .85), (.98, 2.15), (2.28, 2.80))]; box(W, 0, .06, y - .012, y + .012, 0, 2.95, 'door')
    line = lambda r: [(y - .75 - r, 0), (y - .75 - r, 2.95 + r), (y + .75 + r, 2.95 + r), (y + .75 + r, 0)]; ring(W, line, [(0, 0), (0, .10), (.12, .10), (.14, .13), (.24, .13), (.24, 0)], smooth=False); box(W, 0, .24, y - 1.05, y + 1.05, 3.22, 3.34, 'stone', .02)
    G = [(.012, y - a, 3.62), (.012, y + a, 3.62)] + [(.012, q, z) for q, z in arc_pts(y, zs, a, n)[::-1]]; W.add(G, [list(range(len(G)))], 'pane'); line = lambda r: [(y - a - r, 3.62), *arc_pts(y, zs, a + r, n), (y + a + r, 3.62)]
    ring(W, line, [(-.07, .012), (-.07, .06), (0, .06)], 'white', smooth=False); ring(W, line, [(0, 0), (0, .10), (.12, .10), (.14, .13), (.24, .13), (.24, 0)], smooth=False); box(W, 0, .20, y - a - .3, y + a + .3, 3.50, 3.62, 'stone', .02)
    for p, q, c_, d in ((-.03, .03, 3.62, zs + a), (-a, a, zs - .05, zs + .03), (-a, a, 4.28, 4.32), (-.39, -.35, 3.62, zs), (.35, .39, 3.62, zs)): box(W, .012, .055, y + p, y + q, c_, d, 'white')
    m.join(paste(Mesh(), W, lambda p: p + (BACK, 0, 0)))
def wings(m, f):
    """Both sides beside the arch up to the joint with parts/comercio: white bay, arcade behind it, roof on their slope (old dark tiles in the west, new red ones in the east)."""
    B_ = -11.5; slope = lambda o: 16.78 + (9.25 - abs(-10 - o)) * .5243          # eaves .75 m, ridge 21.63 at 10 m behind the front (laser scan, parts/comercio)
    for s in (-1, 1):
        A = Mesh(); white(A, f); gallery(A, f); G, low = 10.9, 17.5; o_ = -10 + 9.25 - (low - 16.78) / .5243; [A.add([(p, G, slope(p)), (p, END, slope(p)), (q, END, slope(q)), (q, G, slope(q))], [[0, 1, 2, 3]], 'tile_new' if s > 0 else 'tile_old') for p, q in ((-.5, -10), (-10, B_))]
        A.add([(-.5, 10, slope(-.5)), (-.5, G, slope(-.5)), (o_, G, low), (o_, 10, low), (B_, G, low), (B_, 10, low)], [[0, 1, 2, 3], [3, 2, 4, 5]], 'zinc'); A.add([(o_, G, low), (-10, G, slope(-10)), (B_, G, slope(B_)), (B_, G, low)], [[0, 1, 2, 3]], 'wall')          # beside the arch the block is low: the back of the river god shows there (photo 1402)
        for o in (1, -1): u = 10.0 + .01 * o; A.add([(B_, u, FOOT), (-10.4, u, FOOT), (-10.4, u, low), (B_, u, low)], [[0, 1, 2, 3][::-o]], 'wall')          # closes the slit between the arch and the back wall
        A.add([(B_, 10, FOOT), (B_, END, FOOT), (B_, END, low), (B_, 10, low), (B_, G, low), (B_, END, slope(B_)), (B_, G, slope(B_))], [[3, 2, 1, 0], [6, 5, 2, 4]], 'plaster'); box(A, -12.7, B_ - .02, 10.7, END, FOOT, 15.5, 'plaster', back=True); put(m, A if s > 0 else paste(Mesh(), A, lambda p: p * (1, -1, 1), True), (0, WV, 0), 'S')          # back wall: joint with the houses of Rua Augusta; the block behind it stands inside the last house: through the slit there the sun drew a white strip across the street
    return m

CRUST = (15.62, 15.98), (29.02, 29.50), (31.10, 31.45)      # the bands under the open sky: the lips of both cornices and of the parapet
RUNS = (15.04, 15.98), (28.46, 29.50), (30.62, 31.72)      # near by: with the streaks that run down from them; paint.crust fades them out at the lower end
def crusted(m, bands=CRUST):
    """The black crust of old limestone: broken patches, only on those bands."""
    v = np.array(m.v, float); arch = v[:, 2].max() > 25      # not under the vault, where no rain gets to
    dry = lambda c: c[1] < -3 or arch and abs(c[0]) < 7.2 and c[1] < 6.5 and c[2] < 17      # the south side has almost none (photo 488)
    m.m = ['crust' if k == 'cornice' and any(a < v[f][:, 2].mean() < b for a, b in bands) and not dry(v[f].mean(0)) else k for f, k in zip(m.f, m.m)]; return m
def tower(m, f):
    """Everything of the arch itself except capitals, vault, ornament and figures."""
    h = Mesh(); [sweep(h, p, podium(f), 'wall', closed=False) for p in PODE]; [sweep(h, p, q, k, closed=False, skip=(1,) if i and k == 'wall' else ()) for i, p in enumerate(WALL) for p, q, k in ((p, wallbase(f), 'stone'), (p[1 - i:len(p) - i], [(0, 2.6), (0, CAP)], 'wall'))]; sweep(h, ENT, entablature(f), 'cornice')
    h.add([(5.26, -9.05, CAP), (8.48, -9.05, CAP), (8.48, -7.0, CAP), (5.26, -7.0, CAP), (8.48, -6.51, CAP), (11.28, -6.51, CAP), (11.28, -4.7, CAP), (8.48, -4.7, CAP)], [[3, 2, 1, 0], [7, 6, 5, 4]], 'stone', tint=SHADE)        # undersides over the columns
    h.add([(5.1, -9.1, POD), (8.6, -9.1, POD), (8.6, -7.0, POD), (5.1, -7.0, POD), (8.6, -6.95, POD), (11.05, -6.95, POD), (11.05, -4.7, POD), (8.6, -4.7, POD)], [[0, 1, 2, 3], [4, 5, 6, 7]], 'stone', tint=WORN)
    for u, v in ((6.02, -8.28), (7.74, -8.28), (10.35, -5.72)): column(h, u, v, f)
    S = Mesh(); [pilaster(S, y, w, 2.75, 12.2, .13, f, .18) for y, w in ((6.02, 1.02), (7.74, 1.02), (4.86, .74), (8.64, .70))]; put(h, S, (0, VS, 0), 'S'); S = Mesh(); pilaster(S, 10.35, 1.0, 2.75, 12.2, .12, f); put(h, S, (0, -4.75, 0), 'S')
    N = Mesh(); [pilaster(N, -y, w, 2.75, 12.2, .12, f) for y, w in ((5.9, 1.3), (7.62, 1.2))]; [box(N, 0, .09, -y - w / 2, -y + w / 2, 7.05, 7.5, 'stone') for y, w in ((6.78, .5), (9.16, 1.88))]; put(h, N, (0, 6.88, 0), 'N'); N = Mesh(); pilaster(N, -4.86, .70, 2.75, 12.2, .12, f, .20); put(h, N, (0, 6.6, 0), 'N')
    W = Mesh(); [pilaster(W, -v, 1.25, 2.75, 12.2, .12, f, .19) for v in (-6.35, -4.45, 4.12, 5.9)]; [box(W, 0, .08, -v - .3, -v + .3, 7.05, 7.5, 'stone') for v in (-5.4, 5.0)]; put(h, W, (4.46, 0, 0), 'W')
    # end wall of the side bay: arcade arch, window with straight hood
    W = Mesh(); arched_wall(W, -1.72, 1.72, FOOT, CAP, .1, 1.55, 4.6, 'wall', 24 if f else 10, deep=1.2); 
    if f: B = Mesh(); arched_wall(B, -2.85, 2.15, FOOT, 7.2, .1, 1.55, 4.6, 'wall', 24); paste(W, B, lambda p: p - (1.2, 0, 0), True)      # the same wall from the arcade
    line = lambda r: arc_pts(.1, 4.6, 1.55 + r, 24 if f else 10); ring(W, line, [(0, -.02), (0, .06), (.13, .06), (.14, .10), (.25, .10), (.28, 0)] if f else [(0, -.02), (0, .06), (.25, .06), (.28, 0)], smooth=False); [box(W, 0, .10, y0, y1, 4.36, 4.62, 'stone', .015 if f else 0) for y0, y1 in ((-1.72, -1.45), (1.65, 1.92))]; box(W, 0, .1, -2.85, 3.05, 6.75, 7.1, 'stone'); pane(W, .1, 8.6, 11.3, 1.4, f, .02); surround(W, .1, 8.6, 11.3, 1.4, .3, f, .10); box(W, 0, .3, -1.15, 1.35, 11.75, 12.0, 'stone', back=True); put(h, W, (7.0, 0, 0), 'W')
    m.join(h); m.join(mirrored(h))
    WIN = (5.5, 8.7, 11.2)          # the three small windows by the east house, 22 cm deep in the wall; the top one ends at the foot of the capitals (photo 1439)
    for s in (-1, 1):                                                   # north wall between the pilasters; what they and the bands cover is left out, or hidden dark corners shade all that is seen
        S = Mesh(); H = [(*sorted((s * a, s * b)), c, d) for a, b, c, d in ((5.27, 6.53, 2.77, 12.18), (7.04, 8.20, 2.77, 12.18), (6.54, 7.03, 7.07, 7.48), (8.24, 10.08, 7.07, 7.48))]
        holes(S, *sorted((s * 5.22, s * 10.1)), 2.6, CAP, H + [(-9.1, -8.3, z, z + .95) for z in WIN if s < 0], 'wall')
        for z in WIN if s < 0 else ():                              # dark, four panes, white bars, green frame (photo 1402)
            box(S, -.20, -.10, -9.1, -8.3, z, z + .95, 'pane'); [box(S, -.10, o, a, b, c, d, k) for a, b, c, d, o, k in ((-8.72, -8.68, z, z + .95, -.07, 'white'), (-9.1, -8.3, z + .46, z + .50, -.07, 'white'), (-9.1, -9.03, z, z + .95, .015, 'door'), (-8.37, -8.3, z, z + .95, .015, 'door'), (-9.03, -8.37, z, z + .06, .015, 'door'), (-9.03, -8.37, z + .89, z + .95, .015, 'door'))]
        put(m, S, (0, 6.88, 0), 'N')
    # attic
    A = Mesh(); sweep(A, ATTIC, [(0, ATT - .05), (0, UP0)], 'wall', skip=FIELDS); sweep(A, ATTIC, upper(f), 'cornice'); sweep(A, ATTIC, parapet(f), 'cornice'); 
    for s in (-1, 1):                                                   # roof deck, level with the parapet: nobody looks down on it from near
        for u0, u1, v0, v1 in ((0, 5.37, VS, VN), (5.37, 8.46, -7.49, 7.0), (8.46, 8.95, VS, 6.95), (8.95, 10.1, -5.1, 6.95), (10.1, 11.26, -5.1, -2)): a, b = sorted((s * u0, s * u1)); A.add([(a, v0, PAR), (b, v0, PAR), (b, v1, PAR), (a, v1, PAR)], [[0, 1, 2, 3]], 'zinc')
    F = Mesh()
    for s in (-1, 1): box(F, -.6, .03, s * 6.92 - 1.5, s * 6.92 + 1.5, 31.05, 31.5, 'stone', back=True); panel(F, 0, s * 6.92 - 1.25, s * 6.92 + 1.25, 29.95, 30.9, f, .03, .08); panel(F, 0, s * 6.92 - .85, s * 6.92 + .85, 20.4, 27.55, f, .12, .20)
    put(A, F, (0, -7.49, 0), 'S'); F = Mesh()
    for s in (-1, 1): box(F, -.6, .03, s * 7.04 - 1.5, s * 7.04 + 1.5, 31.05, 31.5, 'stone', back=True); panel(F, 0, s * 7.04 - 1.25, s * 7.04 + 1.25, 29.95, 30.9, f, .03, .08); panel(F, 0, s * 7.04 - .85, s * 7.04 + .85, 19.6, 27.6, f, .12, .20)
    put(A, F, (0, 7.1, 0), 'N'); F = Mesh(); [panel(F, 0, s * 10.1 - .5, s * 10.1 + .5, 20.9, 26.6, f, .06, .14) for s in (-1, 1)]; put(A, F, (0, -5.1, 0), 'S')
    for face, s in (('E', 1), ('W', -1)): F = Mesh(); [box(F, 0, .012, s * v - .28, s * v + .28, 22.6, 25.0, 'pane') for v in (.8, 2.2, 3.6)]; put(A, F, (s * 10.1, 0, 0), face)
    die = [(.07, ATT - .1), (.07, 16.35), (0, 16.42), (0, 18.55), (.05, 18.62), (.16, 18.82), (.16, 18.98), (0, PED)]
    for s in (-1, 1):
        pd = [(5.26, -6.9), (5.26, -9.04), (8.40, -9.04), (8.40, -6.9)]; fl = [(8.95, -5.0), (8.95, -6.5), (11.2, -6.5), (11.2, -5.0)]; nd = [(8.62, 6.6), (8.62, 7.2), (5.24, 7.2), (5.24, 6.6)]
        for q, z in ((pd, PED), (fl, PED), (nd, PED)): B = Mesh(); sweep(B, q, die, closed=False); B.add([(*p, z) for p in q], [[0, 1, 2, 3]], 'stone', tint=WORN); A.join(B if s > 0 else mirrored(B))
        F = Mesh(); panel(F, 0, s * 6.83 - 1.35, s * 6.83 + 1.35, 16.62, 18.4, f); put(A, F, (0, -9.04, 0), 'S'); F = Mesh(); panel(F, 0, s * 10.08 - .9, s * 10.08 + .9, 16.62, 18.4, f); put(A, F, (0, -6.5, 0), 'S'); F = Mesh(); panel(F, 0, s * 6.93 - 1.4, s * 6.93 + 1.4, 16.6, 18.4, f); put(A, F, (0, 7.2, 0), 'N')
        for u0, u1, v0, v1, z1 in ((5.95, 7.80, -8.80, -7.4, 20.45), (9.42, 10.73, -6.28, -5.0, 20.6)):          # the foot curves outwards (photos 407, 418)
            B = Mesh(); q = [(u0, v1), (u0, v0), (u1, v0), (u1, v1)]; sweep(B, q, [(.20, PED), (.20, PED + .16), (.17, PED + .19), (.15, PED + .30), (.09, PED + .52), (.03, PED + .80), (.01, z1 - .17), (.06, z1 - .13), (.06, z1)] if f else [(.20, PED), (.20, PED + .18), (.09, PED + .52), (.02, PED + .85), (.05, z1)], closed=False); B.add([(*p, z1) for p in inset([(u0, v0), (u1, v0), (u1, v1), (u0, v1)], -.05)], [[0, 1, 2, 3]], 'stone', tint=WORN); A.join(B if s > 0 else mirrored(B))
    for u, v0, v1, z0, z1 in ((4.4, -6.76, -3.9, 31.2, 32.33), (2.17, -6.87, -3.9, 31.2, 32.35), (1.73, -6.73, -3.9, 32.35, 33.2), (1.26, -6.15, -3.95, 33.2, 34.38)): cube(A, -u, u, v0, v1, z0, z1, bottom=False)          # measured in 407, 418 and 488 together, 3 px
    if f:                                                               # street side: floodlights on both corners, the cable between them and the downpipe (photo 1402)
        for s in (-1, 1): [cube(A, s * 7.04 + d - .16, s * 7.04 + d + .16, 6.55, 6.85, PAR + .10, PAR + .42, 'iron') for d in (-.42, 0, .42)]; cube(A, s * 7.04 - .62, s * 7.04 + .62, 6.66, 6.74, PAR, PAR + .10, 'iron')
        t = np.linspace(-1, 1, 25); tube(A, np.c_[6.4 * t, 7.16 + 0 * t, 30.75 + .5 * t ** 2 + .06 * np.sin(9 * t)], .016, 'iron', 5)
        tube(A, [(8.75, 7.03, 19.0), (9.3, 7.03, 19.02), (9.42, 7.03, 18.9), (9.42, 7.03, 16.0)], .05, 'iron', 8)
    return m.join(A) or m
COLUMNS = [(s * u, v) for s in (-1, 1) for u, v in ((6.02, -8.28), (7.74, -8.28), (10.35, -5.72))]
def capitals(m, f):
    """All capitals as places: (width, half?, (u, v, z), face)."""
    out = [(.94, False, (s * u, v, NECK), 'S') for s in (-1, 1) for u, v in ((6.02, -8.28), (7.74, -8.28), (10.35, -5.72))]
    for s in (-1, 1):
        out += [(1.02, True, (s * u, VS - .02, NECK), 'S') for u in (6.02, 7.74)] + [(.72, True, (s * u, VS - .02, NECK), 'S') for u in (4.86, 8.64)] + [(1.02, True, (s * 10.35, -4.77, NECK), 'S')] + [(1.22, True, (s * u, 6.9, NECK), 'N') for u in (5.9, 7.62)] + [(1.22, True, (s * 5.22, 6.62, NECK), 'N')]          # the last one: half of it goes into the pier (photo 1439)
        out += [(1.22, True, (s * 4.44, v, NECK), 'W' if s > 0 else 'E') for v in (-6.35, -4.45, 4.12, 5.9)]
    return out
def clock(f):
    """Dial on the north side, front frame (y = -u). Ten to five: the hour that belongs to the sun of layout.json (40 degrees high, azimuth 250) in late August."""
    m = Mesh(); n = 64 if f else 20; Z, R_ = 25.2, 1.74; m.add([(.23, R_ * math.cos(a), Z + R_ * math.sin(a)) for a in np.arange(n) * math.tau / n], [list(range(n))], 'dial')
    def bar(a, p, q, w0, w1, o=.236):                                    # flat stroke; p, q = (across, outwards) as shares of the radius on the ray at angle a (clockwise from the top)
        c, s = math.sin(a), math.cos(a); d = np.array(q, float) - p; e = np.array([-d[1], d[0]]) / np.linalg.norm(d); P = [np.array(p) + e * w0 / 2, np.array(p) - e * w0 / 2, np.array(q) - e * w1 / 2, np.array(q) + e * w1 / 2]; L = [(o, (y * c + x * s) * R_, Z + (y * s - x * c) * R_) for x, y in P]
        (y0, z0), (y1, z1), (y2, z2) = [k[1:] for k in L[:3]]; m.add(L if (y1 - y0) * (z2 - z1) - (z1 - z0) * (y2 - y1) > 0 else L[::-1], [[0, 1, 2, 3]], 'mark')
    WIDE = dict(I=.062, V=.15, X=.14)
    for h, s in enumerate(('XII', 'I', 'II', 'III', 'IIII', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI')):
        a = h * math.tau / 12
        if not f: bar(a, (0, .70), (0, .94), .05, .05); continue
        x = -sum(WIDE[k] for k in s) / 2
        for k in s:
            w = WIDE[k]; c = x + w / 2; x += w
            if k == 'I': bar(a, (c, .745), (c, .985), .032, .032)
            elif k == 'V': bar(a, (c - w * .36, .985), (c, .745), .034, .034); bar(a, (c + w * .36, .985), (c, .745), .011, .011)
            else: bar(a, (c - w * .36, .985), (c + w * .36, .745), .034, .034); bar(a, (c + w * .36, .985), (c - w * .36, .745), .011, .011)
        b_ = a + math.tau / 24; bar(b_, (0, .81), (0, .88), .012, .012); bar(b_, (-.035, .845), (.035, .845), .012, .012)
    if f:
        for i in range(60): bar(i * math.tau / 60, (0, .665), (0, .685), .018, .018)
        for r in (.63, .72):
            for i in range(60): d = math.pi / 60 * r; bar((i + .5) * math.tau / 60, (-d, r), (d, r), .006, .006)
    for a, L, w in ((math.radians(145), .72, .034), (math.radians(300), .97, .030)):
        c, s = math.sin(a) * R_, math.cos(a) * R_; tube(m, [(.27, -c * .42, Z - s * .42), (.27, 0, Z), (.27, c * L * .80, Z + s * L * .80), (.27, c * L * .88, Z + s * L * .88), (.27, c * L, Z + s * L)], [w * .8, w, w * .7, w * 1.5, .004], 'bronze', 6 if f else 5, True); ball(m, (.27, -c * .46, Z - s * .46), .085, 'bronze', 12 if f else 6, 8 if f else 5)
    ball(m, (.24, 0, Z), (.11, .26, .26), 'bronze', 24 if f else 10, 8 if f else 5); return m
def ramp(m):
    """From the end of the street's paving (y -640) to y -642, where the simple city's ground begins, some 25 cm lower: one saw a strip of nothing there. No farther: the city is drawn first, whatever stands here covers it, however low."""
    edge = lambda u: (-642 - ORIGIN[1] + u * math.sin(TURN)) / math.cos(TURN); m.add([(-END, edge(-END), -.26), (END, edge(END), -.26), (END, -5.9, -.04), (-END, -5.9, -.04)], [[0, 1, 2, 3]], 'floor')
def floor(m):
    """Floor from the joint with Rua Augusta (y -626.4) to the square. In the passage it lies just under the paving the street page lays there; the slabs of the arcades lie 1.5 cm over it."""
    v0 = -5.9; cut = lambda u: (-626.4 - ORIGIN[1] + u * math.sin(TURN)) / math.cos(TURN); m.add([(-11.2, v0, -.04), (11.2, v0, -.04), (11.2, cut(11.2), -.04), (-11.2, cut(-11.2), -.04)], [[0, 1, 2, 3]], 'floor')
    ramp(m)
    for s in (-1, 1): a, b = sorted((s * 10.5, s * END)); m.add([(a, v0, -.04), (b, v0, -.04), (b, WV, -.04), (a, WV, -.04)], [[0, 1, 2, 3]], 'floor')
    for s in (-1, 1): a, b = sorted((s * 6.8, s * END)); cube(m, a, b, -4.2 - .02, 2.4, -.1, .015, 'floor', bottom=False)
    return m
