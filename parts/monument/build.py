# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Dom Pedro IV monument. blender -b --factory-startup -P parts/monument/build.py [-- step ...]
Steps (each well under a minute, results cached in cache/):
  arch   architecture from the measured tables in model.py            -> cache/arch.npz
  figs   (only when named) plain masses for the king and the four women -> cache/figs.npz, for scale checks with grey.py --only ...,figs; never in part.glb
  apron  dark stone slab on the paving, map outline W 663311597        -> cache/apron.npz
  relief fine carved relief as meshes: arms, bands (relief.py), gables, garlands, laurel ring, leaf string (carve.py) -> cache/relief.npz
  text   raised letters of the four inscriptions and the P of the gables -> cache/text.npz
  low    the relief thinned for part.glb                               -> cache/low_relief.npz
  cap    the capital from single solid pieces (capital.py)             -> cache/fine_cap.npz (fine), cache/low_cap.npz (for part.glb: the same formulas sampled coarsely)
  wreath the bronze wreath with its ribbon                             -> cache/fine_wreath.npz, cache/low_wreath.npz
  uv     the light meshes, hidden faces dropped, laid out on their sheets, tile coordinates and tones of the marble (sheets.py) -> cache/low.blend
  check  rays from outside must never meet the back of a face (an open shell leaks light into the lightmap)
  bake_<apron|low|high|dark>_<colour|normal|rough>[@scale] and bake_marble_colour (its occlusion)  one picture of one sheet, from the fine meshes and the shaders in stone.py -> cache/bake_*.npy
  tex    the pictures as WebP                                          -> tex/
  blend  part.blend and part.glb, the same content: light meshes with their pictures and weeds, no king and no women yet; stops if over budget
  tex@trial, blend@trial   the same into cache/trial/, part.* and tex/ stay as they are; look at it with look.py
No step named: all of them but figs, from scratch. Fixed seeds. State and numbers: NOTES.md."""
import ast, json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; CACHE = HERE / 'cache'; CACHE.mkdir(exist_ok=True)
sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import geo, model, relief, ornament, carve, solids
np.random.seed(7)
PAVING = 0.12          # layout.json ground_z pavement_and_square
APRON_H = 0.11         # apron top above the paving (kerb step in photo 237, +-0.04)
APRON_SCALE = 0.97     # the map outline fits photos 219 and 237 at this size (+-0.03)
FOOT = PAVING + APRON_H   # model.py heights start here: foot of the marble base

def save(name, bodies):
    """bodies: [(name, material, verts, faces)] -> npz with faces padded to the longest ring."""
    out = {}
    for i, (n, mat, v, f) in enumerate(bodies):
        w = max(len(q) for q in f); fa = np.full((len(f), w), -1, np.int32)
        for j, q in enumerate(f): fa[j, :len(q)] = q
        out[f'{i:03d}|{n}|{mat}|v'] = np.asarray(v, np.float32); out[f'{i:03d}|{n}|{mat}|f'] = fa
    np.savez_compressed(CACHE / f'{name}.npz', **out); print(name, len(bodies), 'bodies', sum(geo.tri_count(f) for *_, f in bodies), 'triangles', flush=True)

def load(name):
    z = np.load(CACHE / f'{name}.npz'); out = []
    for k in sorted(z.files):
        if k.endswith('|v'): _, n, mat, _ = k.split('|'); out.append((n, mat, z[k], [tuple(int(i) for i in q if i >= 0) for q in z[k[:-1] + 'f']]))
    return out

def step_arch(): save('arch', model.architecture())
def step_figs(): save('figs', model.standins())

def step_apron():
    """Dark stone apron inside the map outline (259): a kerb course round the edge with a rounded top edge, following the round bites, and big slabs inside it laid towards the
    monument; every stone is its own block with a 4 mm joint, over a plate 12 mm lower that closes the joints."""
    for line in (ROOT / 'reference' / 'osm-local.txt').read_text().splitlines():
        if line.startswith('W 663311597 '): pts = np.array(ast.literal_eval(line[line.index('['):]))[:-1] * APRON_SCALE
    if sum(pts[i, 0] * pts[(i + 1) % len(pts), 1] - pts[(i + 1) % len(pts), 0] * pts[i, 1] for i in range(len(pts))) < 0: pts = pts[::-1]      # counter-clockwise
    fine = []
    for i in range(len(pts)):      # long straight edges (the cut corners) in pieces of about a metre
        a, b = pts[i], pts[(i + 1) % len(pts)]; k = max(1, int(round(np.linalg.norm(b - a) / 1.1))); fine += [a + (b - a) * j / k for j in range(k)]
    P = np.array(fine); n = len(P); e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1, keepdims=True); nin = np.column_stack([-e[:, 1], e[:, 0]])      # inward normals of the edges
    vn = nin + np.roll(nin, 1, 0); vn /= np.linalg.norm(vn, axis=1, keepdims=True); vn /= np.maximum((vn * nin).sum(1, keepdims=True), .5)                  # per corner: move in square to both edges
    KW, R, G, z1, zb = .30, .035, .004, 0., -APRON_H - .03; bodies = []; I = P + vn * KW; C = P * .32
    v = [(0, 0, z1 - .012)] + [(x, y, z1 - .012) for x, y in P + vn * .01] + [(x, y, zb) for x, y in P + vn * .01] + [(0, 0, zb)]
    f = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)] + [(2 * n + 1, 1 + n + (i + 1) % n, 1 + n + i) for i in range(n)]
    bodies.append(('apron_bed', 'apron', np.array(v, float), f))
    def block(quad, round_out):      # quad: outer a, outer b, inner b, inner a (counter-clockwise seen from above), shrunk by half a joint
        q = np.array(quad, float); c = q.mean(0); q = c + (q - c) * (1 - G / np.linalg.norm(q - c, axis=1, keepdims=True))
        if round_out:      # rounded outer top edge: two extra rows
            d0 = (q[3] - q[0]); d0 /= np.linalg.norm(d0); d1 = (q[2] - q[1]); d1 /= np.linalg.norm(d1); rows = [[(q[0], zb), (q[1], zb)], [(q[0], z1 - R), (q[1], z1 - R)], [(q[0] + d0 * R * .3, z1 - R * .3), (q[1] + d1 * R * .3, z1 - R * .3)], [(q[0] + d0 * R, z1), (q[1] + d1 * R, z1)], [(q[3], z1), (q[2], z1)], [(q[3], z1 - .03), (q[2], z1 - .03)]]
        else: rows = [[(q[0], z1 - .03), (q[1], z1 - .03)], [(q[0], z1), (q[1], z1)], [(q[3], z1), (q[2], z1)], [(q[3], z1 - .03), (q[2], z1 - .03)]]
        vv = [(*a, za) for (a, za), _ in rows] + [(*b_, zb_) for _, (b_, zb_) in rows]; m = len(rows)
        ff = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [tuple(range(m - 1, -1, -1)), tuple(range(m, 2 * m)), (m - 1, 0, m, 2 * m - 1)]
        return np.array(vv, float), [q_[::-1] for q_ in ff]
    for i in range(n):
        j = (i + 1) % n; bodies.append((f'kerb{i}', 'apron', *block([P[i], P[j], I[j], I[i]], True))); bodies.append((f'slab{i}', 'apron', *block([I[i], I[j], C[j], C[i]], False)))
    save('apron', bodies)

def patch_arrays(v, q):
    """Keep only used vertices; faces as an (n, 4) array."""
    q = np.asarray(q, np.int64).reshape(-1, 4); used = np.unique(q); m = np.full(len(v), -1, np.int64); m[used] = np.arange(len(used)); return np.asarray(v, np.float32)[used], m[q].astype(np.int32)

def arms_mesh(spec, i, light=False):      # one coat of arms on the south side from single solid pieces (solids.py); it follows the wall where its foot sweeps out
    m = solids.arms(*spec).mesh(light); v = m[0]; z = 3.185 + v[:, 1]; return (np.column_stack([v[:, 0] + (i - 1.5) * relief.ARMS_DX, -model.LP['A'] - model.die_offset(z) - v[:, 2], z]), *m[1:])

def solid_pieces(light):
    """The other carving from solid pieces, south side: name -> (verts, faces[, uv]), fine or light."""
    U = model.UP; out = {}; front = lambda m, x, y, z: (np.column_stack([m[0][:, 0] + x, y - m[0][:, 2], m[0][:, 1] + z]), *m[1:])
    p = solids.pilaster_cap().mesh(light)
    for i in (0, 1): out[f'pilcap{i}'] = front(p, (2 * i - 1) * U['pil_x'], -(U['a'] + U['pil_out'] + .004), U['z_die1'] - .031 - relief.PCH / 2)
    out['gable'] = front(solids.gable(solids.gable_z, carve.OVAL, (solids.FAN_X, solids.FAN)).mesh(light), 0, -(U['a'] + U['gable']), U['z_top'])
    for name, piece, n, b, a0 in (('garlands', solids.garland, 4, model.BAND, -135), ('leafband', solids.laurel, 16, model.LEAF, -101.25)):
        w = 2 * np.pi * (1.05 if n == 4 else b['r']) / n; v, f, *t = piece(w).mesh(light); out[name] = (solids.drum(v, w, n, b['r'], a0), solids.rep(f, len(v), n), *[np.tile(x, (n, 1)) for x in t])
    return out

def step_relief():
    """Fine relief meshes (heights from relief.py). Heavy on purpose: these are the sources for the later normal-map bake and what the grey renders show.
    Patch names decide what step `low` thins for part.glb (arms, pilcap, gable, garlands, leafband, leafstring) and what stays fine only (guilloche, frieze)."""
    L, U = model.LP, model.UP; out = {}; n = [0]
    strips = {}
    def strip(name, w, ht, origin, x_axis, y_axis=(0, 0, 1.), k=0, turn_=0):      # flat strip 4 mm in front of the wall that takes the picture of a carved band in part.glb
        v, q = geo.grid_plane(np.full((2, 2), .004), w, ht, origin, x_axis, y_axis); strips[name] = strips.get(name, []) + [geo.turn(v, turn_ + 90 * k)]
    def add(name, v, q, k=0):
        v, q = patch_arrays(geo.turn(v, 90 * k) if k else v, q); out[f'{n[0]:03d}|{name}|v'] = v; out[f'{n[0]:03d}|{name}|q'] = q; n[0] += 1
    E = .0015     # relief below this height is left to the wall behind it
    built = solid_pieces(False)
    for k, side in enumerate('SENW'):
        for i, spec in enumerate(solids.ARMS[side]):                    # sixteen coats of arms on the plain die of the lower pedestal
            add(f'arms_{side}{i}', *arms_mesh(spec, i), k)
        fw, fh, fz, fb = U['panel_w'], U['panel_h'], U['panel_z'], U['frame']; y = -(U['a'] + .03)
        for dz in (-1, 1): h = relief.guilloche_band(fw, fb) - E; add(f'guilloche_{side}', *geo.grid_plane(h, fw, fb, (0, y, fz + dz * (fh - fb) / 2), (1, 0, 0), mask_below=0), k); strip('guilloche', fw, fb, (0, y, fz + dz * (fh - fb) / 2), (1, 0, 0), k=k)
        for dx in (-1, 1): h = relief.guilloche_band(fh - 2 * fb, fb, n_mid=1, ends=False) - E; add(f'guilloche_{side}', *geo.grid_plane(h, fh - 2 * fb, fb, (dx * (fw - fb) / 2, y, fz), (0, 0, 1), (-1, 0, 0), mask_below=0), k); strip('guilloche', fh - 2 * fb, fb, (dx * (fw - fb) / 2, y, fz), (0, 0, 1), (-1, 0, 0), k=k)
        for i in (0, 1): add(f'pilcap_{side}{i}', *built[f'pilcap{i}'], k)
        s45 = np.sqrt(.5)
        for nm, fn, z0, z1, off, tilt in (('tongues', relief.tongue_band, U['z_egg'], U['z_egg'] + .068, .054, 0), ('hearts', relief.heart_band, U['z_fr'], U['z_fr'] + .10, .156, 1)):
            for i, turn_ in enumerate((0, 45)):     # the two carved bands of the entablature on a wide and a narrow face
                dist = (U['a'], U['bn'])[i]; ln = model.oct_face(off)[i]; ht = (z1 - z0) * (np.sqrt(2) if tilt else 1); h = fn(ln, ht) - E
                v, q = geo.grid_plane(h, ln, ht, (0, -(dist + off), (z0 + z1) / 2), (1, 0, 0), (0, -s45, s45) if tilt else (0, 0, 1.), mask_below=0); add(f'frieze_{nm}_{side}', geo.turn(v, turn_), q, k); strip('frieze', ln, ht, (0, -(dist + off), (z0 + z1) / 2), (1, 0, 0), (0, -s45, s45) if tilt else (0, 0, 1.), k, turn_)
        add(f'gable_{side}', *built['gable'], k)
    def round_(name, tile, n, r, z, a0, scale):      # n equal tiles round the column
        h = np.tile(tile[:, :-1], (1, n)); h = np.hstack([h, h[:, :1]]) * scale - E; add(name, *geo.grid_cyl(h, r, *z, a0, a0 + 360, mask_below=0))
    add('garlands', *built['garlands']); add('leafband', *built['leafband'])
    c = model.STRING; tile = carve.string_tile(2 * np.pi * 1.10 / STRINGS, .080); round_('leafstring', tile, STRINGS, np.linspace(*c['r'], tile.shape[0]), c['z'], 0, 1.)
    np.savez_compressed(CACHE / 'strips.npz', **{k: np.array(v, np.float32) for k, v in strips.items()}); np.savez_compressed(CACHE / 'relief.npz', **out); print('relief', n[0], 'patches', sum(len(out[k]) for k in out if k.endswith('|q')) * 2, 'triangles', flush=True)

STRINGS = 28      # repeats of the leaf string round the column
LOW = dict(arms=0, pilcap=0, gable=0, garlands=0, leafband=0, leafstring=0)      # relief in part.glb; 0 = built light in solids.py or carve.py, else the triangles it is thinned to
def step_low():
    """Thin the fine relief for part.glb, patch by patch (cache/low_relief.npz). Bands that only need a normal map (guilloche, frieze) are left out: sheets.py lays flat strips there."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); z = np.load(CACHE / 'relief.npz'); out = {}; tot = {}; medal = lambda v: np.abs(v[:, :2]).min(1) < .255      # oval with letter and crown in the middle of a gable
    w = 2 * np.pi * 1.10 / STRINGS; c = carve.Strips(); carve.leaf_string(c, w, .080); sv, sf = c.mesh(); c = model.STRING; r = np.interp(sv[:, 1], (0, .080), c['r']) + sv[:, 2]; a = [np.radians(360 / STRINGS) * (sv[:, 0] / w + .5 + i) for i in range(STRINGS)]
    string = np.vstack([np.column_stack([r * np.cos(t), r * np.sin(t), np.interp(sv[:, 1], (0, .080), c['z'])]) for t in a]).astype(np.float32), np.vstack([sf + len(sv) * i for i in range(STRINGS)])
    made = solid_pieces(True)
    def light(name, kind):      # -> verts, triangles, uv in metres or None
        if kind == 'leafstring': return *string, None
        if kind in ('garlands', 'leafband'): return made[kind]
        v, f, t = arms_mesh(solids.ARMS[name[-2]][int(name[-1])], int(name[-1]), True) if kind == 'arms' else made['pilcap' + name[-1]] if kind == 'pilcap' else made['gable']
        return geo.turn(v, 90 * 'SENW'.index(name.split('_')[1][0])), f, t
    for k in sorted(z.files):
        name = k.split('|')[1]; kind = name.split('_')[0]
        if not k.endswith('|v') or kind not in LOW: continue
        v, f, t = light(name, kind); out[k] = v.astype(np.float32); out[k[:-1] + 'f'] = f; tot[kind] = tot.get(kind, 0) + len(f)
        if t is not None: out[k[:-1] + 't'] = t.astype(np.float32)
    np.savez_compressed(CACHE / 'low_relief.npz', **out); print('low relief', tot, sum(tot.values()), flush=True)

def step_wreath():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); f = ornament.wreath(.004); v, q = ornament.quads(f.d, f.lo, f.h); sculpted('wreath', v, q, 1500, extra=ornament.wreath_leaves(), built=ornament.wreath_leaves(True))

TEXTS = {0: ['A D. PEDRO IV', 'OS PORTUGUEZES', '1870'], 1: ['NASCEU', "EM 12 D' OUTUBRO", 'DE 1798'], 2: ['OUTORGOU', 'A CARTA CONSTITUCIONAL', "EM 29 D' ABRIL DE 1826"], 3: ['FALLECEU', 'EM 24 DE SETEMBRO', 'DE 1834']}

CAP, SQUEEZE, TRACK, LINE = .0725, .64, .010, .179      # letters (240, 704 px per metre of the panel): capital height, squeeze of the stored outlines, extra space between letters, distance between lines
def step_text():
    """Raised black letters of the four inscriptions (south, east, north, west): condensed capitals with thick and thin strokes as in 240.
    The outlines are stored in letters.json (see its 'source'), so the build needs no font file."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; U = model.UP; L = json.loads((HERE / 'letters.json').read_text()); G = L['glyphs']; em = CAP / L['cap']
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = .0025; cu.offset = .0009      # hairlines a little stronger than in the type
    def poly(pts):
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
        for q, (x, y) in zip(sp.points, pts): q.co = (x, y, 0, 1)
    for k, lines in TEXTS.items():
        for i, l in enumerate(lines):
            adv = [G[c]['adv'] * em * SQUEEZE + TRACK if c != ' ' else .034 for c in l]; fit = min(1., 1.30 / sum(adv)); x = -sum(adv) * fit / 2 + TRACK / 2; y = (1 - i) * LINE - CAP / 2
            for c, a in zip(l, adv):
                if c != ' ':
                    for cc in G[c]['c']: poly([(x + px * em * SQUEEZE * fit + 10 * k, y + py * em) for px, py in cc])
                x += a * fit
    ob = bpy.data.objects.new('t', cu); sc.collection.objects.link(ob); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); side = np.round(v[:, 0] / 10).astype(int); v[:, 0] -= 10 * side      # the four texts were laid out 10 m apart
    w = np.column_stack([v[:, 0], -(U['a'] + U['plate'] + .0025) - v[:, 2], v[:, 1] + U['panel_z']])
    for k in range(4): w[side == k] = geo.turn(w[side == k], 90 * k)
    pad = np.array([list(q.vertices) + [-1] * (4 - len(q.vertices)) for q in me.polygons if len(q.vertices) <= 4 and q.normal.z > .5], np.int32)      # fronts only: 5 mm in front of the plate, seen from 5 m and more
    np.savez_compressed(CACHE / 'text.npz', v=w.astype(np.float32), f=pad, fp=np.zeros((0, 4), np.int32)); print('text', len(pad), 'faces', flush=True)

def decimate(v, q, tris, keep=None):
    """Fine quads -> a light triangle mesh of about `tris` triangles (Blender's collapse decimation). Returns verts, (n, 3) faces.
    keep = (function: vertices -> True where the carving is, share of the triangles it gets): the two parts are thinned one after the other in the same mesh, so each gets its own number and there is no seam."""
    import bpy
    def thin(v, f, n, still=None):      # still: vertices that must stay as they are
        me = fast_mesh('d', v, f); ob = bpy.data.objects.new('d', me); bpy.context.scene.collection.objects.link(ob); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1., n / (len(f) * (f.shape[1] - 2.))); m.use_collapse_triangulate = True
        if still is not None: ob.vertex_groups.new(name='w').add(np.flatnonzero(still).tolist(), 1., 'REPLACE'); m.vertex_group = 'w'; m.invert_vertex_group = True
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh(); em.calc_loop_triangles(); vv = np.empty(len(em.vertices) * 3, np.float32); em.vertices.foreach_get('co', vv)
        t = np.empty(len(em.loop_triangles) * 3, np.int32); em.loop_triangles.foreach_get('vertices', t); ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return vv.reshape(-1, 3), t.reshape(-1, 3)
    q = np.asarray(q)
    if keep:
        fn, share = keep; carved = lambda v, f: int(fn(v)[f].any(1).sum()) * (f.shape[1] - 2); v, q = thin(v, q, carved(v, q) + tris * (1 - share), fn(v)); v, t = thin(v, q, tris, ~fn(v))
    else: v, t = thin(v, q, tris)
    _, first, n = np.unique(np.sort(t, 1), axis=0, return_index=True, return_counts=True); return v, t[np.sort(first[n == 1])]      # thinning leaves some faces folded flat onto each other: both go

def sculpted(name, v, q, tris, plain=None, built=None, extra=None):
    """Save a sculpted piece twice: all of it for the bake (fine_), thinned for part.glb (low_). plain = the same piece without its finest carving, to thin instead; built = (verts, triangles) added to the light mesh as they are, extra = (verts, quads) added to the fine one."""
    import bpy
    lv, lf = decimate(*(plain or (v, q)), tris)
    if extra: v, q = np.vstack([v, extra[0]]), np.vstack([q, extra[1] + len(v)])
    np.savez_compressed(CACHE / f'fine_{name}.npz', v=v.astype(np.float32), q=q.astype(np.int32))
    if built: lv, lf = np.vstack([lv, built[0]]), np.vstack([lf, built[1] + len(lv)])
    np.savez_compressed(CACHE / f'low_{name}.npz', v=lv, f=lf); print(name, 'fine', len(q) * 2, 'triangles, light', len(lf), flush=True)

def step_cap():
    import capital
    capital.save('cap')

def fast_mesh(name, v, q):
    """Mesh from arrays (all quads or all triangles) without Python lists: needed for the million-face relief."""
    import bpy
    w = q.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    me.loops.add(q.size); me.loops.foreach_set('vertex_index', np.asarray(q, np.int32).ravel()); me.polygons.add(len(q))
    me.polygons.foreach_set('loop_start', np.arange(0, q.size, w, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(q), w, np.int32)); me.update(calc_edges=True); me.validate(); return me

def blades(seed, base, out, size, n=18, wide=.20, lift=(.25, 1.2)):
    """A rosette of leaves (wide) or a tuft of grass (narrow, many): bent, pointed blades that spread from one point, up and away from the wall."""
    r = np.random.RandomState(seed); V, F = [], []; out = np.array([*out, 0.]) / np.linalg.norm(out); side = np.array([-out[1], out[0], 0])
    for _ in range(n):
        a = r.uniform(-1.45, 1.45); d = out * np.cos(a) * r.uniform(.4, 1) + side * np.sin(a); up = r.uniform(*lift); L = size * r.uniform(.5, 1.1); w = L * wide * r.uniform(.35, .6); wd = np.cross(d, [0, 0, 1.]); wd /= np.linalg.norm(wd); n0 = len(V); o = np.array(base) + (out * r.uniform(0, .2) + side * r.uniform(-.2, .2)) * size
        for t, q in ((0, .25), (.55, 1), (1, 0)): p = o + (d * t + np.array([0, 0, up * t - .6 * t * t])) * L; V += [p - wd * w * q, p + wd * w * q] if q else [p]
        F += [(n0, n0 + 1, n0 + 3, n0 + 2), (n0 + 2, n0 + 3, n0 + 4)]
    return np.array(V), F

def ivy(seed, line, out, n, spread, size=.20):
    """n overlapping cards of the ivy picture (leaves.py) along a line on the wall, each folded once so that it bulges: line = points (x, y, z), out = direction away from the wall, spread = (across, away) in
    metres, size = height of a card. The first ones lie dense and close to the wall, one in four is a thin sprig further out. Returns points, faces and their uv."""
    r = np.random.RandomState(seed); P = np.array(line, float); out = np.array([*out, 0.]) / np.linalg.norm(out); side = np.array([-out[1], out[0], 0]); V, F, T = [], [], []; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i in range(n):
        thin = i % 4 == 3; key = 'cd'[r.randint(2)] if thin else 'ab'[r.randint(2)]; x0, y0, w, h = leaves[key]; t = s[-1] * (i + .5 + r.uniform(-.8, .8)) / n if s[-1] else 0.; c = np.array([np.interp(t, s, P[:, k]) for k in range(3)]) + side * r.normal() * spread[0] * .45 + out * spread[1] * (r.uniform(.6, 1.) if thin else r.uniform(.1, .7)) + np.array([0, 0, r.normal() * spread[0] * .3])
        nr = out + r.normal(size=3) * .28 + [0, 0, .22]; nr /= np.linalg.norm(nr); a = np.cross([0, 0, 1.], nr); a /= np.linalg.norm(a); b = np.cross(nr, a); q = r.uniform(-1.4, 1.4); a, b = a * np.cos(q) + b * np.sin(q), b * np.cos(q) - a * np.sin(q); H = size * r.uniform(.75, 1.2) * (.6 if thin else 1.); W = H * w / h; n0 = len(V); flip = r.rand() < .5
        for u in (0, .5, 1):
            for v in (0, 1): V.append(c + a * (u - .5) * W + b * (v - .5) * H + nr * (.16 * H if u == .5 else 0)); T.append(((x0 + 1 + (1 - u if flip else u) * (w - 2)) / 1024, 1 - (y0 + 1 + (1 - v) * (h - 2)) / 512))
        F += [(n0, n0 + 2, n0 + 3, n0 + 1), (n0 + 2, n0 + 4, n0 + 5, n0 + 3)]
    return np.array(V), F, np.array(T)
leaves = dict(a=(0, 0, 384, 384), b=(384, 0, 384, 384), c=(768, 0, 256, 192), d=(768, 192, 256, 192), text=(0, 384, 1024, 128))      # AREA in leaves.py: x, y, width, height in px, from the top

def plants():
    """Where the photos of 2022 show them (204 south, 203 east, 206 north, 205 west): (green, dark ivy)."""
    P = model.LP; e, n = (lambda k: model.diag(k)), (lambda k: np.array([-model.diag(k)[1], model.diag(k)[0]])); at = lambda k, along, s, z: (*(e(k) * along + n(k) * s), z); g, d = [], []
    g += [blades(1, (-.68, -2.705, 1.815), (0, -1), .16, 18), blades(2, (.36, -2.705, 1.815), (0, -1), .13, 16), blades(3, (-1.96, -2.62, 2.06), (-.3, -1), .12, 14)]      # south: two rosettes on the slab, one in a joint
    for i, (k, s, z, size) in enumerate(((2, .33, 4.33, .19), (3, -.33, 4.33, .19), (2, -.33, 4.17, .15), (1, -.33, 4.20, .16))): g.append(blades(10 + i, at(k, 2.60, s, z), n(k) * np.sign(s) + e(k) * .3, size, 46, .055, (.7, 1.7)))      # grass at the back ends of the scroll rolls
    g.append(blades(20, (-2.38, .92, 4.0), (-1, 0), .20, 12, .16, (.9, 1.7)))      # west: one plant on the cornice
    g += [blades(21, (-2.71, -.84, 1.80), (-1, 0), .13, 16, .10, (.8, 1.7)), blades(22, (-2.70, .72, 1.80), (-1, 0), .06, 9, .14), blades(23, (-2.80, -2.16, 1.80), (-1, 0), .13, 16, .10, (.8, 1.7))]      # west: three tufts on the marble slab (205)
    d += [ivy(1, [(-1.88, -2.47, 3.86), (-1.80, -2.36, 3.66)], (-.2, -1), 5, (.05, .03), .13), ivy(2, [(-1.66, -2.29, 3.62), (-1.62, -2.27, 3.48)], (0, -1), 4, (.04, .03), .11)]      # south, left end of the cornice
    d.append(ivy(3, [at(0, 3.13, -.47, 3.06), at(0, 3.17, -.47, 2.60), at(0, 3.20, -.47, 2.08)], -n(0), 34, (.07, .06), .20))      # east: over the foot of the right rod
    g.append(blades(14, at(1, 2.62, .47, 4.03), n(1) + e(1) * .2, .42, 44, .075, (.7, 1.9)))      # west: a fern behind the left scroll
    d += [ivy(4, [(-2.12, -.62, 4.66), (-2.12, -1.10, 4.67), (-2.11, -1.36, 4.68), (-2.04, -1.62, 4.62)], (-1, 0), 34, (.07, .07), .17), ivy(9, [(-2.13, -.22, 4.64), (-2.14, -.28, 4.44)], (-1, 0), 5, (.04, .02), .12), ivy(5, [(-2.78, 2.34, 1.86), (-2.78, 1.95, 1.86), (-2.74, 1.45, 1.83)], (-1, 0), 26, (.05, .10), .14)]      # west: under the octagon, thick towards the right, and at the left corner of the slab
    d += [ivy(6, [at(0, 3.90, .78, 1.50), at(0, 3.84, .76, 1.78), at(0, 3.65, .72, 1.94), at(0, 3.48, .66, 2.06), at(0, 3.36, .62, 1.94)], (-.2, 1), 58, (.13, .11), .25), ivy(7, [at(0, 3.29, .47, 1.95), at(0, 3.29, .47, 2.30)], n(0), 8, (.03, .03), .12), ivy(8, [(1.88, 2.47, 3.98), (1.84, 2.42, 3.72), (1.72, 2.31, 3.52)], (.2, 1), 9, (.05, .03), .13)]      # north: lower left corner, left end of the cornice
    k = np.cumsum([0] + [len(v) for v, _, _ in d]); return geo.join(g), (np.vstack([v for v, _, _ in d]), [tuple(i + a for i in q) for (_, f, _), a in zip(d, k) for q in f], np.vstack([t for _, _, t in d]))

def plant_objects():
    """Weeds in plain colour, ivy as cards with the cut-out picture of leaves.py, and the builder's two lines (205) as one card 2 mm in front of the lowest course on the west."""
    import bpy
    def ob(name, v, f, mat, uv=None):
        me = bpy.data.meshes.new(name); me.from_pydata((np.asarray(v, float) + [0, 0, FOOT]).tolist(), [], f); me.materials.append(mat); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.set_sharp_from_angle(angle=np.radians(35))
        if uv is not None: me.uv_layers.new(name='UVMap').uv.foreach_set('vector', np.asarray(uv, 'f4')[[i for q in f for i in q]].ravel())
        return bpy.data.objects.new(name, me)
    def cut(name, rough, hard):
        m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = not hard; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(CACHE / 'plants.webp'), check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); a = t.outputs[1]
        if hard: g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; nt.links.new(a, g.inputs[0]); a = g.outputs[0]      # the exporter writes this as alphaMode MASK
        nt.links.new(a, b.inputs['Alpha']); return m
    (gv, gf), (iv, jf, uv) = plants(); m = material('monument_weeds', color=(.125, .185, .040), rough=.7); m.use_backface_culling = False; x = -(model.LP['A'] + .430 + .002); x0, y0, w, h = leaves['text']; u0, u1, v1, v0 = x0 / 1024, (x0 + w) / 1024, 1 - y0 / 512, 1 - (y0 + h) / 512
    return [ob('monument_weeds', gv, gf, m), ob('monument_ivy', iv, jf, cut('monument_ivy', .7, True), uv), ob('monument_builder', [(x, -1.20, 1.866), (x, -2.00, 1.866), (x, -2.00, 1.966), (x, -1.20, 1.966)], [(0, 1, 2, 3)], cut('monument_builder', .85, False), [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])]

OUT = HERE      # where tex/, part.blend and part.glb go; cache/trial for a trial
def material(name, sheet=None, color=(1, 1, 1), rough=.8):
    """Principled fed by image textures only (or plain values), in the shapes the glTF exporter understands."""
    import bpy
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    if sheet:
        def tex(what): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(OUT / 'tex' / f'{sheet}_{what}.webp'), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if what == 'colour' else 'Non-Color'; return t.outputs['Color']
        nt.links.new(tex('colour'), b.inputs['Base Color']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('normal'), nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal'])
        sep = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex('rough'), sep.inputs[0]); nt.links.new(sep.outputs['Green'], b.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], b.inputs['Metallic'])
    return m

def marble_material(k):
    """Tile k times the vertex colour, its normals, and the occlusion of the sheet on the second uv: all plain glTF."""
    import bpy
    m = bpy.data.materials.new('monument_marble_' + k); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .62; new, link = nt.nodes.new, nt.links.new
    def tex(what, uv): t = new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(OUT / 'tex' / f'marble_{what}.webp'), check_existing=True); t.image.colorspace_settings.name = 'sRGB' if 'colour' in what else 'Non-Color'; u = new('ShaderNodeUVMap'); u.uv_map = uv; link(u.outputs[0], t.inputs[0]); return t.outputs['Color']
    x = new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; vc = new('ShaderNodeVertexColor'); vc.layer_name = 'Color'; link(tex(k + '_colour', 'UVMap'), x.inputs[6]); link(vc.outputs[0], x.inputs[7]); link(x.outputs[2], b.inputs['Base Color'])
    nm = new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; link(tex(k + '_normal', 'UVMap'), nm.inputs['Color']); link(nm.outputs[0], b.inputs['Normal'])
    g = bpy.data.node_groups.get('glTF Material Output') or bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree')
    if not g.interface.items_tree: g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
    n = new('ShaderNodeGroup'); n.node_tree = g; sep = new('ShaderNodeSeparateColor'); link(tex('shade', 'lightmap'), sep.inputs[0]); link(sep.outputs['Red'], n.inputs['Occlusion']); return m

def step_blend():
    """part.blend and part.glb, the same content: the light meshes with their baked pictures and a few weeds."""
    import bpy, sheets
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; col = bpy.data.collections.new('monument'); s.collection.children.link(col); mats = {sh: material('monument_' + sh, sh) for sh in sheets.SHEETS if sh != 'marble'}; tiles = [marble_material(k) for k in 'ab']; count = {}
    with bpy.data.libraries.load(str(sheets.LOW)) as (src, dst): dst.objects = src.objects
    for ob in dst.objects:
        col.objects.link(ob); me = ob.data; name = ob.name[9:]; me.materials.clear(); [me.materials.append(m) for m in (tiles if name == 'marble' else [mats[sheets.OBJ[name]]])]; me.attributes.remove(me.attributes['rnd'])
        if 'smart' in me: del me['smart']
        uv = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['UVMap'].uv.foreach_get('vector', uv); count[name] = len(me.polygons)      # the sheets hold every triangle once, so the same layout, blown up to the full square, is the lightmap UV
        uv = uv.reshape(-1, 2); lo = uv.min(0); lay = me.uv_layers.new(name='lightmap'); lay.uv.foreach_set('vector', ((uv - lo) / (uv - lo).max()).ravel()); me.uv_layers.active = me.uv_layers['UVMap']; me.uv_layers['UVMap'].active_render = True
        if name == 'marble':      # uv 0 = the repeating tile, uv 1 = the sheet (occlusion, lightmap)
            t = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers['tile'].uv.foreach_get('vector', t); me.uv_layers['UVMap'].uv.foreach_set('vector', t); me.uv_layers['lightmap'].uv.foreach_set('vector', uv.ravel()); me.uv_layers.remove(me.uv_layers['tile']); kd = np.empty(len(me.polygons), 'i4'); me.attributes['kind'].data.foreach_get('value', kd); me.polygons.foreach_set('material_index', kd); me.attributes.remove(me.attributes['kind'])
    for ob in plant_objects(): col.objects.link(ob); count[ob.name] = sum(len(q.vertices) - 2 for q in ob.data.polygons)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT / 'part.blend'), relative_remap=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT / 'part.glb'), export_format='GLB', export_image_format='AUTO', export_yup=True, export_apply=False, export_cameras=False, export_lights=False)
    size = (OUT / 'part.glb').stat().st_size / 1e6; arch = sum(count.values()); print(count); print('architecture', arch, 'triangles; part.glb', round(size, 2), 'MB', flush=True)
    assert size < 12 and arch < 120000, 'over budget'

def step_uv():
    import sheets
    sheets.step_uv()
def step_check():
    import sheets
    sheets.step_check()
def step_tex():
    import sheets
    sheets.TEX = OUT / 'tex'; sheets.step_tex()
def step_bake(name):      # bake_<sheet>_<colour | normal | rough>[@scale]
    import sheets
    name, _, scale = name.partition('@'); _, sheet, what = name.split('_'); sheets.bake(sheet, what, float(scale or 1))

BAKES = ['bake_marble_colour'] + [f'bake_{s}_{w}' for s in ('apron', 'low', 'high', 'dark') for w in ('colour', 'normal', 'rough')]
if __name__ == '__main__':
    steps = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    for st in steps or ['arch', 'apron', 'relief', 'low', 'text', 'cap', 'wreath', 'uv', 'check', *BAKES, 'tex', 'blend']: st, _, trial = (st, '', '') if st.startswith('bake_') else st.partition('@'); OUT = CACHE / 'trial' if trial else HERE; OUT.mkdir(exist_ok=True); step_bake(st) if st.startswith('bake_') else globals()['step_' + st]()
