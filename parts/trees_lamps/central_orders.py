# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Small objects ordered by Cais do Sodré, Duque and Baixa cross, in place (project coordinates, add as they are):
  cais_things.glb (post x19, light x2, crossing_sign x2, poster_stand, scooter x3, bike_hoop x4), cais_bikes.glb (the city bike without names x6), duque_things.glb (citrus, stone_ring, stone_post, bougain), cross_mouth.glb (walk_light x4, iron_post x5).
  uv run -q --with numpy --with scipy --with shapely --with pillow --with rasterio --with pyproj --with mapbox_earcut --with triangle python parts/trees_lamps/central_orders.py [--draw out.png]"""
import importlib.util, json, math, pathlib, struct, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon
from scipy.spatial import ConvexHull
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.dont_write_bytecode = True
def load(name, f): s = importlib.util.spec_from_file_location(name, f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
S = load('street_small', HERE / 'street_small.py'); G, H = S.G, S.H
box, cyl, tube = H.box, H.cyl, H.tube; plain, ball = S.plain, S.ball
height = load('height', PARTS.parent / 'tools/height.py').height
STEEL, BLACK, STONE, WHITE, BLUE = (.20, .21, .22), (.012, .013, .014), (.45, .42, .36), (.75, .74, .70), (.005, .07, .36)
ground = lambda pts: np.array(height(*np.asarray(pts, float)[:, :2].T)[0])
facing = lambda v: math.atan2(-v[0], v[1])      # heading that turns a piece's +y toward v

# ---------- Cais do Sodré: before the river terminal
def floor_of(T):
    """The zone's own floor (the laser ground differs by up to 15 cm there): points (k, 2) -> z of the highest triangle under each."""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; den = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); ok = np.abs(den) > 1e-6; a, b, c, den = a[ok], b[ok], c[ok], den[ok]
    def at(pts):
        out = []
        for x, y, *_ in pts:
            u = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / den; v = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / den; w = 1 - u - v
            hit = (u >= -1e-6) & (v >= -1e-6) & (w >= -1e-6); assert hit.any(), ('off the floor', x, y); out.append((u * a[:, 2] + v * b[:, 2] + w * c[:, 2])[hit].max())
        return np.array(out)
    return at

def scooter():
    """Hire scooter on its wheels, front toward +y."""
    wheel = lambda y: tube([(0, y + .085 * math.cos(a), .11 + .085 * math.sin(a)) for a in np.linspace(0, math.tau, 11)], .028, BLACK, 4)
    return [wheel(-.36), wheel(.44), box(-.08, .08, -.3, .3, .09, .15, STEEL), tube([(0, .28, .12), (0, .42, .2), (0, .44, .11)], .022, STEEL, 4), tube([(0, .42, .2), (0, .3, 1.08)], .024, STEEL, 6),
            tube([(-.22, .3, 1.08), (.22, .3, 1.08)], .018, BLACK, 5), box(-.05, .05, .29, .33, 1.05, 1.13, BLACK), box(-.07, .07, -.46, -.33, .21, .235, BLACK)]

def bike_hoop(): return [tube([(0, -.4, -.05), (0, -.4, .7), (0, -.34, .78), (0, .34, .78), (0, .4, .7), (0, .4, -.05)], .024, STEEL, 6)]

def bikes(at):
    """gira_public.glb's near bike once more, drawn at `at` (x, y, z, heading); the writer above has no textures of its own, so the file is taken as it is."""
    d = (PARTS / 'props/gira_public.glb').read_bytes(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); data = bytearray(d[28 + n:])
    def acc(a, kind):
        data.extend(b'\0' * (-len(data) % 4)); J['bufferViews'].append(dict(buffer=0, byteOffset=len(data), byteLength=a.nbytes)); data.extend(a.tobytes())
        J['accessors'].append(dict(bufferView=len(J['bufferViews']) - 1, componentType=5126, count=len(a), type=kind)); return len(J['accessors']) - 1
    node = next(v for v in J['nodes'] if v['name'] == 'gira_near'); h = at[:, 3] / 2
    node['extensions'] = dict(EXT_mesh_gpu_instancing=dict(attributes=dict(TRANSLATION=acc(H.G.turn(at[:, :3]).astype('f4'), 'VEC3'),
                                                                             ROTATION=acc(np.c_[0 * h, np.sin(h), 0 * h, np.cos(h)].astype('f4'), 'VEC4'))))
    J['nodes'] = [node]; J['scenes'][0]['nodes'] = [0]; J['extensionsUsed'] = sorted({*J.get('extensionsUsed', []), 'EXT_mesh_gpu_instancing'})
    data.extend(b'\0' * (-len(data) % 4)); J['buffers'] = [dict(byteLength=len(data))]; h = json.dumps(J, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    (HERE / 'cais_bikes.glb').write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(data), len(h), 0x4E4F534A) + h + struct.pack('<II', len(data), 0x004E4942) + data)
    return sum(J['accessors'][p['indices']]['count'] // 3 for p in J['meshes'][node['mesh']]['primitives']) * len(at)

def thin_post(): return [cyl(0, 0, -.05, .84, .042, STEEL, 8), cyl(0, 0, .84, .9, .055, STEEL, 8, .02)]

def crossing_sign():
    """Blue square with a white triangle and a walker, both faces, on a grey pole."""
    plate = lambda half: [(x * (half - .04) + .04 * math.cos(a), 2.5 + y * (half - .04) + .04 * math.sin(a)) for x, y, t in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in (t + np.linspace(0, 1, 4)) * math.pi / 2]
    shapes = [cyl(0, 0, -.05, 2.22, .032, STEEL, 8), H.flat(H.hull([(x, .012, z) for x, z in plate(.3)], [(x, -.012, z) for x, z in plate(.3)]), WHITE)]
    def limb(*pts):      # (x, z, width) from joint to joint
        out = []
        for (x0, z0, w0), (x1, z1, w1) in zip(pts, pts[1:]):
            l = math.hypot(x1 - x0, z1 - z0); nx, nz = (z1 - z0) / l / 2, (x0 - x1) / l / 2; out.append([(x0 + nx * w0, z0 + nz * w0), (x0 - nx * w0, z0 - nz * w0), (x1 - nx * w1, z1 - nz * w1), (x1 + nx * w1, z1 + nz * w1)])
        return out
    walker = [[(.012 + .030 * math.cos(a), 2.565 + .030 * math.sin(a)) for a in np.arange(12) * math.tau / 12], *limb((.004, 2.532, .062), (-.006, 2.425, .056)),
        *limb((.006, 2.436, .044), (.046, 2.366, .036), (.062, 2.300, .028)), *limb((-.012, 2.436, .044), (-.026, 2.362, .036), (-.082, 2.306, .028)), *limb((.018, 2.524, .032), (.060, 2.462, .026), (.094, 2.470, .020)), *limb((-.012, 2.524, .032), (-.054, 2.472, .026), (-.070, 2.436, .020)),
        [(.050, 2.300), (.094, 2.300), (.094, 2.286), (.050, 2.286)], [(-.096, 2.312), (-.056, 2.300), (-.056, 2.286), (-.100, 2.296)]]
    stripes = [[(x - .021, 2.252), (x + .021, 2.252), (x * .94 + .018, 2.280), (x * .94 - .018, 2.280)] for x in (-.165, -.055, .055, .165)]
    for s in (-1, 1):
        def flat(pts, col, d):
            turn = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])); pts = pts if turn * s < 0 else pts[::-1]      # counter clockwise from its own side
            return H.flat(H.fan([(x, s * d, z) for x, z in pts]), col)
        shapes += [flat(plate(.285), BLUE, .0135), flat([(-.272, 2.236), (.272, 2.236), (.258, 2.262), (.012, 2.752), (-.012, 2.752), (-.258, 2.262)], WHITE, .015)] + [flat(p, BLACK, .0165) for p in walker + stripes]
    return shapes

def poster_picture():
    """What is pasted round the drum: 2048 x 352 for 5.3 x .92 m, ten invented posters and scraps of older ones -> props/tex/central_posters_b.webp"""
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    R = np.random.default_rng(5); W, Hh = 2048, 352; im = Image.new('RGB', (W, Hh), (196, 192, 182)); font = lambda px: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', px)
    words = ['FADO', 'TEATRO', 'JAZZ', 'CINEMA', 'MERCADO', 'FESTA', 'DANÇA', 'LIVROS', 'MAR', 'CIRCO']; inks = [((206, 62, 44), (246, 226, 190)), ((28, 62, 116), (240, 196, 70)), ((236, 178, 44), (40, 34, 40)), ((24, 92, 84), (240, 232, 210)), ((232, 226, 208), (176, 40, 44)), ((44, 38, 48), (232, 120, 60)), ((120, 172, 190), (24, 40, 74)), ((212, 116, 128), (52, 28, 52)), ((238, 232, 216), (30, 80, 130)), ((92, 44, 96), (244, 206, 96))]
    def poster(i, w, h):
        back, ink = inks[i % 10]; q = Image.new('RGB', (w, h), back); d = ImageDraw.Draw(q); mix = lambda t: tuple(int(a + (b - a) * t) for a, b in zip(back, ink)); k = i % 5; m = h * .56
        if k == 0: [d.ellipse([w * .5 - r, m * .55 - r, w * .5 + r, m * .55 + r], fill=mix(t)) for r, t in ((w * .42, .35), (w * .30, .7), (w * .16, 1.))]
        elif k == 1: d.ellipse([w * .55, h * .06, w * .85, h * .06 + w * .3], fill=ink); [d.polygon([(w * x, m), (w * (x + .16), m * y), (w * (x + .34), m)], fill=mix(t)) for x, y, t in ((.02, .5, .3), (.3, .35, .5), (.62, .55, .75))]
        elif k == 2: [d.line([(x, m + 8 * math.sin(x / 14 + j)) if False else (x, h * .12 + j * h * .055 + 7 * math.sin(x / 17 + j * .8)) for x in range(0, w, 4)], fill=mix(.3 + .08 * j), width=6) for j in range(8)]
        elif k == 3: d.ellipse([w * .34, h * .08, w * .66, h * .08 + w * .36], fill=ink); d.polygon([(w * .12, m), (w * .3, h * .33), (w * .7, h * .33), (w * .88, m)], fill=mix(.8)); d.rectangle([w * .28, h * .10, w * .72, h * .13], fill=mix(.55))
        else: [d.rectangle([w * (.08 + .22 * (j % 4)), h * (.06 + .16 * (j // 4)), w * (.26 + .22 * (j % 4)), h * (.19 + .16 * (j // 4))], fill=mix(R.uniform(.15, 1))) for j in range(12)]
        px = int(min(w / len(words[i % 10]) * 1.45, h * .2)); d.text((w / 2, h * .66), words[i % 10], ink, font(px), 'mm')
        for j in range(4): u = w * R.uniform(.5, .84); d.rectangle([(w - u) / 2, h * (.77 + .05 * j), (w + u) / 2, h * (.785 + .05 * j)], fill=mix(.75))
        return q
    def paste(q, x, y, tilt, torn):
        mask = Image.new('L', q.size, 255); d = ImageDraw.Draw(mask); w, h = q.size
        for cx, cy in ((0, 0), (w, 0), (w, h), (0, h)):
            if R.random() < torn: r = R.uniform(14, 46); d.polygon([(cx, cy), (cx + (r if cx == 0 else -r), cy), (cx + (r if cx == 0 else -r) * .5, cy + (r if cy == 0 else -r) * .4), (cx, cy + (r if cy == 0 else -r))], fill=0)
        q, mask = q.convert('RGB').rotate(tilt, expand=True), mask.rotate(tilt, expand=True)
        for dx in (0, -W): im.paste((120, 114, 104), (int(x) + dx + 2, int(y) + 2), mask); im.paste(q, (int(x) + dx, int(y)), mask)
    for i in range(26): paste(poster(int(R.integers(10)), int(R.uniform(70, 170)), int(R.uniform(80, 200))), R.uniform(0, W), R.uniform(-20, 220), R.uniform(-6, 6), .6)
    for i in range(10): paste(poster(i, int(R.uniform(.55, .60) * 388), int(R.uniform(.72, .80) * 383)), i * W / 10 + R.uniform(-8, 8), R.uniform(10, 34), R.uniform(-1.6, 1.6), .35)
    a = np.asarray(im).astype(float); blot = np.asarray(Image.fromarray((R.random((9, 52)) * 255).astype('uint8')).resize((W, Hh), Image.BICUBIC)) / 255.; a = a * (.80 + .22 * blot)[..., None]
    y = np.arange(Hh)[:, None]; foot = np.clip((y - 262) / 90, 0, 1) * (.35 + .5 * blot); a = a * (1 - foot[..., None]) + np.array((104, 98, 88)) * foot[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype('uint8')).save(H.G.TEX / 'central_posters_b.webp', quality=82)

def poster_stand():
    """Low wide drum pasted all round with posters, faded red and white top, 1.8 m by 1.3 m (photo 24); posters of no real thing. -> plain shapes, (triangles, uv) of the picture"""
    n = 24; R = np.random.default_rng(6); ring = lambda r, z: [(r * math.cos(a), r * math.sin(a), z) for a in np.arange(n) * math.tau / n]; off = (.50, .48, .43)
    band = lambda r0, z0, r1, z1, col: [H.flat(H.fan([p0, p1, q1, q0]), col(i)) for i, (p0, p1, q1, q0) in enumerate(zip(ring(r0, z0), ring(r0, z0)[1:] + ring(r0, z0)[:1], ring(r1, z1)[1:] + ring(r1, z1)[:1], ring(r1, z1)))]
    same = lambda i: off; red = lambda i: np.array((.50, .07, .055) if (i // 3) % 2 == 0 else (.56, .50, .44)) * R.uniform(.75, 1.1)
    shapes = band(.87, 0, .87, .04, same) + band(.87, .04, .84, .04, same) + band(.84, .96, .90, .97, same) + band(.90, .97, .90, 1.01, same) + band(.90, 1.01, .62, 1.12, red) + band(.62, 1.12, .30, 1.19, red) + band(.30, 1.19, .001, 1.21, red)
    a, b = ring(.84, .04), ring(.84, .96); T, UV = [], []
    for i in range(n): j = (i + 1) % n; u0, u1 = i / n, (i + 1) / n; T += [[a[i], a[j], b[j]], [a[i], b[j], b[i]]]; UV += [[(u0, 1), (u1, 1), (u1, 0)], [(u0, 1), (u1, 0), (u0, 0)]]
    return shapes, (np.array(T), np.array(UV))

def cais():
    Gd = np.load(PARTS / 'cais_do_sodre/cache/ground.npz'); T = Gd['T0'].astype(float); kinds = [str(k) for k in Gd['kinds']]; road = T[Gd['K0'] == kinds.index('asphalt')]
    road = road[(road[:, :, 0].max(1) > -775) & (road[:, :, 0].min(1) < -735) & (road[:, :, 1].max(1) > -755) & (road[:, :, 1].min(1) < -705)]
    road = shapely.union_all([p for p in shapely.polygons(road[:, :, :2]) if p.area > 1e-3]).buffer(.02)
    c, s = math.cos(math.radians(5.26)), math.sin(math.radians(5.26)); W = lambda a, t: (-741.8 - c * a + s * t, -782.1 + s * a + c * t)      # cais_ferry/fframe.py
    ground = floor_of(T)
    cols = [Point(W((13.4 - (t - 28) * .2478, 28.4 - (t - 28) * .2767)[k] + (2.7, -2.7)[k], t)) for t in (32.6, 45., 59.6) for k in (0, 1)]      # canopy columns, ft_shell.py
    posts, kerbs = [], {1: [], -1: []}
    for x in np.arange(-763.2, -744.4, 1.9):
        hit = road.intersection(LineString([(x, -770), (x, -695)])); ys = [y for g in getattr(hit, 'geoms', [hit]) if not g.is_empty for _, y in g.coords]
        for side, y in ((1, max(ys)), (-1, min(ys))):      # north kerb, south kerb
            kerbs[side].append((x, y))
            if all(d.distance(Point(x, y + side * .35)) > 1.2 for d in cols): posts.append((x, y + side * .35))
    g = H.G.Glb()
    n, m = kerbs[1], kerbs[-1]; u = np.subtract(n[-1], n[0]); u /= np.linalg.norm(u)      # along the road, eastward
    lights = [(n[-1][0] + 1.6 * u[0], n[-1][1] + 1.6 * u[1] + .4, facing(u)), (m[-1][0] + 1.6 * u[0], m[-1][1] + 1.6 * u[1] - .4, facing(-u))]
    signs = [(x + 1.4 * u[0], y + 1.4 * u[1], facing(u)) for x, y, _ in lights]
    lights[0] = (lights[0][0] - 1.9, lights[0][1] - 1.9 * u[1], lights[0][2])      # clear of the canopy column at (-744.6, -722), away from the crossing
    posts = [q for q in posts if math.dist(q, lights[0][:2]) > 1.2]; assert min(d.distance(Point(x, y)) for d in cols for x, y, *_ in lights + signs + posts) > 1.
    plain(g, 'post', thin_post(), np.c_[posts, ground(posts), np.zeros(len(posts))], .5, .5)
    grey = [(q[0], np.where((q[1] == S.GREEN).all(-1, keepdims=True), STEEL, q[1])) for q in S.traffic_light()]
    plain(g, 'light', grey, np.array([(x, y, zz, h) for (x, y, h), zz in zip(lights, ground(lights))]), .5, .4)
    z = ground(signs)
    plain(g, 'crossing_sign', crossing_sign(), np.array([(x, y, zz, h) for (x, y, h), zz in zip(signs, z)]), .5, .2)
    stand = [(-741.4, -720.4)]; at = np.c_[stand, ground(stand), np.zeros(1)]; shapes, (Tp, uv) = poster_stand(); poster_picture(); plain(g, 'poster_stand', shapes, at, .7, 0.); g.mesh('poster_stand_print', Tp, np.ones((len(Tp), 3)), g.material('kit_posters', .75, 'central_posters'), uv, 1., at=at)
    park = np.array([(-751. + .75 * i, -749.9, 0, 0) for i in range(6)]); park[:, 2] = ground(park + (0, .8, 0, 0)); drawn = bikes(park)
    stand_hoops = np.array([(-751.375 + 1.5 * i, -749.1, 0, 0) for i in range(4)]); stand_hoops[:, 2] = ground(stand_hoops); plain(g, 'bike_hoop', bike_hoop(), stand_hoops, .5, .5)
    ride = np.array([(-745.9 + .6 * i, -749.2, 0, .12 - .1 * i) for i in range(3)]); ride[:, 2] = ground(ride); plain(g, 'scooter', scooter(), ride, .5, .3)
    assert 14 <= len(posts) <= 24 and g.drawn + drawn < 45000, (len(posts), g.drawn, drawn)
    # what one bumps into: [name, x, y, z, radius]
    rows = [(name, x, y, z, r) for name, r, pts in (('post', .06, np.c_[posts, ground(posts)]), ('light', .1, [(x, y, h) for (x, y, _), h in zip(lights, ground(lights))]),
            ('crossing_sign', .05, [(x, y, h) for (x, y, _), h in zip(signs, ground(signs))]), ('poster_stand', .92, np.c_[stand, ground(stand)]),
            ('bike', .65, park[:, :3] + (0, .65, 0)), ('bike_hoop', .4, stand_hoops[:, :3]), ('scooter', .35, ride[:, :3])) for x, y, z, *_ in pts]
    (HERE / 'cais_things.json').write_text(json.dumps([[n_, *(round(float(v), 2) for v in (x, y, z)), r] for n_, x, y, z, r in rows]))
    g.save(HERE / 'cais_things.glb'); print('cais', len(posts), 'posts', g.drawn, 'triangles, bikes', drawn, '; lights', [(round(x, 1), round(y, 1)) for x, y, _ in lights])

# ---------- Duque: orange trees in stone rings, bougainvillea over the garden wall, stone posts
def stone_ring():
    n = 20; a = np.arange(n + 1) * math.tau / n
    p = lambda i, r, z: (r * math.cos(a[i]), r * math.sin(a[i]), z)
    return [H.flat(H.hull([p(i, .62, -.3), p(i, .8, -.3), p(i + 1, .8, -.3), p(i + 1, .62, -.3)], [p(i, .62, .22), p(i, .8, .22), p(i + 1, .8, .22), p(i + 1, .62, .22)]), STONE) for i in range(n)]

def stone_post():
    return [cyl(0, 0, -.3, .18, .17, STONE, 8), cyl(0, 0, .18, .86, .13, STONE, 8, .115), cyl(0, 0, .86, .92, .15, STONE, 8), *ball((0, 0, 1.03), .12, STONE, 8)]

def orb(c, r, col):
    """Round fruit: an icosahedron split once, 80 faces (round only in a mesh with smooth normals)."""
    t = (1 + 5**.5) / 2; P = np.array([p for a in (-1, 1) for b in (-t, t) for p in ((0, a, b), (a, b, 0), (b, 0, a))]) / math.hypot(1, t)
    d = np.linalg.norm(P[:, None] - P[None], axis=2); edge = d[d > 0].min()
    mid = np.array([P[i] + P[j] for i in range(12) for j in range(i) if d[i, j] < edge * 1.01]); V = np.r_[P, mid / np.linalg.norm(mid, axis=1)[:, None]]
    T = V[ConvexHull(V).simplices]; inward = (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) * T.sum(1)).sum(1) < 0; T[inward] = T[inward][:, ::-1]
    assert len(T) == 80, len(T)
    return H.flat(np.asarray(c) + r * T, col)

def citrus(R):
    """Small street orange tree, about 4.5 m: a lumpy open crown of light and dark sprigs, a few oranges among them: -> (leaf parts, trunk and fruit shapes)."""
    mid = np.array((0, 0, 3.15)); size = np.array((1.15, 1.15, 1.08))
    heads = R.normal(size=(12, 3)); heads /= np.linalg.norm(heads, axis=1)[:, None]; heads = mid + heads * size * .70      # clumps of leaves, sky between them
    n = 288; v = R.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; pts = heads[np.arange(n) % 12] + v * .43 * R.uniform(.55, 1., n)[:, None]
    out = (pts - mid) / np.linalg.norm(pts - mid, axis=1)[:, None]
    tone = np.array(((.22, .41, .085), (.40, .60, .13), (.12, .23, .06)))[R.choice(3, n, p=(.55, .25, .20))]      # linear, over a grey leaf picture
    leaves = G.cards(pts, list(out), R.uniform(.24, .42, n), [c * R.uniform(.85, 1.15) for c in tone], R)
    bark = lambda path, r: [(T, C * R.uniform(.7, 1.25, (len(T), 1)), *q) for T, C, *q in [tube(path, r, (.105, .09, .072), 8)]]
    wood = bark([(0, 0, -.3), (.01, 0, .4), (.03, .01, 1.0), (.015, 0, 1.45), (0, 0, 1.95)], .06)
    wood += [b for a in (0, 2.1, 4.2) for b in bark([(0, 0, 1.75), (.3 * math.cos(a), .3 * math.sin(a), 2.35), (.65 * math.cos(a), .65 * math.sin(a), 2.95)], .026)]
    deep = np.linalg.norm((pts - mid) / size, axis=1); among = np.flatnonzero((deep > .65) & (deep < .95) & (pts[:, 2] < mid[2] + .6))
    fruit = [orb(q, .036, (.42, .13, .006)) for q in pts[R.choice(among, 15, replace=False)] - (0, 0, .07)]      # each hangs under a leaf sprig, so none floats
    return leaves, wood + fruit

def duque():
    g = G.leafy(); at = np.array([(-235.96, 42.15, 35.6, .3), (-235.96, 35.12, 35.6, 2.2)])
    leaves, rest = citrus(np.random.default_rng(3)); G.add(g, 'citrus', [leaves], at=at)
    base = g.J['materials'][0]      # its own leaf material with a little light of its own: in this court's shade the crowns read black (West, 24 December)
    g.J['materials'].append(dict(base, name='kit_leaves_citrus', emissiveFactor=[.030, .055, .010], emissiveTexture=base['pbrMetallicRoughness']['baseColorTexture']))
    g.J['meshes'][-1]['primitives'][0]['material'] = len(g.J['materials']) - 1
    g.mesh('citrus_wood', *S.join(rest), g.material('kit_0.8_0.0', .8, double=True), at=at, smooth=True)      # smooth: round trunk and fruit
    plain(g, 'stone_ring', stone_ring(), at, .85, 0.)
    R = np.random.default_rng(21); top = np.array(((-222., 41.2, 35.0), (-232.8, 46.2, 37.4), (-243.2, 43.9, 38.))); parts = []
    pink = [(.40, (.55, .04, .24)), (.24, (.66, .42, .40)), (.12, (.70, .62, .48)), (.24, (.08, .16, .035))]      # pink, and dry pale
    for a, b in zip(top, top[1:]):
        out = np.array((b[1] - a[1], a[0] - b[0], 0.)); out /= np.linalg.norm(out); out = out if out[1] < 0 else -out      # the street lies south of the wall
        parts.append(G.hanging(a, b, out, (1.0, 1.5), 110, pink, R, crown=.9))
    G.add(g, 'bougain', parts)
    posts = [(-234.75, y, 35.6, 0) for y in (34.6, 36.9, 39.2, 41.5, 43.8)] + [(-205.53, 28.55, 29.57, 0), (-205.19, 30.24, 29.57, 0), (-204.85, 31.94, 29.57, 0)]
    plain(g, 'stone_post', stone_post(), np.array(posts, float), .85, 0.)
    assert g.drawn < 40000, g.drawn
    g.save(HERE / 'duque_things.glb'); load('noshine', HERE / 'noshine.py').patch(HERE / 'duque_things.glb'); print('duque', g.drawn, 'triangles')

# ---------- Baixa cross: the mouth at Rua do Ouro
def walk_light():
    """Walkers' signal on a black post, facing +y, a grey box beside it."""
    return [cyl(0, 0, -.05, 2.75, .045, BLACK, 8), box(-.15, .15, -.02, .14, 2.2, 2.78, BLACK), box(-.095, .095, .14, .146, 2.52, 2.71, (.65, .03, .02)), box(-.095, .095, .14, .146, 2.27, 2.46, (.008, .03, .016)),
            box(.04, .22, -.09, .09, .95, 1.4, STEEL)]

def mouth():
    lights = [(-33.2, -335., -2.95, math.pi / 2), (-33.4, -342.4, -2.95, math.pi / 2), (-46.4, -335., -2.7, -math.pi / 2), (-46.6, -342.4, -2.7, -math.pi / 2)]      # facing across Rua do Ouro
    posts = [(-32.8, y, -2.95, 0.) for y in np.linspace(-335.5, -342.5, 7)[1:-1]]      # five, between the two lights
    g = H.G.Glb(); plain(g, 'walk_light', walk_light(), np.array(lights), .5, .3)
    plain(g, 'iron_post', [cyl(0, 0, -.05, .93, .05, BLACK, 8, .042), *ball((0, 0, .98), .058, BLACK, 8)], np.array(posts), .5, .5)
    g.save(HERE / 'cross_mouth.glb'); print('cross mouth', g.drawn, 'triangles')

if __name__ == '__main__':
    cais(); duque(); mouth()
    if '--draw' in sys.argv:
        from PIL import Image
        H.PIECES.clear(); flat = lambda shapes: {'p': [(T[i:i + 1], np.asarray(C)[i:i + 1].reshape(-1, 3).mean(0, keepdims=True), None) for T, C, *_ in shapes for i in range(len(T))]}
        R = np.random.default_rng(3); leaves, rest = citrus(R)
        for k, v in dict(post=thin_post(), sign=crossing_sign(), stand=poster_stand()[0], tree=rest + stone_ring(), stone=stone_post(), walk=walk_light()).items(): H.PIECES[k] = flat(v)
        H.draw(sys.argv[sys.argv.index('--draw') + 1], Image.new('RGB', (8, 8)), dict(post=.5, sign=1.8, stand=3.2, tree=5.8, stone=8, walk=9.5), k=130, H=700)
