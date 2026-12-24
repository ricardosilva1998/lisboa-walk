# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near version of the arch. blender -b --factory-startup -P parts/arch/build.py   (paint.py first: it makes tex/; pack.py after it: 20 MB is the limit)
-> part.blend and cache/part.glb, which pack.py makes smaller; copy it to part.glb when `BASE=/parts/arch/cache/ bash parts/arch/street.sh ... near` looks right (for everybody within 90 m; farther away far.glb is enough). Shapes: model.py, relief.py, figures.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import bpy, numpy as np
from mathutils import Matrix
import figures      # first: ../buildings, which geo.py puts in front, has a figures.py too
import model as M, relief, mats, paint, sky; from geo import *; from mesh import build as _build, text
TEX = HERE / 'tex'; PLACE = Matrix.Translation((*M.ORIGIN, 0)) @ Matrix.Rotation(-M.TURN, 4, 'Z'); FACE = dict(S=0, E=90, N=180, W=270); FINE = ('white', 'glass', 'iron', 'bronze', 'mark', 'door')
IMG = dict(wall='wall', cornice='cornice', crust='crust', stone='lioz', vault='wall', shaft='shaft', slab='shaft', floor='floor', tile_new='tiles', tile_old='tiles', field='yellow', plaster='plaster')

def materials():
    mk = lambda n, *a, **k: mats._material(n, *a, tex=TEX, **k); D = {k: mk('arch_' + v, img=v, rough=.85, tint=True) for k, v in IMG.items() if k not in ('vault', 'tile_old', 'slab')}; D['vault'], D['tile_old'], D['slab'] = D['wall'], D['tile_new'], D['shaft']
    for k in 'SN': D['ornament' + k] = mk('arch_ornament' + k, img='ornament' + k, rough=.82, tint=True)
    for k, (*c, r) in PLAIN.items(): D[k] = mk('arch_' + k, c, r, tint=True)          # the colour itself goes into the corners (worn), so that these take the shade as well
    D['glass'] = mats._material('glass', img='interiors', rough=.03, ior=1.8, wavy=True); D['dial'] = D['stone']; return D
PLAIN = dict(white=(.62, .62, .58, .42), iron=(.016, .019, .020, .5), bronze=(.030, .034, .030, .42), wreath=(.045, .10, .075, .55), zinc=(.34, .33, .31, .6), mark=(.15, .125, .105, .7), door=(.030, .060, .042, .5), pane=(.02, .024, .028, .1))
TILE = dict(tile_new=(.80, .42, .27), tile_old=(.52, .34, .26))
def uvs(mat):
    if mat.startswith('ornament'): s = 1 if mat[-1] == 'S' else -1; return lambda c, n: np.c_[np.clip((s * c[:, 0] + 5.36) / 10.72, 0, 1), np.clip((c[:, 2] - relief.Z0) / 12.8, 0, 1)]
    a, b = paint.SIZE.get(IMG.get(mat, 'lioz'))
    def f(c, n):
        if mat == 'shaft': w = np.arctan2(n[:, 1], n[:, 0]); t = np.arctan2(c[:, 1], c[:, 0]); t = w + (t - w + np.pi) % (2 * np.pi) - np.pi; return np.c_[t / (2 * np.pi), c[:, 2] / b]
        if mat == 'crust': lo, hi = np.array(M.RUNS).T; q = np.abs(c[:, 2, None] - (lo + hi) / 2).argmin(1); return np.c_[np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), c[:, 1], c[:, 0]) / a, np.clip((c[:, 2] - lo[q]) / (hi[q] - lo[q]), .01, .99)]          # the band of every point, not one for the whole mesh: two of the three bands got a single row of the picture, a barcode.
        if mat == 'cornice': return np.c_[np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), c[:, 1], c[:, 0]) / a, (c[:, 2] + .7 * np.where(np.abs(n[:, 0]) > np.abs(n[:, 1]), c[:, 0], c[:, 1])) / b]
        if mat.startswith('tile'): return np.c_[c[:, 0] / a, np.hypot(c[:, 1], c[:, 2] * .7) / b]
        k = np.abs(n).argmax(1)[:, None]; return np.where(k == 0, c[:, [1, 2]], np.where(k == 1, c[:, [0, 2]], c[:, [1, 0]] if mat != 'floor' else c[:, [0, 1]])) / (a, b)
    return f
def dense(m, step=1.):
    """Cuts big quads into pieces of at most `step` metres, so that shade can sit in the corners."""
    v = np.array(m.v, float); o = Mesh(); o.v, o.t = list(m.v), list(m.t); L = lambda a, b: np.linalg.norm(v[a] - v[b])
    for i, (f, k, s) in enumerate(zip(m.f, m.m, m.s)):
        n, q = (int(np.ceil(max(L(f[0], f[1]), L(f[2], f[3])) / step)), int(np.ceil(max(L(f[1], f[2]), L(f[3], f[0])) / step))) if len(f) == 4 and k not in FINE and i not in m.uv else (1, 1); n, q = (max(n, 2) if q > 1 and n == 1 and L(f[0], f[1]) > .25 else n, max(q, 2) if n > 1 and q == 1 and L(f[1], f[2]) > .25 else q)      # a narrow strip in a corner needs a middle, or it is shaded like its edges
        if n * q == 1:
            if i in m.uv: o.uv[len(o.f)] = m.uv[i]
            o.f.append(f); o.m.append(k); o.s.append(s); continue
        x, y = np.meshgrid(np.linspace(0, 1, n + 1), np.linspace(0, 1, q + 1), indexing='ij'); W = np.stack([(1 - x) * (1 - y), x * (1 - y), x * y, (1 - x) * y], -1).reshape(-1, 4); z = len(o.v); o.v += (W @ v[f]).tolist(); o.t += (W @ np.array([m.t[j] for j in f])).tolist(); g = lambda a, b: z + a * (q + 1) + b
        F = [[g(a, b), g(a + 1, b), g(a + 1, b + 1), g(a, b + 1)] for a in range(n) for b in range(q)]; o.f += F; o.m += [k] * len(F); o.s += [s] * len(F)
    return o
def weld(m):
    """Corner points at the same place become one: half the file. Hard edges come back by angle (creased)."""
    v = np.array(m.v, float); own = np.zeros(len(v))
    for f, k in zip(m.f, m.m): own[f] = list(PLAIN).index(k) + 1 if k in PLAIN else 0          # their colour sits in the corners: never shared with stone
    _, i, back = np.unique(np.c_[np.round(v, 4), own], axis=0, return_index=True, return_inverse=True); back = back.ravel(); n = np.bincount(back); t = np.stack([np.bincount(back, np.array(m.t, float)[:, k]) / n for k in range(3)], 1); o = Mesh(); o.v, o.t = v[i].tolist(), t.tolist()
    for j, (f, k, s) in enumerate(zip(m.f, m.m, m.s)):
        g = back[f].tolist()
        if len(set(g)) < 3: continue
        if len(set(g)) < len(g):
            if j in m.uv: m.uv[j] = [m.uv[j][q] for q in range(len(g)) if g[q] != g[q - 1]]
            g = [g[q] for q in range(len(g)) if g[q] != g[q - 1]]
        if j in m.uv: o.uv[len(o.f)] = m.uv[j]
        o.f.append(g); o.m.append(k); o.s.append(True)
    return o
def creased(me): me.validate(); me.set_sharp_from_angle(angle=np.radians(32))
def worn(m):
    """Colour of age in the corners: grey on ledges where rain and soot lie, clay on roofs."""
    v = np.array(m.v, float); up = np.zeros(len(v)); t = np.array(m.t, float)
    for f, k in zip(m.f, m.m):
        n = np.cross(v[f[1]] - v[f[0]], v[f[2]] - v[f[1]]); n /= np.linalg.norm(n) + 1e-12
        if k in ('stone', 'wall', 'slab', 'cornice', 'crust'): up[f] = np.maximum(up[f], n[2])
        elif k in TILE: t[f] = TILE[k]
        elif k in PLAIN: t[f] = PLAIN[k][:3]
    w = .06 * np.sin(v[:, 0] * 2.1 + v[:, 2] * .7) + .05 * np.sin(v[:, 1] * 2.7 + v[:, 2] * 1.3); g = np.clip(up, 0, 1)[:, None] * (.30 + w)[:, None]; m.t = (t * (1 - g * (1, .97, .92))).tolist(); return m
def carved(S, faces):
    """One carved field, thinned out where it is flat."""
    p = Mesh(); M.fronts(p, True, .025); D = p.split(lambda k, c: 'rest' if k != 'ornament' else 'S' if c[1] < 0 else 'N'); S['relief'].join(D['rest'])
    for k in 'SN':
        me = bpy.data.meshes.new(k); me.from_pydata(D[k].v, [], D[k].f); ob = bpy.data.objects.new(k, me); bpy.context.scene.collection.objects.link(ob); a = ob.modifiers.new('d', 'DECIMATE'); a.ratio = faces / tris(D[k]); r = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        S['relief'].add([tuple(v.co) for v in r.vertices], [list(f.vertices) for f in r.polygons], 'ornament' + k, True); bpy.data.objects.remove(ob)
def letters(m, depth=.05, res=2):
    """Bronze letters of the parapet: 'to the virtues of the ancestors, that it may serve as a lesson to all, at public expense'."""
    for s, y, z, h, w, o in (('VT. SIT. OMNIBVS.DOCVMENTO. P. P. D.', -.05, 30.18, .60, 8.5, .02), ('MAIORVM', 0, 31.74, .49, 2.09, 0), ('VIRTVTIBVS', 0, 32.57, .47, 2.85, 0)):
        t = Mesh(); text(t, s, 0, 0, 1, 0, 'bronze', 'Arial Bold.ttf', depth, res); v = np.array(t.v); a, b = v.min(0), v.max(0); d = {.02: 7.04, 0: 6.90 if s[0] == 'M' else 6.76}[o]; t.v = [(d + p[0] - a[0], y + (p[1] - (a[1] + b[1]) / 2) * w / (b[1] - a[1]), z + (p[2] - a[2]) * h / (b[2] - a[2])) for p in t.v]; put(m, t, (0, 0, 0), 'S')
def meshes():
    S = {k: Mesh() for k in ('body', 'vault', 'relief', 'figures', 'floor', 'sides')}; M.tower(S['body'], True); M.vault(S['vault'], True); carved(S, 35000); figures.all_figures(S['figures'], True); M.floor(S['floor']); M.wings(S['sides'], True); put(S['body'], M.clock(True), (0, M.VN, 0), 'N'); letters(S['body']); I = []; C = {}
    for w, h, at, face in M.capitals(S, True): I.append((f'capital_{w}{"_half" * h}', C.setdefault((w, h), M.capital(True, w, h)), at, FACE[face]))
    s = Mesh(); M.column(s, 0, 0, True); I += [('column', s, (*p, 0), 0) for p in M.COLUMNS]
    return S, I
def shade(obs):
    """Vertex colours. Colour: age and soot in the corners (sky within 1.4 m). Alpha: how much of the open sky a spot sees (within 30 m); far.js dims the sky's light with it, or the vault is as bright as the front."""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 40; s.world = s.world or bpy.data.worlds.new('w'); done = set()
    for ob in obs:
        me = ob.data
        if me.name in done or 'Col' not in me.color_attributes: continue
        done.add(me.name); _, Q = sky.seen(ob, (1.4, 30)); n = len(me.vertices)
        c = me.color_attributes['Col']; p = np.empty(n * 4, np.float32); c.data.foreach_get('color', p); p = p.reshape(-1, 4); p[:, :3] *= 1 - (1 - Q[0][:, None]) * np.array([.24, .22, .19] if 'relief' in me.name else [.34, .36, .39]); p[:, 3] = Q[1]; c.data.foreach_set('color', p.ravel()); me.color_attributes.active_color = c
        g = me.name; print('sky', g, np.percentile(Q[1], [10, 50, 90]).round(2), flush=True)
def export(name, obs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; f = HERE / name; bpy.ops.export_scene.gltf(filepath=str(f), export_format='GLB', use_selection=True, export_animations=False, export_image_format='WEBP', export_vertex_color='ACTIVE'); print(name, round(f.stat().st_size / 1e6, 1), 'MB,', len(obs), 'objects', flush=True); return f.stat().st_size / 1e6
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; top = bpy.data.collections.new('arch'); s.collection.children.link(top); D = materials(); S, I = meshes(); obs, shared = [], {}; drawn = stored = 0
    prep = lambda m: weld(worn(dense(M.crusted(m, M.RUNS))))
    for k, m in S.items():
        for part, q in prep(m).split(lambda n, c: 'fine' if n in FINE else 'main').items(): n = f'arch_{k}' + '_fine' * (part == 'fine'); ob = _build(q, n, top, D, uvs, lightmap=part == 'main'); creased(ob.data); ob.data.transform(PLACE); obs.append(ob); stored += tris(q); print(n, tris(q))
    for n, m, at, turn in I:
        if n not in shared: shared[n] = {part: _build(q, f'arch_{n}' + '_fine' * (part == 'fine'), top, D, uvs, lightmap=part == 'main') for part, q in prep(m).split(lambda k, c: 'fine' if k in FINE else 'main').items()}; stored += tris(m); print(n, tris(m)); new = True
        else: new = False
        for part, o in shared[n].items():
            ob = o if new else bpy.data.objects.new(o.name, o.data)
            if new: creased(o.data)
            if not new: top.objects.link(ob)
            ob.matrix_world = PLACE @ Matrix.Translation(at) @ Matrix.Rotation(np.radians(turn), 4, 'Z') @ (Matrix() if n == 'column' else Matrix.Rotation(np.radians(-90), 4, 'Z')); obs.append(ob)
    bpy.context.view_layer.update(); drawn = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in obs); print('TRIANGLES stored', stored, 'drawn', drawn, flush=True); shade(obs)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'part.blend'), compress=True); export('cache/part.glb', obs); assert drawn < 450000, drawn
if __name__ == '__main__': main()
