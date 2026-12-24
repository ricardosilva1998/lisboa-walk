# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Each photo alone: camera + one scale factor on the jointly fitted profile (fit1.json). Shows what size each photo wants and how well it knows it.
options: --nof (no focal prior)  --hc (camera height prior 1.6 +- 0.25)"""
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import sys, json, numpy as np
from scipy.optimize import least_squares
from camfit import *
sys.argv_keep = sys.argv; A = sys.argv[1:]; sys.argv = sys.argv[:1] + [a for a in A if a in PH]
src = open('camfit_run.py').read(); exec(src[:src.index('# 1. each camera alone')])
F = json.load(open('fit_column.json')); Zf, Rf, ZT = np.array(F['z']), np.array(F['r']), F['ztop']; GZ = F['gz']; GAP = F['gap']
R_ = np.radians
INIT = {'230': [R_(-7), 68, 1.5, R_(-13.6), 0, 0, np.log(1586), 0, 150, 0], '234': [R_(14.8), 47, .7, R_(-4), 0, 0, np.log(3500), -150, 730, 0]}
usef = '--nof' not in A; usehc = '--hc' in A
def res(q, n, rows, extra=0):
    p, kap = q[:10], q[10]; g_z[0] = q[12]; z = g_z[0] + kap * (Zf - GZ); z_top[0] = g_z[0] + kap * (ZT - GZ); z_f[0] = q[11]; z_f[1] = q[13]
    r = cam_res(n, p, z, Rf * kap, rows, extra)
    return np.concatenate([r, [(kap - 1) * 1e4 if '--fixk' in A else 0.]])
OUT = {}
for n in names:
    ph = PH[n]
    if not usef: ph['fs'] = 100
    best = None
    for k in ((1,) if '--fixk' in A else (.9, 1, 1.1)):
        p = np.array(list(F['cams'].get(n, INIT.get(n)))[:10] + [k, .8, GZ, -.4]); p[1] *= k; p[2] = 1.6
        for it in range(5):
            rows = pick_rows(n, cam(p[:10], ph), p[12] + p[10] * (Zf - GZ))
            sol = least_squares(res, p, args=(n, rows, 30 if it < 2 else 0), x_scale=[.02, 1, .2, .01, .01, .01, .02, 20, 50, .02, .02, .1, .2, .2]); p = sol.x
        if best is None or sol.cost < best[0]: best = (sol.cost, p, sol, rows)
    _, p, sol, rows = best
    r = res(p, n, rows); no = 2 * len(rows); J = sol.jac; cov = np.linalg.pinv(J.T @ J) * 2 * sol.cost / max(1, len(r) - len(p)); sd = np.sqrt(np.diag(cov))
    print(n, 'az %.1f d %.2f hc %.2f yaw %.2f pitch %.2f roll %.2f f %.0f (exif %s) off %.0f %.0f asp %.3f | scale %.4f (+-%.4f) rim %.2f, ground at monument %.2f, basin foot %.2f below it | total height %.2f | outline rms %.2f px' % (
        np.degrees(p[0]), p[1], p[2], *np.degrees(p[3:6]), np.exp(p[6]), ph['f0'], p[7], p[8], np.exp(p[9]), p[10], sd[10], p[11], p[12], -p[13], p[10] * (ZT - GZ), np.sqrt((r[:no] ** 2).mean())))
    print('   rest:', r[no:])
    OUT[n] = dict(p=list(p[:10]), kappa=p[10], rim=p[11], gz=p[12], basin_foot=p[12] + p[13])
json.dump(OUT, open('cams_one.json', 'w'))
