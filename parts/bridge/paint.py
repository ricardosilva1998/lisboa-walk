# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Materials, texture coordinates and the vertex colour 'wear' (paint colour, fading, dirt, rust). Used by build.py."""
import math
import bpy
import numpy as np
from tex import TEX, sm
# builder material: (texture, tile u and v in metres or None = the shape brings its own coordinates, linear paint colour)
MAT = {'tower': ('paint', (4, 4), (.44, .066, .041)), 'truss': ('weathered', (4, 4), (.36, .15, .115)), 'cable': ('weathered', (4, 4), (.34, .045, .028)), 'rail': ('weathered', (4, 4), (.27, .060, .042)),
       'concrete': ('concrete', (12, 17), (1, 1, 1)), 'pier': ('pier', None, (1, 1, 1)), 'road': ('road', None, (1, 1, 1)), 'vroad': ('vroad', None, (1, 1, 1)), 'panel': ('panel', (2.4, 2.4), (.62, .30, .22)),
       'steel': ('galv', (2, 2), (.27, .25, .205)), 'glass': ('glass', (6, 8), (1, 1, 1)), 'worn': ('worn', None, (1, 1, 1)), 'bolt': ('paint', (4, 4), (.36, .062, .04)),
       'holes': ('holes', None, (.36, .15, .115)), 'grate': ('grate', None, (.20, .125, .095))}          # truss bars with rows of holes; ladders to see through: road grating from below, sleepers
BAND, BANDH, FOOT = 8.35, 1.45, 10.2                           # splice bands on the tower legs (photos 127, 148)

def material(tex):
    m = bpy.data.materials.new('bridge_' + tex); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; new, link = nt.nodes.new, nt.links.new
    def img(kind, cs): n = new('ShaderNodeTexImage'); n.image = bpy.data.images.load(str(TEX/f'{tex}_{kind}.webp'), check_existing=True); n.image.colorspace_settings.name = cs; return n.outputs[0]
    nm = new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; link(img('normal', 'Non-Color'), nm.inputs['Color']); link(nm.outputs[0], b.inputs['Normal'])
    sep = new('ShaderNodeSeparateColor'); link(img('orm', 'Non-Color'), sep.inputs[0]); link(sep.outputs['Green'], b.inputs['Roughness']); link(sep.outputs['Blue'], b.inputs['Metallic'])
    mx = new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; at = new('ShaderNodeVertexColor'); at.layer_name = 'wear'
    col = [s for s in mx.inputs if s.type == 'RGBA']; link(img('base', 'sRGB'), col[0]); link(at.outputs['Color'], col[1]); link([s for s in mx.outputs if s.type == 'RGBA'][0], b.inputs['Base Color'])
    if tex == 'glass': b.inputs['IOR'].default_value = 1.5; b.inputs['Alpha'].default_value = .55   # one sees the frame and the sky through it
    if tex == 'road': m.use_backface_culling = True                      # not drawn from below, there the ladder of the grating shows the sky
    if tex in ('grate', 'worn'):
        g = new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .42; link(next(n for n in nt.nodes if n.type == 'TEX_IMAGE' and '_base' in n.image.name).outputs['Alpha'], g.inputs[0]); link(g.outputs[0], b.inputs['Alpha'])
    return m

def bands(z0, z1):
    """Heights where a leg needs a ring of corners: every length between two splices has its own tone."""
    k = [FOOT + BAND*i for i in range(1, 30)]; return [z0] + [z for z in k if z0 + .3 < z < z1 - .3] + [z1]

def finish(me, b, name, seed=0, lightmap=False):
    """Texture coordinates and colours for a mesh of builder b."""
    nf, nl = len(me.polygons), len(me.loops); g = lambda c, k, n, t=np.float32: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t))
    tot = g(me.polygons, 'loop_total', nf, np.int32); start = g(me.polygons, 'loop_start', nf, np.int32); N = g(me.polygons, 'normal', 3*nf).reshape(-1, 3); C = g(me.polygons, 'center', 3*nf).reshape(-1, 3)
    co = g(me.vertices, 'co', 3*len(me.vertices)).reshape(-1, 3); P = co[g(me.loops, 'vertex_index', nl, np.int32)]; f = np.repeat(np.arange(nf), tot); assert (np.diff(start) == tot[:-1]).all()
    kind = np.array(b.m); piece = np.array(b.piece); rnd = np.random.default_rng(100 + seed); R = rnd.uniform(-1, 1, (piece.max() + 1, 4)); r = R[piece]; mats = list(MAT)
    # coordinates: u level along the face, v up the face, in metres
    t = np.stack([-N[:, 1], N[:, 0], 0*N[:, 0]], 1); flat = abs(N[:, 2]) > .92; t[flat] = (1, 0, 0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.cross(N, t); t[flat & (N[:, 2] < 0)] *= -1; uv = np.stack([(P*t[f]).sum(1), (P*up[f]).sum(1)], 1)
    for i, k in enumerate(mats):
        s = (kind == i)[f]
        if MAT[k][1] and s.any(): uv[s] = (uv[s] + (0 if k in ('glass', 'panel') else 7*r[f][s, :2]))/MAT[k][1]
    for i, q in b.uv.items(): uv[start[i]:start[i] + tot[i]] = q
    # colours
    base = np.array([MAT[k][2] for k in mats])[kind].astype(np.float32); c = np.repeat(base*(1 + .07*r[:, 2:3]), tot, 0); own = np.zeros(nf, bool)
    for i, q in b.tint.items(): c[start[i]:start[i] + tot[i]] = [q(p) for p in P[start[i]:start[i] + tot[i]]] if callable(q) else np.array(q)*(1 + .05*r[i, 2]); own[i] = True
    F = lambda k: ((kind == mats.index(k)) & ~own)[f]
    s = F('tower'); z = P[s, 2]; n = np.floor((C[f][s, 2] - FOOT)/BAND).astype(int); tone = np.random.default_rng(9 + seed).uniform(-1, 1, (160, 2)); q = c[s]; n = 4*n + (abs(N[f][s, 0]) > .7)*2 + (N[f][s].sum(1) > 0)
    q *= (1 + .16*sm(20, 185, z) + .085*tone[n % 160, 0])[:, None]; pale = np.array([.44, .175, .115]); a = (.08 + .17*sm(60, 190, z))[:, None]; q = q*(1 - a) + pale*a                                     # bleached towards the top
    on = np.isin(piece, list(b.splice))[f][s]; q[on] *= (.75 + .07*tone[n % 160, 1])[on][:, None]; c[s] = q
    s = F('truss') | F('holes'); x = abs(C[f][s, 0]); out = np.sign(C[f][s, 0])*N[f][s, 0]; nz = N[f][s, 2]; q = c[s]; west = (C[f][s, 0] < 0)[:, None]                                                          # outer planes pale and pink from the sun, inside brown and dirty
    inner = np.clip(1 - sm(9.8, 10.4, x) + .55*sm(.5, .9, -nz) + .35*sm(.3, .9, -out), 0, 1)[:, None]; faded = np.array([.40, .205, .165])*(1 + .06*west); dark = np.array([.59, .36, .275])*(1 + .42*sm(.5, .95, -nz))[:, None]
    o = np.clip(.55 + .45*out + .35*np.maximum(nz, 0), .25, 1)[:, None]; w = 1 + .10*r[f][s, 3:4]; c[s] = (q*(1 - o) + faded*o)*(1 - inner)*w + dark*inner*w
    primer = (r[f][s, 1:2] > .80)*inner*.8; c[s] = c[s]*(1 - primer) + np.array([.22, .055, .038])*primer; rust = np.clip(r[f][s, 0:1]*1.6 - 1., 0, .4)*inner; c[s] = c[s]*(1 - rust) + np.array([.12, .058, .036])*rust                                                                                # some pieces have lost their paint
    s = F('concrete'); under = sm(.5, .95, -N[f][s, 2]); c[s] *= (1 + .22*under)[:, None]*np.array([1, .99, .96])*(1 - under[:, None]*np.array([0, .07, .19]))
    s = F('steel'); c[s] *= (.86 + .14*r[f][s, 3:4]); under = sm(.3, .95, -N[f][s, 2]); c[s] *= (1 - .3*under)[:, None]
    thin = np.isin(piece, list(b.thin))[f]                                                    # thin bars: one point of the picture and one colour, then their corners are stored once
    if thin.any():
        p = piece[f][thin]; k = np.bincount(p)
        for a in (uv, c):
            for j in range(a.shape[1]): a[thin, j] = (np.bincount(p, a[thin, j])/np.maximum(k, 1))[p]
    c = np.clip(c, 0, 1); me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel())
    ca = me.color_attributes.new('wear', 'BYTE_COLOR', 'CORNER'); ca.data.foreach_set('color', np.concatenate([c, np.ones((nl, 1))], 1).astype(np.float32).ravel()); me.color_attributes.active_color = ca
