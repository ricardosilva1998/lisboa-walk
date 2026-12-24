# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Four marble writers of the Avenida, each in a frame of its own: origin = middle of the pedestal on the ground, metres, z up, front to -y, x = right in the photo. Solved from one front photo each (cache/solve.py, 4 px); 3.2 m in all, as in the laser scan."""
PLACE = dict(herculano=((-437.0, 1261.9, 36.27), (.274, -.962)), castilho=((-423.7, 1221.2, 34.82), (-.274, .962)), garrett=((-395.0, 1273.9, 36.31), (.274, -.962)), martins=((-384.0, 1232.6, 34.58), (-.274, .962)))      # x, y, z in the city; direction of the front
ROUND = [(.79, .13), (.54, .21), (.49, .88), (.44, .98), (.40, 1.115)]      # shared pedestal: radius, upper edge of step, ring, drum, two upper steps
TOP = 1.115      # the soles stand here, on a disc of radius .40; hems and cloaks may hang a little over its edge
S = lambda *a: a      # a camera: photo, eye, point looked at, half the picture's height there in metres, crop as shares left, top, right, bottom
CAMS = {'herculano': S('401', (0, -3.15, 1.43), (0, 0, 2.069), 1.185, (.229, .081, .819, .696)), 'herculano_head': S('401', (0, -3.15, 1.43), (.002, 0, 2.997), .271, (.432, .086, .616, .224)),
        'castilho': S('404', (0, -3.79, 1.56), (0, 0, 2.116), 1.208, (.259, .078, .77, .61)), 'castilho_head': S('404', (0, -3.79, 1.56), (0, 0, 3.001), .283, (.43, .083, .598, .209)),
        'martins': S('259', (0, -3.77, 1.53), (0, 0, 2.117), 1.211, (.288, .225, .806, .566)), 'martins_head': S('259', (0, -3.77, 1.53), (0, 0, 3.004), .285, (.461, .228, .633, .309)),
        'garrett': S('255', (0, -3.14, 1.66), (0, 0, 2.079), 1.194, (.256, .253, .863, .652)), 'garrett_head': S('255', (0, -3.14, 1.66), (.003, 0, 2.999), .276, (.464, .256, .656, .347)),
        'rosa': S('210', (.05, -2.62, 1.6), (.05, 0, 2.606), 1.867, (0, 0, 1, 1)), 'rosa_left': S(None, (-4.4, -1.2, 1.7), (0, 0, 2.3), 2.4, None), 'rosa_right': S(None, (4.4, -1.2, 1.7), (0, 0, 2.3), 2.4, None), 'rosa_back': S(None, (1.5, 4.4, 1.7), (0, 0, 2.3), 2.4, None),
        'left': S(None, (-3.6, -.4, 1.7), (0, 0, 2.1), 1.2, None), 'right': S(None, (3.6, -.4, 1.7), (0, 0, 2.1), 1.2, None), 'behind': S(None, (.6, 3.6, 1.7), (0, 0, 2.1), 1.2, None)}
# piece: (module, function, fine cell, triangles, picture sheet, triangles of the far version)
PIECES = dict(garrett=('garrett', 'garrett', .007, 11000, 1024, 500), herculano=('herculano', 'herculano', .006, 11000, 1024, 500), castilho=('castilho', 'castilho', .0065, 11000, 1024, 500), martins=('martins', 'martins', .0065, 11000, 1024, 500),
              rosa_woman=('rosa', 'woman', .009, 7200, 1024, 360), rosa_stone=('rosa', 'stone', .012, 900, 1024, 70), rosa_bust=('rosa', 'bust', .009, 3500, 1024, 150))
FINE = dict(rosa_woman=[((-.02, -.62, 2.43), .19, 1500), ((.05, -.88, 1.54), .14, 500), ((-.38, -.45, 3.12), .20, 800)], rosa_bust=[((0, -.06, 4.05), .33, 2200)],
            martins=[((-.145, -.14, 2.985), .11, 1500), ((-.145, -.07, 3.02), .19, 1500), ((-.45, -.11, 2.04), .12, 900), ((.09, -.25, 2.08), .13, 1000)],
            castilho=[((.055, -.14, 2.965), .11, 1500), ((.055, -.06, 2.99), .20, 1500), ((-.22, -.14, 2.07), .11, 700), ((.34, -.11, 2.02), .10, 600)],
            herculano=[((-.07, -.148, 2.965), .11, 1500), ((-.065, -.08, 3.02), .19, 1500), ((-.06, -.37, 2.56), .12, 900), ((.085, -.36, 2.085), .15, 1000)],
            garrett=[((.045, -.040, 2.995), .11, 1500), ((.0, -.02, 3.02), .19, 1500), ((-.18, -.36, 2.18), .16, 1100), ((.04, -.25, 2.55), .10, 700)])      # places that keep more triangles: piece -> [((x, y, z), radius, triangles)], filled when the shapes stand
CLOSE = dict(rosa_woman=[((-.02, -.62, 2.43), .19, 1.8)], martins=[((-.145, -.07, 3.02), .19, 2.)], castilho=[((.055, -.06, 2.99), .20, 2.)], garrett=[((.0, -.02, 3.02), .19, 2.)], herculano=[((-.065, -.08, 3.02), .19, 2.)])      # faces: twice the pixels
ROSA = ((-410.1, 1154.0, 32.40), (.962, .274))      # x, y, z; looks east across the avenue: photo 210 has the side street (between the houses at -457, 1167 and -439, 1117) behind it
STANDS = {**PLACE, 'rosa': ROSA}; OF = {k: k.split('_')[0] for k in PIECES}      # piece -> statue
CELL = 682; GRID = dict(garrett=(0, 0), herculano=(1, 0), castilho=(2, 0), martins=(0, 1), rosa_woman=(1, 1), rosa_stone=(2, 1)); EXTRA = dict(pedestal=(0, 1366, 1024, 512), names=(1024, 1366, 512, 512))      # the one marble sheet, 2048 x 2048
AT, TURN, Z = (0, 0), 0, 0      # for the still pictures: all five in a row on one ground
def row(p, who):
    import numpy as np; return np.asarray(p, float) + (2.6 * (list(STANDS).index(who) - 2), 0, 0)
def city(p, who):
    """Own frame -> project metres (x east, y north, z up)."""
    import numpy as np; (x, y, z), (a, b) = STANDS[who]; n = np.hypot(a, b); s, c = a / n, -b / n; p = np.asarray(p, float); return np.column_stack([p[:, 0] * c - p[:, 1] * s + x, p[:, 0] * s + p[:, 1] * c + y, p[:, 2] + z])
LIGHT = dict(rosa_stone=.02)      # flat stone: thinned by parts/eca/tools/light.py
FLAT = dict(rosa_stone=[(lambda c, n: (n[:, 1] < -.9) & (c[:, 1] > -.45) & (c[:, 2] > 1.9) & (c[:, 2] < 3.13), 1.6)])      # unwrapped by face direction; the face with the name gets 1.6 times the pixels
