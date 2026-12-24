# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Camera of photo 707 (Felipe Tofani, CC BY-SA 2.0), solved from columns, pediment and shaft (parts/avenida/marques.md), and the solved ones of 697 and 719 from cams_south.json -> cams_east.json.
Photo 707 is published MIRRORED: the inscription reads backwards, and the quarrymen stand left. All its pixels here are those of the picture flipped back, x = 1279 - x.
uv run -q --with numpy --with scipy python parts/pombal/measure/fit_east.py   prints the errors in pixels. Frame: axis of the column 0, 0; x east, y north; z true height."""
import json, pathlib, numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).parent; SIZE = {707: (1280, 1972), 697: (1920, 2880), 719: (1280, 577)}; W, H = SIZE[707]
R = lambda x, y: (1279 - 150 - x / 1.4286, 1150 + y / 1.4286); M = lambda x, y: (560 + x / 3.5, 1560 + y / 3.5); Q = lambda x, y: (210 + x / 3.62, 1560 + y / 3.62)      # the enlarged crops the pixels were read from
O = lambda x, y: (300 + x, y)
# (what, point, pixel, trust in pixels). The porch is not held to marques.md: its columns are far taller in the photo than written there, so its heights and its half widths are solved too (names in G).
PT = [('statue, top', (0, .1, 81.4), O(330, 652), 9, 5), ('head, cornice east', (2.48, 3.18, 69.85), O(218, 849), 4, 5), ('head, cornice west', (-2.48, 3.18, 69.85), O(430, 850), 4, 5), ('shaft at 67, east', (1.975, 2.6, 67.), O(238, 958), 3, 6), ('shaft at 67, west', (-1.975, 2.6, 67.), O(413, 955), 3, 6),
      ('shaft foot, east', (2.345, 2.9, 57.55), R(898, 255), 3, 6), ('shaft foot, west', (-2.345, 2.9, 57.55), R(550, 255), 3, 6), ('ring cornice, east', (3.40, 2.60, 54.04), R(1050, 607), 5, 4), ('ring cornice, west', (-3.40, 2.60, 54.04), R(391, 607), 5, 4), ('east pedestal, top corner', (4.26, 5.11, 49.95), Q(130, 1195), 6, 4)]
G = dict(top=53.0, foot=49.6, inner=1.6, outer=2.5, ridge=55., eaves=54.1, wide=3.05, cap=49.6)
PORCH = [('column inner W top', (-1, 'inner', 5.72, 'top'), M(560, 115)), ('column inner W foot', (-1, 'inner', 5.72, 'foot'), M(593, 1100)), ('column outer W top', (-1, 'outer', 5.72, 'top'), M(743, 118)), ('column outer W foot', (-1, 'outer', 5.72, 'foot'), M(811, 1110)), ('column inner E top', (1, 'inner', 5.72, 'top'), R(843, 635)), ('column inner E foot', (1, 'inner', 5.72, 'foot'), R(849, 1045)), ('column outer E top', (1, 'outer', 5.72, 'top'), R(918, 635)), ('column outer E foot', (1, 'outer', 5.72, 'foot'), R(935, 1045)), ('ridge', (0, 'wide', 6.32, 'ridge'), R(714, 397)), ('eaves W', (-1, 'wide', 6.32, 'eaves'), R(465, 492)), ('eaves E', (1, 'wide', 6.32, 'eaves'), R(962, 487))]
exec((HERE / 'cam.py').read_text().split('def axes')[1].join(['def axes', '']).split('def ray')[0])
def pix(c, P): f = np.exp(c[6]) * W; rt, up, fw = axes(c); d = P - c[:3]; z = d @ fw; return np.column_stack([W / 2 + f * (d @ rt) / z, H / 2 - f * (d @ up) / z])
def points(g): return np.array([p[1] for p in PT] + [(d * g[x], y, g[z]) for _, (d, x, y, z), _ in PORCH], float)
if __name__ == '__main__':
    K = list(G); S = np.array([p[2] for p in PT] + [p[2] for p in PORCH]); T = np.array([p[3:] for p in PT] + [(2, 3)] * len(PORCH), float)
    def err(v): g = dict(zip(K, v[7:])); return np.r_[((pix(v[:7], points(g)) - S) / T).ravel(), (v[2] - 47.3) / .5, v[5] / .03, (v[7:] - list(G.values())) / 1.5]
    r = min((least_squares(err, [0, d, 47.3, -np.pi / 2, p, 0, f, *G.values()]) for d in (20, 30, 45) for f in (0, .4, .8) for p in (.3, .6)), key=lambda r: r.cost); c = r.x[:7]; g = dict(zip(K, r.x[7:])); print('camera', c.round(3), 'cost', r.cost.round(1), 'porch', {k: round(float(v), 2) for k, v in g.items()})
    for n, q, s in zip([p[0] for p in PT + PORCH], pix(c, points(g)), S): print(f'{n:28s} computed {q.round(1)} seen {np.round(s, 1)}')
    south = json.loads((HERE / 'cams_south.json').read_text()); (HERE / 'cams_east.json').write_text(json.dumps({'707': [round(float(v), 6) for v in c] + [0., 0.], '697': south['697'], '719': south['719']}))
