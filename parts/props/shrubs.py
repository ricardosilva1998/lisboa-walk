# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Loose garden shrubs instead of smooth balls: two sizes, two shapes each, three greens, and one round kind in three shapes and two greens, separate leaves, uneven outline. shrubs.glb, nodes <name> and <name>_far; one material (leaf sheet of beds.py), one draw a kind when copied as instances.

    python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/terrace_kit_build.py -- shrubs

Origin on the ground, metres. small: about 1 m wide, .8 m high; big: about 2 m wide, 1.7 m high. round: 2.0 m wide, 1.3 m high, scale .75 to 1.8. Turn and scale (the others .75 to 1.25) every copy; far form from 16 m (small) or 24 m (big). Never in a row at equal distances: beds.scatter() gives places."""
import functools, math
import numpy as np
import beds
from beds import SPRIG, UP, piece, unit
GREEN = dict(green=(.66, .70, .50), dark=(.40, .50, .40), grey=(.80, .78, .76))
@piece
def shrub(q, r, far, big=False, tone='green'):
    H, R = (1.45, .62) if big else (.62, .33); n = 7 if big else 5      # heaps of different height leaning on each other; one stands out to the side
    heaps = []
    for i in range(n): e = R * (.72 if i == 0 else r.uniform(.42, .68)); a = i * 2.4 + r.uniform(-.4, .4); h = H * .62 if i == 0 else e * r.uniform(.55, 1.0); heaps.append((np.array((math.cos(a), math.sin(a), 0)) * R * (0 if i == 0 else r.uniform(.55, 1.05)) + UP * h, np.array((e, e, (H - h) * .86 if i == 0 else e * 1.05))))      # the outer ones stand on the ground
    leaf = .40 if big else .27; many = 34 if big else 26
    for c, s in heaps:      # dark inside, or the light shines through
        for k in range(3):
            a = k * math.pi / 3; x = np.array((math.cos(a), math.sin(a), 0)) * s[0] * .50; z = UP * s[2] * .50; low = c * (1, 1, 0); q.add([low - x * .5, low + x * .5, c + x + z, c - x + z], unit(np.cross(x, z) + UP), [(96 / 1024, 1 - 300 / 512)] * 4, (.16, .20, .11))
    for h, (c, s) in enumerate(heaps):
        for i in range(many):
            z = 1 - 1.75 * (i + .5) / many; a = i * 2.39996 + h; f = math.sqrt(1 - z * z); out = np.array((f * math.cos(a), f * math.sin(a), z)); p = c + out * s * r.uniform(.72, 1.02)
            if any(j != h and (((p - d) / e) ** 2).sum() < .62 for j, (d, e) in enumerate(heaps)): continue      # hidden in the next heap
            shoot = r.random() < .10 and z > .2; tint = r.uniform(.72, 1.18); L = leaf * (1.45 if shoot else r.uniform(.75, 1.2)) * (1.75 if far else 1); wild = r.normal(0, .5, 3)
            if far and i % 4: continue
            d = unit(out * (.8, .8, .45) + UP * (.9 if shoot else .35) + wild); t = unit(np.cross(d, unit(wild + out * .6 + .01))); w = L * .5; p = p - d * L * .4; p[2] = max(p[2], .0) if d[2] > 0 else max(p[2], L * .6); u0, u1, v0, v1 = SPRIG[i % 2]
            lit = .42 + .58 * min(1, max(0, p[2] / H)) ** .8; k = np.array(GREEN[tone]) * tint; N = unit(out + UP * .45); q.add([p - t * w, p + t * w, p + t * w + d * L, p - t * w + d * L], N, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.stack([k * lit * .5, k * lit * .5, k * (.35 + .65 * lit), k * (.35 + .65 * lit)]))
@piece
def dome(q, r, far, tone='green'):
    """One round bush, cut long ago and grown out: closed small leaves with gaps, bare stems at the foot (photo Estoril, casino garden)"""
    c, s = UP * .53, np.array((.82, .82, .64)); f0 = r.uniform(0, 6.28, 4); lump = lambda o: 1 + .07 * math.sin(3 * math.atan2(o[1], o[0]) + f0[0]) + .06 * math.sin(5.3 * o[2] + 2.1 * o[0] * 3 + f0[1]) + .05 * math.sin(7 * o[0] + f0[2]) * math.sin(6 * o[1] + f0[3])
    m = 5 if far else 7; rows = (-.40, .15, .70, 1.) if far else (-.42, .0, .42, .78, 1.); at = lambda z, k: (lambda o: c + o * s * (.70 * lump(o)))(np.array((math.cos(k * math.tau / m) * math.sqrt(max(0, 1 - z * z)), math.sin(k * math.tau / m) * math.sqrt(max(0, 1 - z * z)), z)))      # the inside follows the crown: leaves too, or a smooth dark patch shows through every gap
    for z0, z1 in zip(rows, rows[1:]):
        for k in range(m): P = [at(z0, k), at(z0, k + 1), at(z1, k + 1), at(z1, k)]; q.add(P, unit(sum(P) / 4 - c + UP * .2), [(SPRIG[k % 2][i], SPRIG[k % 2][j]) for i, j in ((0, 2), (1, 2), (1, 3), (0, 3))], np.array(GREEN[tone]) * (.42 + .22 * max(0, z1)))
    for k in range(2 if far else 6): a = k * 1.05 + r.uniform(-.3, .3); o = np.array((math.cos(a), math.sin(a), 0)); side = np.cross(o, UP) * .018; q.add([o * .10 - side, o * .10 + side, o * .42 + UP * .5 + side, o * .42 + UP * .5 - side], unit(o + UP * .3), [(440 / 1024, .4)] * 4, (.40, .34, .28))
    many = 62 if far else 290
    for i in range(many):
        z = 1 - 1.46 * (i + .5) / many; a = i * 2.39996; f = math.sqrt(1 - z * z); out = np.array((f * math.cos(a), f * math.sin(a), z)); p = c + out * s * lump(out) * (r.uniform(.90, 1.03) if i % 4 else .80); L = (.46 if far else .245) * r.uniform(.8, 1.2) * (1.35 if r.random() < .06 else 1); wild = r.normal(0, .5, 3)
        d = unit(out * .6 + UP * .45 + wild); t = unit(np.cross(d, unit(wild + out * .6 + .01))); w = L * .5; p = p - d * L * .45; p[2] = max(p[2], .05); d = unit(d * (1, 1, 1 if d[2] > 0 else -.3)); p[2] = max(p[2], .24); u0, u1, v0, v1 = SPRIG[i % 2]; lit = .48 + .52 * min(1, max(0, p[2] / 1.15)); k = np.array(GREEN[tone]) * r.uniform(.72, 1.22); N = unit(out + UP * .45)
        q.add([p - t * w, p + t * w, p + t * w + d * L, p - t * w + d * L], N, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.stack([k * lit * .55] * 2 + [k * (.35 + .65 * lit)] * 2))
SET = {f'{"big" if b else "small"}_{t}_{s}': functools.partial(shrub, seed=s + 10 * b, big=b, tone=t) for b in (False, True) for t in GREEN for s in (0, 1)}
SET |= {f'round_{t}_{n}': functools.partial(dome, seed=n + 20, tone=t) for t in ('green', 'dark') for n in (0, 1, 2)}
