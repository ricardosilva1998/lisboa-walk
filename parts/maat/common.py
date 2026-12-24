# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What maat.py, station.py and quay.py share. Everything is drawn in (u, v, z) of scan.py; build.py puts it in place."""
import json, math, pathlib, sys
import numpy as np
from pictures import GAIN, SIZE
HERE = pathlib.Path(__file__).resolve().parent
sys.path.append(str(HERE.parent / 'carmo'))
from kit import FAR, L, Mesh, box, run, prism, tube, lathe, inset, strip, arc, ball, stand, pane, slab, sweep, ogive, plate, stair, loft, ccw          # noqa: F401
CUR, HGT = (json.loads((HERE / n).read_text()) for n in ('curves.json', 'heights.json'))
RND = np.random.default_rng(1908)
# colours of plain surfaces (linear); in the far version everything, near only where there is no picture
COL = dict(brick=(.33, .105, .055), brick2=(.27, .085, .048), white=(.60, .61, .60), steel=(.36, .39, .41), dark=(.045, .05, .058), glass=(.045, .052, .062), tile=(.27, .14, .095), tiles=(.80, .825, .825), lip=(.74, .73, .70), slabs=(.55, .53, .49),
           border=(.64, .63, .61), step=(.58, .53, .47), step2=(.50, .46, .41), calcada=(.40, .37, .33), rock=(.46, .42, .35), wet=(.085, .085, .055), grass=(.10, .15, .035), shrub=(.13, .10, .05), panel=(.40, .41, .41), plaster=(.70, .70, .68), cream=(.66, .58, .44), pinkred=(.36, .12, .09), ochre=(.42, .31, .18), concrete=(.45, .44, .42), asphalt=(.13, .13, .13))
# near version: material -> (picture in tex/, colour or tint, roughness, metal). A name without its own line takes COL
LOOK = dict(brick=('brick', (1.1, 1.13, 1.18), .9, 0), brick2=('brick', (1.04, 1.0, .95), .92, 0), white=('paint', (1.14, 1.15, 1.17), .6, 0), plaster=('paint', (1.0, 1.01, 1.02), .8, 0), tiles=('glaze', (1, 1, 1), .07, 0), reveal=('glaze', (1, 1, 1), .3, 0), lip=('stone', (1.08, 1.07, 1.05), .45, 0), border=('stone', (.88, .87, .86), .55, 0),
            slabs=('slabs', (1, 1, 1), .72, 0), soil=('soil', (1, 1, 1), .97, 0), painted=('painted', (1, 1, 1), .85, 0), clear=(None, (.010, .016, .022), .03, 0), ceil=(None, (.70, .705, .70), .6, 0), bulb=(None, (.95, .9, .8), .5, 0), floor=('lime', (.80, .82, .84), .42, 0), marble=('marble', (1, 1, 1), .18, 0), basalt=('paving', (.075, .08, .092), 1., 0), basalt_road=('stone', (.115, .115, .118), .95, 0), wetstep=('lime', (.80, .84, .72), .5, 0), green=(None, (.03, .10, .06), .5, 0), lamp=(None, (.72, .73, .73), .45, 0), steelwhite=(None, (.80, .81, .80), .4, 0), riser=('stone', (.80, .77, .72), .8, 0), step=('lime', (1, 1, 1), .6, 0), calcada=('paving', (.95, .94, .92), .8, 0), calcada_yard=('paving', (.47, .475, .42), .85, 0), rock=('river', (1.06, 1.07, 1.10), .9, 0), wet=('river', (.32, .34, .22), .5, 0), grass=('grass', (1, 1, 1), .95, 0), tile=('rooftile', (.80, .60, .50), .85, 0), tileorange=('rooftile', (1.5, 1.15, .9), .8, 0), roofing=('stone', (.62, .60, .56), .9, 0), corrugated=(None, (.42, .42, .40), .55, .3), sash=(None, (.60, .595, .55), .5, .1), lime_=('paint', (1.14, 1.16, 1.19), .8, 0), greystone=('stone', (.62, .62, .62), .8, 0), metal_=('stone', (1.22, 1.27, 1.34), .4, 0), concrete=('stone', (.75, .73, .69), .85, 0),
            cream=('stone', (1.26, 1.15, .96), .85, 0), cream_wall=('render', (1.22, 1.23, 1.2), .9, 0), steel=(None, (.36, .39, .41), .45, .3), greypaint=(None, (.45, .505, .54), .5, .05), glass=(None, (.022, .031, .042), .03, 0), panel=(None, (.40, .41, .41), .5, .3), dark=(None, (.03, .032, .035), .7, 0), jetty=('stone', (.055, .045, .037), .95, 0), ochre=('resin', (1.08, 1.08, 1.08), .8, 0), iron=(None, (.033, .032, .030), .55, 0), joint=(None, (.045, .043, .040), .95, 0), inox=(None, (.60, .61, .61), .28, .85), pane=(None, (.20, .21, .25), .08, 0), rail=(None, (.62, .63, .64), .4, .3))
def look(k):
    if FAR: return None, (1, 1, 1), .85, 0
    img, col, rough, metal = LOOK[k]; return img, tuple(c / GAIN.get(img, 1.1) for c in col) if img else col, rough, metal
def autouv(mat):
    s = 1. if FAR or not LOOK[mat][0] else SIZE[LOOK[mat][0]]
    def f(c, n):
        """Upright faces: along the wall and up, whatever way the wall looks; flat ones from above."""
        h = np.hypot(n[:, 0], n[:, 1])
        if mat in ('tile', 'tileorange') and not FAR: d = n[:, :2] / np.maximum(h, 1e-6)[:, None]; return np.c_[c[:, 1] * d[:, 0] - c[:, 0] * d[:, 1], -(c[:, :2] * d).sum(1) / np.maximum(n[:, 2], .2)] / s      # roof tiles run down the slope
        t = np.c_[-n[:, 1], n[:, 0]] / np.maximum(h, 1e-6)[:, None]; flat = np.abs(n[:, 2]) > .75; return np.where(flat[:, None], np.c_[c[:, 1], -c[:, 0]] if mat == 'slabs' and not FAR else c[:, :2], np.c_[(c[:, :2] * t).sum(1), c[:, 2]]) / s
    return f
def table(rows):
    """Smooth curve through rows (t, a, b, ...): f(t) -> (a, b, ...). Monotone where the rows are."""
    q = np.asarray(rows, float); x, y = q[:, 0], q[:, 1:]; h = np.diff(x)[:, None]; d = np.diff(y, axis=0) / h; m = np.zeros_like(y); s = d[:-1] * d[1:]; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    m[1:-1] = np.where(s > 0, (w1 + w2) / np.where(s > 0, w1 / np.where(d[:-1] == 0, 1, d[:-1]) + w2 / np.where(d[1:] == 0, 1, d[1:]), 1), 0); m[0], m[-1] = d[0], d[-1]
    def f(t):
        t = np.clip(np.asarray(t, float), x[0], x[-1]); i = np.clip(np.searchsorted(x, t, 'right') - 1, 0, len(x) - 2); k = h[i, 0]; a = (t - x[i]) / k; a, k = np.asarray(a)[..., None], np.asarray(k)[..., None]
        return (1 + 2 * a) * (1 - a) ** 2 * y[i] + a * (1 - a) ** 2 * k * m[i] + a * a * (3 - 2 * a) * y[i + 1] + a * a * (a - 1) * k * m[i + 1]
    return f
def grid(m, P, mat, tint=(1, 1, 1), smooth=True, flip=False, uv=None):
    """Surface through a rows x columns array of points."""
    P = np.asarray(P, float); r, c = P.shape[:2]; f = [[i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j] for i in range(r - 1) for j in range(c - 1)]
    return m.add(P.reshape(-1, 3).tolist(), [q[::-1] for q in f] if flip else f, mat, smooth, tint, None if uv is None else np.asarray(uv, float).reshape(-1, 2).tolist())
def along(p, step):
    """Points of a line at even steps."""
    p = np.asarray(p, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, s[-1], max(2, round(s[-1] / step) + 1)); return np.stack([np.interp(t, s, p[:, i]) for i in range(p.shape[1])], -1)
def left(p):
    """Unit normals in plan, to the left of the way the line runs."""
    d = np.gradient(np.asarray(p, float)[:, :2], axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; return np.stack([-d[:, 1], d[:, 0]], -1)
def ribbon(m, line, sec, mat, tint=(1, 1, 1), smooth=False, caps=True):
    """Section [(to the right of the line, up)...], counterclockwise when seen looking along the line, swept along a 3D line and always upright."""
    p = np.asarray(line, float); n = -left(p); k = len(sec); P = [(q[0] + w[0] * a, q[1] + w[1] * a, q[2] + b) for q, w in zip(p, n) for a, b in sec]; c = len(p)
    m.add(P, [[i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j] for i in range(c - 1) for j in range(k)] + ([list(range(k))[::-1], [(c - 1) * k + j for j in range(k)]] if caps else []), mat, smooth, tint)
