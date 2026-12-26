# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city round the piece, read from its own tiles (far/): ground triangles with kinds, houses. Used by build.py.   uv run -q --with numpy --with shapely --with pillow python parts/jose_b/city.py: picture cache/city.png"""
import gzip, json, pathlib, struct
import numpy as np
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; FAR = R / 'far'
OUT = [[-173.02,760.15],[-180.18,758.36],[-185.04,778.88],[-189.24,808.43],[-170.44,811.66],[-170.48,811.86],[-170.35,811.93],[-169.65,812.05],[-169.5,812.03],[-165.54,812.69],[-165.39,811.61],[-156.41,812.58],[-156.67,814.24],[-153.24,814.66],[-150.06,798.6],[-147.86,799.13],[-146.62,793.15],[-148.11,792.65],[-146.67,786.62],[-143.45,787.75],[-142.88,786.23],[-144.55,785.84],[-142.8,779.45],[-140.96,780.44],[-140.4,779.3],[-145.57,775.42],[-148.79,773.19],[-148.35,772.41],[-149.74,771.66],[-146.92,766.81],[-144.13,768.57],[-143.07,765.24],[-140.06,767.1],[-137.05,761.48],[-142.34,758.46],[-135.93,743.24],[-131.15,732.2],[-138.55,729.95],[-136.4,725.85],[-136.4,725.42],[-137.79,724.79],[-143.51,722.19],[-143.8,722.8],[-144.42,722.54],[-144.15,721.89],[-160.6,714.6],[-167.45,732.53],[-168.61,736.36],[-170.77,735.57],[-174.37,744.5],[-168.4,746.48]]      # the 5 cm kink at -170: on the straight line lies an edge of the simple city, far/cutlines.py then leaves the kerb beside it whole
BOX = (-240, 670, -90, 860)
def tiles(box=BOX):
    x0, y0, x1, y1 = box; ix = json.loads((FAR / 'data/index.json').read_text()); out, of, size = [], [], ix['tile']
    for name, x, y in (t[:3] for t in ix['tiles']):
        if x + size < x0 or x > x1 or y + size < y0 or y > y1: continue
        b = gzip.decompress((FAR / f'tiles/{name}.tile').read_bytes()); h, = struct.unpack_from('<I', b); j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h; wide = '<u4' if n > 65535 else '<u2'
        q = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float); i = np.frombuffer(b, wide, m, o + 12 * n).reshape(-1, 3); q = q[i]
        out.append(np.stack([q[..., 0] / 100 - size/2 + x, q[..., 1] / 100 - size/2 + y, q[..., 2] / 250 - 20], -1)); of.append(np.frombuffer(b, 'u1', n, o + 10 * n)[i[:, 0]])
    T, K = np.concatenate(out), np.array(ix['kinds'])[np.concatenate(of)]; c = T.mean(1); s = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1); return T[s], K[s]
def houses(box=BOX):
    return {k: v for k, v in json.loads((FAR / 'data/houses.json').read_text())['houses'].items() if box[0] < v[0] < box[2] and box[1] < v[1] < box[3]}
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    T, K = tiles(); print(len(T), dict(zip(*np.unique(K, return_counts=True)))); x0, y0, x1, y1 = -200, 700, -120, 830; s = 14
    im = Image.new('RGB', ((x1-x0)*s, (y1-y0)*s), 'white'); d = ImageDraw.Draw(im); col = dict(asphalt='#777', sett='#998', lane='#aa7', pavement='#edc', path='#dda', block='#cba', steps='#e84', green='#8c8', stone='#aaf', square='#fd9')
    f = lambda p: ((p[0]-x0)*s, (y1-p[1])*s)
    for t, k in zip(T, K): d.polygon([f(p) for p in t], fill=col.get(k, '#f0f'), outline='#0002')
    d.polygon([f(p) for p in OUT], outline='red', width=3)
    for k, v in houses().items(): d.text(f(v), f'{k[-6:]}\n{v[3]}', fill='blue'); d.ellipse([f(v)[0]-3, f(v)[1]-3, f(v)[0]+3, f(v)[1]+3], fill='blue')
    im.save(H / 'cache/city.png')
