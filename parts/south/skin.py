# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Materials of the row: gives every face its painted sheet or the kit's material."""
from kit import *
from plan import *
import arch, paint
from paint import WALLS
BOX = {**{k: v[0] for k, v in paint.ARCH.items()}, **{k: v['box'] for k, v in WALLS.items()}, 'P': paint.FOOT}; TILE, PLASTERTILE = (.666, .639, .577), (.721, .667, .521)      # means of the kit's maps
# every front as it is drawn facing its wall: house, turned by, moved by (o, s)
VIEW = dict(S3=('S3', 0, 0, 0), S2=('S2', 0, 0, 0), S4=('S4', 0, 0, 0), S4w=('S4', 90, 0, -HOUSES['S4']['x'][1]), S1=('S1', 0, 0, 0), S1e=('S1', -90, 0, -HOUSES['S1']['x'][0]), W=('W', 0, HOUSES['W']['o'], 0), We=('W', -90, HOUSES['W']['o'], -HOUSES['W']['x'][0]), L=('L', 0, HOUSES['L']['o'], 0), HN=('H', 0, HOTEL['o'], -HOTEL['x'][0]), HW=('H', 90, HOTEL['o'], -HOTEL['x'][0]))
ROOF = dict(S2=(.47, .38, .55), S1=(.70, .84, .84), S4=(.80, .94, .94), W=(.80, .95, 1.02), S3=(.48, .62, .75), L=(.54, .64, .75), H=(.62, .74, .8), R=(.74, .84, .86))      # clay of each roof against the kit's tile, after 1000, 1020, 1193
def facing(V, ang, o, s, turn_only=False): c, k = math.cos(math.radians(ang)), math.sin(math.radians(ang)); a, b = V[:, 0] - o * (not turn_only), V[:, 1] - s * (not turn_only); return np.c_[a * c + b * k, -a * k + b * c, V[:, 2]]
def openings_of(k):
    """(left, right, foot, top) of the windows of a front, for cracks and stains."""
    if k == 'S3': a = PANE / 2; b, z0, z1 = S3['win']; return [(-x - a, -x + a, p, q) for x in HOUSES['S3']['bays'] for p, q, _ in FLOORS['row']] + [(-x - b / 2, -x + b / 2, z0, z1) for x in S3['bays']]
    if k in ('HN', 'HW'): Q = HOTEL['north' if k == 'HN' else 'west']; return [(c + g * HOTEL['pair'] - .6, c + g * HOTEL['pair'] + .6, z0, z1) for c, *_ in Q['bays'] for g in (-1, 1) for z0, z1 in ((HOTEL['tray2'][0], HOTEL['win2'][1]), (HOTEL['tray3'][0], HOTEL['win3'][1]))]
    h = HOUSES[VIEW[k][0]]; S_ = [-x for x in h['bays']] if k in HOUSES else [t * (1 if VIEW[k][1] > 0 else -1) for t in FLANK[VIEW[k][0]]['bays']]; return [(s - PANE / 2, s + PANE / 2, p, q) for s in S_ for p, q, _ in FLOORS[h['floors']]]
def sheet_source(units):
    """For paint.front: the walls of one front turned to face the viewer, the hotel with its hoods, trays and frames."""
    def get(k):
        key, ang, o, s = VIEW[k]; u = units[key]; M = [u.m['wall']]
        for n, m, (a, y, z, g, sy, sz) in u.inst if key == 'H' else ():
            if n.startswith('h_') and n.rstrip('_c') not in ('h_guard2', 'h_guard3', 'h_guard'): q = Mesh(); q.join(m); q.v = [(p, r * sy, w * sz) for p, r, w in q.v]; M.append(turn(q, g, a, y, z))
        out = []
        for m in M: q = types.SimpleNamespace(v=facing(np.array(m.v), ang, o, s), f=m.f, m=m.m); out.append(q)
        return out, openings_of(k)
    return get
def materials():
    """The kit's materials, our maps under their own names, and real stand-ins for the names only the clay look knows."""
    lean_rough(); M = mats.materials(tex.TEX, {'facade_' + k: False for k in BOX}); mk = lambda n, c=(1, 1, 1), r=.6, **k: mats._material(n, c, r, tex=tex.TEX, **k)
    for n, i, r in (('vault', 'vault', .95), ('green', 'fmgreen', .3), ('worn', 'fmworn', .55), ('lead', 'zinc', .5), ('canopy', 'canopy', .35), ('pratas', 'pratas', .16), ('joias', 'joias', .16)): M[n] = mk('south_' + i, r=r, img=i)
    for n, c, r in (('sashgreen', (.010, .030, .024), .38), ('palefront', (.40, .41, .36), .6), ('dark', (.085, .078, .068), .9), ('far', (.46, .42, .35), .95), ('floor', (.30, .285, .26), .6), ('blue', (.015, .045, .19), .25), ('black', (.018, .018, .02), .45), ('frost', (.20, .22, .20), .12), ('cream', (.50, .42, .27), .7), ('orange', (.72, .17, .012), .55), ('red', (.45, .012, .015), .5), ('cable', (.055, .055, .057), .6), ('rust', (.11, .048, .024), .85), ('bgreen', (.02, .26, .14), .5), ('copper', (.24, .085, .04), .3), ('seat', (.30, .06, .02), .6), ('bench', (.09, .085, .03), .7), ('dining', (.055, .050, .045), .9)): M[n] = mk('south_' + n, c, r)
    M['silver'] = mk('south_silver', (.78, .77, .74), .20, metal=1); M['gold'] = mk('south_gold', (.88, .60, .22), .22, metal=1); M['gilt'] = mk('south_goldpaint', (.68, .43, .155), .36, metal=.45); M['farsky'] = mk('south_farsky', (.05, .09, .15), .4, emit=(.22, .42, .80, .30)); M['shopbright'] = mk('south_shopglass_bright', (.86, .93, .95), .03, metal=1, alpha=.05, ior=1.95, wavy=True)      # ior is for the browser, alpha for Blender
    M['bluemarble'] = mk('south_bluemarble', r=.46, img='blaumarmor'); M['taverna'] = mk('south_taverna', r=.16, img='taverna'); M['rua'] = mk('south_rua', r=.45, img='rua'); M['vitrine'] = mk('south_vitrine', r=.7, img='vitrine'); M['montras'] = mk('south_montras', r=.6, img='montras'); M['mercearia'] = mk('south_mercearia', r=.6, img='mercearia'); M['lojas'] = mk('south_lojas', r=.7, img='lojas'); M['panos'] = mk('south_panos', r=.7, img='panos')
    for n in ('vitrine', 'montras', 'mercearia', 'lojas', 'panos'): M[n].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0      # deep dark rooms: with a sheen the bright square turns them grey
    for n in ('goods', 'doorglass', 'vodamark'): cutout(M.setdefault(n, mk('south_' + n, r=.35, img=n)))
    for m in {m.name: m for m in M.values()}.values():      # blue (always 0) drives the metal too: only then does the exporter hand the WebP on as it is instead of a PNG ten times as big
        for s in m.node_tree.nodes if m.node_tree else ():
            if s.type == 'SEPARATE_COLOR' and s.inputs[0].links and s.inputs[0].links[0].from_node.image.name.split('.')[0] in ('stone_r', 'fmgreen_r'): m.node_tree.links.new(s.outputs[2], m.node_tree.nodes['Principled BSDF'].inputs['Metallic'])
    for k, b in BOX.items(): k != 'P' and grained(M['facade_' + k], b[1] - b[0], b[3] - b[2], {'O': .5, 'L': .4, 'HN': .3, 'HW': .3}.get(k, .55 if k[0] in 'S' else 1))
    M['pane'], M['urn'] = M['glass'], M['stone']; M['mirror'] = mk('glass_sky', (.07, .10, .15), .03, ior=2.2); return M
def grained(m, w, h, strength):
    """Over a painted sheet of w by h metres: the kit's tiled stone as fine relief, paint.grain as fine tone (glTF occlusion, which dims the light of the sky) and roughness. The UV of the sheet is only scaled (KHR_texture_transform): no second UV layer, no triangles."""
    n, l = m.node_tree.nodes, m.node_tree.links; I = n['Principled BSDF'].inputs; [n.remove(x) for x in list(n) if x.type == 'NORMAL_MAP' or x.type == 'TEX_IMAGE' and '_n.' in x.image.name]; uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def tiled(f, size): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(f), check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; p = n.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = (w / size, h / size, 1); l.new(uv.outputs[0], p.inputs[0]); l.new(p.outputs[0], t.inputs[0]); return t.outputs[0]
    k = n.new('ShaderNodeNormalMap'); k.inputs['Strength'].default_value = strength; l.new(tiled(mats.KIT / 'stone_n.webp', mats.SIZE['stone']), k.inputs['Color']); l.new(k.outputs[0], I['Normal']); s = n.new('ShaderNodeSeparateColor'); l.new(tiled(tex.TEX / 'grain_c.webp', paint.GRAIN), s.inputs[0]); l.new(s.outputs[1], I['Roughness']); l.new(s.outputs[2], I['Metallic'])
    g = bpy.data.node_groups.get('glTF Material Output')
    if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    o = n.new('ShaderNodeGroup'); o.node_tree = g; l.new(s.outputs[0], o.inputs['Occlusion'])
def lean_rough():
    """The kit's roughness of stone, kept in green alone."""
    if (tex.TEX / 'stone_r.webp').exists(): return
    im = bpy.data.images.load(str(mats.KIT / 'stone_r.webp')); im.colorspace_settings.name = 'Non-Color'; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); tex.save(a.reshape(h, w, 4)[..., 1:2] * np.array((0, 1, 0)), 'stone_r', 84)
def cutout(m):
    """Coverage from the picture, cut at one half: glTF alpha mode MASK."""
    n, l = m.node_tree.nodes, m.node_tree.links; t = next(x for x in n if x.type == 'TEX_IMAGE'); k = n.new('ShaderNodeMath'); k.operation = 'GREATER_THAN'; k.inputs[1].default_value = .5; l.new(t.outputs['Alpha'], k.inputs[0]); l.new(k.outputs[0], n['Principled BSDF'].inputs['Alpha'])
def save_a(c, a, name):
    """Like tex.save, with coverage."""
    h, w = a.shape; im = bpy.data.images.new(name, w, h, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(np.concatenate([c, a[..., None]], 2).astype(np.float32).ravel()); im.file_format = 'WEBP'; im.save(filepath=str(tex.TEX / f'{name}.webp'), quality=88); bpy.data.images.remove(im)
def normals(m): V = np.array(m.v); out = np.array([np.cross((V[f[1:]] - V[f[0]])[:-1], (V[f[1:]] - V[f[0]])[1:]).sum(0) for f in m.f]); return out / (np.linalg.norm(out, axis=1)[:, None] + 1e-12), V
def weather(m, mat, base, top=.42, seed=0):
    """Vertex tint for carved stone on the tiled map: dark where rain and soot settle, clouded elsewhere."""
    n, V = normals(m); up, cnt = np.zeros(len(V)), np.zeros(len(V)); hit = np.zeros(len(V), bool)
    for f, q, name in zip(m.f, n, m.m):
        if name == mat: up[f] += q[2]; cnt[f] += 1; hit[f] = True
    up /= np.maximum(cnt, 1); k = 1 - (1 - top) * np.clip(up * 1.3, 0, 1) + .07 * np.sin(V[:, 1] * 9.1 + V[:, 2] * 5.3 + seed) + .06 * np.sin(V[:, 2] * 17 + V[:, 0] * 11 + seed) - .16 * np.clip(-up, 0, 1)
    for i in np.nonzero(hit)[0]: m.t[i] = tuple(base * k[i])
def stone_sheets(m):
    """The arch's stone onto its two sheets; undersides, tops and the soffit of the ring take the tiled stone instead, a flat projection would smear the streaks there."""
    n, V = normals(m); base = paint.ASHLAR / TILE
    for i, (f, q) in enumerate(zip(m.f, n)):
        if m.m[i] == 'field': m.m[i] = 'facade_O'
        elif m.m[i] == 'stone': slant = abs(q[0]) < .30 and abs(q[1]) < .8; m.m[i] = 'stone' if slant or V[f][:, 0].max() < -.25 else 'facade_A0' if V[f][:, 2].max() < arch.SEAM + .02 else 'facade_A1'
    weather(m, 'stone', base * .92, .6); weather(m, 'urn', base * 1.05, .38, 2)
def worn(m):
    """Thin bevels of painted parts: the edge where the gloss is rubbed through."""
    n, V = normals(m)
    for i, (f, q) in enumerate(zip(m.f, n)):
        if m.m[i] == 'green' and len(f) == 4 and np.abs(q).max() < .9 and min(np.linalg.norm(V[a] - V[b]) for a, b in zip(f, f[1:])) < .02: m.m[i] = 'worn'
def noisy(V, sd=0): q = V @ np.array(((1.7, .4, .3), (.5, 2.3, 1.1), (.2, .7, 3.1))) + sd; return (np.sin(q[:, 0] + 1.3 * np.sin(q[:, 1])) + np.sin(2.3 * q[:, 1] + 1.1 * np.sin(1.7 * q[:, 2])) + np.sin(3.9 * q[:, 2] + 1.7 * np.sin(2.9 * q[:, 0]))) / 3
def roof(m, col):
    """Tiles: the clay of this house, clouded, sooty in patches, grey-yellow lichen in others."""
    V = np.array(m.v); hit = np.zeros(len(V), bool)
    for f, name in zip(m.f, m.m):
        if name == 'clay': hit[f] = True
    a, b = noisy(V * (1, 1.3, 1)), noisy(V * 2.7, 5); k = 1 + .16 * a + .12 * b - .30 * np.clip(a - .35, 0, 1); l = np.clip(b - .45, 0, .5) * 1.1
    for i in np.nonzero(hit)[0]: c = np.array(m.t[i]) * col * k[i]; m.t[i] = tuple(c + l[i] * (np.array((.62, 1.75, 2.4)) * .75 - c))
    for i, (f, name) in enumerate(zip(m.f, m.m)):          # every row of tiles reads the map from another place: read straight through, its dark spots stand in a grid
        if name != 'clay' or i in m.uv: continue
        p = V[f]; d = np.roll(p, -1, 0) - p; d = d[np.argmax((d ** 2).sum(1))]; e = np.array((-d[1], d[0], 0)); e = e / np.linalg.norm(e) if e @ e > 1e-8 else np.array((0, 1., 0)); d = d / (np.linalg.norm(d) + 1e-9); e, d = (x if x[np.argmax(np.abs(x))] > 0 else -x for x in (e, d)); u, w = p @ e, p @ d; k = math.floor(u.mean() / .21); m.uv[i] = [(a / .9 + math.sin(k * 12.9898) * 43.7 % 1, b / .9 + math.sin(k * 78.233) * 91.3 % 1) for a, b in zip(u, w)]
def own_color(m, frm, to, col, tile, top=.62):
    """Faces of one stand-in colour onto a tiled map, tinted by corner."""
    if frm in m.m: m.m = ['~' if x == frm else x for x in m.m]; weather(m, '~', np.array(col) / tile, top); m.m = [to if x == '~' else x for x in m.m]
def dress_house(m, key):
    """Every big flat of plaster, stone and stucco onto the sheet of the front it belongs to; what no sheet covers takes the tiled maps in the colour of the house."""
    n, V = normals(m); views = [(k, facing(V, *VIEW[k][1:]), facing(n, *VIEW[k][1:], True)) for k in WALLS if VIEW[k][0] == key]; coat = {'plaster', 'stone', 'cream', 'violet', 'lilac', *(['grey'] if key == 'H' else [])}
    for i, f in enumerate(m.f):
        x = m.m[i]
        if x not in coat: continue
        best = max(views, key=lambda w: w[2][i][0] - .15 * abs(w[1][f][:, 0].mean())); k, P, N = best; p = P[f]; b = BOX[k]; low = 3.85 if key in ('S3',) else -9
        if N[i][0] < -.5 or p[:, 0].min() < -1.4 or p[:, 1].min() < b[0] - .02 or p[:, 1].max() > b[1] + .02 or p[:, 2].min() < b[2] - .02 or p[:, 2].max() > b[3] + .02 or p[:, 2].max() <= low or key == 'L' and N[i][0] < .1 and p[:, 2].max() < 3.1: continue      # L's shop reveals: the sheet has only violet wall at their edge
        m.m[i] = 'facade_' + k; m.uv[i] = [tuple(q) for q in mats._sheet(types.SimpleNamespace(y0=b[0], y1=b[1], z0=b[2], z1=b[3]), p, np.repeat(N[i][None], len(f), 0), 0)]
    col = WALLS['HN' if key == 'H' else key]['col']; own_color(m, 'plaster', 'plaster', paint.PLASTER if key in 'WLH' else col, PLASTERTILE); [own_color(m, x, 'plaster', col, PLASTERTILE) for x in ('cream', 'violet', 'lilac')]
    if key == 'H': own_color(m, 'shade', 'plaster', np.array(paint.STUCCO) * .42, PLASTERTILE); own_color(m, 'stone', 'plaster', paint.STUCCO, PLASTERTILE); own_color(m, 'grey', 'stone', paint.GRANITE, TILE); own_color(m, 'black', 'scales', (.017, .018, .022), (.383, .375, .353), .9)
    else: own_color(m, 'stone', 'stone', paint.STONE, TILE)
def prepare(units, again):
    """Paint what is missing or named in `again`, then hand out the materials. Returns the sheets for the automatic UVs."""
    tex.TEX.mkdir(exist_ok=True); there = lambda n: all((tex.TEX / f'{n}_{s}.webp').exists() for s in (('c', 'n') if n.startswith(('facade_P', 'vault', 'fm')) else ('c',))); names = [n for n in paint.ALL if n in again or 'all' in again or not there(n)]
    if names: need = {'A' if n in ('facade_A0', 'facade_A1', 'facade_O') else VIEW[n[7:]][0] for n in names if n[7:] in VIEW or n[:8] in ('facade_A', 'facade_O')}; assert set(units) >= need, f'these maps are painted from the models of {need}'; paint.paint(names, tex.save, (units['A'].m['A_stone'], arch.BLOCKS) if 'A' in units else None, sheet_source(units), save_a=save_a)
    for n in paint.ALL: b = (tex.TEX / f'{n}_c.webp').read_bytes()[:12]; assert b[:4] == b'RIFF' and b[8:] == b'WEBP', f'{n} is no webp'
    done = set()
    for key, u in units.items():
        for name, m in [*u.m.items(), *((n, m) for n, m, _ in u.inst)]:      # every mesh object: which one of several with the same name gets built is the first, not the last
            if id(m) in done: continue
            done.add(id(m))
            if name == 'A_stone': stone_sheets(m)
            elif name.startswith('A_street'): m.m = [{'pane': 'mirror', 'floor': 'floor'}.get(x, x) for x in m.m]
            elif name == 'A_window' or name.startswith('sash'): m.m = ['sashgreen' if x == 'green' else x for x in m.m]
            if name == 'A_behind': weather(m, 'stone', paint.STONE / TILE * .72, .6)
            if key == 'S3' and name == 'wall':
                n, V = normals(m)
                for i, (f, q) in enumerate(zip(m.f, n)):
                    z = V[f][:, 2]; x = m.m[i]
                    if x in ('stone', 'plaster') and z.max() < .69 and FOOT_S[0] < V[f][:, 1].mean() < FOOT_S[1]: m.m[i] = 'facade_P'
                    elif x in ('stone', 'plaster') and z.max() > 3.85: m.m[i] = 'facade_S3'
                    elif x == 'plaster': m.m[i] = 'stone'
                    elif x == 'lead' and q[0] > .7: m.m[i] = 'palefront'
                weather(m, 'stone', paint.PLASTER / TILE * .8, .6)
            elif name == 'wall' and key in ('S1', 'S2', 'S4', 'W', 'L', 'H'): dress_house(m, key)
            elif key == 'H' and name.startswith('h_'): own_color(m, 'shade', 'plaster', np.array(paint.STUCCO) * .42, PLASTERTILE); own_color(m, 'stone', 'plaster', paint.STUCCO, PLASTERTILE, .50); own_color(m, 'grey', 'stone', paint.GRANITE, TILE)
            elif key == 'R' and name == 'wall': [own_color(m, x, 'plaster', c, PLASTERTILE, .5) for x, c in (('plaster', (.52, .50, .45)), ('far', (.40, .36, .29)), ('cream', (.56, .47, .30)), ('frost', (.36, .36, .33)))]; own_color(m, 'stone', 'stone', paint.STONE * .8, TILE)
            if key == 'S3' and name in ('shop', 'fm_door', 'fm_window_0', 'fm_window_1', 'canopy_rib', 'canopy_beads'): worn(m)
            if name == 'eave': own_color(m, 'plaster', 'stone', (.52, .49, .44), TILE)
            m.m = ['stone' if x == 'mortar' else x for x in m.m]
            if 'clay' in m.m: roof(m, np.array(ROOF.get(key, ROOF['S4'])))
    return {k: types.SimpleNamespace(y0=b[0], y1=b[1], z0=b[2], z1=b[3]) for k, b in BOX.items()}
FOOT_S = paint.FOOT[:2]
