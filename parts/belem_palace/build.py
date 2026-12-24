# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Packs the place: floor.glb + marks_far.glb (light: 12,000 triangles together with the far houses' bodies), near.glb (ground and buildings), things.glb (trees), data/solid.json.   ../belem_river/run.sh ../belem_palace/build.py [--light]
floors.py, houses.py, trees.py first. No Blender in it. After parts/belem_river/build.py."""
import sys; sys.path[:0] = ['tools']; import guard
import json, math, struct, subprocess
import numpy as np
import floors as F, marks
from shape import HERE, MATS, Model, beam, lathe, write
SOUND = dict(asphalt='asphalt', calcada='calcada', kerb='calcada', seam='calcada', deck='calcada', sett='sett', dark='sett', tram='sett', steps='calcada', sand='loose', lawn='grass', water='water')      # our ground kinds -> the page's
PIC = dict(seam='kerb', sand='floor_gravel', dark='sett_dark', tram='sett', steps='calcada')      # -> material, where the name differs
FAR = dict(asphalt=(.075, .076, .08), calcada=(.40, .385, .355), kerb=(.42, .40, .36), deck=(.36, .35, .33), sett=(.17, .168, .16), dark=(.10, .10, .105), tram=(.15, .148, .14), steps=(.40, .40, .38), sand=(.34, .24, .18), lawn=(.075, .125, .03), water=(.03, .042, .028))
TINT = dict(asphalt=(.95, .95, .97), calcada=(1, .98, .94), kerb=(.95, .93, .9), dark=(.95, .93, .92), tram=(.8, .8, .8), lawn=(.98, .80, .85))
D = np.load(HERE / 'cache/floors.npz'); T, M = D['T'].astype(float), D['M']; TREES = json.loads((HERE / 'data/plants.json').read_text())
def lean(T_, C_, share, err, prune=False):
    """Triangles T_ (n, 3, 3) with colour C_ (n, 3, 3), thinned by lean.mjs."""
    v = np.c_[np.round(T_.reshape(-1, 3) - T_.reshape(-1, 3)[0], 3), C_.reshape(-1, 3)].astype('f4'); u, i = np.unique(v, axis=0, return_inverse=True); i = i.reshape(-1, 3); i = i[(i[:, 0] != i[:, 1]) & (i[:, 1] != i[:, 2]) & (i[:, 0] != i[:, 2])]
    (HERE / 'cache/lean_in.bin').write_bytes(np.array([len(u), len(i)], '<u4').tobytes() + u[:, :3].astype('<f4').tobytes() + u[:, 3:].astype('<f4').tobytes() + i.astype('<u4').tobytes()); subprocess.run(['node', str(HERE / 'lean.mjs'), str(share), str(err)] + ['prune']*prune, check=True, cwd=HERE); o = np.fromfile(HERE / 'cache/lean_out.bin', '<u4').reshape(-1, 3); return u[o][..., :3].astype(float) + T_.reshape(-1, 3)[0], u[o][..., 3:].astype(float)
def noise(p, s, seed): r = np.random.default_rng(seed); k = r.normal(size=(7, 2)); k *= (2*np.pi/s*r.uniform(.6, 1.8, 7)/np.linalg.norm(k, axis=1))[:, None]; return np.sin(p @ k.T + r.uniform(0, 6.28, 7)).sum(-1)/2.6
def up(t): n = F.normal(t); d = n[:, 2] < -.05*np.linalg.norm(n, axis=1); t = t.copy(); t[d] = t[d][:, ::-1]; return t
def floor(fine):
    m = Model(not fine); W = (M == 'water') & F.shapely.contains_xy(F.PARK, *T.mean(1)[:, :2].T); W |= (M == 'seam') & (not fine); t0, k0 = T[~W], M[~W]      # the water of the square's four ponds comes from marks.py
    if not fine:      # colour = kind: the kinds come back out of it
        ks = sorted(set(k0)); mark = {k: (i % 4, i//4 % 4, i//16) for i, k in enumerate(ks)}; t0, c = lean(np.concatenate([up(t0[k0 == k]) for k in ks]), np.concatenate([np.tile(np.array(mark[k], float), ((k0 == k).sum(), 3, 1)) for k in ks]), .1, .06, True); k0 = np.array(ks)[(c[:, 0] @ (1, 4, 16)).round().astype(int)]
    name = lambda k: PIC.get(k, k) if fine else 'floor_' + SOUND[k]; col = lambda k: np.array(TINT.get(k, (1, 1, 1)) if fine else FAR[k])
    r = np.array(F.OUT.exterior.coords)      # a strip 3 cm lower reaches half a metre under the neighbour, so that no slit shows
    for a, c0 in zip(r, r[1:]):
        L = math.dist(a, c0)
        if L < .05: continue
        d = (c0 - a)/L; o = np.array((d[1], -d[0])); o = o if not F.OUT.contains(F.Point(*((a + c0)/2 + o*.2))) else -o; n = max(1, int(L/(2 if fine else 8)))
        for i in range(n):
            p, q = a + (c0 - a)*i/n, a + (c0 - a)*(i + 1)/n; h = [F.height(*(v - o*.12)) for v in (p, q)]
            if h[0] is None or h[1] is None or abs(h[0][0] - h[1][0]) > .5 or h[0][1] in ('water', 'deck'): continue
            z = [v[0] - .03 for v in h]; k = h[0][1]; w = [(*(p - o*.1), z[0]), (*(q - o*.1), z[1]), (*(q + o*.5), z[1]), (*(p + o*.5), z[0])]; m.tris(name(k), up(np.array([[w[0], w[1], w[2]], [w[0], w[2], w[3]]])), col(k))
    if not fine:      # thinning opens hair-thin slits between the pieces, and in a slit the visitor finds no floor: a narrow strip under each
        P = F.shapely.polygons(up(t0)[:, :, :2]); u = F.shapely.union_all(P[F.shapely.area(P) > 1e-7], grid_size=.0005); n0 = m.count()
        for g in F.shapely.get_parts(F.OUT.buffer(-.05).difference(u)):
            if not 1e-6 < g.area < 15: continue      # the ponds stay open
            for t in F.tri(g.buffer(.03, join_style='mitre').simplify(.01)):
                h = [F.height(*v) for v in t]
                if all(h): m.tris(name(h[0][1]), up(np.array([[(*v, q[0] - .01) for v, q in zip(t, h)]])), col(h[0][1]))
        print('strips under slits:', m.count() - n0, 'triangles')
    for k in sorted(set(k0)):
        t = up(t0[k0 == k]); q = t.reshape(-1, 3); c = col(k)*np.ones((len(t), 3, 1))
        if fine:
            c = c*(1 + .08*noise(q[:, :2], 11, 3) + .05*noise(q[:, :2], 3.1, 4)).reshape(-1, 3, 1)
            if k == 'lawn': w = np.clip(.5 + .5*noise(q[:, :2], 17, 8) + .3*noise(q[:, :2], 4.5, 9), 0, 1)[:, None]; c = c*(1 + w*(.45, .08, .15)).reshape(-1, 3, 3)      # dry patches
        m.tris(name(k), t, c)
    return m
def crown(m, x, y, z, r, h, seed, n, g):
    """Lumpy blob: r wide, h high, its middle at z."""
    R = np.random.default_rng(seed); u, v = np.meshgrid(np.arange(n + 1)*math.tau/n, np.linspace(-math.pi/2, math.pi/2, n//2 + 1)); f = 1 + R.uniform(-.17, .17, u.shape); f[:, -1] = f[:, 0]; f[0] = f[0, 0]; f[-1] = f[-1, 0]; k = np.stack([x + r*f*np.cos(v)*np.cos(u), y + r*f*np.cos(v)*np.sin(u), z + h/2*f*np.sin(v)], -1); a, b, c, d = k[:-1, :-1], k[:-1, 1:], k[1:, 1:], k[1:, :-1]; q = np.concatenate([np.stack([a, b, c], 2).reshape(-1, 3, 3), np.stack([a, c, d], 2).reshape(-1, 3, 3)]); s = .55 + .6*np.clip((q[..., 2:] - z + h/2)/h, 0, 1); m.tris('crown', q, np.array(g)*s)
def plants(m, fine):
    """Pointed trees in plain code (stand-ins); far: every tree."""
    for i, (x, y, z, h, r, k) in enumerate(TREES):
        R = np.random.default_rng(i); g = np.array((.40, .62, .30))*R.uniform(.8, 1.15) if fine else np.array((.42, .60, .27))*R.uniform(.75, 1.2); bark = (.15, .105, .08)
        if k == 'pine' and not fine: r = max(r, h*.3); beam(m, 'plain', (x, y, z - .3), (x, y, z + h*.52), .022*h, bark, 3); crown(m, x, y, z + h*.86, r, h*.24, i, 6, g)
        elif k == 'tip':
            beam(m, 'plain', (x, y, z - .3), (x, y, z + h*.9), .02*h, bark, 5 if fine else 3)
            for j in range(9 if fine else 1): lathe(m, 'crown', [(r*(1 - j/9.5), z*0 + h*(.15 + j*.09)), (0, h*(.32 + j*.075) if fine else h)], (x, y, z), 9 if fine else 4, g*.8)
        elif not fine: beam(m, 'plain', (x, y, z - .1), (x, y, z + h*.4), .15, bark, 3); lathe(m, 'crown', [(0, h*.24), (r, h*.55), (0, h)], (x, y, z), 5, g)
def pack(path, source, copies):
    """The file `source`, with one node per place (x, y, z, turn, scale, scale upright) in `copies` for each of its models."""
    f = HERE / path; b = (HERE.parent / source).read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]; out = []
    for q in J['nodes']:
        for i, (x, y, z, a, s, h) in enumerate(copies.get(q['name'], [])): out.append(dict(name=f"{q['name']}_{i:03d}", mesh=q['mesh'], translation=[x, z, -y], rotation=[0, math.sin(a/2), 0, math.cos(a/2)], scale=[s, h, s]))
    J['nodes'] = out; J['scenes'][0]['nodes'] = list(range(len(out))); h = json.dumps(J, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); f.write_bytes(struct.pack('<3I', 0x46546C67, 2, 20 + len(h) + len(rest)) + struct.pack('<2I', len(h), 0x4E4F534A) + h + rest)
    print(f'   {path}: with all copies', sum(sum(J['accessors'][p['indices']]['count']//3 for p in J['meshes'][q['mesh']]['primitives']) for q in out), 'triangles in', len(out), 'nodes')
if __name__ == '__main__':
    marks.WALLS.clear(); marks.POSTS.clear(); m = Model(True); [f(m, False) for f in marks.MAKERS.values()]; plants(m, False); before = m.count()
    marks.POSTS.extend([[x, y, .35, round(z - .3, 2), round(z + 1.8, 2)] for x, y, z, h, r, k in TREES] + [[x, y, r, round(z - .3, 2), round(z + 3, 2)] for x, y, z, r in json.loads((HERE.parent / 'props/tram_belem_palace_posts.json').read_text())]); (HERE / 'data/solid.json').write_text(json.dumps(dict(walls=marks.WALLS, posts=marks.POSTS), separators=(',', ':')))
    q = m.p.pop('plain'); t, c = lean(np.concatenate([a[0] for a in q]), np.concatenate([np.broadcast_to(a[3], a[0].shape) for a in q]), .32, .35, True); m.tris('plain', t, c); fl = floor(False); print('light', fl.count() + m.count(), 'triangles: floor', fl.count(), 'marks', before, '->', m.count(), ';', len(marks.WALLS), 'walls', len(marks.POSTS), 'posts')
    write('floor.glb', {'floor': fl}, pictures=False, prefix='belemp_'); write('marks_far.glb', {'marks': m}, pictures=False, prefix='belemp_')
    if '--light' not in sys.argv:
        W, P_ = list(marks.WALLS), list(marks.POSTS); a = Model()
        for n, f in [*marks.MAKERS.items(), ('plants', plants)]: c = a.count(); f(a, True); print(n, a.count() - c, end=' | ')
        (HERE / 'data/spots.json').write_text('{' + ',\n'.join(f'"{k}": {json.dumps(v)}' for k, v in {**marks.SPOTS, 'about': 'x y z, then: ovals and palace_windows width height, direction they face in degrees (0 east, 90 north), middle on the wall face; ovals: white rings filled with wall plaster, size of the filled circle, no hole; palace_windows: pane 0.04 deep; benches: direction of the seat line'}.items()) + '}\n'); a.join(floor(True)); print('all', a.count())
        for new, olds in dict(darkbox=('iron', 'steel', 'bronze'), plain=('statue', 'white', 'museum'), crown=('hedge',), concrete=('pinkbox', 'deck')).items():      # one draw each instead of thirteen: they differ by colour alone, which goes into the corners
            for old in olds: a.p.setdefault(new, []).extend((T_, n_, uv, c*np.divide(MATS[old][0], MATS[new][0])) for T_, n_, uv, c in a.p.pop(old, []))
        write('near.glb', {'near': a}, prefix='belemp_'); marks.WALLS[:], marks.POSTS[:] = W, P_
        co = {}
        for i, (x, y, z, h, r, k) in enumerate(TREES):
            if k in ('plane', 'palm'): co.setdefault(f'palm_{i % 2}' if k == 'palm' else f'plane_{i % 3}', []).append((x, y, z, round(i*2.4 % 6.28, 2), round(r/(2.4 if k == 'palm' else 4), 2), round(min(1.4, h/4.) if k == 'palm' else h/9, 2)))
        pack('things.glb', 'trees_lamps/river_trees.glb', co); o = [(*q, q[4]) for q in marks.SPOTS['oranges']]; pack('oranges.glb', 'trees_lamps/duque_things.glb', dict(citrus=o))      # along the upper garden wall; its wood with fruits has 1,914 triangles a tree and nobody gets nearer than the street: plain stems in marks.py
        pack('pines.glb', 'trees_lamps/trees_belem_palace.glb', dict(pine=[(x, y, z, round(i*2.4 % 6.28, 2), round(max(r, h*.3)/4.5, 2), round(h/10, 2)) for i, (x, y, z, h, r, k) in enumerate(TREES) if k == 'pine']))      # the delivered file scales by height alone and has 26 places; only its model is used
