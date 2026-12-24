# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Overhead line of the tram, one shared piece: contact wire, cross wires, clamps, insulators, wall plates and masts.

    import wires
    for name, verts, quads, colour in wires.overhead(tracks, spans):
        m.add(verts, quads, 'iron', True, colour)          # or your own mesh class

tracks: polylines of rail centre lines, [(x, y, road_z), ...], metres, z up.
spans: cross wires, [(end, end), ...]; an end is (x, y, ground_z, 'wall') or (x, y, ground_z, 'mast'), and may carry a 5th value (vx, vy):
a point the wire passes on its way there, so it can bend beyond the tracks to reach a post that is not in line.
The contact wire runs straight from cross wire to cross wire, so every bend has a clamp and a holder. Where the straight
piece would leave the track by more than OFF, a ValueError names the place that needs one more cross wire.
Check without Blender: uv run -q --with numpy python parts/trees_lamps/wires.py"""
import math
import numpy as np

HIGH, FIX, OFF = 5.6, 6.4, .45      # contact wire and end fixings above the ground; how far the wire may leave the middle of its track
BLACK, GREEN = (.012, .012, .012), (.018, .045, .032)


def tube(points, r, sides=3):
    """Open prisms along a polyline, faces outwards."""
    V, F = [], []
    for a, b in zip(points, points[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float); d = (b - a) / np.linalg.norm(b - a)
        u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (1., 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); n = len(V)
        for p in (a, b): V += [p + r * (math.cos(t) * u + math.sin(t) * v) for t in np.arange(sides) * math.tau / sides]
        F += [[n + i, n + (i + 1) % sides, n + sides + (i + 1) % sides, n + sides + i] for i in range(sides)]
    return V, F


def along(track, p, q):
    """Where the cross wire p-q (2D) meets the track: (distance along the track, point), or None."""
    s = 0.
    for a, b in zip(track, track[1:]):
        d, e = b[:2] - a[:2], q - p; den = d[0] * e[1] - d[1] * e[0]
        if abs(den) > 1e-9:
            w = p - a[:2]; t, u = (w[0] * e[1] - w[1] * e[0]) / den, (w[0] * d[1] - w[1] * d[0]) / den
            if 0 <= t <= 1 and 0 <= u <= 1: return s + t * np.linalg.norm(d), a + t * (b - a)
        s += np.linalg.norm(d)


def overhead(tracks, spans, free=False):      # free: where no cross wire can be had, the contact wire follows the track instead of raising
    tracks = [np.asarray(t, float) for t in tracks]; out = []; held = [[] for _ in tracks]
    add = lambda name, vf, colour=BLACK: out.append((name, np.array(vf[0]), vf[1], colour))
    up = lambda p, h: np.array((p[0], p[1], p[2] + h))
    for ends in spans:
        a, b = (up(np.array(e[:3], float), FIX) for e in ends); hits = []
        via = [[up(np.array((*e[4], e[2]), float), FIX)] if len(e) > 4 else [] for e in ends]
        p, q = ((v + [end])[0] for v, end in zip(via, (a, b)))      # the straight piece over the tracks
        for k, t in enumerate(tracks):
            if hit := along(t, p[:2], q[:2]):
                s, at_ = hit; held[k].append((s, up(at_, HIGH))); hits.append(up(at_, HIGH + .12))
        hits.sort(key=lambda h: np.linalg.norm(h[:2] - p[:2])); line = [a, *via[0], *hits, *via[1], b]
        add('span', tube(line, .006))
        for end, other in ((a, line[1]), (b, line[-2])):
            d = (other - end) / np.linalg.norm(other - end); add('insulator', tube([end + .55 * d, end + .68 * d], .035, 6), (.10, .055, .03))
        for (x, y, g, kind, *_), top in zip(ends, (a, b)):
            if kind == 'mast': add('mast', tube([(x, y, g - .4), (x, y, g + 1.1), (x, y, g + FIX + .25)], .085, 8), GREEN); add('cap', tube([(x, y, g + FIX + .25), (x, y, g + FIX + .42)], .11, 8), GREEN)
            else: add('plate', tube([top - (0, 0, .09), top + (0, 0, .09)], .06, 6), BLACK)
        for h in hits: add('clamp', tube([h + (0, 0, .03), h - (0, 0, .15)], .035, 4))
    for k, t in enumerate(tracks):
        arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(t[:, :2], axis=0), axis=1))]
        at = lambda s: np.array([np.interp(s, arc, t[:, i]) for i in range(3)])
        points = [(0., up(t[0], HIGH)), *sorted(held[k], key=lambda h: h[0]), (arc[-1], up(t[-1], HIGH))]; bent = []
        for (s0, p0), (s1, p1) in zip(points, points[1:]):
            chord = p1[:2] - p0[:2]; n = np.linalg.norm(chord)
            if n < .05: continue
            for s in np.arange(s0, s1, 1.):
                w = at(s)[:2] - p0[:2]
                if abs(chord[0] * w[1] - chord[1] * w[0]) / n > OFF:
                    if not free: raise ValueError(f'one more cross wire near x {at((s0 + s1) / 2)[0]:.1f}, y {at((s0 + s1) / 2)[1]:.1f}')
                    bent += [(q, up(at(q), HIGH)) for q in np.arange(s0 + 2, s1 - 1, 2.)]; break
        add('contact', tube([p for _, p in sorted(points + bent, key=lambda h: h[0])], .008))
    return out


if __name__ == '__main__':
    straight = [[(0, 0, 0), (60, 0, 0)]]; spans = [((x, -5, 0, 'wall'), (x, 5, 0, 'mast')) for x in (10, 30, 50)]
    parts = overhead(straight, spans); names = [p[0] for p in parts]
    assert names.count('clamp') == 3 and names.count('mast') == 3 and names.count('contact') == 1, names
    V, F = tube([(0, 0, 0), (1, 0, 0)], .1, 4); V = np.array(V)
    for f in F: assert np.dot(np.cross(V[f[1]] - V[f[0]], V[f[3]] - V[f[0]]), V[f].mean(0) - (.5, 0, 0)) > 0
    bend = [[(0, 0, 0), (30, 0, 0), (45, 4, 0), (55, 12, 0)]]
    try: overhead(bend, spans[:1]); raise SystemExit('a bend without a holder passed')
    except ValueError as e: print('asks:', e)
    print('OK', sum(2 * len(p[2]) for p in parts), 'triangles for 60 m with three cross wires')
