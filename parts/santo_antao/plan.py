# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Positions of this place, place.json and the plan picture. Metres of layout.json: x east, y north, z = height above sea - 10.3. Outlines: OpenStreetMap (ODbL); heights: DGT laser.
uv run -q --with numpy --with shapely --with matplotlib python parts/santo_antao/plan.py     (writes place.json and shots/01-plan.jpg; stops if anything overlaps a neighbour)"""
import glob, gzip, json, math, os, pathlib, struct, sys
import numpy as np, shapely
import measure as Q
HERE = pathlib.Path(__file__).resolve().parent; ROOT = Q.ROOT
def along(a, b, s, o=0.):
    """Point s metres from a towards b, o metres in front of the wall (minus: behind it)."""
    d = np.subtract(b, a) / math.dist(a, b); return round(float(a[0] + d[0] * s + d[1] * o), 2), round(float(a[1] + d[1] * s - d[0] * o), 2)
# fronts as sao_domingos has them (street.py), left to right seen from the street
AL, CO = ((8.1, 251.5), (20.5, 213.6)), ((-22., 343.), (-5., 295.))
DOOR = along(*AL, 10.9)                                      # Casa do Alentejo, street door 1.72 m wide; OpenStreetMap has its main entrance on the same spot
COURT, COURT_HALF, COURT_TURN = (28., 245.), 4.1, math.degrees(math.atan2(*(np.subtract(*AL[::-1])[::-1])))      # glass pyramid over the Moorish courtyard: eaves z 17.7, tip 20.3
COURT_Z, UPPER_Z = 4.4, 9.2                                   # floors, +- .6: about 20 steps up from the door (photo 386) and the front's window rows (sills 5.4 and 8.8 in sao_domingos/street.py)
FOYER = [along(*CO, s) for s in (13.05, 25.45, 37.85)]       # Coliseu, three glazed doors 4.9 m wide
DOME, DRUM_R, LANTERN_R = (37., 331.), 24.3, 4.4
DOME_Z = [(24., 22.3), (22., 23.6), (20., 25.4), (18., 27.2), (16., 28.6), (14., 29.7), (12., 30.5), (10., 31.1), (8., 31.6), (6., 32.), (4.6, 32.3), (4.4, 34.6), (2., 35.5), (0., 36.1)]      # radius, z: median of the laser on 90 points a ring
STAGE = [(31., 311.), (56., 317.), (62., 292.5), (59.8, 281.1), (47.5, 276.6), (43., 283.)]      # stage house, laser: eaves z 30, middle 36
CHURCH = [(10.6, 274.2), (17.3, 261.5)]                      # Sao Luis dos Franceses, front to the Beco, foot 1.2 to 4
PASSAGE = [(-50.18, 399.22), (-60.88, 396.22)]; PASSAGE_HALF = 1.8      # width not in the map: by eye from photo 292. The map has it 1.95 m further north, on the kink where the fronts of sao_domingos and lavra meet: moved 2 m south, as sao_domingos asked: only their front gets an opening, .25 m of wall stays at the corner
YARD = [(-61.9, 400.2), (-60.95, 396.2), (-60.1, 392.2), (-65., 390.3), (-75., 409.1), (-79., 417.4), (-66.3, 417.4), (-65.8, 415.6)]      # Patio do Tronco up to a gate at y 417.4
def city(far, box):
    """The simple city's ground as groundOf() in far/tiles.js reads it -> (triangles, kind of each, slope of each)"""
    d = json.loads((far / 'data/index.json').read_text()); S, out = d['tile'], []; assert d['kinds'][0] == 'asphalt' and d['kinds'][15] == 'stone'
    for t in d['tiles']:
        if not (box[0] - 30 < t[1] + S and t[1] < box[2] + 30 and box[1] - 30 < t[2] + S and t[2] < box[3] + 30): continue
        b = gzip.decompress((far / f'tiles/{t[0]}.tile').read_bytes()); h = struct.unpack_from('<I', b)[0]; j = json.loads(b[4:4 + h]); n, m, o = j['n'], j['m'], 4 + h
        p = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4).astype(float); slope, kind = np.frombuffer(b, 'i1', 2 * n, o + 8 * n).reshape(-1, 2) / 127, np.frombuffer(b, 'u1', n, o + 10 * n); I = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3)
        out.append((np.stack([p[I, 0] / 100 - 128 + t[1], p[I, 1] / 100 - 128 + t[2], p[I, 2] / 250 - 20], -1), kind[I[:, 0]], slope[I].mean(1)))
    return [np.concatenate(q) for q in zip(*out)]
def leftover(own, tube, yard, church, others, streets):
    """The simple city drops a ground triangle whole, by its middle (far/tiles.js). Those that reach into passage or yard from outside get a small area on their middle; whatever then goes missing outside our own ground is laid again by us (data/apron.json, [kind, slope x, slope y, corners]: near.js draws it with the city's own material, build.py makes it walkable). Run again with every new build of the city: plan.py <its folder>.
    -> (areas to hide, rings of the ground laid again)"""
    far = ROOT / (sys.argv[1] if len(sys.argv) > 1 else 'far'); T, kind, slope = city(far, (-110, 205, 70, 440)); P, mid = shapely.polygons(T[:, :, :2]), shapely.points(T[:, :, :2].mean(1))
    mine = shapely.union_all([own, tube, yard, church]); gone = shapely.contains(mine, mid); into = ~gone & (shapely.area(shapely.intersection(P, shapely.union_all([tube, yard]))) > .002); reach = into & ~shapely.contains(shapely.union_all(others), mid)      # into: also those sao_domingos takes away already
    spots = [[[round(float(x + i), 2), round(float(y + j), 2)] for i, j in ((-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05))] for x, y in T[reach][:, :, :2].mean(1)]; rings, lay = [], []
    for t, p, k, s in zip(T[gone | into], P[gone | into], kind[gone | into], slope[gone | into]):
        n = np.cross(t[1] - t[0], t[2] - t[0]); out = p.difference(shapely.union_all([mine, *streets]))
        if abs(n[2]) < 1e-3: continue
        for g in getattr(out, 'geoms', [out]):
            if g.geom_type != 'Polygon' or g.buffer(-.005).is_empty: continue
            if g.buffer(-.1).is_empty and (g.distance(shapely.Point(PASSAGE[0])) < 4 or g.distance(tube.union(yard)) > 1): continue      # thin strips: only beside passage and yard (a slit otherwise), not at the passage's mouth (a lip of 30 cm)
            rings.append([[round(x, 3), round(y, 3)] for x, y in g.exterior.coords[:-1]]); lay += [[int(k), *(round(float(v), 2) for v in s), [[round(float(x), 3), round(float(y), 3), round(float(t[0, 2] - (n[0] * (x - t[0, 0]) + n[1] * (y - t[0, 1])) / n[2]), 3)] for x, y in (q.exterior.coords[:3] if q.exterior.is_ccw else q.exterior.coords[2::-1])]] for q in shapely.constrained_delaunay_triangles(g).geoms]
    flat, near, faces = shapely.union_all([mine, *streets]), shapely.union_all([shapely.Polygon(r) for r in rings]).buffer(.3), len(lay)
    for i in np.where((shapely.area(P) < 1e-3) & shapely.contains(shapely.union_all([mine, *others]), mid))[0]:      # the kerbs' upright faces beside them, cut in their own plane (metres along, height)
        t = T[i]; a, b = max(((p, q) for p in t for q in t), key=lambda e: math.dist(e[0][:2], e[1][:2])); l = math.dist(a[:2], b[:2])
        if l < .05: continue
        d = (b - a)[:2] / l; face = shapely.Polygon([((p - a)[:2] @ d, p[2]) for p in t]); left = shapely.LineString([a[:2], b[:2]]).intersection(near).difference(flat); n = np.cross(t[1] - t[0], t[2] - t[0])
        for g in getattr(left, 'geoms', [left]):
            if g.length < .05: continue
            u = sorted((np.array(c) - a[:2]) @ d for c in g.coords); part = face.intersection(shapely.box(u[0], -99, u[-1], 99))
            for q in shapely.constrained_delaunay_triangles(part).geoms:
                c = np.array([[*(a[:2] + d * x), z] for x, z in q.exterior.coords[:3]]); lay.append([int(kind[i]), *(round(float(v), 2) for v in slope[i]), np.round(c if np.cross(c[1] - c[0], c[2] - c[0]) @ n > 0 else c[::-1], 3).tolist()])
    (HERE / 'data').mkdir(exist_ok=True); (HERE / 'data/apron.json').write_text(json.dumps(lay) + '\n'); print(far.name, 'hidden from outside:', len(spots), 'laid again:', len(rings), 'pieces and', len(lay) - faces, 'faces of kerbs,', round(sum(shapely.Polygon(r).area for r in rings), 1), 'm2'); return spots, rings
def alone(far, box=(-110, 372, -44, 440)):
    """Only for a release without this place: the simple city's ground that sao_domingos hides round the Patio do Tronco, laid again whole (nothing of ours stands there then) -> cache/r33_ground/ (place.json, data/apron.json; near.js lies there by hand). plan.py <city folder> --alone"""
    sd = json.loads((ROOT / 'parts/sao_domingos/cache/r33/parts/sao_domingos/place.json').read_text()); poly = lambda l: shapely.union_all([shapely.Polygon(q).buffer(0) for q in l]); out = HERE / 'cache/r33_ground'; (out / 'data').mkdir(parents=True, exist_ok=True)
    T, kind, slope = city(far, box); P, mid = shapely.polygons(T[:, :, :2]), shapely.points(T[:, :, :2].mean(1)); street = poly([sd['outline'], *sd.get('floors', [])]); take = shapely.contains(poly([sd['outline'], *sd['hide']]), mid) & shapely.intersects(P, shapely.box(*box)); rings, lay = [], []
    for t, p, k, s in zip(T[take], P[take], kind[take], slope[take]):
        n = np.cross(t[1] - t[0], t[2] - t[0]); tail = [int(k), *(round(float(v), 2) for v in s)]
        if p.area < 1e-3:
            if shapely.LineString([*t[:, :2]]).centroid.within(street): continue
            lay.append([*tail, np.round(t, 3).tolist()]); continue      # a kerb's upright face, whole
        rest = p.difference(street)
        for g in getattr(rest, 'geoms', [rest]):
            if g.geom_type != 'Polygon' or g.buffer(-.005).is_empty: continue
            rings.append([[round(x, 3), round(y, 3)] for x, y in g.exterior.coords[:-1]])
            for q in shapely.constrained_delaunay_triangles(g).geoms: lay.append([*tail, [[round(float(x), 3), round(float(y), 3), round(float(t[0, 2] - (n[0] * (x - t[0, 0]) + n[1] * (y - t[0, 1])) / n[2]), 3)] for x, y in (q.exterior.coords[:3] if q.exterior.is_ccw else q.exterior.coords[2::-1])]])
    (out / 'data/apron.json').write_text(json.dumps(lay) + '\n'); big = max(rings, key=lambda r: shapely.Polygon(r).area)      # as outline a piece that sao_domingos hides anyway: takes nothing more from the city
    (out / 'place.json').write_text(json.dumps(dict(name='Pátio do Tronco', add='addSantoAntao', outline=big, floors=rings, hide=[]), ensure_ascii=False, separators=(',', ':')) + '\n'); print('alone:', len(rings), 'pieces,', len(lay), 'triangles,', round(sum(shapely.Polygon(r).area for r in rings), 1), 'm2, outline', round(shapely.Polygon(big).area, 1), 'm2')
def main():
    al = shapely.Polygon(Q.WAYS[Q.ALENTEJO]['p']); street = shapely.Polygon(json.loads((ROOT / 'parts/sao_domingos/place.json').read_text())['outline'])
    own = al.difference(street.buffer(.01)); own = max(getattr(own, 'geoms', [own]), key=lambda g: g.area); assert own.is_valid and own.area > 1525
    tube = shapely.LineString([along(*PASSAGE, -.25), along(*PASSAGE, math.dist(*PASSAGE) + 1.2)]).buffer(PASSAGE_HALF, cap_style=2).difference(street.buffer(.01)); yard = shapely.Polygon(YARD)
    ring = lambda g: [[round(x, 3), round(y, 3)] for x, y in g.exterior.coords[:-1]]
    for f in glob.glob(str(ROOT / 'parts/*/place.json')):
        if f.split('/')[-2] == HERE.name: continue
        o = shapely.Polygon(json.loads(pathlib.Path(f).read_text())['outline']).buffer(0)
        for name, g in (('outline', own), ('passage', tube), ('yard', yard)): assert o.intersection(g).area < .5, (f, name, o.intersection(g).area)
    assert tube.union(yard.buffer(.6)).geom_type == 'Polygon', 'passage does not reach the yard'
    assert shapely.Polygon(Q.WAYS[Q.COLISEU]['p']).contains(shapely.Point(DOME).buffer(DRUM_R - 1.5))
    door = [along(*AL, s, o) for s, o in ((10.04, .62), (10.04, 0), (11.76, 0), (11.76, .62))]      # the two steps before the door: only to walk on
    church = shapely.Polygon(Q.WAYS[Q.CHURCH]['p']); sd = json.loads((ROOT / os.environ.get('SD_PLACE', 'parts/sao_domingos/place.json')).read_text()); poly = lambda l: [shapely.Polygon(q).buffer(0) for q in l]
    spots, apron = leftover(own, tube, yard, church, poly([sd['outline'], *sd.get('hide', [])]), poly([sd['outline'], *sd.get('floors', [])]))
    place = dict(name='Casa do Alentejo', add='addSantoAntao', outline=ring(own), floors=[ring(tube), ring(yard), door, *apron], hide=[ring(tube), ring(yard), [[round(v, 2) for v in p] for p in Q.WAYS[Q.CHURCH]['p'][:-1]], *spots], noCars=[ring(own), ring(tube.union(yard.buffer(.6)))], borders=dict(coliseu=[*CO, .62], alentejo=[*AL, 1.52], tronco=[PASSAGE[0], 2 * PASSAGE_HALF, 2.7]))
    (HERE / 'place.json').write_text(json.dumps(place, ensure_ascii=False, separators=(',', ':')) + '\n')
    # what sao_domingos leaves out once this place stands (NOTES.md, "The line for sao-domingos")
    leave = dict(objects=['coliseu_back', 'coliseu_dome', 'coliseu_inner', 'alentejo_inner', 'alentejo_roof: only behind its ridge, 6 m'], leaves='Casa do Alentejo, entrance at y 10.9 of its front: both dark door leaves', bodies=dict(out=[Q.HOUSE, Q.ALENTEJO], shorter={str(Q.COLISEU): [list(along(*CO, s, -o)) for s, o in ((0, 0), (0, 26), (50.92, 26), (50.92, 0))]}),
        gaps=[dict(what='street door of the Casa do Alentejo', middle=DOOR, wide=1.72), dict(what='passage to the Patio do Tronco, in front 96192098a: upright sides to 2.45 m, then a round arch', middle=PASSAGE[0], wide=2 * PASSAGE_HALF, foot=2.7, top=6.8)])
    (HERE / 'leave_out.json').write_text(json.dumps(leave, ensure_ascii=False, indent=1) + '\n')
    print('door', DOOR, 'foyer', FOYER, 'court turned', round(COURT_TURN, 1), 'outline m2', round(own.area), 'yard m2', round(yard.area)); draw(own, tube, yard)
def draw(own, tube, yard):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    S = Q.S; f, axes = plt.subplots(1, 2, figsize=(17, 13), width_ratios=(1.25, 1)); z = lambda x, y: float(S.at(Q.GROUND, x, y))
    def base(a, x0, x1, y0, y1, step):
        a.imshow(Q.TOP, extent=(S.X0 - .25, S.X1 + .25, S.Y0 - .25, S.Y1 + .25), origin='lower', cmap='gray', vmin=-6, vmax=52)
        for w in Q.WAYS.values():
            if 'building' in w['tags']: a.plot(*np.array(w['p']).T, color='#9fd0e8', lw=.6)
        for n, c, t in (('sao_domingos', '#ffd84a', 'street: sao-domingos'), ('restauradores', '#7ee081', 'Restauradores'), ('lavra', '#ff9f5a', 'Lavra'), ('avenida', '#d9a0ff', 'Avenida')):
            p = json.loads((ROOT / f'parts/{n}/place.json').read_text())['outline']; a.plot(*np.array(p + p[:1]).T, color=c, lw=1.6, label=t)
        a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect('equal'); a.set_xticks(np.arange(x0, x1 + 1, step)); a.set_yticks(np.arange(y0, y1 + 1, step)); a.grid(alpha=.18)
    def fill(a, p, c): a.fill(*np.array(p).T, color=c, alpha=.45, lw=0); a.plot(*np.array(list(p) + [p[0]]).T, color=c, lw=2)
    def say(a, p, t, c='white', dx=0, dy=0): a.annotate(t, p, (p[0] + dx, p[1] + dy), color=c, fontsize=10, ha='center', va='center', bbox=dict(fc='black', alpha=.72, lw=0, pad=2.5), arrowprops=dict(color=c, lw=1.2, arrowstyle='-') if dx or dy else None)
    def level(a, p, s=''): a.plot(*p, 'o', color='red', ms=5, mec='white', mew=.8); a.text(p[0] + .6, p[1] + .5, f'{s}z {z(*p):.1f}', color='white', fontsize=8.5, bbox=dict(fc='#a00000', alpha=.8, lw=0, pad=1.2))
    a = axes[0]; base(a, -100, 75, 205, 425, 25); fill(a, own.exterior.coords[:-1], '#ff4fa0'); fill(a, tube.exterior.coords[:-1], '#ff4fa0'); fill(a, yard.exterior.coords[:-1], '#ff4fa0'); fill(a, STAGE, '#40c8ff'); t = np.linspace(0, math.tau, 13)[:-1]; fill(a, [(DOME[0] + DRUM_R * math.cos(q), DOME[1] + DRUM_R * math.sin(q)) for q in t], '#40c8ff'); a.plot(*np.array(CHURCH).T, color='#40c8ff', lw=5)
    say(a, (30, 238), '1 Casa do Alentejo\nenter: stair, courtyard'); say(a, (37, 333), '2 Coliseu: dome to the laser\ntop z 36.1'); say(a, (50, 295), '3 stage house\nz 30 to 36, new'); say(a, (-13.5, 319), '4 foyer behind\nclosed glass doors', dx=-42, dy=-8); say(a, (14, 268), '5 Sao Luis dos Franceses\nfront, new', dx=30, dy=0); say(a, (-66, 404), '6 Patio do Tronco\ntiled passage, yard', dx=-8, dy=17)
    for p in (DOOR, *FOYER, (-49.5, 399.5), (-60.9, 396.3), (-72, 412), (4.5, 272.5)): level(a, p)
    a.legend(loc='lower left', fontsize=9); a.set_title('Whole place. Pink: enterable. Blue: seen only. Street, fronts, tables stay as they stand', fontsize=11)
    b = axes[1]; base(b, 4, 64, 208, 268, 5); fill(b, own.exterior.coords[:-1], '#ff4fa0')
    d = np.subtract(AL[1], AL[0]) / math.dist(*AL); n = np.array([-d[1], d[0]]); sq = lambda c, h: [tuple(np.add(c, d * i * h + n * j * h)) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    fill(b, sq(COURT, COURT_HALF), '#ffe060'); b.plot(*np.array([DOOR, COURT]).T, color='red', lw=2, ls='--'); fill(b, [(37.5, 256.5), (45.5, 257), (48, 244.5), (40, 241.5)], '#60e0ff'); fill(b, [(30.2, 228.1), (38.1, 230), (40.5, 222.3), (33.5, 219.1)], '#80ff80')
    say(b, COURT, f'Moorish courtyard, floor z {COURT_Z}\nglass pyramid z 17.7 to 20.3'); say(b, (43, 250), 'inner hall, flat roof\nz 15.5: closed'); say(b, (35, 224.5), 'open court\nz 6.5: closed'); level(b, DOOR, 'street door '); say(b, (18, 236), f'{math.dist(DOOR, COURT):.0f} m, about 20 steps up', c='#ffb0b0'); b.set_title('Casa do Alentejo, roofs seen by the laser', fontsize=11)
    plt.tight_layout(); plt.savefig(HERE / 'shots/01-plan.jpg', dpi=95, pil_kwargs=dict(quality=88))
if __name__ == '__main__': alone(ROOT / sys.argv[1]) if '--alone' in sys.argv else main()
