# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared by all scripts of the platforms (Cascais line, Cais do Sodré). Study: parts/cais_do_sodre/PLATFORMS.md, map outlines: data/osm.json.
Everything is drawn in the station frame: s metres west from the head of the tracks, t metres across (+ = north, the square's side), z = height of the project.
lay(fn) turns a drawing in (s, t, z) into project metres; spot(s, t, z) + here(fn) do the same for things that stand in many places (b.copies)."""
import json, math, pathlib, sys
HERE_ = pathlib.Path(__file__).resolve().parent; CDS = HERE_.parent / 'cais_do_sodre'; sys.path.insert(0, str(CDS)); sys.dont_write_bytecode = True
from base import *                                                                                      # noqa: F401,F403   shapes, materials, Build
HERE = HERE_; sys.path.insert(0, str(HERE))
FLOOR, RAIL, BED, ROOF, TOP = -6.30, -7.40, -7.60, -3.40, -3.10                                          # platforms and halls, top of rail, trench floor, underside and top of the canopies
W = lambda s, t: (-757 - .9425 * s + .334 * t, -662 + .334 * s + .9425 * t)
ANG = math.degrees(math.atan2(-.334, .9425))
END = 207.4                                                                                             # west end of the platforms
line = lambda *p: (lambda s: float(np.interp(s, [q[0] for q in p], [q[1] for q in p])))
E1, E2 = line((0, 21.)), line((-2, 10.1), (143, 10.1), (207.4, 9.7))                                      # platform edges (OSM)
E3, E4 = line((-2, .05), (178, .05), (192.8, .3), (207.4, 1.)), line((-2, -7.2), (162, -7.3), (185.7, -7.1), (196.9, -6.9), (207.6, -6.4))
E5, E6 = line((-2, -17.1), (134.1, -17.1), (168.9, -15.3), (207.6, -10.8)), line((-2, -24.4), (130, -24.5), (154.3, -23.6), (170.6, -22.6), (190.9, -20.6), (207.7, -18.3))
NORTH, SOUTH = line((0, 24.8)), line((-2, -32.), (130, -32.), (146.5, -31.7), (170.8, -30.8), (207.8, -26.))
PLATFORMS = [('1', E1, NORTH), ('23', E3, E2), ('45', E5, E4), ('6', SOUTH, E6)]                          # name, southern edge, northern edge
TRENCHES = [('12', E2, E1), ('34', E4, E3), ('56', E6, E5)]
_o = json.loads((HERE / 'data/osm.json').read_text())['rails']
def _track(edge, off, *ways):                                                                           # beside its platform as far as that goes, then the map's line
    far = sorted((tuple(p) for w in ways for p in _o[w] if p[0] > 212)); return line(*[(s, edge(s) + off) for s in (0, 120, 140, 150, 160, 170, 180, 190, 200, 207)], *far)
TRACKS = {'1': _track(E1, -1.70, '419105242'), 'm': line((0, 15.55), (240, 15.6), (288, 16.0), (314.4, 16.8)), '2': _track(E2, 1.70, '23745760'), '3': _track(E3, -1.75, '95417304'), '4': _track(E4, 1.70, '95417217'), '5': _track(E5, -1.75, '98495922'), '6': _track(E6, 1.75, '23745762')}
STOP = 250.                                                                                             # our ground ends here; the simple city's tracks go on
MASTS, MID = (29.5, 62., 94., 126., 159., 191.), dict(zip(('1', '23', '45', '6'), (23.8, 4.6, -12.6, -28.7)))
COLUMNS = (-2.6, 13.3, 45.7, 78., 110., 142.5, 175.)                                                      # the same twin posts, but only up to the canopy; none where a stair well is (below)
# stair wells to the metro: platform, s of the top step, s of the foot, t from, to, escalators
WELLS = [('23', 34.6, 43.9, 2.4, 7.4, 3), ('23', 89.4, 79.6, 2.4, 7.4, 0), ('45', 34.6, 43.9, -14.9, -9.9, 3), ('45', 105.4, 95.6, -14.8, -9.9, 0), ('6', 68.4, 82.2, -31.7, -28.2, 2), ('6', 121.6, 106.2, -31.7, -28.2, 0)]
SPOTS = [(s, t) for n, t in MID.items() for s in COLUMNS if not any(q == n and min(a, b) - .6 < s < max(a, b) + .6 and t0 - .4 < t < t1 + .4 for q, a, b, t0, t1, _ in WELLS)]
FLOORS_IN = [(-10.2, -2, SOUTH(-2) - .1, 24.9)]                                                          # level floors besides the platforms (s0, s1, t0, t1): cross passage; pf_hall.py's halls
def world(m, q):
    """Appends the drawing q in (s, t, z) to m. The frame is mirrored, so every face is turned round."""
    q.v = [(*W(a, b), c) for a, b, c in q.v]; _turn(q); m.join(q); return m
def _turn(q): q.f = [f[::-1] for f in q.f]; q.uv = {k: u[::-1] for k, u in q.uv.items()}
def lay(*fns):
    def f(m):
        for fn in fns: q = Mesh(); fn(q); world(m, q)
    return f
def here(fn):
    """For b.copies: fn draws round (0, 0, 0) in (s, t, z)."""
    def f(m): q = Mesh(); fn(q); q.v = [(-a, b, c) for a, b, c in q.v]; _turn(q); m.join(q)
    return f
def spot(s, t, z, turn=0): return (*W(s, t), z, ANG - turn)                                              # turn: degrees from +s towards +t
def bx(m, s0, s1, t0, t1, z0, z1, mat, tint=(1, 1, 1), b=0., back=True): box(m, min(s0, s1), max(s0, s1), min(t0, t1), max(t0, t1), min(z0, z1), max(z0, z1), mat, b if not FAR else 0., back, tint)
def quad(m, p, mat, tint=(1, 1, 1), uv=None): m.add(p, [[0, 1, 2, 3]], mat, tint=tint, uv=uv)
def see(m, p, mat, eye, tint=(1, 1, 1)):
    """One flat face, turned so that it is seen from eye. tint: one colour or one for each corner."""
    n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0])); m.add(list(p), [list(range(len(p)))[::1 if np.dot(n, np.subtract(eye, p[0])) > 0 else -1]], mat, tint=tint)
def band(m, ss, lo, hi, z, mat, tint=(1, 1, 1), size=None, up=True, tone=None):
    """Level ribbon between two lines t = lo(s), hi(s). size: the picture runs along s; tone(s, t): brightness."""
    lo, hi = [f if callable(f) else (lambda s, f=f: f) for f in (lo, hi)]; v, c, uv = [], [], []
    for s in ss:
        for t in (lo(s), hi(s)): k = tone(s, t) if tone else 1; v.append((s, t, z)); c.append(tuple(a * k for a in tint)); uv.append((s / (size or 1), (t - lo(ss[0])) / (size or 1)))
    m.add(v, [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::1 if up else -1] for i in range(len(ss) - 1)], mat, tint=c, uv=uv if size else None)
def wall(m, ss, f, z0, z1, mat, tint=(1, 1, 1), side=1, low=.55, seed=0):
    """Upright face along t = f(s), free side +t (side 1) or -t (-1), darker towards the foot and in slow patches."""
    zs = [z0, z1] if FAR else [z0, z0 + .35 * (z1 - z0), z1]; r = np.random.default_rng(seed); k = 1 + .10 * np.convolve(r.normal(0, 1, len(ss) + 4), np.ones(5) / 2.2, 'valid'); n = len(zs)
    m.add([(s, f(s), z) for s in ss for z in zs], [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j][::side] for i in range(len(ss) - 1) for j in range(n - 1)], mat, tint=[tuple(a * k[i] * (low + (1 - low) * (z - z0) / (z1 - z0)) for a in tint) for i in range(len(ss)) for z in zs])
def steps_(a, b, d): return np.linspace(a, b, max(1, round((b - a) / d)) + 1)
def ibeam(m, a, b, z0, z1, w, mat, tint, along='s', at=0.):
    """I-beam from a to b, lying along s (at = its t) or along t (at = its s), flanges w wide."""
    f = min(.03, (z1 - z0) / 6)
    for p0, p1, h0, h1 in ((-w / 2, w / 2, z0, z0 + f), (-w / 2, w / 2, z1 - f, z1), (-.012, .012, z0 + f, z1 - f)): bx(m, *((a, b, at + p0, at + p1) if along == 's' else (at + p0, at + p1, a, b)), h0, h1, mat, tint)
def noise(x, y, w=1.):
    from mathutils import noise as n_, Vector
    return n_.noise(Vector((x / w, y / w, 3.7)))
# ---- pictures of our own (paint.py): name: (roughness, colour of the far version, metres of one picture)
OWN = dict(pf_grate=(.75, (.16, .155, .15), 1.2), pf_stud=(.75, (.55, .42, .13), .6), pf_floor=(.42, (.44, .41, .36), 3.), pf_signs=(.45, (.3, .3, .3), 1.), pf_ballast=(.95, (.22, .20, .18), 1.6))
STEEL, WHITE, CONC, SOFFIT = (.42, .435, .44), (.62, .63, .62), (.60, .57, .51), (.60, .555, .47)
def own(b):
    """Adds our materials to a Build. After Build(), which looks for every picture it knows in cais_do_sodre/tex."""
    PICTURES.update({n: (n, r, c) for n, (r, c, _) in OWN.items()}); TINTED.update(OWN); carmo.SIZE.update({n: q for n, (_, _, q) in OWN.items()})
    FLAT.update(pf_steel=((1, 1, 1), .5), pf_dark=((1, 1, 1), .95), pf_lamp=((.80, .82, .80), .4), pf_led=((.9, .08, .03), .5), pf_glow=((.3, .3, .3), .5), pf_tagdecal=((.1, .1, .1), .8)); TINTED.update(('pf_steel', 'pf_dark'))
    if FAR: return
    for n, (r, _, _) in OWN.items(): b.M[n] = mats._material('cds_' + n, img=n, rough=r, tint=True, tex=HERE / 'tex')
    b.M['pf_steel'] = mats._material('cds_pf_steel', (1, 1, 1), .5, tint=True); b.M['pf_dark'] = mats._material('cds_pf_dark', (1, 1, 1), .95, tint=True); b.M['pf_dark'].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    g = b.M['pf_glow'] = mats._material('cds_pf_glow', img='pf_signs', rough=.5, tex=HERE / 'tex'); n = g.node_tree; p = n.nodes['Principled BSDF']; n.links.new(p.inputs['Base Color'].links[0].from_socket, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.6      # boards and lamps that shine
    g = b.M['pf_tagdecal'] = mats._material('cds_pf_tagdecal', img='pf_tags', rough=.8, tex=HERE / 'tex'); n = g.node_tree; p = n.nodes['Principled BSDF']; n.links.new(p.inputs['Base Color'].links[0].from_node.outputs['Alpha'], p.inputs['Alpha']); g.surface_render_method = 'BLENDED'
    b.M['pf_lamp'] = mats._material('cds_pf_lamp', (.80, .82, .80), .4, emit=(1, .97, .88, 1.4)); b.M['pf_led'] = mats._material('cds_pf_led', (.5, .04, .02), .5, emit=(1, .10, .03, 1.6))
# ---- signs: one sheet, paint.py writes where each one lies: tex/signs.json {name: [u0, v0, u1, v1, width / height]}
SIGNS = json.loads(f.read_text()) if (f := HERE / 'tex/signs.json').exists() else {}
def sign(m, name, face, at, a, z0, z1, w=None, tint=(1, 1, 1), mat='pf_signs'):
    """A picture that reads the right way round. face: the side one reads it from, '+s' (from the platforms), '-s' (from the halls), '+t' (from the north), '-t'; at: its s or t; a: middle along the wall; w: width, else as painted."""
    if FAR: return
    u0, v0, u1, v1, q = SIGNS[name]; w = w or (z1 - z0) * q; h = w / 2; l, r = {'+s': (a + h, a - h), '-s': (a - h, a + h), '+t': (a - h, a + h), '-t': (a + h, a - h)}[face]
    p = [(at, l, z0), (at, r, z0), (at, r, z1), (at, l, z1)] if face[1] == 's' else [(l, at, z0), (r, at, z0), (r, at, z1), (l, at, z1)]; n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[0 if face[1] == 's' else 1]; uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    if n * (1 if face[0] == '+' else -1) < 0: p, uv = p[::-1], uv[::-1]
    quad(m, p, mat, tint, uv)
