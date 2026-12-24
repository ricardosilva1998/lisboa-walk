# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Lions, four women, relief of the statues session (parts/statues/BENTO.md) and lamps of parts/trees_lamps set in place -> data/figures.glb (near), data/figures_far.glb (with the trees from afar, their near shapes stay in parts/trees_lamps/trees_sao_bento.glb); ground pictures from our own parts -> data/*.webp
uv run -q --with numpy --with pillow --with scipy --with trimesh --with fast-simplification python parts/sao_bento/assets.py       (plain Python, seconds; again only when a source changes)"""
import json, pathlib, shutil, struct, sys
import numpy as np, trimesh, fast_simplification
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; D = HERE / 'data'; sys.path.insert(0, str(HERE))
from palace import world
for a, b in (('sao_roque/data/stones_c', 'stones_c'), ('sao_roque/data/stones_n', 'stones_n'), ('sao_roque/data/sett_c', 'sett_c'), ('sao_roque/data/sett_n', 'sett_n'), ('sao_roque/data/wall_c', 'wall_c'), ('principe_real/data/cover_c', 'cover_c')): shutil.copyfile(PARTS / f'{a}.webp', D / f'{b}.webp')
WARM = (.66, .60, .49)      # pale limestone, linear, for the relief, which has no colours of its own
def set_down(v, at, z, deg): c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); return np.c_[at[0] + v[:, 0] * c - v[:, 1] * s, at[1] + v[:, 0] * s + v[:, 1] * c, z + v[:, 2]]
def piece(name, at, z, deg, flip=False, most=None):
    q = np.load(PARTS / f'statues/cache/{name}.npz'); v, f = q['v'].astype(float), q['f'].astype(int); col = q['col'][:, :3].astype(float) if 'col' in q.files else np.tile(WARM, (len(v), 1))
    if flip: v[:, 1] *= -1; f = f[:, ::-1]
    if most and len(f) > most: w, f = fast_simplification.simplify(v.astype('f4'), f.astype('i4'), 1 - most / len(f)); near = np.array([np.argmin(((v - p) ** 2).sum(1)) for p in w]); v, col = w.astype(float), col[near]
    v = set_down(v, at, z, deg); m = trimesh.Trimesh(np.c_[v[:, 0], v[:, 2], -v[:, 1]], f, process=False); m.vertex_normals      # normals from the shape itself
    m.visual = trimesh.visual.ColorVisuals(m, vertex_colors=np.clip(np.c_[col, np.ones(len(col))] * 255, 0, 255).astype(np.uint8)); return m
def shapes(name):      # a model of trees_lamps: node -> points, normals, faces, colours, (places, scales, turns)
    b = (PARTS / f'trees_lamps/{name}.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[28 + n:]
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype({5126: '<f4', 5120: 'i1', 5121: 'u1', 5123: '<u2', 5125: '<u4'}[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', t.itemsize * k)
        return np.ndarray((a['count'], k), t, B, o, (s, t.itemsize)).astype(float)
    out = {}
    for x in j['nodes']: p = j['meshes'][x['mesh']]['primitives'][0]; a = p['attributes']; g = x.get('extensions', {}).get('EXT_mesh_gpu_instancing', {}).get('attributes', {}); out[x['name']] = (acc(a['POSITION']), acc(a['NORMAL']), acc(p['indices']).astype(int).reshape(-1, 3), acc(a['COLOR_0']), [acc(g[k]) for k in ('TRANSLATION', 'SCALE', 'ROTATION') if k in g])
    return out
def many(shape, places):      # one mesh of a shape on many places [x, y up, z, size, turn]
    v, n, f, c = shape[:4]; V, N = [], []
    for x, y, z, s, a in places: q = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); V.append(v * s @ q.T + [x, y, z]); N.append(n @ q.T)
    k = len(places); return trimesh.Trimesh(np.concatenate(V), np.concatenate([f + i * len(v) for i in range(k)]), vertex_normals=np.concatenate(N), vertex_colors=np.tile(c, (k, 1)).astype(np.uint8), process=False)
def lamps(far):      # the kit's lamp in two heights (photo 244 against the front): 11.5 m on the forecourt, 13.3 m at the street
    S = shapes('lamps_sao_bento'); return trimesh.util.concatenate([many(S[f"cluster_lamp{'_far' * far}_{high}"], [(x, z, -y, 1, .8)]) for u, w, z, high in ((-20.4, -38.3, 10.14, 133), (20.6, -38.3, 10.14, 133), (-20.4, -19.4, 17.72, 115), (20.7, -19.4, 17.72, 115)) for x, y in [world(u, w)]])
def thin(s):      # the kit's far tree is 154 loose leaf cards, too many for our light version: a closed skin round its leaves and a trunk, about 34 triangles
    v, _, f, c, at = s; green = c[:, 1] > c[:, 0]; w, g = trimesh.convex.convex_hull(v[green]).vertices, trimesh.convex.convex_hull(v[green]).faces; w, g = fast_simplification.simplify(w.astype('f4'), g.astype('i4'), target_count=28)
    r = np.abs(v[~green][v[~green][:, 1] < 1][:, [0, 2]]).max(); foot = np.array([[r * np.cos(a), y, r * np.sin(a)] for y in (0., w[:, 1].min() + 1) for a in np.arange(3) * 2.0944]); skin = np.array([[a, 3 + a, b, b, 3 + a, 3 + b] for a, b in ((0, 1), (1, 2), (2, 0))]).reshape(-1, 3)
    m = [trimesh.Trimesh(w, g, process=False), trimesh.Trimesh(foot, skin, process=False)]; return np.concatenate([w, foot]), np.concatenate([q.vertex_normals for q in m]), np.concatenate([g, skin + len(w)]), np.concatenate([np.tile(c[k].mean(0), (len(q), 1)) for k, q in ((green, w), (~green, foot))]), at
def trees(): return trimesh.util.concatenate([many(thin(s), [(*t, k[0], 2 * np.arctan2(r[1], r[3])) for t, k, r in zip(*s[4])]) for n, s in shapes('trees_sao_bento').items() if n.endswith('_far')])
LIONS = ((-1195.3, 199.5), (-1178.9, 216.2)); U0 = (.7145, -.6997); front = [(x + U0[0] * 2, y + U0[1] * 2) for x, y in LIONS]      # the blocks' middles; the file's zero is the middle of the front edge, 2 m further out
SPEAKER = world(88.5, 62), 15.32 + 2.86, 45.6      # Jose Estevao faces away from the palace (photo 238); ground there 15.32 + our block in things.js
WOMEN = (('prudence', -14), ('justice', -8), ('fortitude', 8), ('temperance', 14))
for out, far in (('figures', False), ('figures_far', True)):
    P = {'lion_left': piece('lion_bento_far' if far else 'lion_bento', front[0], 13.4, -44.4, most=290 if far else None), 'lion_right': piece('lion_bento_far' if far else 'lion_bento', front[1], 13.4, -44.4, True, 290 if far else None)}
    P |= {n: piece(f'bento_{n}_far', world(u, 0), 22., 45.6, most=232 if far else None) for n, u in WOMEN} | {'relief': piece('bento_relief', world(0, .35), 43., -44.4, most=420 if far else None)}
    P |= {'lamps': lamps(far)} | ({'trees': trees()} if far else {'speaker': piece('coat_speaker', *SPEAKER)})
    if far: P = {'far': trimesh.util.concatenate(list(P.values()))}      # one draw
    (D / f'{out}.glb').write_bytes(trimesh.Scene(P).export(file_type='glb', include_normals=True)); print(out, {k: len(m.faces) for k, m in P.items()}, (D / f'{out}.glb').stat().st_size // 1000, 'kB')
