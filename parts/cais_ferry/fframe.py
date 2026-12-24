# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shared by all scripts of the river terminal. Study: parts/cais_do_sodre/FERRY_TERMINAL.md. Helpers come from parts/cais_platforms/frame.py; here are this place's own frame, sizes, materials and pictures.
Terminal frame: s metres west along the building from its south-east corner, t metres across (+ = north, land; - = river), z = height of the project. The frame is mirrored like the station's, so frame.py's helpers work as they are."""
import json, math, pathlib, sys
import numpy as np
FERRY = pathlib.Path(__file__).resolve().parent; PF = FERRY.parent / 'cais_platforms'; sys.path.insert(0, str(PF)); sys.dont_write_bytecode = True
import frame as pf
_c, _s = math.cos(math.radians(5.26)), math.sin(math.radians(5.26))
def W(s, t): return (-741.8 - _c * s + _s * t, -782.1 + _s * s + _c * t)
def back(x, y): return (-_c * (x + 741.8) + _s * (y + 782.1), _s * (x + 741.8) + _c * (y + 782.1))
pf.W, pf.ANG, pf.HERE = W, math.degrees(math.atan2(-_s, _c)), FERRY
pf.SIGNS.clear(); pf.SIGNS.update(json.loads((PF / 'tex/hall.json').read_text()))                         # shops and adverts painted for the station; ours follow
if (FERRY / 'tex/signs.json').exists(): pf.SIGNS.update(json.loads((FERRY / 'tex/signs.json').read_text()))
from frame import *                                                                                     # noqa: F401,F403
from frame import _turn as flip                                                                                 # noqa: F401
from pf_track import bar                                                                                # noqa: F401
import mesh as K
HERE = FERRY; sys.path.insert(0, str(HERE))                                                          # first: modules here have namesakes there
SHELL = '--shell' in sys.argv                                                                             # what one sees from the station, with its concrete, for the light form (shell.glb); far.glb holds the rest
# ---- heights
FLOOR = -6.40                                                                                           # halls and gallery, level with the paving at the main door (cais_do_sodre: -6.40)
DECK, WATER = -8.80, -10.0                                                                 # pontoon, river. The ferry's sill is at -8.96, its gate folds down onto the deck (parts/vehicles/FERRY.md)
LOWTOP, HIGHTOP = -2.75, 1.78                                                                           # roofs: river side and land side (laser)
HALLC, CORC, ENTC = -3.22, -2.62, -.80                                                                  # ceilings: waiting halls, corridor, entrance hall
CANT, CANU = .65, -.05                                                                                  # canopy: top (laser), underside
# ---- plan
LAND, MIDT, GLASS = 27.9, 10.6, 1.9                                                                     # north front; wall between corridor and halls, step of the roof; glass towards the river
DOOR0, DOOR1, DOORG = 13.4, 28.4, 27.25                                                                 # entrance bays between, plane of their glass
NORTHW = 17.9                                                                                           # north wall of the corridor
GAL0, GAL1, GEND = 100.5, 107.9, -12.                                                                   # gallery of dock 3: sides, river end
GW0, GW1, GFOOT = 101.4, 105.0, -40.6                                                                   # gangway: outer faces of its trusses, foot on the pontoon
GATE0, GATE1 = 84.0, 90.6                                                                               # turnstile line: concrete column, end wall of the corridor
HALL0, HALL1 = 76.5, 99.5                                                                               # waiting hall 3
OPEN0, OPEN1 = 112.5, 114.9                                                                             # boarding opening in the river face of the pontoon
MAIN, STRIP_ = (96.1, 131.5, -46.3, -39.2), (91.2, 136.1, -48.1, -46.3)                                  # pontoon: hull and the longer strip on its river side (OSM 155614426)
PIERS = dict(p1=(0., 7.3), p2=(50.2, 57.6))                                                             # galleries of docks 1 and 2
TAIL = [(135.8, 27.9), (147.2, 14.2), (164.1, 28.5), (166.5, 30.5), (172.8, 23.4), (165.9, 17.1), (145., 0.)]      # slanting west end (OSM)
canw = lambda t: (13.4 - (t - 28) * .2478, 28.4 - (t - 28) * .2767)                                       # canopy: east and west edge at t (OSM 222143564), t 28 to 62.7
gangz = lambda t: float(np.interp(t, [-41.5, GFOOT, GEND - .3], [DECK + .005, DECK + .06, FLOOR]))
# ---- colours, multiplied with the pictures
CONCR, PALE, STEELG, DARKS, CEIL_ = (.44, .425, .395), (.60, .605, .60), (.30, .325, .345), (.045, .048, .052), (.105, .108, .112)
INOX, TUBE, RAILW, BLACK = (.25, .255, .26), (.42, .43, .435), (.60, .61, .60), (.022, .022, .024)
def lit(s, t, z=0):
    """Light indoors (daylight through glass and doors, and the lamps) as a multiple of the outdoor shade light, painted into the vertices: the page knows no shade and no lamps indoors. Above 1 near the glass: an eye indoors opens (photos 42, 46: concrete 115 to 139 of 255). Tint times this must stay below 1."""
    if FAR: return .45                                                                                   # light form: a dim room behind the open door, as dark glass beside it
    if t < MIDT: k = .85 + .50 * math.exp(-max(0, t - GLASS) / 3.4)
    elif t > NORTHW: k = .85 + .45 * math.exp(-max(0, DOORG - t) / 4.)
    else: k = .72 + .33 * math.exp(-max(0, abs(s - 21) - 7.5) / 5.) * (.5 + .5 * (t - MIDT) / (NORTHW - MIDT)) + .33 * math.exp(-max(0, abs(s - 87.3) - 3.3) / 4.) * (1 - .55 * (t - MIDT) / (NORTHW - MIDT))
    return min(1.35, k * (1 + .05 * math.sin(1.57 * s) * math.sin(1.7 * t)))
def patch(m, a, b, c, d, mat, eye, tint=(1, 1, 1), step=1.6, shade=lit, uv=None):
    """Flat four-cornered face a b c d, cut into cells of about step metres so that the shade can change over it, seen from eye. uv: function (s, t, z) -> (u, v)."""
    a, b, c, d = [np.array(q, float) for q in (a, b, c, d)]; nu, nv = (1, 1) if FAR else [max(1, math.ceil(max(np.linalg.norm(p), np.linalg.norm(q)) / step - .01)) for p, q in ((b - a, c - d), (d - a, c - b))]; V = []
    for i in range(nu + 1):
        for j in range(nv + 1): u, v = i / nu, j / nv; V.append(tuple((a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v))
    f = [[i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1] for i in range(nu) for j in range(nv)]; n = np.cross(b - a, d - a)
    if np.dot(n, np.array(eye, float) - a) < 0: f = [q[::-1] for q in f]
    m.add(V, f, mat, tint=[tuple(q * (shade(*p) if shade else 1) for q in tint) for p in V], uv=[uv(*p) for p in V] if uv else None)
JOINT = -4.30                                                                                           # a level joint of the formwork; the next ones 2.25 m apart
def board(a, b):
    """uv of the formwork picture (4 panels of 1.125 m, 2 rows of 2.25 m) along the wall from a to b."""
    a, d = np.array(a[:2], float), np.subtract(b[:2], a[:2]); d = d / np.hypot(*d); return lambda s, t, z: ((((s - a[0]) * d[0] + (t - a[1]) * d[1])) / 4.5, (z - JOINT) / 4.5)
def cwall(m, a, b, z0, z1, eye, tint=CONCR, holes=(), shade=lit, mat='cf_board', step=1.6, band=None):
    """Concrete wall from a to b (s, t), seen from eye (s, t), with square holes [(from a, to, z0, z1)...]. band: (height, tint) of the painted foot."""
    a, b = np.array(a, float), np.array(b, float); l = np.hypot(*(b - a)); d = (b - a) / l; P = lambda u, z: (*(a + d * u), z); uv = board(a, b)
    if shade is lit: shade = lambda s, t, z: lit(s, t) * (.74 + .26 * math.sin(math.pi * min(1, max(0, (z - z0) / (z1 - z0)))) ** .7)      # indoors: darker towards floor and ceiling
    us = sorted({0., l, *[q for h in holes for q in h[:2]]}); zs = sorted({z0, z1, *[q for h in holes for q in h[2:]], *([band[0]] if band else [])})
    for u0, u1 in zip(us, us[1:]):
        for h0, h1 in zip(zs, zs[1:]):
            if any(h[0] <= (u0 + u1) / 2 <= h[1] and h[2] <= (h0 + h1) / 2 <= h[3] for h in holes): continue
            patch(m, P(u0, h0), P(u1, h0), P(u1, h1), P(u0, h1), mat, (*eye, (h0 + h1) / 2), band[1] if band and h1 <= band[0] + 1e-6 else tint, step, shade, uv if mat == 'cf_board' else None)
def cbox(m, s0, s1, t0, t1, z0, z1, tint=CONCR, shade=None, b=0., mat='cf_board', top=True, low=True):
    """Concrete block with the formwork picture on its four sides."""
    for p, q, e in (((s0, t0), (s1, t0), (0, -1)), ((s0, t1), (s1, t1), (0, 1)), ((s0, t0), (s0, t1), (-1, 0)), ((s1, t0), (s1, t1), (1, 0))): cwall(m, p, q, z0, z1, (p[0] + e[0], p[1] + e[1]), tint, shade=shade, mat=mat, step=2.2)
    for z, u, on in ((z1, 1, top), (z0, -1, low)):
        if on: patch(m, (s0, t0, z), (s1, t0, z), (s1, t1, z), (s0, t1, z), 'concrete', (s0, t0, z + u), tuple(q * (1.4 if u > 0 else .8) for q in tint), 2.2, shade)
def solid(m, V, f, mat, tint):
    """A closed bulging shape: every face looks away from the middle."""
    v = np.array(V, float); c = v.mean(0); out = lambda q: np.dot(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]), v[q].mean(0) - c) > 0; m.add([tuple(p) for p in V], [q if out(q) else q[::-1] for q in f], mat, tint=tint)
SIX = [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
def rod(m, a, b, r, tint, mat='cf_steel', n=8, caps=False): tube(m, [a, b], r, mat, 4 if FAR else n, caps, tint)
def rail(m, pts, tint=INOX, h=1.0, bars=(.18, .36, .54, .74), post=1.35, lean=.10, mat='cf_steel', r=.024, side=0):
    """Tube rail along points (s, t, z of the floor): flat posts bent at the top, thin bars, a thicker hand tube (photo 152). side: leans that way across."""
    for p, q in zip(pts, pts[1:]):
        p, q = np.array(p, float), np.array(q, float); d = q - p; l = np.hypot(*d[:2]); e = np.array((d[1], -d[0], 0)) / l * side * lean; n = max(1, round(l / post))
        rod(m, tuple(p + e + (0, 0, h)), tuple(q + e + (0, 0, h)), r, TUBE if tint is INOX else tint, mat, L(10, 4), True)      # only the hand tube shines (photo 152)
        if FAR: [rod(m, tuple(p + (0, 0, k)), tuple(q + (0, 0, k)), .02, tint, mat) for k in bars[1::2]]; continue
        for k in bars: rod(m, tuple(p + (0, 0, h * k)), tuple(q + (0, 0, h * k)), .0085, tint, mat, 6)
        for i in range(n + 1):
            o = p + d * i / n; u = d[:2] / l
            for z0, z1, e0, e1 in ((0, .78 * h, 0, 0), (.78 * h, h - .01, 0, 1)):
                A, B = o + e * e0 + (0, 0, z0), o + e * e1 + (0, 0, z1); w = np.array((-u[1], u[0], 0)) * .028; t_ = np.array((*u, 0)) * .006
                m.add([tuple(x) for x in (A - w - t_, A - w + t_, A + w + t_, A + w - t_, B - w - t_, B - w + t_, B + w + t_, B + w - t_)], [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]], mat, tint=tint)
def both(a, b, z0, z1): return [(a, b, z0, z1), (b, a, z0, z1)]                                           # a wall one bumps into from either side
def ring(s0, s1, t0, t1, z0, z1): return [w for a, b in (((s0, t0), (s1, t0)), ((s1, t0), (s1, t1)), ((s1, t1), (s0, t1)), ((s0, t1), (s0, t0))) for w in both(a, b, z0, z1)]
# ---- pictures (paint.py): name: (roughness, colour of the light version, metres of one picture)
MINE = dict(cf_board=(.82, (.80, .80, .79), 4.5), cf_floor=(.44, (.112, .112, .112), 4.), cf_clad=(.48, (.80, .80, .80), 2.4), cf_yellow=(.72, (.50, .35, .035), 2.4), cf_deck=(.78, (.80, .80, .80), 2.4), cf_rust=(.85, (.11, .075, .055), 2.), cf_pitch=(.92, (.20, .195, .12), 4.), cf_rubble=(.95, (.105, .098, .075), 4.), cf_signs=(.45, (.3, .3, .3), 1.))
def own(b):
    """Adds our materials to a Build."""
    PICTURES.update({n: (n, r, c) for n, (r, c, _) in MINE.items()}); TINTED.update(MINE); carmo.SIZE.update({n: q for n, (_, _, q) in MINE.items()})
    FLAT.update(cf_steel=((1, 1, 1), .42), cf_dark=((1, 1, 1), .9), cf_lamp=((.8, .79, .72), .4), cf_glow=((.3, .3, .3), .4), cf_pane=((.86, .93, .95), .03), cf_decal=((.1, .1, .1), .8), ph_glow=((.35, .33, .30), .5), ph_sheet=((.35, .33, .30), .5)); TINTED.update(('cf_steel', 'cf_dark'))
    if FAR: return
    for n, (r, _, _) in MINE.items(): b.M[n] = mats._material(n, img=n, rough=r, tint=True, tex=HERE / 'tex')
    b.M['cf_steel'] = mats._material('cf_steel', (1, 1, 1), .42, tint=True); b.M['cf_dark'] = mats._material('cf_dark', (1, 1, 1), .9, tint=True)
    for n, img, k, tex in (('cf_glow', 'cf_signs', 1.1, HERE), ('ph_glow', 'ph_sheet', .7, PF)):
        g = b.M[n] = mats._material(n, img=img, rough=.35, tex=tex / 'tex'); p = g.node_tree.nodes['Principled BSDF']; g.node_tree.links.new(p.inputs['Base Color'].links[0].from_socket, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = k
    b.M['ph_sheet'] = mats._material('ph_sheet', img='ph_sheet', rough=.5, tex=PF / 'tex')
    b.M['cf_pane'] = mats._material('cf_pane', (.86, .93, .95), .03, alpha=.12)
    for n, k in dict(cf_floor=.12, cf_glow=.08, ph_glow=.08, ph_sheet=.12, cf_signs=.2, cf_board=.25, cf_pane=.1, cf_steel=.15, cf_dark=.1).items(): b.M[n].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = k      # the page mirrors open sky indoors too: a floor at .5 looked frosted there
    g = b.M['cf_decal'] = mats._material('cf_decal', img='cf_decal', rough=.8, tex=HERE / 'tex'); p = g.node_tree.nodes['Principled BSDF']; g.node_tree.links.new(p.inputs['Base Color'].links[0].from_node.outputs['Alpha'], p.inputs['Alpha']); g.surface_render_method = 'BLENDED'
    b.M['cf_lamp'] = mats._material('cf_lamp', (.8, .79, .72), .4, emit=(1, .86, .60, 1.5))
def put(m, name, face, at, a, z0, z1, w=None, mat='cf_signs', tint=(1, 1, 1)): sign(m, name, face, at, a, z0, z1, w, tint, mat)
def flat(m, name, s, t, z, w, h, turn=0, mat='cf_decal'):
    """A picture lying on the floor, its top towards the river (turn 0), w along s."""
    if FAR: return
    u0, v0, u1, v1, _ = SIGNS[name]; c, k = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    m.add([(s + x * c - y * k, t + x * k + y * c, z) for x, y in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], [[0, 1, 2, 3]], mat, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
def plaque(m, name, face, at, a, z0, z1, w=None, d=.02, mat='cf_signs', edge=(.25, .25, .25)):
    """Sign with a body: d thick, in front of the wall at at."""
    w = w or (z1 - z0) * SIGNS.get(name, [0, 0, 0, 0, 1])[4]; u = 1 if face[0] == '+' else -1; o = (at, at + u * d); (bx(m, *o, a - w / 2, a + w / 2, z0, z1, 'cf_steel', edge) if face[1] == 's' else bx(m, a - w / 2, a + w / 2, *o, z0, z1, 'cf_steel', edge)); put(m, name, face, at + u * (d + .002), a, z0, z1, w, mat)
