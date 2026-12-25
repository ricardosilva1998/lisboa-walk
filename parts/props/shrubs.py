# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Loose garden shrubs instead of smooth balls: two sizes, two shapes each, three greens, separate leaves, uneven outline. shrubs.glb, nodes <name> and <name>_far; one material (leaf sheet of beds.py), one draw a kind when copied as instances.

    python3 tools/slot.py blender -b --factory-startup --python-exit-code 1 -P parts/props/terrace_kit_build.py -- shrubs

Origin on the ground, metres. small: about 1 m wide, .8 m high; big: about 2 m wide, 1.7 m high. Turn and scale (.75 to 1.25) every copy; far form from 16 m (small) or 24 m (big). Never in a row at equal distances: beds.scatter() gives places."""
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
            a = k * math.pi / 3; x = np.array((math.cos(a), math.sin(a), 0)) * s[0] * .62; z = UP * s[2] * .62; low = c * (1, 1, 0); q.add([low - x, low + x, c + x + z, c - x + z], unit(np.cross(x, z) + UP), [(96 / 1024, 1 - 300 / 512)] * 4, (.07, .10, .06))
    for h, (c, s) in enumerate(heaps):
        for i in range(many):
            z = 1 - 1.75 * (i + .5) / many; a = i * 2.39996 + h; f = math.sqrt(1 - z * z); out = np.array((f * math.cos(a), f * math.sin(a), z)); p = c + out * s * r.uniform(.72, 1.02)
            if any(j != h and (((p - d) / e) ** 2).sum() < .62 for j, (d, e) in enumerate(heaps)): continue      # hidden in the next heap
            shoot = r.random() < .10 and z > .2; tint = r.uniform(.72, 1.18); L = leaf * (1.45 if shoot else r.uniform(.75, 1.2)) * (1.75 if far else 1); wild = r.normal(0, .5, 3)
            if far and i % 4: continue
            d = unit(out * (.8, .8, .45) + UP * (.9 if shoot else .35) + wild); t = unit(np.cross(d, unit(wild + out * .6 + .01))); w = L * .5; p = p - d * L * .4; p[2] = max(p[2], .0) if d[2] > 0 else max(p[2], L * .6); u0, u1, v0, v1 = SPRIG[i % 2]
            lit = .42 + .58 * min(1, max(0, p[2] / H)) ** .8; k = np.array(GREEN[tone]) * tint; N = unit(out + UP * .45); q.add([p - t * w, p + t * w, p + t * w + d * L, p - t * w + d * L], N, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], np.stack([k * lit * .5, k * lit * .5, k * (.35 + .65 * lit), k * (.35 + .65 * lit)]))
SET = {f'{"big" if b else "small"}_{t}_{s}': functools.partial(shrub, seed=s + 10 * b, big=b, tone=t) for b in (False, True) for t in GREEN for s in (0, 1)}
