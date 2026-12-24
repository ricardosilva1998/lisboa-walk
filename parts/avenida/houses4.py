# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What no29.py and no49.py share on top of houses3.py: a town house of about 1890 with bowed window heads, iron rails, mansard with dormers and lit shops, described by one dictionary Q:
E length of the avenue front, C window middles, W window width, FL floors above the shops (foot, head, bow of the head, rail: 'in' the opening, 'c' along the front, 'e' one each), WALL and STONE colours, SIDE (corner points of the front round the corner, its window middles) or None,
STRIPS upright stone strips (from, to), LEDGES string courses, CO cornice (foot, head), MAN mansard [(o, z) ...] from the cornice to the back, DORM (foot, head) of the dormers, SHOPS (from, to, kind) with kind 'shop', 'door' or 'gate', SHOP (head, sign height), CLOTH colour of the awnings, WEAR (seed, bleached, grime)."""
from houses3 import *
Q = {}
def fronts(m, f):
    f(m, Q['E'], Q['C'], 0)
    if Q['SIDE']: p, cs = Q['SIDE']; [on(m, a, b, lambda t, n, cs=cs, last=i == len(p) - 2: f(t, n, cs if last else [], 1)) for i, (a, b) in enumerate(zip(p, p[1:]))]
def way(): return [(0, 0), (0, Q['E'])] + ([tuple(q) for q in Q['SIDE'][0][1:]] if Q['SIDE'] else [])
def head(c, z0, z1, r, g=0.): return segment(c, Q['W'] + 2 * g, z0, z1 - r, r + g, L(4, 2))
def shopfronts(side_): return [] if side_ else Q['SHOPS']
FOOT = 6.6
def walls(m):
    s, w = Q['STONE'], Q['WALL']; first = Q['FL'][0][0] - .30; f_ = weather(Q['WEAR'][0], w, Q['WEAR'][1], Q['WEAR'][2], first, [Q['CO'][0], *Q['LEDGES']])
    def f(t, n, cs, side_):
        up = [] if FAR else [head(c, z0, z1, r) for c in cs for z0, z1, r, _ in Q['FL']]; q = Mesh(); pane(q, [(0, first), (n, first), (n, Q['CO'][1]), (0, Q['CO'][1])], up, 0, 'plain', w); wear(q, w, f_, 1.9); t.join(q)
        lo = [] if FAR else [rect((a + b) / 2, b - a, sill(a, b, k), Q['SHOP'][0]) for a, b, k in shopfronts(side_)]; pane(t, [(0, FOOT), (n, FOOT), (n, first), (0, first)], lo, .04, 'stone', s)
        if FAR: return
        for a, b in Q['STRIPS'] if not side_ else [(0, min(.45, n)), (max(0, n - .45), n)]: bar(t, 0, .07, a, b, first, Q['CO'][0], tint=s, b=.012); grooves(t, .07, a, b, np.arange(first + 1.2, Q['CO'][0], 1.24), (), s, .012, 0, .6)
        grooves(t, .04, 0, n, np.arange(9.4, first, .60), [(a - .02, b + .02, 0, Q['SHOP'][0]) for a, b, _ in shopfronts(side_)], s, .012, 0, .6)
        x = 0
        for a, b, _ in [*shopfronts(side_), (n, n, '')]: a - x > .08 and bar(t, 0, .10, x, a, FOOT, 9.05 if side_ else pav((a + x) / 2) + .45, tint=mul(s, .72), b=.012); x = b
    fronts(m, f)
def sill(a, b, k): z = max(pav(a), pav(b)) + .02; return z + (.32 if k == 'shop' else 0)
def windows(m):
    s, w = Q['STONE'], Q['W']
    def f(t, n, cs, side_):
        for i, (z0, z1, r, k) in enumerate(Q['FL']):
            for c in cs:
                q = head(c, z0, z1, r); g = head(c, z0 - (.14 if k == 'in' else 0), z1, r, .20)
                if FAR: pane(t, g, [], .03, 'stone', s); pane(t, q, [], .05, 'glass'); face(t, .06, c - .05, c + .05, z0, z1 - r, 'paint', Q['SASH']); face(t, .06, c - w / 2, c + w / 2, z1 - r - .55, z1 - r - .45, 'paint', Q['SASH']); continue
                slab(t, g, [q], -.02, .055, 'stone', mul(s, RND.uniform(.93, 1.02)), back=False); hole(t, q, .055, -.24, tint=s); shut(t, c, w, z0, z1 - r, -.24, Q['SASH'], z1 - r - .42, (.5,) if i < 2 else (), head=q)
                bar(t, .03, .13, c - .10, c + .10, z1 - .06, z1 + .30, tint=s)      # keystone
                if k == 'in': bar(t, 0, .13, c - w / 2 - .26, c + w / 2 + .26, z0 - .16, z0, tint=s)
    fronts(m, f)
def stretch(n, cs, k, z0):
    """from, to, depth of the balconies of one floor."""
    return [] if not cs else [(Q['STRIPS'][0][1] + .05 if n == Q['E'] else .3, (Q['STRIPS'][-1][0] if n == Q['E'] else n - .25) - .05, .62)] if k == 'c' else [(c - Q['W'] / 2 - .42, c + Q['W'] / 2 + .42, .50) for c in cs] if k == 'e' else []
def balconies(m):
    s = Q['STONE']
    def f(t, n, cs, side_):
        for z0, _, _, k in Q['FL']:
            for a, b, d in stretch(n, cs, k, z0):
                q = [(0, a), (d, a), (d, b), (0, b)]; z = z0 - .04; moulding(t, q, [(-.12, z - .22), (-.05, z - .17), (-.04, z - .10), (0, z - .07), (0, z - .01), (-.02, z)] if not FAR else [(-.08, z - .2), (0, z - .07), (0, z)], tint=s, caps=False); plate(t, [(0, a + .02), (d - .02, a + .02), (d - .02, b - .02), (0, b - .02)], z, tint=mul(s, .8)); plate(t, [(0, a + L(.12, .08)), (d - L(.12, .08), a + L(.12, .08)), (d - L(.12, .08), b - L(.12, .08)), (0, b - L(.12, .08))], z - .22, tint=mul(s, .6), down=True)
                if not FAR: mid = [(p + q_) / 2 for p, q_ in zip(cs, cs[1:])] if k == 'c' else []; [console(t, y, .16, z - .70, z - .22, 0, d * .8, s, False) for y in ([a + .25, *mid, b - .25] if k == 'c' else [a + .22, b - .22])]
    fronts(m, f)
def rails(m):
    w = Q['W']
    def f(t, n, cs, side_):
        for z0, _, _, k in Q['FL']:
            for a, b, d in stretch(n, cs, k, z0): p = [(0, a + .04), (d - .04, a + .04), (d - .04, b - .04), (0, b - .04)]; railing(t, p, z0 - .02, .95, Q['ROW'], Q['WALL'], p[1:3])
            if k == 'in': [railing(t, [(.03, c - w / 2 - .03), (.03, c + w / 2 + .03)], z0 + .02, .88, Q['ROW'], (.1, .1, .1)) for c in cs]
    fronts(m, f)
def ledges(m):
    s, p, (a, b) = Q['STONE'], way(), Q['CO']; T_ = lambda f: f if not FAR else [f[0], f[len(f) // 2], f[-2], f[-1]]; first = Q['FL'][0][0] - .30
    moulding(m, p, T_([(0, first - .30), (.06, first - .28), (.06, first - .12), (.14, first - .04), (.20, first + .06), (.20, first + .16), (0, first + .20)]), tint=s); [moulding(m, p, T_([(0, z - .13), (.05, z - .12), (.08, z - .03), (.11, z), (.11, z + .06), (0, z + .10)]), tint=s) for z in Q['LEDGES']]
    moulding(m, p, T_([(0, a), (.05, a + .02), (.05, a + .28), (.14, a + .36), (.18, b - .42), (.44, b - .34), (.48, b - .28), (.48, b - .16), (.56, b - .05), (.54, b), (-.4, b + .05)]), tint=s)
    if not FAR: fronts(m, lambda t, n, cs, side_: [bar(t, .04, .40, y - .07, y + .07, a + .34, b - .36, tint=s) for y in np.arange(.3, n - .2, .62)])      # little blocks under the cornice
def roof(m):
    p, M_ = way(), Q['MAN']; q = np.array(p, float); d = np.diff(q, axis=0); d /= np.hypot(*d.T)[:, None]; e = np.c_[d[:, 1], -d[:, 0]]; k = [e[0]] + [(x + y) / (1 + x @ y) for x, y in zip(e, e[1:])] + [e[-1]]; at = lambda i, r: tuple(q[i] + k[i] * r) if len(p) < 4 or i in (0, 3) or (q[2] + k[2] * r)[0] < (q[1] + k[1] * r)[0] else (r, q[2][1] + r); r = np.random.default_rng(4); wall = mul(Q['WALL'], .85)
    for i in range(len(p) - 1):
        for j, (g, h) in enumerate(zip(M_, M_[1:])):
            rows, n = (L(8, 1), L(max(1, round(np.hypot(*(q[i + 1] - q[i])) / 1.7)), 1)) if j == 0 else (1, 1)
            for a in range(rows):
                u, v = ([g[x] + (h[x] - g[x]) * y / rows for x in (0, 1)] for y in (a, a + 1)); w = lambda f, o: tuple(np.array(at(i, o)) * (1 - f) + np.array(at(i + 1, o)) * f)
                for b in range(n): c = mul(Q['SLATE'], r.uniform(.75, 1.25) if rows > 1 else 1) if j == 0 else Q['TOP']; m.add([(*w(b / n, u[0]), u[1]), (*w((b + 1) / n, u[0]), u[1]), (*w((b + 1) / n, v[0]), v[1]), (*w(b / n, v[0]), v[1])], [[0, 1, 2, 3]], 'matt', tint=c)
    for i, turned in ((0, 1), (len(p) - 1, -1)): m.add([(*at(i, x), z) for x, z in ((0, FOOT), (0, Q['CO'][1]), *M_, (M_[-1][0], FOOT))], [list(range(len(M_) + 3))[::-turned]], 'plain', tint=wall)
    back = [at(i, M_[-1][0]) for i in range(len(p))]; [m.add([(*x, FOOT), (*y, FOOT), (*y, M_[-1][1]), (*x, M_[-1][1])], [[3, 2, 1, 0]], 'plain', tint=wall) for x, y in zip(back, back[1:])]
    lip = M_[1]; moulding(m, [at(i, lip[0]) for i in range(len(p))], [(0, lip[1] - .14), (.12, lip[1] - .10), (.12, lip[1] + .02), (0, lip[1] + .06)], 'matt', mul(Q['SLATE'], .7))
    z0, z1 = Q['DORM']
    def f(t, n, cs, side_):
        for c in cs: dormer(t, c, 1.5, z0, z1, -M_[0][0] + .12, -M_[0][0] + 1.9, (1.0, z0 + .55, z1 - .28), WHITE, .26); h = Mesh(); FAR or band(h, [(c + .80 * x, z1 - .26 + .30 * math.cos(x * PI / 2) ** .7) for x in np.linspace(-1, 1, 5)], .12, .06, 'matt', WHITE); h.v = [(o + M_[0][0] - .12, y, z) for o, y, z in h.v]; t.join(h)
    fronts(m, f); [bar(m, o, o + .9, y, y + 1.7, M_[2][1] - .8, M_[2][1] + 1.1, 'plain', wall, True) for o, y in Q['STACKS']]
def room(t, a, b, z0, z1, k, seed):
    """Lit shop behind an opening: pale back wall, lamps, rails of clothes, a table. shortcut: no pane in front, so no reflection (as cabinet in no69a.py)."""
    r = np.random.default_rng(seed); o, d = -.26, -3.1; lo, up = (.30, .26, .20), (.66, .60, .50); v = [(o, a, z0), (d, a, z0), (d, b, z0), (o, b, z0)]; v += [(x, y, z1) for x, y, _ in v]; m = t.add(v, [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]], 'paint', tint=[lo] * 4 + [up] * 4); plate(t, [(d, a), (o, a), (o, b), (d, b)], z0, 'paint', (.26, .21, .16)); plate(t, [(d, a), (o, a), (o, b), (d, b)], z1, 'paint', (.60, .57, .52), down=True)
    for x in (-.7, -1.9): plate(t, [(x - .06, a + .2), (x + .06, a + .2), (x + .06, b - .2), (x - .06, b - .2)], z1 - .02, 'bulb', down=True)
    tones_ = [(.55, .52, .46), (.05, .06, .10), (.30, .07, .06), (.10, .16, .13), (.42, .33, .20), (.02, .02, .022), (.16, .20, .28)]
    if k == 'shop':
        for lv in (1.0, 2.05):
            y = a + .25
            while y < b - .35: w = r.uniform(.07, .16); h = r.uniform(.62, .9); face(t, d + .28 + r.uniform(0, .1), y, y + w, z0 + lv + .95 - h, z0 + lv + .95, 'matt', tones_[int(r.integers(7))]); y += w + r.uniform(.01, .05)
            bar(t, d + .3, d + .33, a + .15, b - .15, z0 + lv + .96, z0 + lv + .99, 'paint', (.1, .1, .1))
        c = a + (b - a) * r.uniform(.35, .65); bar(t, -1.5, -.9, c - .55, c + .55, z0, z0 + .75, 'paint', (.45, .42, .37), True); [bar(t, -1.4, -1.0, c - .5 + .36 * i, c - .22 + .36 * i, z0 + .75, z0 + .75 + r.uniform(.05, .2), 'matt', tones_[int(r.integers(7))], True) for i in range(3)]
        for y in (a + .45, b - .45):      # dressed stand
            col = tones_[int(r.integers(7))]; lathe(t, [(.12, 0), (.03, .03), (.03, .72), (.17, .78), (.13, 1.12), (.20, 1.40), (.06, 1.52), (.05, 1.58)], (-.62, y, z0), 'matt', 7, col)
def shops(m):
    s, METAL, (z1, zs) = Q['STONE'], Q['METAL'], Q['SHOP']
    def f(t, n, cs, side_):
        for i, (a, b, k) in enumerate(shopfronts(side_)):
            c, w, z0 = (a + b) / 2, b - a, sill(a, b, k); q = rect(c, w, z0, z1)
            if FAR: pane(t, q, [], .06, 'paint', (.30, .26, .20) if k != 'gate' else Q['DOOR']); continue
            hole(t, q, .04, -.26, tint=mul(s, .9))
            if k == 'gate':
                pane(t, q, [], -.26, 'paint', Q['DOOR']); zt = z1 - .85; pane(t, rect(c, w - .16, zt + .06, z1 - .08), [], -.24, 'glass'); bar(t, -.26, -.20, c - .04, c + .04, z0, zt, 'paint', Q['DOOR'])
                from kit import panel as board
                [board(t, -.26, x, y, g, h, .05, 'paint', mul(Q['DOOR'], 1.25)) for x, y in ((a + .10, c - .10), (c + .10, b - .10)) for g, h in ((z0 + .15, z0 + .9), (z0 + 1.05, zt - .12))]; bar(t, -.26, .12, a, b, FOOT, z0, tint=mul(s, .8)); continue
            room(t, a, b, z0, z1 - .02, k, 40 + i); border(t, q, -.26, .06, .07, METAL); bar(t, -.26, -.20, a, b, z1 - .75, z1 - .69, 'paint', METAL)
            for y in ([c] if w < 3 else [a + w / 3, b - w / 3]): bar(t, -.26, -.20, y - .03, y + .03, z0, z1, 'paint', METAL)
            bar(t, -.4, .08, a - .02, b + .02, z0 - .12, z0, tint=mul(s, .85)); bar(t, .04, .12, a - .1, b + .1, z1 + .08, z1 + .08 + zs, 'paint', Q['SIGN'][i % len(Q['SIGN'])], b=.01)
            if i in Q['AWN']:
                y0, y1 = a - .1, b + .1; p = [(.12, z1 + .10), (1.25, z1 - .55), (1.25, z1 - .78)]; v = [(o, y, z) for y in (y0, y1) for o, z in p]; t.add(v, [[0, 1, 4, 3], [1, 2, 5, 4]], 'matt', tint=Q['CLOTH']); t.add([(o - .012, y, z - .012) for o, y, z in v], [[3, 4, 1, 0], [4, 5, 2, 1]], 'matt', tint=mul(Q['CLOTH'], .6)); [t.add([(.12, y, z1 + .10), (1.25, y, z1 - .55), (.12, y, z1 - .55)], [x], 'matt', tint=mul(Q['CLOTH'], .85)) for y, x in ((y0, [0, 2, 1]), (y0 + .01, [0, 1, 2]), (y1, [0, 1, 2]), (y1 - .01, [0, 2, 1]))]
    fronts(m, f)
def pipes(m):
    if FAR: return
    a, b = Q['CO']
    def f(t, n, cs, side_):
        for y in Q['PIPES'] if not side_ else (): tube(t, [(.46, y, b - .2), (.46, y, a), (.10, y, a - .4), (.10, y, 8.6)], .05, 'paint', 7, tint=Q['PIPE']); [bar(t, 0, .16, y - .07, y + .07, z, z + .04, 'paint', Q['PIPE'], True) for z in np.arange(10.4, a - 1, 2.9)]
        for y, z in Q['AIR'] if not side_ else (): bar(t, .06, .38, y - .40, y + .40, z, z + .58, 'paint', (.60, .59, .55), True, .02); face(t, .384, y - .30, y + .16, z + .07, z + .51, 'paint', (.10, .10, .10))
    fronts(m, f)
def stains(m):
    first = Q['FL'][0][0] - .30
    def f(t, n, cs, side_):
        runs(t, .012, 0, n, Q['CO'][0], 1.6); runs(t, .052, 0, n, first - .3, 1.0); [runs(t, .012, 0, n, z - .13, 1.0) for z in Q['LEDGES']]; runs(t, .49, 0, n, Q['CO'][1] - .16, .12)
        for z0, _, _, k in Q['FL']:
            if k == 'in': [runs(t, .012, c + x - .15, c + x + .15, z0 - .16, 1.2) for c in cs for x in (-Q['W'] / 2, Q['W'] / 2)]
            for a, b, d in stretch(n, cs, k, z0): runs(t, .012, a, b, z0 - .26, 1.3); runs(t, d + .004, a, b, z0 - .05, .10)
    fronts(m, f)
PARTS = dict(walls=[walls], windows=[windows], balconies=[balconies], rails=[rails], ledges=[ledges], roof=[roof], shops=[shops], pipes=[pipes], runs=[stains]); FARPARTS = dict(far=[walls, windows, balconies, rails, ledges, roof, shops])
