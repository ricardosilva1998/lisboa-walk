# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Straightens photo 47 (whole compass rose, from the monument's top): camera from the 8 arrow tips on the inner disc. Prints its size and place; with a folder as argument it writes a straightened picture there, to look at only.
uv run -q --with numpy --with scipy --with pillow python parts/padrao/measure/rose.py <photo> <out.jpg>"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import sys
import numpy as np
from scipy.optimize import least_squares
TIPS = np.array([(808, 165), (1358, 260), (1708, 608), (1638, 1073), (1090, 1365), (422, 1230), (122, 793), (316, 370)], float)      # clockwise from the far (north) one
W, H = 1920, 1440
def cam(p):
    a, b, r = p[:3]; ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b); fw = np.array([sa * cb, ca * cb, sb]); rt = np.array([ca, -sa, 0]); up = np.cross(rt, fw); return rt * np.cos(r) + up * np.sin(r), up * np.cos(r) - rt * np.sin(r), fw
def pix(p, P):      # unknowns: heading, pitch, roll, focal length / width, camera x y (disc radii; height = 1/R known up to scale), turn of the arrows
    rt, up, fw = cam(p); d = np.column_stack([P, np.zeros(len(P))]) - [p[4], p[5], p[6]]; z = d @ fw; return np.column_stack([W / 2 + p[3] * W * (d @ rt) / z, H / 2 - p[3] * W * (d @ up) / z])
def tips(t): a = t + np.arange(8) * np.pi / 4; return np.column_stack([np.sin(a), np.cos(a)])
def solve():
    r = least_squares(lambda p: (pix(p, tips(p[7])) - TIPS).ravel(), [0, -.75, 0, 1.2, 0, -5, 4, -.1]); return r.x, np.abs(r.fun).max()
if __name__ == '__main__':
    p, e = solve(); print('worst error px', e.round(1), 'heading pitch roll', np.degrees(p[:3]).round(1), 'f/w', p[3].round(2), 'camera in disc radii', p[4:7].round(2), 'arrows turned', np.degrees(p[7]).round(1))
    R = 49. / p[6]; print('disc radius if the eye is 49.0 m above the paving:', R.round(2), 'camera north of centre', (p[5] * R).round(1), 'east', (p[4] * R).round(1))
    if len(sys.argv) > 2:
        from PIL import Image
        im = Image.open(sys.argv[1]).convert('RGB').resize((W, H)); n = 1500; k = 1.9; g = (np.arange(n) - n / 2) / (n / 2) * k; X, Y = np.meshgrid(g, -g); q = pix(p, np.column_stack([X.ravel(), Y.ravel()])); a = np.asarray(im); i = q.round().astype(int); ok = (i[:, 0] >= 0) & (i[:, 0] < W) & (i[:, 1] >= 0) & (i[:, 1] < H); o = np.zeros((n * n, 3), np.uint8); o[ok] = a[i[ok, 1], i[ok, 0]]; Image.fromarray(o.reshape(n, n, 3)).save(sys.argv[2], quality=90)
