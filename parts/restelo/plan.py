# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Outline, borders and plan picture -> place.json, data/border.json, shots/01-plan.jpg. Needs data/ from study.py.
uv run -q --with numpy --with pillow --with shapely python parts/restelo/plan.py"""
import glob, json, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString, Point, Polygon
P = pathlib.Path(__file__).resolve().parent; ROOT = P.parents[1]
OSM = json.loads((P/'data/osm.json').read_text()); L = np.load(P/'data/laser.npz'); LX, LY = L['x'], L['y']
# clockwise from the monastery's north-east corner; the first five points are its own border, taken over exactly
OUT = [(-5968.021, 164.38), (-5966.36, 156.372), (-5958.022, 123.331), (-5954.1, 107.312)][::-1]
OUT = [(-5954.1, 107.312), (-5958.022, 123.331), (-5966.36, 156.372), (-5968.021, 164.38), (-5976, 164.42), (-5980.5, 191), (-5981, 338), (-5983, 385),      # up the west footway
       (-5999, 416), (-6020, 440), (-6044, 461.5), (-6065, 473.5), (-6085, 480.5), (-6106, 484), (-6150, 484.5),                                          # Avenida do Restelo, south footway
       (-6150, 571), (-6156, 575), (-6156, 755), (-6169, 755), (-6169, 809), (-6143, 811), (-6128, 822), (-6112, 839), (-6085, 846), (-6060, 846), (-5945, 832.5), (-5938, 838), (-5914, 838),      # bank west of the bowl, north street
       (-5914, 800), (-5920, 752), (-5924, 710), (-5928, 667), (-5932, 625), (-5932, 590), (-5926, 583), (-5926, 562),                                    # green strip of the avenue, Rua das Pedreiras
       (-5922.5, 552), (-5923.5, 540.5), (-5926.5, 529), (-5933, 453), (-5939, 398), (-5943.5, 384), (-5943.5, 283.5), (-5943.5, 276.5), (-5943.5, 207.5), (-5928.5, 207.5), (-5928.5, 142.5), (-5941.5, 142.5), (-5936.8, 107.312)]      # backs of the row on the east side
LABELS = [((-6047, 652), 'pitch and track\n27.3'), ((-6047, 760), 'north stand, canopy'), ((-6120, 650), 'west\nstand'), ((-5976, 650), 'east\nstand'), ((-6046, 558), 'low south stand'), ((-6092, 535), 'garden bank\n17 up to 25'), ((-6022, 536), 'car park 23'), ((-5950, 566), 'old petrol\nstation'), ((-6085, 497), 'Avenida do Restelo'),
          ((-5938, 690), 'Avenida da\nIlha da Madeira'), ((-6010, 843), 'Rua Rui Pereira'), ((-6130, 796), 'Rua Pêro da\nCovilhã'), ((-5985, 480), 'open asphalt,\ntrees'), ((-5962, 300), 'Rua dos\nJerónimos'), ((-5930, 480), 'house\nrow'), ((-6060, 140), 'Jerónimos'), ((-6030, 280), 'Casa Pia school\n(simple city)'), ((-6180, 668), 'practice pitch\n(simple city)'), ((-5925, 95), 'Largo (simple city)')]
TEXT = ['Outline 100,700 m², no overlap with any other place.', 'Bowl: 178 m wide, 230 m long, sunk into the old quarry.', 'Canopy round three sides, south end low and open to the river.', 'Blue rings: four light masts, about 50 m high.', 'Year 2022: the supermarket on the south side (opened April 2024) is', 'in map and laser, but left out: car park and garden bank as before.', 'Way up: 31 m of climb from the monastery to the south-east gate.', 'Open ways out: see data/border.json (every street with x, y, z).']
NEW = {1272872175, 1460362550, 1460362551, 1460362552}      # supermarket and petrol station of 2024: in the map and the laser, not in our year 2022
MASTS = [(-6106, 568), (-5984, 572), (-6135.5, 742), (-5966, 754)]
CARPARK = [(-6050, 540), (-6035, 541), (-6020.9, 544.9), (-6005.4, 553.5), (-5995.6, 562.3), (-5986, 556), (-5992, 537), (-6010, 528), (-6050, 526)]      # 2022, from photos 6, 19, 28: east half cars, west half garden bank; edges +-5 m
STATION = [(-6000, 545), (-5975, 566), (-5965, 556), (-5990, 536)]      # petrol station as in photo 19 (2013), +-5 m
def z(p, kind='ground'):
    f = (p[0] - LX[0])/2, (p[1] - LY[0])/2; return float(L[kind][int(round(f[1])), int(round(f[0]))])
area = Polygon(OUT); assert area.is_valid, 'outline crosses itself'
lap = {}
for f in glob.glob(str(ROOT/'parts/*/place.json')):
    d = json.loads(pathlib.Path(f).read_text()); name = pathlib.Path(f).parent.name; o = d.get('outline') or []
    if name in ('restelo', 'vehicles') or len(o) < 3: continue      # the trams' outline is the whole city
    a = Polygon(o).buffer(0).intersection(area).area
    if a > .5: lap[name] = round(a, 1)
assert not lap, lap
ring = LineString(OUT + OUT[:1]); ways = []
for w in OSM['ways']:
    h = w['tags'].get('highway')
    if not h or len(w['pts']) < 2: continue
    c = LineString(w['pts']).intersection(ring)
    for g in getattr(c, 'geoms', [c]):
        if g.is_empty or g.geom_type != 'Point': continue
        ways.append({'id': w['id'], 'kind': h, 'name': w['tags'].get('name', ''), 'x': round(g.x, 1), 'y': round(g.y, 1), 'z': round(z((g.x, g.y)), 1)})
houses = [w for w in OSM['ways'] if 'building' in w['tags'] and w['id'] not in NEW and len(w['pts']) > 3 and area.contains(Polygon(w['pts']).centroid)]
cut = [w['id'] for w in OSM['ways'] if 'building' in w['tags'] and len(w['pts']) > 3 and Polygon(w['pts']).buffer(0).crosses(ring) or 'building' in w['tags'] and len(w['pts']) > 3 and LineString(w['pts']).crosses(ring)]
border = [{'x': round(p.x, 1), 'y': round(p.y, 1), 'z': round(z((p.x, p.y)), 2)} for p in (ring.interpolate(s) for s in np.arange(0, ring.length, 10))]
(P/'place.json').write_text(json.dumps({'name': 'Estádio do Restelo', 'add': 'addRestelo', 'outline': [list(p) for p in OUT], 'hide': [], 'noCars': [], 'files': ['ground/paint']}, ensure_ascii=False, indent=1))
(P/'data/border.json').write_text(json.dumps({'every 10 m': border, 'ways': ways, 'houses inside': [w['id'] for w in houses]}, ensure_ascii=False, indent=0))
if __name__ == '__main__':
    print(round(area.area), 'm2;', len(houses), 'houses inside; cut by the border:', sorted(set(cut)))
    for w in ways: print(w['id'], w['kind'], w['name'], w['x'], w['y'], 'z', w['z'])

    # ---- picture: plan on the left, two sections on the right (true scale)
    K = 2.4; x0, y0, x1, y1 = -6200, 85, -5880, 865; W, H = int((x1-x0)*K), int((y1-y0)*K); SW = 1060
    F = lambda s: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', s); f1, f2, f3 = F(17), F(22), F(34)
    X = lambda p: ((p[0]-x0)*K, (y1-p[1])*K + 60)
    i, j = (LX >= x0) & (LX < x1), (LY >= y0) & (LY < y1); a = L['top'][np.ix_(j, i)][::-1]; gy, gx = np.gradient(a)
    hill = Image.fromarray(np.clip(205 + gx*14 - gy*14, 110, 250).astype('u1')).resize((W, H)).convert('RGB')
    im = Image.new('RGB', (W + SW, H + 60), 'white'); im.paste(hill, (0, 60)); d = ImageDraw.Draw(im, 'RGBA')
    by = {w['id']: w for w in OSM['ways']}
    d.polygon([X(p) for p in OUT], fill=(255, 215, 120, 70))
    wide = {'secondary': 9, 'tertiary': 8, 'residential': 6, 'service': 4, 'footway': 2.5, 'steps': 3}
    for w in OSM['ways']:
        h = w['tags'].get('highway')
        if h in wide and len(w['pts']) > 1: d.line([X(p) for p in w['pts']], fill=(110, 110, 118, 170) if h not in ('footway', 'steps') else (190, 150, 90, 200), width=int(wide[h]*K))
    for w in OSM['ways']:
        if 'building' in w['tags'] and len(w['pts']) > 3 and w['tags']['building'] != 'stadium' and w['id'] != 1266496434 and w['id'] not in NEW: d.polygon([X(p) for p in w['pts']], fill=(196, 110, 84, 230) if w in houses else (175, 175, 175, 220), outline=(90, 60, 50))
    for k, c in ((1266496434, (225, 225, 220)), (1266496435, (225, 225, 220)), (1266496440, (120, 170, 95)), (189595174, (80, 150, 70))): d.polygon([X(p) for p in by[k]['pts']], fill=c, outline=(60, 60, 60))
    d.line([X(p) for p in by[189595174]['pts']], fill='white', width=2)
    d.polygon([X(p) for p in CARPARK], fill=(150, 150, 155), outline=(60, 60, 60)); d.polygon([X(p) for p in STATION], fill=(196, 110, 84), outline=(60, 60, 60))
    J = json.loads((ROOT/'parts/jeronimos/place.json').read_text())['outline']; d.polygon([X(p) for p in J], fill=(120, 140, 220, 90), outline=(60, 80, 180))
    d.line([X(p) for p in OUT + OUT[:1]], fill=(200, 30, 30), width=5)
    for s in np.arange(0, ring.length, 60):
        p = ring.interpolate(s); u = X((p.x, p.y)); d.ellipse([u[0]-4, u[1]-4, u[0]+4, u[1]+4], fill=(200, 30, 30)); t = f'{z((p.x, p.y)):.1f}'; b = d.textbbox((u[0]+7, u[1]-9), t, font=f1); d.rectangle(b, fill=(255, 255, 255, 200)); d.text((u[0]+7, u[1]-9), t, font=f1, fill=(160, 0, 0))
    for p in MASTS: u = X(p); d.ellipse([u[0]-9, u[1]-9, u[0]+9, u[1]+9], outline=(0, 0, 200), width=4)
    def tag(p, t, f=f1):
        u = X(p); b = d.multiline_textbbox(u, t, font=f, anchor='mm', align='center'); d.rectangle([b[0]-4, b[1]-3, b[2]+4, b[3]+3], fill=(255, 255, 255, 215)); d.multiline_text(u, t, font=f, fill='black', anchor='mm', align='center')
    for p, t in LABELS: tag(p, t)
    d.rectangle([W, 0, W + SW, H + 60], fill='white'); d.rectangle([0, 0, W, 59], fill='white')
    def section(top, title, pts, ruler, notes):
        s = np.array(pts, float); n = len(s); zz = np.array([z(q, 'top') for q in s]); gg = np.array([z(q) for q in s]); run = np.r_[0, np.cumsum(np.hypot(*np.diff(s, axis=0).T))]
        k = (SW - 90)/run[-1]; lo = min(gg) - 4; hh = (max(zz) - lo + 6)*k; q = lambda r, v: (W + 60 + r*k, top + 40 + hh - (v - lo)*k)
        d.text((W + 60, top), title, font=f2, fill='black')
        for v in range(int(np.ceil(lo/10)*10), int(max(zz)) + 6, 10): d.line([q(0, v), q(run[-1], v)], fill=(210, 210, 210)); d.text((W + 18, q(0, v)[1]-10), str(v), font=f1, fill=(120, 0, 0))
        d.polygon([q(0, lo)] + [q(r, v) for r, v in zip(run, gg)] + [q(run[-1], lo)], fill=(214, 200, 176)); d.line([q(r, v) for r, v in zip(run, zz)], fill=(30, 30, 30), width=3)
        for r, v, t in notes: d.text(q(r, v), t, font=f1, fill=(0, 0, 160), anchor='mm')
        d.text((W + 60, top + 44 + hh), ruler, font=f1, fill='black'); return top + 80 + hh
    e = section(80, 'Section west to east, y 650 (laser: line = top, brown = ground)', [(v, 650) for v in range(-6170, -5899, 2)], 'true scale; from x -6170 (left) to x -5900 (right)', ((48, 49, 'canopy 41.7 to 44.4'), (122, 32, 'pitch 27.3'), (200, 49, 'canopy'), (238, 50, 'avenue 36.8')))
    e = section(e + 20, 'Section south to north, x -6047', [(-6047, v) for v in range(480, 851, 2)], 'true scale; from y 480 (left) to y 850 (right)', ((28, 24, '17'), (46, 36, 'new shop, not built'), (108, 23, 'low south stand 29.8'), (180, 32, 'pitch 27.3'), (285, 50, 'canopy 41.6 to 44.2'), (345, 61, 'north street 54')))
    way = []
    for k in (628602438, 683148995, 579066978, 1272872178, 579066979, 686200702, 1173254082, 1173254084, 1173248849):
        q = by[k]['pts']; way += q if q[0][1] < q[-1][1] else q[::-1]      # the map draws one-way lanes downhill
    line = LineString(way); up = [(line.interpolate(s).x, line.interpolate(s).y) for s in np.arange(12, line.length, 4)]
    e = section(e + 20, 'The way up: Rua dos Jerónimos and Avenida da Ilha da Madeira', up, 'true scale; from y 107 at the monastery (left) to y 787 at the north-east corner (right)', ())
    y = e + 20; d.text((W + 60, y), 'Estádio do Restelo, plan', font=f3, fill='black'); y += 50
    for t in TEXT: d.text((W + 60, y), t, font=f2, fill='black'); y += 31
    d.text((12, 14), 'North is up (+y of the project). Red: our outline with ground heights (z = above sea - 10.3). Blue: Jerónimos.', font=f1, fill='black')
    im.save(P/'shots/01-plan.jpg', quality=88); print('picture', im.size)
