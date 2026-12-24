# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The river terrace: square white parasols, white tables on three straight legs, white tub chairs (photo p741). Places: data/places.json, "parasol"; the timber deck and its benches are things.py's."""
import json
from base import *
CLOTH, WHITE = (.93, .91, .86), (.80, .80, .78); WALLS, POSTS = [], []
def parasol(m):
    r, z0, z1 = 2.05, 2.42, 3.05; e = [(-r, -r), (0, -r), (r, -r), (r, 0), (r, r), (0, r), (-r, r), (-r, 0)]; rim = [(x, y, z0 + (.05 if 0 in (x, y) else 0)) for x, y in e]
    for i in range(8): a, b = rim[i], rim[(i + 1) % 8]; m.add([a, b, (0, 0, z1)], [[0, 1, 2]], 'plaster', tint=CLOTH); m.add([(*a[:2], a[2] - .07), (*b[:2], b[2] - .07), b, a], [[0, 1, 2, 3]], 'plaster', tint=CLOTH)
    lathe(m, [(.055, .06), (.055, 2.95), (.085, 2.96), (.085, 3.10), (0, 3.13)], (0, 0, 0), 'metal', 12); box(m, -.42, .42, -.42, .42, .0, .07, 'metal', .01)
    for x, y in e: tube(m, [(0, 0, 2.88), (x * .97, y * .97, z0 + .01)], .013, 'metal', 4); tube(m, [(0, 0, 2.25), (x * .5, y * .5, 2.66)], .011, 'metal', 4)
def table(m):
    lathe(m, [(0, .70), (.39, .705), (.40, .72), (.40, .735), (.39, .745), (0, .745)], (0, 0, 0), 'paint', 20, tint=WHITE)
    for t in (.4, 2.5, 4.6): tube(m, [(.10 * math.cos(t), .10 * math.sin(t), .71), (.36 * math.cos(t), .36 * math.sin(t), 0)], .016, 'paint', 6, tint=WHITE)
def chair(m):
    """Looks towards +y: one shell for seat, arms and back, four splayed legs."""
    u = np.linspace(math.radians(-20), math.radians(200), 12); top = np.interp(np.sin(-u + math.pi), (-1, 1), (0, 0)); rows = []      # u runs from the right arm round the back to the left arm
    for k, (r, z) in enumerate(((.17, .43), (.225, .455), (.26, .58), (.285, 1.))):
        rows.append([(r * math.cos(t), -r * .95 * math.sin(t) + .02, z if k < 3 else .64 + .16 * max(0, math.sin(t)) ** 1.5) for t in u])
    for a, b in zip(rows, rows[1:]): m.add(a + b, [[i, i + 1, 13 + i - 0, 12 + i] for i in range(11)], 'paint', tint=WHITE)
    seat = rows[0]; m.add(seat + [(.19, .22, .44), (-.19, .22, .44)][::-1], [list(range(14))], 'paint', tint=WHITE)
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): tube(m, [(x * .15, y * .14, .43), (x * .23, y * .24, 0)], .013, 'paint', 5, tint=WHITE)
def pieces(b):
    POSTS.clear()
    if FAR: return
    R = np.random.default_rng(741); at = [q[:3] for q in json.loads((HERE / 'data/places.json').read_text())['parasol']]; tables, chairs = [], []
    for x, y, z in at:
        for s in (-1, 1):
            c = np.array((x + s * 1.5, y + R.uniform(-.5, .5))); tables.append((*c, z, R.uniform(0, 360))); POSTS.append((*c, .62, z - .3, z + .9))
            for t in np.radians([20, 140, 260]) + R.uniform(-.3, .3, 3): chairs.append((c[0] + .68 * math.cos(t), c[1] + .68 * math.sin(t), z, math.degrees(t) + 90 + R.uniform(-14, 14)))
    for n, f, p in (('parasol', parasol, [(*q, R.uniform(-4, 4)) for q in at]), ('cafe_table', table, tables), ('cafe_chair', chair, chairs)): b.copies(n, f, p, weather=False)
