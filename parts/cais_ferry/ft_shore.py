# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Below the terminal: pitched stone slope, green towards the water, loose rock at its foot (photos 49, 150). Heights from the laser scan: 1 in 10 under the building, then about 1 in 3 down into the river."""
from fframe import *
EDGE = np.array([(0., 0.), (145., 0.), (165.9, 17.1), (172.8, 23.4)])                                     # river side of the building
RUN = np.r_[0, np.cumsum(np.hypot(*np.diff(EDGE, axis=0).T))]
PROF = ([-11., -8, -4, -1, 1.2, 3.4, 5.4, 7.2, 9.6], [-7.62, -7.85, -8.2, -8.62, -9.15, -9.72, -10.15, -10.75, -11.7])      # out from that edge: height
def at(u, d):
    """Point u metres along the edge, d metres out towards the river; the outer corner is mitred."""
    i = min(len(RUN) - 2, max(0, int(np.searchsorted(RUN, u, 'right')) - 1)); n = lambda k: (lambda e: np.array((e[1], -e[0])) / np.hypot(*e))(EDGE[k + 1] - EDGE[k]); a, b = n(max(0, i - 1)) if i else n(0), n(i); c = n(min(i + 1, len(EDGE) - 2)); mit = lambda p, q: (p + q) / (1 + p @ q); f = (u - RUN[i]) / (RUN[i + 1] - RUN[i]); m0, m1 = mit(a, b), mit(b, c)
    return EDGE[i] + (EDGE[i + 1] - EDGE[i]) * f + (m0 * (1 - f) + m1 * f if RUN[i + 1] - RUN[i] < 40 else b + (m0 - b) * max(0, 1 - f * 8) + (m1 - b) * max(0, 1 - (1 - f) * 8)) * d
height_ = lambda u, d: float(np.interp(d, *PROF)) + (0 if FAR else .10 * noise(u, d, 2.3) + (.16 * noise(u, d, .8) if d > 1.2 else 0))
def slope(m):
    us = steps_(0, RUN[-1], L(1.5, 12.)); us = np.unique(np.r_[us, RUN]); ds = L(sorted({*PROF[0], .1, 2.3, 4.4, 6.3}), [-11., -1, 1.2, 5.4, 9.6])
    for i, (a, b) in enumerate(zip(ds, ds[1:])):
        rub = a >= 1.2; V, C, U = [], [], []
        for u in us:
            for d in (a, b):
                z = height_(u, d); p = at(u, d); V.append((*p, z)); wet = min(1, max(0, (z + 9.9) / 1.3)); g = .5 + .5 * noise(u, d, 1.7) if not FAR else .5; moss = max(0, 1 - abs(z + 9.0) / .9) * (.5 + g); k = (.30 + .70 * wet) * (.45 if d < -.5 else 1); C.append((k * (1 - .40 * moss), k * (1 - .20 * moss), k * (1 - .60 * moss))); U.append((u / 4, d / 4))
        m.add(V, [[2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2] for j in range(len(us) - 1)], 'cf_rubble' if rub else 'cf_pitch', tint=C, uv=U)
    a = np.array(m.v)[m.f[0]]; assert np.cross(a[1] - a[0], a[2] - a[0])[2] > 0, 'slope looks down'
    for u, e in ((0, -1), (RUN[-1], 1)):                                                                  # closed at both ends, where the neighbours' quay walls stand
        P = [(*at(u, d), height_(u, d)) for d in ds]; Q = [(x, y, -12.) for x, y, _ in P]; o = np.array(P[0][:2]) - np.array(at(u - e, ds[0])); [see(m, [Q[i], Q[i + 1], P[i + 1], P[i]], 'cf_rubble', (P[i][0] + o[0] * 9, P[i][1] + o[1] * 9, -9), (.5, .5, .4)) for i in range(len(P) - 1)]
def under(m):
    """Underside of the building's floor, its posts in the slope, dark at the back."""
    for i in range(3):
        a, b = RUN[i], RUN[i + 1]; q = [at(a, -.05), at(b, -.05), at(b, -10.9), at(a, -10.9)]; see(m, [(*p, FLOOR - .72) for p in q], 'concrete', (*q[0], -30), (.13, .12, .105)); see(m, [(*q[2], -8.4), (*q[3], -8.4), (*q[3], FLOOR - .72), (*q[2], FLOOR - .72)], 'cf_dark', (*q[0], -8), (.015, .015, .014))
    if FAR: return
    for u in np.arange(4, RUN[-1], 8.): p = at(u, -1.6); lathe(m, [(.34, -9.6), (.34, FLOOR - .7)], (*p, 0), 'concrete', 14, (.24, .22, .19))
def rock(seed):
    """Broken block about 1 m across, flat facets."""
    def f(m):
        r = np.random.default_rng(seed); N = r.normal(size=(9, 3)); N /= np.linalg.norm(N, axis=1)[:, None]; H = r.uniform(.30, .46, 9); D = [(math.cos(w) * math.cos(e), math.sin(w) * math.cos(e), math.sin(e)) for e in (-.9, -.25, .35, .95) for w in np.arange(7) * math.tau / 7 + e] + [(0, 0, 1)]
        R = [min(.52, min((h / (n @ np.array(d)) for n, h in zip(N, H) if n @ np.array(d) > .05), default=.52)) for d in D]; V = [tuple(np.array(d) * q * (1.25, 1, .8)) for d, q in zip(D, R)]; C = [tuple(k * (.50 + .5 * max(0, d[2])) for k in ((1.0, .92, .72) if seed % 2 else (.80, .92, .55))) for d in D]
        m.add(V, [[j * 7 + i, j * 7 + (i + 1) % 7, (j + 1) * 7 + (i + 1) % 7, (j + 1) * 7 + i] for j in range(3) for i in range(7)] + [[21 + i, 21 + (i + 1) % 7, 28] for i in range(7)], 'cf_rubble', False, C)
    return f
def rocks(b):
    r = np.random.default_rng(49); P = [[], [], [], []]; piers = [(-1, 8.5), (49, 59), (99.5, 109), (181, 191)]
    for _ in range(1250):
        u, d = r.uniform(.4, RUN[-1] - .4), 1.0 + 5.4 * r.beta(1.6, 1.5); s, t = at(u, d)
        if any(a < s < c for a, c in piers) and r.random() < .5: continue
        k = r.lognormal(-.62, .32); P[r.integers(4)].append((*W(s, t), height_(u, d) + .10 * k, r.uniform(0, 360), k))
    for i, q in enumerate(P): b.copies(f'ft_rock{i}', rock(100 + i), q, weather=False)
def pieces(b):
    b.piece('ft_shore', lay(slope, under), cell=0, weather=not FAR)
    if not FAR: rocks(b)
WALLS, POSTS = [], []
