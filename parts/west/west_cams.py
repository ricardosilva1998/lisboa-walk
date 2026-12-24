# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos (docs/square/west.md, 1193 and 84 from surroundings.md) for overlay.py and preview.py, with the camera maths of parts/north/cameras.py.
Position; heading from +Y towards +X, pitch up, roll in degrees; focal length and downward shift of the picture centre in pixels of the photo's size."""
import pathlib, sys, numpy as np
sys.path.append(str(pathlib.Path(__file__).resolve().parents[1] / 'north'))
from cameras import axes, project
CAMS = {'1292': ((4.77, 41.27, 2.99), 320.03, -1.11, -.31, 1703.8, 132.3, 3840, 2074), '1293': ((-.84, 39.49, 4.26), 340.13, .15, .37, 1658.6, 85.2, 3840, 1711),
        '15': ((-11.19, 2.23, 3.23), 269.94, 12.56, 1.0, 1802.4, 5.3, 1920, 2560), '12': ((-3.71, 1.41, 2.52), 271.13, 8.93, .34, 4538.6, .9, 1920, 2560),      # both solved again with the side walls and the end wall of Calçada do Carmo from the laser scan; taken from the steps of the column, so the eye is high
        '82': ((42.75, -100.00, 1.67), 333.78, 9.26, .22, 3854.5, 33.6, 3840, 2560), '88': ((19.50, -8.16, 1.78), 238.87, 5.49, 1.19, 1290.2, 18.8, 1920, 1280),
        '187': ((-27.63, 61.82, 3.94), 225.89, 1.13, -2.34, 914.2, -7.8, 1280, 852), '186': ((-39.57, 88.06, 3.45), 174.33, 3.30, -1.74, 1220.2, 29.5, 1280, 964),
        '1193': ((32.27, -61.13, 1.49), 244.28, 9.39, -.45, 2902.1, 76.7, 3840, 1817), '84': ((11.37, 4.74, 1.70), 349.40, 7.13, .84, 2906.2, 0, 3840, 2880)}      # 84: solved again on the theatre, the basin and house G2 (7 px); the table's camera is 25 px off at the left edge, where our houses stand
def on_plane(photo, px, py, axis, value):
    """World point where the ray through a photo pixel meets the plane axis (0 x, 1 y, 2 z) = value."""
    c = CAMS[photo]; f, shift, w, h = c[4:]; d = np.array([(px - w / 2) / f, (py - h / 2 - shift) / f, 1]) @ np.stack(axes(c)); return np.array(c[0]) + d * (value - c[0][axis]) / d[axis]
