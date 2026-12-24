# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shoes built round each rest-pose foot (MPFB's shoes are smooth clogs whose detail is only painted):
a separate sole of real thickness with a ledge, a lofted upper, lace bars and eyestays, a sock into the trouser leg.
Point attribute 'part': 0 sole, 1 upper, 2 laces, 3 sock; 'shoe_u': position along the shoe (0 heel, 1 toe).
Skinned to the foot and ball bones so the shoe bends at the ball. The insole is the body's z 0."""
import bpy, numpy as np
import body as B


def build(body, arm, J, k):
    """k: dict(sole=(heel, fore) thickness, lip, toe (height of the toe box), instep, heel (height of the heel counter),
    round (0 pointed .. 1 round toe), laces (number), bar (lace thickness), sock (height), heel_block (extra heel under a leather shoe))."""
    V, F, part, shoe_u, wf, wt, wc = [], [], [], [], [], [], []
    v = B.co(body); reg, side, faces = B.face_info(body); vr = np.full(len(v), -1)
    for r, f in zip(reg, faces): vr[list(f)] = r
    def add(pts, fs, p, us, toe_w, calf_w=0.0):
        o = len(V); V.extend(tuple(q) for q in pts); F.extend(tuple(i + o for i in f) for f in fs)
        us = np.broadcast_to(us, len(pts)); part.extend([p] * len(pts)); shoe_u.extend(us)
        tw = np.broadcast_to(toe_w, len(pts)); cw = np.broadcast_to(calf_w, len(pts)); wt.extend(tw); wc.extend(cw); wf.extend(1 - tw - cw)
    for s, sg in (('L', 1), ('R', -1)):
        ft = v[(vr == B.REGIONS.index('foot')) & (v[:, 0] * sg > 0)]
        heel = np.array(J['heel.' + s]); toe = np.array(J['toe_end.' + s]); ball = np.array(J['toe.' + s]); ank = np.array(J['foot.' + s])
        heel[0] = ft[ft[:, 1] > heel[1] - 0.03][:, 0].mean()
        ax = toe - heel; ax[2] = 0; L0 = np.linalg.norm(ax); ax /= L0; sd = np.array([-ax[1], ax[0], 0.0]) * 1.0     # sd points to the shoe's own left
        W = np.ptp(ft @ sd) + 0.008; L = L0 + 0.022; org = heel - ax * 0.008; org[2] = 0
        mid = (ft @ sd).min() + np.ptp(ft @ sd) / 2 - org @ sd                                                      # the foot's middle line, sideways from the heel
        ub = ((ball - org) @ ax) / L
        def hw(u):          # half width of the outline along the shoe; the toe ends in a round curve, not a flat cap
            tip = .60 + .14 * k['round']
            if u >= .94: return W / 2 * tip * np.sqrt(max(0.0, 1 - ((u - .94) / .06) ** 2)) + 0.002
            return W / 2 * np.interp(u, [0, .05, .18, .42, .68, .84, .94], [.34, .52, .60, .64, 1.0, .93, tip])
        cen = lambda u: org + ax * (u * L) + sd * (mid * np.interp(u, [0, .3, .7, 1], [0, .5, 1, 1]))
        top = lambda u: np.interp(u, [0, .08, .3, .46, .62, .8, .93, 1], [k['heel'] * .9, k['heel'], k['heel'] * .97, k['instep'], k['instep'] * .82, k['toe'], k['toe'] * .85, k['toe'] * .45])
        step = [0, .27, .30, 1] if k.get('heel_block') else [0, .3, .5, 1]       # a leather shoe has a heel block, a trainer a wedge
        zb = lambda u: -np.interp(u, step, [k['sole'][0], k['sole'][0], k['sole'][1], k['sole'][1]]) + 0.009 * np.clip((u - .78) / .22, 0, 1) ** 2
        toe_w = lambda u: float(np.clip((u - ub + 0.05) / 0.10, 0, 1))
        # sole: rings round the outline
        US = np.r_[np.linspace(0, .9, 13) ** 0.9, .94, .97, .99, 1.0]; NO = 2 * len(US) - 2
        def outline(grow, z_of):
            pts = []; us = []
            for i, u in enumerate(US): pts.append(cen(u) + sd * (hw(u) + grow) + (0, 0, z_of(u))); us.append(u)
            for u in US[-2:0:-1]: pts.append(cen(u) - sd * (hw(u) + grow) + (0, 0, z_of(u))); us.append(u)
            pts[0] = cen(0) - ax * (0.006 + grow) + (0, 0, z_of(0)); pts[len(US) - 1] = cen(1) + ax * (0.004 + grow) + (0, 0, z_of(1))
            return np.array(pts), np.array(us)
        lip = k.get('lip', 0.004); rings = [outline(lip - 0.004, zb), outline(lip, lambda u: zb(u) + 0.004), outline(lip, lambda u: 0.004 + 0 * u), outline(-0.002, lambda u: 0.006 + 0 * u)]
        pts = np.concatenate([r[0] for r in rings]); us = np.concatenate([r[1] for r in rings])
        fs = [(r * NO + j, r * NO + (j + 1) % NO, (r + 1) * NO + (j + 1) % NO, (r + 1) * NO + j) for r in range(3) for j in range(NO)]
        fs.append(tuple(range(NO - 1, -1, -1)))                               # bottom
        add(pts, fs if sg > 0 else [f[::-1] for f in fs], 0, us, [toe_w(u) for u in us])
        # upper: arches from one side of the sole over the foot to the other
        UU = np.r_[np.linspace(0.0, .9, 17), .94, .97, .99, 1.0]; NR = 13; pts = []; us = []
        for u in UU:
            w = max(hw(u) - 0.002, 0.004); h = top(u)
            for j in range(NR):
                a = np.pi * j / (NR - 1); ca, sa = np.cos(a), np.sin(a)
                x = w * np.sign(ca) * abs(ca) ** 0.55 * (1 - 0.12 * sa * (u < 0.5))      # walls lean in towards the ankle
                pts.append(cen(u) + sd * x + (0, 0, 0.004 + h * sa ** 0.8)); us.append(u)
        fs = [(i * NR + j, (i + 1) * NR + j, (i + 1) * NR + j + 1, i * NR + j + 1) for i in range(len(UU) - 1) for j in range(NR - 1)]
        fs += [tuple(range(NR))[::-1], tuple((len(UU) - 1) * NR + j for j in range(NR))]
        add(pts, fs if sg > 0 else [f[::-1] for f in fs], 1, us, [toe_w(u) for u in us])
        # laces: bars across the throat, and the two eyestays they run between
        def box(c, e1, e2, e3, p, u):
            q = [c + a * e1 + b * e2 + d * e3 for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
            add(q, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], p, u, toe_w(u))
        for u in np.linspace(0.47, 0.75, k.get('laces', 5)):
            c = cen(u) + (0, 0, 0.004 + top(u) * 0.985); dz = (top(u + 0.02) - top(u - 0.02)) / (0.04 * L); t = ax + np.array([0, 0, dz]); t /= np.linalg.norm(t)
            for hs in (-1, 1):       # each half sags from the eyestay to the middle
                e = hw(u) * 0.44; d = sd * hs * e / 2 + np.array([0, 0, -0.004]); d2 = d / np.linalg.norm(d)
                box(c + sd * hs * e / 2 + (0, 0, -0.0005), d2 * (np.linalg.norm(d) + 0.002), t * k.get('bar', 0.004), np.cross(d2, t) * 0.0022, 2, u)
        for hs in (-1, 1):
            us_ = np.linspace(0.44, 0.78, 7); a_, b_ = [], []
            for u in us_:
                e = hw(u) * 0.44; base = cen(u) + sd * hs * e + (0, 0, 0.004 + top(u) * 0.93 + 0.0025)
                a_.append(base - sd * hs * 0.006); b_.append(base + sd * hs * 0.009 - (0, 0, 0.004))
            n = len(us_); pts = a_ + b_; fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
            add(pts, fs if hs * sg > 0 else [f[::-1] for f in fs], 1, np.r_[us_, us_], [toe_w(u) for u in np.r_[us_, us_]])
        # sock: a tube from inside the shoe up the ankle, under the trouser leg
        NS = 12; zs = [0.035, 0.085, k.get('sock', 0.14)]; pts = []; cw = []
        for z in zs:
            for j in range(NS):
                a = 2 * np.pi * j / NS; pts.append(np.array([ank[0], ank[1] + 0.006, z]) + sd * np.cos(a) * 0.031 + ax * np.sin(a) * -0.038); cw.append(np.clip((z - 0.06) / 0.08, 0, 1))
        fs = [(r * NS + j, r * NS + (j + 1) % NS, (r + 1) * NS + (j + 1) % NS, (r + 1) * NS + j) for r in range(2) for j in range(NS)]
        add(pts, fs if sg < 0 else [f[::-1] for f in fs], 3, 0.2, 0.0, cw)
    me = bpy.data.meshes.new('shoes'); me.from_pydata(V, [], F); me.update()
    ob = bpy.data.objects.new('shoes', me); bpy.context.scene.collection.objects.link(ob)
    me.attributes.new('part', 'FLOAT', 'POINT').data.foreach_set('value', np.array(part, 'f'))
    me.attributes.new('shoe_u', 'FLOAT', 'POINT').data.foreach_set('value', np.array(shoe_u, 'f'))
    me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.array(V, 'f').ravel())
    for p in me.polygons: p.use_smooth = True
    xs = np.array(V)[:, 0]
    for s, sg in (('L', 1), ('R', -1)):
        gf, gt, gc = (ob.vertex_groups.new(name=B.bone(n + '.' + s)) for n in ('foot', 'toe', 'shin'))
        for i in np.flatnonzero(xs * sg > 0):
            gf.add([int(i)], float(wf[i]), 'REPLACE'); gt.add([int(i)], float(wt[i]), 'REPLACE'); gc.add([int(i)], float(wc[i]), 'REPLACE')
    ob.parent = arm; md = ob.modifiers.new('rig', 'ARMATURE'); md.object = arm
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me)            # crisp sole edge and lace bars
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)      # every shell faces outwards: a collider pushes cloth to the side its faces look at
    for e in bm.edges: e.smooth = not (len(e.link_faces) == 2 and e.calc_face_angle() > 0.7)
    bm.to_mesh(me); bm.free()
    ob.data.materials.append(material(k))
    return ob


def material(k):
    """One plain material: colours by part, stitched lines for toe cap and heel counter as relief."""
    m = bpy.data.materials.new('src_shoes'); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; b = N['Principled BSDF']
    part = N.new('ShaderNodeAttribute'); part.attribute_name = 'part'; u = N.new('ShaderNodeAttribute'); u.attribute_name = 'shoe_u'
    ramp = N.new('ShaderNodeValToRGB'); ramp.color_ramp.interpolation = 'CONSTANT'; e = ramp.color_ramp.elements
    e[0].position = 0; e[0].color = (*k['sole_colour'], 1); e[1].position = 0.17; e[1].color = (*k['colour'], 1)
    for pos, col in ((0.5, k.get('lace_colour', k['colour'])), (0.83, k.get('sock_colour', (0.55, 0.55, 0.55)))):
        x = e.new(pos); x.color = (*col, 1)
    div = N.new('ShaderNodeMath'); div.operation = 'DIVIDE'; div.inputs[1].default_value = 3.0; nt.links.new(part.outputs['Fac'], div.inputs[0]); nt.links.new(div.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = k.get('rough', 0.55)
    bump = N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5; bump.inputs['Distance'].default_value = 0.001
    def line(at):
        s = N.new('ShaderNodeMath'); s.operation = 'SUBTRACT'; s.inputs[1].default_value = at; nt.links.new(u.outputs['Fac'], s.inputs[0])
        a = N.new('ShaderNodeMath'); a.operation = 'ABSOLUTE'; nt.links.new(s.outputs[0], a.inputs[0])
        r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = 0.012; r.inputs['From Max'].default_value = 0.004; nt.links.new(a.outputs[0], r.inputs['Value']); return r.outputs['Result']
    add = N.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(line(0.80), add.inputs[0]); nt.links.new(line(0.16), add.inputs[1])
    nt.links.new(add.outputs[0], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    m['alpha'] = 0
    return m
