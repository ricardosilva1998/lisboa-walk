# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The east row as one table. Needs no Blender. Source: docs/square/east.md and layout.json; what was read again on the photos in step 1 says so.
Frame of a front: o out of the wall, d along it to the right seen from outside, z up. d starts at the front's left corner."""
import json, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
_L = {u['id']: u for u in json.loads((ROOT / 'layout.json').read_text())['east_facade']['units']}
G, DEEP = .12, -.9                                           # pavement; how far walls and sills reach below it (CONTRACT.md)
# window rows: opening foot and top, surround foot (its two small feet) and top (the ears; row 3 runs up to the frieze), rise of the arch. Surrounds read on 189 and 18
ROWS = {1: (5.30, 7.42, 4.98, 7.64, 0), 2: (9.08, 11.16, 8.76, 11.36, 0), 3: (12.94, 14.76, 12.72, 15.06, .19)}
WIDE, SURROUND, DOOR = 1.25, 1.80, 4.30                      # opening, surround over its ears, foot of a French window
STONE_OUT, REVEAL, SHOP_REVEAL, DOOR_REVEAL = .028, .04, .15, .19      # surround before the wall (2 to 3 cm, photo 18); stone face to joinery: 18 shows upper windows almost flush, not the kit's .17
BAND, STRING, HOOD, SLAB = (4.12, 4.35), (7.93, 8.12), (7.95, 8.20), (4.04, 4.29)      # string course read on 18, 189 and 208; the study says 7.78 to 8.0
BALCONY = (2.55, .45, 1.0)                                   # wide, out, rail height above the slab
PLINTH, SIDE_TOP, ARCH_TOP, ARCH_RISE, FRAME = .88, 3.37, 3.77, .22, .26      # ground floor; the arches are flatter than step 1 had them: springing 3.6, crown 3.8 at N23 and N26 (18)
TRANSOM = (2.72, 2.84)                                       # under the fanlight of the ground-floor openings (18)
STRIP, STRIP_LOW, CAP = 1.06, 1.13, (1.21, 14.45, 15.1)      # strip width above and below the band; capital width and heights
STRIP_OUT, STRIP_LOW_OUT = .07, .10                          # how far strips stand out, above and below the band (measured on 18, strip 24/25)
COURSES = (.88, 1.50, 1.96, 2.57, 3.10, 3.62)                # ashlar joints of a strip on the ground floor (18)
LAMP_OUT, LAMP_Z = 2.40, 6.75                                # wall lantern: its lamp before the wall, foot of the glass (18)
CORNICE = {'N': 15.70, 'S': 15.85}; OUT, FRIEZE = .42, 15.05      # top edge; how far out: 189, 208 and 1091 meet there, the kit's value
# roof profile (depth behind the wall, z). Read on the corner hip of N27 in 208 and the dormer sides in 1091: the steep part is 1.95 deep, not 1.2
STEEP = [(-.10, None), (.12, 15.95), (.50, 16.12), (1.0, 16.60), (1.45, 17.20), (1.80, 17.80), (1.95, 18.10)]
EAVE, LID, REAR = (1.45, 18.15), 18.05, 11.5                 # lid: flat floor of the attic, which the roof behind the ridge falls to at depth REAR (seen by nobody)
RIDGE = dict(N01=(6.0, 20.0), N04=(6.5, 20.2), N07=(6.5, 20.2), N10=(6.9, 20.3), N13=(6.9, 20.3), N16=(7.0, 20.5), N19=(7.0, 20.5), N22=(6.75, 20.35), N25=(5.75, 20.2),
             S01=(7.5, 20.45), S04=(7.25, 20.55), **{k: (6.7, 20.55) for k in ('S07', 'S10', 'S13', 'S16', 'S19', 'S22')}, S25=(7.0, 20.45),
             N_north=(6.0, 20.0), N_side=(5.75, 20.2), S_side=(7.5, 20.45), S_south=(7.0, 20.45))      # behind the wall, z: laser scan, table in BRIEF.md
NOTCH, NOOK, BEHIND = 5.0, .55, (7.9, 20.45)                 # S block: two neighbours end in hips this far from their strip; between them the steep part stands back by NOOK, and from its top one more slope climbs level behind both hips to a ridge at this depth and height (208)
CORNICE_SHAPE = [(0, -.60), (.05, -.60), (.05, -.545), (.10, -.545), (.12, -.48), (.19, -.41), (.27, -.375), (.27, -.32), (.33, -.32), (.33, -.262), (OUT, -.262), (OUT, 0), (0, .02)]      # out, below the top: steps and a cove under a tall white fascia (208, 1274)
FIRE = [(-.30, 15.66), (-.34, 15.76), (-.29, 15.87), (-.13, 15.97), (.0, 16.12), (.12, 16.34), (.45, 16.75), (1.0, 17.5), (1.30, 18.25), (1.42, 18.55)]      # top edge of a fire wall: a foot that curls out over the cornice, then straight to the ridge (208, 18)
VOLUTE = [(-.30, 15.66), (-.36, 15.78), (-.30, 15.92), (-.10, 16.0), (-.02, 16.12), (-.10, 16.22), (-.26, 16.32), (-.33, 16.50), (-.28, 16.70), (-.12, 16.82), (.08, 16.80), (.24, 16.72), (.45, 16.80), (1.0, 17.5), (1.30, 18.25), (1.42, 18.55)]      # the wall right of N9 ends in a scroll (146)
FIRE_UP, FIRE_WIDE = .50, .48
BIG = dict(w=1.80, foot=2.40, back=0, win=(1.15, 16.40, 17.70), z0=15.66, eave=18.20, top=18.78, over=.30)      # dormers read on 208
SMALL = dict(w=1.36, back=.95, win=(.82, 16.62, 17.66), z0=16.48, eave=17.93, top=None, over=.08)      # .85 (S, 208) to 1.05 (N, 189 and 1091) back, the study says .55
FOOT = {'N': [(49.1, 88.7), (48.4, 3.2), (71.1, 1.8), (71.4, 16.2), (61.2, 16.2), (61.7, 88.5)], 'S': [(48.4, -4.8), (47.8, -90.2), (69.2, -90.5), (71.0, -5.4)]}      # outlines from the map, walls on the left

class Front:
    """One wall of a block, from outline corner i to the next."""
    def __init__(s, block, i):
        P = FOOT[block]; s.block, s.i = block, i; s.a, s.b = np.array(P[i]), np.array(P[(i + 1) % len(P)])
        s.len = float(np.linalg.norm(s.b - s.a)); s.u = (s.b - s.a) / s.len; s.n = np.array([s.u[1], -s.u[0]])
    def world(s, o, d, z): return np.array([*(s.a + s.u * d + s.n * o), z])
    def d(s, x=None, y=None): return float((x - s.a[0]) / s.u[0] if y is None else (y - s.a[1]) / s.u[1])
FRONTS = {'N': Front('N', 0), 'N_side': Front('N', 1), 'N_north': Front('N', 5), 'S': Front('S', 0), 'S_side': Front('S', 3), 'S_south': Front('S', 1)}
# Finished pavement right at the wall of the three side-street fronts, [x, y, z] in model heights, written by parts/figueira after every build of their ground (main session, 23 December). The fronts on Rossio and on the Largo stay on the flat pavement G
_STEPS = pathlib.Path(ROOT / 'parts/figueira/data/doorsteps.json'); _STEPS = json.loads(_STEPS.read_text()) if _STEPS.exists() else {}; _STREET = {'N_side': 'amparo_north', 'S_side': 'amparo_south', 'S_south': 'betesga_north'}
def ground(front, d):
    """Height of the pavement at the foot of a front, d along it."""
    P = sorted(_STEPS.get(_STREET.get(front), ())); return float(np.interp(FRONTS[front].world(0, d, 0)[0], [p[0] for p in P], [p[2] for p in P])) if P else G
BACKS = [Front('N', 2), Front('N', 3), Front('N', 4), Front('S', 2)]      # plain, seen by nobody

def _side(x): return [FRONTS['N_side'].d(x=v) for v in x]
_y = lambda k: [FRONTS[k].d(y=v) for v in reversed(_L[k]['bays'])]
_AMPARO = (51.2, 54.4, 57.6, 61.9, 64.8, 67.7)               # last bay estimated
BAYS = {'N': _y('N'), 'S': _y('S'), 'N_side': [FRONTS['N_side'].d(x=v) for v in _AMPARO], 'S_side': [FRONTS['S_side'].d(x=v) for v in reversed(_AMPARO)],
        'S_south': [FRONTS['S_south'].d(x=v) for v in _AMPARO], 'N_north': [FRONTS['N_north'].d(x=v) for v in (58.55, 55.25, 51.9)]}

# unit: dormers over its three bays (s small, b big, - none); fire: fire wall at its right end; wall: one at its left end; hip: the sides (l, r) towards which its
# upper roof is hipped (seen in 208 at 3/4 and 9/10, in 183 at 18/19 and 24/25); balcony: o balcony door with stone hood, d without
STRIP_AT = {'N01': 12.0, 'N22': 73.45, 'S22': 73.45}        # not in the middle between the bays (1091; 18, 189; 183)
UNITS = {}
def _add(front, names, dormers, fire='', hips={}, shops={}, balcony='-o-'):
    bays = BAYS[front]; F = FRONTS[front]; n = len(names)
    for k, name in enumerate(names):
        b = bays[3 * k:3 * k + 3]; lo = 0 if k == 0 else STRIP_AT.get(names[k - 1]) or (bays[3 * k - 1] + b[0]) / 2; hi = F.len if k == n - 1 else STRIP_AT.get(name) or (b[2] + bays[3 * k + 3]) / 2
        gap = lambda x, y: y - x > 3.5                       # the wider bay distances are where the strips stand
        at = lambda q: RIDGE.get(q) or RIDGE[front]; fired = str(3 * k + 3) in fire.split()
        UNITS[name] = dict(ridge=(at(name), at(name) if fired or k == n - 1 or name in hips else at(names[k + 1])), front=front, bays=b, span=(lo, hi), first=k == 0, last=k == n - 1, strip=k == n - 1 or gap(b[2], bays[3 * k + 3]), wall=str(3 * k) in fire.split(),
                           dormers=dormers.get(k, 'sbs'), fire=fired and (at(name), at(names[k + 1])), hip=hips.get(name, ''), shape=shops.get(name, 'plain'), balcony=balcony)
_n = lambda b: [f'{b}{i:02d}' for i in range(1, 28, 3)]
_add('N', _n('N'), {0: '-bs'}, '9 12 15 18 21 24', shops=dict(N13='arches', N25='corner'))
_add('S', _n('S'), {0: '-b-'}, '6 9 12 15 18 21', hips=dict(S01='r', S04='l', S07='r', S10='l', S16='r', S19='l', S22='r', S25='l'))
_add('N_side', ['NA1', 'NA2'], {1: 'bss'}); _add('S_side', ['SA1', 'SA2'], {0: 'ssb'}); _add('S_south', ['SB1', 'SB2'], {1: 'bss'})
_add('N_north', ['NN1'], {}, shops=dict(NN1='azevedo'), balcony='-od')

# looks: plaster (linear colour) and stone (tint), how worn (0 to 1), shop, three windows on each floor from the first up:
# . closed   o one casement open   s roller shutter nearly or right down   b roller blind a third down   p white paper behind the panes. Photos: N22-27 1274 (April 2022), N19-21 and N10-18 146 (2020), 189 (2015) and 1058 (2022), S 208 (2023); the rest is invented
# Colours: 18 gives stone / plaster .87, .96, 1.07 (red, green, blue) in open shade; 146 gives surround / plaster .43 to .80 on N10-21
PALE, GREY, WARM = (1, 1, 1), (.94, .93, .91), (.80, .765, .735)      # the worn stone's own sheet is dark already. The clean sheet is as bright as the white plaster of N1-9 and N22-27 and a little cooler (18: equal brightness); WARM brings it down to the darker, pinker plaster of the S block (208: strip to plaster 1.01, 1.04, 1.05)
def look(name, plaster, stone, worn, shop, windows, **more): UNITS[name].update(plaster=tuple(round(c, 4) for c in plaster), stone=stone, worn=worn, shop=shop, windows=windows.split(), **more)
_w = lambda k: (.665 * k, .617 * k, .515 * k); _s = lambda k: (.510 * k, .468 * k, .412 * k); _white = lambda k: (.665 * k, .635 * k, .565 * k); _old = lambda k: (.345 * k, .335 * k, .302 * k)      # restored warm white, S a touch darker and pinker (208), whiter N1-9; worn: old grey paint, far under the restored one, as 146 and 189 show
look('N01', _white(1.02), PALE, .2, 'green', '... .o. ...'); look('N04', _white(.98), PALE, .2, 'lunettes', '.p. ... ...'); look('N07', _white(1.0), PALE, .2, 'cafe', '... ..p ...')
look('N10', _old(.97), GREY, .9, 'clothes', '.b. ... o..', ac=[(1, .72, 4.45, 'aircon')]); look('N13', _old(1.04), (1, .99, .97), .8, 'burger', '... .b. ...', ac=[(0, 1.15, 4.42, 'aircon_old'), (2, .24, 12.98, 'aircon_box')]); look('N16', _old(.94), GREY, 1, 'shirts', 's.s b.. ..p', ac=[(0, -.2, 4.42, 'aircon'), (2, -.75, 5.05, 'aircon_old'), (2, .62, 4.42, 'aircon_old')])
look('N19', (.40, .372, .275), (1, .99, .96), .85, 'souvenirs', 'ss. bbo .o.', ac=[(0, -.05, 8.12, 'aircon_old'), (0, .98, 4.42, 'aircon'), (1, .1, 8.30, 'aircon'), (2, -.26, 9.13, 'aircon_box'), (2, -.95, 4.80, 'aircon_old')])
look('N22', _w(1.02), PALE, .1, 'DSW', '..p .pp ...', spill=(.40, .372, .275)); look('N25', _w(1.05), PALE, .1, 'NWD', '.pp ... ...')
for _i, (_n1, _shop, _win) in enumerate(zip(_n('S'), ('WDW', 'DWS', 'WWD', 'SDW', 'WDD', 'DSW', 'WWS', 'DWD', 'SWW'), ('... ..o ...', '... ... ...', '.p. ... .o.', '... .o. ...', 'p.. ... ..o', '... ... ...', '..o ... ...', '... p.. ...', '.p. ... ...'))): look(_n1, _s((1.0, 1.035, .965, 1.015, .985)[_i % 5]), WARM, 0, _shop, _win)
look('NA1', _w(1.04), PALE, .1, 'WDW', '... p.. ...'); look('NA2', _w(1.0), PALE, .2, 'DWW', '.p. ... ...'); look('SA1', _s(1.02), WARM, 0, 'WSD', '... ... ...'); look('SA2', _s(.98), WARM, 0, 'DWW', '... ... ...')
look('SB1', _s(1.0), WARM, 0, 'WWD', '... ... ...'); look('SB2', _s(.96), WARM, 0, 'DSW', '... ... ...'); look('NN1', _white(1.0), PALE, .2, 'hats', '... ... ...')      # the north face is the same restored house as N1-3 (1058, 2022): one state for both; 1455, which shows it dirtier, is from 2018
# roof of each front unit: tile sheet, tone, tone of its fire wall and dormers (1058, September 2022; 1091): N1-9 one red-orange roof, N10-15 orange and a little weathered, N16-21 old and brown, N22-27 and S new
NEW, OLD = 'tile', 'oldtile'
ROOF = dict(N01=(NEW, (.75, .71, .71)), N04=(NEW, (.71, .70, .70)), N07=(NEW, (.68, .68, .70)), N10=(NEW, (.64, .61, .59)), N13=(NEW, (.71, .64, .61)), N16=(OLD, (.74, .74, .76)), N19=(OLD, (.90, .84, .80)), N22=(NEW, (1, .97, .95)), N25=(NEW, (.95, .95, .95)),
            **{k: (NEW, t) for k, t in zip(_n('S'), ((.94, .91, .89), (.98, .93, .89), (.92, .91, .91), (1, .96, .93), (.95, .89, .86), (.91, .89, .89), (.98, .95, .93), (.93, .88, .85), (.96, .94, .92)))})
# what stands on the roof behind the ridge: (kind, along the unit from its left end, depth behind the wall, size): boxes and dishes over bays 4 to 12 (1058, 146), the rest after 1091; seen only where they rise above the ridge
ON_ROOF = dict(N04=[('box', 2.2, 8.0, (1.8, 1.2, .55)), ('box', 6.3, 8.2, (2.4, 1.2, .5)), ('aerial', 4.6, 6.6, 1.9)], N07=[('chimney', 3.0, 7.4, .9), ('dish', 5.6, 6.8, .42)], N10=[('cabin', 2.4, 8.8, (3.4, 2.2, 1.25)), ('dish', 6.6, 7.2, .45), ('aerial', 7.4, 7.0, 1.6)], N13=[('box', 1.6, 7.9, (1.7, 1.0, .6)), ('box', 4.4, 7.9, (1.5, 1.0, .7)), ('chimney', 7.2, 7.8, .8)],
               N16=[('chimney', 2.0, 7.7, 1.0), ('aerial', 6.0, 7.1, 2.2)], N19=[('chimney', 6.9, 7.7, .9), ('aerial', 3.0, 7.1, 1.7), ('dish', 5.2, 7.2, .40)], N25=[('aerial', 3.2, 5.9, 1.3)], S10=[('box', 4.0, 8.0, (1.4, 1.0, .5))], S19=[('box', 3.0, 8.0, (1.6, 1.1, .5))])
for _k, _u in UNITS.items(): _u['sill'] = round(max(ground(_u['front'], _d) for _d in np.linspace(*_u['span'], 9)) + .02, 3)      # one door height per unit of three bays: 2 cm above the highest point of its pavement (CONTRACT.md); floors, windows and cornice stay level, and every wall reaches down to DEEP, far below the lowest point (-0.41)
for _k, _u in UNITS.items(): _u.update(foot=VOLUTE if _k == 'N07' else FIRE, roof=ROOF.get(_k, (NEW, (.88, .84, .82))), on_roof=ON_ROOF.get(_k, []))
LANTERNS = {'N16', 'N22', 'N25', 'S07', 'S16', 'NA1'}       # on the strip at the unit's right end (18, 189, 1117; which two of the S block is a guess)
PIPES = {'N01': .72, 'N07': .92, 'N16': .62, 'N22': .66}     # rain pipe this far left of that strip (1091, 189; N22 1274, gone again in 18)
FIRST_NUMBER = {'N': 69, 'S': 96}                            # house numbers run southwards: 88, 91 and 93 on 18, 105 at S10 (Pérola do Rossio)
