# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Republic of Príncipe Real: monument of 1925. Four stacked boulders on a low plinth, a round bronze portrait on top (invented face), a robed bronze woman seated on the right end, looking up at it.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/republic.py [look]    -> cache/republic_{bronze,rock}{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle of the plinth on the ground, front towards +x, +y to the viewer's right, z up (built facing -y, turned at the end). No Blender: she is Justice of the Dom Pedro IV monument (cache/clay_mon_justice.npz) with the head turned, a cap for the diadem, the seat's back made into a mantle; sword and scales vanish in the rock.
Fully clothed, unlike the original. Looked at (never copied): the photo on getlisbon.com, "public art Príncipe Real garden"."""
import copy, math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
import arch_out as O, saints as A
from sdf import Field, ell, tube, V, smooth
F = np.float32; SC = 1 / 1.7; FOOT = .40; AT, TURN = V(.42, .30, FOOT + .02), 8.      # her place on the plinth and turn to the viewer's right
MED, MR = V(-.15, -.335, FOOT + 2.02), .255      # the round portrait
def rot(p, ax, deg, o=(0, 0, 0)):
    a = math.radians(deg); i, j = [(1, 2), (2, 0), (0, 1)][ax]; q = np.array(p, float) - o; u, w = q[..., i].copy(), q[..., j].copy(); q[..., i], q[..., j] = u * math.cos(a) - w * math.sin(a), u * math.sin(a) + w * math.cos(a); return q + o
def cloud(p, size, seed=0):
    """arch_out.cloud with a whole-number hash: that one hardly changes with z and gives upright streaks."""
    q = np.asarray(p, float) / size + 137.7 + seed * 11.3; i = np.floor(q).astype(np.int64); w = q - i; w = w * w * (3 - 2 * w); o = 0
    for c in np.ndindex(2, 2, 2):
        j = (i + c).astype(np.uint64); h = j[:, 0] * np.uint64(73856093) ^ j[:, 1] * np.uint64(19349663) ^ j[:, 2] * np.uint64(83492791); h = (h ^ (h >> np.uint64(13))) * np.uint64(1274126177) & np.uint64(0xffffffff); h ^= h >> np.uint64(16); o = o + np.where(c, w, 1 - w).prod(1) * ((h & np.uint64(0xffff)).astype(float) / 32767.5 - 1)
    return o * 1.6
def disc(f, c, R, y0, y1): return np.maximum(np.sqrt((f.ax[0][:, None, None] - F(c[0])) ** 2 + (f.ax[2][None, None] - F(c[2])) ** 2) - F(R), np.abs(f.ax[1][None, :, None] - F(c[1] + (y0 + y1) / 2)) - F((y1 - y0) / 2))
put = lambda p: rot(np.asarray(p, float) * SC, 2, TURN) + AT
def woman(vox=.0062):
    """One closed skin in metres. Work in Justice's own frame first (1.85 times life)."""
    d = np.load(HERE / 'cache/clay_mon_justice.npz'); f = Field((-.90, -2.02, -.03), (.70, .10, 2.62), vox / SC); f.solid(d['v'].astype(float), O.tris(d['q']), .004, .06); C = V(-.02, -.44, 2.33)
    before = f.d.copy(); f.add(ell(C + V(0, .035, .045), (.176, .180, .175)), .03); f.add(tube([C + V(0, .06, .13), C + V(0, -.03, .185), C + V(0, -.110, .180), C + V(0, -.165, .135)], [.12, .095, .07, .045], n=9), .06); up = f.ax[2][None, None] - (C[2] + F(.012) - F(.42) * (f.ax[1][None, :, None] - F(C[1] - .16))); near = (np.abs(f.ax[0][:, None, None] - F(C[0])) < .30) & (f.ax[2][None, None] > 2.02); f.d = np.where(near & (up > 0), np.minimum(f.d, before - F(.006)), before); f.d = np.where(near & (up > -.002) & (up < .042), np.minimum(f.d, before - F(.006) - F(.012) * np.sqrt(np.clip(1 - ((up - F(.020)) / F(.022)) ** 2, 0, 1))), f.d).astype(F)      # close cap, tip fallen forward, rolled edge
    x, y, z = f.ax[0][:, None, None], f.ax[1][None, :, None], f.ax[2][None, None]; a = np.arctan2(x + .02, y + .62); r = np.sqrt(((x + .02) / F(.66)) ** 2 + ((y + .62) / F(.52)) ** 2); back = (r - 1) * F(.52) + F(.016) * np.sin(a * 13 + 1.2 * np.sin(z * 3)) + F(.010) * np.sin(a * 23 + z * 2); low = np.clip((z - F(.80)) / F(.12), 0, 1)      # behind her: mantle folds for the seat's flat back
    f.d = np.where((y > -.62) & (z < 1.95), np.maximum(f.d, back * low + (low - 1) * F(.2)), f.d).astype(F); v, q = f.mesh(); t = O.tris(q)
    w = smooth(1.80, 2.04, v[:, 2]); o = V(-.02, -.34, 1.92); q_ = v.copy()      # turn the head: to her right and up, fading out in the neck
    for ax, g in ((0, -20.), (2, -46.)):
        a = np.radians(g * w); i, j = [(1, 2), (2, 0), (0, 1)][ax]; u, s = q_[:, i] - o[i], q_[:, j] - o[j]; q_[:, i], q_[:, j] = u * np.cos(a) - s * np.sin(a) + o[i], u * np.sin(a) + s * np.cos(a) + o[j]
    return put(q_), t
def boulder(f, c, h, seed, turn=0., tilt=0., r=.12, rough=1.):
    """A weathered block: box with broad round corners, dented by noise."""
    c, h = np.asarray(c, float), np.asarray(h, float); X = np.stack(np.meshgrid(*f.ax, indexing='ij'), -1).reshape(-1, 3); near = np.flatnonzero((np.abs(X - c) < h * 1.25 + .15).all(1)); p = rot(rot(X[near], 2, -turn, c), 1, -tilt, c) - c
    q = np.abs(p) - (h - r); d = np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r; g = np.random.default_rng(seed); w = g.normal(size=(14, 3)); w /= np.linalg.norm(w, axis=1)[:, None]
    for m in w: d = np.maximum(d, p @ m - (np.abs(m) * h).sum() * (.70 if rough > .5 else .97))      # broken faces
    k = np.abs(d) < .20; b = p[k]; d[k] += rough * (.058 * cloud(b + seed, .42, seed) + .016 * cloud(b, .17, seed + 1) + .007 * cloud(b, .07, seed + 2) + .004 * cloud(b, .03, seed + 3)); D = f.d.reshape(-1); D[near] = np.minimum(D[near], d.astype(F)); f.d = D.reshape(f.n)
def rocks(vox=.0095):
    f = Field((-1.25, -1.05, -.32), (1.25, .95, FOOT + 2.55), vox); g = FOOT
    boulder(f, (-.19, .06, g + .28), (.86, .54, .36), 3, 0, 1.5); boulder(f, (.13, -.20, g + .735), (.29, .26, .25), 8, 14, 0, .10, .8); boulder(f, (.50, .24, g + .24), (.44, .27, .31), 12, 8, 0, .10, .6); boulder(f, (-.35, .14, g + .85), (.52, .38, .30), 5, -5, -3); boulder(f, (-.30, .10, g + 1.38), (.52, .38, .31), 6, 9, 4); boulder(f, (-.17, .04, g + 1.99), (.43, .36, .45), 7, 0, 7, .20, .8)
    d = disc(f, MED, MR + .045, .01, .30); h = np.maximum(.06 - np.abs(f.d - d), 0); f.d = np.minimum(f.d, d) - h * h / F(.24); f.d = np.maximum(f.d, -disc(f, MED, MR + .010, -.60, .022)).astype(F)      # flat seat for the plate, rock before it cut away
    boulder(f, (.0, -.06, .04), (1.10, .86, FOOT - .04), 9, 0, 0, .05, .16); return f
def medal(vox=.0035):
    """Round plate with a rim; on it a bearded man in profile, half sunk: one of our portal saints, a coat collar."""
    f = Field(MED - V(.29, .14, .29), MED + V(.29, .06, .29), vox); P = lambda x, z, o: MED + V(x, -o, z); f.d = disc(f, MED, MR, .0, .034) + 0 * f.d; f.add(tube([P(MR * .96 * math.cos(a), MR * .96 * math.sin(a), .002) for a in np.linspace(0, 2 * math.pi, 49)], .011, n=3), .006)
    g = A._head('bart', 1.68, .845 * 1.68); h = copy.copy(g); a, b, c = h.ax[0][:, None, None], h.ax[1][None, :, None], h.ax[2][None, None]; h.d = np.maximum(g.d, np.sqrt(a ** 2 + b ** 2) - F(.070) - F(1.6) * np.maximum(c - F(.03), 0)).astype(F); v, q = h.mesh(); v = v * .80;      # neck only, no shoulders
    v = rot(v, 2, 82); v = v * (1, .62, 1); f.solid(v + P(-.02, -.115, .012), O.tris(q), .012, .03)
    for p, w in (([(-.21, -.235, 0), (-.13, -.150, .01), (-.02, -.120, .015)], [.05, .065, .05]), ([(.13, -.225, 0), (.07, -.165, .02), (.0, -.120, .02)], [.05, .06, .045]), ([(-.09, -.24, .01), (.0, -.18, .02), (.07, -.24, .01)], [.09, .075, .08]), ([(-.05, -.02, .02), (-.03, -.10, .02), (-.03, -.18, .02)], [.055, .065, .09])): f.add(tube([P(*a) for a in p], w, np.array(w) * .65, V(0, -1, 0), n=8), .03)
    for p in ([(-.03, -.115, .055), (.02, -.17, .070), (.045, -.24, .06)], [(.035, -.125, .055), (.055, -.17, .065), (.06, -.24, .06)]): f.add(tube([P(*a) for a in p], .010, n=8), .012)
    X = np.sqrt((f.ax[0][:, None, None] - F(MED[0])) ** 2 + (f.ax[2][None, None] - F(MED[2])) ** 2); f.d = np.maximum(f.d, np.maximum(X - F(MR + .004), f.ax[1][None, :, None] - F(MED[1] + .035))).astype(F); return f.mesh()
def bronze(v, n, a):
    run = np.clip(cloud(v * (1, 1, .10), .05, 4) * .9 + .35 * cloud(v, .16, 5), -1, 1.5); up = np.clip(n[:, 2], 0, 1); pat = np.clip(.04 + .42 * np.clip(run, 0, 1) + .30 * up - .5 * a, 0, 1)[:, None]; b = V(76, 76, 64) * (1 + .12 * cloud(v, .05, 6))[:, None]; return np.clip((b + (V(122, 142, 120) - b) * pat * .75) * (1 - .65 * np.clip(a, 0, 1))[:, None], 4, 255)
def stone(v, n, a):
    c = V(158, 146, 126) * (1 + .10 * cloud(v, .30, 1) + .10 * cloud(v, .08, 2) + .09 * cloud(v, .03, 3))[:, None]; mix = lambda c, to, m: c + (V(*to) - c) * np.clip(m, 0, 1)[:, None]; up = np.clip(n[:, 2], 0, 1)
    c = mix(c, (92, 88, 80), .55 * np.clip(cloud(v * (1, 1, .35), .22, 4) - .25, 0, 1) + .20 * up); c = mix(c, (186, 140, 72), .75 * np.clip((cloud(v, .12, 5) + .5 * cloud(v, .04, 6) - 1.0) * 1.5, 0, 1)); c = mix(c, (196, 190, 172), .6 * np.clip((cloud(v, .16, 7) + .4 * cloud(v, .035, 8) - 1.2) * 1.8, 0, 1)); return np.clip(c * (1 - .72 * np.clip(a, 0, 1))[:, None], 4, 255)
if __name__ == '__main__':
    look = 'look' in sys.argv; LK = HERE / 'cache/republic_look'; LK.mkdir(exist_ok=True); sets = {}
    vw, tw = woman(); vm, qm = medal(); tm = O.tris(qm); f = rocks(); v, q = f.mesh(); vr, tr = O.main_pieces(v, O.tris(q), .02)[:2]; print('woman', vw.min(0).round(2), vw.max(0).round(2), len(tw), 'rock', vr.min(0).round(2), vr.max(0).round(2), len(tr), flush=True)
    vb, tb = O.main_pieces(vw, tw, .003)[:2]; nb, nr = len(vb), len(vr)
    allv, allt = np.vstack([vb, vm, vr]), np.vstack([tb, tm + nb, tr + nb + len(vm)]); n = O.normals(allv, allt); a = O.shade(allv, allt, n, .02); k = nb + len(vm); turn = lambda p: np.stack([-p[:, 1], p[:, 0], p[:, 2]], 1); lin = lambda c: ((c / 255) ** 2.2).astype('f4')
    inside = f.at(vb)      # what is buried in the rock is thrown away
    def light(v, t, n, c, m): lv, lf, near = O.reduce(v, t, m); return lv, lf, n[near], c[near]
    for far, (mw, mm, mr) in (('', (24000, 3500, 13000)), ('_far', (1500, 200, 900))):
        W = light(vb, tb, n[:nb], bronze(vb, n[:nb], a[:nb]), mw); M = light(vm, tm, n[nb:k], bronze(vm * 3 + 7, n[nb:k], a[nb:k]), mm); R = light(vr, tr, n[k:], stone(vr, n[k:], a[k:]), mr)
        hid = f.at(W[0]) < -.02; W = (W[0], W[1][~hid[W[1]].all(1)], *W[2:]); B = (np.vstack([W[0], M[0]]), np.vstack([W[1], M[1] + len(W[0])]), np.vstack([W[2], M[2]]), np.vstack([W[3], M[3]])); used = np.unique(B[1]); new = np.zeros(len(B[0]), int); new[used] = np.arange(len(used)); B = (B[0][used], new[B[1]], B[2][used], B[3][used]); sets[far] = (B, R)
        for name, (lv, lf, ln, lc) in (('bronze', B), ('rock', R)):
            if not look: np.savez_compressed(HERE / f'cache/republic_{name}{far}.npz', v=turn(lv).astype('f4'), f=lf.astype('i4'), n=turn(ln).astype('f4'), col=lin(lc))
            print('REPUBLIC', name, far, len(lf), 'triangles', lv.min(0).round(2), lv.max(0).round(2), flush=True)
    B, R = sets['']; J = [np.vstack([B[i], R[i] + (len(B[0]) if i == 1 else 0)]) for i in range(4)]; H = V(.0, 0, 1.45)
    for i, (e, at, m) in enumerate(((V(1.6, -6.2, 1.55), H, 3.1), (V(-3.6, -5.2, 1.6), H, 3.1), (V(6.2, 1.2, 1.6), H, 3.1), (V(-1.5, 6.2, 1.6), H, 3.1), (V(1.6, -3.4, 1.6), V(.45, -.2, 1.45), 1.5), (V(.1, -3.6, 1.7), V(.48, -.10, 1.75), .6))): O.picture(LK / f'{i}.png', J[0], J[1], e, at, m, 760, 1.15, J[2], J[3])
