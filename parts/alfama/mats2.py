# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Materials of the ground and the viewpoints: our own pictures (tex/) and those of the pavings of Rossio; everything else from parts/buildings/mats.py."""
import pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent / 'buildings')]
import mats
SQ = HERE.parent / 'calcada_square/tex'; TEX = HERE / 'tex'
SIZE = dict(slab=4.8, flag=7., square=3, whitewash=3, blocks=3.2, water=9., sett=4, cubes=3, white=3, black=3, brick=2, lioz=2.4, step=2.4, kerb=2.4, coping=2.4, azulejo=1.12, hedge=.6, soil=3, yard=3, **{k: v for k, v in mats.SIZE.items() if k in ('stone', 'plaster', 'wood', 'clay')})
def picture(name, col, nor=None, rough=.85, cut=False, strength=1.):
    """Plain glTF material: picture times vertex colour, relief, one roughness."""
    m = bpy.data.materials.new('alfama_' + name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; p.inputs['Roughness'].default_value = rough
    def img(f, cs): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.colorspace_settings.name = cs; t.image.alpha_mode = 'CHANNEL_PACKED'; return t
    c = img(col, 'sRGB'); a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(c.outputs[0], x.inputs[6]); l.new(a.outputs[0], x.inputs[7]); l.new(x.outputs[2], p.inputs['Base Color']); m['tint'] = 1
    if nor: k = n.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = strength; l.new(img(nor, 'Non-Color').outputs[0], k.inputs['Color']); l.new(k.outputs[0], p.inputs['Normal'])
    if cut: g = n.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .45; l.new(c.outputs[1], g.inputs[0]); l.new(g.outputs[0], p.inputs['Alpha'])
    m.use_backface_culling = not cut; return m
def materials():
    M = mats.materials(TEX); T = lambda k: (TEX / f'{k}_c.webp', TEX / f'{k}_n.webp')
    for k, r in (('sett', .62), ('cubes', .72), ('brick', .8), ('hedge', .8)): M[k] = picture(k, *T(k), r)
    M['square'] = M['cubes']; M['flag'] = picture('slabs', *T('slabs'), .85); M['slab'] = picture('slabs', *T('slabs'), .85); M['azulejo'] = picture('azulejo', *T('azulejo'), .18); M['white'] = M['black'] = M['cubes']
    M['lioz'] = M['step'] = M['coping'] = picture('lioz', SQ / 'lioz_color.webp', SQ / 'lioz_normal.webp', .7); M['skirt'] = M['kerb'] = picture('kerb', SQ / 'kerb_color.webp', SQ / 'kerb_normal.webp', .75)
    M['whitewash'] = picture('whitewash', *T('church_plaster'), .9); M['blocks'] = picture('blocks', *T('blocks'), .85); M['greeniron'] = mats._material('alfama_greeniron', (.012, .040, .028), .45)
    M['soil'] = picture('soil', HERE.parent / 'castle/tex/gravel.webp', HERE.parent / 'castle/tex/gravel_n.webp', .95); M['yard'] = M['soil']
    M['leaves'] = picture('leaves', TEX / 'leaves_c.webp', None, .85, True); M['twigs'] = picture('twigs', TEX / 'twigs_c.webp', None, .7, True)
    M['steel'] = mats._material('alfama_rail', (.30, .295, .285), .38, .45); M['groove'] = mats._material('alfama_groove', (.012, .011, .010), .9); M['water'] = picture('water', *T('pool'), .10); M['water'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .16; M['timber'] = mats._material('alfama_timber', rough=.8, tint=True); M['steelpost'] = mats._material('alfama_post', (.16, .17, .17), .45, .6)
    return M
def uvs(mat):
    s = SIZE.get(mat, 1)
    def f(c, n): a = np.abs(n).argmax(1)[:, None]; return np.where(a == 0, c[:, [1, 2]], np.where(a == 1, c[:, [0, 2]], c[:, [0, 1]]))/s
    return f
