# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Palácio Quintela, w96322622: what the house tool cannot do, set on its plain front (o out of the wall, y from the left end, z true height). Photo 1402: middle part of three windows between pilasters
under a pediment with a round window, straight hoods, a curved gable over the middle window, small windows under the eaves, barred windows and a portal below. Widths are divided evenly (11 windows); not measured."""
import json
from church import *
WALLS, POSTS = [], []
F = next(f for f in json.loads((HERE / 'data/houses.json').read_text()) if f['id'] == 'w96322622_0'); LEN = math.dist(F['a'], F['b']); BASE, STEP = F['base'], LEN / 11; MID = LEN / 2; M0, M1 = 4 * STEP, 7 * STEP
PALE = (1.02, .99, .92); street_z = lambda y: float(np.interp(y / LEN, np.linspace(0, 1, len(F['z'])), F['z'])); bay = lambda i: (i + .5) * STEP; E = F['top'] - BASE
def frame_box(m, y, w, z0, z1, o, t=.18, d=.09): [box(m, o - .08, o + d, *q, 'stone', .01, tint=PALE) for q in ((y - w / 2 - t, y - w / 2, z0 - t, z1 + t), (y + w / 2, y + w / 2 + t, z0 - t, z1 + t), (y - w / 2, y + w / 2, z1, z1 + t), (y - w / 2, y + w / 2, z0 - t, z0))]
def strips(m):
    """Stone pilasters in courses, string courses."""
    for y0, y1 in ((.04, .98), (M0 - .95, M0 + .35), (M1 - .35, M1 + .95), (LEN - .98, LEN - .04)):
        g = min(street_z(y0), street_z(y1)) - .3 - BASE; n = 1 if FAR else round((E - .15 - g) / .56); h = (E - .15 - g) / n
        for i in range(n): box(m, -.1, .15, y0, y1, BASE + g + i * h, BASE + g + (i + 1) * h - (0 if FAR else .012), 'stone', 0 if FAR else .014, tint=PALE)
    if not FAR: [box(m, -.1, d, 0, LEN, BASE + z, BASE + z + h, 'stone', .02, tint=PALE) for z, h, d in ((7.35, .20, .10), (12.10, .14, .08), (13.75, .16, .10))]
def windows(m):
    if FAR: return
    for i in range(11):
        y = bay(i); box(m, -.1, .055, y - .86, y + .86, BASE + 10.62, BASE + 11.12, 'stone', .01, tint=PALE); pane(m, Q.rect(y, 1.0, BASE + 12.62, BASE + 13.30), [], .02, 'glass'); frame_box(m, y, 1.0, BASE + 12.62, BASE + 13.30, .03, .13, .05)
        if i != 5: box(m, -.1, .20, y - 1.0, y + 1.0, BASE + 11.12, BASE + 11.24, 'stone', .02, tint=PALE); box(m, -.1, .34, y - 1.1, y + 1.1, BASE + 11.24, BASE + 11.36, 'stone', .02, tint=PALE)
        if i in BARRED:
            z0 = max(street_z(y) + .75, min(street_z(y) + 1.15, BASE + 1.75)); z1 = min(z0 + 1.35, BASE + 3.05); pane(m, Q.rect(y, 1.35, z0, z1), [], .058, 'room'); frame_box(m, y, 1.35, z0, z1, .06)
            for a in np.linspace(-.60, .60, 7): tube(m, [(.10, y + a, z0), (.10, y + a, z1)], .013, 'iron', 4)
            for b in np.linspace(0, 1, 5)[1:-1]: tube(m, [(.11, y - .68, z0 + b * (z1 - z0)), (.11, y + .68, z0 + b * (z1 - z0))], .010, 'iron', 4)
    # curved gable over the middle window
    z = BASE + 11.12; r = [(1.22 * math.cos(t), .72 * math.sin(t)) for t in np.linspace(0, math.pi, 15)]; prism(m, [(MID + a, z + b) for a, b in r], -.1, .10, 'plaster', tint=PALE); Q.frame(m, [(MID + a, z + b) for a, b in r], [(-.02, .06), (-.02, .26), (.06, .30), (.14, .40), (.19, .40), (.19, .0)], False, 'stone', PALE)
    for s in (-1, 1): box(m, -.1, .30, MID + s * 1.10 - .16, MID + s * 1.10 + .16, z - .55, z + .10, 'stone', .03, tint=PALE)
    for a, b, c in ((-.45, .28, .13), (-.2, .36, .15), (.08, .38, .16), (.36, .30, .14)): Q.ell(m, (.12, MID + a, z + b), (.08, c, c * .8))      # carving in the gable, only its lumps
BARRED = (0, 1, 2, 3, 4, 6, 7, 8)
def portal(m):
    g = street_z(MID); t = BASE + 3.32
    for s in (-1, 1): y = MID + s * 1.62; box(m, -.1, .22, y - .27, y + .27, g - .3, t - .42, 'stone', .02, tint=PALE); box(m, -.1, .28, y - .32, y + .32, g - .3, g + .45, 'stone', .02, tint=PALE)
    box(m, -.1, .26, MID - 2.0, MID + 2.0, t - .42, t - .12, 'stone', .02, tint=PALE); box(m, -.1, .42, MID - 2.12, MID + 2.12, t - .12, t + .04, 'stone', .02, tint=PALE)
def pediment(m):
    z0, y0, y1, up = BASE + E + .12, M0 - 1.0, M1 + 1.0, 3.5; top = z0 + up; prism(m, [(y0 + .3, z0 - .3), (y1 - .3, z0 - .3), (y1 - .3, z0), (MID, top - .15), (y0 + .3, z0)], -.5, .06, 'plaster', tint=(.92, .84, .68))
    box(m, -.5, .50, y0 - .15, y1 + .15, z0 - .30, z0 - .08, 'stone', .03, tint=PALE); box(m, -.5, .32, y0, y1, z0 - .50, z0 - .30, 'stone', .02, tint=PALE)
    for s, y in ((1, y0), (-1, y1)):
        for d, lo, hi in ((.34, -.02, .16), (.52, .16, .34)): q = [(y - s * .15, z0 - .08 + lo), (MID, top + lo), (MID, top + hi), (y - s * .15, z0 - .08 + hi)]; prism(m, q if s > 0 else q[::-1], -.5, d, 'stone', tint=PALE)
        a, b, c, e = (.55, y - s * .3, z0 + .25), (.55, MID, top + .38), (-6.5, MID, top + .38), (-6.5, y - s * .3, z0 + .25); m.add([a, b, c, e], [[0, 1, 2, 3] if s > 0 else [3, 2, 1, 0]], 'tile')
        box(m, -.75, .05, y - s * .75 - .38, y - s * .75 + .38, z0 - .4, z0 + .75, 'stone', .03, back=True, tint=PALE); Q.urn(m, -.35, y - s * .75, z0 + .75, 1.55, .34, L(12, 5), 'plaster')
    w = z0 + 1.35; Q.disc(m, .06, MID, w, [(.86, -.02), (.86, .08), (.80, .13), (.66, .13), (.60, .04)], L(28, 10), 'stone', PALE); Q.disc(m, .06, MID, w, [(.61, .03), (.001, .03)], L(28, 10), 'glass')
    if not FAR: [tube(m, [(.11, MID, w), (.11, MID + .6 * math.cos(t), w + .6 * math.sin(t))], .022, 'white', 4) for t in np.arange(8) * math.tau / 8]; tube(m, [(.11, MID + .28 * math.cos(t), w + .28 * math.sin(t)) for t in np.linspace(0, math.tau, 17)], .02, 'white', 4, up=(1, 0, 0))
def palace(m):
    k = Mesh(); [f(k) for f in (strips, windows, portal, pediment)]; kit.stand(m, k, F['a'], F['b'])
def pieces(b): b.piece('palacio_quintela', palace, cell=1.5, lightmap=False)
