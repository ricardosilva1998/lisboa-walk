# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Paving of small stones, one by one, with the tool of parts/calcada/stones.py: the waves of Belém (Rossio's pattern 2.09 times as large, stones of the same size) and the plain field.
python3 tools/slot.py blender -b --factory-startup -P parts/padrao/setts.py -- [wave|plain]      -> tex/setts_wave_*, tex/setts_plain_* (large; tiles.py shrinks them into tex/wave_*, tex/plain_*)"""
import sys; sys.path.insert(0, 'tools'); import guard      # ends the run over 2 GB outside the queue
import math, pathlib, sys
import numpy as np
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / 'calcada'), str(HERE)]
import stones as S
S.HERE = HERE; P, BAND = 5.15, 1.27; W, H = P, 4 * BAND; ROW = .0655      # one wave wide, two pairs of bands high
def edge(x): u = (x / P + .25) % 1; q = P / 4; return np.where(u < .5, 1, -1) * BAND * np.sqrt(np.maximum(0, 1 - ((np.where(u < .5, u, u - .5) * P - q) / q) ** 2))
def wave(rng):
    out = []; q = P / 4; a = np.linspace(0, np.pi, 1200)[:-1]; c = np.concatenate([np.c_[k * P / 2 - q * np.cos(a), (1 if k % 2 == 0 else -1) * BAND * np.sin(a)] for k in range(-2, 5)]); tan = np.gradient(c, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]; nor = np.c_[-tan[:, 1], tan[:, 0]]; sub = c[::10]
    dist = lambda p, dy: np.min(np.hypot(p[:, 0, None] - sub[None, :, 0], p[:, 1, None] - sub[None, :, 1] - dy), 1); rows = []
    for side in (0, 1):
        for k in range(20):
            s = .034 + k * ROW; p = c + np.array([0, side * BAND]) + nor * s * (1 if side == 0 else -1); own, other = dist(p, side * BAND), dist(p, (1 - side) * BAND); share = .5 + (.34 if side else -.34) * np.cos(2 * np.pi * p[:, 0] / P)
            rows.append((k, p, np.arctan2(tan[:, 1], tan[:, 0]), (p[:, 1] > edge(p[:, 0])) & (p[:, 1] < edge(p[:, 0]) + BAND) & (own > s - .006) & (own / (own + other) < share) & (other > .03), nor * (1 if side == 0 else -1)))
    for band in range(4):
        for k, p, ang, ok, o in rows:
            L = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)])
            if k > 1: knots = np.cumsum(rng.uniform(.4, 1.2, 90)); jump = rng.normal(0, .016, 91)[np.searchsorted(knots, L)]; p = p + o * (min(1, (k - 1) / 2.5) * (.008 * np.sin(L * rng.uniform(4, 12) + rng.uniform(0, 6.3)) + jump))[:, None]
            t = rng.uniform(0, .06)
            while t < L[-1]:
                w = np.clip(rng.normal(.070, .012), .044, .10); i = min(np.searchsorted(L, t + w / 2), len(L) - 1); t += w
                if ok[i] and 0 <= p[i, 0] < W: out.append((p[i, 0], p[i, 1] + band * BAND, ang[i] + rng.normal(0, .035), w / 2, .0325 * rng.normal(1, .07), band % 2, k))      # band 0 is dark: it lies above the edge curve
    out = np.array(out); out[:, 1] %= H; return out[np.argsort(out[:, 6], kind='stable')], (W, H)
def plain(rng):
    w0 = 2.4; n = 25; a = w0 / n; L = w0 * math.sqrt(2); out = []
    for r in range(n): t = rng.uniform(0, .07); ws = np.clip(rng.normal(.069, .009, 200), .048, .095); m = np.argmin(abs(np.cumsum(ws) - L)); ws = ws[:m + 1]; ws *= L / ws.sum(); c = t + np.cumsum(ws) - ws / 2; out += [((q / math.sqrt(2)) % w0, (q / math.sqrt(2) + r * a) % w0, math.pi / 4, w / 2, a / math.sqrt(2) / 2 * rng.normal(1, .05), 1, 1) for q, w in zip(c, ws)]
    return np.array(out), (w0, w0)
LIME = (.585, .530, .450)
what = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['wave', 'plain']
if 'wave' in what: S.cobbles('setts_wave', wave, 4096, 3, 1.1, lime=LIME)
if 'plain' in what: S.cobbles('setts_plain', plain, 1024, 4, 1.15, lime=LIME)
