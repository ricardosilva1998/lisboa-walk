# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Materials for both rows and the ground: names of the shapes become tiled pictures with a tone. Pictures: our own tex/ (ground) and those of Rua dos Sapateiros (read only)."""
from base import *
import skin_east
SAP = HERE.parent / 'sapateiros/tex'; SIZE = dict(lime=1.7, stucco=2.6, rooftile=.9, asphalt=4.)
OF = dict(foot=('lime', (.46, .44, .40), .06), stone=('lime', (.50, .48, .43), .07), plaster=('stucco', (.62, .60, .55), .02), cream=('stucco', (.66, .56, .36), .02), violet=('stucco', (.42, .51, .60), .02), marble=('lime', (.55, .55, .54), .03), **{k: skin_east.OF[k] for k in ('shoe', 'awn', 'clay', 'leaf', 'soot', 'wood')}, bare=('lime', (.46, .42, .35), .15))
TONE = dict(H1=dict(upper=(.42, .39, .335), stone=(.47, .44, .38), plaster=(.66, .62, .52)), H2=dict(cream=(.63, .59, .53), upper=(.50, .455, .385), stone=(.63, .62, .615), foot=(.56, .53, .49)), H3=dict(upper=(.45, .42, .36), stone=(.50, .48, .43), violet=(.35, .47, .62)), H4=dict(upper=(.48, .42, .32), cream=(.76, .69, .43), stone=(.55, .49, .37)))          # H2 greyish cream over pale stone, H3 pale blue, H4 pale lemon with yellowish stone [The lift hotel ale hop; Commons 52072204747, April 2022]
def materials():
    M = kit.clay(); own = {p.name.split('_')[0] for p in (HERE / 'tex').glob('*_c.webp')}; m = lambda n, **k: M.__setitem__(n, kit.mats._material(n, img=n, tex=HERE / 'tex' if n in own else SAP, **k))
    m('lime', rough=.85, tint=True); m('stucco', rough=.92, tint=True); m('rooftile', rough=.88, tint=True); m('asphalt', rough=.88); m('calcada', rough=.66); [M.__setitem__(n, kit.mats._material(n, c, r)) for n, c, r in (('yellow', (.62, .33, .012), .5), ('board', (.60, .58, .52), .5), ('joint', (.20, .19, .17), .9), ('wframe', (.012, .020, .040), .45))]
    s = M['wgrime'] = bpy.data.materials.new('wgrime'); s.use_nodes = True; n, l = s.node_tree.nodes, s.node_tree.links; g = n.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(str(SAP / 'grime_c.webp'), check_existing=True); p = n['Principled BSDF']; l.new(g.outputs[0], p.inputs['Base Color']); l.new(g.outputs[1], p.inputs['Alpha']); p.inputs['Roughness'].default_value = .95; s.surface_render_method = 'BLENDED'          # rain and dirt films of the west row
    for n, c, r in (('wdark', (.014, .013, .012), .95), ('wfloor', (.055, .045, .036), .7), ('wmat', (.02, .018, .016), .95), ('wpanel', (.095, .048, .022), .6), ('wplain', (.17, .145, .11), .9), ('wmetal', (.17, .175, .17), .7), ('wsteel', (.42, .42, .41), .35), ('wgreen', (.020, .050, .034), .6), ('wbrown', (.060, .030, .017), .6)): M[n] = kit.mats._material(n, c, r)
    m('wroom', rough=.95); m('wstock', rough=.8); m('wline', rough=.8)          # goods of the west shops, their lamps as a weak glow of the picture itself; worn road paint
    for k, e in (('wroom', .14), ('wstock', .16), ('wline', 0)):
        t = M[k].node_tree; g = next(q for q in t.nodes if q.type == 'TEX_IMAGE'); p = t.nodes['Principled BSDF']; p.inputs['Specular IOR Level'].default_value = .15
        if e: t.links.new(g.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = e
        if k != 'wroom': c = t.nodes.new('ShaderNodeMath'); c.operation = 'ROUND'; t.links.new(g.outputs[1], c.inputs[0]); t.links.new(c.outputs[0], p.inputs['Alpha'])          # cut out, not blended
    s = M['wdirt'] = M['wgrime'].copy(); s.name = 'wdirt'; next(q for q in s.node_tree.nodes if q.type == 'TEX_IMAGE').image = bpy.data.images.load(str(HERE / 'tex/wdirt_c.webp'), check_existing=True)
    return M
def dress(U):
    """Renames the materials of all units in place and gives every piece its tone."""
    kit.mats.SIZE.update(SIZE)
    for k, (u, _, _) in U.items():
        rnd = random.Random(k); done = set()
        for m in [*u.m.values(), *(q for _, q, _ in u.inst)]:
            if id(m) in done or not m.f: continue
            done.add(id(m)); tint = [tuple(t) for t in m.t]; z = np.array(m.v, float)[:, 2]; last, g = None, 1.
            for i, mat in enumerate(m.m):
                m.m[i] = 'wdark' if mat == 'dark' and k[0] == 'H' else skin_east.FIX.get(mat, mat)
                if mat not in OF: continue
                new, tone, dif = OF[mat]; tone = TONE.get(k, {}).get(mat, tone); f = m.f[i]
                if mat == 'stone' and 'upper' in TONE.get(k, {}) and z[f].min() > 4.55: tone, dif = TONE[k]['upper'], .13          # window frames and courses darker and warmer than the shop front
                if last != f[0]: last, g = f[0], 1 + rnd.uniform(-dif, dif)
                for a in f: d = .74 if k != 'G' and mat in ('stone', 'plaster', 'marble') and z[a] < -.5 else 1.; tint[a] = tuple(min(1., t * g * d * o) for t, o in zip(tone, m.t[a]))          # walls darker at the foot
                m.m[i] = new
            m.t = tint
