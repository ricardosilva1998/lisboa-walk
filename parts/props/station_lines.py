# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Santa Apolónia: overhead wires of the three tracks and the river road lamps -> parts/props/station_lines.glb (nodes `wires`, one mesh, and `lamps`, instanced).
  uv run -q --with numpy --with pillow python parts/props/station_lines.py [--draw out.png]
Reads parts/santa_apolonia/data/{tracks,things}.json and place.json; station frame as floors.py (o out of the front, y along it)."""
import importlib.util, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; ZONE = HERE.parent / 'santa_apolonia'; sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('station_hall', HERE / 'station_hall.py'); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)

A, B = np.array((1312.3, -439.2)), np.array((1338.4, -482.4)); D = (B - A) / np.linalg.norm(B - A); U = np.array((D[1], -D[0]))
P = lambda o, y, z: (*(A + U * o + D * y), z)
RAIL, BACK = -6.14, -156.
CONTACT, CARRY = RAIL + 5.5, RAIL + 6.5
STEEL, WIRE, BROWN = (.20, .215, .225), (.028, .024, .02), (.10, .05, .03)
TRACKS = ((1254865446, 1593834468, 843365945), (1254865447, 625422801), (1254865448, 1593834467, 98503766))      # the order's two, and the red train's
MAST_Y = 16.8      # free ground between the track at y 10 and ours at y 20
beam_z = lambda y: 5.0 - abs(y - 25.235) * 2.35 / (25.235 - 12.95) - .78      # underside of hall.py's white roof beams

def inside(p, ring):
    x, y = p; a, b = ring, np.roll(ring, -1, 0); hit = (a[:, 1] > y) != (b[:, 1] > y)
    return bool(np.sum(x < a[hit, 0] + (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1]) * (b[hit, 0] - a[hit, 0])) % 2)

def wires():
    outline = np.array(json.loads((ZONE / 'place.json').read_text())['outline'], float)
    data = {t['id']: t['p'] for t in json.loads((ZONE / 'data/tracks.json').read_text())['tracks']}
    rod = lambda a, b, r=.014, c=WIRE, n=3: H.tube([P(*a), P(*b)], r, c, n)
    shapes, masts = [], {}
    hall = [o for o in np.arange(BACK + .3, -30, 15.34)]      # every second roof beam
    for ids in TRACKS:
        q = np.array(sorted({tuple(p) for i in ids for p in data[i]}))      # by o: the pieces do not overlap
        y = lambda o: float(np.interp(o, q[:, 0], q[:, 1]))
        lo, hi = q[0, 0], min(q[-1, 0], -29.5)
        while not inside(P(lo, y(lo), 0)[:2], outline): lo += 2
        out = [o for o in np.arange(BACK - 14, lo + 8, -40.)]
        sup = sorted({round(float(o), 2) for o in [lo, hi, *out, *(o for o in hall if o < hi - 6)]})
        at = lambda o, z: (o, y(o), z)
        for a, b in zip(sup, sup[1:]):
            n = max(1, round((b - a) / 6)); s = np.linspace(0, 1, n + 1); o = a + (b - a) * s
            sag = CARRY - .55 * 4 * s * (1 - s)
            for i in range(n):
                shapes += [rod(at(o[i], CONTACT), at(o[i + 1], CONTACT), .016), rod(at(o[i], sag[i]), at(o[i + 1], sag[i + 1]))]
                if i: shapes.append(rod(at(o[i], CONTACT), at(o[i], sag[i]), .008))
        for o in sup:
            shapes.append(rod(at(o, CONTACT), at(o, CARRY), .012))
            if o > BACK: shapes += [rod(at(o, CARRY), at(o, beam_z(y(o))), .022, STEEL, 4), rod(at(o, CARRY + .08), at(o, CARRY + .3), .065, BROWN, 6)]
            else:
                masts[o] = max(masts.get(o, 0), y(o))
                shapes.append(rod(at(o, CARRY + .02), at(o, CARRY + .4), .06, BROWN, 6))
    for o, far in masts.items():      # one mast on the south side, its arm over both tracks, tied from the top
        if not inside(P(o, MAST_Y, 0)[:2], outline): continue
        x, yy = P(o, MAST_Y, 0)[:2]; arm, top = CARRY + .42, CARRY + 1.7
        shapes += [H.cyl(x, yy, RAIL - .4, top, .14, STEEL, 8, .095), H.cyl(x, yy, RAIL - .4, RAIL - .05, .26, STEEL, 8),
                   rod((o, MAST_Y, arm), (o, far + .5, arm), .045, STEEL, 5), rod((o, MAST_Y, top - .08), (o, far + .2, arm), .018, STEEL, 4)]
    return np.concatenate([s[0] for s in shapes]), np.concatenate([s[1] for s in shapes]), len(masts)

def lamp():
    """Slim grey mast, 11 m, one arm to each side of the road (local y), flat heads."""
    steel, head, lens = (.26, .285, .30), (.16, .17, .18), (.6, .58, .5)
    shapes = [H.cyl(0, 0, -.3, 1.2, .13, steel, 10, .12), H.cyl(0, 0, 1.2, 10.95, .085, steel, 10, .06), H.cyl(0, 0, 10.95, 11.05, .07, head, 8)]
    for e in (-1, 1):
        y0, y1 = sorted((e * 1.6, e * 2.45))
        shapes += [H.tube([(0, 0, 10.62), (0, e * .5, 10.92), (0, e * 1.1, 11.08), (0, e * 1.7, 11.11)], .04, steel),
                   H.box(-.17, .17, y0, y1, 11.05, 11.17, head), H.box(-.11, .11, min(e * 1.85, e * 2.35), max(e * 1.85, e * 2.35), 11.035, 11.05, lens)]
    return np.concatenate([s[0] for s in shapes]), np.concatenate([s[1] for s in shapes])

def spots():
    """The places of things.py's plain lamps (posts of radius .16), turned across the avenue."""
    posts = [p for p in json.loads((ZONE / 'data/things.json').read_text())['posts'] if p[2] == .16 and abs(p[4] - p[3] - 9.2) < .05]      # 9.2: a lamp; the zone's mast feet are .16 too
    plan = json.loads((HERE.parents[1] / 'far/cache/plan-east.json').read_text())['streets']
    seg = np.array([(a, b) for s in plan if s['tags'].get('name') == 'Avenida Infante Dom Henrique' for a, b in zip(s['line'], s['line'][1:])], float)[..., :2]
    a, d = seg[:, 0], seg[:, 1] - seg[:, 0]; out = []
    for x, y, _, z, _ in posts:
        t = np.clip(((np.array((x, y)) - a) * d).sum(1) / np.maximum((d * d).sum(1), 1e-9), 0, 1); i = np.argmin(np.linalg.norm(a + d * t[:, None] - (x, y), axis=1))
        out.append((x, y, z + .2, math.atan2(d[i, 1], d[i, 0])))
    return np.array(out)

if __name__ == '__main__':
    T, C, masts = wires(); at = spots(); L = lamp(); g = H.G.Glb()
    g.mesh('wires', T, C, g.material('kit_wires', .55, metal=.4))
    g.mesh('lamps', L[0], L[1], g.material('kit_mast', .45, metal=.5), at=at)
    v = T.reshape(-1, 3); o = (v[:, :2] - A) @ U
    assert len(at) == 20 and masts >= 3 and -382 < o.min() < -250 and -31 < o.max() < -28, (len(at), masts, o.min(), o.max())
    assert RAIL - .5 < v[:, 2].min() and v[:, 2].max() < 4.3 and g.drawn <= 30000, (v[:, 2].min(), v[:, 2].max(), g.drawn)
    g.save(HERE / 'station_lines.glb')
    print('wires', len(T), 'lamp', len(L[0]), 'x', len(at), 'masts', masts, 'o', round(o.min()), round(o.max()), 'KB', (HERE / 'station_lines.glb').stat().st_size // 1024)
    if '--draw' in sys.argv:      # side view of the wires (o across, height up), then across the hall (y, height), then one lamp
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (1600, 700), (190, 195, 200)); d = ImageDraw.Draw(im); y = (v[:, :2] - A) @ D
        def plot(xs, zs, x0, z0, k, cols):
            for i in range(0, len(xs), 3): d.polygon([(x0 + k * xs[j], z0 - k * zs[j]) for j in (i, i + 1, i + 2)], outline=tuple(int(255 * c ** .45) for c in cols[i // 3]))
        plot(o, v[:, 2], 1570, 150, 4.2, C); plot(y, v[:, 2], 100, 450, 30, C); lv = L[0].reshape(-1, 3); plot(lv[:, 1], lv[:, 2], 1350, 660, 30, L[1])
        im.save(sys.argv[sys.argv.index('--draw') + 1])
