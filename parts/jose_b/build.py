# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua de Sao Jose, north piece: ground, house list and own things -> floor.glb (walked, light), part.glb (near), place.json, data/houses.json, data/spots.json.
uv run -q --with numpy --with "shapely>=2.1" --with pillow --with triangle python parts/jose_b/build.py        a few seconds, no Blender, no queue
Ground: the simple city's own height along the middle of the street (within 5 cm of the laser table in docs/study/test/jose_two.md), so both ends meet it; kerbs and paving are ours."""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path[:0] = [str(H), str(R / 'tools')]; sys.dont_write_bytecode = True
import guard
import numpy as np, shapely, triangle
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import city as jose_city, houses as jose_houses, things as jose_things
src = (R / 'parts/crucifixo/glb.py').read_text(); G = dict(np=np, json=json, struct=__import__('struct'), TEX=R / 'parts/figueira/tex_ground'); exec(compile(src[src.index('def noise('):src.index('def main(')], 'glb.py', 'exec'), G); Glb, noise = G['Glb'], G['noise']
TEX = R / 'parts/alfama/tex'
MID = np.array([(-136.6, 716.7), (-139.8, 723.9), (-141.8, 728.4), (-143.9, 733.), (-146., 737.5), (-148.1, 742.1), (-150.1, 746.6), (-152.2, 751.2), (-154.2, 755.8), (-156.2, 760.4), (-157.7, 765.1), (-159.2, 769.9), (-160.8, 774.6), (-162.3, 779.4), (-163.6, 784.2), (-164.4, 789.1), (-165.2, 794.1), (-166.1, 799.), (-166.9, 803.9), (-167.7, 808.9), (-169.15, 818.7)])      # table "Ground and width": middle of the street every 5 m, one point more at each end, beyond the border
ALONG = np.r_[-8., np.arange(0, 95, 5.), 100.]
# kerb edges, metres left (-) and right (+) of the middle. Both ends: where the simple city has its kerb; between: pavements 1.0 to 1.4 m (photos 07, 08, 09), the parked row on the west side (06, 07)
KW = [(-8, -1.82), (0, -1.82), (4, -2.95), (30, -2.95), (38, -2.35), (46, -2.2), (60, -2.45), (72, -2.4), (87, -1.95), (90, -1.86), (100, -1.86)]
KE = [(-8, 1.78), (4.6, 1.78), (7.5, 2.3), (30, 2.45), (37, 2.2), (43, 1.05), (48, .62), (62, .62), (72, 1.0), (86, 1.6), (90, 1.78), (100, 1.78)]
L0, LD = np.array([-153.2, 760.95]), np.array([.8505, .526])       # Rua do Carriao: the middle between its two corner houses, and its way up
LANE = [(-9, 0), (-1.6, 0), (-.6, .06), (.3, .2), (1, .33), (2, .52), (3, .72), (7, 1.62), (11.6, 2.565), (20, 4.4)]      # how far it has climbed, metres from the corners: laser at 5, 10, 15 m, the simple city at our border
KERB, PAVE, STONE = .125, .112, .19
FRONT_W = [(-144.42, 722.54), (-144.1, 721.9), (-150.8, 737.6), (-156.25, 750.5), (-160.9, 763.2), (-163.7, 772.5), (-167., 782.3), (-168.3, 791.9), (-171.1, 811.6)]
FRONT_E = [(-138.7, 729.9), (-142.9, 740.3), (-145.2, 745.1), (-149.6, 754.2), (-152.2, 759.6), (-140.06, 767.1)]
FRONT_E2 = [(-146.92, 766.81), (-154.2, 762.3), (-156.9, 767.8), (-161.3, 781.4), (-162.3, 788.6), (-165.4, 811.6)]
OUT = Polygon(jose_city.OUT); ENDS = shapely.MultiLineString([[(-143.51, 722.19), (-136.4, 725.42)], [(-170.48, 811.86), (-165.54, 812.69)], [(-144.13, 768.57), (-143.07, 765.24)]])
mid = LineString(MID); T0, K0 = jose_city.tiles(); n0 = np.cross(T0[:, 1] - T0[:, 0], T0[:, 2] - T0[:, 0]); FLATS = np.abs(n0[:, 2]) > .5*np.linalg.norm(n0, axis=1)
class City:      # height of the simple city's ground, its highest triangle
    T = T0[FLATS]; P = shapely.polygons(T[:, :, :2]); tree = shapely.STRtree(P); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a, b = -n[:, 0]/n[:, 2], -n[:, 1]/n[:, 2]
    def __call__(s, q):
        q = np.atleast_2d(q); i, j = s.tree.query(shapely.points(q), predicate='intersects'); z = np.full(len(q), np.nan); np.fmax.at(z, i, s.T[j, 0, 2] + s.a[j]*(q[i, 0] - s.T[j, 0, 0]) + s.b[j]*(q[i, 1] - s.T[j, 0, 1])); return z
town = City()
def place(q):      # metres along the street and to its right
    q = np.atleast_2d(np.asarray(q, float)); s = shapely.line_locate_point(mid, shapely.points(q)); a, b = (shapely.get_coordinates(shapely.line_interpolate_point(mid, np.clip(s + d, 0, mid.length))) for d in (-.3, .3)); t = b - a; t /= np.hypot(*t.T)[:, None]; m = shapely.get_coordinates(shapely.line_interpolate_point(mid, s)); d = q - m
    S = shapely.line_locate_point(mid, shapely.points(MID)); return np.interp(s, S, ALONG), d[:, 0]*t[:, 1] - d[:, 1]*t[:, 0]
def at(along, off):      # back again
    S = shapely.line_locate_point(mid, shapely.points(MID)); s = np.interp(along, ALONG, S); a, b = (shapely.get_coordinates(shapely.line_interpolate_point(mid, np.clip(s + d, 0, mid.length))) for d in (-1.2, 1.2)); t = b - a; t /= np.hypot(*t.T)[:, None]; return shapely.get_coordinates(shapely.line_interpolate_point(mid, s)) + np.c_[t[:, 1], -t[:, 0]]*np.asarray(off)[:, None]
SS = np.arange(-6., 98., .5); _z = town(at(SS, 0*SS)); ZS = np.interp(SS, SS[np.isfinite(_z)], _z[np.isfinite(_z)])
def road(q):      # the roadway's surface, also under pavements
    q = np.atleast_2d(np.asarray(q, float)); s, o = place(q); z = np.interp(s, SS, ZS) + .02*np.clip(1 - (o/2.4)**2, 0, 1)*np.clip(np.minimum(s - 1, 90 - s)/4, 0, 1); d = q - L0; u, v = d @ LD, np.abs(d[:, 0]*LD[1] - d[:, 1]*LD[0])
    w = 1 - np.clip((v - 1.8)/1.6, 0, 1); w = w*w*(3 - 2*w); base = np.where(u > 0, np.interp(40.3, SS, ZS) + .02, z); k = np.clip((u + 1)/1.5, 0, 1); return np.where((u > -2.5) & (v < 3.6) & (o > 0), z*(1 - k*w) + base*k*w + w*np.interp(u, *zip(*LANE)), z)
def low(q): d = np.atleast_2d(q) - L0; return np.clip((11.3 - d @ LD)/2.6, 0, 1)*np.where(np.abs(d[:, 0]*LD[1] - d[:, 1]*LD[0]) < 3, 1, 1.)      # kerb and pavement run out before the border in the lane: the simple city has none there
def lanes(q): d = np.atleast_2d(q) - L0; return np.where((d @ LD > -1) & (np.abs(d[:, 0]*LD[1] - d[:, 1]*LD[0]) < 3.6), low(q), 1.)
def pave(q): return road(q) + .004 + (PAVE - .004)*lanes(q)
def ribbon(off0, off1, s0=-8., s1=100., step=1.): s = np.arange(s0, s1 + .01, step); return Polygon(np.r_[at(s, np.interp(s, *zip(*off0))), at(s, np.interp(s, *zip(*off1)))[::-1]]).buffer(0)
def meet(f):      # within a metre of the border: the height of the simple city beyond it, where that is the same surface
    def g(q):
        z, t = f(q), town(q); w = np.clip(1.2 - shapely.distance(ENDS, shapely.points(np.atleast_2d(q))), 0, 1); return np.where(np.abs(t - z) < .09, z + (np.nan_to_num(t) - z)*w, z)
    return g
def mesh(poly, area=.7, edge=1.):      # triangles of a polygon with its rim cut every metre
    out = []
    for g in shapely.get_parts(shapely.set_precision(poly, .001)):
        if g.geom_type != 'Polygon' or g.area < .002: continue
        V, S, holes = [], [], []
        for r in (g.exterior, *g.interiors):
            c = shapely.get_coordinates(shapely.segmentize(r, edge))[:-1]; i = len(V); V += c.tolist(); S += [(i + k, i + (k + 1) % len(c)) for k in range(len(c))]
        for r in g.interiors: holes.append(shapely.get_coordinates(Polygon(r).representative_point())[0].tolist())
        d = dict(vertices=np.array(V), segments=np.array(S)); d.update(holes=np.array(holes)) if holes else None; t = triangle.triangulate(d, f'pqYa{area}'); out.append(t['vertices'][t['triangles']])
    return np.concatenate(out) if out else np.zeros((0, 3, 2))
def lift(t, f): return np.concatenate([t, f(t.reshape(-1, 2)).reshape(-1, 3, 1)], 2)
def main():
    inside = Polygon([(-136.4, 725.42), (-143.4, 722.0), *FRONT_W, (-171.3, 813.4), (-165.0, 813.4), *FRONT_E2[::-1], (-144.13, 768.57), (-143.07, 765.24), *FRONT_E[::-1], (-136.6, 725.9)]).buffer(0)
    street = inside.buffer(.32, join_style='mitre').intersection(OUT)
    carriage = ribbon(KW, KE); lane = LineString([L0 - LD*3.2, L0 + LD*13]).buffer(1.02, cap_style='flat'); allroad = carriage.union(lane).buffer(.9).buffer(-.9)
    r = allroad.intersection(street); mouth = allroad.difference(carriage.buffer(.02)).intersection(street)
    stones = allroad.buffer(STONE).difference(allroad).intersection(street); paved = street.difference(allroad.buffer(STONE - .06))
    P = {}
    def add(kind, t, uv=None, w=1.): P.setdefault(kind, []).append((t, uv if uv is not None else t[:, :, :2], np.broadcast_to(np.asarray(w, float), (len(t), 3, 3))))
    # setts in rows across the street: u across, v along; in the lane its own direction
    for g, inlane in ((r.difference(mouth), False), (mouth, True)):
        t = mesh(g.union(g.buffer(.06).intersection(stones)) if not inlane else g.buffer(.06).intersection(allroad.buffer(.06)).intersection(street).difference(carriage), .7); q = t.reshape(-1, 2)
        if inlane: d = q - L0; uv = np.c_[d[:, 0]*LD[1] - d[:, 1]*LD[0], d @ LD]
        else: s, o = place(q); uv = np.c_[o, s]
        add('sett', lift(t, meet(road)), uv.reshape(-1, 3, 2)/3.5)
    t = mesh(paved, .7); add('cubes', lift(t, meet(pave)), slant(t)/2.7)
    kerbs(allroad, street, add)
    # a release cuts the simple city along OUT: inside it nothing is left, outside it nothing is lost. Its ground under our houses comes back here
    tri = shapely.polygons(T0[:, :, :2]); inn = FLATS & (shapely.area(shapely.intersection(tri, OUT)) > 1e-4); lost = unary_union(tri[inn & (K0 == 'sett')]); inn &= ~((K0 == 'stone') & (shapely.area(shapely.intersection(tri, lost)) > .8*shapely.area(tri)))      # a loose kerb triangle lies in a road triangle: once is enough
    F = jose_things.Face('W3'); rooms = Polygon([F(y, 0, o)[:2] for y, o in ((.7, 0), (11.4, 0), (11.4, -5.3), (.7, -5.3))])      # behind the open ground floor of 149-159
    slit = Polygon([(-138.69, 729.9), (-136.5, 725.7), (-138.5, 724.6), (-139.9, 728.9)])      # before no. 110
    for k, w0 in WHERE.items():
        s = np.flatnonzero(inn & (K0 == k)); cut = shapely.intersection(tri[s], OUT.difference(street.union(rooms)))
        for w, part in ((w0, cut), ) if k != 'block' else ((w0, shapely.difference(cut, slit)), ('cubes', shapely.intersection(cut, slit))):
            for i, q in zip(s, part):
                for h in shapely.get_parts(q):
                    if h.geom_type != 'Polygon' or h.area < 1e-4: continue
                    for g in shapely.get_parts(shapely.constrained_delaunay_triangles(h)): p = shapely.get_coordinates(g)[:3]; n = n0[i]; z = T0[i, 0, 2] - ((p - T0[i, 0, :2]) @ n[:2])/n[2]; add(w, np.c_[p, z][None], slant(p[None])/2.7 if w == 'cubes' else p[None]/3.5, TONE.get(k, 1.) if w == 'plain' else 1.)
    under = street.buffer(.05).difference(street.buffer(-.02)).union(ENDS.buffer(.35)).intersection(inside.buffer(.4)); t = mesh(under.buffer(.01).intersection(OUT.buffer(.1)), .5); add('plain', lift(t, lambda q: np.fmin(np.nan_to_num(town(q), nan=99.), road(q)) - .03), w=.02)      # a hand's breadth under the border: no light through a slit
    f = H / 'data/roofs.json'
    if f.exists():      # make.py's outlines have corners that stand out into the street: their party walls were pillars before the fronts
        R_ = json.loads(f.read_text())
        for r in R_:
            ends = np.array([e for k in jose_houses.FRONTS.values() for e in (k['a'], k['b'])]); ring = [ends[np.argmin(np.hypot(*(ends - c).T))].tolist() if inside.buffer(-.02).contains(Point(c)) else c for c in r['ring']]; keep = [i for i, c in enumerate(ring) if np.hypot(*np.subtract(c, ring[(i + 1) % len(ring)])) > .03]
            r['ring'], r['sides'] = [ring[i] for i in keep], ''.join(r['sides'][i] for i in keep)
            if r['fronts'] == ['jose_E3']: r['ring'], r['sides'] = [[-149.6, 754.2], [-145.2, 745.1], [-136.47, 750.04], [-138.5, 754.6], [-141., 759.2]], 'eppbp'      # two plots behind one front (126-132): the map's outline is only the southern one, its side wall stood in door 130
        f.write_text('[' + ',\n'.join(json.dumps(r) for r in R_) + ']\n')
    glb(P); jose_things.build(Glb, lambda q: pave(q), lambda q: road(q), at)
    rows = jose_houses.rows(lambda q: pave(np.array(q))); (H / 'data/houses.json').write_text('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False) for r in rows) + '\n]\n')
    (H / 'place.json').write_text(json.dumps(dict(name='Rua de São José', add='addJoseB', outline=jose_city.OUT, noCars=[]), ensure_ascii=False) + '\n')
    line = lambda o, a, b: [[round(float(v), 2) for v in p] for p in at(np.arange(a, b, 1. if b > a else -1.), np.interp(np.arange(a, b, 1. if b > a else -1.), *zip(*o)))]
    P0 = lambda k, y, z, o: [round(float(v), 3) for v in jose_things.Face(k)(y, z, o)]; E4n = jose_things.Face('E4n'); face = lambda k: [round(float(v), 4) for v in jose_things.Face(k).n]; turn = lambda k: round(float(np.arctan2(-jose_things.Face(k).u[0], jose_things.Face(k).u[1])), 3)
    lines = [dict(line=line(KW, 31., 1.), full=.95, vans=0, bikes=0, ends=1.2, seed=4, signs=[dict(at=1.2, kind='parking')]), dict(line=line(KW, 44., 32.), cars=False, ends=0, bollards=2.4, signs=[]), dict(line=line(KW, 90., 46.), cars=False, ends=3, bollards=2.6, signs=[], bins=[dict(at=33., n=1, kind='wheelie')])]
    names = [dict(at=P0('W3', 11.1, 3.5, .075), face=face('W3'), text='RUA DE|SÃO JOSÉ'), dict(at=P0('E5s', .6, 2.75, .075), face=face('E5s'), text='RUA DO|CARRIÃO')]
    (H / 'data/spots.json').write_text(json.dumps(dict(lines=lines, names=names, spots=[['lamp', *P0('E4n', E4n.L - 3.6, 4.6, 0), turn('E4n')]]), ensure_ascii=False) + '\n')
    see = lambda s, o, t, q: [[*(round(float(v), 2) for v in at(np.array([s]), np.array([o]))[0]), round(float(road(at(np.array([s]), np.array([o])))[0]) + 1.65, 2)] for s, o in ((s, o), (t, q))]; (H / 'data/way.json').write_text(json.dumps([see(s, .2, s + 14*d, .2) for d in (1, -1) for s in range(1, 92, 15)]) + '\n')
_lin = lambda h: np.array([(lambda c: c/12.92 if c < .04 else ((c + .055)/1.055)**2.4)(int(h[i:i + 2], 16)/255) for i in (0, 2, 4)])
WHERE = dict(asphalt='plain', sett='sett', lane='sett', steps='plain', pavement='cubes', stone='kerb', block='plain', square='plain', path='plain', green='plain'); TONE = {k: _lin(h) for k, h in dict(asphalt='7d7870', steps='b9b0a0', stone='9a9386', block='b09f84', square='d6cebd', path='b8a98c', green='74904f').items()}      # colours of far/tiles.js
def slant(t): s, o = place(t.reshape(-1, 2)); return np.c_[o + s, s - o].reshape(-1, 3, 2)/2**.5      # small stones laid diagonally to the kerb (jose-08, 09)
def kerbs(allroad, street, add):      # single stones of about a metre with a joint, each with its own tone
    rng = np.random.default_rng(3); rims = shapely.get_parts(shapely.line_merge(allroad.exterior.intersection(street.buffer(.01))))
    for l in rims:
        if l.length < .4: continue
        s = 0
        while s < l.length - .05:
            long = min(rng.uniform(.75, 1.25), l.length - s); long = l.length - s if l.length - s - long < .3 else long; k = max(2, int(np.ceil(long/.5)) + 1); q = np.linspace(s, s + long, k); a = shapely.get_coordinates(shapely.line_interpolate_point(l, q)); e = shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(q + .05, 0, l.length))) - shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(q - .05, 0, l.length))); e /= np.hypot(*e.T)[:, None]; o = np.c_[e[:, 1], -e[:, 0]]
            if shapely.contains_xy(allroad, *(a[k//2] + o[k//2]*.05)): o = -o
            tone = rng.uniform(-.004, .004); top = lambda q: road(q) + .004 + (KERB - .004)*lanes(q) + tone; b_ = a + o*.12; h = top(a) + meet(top)(b_) - top(b_); w = rng.uniform(.82, 1.04); foot = road(a) - .05
            prof = [(0, foot), (.0, h - .02), (.02, h), (STONE, h), (STONE, h - .06)]; lines = [np.c_[a + o*d, z] for d, z in prof]; v = np.r_[0, np.cumsum([np.hypot(prof[i + 1][0] - prof[i][0], float(np.mean(prof[i + 1][1] - prof[i][1]))) for i in range(4)])]; left = np.cross(np.r_[e[0], 0], np.r_[o[0], 0])[2] > 0; t, uv = [], []; u0 = rng.uniform(0, 5)
            for i in range(4):
                for j in range(k - 1): p = [lines[i][j], lines[i][j + 1], lines[i + 1][j + 1], lines[i + 1][j]]; c = [(u0 + q[j] - s, v[i]), (u0 + q[j + 1] - s, v[i]), (u0 + q[j + 1] - s, v[i + 1]), (u0 + q[j] - s, v[i + 1])]; f = (0, 1, 2), (0, 2, 3); f = f if left else [m[::-1] for m in f]; t += [[p[x] for x in m] for m in f]; uv += [[c[x] for x in m] for m in f]
            for j in (0, k - 1): p = [m[j] for m in lines[:4]]; f = [(0, 1, 2), (0, 2, 3)]; f += [m[::-1] for m in f]; t += [[p[x] for x in m] for m in f]; uv += [[(0, 0)]*3]*4
            add('kerb', np.array(t, float), np.array(uv, float)/1.6, w)
            if s: b = [a[0] + e[0]*d for d in (-.006, .006)]; j = [np.r_[c + o[0]*k, h[0] + z] for k, z in ((-.003, -.13), (-.003, .003), (STONE - .01, .003)) for c in b]; f = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)]; add('plain', np.array([[j[x] for x in (m if left else m[::-1])] for m in f]), w=.05)      # the joint
            s += long
#        material, picture, roughness, tint over the picture, plain colour from far
M = dict(sett=('sett', (TEX / 'sett_c', TEX / 'sett_n'), .9, np.array((.88, .80, .70)), (.125, .112, .098)), cubes=('calcada', (H / 'tex/cubes_c', TEX / 'cubes_n'), .88, .97, (.47, .42, .34)), kerb=('calcada_kerb', (R / 'parts/calcada_square/tex/kerb_color', R / 'parts/calcada_square/tex/kerb_normal'), .85, np.array((1., .94, .85)), (.44, .40, .34)), plain=('calcada_plain', None, .95, 1., 1))
def paler():      # the kit's small limestone, lighter and warmer: photos 08 and 09 show nearly white stones
    from PIL import Image
    a = np.asarray(Image.open(TEX / 'cubes_c.webp').convert('RGB').resize((1024, 1024)), float)/255; a = np.clip(.5 + (a - .5)*.95 + .1, 0, 1)*(1.06, .99, .93); (H / 'tex').mkdir(exist_ok=True); Image.fromarray((np.clip(a, 0, 1)*255).astype('u1')).save(H / 'tex/cubes_c.webp', quality=85)
def glb(P):
    paler()
    near, far = Glb(), Glb()
    for k, l in P.items():
        t, uv, w = (np.concatenate(v) for v in zip(*l)); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); turn = (n[:, 2] < 0) & (k != 'kerb'); t[turn], uv[turn] = t[turn][:, ::-1], uv[turn][:, ::-1]
        name, tex, rough, tint, flat = M[k]; q = t[:, :, :2].reshape(-1, 2); w = w*np.clip(1 + .05*noise(q, 9, 3) + .04*noise(q, 2.7, 4), .8, 1.15).reshape(-1, 3, 1); smooth = k in ('sett', 'cubes')
        near.mesh('jose_' + name, t, w*tint if tex else w*(flat if k != 'plain' else 1), 'jose_floor_' + name, rough, uv if tex else None, None, smooth)
        if tex: near.J['materials'][-1].update(normalTexture=dict(index=near.picture(str(tex[1])))); near.J['materials'][-1]['pbrMetallicRoughness']['baseColorTexture'] = dict(index=near.picture(str(tex[0])))
        far.mesh('jose_far_' + name, t, w*(flat if k != 'plain' else 1), 'jose_floor_' + name, rough, smooth=smooth); print(k, len(t), 'triangles')
    near.save(H / 'part.glb'); far.save(H / 'floor.glb'); print(*(f'{f} {(H / f).stat().st_size/1e6:.2f} MB' for f in ('part.glb', 'floor.glb')))
if __name__ == '__main__': main()
