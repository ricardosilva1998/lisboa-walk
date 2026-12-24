# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground of Rua Nova do Almada -> floor.glb (far, carries the walking), part.glb (near), place.json, data/walk.json, cache/city.json (for check.mjs).
uv run -q --with numpy --with shapely --with scipy --with pillow python parts/nova_do_almada/floor.py      (data/outline.json: plan.py)
A few seconds, 0.4 GB, then: node parts/nova_do_almada/check.mjs
The chain of parts/crucifixo: the simple city's own surface cut along our outline (so the border has no step), kerb stones, rails and crossings of parts/alfama/lines.py on it."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools')); import guard          # light (under 1 GB): no queue; the guard ends it over 2 GB
import numpy as np, shapely
from shapely.geometry import Polygon, box
from PIL import Image
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path[:0] = [str(H), str(R / 'parts/alfama')]; sys.dont_write_bytecode = True
import study, lines
def borrow(path, cut, **names):      # functions of another part's script, run in our names (its own imports point at its own place)
    g = dict(__file__=str(R / path), __name__='borrowed', **names); src = (R / path).read_text(); assert cut[0] in src and cut[1] in src, path
    exec(compile(src[src.index(cut[0]):src.index(cut[1])], path, 'exec'), g); return g
C = borrow('parts/crucifixo/place.py', ('def split(', 'def main('), np=np, shapely=shapely, sys=sys, R=R); split, clip = C['split'], C['clip']
TEX = R / 'parts/figueira/tex_ground'
G = borrow('parts/crucifixo/glb.py', ('def noise(', 'def main('), np=np, json=json, struct=__import__('struct'), TEX=TEX); Glb, noise = G['Glb'], G['noise']
STEEP = .555         # steeper than 1.5 is a face, as the page's floor sees it (some kerb faces of the city lean)
MID = ([-545., -498., -462., -418., -367., -347., -295.], [-120.3, -119.2, -117.5, -117.4, -120.9, -121.6, -119.7])      # y, x of the carriageway's middle (the map's line)
KERB = .085
LOWER = .045         # the city's kerb is 13.5 cm, our limit 10: the pavements come 4.5 cm down (under the 5 cm a border may differ)
TREAD = 8.89
TERRACE = -123.      # Largo da Boa-Hora: here a terrace stands 2 m over the street (laser), which the simple city smears into a 45 degree bank: our ground ends at a wall
TOP = 3.6            # its top, level (the laser has the terrace between 2.4 and 3.6; lower, the city's terrace ground stood over it as loose sheets)
FOOT = -495.         # south of it asphalt and wave pavement, north of it setts and small stones (photos 1334, 1338)
ZEBRA = [((-120.2, -531.5), 7.), ((-119.7, -505.1), 7.), ((-118.8, -491.5), 7.)]      # middle, length across the street (map's marked crossings)
STEPS = [([(-123.9, -366.6), (-130., -366.3)], 8, 6.6)]      # Calcada Nova de Sao Francisco, as far as our ground goes; drawn only, one walks on the slope under it
WAVE = .7            # Rossio's wave picture at this scale: the bands here are finer (photo 1334)
#      material, picture, roughness, metres of one picture
M = dict(asphalt=('asphalt', 'asphalt', .93, (3.4, 3.4)), sett=('sett', 'tex/sett', .9, (7.5, 2.8125)), wave=('calcada_wave', 'tex/wave', .86, (7.38*WAVE, 7.2*WAVE)), cubes=('calcada', 'field', .86, (7.2, 7.2)), ramp=('steps', 'slab', .85, (3.6, 3.6)),
         face=('calcada_face', 'slab', .85, (3.6, 3.6)), stone=('calcada_stone', 'slab', .85, (3.6, 3.6)), kerb=('calcada_kerb', 'stone', .8, None), white=('asphalt_white', None, .8, None), steel=('sett_steel', None, .38, None), groove=('sett_groove', None, .9, None), step=('stair', 'slab', .85, (3.6, 3.6)))
FLAT = dict(asphalt=(.085, .085, .09), sett=(.17, .165, .155), wave=(.26, .25, .22), cubes=(.25, .24, .22), ramp=(.36, .34, .31), face=(.36, .34, .31), stone=(.40, .38, .34), kerb=(.44, .42, .38), white=(.62, .61, .57), steel=(.33, .32, .31), groove=(.02, .02, .02), step=(.40, .38, .34))
TINT = dict(sett=.84, cubes=.82, wave=.92, asphalt=.85)      # vertex colour over the picture
WALK = ('asphalt', 'sett', 'wave', 'cubes', 'ramp', 'stone')
def pictures():
    (H / 'tex').mkdir(exist_ok=True)
    for name, src, size in (('sett_b', 'road/tex/sett_base', (2048, 768)), ('sett_n', 'road/tex/sett_normal', (2048, 768)), ('wave_b', 'calcada_square/tex/wave_color', (1024, 1024)), ('wave_n', 'calcada_square/tex/wave_normal', (1024, 1024))):
        im = Image.open(R / f'parts/{src}.webp').convert('RGB')
        if name.startswith('sett'): im = im.crop((0, im.height//4, im.width, im.height))      # plain road without the gutter rows (parts/road/NOTES.md)
        im.resize(size, Image.LANCZOS).save(H / f'tex/{name}.webp', quality=82)
FAR = R / 'far/cache/next/far-2200'      # the frozen city of the next release (main, 23 December); far/cache/mesh.npz changes with every build. Another city: change this line, run floor.py and check.mjs
def tiles():
    """Ground triangles and kinds of the frozen city, read from its own tiles (as parts/terreiro_do_trigo/simple.py did; heights exact to 4 mm)."""
    gzip, struct = __import__('gzip'), __import__('struct'); ix = json.loads((FAR / 'data/index.json').read_text()); out, of = [], []
    for name, x, y in (t[:3] for t in ix['tiles']):
        if x + 256 < -235 or x > -55 or y + 256 < -570 or y > -270: continue
        b = gzip.decompress((FAR / f'tiles/{name}.tile').read_bytes()); h, = struct.unpack_from('<I', b); j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h; wide = '<u4' if n > 65535 else '<u2'
        q = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float); i = np.frombuffer(b, wide, m, o + 12 * n).reshape(-1, 3); q = q[i]
        out.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y, q[..., 2] / 250 - 20], -1)); of.append(np.frombuffer(b, 'u1', n, o + 10 * n)[i[:, 0]])
    return np.concatenate(out), np.array(ix['kinds'])[np.concatenate(of)]
def ground():
    """The city's surface round us, pavements lowered; kinds are given after cutting (cut()), so that asphalt and setts part on a straight line."""
    T, K = tiles(); c = T.mean(1); s = (c[:, 0] > -175) & (c[:, 0] < -55) & (c[:, 1] > -570) & (c[:, 1] < -270); T, K = T[s], K[s].astype(object)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); flat = np.abs(n[:, 2]) > STEEP*np.linalg.norm(n, axis=1) + 1e-9
    (H / 'cache/city.json').write_text(json.dumps([[*np.round(t, 3).ravel().tolist(), str(k)] for t, k in zip(T[flat], K[flat]) if -145 < t[:, 0].mean() < -95]))
    road = np.isin(K, ['asphalt', 'sett', 'tram', 'lane', 'tram_up'])
    key = lambda p: tuple(np.round(p, 2)); low = {key(p) for p in T[flat & ~road].reshape(-1, 3)} - {key(p) for p in T[flat & road].reshape(-1, 3)}
    T = T.copy(); P = T.reshape(-1, 3); P[[key(p) in low for p in P], 2] -= LOWER
    return T, np.where(road, 'road', K).astype(object)
def kinds(T, K):
    south = T[:, :, 1].mean(1) < FOOT
    return np.where(K == 'road', np.where(south, 'asphalt', 'sett'), np.where(K == 'stone', 'stone', np.where(K == 'steps', 'ramp', np.where(south & (K == 'pavement'), 'wave', 'cubes')))).astype(object)
def kerb(S, Q, others):
    """Where the city's kerb is still higher than KERB (the road falls to its gutter), the pavement's edge comes further down. After split: the city's pavement triangles are long, its road dips between their corners."""
    road = np.isin(Q, ['asphalt', 'sett']); street = lines.Height(S[road]); key = lambda p: tuple(np.round(p, 2)); P = S[~road].reshape(-1, 3); own = {key(v) for v in S[road].reshape(-1, 3)}
    zr = np.fmax.reduce([street(P[:, :2] + (d, 0)) for d in (-.2, -.08, .08, .2)]); high = (P[:, 2] - zr > KERB) & (P[:, 2] - zr < .3)
    top = {key(v): z + KERB for v, z in zip(P[high], zr[high]) if key(v) not in own}
    for A in (S, *others):
        for v in A.reshape(-1, 3):
            if (k := key(v)) in top: v[2] = top[k]
def cut(o, city):
    a, b = (clip(o.intersection(h), *city) for h in (box(-300, -700, 0, FOOT), box(-300, FOOT, 0, 0))); T, K = np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1]]); return T, kinds(T, K)
def flatten(T, road):
    """The bank of the simple city before the terrace wall goes down to pavement height, over 4 m from its north end."""
    P = T.reshape(-1, 3); x, y, z = P.T; s = (x > TERRACE - .2) & (x < -119.8) & (y > -436.6) & (y < -421)      # up to the kerb, or it stays behind as a ridge
    w = np.clip((-421 - y[s])/4, 0, 1); P[s, 2] -= np.maximum(0, z[s] - road(y[s]) - .055)*w      # road(y) is the crown: at the kerb the road lies 2.6 cm lower
def old_houses():
    """Squares round the middles of the simple city's houses we build ourselves: the page takes a house away by its middle, and these lie outside our outline."""
    want = {r['id'] for r in json.loads((H / 'data/roofs.json').read_text())}; out = {}
    for f in (FAR / 'tiles').glob('*.house'):
        raw = __import__('gzip').decompress(f.read_bytes()); runs = json.loads(raw[4:4 + int.from_bytes(raw[:4], 'little')])['runs']; out.update((i, xy) for i, xy, *_ in runs if i in want)
    assert len(out) == len(want), want - set(out)
    return [[[round(x + a, 2), round(y + b, 2)] for a, b in ((-.6, -.6), (.6, -.6), (.6, .6), (-.6, .6))] for x, y in out.values()]
def parapet():
    """The simple city's stone parapet on the terrace stood through our wall as a brown sheet: small squares round its triangles' middles, for `hide`."""
    T, K = tiles(); c = T.mean(1); s = (K == 'stone') & (c[:, 0] > -126) & (c[:, 0] < -122.5) & (c[:, 1] > -437) & (c[:, 1] < -430) & ((np.ptp(T[:, :, 2], axis=1) > .5) | (c[:, 2] > 3.9))
    assert s.any()
    return dots(c[s])
def dots(c): return [[[round(float(x) + a, 2), round(float(y) + b, 2)] for a, b in ((-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05))] for x, y in c[:, :2]]
def under(o):
    """City ground of the court's old house that reaches over our pavement from behind its front (middle outside our line, so the page kept it 1 cm above ours, a sandy strip): `hide` it too."""
    T, K = tiles(); c = T.mean(1); s = np.where((K == 'block') & (c[:, 0] > -132) & (c[:, 0] < -121) & (c[:, 1] > -495) & (c[:, 1] < -436) & ~shapely.contains_xy(o, c[:, 0], c[:, 1]))[0]
    return dots(c[[i for i in s if Polygon(T[i, :, :2]).buffer(0).intersection(o.buffer(.3)).area > .001]])      # .3: a sliver of one still showed
def beyond(o, city):
    """The page takes the city's triangles away whole, by their middle, so strips outside our line lost their ground (ground team, borders.mjs): we draw them too, place.json names them in `floors`."""
    T = city[0]; c = T.mean(1); hid = shapely.contains_xy(shapely.union_all([o, *map(Polygon, old_houses())]), c[:, 0], c[:, 1]) & (shapely.area(shapely.polygons(T[:, :, :2])) > 1e-4)
    sheets = [json.loads((R / f'parts/{n}/place.json').read_text()) for n in json.loads((R / 'app/places.json').read_text()) if n != H.name]
    theirs = [Polygon(q) for d in sheets if not d.get('line') for q in [d['outline'], *[f for f in d.get('floors', []) if isinstance(f[0], list)]]]
    lost = shapely.union_all(shapely.polygons(T[hid][:, :, :2]), grid_size=.01).intersection(o.buffer(1.5, join_style='mitre')).difference(shapely.union_all([o, box(-135, -436.3, TERRACE, -423), *theirs]))
    return [g.buffer(.03, join_style='mitre').simplify(.02) for g in getattr(lost, 'geoms', [lost]) if g.area > .05]
def main():
    P = [p for p in json.loads((H / 'data/outline.json').read_text())['outline'] if p != [-122.2, -461.31]]      # that corner left up to 1.3 m of bare city ground before the court's front
    o = Polygon(P).difference(box(-135, -436.3, TERRACE, -423)); o = o.buffer(-.15, join_style='mitre').buffer(.15, join_style='mitre'); o = max(getattr(o, 'geoms', [o]), key=lambda g: g.area).simplify(.02); O = [[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]]; o = Polygon(O); city = ground()
    more = beyond(o, city); whole = shapely.union_all([o, *more]); T, K = cut(whole, city); base = lines.Height(T[np.isin(K, ['sett', 'asphalt'])]); road = lambda y: base(np.c_[np.interp(y, *MID), y])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie =np.abs(n[:, 2]) > STEEP*np.linalg.norm(n, axis=1) + 1e-9; down = lie & (n[:, 2] < 0); T[down] = T[down][:, ::-1]
    S, Q = split(T[lie], K[lie], 1.5); V = T[~lie]; kerb(S, Q, [V]); flatten(S, road); flatten(V, road); out, mat, uv = [S, V], [Q, np.full(len(V), 'face', object)], [S[:, :, :2], np.stack([V[:, :, 0] + V[:, :, 1], V[:, :, 2]], -1)]
    def add(t, m, u):
        t = np.asarray(t, float); u = np.asarray(u, float); b = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < -1e-9; t[b], u[b] = t[b][:, ::-1], u[b][:, ::-1]; out.append(t); mat.append(np.full(len(t), m, object)); uv.append(u)
    street = lines.Height(S); D = json.loads((H / 'data/osm.json').read_text()); lines.rails(o, street, D, add)
    lines.kerbs(S, np.where(np.isin(Q, ['asphalt', 'sett']), 'sett', np.where(np.isin(Q, ['wave', 'cubes']), 'cubes', Q)), add, street)
    carriage = shapely.union_all(shapely.polygons(S[np.isin(Q, ['asphalt', 'sett'])][:, :, :2]), grid_size=.01).buffer(.02)
    for (x, y), L in ZEBRA:      # white bars along the street, side by side across it
        for k in range(int(L)):
            a = x - L/2 + .5 + k
            if not carriage.contains(box(a - .25, y - 1.6, a + .25, y + 1.6)): continue
            P, s = lines.even([(a, y - 1.6), (a, y + 1.6)], .8); t, u = lines.ribbon(P, s, -.25, .25, street, lines.LIFT); add(t, 'white', u)
    lines.stairs(STEPS, street, add, even_rise=True)
    walls = []; ys = np.linspace(-436.1, -423., 9); foot = road(ys) - .1; top = np.full(len(ys), TOP)
    for i in range(len(ys) - 1):      # the terrace wall: face, coping and back
        def quad(a, b, c, d, m, u=None): t = np.array([(a, b, c), (a, c, d)], float); out.append(t); mat.append(np.full(2, m, object)); uv.append(np.stack([t[:, :, 1], t[:, :, 2] if u is None else t[:, :, 0]], -1))
        a, b = (TERRACE, ys[i]), (TERRACE, ys[i + 1]); za, zb, fa, fb = top[i], top[i + 1], foot[i], foot[i + 1]
        quad((*a, fa), (*b, fb), (*b, zb), (*a, za), 'face'); quad((a[0] + .05, a[1], za), (b[0] + .05, b[1], zb), (b[0] - .35, b[1], zb), (a[0] - .35, a[1], za), 'step', 1)
        quad((a[0] + .05, a[1], za - .12), (b[0] + .05, b[1], zb - .12), (b[0] + .05, b[1], zb), (a[0] + .05, a[1], za), 'step'); quad((b[0] - .35, b[1], fb), (a[0] - .35, a[1], fa), (a[0] - .35, a[1], za), (b[0] - .35, b[1], zb), 'face')
        walls.append([TERRACE, round(float(b[1]), 2), TERRACE, round(float(a[1]), 2), round(float(min(fa, fb)), 2), round(float(max(za, zb, 4. if i in (3, 4) else 0)), 2)])      # 3, 4: the terrace rises to 3.2 there, one stepped over (ground team)
    # strip 6 cm wide, 2.2 cm lower, under the edge: floors of neighbours differ a little and light shone through the slit
    t, k = cut(whole.buffer(.06, join_style='mitre').difference(whole), city); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); l = np.abs(n[:, 2]) > STEEP*np.linalg.norm(n, axis=1) + 1e-9; t, k = t[l].copy(), k[l]; flatten(t, road); t[:, :, 2] -= .022; d = n[l][:, 2] < 0; t[d] = t[d][:, ::-1]; out.append(t); mat.append(np.where(k == 'ramp', 'cubes', k)); uv.append(t[:, :, :2])
    T, K, U = np.concatenate(out), np.concatenate(mat), np.concatenate(uv)
    a, b = (TERRACE - 3., -423.), (TERRACE, -423.); fa, fb = road(np.array([-423.]*2)) - .1      # and its north end
    out.append(np.array([((*a, fa), (*b, TOP), (*b, fb)), ((*a, fa), (*a, TOP), (*b, TOP))])); mat.append(np.full(2, 'face', object)); uv.append(out[-1][:, :, [0, 2]]); walls.append([*a, *b, round(float(fa), 2), TOP])
    T, K, U = np.concatenate(out), np.concatenate(mat), np.concatenate(uv)
    P = T.reshape(-1, 3); w = np.clip(1.6 - np.hypot(P[:, 0] + 117.2, P[:, 1] + 348.6)/1.2, 0, 1)*(P[:, 0] <= -117.15)*(abs(P[:, 2] - 8.85) < .25); P[:, 2] += w*np.maximum(0, TREAD - P[:, 2])      # up to the top tread of Crucifixo's steps (theirs ends 12 cm over the simple city)
    w = np.clip(2 - np.hypot(P[:, 0] + 118.5, P[:, 1] + 345.1), 0, 1)*np.repeat(np.isin(K, ['cubes', 'stone', 'ramp']), 3); P[:, 2] -= .03*w      # corner of the steps to Crucifixo: the kerb there stayed 12 cm
    build(T, K, U); write(o, O, walls, [[[round(x, 2), round(y, 2)] for x, y in g.exterior.coords[:-1]] for g in more]); picture(T, K, whole)
def build(T, K, U):
    pictures(); near, far, tri = Glb(), Glb(), {}
    for k, (name, tex, rough, size) in M.items():
        m = K == k
        if not m.any(): continue
        t = T[m]; p = t[:, :, :2].reshape(-1, 2); w = 1 + .07*noise(p, 11, 3) + .06*noise(p, 3.1, 4) if k not in ('steel', 'groove') else np.ones(len(p)); w = np.clip(w*TINT.get(k, .93 if tex else 1), .55, 1.05).reshape(-1, 3, 1)
        uv = None
        if k == 'kerb': i = np.arange(len(t)); c = (i//2*7) % 16; u = np.stack([np.where(i[:, None] % 2 == 0, [[0, 1, 1]], [[0, 1, 0]]), np.where(i[:, None] % 2 == 0, [[0, 0, 1]], [[0, 1, 1]])], -1)*.92 + .04; uv = np.stack([u[..., 0]/4 + (c % 4/4)[:, None], 1 - (.75 - c//4/4)[:, None] - u[..., 1]/4], -1)
        elif k == 'step': uv = U[m]*2.4/3.6
        elif k == 'face': uv = np.stack([t[:, :, 0] + t[:, :, 1], t[:, :, 2]], -1)/size
        elif tex: uv = (t[:, :, :2][:, :, ::-1] if k == 'wave' else t[:, :, :2])/size      # the waves' bands run along the street
        path = str(H / tex) if tex and '/' in tex else tex; smooth = k in WALK
        tri[k] = near.mesh('nova_do_almada_' + name, t, w if tex else w*FLAT[k], 'nova_do_almada_floor_' + name if k != 'step' else 'nova_do_almada_stair', rough, uv, path, smooth)
        if k in (*WALK, "face", "step", "white"): far.mesh('nova_do_almada_far_' + name, t, w*FLAT[k], 'nova_do_almada_floor_' + name if k != 'step' else 'nova_do_almada_stair', rough, smooth=smooth)
    near.save(H / 'part.glb'); far.save(H / 'floor.glb'); print(tri, *(f'{f} {(H / f).stat().st_size/1e6:.2f} MB' for f in ('part.glb', 'floor.glb')))
def write(o, O, walls, floors):
    (H / 'data/walk.json').write_text(json.dumps(dict(walls=walls)))
    (H / 'place.json').write_text(json.dumps(dict(name='Rua Nova do Almada', add='addNovaDoAlmada', outline=O, floors=floors, hide=old_houses() + parapet() + under(o), noCars=[])) + '\n')
    if not (H / 'data/houses.json').exists(): (H / 'data/houses.json').write_text('[]')      # the house builders overwrite it; a missing file is an error in the page
def picture(T, K, o):
    from PIL import ImageDraw
    x0, y0, x1, y1 = o.bounds; s = 6; im = Image.new('RGB', (int((x1 - x0)*s) + 20, int((y1 - y0)*s) + 20), 'white'); d = ImageDraw.Draw(im); col = dict(asphalt='#45454c', sett='#857c72', wave='#e6dcc0', cubes='#c8c0b0', ramp='#e08840', face='#000000', kerb='#f8f8f0', white='#ffffff', steel='#3030c0', groove='#101010', step='#b05020', stone='#d0d0c0')
    for t, k in zip(T, K): d.polygon([((x - x0)*s + 10, (y1 - y)*s + 10) for x, y in t[:, :2]], fill=col[k])
    im.save(H / 'cache/floor.png')
if __name__ == '__main__': main()
