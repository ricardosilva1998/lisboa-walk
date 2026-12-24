# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the south side's photos 697, 719, 866 and 862 (reference/refs/avenida) in the format of cams.json: brings over the solved ones of parts/avenida/marques.py (PHOTO) and cams_west.json.
python3 with numpy: parts/pombal/measure/fit_south.py -> cams_south.json, prints where the pedestals' edges fall beside where they are seen. Frame: axis of the column 0, 0; x east, y north; z true height."""
import ast, json, pathlib, re, numpy as np
HERE = pathlib.Path(__file__).parent; CX, CY, TOP = -1.68, 1060.35, 49.95; SIZE = {697: (1920, 2880), 719: (1280, 577), 866: (1280, 720), 862: (1280, 1707)}
PHOTO = ast.literal_eval(re.search(r'^PHOTO = (\{.*?\})', (HERE.parent.parent / 'avenida/marques.py').read_text(), re.M)[1]); C = {}
for n in (697, 719, 866): u, s, z, yaw, pit, rol, f, cy, W, H = PHOTO[str(n)]; assert (W, H) == SIZE[n]; C[n] = [u - CX, s - CY, z, np.pi / 2 - yaw, pit, rol, np.log(f / W), 0., (cy - H / 2) / W]
C[862] = json.loads((HERE / 'cams_west.json').read_text())['862']; C[862][2] += TOP
(HERE / 'cams_south.json').write_text(json.dumps({k: [round(float(q), 6) for q in v] for k, v in C.items()}))
exec((HERE / 'cam.py').read_text().replace("'cams.json'", "'cams_south.json'").replace('SIZE = {692: (1280, 1707), 854: (1280, 1920)}', ''))
# (what, photo, point, pixel seen; None = not seen)
SEEN = [('pedestal SW corner', 697, (-5.89, -3.31, TOP), (613, 2036)), ('pedestal SE corner', 697, (5.89, -3.31, TOP), (1230, 2030)), ('slab under the woman, west', 697, (None, -6.2, 54.44), (882, 1777)), ('pedestal SW corner', 719, (-5.89, -3.31, TOP), (531, 472)), ('pedestal SE corner', 719, (5.89, -3.31, TOP), (731, 470)), ('pedestal SW corner', 862, (-5.89, -3.31, TOP - .12), (497, 1316)), ('pedestal SW corner', 866, (-5.89, -3.31, TOP), (839, 535))]
if __name__ == '__main__':
    for what, n, p, q in SEEN:
        if p[0] is None: print(n, what, 'x, z from the pixel:', on(n, q, 'y', p[1]).round(2)[[0, 2]]); continue
        g = pix(n, p)[0]; print(n, what, 'computed', g.round(1), 'seen', q)
