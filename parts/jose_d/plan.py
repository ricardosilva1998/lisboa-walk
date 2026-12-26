# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Facts of jose_d (docs/study/test/jose_one.md) and the simple city round it, read from the live tiles. Imported by floor.py and houses.py; run alone: writes place.json.
U="uv run -q --with numpy --with shapely>=2.1 --with scipy python"; $U parts/jose_d/plan.py"""
import gzip, json, pathlib, struct, sys
import numpy as np, shapely
from shapely import Polygon, LineString, Point
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; sys.path.insert(0, str(R / 'tools')); import guard
OUT = [[-137.74,676.94],[-141.55,690.16],[-132.9,692.38],[-130.15,693.22],[-130.32,693.78],[-125.04,695.32],[-108.03,700.94],[-103.83,689.23],[-108.26,687.62],[-104.68,676.04],[-103.09,676.59],[-97.73,666.22],[-104.67,662.01],[-103.17,656.55],[-101.76,652.31],[-99.69,653.52],[-97.43,646.57],[-99.42,645.37],[-98.93,643.95],[-101.68,643.01],[-101.22,642.19],[-96.79,644.52],[-94.64,633.78],[-87.19,637.56],[-81.69,625.05],[-78.93,618.38],[-98.59,610.0],[-96.79,605.65],[-108.87,600.8],[-112.93,611.26],[-130.94,604.83],[-132.88,610.73],[-124.67,613.66],[-126.99,619.75],[-119.71,622.59],[-121.27,626.67],[-125.22,625.11],[-127.15,629.38],[-124.46,630.52],[-129.3,642.8],[-128.23,643.17],[-129.59,647.22],[-130.78,651.29],[-131.8,650.93],[-137.63,669.5],[-147.24,666.64],[-148.15,670.08],[-147.98,670.75],[-141.13,673.04],[-141.84,675.53]]
P = Polygon(OUT)
# number: corners as in the survey (table of the brief), eave, top, lowest and highest ground at the front
HOUSES = {k: dict(p=[tuple(map(float, q.split(','))) for q in p.split()], eave=e, top=t) for k, p, e, t in [
 ('W47', '-102.3,603.4 -108.9,600.8 -112.9,611.3 -106.0,613.7', 27.2, 30.4), ('W53', '-111.2,625.9 -106.0,613.7 -130.9,604.8 -132.9,610.7 -124.7,613.7 -127.0,619.7', 28.7, 30.7),
 ('W61', '-111.2,625.9 -119.7,622.6 -121.3,626.7 -112.9,629.9', 28.7, 31.0), ('W67', '-115.6,636.3 -112.9,629.9 -125.2,625.1 -127.1,629.4 -124.5,630.5 -125.2,632.5', 24.0, 27.6),
 ('W73', '-125.2,632.5 -127.2,637.6 -117.6,641.0 -115.6,636.3', 20.0, 25.1), ('P1', '-129.3,642.8 -119.8,646.1 -117.6,641.0 -127.2,637.6', 23.9, 25.2),
 ('P2', '-131.8,650.9 -136.7,666.5 -126.0,669.9 -121.2,654.6', 22.8, 24.0), ('W93', '-129.1,679.9 -126.0,669.9 -136.7,666.5 -137.6,669.5 -147.2,666.6 -148.2,670.1 -148.0,670.8 -141.1,673.0 -141.8,675.5', 26.1, 28.8),
 ('W99', '-137.7,676.9 -141.6,690.2 -132.9,692.4 -129.1,679.9', 22.0, 23.1), ('E34', '-78.9,618.4 -97.8,610.3 -106.0,627.5 -96.5,632.8 -89.4,619.5 -87.7,620.3 -94.8,633.7 -87.2,637.6', 30.6, 33.4),
 ('E44', '-106.0,627.5 -109.3,638.4 -96.8,644.5 -94.6,633.8', 10.5, 16.4), ('T2', '-101.2,642.2 -109.3,638.4 -111.6,646.5 -99.7,653.5 -97.4,646.6 -102.1,643.8', 28.7, 30.3),
 ('T1', '-97.7,666.2 -114.0,656.4 -115.5,661.9 -99.2,669.1', 22.6, 24.5), ('E64', '-100.7,672.1 -99.2,669.1 -115.5,661.9 -116.7,666.1', 23.2, 26.2),
 ('E68', '-116.7,666.1 -118.2,671.4 -103.1,676.6 -100.7,672.1', 21.5, 25.9), ('E74', '-105.6,679.1 -104.7,676.0 -118.2,671.4 -119.4,675.5', 20.5, 23.1),
 ('E80', '-108.3,687.6 -105.6,679.1 -119.4,675.5 -121.5,682.9', 20.5, 22.8), ('E86', '-121.5,682.9 -125.0,695.3 -108.0,700.9 -103.8,689.2', 19.3, 25.1)]}
FAR = R / 'far'
def ground(x0=-190, y0=560, x1=-40, y1=740):
    """The simple city's ground as it is drawn: triangles (n,3,3) and kind of each."""
    KINDS = np.array(json.loads((FAR / 'data/index.json').read_text())['kinds']); out, of = [], []
    for name, x, y in (t[:3] for t in json.loads((FAR / 'data/index.json').read_text())['tiles']):
        if x + 256 < x0 or x > x1 or y + 256 < y0 or y > y1: continue
        b = gzip.decompress((FAR / f'tiles/{name}.tile').read_bytes()); h, = struct.unpack_from('<I', b); j = json.loads(b[4:4 + h]); n, m = j['n'], j['m']; o = 4 + h
        i = np.frombuffer(b, '<u4' if n > 65535 else '<u2', m, o + 12 * n).reshape(-1, 3); q = np.frombuffer(b, '<u2', 4 * n, o).reshape(-1, 4)[:, :3].astype(float)[i]
        out.append(np.stack([q[..., 0] / 100 - 128 + x, q[..., 1] / 100 - 128 + y, q[..., 2] / 250 - 20], -1)); of.append(np.frombuffer(b, 'u1', n, o + 10 * n)[i[:, 0]])
    T, K = np.concatenate(out), KINDS[np.concatenate(of)]; c = T.mean(1); s = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1); return T[s], K[s]
if __name__ == '__main__':
    (H / 'place.json').write_text(json.dumps(dict(name='Rua de São José, sul', add='addJoseD', outline=OUT, hide=[], noCars=[]), ensure_ascii=False) + '\n')
    h = json.loads((FAR / 'data/houses.json').read_text())['houses']; print(len(h), 'houses; sample', next(iter(h.items())))
    for k, v in h.items():
        if P.buffer(12).contains(Point(v[0], v[1])): print(k, v, 'IN' if P.contains(Point(v[0], v[1])) else 'out')
    T, K = ground(); c = T.mean(1); q = shapely.contains_xy(P.buffer(8), c[:, 0], c[:, 1]); print({k: int((K[q] == k).sum()) for k in np.unique(K[q])})
