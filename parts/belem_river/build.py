# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Packs the place: floor.glb + marks_far.glb (light: at most 30,000 triangles together), near.glb (ground and buildings in three stretches), things.glb (trees, each kind once with its places), data/solid.json.   ./run.sh build.py [--light]
floors.py, trees.py, paint.py first. No Blender in it."""
import sys; sys.path[:0] = ['tools']; import guard
import json, math, struct
import numpy as np
from study import HERE
import marks, floors as F
from kit import Model, beam, lathe, write, MATS
KIND = dict(asphalt='asphalt', cycle='asphalt', path='asphalt', basalt='calcada', calcada='calcada', concrete='loose', sett='sett', slab='calcada', platform='calcada', deck='calcada', steps='steps', lawn='grass', kerb='calcada', edge='calcada', bank='sett', ballast='loose', blocks='wall')
FAR = dict(asphalt=(.075, .076, .08), cycle=(.06, .062, .066), path=(.30, .27, .22), basalt=(.06, .06, .065), calcada=(.40, .385, .355), concrete=(.27, .262, .245), sett=(.17, .168, .16), slab=(.33, .32, .29), platform=(.33, .32, .30), deck=(.40, .40, .39), steps=(.40, .40, .38), lawn=(.075, .125, .03), kerb=(.42, .40, .36), edge=(.50, .47, .41), bank=(.42, .385, .32), ballast=(.15, .13, .11), blocks=(.36, .34, .30))
TINT = dict(asphalt=(.95, .95, .97), cycle=(.72, .73, .76), path=(3.2, 2.8, 2.2), basalt=(.20, .20, .21), calcada=(1, .98, .94), concrete=(.92, .90, .86), sett=(1, 1, 1), slab=(.86, .84, .8), platform=(.80, .79, .76), deck=(1, 1, 1), steps=(1, 1, 1), lawn=(.98, .80, .85), kerb=(.95, .93, .9), edge=(1, .97, .9), bank=(1, 1, 1), ballast=(1, .95, .9), blocks=(.9, .86, .78))
for k in KIND.values(): MATS['floor_' + k] = ((1, 1, 1), .85, None, None, 1)
D = np.load(HERE / 'cache/floors.npz'); T, M = D['T'].astype(float), D['M']
def lean(T_, C_, share, err, prune=False):
    """Triangles T_ (n, 3, 3) with colour C_ (n, 3, 3), thinned by lean.mjs."""
    import subprocess; v = np.c_[np.round(T_.reshape(-1, 3), 3) - T_.reshape(-1, 3)[0], C_.reshape(-1, 3)].astype('f4'); u, i = np.unique(v, axis=0, return_inverse=True); i = i.reshape(-1, 3); i = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]
    (HERE / 'cache/lean_in.bin').write_bytes(np.array([len(u), len(i)], '<u4').tobytes() + u[:, :3].astype('<f4').tobytes() + u[:, 3:].astype('<f4').tobytes() + i.astype('<u4').tobytes()); subprocess.run(['node', str(HERE / 'lean.mjs'), str(share), str(err)] + ['prune']*prune, check=True, cwd=HERE); o = np.fromfile(HERE / 'cache/lean_out.bin', '<u4').reshape(-1, 3); return u[o][..., :3].astype(float) + T_.reshape(-1, 3)[0], u[o][..., 3:].astype(float)
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(-1)/2.6
def up(t): n = F.normal(t); d = n[:, 2] < -.05*np.linalg.norm(n, axis=1); t = t.copy(); t[d] = t[d][:, ::-1]; return t
def along(x, y): return x*.9962 - y*.0868, x*.0868 + y*.9962      # the bank's own direction, for pictures that must follow it
def east(x, y): return np.clip((x + 5090)/130, 0, 1)*(y < -335)      # 1 at Junqueira's line, 0 from 170 m on
JUNQ = np.array((.74, .70, .69)) - 1      # its asphalt against ours, measured in the same picture (25 December)
def floor(fine):
    m = Model(not fine)
    if not fine:      # colour = kind: the kinds come back out of it
        ks = sorted(set(M)); mark = {k: (i % 4, i//4 % 4, i//16) for i, k in enumerate(ks)}; flip = np.concatenate([up(T[M == k]) for k in ks]); c = np.concatenate([np.tile(np.array(mark[k], float), ((M == k).sum(), 3, 1)) for k in ks]); T2, C2 = lean(flip, c, .1, .035); K = np.array(ks)[(C2[:, 0] @ (1, 4, 16)).round().astype(int)]
    r = np.array(F.OUT.exterior.coords)      # a strip 3 cm lower reaches half a metre under the neighbour, so that no slit shows water
    for a, c0 in zip(r, r[1:]):
        if math.dist(a, c0) < .05: continue
        d = (c0 - a)/np.linalg.norm(c0 - a); o = np.array((d[1], -d[0])); o = o if not F.OUT.contains(F.Point(*((a + c0)/2 + o*.2))) else -o; n = max(1, int(np.linalg.norm(c0 - a)/(2 if fine else 8)))
        for i in range(n):
            p, q = a + (c0 - a)*i/n, a + (c0 - a)*(i + 1)/n; h = [F.height(*(v - o*.12), -4.4) for v in (p, q)]
            if h[0] is None or h[1] is None or min(h[0][0], h[1][0]) < -8.6 or abs(h[0][0] - h[1][0]) > .5: continue
            z = [v[0] - .03 for v in h]; w = [(*(p - o*.1), z[0]), (*(q - o*.1), z[1]), (*(q + o*.5), z[1]), (*(p + o*.5), z[0])]; k = h[0][1]; k = k if k in KIND else 'calcada'; m.tris(k if fine else 'floor_' + KIND[k], up(np.array([[w[0], w[1], w[2]], [w[0], w[2], w[3]]])), np.array(TINT[k] if fine else FAR[k])*(1 + (k == 'asphalt')*east(*p)*JUNQ)) if k != 'bank' else None
    for k in sorted(set(M)):
        t = up(T[M == k]) if fine else T2[K == k]; q = t.reshape(-1, 3); c = np.array(TINT[k] if fine else FAR[k])*np.ones((len(t), 3, 1)); uv = None
        if k == 'asphalt': c = c*(1 + east(*q.T[:2])[:, None]*JUNQ).reshape(-1, 3, 3)
        if fine:
            c = c*(1 + .08*noise(q[:, :2], 11, 3) + .05*noise(q[:, :2], 3.1, 4)).reshape(-1, 3, 1)
            if k == 'lawn': w = np.clip(.5 + .5*noise(q[:, :2], 17, 8) + .3*noise(q[:, :2], 4.5, 9), 0, 1)[:, None]; c = c*(1 + w*(.75, .12, .25)).reshape(-1, 3, 3)      # dry patches
            if k in ('bank', 'edge'): u, v = along(q[:, 0], q[:, 1]); v = v/np.where(k == 'bank', .91, 1); uv = np.stack([u, v], -1)/MATS[k][4]
        m.tris(k if fine else 'floor_' + KIND[k], t, c, uv)
    return m
def lanes(m, fine=True):      # lane lines of both avenues, edge line of the cycle way: 6 mm above the asphalt
    from shapely.geometry import LineString, Point; from shapely import union_all; import osm
    W = [(LineString(F.line(i)), w['tags']) for i, w in osm.W.items() if w.get('tags', {}).get('highway') == 'primary' and len(F.line(i)) > 1 and LineString(F.line(i)).intersects(F.LAND)]
    def strip(p, q, w, ok, c=(.62, .62, .60)):
        d = (q - p)/np.linalg.norm(q - p); o = np.array((-d[1], d[0]))*w/2; z = [F.height(*v, -5.9) for v in (p - o, q - o, q + o, p + o)]
        if all(a and a[1] in ok for a in z): m.quad('plain', *((*v, a[0] + .007) for v, a in zip((p - o, q - o, q + o, p + o), z)), c)
    for l, tags in W:
        n = int(tags.get('lanes', 2) or 2)
        for s in np.arange(1, l.length - 3, 7.5):
            p, d, o = marks.way(l, s)
            if not fine and p[0] < -5150: continue      # light version: only what Junqueira sees
            for k in range(1, n): strip(p + o*3.2*(k - n/2), p + o*3.2*(k - n/2) + d*3, .13, ('asphalt',))
            for k in (-1, 1): strip(p + o*3.2*k*n/2, p + o*3.2*k*n/2 + d*7.5, .12, ('asphalt',))
    for l, side, first, end in ((marks.TRACKS[0], 1, 5.7, -5012), (marks.TRACKS[1], -1, 7.6 - 3.8, -4978)):      # the stored map lacks both avenues here: Junqueira's lines go on, measured from the tracks
        for s in np.arange(1, l.length - 6, 6.):
            p, d, o = marks.way(l, s); e, d2, o2 = marks.way(l, s + 6); f = side*(1 if o[1] > 0 else -1)
            if p[0] < end: continue
            for k in range(5):
                if k and int(s/6) % 2: continue
                a, b, w = p + o*f*(first + 3.3*k), e + o2*f*(first + 3.3*k), o*f*(2.9 if k else 1.); g = F.height(*(a + w), -5.9)
                if g and g[1] == 'asphalt': strip(a, a + (b - a)*(.66 if k else 1), .12, ('asphalt',))
    if not fine: return
    for i in (1393245850, 1393245854, 507133712): 
        l = LineString(F.line(i))
        for s in np.arange(1, l.length - 2, 4.): p, d, o = marks.way(l, s); strip(p, p + d*1.6, .1, ('cycle',))
    from importlib import util
    b = util.spec_from_file_location('bays', HERE.parent / 'ground/bays.py'); bays = util.module_from_spec(b); b.loader.exec_module(bays)
    for park, aisles in ((230054039, (230054013, 230054022, 230054023)), (245072170, (50003457,)), (507133713, (221387391,)), (245072169, (1203468588, 221387391))):      # worn bay lines of the car parks (parts/ground)
        for c, k in bays.bays(lambda x, y: F.height(x, y, -5.9), osm.line(park), [osm.line(i) for i in aisles])[0]: m.quad('plain', *c, k)
def pack(path, source, copies):
    """The file `source`, with one node per place (x, y, z, turn, scale, scale upright) in `copies` for each of its models."""
    f = HERE / path; b = (HERE.parent / source).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]; out = []
    for q in J['nodes']:
        for i, (x, y, z, a, s, h) in enumerate(copies.get(q['name'], [])): out.append(dict(name=f"{q['name']}_{i:03d}", mesh=q['mesh'], translation=[x, z, -y], rotation=[0, math.sin(a/2), 0, math.cos(a/2)], scale=[s, h, s]))
    J['nodes'] = out; J['scenes'][0]['nodes'] = list(range(len(out))); h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); f.write_bytes(struct.pack('<3I', 0x46546C67, 2, 20 + len(h) + len(rest)) + struct.pack('<2I', len(h), 0x4E4F534A) + h + rest)
    tri = [sum(J['accessors'][p['indices']]['count']//3 for p in J['meshes'][q['mesh']]['primitives']) for q in out]; print(f'   {path}: with all copies', sum(tri), 'triangles in', len(out), 'nodes')
def street(m, places):
    """Lamps, masts, benches, bins and cycle stands of parts/props, copied into our own painted material: no draw more. places: kind -> (x, y, z, turn[, height])."""
    b = (HERE.parent / 'props/promenade.glb').read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); S = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}
    def get(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; w = dict(SCALAR=1, VEC3=3, VEC4=4)[a['type']]; assert not v.get('byteStride'); return np.frombuffer(b, '<' + S[a['componentType']], a['count']*w, 28 + n + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, w), a.get('normalized')
    for q in J['nodes']:
        p, = J['meshes'][q['mesh']]['primitives']; i = get(p['indices'])[0].ravel(); V = get(p['attributes']['POSITION'])[0][i].reshape(-1, 3, 3); C, norm = get(p['attributes']['COLOR_0']); C = (C/np.iinfo(C.dtype).max if norm else C)[i, :3].reshape(-1, 3, 3).mean(1); V = np.stack([V[..., 0], -V[..., 2], V[..., 1]], -1)
        for x, y, z, t, *h in places[q['name']]: c, s = math.cos(t), math.sin(t); m.tris('plain', V @ np.array(((c, s, 0), (-s, c, 0), (0, 0, h[0] if h else 1))) + (x, y, z), C)
    print({k: len(v) for k, v in places.items()}, end=' | ')
TREES = json.loads((HERE / 'data/trees.json').read_text())
def far_things(m):
    R = np.random.default_rng(4)
    for x, y, z, h, r, k in TREES:
        if x > -5250: continue      # near.js shows these with leaves always (stretches -21 and -20)
        g = np.array((.07, .11, .032))*R.uniform(.75, 1.2)
        if k == 'palm': lathe(m, 'plain', [(.25, 0), (.3, 1.6)], (x, y, z), 3, (.14, .1, .06)); lathe(m, 'plain', [(r*.95, 1.7), (0, 3.)], (x, y, z), 5, g)
        else: beam(m, 'plain', (x, y, z - .1), (x, y, z + h*.4), .2, (.15, .125, .10), 3); lathe(m, 'plain', [(0, h*.24), (r*.95, h*.5), (r*.75, h*.82), (0, h)], (x, y, z), 5, g)
    S = dict(sail_a=11.7, sail_b=12.7, sail_c=10, sail_d=10.7, sail_e=8.1, motor_a=7.9, motor_b=6.6, motor_c=7.6)
    for k, x, y, z, a in marks.berths()[0]:
        L, w = S[k], S[k]*.32; d = np.array((-math.sin(a), math.cos(a))); o = np.array((d[1], -d[0])); c = np.array((x, y)); q = [c - d*L*.5 - o*w*.36, c - d*L*.5 + o*w*.36, c + d*L*.05 + o*w*.5, c + d*L*.5, c + d*L*.05 - o*w*.5]; m.prism('plain', [tuple(v) for v in q], z - .1, z + .1*L, (.62, .62, .59)); m.prism('plain', [tuple(c - d*L*.12 - o*w*.26), tuple(c - d*L*.12 + o*w*.26), tuple(c + d*L*.2 + o*w*.18), tuple(c + d*L*.2 - o*w*.18)], z + .1*L, z + .1*L + .5, (.55, .55, .53))
        if k[0] == 's': beam(m, 'plain', (*(c + d*L*.1), z + 1), (*(c + d*L*.1), z + 1.38*L), .06, (.6, .6, .6), 3)
def stretch(m):
    """Three stretches along the river so that what lies behind one is not drawn; a material with few triangles stays whole, a draw costs as much as 3,500 triangles."""
    out = {}
    for mat, l in m.p.items():
        T_, N, U, C = (np.concatenate([np.asarray(q[i]) for q in l]) for i in range(4)); x = T_[..., 0].mean(1); b = np.digitize(x, (-5700, -5455)) if len(T_) > 8000 else np.ones(len(T_), int)
        for i, n in enumerate(('west', 'middle', 'east')):
            if (b == i).any(): out.setdefault(n, Model()).p[mat] = [(T_[b == i], N[b == i], U[b == i], C[b == i])]
    return out
if __name__ == '__main__':
    marks.WALLS.clear(); marks.POSTS.clear(); [v.clear() for v in marks.PROPS.values()]; m = Model(True); [f(m, False) for f in marks.MAKERS.values()]
    far_things(m); lanes(m, False); marks.POSTS.extend([[x, y, .5 if k == 'palm' else .28, round(z - .3, 2), round(z + 1.8, 2)] for x, y, z, h, r, k in TREES]); (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=marks.WALLS, posts=marks.POSTS), separators=(',', ':'))); fl = floor(False); print('light', fl.count() + m.count(), 'triangles;', len(marks.WALLS), 'walls', len(marks.POSTS), 'posts')
    write('floor.glb', {'floor': fl}, pictures=False, prefix='belemr_'); write('marks_far.glb', {'marks': m}, pictures=False, prefix='belemr_')
    if '--light' not in sys.argv:
        W, P_ = list(marks.WALLS), list(marks.POSTS); a = Model(); at = {k: list(v) for k, v in marks.PROPS.items()}
        for n, f in marks.MAKERS.items(): c = a.count(); f(a, True); print(n, a.count() - c, end=' | ')
        street(a, at); g = floor(True); lanes(a); a.join(g); print('all', a.count()); write('near.glb', stretch(a), prefix='belemr_')
        co = {}      # the two poplars of the avenue are narrow planes
        for i, (x, y, z, h, r, k) in enumerate(TREES): co.setdefault(f'palm_{i % 2}' if k == 'palm' else f'plane_{i % 3}', []).append((x, y, z, round(i*2.4 % 6.28, 2), round(r/(2.4 if k == 'palm' else 4), 2), round(min(1.4, h/4.) if k == 'palm' else h/9, 2)))
        pack('things.glb', 'trees_lamps/river_trees.glb', co)
        (HERE / 'data/berths.json').write_text(json.dumps(marks.berth_list(), separators=(',', ':')))
