# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Materials shared by every side of the square. Importing this builds nothing.
    from mats import materials, autouv, THIN
    M = materials(TEX, {'facade_X': False})     # TEX: folder with the .webp maps; facades: painted sheet name -> True if vertex colours tint it
    uvs = autouv({'X': sheet})                  # sheet has y0, y1, z0, z1; then build(mesh, name, coll, M, uvs, origin)
A map missing from TEX is taken from this part's own tex/ folder, so only new facades have to be painted."""
import pathlib, bpy, numpy as np
KIT = pathlib.Path(__file__).resolve().parent / 'tex'
PANE = .05      # normal map strength of the upper windows; tex.pane paints their waves 1 / PANE too steep, to use all 256 levels

def _material(name, col=(1, 1, 1), rough=.6, metal=0, ior=1.5, alpha=1, emit=None, tint=False, img=None, wavy=False, tex=KIT, figures=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; p = n['Principled BSDF']; I = p.inputs
    I['Base Color'].default_value = (*col, 1); I['Roughness'].default_value = rough; I['Metallic'].default_value = metal; I['IOR'].default_value = ior; src = None
    def image(suffix, nc):
        f = figures / (img + dict(c='', n='_n', r='_orm')[suffix] + '.webp') if figures else pathlib.Path(tex) / f'{img}_{suffix}.webp'
        if not figures and not f.exists(): f = KIT / f.name
        if not f.exists(): return None
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if nc else 'sRGB'; return t
    if img:
        src = image('c', False).outputs[0]; nm, rg = image('n', True), image('r', True)
        if nm: k = n.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = 1; l.new(nm.outputs[0], k.inputs['Color']); l.new(k.outputs[0], I['Normal'])
        if rg: s = n.new('ShaderNodeSeparateColor'); l.new(rg.outputs[0], s.inputs[0]); l.new(s.outputs[1], I['Roughness'])
        if rg and figures: l.new(s.outputs[2], I['Metallic'])
    if wavy and alpha < 1:      # computed waves: an 8 bit picture of so faint a slope arrives in steps and tears the mirrored skyline. Not exported; the viewer makes its own
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.4; t.inputs['Detail'].default_value = 0; g = n.new('ShaderNodeNewGeometry'); l.new(g.outputs['Position'], t.inputs['Vector']); k = n.new('ShaderNodeBump'); k.inputs['Distance'].default_value = .004; l.new(t.outputs[0], k.inputs['Height']); l.new(k.outputs[0], I['Normal'])
    elif wavy: t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(KIT / 'pane_n.webp'), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; k = n.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = PANE; l.new(t.outputs[0], k.inputs['Color']); l.new(k.outputs[0], I['Normal'])
    if tint:
        a = n.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; m['tint'] = 1
        if src: x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; l.new(src, x.inputs[6]); l.new(a.outputs[0], x.inputs[7]); src = x.outputs[2]
        else: src = a.outputs[0]
    if src: l.new(src, I['Base Color'])
    if alpha < 1: I['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    if emit: I['Emission Color'].default_value = (*emit[:3], 1); I['Emission Strength'].default_value = emit[3]
    return m

def materials(tex=KIT, facades={}, figures=None):
    """All materials by name. figures: second folder for the sculpted figures' maps (parts/statues/tex), after this part's own tex/."""
    material = lambda *a, **k: _material(*a, tex=tex, **k)
    M = {k: material(k, img=k, rough=.9, tint=t) for k, t in facades.items()}
    for k in ('stone', 'plaster', 'clay', 'cloth', 'masonry', 'scales'): M[k] = material(k, img=k, rough=.9, tint=True)
    M['edge'] = material('edge', img='edge', rough=.65); M['marble'] = material('marble', img='marble', rough=.24, tint=True); M['gloss'] = material('gloss', rough=.14, tint=True); M['opal'] = material('opal', (.75, .70, .58), .3, emit=(1, .62, .30, .9))
    M['matte'] = material('matte', rough=.7, tint=True); M['wood'] = material('wood', img='wood', rough=.38); M['hill'] = material('hill', img='hill', rough=.95)
    M['glass'] = material('glass', img='interiors', rough=.03, ior=1.8, wavy=True); M['shopglass'] = material('shopglass', (.86, .93, .95), .03, 1, alpha=.075, wavy=True)
    for k, a in dict(green=((.010, .060, .042), .38), iron=((.018, .021, .021), .45), greeniron=((.010, .082, .055), .40), rediron=((.095, .030, .022), .5), wine=((.085, .022, .018), .5), white=((.66, .66, .63), .42), lead=((.085, .092, .10), .55), pipe=((.40, .38, .32), .6),
                     rubber=((.012, .012, .012), .6), grey=((.42, .42, .40), .5), bronze=((.040, .042, .038), .38)).items(): M[k] = material(k, *a)
    M['gilt'] = material('gilt', (.62, .44, .16), .35, 1); M['lit'] = material('lit', (.8, .5, .25), emit=(1, .60, .28, .22)); M['azulejo'] = material('azulejo', img='azulejo', rough=.15); M['rattan'] = material('rattan', img='rattan', rough=.6)
    M['alu'] = material('alu', (.50, .51, .52), .24, 1); M['glow'] = material('glow', (.8, .5, .2), emit=(1, .56, .22, 2.4)); M['cool'] = material('cool', (.8, .8, .8), emit=(.9, .95, 1, .55))
    M['cove'] = material('cove', (.8, .8, .8), emit=(1, .95, .88, 2.8)); M['covewarm'] = material('covewarm', (.8, .7, .5), emit=(1, .74, .46, 2.8))     # strips hidden behind the shop headers: they light the rooms in the bake, nobody sees them from the square
    M['medal'] = material('medal', rough=.5, tint=True)      # dark bronze, its patina in the vertex colours
    M['lampglass'] = material('lampglass', (.62, .66, .64), .06, ior=1.8, alpha=.28)
    if (KIT / 'wares_c.webp').exists() or (pathlib.Path(tex) / 'wares_c.webp').exists(): M['wares'] = material('wares', img='wares', rough=.28, tint=True)     # souvenirs and postcards: tex.wares
    M['canvas'] = material('canvas', rough=.9, tint=True, emit=(1, .95, .86, .055))     # underside of a parasol or awning: daylight through the cloth, as a modest glow that needs no special shader
    for k in ('dolphin', 'nicola_woman', 'nicola_man', 'putti') if figures else ():      # sculpted: ours (figures.py) first, else from parts/statues
        f = next((f for f in (KIT, pathlib.Path(figures)) if (f / f'{k}.webp').exists()), None)
        if f: M['fig_' + k] = material('fig_' + k, img=k, rough=.6, figures=f)
    return M

THIN = {'iron', 'greeniron', 'rediron', 'gilt', 'alu', 'bronze', 'shopglass', 'glow', 'opal', 'cool', 'cove', 'covewarm', 'rubber', 'lampglass'}
SIZE = dict(marble=.9, scales=.4, masonry=12, rattan=.16, stone=1.7, plaster=2.6, clay=.9, wood=1.1, cloth=1.4)
def _sheet(b, c, n, x0):
    d = c[:, 0] - x0; a = np.abs(n); side, flat = (a[:, 1] > .8) * d, (a[:, 2] > .8) * d
    y = c[:, 1] + np.where(c[:, 1] + side > b.y1, -side, side); z = c[:, 2] + np.where(c[:, 2] - flat < b.z0, flat, -flat)
    return np.stack([(y - b.y0) / (b.y1 - b.y0), (z - b.z0) / (b.z1 - b.z0)], 1)
def autouv(sheets, x0=0):
    """Automatic UVs: painted sheets are projected flat on the wall, everything else is box-mapped at its real size.
    x0: the wall plane. Faces that turn away from it read the sheet by their depth too, or undersides and flanks smear into streaks."""
    def of(mat):
        if mat.startswith('facade'): b = sheets[mat[7:]]; return lambda c, n: _sheet(b, c, n, x0)
        s = SIZE.get(mat, 1)
        def f(c, n):
            a = np.abs(n).argmax(1)[:, None]; return np.where(a == 0, c[:, [1, 2]], np.where(a == 1, c[:, [0, 2]], c[:, [1, 0]])) / s
        return f
    return of
