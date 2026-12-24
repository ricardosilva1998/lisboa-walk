# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The seven photo cameras solved in docs/square/east.md, and 1274 (solved here on the windows of N23 to N27, the column and the north fountain, within 14 px of 3840), in pixels of the files in reference/refs/ (all files have the size the study used).
Position; yaw from +Y towards +X, pitch up, roll (degrees); focal length (mm on 36 mm film); downward shift of the picture centre (px); width, height."""
import math, numpy as np
CAMS = {'1054': ((-53.4, -173.7, 41.4), 26.8, -8.8, -1.6, 111, 3, 1920, 1280),
        '1091': ((-100.6, -171.3, 28.6), 34.9, -4.6, -1.0, 87.8, -13, 3840, 2560),
        '1058': ((-95.6, -180.1, 34.8), 25.8, -3.3, .6, 35.4, -20, 3840, 1838),
        '208': ((-20.7, 1.2, 1.8), 87.6, 11.1, 1.4, 22.2, 232, 3840, 2880),
        '183': ((-24.1, -10.0, 1.8), 134.7, 7.2, -2.8, 34.0, -38, 1280, 731),
        '18': ((36.3, 4.2, 1.9), 35.1, -4.4, .3, 26.6, -13, 3840, 2891),
        '189': ((27.4, -13.0, 2.7), 42.2, 9.3, -1.5, 37.5, 31, 1280, 1038),
        '1274': ((-5.0, 61.9, 1.4), 163.2, 9.2, -.84, 25.8, 0, 3840, 1817)}
FILE = {k: f'{int(k):03d}_3840.jpg' for k in CAMS}

def axes(cam):
    """Right, down and forward of the camera in the world."""
    y, p, r = (math.radians(a) for a in cam[1:4]); fwd = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)])
    right = np.array([math.cos(y), -math.sin(y), 0]); down = np.cross(fwd, right)
    return math.cos(r) * right - math.sin(r) * down, math.cos(r) * down + math.sin(r) * right, fwd

def project(cam, p):
    """World points to photo pixels; not a number behind the camera."""
    q = (np.asarray(p, float) - cam[0]) @ np.stack(axes(cam)).T; f = cam[4] / 36 * cam[6]
    with np.errstate(all='ignore'): return np.where(q[..., 2:] > .5, np.stack([cam[6] / 2 + f * q[..., 0] / q[..., 2], cam[7] / 2 + cam[5] + f * q[..., 1] / q[..., 2]], -1), np.nan)

def hit(cam, px, point, normal):
    """Where the line of sight through a pixel meets the plane through point."""
    f = cam[4] / 36 * cam[6]; d = np.array([(px[0] - cam[6] / 2) / f, (px[1] - cam[7] / 2 - cam[5]) / f, 1]) @ np.stack(axes(cam)); n = np.asarray(normal, float)
    return np.asarray(cam[0]) + d * (n @ (np.asarray(point, float) - cam[0]) / (n @ d))
