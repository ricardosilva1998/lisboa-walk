# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The accepted corner without its coarse far stretch, which parts/calcada_square replaces: whole stones are dropped, nothing kept is changed.
blender -b --factory-startup -P parts/calcada_square/corner.py     writes corner.glb (the walk loads it instead of parts/calcada/part.glb), the same as cache/calcada/part.blend for tools/render.py (--parts calcada_square/cache/calcada) and seam.json (where the new paving takes over)
With -- --out new: the worn copy (wear.py) as cache/new/corner.glb and cache/new/calcada/part.blend; the live files and seam.json stay."""
import json, pathlib, sys
import bpy, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import base
NEW = 'new' in sys.argv; G = base.load(); FY, CX, CY = G['FINE_Y'], G['CORNER_X'] + 2, G['CORNER_Y']; seam = {}
bpy.ops.wm.open_mainfile(filepath=str(base.CORNER / 'part.blend')); before = after = 0


def read(me):
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); vi = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', vi)
    n = np.empty(len(me.polygons), int); me.polygons.foreach_get('loop_total', n); return co.reshape(-1, 3), vi, np.repeat(np.arange(len(n)), n), n


def arc(line, p):                               # distance along a line of points and beside it, for every point
    a, e = line[:-1], np.diff(line, axis=0); L = np.linalg.norm(e, axis=1); s0 = np.r_[0, np.cumsum(L)[:-1]]; t = np.clip(((p[:, None] - a) * e).sum(2) / L ** 2, 0, 1); d = np.linalg.norm(p[:, None] - a - t[..., None] * e, axis=2); i = d.argmin(1); k = np.arange(len(p)); return s0[i] + t[k, i] * L[i], d[k, i]


for ob in list(bpy.data.collections['calcada'].objects):
    me = ob.data; co, vi, f, n = read(me); mid = np.stack([np.bincount(f, co[vi, k]) for k in (0, 1)], 1) / n[:, None]; name = ob.name; before += len(me.polygons)
    if name in ('calcada_blots', 'calcada_grate_square'): after += len(me.polygons); continue
    if name == 'calcada_square':
        keep = (mid[:, 0] < CX) & (mid[:, 1] < CY); nxt = np.r_[vi[1:], 0]; last = np.r_[f[1:] != f[:-1], True]; first = np.r_[True, f[1:] != f[:-1]]; nxt[last] = vi[first]
        edge = np.unique(np.sort(np.stack([vi, nxt], 1), 1), axis=0, return_inverse=True)[1].ravel(); lab = np.arange(len(keep))      # single triangles that hang on by a corner go with the rest
        while True:
            lo = np.full(edge.max() + 1, len(keep)); k = keep[f]; np.minimum.at(lo, edge[k], lab[f[k]]); new = lab.copy(); np.minimum.at(new, f[k], lo[edge[k]])
            if (new == lab).all(): break
            lab = new
        keep &= lab == np.bincount(lab[keep]).argmax(); e = {(a, b) for a, b, k in zip(vi, nxt, keep[f]) if k}; rim = {}
        for a, b in e:
            if (b, a) not in e: rim.setdefault(a, []).append(b)      # directed edges of the kept piece that no kept face shares
        loops = []
        while rim:
            a = next(iter(rim)); loop = [a]
            while True:
                b = rim[loop[-1]].pop(); rim = rim if rim[loop[-1]] else {k: v for k, v in rim.items() if v}
                if b == a: break
                loop.append(b)
            loops.append(loop)
        big = max(loops, key=lambda l: np.ptp(co[l, 0])); other = {v for a, k in zip(vi, keep[f]) if not k for v in (a,)}; seam['square'] = [[*co[v].round(6), int(v in other)] for v in big]   # x, y, z, 1 = on the seam
    elif name.startswith('calcada_pavement') or name == 'calcada_drain':
        keep = mid[:, 1] < FY; on = abs(co[:, 1] - FY) < 1e-4; seam[name] = sorted(co[on].round(6).tolist()); low = co[:, 1] < co[:, 1].min() + 1e-4; seam[name + '_south'] = sorted(co[low].round(6).tolist())
    else:
        lab = base.pieces(co, vi, f); m = lab.max() + 1; c = np.stack([np.bincount(lab, co[:, k]) for k in (0, 1)], 1) / np.bincount(lab)[:, None]
        if 'square' in name:
            line = G['RIM'] if name == 'calcada_kerb_square' else G['offset'](G['RIM'], G['KO']); good = (c[:, 0] < CX) & (c[:, 1] < FY); s, d = arc(line, co[:, :2]); s[d > .011] = 1e9; start = np.full(m, 1e9); np.minimum.at(start, lab, s)
            seam[name] = [float(start[good].min()), float(start[~good & (c[:, 0] > 0)].min())]       # along the kerb line from the north-west: the kept stones lie between these two joints
        else:
            start = np.full(m, 1e9); np.minimum.at(start, lab, co[:, 1]); good = start < FY - 1e-3
            if name == 'calcada_slabs_strips': seam[name] = [float(start[~good & (side * (c[:, 0] + 40) > 0)].min()) for side in (-1, 1)]
            else: seam[name] = float(start[~good].min())
        keep = good[lab[vi[np.r_[0, np.cumsum(n)[:-1]]]]]
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.nonzero(~keep)[0]], context='FACES'); bm.to_mesh(me); bm.free(); after += len(me.polygons)
out, glb = (base.HERE / 'cache/new/calcada', base.HERE / 'cache/new/corner.glb') if NEW else (base.HERE / 'cache/calcada', base.HERE / 'corner.glb'); out.mkdir(parents=True, exist_ok=True)
if NEW: import wear; assert json.loads(json.dumps(seam)) == json.loads((base.HERE / 'seam.json').read_text()), 'the corner has changed: build it without --out new first'; wear.finish(G, bpy.data.collections['calcada'], True)
else: (base.HERE / 'seam.json').write_text(json.dumps(seam))
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'part.blend'), compress=True)
bpy.ops.export_scene.gltf(filepath=str(glb), export_format='GLB', export_image_format='AUTO', export_yup=True, export_apply=False, export_vertex_color='MATERIAL', export_cameras=False, export_lights=False, export_attributes=NEW)
if NEW: wear.shine()
print('CORNER', before, 'to', after, 'faces, GLB %.1f MB' % (glb.stat().st_size / 1e6), {k: v for k, v in seam.items() if not isinstance(v, list) or len(v) < 3}, len(seam['square']))
