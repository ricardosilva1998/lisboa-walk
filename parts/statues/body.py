# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Posable people from the CC0 Human Base Meshes pack in assets/ (read there, never copied or changed). Runs inside Blender.
A Body appends one realistic body, finds its joints from the pack's face sets, lets Blender weight the skin to a flat set of
bones, and hands back the reshaped, posed skin as numpy arrays. Life size, metres, facing -Y, +X is the figure's left, Z up.
Posing is absolute: every bone gets a rotation G (rest to posed, in figure axes); a bone without one follows its parent."""
import math, pathlib
import numpy as np
try: import bpy; from mathutils import Matrix
except ImportError: bpy = None      # outside Blender (quick.py): body(sex, frozen=file) hands back the skin a Blender run left in that file
from sdf import unit, smooth, V

PACK = pathlib.Path(__file__).resolve().parents[2] / 'assets/human-base-meshes/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend'
# face sets of the pack's realistic bodies; side 1 is the figure's left (+X)
CHEST, HEAD, PELVIS, BELLY = 1, 17, 18, 19
UPPER, FORE, PALM = {1: 21, -1: 20}, {1: 12, -1: 11}, {1: 9, -1: 10}
THIGH, SHIN, FOOT = {1: 24, -1: 23}, {1: 15, -1: 16}, {1: 14, -1: 13}
FINGER = {1: dict(thumb=80, index=76, middle=72, ring=68, little=64), -1: dict(thumb=84, index=88, middle=92, ring=96, little=100)}
SIDE = {1: 'L', -1: 'R'}

def rot(axis, a):
    x, y, z = unit(axis); K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K
def swing(a, b):
    """Smallest rotation that turns direction a into b."""
    a, b = unit(a), unit(b); ax = np.cross(a, b); n = np.linalg.norm(ax); return np.eye(3) if n < 1e-9 else rot(ax, math.atan2(n, a @ b))
def twist(d, a, b):
    """Signed angle about d from a to b."""
    d = unit(d); a = unit(a - d * (a @ d)); b = unit(b - d * (b @ d)); return math.atan2(np.cross(a, b) @ d, a @ b)
def basis(d, p): d = unit(d); p = unit(p - d * (p @ d)); return np.stack([d, p, np.cross(d, p)], 1)
def ik(a, c, l1, l2, pole):
    """Middle joint of a two-bone limb from a to c (c is pulled in if out of reach), bent towards pole."""
    d = c - a; n = np.linalg.norm(d); u = d / n; n = min(n, (l1 + l2) * .995); c = a + u * n
    x = (l1 * l1 - l2 * l2 + n * n) / (2 * n); p = unit(pole - u * (pole @ u)); return a + u * x + p * math.sqrt(max(l1 * l1 - x * x, 0)), c
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).astype(float)
def tris(me): me.calc_loop_triangles(); a = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', a); return a.reshape(-1, 3)

class Body:
    def __init__(s, sex, level=2):
        nm = f"GEO-body_{'female' if sex else 'male'}_realistic"; sc = bpy.context.scene
        with bpy.data.libraries.load(str(PACK)) as (src, dst): dst.objects = [n for n in src.objects if n.startswith(nm)]
        for o in dst.objects: sc.collection.objects.link(o)
        bpy.context.view_layer.update(); s.ob = ob = next(o for o in dst.objects if o.name == nm); inv = ob.matrix_world.inverted(); s.eyes = []
        for o in dst.objects:
            if o is not ob: M = np.array(inv @ o.matrix_world); s.eyes.append((co(o.data) @ M[:3, :3].T + M[:3, 3], tris(o.data))); bpy.data.objects.remove(o)
        ob.location = (0, 0, 0); bpy.context.view_layer.update()
        for m in ob.modifiers:
            if m.type == 'MULTIRES': m.levels = m.render_levels = m.sculpt_levels = min(level, m.total_levels)
        me = ob.data; n = len(me.vertices); s.v0 = co(me); fs = np.empty(len(me.polygons), np.int32); me.attributes['.sculpt_face_set'].data.foreach_get('value', fs)
        lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); fsl = np.repeat(fs, lt)
        def has(a): m = np.zeros(n, bool); m[vi[fsl == a]] = True; return m
        ring = lambda a, b: s.v0[has(a) & has(b)].mean(0)
        s.has = has; s.eyes.sort(key=lambda e: e[0][:, 0].mean()); s.eyec = [v.mean(0) for v, _ in s.eyes]; s.eye = np.mean(s.eyec, 0); s.top = s.v0[:, 2].max(); s.nose = s.v0[has(7)][np.argmin(s.v0[has(7)][:, 1])]; s.lips = s.v0[has(8)].mean(0)       # eyes: right, left; nose tip; middle of the mouth
        # joints, then bones as name: (head, tail, parent)
        B = s.bones = {}; sh = {d: ring(CHEST, UPPER[d]) for d in (1, -1)}; hp = {d: ring(PELVIS, THIGH[d]) + V(0, 0, .05) for d in (1, -1)}
        root = (hp[1] + hp[-1]) / 2; waist = ring(PELVIS, BELLY); rib = ring(BELLY, CHEST); skull = ring(CHEST, HEAD); skull[0] = 0
        nb = V(0, skull[1] + .035, (sh[1][2] + sh[-1][2]) / 2 + .045)
        B['pelvis'] = (root, waist, None); B['spine'] = (waist, rib, 'pelvis'); B['chest'] = (rib, nb, 'spine'); B['neck'] = (nb, skull, 'chest'); B['head'] = (skull, skull + V(0, 0, .17), 'neck')
        for d, t in SIDE.items():
            el, wr = ring(UPPER[d], FORE[d]), ring(FORE[d], PALM[d]); kn, an = ring(THIGH[d], SHIN[d]), ring(SHIN[d], FOOT[d])
            B['clav' + t] = (nb + V(d * .03, -.035, -.05), sh[d], 'chest'); B['scap' + t] = (nb + V(d * .035, .055, -.07), sh[d] + V(-d * .02, .04, -.03), 'clav' + t)       # the shoulder blade rides with the collarbone
            B['upper' + t] = (sh[d], (sh[d] + el) / 2, 'clav' + t); B['upper2' + t] = ((sh[d] + el) / 2, el, 'upper' + t)
            B['fore' + t] = (el, (el + wr) / 2, 'upper2' + t); B['fore2' + t] = ((el + wr) / 2, wr, 'fore' + t)
            B['hand' + t] = (wr, ring(PALM[d], FINGER[d]['middle']), 'fore2' + t)
            for f, i in FINGER[d].items():
                j = [ring(PALM[d], i), ring(i, i + 1), ring(i + 1, i + 2)]; u = unit(j[2] - j[1]); j.append(j[2] + u * ((s.v0[has(i + 2)] - j[2]) @ u).max())
                for k in range(3): B[f'{f}{k + 1}{t}'] = (j[k], j[k + 1], 'hand' + t if k == 0 else f'{f}{k}{t}')
            B['thigh' + t] = (hp[d], kn, 'pelvis'); B['shin' + t] = (kn, an, 'thigh' + t); B['foot' + t] = (an, an + V(0, -.15, -.05), 'shin' + t)
        # Blender's bone heat gives the skin weights
        arm = bpy.data.armatures.new('rig'); s.rig = ro = bpy.data.objects.new('rig', arm); sc.collection.objects.link(ro); bpy.context.view_layer.objects.active = ro; bpy.ops.object.mode_set(mode='EDIT')
        for k, (h, t, p) in B.items(): e = arm.edit_bones.new(k); e.head, e.tail = h, t
        bpy.ops.object.mode_set(mode='OBJECT')
        for o in sc.objects: o.select_set(o in (ob, ro))
        bpy.ops.object.parent_set(type='ARMATURE_AUTO'); next(m for m in ob.modifiers if m.type == 'ARMATURE').use_deform_preserve_volume = True
        s.names = list(B); gi = {g.index: s.names.index(g.name) for g in ob.vertex_groups if g.name in B}; s.W = np.zeros((n, len(B)), np.float32)
        for vt in me.vertices:
            for g in vt.groups:
                if g.group in gi: s.W[vt.index, gi[g.group]] = g.weight
        assert (s.W.sum(1) > 0).mean() > .999, 'bone heat left skin without weights'
        s.W /= np.maximum(s.W.sum(1, keepdims=True), 1e-6); s.reset(); s.md = next(m for m in ob.modifiers if m.type == 'ARMATURE')
        r = s._eval(); s.soft = 1 - smooth(.09, .19, np.minimum(*(np.linalg.norm(r - sh[d], axis=1) for d in (1, -1))))      # 1 round the shoulder joints of the subdivided skin

    def reset(s): s.v = s.v0.copy(); s.G = {'pelvis': np.eye(3)}; s.at = s.bones['pelvis'][0].copy(); s.big = 1.; s.long = {}      # long: bone -> length factor
    def len(s, b): h, t, _ = s.bones[b]; return float(np.linalg.norm(t - h))
    def rot_of(s, b):
        while b not in s.G: b = s.bones[b][2]
        return s.G[b]
    def head_of(s, b): h, _, p = s.bones[b]; return s.at if p is None else s.head_of(p) + s.rot_of(p) @ (h - s.bones[p][0]) * s.long.get(p, 1.)
    def to(s, b, p):
        """Where rest-pose points p end up when they ride on bone b."""
        return s.head_of(b) + (np.asarray(p, float) - s.bones[b][0]) @ s.rot_of(b).T * (s.big if b == 'head' else 1.)
    def grow(s, f):
        """Make the head f times bigger about the top of the neck."""
        s.big = f; s.v += s.W[:, s.names.index('head'), None] * (f - 1) * (s.v0 - s.bones['head'][0])
    def set(s, b, R): s.G[b] = np.asarray(R)
    def turn(s, b, axis, deg): s.G[b] = rot(axis, math.radians(deg)) @ s.rot_of(b)
    def aim(s, b, d, ref0=None, ref=None, f=1.):
        """Point bone b along d; with ref0 (a rest-pose direction) and ref, also roll it by fraction f of what brings ref0 onto ref."""
        h, t, p = s.bones[b]; P = s.rot_of(p); G = swing(P @ (t - h), d) @ P
        if ref is not None: G = rot(d, f * twist(d, G @ ref0, ref)) @ G
        s.G[b] = G

    def fat(s, pat, sx, sy=None):
        """Thicken or thin the rest body round the bones whose names start with pat: sx sideways, sy front to back (default the same)."""
        for i, k in enumerate(s.names):
            if not k.startswith(pat): continue
            h, t, _ = s.bones[k]; ax = unit(t - h); r = s.v0 - h; r = r - np.outer(r @ ax, ax); s.v += s.W[:, i:i + 1] * r * (V(sx, sy, (sx + sy) / 2) - 1 if sy else sx - 1)
    def front(s, x, z, r=.008):
        """y of the rest-pose face in front of (x, z): the most forward skin within r."""
        m = (s.v0[:, 2] > s.bones['head'][0][2] - .08) & (s.v0[:, 1] < s.eye[1] + .05) & (np.hypot(s.v0[:, 0] - x, s.v0[:, 2] - z) < r); return s.v0[m][:, 1].min() if m.any() else s.front(x, z, r * 1.5)
    def soften(s, f=.55, R=.11):
        """Flatten the chest of the female base towards the ribcage, by fraction f."""
        ch = s.has(CHEST) & (s.v0[:, 1] < 0); nb = s.bones['neck'][0][2]
        for d in (1, -1):
            m = ch & (s.v0[:, 0] * d > .02) & (s.v0[:, 2] < nb - .08) & (s.v0[:, 2] > nb - .30); c = s.v0[m][np.argmin(s.v0[m][:, 1])]; r = np.hypot(s.v0[:, 0] - c[0], s.v0[:, 2] - c[2])
            edge = np.median(s.v0[m & (r > R * .85) & (r < R * 1.1)][:, 1]); w = np.clip((1 - r / R) * 1.8, 0, 1); s.v[:, 1] += np.where(ch & (s.v0[:, 1] < edge), f * w * w * (3 - 2 * w) * (edge - s.v0[:, 1]), 0)
    def land(s, v=None):
        """Landmarks on the middle line of the face (rest pose, or the edited v): nose tip, nose base, the most forward point of the upper lip and of the chin, the underside of the chin.
        (The pack's face sets 7 and 8, s.nose and s.lips, are the upper lip and the mouth, not the nose.)"""
        v = s.v0 if v is None else v; e = s.eye; pr = v[(s.W[:, s.names.index('head')] > .5) & (np.abs(v[:, 0]) < .004) & (v[:, 1] < e[1] + .04)]; zr = lambda a, b: pr[(pr[:, 2] > a) & (pr[:, 2] < b)]
        tip = (lambda q: q[np.argmin(q[:, 1])])(zr(e[2] - .05, e[2] - .015)); sub = (lambda q: q[np.argmax(q[:, 1])])(zr(tip[2] - .03, tip[2] - .008)); lip = (lambda q: q[np.argmin(q[:, 1])])(zr(sub[2] - .025, sub[2] - .003))
        chin = (lambda q: q[np.argmin(q[:, 1])])(zr(sub[2] - .075, sub[2] - .04)); men = (lambda q: q[np.argmin(q[:, 2])])(pr[(pr[:, 1] < chin[1] + .02) & (pr[:, 2] < chin[2])]); return dict(tip=tip, sub=sub, lip=lip, chin=chin, men=men)
    def face(s, nose=1., big=1., bridge=0., long=0., low=0., cheekw=1., jaww=1., bone=0., hollow=0., socket=0., brow=0., fold=0., chin=0., cheek=0., puff=0., cord=0.):
        """Move the rest-pose face to other proportions and planes with broad, smooth weights; nothing is added. Lengths in metres, widths as factors.
        nose: how far the dip under the brow is filled to one straight line from brow to tip (0 to 1); big: nose size; bridge: how much narrower the bridge gets (fraction);
        long: the nose base moves down; low: the chin moves down further; cheekw, jaww: width at the cheekbones and at the corners of the jaw;
        bone: cheekbones out; hollow: the cheek below them in; socket: the eye sockets deeper; brow: the brow ridge forward; fold: the furrow from nose wing to mouth corner;
        chin: chin forward; cheek: cheeks fuller; puff: cheeks blown out low beside the mouth; cord: the two neck cords from behind the ears to the breastbone."""
        v0 = s.v0; hd = s.W[:, s.names.index('head')]; e, l = s.eye, s.lips; M = s.land(); tip, sub, men = M['tip'], M['sub'], M['men']; fr = hd * (v0[:, 1] < e[1] + .03); x, y, z = v0.T
        g = lambda c, r: fr * np.exp(-(((v0 - c) / r) ** 2).sum(1)); F = lambda px, pz, o=0.: V(px, s.front(px, pz) + o, pz); push = lambda w, d: s.v.__iadd__(w[:, None] * unit(d))
        zt = e[2] + .022; yt = s.front(0, zt); t = np.clip((zt - z) / (zt - tip[2]), 0, 1); line = yt + (tip[1] - yt) * t      # one straight line from brow to tip
        s.v[:, 1] += nose * fr * np.exp(-(x / .011) ** 2) * smooth(zt + .012, zt, z) * smooth(tip[2], tip[2] + .008, z) * np.minimum(line - y, 0)
        s.v += g(tip + V(0, .012, .004), .03)[:, None] * (big - 1) * (v0 - (tip + V(0, .032, .008))); s.v[:, 0] -= bridge * x * fr * np.exp(-(x / .017) ** 2) * smooth(tip[2] + .008, tip[2] + .02, z) * smooth(e[2] + .02, e[2] + .005, z)
        s.v[:, 2] -= hd * (long * np.clip((e[2] - .012 - z) / (e[2] - .012 - sub[2]), 0, 1) + low * np.clip((sub[2] - z) / (sub[2] - men[2]), 0, 1.2))
        s.v[:, 0] += hd * x * ((cheekw - 1) * np.exp(-((z - e[2] + .024) / .03) ** 2) + (jaww - 1) * np.exp(-((z - l[2] + .018) / .028) ** 2) * smooth(l[1] + .012, l[1] + .05, y))
        for d in (1, -1):
            push(g(F(d * .058, e[2] - .026, .008), .018) * bone, V(d * .8, -.6, 0)); push(g(F(d * .048, e[2] - .062, .006), .021) * hollow, V(-d * .5, .85, 0)); push(g(F(d * .037, l[2] - .004, .006), .024) * cheek, V(d * .6, -.8, 0))
            push(g(F(d * .031, e[2] + .011, .003), .011) * socket + g(F(d * .016, e[2] + .001, .003), .008) * socket, V(0, 1, 0)); push(g(F(d * .03, e[2] + .023), V(.028, .012, .008)) * brow, V(0, -1, -.25))
            a, b = F(d * .019, sub[2] + .004, .002), F(d * .028, l[2] - .004, .002); u = np.clip(((v0 - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); push(fr * np.exp(-(np.linalg.norm(v0 - a - u[:, None] * (b - a), axis=1) / .0045) ** 2) * fold, V(-d * .3, .95, 0))
            push(g(F(d * .040, l[2] - .008, .006), .028) * puff, V(d * .75, -.65, 0))
            # the neck cord: a soft ridge that winds from behind the ear to beside the pit of the throat
            nb = s.bones['neck'][0]; z0, z1 = nb[2] - .01, e[2] - .058; tt = np.clip((z - z0) / (z1 - z0), 0, 1); ay = np.interp(z, [nb[2], s.bones['neck'][1][2], z1], [nb[1], s.bones['neck'][1][1], e[1] + .085])
            ang = np.arctan2(x * d, -(y - ay)); rad = np.hypot(x, y - ay); w = np.exp(-((ang - (.28 + 1.75 * tt)) * .055 / .009) ** 2) * np.sin(np.pi * tt) ** .6 * (rad < .09) * (z > z0) * (z < z1)
            s.v[:, 0] += cord * w * x / np.maximum(rad, 1e-4); s.v[:, 1] += cord * w * (y - ay) / np.maximum(rad, 1e-4)
        s.v[:, 1] -= g(M['chin'] + V(0, .004, 0), .024) * chin
    def measure(s):
        """Proportions of the edited rest-pose face (before grow), metres from the eye line: brow, nose base, chin; widths at cheekbones, jaw corners, temples."""
        v = s.v; hd = s.W[:, s.names.index('head')] > .5; e, l = s.eye, s.lips; ax = np.abs(v[:, 0]); M = s.land(v); wid = lambda m: 2 * ax[hd & m].max(); fr = v[:, 1] < e[1] + .075
        bw = v[hd & (ax > .02) & (ax < .04) & (v[:, 2] > e[2] + .008) & (v[:, 2] < e[2] + .04) & (v[:, 1] < e[1] + .02)]
        return dict(brow=bw[np.argmin(bw[:, 1]), 2] - e[2], sub=M['sub'][2] - e[2], chin=M['men'][2] - e[2], tip=M['tip'][2] - e[2], top=v[hd][:, 2].max() - e[2], cheek=wid(fr & (np.abs(v[:, 2] - e[2] + .024) < .014)),
                    jaw=wid((np.abs(v[:, 2] - l[2] + .018) < .012) & (v[:, 1] > l[1] + .035) & (v[:, 1] < l[1] + .09)), temple=wid(fr & (np.abs(v[:, 2] - e[2] - .03) < .008)))
    def shrink(s, pats, to, f=.97):
        """Pull the skin of the bones starting with pats into a point (legs hidden inside a fish tail)."""
        w = np.clip(sum(s.W[:, i] for i, k in enumerate(s.names) if k.startswith(pats)), 0, 1)[:, None]; s.v += w * w * (3 - 2 * w) * f * (s.bones[to][0] - s.v)

    def arm(s, d, wrist, pole, hand, palm, curl=(.3, .3, .3), spread=0., thumb=(.3, .3), girdle=.45):
        """Bring the wrist of side d (1 left, -1 right) to a target with the elbow towards pole; hand is the direction wrist to knuckles, palm the
        direction the palm faces; curl bends the three joints of every finger (radians, or one triple per finger index to little), thumb = (swing in front of the palm, bend).
        The collarbone and shoulder blade follow the upper arm by the fraction girdle, so a raised arm lifts its shoulder."""
        t = SIDE[d]; B = s.bones; Pc = s.rot_of('chest'); s.G.pop('clav' + t, None)
        for it in (0, 1):
            sh = s.head_of('upper' + t); el, wr = ik(sh, np.asarray(wrist, float), s.len('upper' + t) * 2, s.len('fore' + t) * 2, np.asarray(pole, float)); u, f = unit(el - sh), unit(wr - el)
            if it == 0: d0 = Pc @ unit(B['upper2' + t][1] - B['upper' + t][0]); ax = np.cross(d0, u); n = np.linalg.norm(ax); s.G['clav' + t] = (rot(ax, girdle * math.atan2(n, d0 @ u)) if n > 1e-6 else np.eye(3)) @ Pc
        s.aim('upper' + t, u, V(0, -1, 0), f, .35); s.aim('upper2' + t, u, V(0, -1, 0), f, 1.)       # the front of the upper arm turns to where the forearm goes
        p0 = V(-d, 0, 0); hd0 = unit(B['hand' + t][1] - B['hand' + t][0]); p0 = unit(p0 - hd0 * (p0 @ hd0)); palm = np.asarray(palm, float)
        s.aim('fore' + t, f, p0, palm, .2); s.aim('fore2' + t, f, p0, palm, .9); H = s.G['hand' + t] = basis(hand, palm) @ basis(hd0, p0).T
        cs = [curl] * 4 if np.ndim(curl) == 1 else curl
        for i, (fn, c) in enumerate(zip(('index', 'middle', 'ring', 'little'), cs)):
            fd = unit(B[fn + '1' + t][1] - B[fn + '1' + t][0]); ax = H @ np.cross(fd, p0); G = rot(H @ p0, d * spread * (i - 1.3)) @ H
            for k in range(3): G = rot(ax, c[k]) @ G; s.G[f'{fn}{k + 1}{t}'] = G
        td = unit(B['thumb1' + t][1] - B['thumb1' + t][0]); G = rot(H @ hd0, d * thumb[0]) @ H; ax = G @ np.cross(td, p0)
        for k in range(3): G = rot(ax, thumb[1] * (.5, 1, 1)[k]) @ G; s.G[f'thumb{k + 1}{t}'] = G
        return el, wr

    def _eval(s):
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = s.ob.evaluated_get(dg); me = ev.to_mesh(); v = co(me); s.f = tris(me); ev.to_mesh_clear(); return v
    def skin(s):
        """The posed skin and the two eyeballs as (vertices, triangles)."""
        s.ob.data.vertices.foreach_set('co', s.v.astype(np.float32).ravel()); s.ob.data.update()
        for k, (h, t, p) in s.bones.items():
            G = s.rot_of(k); M = np.eye(4); M[:3, :3] = G; M[:3, 3] = s.head_of(k) - G @ h; pb = s.rig.pose.bones[k]; pb.matrix = Matrix(M) @ pb.bone.matrix_local
        # dual quaternions keep the volume of a bent elbow or neck but swell a turned shoulder into a ball; plain blending keeps the shoulder's shape
        s.md.use_deform_preserve_volume = True; a = s._eval(); s.md.use_deform_preserve_volume = False; w = (s.soft * .9)[:, None]
        return [(a * (1 - w) + s._eval() * w, s.f)] + [(s.to('head', v), f) for v, f in s.eyes]

    def freeze(s, path, skin):
        """Leave the posed skin and the joints in a file, for previews outside Blender (Frozen)."""
        np.savez_compressed(path, bones=np.array(s.bones, object), eye=s.eye, eyec=np.array(s.eyec), lips=s.lips, nose=s.nose, nv=[len(v) for v, _ in skin], nf=[len(f) for _, f in skin], v=np.vstack([v for v, _ in skin]).astype('f4'), f=np.vstack([f for _, f in skin]))

class Frozen(Body):
    """A Body outside Blender: joints, posing and arms work as in Body (plain numpy), reshaping does nothing, and skin() is the one a Blender run froze,
    whatever the pose now is. After changing pose or body shape run a Blender preview once to freeze it again."""
    def __init__(s, path):
        d = np.load(path, allow_pickle=True); s.bones = d['bones'].item(); s.eye = d['eye']; s.eyec = list(d['eyec']); s.lips, s.nose = (d[k] if k in d else None for k in ('lips', 'nose')); s.v0 = np.zeros((1, 3)); a = np.cumsum([0] + list(d['nv'])); b = np.cumsum([0] + list(d['nf']))
        s._skin = [(d['v'][a[i]:a[i + 1]].astype(float), d['f'][b[i]:b[i + 1]]) for i in range(len(a) - 1)]; s.reset()
    def grow(s, f): s.big = f
    def skin(s): return s._skin
    fat = soften = face = shrink = lambda s, *a, **k: None

_made = {}
def body(sex, level=2, frozen=None):
    """One Body per sex and Blender run, back in its rest pose. Outside Blender: the one frozen in the file `frozen`."""
    b = _made.get((sex, level)) or _made.setdefault((sex, level), Body(sex, level) if bpy else Frozen(frozen)); b.reset(); return b
