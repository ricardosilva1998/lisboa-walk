# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Checks the model's proportions on the photos. Needs no Blender: uv run --with numpy --with pillow python parts/north/overlay.py <photo> <scratch folder> [render.png]
Draws the main edges from sizes.py through the photo's camera, prints how far each picked point of the photo is from the model, and with a render
(preview.py --photo <photo>) also lays its outlines over the photo. The pictures hold photo pixels: they are refused inside the project."""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
from cameras import CAMS, axes, project
ROOT = pathlib.Path(__file__).resolve().parents[2]
from sizes import *
C, F = LIP, WALL - PFRIEZE; tipy = F - PROJ; tipz = LIP
arch = lambda x, k, o, r: (x, WALL - o, k.zs + r)              # top of an arch of radius r
# name, model point, where the photo shows it (read off enlarged crops, good to about 1 px; None where only one direction can be read)
PICKS = {'306': [
    ('front corner W, parapet', (X0, Y0, PARAPET), 564.5, 442.5), ('front corner E, parapet', (X1, Y0, PARAPET), 3235, 440), ('corner pilaster E, foot', (X1, Y0, 3), 3235, None),
    ('cornice top W, tip', (X0 - PROJ, Y0 - PROJ, C), None, 0), ('cornice top E, tip', (X1 + PROJ, Y0 - PROJ, C), 3276, 641), ('ridge W end', (RIDGE_X[0], YMID, RIDGE), 1307, 277), ('ridge E end', (RIDGE_X[1], YMID, RIDGE), 2506, 277),
    ('pediment tip W', (PF[0] - PROJ, tipy, tipz), 1480, 609.5), ('pediment tip E', (PF[1] + PROJ, tipy, tipz), 2338, 611.5), ('pediment apex', (AXIS, tipy, APEX), 1907, 434.5),
    ('column 1, left edge z 10', (COLUMNS[0] - .42, 94.6, 10), 1521, None), ('column 6, right edge z 10', (COLUMNS[5] + .42, 94.6, 10), 2296, None),
    ('frieze W edge', (PF[0], F, 12.6), 1519, None), ('frieze E edge', (PF[1], F, 12.6), 2299.4, None),
    ('window x -27.56, upper arch top', arch(-27.56, FIRST, PAV, .66), None, 827), ('window x 29.08, upper arch top', arch(29.08, FIRST, PAV, .66), 3127.5, 823), ('window x 25.32, upper arch top', arch(25.32, FIRST, PAV, .66), 2968, 823),
    ('window x 21.56, lower arch top', arch(21.56, GROUND, PAV, .66), 2805, 1037.5), ('door x 25.32, arch top', arch(25.32, DOOR, PAV, .79), 2967.5, 1031), ('door x -23.80, arch top', arch(-23.8, DOOR, PAV, .79), 838.5, 1038),
    ('half-round window x 25.32, top', (25.32, WALL - .24, SILL + 1.02), 2968, 543), ('string course top', (25.32, 99.3, STRING[1]), None, 973.5)],
 '303': [
    ('front corner W, parapet', (X0, Y0, PARAPET), 130, 498), ('pediment tip W', (PF[0] - PROJ, tipy, tipz), 179, 455), ('pediment tip E', (PF[1] + PROJ, tipy, tipz), 632, 173), ('pediment apex', (AXIS, tipy, APEX), 353, 147),
    ('frieze corner E', (PF[1], F, 12.09), 642.5, 315), ('frieze corner W', (PF[0], F, 12.09), 224, 527), ('cornice, inner corner at portico', (PF[1] + PROJ, WALL - .25 - PROJ, C), 886, 277),
    ('string course end at pilaster', (19.18, 99.25, STRING[1]), 1378, 648), ('pilaster x 19.18, left edge z 8', (19.18, Y0, 8), 1377.5, None), ('pilaster x 19.18, right edge z 8', (20.19, Y0, 8), 1445, None),
    ('plinth foot under pilaster', (19.0, 99.03, G), 1361, 1091), ('pilaster x 22.90, plinth top', (22.9, 99.03, PLINTH), None, 980.5),
    ('column 1, middle z 8', (COLUMNS[0], 94.6, 8), 246, None), ('column 6, middle z 5', (COLUMNS[5], 94.6, 5), 654, None), ('column 6, block top', (COLUMNS[5], 93.85, 1.87), None, 972)],
 '334': [
    ('front corner W, parapet', (X0, Y0, PARAPET), 528, 409), ('cornice top W, tip', (X0 - PROJ, Y0 - PROJ, C), 497, 547), ('pediment tip W', (PF[0] - PROJ, tipy, tipz), 1093, 490.5), ('pediment apex', (AXIS, tipy, APEX), 1403, 336),
    ('ridge W end', (RIDGE_X[0], YMID, RIDGE), 1073, 251), ('column 1, left edge z 10', (COLUMNS[0] - .42, 94.6, 10), 1130.5, None), ('column 6, right edge z 10', (COLUMNS[5] + .42, 94.6, 10), 1733, None),
    ('window x -15.88, upper arch top', arch(-15.88, FIRST, 0, .66), 927, 657)],
 '326': [
    ('pediment tip W', (PF[0] - PROJ, tipy, tipz), 251, 349), ('pediment tip E', (PF[1] + PROJ, tipy, tipz), 1024, 91), ('pediment apex', (AXIS, tipy, APEX), 552, 84), ('front corner W, parapet', (X0, Y0, PARAPET), 43, 404),
    ('frieze corner E', (PF[1], F, 12.09), 1003, 217), ('column 1, block top', (COLUMNS[0], 93.85, 1.87), None, 858), ('column 6, middle z 2.6', (COLUMNS[5], 94.6, 2.6), 1031, None)]}
PICKS['306'] = [p for p in PICKS['306'] if p[3] != 0]
PICKS['300'] = [
    ('front corner W, parapet', (X0, Y0, PARAPET), 2989, 899.5), ('back corner W, parapet', (X0, Y1, PARAPET), 1783, 839), ('cornice tip, front corner', (X0 - PROJ, Y0 - PROJ, LIP), 3038, 1087), ('cornice tip, back corner', (X0 - PROJ, Y1 + PROJ, LIP), 1758, 1043),
    ('ridge W end', (RIDGE_X[0], YMID, RIDGE), 2223, 757), ('corner pilaster, front edge', (X0, Y0, 10), 2993, None), ('corner pilaster, back edge', (X0, Y1, 10), 1782, None)] + [
    (f'half-round window y {y}, foot', (X0 + .41, y, SILL), px, py) for y, px, py in zip(SIDE_BAYS[::-1], (1927.5, 2122.5, 2269, 2411.5, 2550, 2688.5, 2858), (998, 1005, 1009, 1014, 1019, 1025, 1030))] + [
    ('arch y 110.60, top', (X0 + SIDE - SIDE_PAV, 110.60, RECESS.zs + RECESS.rise), None, 1206), ('end window, glass top', (X0 + .5, SIDE_BAYS[0], 9.54), None, 1266), ('annex cornice tip', (ANNEX_X[0] - .25, ANNEX_Y[0] - .25, 6.11), 2889, 1400), ('annex parapet top', (ANNEX_X[0], ANNEX_Y[0], ANNEX_TOP), 2876, 1353.5)]
PICKS['325'] = [(f'pilaster edge x {x}, z 10.4', (x, Y0, 10.4), px, None) for (x, px) in zip([v for p in PILASTERS[4:] for v in p], (129.5, 169, 274, 310.5, 410.5, 446, 539, 572))] + [
    ('cornice tip E', (X1 + PROJ, Y0 - PROJ, LIP), 602, 136), ('plinth foot E', (X1 + .17, Y0 - .17, G), 588, 606), ('string course top', (29.1, 99.25, STRING[1]), None, 395.5), ('door arch top', (25.32, WALL - PAV, 4.8), None, 440.5), ('half-round window, foot', (25.32, 99.36, SILL), 363, 85),
    ('annex wall corner E', (ANNEX_X[1], ANNEX_Y[0], 4.5), 652, None), ('annex cornice tip E', (ANNEX_X[1] + .25, ANNEX_Y[0] - .25, 6.11), 660, 417.5)]
PICKS['306'] += [('annex wall corner E', (ANNEX_X[1], ANNEX_Y[0], 4.5), 3324, None), ('annex wall corner W', (ANNEX_X[0], ANNEX_Y[0], 4.5), 471, None), ('annex arch E, top', (33.5, ANNEX_Y[0], ANNEX.zs + ANNEX.rise), None, 1013.5), ('plinth top under pilaster', (19.7, 99.03, PLINTH), None, 1166)]
PICKS['334'] += [('window x 11.06, upper arch top', arch(11.06, FIRST, 0, .66), 1821.5, 619), ('window x 11.06, lower arch top', arch(11.06, GROUND, 0, .66), 1828.5, 795.5), ('window x -9.54, lower arch top', arch(-9.54, GROUND, 0, .66), 1119, 809.5),
    ('column 2, block foot left', (COLUMNS[1] - .75, 93.85, FLOOR), 1232.5, 929.5), ('column 2, block right edge', (COLUMNS[1] + .75, 93.85, 1.4), 1292, None)]
PICKS['326'] += [('window x 11.06, upper arch top', arch(11.06, FIRST, 0, .66), 1212, 437), ('window x 11.06, lower arch top', arch(11.06, GROUND, 0, .66), 1247, 723), ('window x -15.88, upper arch top', arch(-15.88, FIRST, 0, .66), 236.5, 585.5),
    ('column 3, block foot right', (COLUMNS[2] + .75, 93.85, FLOOR), 503.5, 924.5)]

def edges(eye):
    """Main lines of the model as seen from `eye`: colour, world points. The windows and pilasters of a side that faces away are left out."""
    R, B, Y_ = (255, 40, 40), (30, 90, 255), (255, 200, 0); out = []; add = lambda c, *p: out.append((c, p)); xa, xb = PAV_L[1], PAV_R[0]
    for z, d, c in ((PARAPET, 0, R), (ATTIC_TOP, .2, R), (SILL, 0, B), (LIP, PROJ, R), (FRIEZE, .16, B), (ARCHI, 0, B)):
        link = WALL - CROWN['link'] - d; pf = [(PF[0] - d, link), (PF[0] - d, F - d), (PF[1] + d, F - d), (PF[1] + d, link)] if z < SILL else []
        add(c, (X0 - d, Y1 + d, z), (X0 - d, Y0 - d, z), (xa + d, Y0 - d, z), (xa + d, link, z), *[(*p, z) for p in pf], (xb - d, link, z), (xb - d, Y0 - d, z), (X1 + d, Y0 - d, z), (X1 + d, Y1 + d, z))
    for x in (X0, X1): add(R, (x, Y0, G), (x, Y0, PARAPET))
    a, b, c, d, e = X0 + .3, X1 - .3, Y0 + .3, Y1 - .3, RIDGE; l, r = [(x, YMID, e) for x in RIDGE_X]
    add(R, (a, c, EAVE), (b, c, EAVE), (b, d, EAVE), (a, d, EAVE), (a, c, EAVE), l, r, (b, c, EAVE)); add(R, l, (a, d, EAVE)); add(R, (PF[0] - PROJ, tipy, LIP), (sum(PF) / 2, tipy, APEX), (PF[1] + PROJ, tipy, LIP))
    front, west = eye[1] < Y0, eye[0] < X0
    for x in COLUMNS * front:
        for s in (-1, 1): add(Y_, *[(x + s * v, 94.6, z) for v, z in SHAFT])
        add(Y_, *[(x + u, 93.85, z) for u, z in ((-.75, FLOOR), (.75, FLOOR), (.75, 1.87), (-.75, 1.87), (-.75, FLOOR))])
    for p in PILASTERS * front:
        for x in p: add(B, (x, Y0, 2.36), (x, Y0, CAP[0]))
    def opening(k, at): t = np.linspace(0, math.pi, 25); add(Y_, at(-k.a, k.z0), *[at(-k.a * math.cos(v), k.zs + k.rise * math.sin(v)) for v in t], at(k.a, k.z0), at(-k.a, k.z0))
    wall = lambda x: WALL - (PAV if x < xa or x > xb else 0)
    for xs, k, d in ((WINDOWS, GROUND, 0), (WINDOWS + DOORS + BAYS, FIRST, 0), (DOORS, DOOR, 0), (BAYS, PDOOR, 0), (LUNETTES, LUNETTE, .09)):
        for x in xs * front: opening(k, lambda u, z: (x + u, wall(x) - d, z))
    for i, y in enumerate(SIDE_BAYS * west):
        s = X0 + SIDE; opening(LUNETTE, lambda u, z: (s - .05, y + u, z))
        for k, x in (((RECESS, s - .15), (INNER, s + .18), (ANNEX, ANNEX_X[0])) if 0 < i < 6 else ((FIRST, s), (GROUND, s))): opening(k, lambda u, z: (x, y + u, z))
    for x0, x1 in ((ANNEX_X[0], X0), (X1, ANNEX_X[1])): add(R, (x0, ANNEX_Y[0], G), (x0, ANNEX_Y[0], ANNEX_TOP), (x1, ANNEX_Y[0], ANNEX_TOP), (x1, ANNEX_Y[0], G)); opening(ANNEX, lambda u, z: ((-32, 33.5)[x0 == X1] + u, ANNEX_Y[0], z))
    x0, x1, ya, yb = STEPS; [add(B, (x0, y, z), (x1, y, z)) for y, z in ((ya, G), (yb, FLOOR))]; return out

if __name__ == '__main__':
    key, folder = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(); assert ROOT not in folder.parents and folder != ROOT, 'photo pixels stay out of the project'
    cam = CAMS[key]; big = ROOT / f'reference/refs/{key}_3840.jpg'; photo = Image.open(big if cam[6] == 3840 else ROOT / f'reference/refs/{key}.jpg').convert('RGB'); assert photo.size == tuple(cam[6:]), photo.size
    line = photo.copy(); d = ImageDraw.Draw(line)
    for colour, pts in edges(cam[0]):
        fine = [p for a, b in zip(pts, pts[1:]) for p in np.linspace(a, b, 12)]; q = project(cam, fine)
        for a, b in zip(q, q[1:]):
            if np.isfinite([*a, *b]).all() and max(abs(np.r_[a, b])) < 2e4: d.line((*a, *b), fill=colour, width=1 + cam[6] // 3000)
    line.save(folder / f'overlay_{key}.jpg', quality=90); print(f'{key}: model minus photo, in pixels of {cam[6]} and in metres at that distance (right / down)')
    worst = []
    for name, p, x, y in PICKS[key]:
        m = project(cam, p); s = (np.subtract(p, cam[0]) @ axes(cam)[2]) / cam[4]; e = [np.nan if v is None else m[i] - v for i, v in enumerate((x, y))]; worst.append(np.nanmax(np.abs(e)) * s)
        print(f'  {name:36}' + ' '.join('      -' if np.isnan(v) else f'{v:7.1f}' for v in e) + '  ' + ' '.join('     -' if np.isnan(v) else f'{v * s:6.2f}' for v in e))
    print(f'  mean of the larger difference {np.mean(worst):.3f} m, largest {max(worst):.2f} m')
    if len(sys.argv) > 3:      # outlines of a render over the photo
        g = np.asarray(Image.open(sys.argv[3]).convert('L').resize(photo.size, Image.BICUBIC), np.float32); e = np.hypot(np.gradient(g, axis=0), np.gradient(g, axis=1)) / (g + 20)
        a = np.asarray(photo).copy(); a[e > .012] = (255, 30, 30); Image.fromarray(a).save(folder / f'outline_{key}.jpg', quality=90)
