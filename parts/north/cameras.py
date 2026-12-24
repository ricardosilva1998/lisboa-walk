# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras of the photos, shared by overlay.py and preview.py. Position; heading from +Y towards +X, pitch up, roll (degrees); focal length and
downward shift of the principal point in pixels of the photo's own size. Photos with upright walls get no pitch but a shift.
306 is the solution of docs/square/surroundings.md, untouched. The others start from brief section 8 and were refitted on the points listed in overlay.py;
the eye heights of 334 and 326 (4.5 and 2.8 m) show that those pictures were straightened: they match to about .2 m only and are no standpoints.
With the portico's depth left free, 303 and 326 both fit best at 5.0 m between wall and column axes, the depth of north.md."""
import math, numpy as np
CAMS = {'306': ((-.05, 5.83, 1.84), .68, -.53, -.18, 4059.7, 223.4, 3840, 1957),
        '303': ((30.05, 80.01, 2.02), -44.44, 0, -.29, 1574.0, 316.9, 1920, 1282), '334': ((13.51, 17.73, 4.46), -18.95, 8.17, -1.20, 2740.3, -215.0, 1920, 1280), '326': ((13.59, 77.87, 2.78), -34.39, 15.97, .95, 1135.3, 0, 1280, 1002),
        '325': ((24.07, 64.39, 1.75), 14.92, 5.62, -1.07, 1225.2, 0, 1280, 852), '300': ((-96.41, 139.37, 1.73), 101.40, 0, 0, 2989.4, 502.8, 3840, 2160)}
def axes(cam):
    """Right, down and forward of the camera in the world."""
    _, yaw, pitch, roll = cam[:4]; y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    fwd = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)]); right = np.array([math.cos(y), -math.sin(y), 0]); down = np.cross(fwd, right)
    return math.cos(r) * right - math.sin(r) * down, math.cos(r) * down + math.sin(r) * right, fwd
def project(cam, p):
    """World points to photo pixels; not a number behind the camera."""
    R = np.stack(axes(cam)); q = (np.asarray(p, float) - cam[0]) @ R.T; f, shift, w, h = cam[4:]
    with np.errstate(all='ignore'): return np.where(q[..., 2:] > .5, np.stack([w / 2 + f * q[..., 0] / q[..., 2], h / 2 + shift + f * q[..., 1] / q[..., 2]], -1), np.nan)

# the views of BRIEF.md section 8 (free cameras): position, aim, lens, picture, exposure. preview.py --views front,west2
VIEWS = dict(front=((-.8, 9.8, 1.75), (1.1, 99.6, 6.1), 36.6, (1280, 653), 2), oblique=((15.1, 11.8, 1.75), (-14.6, 99.6, 10.1), 54.9, (1280, 853), 2), portico=((29.4, 80.3, 1.75), (11.0, 99.6, 7.6), 28.6, (1280, 855), 2),
             portico2=((14.7, 76.9, 1.75), (-1.3, 99.6, 10.5), 34.4, (1280, 1002), 2), corner=((25.4, 66.7, 1.75), (33.4, 99.6, 5.2), 32.1, (1280, 852), 2), under=((.6, 83.5, 1.7), (.8, 99.6, 8.1), 26, (853, 1280), 2),
             west=((-96.2, 138.1, 1.75), (-29.9, 126.0, 13.1), 27.8, (1280, 720), 0), west2=((-47.6, 114.0, 1.7), (-29.9, 114.5, 9.0), 31.7, (1280, 960), 0), walk=((21, 95.5, 1.7), (26, 99.6, 3), 28, (1280, 853), 2),
             lamp=((24, 83, 1.7), (15.72, 94.94, 3.75), 72, (853, 1280), 2),
             attic=((20, 70, 1.7), (21.5, 99.6, 14.5), 95, (1280, 853), 2), tympanum=((2, 60, 1.7), (.8, 99.6, 14.8), 75, (1280, 700), 2), floor=((2.2, 93.2, 2.6), (.9, 99.6, .9), 24, (1280, 853), 2), far=((4, -50, 1.7), (.8, 99.6, 11), 60, (1280, 653), 2), roof=((-60, 40, 30), (0, 110, 16), 50, (1280, 853), 0),
             capital=((20.5, 85, 1.7), (19.7, 99.4, 11.1), 260, (1280, 853), 2), colcap=((4, 84, 1.7), (2.4, 94.6, 11.1), 200, (1280, 853), 2), panels=((22.5, 78, 1.7), (25.3, 99.6, 16.1), 130, (1280, 520), 2),
             plinth=((-25.2, 96.4, 1.7), (-27.3, 99.6, 1.6), 30, (1280, 853), 2), pier=((-37.4, 110.6, 1.7), (-34.1, 112.4, 2.4), 28, (960, 1200), 0), steps=((3.2, 89.6, 1.65), (.6, 95, .9), 28, (1280, 853), 2), east=((60, 90, 1.75), (31.4, 115, 9), 28, (1280, 853), 2), back=((10, 165, 12), (0, 129, 8), 30, (1280, 720), 0))
VIEWS |= dict(arcade3=((-40, 112, 1.7), (-34, 116, 2.6), 28, (1280, 853), 2), dots80=((.8, 16, 1.7), (.8, 94, 13.5), 75, (1280, 853), 2), wings80=((-20, 22, 1.7), (-22, 99.6, 13), 75, (1280, 853), 2))      # as in web.mjs
