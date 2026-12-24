# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Avenida da Liberdade 49, Edificio Liberdade: pink front of about 1890 with white stone, on the corner of the lane before no. 59, as in 2022. Measures, sources, guesses: no49.md. Everything is drawn by houses4.py.
python3 tools/slot.py blender -b --factory-startup -P parts/avenida/no49.py -- --shot front,close        no49.blend, .glb, _far.glb and pictures
Frame: o metres out from the house line (u = -(39.35 - o)), y = s + 17.2 (northwards, to the right seen from the avenue), z up. The front goes round a cut corner into the lane."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import houses4
from houses4 import *
start('no49', 'west', -17.2, 39.35); E = 29.4; P_ = E / 7
Q.update(E=E, C=[P_ * (k + .5) for k in range(7)], W=1.42, FL=[(14.10, 17.35, .22, 'c'), (18.60, 21.45, .20, 'in'), (22.55, 25.10, .18, 'in'), (26.00, 28.20, .16, 'e')], WALL=(.60, .385, .415), STONE=(.63, .61, .56), SASH=(.70, .70, .67), SIDE=([(0, E), (-1.55, E + 1.4), (-13.15, E + 1.4)], [2.0, 5.3, 8.6]), ROW=1,
    STRIPS=[(0, .42), (E - .42, E)], LEDGES=[18.05, 22.05], CO=(28.75, 29.85), MAN=[(-.45, 29.85), (-1.9, 35.4), (-8., 39.4), (-13., 39.6)], DORM=(30.2, 32.9), SLATE=(.12, .12, .13), TOP=(.33, .15, .09), STACKS=[(-6., 9.), (-6., 20.)],
    SHOPS=[(P_ * k + .55, P_ * k + P_ - .55, 'shop') if k != 3 else (P_ * 3.5 - .95, P_ * 3.5 + .95, 'gate') for k in range(7)], SHOP=(12.5, .55), SIGN=[(.03, .03, .033), (.60, .58, .54), (.05, .07, .06)], AWN=(0, 1, 5), CLOTH=(.055, .058, .065), METAL=(.03, .032, .034), DOOR=(.030, .055, .042),
    PIPES=(P_ * 3, P_ * 5), PIPE=(.52, .36, .38), AIR=[], WEAR=(49, (.66, .47, .49), (.30, .20, .20)))
CAMS = dict(front=((30., 14., 10.4), (0, 14.5, 20.5), 22), close=((9., 21., 10.4), (0, 14.5, 13.4), 22), lane=((9., 38., 10.6), (-2., 27., 18.), 24), roofs=((40., 50., 44.), (-4., 15., 27.), 30))
BLOCKS = [(-20, -.1, -22.3, -.02, 6, 28.7, (.60, .56, .46)), (-20, -.1, 38.5, 50, 6, 30, (.6, .58, .55))]; EYES = ((3., 3., 10.2), (3., 21., 10.4), (12., 7., 10.2), (14., -10., 10.2), (15., 42., 10.8), (30., 14., 10.4), (40., 50., 44.))
if __name__ == '__main__': run(__file__, PARTS, FARPARTS, {}, CAMS, {}, BLOCKS, eyes=EYES, look=(.1, E - .1, 9.2, 39.), limit=(40000, 7e6))
