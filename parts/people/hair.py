# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Hair: a cap close to the skull that follows our own hairline, plus alpha strand cards (hairline, loose wisps, ponytail).
All hair uses the right-hand strip of the person's atlas (u 0.8..1): rows v 0.30..1.0 are strands, root at the top,
thinning into wisps below v 0.55. The strip's pictures are made by texture() with numpy, no baking.
Built in the pose (static): long hair hangs by gravity there."""
import math
import bmesh, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import body as B

U0, U1, V_TIP, V_FADE, V_ROOT = 0.80, 1.0, 0.30, 0.55, 1.0
# hairline: height angle (degrees above the skull centre's horizon) by angle round the head (0 front, 90 side, 180 back)
LINE = {'low': [(0, 22), (35, 24), (58, 19), (70, 0), (80, -2), (88, 13), (104, 13), (118, -12), (140, -26), (180, -30)],
        'receding': [(0, 35), (30, 42), (52, 33), (68, 6), (80, 4), (88, 16), (104, 16), (118, -8), (140, -20), (180, -24)]}


def _strip(pts_l, pts_r, v0, v1, u0, u1):
    """Quad strip between two polylines with UVs; returns verts, faces, uvs (per vertex)."""
    n = len(pts_l); V = []; UV = []
    for i in range(n):
        t = i / (n - 1); V += [pts_l[i], pts_r[i]]; UV += [(u0, v0 + (v1 - v0) * t), (u1, v0 + (v1 - v0) * t)]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
    return V, F, UV


class _Mesh:
    def __init__(self): self.v, self.f, self.uv, self.card = [], [], [], []
    def add(self, V, F, UV, card=0):
        o = len(self.v); self.v += [tuple(p) for p in V]; self.f += [tuple(i + o for i in f) for f in F]; self.uv += list(UV); self.card += [card] * len(F)
    def object(self, name):
        me = bpy.data.meshes.new(name); me.from_pydata(self.v, [], self.f); me.update()
        uv = me.uv_layers.new(name='atlas')
        for l in me.loops: uv.data[l.index].uv = self.uv[l.vertex_index]
        for p in me.polygons: p.use_smooth = True
        me.attributes.new('card', 'INT', 'FACE').data.foreach_set('value', self.card)       # 1 = alpha strand card (clay renders leave them out)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def build(body, eyes, arm, k, colliders, rng):
    """k: cast 'hair' dict. colliders: posed objects long hair must lie on (jacket, body). Call at the posed frame.
    Returns the hair object (world space, posed) and marks body faces under the hair in face attribute 'bald'=0."""
    ev = B.co(eyes); C = (ev.min(0) + ev.max(0)) / 2 + (0, 0.088, 0.022); v = B.co(body)
    pb = arm.pose.bones['head']; M = np.array(arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted())
    X = lambda p: np.asarray(p) @ M[:3, :3].T + M[:3, 3]; Xd = lambda d: np.asarray(d) @ M[:3, :3].T
    m = _Mesh()
    # flow: strands run from the hairline to a pole (the tie at the nape, or the crown whorl for short hair)
    pole = np.array(k['pole']); pole = pole / np.linalg.norm(pole)
    ref = np.cross(pole, (1, 0, 0)); ref /= np.linalg.norm(ref); ref2 = np.cross(pole, ref)
    # the cap: its own even grid in the flow's coordinates (the skull's own faces are 2 to 3 cm: a cap cut from them left temples and nape bare).
    # Rows run from the tie (or whorl) outwards, columns round it; every point is found on the skin by a ray from the skull's centre.
    reg, _, faces = B.face_info(body)
    rest = BVHTree.FromPolygons([Vector(p) for p in v], faces)
    xs, ys = zip(*LINE[k['line']]); wob_rng = np.random.default_rng(k.get('seed', 1)); wob = wob_rng.normal(0, 0.8, 37)
    def inside_deg(d):       # degrees inside the hairline for a direction from the centre
        ph = math.degrees(math.atan2(d[0], -d[1])); th = math.degrees(math.asin(max(-1, min(1, d[2]))))
        return th - np.interp(abs(ph), xs, ys) - np.interp(ph % 360, np.linspace(0, 360, 37), wob)
    NA, NB = 30, 44; alphas = np.linspace(3, 178, NA); betas = np.linspace(-np.pi, np.pi, NB + 1)
    grid = {}; CV, CF, CUV = [], [], []; edge = k.get('edge', 7.0)      # the cap runs `edge` degrees past the hairline and thins out into strands there
    for i, al_ in enumerate(alphas):
        for j, be_ in enumerate(betas):
            d = pole * math.cos(math.radians(al_)) + (ref * math.cos(be_) + ref2 * math.sin(be_)) * math.sin(math.radians(al_))
            sdeg = inside_deg(d)
            if sdeg < -edge - 4: continue
            loc, no, fi, _ = rest.ray_cast(Vector(C + d * 0.3), Vector(-d))
            if loc is None or reg[fi] != B.REGIONS.index('head'): continue
            w = np.clip((sdeg + edge) / 22, 0, 1); w = w * w * (3 - 2 * w)
            lump = 1 + k.get('lump', 0.3) * (math.sin(be_ * 7 + 1.3) * math.sin(be_ * 17 + 0.4) + 0.5 * math.sin(be_ * 31 + al_ * 0.05))
            th_ = 0.0010 + k['thick'] * w * lump * (1 + k.get('crown', 0) * max(0.0, math.sin(math.radians(al_))) + k.get('gather', 0) * max(0.0, 1 - al_ / 110) ** 1.5)
            u = U0 + (U1 - U0) * (j / NB) * 0.999
            t = np.clip((sdeg + edge) / (edge + 5), 0, 1)        # 0 at the cap's outer edge, 1 a little inside the hairline
            vv = (V_TIP + 0.01 + (V_FADE + 0.12 - V_TIP) * t) if t < 1 else V_ROOT - (V_ROOT - 0.70) * (1 - al_ / 178)
            grid[(i, j)] = len(CV); CV.append(X(np.array(loc) + np.array(no) * th_)); CUV.append((u, vv))
    for i in range(NA - 1):
        for j in range(NB):
            q = [grid.get(c) for c in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            if None not in q: CF.append(tuple(q))
    m.add(CV, CF, CUV)
    s_body = np.array([inside_deg((p - C) / np.linalg.norm(p - C)) for p in v])
    bald = np.ones(len(faces), 'i')
    for fi, f in enumerate(faces):
        if reg[fi] == B.REGIONS.index('head') and all(s_body[list(f)] > 10): bald[fi] = 0       # scalp well inside the hair is not kept
    a = body.data.attributes.get('bald') or body.data.attributes.new('bald', 'INT', 'FACE'); a.data.foreach_set('value', bald)
    bvh_skin = BVHTree.FromPolygons([Vector(X(p)) for p in v], faces)
    def card(path, width, side, v0, v1, lift=0.0, taper=0.3):
        path = np.array(path); L, Rr = [], []; u = rng.uniform(U0 + 0.01, U1 - 0.05); uw = rng.uniform(0.02, 0.04)
        for i, p in enumerate(path):
            t = i / (len(path) - 1); wd = width * (1 - taper * t) / 2; L.append(p - side * wd); Rr.append(p + side * wd)
        m.add(*_strip(L, Rr, v0, v1, u, u + uw), card=1)
    # hairline: short cards lying on the scalp, sparse at the hairline and dense into the hair, so the edge is ragged
    for ph in np.arange(-178, 180, k.get('fringe_step', 5.0)):
        ph = ph + rng.uniform(-1.5, 1.5); th = np.interp(abs(ph), xs, ys)
        def on_scalp(th_, ph_, off):
            d = np.array([math.sin(math.radians(ph_)) * math.cos(math.radians(th_)), -math.cos(math.radians(ph_)) * math.cos(math.radians(th_)), math.sin(math.radians(th_))])
            loc, no, _, _ = bvh_skin.ray_cast(Vector(X(C + d * 0.3)), Vector(Xd(-d)))
            return None if loc is None else (np.array(loc) + np.array(no) * off, np.array(no))
        base = on_scalp(th - rng.uniform(1, 4), ph, 0.0015)
        if base is None: continue
        d0 = np.array([math.sin(math.radians(ph)), -math.cos(math.radians(ph)), 0]) * math.cos(math.radians(th)) + (0, 0, math.sin(math.radians(th)))
        to_pole = pole - d0 * (pole @ d0); to_pole /= np.linalg.norm(to_pole) + 1e-9
        pts = []
        for j in range(4):
            dj = d0 + to_pole * 0.11 * j * k.get('fringe_len', 1.0); dj /= np.linalg.norm(dj)
            loc, no, _, _ = bvh_skin.ray_cast(Vector(X(C + dj * 0.3)), Vector(Xd(-dj)))
            if loc is None: break
            pts.append(np.array(loc) + np.array(no) * (0.002 + (k['thick'] * 0.9 + 0.002) * min(1, j / 2)))
        if len(pts) < 4: continue
        side = np.cross(pts[1] - pts[0], base[1]); side /= np.linalg.norm(side)
        card(pts, rng.uniform(0.014, 0.024), side, V_TIP + 0.01, V_FADE + 0.06, taper=0.0)
    # locks: cards that follow the flow over the cap and lift off it towards their thin ends, so no outline is a smooth cap
    for _ in range(k.get('locks', 0)):
        ph = rng.uniform(-180, 180); th = np.interp(abs(ph), xs, ys) + rng.uniform(6, 70)
        if th > 88: continue
        d0 = np.array([math.sin(math.radians(ph)) * math.cos(math.radians(th)), -math.cos(math.radians(ph)) * math.cos(math.radians(th)), math.sin(math.radians(th))])
        to_pole = pole - d0 * (pole @ d0); nrm = np.linalg.norm(to_pole)
        if nrm < 0.25: continue
        to_pole /= nrm; pts = []; nos = []; step = rng.uniform(0.06, 0.10) * k.get('lock_len', 1.0); lift = rng.uniform(0.001, 0.005)
        for j in range(5):
            dj = d0 + to_pole * step * j; dj /= np.linalg.norm(dj)
            loc, no, _, _ = bvh_skin.ray_cast(Vector(X(C + dj * 0.3)), Vector(Xd(-dj)))
            if loc is None: break
            pts.append(np.array(loc) + np.array(no) * (k['thick'] * 1.15 + 0.002 + lift * (j / 4) ** 2)); nos.append(np.array(no))
        if len(pts) < 5: continue
        side = np.cross(pts[1] - pts[0], nos[0]); side /= np.linalg.norm(side)
        card(pts, rng.uniform(0.008, 0.015), side, V_FADE + 0.10, V_TIP + 0.01, taper=0.5)      # mostly in the thinning part of the picture: wisps, not tiles
    down = np.array([0, 0, -1.0])
    bvh_all = [BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()) for o in colliders]
    def hang(p, d, length, steps, stiff, clear):
        pts = [p.copy()]; d = d / np.linalg.norm(d)
        for i in range(steps):
            d = d + down * stiff; d /= np.linalg.norm(d); p = p + d * length / steps
            for bv in bvh_all + [bvh_skin]:
                hit = bv.find_nearest(Vector(p), 0.08)
                if hit[0] is not None:
                    q, no = np.array(hit[0]), np.array(hit[1]); sd = (p - q) @ no
                    if sd < clear: p = p + no * (clear - sd)
            pts.append(p.copy())
        return np.array(pts)
    if k.get('wisps'):
        for sg in (1, -1):
            for j in range(k['wisps']):
                ph = sg * (62 + 5 * j + rng.uniform(-2, 2)); th = np.interp(abs(ph), xs, ys) + 2
                d = np.array([math.sin(math.radians(ph)) * math.cos(math.radians(th)), -math.cos(math.radians(ph)) * math.cos(math.radians(th)), math.sin(math.radians(th))])
                loc, no, _, _ = bvh_skin.ray_cast(Vector(X(C + d * 0.3)), Vector(Xd(-d)))
                if loc is None: continue
                pts = hang(np.array(loc) + np.array(no) * 0.004, np.array(no) * 0.5 + down + Xd((0, -0.3, 0)), rng.uniform(0.07, 0.12), 6, 0.35, 0.005)
                side = np.cross(pts[1] - pts[0], np.array(no)); side /= np.linalg.norm(side)
                card(pts, rng.uniform(0.008, 0.014), side, V_FADE + 0.2, V_TIP, taper=0.5)
    if k.get('tail'):
        # ponytail: from the tie at the pole, hanging by gravity over collar and back; a core that fades out plus cards round it
        loc, no, _, _ = bvh_skin.ray_cast(Vector(X(C + pole * 0.3)), Vector(Xd(-pole)))
        T = np.array(loc) + np.array(no) * (k['thick'] + 0.004); no = np.array(no)
        spine = hang(T, no * 0.6 + down * 0.8, k['tail'], 9, 0.7, 0.014)      # leaves the tie backwards, then gravity wins quickly
        rad = np.interp(np.linspace(0, 1, len(spine)), [0, 0.12, 0.5, 0.85, 1], [0.016, 0.021, 0.024, 0.015, 0.004])
        NS = 7; rings = []
        for i, p in enumerate(spine):
            t = spine[min(i + 1, len(spine) - 1)] - spine[max(i - 1, 0)]; t /= np.linalg.norm(t)
            a = np.cross(t, (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(t, a)
            rings.append([p + (a * math.cos(q) * 0.75 + b * math.sin(q)) * rad[i] for q in np.linspace(0, 2 * np.pi, NS, endpoint=False)])
        for j in range(NS):
            L = [r[j] for r in rings]; Rr = [r[(j + 1) % NS] for r in rings]; u = U0 + 0.01 + (U1 - U0 - 0.03) * j / NS
            m.add(*_strip(L, Rr, 0.93, V_FADE - 0.1, u, u + (U1 - U0 - 0.03) / NS))
        for j in range(9):
            q = rng.uniform(0, 2 * np.pi); pts = []; spread = rng.uniform(0.9, 1.6)
            for i, p in enumerate(spine):
                t = spine[min(i + 1, len(spine) - 1)] - spine[max(i - 1, 0)]; t /= np.linalg.norm(t)
                a = np.cross(t, (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(t, a)
                pts.append(p + (a * math.cos(q) * 0.75 + b * math.sin(q)) * (rad[i] * 1.12 + 0.002) * (1 + (spread - 1) * i / len(spine)))
            pts.append(pts[-1] + (pts[-1] - pts[-2]) * rng.uniform(0.5, 1.5))
            side = np.cross(pts[2] - pts[1], pts[1] - spine[1]); side /= np.linalg.norm(side)
            card(pts, rng.uniform(0.018, 0.028), side, 0.9, V_TIP, taper=0.6)
    ob = m.object('hair'); ob['hair'] = 1
    return ob


def texture(k, size, rng):
    """The strip's pictures for a size x size atlas: base colour RGBA (linear), tangent normal, roughness; arrays (h, w, c), row 0 = v 0."""
    w = int(round((U1 - U0) * size)); h = size
    x = np.arange(w)
    def smooth(a, r):
        ker = np.exp(-np.linspace(-2, 2, 2 * r + 1) ** 2); return np.convolve(np.pad(a, r, mode='wrap'), ker / ker.sum(), 'valid')
    streak = smooth(rng.normal(0, 1, w), 1) * 0.6 + smooth(rng.normal(0, 1, w), 4) * 1.0 + smooth(rng.normal(0, 1, w), 12) * 0.6
    streak = (streak - streak.min()) / np.ptp(streak)
    vv = (np.arange(h) + 0.5) / h
    # waviness: strands drift sideways a little along their length
    shift = (np.sin(vv * 17 + 1.0) * 1.5 + np.sin(vv * 41) * 0.7).astype(int)
    S = np.stack([np.roll(streak, s) for s in shift])                                     # (h, w)
    dark, light = np.array(k['colour']), np.array(k['light'])
    grey = rng.random(w) < k.get('grey', 0); gs = np.stack([np.roll(grey, s) for s in shift])
    col = dark + (light - dark) * (S[..., None] ** 1.5)
    if k.get('grey'): col = np.where(gs[..., None], np.array(k.get('grey_colour', (0.55, 0.55, 0.56))) * (0.7 + 0.5 * S[..., None]), col)
    root = np.clip((vv - 0.93) / 0.07, 0, 1)[:, None, None]; col = col * (1 - 0.35 * root)      # darker at the roots
    # alpha: solid above V_FADE, then strands end clump by clump
    r = rng.random(w); clump = smooth(rng.random(w), 5); clump = (clump - clump.min()) / np.ptp(clump)
    end = V_TIP + (V_FADE - V_TIP) * np.clip(0.75 * clump + 0.45 * r - 0.1, 0, 1)             # where each strand stops
    A = np.clip((vv[:, None] - np.stack([np.roll(end, s) for s in shift])) * h / 6, 0, 1)
    A[vv < V_TIP] = 0
    N = np.zeros((h, w, 3)); dS = np.gradient(S, axis=1) * k.get('bump', 2.5)
    N[..., 0] = -dS; N[..., 2] = 1; N /= np.linalg.norm(N, axis=2)[..., None]
    R = (k.get('rough', 0.5) + 0.2 * (1 - S))[..., None]
    return np.dstack([col, A[..., None]]), N * 0.5 + 0.5, np.clip(R, 0, 1)
