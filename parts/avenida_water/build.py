# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds the two grottoes of the Avenida ponds: west.glb, east.glb and their _far.glb, in project metres. No Blender and no queue: numpy, openvdb and OpenImageIO of Blender's python, 1 to 2 minutes.
PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
$PY parts/avenida_water/build.py            gods, rocks, plants, water -> the four files, with checks, in cache/next/; `live` writes them into this folder, which avenida packs: only after a word to avenida
$PY parts/avenida_water/build.py look out.png west 0,2 40,4 ...      grey-free quick picture of the saved file from az,el (degrees; 0 = from the water), without textures
Materials: grotto_stone (tiling picture x colour per point), grotto_leaf (cut-out, both sides), water_jets (as in the Rossio fountain: extra `flow`, the picture runs along v by seconds)."""
import json, math, pathlib, struct, sys, types
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path[:0] = [str(HERE), str(HERE.parent / 'statues')]; sys.modules.setdefault('bpy', types.ModuleType('bpy')); sys.path.append(str(HERE.parent / 'fountain'))
from arch_river import rows
import gods, grotto, green, arch_out as o, OpenImageIO as oi
from arch import card, BODY, CLUMP, FINE, ROPE
from geo import fbm
TEX = HERE / 'tex'; G0 = {'west': np.array([-.02, -.42, 3.02]), 'east': np.array([-.10, -.30, 3.04])}      # where the god's own middle sits in the grotto's space
ROCK, TILE = 5200, .5                                                                                # triangles of a rock; metres one tile of the stone picture covers
lin = lambda c: np.where(np.asarray(c, float) <= .04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + .055) / 1.055) ** 2.4)

def webp(name, a, q=72):
    b = np.ascontiguousarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)); s = oi.ImageSpec(b.shape[1], b.shape[0], b.shape[2], 'uint8'); s.attribute('Compression', f'webp:{q}'); p = TEX / f'{name}.webp'; w = oi.ImageOutput.create(str(p)); assert w.open(str(p), s), oi.geterror(); w.write_image(b); w.close(); return p
def pictures(n=1024):
    """Weathered stone, tiling: pores, small chips, dark specks and pale lichen; its mean is 1 after the factor, so the colour comes from the points. And its relief."""
    TEX.mkdir(exist_ok=True); big, mid, fine, pore = fbm(n, n, 2.2, 1, lo=3), fbm(n, n, 1.6, 2, lo=12), fbm(n, n, .9, 3, lo=50), fbm(n, n, 1.1, 4, lo=70); hole = np.clip((pore - 1.35) / .8, 0, 1); lich = np.clip((fbm(n, n, 1.7, 5, lo=9) - 1.5) / .5, 0, 1) * np.clip(.6 + .4 * fine, 0, 1)
    h = .9 * big + .55 * mid + .16 * fine - 1.1 * hole; g = .56 * (1 + .13 * big + .17 * mid + .13 * fine) * (1 - .55 * hole); c = g[..., None] * (1 + .025 * big[..., None] * (1, 0, -1.4)); c = c + (np.array([.74, .73, .66]) - c) * (.55 * lich)[..., None]; k = c.mean((0, 1)); webp('stone', (c[::2, ::2] + c[1::2, ::2] + c[::2, 1::2] + c[1::2, 1::2]) / 4)
    p = np.clip(c * (.80 / k), 0, 1)[::2, ::2]; p = p.mean((0, 1)) + .36 * (p - p.mean((0, 1))); webp('pale', p); global PALE; PALE = lin(p.mean((0, 1)))      # the ponds' limestone: points hold at most 1, the dark picture would need more
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) * .5; m = np.dstack([-gx * 1.5, -gy * 1.5, np.ones_like(h)]); m /= np.linalg.norm(m, axis=2, keepdims=True); webp('stone_n', m[::2, ::2] * .5 + .5, 80)
    a = green.picture(); webp('leaf', np.dstack([np.clip(a[..., :3], 0, 1) ** (1 / 2.2), a[..., 3:]]), 80)
    d = oi.ImageBuf(str(HERE.parent / 'fountain/tex/water_drops.webp')).get_pixels(oi.FLOAT); d = d.reshape(d.shape[0] // 2, 2, d.shape[1] // 2, 2, -1).mean((1, 3)); webp('water', d, 78); return lin(k)

def ripples(n=512):
    """Fine calm ripples, tiling, 2.6 m wide: many small waves, most of them across the wind (405)."""
    f = np.fft.fftfreq(n, 1 / n); X, Y = np.meshgrid(f, f); k = np.hypot(X, Y); a = np.arctan2(Y, X); r = np.random.default_rng(4); s = np.where((k > 7) & (k < 110), k ** -1.4 * np.exp(-(k / 45) ** 2) * (.25 + np.cos(a - .5) ** 2), 0); h = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * s).real; gx, gy = (np.roll(h, -1, i) - np.roll(h, 1, i) for i in (1, 0)); g = .30 / np.std(gx); N = np.dstack([-gx * g, -gy * g, np.ones((n, n))]); N /= np.linalg.norm(N, axis=2)[..., None]; webp('pond_n', N * .5 + .5, 80)
def carved(f, name):
    """The rock gives way in front of the god: his shape swept forwards and to both sides, so that his legs hang free and nothing of the heap covers him."""
    s = gods.MAKE[name](.05).body; S = gods.K * gods.UNIT; X, Y, Z = (f.lo[i] + np.arange(f.d.shape[i]) * f.h for i in range(3)); lo, hi = G0[name] + (-1.35, -2.3, -.80), G0[name] + (1.45, .4, .5); I, J, L = (np.nonzero((a >= l) & (a <= h))[0] for a, l, h in zip((X, Y, Z), lo, hi)); P = np.stack(np.meshgrid(X[I], Y[J], Z[L], indexing='ij'), -1).reshape(-1, 3) - G0[name]; best = np.full(len(P), 9.); top = s.lo + (np.array(s.d.shape) - 1) * s.h
    for dx, dy in ((0, -1), (-.55, -.85), (.55, -.85)):
        for t in np.linspace(.03, 1.5, 22): q = (P - np.array([dx, dy, 0]) * t) / S; k = np.all((q > s.lo) & (q < top), 1) & (best > 0); best[k] = np.minimum(best[k], s.at(q[k]) * S - .03 - .05 * t)
    a = f.d[np.ix_(I, J, L)]; f.d[np.ix_(I, J, L)] = np.maximum(a, -best.reshape(a.shape).astype('f4'))
    if name == 'west':      # the way of the water: a groove that steps down over three ledges (405) and has no hollow where it could stand
        X, Y, Z = np.meshgrid(X, Y, Z, indexing='ij'); x0, y0, z0 = grotto.LIP; wave = .035 * np.sin(9 * X + 4 * Z) + .03 * np.sin(13 * Y + 7 * X); line = np.interp(-Y + wave, [.3, 1.0, 1.10, 1.36, 1.46, 1.74, 1.84, 2.10, 2.2], [z0 - .08, 2.92, 2.32, 2.12, 1.45, 1.24, .58, .42, -.4]) + .35 * (X - x0) ** 2 / .05 * .2
        rough = sum(k * np.sin(m * (X * c + Y * s) + 5 * Z * c + q) for k, m, c, s, q in ((.022, 17, .8, .6, 0), (.016, 29, -.5, .85, 2), (.010, 47, .3, -.95, 4))); line = line + rough; f.d = np.minimum(f.d, np.maximum(np.maximum(np.abs(X - x0 + wave) - .30 - .09 * np.sin(5.3 * Z + 1) - .06 * np.sin(11 * Z + 8 * Y) + 2 * rough, (Z - line) * .6), Y - .3).astype('f4'))      # solid stone under it
        cut = np.maximum(np.maximum(np.abs(X - x0 + wave) - .21, (line - Z) * .6), Y - y0 - .12); f.d = np.maximum(f.d, -cut.astype('f4'))
    return f

def boxed(v, f, n, c):
    """Each triangle takes the picture from the side it faces most; points are doubled only where that changes."""
    side = np.abs(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])).argmax(1); key = f * 3 + side[:, None]; k, g = np.unique(key, return_inverse=True); i, s = k // 3, k % 3; p = v[i] / TILE; uv = np.where((s == 0)[:, None], p[:, [1, 2]], np.where((s == 1)[:, None], p[:, [0, 2]], p[:, [0, 1]])); return dict(v=v[i], n=n[i], c=c[i], uv=uv * (1, -1), f=g.reshape(-1, 3))
def creased(w, g, c, turn=42):
    """Broken stone: faces that meet at more than `turn` degrees keep a hard edge, and no point takes the light of the stone behind it."""
    e = w[g]; F = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); U = F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-12); at = g.reshape(-1); face = np.repeat(np.arange(len(g)), 3); o_ = np.argsort(at, kind='stable'); lo = np.searchsorted(at[o_], np.arange(len(w) + 1)); N = np.zeros((len(at), 3))
    for a, b in zip(lo, lo[1:]): k = o_[a:b]; u = U[face[k]]; N[k] = (u @ u.T > math.cos(math.radians(turn))) @ F[face[k]]
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; _, first, back = np.unique(np.column_stack([at, (N * 500).round()]), axis=0, return_index=True, return_inverse=True); return w[at[first]], back.reshape(-1, 3), N[first], c[at[first]]
def cards(L):
    """Lists of quads with a uv per corner -> one mesh of triangles."""
    v = np.vstack([q['v'][q['f']].reshape(-1, 3) for q in L]); uv = np.vstack([q['uv'].reshape(-1, 2) for q in L]) * (1, -1) + (0, 1); c = np.vstack([q['col'][q['f']].reshape(-1, 4) for q in L]); i = np.arange(len(v)).reshape(-1, 4); f = np.vstack([i[:, :3], i[:, [0, 2, 3]]]); a = v[i]; n = np.cross(a[:, 1] - a[:, 0], a[:, 3] - a[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; n = np.repeat(n, 4, 0)
    key = np.hstack([v, uv, c]).round(5); _, first, g = np.unique(key, axis=0, return_index=True, return_inverse=True); g = g.reshape(-1); N = np.stack([np.bincount(g, n[:, k]) for k in range(3)], 1); return dict(v=v[first], n=N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9), c=c[first], uv=uv[first], f=g[f])
def join(L): k = np.cumsum([0] + [len(m['v']) for m in L]); return {a: np.vstack([m[a] + (i if a == 'f' else 0) for m, i in zip(L, k)]) for a in ('v', 'n', 'c', 'uv', 'f')}

def grot(name, factor):
    """Near and far meshes per material, in the grotto's own space."""
    grotto.LIP = G0[name] + np.array([.92, -.74, .42]) * gods.UNIT; f = carved(grotto.rocks(name), name); v, q = f.mesh(); q = o.tris(q); v, q = o.main_pieces(v, q, .003); rng = np.random.default_rng(1); S = gods.UNIT; got = {'': [], '_far': []}; bodies = {e: o.read(f'god_{name}{e}') for e in ('', '_far')}; bodies = {e: (b[0] * S + G0[name], *b[1:]) for e, b in bodies.items()}
    n = o.normals(v, q); b = bodies['']; s = o.shade(np.vstack([v, b[0]]), np.vstack([q, b[1] + len(v)]), np.vstack([n, b[3]]))      # the rock is dark under him, he is dark where he sits
    path = grotto.runs(f, rng, 60) if name == 'west' else []; assert len(path) > 50 or name == 'east', 'the water stays in the rock'
    col = gods.stone(v / S, n, s[:len(v)]); wet = np.zeros(len(v))
    for p, _, _ in path[::3]: d = np.min([((v[:, :2] - a[:2]) ** 2).sum(1) + .5 * (v[:, 2] - a[2]) ** 2 for a in p[::4]], 0); wet = np.maximum(wet, np.exp(-d / .09))
    foot = np.clip(1 - v[:, 2] / .5, 0, 1); col = col * (.46 if name == 'west' else .62)      # 405: the heap is nearly black beside the pale god
    col = col * (1 - .62 * wet - .30 * foot * (1 - wet))[:, None] + np.array([10, 16, 5]) * wet[:, None] * .6
    keep = v[:, 2] > -.12
    for e, count in (('', ROCK), ('_far', 190)):
        w, g, i = o.reduce(v, q, count); under = (w[g][:, :, 2] < -.10).all(1); g = g[~under]; soft = o.spread(col, q, 2 if not e else 12) if False else col; w, g, c, m = o.used(w, g, soft[i], n[i]); B = bodies[e]; far = np.stack([o.spread(c[:, k], g, 1) for k in range(3)], 1) if e else c
        hard = creased(w, g, far) if not e else (w, g, m, far); dark = np.interp(s[len(v):], [0, 1], [1, .8])[:, None] if not e else 1
        got[e] += [boxed(*hard[:3], np.column_stack([lin(hard[3] / 255) / factor, np.ones(len(hard[0]))])), boxed(B[0], B[1], B[3], np.column_stack([lin(B[2] * dark / 255) / factor, np.ones(len(B[0]))]))]
    P = green.plants(name, f, v, rng, ferns=95, patches=185); leaf = cards(P); r, green_ = got['_far'][0], np.array([.045, .085, .018]) / factor      # far away: rounded heaps, and the plants as soft green on them
    i = r['f'].reshape(-1); r = dict(v=r['v'][i], uv=r['uv'][i], c=r['c'][i], f=np.arange(len(i)).reshape(-1, 3)); face = np.repeat(np.cross(r['v'][1::3] - r['v'][::3], r['v'][2::3] - r['v'][::3]), 3, 0); mid, spot = np.unique(r['v'].round(4), axis=0, return_inverse=True); spot = spot.reshape(-1); r['n'] = rows(rows(np.stack([np.bincount(spot, face[:, a]) for a in range(3)], 1)[spot]) + .45 * rows(face)); pv = np.array([x['v'].mean(0) for x in P]); k = np.clip((np.linalg.norm(mid[:, None] - pv[None], axis=2) < .42).sum(1) / (5 if name == 'west' else 7), 0, .85)[spot][:, None]; r['c'] = np.column_stack([r['c'][:, :3] * (1 - k) + green_ * k * np.random.default_rng(3).uniform(.15, .8, len(mid))[spot][:, None], r['c'][:, 3]]); r['c'][:, :3] *= np.random.default_rng(5).uniform(.35, 1.3, len(mid))[spot][:, None]; got['_far'][0] = r
    near = dict(grotto_stone=join(got['']), grotto_leaf=leaf); away = dict(grotto_stone=join(got['_far']))
    if path:      # falling water: the drops' own ways over the stones, as crossed cards that carry their time
        L = []; dense = lambda p, t, m: (np.stack([np.interp(np.linspace(0, t[-1], m), t, p[:, k]) for k in range(3)], 1), np.linspace(0, t[-1], m))
        for j, (p, t, on) in enumerate(path[:30]):      # solid only at the jar's mouth, then a torn white strand a hand wide that frays on every ledge (405)
            kind, half, m = ((BODY, .045, 12), (CLUMP, .055, 12), (ROPE, .040, 12), (CLUMP, .075, 12), (FINE, .09, 9))[0 if j < 3 else 4 if j % 6 == 0 else 1 + j % 3]; p, t = dense(p, t, m); x = t / t[-1]; ledge = np.exp(-((p[:, 2:3] - (2.2, 1.3, .48)) / .16) ** 2).max(1)
            a = np.clip(x / .06, 0, 1) * (1 - np.clip((x - .93) / .07, 0, 1)) * ((1 - np.clip((x - .10) / .22, 0, 1)) * .8 if j < 3 else np.clip((x - .03) / .12, 0, 1) * (.72 + .28 * ledge) * np.interp(x, np.linspace(0, 1, 7), rng.uniform(.25, 1, 7))); p = p + np.array([1., 0, 0]) * (rng.normal(0, .045) * (x + 1.2 * ledge))[:, None]; L += card(p, t, kind, a, rng, half * (1 + .3 * x + .5 * ledge), 2 if j < 10 else 1)
        near['water_jets'] = cards(L); ends = np.array([p[-1] for p, _, _ in path]); print(name, 'water lands at', ends[:, :2].mean(0).round(2), 'spread', ends[:, :2].std(0).round(2), 'mouth', grotto.LIP.round(2))
    a = grotto.TURN; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    for M in (near, away):
        for m in M.values(): m['v'] = m['v'] @ R.T; m['n'] = m['n'] @ R.T
    return near, away

LOOK = dict(grotto_stone=dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.88, baseColorTexture=dict(index=0)), normalTexture=dict(index=1, scale=.9)), grotto_leaf=dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.62, baseColorTexture=dict(index=0)), alphaMode='MASK', alphaCutoff=.45, doubleSided=True),
            water_jets=dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.25, baseColorTexture=dict(index=0)), alphaMode='BLEND', doubleSided=True, emissiveFactor=[.10, .11, .11], extras=dict(flow=[0., 1.])))
PICS = dict(grotto_stone=('stone', 'stone_n'), grotto_leaf=('leaf',), water_jets=('water',), pond_stone=('pale', 'stone_n'), pond_water=(None, 'pond_n'))
LOOK['grotto_stone']['normalTexture']['scale'] = 1.4; LOOK['grotto_stone']['pbrMetallicRoughness']['roughnessFactor'] = 1.; LOOK.update(pond_stone=json.loads(json.dumps(LOOK['grotto_stone'])), pond_water=dict(pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.06), normalTexture=dict(index=1, scale=.35), extras=dict(flow=[.010, .006]))); LOOK['grotto_stone']['extensions'] = dict(KHR_materials_specular=dict(specularFactor=.25))      # the mirror of leaves and trunks: water.js
def glb(path, meshes, at, pics=True):
    """Smallest glTF writer: one node at the place, one mesh of one primitive per material; z up -> y up."""
    blob, views, acc, prims, mats, imgs, tex = b'', [], [], [], [], [], []; up = lambda a: np.column_stack([a[:, 0], a[:, 2], -a[:, 1]])
    def put(b, **k): nonlocal blob; blob += b'\0' * (-len(blob) % 4); views.append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b), **k)); blob += b; return len(views) - 1
    def add(a, kind, comp, target=34962, **k): acc.append(dict(bufferView=put(a.tobytes(), target=target), componentType=comp, count=len(a) if kind != 'SCALAR' else a.size, type=kind, **k)); return len(acc) - 1
    for name, m in meshes.items():
        p = up(m['v']).astype('<f4'); c = np.clip(m['c'], 0, 1); mat = json.loads(json.dumps(LOOK[name])); at_ = dict(POSITION=add(p, 'VEC3', 5126, min=p.min(0).tolist(), max=p.max(0).tolist()), NORMAL=add(up(m['n']).astype('<f4'), 'VEC3', 5126), COLOR_0=add((c * 65535 + .5).astype('<u2'), 'VEC4', 5123, normalized=True))
        if pics:
            at_['TEXCOORD_0'] = add(m['uv'].astype('<f4'), 'VEC2', 5126); use = []
            for pic in filter(None, PICS[name]): imgs.append(dict(name=f'grotto_{pic}', mimeType='image/webp', bufferView=put((TEX / f'{pic}.webp').read_bytes()))); tex.append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(imgs) - 1)))); use.append(len(tex) - 1)
            'baseColorTexture' in mat['pbrMetallicRoughness'] and mat['pbrMetallicRoughness'].update(baseColorTexture=dict(index=use[0])); 'normalTexture' in mat and mat['normalTexture'].update(index=use[-1])
        else: mat['pbrMetallicRoughness'].pop('baseColorTexture', 0); mat.pop('normalTexture', 0); 'stone' in name and mat['pbrMetallicRoughness'].update(baseColorFactor=[*FACTOR.tolist(), 1])
        mats.append(dict(name=name, **mat)); f = m['f']; prims.append(dict(attributes=at_, indices=add(f.astype('<u2' if len(p) < 65536 else '<u4').reshape(-1), 'SCALAR', 5123 if len(p) < 65536 else 5125, 34963), material=len(mats) - 1))
    g = dict(asset=dict(version='2.0', generator='parts/avenida_water/build.py'), scene=0, scenes=[dict(nodes=list(range(len(prims))))], nodes=[dict(name=f'{path.stem}_{mats[i]["name"]}', mesh=i, translation=up(np.array([at]))[0].tolist()) for i in range(len(prims))], meshes=[dict(name=mats[i]['name'], primitives=[p]) for i, p in enumerate(prims)], materials=mats, accessors=acc, bufferViews=views)
    used = [e for e in ('KHR_materials_specular',) if any(e in x.get('extensions', {}) for x in mats)]; used and g.update(extensionsUsed=used)
    if pics: g.update(textures=tex, images=imgs, samplers=[dict(magFilter=9729, minFilter=9987)], extensionsUsed=['EXT_texture_webp', *used], extensionsRequired=['EXT_texture_webp'])
    blob += b'\0' * (-len(blob) % 4); g['buffers'] = [dict(byteLength=len(blob))]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(blob)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(blob), b'BIN\0') + blob)

if __name__ == "__main__":
    OUT = HERE if 'live' in sys.argv else HERE / 'cache/next'; OUT.mkdir(exist_ok=True)
    if 'ponds' in sys.argv:      # after ponds.py
        OUT = HERE if 'live' in sys.argv else HERE / 'cache/ponds'; OUT.mkdir(exist_ok=True); pictures(); FACTOR = PALE; ripples(); z = np.load(HERE / 'cache/ponds.npz'); at = np.array([-215., 550., 9.])
        for e in ('', '_far'): M = {n: {a: (z[f'{n}{e}.{a}'] - (at if a == 'v' else 0)) / (np.r_[PALE, 1] if (n, a) == ('pond_stone', 'c') else 1) for a in ('v', 'n', 'c', 'uv', 'f')} for n in ('pond_stone', 'pond_water')}; glb(OUT / f'ponds{e}.glb', M, at, not e); print(e or 'near', {n: len(m['f']) for n, m in M.items()}, f"{(OUT / f'ponds{e}.glb').stat().st_size / 1e6:.2f} MB")
    elif 'look' not in sys.argv:
        FACTOR = pictures(); total = {'': 0, '_far': 0}; size = 0
        for name in ('west', 'east'):
            for e, M in zip(('', '_far'), grot(name, FACTOR)):
                p = OUT / f'{name}{e}.glb'; glb(p, M, grotto.AT[name], not e); k = {a: len(m['f']) for a, m in M.items()}; total[e] += sum(k.values()); size += p.stat().st_size; r = max(np.hypot(*m['v'][:, :2].T).max() for m in M.values()); print(p.name, k, f'{p.stat().st_size / 1e6:.2f} MB, reach {r:.2f} m', flush=True); assert all(np.isfinite(m[a]).all() for m in M.values() for a in 'vnc') and r < 3.7; np.savez_compressed(HERE / f'cache/{OUT.name}_{name}{e}.npz', **{f'{a}.{b}': x for a, m in M.items() for b, x in m.items()}, factor=FACTOR)
        print('triangles', total, f'{size / 1e6:.2f} MB'); assert total[''] <= 36700 and total['_far'] <= 1100 and size < 3.5e6, 'over the budget agreed with avenida'
    else:
        import women as w; out, name, *V = [a for a in sys.argv[2:] if a != 'live']; z = np.load(HERE / f'cache/{OUT.name}_{name}.npz'); a = grotto.TURN; R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]); parts = [k[:-2] for k in z.files if k.endswith('.v')]; ims = []
        for s in V:
            az, el, *r = map(float, s.split(',')); dist, tall, h = (r + [9, 5.6, 2.2][len(r):]); az, el = math.radians(az), math.radians(el); at = np.array([0, 0, h]); d = np.array([math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)]); vs, fs, cs, ns, k = [], [], [], [], 0
            for m in parts:
                if 'water' in m: continue
                v, f, n, c = z[m + '.v'] @ R, z[m + '.f'], z[m + '.n'] @ R, z[m + '.c'][:, :3]; c = c * z['factor'] if 'stone' in m else c * (.07, .15, .025); vs.append(v); cs.append(np.clip(c, 0, 1) ** (1 / 2.2) * 255); ns.append(n); fs.append(f + k); k += len(v)
            ims.append(o.picture(None, np.vstack(vs), np.vstack(fs), at + d * dist, at, tall, 800, n=np.vstack(ns), col=np.vstack(cs)))
        im = np.hstack(ims); W = oi.ImageOutput.create(out); W.open(out, oi.ImageSpec(im.shape[1], im.shape[0], 3, 'uint8')); W.write_image(np.ascontiguousarray(im)); W.close()
