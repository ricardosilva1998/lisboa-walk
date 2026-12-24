# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Stone, marble and bronze of the monument as Cycles shaders, baked by sheets.py (nothing of this reaches the browser). Everything hangs on the position in the square, never on a
picture that repeats. Written with X: a node socket that takes + - * / and so on, so a formula here is a formula in the node tree. Heights in the shaders are model heights (z - FOOT)."""
import bpy
import numpy as np
import model, relief
FOOT = .23

class X:
    nt = None      # tree the next nodes go into
    def __init__(self, s): self.s = s
    @staticmethod
    def node(kind, **props):
        n = X.nt.nodes.new(kind)
        for k, v in props.items(): setattr(n, k, v)
        return n
    @staticmethod
    def put(inp, v):
        if isinstance(v, X): X.nt.links.new(v.s, inp)
        else: inp.default_value = v
    def __add__(a, b): return math('ADD', a, b)
    __radd__ = __add__
    def __sub__(a, b): return math('SUBTRACT', a, b)
    def __rsub__(a, b): return math('SUBTRACT', b, a)
    def __mul__(a, b): return math('MULTIPLY', a, b)
    __rmul__ = __mul__
    def __truediv__(a, b): return math('DIVIDE', a, b)
    def __pow__(a, b): return math('POWER', a, b)
def math(op, *a, clamp=False):
    n = X.node('ShaderNodeMath', operation=op, use_clamp=clamp)
    for i, v in enumerate(a): X.put(n.inputs[i], v)
    return X(n.outputs[0])
mx = lambda *a: a[0] if len(a) == 1 else math('MAXIMUM', a[0], mx(*a[1:]))
mn = lambda a, b: math('MINIMUM', a, b)
ab = lambda a: math('ABSOLUTE', a)
def step(a, b, x):      # 0 below a, 1 above b, smooth between (a > b turns it round)
    if not isinstance(a, X) and not isinstance(b, X) and a > b: return 1 - step(b, a, x)
    n = X.node('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', clamp=True); X.put(n.inputs[0], x); X.put(n.inputs[1], a); X.put(n.inputs[2], b); return X(n.outputs[0])
def vec(x, y, z):
    n = X.node('ShaderNodeCombineXYZ'); [X.put(n.inputs[i], v) for i, v in enumerate((x, y, z))]; return X(n.outputs[0])
def xyz(v): n = X.node('ShaderNodeSeparateXYZ'); X.put(n.inputs[0], v); return [X(o) for o in n.outputs]
def noise(p, scale=1., detail=4., rough=.55, dist=0., stretch=None, off=0.):
    if stretch or off:
        x, y, z = p if isinstance(p, (list, tuple)) else xyz(p); sx, sy, sz = stretch or (1, 1, 1); p = vec(x * sx + off, y * sy + off * 1.7, z * sz - off * .6)
    elif isinstance(p, (list, tuple)): p = vec(*p)
    n = X.node('ShaderNodeTexNoise', normalize=True); X.put(n.inputs['Vector'], p)
    for k, v in (('Scale', scale), ('Detail', detail), ('Roughness', rough), ('Distortion', dist)): X.put(n.inputs[k], v)
    return X(n.outputs[0])
def cells(p, scale, rand=1.): n = X.node('ShaderNodeTexVoronoi', feature='F1'); X.put(n.inputs['Vector'], p); n.inputs['Scale'].default_value = scale; n.inputs['Randomness'].default_value = rand; return X(n.outputs['Distance']), X(n.outputs['Color'])
def rand(x, y=0.): n = X.node('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); X.put(n.inputs['Vector'], vec(x, y, 0.)); return X(n.outputs['Value'])
def ao(dist, normal=None, samples=6):
    n = X.node('ShaderNodeAmbientOcclusion', samples=samples); n.inputs['Distance'].default_value = dist
    if normal is not None: X.put(n.inputs['Normal'], normal)
    return X(n.outputs['AO'])
def mix(a, b, t):
    n = X.node('ShaderNodeMix', data_type='RGBA', clamp_factor=True); X.put(n.inputs[0], t); X.put(n.inputs[6], a if isinstance(a, X) else (*a, 1)); X.put(n.inputs[7], b if isinstance(b, X) else (*b, 1)); return X(n.outputs[2])
def times(c, f):      # colour times a number
    n = X.node('ShaderNodeVectorMath', operation='SCALE'); X.put(n.inputs[0], c); X.put(n.inputs['Scale'], f); return X(n.outputs[0])

def common():
    g = X.node('ShaderNodeNewGeometry'); P = X(g.outputs['Position']); x, y, z = xyz(P); N = X(g.outputs['Normal']); nx, ny, nz = xyz(N); tx, ty, _ = xyz(X(g.outputs['True Normal']))
    at = X.node('ShaderNodeAttribute', attribute_name='rnd'); r1, r2, r3 = xyz(X(at.outputs['Vector'])); bev = X.node('ShaderNodeBevel', samples=6); bev.inputs['Radius'].default_value = .009; B = X(bev.outputs[0])
    dot = X.node('ShaderNodeVectorMath', operation='DOT_PRODUCT'); X.put(dot.inputs[0], N); X.put(dot.inputs[1], B)
    return dict(P=P, x=x, y=y, h=z - FOOT, N=N, nx=nx, ny=ny, nz=nz, tx=tx, ty=ty, r=(r1, r2, r3), B=B, edge=step(.997, .80, X(dot.outputs['Value'])))

def facing(c):
    """Which way a wall faces, in steps of 45 degrees: cosine, sine and number of steps (-3 to 4). Without ARCTAN2: on the Mac's GPU that goes wrong where the normal's x is 0, on the whole
    north side, and the pattern jumped from strip to strip."""
    hl = math('SQRT', c['tx'] * c['tx'] + c['ty'] * c['ty']) + 1e-4; nx, ny = c['tx'] / hl, c['ty'] / hl; sx, sy = step(.3799, .3801, ab(nx)), step(.3799, .3801, ab(ny)); k = 1 - .29289322 * sx * sy
    return math('SIGN', nx) * sx * k, math('SIGN', ny) * sy * k, (1 - 2 * step(.3799, .3801, 0 - ny)) * (2 - math('SIGN', nx) * sx * (2 - sy))

def streak(off, d, w, ln, jag):
    """One run of dirt: off = sideways distance from its middle, d = depth below the edge it comes from, w = half its width, ln = its length. Full at the edge, narrower below, the last third fades."""
    half = w * (1 - .45 * math('MULTIPLY', d / ln, 1., clamp=True)); return step(-.003, .001, d) * step(1., .62, d / ln + (jag - .5) * .3) * (1 - step(half * .55, half * 1.15, ab(off) + (jag - .5) * .55 * w))

def drips(c, u, ledges, seed=0.):
    """Water runs down from the edges in `ledges` [(height, longest run, strength, how many 0 to 1)] and leaves dirt: broad runs of 2 to 6 cm in clusters, between them a fringe of fine short ones.
    u = metres along the wall. Every run starts at its edge and fades out below, never the other way."""
    x, y, h = c['x'], c['y'], c['h']; q = (x, y, h); jag = noise(q, 30., 4., .7, stretch=(1, 1, .16), off=seed + 5); dust = noise(q, 70., 4., .72, stretch=(1, 1, .4), off=seed + 13); wall = step(.75, .35, ab(c['nz'])); out = None
    for i, (z0, ln, st, many) in enumerate(ledges):
        d = z0 - h; where = step(.36, .64, noise((x, y, 0.), 1.15, 3., .65, off=seed + 9 + 5.3 * i))
        for k, (pitch, w0, w1, l0, l1) in enumerate(((.17, .008, .026, .25, .85), (.036, .003, .009, .22, .55))):
            s = u / pitch + seed * .37 + i * 5.3; cell = math('FLOOR', s); r = lambda n: rand(cell, n + i * 7. + seed + 50. * k); size = r(2.); w = w0 + w1 * r(4.) * r(4.)
            on = step(.0, .05, many * (.25 + .95 * where) * (1. if k == 0 else 1.15) - r(3.)); m = on * st * streak((s - cell - .5 - (r(1.) - .5) * .5) * pitch, d, w, ln * (l0 + l1 * size * size), jag) * (.60 + .40 * r(5.)); out = m if out is None else mx(out, m)
    return out * wall * (.55 + .45 * step(.36, .54, dust))

def bump(height, normal, dist=1.):
    n = X.node('ShaderNodeBump'); n.inputs['Strength'].default_value = 1; n.inputs['Distance'].default_value = dist; X.put(n.inputs['Height'], height); X.put(n.inputs['Normal'], normal); return X(n.outputs[0])

def tree(name, fn, mode):
    """Material that shines with one of the baked quantities: colour, rough (green channel) or, for mode 'normal', a surface with the fine relief as bump."""
    m = bpy.data.materials.new(f'{name}_{mode}'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); X.nt = nt; col, rough, height, nrm = fn(); out = nt.nodes.new('ShaderNodeOutputMaterial')
    if mode == 'normal': b = nt.nodes.new('ShaderNodeBsdfDiffuse'); X.put(b.inputs['Normal'], bump(height, nrm)); nt.links.new(b.outputs[0], out.inputs[0])
    else: e = nt.nodes.new('ShaderNodeEmission'); X.put(e.inputs[0], col if mode == 'colour' else vec(rough, rough, rough)); nt.links.new(e.outputs[0], out.inputs[0])
    return m

def lioz(ledges, dirt=1., courses=None, column=False, rust=False, soot=()):
    """Lioz limestone (204, 240, 236, 203, 206): nearly white with a breath of pink, dense fine flecks, thin wavy pinkish-brown lines a few centimetres apart, dark pits. Dirt is speckled, never a
    soft smudge: upright bands of it between clean stretches, black where rain never comes, runs only below an edge, the north side worst."""
    def fn():
        c = common(); P, x, y, h, nz = c['P'], c['x'], c['y'], c['h'], c['nz']; q = (x, y, h); D = dirt; diag = step(.15, .30, ab(c['tx'] * c['ty'])); north = step(.35, .75, c['ty']) * step(.5, 1.5, y) if rust else 0.      # D: how dirty here
        if column: D = dirt + .62 * step(9.70, 9.55, h) + .55 * step(12.08, 12.11, h) * step(12.40, 12.36, h)      # soot sits in the garlands, the reeds and the leaf band; rain keeps the shaft pale
        else: D = dirt * .80 + north * .10
        high = step(20.5, 21., h) if column else 0.; band_ = step(8.35, 8.05, h) if column else 0.; calm = step(12.52, 12.58, h) * step(20., 19.9, h) if column else 0.; clean = 1 - .82 * calm      # shaft and neck are clean, smooth stone (236, 246)
            # capital: no pepper (236); gable band: no cross streaks (246)
        big = noise(P, .75, 3., .5); mid = noise(P, 2.6, 5., .6, off=3.); sm = noise(P, 14., 5., .65, off=7.); grain = noise(P, 95., 3., .7); fleck = noise(P, 62., 4., .72, off=171.)
        # blocks: heights of the courses, upright joints at uneven distances; every block a little different. 'fixed': courses whose upright joints stand at one distance either side of the middle,
        # so that none cuts a coat of arms, the inscription frame or a pilaster; the piers have a single level joint
        tone, warm, joint = c['r'][0], c['r'][1], 0.
        if courses:
            th = math('ARCTAN2', y, x); hl = math('SQRT', c['tx'] * c['tx'] + c['ty'] * c['ty']) + 1e-4; u = th * courses['r'] if column else (y * c['tx'] - x * c['ty']) / hl; side = facing(c)[2] * (0. if column else 1.); k = None
            for z0 in courses['z']: k = step(z0 - .0005, z0 + .0005, h) if k is None else k + step(z0 - .0005, z0 + .0005, h)
            k = math('ROUND', k); w = courses['w']; s = u / w + rand(k, side + 3.) * 7.; cell = math('FLOOR', s); fr = s - cell; pos = (rand(cell, k * 7. + side) - .5) * .5 + .5; nxt = cell + step(-.0001, .0001, fr - pos); dv = ab(fr - pos) * w; dh = None      # one joint in each cell, at an uneven place
            for i, u0 in courses.get('fixed', {}).items(): on_ = step(.5, .4, ab(k - i)); nxt = nxt * (1 - on_) + on_ * step(u0 - .0001, u0 + .0001, ab(u)) * (1 + step(-.0001, .0001, u)); dv = dv * (1 - on_) + on_ * ab(ab(u) - u0)
            pier = 0. if column else diag * step(4.10, 4.05, h); dv = dv + pier
            for z0 in courses['z']: d_ = ab(h - z0) + (0. if z0 == model.LP['z_foot2'] else pier); dh = d_ if dh is None else mn(dh, d_)
            tone = rand(nxt * 1.7 + side * 3., k * (1 - pier) + 11.); warm = rand(nxt * 2.3 - side, k * (1 - pier) + 23.)
            wall = step(.8, .5, ab(nz)); joint = mx(step(.0045, .0015, dh + (sm - .5) * .004), step(.0034, .0010, dv + (sm - .5) * .004) * step(.40, .60, noise(P, 2.3, 4., .6, off=33.))) * wall * step(.36, .56, noise(P, 5., 3., .6, off=31.) + .10) * courses.get('s', 1.)
        a1, a2, a3, a4 = ((.640, .606, .572), (.585, .560, .538), (.632, .578, .530), (.645, .625, .600)) if rust else ((.597, .580, .574), (.552, .543, .547), (.608, .573, .548), (.614, .612, .616))      # the pedestal is a warm white (204, 203)
        col = mix(a1, a2, step(.35, .68, big)); col = mix(col, a3, step(.52, .75, mid) * .45); col = mix(col, a4, step(.55, .3, noise(P, 1.7, 4., .6, off=13.)) * .5)
        if rust: col = mix(col, (.600, .530, .470), step(.55, 1., warm) * .22); col = times(col, .97 + (tone - .5) * .07)      # stone by stone: some pinker, some paler
        col = times(col, .96 + tone * .06 + (warm - .5) * .03 + (sm - .5) * .16 + (grain - .5) * .20); col = mix(col, (.30, .275, .255), step(.54, .68, fleck) * step(.34, .58, sm) * .62 * (1 - .8 * high) * clean); f2 = noise(P, 170., 3., .7, off=71.); col = mix(col, (.235, .205, .185), step(.585, .66, f2) * (.35 + .65 * step(.40, .60, mid)) * .55 * (1 - .7 * high) * clean); col = mix(col, (.72, .70, .675), step(.40, .33, f2) * .35)      # dense fine flecks, dark and pale
        # lines (240): thin, wavy, pinkish brown, nearly level, a few centimetres apart; each fades in and out along its way. Level curves of height plus a gentle noise, so they are thin everywhere and never cross
        lines = 0.
        for gap_, sd_, amp in ((.052, 21., .075), (.083, 27., .110)):
            lv = (h + (noise((x, y, h), 3.2, 4., .60, stretch=(1, 1, 1.8), off=sd_) - .5) * amp + (noise(P, 17., 3., .6, off=sd_ + 3.) - .5) * .014) / gap_; far_ = ab(lv - math('ROUND', lv)) * gap_; lines = mx(lines, step(.0042, .0010, far_) * step(.47, .60, noise((x, y, h), 4.2, 4., .65, stretch=(1, 1, 5.), off=sd_ + 30.)))
        lines = lines * (1 - band_) * (1 - high); col = mix(col, (.400, .245, .200), lines * .42); wob = noise(P, 2.2, 4., .6, off=17.)
        va = noise((x, y, h + wob * .35), 1.6, 5., .6, stretch=(1, 1, 3.), off=41.); vein = step(.008, .0015, ab(va - .47)) * step(.52, .66, noise(P, 2.0, 3., off=61.)) * clean; col = mix(col, (.20, .165, .145), vein * .45)
        pd, pc = cells(vec(x + (sm - .5) * .05, y + (sm - .5) * .05, h * .6 + (sm - .5) * .06), 21.); pc = xyz(pc); spots = step(.45, .62, noise(P, 1.9, 3., .6, off=173.)); pit = mx(step(.0, .06, pc[1] * .20 - pd) * step(.86, .88, pc[0] + spots * .24) , step(.70, .74, noise(P, 38., 2., .6, stretch=(1, 1, .7), off=175.)) * spots) * (1 - high) * clean      # pits, 1 to 4 cm, thick in some fields and rare elsewhere
        # weather. sky: how much of the sky above is open (about .5 on a plain wall); small: hollows of the carving
        small, wide = ao(.05), ao(.45); sky = ao(1.3, vec(0., 0., 1.)); pat = noise(q, 1.5, 6., .65, stretch=(1, 1, .55), off=71.); shel = step(.34, .08, sky) * step(1.02, .35, wide + pat * .3)
        speck = step(.43, .60, noise(q, 26., 6., .74, stretch=(1, 1, .16), off=77.)); fine = step(.47, .55, noise(q, 75., 4., .75, stretch=(1, 1, .45), off=179.)); bands = .22 + .78 * step(.42, .62, noise(q, 1.25, 4., .6, stretch=(1, 1, .10), off=79.) * .75 + pat * .25 + north * .05)      # whole upright stretches, grey with specks
        grey = bands * ((.02 + .20 * speck * fine + .10 * fine) if rust else (.10 + .36 * speck + .12 * fine)) * D * (1 - .55 * calm); wall_ = step(.85, .6, ab(nz)); carved = step(2.55, 2.62, h) * step(3.56, 3.50, h) if rust else 0.
        col = mix(col, (.262, .242, .216), mn(grey * wall_ * (.75 if column else .95), .9)); keep = 1 - carved * .80
        col = mix(col, (.155, .143, .128), keep * mn(shel * step(.30, .60, pat + (sm - .5) * .4) * (.35 + .55 * speck) * D, 1.))
        under = step(.40, .16, sky) * step(.95, .55, wide) * step(.26, .50, noise(q, 5., 5., .65, stretch=(1, 1, .5), off=75.) + pat * .15); col = mix(col, (.110, .098, .084), under * (.50 + .40 * speck) * mn(D, 1.2) * keep)      # soot that stays in the mouldings under a ledge
        for z0, z1, st in soot:      # coves that rain never washes: dark, streaked, their edges rubbed clean (204)
            axis = 1 - diag if z1 < 4.30 else 1.      # not on the piers
            sk = noise(q, 9., 5., .7, stretch=(1, 1, .22), off=161.) * .6 + pat * .4; col = mix(col, mix((.095, .080, .064), (.190, .160, .128), step(.36, .60, sm * .3 + sk * .7)), step(z0 - .01, z0 + .03, h) * step(z1 + .008, z1 - .008, h) * step(.22, .46, sk) * (.72 + .18 * speck + .10 * fine) * axis * (1 - c['edge'] * .6) * st)
        frame = step(.95, .93, mn(ab(x), ab(y))) * step(1.76, 1.78, mx(ab(x), ab(y))) * step(2.02, 2.0, mx(ab(x), ab(y))) * step(.600, .575, ab(h - model.UP['panel_z'])) if rust else 0.      # the ornament round the inscription is as pale as the wall (204, 206)
        hollow = (1 - frame * .88) * (1 - (.45 * step(5.14, 5.18, h) * step(6.52, 6.48, h) if rust else 0.)) * step(.78, .30, small) * step(.25, .62, noise(P, 4., 4., .6, off=81.) + .12)
        if rust:
            drop = ao(.075, vec(0., 0., 1.)); proud = mx(ab(x), ab(y)) - model.LP['A'] - .16 * step(3.10, 2.60, h) - .012 * step(3.10, 2.99, h)      # drop: is there an edge just above? thin black lines under every ledge, disc and shield
            film = north * step(.12, .60, noise(q, 2.1, 5., .66, stretch=(1, 1, .28), off=231.)); col = mix(col, (.235, .214, .184), film * (.06 + .20 * speck * fine) * wall_)      # north: a thin film; the wall stays as pale as elsewhere (206)
            col = mix(col, (.150, .124, .098), carved * (1 - diag) * step(.030, .055, proud) * step(3.30, 3.33, h) * (.42 + .40 * speck))      # crowns are dirtier than shields and discs (204)
            pil = step(5.14, 5.18, h) * step(6.52, 6.48, h); groove = step(.90, .45, small) * (1 - .95 * frame) * (1 - .55 * pil); col = mix(col, (.250, .222, .190), groove * (.40 + .22 * speck + north * .15) * (1 - carved * .35) * wall_)      # flutes, ornament, cornice teeth
            col = mix(col, (.135, .125, .095), north * step(4.0, 4.02, h) * step(4.225, 4.21, h) * step(.2, -.4, x) * step(.30, .66, speck * .25 + pat * .75) * .75)      # north: the block above the cornice, dark on its right half (206)
            line_ = (1 - .8 * frame) * step(.40, .14, drop) * step(.30, .46, noise((x, y, h * .3), 2.6, 4., .65, off=233.)) * wall_; col = mix(col, mix((.085, .075, .063), (.125, .106, .088), carved), line_ * (.62 + .30 * fine) * (1 - carved * .25))
        col = mix(col, mix((.110, .100, .088), (.105, .086, .068), carved), hollow * .85 * mn(D * 1.05, 1.) * (1 - .35 * step(5.1, 5.2, h) * step(7.13, 7.10, h) * (1. if rust else 0.)))      # the arms: brown-grey in the hollows, not black
        flat = step(.55, .85, nz) * step(.25, .55, noise(P, 3., 5., .65, off=91.) + .10); col = mix(col, (.20, .188, .160), flat * .78 * mn(D + .2, 1.) * (.5 + .5 * speck)); col = mix(col, (.115, .135, .060), step(.55, .85, nz) * step(.62, .74, noise(P, 2.2, 5., .7, off=101.)) * step(.95, .6, wide) * .7)
        if rust:
            cr = noise(q, 7., 5., .68, stretch=(1, 1, .30), off=221.) * .7 + speck * .15 + pat * .15; col = mix(col, mix((.045, .040, .033), (.115, .102, .084), speck), step(6.93, 7.10, h) * step(7.32, 7.28, h) * diag * step(.36, .52, cr) * .85)
            col = mix(col, (.075, .067, .056), step(7.13, 7.18, h) * step(7.32, 7.28, h) * (1 - diag) * step(.45, .56, cr) * .75)
            crust = north * step(6.86, 6.98, h) * step(7.36, 7.30, h) * step(.40, .54, noise(q, 5., 5., .68, stretch=(1, 1, .4), off=241.)); col = mix(col, mix((.045, .040, .033), (.110, .098, .080), speck), crust * .85)      # black crust along the north cornice (206)
            col = mix(col, (.070, .062, .052), drips(c, u, [(3.56, .50, 1., .28), (4.222, .24, 1., .9), (4.607, .30, .8, .5), (5.05, .45, 1., .5), (6.86, .45, .9, .5), (3.995, .11, 1., .9), (2.25, .20, .8, .4)], 57.) * north * .9)      # the north side has more and longer runs
            moss = step(.15, .30, ab(ab(x) - ab(y)) * -1. + .75) * step(1.2, 1.8, y) * step(.10, .45, nz) * step(3.70, 3.90, h) * step(4.6, 4.4, h) * step(.56, .63, noise(P, 19., 5., .7, off=239.) * .7 + noise(P, 5., 3., .6, off=243.) * .3); col = mix(col, mix((.120, .125, .038), (.062, .066, .024), sm), moss * .85)      # moss in cushions on the north scrolls (206)
            ax = mn(ab(x), ab(y)); d0 = None      # brown runs under the stems of some coats of arms, and few of them
            for i in (.5, 1.5): d_ = ab(ab(ax - i * relief.ARMS_DX - (noise(q, 3., 2., stretch=(1, 1, .2), off=111.) - .5) * .08) - .07); d0 = d_ if d0 is None else mn(d0, d_)
            rr = step(.075, .0, d0) * step(2.0, 2.15, h) * step(2.86, 2.74, h) * step(.36, .54, noise(q, 1.1, 2., .5, stretch=(1, 1, .2), off=123.)) * step(.42, .66, noise(q, 13., 4., .65, stretch=(1, 1, .06), off=121.)); col = mix(col, (.300, .205, .140), rr * .50 * (1 - diag))
            # corners between panel and pier: water collects there and leaves a black line all the way down the curve, broader where the photos show it. gap = metres from the pier along the panel
            cu = (y * c['tx'] - x * c['ty']) / hl; gap = ab(ab(x) - ab(y)) - model.LP['pier_half'] * np.sqrt(2); jag = noise(q, 30., 4., .7, stretch=(1, 1, .20), off=127.); slow = noise(q, 5.5, 3., .6, stretch=(1, 1, .6), off=237.); die = step(1.99, 2.0, h) * step(4.0, 3.99, h) * (1 - diag); black = 0.
            thin_ = lambda w_: 1 - step(w_ * .5, w_ + .004, gap + (jag - .5) * .016)
            black = mx(black, thin_(.006 + .016 * step(.42, .66, slow)) * step(3.60, 3.50, h) * step(.36, .50, slow + (jag - .5) * .3) * .9)
            for face, sg, wd, z0, z1, top in (('E', -1, .125, 2.606, 3.54, .52), ('W', -1, .060, 2.27, 2.64, .10), ('W', 1, .075, 2.27, 2.66, .10), ('N', 1, .078, 2.66, 3.93, .30), ('N', -1, .030, 2.95, 3.93, .40), ('N', -1, .035, 2.02, 2.32, .10), ('E', 1, .022, 2.30, 2.95, .20)):
                nx_, ny_ = dict(E=(1, 0), W=(-1, 0), N=(0, 1))[face]; on_ = step(.90, .97, (c['tx'] * nx_ + c['ty'] * ny_) / hl) * step(-.01, .01, cu * sg)
                w_ = wd * step(z1, z1 - top, h) * (1. if face == 'E' and sg < 0 else step(z0, z0 + min(.30, (z1 - z0) * .35), h)) + (slow - .5) * (.05 if face == 'E' and sg < 0 else .13) * (wd / .06 if wd < .06 else 1.) * step(z1, z1 - top * .5, h); black = mx(black, on_ * (1 - step(w_ - .012, w_ + .006, gap + (jag - .5) * .022)) * step(z0 - .002, z0 + .004, h) * step(z1 + .01, z1 - .01, h) * step(.0, .01, w_))
            col = mix(col, mix((.024, .022, .019), (.075, .066, .055), step(.45, .70, jag) * .7), black * die * .985)
            west = step(.90, .97, 0 - c['tx'] / hl); foot_ = 0.      # west: black runs from the joint under the panel, where 205 shows them
            for y0, wd, ln, st in ((.19, .044, .40, 1.), (.02, .034, .27, .95), (.10, .010, .15, .8), (-.52, .028, .17, .9), (-.47, .009, .20, .7), (-1.52, .022, .18, .8), (-1.60, .034, .13, .9), (1.10, .010, .10, .7), (.95, .018, .07, .6), (.55, .008, .12, .6)): foot_ = mx(foot_, streak(y - y0 + (noise(q, 9., 2., .5, stretch=(0, 0, 1.), off=3.) - .5) * .02, 2.602 - h, wd, ln, jag) * st)
            col = mix(col, (.026, .023, .019), foot_ * west * (.95 + .05 * speck))
            # the flank of the north-west pier (206): black from the top edge, green growth in patches beside it
            nw = step(.35, .6, c['tx']) * step(.35, .6, c['ty']) * step(0., -.5, x) * step(2., 2.5, y); al = (y - x) * .7071; soak = step(.50, .60, slow * .45 + jag * .35 + step(3.35, 4.0, h) * .32) * step(.36, .12, ab(al - 2.72)); col = mix(col, (.040, .036, .030), nw * soak * step(4.06, 4.02, h) * step(3.1, 3.5, h) * .85)
            green = nw * step(.15, .05, ab(al - 3.0) + (slow - .5) * .25) * step(2.75, 3.05, h) * step(3.85, 3.6, h) * step(.50, .58, noise(q, 24., 5., .72, stretch=(1, 1, .45), off=131.) * .65 + jag * .35); col = mix(col, mix((.150, .145, .035), (.070, .075, .022), sm), green * .85)
        if column:      # the hoods under the corners of the capital are stained orange-brown (236, 288)
            shell = step(.40, .25, ab(ab(x) - ab(y)) * .7071) * step(19.95, 20.05, h) * step(20.42, 20.32, h) * step(1.22, 1.10, math('SQRT', x * x + y * y)); under_ = step(.40, .25, ab(ab(x) - ab(y)) * .7071) * step(20.10, 20.22, h) * step(20.54, 20.46, h) * step(1.37, 1.30, math('SQRT', x * x + y * y)) * step(.0, -.3, nz); shell = mx(shell, under_); col = mix(col, mix((.30, .20, .105), (.13, .082, .046), noise(q, 7., 4., .6, stretch=(1, 1, .3), off=141.)), shell * step(.30, .55, noise(P, 3., 3., .6, off=151.) + .08) * .75)
        if rust:
            rod = diag * step(2.68, 2.70, h) * step(3.53, 3.51, h) * step(.05, .035, ab((ab(x) + ab(y)) * .7071 - (model.LP['pier_front'] - .062))) * step(model.LP['pier_half'] - .06, model.LP['pier_half'] - .04, ab(ab(x) - ab(y)) * .7071); col = mix(col, (.050, .044, .037), rod * step(.80, .45, small) * .92)      # the slot round a rod is black on every side
        dr = drips(c, u, ledges, 2.); col = mix(col, (.075, .067, .057), dr * (.90 if rust else .50))
        if rust:      # dirt sits in every level joint and under every edge as a thin black line, seldom broken; just below it the stone is damp and brown
            seam = damp = 0.; thick = .55 + .9 * step(.35, .65, noise(P, 4.5, 4., .7, off=33.)); there = step(.27, .36, pat)
            for z_, hw_, st in ((1.977, .006, .8), (2.251, .0055, 1.), (2.601, .0065, 1.), (3.556, .0050, .95), (3.652, .0035, .7), (3.794, .0085, .95), (3.914, .0035, .7), (4.002, .0060, .9), (4.606, .0050, .9), (4.956, .0040, .8)): e_ = ab(h - z_) + (sm - .5) * .004; seam = mx(seam, (1 - step(thick * hw_ * .7, thick * hw_ * 1.3, e_)) * st); damp = mx(damp, step(.045, .0, z_ - h) * step(-.002, .002, z_ - h) * st)
            side_ = (1 - diag * step(4.10, 4.05, h)) * wall_; col = mix(col, (.215, .182, .148), damp * step(.35, .62, pat * .5 + speck * .5) * side_ * .55); col = mix(col, (.030, .027, .023), seam * there * side_ * .93)
        col = mix(col, (.115, .098, .080), joint * (.35 + .45 * step(.40, .60, pat))); col = mix(col, (.090, .076, .062), pit * .88)
        chip = c['edge'] * step(.60, .66, noise(P, 9., 3., .6, off=131.)); col = mix(col, (.61, .59, .565), c['edge'] * step(.35, .7, mid) * .35 * (1 - dr) + chip * .3)
        rough = .84 + (sm - .5) * .16; hgt = (grain - .5) * .0012 + (sm - .5) * .0034 + (mid - .5) * .004 - pit * .0050 - joint * .0040 - chip * .004 - vein * .0007
        return col, rough, hgt, c['B']
    return fn

def marble():
    """Only the occlusion of the marble base (sheet `marble`, uv 1): its colour comes from the two tiles of marble.py and from vertex colours (sheets.marble_uv)."""
    def fn(): c = common(); o = ao(.45, samples=16) * .7 + ao(.08) * .3; return vec(o, o, o), .6, 0., c['N']
    return fn

def apron():
    """Dark stone slabs worn by feet: neutral grey, hardly a difference from slab to slab, stains and gum spots."""
    def fn():
        c = common(); P, h, nz = c['P'], c['h'], c['nz']; r1, r2, r3 = c['r']; sm = noise(P, 13., 5., .65); grain = noise(P, 120., 3., .75); pat = noise(P, 1.1, 5., .6); st = noise(P, 3.7, 5., .65, off=9.)
        col = mix((.072, .072, .071), (.094, .094, .092), step(.3, .7, pat)); col = times(col, 1 + (r1 - .5) * .07 + (sm - .5) * .3 + (grain - .5) * .42); col = mix(col, (.050, .049, .047), step(.55, .72, st) * .5)      # neutral dark grey, the slabs nearly alike (259)
        pd, pc = cells(P, 5.); col = mix(col, (.030, .028, .026), step(.10, .07, pd) * step(.75, .8, xyz(pc)[0]) * .7); small = ao(.06); wide = ao(.5); col = mix(col, (.032, .029, .025), step(.80, .3, small) * .85); col = mix(col, (.055, .051, .043), step(.80, .45, wide) * .5)
        chip = c['edge'] * step(.50, .62, noise(P, 7., 3., .6, off=5.)); col = mix(col, (.21, .20, .18), c['edge'] * .45 + chip * .3); return col, .80 + (sm - .5) * .2 - step(.5, .7, pat) * .10, (grain - .5) * .0012 + (sm - .5) * .0030 - chip * .004, c['B']
    return fn

def bronze():
    """Old bronze, matt red-brown (242, 288, 204), darker in the hollows; white droppings in many upright streaks down the dome, a few specks on the wreath."""
    def fn():
        c = common(); P, h, nz = c['P'], c['h'], c['nz']; big = noise(P, 3., 4., .6); sm = noise(P, 22., 4., .65); small = ao(.03); up = step(20., 20.1, h); col = mix(mix((.022, .013, .011), (.045, .025, .020), step(.38, .70, big)), mix((.033, .013, .011), (.066, .025, .020), step(.38, .70, big)), up); col = times(col, .72 + sm * .56); col = mix(col, (.020, .015, .013), step(.85, .4, small) * .85); col = times(col, .30 + .70 * step(1.6, 1.8, h)) ; col = mix(col, times(col, .62), step(18., 17.9, h) * step(1.7, 1.8, h))      # the ball is redder than the wreath (242 against 204), the wreath brown-black, the small plates nearly black
        th = math('ARCTAN2', c['y'], c['x']); dome = step(20., 20.1, h); st = noise((math('COSINE', th) * .66, math('SINE', th) * .66, h * .10), 21., 5., .68, off=7.); ln = noise((math('COSINE', th) * .66, math('SINE', th) * .66, 0.), 9., 3., .6, off=17.); run = step(.57, .63, st) * dome * step(23.98 - .75 * .92, 23.88, h + (ln - .5) * .9) * step(.36, .52, sm + .10)
        run = mx(run, step(.70, .74, noise(P, 26., 3., .6, off=3.)) * step(.5, .8, nz) * .7); col = mix(col, (.090, .054, .040), c['edge'] * .35); col = mix(col, (.52, .505, .47), run * .75)
        return col, .74 + (sm - .5) * .25 + run * .15, (sm - .5) * .0015, c['N']
    return fn

def paint():      # letters: black, rubbed thin here and there so the stone greys them
    def fn():
        c = common(); P = c['P']; w = noise(P, 60., 4., .7); big = noise(P, 7., 3., .6); return mix((.018, .017, .017), (.20, .19, .17), step(.60, .78, w * .6 + big * .4) * .55 + c['edge'] * .12), .60 + w * .2, (w - .5) * .0004, c['N']
    return fn

L, U = model.LP, model.UP
LOWER = lioz([(4.222, .20, 1., .75), (4.00, .085, 1., .95), (4.607, .18, .9, .40), (5.05, .07, .7, .55), (7.22, .26, .9, .7), (2.601, .13, .7, .18), (2.251, .15, .7, .22), (1.975, .10, .6, .3), (3.655, .06, .7, .5), (3.555, .22, .6, .22), (4.955, .15, .7, .35), (6.50, .12, .4, .3)], 1.,
             dict(z=(2.25, 2.60, 3.555, 4.00, 4.222, 4.607, 5.05, 5.15, 6.50, 6.86, 7.22), w=1.75, fixed={2: 9., 8: .925}), rust=True, soot=[(3.655, 3.735, .90), (3.785, 3.805, .95), (3.82, 3.915, 1.), (3.935, 4.00, .72), (4.02, 4.215, .62), (4.36, 4.59, .36), (4.955, 5.004, .75), (6.99, 7.13, .50), (7.14, 7.225, 1.15)])
COLUMN = lioz([(8.05, .25, .8, .45), (8.31, .10, .5, .45), (8.72, .12, .7, .45), (9.64, .22, .8, .45), (12.09, .10, .5, .45), (12.46, .30, .6, .45), (19.86, .30, .7, .45), (21.50, .16, .8, .45), (21.26, .12, .5, .45), (23.02, .26, .6, .45), (22.07, .12, .5, .45)], .48,
              dict(z=(8.05, 8.40, 8.98, 9.67, 10.84, 12.09, 13.55, 14.85, 16.1, 17.3, 18.4, 19.455, 19.88, 22.7), w=2.9, r=.95, s=.45), column=True, soot=[(8.06, 8.42, .60), (8.98, 9.66, .50), (12.09, 12.38, .30)])
