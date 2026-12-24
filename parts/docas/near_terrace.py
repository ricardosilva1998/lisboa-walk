# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Near version, step 3: what stands on the terraces (photos 5, 11, 17, 28, 37). Chairs and tables are the shared ones of parts/props/cafe.py; so are the umbrellas; hedges, screens, heaters are drawn here. All are kinds with many copies."""
import math, random, sys
import numpy as np
from kit import *
import build as B
from near_quay import Z1, pavement
DECKZ = B.DECK[4]
SETS = ['dark', 'cloth', 'red', 'cloth', 'rattan', 'dark']                       # one per stretch of the deck (B.SHADES)
def sprays(m, r, n, x, y, z0, z1, size, green=(1, 1, .9), dry=.05):
    """Leaves: small sprays at every turn, darker inside and below, some of them dry."""
    for _ in range(n):
        a = r.uniform(0, math.tau); s = size*r.uniform(.6, 1.35); c, d = math.cos(a)*s/2, math.sin(a)*s/2; p, q = r.uniform(-x, x), r.uniform(-y, y); z = r.uniform(z0, z1); lx, ly = r.uniform(-.3, .3)*s*1.6, r.uniform(-.3, .3)*s*1.6; t = r.uniform(.50, 1.0)*(.55 + .45*(z - z0)/(z1 - z0)); k = (1.5, .85, .38) if r.random() < dry else green; v = [(p - c, q - d, z), (p + c, q + d, z), (p + c + lx, q + d + ly, z + s*1.2), (p - c + lx, q - d + ly, z + s*1.2)]; lo, hi = mul(k, t*.55), mul(k, t)
        m.add(v, [[0, 1, 2, 3]], 'leaf', True, [lo, lo, hi, hi], [(0, 0), (1, 0), (1, 1), (0, 1)])
PLANT = dict(laurel=(.34, (.95, 1, .85), .04, 1.05), box=(.20, (.80, .90, .80), .03, .82), mixed=(.27, (1.0, .92, .62), .22, 1.0))          # size of a spray, tint, share of dry ones, height of the highest
def hedge(seed, ln=1.9, wood=True, plant='laurel'):
    m = Mesh(); r = random.Random(seed); c = (.62, .45, .32) if wood else (.20, .21, .21); mat = 'plank' if wood else 'steel'; bx(m, -ln/2, ln/2, -.22, .22, .04, .50, mat, aged(c, .15, seed, (0, .25)), .012); bx(m, -ln/2 - .015, ln/2 + .015, -.235, .235, .46, .52, mat, mul(c, .85), .008); flat(m, -ln/2 + .04, ln/2 - .04, -.19, .19, .525, 'matte', (.045, .032, .022)); [bx(m, a - .05, a + .05, -.2, .2, 0, .05, 'steel', T['black']) for a in (-ln/2 + .2, ln/2 - .2)]
    size, green, dry, top = PLANT[plant]; gap = r.uniform(-.5, .5)          # one bush in the row grows worse than the others
    for x in np.arange(-ln/2 + .22, ln/2 - .1, .30): bad = abs(x - gap) < .16; h = (top - .45)*r.uniform(.72, 1.08)*(.6 if bad else 1); k = len(m.v); sprays(m, r, int((10 if bad else 24)*(.27/size)**.8), .19, .17, .44, .45 + h, size, green, .55 if bad else dry); m.v[k:] = [(a + x, b, c_) for a, b, c_ in m.v[k:]]
    [pipe(m, [(a, b, .5), (a + r.uniform(-.1, .1), b + r.uniform(-.08, .08), r.uniform(.8, top + .1))], .007, 'matte', (.16, .12, .06), 3) for a, b in ((r.uniform(-ln/2 + .15, ln/2 - .15), r.uniform(-.12, .12)) for _ in range(9))]; return m
def pot(seed):
    m = Mesh(); r = random.Random(seed); c = [(.42, .17, .09), (.12, .12, .125)][seed % 2]; size, green, dry, _ = PLANT[('mixed', 'laurel')[seed % 2]]; turned(m, [(.17, 0), (.20, .03), (.27, .42), (.30, .44), (.30, .50), (.27, .505), (.25, .46)], (0, 0, 0), 'concrete', aged(c, .2, seed, (0, .2)), 14); flat(m, -.17, .17, -.17, .17, .465, 'matte', (.045, .032, .022)); sprays(m, r, 60, .15, .15, .42, .95, size*.95, green, dry); sprays(m, r, 24, .08, .08, .9, 1.25, size, green, dry); pipe(m, [(0, 0, .45), (.03, .02, 1.3)], .016, 'matte', (.12, .08, .05), 4); return m
def screen(w=1.55, h=1.45):
    """Glass wind screen on two feet."""
    m = Mesh(); c = T['rail']; [bar(m, a, b, .04, .04, 'steel', c) for a, b in (((-w/2, 0, .12), (w/2, 0, .12)), ((-w/2, 0, h), (w/2, 0, h)), ((-w/2, 0, 0), (-w/2, 0, h)), ((w/2, 0, 0), (w/2, 0, h)))]; face(m, [(w/2, 0, .14), (-w/2, 0, .14), (-w/2, 0, h - .02), (w/2, 0, h - .02)], 'glass', both=True); [bx(m, a - .025, a + .025, -.24, .24, 0, .03, 'steel', c) for a in (-w/2, w/2)]; return m
def heater():
    """Gas heater with a steel hood (photo 5)."""
    m = Mesh(); turned(m, [(.23, 0), (.24, .03), (.24, .72), (.20, .78), (.05, .80), (.035, .84), (.035, 1.72), (.07, 1.75), (.10, 1.80), (.12, 2.02), (.05, 2.06), (.03, 2.10), (.05, 2.12), (.42, 2.16), (.40, 2.19), (.02, 2.27)], (0, 0, 0), 'steel', aged((.55, .56, .56), .12, 3, (0, .2)), 14); return m
def cabinet():
    m = Mesh(); c = (.42, .27, .16); bx(m, -.55, .55, -.24, .24, .08, .92, 'plank', aged(c, .12, 2, (0, .3)), .01); bx(m, -.58, .58, -.27, .27, .92, .96, 'plank', (.75, .55, .4), .008); [bx(m, a + .02, a + .51, .24, .255, .12, .88, 'plank', mul(c, 1.2), .005) for a in (-.55, .02)]; [bx(m, a, a + .02, .255, .28, .5, .62, 'steel', T['alu']) for a in (-.07, .06)]
    for i in range(5): turned(m, [(.11, 0), (.12, .015)], (-.30, -.02, .96 + i*.018), 'gel', T['white'], 10)
    for i, (x, y) in enumerate(((.1, .1), (.2, .05), (.3, .12), (.18, -.1), (.42, -.05))): turned(m, [(.032, 0), (.038, .10)], (x, y, .96), 'gel', (.55, .60, .60), 7)
    return m
def layout():
    """Where everything stands, in the row frame: kind -> [(o, y, z, turn)]; checked for free room, one seed."""
    r = random.Random(14); out = {}; taken = []; lamps = [(8.45, y) for y in B.LAMPS]
    put = lambda k, o, y, z, t=0., rad=.4: (out.setdefault(k, []).append((o, y, z, t)), taken.append((o, y, rad)))
    free = lambda o, y, rad: all(math.hypot(o - a, y - b) > rad + c for a, b, c in taken) and all(math.hypot(o - a, y - b) > rad + .35 for a, b in lamps)
    def group(kind, o, y, z, n, turn):
        """One table with its chairs, some pushed in, some left askew."""
        put('table_' + ('cloth' if kind == 'cloth' else 'bare'), o, y, z, turn, .5); c = {'cloth': 'rattan'}.get(kind, kind)
        for k in range(n): a = turn + k*math.tau/max(n, 2) + (0 if n != 3 else .0); d = r.choice((.58, .62, .66, .85)) if r.random() < .8 else 1.0; e = a + r.uniform(-.12, .12); put('chair_' + c, o + d*math.cos(e), y + d*math.sin(e), z, a + math.pi + r.uniform(-.22, .22)*(1 if d < .8 else 2.4), .27)
    for k, (p, q) in enumerate(B.SHADES):
        n = max(1, round((q - p)/5.3)); w = (q - p)/n; hue = ('canvas', 'canvas', 'canvas', 'canvas', 'grey', 'canvas')[k]
        for i in range(n):
            y = p + w*(i + .5); c = hue if i % 4 else 'canvas'; shut = r.random() < .16; put('closed_canvas' if shut else 'umbrella_' + c, 11.75 + r.uniform(-.1, .1), y, DECKZ, 0 if shut else r.uniform(-.03, .03), .3)
            for a, b in ((10.35, -1.35), (10.4, 1.25), (13.2, -1.4), (13.15, 1.3)):
                if r.random() < .88: o, s = a + r.uniform(-.12, .12), y + b*w/5.3 + r.uniform(-.15, .15); free(o, s, .95) and group(SETS[k], o, s, DECKZ, r.choice((4, 4, 4, 2, 3)), r.choice((0, math.pi/2, math.pi/4 if SETS[k] == 'red' else 0)))
            if i % 3 == 1 and free(11.7, y + w/2, .4): put('heater', 11.7, y + w/2, DECKZ, 0, .35)
            s = p + w*i + .4
            while s < p + w*(i + 1) - 1.0:                     # hedges, screens, pots along the walk; a gap to come in
                u = r.random(); ln = 1.9 if u < .46 else 1.55 if u < .72 else .7
                if s + ln < p + w*(i + 1) - .9 and free(9.28, s + ln/2, .2) and all(abs(s + ln/2 - e) > ln/2 + .4 for e in B.LAMPS): kind = r.choice(('hedge_a', 'hedge_b', 'hedge_c')) if u < .46 else 'screen' if u < .72 else r.choice(('pot_a', 'pot_b')); put(kind, 9.28, s + ln/2, DECKZ, 0, .32)
                s += ln + .06
        put('cabinet', 9.35, q - .5, DECKZ, 0, .5) if free(9.35, q - .5, .4) else None
    for k, (p, q) in enumerate(B.FRONTS):
        n = max(1, round((q - p)/4.9)); w = (q - p)/n; kind = ('rattan', 'dark', 'red', 'cloth')[k % 4]
        for i in range(n):
            y = p + w*(i + .5); c = ('canvas', 'grey', 'canvas', 'red', 'canvas')[(i + 2*k) % 5]; u = r.random(); z = pavement(4.)
            if u < .72: put('small_' + c, 3.9, y, z, r.uniform(-.05, .05), .3)
            elif u < .9: put('closed_canvas', 3.9, y, z, 0, .3)
            for a, b in ((3.0, -1.15), (3.05, 1.2), (4.85, -1.1), (4.8, 1.15)):
                if r.random() < .74 and free(a, y + b, .95): group(kind, a + r.uniform(-.1, .1), y + b, pavement(a), r.choice((2, 4, 4, 3)), r.choice((0, math.pi/2)))
        for s in (p - .3, q + .3): free(3.2, s, .35) and put(r.choice(('pot_a', 'pot_b')), 3.2, s, pavement(3.2), 0, .35)
    return out
PLACES = {}
def places():
    if not PLACES: PLACES.update(layout())
    return PLACES
def steps(): return {}
def kinds():
    k = dict(hedge_a=hedge(11), hedge_b=hedge(12, wood=False, plant='box'), hedge_c=hedge(13, plant='mixed'), pot_a=pot(4), pot_b=pot(5), screen=screen(), heater=heater(), cabinet=cabinet())
    p = places(); return {n: m for n, m in k.items() if n in p}, {n: [standing(o, y, z, t + math.pi/2 if n[:4] in ('hedg', 'scre') else t) for o, y, z, t in p[n]] for n in k if n in p}
def walk():
    """Tables, masts, tubs and screens stop one; chairs give way."""
    w = []
    for k, v in places().items():
        for o, y, z, t in v:
            if k[:5] == 'table': w += [(o - .3, y - .3, o + .3, y + .3, z, z + .8), (o - .3, y + .3, o + .3, y - .3, z, z + .8)]
            elif k[:4] in ('hedg', 'scre'): w.append((o, y - .9, o, y + .9, z, z + 1.3))
            elif k[:5] != 'chair': w.append((o - .1, y, o + .1, y, z, z + 1.5))
    return [], w
def extra(top, count):
    """Chairs and tables from parts/props, each with a light copy (_lo) for 14 m and more."""
    import bpy; from mathutils import Matrix
    sys.path.insert(0, str(HERE.parent/'props')); import cafe
    shade = lambda cloth, seed: lambda f: cafe.umbrella(size=5., edge=2.35, top=3.25, cloth=cloth, frame=(.60, .61, .62), valance=.16, wear=.5, seed=seed, far=f); shut = lambda cloth, seed: lambda f: cafe.umbrella_closed(height=2.95, cloth=cloth, wear=.5, seed=seed, far=f)
    make = dict(chair_dark=lambda f: cafe.metal_chair(colour=(.05, .075, .08), wear=.5, seed=2, far=f), chair_red=lambda f: cafe.metal_chair(colour=(.40, .035, .025), tub=True, wear=.45, seed=3, far=f), chair_rattan=lambda f: cafe.chair(seed=5, far=f), table_cloth=lambda f: cafe.table(size=.80, seed=4, far=f), table_bare=lambda f: cafe.table(size=.72, cloth=None, foot='slim', bare=(.30, .19, .11), seed=6, far=f),
        umbrella_canvas=shade((.66, .62, .53), 11), umbrella_grey=shade((.20, .21, .225), 12), umbrella_red=lambda f: cafe.umbrella(size=5., edge=2.35, top=3.25, cloth=(.33, .035, .022), frame=(.60, .61, .62), wear=.5, seed=13, far=True), closed_canvas=shut((.62, .58, .50), 14)); small = {f'small_{c}': f'umbrella_{c}' for c in ('canvas', 'grey', 'red')}          # the smaller ones against the fronts: the same shape at 0.7
    p = places()
    for n, f in make.items():
        near, light = f(False), f(True); at = [(standing(*q), (1, 1, 1)) for q in p.get(n, [])] + [(standing(*q), (.70, .70, .94)) for s, big in small.items() if big == n for q in p.get(s, [])]
        for k, me in ((n, near), (n + '_lo', light)): ob = bpy.data.objects.new(f'docas_i_{k}_000', me); top.objects.link(ob); ob.hide_render = True
        for i, ((x, y, z, a, _), size) in enumerate(at, 1): ob = bpy.data.objects.new(f'docas_i_{n}_{i:03d}', near); top.objects.link(ob); ob.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((*size, 1))
        for s, me in (('', near), ('_lo', light)): count[n + s] = sum(len(q.vertices) - 2 for q in me.polygons)
