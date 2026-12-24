# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 29, BessaHotel Liberdade: cream stone front of about 1890, eight bowed windows a floor, as in 2022. Measures, sources, guesses: no29.md. Everything is drawn by houses4.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no29.py -- --shot front,close        no29.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -(39.2 - o)), y = s + 39.5 (northwards, to the right seen from the avenue), z up."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import houses4
from houses4 import *
start('no29', 'west', -39.5, 39.2); E = 22.3; P_ = E / 8
Q.update(E=E, C=[P_ * (k + .5) for k in range(8)], W=1.24, FL=[(13.55, 16.75, .28, 'in'), (18.05, 20.75, .24, 'in'), (21.75, 24.35, .20, 'c'), (25.10, 27.25, .18, 'e')], WALL=(.60, .555, .455), STONE=(.57, .54, .465), SASH=(.70, .70, .67), SIDE=None, ROW=0,
    STRIPS=[(0, .30), (P_ * 5 - .22, P_ * 5 + .22), (E - .30, E)], LEDGES=[17.62], CO=(27.75, 28.75), MAN=[(-.45, 28.75), (-1.7, 33.2), (-9., 36.4), (-13., 36.6)], DORM=(29.0, 31.5), SLATE=(.13, .13, .14), TOP=(.33, .15, .09), STACKS=[(-6., .5), (-6., 19.8)],
    SHOPS=[(.55, 3.75, 'shop'), (4.35, 7.55, 'shop'), (8.15, 11.35, 'shop'), (11.95, 13.55, 'gate'), (14.4, 17.7, 'shop'), (18.3, 21.75, 'shop')], SHOP=(12.0, .52), SIGN=[(.62, .60, .55), (.03, .03, .033), (.62, .60, .55)], AWN=(4, 5), CLOTH=(.035, .05, .045), METAL=(.03, .032, .034), DOOR=(.03, .05, .042),
    PIPES=(P_ * 5 + .42,), PIPE=(.50, .48, .42), AIR=[(20.9, 14.0)], WEAR=(29, (.68, .635, .54), (.30, .26, .20)))
CAMS = dict(front=((30., 11., 10.2), (0, 11., 19.5), 24), close=((9., 4., 10.), (0, 9.5, 13.), 22), roofs=((40., 40., 42.), (-4., 11., 26.), 30))
BLOCKS = [(-20, -.1, -19.5, -.02, 6, 30.3, (.62, .60, .56)), (-20, -.1, E + .02, E + 29, 6, 30, (.62, .42, .45))]; EYES = ((3., 3., 9.9), (3., 16., 9.9), (12., 7., 10.), (14., -10., 10.), (15., 30., 10.), (30., 11., 10.), (40., 40., 42.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, {}, CAMS, {}, BLOCKS, eyes=EYES, look=(.1, E - .1, 8.8, 36.), limit=(40000, 7e6))
