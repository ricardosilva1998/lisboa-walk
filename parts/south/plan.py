# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Measured numbers of the south row, nothing else. x, z in world metres (+x = east = left in the picture), o = metres out from the plaster of S2 and S3.
Source: docs/square/south.md; the arch from photos 1000 and 1020 straightened onto the wall, depths from 1193 (seen from the side) with 1000 and 1020. See NOTES.md."""
import math
FALL = lambda t: .0119 * (t + 1.1)                                    # how far Rua Augusta's pavement lies below ours, t metres behind the front corner
TURN, Y0 = math.degrees(math.atan(.0172)), -101.71        # the row is turned by one degree; y of the plaster at x = 0
G, BASE = .12, -.9                                         # our flat pavement; walls, piers and sills go on down to BASE, the merge bends the ground under them
OFF = .08                                                  # the cameras were solved with the window panes at o = 0
def seen(o, pts, plane):
    """Points read off photo 1000 straightened onto `plane`, moved to their true depth o along the line of sight."""
    k = (26.44 - o - OFF) / (26.44 - plane); return [(1.61 + (x - 1.61) * k, 2.32 + (z - 2.32) * k) for x, z in pts]

# ---------------------------------------------------------------- the row. bays: window axes; strips: stone corner strips; d: depth; peak: x, o, z of the roof's highest point (laser scan); hip: sides where the roof turns the corner (E, W); lean: how much more the hips lie back than the front slope
PANE = 1.30                                                # width of an opening, green frame included (1000: 1.29 to 1.31)
SURR = dict(jamb=.235, ear=.05); HOOD = (7.93, 8.31)       # stone frame beside the opening, its ears; small cornice over the balcony door: foot, top
FLOORS = dict(row=((5.29, 7.42, 0), (9.10, 11.18, 0), (12.90, 14.75, .20)), S1=((9.10, 11.18, 0), (12.90, 14.75, .20)), W=((4.80, 7.83, 0), (9.50, 11.55, 0), (13.15, 15.05, .20)), L=((3.12, 6.10, 0), (7.83, 9.95, 0), (11.68, 13.55, .20)))
BAR = {5.29: 6.65, 9.10: 10.49, 12.90: 14.10, 4.80: 7.13, 9.50: 10.84, 13.15: 14.23, 3.12: 5.34, 7.83: 9.07, 11.68: 12.80}               # middle of the bar between fanlight and casements, by the foot of the window
STRING = dict(row=(7.92, 8.13), S1=(8.02, 8.30), L=(6.63, 6.83))
# main cornice (out, z): thin band, bed, crown; mansard slope, white upper cornice, edge of the upper tiles; heights below are for eave 15.6 and break 18.2
CORNICE = [(0, 15.03), (.07, 15.03), (.07, 15.10), (.03, 15.12), (.03, 15.24), (.14, 15.30), (.18, 15.38), (.34, 15.40), (.36, 15.50), (.42, 15.56), (.42, 15.60), (0, 15.62)]
SLOPE = [(.42, 15.58), (.52, 15.60), (.52, 15.68), (.24, 15.88), (-.12, 16.25), (-.48, 16.78), (-.80, 17.35), (-1.0, 17.78)]
UPPER = [(-1.1, 17.70), (-1.1, 17.82), (-1.06, 17.86), (-1.02, 18.02), (-.98, 18.08), (-.98, 18.12), (-.86, 18.13), (-.86, 18.21), (-1.0, 18.24)]
# dormers: axis, kind, body width, foot, top, front o, window z. up: under the upper eave; cap: own hipped tile cap; curved: lead with a round top; gable: zinc with a pointed gable
HOUSES = dict(
    S1=dict(x=(29.66, 16.7), d=22.5, bays=(27.05, 23.26, 19.51), floors='S1', strips=((29.66, 28.9), (17.62, 16.70)), hip='EW', peak=(23.0, -7, 20.65), dy=-.38, lean=(.8, 0), free='E',
        dormers=((25.95, 'up', 1.35, 15.75, 17.95, .10, 16.26, 17.46), (23.11, 'cap', 1.75, 15.75, 18.36, .20, 16.75, 17.90), (19.98, 'up', 1.35, 15.75, 17.95, .10, 16.40, 17.55))),
    S2=dict(x=(16.7, 6.2), roof=(16.7, 3.55), end=4.75, brk=.36, lean=(-.85, 0), d=14, bays=(15.10, 11.47, 7.83), floors='row', hip='E', top='EW', peak=(10, -6.5, 20.05),
        dormers=((13.64, 'up', 1.35, 15.75, 17.62, .10, 15.85, 17.0), (11.19, 'cap', 2.05, 15.75, 18.22, .25, 15.95, 17.22, .13), (8.90, 'up', 1.35, 15.75, 17.62, .10, 15.85, 17.0))),
    S3=dict(x=(-4.98, -15.65), d=14, bays=(-6.58, -10.31, -14.03), floors='row'),
    S4=dict(x=(-15.65, -28.65), d=22, bays=(-18.53, -22.20, -25.83), floors='row', strips=((-15.65, -16.6), (-27.55, -28.65)), hip='EW', peak=(-23.0, -7, 20.15), brk=-.17, lean=(0, 1.0), free='W',
        dormers=((-18.90, 'curved', 1.25, 15.75, 17.2, .12, 15.95, 17.15), (-22.05, 'cap', 1.85, 15.75, 18.22, .20, 16.2, 17.5), (-24.80, 'curved', 1.25, 15.75, 17.2, .12, 15.95, 17.15))),
    W=dict(x=(-41.9, -51.1), d=22, bays=(-44.72, -48.08), floors='W', strips=((-41.9, -43.1), (-49.9, -51.1)), hip='EW', peak=(-47.9, -5.5, 21.3), dz=.25, brk=.62, o=-.18, free='E', mat='cream', plain=True,
        dormers=((-44.72, 'deep', 1.85, 16.0, 19.12, -.25, 17.0, 18.25), (-48.08, 'deep', 1.85, 16.0, 19.12, -.25, 17.0, 18.25))),
    L=dict(x=(69.5, 54.9), d=22, bays=(66.2, 63.15, 60.2, 57.2), floors='L', strips=((69.5, 67.2), (55.5, 54.9)), low=((.30, 14.64, 69.8), (-2, 15.1, 67), (-7.5, 19.1, 62)), o=-.35, free='E', mat='violet', wall=14.6, cap=13.08, strip=13.68, rail=(15.08, .08),
        cornice=[(0, 13.68), (.05, 13.68), (.05, 13.80), (.03, 13.82), (.03, 13.92), (.14, 13.98), (.18, 14.07), (.32, 14.09), (.34, 14.20), (.42, 14.28), (.42, 14.58), (0, 14.66)],
        dormers=((62.8, 'lilac', 1.48, 14.5, 17.0, -1.4, 15.36, 16.48), (59.7, 'lilac', 1.48, 14.5, 17.0, -.45, 15.36, 16.48))))      # L: one behind the other, from the size and height of their windows in 1139
# the four middle houses in detail. rows: panes per casement; fan: panes of the fanlight; hang: what shows in every window, floor by floor from below, bay by bay from east to west (codes: openings.dress; o p: a casement ajar)
# door: French window of the first floor (bay, foot); rail: balcony (axis, half width, floor, top of the rail, how far out); pipes: rain pipes (x, top, foot)
DETAIL = dict(
    S3=dict(rows=1, fan=2, hang=(('c', 'r', 'Od'), ('o', '', 'r'), ('m', 'b', 'p')), door=(1, 4.35), rail=(-10.16, 1.36, 4.35, 5.31, .62)),
    S2=dict(rows=2, fan=2, hang=(('r', 'c', 'm'), ('l', '', 'P'), ('oc', 'f', 'm')), door=(1, 4.35), rail=(11.40, 1.36, 4.35, 5.31, .62), pipes=((16.52, 15.0, 4.15),)),
    S1=dict(rows=2, fan=1, hang=(('m', 'd', 'o'), ('f', 'h', 'c')), low=8.00, attic=('c', 'h', 'f'), lamp=17.0),
    S4=dict(rows=2, fan=2, hang=(('q', 'k', 'q'), ('r', 'O', 'm'), ('m', 'b', 'p')), one=0, door=(1, 4.51), rail=(-22.26, 1.36, 4.51, 5.47, .62), pipes=((-17.20, 15.0, 4.55),), lamp=-16.35),
    W=dict(rows=2, fan=2, hang=(('oc', 'f'), ('f', 'l'), ('P', 'b')), door=('all', 4.80), hood=.95, dh=.49, rails=((-46.5, 3.60, 4.80, 5.72, .60, .22, 'bars', .13),)),
    L=dict(rows=2, fan=2, hang=(('', 'l', 'm', 'r'), ('b', 'c', 'm', 'f'), ('c', 'l', 'f', 'p')), door=('all', 3.12), hood=0, rails=tuple((x - .25, 1.42, 3.12, 3.98, .52, .12, 'slim', .17) for x in (66.2, 63.15, 60.2, 57.2)), pipes=((67.0, 13.4, 3.2),)))
# side fronts: window axes in metres behind the front corner, the strip between the two groups, where the wall ends; dormers: kind and axes. S1 from 1149 (first group +-0.4, second +-1), S4 from the lift's photo of January 2017: 3 + 3 bays, balconies, three hipped dormers. W from 184 and 179: four dormers, the last bay is bare tile
FLANK = dict(S1=dict(bays=(2.6, 5.8, 9.0, 12.8, 16.0, 18.8), strip=(10.5, 11.2), last=(21.45, 22.45), dormers=('up', (2.6, 5.8, 9.0, 12.8, 16.0, 18.8), 1.35, 15.75, 17.80, -.50, 16.25, 17.4), hang=(('m', 'l', '', 'c', 'm', 'b'), ('f', '', 'r', 'm', 'c', ''))),
             S4=dict(bays=(3.0, 6.3, 9.6, 13.2, 16.5, 19.8), strip=(11.05, 11.75), dormers=('cap', (6.3, 13.2, 19.8), 1.70, 15.75, 18.1, .12, 16.1, 17.35), hang=(('b', 'c', 'h', '', 'b', 'f'), ('l', '', 'h', 'm', '', 'c'), ('', 'b', 'm', 'f', '', 'm'))),
             W=dict(bays=(2.45, 5.8, 9.0, 13.1, 16.4, 19.6), strip=(10.6, 11.5), dormers=('deep', (5.8, 9.0, 13.1, 16.4), 1.85, 16.0, 19.12, -.25, 17.0, 18.25), hang=(('m', 'c', 'r', '', 'l', 'm'), ('b', '', 'm', 'c', '', 'h'), ('', 'f', '', 'm', 'c', ''))),
             L=dict(bays=(4.0, 7.0, 10.0, 13.0, 16.0, 19.0), strip=(21.0, 22.0)))
def shop_width(key, i): return 2.2 if key == 'W' else 1.35 if i == 2 else 2.45      # ground-floor openings on Rua Aurea; the third one is the door of the house
# houses standing right behind the row (laser scan): y from, y to, outline of the top as (x, z), east to west; the narrow one is the chimney wall of 179 and 184
BEHIND = dict(W=((-124, -139, ((-42.8, 22), (-46.3, 22), (-54, 26), (-56, 24.7))), (-123.3, -124.6, ((-48.3, 26.4), (-50.4, 26.4)))), L=((-125.5, -137, ((68.5, 18.5), (60.5, 22.9), (57.3, 21))),))
# S3: set-back fourth floor, wider than the house below; parapet; roof with its ridge running away from the square
S3 = dict(hang=('c', '', 'r'), bar=17.42, pipes=((-8.43, -5.12), (-12.12, -15.45)), arms=(-8.52, -12.22), ac=-11.50, x=(-4.35, -15.95), o=-.05, slab=(15.08, 15.48, .95, -4.6, -16.0), bays=(-6.58, -10.28, -14.02), win=(1.2, 15.75, 18.25), capital=18.77, cornice=(19.0, 19.42, .36), parapet=19.88, eave=(-4.6, -15.7, -.45, 19.7), peak=(-10.6, -7, 24.2),
          dormers=((-6.95, 'gable', 1.03, 19.6, 21.32, -.3, 19.88, 20.94), (-10.15, 'gable', 1.03, 19.6, 21.32, -.3, 19.88, 20.94), (-13.45, 'gable', 1.03, 19.6, 21.32, -.3, 19.88, 20.94)))
# Hotel Internacional, solved from 1151, 1139 and 1140 together (corner, axes +-0.1; 1138 only for shapes: it is squeezed upright by 1.27). Frame: s = 0 at the corner; north front s = minus metres east, west front s = metres south
# bays: axis, half width between the pilasters, half width of the big window; pilasters (from, to); trays: top, top of the rail, how far out; pair: the two windows of a bay stand this far from its axis
HOTEL = dict(x=(43.2, 54.9), o=-.08, d=22.07, granite=(3.87, 4.41), foot=4.93, disc=7.90, wall=15.62, pair=1.35,
             north=dict(bays=((-3.42, 2.52, 1.80),), pilasters=((-.86, 0), (-6.75, -5.92), (-11.7, -10.95)), dormers=(-2.08, -4.78, -8.5), flat=((-.98, -.80), (-6.45, -6.2), (-7.3, -7.1), (-11.55, -11.2)), pipes=(-6.78,)),
             west=dict(bays=((3.72, 2.86, 2.17), (18.05, 2.97, 2.25)), pilasters=((0, .82), (6.55, 7.36), (14.15, 15.05), (21.05, 22.07)), centre=(10.78, 3.36, 2.78), dormers=(2.42, 5.10, 16.7, 19.45), small=(9.75, 11.9), flat=((.80, .98), (7.15, 7.4), (8.05, 8.25), (13.4, 13.6), (14.3, 14.55), (21.5, 21.8)), pipes=(7.72, 13.95)),
             big=(4.47, 6.25, 7.25), edge=(6.62, 7.62), tray2=(7.97, 9.03, .85), tray3=(12.22, 13.25, .60), win2=(1.15, 10.98, .42), win3=(1.12, 15.04), centre3=(8.80, 10.78, 12.80),
             cornice=[(0, 15.60), (.10, 15.62), (.14, 15.70), (.50, 15.74), (.52, 15.90), (.56, 15.98), (.68, 16.02), (.68, 16.14), (-.76, 16.24)], breaks=(-7.35, 8.26, 13.35, -10.5), parapet=16.97, slate=[(-.72, 16.2), (-.72, 16.9), (-.90, 19.12)],
             crown=[(-.90, 19.02), (-.84, 19.04), (-.84, 19.20), (-.86, 19.22), (-.86, 19.36), (-.78, 19.46), (-.78, 19.56), (-.70, 19.66), (-.69, 19.80), (-1.0, 19.85)], rail=(-.74, 19.82, 20.72), roof=(4.6, 21.2),
             tower=dict(c=-8.92, a=1.58, out=.73, flat=.74), gable=(10.75, 3.0, 17.15, 18.15))

# ---------------------------------------------------------------- A, the arch bay
AX = .645                                                  # axis of arch, window and field; u = metres from it, the same both sides
STRIP, PIL, ASH, FIELD = .13, .38, .15, .04                # o of outer strips, pilasters, smooth ashlar, ochre field
STRIPS, PILS = ((6.2, 5.77), (-4.47, -4.98)), ((5.77, 4.67), (-3.44, -4.47))
YELLOW = (3.74, -2.48, 5.95, 13.52)
# entablature: (out, z) from the face below; crown runs straight across from pilaster to pilaster
ARCHITRAVE = [(0, 14.44), (.03, 14.47), (.10, 14.50), (.12, 14.55), (.12, 14.60), (0, 14.63)]
BED = [(0, 14.96), (.02, 15.0), (.05, 15.03), (.10, 15.10), (.12, 15.16), (0, 15.17)]
CORONA = [(-.35, 15.16), (.20, 15.16), (.20, 15.18), (.24, 15.18), (.24, 15.28), (.27, 15.30), (.29, 15.34), (.36, 15.38), (.41, 15.42), (.42, 15.46), (-.35, 15.50)]
LEDGE = (.13, 15.45, 15.90)                                # plain stone band under the ochre of the pediment: o, z
# pediment: crest line, and its section (down from the crest, o)
ENDS = [(-6.1, 15.5), (-4.55, 15.5), (-4.55, 16.3)], [(3.34, 15.5), (4.8, 15.5), (3.34, 16.3)]        # (s, z) of the wedge under each end of the raking cornice
CREST = seen(.80, [(6.288, 15.76), (.65, 18.52), (-4.99, 15.76)], .6)
RAKE = [(-.97, .06), (-.97, .13), (-.70, .13), (-.68, .16), (-.62, .17), (-.55, .25), (-.50, .27), (-.42, .29), (-.42, .60), (-.41, .62), (-.17, .62), (-.15, .66), (-.10, .67), (-.05, .76), (-.03, .80), (0, .80), (0, -1.0), (-.6, -1.0)]
# urns: (radius, z)
URN = dict(x=.655, o=-.50, plinth=(.477, 17.9, 18.72), foot=[(.477, 18.72), (.40, 18.75), (.33, 18.83), (.29, 18.95), (.28, 19.04)], body=[(.25, 19.04), (.21, 19.08), (.20, 19.16), (.215, 19.24), (.27, 19.28), (.36, 19.37), (.45, 19.50), (.52, 19.64), (.548, 19.79), (.535, 19.91), (.47, 20.02), (.35, 20.10), (.22, 20.14), (.20, 20.18), (.20, 20.28), (.22, 20.34), (.235, 20.38), (.21, 20.42), (.15, 20.44)], flame=(20.42, .46, .20), ears=(.545, 19.78))
# side urns: x, size, how square the plan is (2 = round). Steps read off 1020 straightened: square with cut corners, sharp edges
VASE = dict(x=((5.25, 1.04, 7), (-3.96, 1, 7)), o=-.10, plinth=(.42, 15.5, 16.86), body=[(.31, 16.86), (.31, 16.90), (.255, 17.00), (.255, 17.04), (.15, 17.045), (.15, 17.07), (.175, 17.16), (.185, 17.27), (.20, 17.275), (.20, 17.30), (.165, 17.305), (.16, 17.49), (.20, 17.51), (.205, 17.55), (.17, 17.56), (.235, 17.68), (.29, 17.84), (.315, 17.97), (.345, 17.975), (.345, 18.02), (.28, 18.09), (.27, 18.12), (.14, 18.125), (.12, 18.17), (.12, 18.21), (.15, 18.22), (.15, 18.25), (.10, 18.26)], flame=(18.24, .37, .13))
# hood over the window, read off 1000 on the plane o .4: crest of the ogee, crest of the side pieces (east half), sections (down from the crest, o)
OGEE = [(2.46, 12.10), (2.30, 12.42), (2.10, 12.62), (1.85, 12.75), (1.6125, 12.828), (1.425, 12.89), (1.2375, 12.994), (1.05, 13.125), (.894, 13.2875), (.784, 13.42), (.706, 13.53), (.653, 13.578)]
WING = [(2.89, 12.06), (2.8625, 12.125), (2.80, 12.26), (2.70, 12.39), (2.58, 12.506), (2.3625, 12.6875), (2.1125, 12.84), (1.925, 12.93), (1.744, 12.984)]
OGEE_SEC = [(-.52, .03), (-.52, .09), (-.49, .11), (-.36, .12), (-.34, .14), (-.34, .42), (-.33, .43), (-.18, .43), (-.165, .46), (-.11, .47), (-.06, .53), (-.025, .55), (0, .55), (0, .0)]
WING_SEC = [(-.36, .05), (-.36, .74), (-.35, .76), (-.18, .76), (-.165, .79), (-.11, .80), (-.06, .87), (-.025, .90), (0, .90), (0, .0)]
# window surround, u from the axis
WIN = dict(w=1.11, z0=5.95, z1=10.80, fan=(9.44, 9.56), bars=(8.50, 7.38))
EAR = [(3.17, 5.95), (3.14, 6.75), (3.09, 7.05), (3.04, 7.22), (2.93, 7.47), (2.83, 7.70), (2.75, 7.95), (2.72, 8.2), (2.71, 8.6)]      # flaring foot, x east side, plane o .1
EAR_U, EAR_O, PIER, PIER_O, JAMB_O = 2.06, .15, (1.45, 1.82), .28, .20
DIE = dict(u=(1.47, 1.81), o=.56, z=(11.13, 11.47))                                                                                # block between console and cornice
CROWN = [(0, 11.45), (.03, 11.47), (.08, 11.50), (.12, 11.56), (.22, 11.565), (.23, 11.70), (.26, 11.72), (.31, 11.77), (.33, 11.80), (0, 11.83)]
CROWN_PATH = [(2.10, .02), (2.10, .20), (1.81, .20), (1.81, .56), (1.47, .56), (1.47, .12)]
# consoles: u range, die (z, o), body: front line (o, z) from top to foot, half widths top and foot
SCROLL = dict(u=((2.245, 2.575), (2.735, 3.065)), die=(5.26, 5.55, 1.18), body=[(1.08, 5.26), (1.09, 5.16), (1.05, 5.05), (.92, 4.96), (.74, 4.90), (.60, 4.84), (.52, 4.76), (.49, 4.66)], hw=(.145, .10), cap=(4.60, 4.67, .56, .125), drop=4.36)
WSCROLL = dict(u=((1.47, 1.81),), die=(10.82, 11.13, .58), body=[(.52, 10.82), (.53, 10.74), (.50, 10.66), (.43, 10.56), (.37, 10.45), (.34, 10.34), (.33, 10.27)], hw=(.155, .115), cap=(10.22, 10.29, .38, .13), drop=10.05)
KEY = dict(u=((-.207, .207),), die=(5.24, 5.55, .76), body=[(.62, 5.24), (.64, 5.16), (.60, 5.05), (.50, 4.96), (.44, 4.88), (.46, 4.80), (.44, 4.73), (.36, 4.68)], hw=(.165, .14))
SLAB_BED = [(0, 5.50), (.03, 5.52), (.06, 5.57), (.10, 5.60), (.14, 5.605), (.14, 5.655), (0, 5.66)]
SLAB_BED_PATH = [(4.02, .15), (3.085, .15), (3.085, 1.18), (2.225, 1.18), (2.225, .15), (.227, .15), (.227, .76)]
# balcony
SLAB = [(-.6, 5.66), (0, 5.66), (0, 5.73), (.03, 5.75), (.03, 5.80), (.07, 5.82), (.12, 5.87), (.15, 5.88), (.15, 5.95), (-.6, 5.95)]
BALCONY = dict(u=3.28, o=1.38, plinth=6.155, rail=(6.79, 6.92), posts=((-.19, .19), (2.155, 3.005), (-3.005, -2.155)), pitch=.231, side=5)
BALUSTER = [(.088, 0), (.088, .085), (.062, .10), (.050, .17), (.062, .23), (.085, .275), (.088, .305), (.073, .34), (.052, .40), (.038, .45), (.043, .50), (.070, .55), (.088, .565), (.088, .635)]
POLES = ((3.28, 3.24), (-2.02, -1.97)); POLE = ((1.50, 6.15), (2.55, 9.96))
# arch: half width, spring, crown, exponent of the basket curve; ring section (out from the opening, o)
ARCH = dict(half=1.65, spring=3.66, crown=4.78, n=2.35, ring=.30, reveal=1.2)
RING = [(0, .02), (0, .08), (.03, .14), (.08, .165), (.125, .15), (.14, .15), (.155, .185), (.28, .19), (.30, .17), (.30, .06)]
JOINTS = (.22, .69, 1.17, 1.565, 1.835)                    # voussoir joints, u on the outer edge of the ring
# rusticated stones, west half, (u, z): between two joints on the ring, then the corners on the way back
INNER, OUTER = 2.225, 3.185
STONES = [((1.93, 3.71), 1.835, [(2.225, 4.15), (2.225, 3.71)]), (1.835, 1.565, [(2.225, 4.63), (2.225, 4.15)]), (1.565, 1.17, [(1.246, 5.10), (2.225, 5.10), (2.225, 4.63)]), (1.17, .69, [(.78, 5.50), (1.475, 5.50), (1.475, 5.10), (1.246, 5.10)]), (.69, .22, [(.24, 5.50), (.78, 5.50)])]
COURSES = [(.50, .95, 0), (.95, 1.42, 1), (1.42, 1.90, 0), (1.90, 2.37, 1), (2.37, 2.86, 0), (2.86, 3.33, 1), (3.71, 4.16, 1), (4.16, 4.65, 0), (4.65, 5.10, 1), (5.10, 5.50, 0)]   # foot, top, split in two
IMPOST = [(0, 3.30), (.025, 3.31), (.03, 3.36), (.08, 3.40), (.10, 3.44), (.10, 3.60), (.075, 3.65), (0, 3.67)]
# passage and Rua dos Sapateiros. The rear arch is seen through the front one in 1000 and 1020; walls and vault between them are invented
GABLE = ((-2, 17.9), (-5.4, 17.9), (-5.4, 17.3), (-7.3, 17.3)); GABLE_X, FLAT = (3.5, .3, -3.0, 16.6), ((-1, -9.3, 16.5), (-9.3, -10.75, 15.9))      # roof of the arch house (laser scan): ridge running away from the square in steps, its eaves and axis in x, flat rest
FARWIN = (-.84, .54, 6.6, 10.55)                           # window at the back of the room, s and z: its sky shows through the open leaf in 1000
PASSAGE = dict(x=(2.90, -2.20), spring=3.7, crown=5.45, back=10.75, rear=(2.74, -2.05, 3.7, 5.16))
STREET = dict(x0=.3, slope=.0222, half=3.1, justa=(61.1, 70.4), end=330, h=(16.0, 13.0), close=12.6)      # x0 at the rear wall, drift west per metre
