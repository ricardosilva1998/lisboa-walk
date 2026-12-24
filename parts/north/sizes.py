# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Every position of the theatre, once. World metres as in layout.json; numbers from docs/square/north.md unless a comment says otherwise. Plain python: build, overlay and preview all read it.
x runs along the front, y into the theatre. Depths of the front are given as o = 99.6 - y: metres out from the plain wall towards the square."""
from collections import namedtuple
G, FOOT, WALL = .12, -.9, 99.6                       # pavement, where our walls end below it (the real pavement falls away towards the edges), the plain front wall
X0, X1, Y0, Y1 = -29.9, 31.42, 99.2, 129.1           # outermost stone faces: the corner pilasters
AXIS, YMID = .76, (Y0 + Y1) / 2
SIDE = .25                                           # the side walls lie this far behind their corner pilasters

# ---- heights
PLINTH, STRING, FLOOR, TERRACE = 1.72, (5.66, 6.10), .97, 6.20
JOINTS = [PLINTH + i * .3325 for i in range(12)]       # bed joints of the banded ground floor, read in 306 at nine places (+-.02); number 7 is where the arches start. They also moved the plinth from 1.80 to 1.72 and the string course from 5.60 to 5.66
ARCHI, FRIEZE, CORN, LIP, CORN_TOP = 11.49, 12.05, 13.09, 13.73, 13.85     # undersides of architrave, frieze and cornice; front lip of the cornice (306); its top at the wall
SILL, ATTIC, ATTIC_TOP, PARAPET = 15.07, 17.27, 17.95, 18.43    # foot of the half-round windows, attic mouldings, parapet
EAVE, RIDGE, RIDGE_X, BACK_EAVE = 18.6, 25.2, (-14.8, 16.9), 127.7      # foot of the tiles, half a metre behind the wall. Hips of 306 and 300 drawn over the photos: 18.6 lies on both, the 18.25 of the scan .4 m too low at the corners
WALLPIC = STRING[0] + .9                             # height of the picture `plinth`: foot and banded ground floor, from z -.9 to the string course
CAP = (10.96, 11.45)                                 # pilaster capital
GARLAND, RELIEF, MASK_Z = (1.74, 10.23, 11.10), (2.45, 15.42, 16.85), 16.125    # width, bottom, top; middle of the masks

# ---- depths of the front (o)
PAV, PIL, COL, PFRIEZE = .15, .40, 5.0, 5.40         # pavilion wall, its pilaster faces, column axes, portico frieze
CROWN = {'pav': .40, 'link': .25}                    # frieze and attic base (e): over the pavilions in line with the pilasters
PROJ = .74                                           # main cornice beyond the frieze, measured on wing and portico in 306; north.md estimated .9

# ---- the front from left to right (x)
PAV_L, PAV_R = (X0, -17.53), (19.18, X1)
PILASTERS = [(-29.90, -28.88), (-26.15, -25.12), (-22.33, -21.32), (-18.56, -17.53), (19.18, 20.19), (22.90, 23.92), (26.67, 27.68), (30.42, 31.42)]
COLUMNS = [-7.29, -4.07, -.85, 2.37, 5.59, 8.81]
BACK = (-7.80, 9.32)                                 # wall behind the portico, to the outer edges of its end pilasters
PF = (-7.74, 9.24)                                   # portico frieze: flush with the necks of the end columns (306). north.md's -7.92 / 9.43 is the moulding above the architrave
APEX = 17.62
WINDOWS = [-27.56, -20.04, -15.88, -12.71, -9.54, 11.06, 14.23, 17.40, 21.56, 29.08]
DOORS = [-23.80, 25.32]
BAYS = [-5.68, -2.46, .76, 3.98, 7.20]               # behind the portico
LUNETTES = [-23.80, -15.88, -12.71, -9.54, 11.06, 14.23, 17.40, 25.32]
RELIEFS = [-27.6, -20.0, 21.6, 29.1]; MASKS = [-17.43, -14.22, -11.0, -7.8, 9.3, 12.6, 15.85, 19.07]
ATTIC_PILASTERS = [(-29.5, .7), (-25.6, .5), (-21.9, .5), (-18.0, .7), (19.55, .7), (23.4, .5), (27.15, .5), (31.0, .7)]
ATTIC_STEP = (-6.84, 8.36, .10)                       # behind the pediment the attic lies this much further back; the rain pipes hang in the corners (306, 326)
BLANKS = [(-6.44, -1.4), (3.0, 8.07)]; BLANK_TOP = 16.75        # inner edges are hidden by the pediment

# ---- openings in the stone: half width, foot, where the arch starts, rise, depth of the pane, raised band round the arch
# north.md gives the glass; the stone opening is one white frame (.1) larger, read from 306
Kind = namedtuple('Kind', 'a z0 zs rise depth mat band')
GROUND = Kind(.66, PLINTH, 4.03, .66, .34, 'pane', .24)
FIRST = Kind(.66, 6.18, 8.99, .66, .34, 'pane', .17)
DOOR = Kind(.79, G, 4.01, .79, .40, 'door', .24)
PDOOR = Kind(.79, FLOOR, 4.01, .79, .40, 'door', .24)        # as high as the pavilion doors: 303 shows its top at 4.84 and 4.79. The 4.66 of north.md is the lower edge of the banners in 306
LUNETTE = Kind(1.08, SILL, SILL, 1.02, .34, 'pane', .24)

# ---- portico
BLOCK, SHAFT = (1.50, FLOOR, 1.87), [(.50, 2.32), (.49, 5.0), (.42, 10.0), (.415, 11.0)]
COLCAP = (1.52, 10.96, 11.50)
CEILING = 11.95                                      # (e)
STEPS = (-6.40, 8.10, 92.3, 93.65)                   # x from, to; y of the lowest and the highest riser
PEDESTALS = [(-14.25, 94.94), (15.72, 94.94)]         # beside the ramps, top at LAMP_TOP (306 and 303); the other two lamps stand on the blocks that end the steps
LAMP_TOP = 1.67
STATUE_BLOCKS = [                                    # x from, to, y from, to, top; the smaller plinth stands on the block (306 and 303)
    (-.08, 1.69, 94.0, 95.3, 17.90), (.16, 1.42, 94.1, 95.0, 18.10), (7.72, 9.26, 94.28, 95.16, 15.0), (8.30, 9.17, 94.36, 95.06, 15.20), (-7.74, -6.20, 94.28, 95.16, 15.0), (-7.65, -6.78, 94.36, 95.06, 15.20)]
BLOCKS_Y, PED_TOP = (92.0, 93.85), 1.6               # blocks in front of columns 1 and 6 (303)
RAMP = (95.05, 95.35, 16.7, 1.63, 1.09)            # parapet from y to y, distance of the ramp's foot from the axis, parapet top at the block and at the pedestal (303)

# ---- sides, west measured in 300 (3 px of 3840); east is the same mirrored (e). Positions are y
SIDE_BAYS = [102.64, 107.09, 110.60, 114.11, 117.62, 121.13, 125.74]
SIDE_MID, SIDE_PAV = (104.95, 123.30), .15           # the five arches stand a little forward
RECESS = Kind(1.32, TERRACE, 9.36, 1.32, .33, None, .26)        # shallow: .33 deep in 300, although the brief calls them deep
INNER = Kind(.66, 6.49, 9.30, .66, .34, 'pane', .17)        # the windows in them are those of the front, .31 higher; the balustrade hides their feet
SIDE_PILASTERS = [105.16, 108.72, 112.25, 115.74, 119.29, 122.80]; SIDE_MASKS = [100.6, 104.5, 123.7, 127.7]; LYRE_Z = 10.85
LETTERS = 'TEATRO NACIONAL D. MARIA II'; LETTERS_Y, LETTERS_Z = 114.06, (14.36, 14.72)

# ---- annexes. Outer walls from 306 and 325 (they agree to .3 m); the map says -35.0 and 36.0
ANNEX_X, ANNEX_Y, ANNEX_TOP = (-34.12, 35.5), (105.1, 123.3), 7.15
ANNEX = Kind(1.25, G, 4.17, 1.25, 1.15, 'door', .28); ANNEX_PANE = 1.05      # steel and glass this far behind the wall, from the width of the reveal in 318 (+-.1)
ANNEX_SHORT = ANNEX._replace(depth=.75); SHORT_PANE = .66      # the short sides' arches: the end arches of the long side begin .8 m behind their face
ANNEX_CORNICE = (5.75, 6.2); ANNEX_ARCH = 2.33      # axis of the short sides' arch, out from the side wall
