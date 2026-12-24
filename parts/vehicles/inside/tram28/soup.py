# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""From a collector of kit.py to inside.glb, for both trams: gives every face its picture and metres, cuts large faces, bakes the light that comes in through the windows into the corner colours (Blender Cycles) and writes the file itself."""
import json, pathlib, struct
import numpy as np
import bpy
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
AO = .5      # share of the skylight in every material's occlusion; the corner colours hold the rest
def soup(M, spec, size, reg, note, cut={}, seed=1):
    """Corners of all triangles by material: {material: (points, normals, uv, tint)}. spec: name -> (material, tint); size: metres per picture; cut: longest edge in metres"""
    V, N, U = (np.concatenate(a) for a in (M.v, M.n, M.uv)); start = np.cumsum([0] + [len(v) for v in M.v]); rng = np.random.default_rng(seed); wood = {}; out = {}
    for q, m in zip(M.f, M.m):
        if m is None: continue
        mat, tint = spec[m]; q = np.array(q); p, n, u = V[q], N[q], U[q]
        if mat == 'wood':      # each piece from its own board; narrow ones never across a joint
            k = int(np.searchsorted(start, q[0], 'right')) - 1
            if k not in wood: a = U[start[k]:start[k + 1], 1]; w = np.ptp(a); wood[k] = rng.integers(4) * .2 + (rng.uniform(.004, .196 - w) if w < .19 else 0) - a.min(), rng.uniform(0, 1.6), np.exp(np.clip(rng.normal(0, .06), -.12, .12)) * np.exp(np.clip(rng.normal(0, 1), -2, 2) * np.array([.0, .02, .045]))
            dv, du, tone = wood[k]; u = (u + (du, dv)) / size['wood']; tint = np.array(tint) * tone
        elif mat == 'floor': u = p[:, [1, 0]] / size['floor']
        elif mat == 'lamp_inside':
            if len(q) == 4: u = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); u = u if np.linalg.norm(p[1] - p[0]) > np.linalg.norm(p[2] - p[1]) else u[:, ::-1]; u = np.abs(u - rng.integers(0, 2, 2)); u[:, 1] = (.03 + .94 * u[:, 1] + rng.integers(4)) / 4      # one of the four panels of lamp_c, any way round
            else: u = np.full((len(q), 2), (.5, .3 / 4))
        elif mat == 'note': pass
        else: a = int(np.abs(n.mean(0)).argmax()); o = [i for i in range(3) if i != a]; u = p[:, o if a != 1 else o] / size.get(mat, (.6, .6)) + .37 * a
        L = cut.get(m, cut.get(mat, .30)); S = out.setdefault(mat, [[], [], [], []])
        if len(q) == 4:
            e = [np.linalg.norm(p[(i + 1) % 4] - p[i]) for i in range(4)]; a, b = (max(1, int(np.ceil(max(x) / L - 1e-6))) for x in ((e[0], e[2]), (e[1], e[3])))
            s, t = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij'); s, t = s[..., None], t[..., None]; G = [(1 - s) * (1 - t) * x[0] + s * (1 - t) * x[1] + s * t * x[2] + (1 - s) * t * x[3] for x in (p, n, u)]
            ix = np.array([(i, j) for i in range(a) for j in range(b)]); c = [(ix[:, 0] + x, ix[:, 1] + y) for x, y in ((0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1))]; p, n, u = (np.stack([g[i, j] for i, j in c], 1).reshape(-1, g.shape[-1]) for g in G)
        elif len(q) > 3: i = np.array([(0, k, k + 1) for k in range(1, len(q) - 1)]).ravel(); p, n, u = p[i], n[i], u[i]
        for a, x in zip(S, (p, unit(n), u, np.broadcast_to(np.asarray(tint, float), p.shape))): a.append(x)
    return {m: [np.concatenate(a) for a in S] for m, S in out.items()}

def weld(S):
    """Corners that are the same in everything become one vertex: {material: [points, normals, uv, tint, triangles]}"""
    out = {}
    for m, (p, n, u, c) in S.items():
        t = p.reshape(-1, 3, 3); ok = np.repeat(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-10, 3); p, n, u, c = p[ok], n[ok], u[ok], c[ok]
        _, i, r = np.unique(np.round(np.hstack([p * 2e4, n * 60, u * 4000, c * 500])).astype(np.int64), axis=0, return_index=True, return_inverse=True); out[m] = [p[i], n[i], u[i], c[i], r.ravel().reshape(-1, 3)]
    return out

def bake(W, others, lamps=1.5, samples=160, ground=.3, skip=('glass_inside', 'lamp_inside')):
    """Light at every vertex, in shares of the open sky there. others: [(points, triangles, colour)] that stand round it: car body, street, houses. Every vertex gets a small probe just off its face and a little inside its edge"""
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; col = S.collection
    def add(name, p, f, c, e=0.):
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(p).tolist(), [], np.asarray(f).tolist()); o = bpy.data.objects.new(name, me); col.objects.link(o); m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = *c, 1; b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0
        if e: b.inputs['Emission Color'].default_value = 1, .95, .86, 1; b.inputs['Emission Strength'].default_value = e
        me.materials.append(m); return o
    mean = dict(wood=(.40, .18, .055), floor=(.17, .12, .09), vinyl=(.045, .033, .028), metal=(.5, .5, .5))
    for m, (p, n, u, c, t) in W.items():
        if m == 'glass_inside': continue
        if m == 'lamp_inside': add(m, p, t, (.6, .58, .5), lamps); continue
        if m in mean: add(m, p, t, mean[m]); continue
        k = np.unique(np.round(c, 2), axis=0, return_inverse=True); [add(m, p, t[k[1].ravel()[t[:, 0]] == i], np.clip(q, 0, .8)) for i, q in enumerate(k[0])]
    [add('round', *x) for x in others]
    P, at = [], {}
    for m, (p, n, u, c, t) in W.items():
        if m in skip: continue
        mid = np.zeros_like(p); num = np.zeros(len(p)); g = p[t].mean(1); [np.add.at(mid, t[:, k], g) for k in range(3)]; [np.add.at(num, t[:, k], 1) for k in range(3)]; d = mid / num[:, None] - p; L = np.linalg.norm(d, axis=1, keepdims=True); o = p + d * np.minimum(.25, .012 / np.maximum(L, 1e-6)) + n * .003
        a = unit(np.cross(n, np.eye(3)[np.abs(n).argmin(1)])); b = np.cross(n, a); at[m] = sum(map(len, P)) // 3, len(p); P.append(np.stack([o, o + a * .0008, o + b * .0008], 1).reshape(-1, 3))
    P = np.concatenate(P); q = add('probe', P, np.arange(len(P)).reshape(-1, 3), (1, 1, 1)); [setattr(q, 'visible_' + k, False) for k in ('diffuse', 'glossy', 'transmission', 'shadow', 'volume_scatter')]
    A = q.data.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); q.data.color_attributes.active_color = A
    w = bpy.data.worlds.new('sky'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = 1, 1, 1, 1
    S.render.engine = 'CYCLES'; S.cycles.samples = samples; S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 5; S.cycles.sample_clamp_indirect = 4; S.render.bake.target = 'VERTEX_COLORS'; S.render.bake.use_pass_color = False; bpy.context.view_layer.objects.active = q; q.select_set(True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}); x = np.empty(len(P) * 4, 'f4'); A.data.foreach_get('color', x); E = x.reshape(-1, 3, 4)[..., :3].mean(1)
    for m, (i, k) in at.items():
        p, n = W[m][:2]; e = E[i:i + k]; key = np.unique(np.round(np.hstack([p * 500, n * 3])).astype(int), axis=0, return_inverse=True)[1].ravel(); s = np.stack([np.bincount(key, e[:, j]) for j in range(3)], 1) / np.bincount(key)[:, None]; e = s[key]; e = e / (ground + (1 - ground) * (1 + n[:, 2:]) / 2); W[m].append(e); g = e.mean(1); print('BAKED', m, len(p), 'corners, light 5 % 50 % 95 %:', np.percentile(g, (5, 50, 95)).round(3))
    return W

def home(u, t):
    """Every connected piece moved by whole pictures to the picture nearest 0, so that its places fit into 16 bits"""
    c = np.arange(len(u))
    while True:
        k = c.copy(); np.minimum.at(k, t.ravel(), np.repeat(c[t].min(1), 3)); k = k[k]
        if (k == c).all(): break
        c = k
    lo, hi = np.full((len(u), 2), 1e9), np.full((len(u), 2), -1e9); np.minimum.at(lo, c, u); np.maximum.at(hi, c, u); return u - np.round((lo + hi) / 2)[c]
def write(f, groups, mats, tex, raw=False):
    """groups: [(name, parent index or None, place, W)], in the frame of tram.py (nose -y, z up), written for three.js (raw: without light, colours halved, for look.py): x right, y up, nose -z. mats: name -> glTF material with '@picture' names in place of texture numbers"""
    B, V, A, img, nodes, meshes = b'', [], [], [], [], []; T = lambda v: np.c_[-v[:, 0], v[:, 2], v[:, 1]]
    def view(d, stride=0, target=None):
        nonlocal B; V.append(dict(buffer=0, byteOffset=len(B), byteLength=len(d), **({'byteStride': stride} if stride else {}), **({'target': target} if target else {}))); B += d + bytes(-len(d) % 4); return len(V) - 1
    def acc(x, kind, comp, norm=False, stride=0, target=34962, lim=False): A.append(dict(bufferView=view(x.tobytes(), stride, target), componentType=comp, count=len(x), type=kind, **({'normalized': True} if norm else {}), **(dict(min=x.min(0).tolist(), max=x.max(0).tolist()) if lim else {}))); return len(A) - 1
    names = [m for m in mats if any(m in W for *_, W in groups)]
    for *_, W in groups:
        for m, w in W.items():
            if m in mats and (w[2].min() < 0 or w[2].max() > 1): w[2] = home(w[2], w[4])
    U = {m: np.concatenate([np.c_[W[m][2][:, 0], 1 - W[m][2][:, 1]] for *_, W in groups if m in W]) for m in names}; far = float(max([np.abs(u).max() for u in U.values()] + [1])); wide = {m for m in names if U[m].min() < 0 or U[m].max() > 1}      # repeating pictures: places as 16 bit whole numbers, stretched by the material
    def stretch(o): return {k: dict(v, extensions=dict(KHR_texture_transform=dict(scale=[far, far]))) if isinstance(v, dict) and 'index' in v else stretch(v) for k, v in o.items()} if isinstance(o, dict) else o
    def fill(o):
        if isinstance(o, dict): return {k: fill(v) for k, v in o.items()}
        if isinstance(o, str) and o[:1] == '@':
            if o[1:] not in img: img.append(o[1:])
            return img.index(o[1:])
        return o
    M = [dict(name=m, **fill(stretch(mats[m]) if m in wide else mats[m])) for m in names]; tris = calls = 0
    for name, par, at, W in groups:
        P = []
        for m, w in W.items():
            p, n, u, c, t = w[:5]; e = w[5] if len(w) > 5 else np.ones_like(c); a = dict(POSITION=acc(T(p - np.asarray(at, float)).astype('<f4'), 'VEC3', 5126, lim=True), NORMAL=acc(np.c_[np.round(np.clip(T(n), -1, 1) * 127), np.zeros(len(n))].astype('i1'), 'VEC3', 5120, True, 4), TEXCOORD_0=acc(np.round(np.c_[u[:, 0], 1 - u[:, 1]] * (32767 / far if m in wide else 65535)).astype('<i2' if m in wide else '<u2'), 'VEC2', 5122 if m in wide else 5123, True))
            if m not in ('glass_inside', 'lamp_inside'): a['COLOR_0'] = acc(np.c_[np.round(np.clip(c * .5 if raw else c * e / AO, 0, 1) * 65535), np.full(len(c), 65535)].astype('<u2'), 'VEC4', 5123, True)
            P.append(dict(attributes=a, indices=acc(t.astype('<u2' if len(p) < 65536 else '<u4').ravel(), 'SCALAR', 5123 if len(p) < 65536 else 5125, target=34963), material=names.index(m))); tris += len(t); calls += 1
        meshes.append(dict(name=name, primitives=P)); nodes.append(dict(name=name, mesh=len(meshes) - 1, translation=T(np.array([at], float))[0].tolist()))
    for i, (_, par, _, _) in enumerate(groups):
        if par is not None: nodes[par].setdefault('children', []).append(i); a, b = nodes[i]['translation'], T(np.array([groups[par][2]], float))[0]; nodes[i]['translation'] = (np.array(a) - b).tolist()
    I = [dict(name=i, mimeType='image/webp', bufferView=view((pathlib.Path(tex) / f'{i}.webp').read_bytes())) for i in img]
    g = dict(asset=dict(version='2.0', generator='parts/vehicles/inside'), extensionsUsed=['EXT_texture_webp', 'KHR_materials_ior', 'KHR_mesh_quantization', 'KHR_texture_transform'], extensionsRequired=['EXT_texture_webp', 'KHR_mesh_quantization', 'KHR_texture_transform'], scene=0, scenes=[dict(nodes=[i for i, x in enumerate(groups) if x[1] is None])], nodes=nodes, meshes=meshes, materials=M, textures=[dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=i))) for i in range(len(I))], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], images=I, accessors=A, bufferViews=V, buffers=[dict(byteLength=len(B))])
    j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); f = pathlib.Path(f); f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(j) + len(B), len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + B); assert far < 16, f'picture places too wide for 16 bits: {far:.0f}'; print('WROTE', 'widest picture place', round(far, 1), {m: (len(w[0]), len(w[4])) for m, w in groups[0][3].items()}, f, round(f.stat().st_size / 1e6, 2), 'MB,', tris, 'triangles,', calls, 'draw calls'); return tris, calls
