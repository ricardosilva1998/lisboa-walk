# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua do Crucifixo: which ground and houses are ours, and the floor -> place.json, data/outline.json, cache/floors.npz.   $U parts/crucifixo/place.py
$U = uv run -q --with numpy --with shapely --with scipy --with pillow python.   The floor is the simple city's own surface (streets, kerbs, slopes), so the border has no step; kerb stones, rails, crossings and real stairs lie on it. Tools: parts/alfama/simple.py, lines.py."""
import json, pathlib, sys
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path[:0] = [str(H), str(R / 'parts/alfama')]; sys.dont_write_bytecode = True
import study, simple, lines
MID = [(-81.5, -496), (-81.4, -345), (-79, -322), (-75.5, -290), (-74, -254)]      # middle of the street
CX = lambda y: np.interp(y, [p[1] for p in MID], [p[0] for p in MID])
MOUTHS = [box(-90, -424, -73, -413.5), box(-80, -344, -73, -332.5)]      # Rua de Sao Nicolau, Rua da Vitoria: the cross streets themselves are the west session's
LANE = Polygon([(-84, -346.2), (-117.2, -344.55), (-117.2, -349.2), (-101, -350.1), (-84, -350.9)])      # the steps up to Rua Nova do Almada, between Armazens do Chiado and the metro house: 32 m, 8 m up
SEEN = unary_union([LANE, LineString([(-73, -258), (-42, -258)]).buffer(5), LineString([(-41, -258), (-45.5, -500)]).buffer(5.5), LineString(MID).buffer(7, cap_style='flat'), LineString([(-100, -418.5), (-60, -418.5)]).buffer(5.5), LineString([(-80, -338), (-60, -338)]).buffer(5.5), LineString([(-101, -499.8), (-48, -499.8)]).buffer(5.5)])      # streets a walker stands in: only fronts that look onto these become real ones
OTHERS = unary_union([Polygon(json.loads((R / f'parts/{p}/place.json').read_text())['outline']).buffer(0) for p in ('chiado', 'carmo_streets')])
KEEP = {'w96321698'}      # Armazens do Chiado: the Chiado session's
def feet(): return {k: (unary_union([p for p in map(Polygon, T[:, :, :2]) if p.area > .01]).buffer(.02), T, c) for k, (T, c, f) in simple.houses().items()}
def choose(F):
    line = LineString(MID); near = line.buffer(7.5, cap_style='flat'); street = unary_union([line.buffer(5.2, cap_style='flat'), *MOUTHS, LANE]); mid = {k: v[1].reshape(-1, 3)[:, :2].mean(0) for k, v in F.items()}
    mine = {k for k, (g, *_) in F.items() if k not in KEEP and not g.is_empty and g.intersection(near).area > min(8, .2*g.area) and not OTHERS.contains(Point(mid[k]))}
    o = unary_union([street] + [F[k][0].buffer(.5, join_style='mitre') for k in mine]).buffer(2.5, join_style='mitre').buffer(-2.5, join_style='mitre').intersection(box(-135, -494.6, -40, -254)).difference(OTHERS.buffer(.02, join_style='mitre')); o = Polygon(max(getattr(o, 'geoms', [o]), key=lambda g: g.area).exterior).simplify(.25)
    mine |= {k for k in F if k not in KEEP and o.contains(Point(mid[k]))}; return o, mine, [k for k in sorted(mine) if not o.contains(Point(mid[k]))]
KIND = dict(asphalt='asphalt', sett='sett', tram='sett', lane='sett', tram_up='sett', pavement='cubes', square='cubes', path='cubes', block='cubes', steps='cubes', stone='kerb', green='cubes'); SIZE = dict(asphalt=4, sett=4, cubes=3, kerb=1.2, white=3, steel=1, groove=1, step=2.4)
def split(T, K, most=3.):
    while True:
        L = np.linalg.norm(T[:, [1, 2, 0], :2] - T[:, :, :2], axis=2); k = L.argmax(1); m = L.max(1) > most
        if not m.any(): return T, K
        t = T[m]; i = np.arange(len(t)); a, b, c = t[i, k[m]], t[i, (k[m] + 1) % 3], t[i, (k[m] + 2) % 3]; h = (a + b)/2; T = np.concatenate([T[~m], np.stack([a, h, c], 1), np.stack([h, b, c], 1)]); K = np.concatenate([K[~m], K[m], K[m]])
def clip(o, T, K):
    """The city's ground cut exactly along our outline: whole triangles left gaps in the mouths of the cross streets."""
    P = shapely.polygons(T[:, :, :2]); flat = shapely.area(P) > 1e-6; hit = flat & shapely.intersects(P, o); whole = hit & shapely.contains(o, P); up = ~flat & shapely.contains_xy(o, *T.mean(1)[:, :2].T); out, kind = [T[whole | up]], [K[whole | up]]
    for i in np.flatnonzero(hit & ~whole):
        a, b, c = T[i]; M = np.linalg.inv(np.array([b[:2] - a[:2], c[:2] - a[:2]]).T)
        for g in getattr(shapely.constrained_delaunay_triangles(P[i].intersection(o)), 'geoms', []):
            q = np.array(g.exterior.coords)[:3]; w = (q - a[:2]) @ M.T; out.append(np.c_[q, a[2] + w @ [b[2] - a[2], c[2] - a[2]]][None]); kind.append(K[i:i + 1])
    T, K = np.concatenate(out), np.concatenate(kind); print('floor covers', round(shapely.union_all(shapely.polygons(T[:, :, :2])).area), 'of', round(o.area), 'm2'); return T, K
sys.path.append(str(R / 'parts/baixa_cross')); from rim import rim      # upright edges on that strip: Conceição's road lies 5 cm lower and one saw through under our floor
def skirt(o, G):
    """A strip 6 cm wide under the edge of our floor, 2.2 cm lower (floors of neighbours differ by up to 1 cm): outlines keep 2 cm from each other, and light shone through that slit."""
    T, K = clip(o.buffer(.06, join_style='mitre').difference(o), *G); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; T = T[lie].copy(); T[:, :, 2] -= .022; down = n[lie][:, 2] < 0; T[down] = T[down][:, ::-1]; return T, np.array([KIND[k] for k in K[lie]])
def main():
    F = feet(); o, mine, odd = choose(F); print('outline', round(o.area), 'm2,', len(o.exterior.coords), 'corners,', len(mine), 'houses, middle outside:', odd)
    d = dict(outline=[[round(x, 2), round(y, 2)] for x, y in o.exterior.coords[:-1]], houses=sorted(mine)); (H / 'data/outline.json').write_text(json.dumps(d))
    (H / 'place.json').write_text(json.dumps(dict(name='Rua do Crucifixo', add='addCrucifixo', outline=d['outline'], hide=[[[round(x, 1), round(y, 1)] for x, y in F[k][0].convex_hull.exterior.coords[:-1]] for k in odd], noCars=[])) + '\n')
    under = unary_union([LineString(p).buffer(w/2 - .1, cap_style='flat') for p, w in STAIRS]).difference(unary_union([Point(q).buffer(.4) for p, _ in STAIRS for q in (p[0], p[-1])]))      # the city's slope stuck out of the treads: 20 cm lower under the stairs
    G = simple.ground(); (T, K), (t, k) = clip(o.difference(under), *G), clip(under, *G); T, K = np.concatenate([T, t]), np.concatenate([K, k]); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lie = np.abs(n[:, 2]) > .3*np.linalg.norm(n, axis=1) + 1e-9; down = lie & (n[:, 2] < 0); T[down] = T[down][:, ::-1]
    S, Q = split(T[lie], K[lie]); G = np.array([KIND[k] for k in Q]); out, mat, uv = [S, T[~lie]], [G, np.full((~lie).sum(), 'kerb')], [S[:, :, :2], np.stack([T[~lie][:, :, 0] + T[~lie][:, :, 1], T[~lie][:, :, 2]], -1)]
    def add(t, m, u): t = np.asarray(t, float); u = np.asarray(u, float); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 2] < -1e-9; t[n], u[n] = t[n][:, ::-1], u[n][:, ::-1]; out.append(t); mat.append(np.full(len(t), m)); uv.append(u)
    street = lines.Height(S); D = json.loads((H / 'data/osm.json').read_text()); lines.rails(o, street, D, add); lines.kerbs(S, np.where(G == 'asphalt', 'sett', G), add, street)
    t, k = rim(o, *skirt(o, simple.ground())); out.append(t); mat.append(k); uv.append(t[:, :, :2])
    lines.stairs([(p, None, w) for p, w in STAIRS], street, add, even_rise=True)      # the stairs take their heights from the slope: lower it only now
    out[0] = S.copy(); out[0][shapely.contains_xy(under, *S.mean(1)[:, :2].T), :, 2] -= .2
    for (x, y), L in ZEBRA:      # white bars along the street, side by side across it
        for k in range(int(L)): P, s = lines.even([(x - L/2 + .5 + k, y - 1.6), (x - L/2 + .5 + k, y + 1.6)], .8); add(*(lambda t, u: (t, 'white', u))(*lines.ribbon(P, s, -.25, .25, street, lines.LIFT)))
    T, M, U = np.concatenate(out), np.concatenate(mat), np.concatenate(uv)/np.array([SIZE[k] for k in np.concatenate(mat)])[:, None, None]; np.savez_compressed(H / 'cache/floors.npz', T=T.astype('f4'), M=M, uv=U.astype('f4')); print(len(T), {k: int((M == k).sum()) for k in np.unique(M)})
    from PIL import Image, ImageDraw
    s = 5; im = Image.new('RGB', (105*s, 260*s), 'white'); dr = ImageDraw.Draw(im); P = lambda q: [((x + 130)*s, (-245 - y)*s) for x, y in q]; col = dict(asphalt='#5a5a60', sett='#8a8078', cubes='#d8d0c0', kerb='#a09a90', white='#ffffff', steel='#3030c0', groove='#202020', step='#e08840')
    for t, k in zip(T, M): dr.polygon(P(t[:, :2]), fill=col[k])
    for k in mine: [dr.polygon(P(g.exterior.coords), fill='#ead0a8', outline='#604020') for g in getattr(F[k][0], 'geoms', [F[k][0]])]
    dr.line(P(o.exterior.coords), fill='red', width=3); im.save(H / 'cache/place.png')
STAIRS = [([(-84.2, -348.55), (-117.2, -346.9)], 4.8)]
ZEBRA = []
if __name__ == '__main__': main()
