# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Colours of the east row. Both are called by east.build(); the west side's skin.dress leaves these names alone."""
from base import *
SAP = HERE.parent / 'sapateiros/tex'; SIZE = dict(eplaster=5.2, eroof=2.64, estone=1.7, eframe=1.7)
# name of the shapes: material, tone (linear), difference from piece to piece
OF = dict(pane=('ewindow', (.92, .95, 1.), .3), soot=('estone', (.085, .082, .065), 0), plaster_low=('eplaster', (.5, .48, .4), 0), cream_low=('eplaster', (.58, .49, .32), 0), pale=('estone', (.68, .65, .57), .05), plaster=('eplaster', (.60, .575, .50), 0), cream=('eplaster', (.78, .66, .42), 0), stone=('eframe', (.36, .335, .29), .16), sash0=('egloss', (.44, .44, .41), .1), sash1=('egloss', (.25, .25, .235), .12), sash2=('egloss', (.075, .08, .072), .12), clay=('eroof', (.95, .95, .95), 0), mortar=('estone', (.36, .33, .28), 0), marble=('estone', (.62, .56, .50), .05), awn=('estone', (.78, .73, .61), .03), baker=('estone', (.47, .43, .40), .03), rag=('estone', (.74, .72, .66), 0), wood=('egloss', (.085, .035, .014), .1), leaf=('egloss', (.020, .038, .011), .35), zinc=('egloss', (.12, .14, .155), .06), shoe=('egloss', (.05, .035, .025), .6))
TONE = dict(E1=dict(plaster=(.68, .67, .63), plaster_low=(.60, .59, .55), stone=(.40, .385, .35)), E2=dict(plaster=(.76, .72, .585), plaster_low=(.50, .475, .395), stone=(.30, .275, .235), pale=(.80, .775, .69)), E3=dict(stone=(.47, .45, .40), upper=(.62, .59, .54), cream=(.92, .87, .67), cream_low=(.64, .59, .46)))          # E1 whiter, E2 yellowish and darker frames ['Partial view of Rua do Ouro', 2007], E3 cream [49420352528]
FIX = dict(shopglass_low='shoppane_e', green='egreen')
def materials(M):
    kit.mats.SIZE.update(SIZE); m = lambda n, *a, **k: M.__setitem__(n, kit.mats._material(n, *a, **k)); t = HERE / 'tex'
    m('eplaster', img='eplaster', tex=t, rough=.92, tint=True); m('estone', img='lime', tex=SAP, rough=.86, tint=True); m('eframe', img='eframe', tex=t, rough=.9, tint=True); m('edetail', img='eframe', tex=t, rough=.62, tint=True); next(q for q in M['edetail'].node_tree.nodes if q.type == 'TEX_IMAGE' and '_c' in q.image.name).image = bpy.data.images.load(str(HERE.parent / 'props/tex/props_detail.webp'), check_existing=True); m('eposter', img='eposter', tex=t, rough=.35); m('ecards', img='ecards', tex=t, rough=.45, tint=True); m('eware', img='eware', tex=t, rough=.8, tint=True); m('eawn', img='eawn', tex=t, rough=.9, tint=True); m('eleather', (.05, .025, .012), .5); m('eshutter', (.012, .060, .045), .6); m('eroof', img='eroof', tex=t, rough=.9, tint=True); m('egloss', rough=.6, tint=True)
    m('egreen', (.036, .058, .036), .55); m('ewindow', img='erooms', tex=t, rough=.05, ior=1.45, tint=True); m('elime', (.13, .50, .015), .45); m('ered', (.50, .012, .02), .7); m('epink', (.55, .03, .16), .8); m('enavy', (.015, .022, .07), .8); m('shoppane_e', (.03, .035, .035), .06, alpha=.16)          # no 'glass' in its name: the walk would make it a mirror
    for k, e in (('egoods', .18), ('egoods_lit', .26)): m(k, img='egoods', tex=t, rough=.7); n = M[k].node_tree; p = n.nodes['Principled BSDF']; n.links.new(next(q for q in n.nodes if q.type == 'TEX_IMAGE').outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e          # lamps in the shops, brightest in the bakery
    s = M['elace'] = bpy.data.materials.new('elace'); s.use_nodes = True; n, l = s.node_tree.nodes, s.node_tree.links; g = n.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(str(t / 'elace_c.webp'), check_existing=True); p = n['Principled BSDF']; k = n.new('ShaderNodeMath'); k.operation = 'ROUND'; l.new(g.outputs[0], p.inputs['Base Color']); l.new(g.outputs[1], k.inputs[0]); l.new(k.outputs[0], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .7          # cut out, not blended
    for name, f_ in (('edirt', t / 'edirt_c.webp'), ('egrime', SAP / 'grime_c.webp')):          # egrime: used by west.py
        s = M[name] = bpy.data.materials.new(name); s.use_nodes = True; n, l = s.node_tree.nodes, s.node_tree.links; g = n.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(str(f_), check_existing=True); p = n['Principled BSDF']; l.new(g.outputs[0], p.inputs['Base Color']); l.new(g.outputs[1], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .95; s.surface_render_method = 'BLENDED'
    return M
def dress(U):
    """Renames the materials of E1 to E3 in place and tones every stone; shared pieces once."""
    done = set()
    for k in ('E1', 'E2', 'E3'):
        u = U[k][0]; rnd = random.Random('skin' + k)
        for m in [*u.m.values(), *(q for _, q, _ in u.inst)]:
            if id(m) in done or not m.f: continue
            done.add(id(m)); t = [tuple(c) for c in m.t]; hi, g = -1, 1.
            for i, mat in enumerate(m.m):
                if mat in FIX: m.m[i] = FIX[mat]
                if mat not in OF: continue
                new, tone, dif = OF[mat]; tone = TONE[k].get(mat, tone); f = m.f[i]
                if mat == 'stone': z = [m.v[a][2] for a in f]; new = 'estone' if max(z) < 4.3 or min(z) > 15 and 'upper' in TONE[k] else new; tone = TONE[k].get('upper', tone) if min(z) > 15 else tuple(1.5 * c for c in tone) if max(z) < 4.3 and k != 'E3' else tone          # plain lime on the ground floor; frames above the gallery cleaner
                if min(f) > hi: g = 1 + rnd.uniform(-dif, dif)          # a new piece: none of its corners seen before
                hi = max(hi, *f)
                for a in f: t[a] = tuple(min(1., c * g * o) for c, o in zip(tone, m.t[a]))
                m.m[i] = new
            m.t = t
