# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""King Carlos I before the Palácio da Ajuda: green bronze, uniform with sash and epaulette, long robe over his left shoulder and round the hips, trailing over the block. The face is invented, no portrait.
    PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
    python3 tools/slot.py $PY -W ignore parts/statues/king_ajuda.py [look]    -> cache/king_ajuda{,_far}.npz (v, f, n, col linear); look: pictures only
Metres; origin = middle under his own bronze block, front towards +x, +y to the viewer's right, z up. 3.0 m high with the block; the zone measures the real height and scales. Photos: ajuda-262, 261, 266."""
import math, pathlib, sys; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import cap      # memory guard
import numpy as np
from albuquerque import tool, finish, head, rid
from republic import cloud
from sdf import Field, V, smooth
import arch_out as O
F = np.float32; UP = .17; SC = 3.0 / 1.955
def tunic(vox=.0036):
    """The uniform's body, a piece of its own so that panel, buttons, seams and collar survive the thinning."""
    f = Field((-.27, -.26, UP + .70), (.27, .22, UP + 1.56), vox); t, e = tool(f); U_ = UP
    def cloth_(X, Y, Z, U):
        front = Y < F(-.03); w = F(.052) + F(.16) * np.clip(Z - F(U_ + 1.06), 0, .30); a = np.abs(X); d = np.where(front, -F(.010) * smooth(.004, -.004, a - w), 0)      # raised double-breasted panel, wider towards the shoulders
        d = d + np.where(front, F(.007) * np.exp(-(X / F(.0035)) ** 2), F(.007) * np.exp(-(X / F(.004)) ** 2) + F(.006) * np.exp(-((a - F(.085) - F(.25) * np.clip(Z - F(U_ + 1.0), 0, 1) ** 2) / F(.004)) ** 2))      # closing edge; seams of the back
        pull = np.exp(-((Z - F(U_ + 1.27)) / F(.09)) ** 2) * np.clip(a * 9 - .75, 0, 1); d = d - F(.012) * pull * rid(a * 30 + Z * 34) - F(.014) * rid(U[1] * 6) * smooth(U_ + .97, U_ + .88, Z); return d.astype(F)      # folds at the armpits, skirt in folds
    t([(0, .01, U_ + .72), (0, .005, U_ + .88), (0, .0, U_ + 1.00), (0, -.004, U_ + 1.10), (0, -.004, U_ + 1.24), (0, .004, U_ + 1.37), (0, .012, U_ + 1.45), (0, .014, U_ + 1.48)], [.222, .206, .188, .192, .204, .182, .100, .070], [.176, .164, .150, .152, .152, .122, .088, .070], .02, 16, fold=cloth_)
    f.d = np.maximum(f.d, F(U_ + .74) - f.ax[2][None, None]).astype(F); t([(-.192, -.02, U_ + 1.01), (-.12, -.126, U_ + 1.01), (0, -.158, U_ + 1.01), (.12, -.126, U_ + 1.01), (.192, -.02, U_ + 1.01), (.12, .120, U_ + 1.01), (0, .150, U_ + 1.01), (-.12, .120, U_ + 1.01), (-.192, -.02, U_ + 1.01)], [.026] * 9, [.011] * 9, .003)      # belt all round
    for k, h in enumerate((1.09, 1.17, 1.25, 1.33)):
        x = .040 + .15 * (h - 1.06); g = f.d[:, :, int((U_ + h - f.lo[2]) / f.h)]
        for q in (-1, 1): i = int((q * x - f.lo[0]) / f.h); y = f.lo[1] + f.h * np.argmax(g[i] < 0); e((q * x, y - .002, U_ + h), (.0135, .0125, .0135), .001)      # buttons on the cloth itself
    t([(-.170, -.020, U_ + 1.425), (-.120, -.125, U_ + 1.345), (-.030, -.176, U_ + 1.20), (.075, -.172, U_ + 1.07), (.130, -.150, U_ + 1.02)], [.034] * 5, [.012] * 5, .003); t([(0, .020, U_ + 1.43), (0, .012, U_ + 1.475), (0, .006, U_ + 1.530)], [.088, .079, .075], [.090, .081, .077], .004); t([(0, .010, U_ + 1.522), (0, .008, U_ + 1.534)], [.080, .080], [.082, .082], .002)      # sash, high collar with its edge
    for z, w in ((1.355, .020), (1.355, .0)): e((.105 + w, -.134 + .3 * w, U_ + z - .03), (.017, .009, .021), .002)      # two orders on the breast
    v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def man(vox=.0052):
    f = Field((-.56, -.50, -.01), (.56, .46, 1.72), vox); t, e = tool(f); X, Y, Z = f.box(f.lo, f.lo + f.h * (f.n - 1), 0)[1]; U_ = UP; parts = []
    def cut(): parts.append(f.d.copy()); f.d[:] = 1
    # his right arm hangs, cuff, half closed hand; epaulette with fringe
    t([(-.185, .010, U_ + 1.365), (-.232, .015, U_ + 1.22), (-.255, .010, U_ + 1.07), (-.272, -.020, U_ + .92), (-.285, -.045, U_ + .79)], [.076, .080, .070, .060, .054], [.080, .078, .068, .060, .056], .02, fold=lambda X, Y, Z, U: -F(.012) * np.exp(-((U[0] - F(.48)) / F(.13)) ** 2) * rid(U[0] * 34 + 1.4 * np.sin(U[1])) - F(.005) * rid(U[1] * 2 + 8 * U[0]))
    t([(-.281, -.034, U_ + .845), (-.286, -.046, U_ + .775)], [.061, .062], k=.004); e((-.303, -.062, U_ + .715), (.034, .044, .055), .010)
    for j in range(4): t([(-.318, -.100 + .021 * j, U_ + .695), (-.316, -.106 + .021 * j, U_ + .645), (-.288, -.098 + .021 * j, U_ + .618)], [.0125, .0120, .0100], k=.004)
    t([(-.285, -.095, U_ + .740), (-.268, -.120, U_ + .695), (-.272, -.118, U_ + .660)], [.014, .013, .010], k=.006)
    cut(); t([(-.236, .008, U_ + 1.46), (-.240, .010, U_ + 1.32)], [.076, .076], [.090, .090], .003, 8, up=V(0, 1, 0), fold=lambda X, Y, Z, U: -F(.007) * rid(U[1] * 13)); f.d = np.maximum(f.d, np.maximum(Z - F(U_ + 1.418), F(U_ + 1.362) - Z)).astype(F); e((-.222, .008, U_ + 1.424), (.098, .092, .013), .003); cut()
    # robe: heavy skirt of cloth from the hips to the block, trailing to his right; deep upright folds
    deep = lambda X, Y, Z, U: -(F(.034) * rid(U[1] * 3.5 + 1.1 * np.sin(Z * 3.2) + 1.2 * X) + F(.010) * rid(U[1] * 8 + Z * 6)) * np.clip((F(U_ + .98) - Z) * 3, 0, 1)
    t([(-.03, .03, U_ + .96), (-.03, .035, U_ + .72), (-.045, .04, U_ + .42), (-.06, .04, U_ + .16), (-.07, .03, U_ + .02)], [.215, .245, .265, .290, .345], [.175, .190, .205, .230, .285], .02, 14, fold=deep)
    t([(.150, -.190, U_ + .74), (.165, -.225, U_ + .46), (.170, -.265, U_ + .18), (.185, -.315, U_ + .02)], [.090, .105, .115, .100], [.050, .056, .060, .046], .035, 14, fold=lambda X, Y, Z, U: -F(.026) * rid(U[1] * 2.5 + U[0] * 3))      # the cloth closes in front of both legs and falls to the block
    cut()
    # cape from the left shoulder down the back
    t([(.02, .060, U_ + 1.45), (.055, .070, U_ + 1.36), (.085, .070, U_ + 1.18), (.095, .070, U_ + .95), (.090, .075, U_ + .70), (.085, .080, U_ + .40), (.080, .080, U_ + .04)], [.120, .215, .262, .275, .270, .262, .300], [.075, .125, .160, .178, .185, .195, .240], .02, 14, fold=lambda X, Y, Z, U: -(F(.026) * rid(U[1] * 4 + 1.3 * np.sin(Z * 4 + 1)) + F(.008) * rid(U[1] * 9 - Z * 5)) * np.clip((F(U_ + 1.44) - Z) * 3, 0, 1))
    side = np.maximum(F(.115) + F(.10) * np.clip((F(U_ + 1.05) - Z) * 1.2, 0, 1) - X, F(.02) - Y - F(.10) * np.clip(X - F(.05), 0, 1)); f.d = np.maximum(f.d, side * F(.8)).astype(F); cut()
    # his left arm comes out of the cape, hand on the hilt; the swag round the hips with its hanging point
    slv = lambda X, Y, Z, U: -F(.016) * rid(U[0] * 22 + 1.5 * np.sin(U[1])) - F(.006) * rid(U[1] * 3)
    t([(.205, .010, U_ + 1.37), (.285, .010, U_ + 1.20), (.310, -.040, U_ + 1.04), (.240, -.180, U_ + .955), (.170, -.235, U_ + .925)], [.092, .110, .110, .082, .058], [.098, .115, .110, .085, .058], .02, fold=slv); e((.130, -.262, U_ + .905), (.046, .034, .032), .010)
    for j in range(4): t([(.122 - .012 * j, -.285, U_ + .925 - .017 * j), (.085 - .010 * j, -.302, U_ + .905 - .017 * j), (.070 - .006 * j, -.288, U_ + .878 - .015 * j)], [.0135, .0130, .0100], k=.005)
    e((.080, -.285, U_ + .955), (.026, .026, .030), .004); t([(.082, -.278, U_ + .90), (.115, -.262, U_ + .74), (.150, -.225, U_ + .36)], [.022, .020, .012], [.014, .012, .008], .004); t([(.030, -.285, U_ + .860), (.140, -.272, U_ + .855)], [.013, .013], k=.004); e((.095, -.300, U_ + .800), (.034, .030, .042), .006, disp=lambda X, Y, Z, U: -F(.007) * rid(X * 90))
    cl = lambda q, a: lambda X, Y, Z, U: -F(a) * rid(U[1] * 2.5 + U[0] * 4 + q) - F(.006) * rid(U[0] * 17 + q)
    t([(-.235, -.03, U_ + .965), (-.170, -.165, U_ + .900), (-.050, -.235, U_ + .830), (.060, -.260, U_ + .845)], [.040, .062, .078, .055], [.030, .040, .046, .036], .02, 14, fold=cl(0, .020)); t([(-.245, -.04, U_ + .87), (-.170, -.185, U_ + .760), (-.040, -.245, U_ + .690), (.050, -.255, U_ + .790)], [.045, .080, .085, .045], [.032, .042, .044, .032], .02, 14, fold=cl(1, .024))
    t([(-.130, -.205, U_ + .72), (-.020, -.240, U_ + .56), (.060, -.250, U_ + .40), (.095, -.250, U_ + .26)], [.110, .100, .062, .012], [.036, .034, .026, .010], .02, 14, up=V(.2, -1, 0), fold=cl(2, .020))
    t([(-.05, -.235, U_ + .55), (-.085, -.265, U_ + .30), (-.160, -.300, U_ + .10), (-.300, -.330, U_ + .015), (-.410, -.290, U_ - .02)], [.070, .085, .095, .080, .035], [.040, .044, .050, .042, .025], .025, 14, fold=cl(3, .026)); cut()
    # block with its foot plate
    box = lambda a, b, z0, z1: np.maximum(np.maximum(np.abs(X) - F(a), np.abs(Y + F(.01)) - F(b)), np.maximum(F(z0) - Z, Z - F(z1))); f.d = np.minimum(box(.405, .355, 0, UP + .004), box(.430, .380, 0, .085)).astype(F); parts.append(f.d); d = parts[0]
    for p in parts[1:]: d = np.minimum(d, p)
    f.d = np.maximum(d, -Z).astype(F); v, q = f.mesh(); return O.main_pieces(v, O.tris(q), .002)[:2]
def green(v, n, a):
    b = V(84, 100, 72) * (1 + .15 * cloud(v, .07, 6))[:, None]; run = np.clip(cloud(v * (1, 1, .16), .07, 4) * .9 + .35 * n[:, 2] + .15, 0, 1)[:, None] * .65; b = b + (V(122, 164, 140) - b) * run; dark = np.clip(cloud(v * (1, 1, .2), .10, 9) - .35, 0, 1)[:, None] * .7; b = b + (V(44, 58, 52) - b) * dark; return np.clip(b * (1 - .62 * np.clip(a, 0, 1))[:, None], 4, 255)
if __name__ == '__main__':
    finish('king_ajuda', [(*man(), 11500, 700), (*tunic(), 5000, 150), (*head('moustache', .55, False, 'combed', -.42, (0, -.045, UP + 1.652)), 4500, 200)], 'look' in sys.argv, SC, green, ((V(.5, -9, -1.5), V(0, 0, 1.5), 3.4), (V(-8, -4, -1), V(0, 0, 1.5), 3.4), (V(3.5, 8, -1), V(0, 0, 1.5), 3.4), (V(-1.2, -5, 1.6), V(0, 0, 2.55), 1.2)))
