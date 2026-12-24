# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The castle hill's trees from close by: python3 tools/slot.py blender -b --factory-startup -P parts/castle/woods.py   (pictures first: paint.py plants)
trees_near.glb = grown trees, two of a kind; trees_mid.glb = the light and the far version of each kind; trees.glb = light ones for the streets of far/tiles.js, two of each of its five kinds, dark because that page tints leaves 2.3 times brighter. All stand at 0, 0, 0; near.js puts them where trees.json says and stretches each to its measured size.
Olive and broad trees (oak) are the shared ones of parts/props/trees.py; the old stone pines and the cypress are made here, with its leaves, bark and branch tools. The lamps come from parts/props/street_props.py and stand in trees_near.glb at their places (lamps.json from near.py)."""
import json, math, pathlib, sys
import bpy, numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent/'props')); import trees
OUT = pathlib.Path(sys.argv[sys.argv.index('--') + 1]).resolve() if '--' in sys.argv else HERE      # ... -- folder: write there and leave the files of a release alone
unit = trees.unit; Z = np.array([0, 0, 1.])
KINDS = {      # maker and its measures (metres), near the middle sizes of trees.json; pine: pine() below
    'pine': None, 'olive': (trees.olive, dict(height=7.6, spread=6.2, trunk=.26, leaf=(.120, .146, .088))),
    'broad': (trees.oak, dict(height=9.6, spread=8.6, trunk=.26, clear=2.8, leaf=(.086, .106, .056), bark=(.085, .072, .060)))}      # dark evergreen oaks, photo 743; small trees are small olives, see near.js

def pine(level, seed=0, height=13.5, spread=11., trunk=.30, leaf=(.046, .080, .030), bark=(.098, .070, .054), dim=1.):
    """An old stone pine as in photos 734 and 743: a leaning trunk that parts into three or four heavy, bent limbs, and over them one closed dome of needle clumps, nearly half the tree's height, dark below. Clumps are closed inside, so no bare rods show through."""
    rnd = np.random.default_rng(130 + seed); leaf, bark = (np.asarray(c)*dim for c in (leaf, bark)); R = spread/2; clear = height*(.40, .34)[seed % 2]; rim = height*.57; deep = height - rim; lean = rnd.uniform(.06, .10)*height*np.array([math.cos(q := rnd.uniform(0, 6.28)), math.sin(q)])
    n = 30; a = np.arange(n)*2.39996 + rnd.uniform(0, 6); q = np.sqrt((np.arange(n) + .5)/n); inner = np.flatnonzero(q < .72); size = R*.27*rnd.uniform(.82, 1.2, n); wide = 1 + .10*np.sin(2*a + 1.) + .07*np.sin(3*a)      # the dome: clumps side by side, the outer ones hang lower
    c = np.c_[lean[0] + np.cos(a)*q*(R*wide - size*.8), lean[1] + np.sin(a)*q*(R*wide - size*.8), rim + size*.55 + (deep - size*1.25)*(1 - q**2.4)**.62*rnd.uniform(.90, 1.02, n)]; r = np.c_[size, size, size*.72]
    m = 9; a2 = np.arange(m)*6.283/m + rnd.uniform(0, 6); s2 = R*.23*rnd.uniform(.8, 1.2, m); w = R*rnd.uniform(.62, .84, m); c = np.r_[c, np.c_[lean[0] + np.cos(a2)*w, lean[1] + np.sin(a2)*w, rim + rnd.uniform(-.10, .10, m)*deep]]; r = np.r_[r, np.c_[s2, s2, s2*.62]]; mid = rim; Q = trees.Quads()
    P = trees.stem(rnd, clear, lean*.55, .10); k = int(rnd.integers(3, 5)); b = np.arange(k)*6.283/k + rnd.uniform(0, 6) + rnd.normal(0, .3, k); limbs = []
    for j in range(k): w = R*rnd.uniform(.44, .66); e = np.array([lean[0] + w*math.cos(b[j]), lean[1] + w*math.sin(b[j]), rim + rnd.uniform(.05, .30)*deep]); limbs.append((len(P) - 1 - j*2, trees.crook(rnd, P[len(P) - 1 - j*2], e, rnd.uniform(-.06, .10), .07)))
    def shell(k, rows, cols, t):                                                                 # one closed dome instead, for the lighter versions
        a = np.linspace(0, 2*np.pi, cols + 1); w = 1 + .10*np.sin(2*a + 1.) + .07*np.sin(3*a); rho = np.r_[np.linspace(.02, .97, rows), .80, .02]; z = np.r_[rim + deep*(.12 + .80*k*(1 - rho[:rows]**2.4)**.62), rim - .04*deep, rim + .12*deep]; bump = 1 + .05*np.sin(5*a + 2*rho[:, None]*6); V = np.stack([lean[0] + np.cos(a)*rho[:, None]*R*k*w*bump, lean[1] + np.sin(a)*rho[:, None]*R*k*w*bump, z[:, None] + 0*a + .06*deep*np.sin(4*a + 9*rho[:, None])*(rho[:, None] > .1)], -1)
        N = trees.unit(V - [*lean, rim - .5*deep]); tone = trees.rel(leaf)*t*np.r_[np.linspace(1, .8, rows), .5, .4][:, None, None]; cut = lambda b: np.stack([b[:-1, :-1], b[1:, :-1], b[1:, 1:], b[:-1, 1:]], 2).reshape(-1, 4, 3); Q.add(cut(V), cut(N), trees.SOLID, cut(np.broadcast_to(tone, V.shape)))
    def core(t):                                                                                 # a rounded, uneven dark ball in each clump; a box shows its corners against the sky
        a = np.linspace(0, 2*np.pi, 7); h = np.linspace(-np.pi/2, np.pi/2, 5)[:, None]
        for c_, r_ in zip(c[inner], r[inner]):                                       # the outer clumps get dark needles instead, see below
            k = rnd.uniform(.85, 1.15, (5, 7)); k[:, -1] = k[:, 0]; k[0] = k[-1] = 1; N = np.stack([np.cos(h)*np.cos(a), np.cos(h)*np.sin(a), np.sin(h) + 0*a], -1)
            Q.grid(c_ + N*k[..., None]*r_*.52, trees.unit(N/r_), np.zeros((5, 7, 2)) + [.63, .03], trees.rel(leaf)*t)
    if level != 'near':
        Q.trunk(np.r_[P[:1] - [0, 0, .3], P[[0, len(P)//2, -1]]], [trunk*1.4, trunk*1.3, trunk*1.05, trunk*.95], 7 if level == 'mid' else 4, trees.rel(bark)*.8, step=9); [Q.trunk([P[at], q[len(q)//2], q[-1]], [trunk*.66, trunk*.46, trunk*.2], 4 if level == 'mid' else 3, trees.rel(bark)*.72, step=9) for at, q in limbs]
        shell(.50 if level == 'mid' else .62, *((5, 10) if level == 'mid' else (3, 7)), .38)
        if level == 'far': c, r = c[:n:2], r[:n:2]*1.25
        trees.mid_crown(Q, rnd, (c, r), 860 if level == 'mid' else 120, 1.25 if level == 'mid' else 2.4, leaf, mid, droop=-.25, inside=.18 if level == 'mid' else 0.); return [Q.mesh(f'pine_{seed}_{level}', 'leaf_pine')]
    n0 = len(P); ids = []
    for at, q in limbs: ids.append(n0); n0 += len(q)
    for i, (at, q) in enumerate(list(limbs)):                                                     # each limb parts twice, the branches flat and bent
        for h in (.35, .62): j = int(len(q)*h); b_ = b[i] + rnd.choice([-1, 1])*rnd.uniform(.5, 1.1); w = R*rnd.uniform(.28, .42); e = q[j] + [w*math.cos(b_), w*math.sin(b_), 0]; e[2] = max(e[2] + .3, rim + rnd.uniform(.0, .3)*deep); limbs.append((ids[i] + j, trees.crook(rnd, q[j], e, rnd.uniform(-.08, .10), .08)))
    X, par, r_ = trees.branches(rnd, P, limbs, trees.cloud(rnd, c - [0, 0, .3], r, 3.2), trunk, .017, .44, .050, step=.5, kill=.75, reach=2.4, wob=.30, up=.0); M = trees.Wood(); trees.boughs(M, rnd, X, par, r_, 2., bark, bark*[.92, .88, .86], knots=.05, knot=clear - 1.)
    core(.30); [trees.crown(Q, rnd, (c, r), 26, most, .46, leaf, X, mid, up=up, radial=.60, inside=0., gaps=.05, base=lambda h: np.full_like(h, rim - low*deep)) for most, up, low in ((2300, .95, .28), (1400, .0, .55))]      # the second lot stands to the sides and hangs below
    trees.crown(Q, rnd, (c, r*.72), 26, 1100, .52, np.asarray(leaf)*.42, None, mid, up=.1, radial=.35, inside=0., gaps=0.)      # dark needles inside every clump, ragged where the sky is behind
    return [M.mesh('wood', ['pine'], .4, rnd), Q.mesh(f'pine_{seed}', 'leaf_pine')]

def sheet():
    m = bpy.data.materials.new('trees_leaf_cypress'); m.use_nodes = True; m['leaf_light'] = trees.LIGHT; nt = m.node_tree; b = nt.nodes['Principled BSDF']; new = nt.nodes.new; b.inputs['Roughness'].default_value = 1
    c, v, x, g = new('ShaderNodeTexImage'), new('ShaderNodeVertexColor'), new('ShaderNodeMix'), new('ShaderNodeMath'); c.image = bpy.data.images.load(str(HERE/'tex/plants.webp')); c.image.alpha_mode = 'CHANNEL_PACKED'; v.layer_name = 'wear'; x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs['Factor'].default_value = 1; i = [q for q in x.inputs if q.type == 'RGBA']
    nt.links.new(c.outputs[0], i[0]); nt.links.new(v.outputs[0], i[1]); nt.links.new([q for q in x.outputs if q.type == 'RGBA'][0], b.inputs['Base Color']); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .42; nt.links.new(c.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha'])
GREEN = np.array([.74, .66, .92])       # the sheet's leaves are a light yellow green; a cypress is dark and bluish
def cypress(level, seed=0, height=14., half=1.75, dim=1.):
    """A closed dark green column of small upright tufts down to 40 cm over the ground, its lowest ones hanging; the body under them is closed too, so there is nothing hollow in it."""
    low = .40; rnd = np.random.default_rng(70 + seed); q = trees.Quads(); rows, cols = {'near': (18, 14), 'mid': (9, 8), 'far': (6, 7)}[level]; ph = rnd.uniform(0, 6.3, 4)
    wide = lambda z, a: half*np.clip((1 - z), 0, 1)**.60*np.minimum(1, .5 + z*3.5)*(1 + .07*np.sin(3*a + ph[0] + 5*z) + .06*np.sin(5*a + ph[1] - 9*z) + .05*np.sin(11*z + ph[2]))
    at = lambda z, a, k=1.: np.stack([wide(z, a)*k*np.cos(a), wide(z, a)*k*np.sin(a), low + z*(height - low)], -1); z = np.linspace(0, .995, rows + 1); a = np.linspace(0, 2*np.pi, cols + 1); ZZ, A = np.meshgrid(z, a, indexing='ij'); P = at(ZZ, A, .74); out = np.stack([np.cos(A), np.sin(A), np.full_like(A, .25)], -1); out /= np.linalg.norm(out, axis=-1, keepdims=True)
    tone = lambda k: np.full(3, k*dim); u = rnd.uniform(.52, .74, (rows, cols, 1)); w = rnd.uniform(.52, .74, (rows, cols, 1)); cut = lambda b: np.stack([b[:-1, :-1], b[:-1, 1:], b[1:, 1:], b[1:, :-1]], 2).reshape(-1, 4, b.shape[-1]); du, dv = (.22, .24)
    uv = np.stack([np.concatenate([u, w], -1), np.concatenate([u + du, w], -1), np.concatenate([u + du, w + dv], -1), np.concatenate([u, w + dv], -1)], 2).reshape(-1, 4, 2); q.add(cut(P), cut(out), uv, np.repeat(tone(.60)[None]*GREEN, 4, 0)); r = wide(0, a)*.74
    foot = np.stack([np.c_[r*np.cos(a), r*np.sin(a), np.full(cols + 1, low)], np.tile([0, 0, low + .3], (cols + 1, 1))]); q.add(cut(foot)[:, ::-1], cut(np.stack([out[0], out[0]]))[:, ::-1], uv[:cols], tone(.45)*GREEN)
    q.tube([(0, 0, -.4), (0, 0, .25), (0, 0, .95)], [.25, .20, .17], 9, np.array([[.30, .18, .19], [.44, .26, .28], [.36, .22, .23]])*dim, v=(0, 1)); t = q.uv[-1]; q.uv[-1] = np.stack([.166 + .152*t[..., 1], .047 + .074*(t[..., 0] - .02)/.46], -1)      # bark: the closed blades of the fescue on the same sheet, tinted brown, so that the tree stays one mesh
    n = {'near': 6800, 'mid': 620, 'far': 90}[level]; big = {'near': .52, 'mid': 1.0, 'far': 2.3}[level]
    if n:
        i = np.arange(n); z = ((i + .5)/n)**1.05*.97; b = i*2.39996 + rnd.normal(0, .2, n); p = at(z, b, 1.)*np.c_[(q_ := rnd.uniform(*((.76, 1.06) if level == 'near' else (.74, .96)), n)), q_, np.ones(n)]; o = np.c_[np.cos(b), np.sin(b), np.zeros(n)]; d = unit(o*rnd.uniform(-.05, .38, (n, 1)) + Z + rnd.normal(0, .16, (n, 3))); s = big*rnd.uniform(.75, 1.25, n)*np.clip(1.15 - .45*z, .6, 1); L, W = .62*s, .34*s; side = unit(np.cross(d, o))*W[:, None]/2; t = rnd.uniform(.56, .74, n)*dim
        m = max(6, n//22); b = np.arange(m)*2.39996; k = rnd.uniform(.62, 1., m); o_ = np.c_[np.cos(b), np.sin(b), np.zeros(m)]; e = o_*(wide(0, b)*k)[:, None] + Z*(low + rnd.uniform(.05, .35, m))[:, None]; d_ = unit(o_*rnd.uniform(.15, .7, (m, 1)) - Z); l = np.minimum(.62*big, (e[:, 2] - .06)/-d_[:, 2]); w_ = np.full(m, .40*big)      # the lowest hang and hide the edge of the body
        p, d, o, L, t = (np.r_[x, y] for x, y in ((p, e), (d, d_), (o, o_), (L, l), (t, rnd.uniform(.50, .66, m)*dim))); side = np.r_[side, unit(np.cross(d_, o_))*w_[:, None]/2]; n += m
        top = p + d*L[:, None] + o*.03; uv = np.array([(.03, .502), (.47, .502), (.47, .998), (.03, .998)])[None].repeat(n, 0); flip = rnd.random(n) < .5; uv[flip] = uv[flip][:, [1, 0, 3, 2]]; N = unit(o + [0, 0, .30]); q.add(np.stack([p + side, p - side, top - side, top + side], 1), N[:, None].repeat(4, 1), uv, (t[:, None]*GREEN)[:, None].repeat(4, 1))
    return [q.mesh(f'cypress_{seed}_{level}', 'leaf_cypress')]

def lamps():
    """The green posts with a four-sided lantern (photo 734), all in one mesh at their places."""
    import bmesh, street_props as sp; from mathutils import Matrix
    one = sp.lisbon_lamp(height=4.0); bm = bmesh.new(); me = bpy.data.meshes.new('castle_lamps'); [me.materials.append(m) for m in one.materials]
    for i, (x, y, z) in enumerate(json.loads((HERE/'lamps.json').read_text())): n = len(bm.verts); bm.from_mesh(one); bm.verts.ensure_lookup_table(); bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, z)) @ Matrix.Rotation(i*1.1, 4, 'Z'), verts=bm.verts[n:])
    bm.to_mesh(me); bm.free(); return me

def save(name, sets):
    bpy.ops.object.select_all(action='DESELECT'); total = {}
    for title, meshes in sets:
        for me in meshes:
            what = 'leaf' if me.materials[0].name.startswith('trees_leaf') else 'bark'
            if title == 'all': what = 'lamps'
            if 'lightmap' in me.uv_layers: me.uv_layers.remove(me.uv_layers['lightmap'])
            o = bpy.data.objects.new(f'castle_{title}_{what}', me); bpy.context.scene.collection.objects.link(o); o.select_set(True); total[f'{title} {what}'] = trees.tris(me)
    # other pages load these files all day: write beside, check the names, swap when complete
    want = sorted(o.name for o in bpy.context.selected_objects); assert not [q for q in want if not q.endswith(('_leaf', '_bark', '_lamps'))], want
    new = OUT/name.replace('.glb', '.new.glb'); bpy.ops.export_scene.gltf(filepath=str(new), export_format='GLB', use_selection=True, export_image_format='WEBP', export_image_quality=82, export_yup=True, export_tangents=False, export_animations=False, export_skins=False, export_morph=False); new.replace(OUT/name); print(name, round((OUT/name).stat().st_size/1e6, 2), 'MB', total, flush=True)
    for o in bpy.context.selected_objects: bpy.data.objects.remove(o)                                # else the next file's names end in .001, and the pages find trees by name

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sheet()
    make = lambda kind, level, v: globals()[kind](level, v) if kind in ('cypress', 'pine') else KINDS[kind][0](shape=0, level=level, seed=v if level != 'far' else 0, wear=.4, **KINDS[kind][1]); ALL = [*KINDS, 'cypress']
    save('trees_near.glb', [(f'{k}_{v + 1}', make(k, 'near', v)) for k in ALL for v in (0, 1)] + [('all', [lamps()])]); save('trees_mid.glb', [(f'{k}_1', make(k, 'mid', 0)) for k in ALL] + [(f'{k}_2', make(k, 'far', 0)) for k in ALL])
    DIM = 1/2.3; ALL_ = {**KINDS, 'small': (trees.olive, dict(height=4.6, spread=3.9, trunk=.11))}; ALL_.pop('pine'); dark = lambda f: dict(leaf=tuple(np.array(trees.LEAF[f.__name__])*DIM), bark=tuple(np.array(trees.BARK[f.__name__])*DIM))
    save('trees.glb', [(f'{k}_{v + 1}', f(shape=0, level='mid', seed=v, **{**a, **dark(f)})) for k, (f, a) in ALL_.items() for v in (0, 1)] + [(f'{k}_{v + 1}', globals()[k]('mid', v + 2, dim=DIM)) for k in ('pine', 'cypress') for v in (0, 1)])
