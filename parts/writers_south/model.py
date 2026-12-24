# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Southern statues of the Avenida: Pinheiro Chagas with the woman of his play, Bolívar, O'Higgins, Chopin. Each in a frame of its own: origin = middle of its lowest stone on the ground, metres, z up, front to -y, x = right in the photo. Cameras of the pieces: cache/cams_<name>.json, written by whoever shapes them."""
import json, pathlib
HERE = pathlib.Path(__file__).resolve().parent
CAMS = {'left': (None, (-4.2, -.4, 1.7), (0, 0, 2.1), 1.6, None), 'right': (None, (4.2, -.4, 1.7), (0, 0, 2.1), 1.6, None), 'behind': (None, (.6, 4.2, 1.7), (0, 0, 2.1), 1.6, None)}
for f in sorted((HERE / 'cache').glob('cams_*.json')): CAMS.update({k: tuple(tuple(q) if isinstance(q, list) else q for q in v) for k, v in json.loads(f.read_text()).items()})
# piece: (module, function, fine cell, triangles, picture sheet, triangles of the far version)
PIECES = dict(woman=('woman', 'woman', .007, 7600, 1024, 380), garland=('woman', 'garland', .007, 1900, 512, 90), chagas=('busts', 'chagas', .007, 3000, 1024, 130), bolivar=('bolivar', 'bolivar', .007, 10700, 1024, 540), ohiggins=('busts', 'ohiggins', .006, 4300, 1024, 480), chopin=('busts', 'chopin', .006, 3900, 1024, 480))
FINE = dict(ohiggins=[((0, -.135, 2.618), .072, 700), ((0, -.15, 2.55), .115, 950), ((0, .01, 2.56), .275, 1130)], chopin=[((-.035, -.145, 2.045), .072, 700), ((-.045, -.16, 1.985), .115, 900), ((-.03, -.03, 2.05), .22, 850)], woman=[((-.270, -.345, 2.505), .115, 1400), ((-.250, -.215, 2.545), .225, 1000), ((-.140, -.430, 1.880), .110, 650), ((.110, -.060, 1.575), .105, 650)], chagas=[((.22, -.17, 4.07), .13, 950), ((.22, -.03, 4.14), .24, 700)], bolivar=[((0.04, -0.155, 4.65), 0.13, 1600), ((0.0, 0.02, 4.72), 0.245, 1400), ((0.05, -0.16, 4.2), 0.25, 1350), ((-0.245, -0.36, 3.93), 0.12, 700), ((0.43, -0.09, 3.55), 0.13, 820), ((0.395, -0.088, 3.3), 0.135, 360), ((0.374, -0.101, 3.02), 0.175, 260), ((0.336, -0.113, 2.72), 0.16, 130)])      # places that keep more triangles: small face ball first
CLOSE = dict(ohiggins=[((0, -.05, 2.62), .22, 1.8)], chopin=[((-.03, -.05, 2.03), .22, 1.8)], woman=[((-.250, -.25, 2.53), .20, 2.2)], chagas=[((.22, -.03, 4.14), .24, 2.)], bolivar=[((.0, -.03, 4.68), .23, 2.2)])      # faces: twice the pixels
# the bust of Pinheiro Chagas was shaped too big and at an old place: scale, foot before, foot now
FIT = dict(chagas=(.73, (.22, .05, 3.42), (.045, .277, 3.20)))
# x, y, z in the city (floor heights from Avenida, 24 December, not the laser); direction of the front; all feet go .32 m below
STANDS = dict(chagas=((-149.2, 425.1, 6.95), (.274, -.962)), bolivar=((-212.7, 643.1, 11.04), (.274, -.962)), ohiggins=((-225.0, 685.1, 12.67), (.274, -.962)), chopin=((-258.6, 795.8, 17.22), (.274, -.962)))
OF = dict(woman='chagas', garland='chagas', chagas='chagas', bolivar='bolivar', ohiggins='ohiggins', chopin='chopin')      # piece -> statue
def row(p, who):
    import numpy as np; return np.asarray(p, float) + (3.2 * (list(STANDS).index(who) - 1.5), 0, 0)
def city(p, who):
    """Own frame -> project metres (x east, y north, z up)."""
    import numpy as np; (x, y, z), (a, b) = STANDS[who]; n = np.hypot(a, b); s, c = a / n, -b / n; p = np.asarray(p, float); return np.column_stack([p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y, p[:, 2] + z])
CELLS = dict(woman=(0, 0, 1024), bolivar=(1024, 0, 1024), chagas=(0, 1024, 682), ohiggins=(682, 1024, 682), chopin=(1364, 1024, 682), garland=(0, 1706, 342))      # the one bronze sheet, 2048 x 2048: x, y, size
def fit(p, k):
    import numpy as np; p = np.asarray(p, float)
    if k not in FIT: return p
    m, a, b = FIT[k]; return (p - a) * m + b
AT, TURN, Z = (0, 0), 0, 0      # for the still pictures: all four in a row on one ground
