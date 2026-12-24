# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Solves the cameras of photos 692 (Leila Borges, CC BY 4.0) and 854 (Werner100359, CC BY-SA 4.0) from the measures of parts/avenida/marques.md (block, capital, top of the statue).
uv run -q --with numpy --with scipy python parts/pombal/measure/fit.py  -> cams.json, prints the errors in pixels. Frame: axis of the column 0, 0; x east, y north; z true height in here, but cams.json counts z from the top of the block (true 73.34), where the statue's soles stand."""
import json, pathlib, numpy as np
from scipy.optimize import least_squares
HERE = pathlib.Path(__file__).parent; SIZE = {692: (1280, 1707), 854: (1280, 1920)}
# (point, pixel, trust in pixels)
H_, W_ = 'top of the block', 'half width of its front bay'      # both are solved: 73.0 and 1.45 of marques.md do not fit these near photos
PT = {854: [((-1, -2.24, 73.), (364, 1455), 4), ((1, -2.24, 73.), (836, 1448), 4), ((-1.85, -2.45, 71.79), (267, 1733), 5), ((1.85, -2.45, 71.79), (947, 1718), 5), ((-.15, -.25, 81.4), (575, 126), 6)],
      692: [((-1.5, 2.22, 73.), (236, 655), 8), ((-1.5, -2.22, 73.), (566, 634), 5), ((1, -2.24, 73.), (615, 674), 8), ((-1.85, -2.45, 71.79), (560, 745), 12), ((-.15, -.25, 81.4), (411, 83), 6)]}
def pix(c, W, H, P):
    y, p, r = c[3:6]; f = np.exp(c[6]) * W; fw = np.array([np.cos(y) * np.cos(p), np.sin(y) * np.cos(p), np.sin(p)]); rt = np.array([np.sin(y), -np.cos(y), 0]); up = np.cross(rt, fw); rt, up = rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r); d = np.array(P, float) - c[:3]; z = d @ fw
    return np.column_stack([W / 2 + f * (d @ rt) / z, H / 2 - f * (d @ up) / z])
def cam(v): a, d, y, p, r, f = v; return np.r_[d * np.cos(a), d * np.sin(a), 46.6, y, p, r, f, 0, 0]
def err(v):
    zt, wb = v[:2]; e = [(zt - 73.0) / .3, (wb - 1.45) / .3]
    for k, n in enumerate((854, 692)):
        c = v[2 + 6 * k:8 + 6 * k]; P, q, t = zip(*PT[n]); P = np.array([(x * wb if abs(x) == 1 else x, y, zt if z == 73. else z) for x, y, z in P]); e += [*((pix(cam(c), *SIZE[n], P) - q) / np.array(t, float)[:, None]).ravel(), c[4] / .02, (c[1] - 55) / 20]
    return np.array(e)
best = min((least_squares(err, [73.3, 1.3, np.radians(-87), d, np.radians(93), .5, 0, 1.2, np.radians(193), e, np.radians(13), .5, 0, .8]) for d in (40, 60, 80) for e in (40, 60, 80)), key=lambda r: r.cost); v = best.x; out = {}
print(H_, v[0].round(2), W_, v[1].round(2), 'cost', best.cost.round(1), [round(x, 1) for x in err(v)])
for k, n in enumerate((854, 692)): c = cam(v[2 + 6 * k:8 + 6 * k]); c[2] -= v[0]; out[n] = [round(float(t), 6) for t in c]; print(n, 'distance', v[3 + 6 * k].round(1), 'azimuth', np.degrees(v[2 + 6 * k]).round(1), 'pitch', np.degrees(c[4]).round(1))
(HERE / 'cams.json').write_text(json.dumps(out))
