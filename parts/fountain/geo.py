# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Mesh, texture and material helpers for the fountain (run inside Blender)."""
import math, pathlib
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; CACHE = HERE / 'cache'; NEW = TEX      # NEW: where save_tex writes; a trial build has its own folder

# ---------- meshes
def mesh(name, pieces, sharp=40):
    """pieces: dicts with v (n,3), f (m,3 or 4), uv (m,k,2), optional col (n,3) and lm (m,k,2). In the `lightmap` layer every piece fills its own strip of 0..1, higher for larger pieces,
    laid out like lm, or like uv when that already is an unfolding without overlaps."""
    span = np.sqrt([max(sum(np.linalg.norm(np.cross(p['v'][f[:, k]] - p['v'][f[:, 0]], p['v'][f[:, k + 1]] - p['v'][f[:, 0]]), axis=1).sum() for k in range(1, f.shape[1] - 1)), 1e-6) for p in pieces for f in [np.asarray(p['f'])]])
    span = np.maximum(span / span.sum(), .2 / len(pieces)); span /= span.sum(); low = np.cumsum(span) - span
    me = bpy.data.meshes.new(name); n = 0; V, I, S, UV, LM, C = [], [], [], [], [], []; loops = 0
    for i, p in enumerate(pieces):
        f = np.asarray(p['f'], 'i4'); uv = np.asarray(p['uv'], 'f4').reshape(-1, 2); V.append(np.asarray(p['v'], 'f4')); I.append((f + n).ravel())
        S.append(loops + np.arange(0, f.size, f.shape[1], dtype='i4')); loops += f.size; n += len(p['v']); UV.append(uv)
        q = np.asarray(p.get('lm', uv), 'f8').reshape(-1, 2); q = (q - q.min(0)) / np.maximum(np.ptp(q, 0), 1e-9) * .98 + .01; q[:, 1] = low[i] + q[:, 1] * span[i]; LM.append(q)
        c = np.asarray(p['col'], 'f4') if 'col' in p else np.ones((len(p['v']), 3), 'f4'); C.append(c if c.shape[1] == 4 else np.column_stack([c, np.ones(len(c), 'f4')]))      # rgb or rgba
    V = np.vstack(V); I = np.concatenate(I); S = np.concatenate(S)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(I)); me.loops.foreach_set('vertex_index', I)
    me.polygons.add(len(S)); me.polygons.foreach_set('loop_start', S)
    me.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.vstack(UV).ravel()); me.uv_layers.new(name='lightmap').uv.foreach_set('vector', np.vstack(LM).ravel())
    if any('col' in p for p in pieces):
        me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.vstack(C).ravel())
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(S), bool)); me.set_sharp_from_angle(angle=math.radians(sharp)); return me

def volume(v, f):
    """Signed volume of a closed mesh of triangles or quads: negative when its faces look inwards."""
    v = np.asarray(v, float); v = v - v.mean(0); return sum((np.cross(v[f[:, 0]], v[f[:, k]]) * v[f[:, k + 1]]).sum() for k in range(1, f.shape[1] - 1)) / 6

def lathe(prof, seg, rmod=None, vv=None, disp=None):
    """Revolve rows of (r, z[, octagon weight]) about Z, solid on the left of the profile. uv = (turn 0..1, metres along the profile).
    Octagon flats face 0, 45, ... degrees; weight 2 is a square with cut corners whose faces look along the diagonals. rmod(theta, t, r) adds to the radius (t runs 0..1 along the profile); disp(turn 0..1, profile) gives metres along the surface normal;
    vv replaces the v coordinate of each row (water uses seconds)."""
    p = np.asarray(prof, float); m = len(p); th = np.arange(seg) / seg * 2 * np.pi; w = p[:, 2] if p.shape[1] > 2 else np.zeros(m)
    k = 1 / np.cos((th + np.pi / 8) % (np.pi / 4) - np.pi / 8) - 1; e = np.abs(th % (np.pi / 2) - np.pi / 4); sq = np.minimum(1 / np.cos(e), 1.1796 / np.cos(np.pi / 4 - e)) - 1      # sq: square with its corners cut at 33.75 degrees
    w = w[:, None]; r = p[:, :1] * (1 + np.minimum(w, 2 - w) * k[None] + np.maximum(w - 1, 0) * sq[None]); z = np.broadcast_to(p[:, 1:2], r.shape)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]); T = L if vv is None else np.asarray(vv, float)
    if rmod is not None: r = r + rmod(th[None], (L / L[-1])[:, None], r)
    if disp is not None: d = disp((th / (2 * np.pi))[None], p); r = r + d * np.gradient(p[:, 1], L)[:, None]; z = z - d * np.gradient(p[:, 0], L)[:, None]
    V = np.stack([r * np.cos(th), r * np.sin(th), z], -1).reshape(-1, 3)
    j, i = np.meshgrid(np.arange(m - 1), np.arange(seg), indexing='ij'); i2 = (i + 1) % seg
    F = np.stack([j * seg + i, j * seg + i2, (j + 1) * seg + i2, (j + 1) * seg + i], -1).reshape(-1, 4)
    c = lambda a, b: np.stack([a / seg, T[b]], -1)
    return dict(v=V, f=F, uv=np.stack([c(i, j), c(i + 1, j), c(i + 1, j + 1), c(i, j + 1)], 2).reshape(-1, 4, 2))

def prism(outline, levels, step=.1, cap=True):
    """Closed counter-clockwise outline pushed through levels of (inset, z). Returns the sides (uv = metres round, metres up) and the top cap (uv = x, y)."""
    P = np.asarray(outline, float); n = len(P); d = np.roll(P, -1, 0) - P; ln = np.linalg.norm(d, axis=1); d /= ln[:, None]
    en = np.stack([d[:, 1], -d[:, 0]], 1); b = en + np.roll(en, 1, 0); b /= (1 + (en * np.roll(en, 1, 0)).sum(1))[:, None]   # edge normals, corner bisectors
    base, off, s, edge = [], [], [], []; s0 = 0
    for i in range(n):
        m = max(1, math.ceil(ln[i] / step)); t = np.linspace(0, 1, m + 1)[:, None]; base.append(P[i] + t * (P[(i + 1) % n] - P[i]))
        o = np.repeat(en[i:i + 1], m + 1, 0); o[0] = b[i]; o[-1] = b[(i + 1) % n]; off.append(o); s.append(s0 + t[:, 0] * ln[i]); edge.append(np.full(m + 1, i)); s0 += ln[i]
    base, off, s, edge = np.vstack(base), np.vstack(off), np.concatenate(s), np.concatenate(edge); k = len(base); lv = np.asarray(levels, float)
    h = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(lv, axis=0).T))])
    V = np.vstack([np.column_stack([base - t * off, np.full(k, z)]) for t, z in lv]); q = np.nonzero(edge[:-1] == edge[1:])[0]
    F = np.vstack([np.stack([l * k + q, l * k + q + 1, (l + 1) * k + q + 1, (l + 1) * k + q], 1) for l in range(len(lv) - 1)])
    U = np.vstack([np.stack([np.column_stack([s[a], np.full(len(q), h[l + e])]) for a, e in ((q, 0), (q + 1, 0), (q + 1, 1), (q, 1))], 1) for l in range(len(lv) - 1)])
    out = [dict(v=V, f=F, uv=U)]
    if cap:
        top = base - lv[-1, 0] * off; cv = np.vstack([np.column_stack([top, np.full(k, lv[-1, 1])]), [[*top.mean(0), lv[-1, 1]]]]); cf = np.stack([np.full(len(q), k), q, q + 1], 1)
        out.append(dict(v=cv, f=cf, uv=cv[cf][:, :, :2]))
    return out

def obj(name, me, coll, mat=None, loc=(0, 0, 0), rot=0.):
    o = bpy.data.objects.new(name, me); coll.objects.link(o); o.location = loc; o.rotation_euler.z = rot
    if mat and not me.materials: me.materials.append(mat)
    return o

# ---------- textures
def fbm(h, w, beta=2., seed=0, aniso=(1, 1), lo=1):
    """Tileable noise, mean 0, deviation 1. Larger aniso along an axis smooths that axis (streaks run along it)."""
    rng = np.random.default_rng(seed); f = np.hypot(np.fft.fftfreq(h)[:, None] * h * aniso[0], np.fft.rfftfreq(w)[None] * w * aniso[1])
    a = np.where(f >= lo, f, np.inf) ** (-beta / 2); z = np.fft.irfft2(a * np.exp(2j * np.pi * rng.random(a.shape)), s=(h, w)); return ((z - z.mean()) / z.std()).astype('f4')

def nmap(h, sx, sy, wrap=(True, True)):
    """Normal map from heights in metres; sx, sy are metres per pixel. Row 0 is the top of the picture (v = 1)."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * sx); gy = (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / (2 * sy)
    if not wrap[1]: gx[:, [0, -1]] = 0
    if not wrap[0]: gy[[0, -1]] = 0
    n = np.stack([-gx, -gy, np.ones_like(h)], -1); return (n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5).astype('f4')

srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)

def save_tex(name, a, color=True, q=88, half=False):
    """Write tex/<name>.webp from a float picture (rows from the top, linear values) and return it as a Blender image."""
    import OpenImageIO as oiio
    a = np.asarray(a, 'f4'); NEW.mkdir(exist_ok=True)
    if half: a = a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3))      # masks need less than colour
    if color: a = np.concatenate([srgb(a[..., :3]), a[..., 3:]], -1)
    b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); p = NEW / f'{name}.webp'
    spec = oiio.ImageSpec(b.shape[1], b.shape[0], b.shape[2], 'uint8'); spec.attribute('Compression', f'webp:{q}'); o = oiio.ImageOutput.create(str(p))
    assert o and o.open(str(p), spec), oiio.geterror(); o.write_image(b); o.close(); return load_tex(name, color, NEW)

def load_tex(name, color=True, folder=TEX):
    img = bpy.data.images.load(str(folder / f'{name}.webp'), check_existing=True)       # saved relative by save_as_mainfile(relative_remap=True)
    img.colorspace_settings.name = 'sRGB' if color else 'Non-Color'; return img

def material(name, base=None, normal=None, orm=None, vcol=False, color=(1, 1, 1), rough=.5, metal=0., alpha=1., blend=False, nstrength=1., glow=None, cut=False):
    """Principled BSDF fed only by image textures (or plain values), in the shapes the glTF exporter understands. orm: green = roughness, blue = metallic."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Alpha'].default_value = alpha
    tex = lambda img: (lambda n: (setattr(n, 'image', img), n)[1])(nt.nodes.new('ShaderNodeTexImage'))
    if base:
        t = tex(base); out = t.outputs['Color']
        if vcol:
            mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1
            va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'; L(t.outputs['Color'], mix.inputs['A']); L(va.outputs['Color'], mix.inputs['B']); out = mix.outputs['Result']
        L(out, b.inputs['Base Color'])
        if blend and vcol:      # picture alpha times the alpha painted on the mesh
            mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(t.outputs['Alpha'], mu.inputs[0]); L(va.outputs['Alpha'], mu.inputs[1]); L(mu.outputs[0], b.inputs['Alpha'])
        elif blend: L(t.outputs['Alpha'], b.inputs['Alpha'])
        elif cut:      # alpha as a mask: the exporter reads Round as alphaMode MASK with cutoff 0.5, and the viewer draws it with the solid things
            r = nt.nodes.new('ShaderNodeMath'); r.operation = 'ROUND'; L(t.outputs['Alpha'], r.inputs[0]); L(r.outputs[0], b.inputs['Alpha'])
    elif vcol:      # one colour times the shade painted on the mesh
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'; mix.inputs['Factor'].default_value = 1; mix.inputs['A'].default_value = (*color, 1)
        va = nt.nodes.new('ShaderNodeVertexColor'); va.layer_name = 'Col'; L(va.outputs['Color'], mix.inputs['B']); L(mix.outputs['Result'], b.inputs['Base Color'])
    if normal:
        t = tex(normal); nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstrength; L(t.outputs['Color'], nm.inputs['Color']); L(nm.outputs['Normal'], b.inputs['Normal'])
    if orm:
        t = tex(orm); sep = nt.nodes.new('ShaderNodeSeparateColor'); L(t.outputs['Color'], sep.inputs['Color']); L(sep.outputs['Green'], b.inputs['Roughness']); L(sep.outputs['Blue'], b.inputs['Metallic'])
    if glow: L(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow      # spray scatters light whichever way its card faces; the light and dark of the picture stay in it
    if blend or alpha < 1: m.surface_render_method = 'BLENDED'
    return m
