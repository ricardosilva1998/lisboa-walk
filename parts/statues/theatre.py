# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The limestone figures of the theatre Dom Maria II (BRIEF.md "Theatre figures", docs/square/north.md "Figures"): the gable relief north_tympanum
(Apollo and the Muses) and the standing statues north_apex, north_left, north_right. Notes: NOTES-theatre.md.
Everything is read off photo 314 (reference/refs/314_3840.jpg) in its own pixels and cast through that photo's fitted camera onto depth planes,
so the outline lies on the photo by construction. Frames: each figure faces -Y, +X is to the right as seen from the square, z 0 = its foot;
the relief's back plane is y 0 and its ground slab runs from x -4.8 to 4.8.

Once, in the queue (the two CC0 base bodies at rest with their skin weights -> cache/theatre_look/rest<sex>.npz; after that poses need no Blender):
    python3 parts/statues/q.py && python3 tools/slot.py blender -b --factory-startup -P parts/statues/theatre.py -- rest
Clay without Blender (P = /Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13; pictures in cache/theatre_look/, no photo pixels):
    P parts/statues/theatre.py look north_tympanum 10 photo,tele
    P parts/statues/theatre.py fit          (the cameras of 314 again, from the points in ANCHOR)
"""
import pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))      # Blender -P does not put the script's folder on the path
import cap      # memory guard: ends this process over 2 GB outside the queue (tools/guard.py)
import json, math, struct, types, zlib
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
try: import bpy; BLENDER = True
except ImportError: BLENDER = False; sys.modules.setdefault('bpy', types.ModuleType('bpy')); sys.modules.setdefault('mathutils', types.ModuleType('mathutils')); sys.modules['mathutils'].Matrix = None
import figures, body as body_
from sdf import Field, ell, tube, frame, unit, smooth, spline, V
from body import basis, SIDE
LOOK = HERE / 'cache/theatre_look'; F4 = np.float32

def rest():
    """Blender: both base bodies in their rest pose with everything body.Body needs to reshape and pose them in plain numpy (Rest below)."""
    LOOK.mkdir(parents=True, exist_ok=True)
    for sex in (0, 1):
        B = body_.Body(sex, 0); me = B.ob.data; fs = np.empty(len(me.polygons), np.int32); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs)
        lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
        np.savez_compressed(LOOK / f'rest{sex}.npz', v0=B.v0.astype('f4'), f=body_.tris(me), W=B.W, names=np.array(B.names), heads=np.array([B.bones[k][0] for k in B.names]), tails=np.array([B.bones[k][1] for k in B.names]),
                            parents=np.array([B.bones[k][2] or '' for k in B.names]), vi=vi, fsl=np.repeat(fs, lt), eye=B.eye, eyec=np.array(B.eyec), top=B.top, nose=B.nose, lips=B.lips,
                            ev=np.vstack([v for v, _ in B.eyes]).astype('f4'), ef=np.vstack([f for _, f in B.eyes]), en=[len(v) for v, _ in B.eyes], em=[len(f) for _, f in B.eyes])
        print('REST', sex, len(B.v0), 'vertices', len(B.names), 'bones', flush=True)

class Rest(body_.Body):
    """A base body outside Blender: body.Body's reshaping and posing (all plain numpy) on the rest data left by rest(); the skin is blended linearly here.
    shortcut: linear blending pinches sharply bent elbows and knees a little, unseen from 20 m and under cloth; use body.Body.skin in Blender if a figure is ever shown close."""
    def __init__(s, sex):
        z = np.load(LOOK / f'rest{sex}.npz'); s.v0 = z['v0'].astype(float); s.f = z['f']; s.W = z['W']; s.names = [str(k) for k in z['names']]; vi, fsl = z['vi'], z['fsl']; n = len(s.v0)
        s.bones = {k: (h, t, str(p) or None) for k, h, t, p in zip(s.names, z['heads'].astype(float), z['tails'].astype(float), z['parents'])}
        def has(a): m = np.zeros(n, bool); m[vi[fsl == a]] = True; return m
        s.has = has; s.eye, s.eyec, s.top, s.nose, s.lips = z['eye'], list(z['eyec']), float(z['top']), z['nose'], z['lips']; a = np.cumsum([0, *z['en']]); b = np.cumsum([0, *z['em']])
        s.eyes = [(z['ev'][a[i]:a[i + 1]].astype(float), z['ef'][b[i]:b[i + 1]]) for i in range(len(a) - 1)]; s.reset()
    def skin(s):
        out = np.zeros_like(s.v)
        for i, k in enumerate(s.names):
            m = s.W[:, i] > 0
            if m.any(): out[m] += s.W[m, i, None] * ((s.v[m] - s.bones[k][0]) @ s.rot_of(k).T + s.head_of(k))
        return [(out, s.f)] + [(s.to('head', v), f) for v, f in s.eyes]
_rest = {}
def base(sex): b = _rest.get(sex) or _rest.setdefault(sex, Rest(sex)); b.reset(); return b

# ---------------------------------------------------------------- places and the camera of photo 314
PLACE = dict(north_tympanum=(.76, 94.35, 14.2), north_apex=(.79, 94.55, 18.10), north_left=(-7.22, 94.71, 15.20), north_right=(8.74, 94.71, 15.20))      # world; the relief as parts/north/build.py GAPS puts it (field of the gable)
TALL = dict(north_apex=2.7, north_left=2.5, north_right=2.4); W314, H314 = 3840, 1817; PPM = 183.5      # pixels a metre along the relief in 314
# world point, its pixel in 314_3840, weight across and down. The statues' places and heights are north.md's, the relief's own ends and height the brief's.
ANCHOR = dict(st=[((-7.22, 94.71, 15.20), (570, 1142), 1, 1), ((-7.22, 94.71, 17.70), (565, 741), 1, 1), ((8.74, 94.71, 15.20), (3290, 1157), 1, 1), ((8.74, 94.71, 17.60), (3275, 782), 1, 1),
                  ((.79, 94.55, 18.10), (1925, 662), 1, 1), ((.79, 94.55, 20.80), (1922, 246), 1, 1)],
              rel=[((-4.04, 94.13, 14.30), (1081, 1317), 6, 6), ((5.56, 94.13, 14.30), (2843, 1320), 6, 6), ((.9, 94.20, 16.35), (1962, 952), 0, 6), ((.8, 93.95, 14.20), (1960, 1335), 0, 6)])
CAM_P = dict(rel=[-.69811, 43.38749, 1.7, .02411, .2859, -.00194, 9.17074], st=[-.69811, 43.38749, 1.7, .02767, .28411, -.00194, 9.11429])      # x, y, z, heading, pitch, roll, log focal length: written by `fit`

def cam_of(p):
    """Camera as (centre, right, up, forward, focal px, principal point x, y, focal px down)."""
    x, y, z, yaw, pitch, roll, lf = p; fw = V(math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch)); rt = V(math.cos(yaw), -math.sin(yaw), 0); up = np.cross(rt, fw)
    return V(x, y, z), math.cos(roll) * rt + math.sin(roll) * up, -math.sin(roll) * rt + math.cos(roll) * up, fw, math.exp(lf), W314 / 2, H314 / 2, math.exp(lf)
def aimed(eye, at, f, W, H): eye, at = np.asarray(eye, float), np.asarray(at, float); fw = unit(at - eye); rt = unit(np.cross(fw, V(0, 0, 1))); return eye, rt, np.cross(rt, fw), fw, f, W / 2, H / 2, f
def pix(c, P): C, rt, up, fw, f, cx, cy, fy = c; q = np.atleast_2d(P) - C; z = q @ fw; return np.stack([cx + f * (q @ rt) / z, cy - fy * (q @ up) / z, z], 1)
def moved(c, o): return (c[0] - np.asarray(o, float), *c[1:])      # the same camera in a figure's own frame
def cam(name): return moved(cam_of(CAM_P['rel' if name == 'north_tympanum' else 'st']), PLACE[name])
def cast(c, px, py, y):
    """The point of the plane y (figure frame) that pixel (px, py) of the camera shows."""
    C, rt, up, fw, f, cx, cy, fy = c; d = fw + rt * ((px - cx) / f) - up * ((py - cy) / fy); return C + d * ((y - C[1]) / d[1])

def fit():
    """The camera of 314: all anchors together with the statues counting (st), then again with the relief's own points counting most (rel). The distance is weakly known (everything lies near one plane)."""
    out = {}
    for key, wst in (('st', 1.), ('rel', 0.)):      # rel: same standpoint, only heading, pitch and zoom fitted on the relief (its 9.6 m are 4 % wider in the photo than the statues' places allow)
        A = [(p, q, wx * wst, wy * wst) for p, q, wx, wy in ANCHOR['st']] + ([] if key == 'st' else ANCHOR['rel']); P = np.array([a[0] for a in A], float); Q = np.array([a[1] for a in A], float); Wt = np.array([a[2:] for a in A], float)
        res = lambda p: ((pix(cam_of(p), P)[:, :2] - Q) * Wt).ravel(); p = np.array(CAM_P['st'] if key == 'rel' else [1., 60., 1.7, 0, .4, 0, math.log(7000)], float); free = [0, 1, 3, 4, 5, 6] if key == 'st' else [3, 4, 6]
        if key == 'rel': p = np.array(out['st'], float)
        for _ in range(300):
            r = res(p); Jm = np.zeros((len(r), len(free)))
            for j, k in enumerate(free): d = np.zeros(7); d[k] = 1e-5; Jm[:, j] = (res(p + d) - r) / 1e-5
            p[free] += np.linalg.lstsq(Jm.T @ Jm + 1e-7 * np.eye(len(free)) * np.diag(Jm.T @ Jm).max(), -Jm.T @ r, rcond=None)[0]
        out[key] = p.round(5).tolist(); print(key, out[key], 'off px:', (pix(cam_of(p), P)[:, :2] - Q).round(1).tolist())
    return out

# ---------------------------------------------------------------- small tools (grid, blur, slab, draw and png as in women.py)
def grid(f): return f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return (np.minimum(a, b) - h * h * k / 4).astype(F4)
def sub(f, lo, hi):
    """A field of its own on the lattice of f, covering the box lo to hi, and where it lies in f."""
    sl, _ = f.box(lo, hi, 0); s = object.__new__(Field); s.h = f.h; s.ax = [f.ax[i][sl[i]] for i in range(3)]; s.lo = np.array([a[0] for a in s.ax], float); s.n = np.array([len(a) for a in s.ax]); s.d = np.full(s.n, 1, F4); return s, sl
def put(s, c, prim, k=.01, cut=None):
    """Blend a primitive into the array c that lies on the field s, or (cut = metres) take it out together with everything nearer to it than cut."""
    lo, hi, fn = prim; sl, X = s.box(lo, hi, max(.05, k * 1.3, cut or 0))
    if 0 not in c[sl].shape: d = fn(*X).astype(F4); c[sl] = smin(c[sl], d, k) if cut is None else np.maximum(c[sl], F4(cut) - d)
def blur(a, r):
    """Box blur, three times along each axis, r voxels each way: rounds a distance field off."""
    for ax in range(3):
        for _ in range(3):
            c = np.cumsum(np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in range(3)], mode='edge'), axis=ax, dtype=np.float32); n = a.shape[ax]
            a = ((np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(c, np.arange(n), axis=ax)) / (2 * r + 1)).astype(np.float32)
    return a
def slab(lo, hi, r=.004):
    """Box with rounded edges."""
    lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); c, e = (lo + hi) / 2, (hi - lo) / 2 - r
    def fn(X, Y, Z):
        q = [np.abs(a - np.float32(c[i])) - np.float32(e[i]) for i, a in enumerate((X, Y, Z))]
        return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - np.float32(r)
    return lo, hi, fn
def ball_mesh(c, r, R=None, n=14, wave=0.):
    """Closed ellipsoid as (vertices, triangles): centre, radii along the columns of R; wave = depth of a few grooves round it (hair)."""
    R = np.eye(3) if R is None else R; th = np.linspace(0, np.pi, n + 1)[1:-1]; ph = np.arange(2 * n) * np.pi / n; T, Pp = np.meshgrid(th, ph, indexing='ij'); k = 1 + wave * np.sin(7 * Pp + 3 * T)
    u = np.stack([np.sin(T) * np.cos(Pp) * k, np.sin(T) * np.sin(Pp) * k, np.cos(T)], -1).reshape(-1, 3); u = np.vstack([u, [(0, 0, 1), (0, 0, -1)]]); v = np.asarray(c, float) + (u * np.broadcast_to(r, 3)) @ np.asarray(R).T
    m = 2 * n; i = np.arange(n - 2)[:, None] * m + np.arange(m)[None]; j = np.arange(n - 2)[:, None] * m + (np.arange(m)[None] + 1) % m; top, bot = len(u) - 2, len(u) - 1; a = np.arange(m); b = (a + 1) % m
    f = np.vstack([np.stack([i, i + m, j], -1).reshape(-1, 3), np.stack([j, i + m, j + m], -1).reshape(-1, 3), np.stack([np.full(m, top), a, b], -1), np.stack([np.full(m, bot), (n - 2) * m + b, (n - 2) * m + a], -1)]); return v, f

def draw(v, q, c, box, k, sun=(-.45, -.55, .7)):
    """Grey picture of a quad mesh through camera c (points scattered over the faces, the nearest per pixel wins; hollows darkened). uint8 RGBA, clear where nothing is."""
    T = v[np.vstack([q[:, :3], q[:, [0, 2, 3]]])].astype(np.float32); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ln = np.linalg.norm(n, axis=1); ok = ln > 1e-14; T, n = T[ok], n[ok] / ln[ok, None]
    x0, y0, x1, y1 = box; w, h = round((x1 - x0) * k), round((y1 - y0) * k); p = pix(c, T.reshape(-1, 3).astype(float)).reshape(-1, 3, 3); p[..., :2] = (p[..., :2] - (x0, y0)) * k; lo, hi = p.min(1), p.max(1)
    keep = ((n * (np.asarray(c[0], np.float32) - T.mean(1))).sum(1) > 0) & (lo[:, 2] > .1) & (hi[:, 0] >= 0) & (lo[:, 0] < w) & (hi[:, 1] >= 0) & (lo[:, 1] < h); n, p = n[keep], p[keep].astype(np.float32); del T
    e = p[:, :, :2]; area = np.abs((e[:, 1, 0] - e[:, 0, 0]) * (e[:, 2, 1] - e[:, 0, 1]) - (e[:, 1, 1] - e[:, 0, 1]) * (e[:, 2, 0] - e[:, 0, 0])) / 2; cnt = np.minimum(np.ceil(area * 2.5 + 2), 20000).astype(int)
    r = np.random.default_rng(1); Z = np.full(w * h, np.inf, np.float32); who = np.full(w * h, -1, np.int32); order = np.cumsum(cnt); at = 0
    while at < len(cnt):
        end = max(at + 1, int(np.searchsorted(order, (order[at - 1] if at else 0) + 1.5e6))); i = np.repeat(np.arange(at, end, dtype=np.int32), cnt[at:end]); a, bb = r.random((2, len(i)), np.float32); fl = a + bb > 1; a[fl], bb[fl] = 1 - a[fl], 1 - bb[fl]
        s = p[i, 0] + (p[i, 1] - p[i, 0]) * a[:, None] + (p[i, 2] - p[i, 0]) * bb[:, None]; x, y = s[:, 0].astype(np.int32), s[:, 1].astype(np.int32); g = (x >= 0) & (x < w) & (y >= 0) & (y < h); cell = y[g] * w + x[g]; dep = s[g, 2]; i = i[g]
        o = np.lexsort((dep, cell)); cell, dep, i = cell[o], dep[o], i[o]; f = np.r_[True, cell[1:] != cell[:-1]] if len(cell) else np.zeros(0, bool); cell, dep, i = cell[f], dep[f], i[f]; m = dep < Z[cell]; Z[cell[m]] = dep[m]; who[cell[m]] = i[m]; at = end
    sun = unit(sun); got = who >= 0; lit = np.zeros(w * h, np.float32); lit[got] = .34 + .14 * n[who[got], 2] + .58 * np.clip(n[who[got]] @ sun, 0, 1); Z = np.where(got, Z, 0).reshape(h, w); lit = lit.reshape(h, w); got = got.reshape(h, w)
    nb = [np.roll(got, s_, (0, 1)) for s_ in ((1, 0), (-1, 0), (0, 1), (0, -1))]; cn = sum(x.astype(np.int8) for x in nb); fill = ~got & (cn >= 3)
    for A in (Z, lit): A[fill] = (sum(np.roll(A, s_, (0, 1)) for s_ in ((1, 0), (-1, 0), (0, 1), (0, -1))) / np.maximum(cn, 1))[fill]
    got = got | fill; Zf = np.where(got, Z, Z[got].max() if got.any() else 1); hol = np.zeros_like(Zf)
    for st in (2, 5, 11): hol += np.clip(Zf - sum(np.roll(Zf, (da * st, db * st), (0, 1)) for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))) / 4, -.01, .05)
    im = np.zeros((h, w, 4), np.uint8); im[..., :3] = (np.clip(lit * np.clip(1 - 7 * hol, .3, 1.1), 0, 1) ** (1 / 1.7) * 235)[..., None] * got[..., None]; im[..., 3] = 255 * got; return im
def png(path, a):
    raw = b''.join(b'\x00' + r.tobytes() for r in a); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    pathlib.Path(path).write_bytes(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', a.shape[1], a.shape[0], 8, 6, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))

# ---------------------------------------------------------------- a posed body from pixels of the photo
def leg(B, d, knee, ankle, toe, up=V(0, 0, 1)):
    """Knee and ankle of side d exactly where asked (the leg is under cloth: thigh and shin take the length they need); toe = direction of the foot (women.py)."""
    t = SIDE[d]; h = B.head_of('thigh' + t); B.long['thigh' + t] = np.linalg.norm(knee - h) / B.len('thigh' + t); B.aim('thigh' + t, unit(knee - h), V(0, -1, 0), up, 1.)
    B.long['shin' + t] = np.linalg.norm(ankle - knee) / B.len('shin' + t); B.aim('shin' + t, unit(ankle - knee), V(0, -1, 0), up, 1.); B.G['foot' + t] = basis(unit(toe), V(0, 0, 1)) @ basis(V(0, -1, 0), V(0, 0, 1)).T

def posed(F, c):
    """The body of figure F (a dict: see FIGS) through camera c. Pose space is life size with the hips at 0; the figure's frame gets it S times larger and q times as deep (a relief is flattened).
    Head, wrists, knees and ankles are pixels of 314 with a depth dy in life-size metres. Answers the meshes in the figure's frame, the joints J there, and what to print."""
    S, q, yc = F['S'], F.get('q', 1.), F.get('yc', 0.); B = base(F['sex']); fat = F.get('fat', 1.)
    for k, a in (('spine', (1.12, 1.08)), ('pelvis', (1.08, 1.05)), ('upper', (1.12,)), ('fore', (1.10,)), ('neck', (1.12, 1.08)), ('thigh', (1.05,)), ('hand', (1.06,))): B.fat(k, *(1 + (x - 1) * fat for x in a))
    if F['sex']: B.soften(.9, .125)
    B.grow(F.get('grow', 1.05)); B.at = np.zeros(3)
    for k in ('pelvis', 'spine', 'chest', 'neck', 'head'): fr, up = (unit(x) for x in F['fr'][k]); B.set(k, frame(fr - up * (fr @ up), up))
    Rh = B.rot_of('head'); hc0 = B.to('head', B.eye) + Rh @ V(0, .075, .03) * B.big; e = cast(c, *F['head'], yc + q * S * hc0[1]); R0 = V(e[0] - S * hc0[0], yc, e[2] - S * hc0[2])      # the head's middle lies on its pixel; the hips follow from the spine
    out = lambda p: R0 + S * np.asarray(p, float) * (1, q, 1); tgt = lambda px, py, dy=0.: (lambda e: V((e[0] - R0[0]) / S, dy, (e[2] - R0[2]) / S))(cast(c, px, py, yc + q * S * dy)); want = {'head': F['head']}
    for d, (kn, an) in F['legs'].items(): leg(B, d, tgt(*kn), tgt(*an), F.get('toe', (0, -1, -.2)), V(*F.get('knee', (0, 0, 1)))); want['knee' + SIDE[d]] = kn[:2]; want['ankle' + SIDE[d]] = an[:2]
    for d, a in F['arms'].items():
        t = SIDE[d]; w = tgt(*a[0]); f = F.get('long_arm', {}).get(d, 1.); B.long.update({k + t: f for k in ('upper', 'upper2', 'fore', 'fore2')}); ln = B.len; B.len = lambda k: ln(k) * B.long.get(k, 1.)
        el = tgt(*a[1], a[0][2]); o = a[2] if len(a) > 2 else {}; hand = o.get('hand', unit(w - el)); palm = o.get('palm', (0, 1, .3)); o = {'curl': (.55, .65, .45), **o}      # fingers gently bent: straight ones read as claws
        B.arm(d, w, el - B.head_of('upper' + t), hand, palm, **{k: v for k, v in o.items() if k not in ('hand', 'palm')}); del B.len; want['wrist' + t] = a[0][:2]
    J = {k: out(B.head_of(k)) for k in B.bones}; J.update(hc=out(hc0), eye=out(B.to('head', B.eye)), R0=R0); J['Rhead'] = Rh; J['Rchest'] = B.rot_of('chest')
    for t in 'LR': J['toe' + t] = out(B.head_of('foot' + t) + B.rot_of('foot' + t) @ V(0, -.17, -.05))
    M = B.skin(); H = lambda x, y, z: hc0 + Rh @ V(x, y, z) * B.big; hair = F.get('hair', 'bun')      # hair as plain masses: a cap behind the hairline, then a knot at the nape, a top knot, or a man's long hair
    M.append(ball_mesh(H(0, .019, .014), (.097, .110, .085), Rh, 18, .06))
    if hair in ('bun', 'top'): M += [ball_mesh(H(.094 * math.cos(a), .019 + .106 * math.sin(a), -.002 - .04 * max(math.sin(a), 0) ** 2), .025, Rh, 6) for a in np.radians(np.arange(-25, 206, 21))]      # a row of curls along the hairline from temple to nape
    if hair == 'bun': M.append(ball_mesh(H(0, .128, -.040), (.058, .056, .052), Rh, 10, .10))
    if hair == 'top': M.append(ball_mesh(H(0, .065, .098), (.05, .056, .048), Rh, 10, .10))
    if hair == 'long': M += [ball_mesh(H(sg * .079, .085, -.085), (.022, .045, .07), Rh, 10, .08) for sg in (1, -1)] + [ball_mesh(H(0, .105, -.085), (.068, .04, .075), Rh, 10, .06)]
    if F.get('laurel'): M += [ball_mesh(H(.100 * math.cos(a), .02 + .113 * math.sin(a), .030 + .012 * math.cos(2 * a)), (.022, .022, .016), Rh, 6) for a in np.arange(20) * (2 * np.pi / 20)]      # a ring of leaves
    if hair == 'curls': M += [ball_mesh(H(.088 * math.cos(a), .025 + .10 * math.sin(a), .035 + .03 * math.sin(3 * a)), .028, Rh, 6) for a in np.arange(14) * .45]
    got = {'head': J['hc'], **{'knee' + t: J['shin' + t] for t in 'LR'}, **{'ankle' + t: J['foot' + t] for t in 'LR'}, **{'wrist' + t: J['hand' + t] for t in 'LR'}}
    off = {k: round(float(np.linalg.norm(pix(c, got[k])[0, :2] - want[k])) / PPM * 100, 1) for k in want}
    return [(out(v), f) for v, f in M], J, dict(off_cm={k: x for k, x in off.items() if x > 3}, hips_px=pix(c, R0)[0, :2].round().tolist(), long=' '.join(f'{k[0]}{k[-1]}{v:.2f}' for k, v in B.long.items() if k.startswith(('thigh', 'shin'))))

def cloth(s, J, F, lines=()):
    """Dresses the bare body in the field s: its trunk and legs (arms, neck, head and feet stay bare) are rounded off and grown by the cloth's thickness, so thigh, knee and shin show through it.
    From `drop` down the cloth also hangs: every place takes what is above it, shrinking by `taper` per metre fallen, and that hanging mass lies `recess` behind the legs' own cloth.
    Folds (lines, see crease) are cut into the cloth only."""
    S, q = F['S'], F.get('q', 1.); d0 = s.d; c = d0.copy(); W = lambda r: (np.asarray(r, float) * S, np.asarray(r, float) * S * q, V(0, 1, 0)); off = F.get('off', .020) * S
    gap = off + .03      # what is cut away from the cloth's body takes this much around it with it: with less, a ghost sleeve grew round every bare arm and a curtain hung from it
    for t in 'LR':
        a = J['upper' + t] + F.get('sleeve', .12) * (J['fore' + t] - J['upper' + t])      # sleeve 1: the cloth covers the whole arm, only the hand is bare
        put(s, c, tube([J['hand' + t], J['middle3' + t]], *W([.045, .05])) if F.get('sleeve', .12) >= 1 else tube([a, J['fore' + t], J['hand' + t], J['middle3' + t]], *W([.055, .05, .045, .05])), cut=gap)
        if F.get('hose'): put(s, c, tube([J['thigh' + t] + .62 * (J['shin' + t] - J['thigh' + t]), J['shin' + t], J['foot' + t], J['toe' + t]], *W([.09, .08, .07, .07])), cut=gap); put(s, c, ell(J['thigh' + t] + .28 * (J['shin' + t] - J['thigh' + t]), V(.108, .118, .155) * S), .05 * S)      # legs bare from mid thigh; puffed breeches
        else: put(s, c, tube([J['thigh' + t], J['shin' + t], J['foot' + t]], *W(np.array([.085, .07, .055]) * F.get('leg', 1.12))), F.get('web', .05) * S)
        if F.get('shin'): put(s, c, tube([J['shin' + t] + .25 * (J['foot' + t] - J['shin' + t]), J['foot' + t], J['toe' + t]], *W([.06, .05, .05])), cut=gap)      # bare from below the knee
    put(s, c, tube([J['neck'] + .45 * (J['head'] - J['neck']), J['head'], J['hc']], *W([.055, .06, .08])), cut=gap); put(s, c, ell(J['hc'] + S * (J['Rhead'] @ V(0, -.03, -.035)) * (1, q, 1), V(.135, .135 * q, .145) * S), cut=gap)      # the whole head with chin and knot: a smaller cut left cloth over the lower face
    g = blur(np.clip(c, -.09, .09), max(1, round(F.get('soft', .020) * S / s.h / 1.7))) - F4(off); g = np.minimum(g, c - F4(.008)); k0 = int(np.searchsorted(s.ax[2], J['R0'][2] + F.get('drop', .1) * S)); st = F4(F.get('taper', 0.) * s.h)
    if not F.get('hose'):      # doublet and breeches do not hang
        hang = g.copy(); acc = hang[:, :, min(k0, g.shape[2] - 1)].copy()
        for k in range(min(k0, g.shape[2] - 1) - 1, -1, -1): acc = np.minimum(hang[:, :, k], acc + st); hang[:, :, k] = acc
        if 'pleat' not in F:      # what hangs falls in upright folds of unequal width and depth
            X = s.ax[0][:, None, None].astype(float); ph = X / (.075 * S) + .4 * np.sin(X * 9.1 + J['R0'][0] * 3.); hang += (.012 * S * (.5 + .5 * np.sin(ph * 5.2 + 2.)) * np.clip(np.cos(2 * np.pi * ph), 0, 1) ** 2 * smooth(.07, .035, np.abs(hang))).astype(F4)
        g = smin(g, hang + F4(F.get('recess', .03) * S), .02 * S); del hang
        for t in 'LR': put(s, g, tube([J['foot' + t] + .4 * (J['toe' + t] - J['foot' + t]), J['toe' + t]], *W([.045, .04])), cut=.015)      # toes come out under the hem
    Rc = J['Rchest']; up, fw = (Rc @ V(0, 0, 1)) * (1, q, 1), (Rc @ V(0, -1, 0)) * (1, q, 1); nb = J['neck']; t = s.like(); t.d = g      # the neckline: a rolled edge from shoulder to shoulder, dipping in front
    if F.get('neck', True): put(s, g, tube(t.hug([J['upper' + k] + .5 * (nb - J['upper' + k]) + .05 * S * up for k in 'R'] + [nb + S * (.10 * fw - .075 * up)] + [J['upperL'] + .5 * (nb - J['upperL']) + .05 * S * up], .004 * S), .011 * S), .008 * S)
    if lines: crease(s, g, lines)
    if F.get('legfolds', not F.get('hose') and 'pleat' not in F): crease(s, g, legfolds(J, F), .05)
    if F.get('pleat'):      # a hanging skirt: upright grooves of unequal width and depth below a height (top z, depth, width)
        z0, amp, per = F['pleat']; X, Y, Z = grid(s); a = np.arctan2(Y - J['R0'][1], X - J['R0'][0]) * (.32 * S / per); a = a + .3 * np.sin(a * 1.7 + 1.3) + .15 * np.sin(Z * 4.)
        g += (amp * (.55 + .45 * np.sin(a * .83 + 2.)) * np.clip(np.cos(2 * np.pi * a), 0, 1) ** 2 * smooth(z0, z0 - .15, Z) * smooth(.07, .035, np.abs(g))).astype(F4)
    s.d = smin(d0, g, .004)

def legfolds(J, F):
    """Fine folds by rule, as 314 shows them on every draped leg: two or three along each thigh and shin on its lower side, and loops hanging from knee to knee.
    Each 3 to 6 cm wide and of its own width, depth and bow (crease's lines, metres)."""
    S = F['S']; r = np.random.default_rng(int(J['R0'][0] * 1000) % 9973); P2 = lambda k: np.asarray(J[k])[[0, 2]]; out = []
    for t in 'LR':
        for a, b, rad in (('thigh' + t, 'shin' + t, .08), ('shin' + t, 'foot' + t, .06))[:1 if F.get('shin') else 2]:
            A, d = P2(a), P2(b) - P2(a); L = np.linalg.norm(d)
            if L < .12 * S: continue      # seen end on
            n = V(d[1], -d[0]) / L; n = -n if n[1] > 0 else n
            for o in r.uniform(.2, 1.1, r.integers(2, 4)):
                w, h, bow = r.uniform(.016, .03), r.uniform(.010, .020), r.uniform(-.3, .3) * rad * S; e = o * rad * S
                out.append((np.array([A + d * .06 + n * e, A + d * .5 + n * (e + bow), A + d * .96 + n * e * .7]), [w * .5, w, w * .5], h, tuple(n), .7))
    KL, KR = P2('shinL'), P2('shinR')
    for sag in ((.10, .20) if np.linalg.norm(KL - KR) > .18 * S and not F.get('shin') else ()): out.append((np.array([KL, (KL + KR) / 2 - (0, sag * S * r.uniform(.7, 1.3)), KR]), [.012, r.uniform(.02, .03), .012], r.uniform(.012, .02), (0, -1), .7))
    return out

def crease(s, g, lines, reach=.07):
    """Carved folds as relief in the cloth field g (women.fold, drawn flat on the front): a line is (points x, z in metres, half width, height, low side (dx, dz), valley share). Along it the stone rises
    by the height over the half width, gently on its upper side, steeply towards `low`, with a dark valley right under the crest. Width and height per point; let them start and end near nothing."""
    x, z = s.ax[0][:, None].astype(float), s.ax[2][None, :].astype(float); dh = np.zeros((len(s.ax[0]), len(s.ax[2])), F4)
    for pts, w, h, low, v in lines:
        P = np.asarray(pts, float); n = 10; Q = spline(P, n); u = np.linspace(0, len(P) - 1, len(Q)); it = lambda a: np.interp(u, np.arange(len(P)), np.broadcast_to(np.asarray(a, float), len(P))); Wq, Hq = np.maximum(it(w), 1e-4), it(h)
        T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; N = np.stack([T[:, 1], -T[:, 0]], 1); N *= np.sign(N @ unit(low) + 1e-9)[:, None]; m = 3.2 * Wq.max() + .01
        i0, i1 = np.searchsorted(s.ax[0], [Q[:, 0].min() - m, Q[:, 0].max() + m]); k0, k1 = np.searchsorted(s.ax[2], [Q[:, 1].min() - m, Q[:, 1].max() + m])
        if i1 <= i0 or k1 <= k0: continue
        xs, zs = x[i0:i1], z[:, k0:k1]; r2 = (xs[..., None] - Q[:, 0]) ** 2 + (zs[..., None] - Q[:, 1]) ** 2; idx = r2.argmin(-1); a = ((xs - Q[idx, 0]) * N[idx, 0] + (zs - Q[idx, 1]) * N[idx, 1]) / Wq[idx]
        al = (xs - Q[idx, 0]) * T[idx, 0] + (zs - Q[idx, 1]) * T[idx, 1]; pr = np.where(a < 0, np.exp(-(a / 1.6) ** 2), np.exp(-(a / .5) ** 2)) - v * np.exp(-((a - 1.) / .5) ** 2)
        dh[i0:i1, k0:k1] += (Hq[idx] * pr * np.where((idx == 0) | (idx == len(Q) - 1), np.exp(-(al / (2 * Wq[idx])) ** 2), 1)).astype(F4)      # past its ends a fold dies away
    g -= dh[:, None, :] * smooth(reach, reach * .5, np.abs(g))

# ---------------------------------------------------------------- the relief: Apollo and the Muses (north.md's numbers 1 to 9, left to right)
# fr: bone -> (front, up); legs, arms: side (1 = the figure's left) -> pixels with depth dy (metres at life size, minus = towards the square); arms: wrist, elbow.
R_, L_, V_ = (1, 0, 0), (-1, 0, 0), (0, -1, 0)
FIGS = dict(
    f1=dict(sex=1, S=1.22, q=.55, yc=-.22, head=(1562, 1103), hair='bun', toe=(-1, -.2, -.3), leg=1.28, web=.08, recess=.02,      # reclining, legs to the left, a small lyre held up before her face
            fr=dict(pelvis=((-.2, -1, 0), (.85, 0, .5)), spine=((.5, -.85, 0), (.6, 0, .8)), chest=((.85, -.5, 0), (.45, 0, .9)), neck=((1, -.3, 0), (.3, 0, .95)), head=((1, -.15, -.05), (.1, 0, 1))),
            legs={1: ((1400, 1250, .05), (1300, 1285, .05)), -1: ((1415, 1222, -.12), (1305, 1278, -.10))}, arms={-1: ((1608, 1132, -.18), (1592, 1186)), 1: ((1632, 1122, .02), (1625, 1175))}),
    f2=dict(sex=1, S=1.25, q=.45, yc=-.14, head=(1667, 1080), hair='bun', toe=(-1, -.3, -.2),      # seated on the ground facing us, legs folded to the left, head bent on her left hand
            fr=dict(pelvis=((-.35, -.94, 0), (.05, 0, 1)), spine=((-.1, -1, 0), (.08, 0, 1)), chest=(V_, (.1, 0, 1)), neck=(V_, (.2, 0, .98)), head=((.15, -1, -.15), (.35, 0, .94))),
            legs={-1: ((1590, 1248, -.30), (1530, 1285, -.15)), 1: ((1612, 1262, -.38), (1545, 1290, -.28))}, arms={-1: ((1688, 1150, -.25), (1632, 1158)), 1: ((1692, 1095, -.22), (1700, 1150), dict(curl=(.9, 1., .6)))}),
    f3=dict(sex=1, S=1.36, q=.50, yc=-.22, head=(1776, 1052), hair='bun', toe=(-1, 0, -.3),      # kneeling in profile to the right, a small harp before her
            fr=dict(pelvis=((1, -.15, 0), (.05, 0, 1)), spine=((1, -.2, 0), (.08, 0, 1)), chest=((1, -.25, 0), (.1, 0, 1)), neck=((1, -.2, 0), (.15, 0, 1)), head=((1, -.1, .25), (-.2, 0, 1))),
            legs={-1: ((1785, 1283, -.10), (1705, 1288, -.10)), 1: ((1790, 1280, .10), (1712, 1285, .10))}, arms={-1: ((1808, 1125, -.20), (1748, 1165)), 1: ((1808, 1148, .05), (1770, 1175))}),
    f4=dict(sex=1, S=1.35, q=.35, yc=-.10, head=(1853, 1035), hair='top', long_arm={-1: 1.15}, toe=(1, 0, -.2),      # seated behind her, looking up to the middle, a sheet in her hand
            fr=dict(pelvis=((1, -.1, 0), (0, 0, 1)), spine=((1, -.1, 0), (-.03, 0, 1)), chest=((1, -.2, 0), (-.03, 0, 1)), neck=((1, -.2, 0), (0, 0, 1)), head=((1, -.1, .15), (-.1, 0, 1))),
            legs={-1: ((1945, 1192, -.10), (1900, 1280, -.10)), 1: ((1940, 1195, .10), (1890, 1282, .10))}, arms={-1: ((1950, 1165, -.20), (1892, 1152)), 1: ((1935, 1175, .05), (1890, 1160))}),
    f5=dict(sex=0, S=1.48, q=.40, yc=-.13, shin=True, recess=.06, head=(1965, 988), hair='long', laurel=True, toe=(.3, -.9, -.2),      # Apollo, seated, head bent to our left, the lyre on his left knee
            fr=dict(pelvis=((.55, -.83, 0), (-.05, 0, 1)), spine=((.3, -.95, 0), (-.05, 0, 1)), chest=((.1, -1, 0), (-.05, 0, 1)), neck=((-.3, -1, 0), (-.1, -.15, 1)), head=((-.75, -.6, -.3), (.1, 0, 1))),
            legs={-1: ((1985, 1170, -.35), (2003, 1272, -.30)), 1: ((2060, 1135, -.25), (2050, 1275, -.20))}, arms={-1: ((2052, 1048, -.30), (1990, 1090)), 1: ((2078, 1040, -.05), (2060, 1085))}),
    f6=dict(sex=1, S=1.38, q=.42, yc=-.14, head=(2153, 1037), hair='bun', toe=(1, -.3, -.2),      # seated, looking at him, a long trumpet upright in her left hand
            fr=dict(pelvis=((.5, -.85, 0), (0, 0, 1)), spine=((.2, -1, 0), (0, 0, 1)), chest=((-.15, -1, 0), (.03, 0, 1)), neck=((-.5, -.85, 0), (.05, 0, 1)), head=((-1, -.15, .2), (.15, 0, 1))),
            legs={-1: ((2185, 1212, -.32), (2245, 1278, -.20)), 1: ((2205, 1205, -.25), (2262, 1272, -.10))}, arms={-1: ((2150, 1142, -.22), (2092, 1138)), 1: ((2206, 1064, -.14), (2216, 1112), dict(curl=(1., 1.1, .8), palm=(-1, .2, 0)))}),
    f7=dict(sex=1, S=1.30, q=.55, yc=-.22, head=(2283, 1058), hair='bun', toe=(1, 0, -.3),      # sitting on her heels in profile to the left, writing on a sheet
            fr=dict(pelvis=((-1, -.1, 0), (-.15, 0, 1)), spine=((-1, -.15, 0), (-.25, 0, .97)), chest=((-1, -.2, 0), (-.3, 0, .95)), neck=((-1, -.15, 0), (-.2, 0, 1)), head=((-1, -.1, .2), (.1, 0, 1))),
            legs={1: ((2268, 1272, -.10), (2335, 1282, -.10)), -1: ((2266, 1270, .10), (2338, 1283, .10))}, arms={1: ((2262, 1222, -.20), (2292, 1178)), -1: ((2228, 1152, 0.), (2270, 1168))}),
    f8=dict(sex=1, S=1.30, q=.50, yc=-.19, head=(2435, 1128), hair='bun', toe=(1, -.2, -.2), leg=1.28, web=.08, recess=.02,      # reclining, legs to the right, looking right, propped on books and papers
            fr=dict(pelvis=((.2, -1, 0), (-.85, 0, .5)), spine=((.3, -.95, 0), (-.6, 0, .8)), chest=((.45, -.9, 0), (-.35, 0, .94)), neck=((.8, -.6, 0), (-.15, 0, 1)), head=((1, -.25, -.05), (-.1, 0, 1))),
            legs={1: ((2575, 1248, -.15), (2685, 1280, -.12)), -1: ((2580, 1262, 0.), (2690, 1288, 0.))}, arms={-1: ((2410, 1145, -.26), (2385, 1232)), 1: ((2418, 1228, -.30), (2458, 1212))}),
    f9=dict(sex=1, S=.78, q=.45, yc=-.09, head=(2520, 1150), hair='curls', grow=1.5, fat=2.2, off=.045, toe=(1, 0, -.2),      # the small winged attendant behind her legs, in a long tunic
            fr=dict(pelvis=((-1, -.3, 0), (0, 0, 1)), spine=((-1, -.3, 0), (-.1, 0, 1)), chest=((-1, -.3, 0), (-.15, 0, 1)), neck=((-1, -.3, 0), (-.1, 0, 1)), head=((-1, -.2, .1), (0, 0, 1))),
            legs={1: ((2545, 1262, -.05), (2552, 1292, -.05)), -1: ((2548, 1262, .08), (2556, 1292, .08))}, arms={1: ((2493, 1186, -.12), (2515, 1198)), -1: ((2503, 1196, .05), (2522, 1204))}))
# The big folds, read off 314 one by one: points in its pixels, half width in pixels (one value or one per point), height in cm, then if needed the low side (dx, dz; default down) and the valley's share.
# Few, of unequal width and depth, each hanging from a shoulder, a belt or a knee.
FOLDS = dict(
    f1=[([(1545, 1150), (1505, 1165), (1492, 1200), (1512, 1228)], [5, 10, 10, 5], 5., (-1, 0)), ([(1548, 1152), (1538, 1178), (1528, 1202)], [3, 5, 3], 2.5, (-1, 0))],      # the mantle bunched behind her back
    f2=[([(1655, 1128), (1651, 1155), (1650, 1180)], [3, 5, 3], 2., (-1, 0)), ([(1680, 1128), (1683, 1155), (1684, 1178)], [3, 4, 3], 1.8, (1, 0)), ([(1640, 1180), (1668, 1185), (1695, 1179)], [3, 5, 3], 2.5)],
    f3=[([(1750, 1092), (1773, 1125), (1798, 1150)], [4, 8, 5], 4., (-.7, -.7)), ([(1730, 1105), (1720, 1150), (1718, 1200), (1708, 1260)], [4, 7, 8, 5], 3.5, (-1, 0))],      # the band across her chest, the cloth down her back
    f4=[([(1858, 1090), (1875, 1118), (1893, 1095)], [3, 5, 3], 2.)],
    f5=[([(1938, 1040), (1970, 1058), (2005, 1052)], [5, 9, 5], 4.5), ([(1932, 1045), (1926, 1090), (1930, 1135)], [5, 8, 5], 4., (-1, 0)), ([(1950, 1118), (2000, 1128), (2055, 1122)], [4, 7, 4], 3.5),
        ([(2062, 1135), (2030, 1185), (1998, 1235)], [4, 7, 5], 3.5, (-.8, -.6))],      # the mantle across his chest and down his back, its edge over the lap, the one big fold from the left knee
    f6=[([(2105, 1095), (2143, 1118), (2175, 1100)], [3, 6, 3], 2.5), ([(2175, 1095), (2181, 1140), (2178, 1175)], [4, 8, 5], 4., (1, 0))],
    f7=[([(2296, 1112), (2316, 1160), (2329, 1215)], [4, 7, 4], 3.5, (1, 0)), ([(2281, 1120), (2291, 1160), (2301, 1200)], [3, 5, 3], 2.5, (-1, 0))],
    f8=[([(2412, 1205), (2440, 1213), (2462, 1205)], [3, 5, 3], 2.5)],
    f9=[([(2528, 1172), (2535, 1195), (2540, 1215)], [3, 5, 3], 2., (-1, 0))],
    north_left=[([(470, 942), (525, 900), (580, 866), (622, 850)], [7, 12, 12, 7], 6., (.5, -.85)), ([(480, 905), (530, 872), (585, 845)], [6, 9, 6], 4., (.5, -.85)), ([(512, 835), (495, 880), (478, 930)], [6, 9, 6], 4., (-1, 0)),
                ([(505, 1040), (560, 1050), (615, 1036)], [6, 9, 6], 5.)],      # the mantle's edge across the body and two folds above it, its fall from the right shoulder, the hem of the overfold
    north_right=[([(3235, 905), (3275, 909), (3312, 903)], [4, 6, 4], 4.), ([(3226, 976), (3255, 985), (3285, 979), (3318, 986)], [6, 9, 9, 6], 6.), ([(3250, 870), (3272, 892), (3298, 868)], [4, 6, 4], 3.),
                 ([(3250, 912), (3248, 945), (3245, 972)], [4, 7, 4], 3., (-1, 0)), ([(3285, 912), (3288, 945), (3292, 972)], [4, 7, 4], 3., (1, 0))],      # belt, hem of the overfold, neckline, two folds between
    north_apex=[([(1925, 332), (1926, 380), (1926, 432)], [3, 4, 3], 2.5, (1, 0)), ([(1885, 433), (1925, 439), (1965, 433)], [4, 6, 4], 4.), ([(1882, 492), (1905, 497), (1925, 490), (1950, 497), (1970, 492)], [4, 6, 5, 6, 4], 4.),
                *[([(x, 442), (x + (x - 1925) * .06, 468), (x, 491)], [3, 5, 3], 3.5, (1 if i % 2 else -1, 0)) for i, x in enumerate((1890, 1903, 1917, 1932, 1946, 1960))]])      # the doublet's front and hem, the breeches' hem and panes
GAIN = .5      # all fold heights at once: at 1 they stood out as straps
def folds(c, key, y):
    """The lines of FOLDS[key] for crease(), cast onto the depth plane y."""
    out = []
    for pts, w, hgt, *r in FOLDS.get(key, ()): P = np.array([cast(c, px, py, y) for px, py in pts])[:, [0, 2]]; out.append((P, np.asarray(w, float) / PPM, hgt / 100 * GAIN, r[0] if r else (0, -1), r[1] if len(r) > 1 else .6))
    return out

LO, HI = V(-4.95, -.50, -.02), V(4.95, .03, 2.22)

def ground(b, c):
    """The thin ground slab: bowed towards the square, its ends running out to rounded tips, the top edge worn round."""
    X, Y, Z = grid(b.f); end = np.sqrt(np.clip(1 - (np.maximum(np.abs(X) - 4.42, 0) / .40) ** 2, 0, 1)); out = np.float32(.40) * np.sqrt(np.clip(1 - (X / 5.6) ** 2, 0, 1)) * end; top = F4(.185) * end ** .6; d = np.maximum(np.maximum(-out - Y, Z - top), np.abs(X) - F4(4.8)) + F4(.02); b.f.d = smin(b.f.d, d - F4(.02), .03); b.out = out

class Kit:
    """Things drawn in the photo's pixels on a depth plane of a figure's frame: bars, boxes, balls, all blended into the field f."""
    def __init__(s, f, c): s.f, s.c = f, c
    def at(s, px, py, y): return cast(s.c, px, py, y)
    def bar(s, pts, y, w, t=None, k=.006, **kw): w = np.asarray(w, float); s.f.add(tube([s.at(*p, y) for p in pts], w, w * .7 if t is None else t, V(0, 1, 0), 6, info=kw.get('disp') is not None), k, **kw)
    def box(s, p0, p1, y0, y1, r=.008, k=.006, **kw): a, b = s.at(*p0, (y0 + y1) / 2), s.at(*p1, (y0 + y1) / 2); s.f.add(slab((a[0], y0, a[2]), (b[0], y1, b[2]), r), k, **kw)
    def ball(s, p, y, r, R=None, k=.006, **kw): s.f.add(ell(s.at(*p, y), r, R), k, **kw)
strings = lambda n=.016, amp=.004: lambda X, Y, Z, _: amp * np.cos(X * (2 * np.pi / n))      # upright grooves: strings, pipes, flutes
lattice = lambda n=.05, amp=.008: lambda X, Y, Z, _: -amp * np.maximum(np.cos((X + Z) * (2 * np.pi / n)), np.cos((X - Z) * (2 * np.pi / n))) ** 4

def things(b, c):
    """What the nine hold and what lies between them (pixels of 314; NOTES-theatre.md has the list)."""
    K = Kit(b.f, c); bar, box, ball = K.bar, K.box, K.ball
    # 1: small lyre before her face; the round altar with flames, ribbons, pan pipes at the tip
    for pts in ([(1622, 1136), (1606, 1112), (1609, 1084)], [(1624, 1136), (1642, 1112), (1640, 1086)], [(1603, 1090), (1646, 1092)]): bar(pts, -.31, .012)
    box((1612, 1092), (1637, 1133), -.322, -.300, disp=strings(.022, .003))
    ball((1345, 1250), -.17, (.11, .09, .03)); ball((1345, 1224), -.17, (.155, .11, .10), disp=strings(.05, .006)); ball((1346, 1198), -.17, (.175, .12, .028))
    for i, (dx, dz, r) in enumerate(((-12, 0, .055), (2, -10, .07), (14, 2, .05), (-3, 6, .06))): ball((1345 + dx, 1180 + dz), -.15, (r, .05, r * 1.25), k=.02)
    bar([(1380, 1212), (1395, 1195), (1412, 1203), (1425, 1180), (1445, 1188), (1460, 1160), (1480, 1166), (1500, 1142)], -.03, [.02, .024, .02, .026, .02, .024, .02, .012], .016)
    bar([(1283, 1240), (1296, 1218), (1310, 1226), (1320, 1206)], -.03, [.012, .022, .02, .022], .016)
    for i in range(7): bar([(1182 + 8.5 * i, 1277 - 3 * i), (1194 + 8.5 * i, 1299 - 1.5 * i - 1.5 * (6 - i))], -.07, .017, .017)
    # 2: latticed basket with its lid at her left hip
    box((1700, 1186), (1734, 1254), -.30, -.08, .02, disp=lattice()); ball((1716, 1180), -.19, (.10, .11, .05))
    # 3: the small harp
    bar([(1851, 1090), (1851, 1172)], -.22, .018); bar([(1812, 1090), (1832, 1084), (1853, 1090)], -.22, .015); bar([(1813, 1090), (1813, 1172), (1853, 1173)], -.22, .015); box((1816, 1094), (1848, 1170), -.228, -.208, disp=strings(.02, .003))
    # 4: her seat (hidden mostly) and the sheet hanging from her hand
    box((1856, 1192), (1905, 1300), -.16, .0, .05); box((1924, 1168), (1957, 1214), -.215, -.195, .004)
    # 5: his seat, the lyre standing on his left knee, the laurel is made with his head
    box((1935, 1172), (2080, 1300), -.16, .0, .05); box((2040, 1106), (2077, 1127), -.37, -.30, .008)
    for pts in ([(2044, 1108), (2030, 1076), (2037, 1042), (2031, 1024)], [(2073, 1108), (2090, 1078), (2083, 1044), (2091, 1028)]): bar(pts, -.335, [.02, .018, .015, .012])
    bar([(2026, 1034), (2095, 1036)], -.335, .012); box((2045, 1038), (2072, 1106), -.345, -.325, disp=strings(.024, .003))
    # 6: the ledge her arm rests on, the long trumpet
    box((2085, 1146), (2168, 1300), -.20, .0, .04); bar([(2201, 1168), (2201, 1100), (2202, 1050), (2203, 1028), (2203, 1014)], -.30, [.019, .019, .022, .042, .085], k=.004)
    # 7: the upright sheet she writes on, a tablet on her knee, mantle flying behind the shoulder, garland
    box((2222, 1150), (2251, 1232), -.315, -.295, .004); box((2234, 1224), (2292, 1240), -.34, -.20, .008)
    for x, z in ((2352, 1126), (2364, 1136), (2360, 1150)): ball((x, z), -.04, .032, k=.012)
    # 8: books and papers under her elbow; 9: his wing; then the footed bowl and two pipes at the tip
    for p0, p1 in (((2384, 1236), (2424, 1254)), ((2379, 1256), (2420, 1272)), ((2386, 1274), (2426, 1290))): box(p0, p1, -.34, -.08, .006, k=.003)
    bar([(2396, 1238), (2468, 1250)], -.24, .035, .01); a = math.radians(-18); ball((2566, 1172), -.05, (.075, .03, .20), np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]), disp=strings(.035, .006))
    ball((2677, 1210), -.15, (.165, .12, .022)); ball((2677, 1224), -.15, (.12, .09, .07)); bar([(2677, 1236), (2677, 1262)], -.15, .022); ball((2677, 1267), -.15, (.085, .07, .016))
    bar([(2740, 1296), (2832, 1281)], -.07, .013, .013); bar([(2745, 1303), (2828, 1292)], -.07, .013, .013)

def north_tympanum(h=.008, crop=None, bare=False, like=None):
    b = figures.Sculpt(LO, HI, h, 1., crop); b.plain = b.fish = (np.zeros((0, 3)), np.zeros((0, 4), int)); b.fold = (0., 0., 0.); c = cam('north_tympanum'); b.report = {}; b.land = {}; ground(b, c)
    for key, F in FIGS.items():
        M, J, rep = posed(F, c); v = np.vstack([m[0] for m in M]); s, sl = sub(b.f, np.minimum(v.min(0) - .12, (9, 9, -.02)), v.max(0) + .12)
        for vv, ff in M: s.solid(vv, ff, .006, .10)
        cloth(s, J, F, () if bare else folds(c, key, F['yc'] - .1 * F['q'] * F['S'])); b.f.d[sl] = smin(b.f.d[sl], s.d, .008); rep['y'] = [round(float(v[:, 1].min()), 2), round(float(v[:, 1].max()), 2)]; b.report[key] = rep; b.land[key] = {k: J[k] for k in ('hc', 'handL', 'handR', 'shinL', 'shinR', 'footL', 'footR')}
    if not bare: things(b, c)
    X, Y, Z = grid(b.f); b.f.d = np.maximum(b.f.d, np.maximum(np.maximum(-Z, Y - F4(.012)), F4(-.42) - Y)).astype(F4); b.f.d = np.where(Z < .17, np.maximum(b.f.d, -b.out - F4(.004) - Y), b.f.d).astype(F4); return b      # flat underneath and at the back, 1 cm inside the wall; nothing stands out further than the block it was cut from (0.42 m), and no cloth hangs down over the slab's front

# ---------------------------------------------------------------- the three statues on the gable (309, 307, 308; pixels of 314)
STAT = dict(
    north_left=dict(sex=1, S=1.50, head=(565, 758), hair='bun', knee=V_, toe=(.1, -1, -.1), taper=.01, drop=.10, off=.030, soft=.034, pleat=(.66, .022, .12), neck=False, recess=0., leg=1.18, web=.09, sleeve=.55,      # long dress and mantle, cup lifted in her left hand, dagger low in the right
                    fr=dict(pelvis=(V_, (.03, 0, 1)), spine=(V_, (-.02, 0, 1)), chest=((.1, -1, 0), (0, .03, 1)), neck=((.2, -1, 0), (0, 0, 1)), head=((.3, -1, -.05), (0, 0, 1))),
                    legs={-1: ((548, 1035, .02), (548, 1128, .03)), 1: ((600, 1028, -.14), (598, 1126, -.02))}, arms={1: ((618, 872, -.30), (645, 905)), -1: ((475, 950, -.15), (500, 900))}),
    north_right=dict(sex=1, S=1.45, head=(3275, 792), hair='curls', knee=V_, toe=(-.1, -1, -.1), taper=.01, drop=.10, off=.028, soft=.034, pleat=(1.10, .020, .11), neck=False, recess=0., leg=1.18, web=.09,      # belted dress with overfold, mask at her left shoulder, wreath low in the right hand
                     fr=dict(pelvis=(V_, (-.04, 0, 1)), spine=(V_, (0, 0, 1)), chest=((-.1, -1, 0), (.03, 0, 1)), neck=((-.4, -1, 0), (0, 0, 1)), head=((-.7, -.7, .1), (0, 0, 1))),
                     legs={-1: ((3255, 1060, 0.), (3250, 1140, .03)), 1: ((3307, 1050, -.16), (3317, 1140, -.05))}, arms={-1: ((3242, 980, -.10), (3225, 940)), 1: ((3345, 840, -.15), (3370, 920))}),
    north_apex=dict(sex=0, S=1.56, head=(1923, 266), hair='long', knee=V_, toe=(.25, -1, -.1), hose=True, off=.034, soft=.060,      # Gil Vicente: doublet, puffed breeches, hose, cloak behind; a rolled paper in the right hand, left hand on the hip
                    fr=dict(pelvis=(V_, (.03, 0, 1)), spine=(V_, (-.02, 0, 1)), chest=(V_, (0, 0, 1)), neck=(V_, (0, 0, 1)), head=((.1, -1, 0), (0, 0, 1))),
                    legs={-1: ((1905, 545, 0.), (1925, 645, .02)), 1: ((1970, 540, -.08), (2000, 640, -.06))}, arms={-1: ((1850, 436, -.28), (1845, 400)), 1: ((1980, 447, -.05), (2022, 405), dict(hand=(-.6, -.3, -.7), palm=(-.5, .3, .2)))}))

def statue(name, h, crop=None, bare=False):
    F = STAT[name]; c = cam(name); T = TALL[name]; b = figures.Sculpt(V(-.80, -.62, -.02), V(.80, .55, T + .14), h, 1., crop); b.plain = b.fish = (np.zeros((0, 3)), np.zeros((0, 4), int)); b.fold = (0., 0., 0.)
    M, J, rep = posed(F, c); b.report = {name: rep}; b.land = {name: {k: J[k] for k in ('hc', 'handL', 'handR', 'shinL', 'shinR', 'footL', 'footR')}}
    for vv, ff in M: b.f.solid(vv, ff, .006, .10)      # distances known to 10 cm: the cloth is grown from them
    b.f.add(slab((-.40, -.30, -.03), (.40, .30, .055), .012), .004); cloth(b.f, J, F, () if bare else folds(c, name, -.15)); K = Kit(b.f, c)
    if not bare: WEAR[name](b, K, J, F)
    X, Y, Z = grid(b.f); b.f.d = np.maximum(b.f.d, -Z).astype(F4); return b

def wear_left(b, K, J, F):
    """Cup and dagger; the mantle's end hanging from her left forearm."""
    y = J['handL'][1] - .02; K.bar([(620, 872), (620, 848)], y, [.035, .022], k=.004); K.ball((620, 842), y, (.165, .165, .028), k=.004); K.ball((620, 876), y, (.06, .06, .02), k=.004)      # stem, shallow bowl, foot
    y = J['handR'][1] - .02; K.bar([(470, 940), (478, 962), (492, 1008)], y, [.03, .034, .006], [.016, .014, .004], k=.004); K.bar([(462, 958), (490, 950)], y, .014, k=.004)      # grip, blade point down, guard
    K.bar([(626, 846), (644, 900), (650, 965), (644, 1040)], J['upperL'][1] + .02, [.06, .10, .12, .07], [.04, .04, .035, .02], k=.05, disp=strings(.07, .008))
def wear_right(b, K, J, F):
    """Mask held at her left shoulder with its cloth hanging; wreath in the low right hand; the ribbon plume in her hair."""
    y = J['handL'][1] - .03; K.ball((3338, 875), y, (.125, .07, .17), k=.01); K.ball((3338, 893), y - .05, (.04, .03, .03), k=.004, sub=True); K.bar([(3352, 900), (3362, 960), (3360, 1020), (3352, 1048)], y + .08, [.06, .09, .09, .04], [.03, .03, .028, .018], k=.03, disp=strings(.06, .007))
    y = J['handR'][1] - .01
    for a in np.arange(14) * (2 * np.pi / 14): K.ball((3247 + 22 * math.cos(a), 1005 + 22 * math.sin(a)), y, (.05, .035, .05), k=.012)
    K.bar([(3290, 800), (3303, 788), (3312, 795), (3318, 812)], J['hc'][1] + .05, [.03, .04, .035, .02], k=.01)
def wear_apex(b, K, J, F):
    """Roll of paper, cloak from both shoulders down the back, collar, beard, the lyre at his right foot, the block behind his legs."""
    S = F['S']; y = J['handR'][1] - .01; K.bar([(1814, 446), (1884, 440)], y, .042, .042, k=.004)
    sh = (J['upperL'] + J['upperR']) / 2; yb = sh[1] + .10 * S; K.f.add(tube([V(sh[0], yb, sh[2] + .02), V(sh[0], yb + .05, sh[2] - .7), V(sh[0], yb + .05, sh[2] - 1.30)], [.44, .56, .58], [.06, .07, .06], V(0, 1, 0), 6), .03)      # the cloak: one hanging sheet behind him, wider below
    for t in 'LR': K.f.add(ell(J['upper' + t] + V(0, .02, .0), V(.10, .10, .085) * S), .03)      # shoulder wings of the doublet
    K.f.add(ell(J['neck'] + V(0, -.02 * S, .0), V(.12, .11, .035) * S), .01); K.f.add(ell(J['hc'] + J['Rhead'] @ V(0, -.080, -.122) * S, V(.048, .022, .034) * S, J['Rhead']), .014)      # flat collar; short beard
    K.f.add(slab((J['footL'][0] - .28, .02, -.02), (J['footL'][0] + .02, .30, .78), .05), .03)      # the block behind his legs
    yl = -.12
    for pts in ([(1868, 652), (1850, 625), (1856, 590), (1866, 568)], [(1872, 652), (1898, 630), (1894, 592), (1898, 570)]): K.bar(pts, yl, [.03, .028, .024, .02], k=.006)
    K.bar([(1860, 575), (1902, 576)], yl, .018); K.box((1868, 578), (1892, 650), yl - .012, yl + .012, disp=strings(.028, .004)); K.box((1860, 648), (1900, 660), yl - .05, yl + .05, .01)
WEAR = dict(north_left=wear_left, north_right=wear_right, north_apex=wear_apex)
def north_left(h=.006, crop=None, bare=False, like=None): return statue('north_left', h, crop, bare)
def north_right(h=.006, crop=None, bare=False, like=None): return statue('north_right', h, crop, bare)
def north_apex(h=.006, crop=None, bare=False, like=None): return statue('north_apex', h, crop, bare)

# ---------------------------------------------------------------- stone
SIZE = {'north_tympanum': (.006, 11000, 2048), 'north_apex': (.006, 7000, 1024), 'north_left': (.006, 7000, 1024), 'north_right': (.006, 7000, 1024)}      # voxel m, triangles, texture px
def patina(name, ao, mid, line, e60, e130, up, n1, n2, st, n3, st2, z, x, y, fold):
    """The theatre's own lioz as parts/north paints it (skin.lioz: linear mean .675 .616 .534), aged by where the figure stands. Masks as tex.patina gets them, baked by run(): occlusion within
    about 45, 10 and 3 cm, z = height as a share of the figure, x and y -1 to 1 across it. The light darkens the hollows by itself: nothing here paints occlusion a second time.
    Relief (under the cornice, 314): the wall's tone, almost clean; a thin grey film in the hollows, a little dark growth on top of the ground slab and in the deepest corners (under 2 % of it).
    Roof statues (307 to 309): rain-washed tops, upright grey streaks down every steep face, darker patches on the side away from the sun (east and back), moderate black crust only under cape, arms and skirt."""
    import tex
    ss = lambda a, b, q: np.clip((q - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((q - a) / (b - a), 0, 1)); g = lambda q: np.clip((q - .5) / .14, -2.5, 2.5); lerp = lambda a, b, t: a + (b - a) * t; C = lambda *c: np.array(c, 'f4')
    big, sm, grain, fleck, s1, s2, m14 = g(n1), g(n2), g(e60), g(e130), g(st), g(st2), g(n3)
    col = lerp(C(.700, .640, .556), C(.655, .598, .520), ss(-.6, .9, big)[..., None]); col = lerp(col, C(.690, .612, .520), (ss(.1, 1.2, m14) * .35)[..., None]); col = col * (1 + .035 * sm + .035 * grain)[..., None]
    col = lerp(col, C(.40, .36, .32), (ss(1.4, 2.0, fleck) * .30)[..., None])      # small pits of the shell limestone
    top = ss(.70, .93, up); under = ss(.42, .20, up); steep = 1 - top; wash = top * ss(.55, .9, ao)
    if name == 'north_tympanum':
        col = col * (1 - (.13 * ss(.75, .25, mid) + .06 * ss(.55, .1, ao)) * (1 - .4 * wash))[..., None]
        crust = .55 * top * ss(.11, .07, z) * ss(.2, 1.3, big + .6 * sm + .5 * grain) + .5 * ss(.10, .01, ao) * ss(.22, .04, mid) * ss(-.5, .8, grain + sm)
    else:
        ny = tex.EXTRA.get('ny', np.zeros_like(ao)); away = ss(-.25, .65, .55 * x + .45 * ny + .25 * big)
        col = col * (1 + .05 * wash - .20 * steep * ss(-.1, 1.3, s1 + .6 * s2) - .10 * ss(.7, .2, mid))[..., None]; col = col * (1 - (.24 * away * ss(-.4, .9, m14 + .7 * sm))[..., None] * C(.9, 1., 1.12))
        crust = (.75 * under * ss(.50, .15, ao) + .45 * ss(.14, .02, ao)) * ss(-.9, .6, grain + .6 * sm)
    col = lerp(col, C(.075, .070, .066) * (1 + .25 * grain)[..., None], np.clip(crust, 0, .9)[..., None]); patina.crust = crust
    return np.clip(col, 0, 1), np.clip(.88 + .05 * crust - .03 * wash, .5, 1), np.zeros_like(ao)

def shares(name):
    """Without Blender: paints the saved masks of the last bake at half size, prints the mean colour and the crust's share of the surface, writes cache/theatre_look/paint_<name>.png."""
    import tex
    m = np.load(HERE / 'cache/masks' / f'{name}.npz'); ch = lambda k: np.moveaxis(m[k][::2, ::2].astype('f4') / 255, -1, 0); o, a, b, c, d = (ch(k) for k in 'oabcd'); tex.EXTRA['ny'] = d[2] * 2 - 1
    used = (m['o'][::2, ::2].sum(-1) > 0) | (m['c'][::2, ::2, 2] > 0); col = patina(name, *o, *a, *b, c[0], c[1], c[2] * 2, d[0] * 2 - 1, d[1] * 2 - 1, (0, 0, 0))[0]; sr = np.where(col < .0031308, col * 12.92, 1.055 * col ** (1 / 2.4) - .055)
    print(name, 'mean linear', col[used].mean(0).round(3), 'sRGB', (sr[used].mean(0) * 255).round(), 'crust share', round(float((patina.crust[used] > .5).mean()), 4)); png(LOOK / f'paint_{name}.png', np.dstack([(sr * 255).astype(np.uint8), np.full(sr.shape[:2], 255, np.uint8)]))

def run(name):
    """Blender: one figure from its field to the files other parts read (sculpt.run for big stone: the field's own mesh is the fine one, nothing is remeshed at 2 mm; occlusion distances grow
    with the figure; positions are baked as shares of the figure's box; the relief's hidden back is left out). Writes cache/<name>.npz, tex/<name>{,_n,_orm}.webp, cache/masks/<name>.npz."""
    import os, time, geo, sculpt
    h, tris, px = SIZE[name]; t0 = time.time(); fig = globals()[name](h); v, q = fig.mesh(); rel = name == 'north_tympanum'; sc = 1.4 if rel else TALL[name] / 1.65; lo_, hi_ = v.min(0), v.max(0); del fig
    print(name, 'sculpted', len(q), 'quads', round(time.time() - t0, 1), 's', flush=True); bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    def ob(nm, v, q):
        me = bpy.data.meshes.new(nm); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.astype('i4').ravel())
        me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, q.shape[1], dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(q)); o = bpy.data.objects.new(nm, me); s.collection.objects.link(o); return o
    hi = ob('hi', v, q); lo = ob('lo', v, q); bpy.ops.object.select_all(action='DESELECT'); lo.select_set(True); bpy.context.view_layer.objects.active = lo
    if rel:      # the fine mesh gets the wall behind it (it shades the hollows); the game mesh loses its flat back, which lies inside the wall
        wall = ob('wall', np.array([(-6, .0125, -.5), (6, .0125, -.5), (6, .0125, 3), (-6, .0125, 3)], 'f4'), np.array([[0, 1, 2, 3]]))
    m = lo.modifiers.new('d', 'DECIMATE'); m.ratio = min(1., tris / (2 * len(q))); bpy.ops.object.modifier_apply(modifier='d')
    if rel:
        import bmesh
        bm = bmesh.new(); bm.from_mesh(lo.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(x.co.y > .008 for x in f.verts)], context='FACES'); bm.to_mesh(lo.data); bm.free()
    sculpt.unwrap(lo); print('decimated to', len(lo.data.polygons), 'triangles and unwrapped', round(time.time() - t0, 1), 's', flush=True)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 4; bk = s.render.bake; bk.cage_extrusion = .025 * sc; bk.max_ray_distance = .07 * sc      # the game mesh is coarse (8 cm edges): it lies up to a few cm off the fine one; bk.margin = 8
    ml = bpy.data.materials.new('lo'); ml.use_nodes = True; lo.data.materials.append(ml); tn = ml.node_tree.nodes.new('ShaderNodeTexImage'); ml.node_tree.nodes.active = tn
    mh = bpy.data.materials.new('hi'); mh.use_nodes = True; hi.data.materials.append(mh); nt = mh.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    if rel: wall.data.materials.append(mh)
    out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); L(em.outputs[0], out.inputs[0]); comb = N('ShaderNodeCombineColor'); L(comb.outputs[0], em.inputs['Color']); geom = N('ShaderNodeNewGeometry'); co = N('ShaderNodeTexCoord')
    def math_(op, a, b, c=None):
        n = N('ShaderNodeMath'); n.operation = op
        for i, x in enumerate((a, b, c)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L(x, n.inputs[i])
        return n.outputs[0]
    def noise(scale, detail, stretch=(1, 1, 1)):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L(co.outputs['Object'], mp.inputs['Vector']); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail; L(mp.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    sep = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Normal'], sep.inputs[0]); pos = N('ShaderNodeSeparateXYZ'); L(geom.outputs['Position'], pos.inputs[0])
    def occ(dist): n = N('ShaderNodeAmbientOcclusion'); n.samples = 16; n.inputs['Distance'].default_value = dist; return n.outputs['AO']
    share = lambda i, half=1.: math_('MULTIPLY_ADD', pos.outputs['XYZ'[i]], float(half / (hi_[i] - lo_[i])), float(-half * lo_[i] / (hi_[i] - lo_[i])))
    passes = {'o': (occ(.3 * sc), occ(.07 * sc), occ(.018 * sc)), 'a': (noise(60, 2), noise(130, 2), math_('MULTIPLY_ADD', sep.outputs['Z'], .5, .5)), 'b': (noise(2.2, 4), noise(22, 3), noise(1, 1, (18, 18, 1.2))),
              'c': (noise(7, 5), noise(1, 1, (45, 45, 2.2)), share(2, .5)), 'd': (share(0), share(1), math_('MULTIPLY_ADD', sep.outputs['Y'], .5, .5))}
    bpy.ops.object.select_all(action='DESELECT'); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo; got = {}
    if rel: wall.select_set(True)
    def bake(key, kind):
        img = bpy.data.images.new(key, px, px, alpha=False); img.colorspace_settings.name = 'Non-Color'; tn.image = img
        bpy.ops.object.bake(type=kind) if kind != 'NORMAL' else bpy.ops.object.bake(type='NORMAL', normal_space='TANGENT')
        a = np.empty(px * px * 4, 'f4'); img.pixels.foreach_get(a); got[key] = a.reshape(px, px, 4)[::-1, :, :3].copy(); bpy.data.images.remove(img); print('baked', key, round(time.time() - t0, 1), 's', flush=True)
    s.world = bpy.data.worlds.new('w'); bk.use_selected_to_active = True; bake('n', 'NORMAL')
    for key, ch in passes.items():
        for i, c in zip(range(3), ch):
            for l in list(comb.inputs[i].links): nt.links.remove(l)
            L(c, comb.inputs[i])
        bake(key, 'EMIT')
    got['n'][got['n'][..., 2] < .5] = (.5, .5, 1); got = {k: np.round(np.clip(a, 0, 1) * 255).astype('u1') for k, a in got.items()}; (geo.CACHE / 'masks').mkdir(parents=True, exist_ok=True)
    np.savez_compressed(geo.CACHE / 'masks' / f'{name}.npz', fold=(0., 0., 0.), **got); sculpt.paint(name, got, (0., 0., 0.))
    md = lo.data; md.calc_loop_triangles(); n = len(md.loop_triangles); vv = np.empty(len(md.vertices) * 3, 'f4'); md.vertices.foreach_get('co', vv); ti = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('vertices', ti); tl = np.empty(n * 3, 'i4'); md.loop_triangles.foreach_get('loops', tl)
    uv = np.empty(len(md.loops) * 2, 'f4'); md.uv_layers[0].uv.foreach_get('vector', uv); tmp = geo.CACHE / f'.{name}.tmp.npz'
    bad = sculpt.clash(uv.reshape(-1, 2)[tl].reshape(-1, 3, 2), vv.reshape(-1, 3)[ti.reshape(-1, 3)].mean(1)); print('triangles that share their texture with another place:', int(bad.sum()), flush=True)
    np.savez_compressed(tmp, v=vv.reshape(-1, 3), f=ti.reshape(-1, 3), uv=uv.reshape(-1, 2)[tl].reshape(-1, 3, 2)); os.replace(tmp, geo.CACHE / f'{name}.npz')
    print('DONE', name, n, 'triangles', round(sum((geo.TEX / f'{name}{x}.webp').stat().st_size for x in ('', '_n', '_orm')) / 1e6 + (geo.CACHE / f'{name}.npz').stat().st_size / 1e6, 2), 'MB', round(time.time() - t0, 1), 's', flush=True)

# ---------------------------------------------------------------- test scene
SHOTS = dict(square='--pos=0.8,66,1.7 --look=0.8,94.4,15.6 --mm 50 --res 1280x853 --ev 1', p314='--pos=-0.698,43.387,1.7 --look=1.3,94.35,15.5 --mm 175 --res 1280x606 --ev 1',      # from the square; the part 1070,560 to 2970,1460 of 314 through its own standpoint
             left='--pos=-22,62,1.7 --look=0.8,94.4,16.4 --mm 85 --res 1280x853 --ev 1', right='--pos=24,62,1.7 --look=0.8,94.4,16.4 --mm 85 --res 1280x853 --ev 1')      # the gable fills the frame
def test():
    """parts/statues/test_theatre/part.blend: the four at their real places on plain stand-ins of the gable wall, its cornices and the statue blocks (tools/render.py --parts statues/test_theatre)."""
    import geo
    bpy.ops.wm.read_factory_settings(use_empty=True); coll = bpy.data.collections.new('statues_test_theatre'); bpy.context.scene.collection.children.link(coll); stone = geo.material('standin', color=(.56, .55, .54), rough=.9)
    def prism(nm, xz, y0, y1): n = len(xz); v = np.array([(x, y, z) for y in (y0, y1) for x, z in xz], 'f4'); f = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; geo.obj(nm, geo.mesh(nm, [dict(v=v, f=[x for x in f if len(x) == 4], uv=np.zeros((len([x for x in f if len(x) == 4]), 4, 2)))]), coll, stone)
    prism('wall', [(-8.5, 11.5), (10., 11.5), (10., 13.85), (-8.5, 13.85)], 93.5, 94.36); prism('cornice', [(-8.5, 13.73), (10., 13.73), (10., 14.2), (-8.5, 14.2)], 93.46, 94.4)
    for g in (-1, 1): prism(f'rake{g}', [(.76 + g * 9.2, 14.2), (.76 + g * 8.0, 14.2), (.76, 17.3), (.76, 17.75)], 93.46, 94.5); prism(f'gable{g}', [(.76 + g * 8.2, 14.2), (.76, 14.2), (.76, 17.4), (.76 + g * .01, 17.4)], 94.36, 94.6)
    for name, (x, y, z) in PLACE.items():
        if name != 'north_tympanum': prism('block_' + name, [(x - .5, z - 1.2), (x + .5, z - 1.2), (x + .5, z), (x - .5, z)], y - .4, y + .4)
        if not (geo.CACHE / f'{name}.npz').exists(): continue
        d = np.load(geo.CACHE / f'{name}.npz'); me = geo.mesh(name, [dict(v=d['v'], f=d['f'], uv=d['uv'])], sharp=180); me.materials.append(geo.material(name, *(geo.load_tex(name + k, not k) for k in ('', '_n', '_orm')))); geo.obj(name, me, coll, loc=(x, y, z))
    (HERE / 'test_theatre').mkdir(exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'test_theatre' / 'part.blend'), relative_remap=True)

# ---------------------------------------------------------------- clay pictures without Blender
def views(name):
    """name -> (camera in the figure's frame, pixel box, scale): 'photo' is 314's own camera and pixels (so the picture lies on a crop of the photo), the others look from the square."""
    o = np.asarray(PLACE[name]); rel = name == 'north_tympanum'; mid = V(0, -.2, 1.1 if rel else TALL.get(name, 2.5) / 2)
    box = (1040, 920, 2900, 1350) if rel else {'north_apex': (1700, 200, 2200, 720), 'north_left': (380, 700, 780, 1200), 'north_right': (3080, 740, 3480, 1220)}[name]
    return dict(photo=(cam(name), box, 1. if rel else 2.), tele=(aimed(V(.8, 56, 1.7) - o, mid, 7200 if rel else 16000, 1900, 700 if rel else 1900), (0, 0, 1900, 700 if rel else 1900), 1.),
                eye=(aimed(V(.8, 56, 1.7) - o, mid, 1778, 1280, 853), (0, 0, 1280, 853), 1.), side=(aimed(V(30, 62, 1.7) - o, mid, 7200 if rel else 16000, 1900, 800 if rel else 1900), (0, 0, 1900, 800 if rel else 1900), 1.))

def look(name, h, want):
    b = globals()[name](h); v, q = b.mesh(); LOOK.mkdir(parents=True, exist_ok=True); Vw = views(name); c = cam(name)
    print('BOX', v.min(0).round(3), v.max(0).round(3), len(q), 'quads')
    for key, rep in getattr(b, 'report', {}).items(): print(key, rep)
    for key in want:      # a view's name, or photo:x0:y0:x1:y1:scale = a part of 314 enlarged
        cm, box, k = Vw[key] if key in Vw else (c, tuple(float(x) for x in key.split(':')[1:5]), float(key.split(':')[5])); png(LOOK / f"{name}_{key.replace(':', '_')}.png", draw(v, q, cm, box, k))
    (LOOK / f'{name}_marks.json').write_text(json.dumps({f: {k: pix(c, p)[0, :2].round(1).tolist() for k, p in L.items()} for f, L in getattr(b, 'land', {}).items()}))

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    if a[0] == 'rest': rest()
    elif a[0] == 'fit': fit()
    elif a[0] == 'look': look(a[1], float(a[2]) / 1000, a[3].split(','))
    elif a[0] == 'shares': [shares(n) for n in a[1:] or SIZE]
    elif a[0] in ('all', 'paint', 'shots'):      # one queue job. all: bake every figure named (or all four); paint: only paint them again from the saved masks (after tuning patina); then always the test scene and its pictures cache/theatre_look/r_<view>.png
        import runpy, traceback, sculpt
        for name in list(SIZE) if a[0] != 'shots' else ():      # all: every other figure that was baked before is painted again, so one patina covers all four
            try: run(name) if a[0] == 'all' and name in (a[1:] or SIZE) else sculpt.repaint(name)
            except Exception: traceback.print_exc(); print('FAILED', name, flush=True)      # the others are still made
        test()
        for key, args in SHOTS.items():      # render.py takes the render lock and keeps it in its globals: close it, or the next picture waits for this process's own lock for ever and every other session's render behind it
            sys.argv = ['blender', '--', '--parts', 'statues/test_theatre', '--out', str(LOOK / f'r_{key}.png'), *args.split()]; runpy.run_path(str(HERE.parents[1] / 'tools/render.py'), run_name='__main__')['lock'].close()
    elif a[0] == 'unstick':      # ends a job of ours that hangs before a picture (the lock above), wherever slot.py runs this
        import subprocess; print('UNSTICK', subprocess.run(['pkill', '-f', 'Blender.*theatre.py -- (all|paint|shots)']).returncode, flush=True)
