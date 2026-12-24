# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Bust of Júlio de Castilho in the garden of Santa Luzia, dark bronze (photos 1084, 1083, 257, 212): thick moustache, high forehead, hair combed back, coat with lapels over a buttoned waistcoat.
python3 tools/slot.py blender -b --factory-startup -P parts/alfama/church_bust.py [-- shape]      sculpts church_bust.npz (v, f, colour; life size, front to -Y, foot at z 0) and four pictures cache/bust-<i>.jpg; shape: grey, no light mesh
Figure, posing and cloth tools: parts/chiado/monuments.py. church.py puts the bust on its pedestal."""
import importlib.util, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('chiado_monuments', HERE.parent / 'chiado/monuments.py'); M = importlib.util.module_from_spec(_s); _s.loader.exec_module(M)
from horse import ell      # noqa: E402      parts/king_jose, on the path since monuments.py
from groups import march      # noqa: E402
A, tip, FOOT, TRIS = M.A, M.tip, 1.158, 24000

def bust(h):
    arm = lambda d: dict(wrist=A(d * .285, .01, .80), pole=A(d * .3, 1, 0), hand=A(0, 0, -1), palm=A(-d, 0, 0), curl=(.3, .4, .3), thumb=(.2, .2), girdle=0)
    f = M.Figure((-.34, -.27, 1.10), (.34, .27, 1.76), h, (0, 0, .850), (tip(), tip(), tip(), tip(-5, 0, 0), tip(-10, 1, 0)), {d: arm(d) for d in (1, -1)}, {d: (A(d * .10, 0, .07), A(0, -1, 0), A(d * .1, -1, 0)) for d in (1, -1)},
        face=dict(M.OLD, big=1.10, long=.003, hollow=.004, socket=.005, brow=.005, bone=.004, fold=.004, bridge=.05), fat=(('upper', 1.05),), grow=1.03)
    F, Q, T, E, H, D = f.F, f.Q, f.T, f.E, f.H, f.D
    # hair: paths laid on the bare skull first, then the strands; from the forehead back, over the ears down to the nape
    c, r, g, P = A(0, .096, .030), A(.100, .118, .118), np.random.default_rng(9), []
    F.add(ell(H(0, .102, .026), (.078, .094, .092), f.b.rot_of('head')), .012)
    for i in range(330):
        a = g.uniform(0, 2.36); a += .16 * (a > 1.62); p = a * g.choice((-1, 1)); a0 = np.interp(a, [0, .5, .95, 1.40, 1.62, 1.78, 2.52], [.66, .90, .90, 1.08, 1.34, 1.98, 2.05]) + (0 if i % 4 == 0 else g.uniform(0, 1.2)); end = np.interp(a, [0, 1.6, 2.52], [2.9, 2.75, 2.55]); t = np.linspace(a0, max(min(a0 + g.uniform(.55, .9), end), a0 + .25), 6)
        P.append((p, F.hug([H(*(c + r * A(np.sin(p + .04 * np.sin(q * 5 + i)) * np.sin(q), -np.cos(q), np.cos(p) * np.sin(q)))) for q in t], .001, H(*c)) + np.array([D('head', np.sin(p) * np.sin(q), -np.cos(q), np.cos(p) * np.sin(q)) for q in t]) * (np.array([0, .004, .006, .006, .004, 0]) + g.uniform(0, .004))[:, None]))
    for p, q in P: T(q, [.004, .0085, .0095, .009, .007, .002], [.003, .006, .007, .0065, .005, .002], D('head', np.sin(p), -.2, np.cos(p)), .003)
    for d in (1, -1):
        w = F.hug([H(d * .003, -.04, -.063), H(d * .019, -.04, -.066), H(d * .036, -.03, -.074)], .002); w = [*w, w[-1] + D('head', d * .016, .003, -.003), w[-1] + D('head', d * .033, .008, .004)]      # thick moustache, combed out to both sides, tips a little up
        T(w, [.0090, .0145, .0140, .0090, .0015], [.0085, .0115, .0105, .0070, .0015], D('head', 0, -1, 0), .003, disp=lambda X, Y, Z, U: .0011 * np.sin(U[1] * 7 + U[0] * 40))
        T(F.hug([H(d * .013, -.05, .020), H(d * .029, -.05, .026), H(d * .046, -.03, .019)], 0, H(0, .06, .02)), [.0022, .0048, .0016], [.0018, .0034, .0015], D('head', 0, -1, .2), .004)      # eyebrows
        T(F.hug([H(d * .021, -.05, -.017), H(d * .033, -.05, -.021), H(d * .045, -.04, -.016)], 0, H(0, .06, -.02)), .0014, k=.003, sub=True)      # bags under the eyes
    [T(F.hug([H(x, -.06, z + .003 * abs(x) / .03) for x in (-.034, -.012, .012, .034)], 0, H(0, .06, z)), .0013, k=.004, sub=True) for z in (.046, .058)]      # two lines on the forehead
    f.eyes(); i = int(round((Q('neck', 0, 0, 1.425)[2] - F.lo[2]) / F.h)); n = int(round(.026 / F.h)); F.d[:, :, i:-n] = F.d[:, :, i + n:].copy(); F.d[:, :, -n:] = 1      # a short neck, hidden by the collar
    F.face = F.face - (0, 0, n * F.h)
    # coat: trunk, shoulders and upper arms as one mass, modelled with a loose hand
    f.torso(w=(.170, .165, .180, .195, .120), t=(.130, .125, .138, .138, .088), crease=.004)
    for d in (1, -1): f.sleeve(d, (.080, .076, .070), (.06, .05, .045), .0085, d + 2)
    T([Q('chest', x, y, z) for x, y, z in ((-.175, .005, 1.345), (-.09, .020, 1.372), (0, .030, 1.382), (.09, .020, 1.372), (.175, .005, 1.345))], [.060, .062, .066, .062, .060], [.050, .044, .040, .044, .050], A(0, 0, 1), .030); E(Q('chest', 0, -.060, 1.310), (.120, .075, .085), .040)
    X, Y, Z = np.meshgrid(*F.ax, indexing='ij', sparse=True); wob = lambda a, b, c_, e: np.sin(X * a + 1.7 * np.sin(Z * b + 1)) * np.sin(Z * c_ + Y * b + 1.3 * np.sin(X * e)); F.d = (F.d + (.0030 * wob(55, 31, 48, 40) + .0016 * wob(120, 60, 105, 90)) * M.PAINT.ss(.075, .12, np.abs(X)) * M.PAINT.ss(1.42, 1.38, Z)).astype('f4')
    S = lambda x, z, e=.004: march(F, [Q('chest', x, -.24, z)], A(0, 1, 0), e)[0]; o = D('chest', 0, -1, 0)
    n_ = Q('neck', 0, 0, 1.40); a_ = np.linspace(0, 2 * np.pi, 25); ring = [march(F, [n_ + A(.105 * np.sin(a), -.105 * np.cos(a), .030 - .024 * np.cos(a))], -A(np.sin(a), -np.cos(a), 0), .003)[0] for a in a_]; T(ring, .019, .0055, [A(np.sin(a), -np.cos(a), .15) for a in a_], .003)      # stand-up shirt collar
    T([S(0, z, .004) for z in (1.388, 1.372, 1.345, 1.305, 1.265)], [.010, .015, .013, .022, .014], [.009, .011, .006, .007, .004], o, .003); [E(S(.004, z), .0065, .001) for z in (1.232, 1.200, 1.172)]      # cravat, waistcoat buttons
    for d in (1, -1): T([S(d * .008, 1.400, .005), S(d * .026, 1.388, .005), S(d * .040, 1.368, .004)], [.012, .014, .004], [.005, .005, .003], o, .002)      # points of the shirt collar
    for d in (1, -1):
        T([S(d * .052, 1.372, .002), S(d * .046, 1.330, .003), S(d * .026, 1.285, .003), S(d * .003, 1.250, .003)], [.007, .010, .010, .006], .0055, o, .002)      # edge of the waistcoat
        T([S(d * .066, 1.385, .006), S(d * .082, 1.330, .008), S(d * .094, 1.275, .010), S(d * .090, 1.215, .008), S(d * .076, 1.150, .006)], [.022, .034, .042, .036, .026], [.007, .008, .008, .007, .006], o + D('chest', d * .35, 0, 0), .002)      # lapel
        T([S(d * .066, 1.385, .006), Q('neck', d * .084, -.030, 1.408), Q('neck', d * .080, .035, 1.425), Q('neck', d * .045, .078, 1.434), Q('neck', 0, .090, 1.436)], [.022, .025, .027, .029, .029], [.008, .009, .010, .010, .010], None, .004)      # collar
        a, b = S(d * .128, 1.318, .012), S(d * .088, 1.300, .014); T([a, b], [.005, .002], .010, o, .001, sub=True)      # notch of the lapel
    # cut: shoulders end in a slant, breast and back run down to a flat foot
    w = np.interp(Z, [1.16, 1.200, 1.225, 1.252, 1.266], [.125, .130, .175, .240, .50]); y0 = np.interp(Z, [1.16, 1.202, 1.235, 1.27, 1.30], [.095, .125, .165, .215, .40]); y1 = np.interp(Z, [1.16, 1.20, 1.235, 1.27, 1.30], [.085, .095, .125, .165, .40])
    cut = np.maximum(np.maximum((np.abs(X) - w) * .6, (-Y - y0) * .7), np.maximum((Y - y1) * .7, 1.19 - Z)).astype('f4'); k_ = .006; e = np.maximum(k_ - np.abs(F.d - cut), 0) / k_; F.d = np.maximum(F.d, cut) + e * e * k_ / 4
    M.block(F, (0, 0, FOOT + .022), (.142, .105, .022), k=.003); return F

def shade(F, v, n):
    """Bronze in the corners of the mesh: brown-black, green in the hollows and where rain stands."""
    near = lambda r: np.clip(F.at(v + n * r) / r, 0, 1); small, wide = near(.008), near(.030); c = np.tile(A(.036, .031, .024), (len(v), 1)); mix = lambda c, q, k: c + np.clip(k, 0, 1)[:, None] * (A(*q) - c); s = np.sin(v @ A(61, 23, 9)) * np.sin(v @ A(-17, 47, 31)) * .5 + .5
    c = mix(c, (.052, .092, .074), .75 * M.PAINT.ss(.85, .35, wide) + .25 * s * M.PAINT.ss(.5, 1, n[:, 2])); c = mix(c, (.012, .016, .013), .8 * M.PAINT.ss(.55, .15, small)); return mix(c, (.085, .066, .042), .35 * M.PAINT.ss(.97, 1., wide) * s)

def main():
    import sculpt as K
    bpy.ops.wm.read_factory_settings(use_empty=True); only = 'shape' in sys.argv; F = bust(.0026 if only else .0022); v, q = M.skin(F); v = v - (0, 0, FOOT); print('FINE', len(q), 'size', np.ptp(v, axis=0).round(3), flush=True); o = K.obj('bust', v, q)
    if not only:
        def swell(o, way):      # the head is thinned out at 1.8 times its size, so it keeps finer faces than the coat
            p = np.array([q.co for q in o.data.vertices]); z = np.where(p[:, 2] > .27, .27 + (p[:, 2] - .27) * 1.8 ** way, p[:, 2]); k = 1 + .8 * M.PAINT.ss(.27, .33, z if way < 0 else p[:, 2]); p[:, :2] *= (k ** way)[:, None]; p[:, 2] = z; o.data.vertices.foreach_set('co', p.astype('f4').ravel()); o.data.update()
        swell(o, 1); K.modify(o, 'DECIMATE', ratio=TRIS / (2 * len(q)), use_collapse_triangulate=True); swell(o, -1)
    me = o.data; me.shade_smooth(); v = np.array([p.co for p in me.vertices]); n = np.array([p.normal for p in me.vertices]); F.lo = F.lo - (0, 0, FOOT); c = shade(F, v, n)
    if not only:
        f = np.array([list(p.vertices) for p in me.polygons]); print('LIGHT', f.shape); assert len(f) < 25500 and f.shape[1] == 3; np.savez_compressed(HERE / 'church_bust.npz', v=v.astype('f4'), f=f.astype('u2'), c=c.astype('f4')); print('LIGHT', len(f), 'head', int((v[f[:, 0], 2] > .27).sum()), flush=True)
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].ravel()); m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; me.materials.clear(); me.materials.append(m)
    if only: p.inputs['Base Color'].default_value = (.4, .38, .34, 1); p.inputs['Roughness'].default_value = .6
    else: x = t.nodes.new('ShaderNodeVertexColor'); x.layer_name = 'Col'; t.links.new(x.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .40; p.inputs['Metallic'].default_value = .55
    s = bpy.context.scene; sun = M.light(s, .4 if only else 1.); M.gpu(s); s.cycles.samples = 32; (HERE / 'cache').mkdir(exist_ok=True); from mathutils import Vector
    for i, (az, up, at, far, mm) in enumerate(((10, -.15, .27, 1.7, 85), (-60, -.1, .27, 1.7, 85), (90, 0, .27, 1.7, 85), (12, -.1, .40, 1.0, 105), (200, .1, .27, 1.7, 85))):      # az: 0 in front of him
        w = math.radians(az); r = math.radians(az - 45); sun.rotation_euler = Vector((math.sin(r), -math.cos(r), .9)).to_track_quat('Z', 'Y').to_euler(); M.camera(s, (math.sin(w) * far, -math.cos(w) * far, at + up * far), (0, 0, at), mm, 700, 800); s.render.filepath = str(HERE / f'cache/bust-{i}.jpg'); M.render(s)
    print('DONE')
if __name__ == '__main__': main()
