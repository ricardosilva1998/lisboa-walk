# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Curves of the MAAT's front opening in 3D: each pick in the front photo 028 slides along its ray until it falls on the same curve drawn in the side photos. Adds to curves.json.
uv run -q --with numpy --with scipy python parts/maat/eye.py"""
import json, pathlib, sys
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import cams
A = lambda p: [(900 + x * 520 / 1920, 600 + y * 520 / 1920) for x, y in p]; B = lambda p: [(420 + x * 800 / 1920, 600 + y * 800 / 1920) for x, y in p]; C = lambda p: [(700 + x * .5, 380 + y * .5) for x, y in p]          # crops of 084, 092, 062
CURVES = {
 'rim': {'028': [(695, 375.5), (735, 366), (775, 356), (812, 351), (850, 347), (900, 344.5), (960, 343), (1010, 344), (1060, 346), (1100, 350), (1135, 355), (1175, 362), (1210, 370), (1240, 378), (1270, 387), (1302, 395), (1335, 403)],
  '084': A([(310, 360), (420, 320), (560, 280), (700, 245), (850, 218), (950, 208), (1050, 208), (1110, 225), (1150, 255), (1150, 290), (1110, 335), (1040, 390), (990, 440), (955, 500), (942, 560), (948, 620), (955, 655)]),
  '092': B([(447, 585), (410, 500), (395, 440), (410, 400), (450, 375), (520, 355), (620, 346), (720, 347), (850, 358), (1000, 380), (1150, 420), (1300, 468), (1480, 545), (1640, 630)]),
  '062': C([(462, 483), (425, 440), (395, 390), (378, 350), (385, 320), (420, 295), (500, 280), (600, 275), (700, 282), (800, 300), (900, 330), (1000, 372), (1135, 440)])},
 'sill': {'028': [(695, 375.5), (760, 375.5), (830, 376), (900, 376), (960, 376.5), (1010, 377), (1060, 378), (1120, 380), (1185, 382), (1225, 386), (1260, 391)],
  '084': A([(310, 360), (440, 380), (600, 412), (690, 442), (745, 470), (775, 500), (775, 540)]), '092': B([(447, 585), (600, 562), (830, 545), (1200, 544), (1480, 545)]), '062': C([(462, 483), (560, 462), (700, 447), (1000, 444), (1140, 444)])},
 'foot': {'028': [(20, 395), (140, 396), (260, 396.5), (370, 397), (480, 398), (610, 399.5), (750, 401), (850, 402), (950, 403), (1060, 403.5), (1170, 404), (1335, 404), (1510, 412), (1610, 418.5), (1710, 425), (1832, 432)],
  '084': [(0, 722), (400, 742), (800, 763)] + A([(0, 612), (290, 628), (690, 660)]), '092': B([(870, 655), (1240, 635), (1640, 630)]) + [(1170, 862), (1500, 886), (1920, 918)]},
}
def curve(name):
    P = {k: np.array(v, float) for k, v in CURVES[name].items()}; K = json.loads((cams.HERE / 'cams.json').read_text()); out, err = [], []; t = np.arange(120, 230, .1)
    for x, y in P['028']:
        o, r = cams.ray('028', x, y); r = r / np.linalg.norm(r[:2]); q = o + r * t[:, None]; e = np.zeros(len(t)); seen = np.zeros(len(t))
        for k in P:
            if k == '028': continue
            c = K[k]; m = cams.project(np.array(c['cam']), c['w'], c['h'], q); a, b = P[k][:-1], P[k][1:]; d = b - a; w = np.clip(((m[:, None] - a) * d).sum(-1) / (d * d).sum(-1), 0, 1); g = np.linalg.norm(m[:, None] - a - d * w[..., None], axis=-1).min(1); near = np.linalg.norm(q[:, :2] - np.array(c['cam'][:2]), axis=1) / c['cam'][6]; e += np.minimum(g * near, 1.5) ** 2      # metres
        i = int(np.argmin(e)); out.append(q[i]); err.append(e[i] ** .5)
    return np.array(out), np.array(err)
if __name__ == '__main__':
    f = cams.HERE / 'curves.json'; J = json.loads(f.read_text())
    for n in CURVES: q, e = curve(n); J[n] = np.round(q, 2).tolist(); print(n); [print('  ', np.round(a, 1), 'off', round(float(b), 2)) for a, b in zip(q, e)]
    f.write_text(json.dumps(J))
