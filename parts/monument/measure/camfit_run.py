# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
import sys; sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[3] / 'tools')); import guard      # ends the script over 2 GB outside the queue
import json, sys, numpy as np
from scipy.optimize import least_squares
from camfit import *
names = [a for a in sys.argv[1:] if a in PH] or list(PH)
FP = [a[5:].split(',') for a in sys.argv if a.startswith('--fp=')]; FP = FP[0] if FP else list(PH)
g_z = [0.12]
OXS = 30
HCS = float(([a[5:] for a in sys.argv if a.startswith('--hc=')] or [30])[0])
S = {n: np.load(f'silh_{n}.npy') for n in names}
for n in names: S[n] = S[n][np.isfinite(S[n][:, 1])]
if '230' in S: S['230'] = S['230'][S['230'][:, 0] < 660]

# first guess of the turned profile from 234 (verticals are straight there, so height is linear in the row)
K0 = 27.5 / (2520 - 497); s = np.load('silh_234.npy'); s = s[np.isfinite(s[:, 1])]
zs, rs, zones = [], [], []
for a, b in ((764, 866), (1040, 1905)):
    m = (s[:, 0] >= a) & (s[:, 0] <= b); v = s[m, 0]; hw = (s[m, 2] - s[m, 1]) / 2
    hw = np.convolve(np.pad(hw, 1, mode='edge'), [.25, .5, .25], 'valid'); i = rdp(v, hw, .7)
    z = .12 + (2520 - v[i]) * K0; zs += list(z[::-1]); rs += list(hw[i][::-1] * K0); zones.append((z.min(), z.max()))
o = np.argsort(zs); Z0, R0 = np.array(zs)[o], np.array(rs)[o]; K = len(Z0); zones = sorted(zones)
# the two zones are joined by a gap segment (capital) that must not be drawn: remember the ring index where the upper zone starts
GAP = int(np.searchsorted(Z0, zones[1][0] - 1e-6))
print('rings', K, 'zones', zones, 'gap at ring', GAP)

def outline2(c, z, r, rows):
    a = outline(c, z[:GAP], r[:GAP], rows); b = outline(c, z[GAP:], r[GAP:], rows)
    return [np.where(np.isfinite(x), x, y) for x, y in zip(a, b)]

def pick_rows(n, c, z):
    s = S[n]; zr = rowz(c, s[:, 0], (s[:, 1] + s[:, 2]) / 2)
    m = np.zeros(len(s), bool)
    for a, b in ((z[0], z[GAP - 1]), (z[GAP], z[-1])): m |= (zr > a + .04) & (zr < b - .04)
    idx = np.where(m)[0]; return s[idx[::max(1, len(idx) // 220)]]

def cam_res(n, p, z, r, rows, extra):
    ph = PH[n]; c = cam(p, ph); out = []
    L, R = outline2(c, z, r, rows[:, 0])
    rob = lambda e: np.sign(e) * 1.5 * np.sqrt(2 * (np.sqrt(1 + (e / 1.5) ** 2) - 1))   # outline only: pigeons, relief and sky errors must not pull; everything else counts in full
    out += [rob(np.nan_to_num(L - rows[:, 1], nan=extra)), rob(np.nan_to_num(R - rows[:, 2], nan=extra))]
    top = S[n][0]; out.append([proj(c, [0, 0, z_top[0]])[0, 1] - top[0]])
    for l in LM.get(n, []):
        if l[0] == 'P': out.append((proj(c, l[1:4])[0] - l[4:6]))
        elif l[0] == 'V':
            a, b = proj(c, [[l[1], l[2], 0], [l[1], l[2], 20]]); t = (l[4] - a[1]) / (b[1] - a[1]); out.append([a[0] + t * (b[0] - a[0]) - l[3]])
        else:
            a, b = proj(c, [[-30, l[1], l[2]], [30, l[1], l[2]]]); t = (l[3] - a[0]) / (b[0] - a[0]); out.append([a[1] + t * (b[1] - a[1]) - l[4]])
    for u, v, what, side in FOUNT.get(n, []):
        t = tangents(c, np.array([z_f[0] if what == 'rim' else g_z[0] + z_f[1]]), np.array([FR]), FC)[0 if side < 0 else 1][0]
        out.append(t - [u, v])
    for x, y, u, v in G.get(n, []): out.append([proj(c, [x, y, g_z[0]])[0, 1] - v])
    if n not in LM: out.append([(p[0] - np.radians(ph['az'])) / np.radians(.5)])
    if ph['f0'] and n in FP: out.append([(p[6] - np.log(ph['f0'])) / ph['fs']])
    out.append([p[7] / OXS, p[8] / (150 if ph['corr'] else 1e-3) if ph['corr'] else p[8] * 1e3, p[7] * (0 if ph['corr'] else 1e3)])
    out.append([p[4] / np.radians(2), p[9] / .15] if ph['corr'] else [p[9] * 1e5])
    if n in HZ: out.append([(proj(c, c[0] + 1e6 * np.array([-np.sin(p[0] + p[3]), np.cos(p[0] + p[3]), 0]))[0, 1] - HZ[n][0]) / HZ[n][1]])
    return np.concatenate([np.ravel(x) for x in out])

z_top = [27.62]; z_f = [0.9, 0.]
# 1. each camera alone on the first-guess profile: coarse search, then refine
P0 = {}
for n in names:
    ph = PH[n]; s = S[n]; mid = s[len(s) // 2]; best = None
    for f in ([ph['f0']] if ph['f0'] else [2300, 3200, 4200]):
        for d in ph['d'] * np.array([.7, .85, 1, 1.15, 1.35]):
            for pitch in ([0.] if ph['corr'] else np.radians([0, 5, 10, 15, 20, 25, 30])):
                for oy in (np.linspace(-.5, .5, 13) * ph['H'] if ph['corr'] else [0.]):
                    p = np.array([np.radians(ph['az']), d, 1.7, 0, pitch, 0, np.log(f), 0, oy, 0])
                    c = cam(p, ph); p[3] = np.arctan((((mid[1] + mid[2]) / 2) - proj(c, [0, 0, 15])[0, 0]) / f)
                    rows = S[n][::12]; e = cam_res(n, p, Z0, R0, rows, 60); e = np.sqrt(1 + (e / 3) ** 2).sum()
                    if best is None or e < best[0]: best = (e, p)
    p = best[1]
    for it in range(3):
        rows = pick_rows(n, cam(p, ph), Z0)
        p = least_squares(lambda q: cam_res(n, q, Z0, R0, rows, 30), p, x_scale=[.02, 1, .2, .01, .01, .01, .02, 20, 50, .02]).x
    P0[n] = p; r = cam_res(n, p, Z0, R0, rows, 0)[:2 * len(rows)]
    print(n, 'alone: az %.1f d %.2f hc %.2f yaw %.2f pitch %.2f roll %.2f f %.0f off %.0f %.0f asp %.3f | outline rms %.2f px' % (np.degrees(p[0]), p[1], p[2], *np.degrees(p[3:6]), np.exp(p[6]), p[7], p[8], np.exp(p[9]), np.sqrt((r ** 2).mean())))

# 2. everything together: cameras, rings, head top, basin rim
def unpack(x):
    cams = {n: x[i * NCAM:(i + 1) * NCAM] for i, n in enumerate(names)}; o = len(names) * NCAM
    return cams, x[o:o + K], x[o + K:o + 2 * K], x[o + 2 * K], x[o + 2 * K + 1], x[o + 2 * K + 2]
def total(x, rows):
    cams, z, r, zt, zf, gz = unpack(x); z_top[0] = zt; z_f[0] = zf; g_z[0] = gz
    out = [cam_res(n, cams[n], z, r, rows[n], 0) for n in names]
    out.append(np.minimum(np.diff(z), 0) * 100)      # rings stay in order
    if FIXG: out.append([(gz - .12) * 1e3])
    return np.concatenate(out)
x = np.concatenate([P0[n] for n in names] + [Z0, R0, [z_top[0], z_f[0], .12]])
xs = np.concatenate([[.02, 1, .2, .01, .01, .01, .02, 20, 50, .02] * len(names), np.full(K, .05), np.full(K, .02), [.1, .1, .1]])
FIXG = '--fixg' in sys.argv
for it in range(4):
    cams, z, r, zt, zf, gz = unpack(x); rows = {n: pick_rows(n, cam(cams[n], PH[n]), z) for n in names}
    sol = least_squares(total, x, args=(rows,), x_scale=xs, max_nfev=120); x = sol.x
    print('round', it, 'cost', round(sol.cost, 1), 'nfev', sol.nfev, flush=True)
cams, z, r, zt, zf, gz = unpack(x)
J = sol.jac; cov = np.linalg.pinv(J.T @ J) * 2 * sol.cost / (J.shape[0] - J.shape[1]); sd = np.sqrt(np.diag(cov)); o = len(names) * NCAM
print('sd: head top %.3f ground %.3f; f (relative) %s; d %s' % (sd[o + 2 * K], sd[o + 2 * K + 2], sd[6:o:NCAM], sd[1:o:NCAM])); print('correlation head top with f of each photo', [round(cov[o + 2 * K, 6 + i * NCAM] / sd[o + 2 * K] / sd[6 + i * NCAM], 2) for i in range(len(names))])
for n in names:
    p = cams[n]; ph = PH[n]; c = cam(p, ph); L, R = outline2(c, z, r, rows[n][:, 0]); e = np.concatenate([L - rows[n][:, 1], R - rows[n][:, 2]]); e = e[np.isfinite(e)]
    dist = np.hypot(p[1], p[2] - 15); print(n, 'az %.2f d %.2f hc %.2f yaw %.2f pitch %.2f roll %.2f f %.0f (exif %s) off %.0f %.0f asp %.3f | outline rms %.2f px, median |e| %.2f px = %.1f cm' % (
        np.degrees(p[0]), p[1], p[2], *np.degrees(p[3:6]), np.exp(p[6]), ph['f0'], p[7], p[8], np.exp(p[9]), np.sqrt((e ** 2).mean()), np.median(np.abs(e)), np.median(np.abs(e)) * dist / np.exp(p[6]) * 100))
    lm = cam_res(n, p, z, r, rows[n][:0], 0); print('   other residuals (head top, landmarks, basin, priors):', lm)
print('head top z %.3f  basin rim z %.2f  ground at the monument %.3f  => total height %.2f' % (zt, zf, gz, zt - gz))
print('rings z:', z[::4]); print('shaft r at z 12.5 / 19.3: %.3f %.3f' % (np.interp(12.95, z, r), np.interp(19.3, z, r)))
json.dump(dict(names=names, cams={n: list(cams[n]) for n in names}, z=list(z), r=list(r), gap=GAP, ztop=zt, gz=gz), open('fit_new.json', 'w'))
