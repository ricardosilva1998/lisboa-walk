# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The west row in numbers, south to north. The one table that build.py and overlay.py read. Plain Python, no Blender.
Metres; y as in layout.json, o = out from the wall plane (x -46.7), z up. Sources: docs/square/west.md, corrected on the photos where NOTES.md says so; (e) = invented or estimated."""
from west_signs import *
X, G, F1, BASE = -46.7, .12, 4.66, -.9                              # wall plane, pavement, top of the ground floor, foot of every wall (the merge bends the ground)
W1, W2, W3, FRENCH = (5.72, 7.75), (9.47, 11.44), (13.16, 14.97), 4.8      # window foot and top per floor; foot of a first-floor French window
MANSARD = [(.50, 15.74), (-.3, 16.0), (-.85, 16.3), (-1.18, 16.85), (-1.36, 17.4), (-1.42, 17.78)]    # tile edge, bent slope (82 with 15 and 12)
NECK = [(-1.42, 17.78), (-1.36, 17.84), (-1.18, 18.0), (-1.08, 18.05), (-1.08, 18.13)]            # small cornice and edge of the upper roof
CORNICE = [(0, 15.14), (.05, 15.16), (.055, 15.24), (.08, 15.33), (.125, 15.42), (.19, 15.50), (.275, 15.57), (.36, 15.62), (.42, 15.645), (.42, 15.70), (-.3, 15.72)]      # one hollow curve: flat undersides get no light in this shaded street and drew dark stripes
BIG, SMALL = (1.15, 16.22, 17.6), (.74, 16.5, 17.35)     # dormer window: width, foot, top

def house(y, bays, **k):
    """hip: ends where the roof turns the corner; ridge: hipped upper roof (kind, first end, second end, z), ends as (o, y); top: upper roof as one section (o, z) from the crest to the back; back: higher rear part, section (o, z) from y to y, hip at its street end; w1, big, small: other first-floor and dormer windows; dorm: (y, big?, another foot); french: first-floor bays with a French window; rails: (y0, y1, slab top, rail height)."""
    return dict(dict(y=y, bays=bays, w=1.2, w1=W1, big=BIG, small=SMALL, out=.45, french=[], rails=[], hoods=[], strips=[], string=8.42, depth=22.6, hip='', dorm=[], cap=.5, foot=.58, shops=[], sides=[], roof='new', wall='white'), **k)
HOUSES = {
    'T': house((-88.7, -76.5), [-86.1, -82.5, -78.9], wall='yellow', w1=(5.52, 7.6), big=(1.15, 16.35, 17.8), small=(.78, 16.65, 17.65), french=[-82.5], rails=[(-83.75, -81.25, 4.8, 1.0)], hoods=[-82.5], strips=[(-88.7, -87.7), (-77.45, -76.5)], string=8.2, hip='SN', ridge=('y', (-6.5, -82.1), (-6.5, -82.1), 20.5), cap=.8, back=([(-11.4, 18.5), (-16.8, 20.6), (-22.6, 17.9)], -76.55, -87.4, 2.6),
        dorm=[(-86.1, 0), (-82.5, 1), (-78.9, 0)], sides=[dict(end='S', y=(0, 22.6), bays=[-2.6, -6.0, -9.4, -12.8, -16.2, -19.6], dorm=[], **T_SIDE)], **T_LOOK),
    'P': house((-32.4, -15.1), [-30.65, -28.0, -25.35, -22.7, -20.05, -17.35], wall='cream', french='all', fw=1.5, out=.90, rails=[(-32.4, -16.2, 4.66, 1.0)], fr=4.66, cols=2, panel=.5, strips=[(-16.3, -15.15)], string=8.2, roof='old', depth=11.0, **P_LOOK),
    'A': house((-15.1, -4.4), [-13.15, -10.23, -7.25], w=1.17, w1=(5.82, 7.85), big=(1.15, 16.3, 17.68), wall='lemon', roof='mid', french=[-10.23], rails=[(-11.8, -9.25, 4.88, .97)], hoods=[-10.23], strips=[(-5.45, -4.4)], depth=11.5, back=([(-11.5, 20.7), (-16.8, 22.4), (-22.6, 19.0)], -15.05, -7.0, 2.4, (-4.45, 16.5)), hip='SN', ridge=('y', (-6.0, -10.2), (-6.0, -10.2), 19.85), cap=.8,
        dorm=[(-13.25, 0), (-10.2, 1), (-6.75, 0)], **A_LOOK),
    'B': house((4.0, 14.7), [6.5, 9.95, 13.35], w=1.24, roof='mid', wall='pale', french=[9.95], rails=[(8.6, 11.3, 4.85, 1.0)], hoods=[9.95], strips=[(4.0, 5.08)], hip='SN', ridge=('x', (-6.2, 9.9), (-17.5, 9.9), 20.15), cap=.75, foot=.5, big=(1.08, 16.4, 17.86),
        dorm=[(6.58, 1), (10.05, 1), (13.4, 1, 16.87)], **B_LOOK),
    'C': house((14.7, 33.6), [17.05, 19.9, 22.65, 25.5, 28.3, 31.1], wall='white', w=1.2, strips=[(14.9, 16.05), (32.7, 33.6)], french=[19.9, 28.3], rails=[(18.6, 21.2, 4.8, 1.0), (27.0, 29.6, 4.8, 1.0)], **C_LOOK),      # first-floor balconies (e)
    'D': house((33.6, 42.2), [35.3, 38.0, 40.75], top=[(-11.4, 21.7), (-22.6, 17.9)], dorm=[(35.65, 1), (38.35, 1), (41.05, 1)], french=[38.0], rails=[(36.8, 39.2, 4.8, 1.0)], **D_LOOK),      # balcony (e)
    'E': house((42.2, 60.2), [43.5, 46.35, 49.1, 51.75, 54.4, 57.1], french=[46.35, 54.4], rails=[(45.2, 47.55, 4.95, .95), (53.3, 55.7, 4.95, .9)], hoods=[46.35, 54.4], strips=[(58.3, 58.8), (58.8, 60.2)], top=[(-6.8, 20.1), (-11.9, 18.2), (-14.5, 18.1), (-18.3, 19.4), (-22.6, 17.8)],
        dorm=[(43.75, 1), (46.5, 1), (49.85, 0), (51.95, 1), (54.6, 1), (57.25, 1)], **E_LOOK),
    'F': house((60.2, 64.4), [60.95, 63.5], french=[63.5], rails=[(62.3, 64.9, 4.8, 1.0)], top=[(-6.8, 20.2), (-8.8, 19.5), (-16.8, 20.1), (-22.6, 17.9)], dorm=[(61.05, 1), (63.6, 0)], **F_LOOK),
    'G1': house((64.4, 75.6), [66.2, 68.5, 70.95, 73.4], w=1.15, wall='cream', french=[70.95], rails=[(69.75, 72.0, 4.88, .97)], hoods=[70.95], top=[(-5.6, 20.2), (-6.3, 18.3), (-14.5, 18.2), (-17.8, 20.1), (-22.6, 17.9)], dorm=[(66.0, 1), (68.45, 1), (71.15, 1)], **G1_LOOK),
    'G2': house((75.6, 86.65), [77.3, 80.7, 84.15], w=1.3, wall='cream', french=[80.7], rails=[(79.4, 82.0, 4.88, .97)], hoods=[80.7], strips=[(85.7, 86.65)], hip='N', ridge=('x', (-7.0, 80.9), (-16.0, 80.9), 21.3),
        dorm=[(77.85, 0), (81.1, 1), (84.0, 0)], **G2_LOOK),
}
# P's parapet: foot, height, baluster groups; the attic behind it: y from, to; o, z of its eave; crest and where its hip starts; back at the graffiti wall
PARAPET = dict(y=(-32.4, -15.45), z=15.8, h=1.55, half=.57); ATTIC = dict(y=(-31.9, -15.7), box=1.08, o=-1.6, z=18.25, crest=(-6.8, 20.05, -20.9), back=(-11.0, 19.4))
GRAFFITI = dict(x=-57.72, y=(-32.2, -15.8), z=(17, 24.1), roof=23.1, box=(-69.0, -61.8, -26.2, -21.6, 26.0))      # 82 with 15 and the scan agree
# C above the main cornice: windows, slab, balustrade (foot, height, south end); its south wall over B as (o, z)
TOP = dict(win=(16.1, 18.12), w=1.12, bays=[17.03, 19.9, 22.65, 25.5, 28.35, 31.2], slab=(15.3, 33.0, 15.92, .42), rail=.85, cornice=18.72, bal=(18.85, 1.2, 14.9))
C_ROOF = [(-.9, 19.2), (-11.5, 23.85), (-22.6, 19.2)]
C_WALL = [(0, 18.7), (-.06, 20.02), (-2.3, 20.06), (-11.3, 23.9), (-22.6, 19.35)]      # its end walls: level with the balustrade first, then .15 above the roof
# white fire walls over the roofs: y, (o, z) from the front foot over the top to the back
FIRE = {'F': (64.4, [(-.15, 15.9), (-.25, 17.2), (-.42, 18.3), (-4.7, 20.95), (-7.1, 21.0), (-9.0, 20.0), (-12, 18.4)]), 'G': (75.6, [(-.2, 15.9), (-.3, 16.9), (-1.05, 18.7), (-5.5, 21.2), (-6.4, 21.1), (-12, 18.6)])}
PIPES = [(-9.6, y, 22.95) for y in (64.0, 64.65, 65.3)]    # three black chimney pipes, top
CHIMNEYS = [(-10.8, -8.15, 17.5, 21.3, 2.0, 'render'), (-4.5, 8.55, 18.2, 19.95, .5, 'render'), (-10.9, -15.05, 17.0, 23.2, 1.2, 'orange')]      # o, y, foot, top, width, colour: A (82), B (12), beside the graffiti wall (82 with 15); the depths are the scan's
LOUVRE = (-5.4, 46.4, 19.55, 20.35)                       # small dormer on E's ridge
Y = dict(corner=(-61.1, -100.9), along=(-.3144, -.9493), east=8.25, north=16.4, cornice=16.3, eave=19.05, peak=(-68.5, -105.2, 21.6), rows=[(4.86, 7.6, 0), (9.5, 11.5, 0), (13.2, 15.0, .2)], top=(17.0, 18.5))      # rows: foot, top, rise of the three lower floors; top: the floor over the cornice
# Calçada do Carmo from the scan, windows and house edges from 12 and 15: floor (x, z), end wall x, terrace; rows: x from, to, y of the front at both ends, cornice, set-back storey, ridge at both ends, depth, windows, wall
CARMO = dict(y=(-4.4, 4.0), floor=[(X, .12), (-50, .2), (-58, .6), (-69.3, 1.3), (-78, 1.8), (-90, 2.8), (-102, 3.8), (-110, 4.6), (-122, 5.5), (-125, 5.8), (-131, 5.9)], end=-126.0, top=12.5,      # the two houses on the left are modelled one by one in west_carmo.py
    left=[(-124.5, -140.0, -4.6, -6.0, 26.5, 30.0, (33.0, 33.0), 18, 5, 'cream')], right=[(-76.0, -99.5, 4.0, 4.15, 14.7, 14.8, (18.6, 19.2), 18, 8, 'cream')],
    stair=[((-2.03, 12.46), (2.43, 9.57)), ((2.43, 9.57), (5.0, 9.57)), ((2.43, 9.57), (-2.45, 5.85))])
# Houses above the terrace, on one slanting front: plan points from, to, foot, top, windows (distance), rows (foot, top), width, wall
TERRACE = [((-150.3, -5.8), (-155.6, -.25), 14.3, 27.6, (2.1, 4.2, 6.5), [(17.7, 19.3), (20.4, 22.1), (23.3, 25.0), (25.8, 27.2)], 1.1, 'beige'), ((-155.6, -.25), (-159.5, 3.8), 14.8, 28.4, (1.2, 2.9, 4.6), [(20.9, 22.9), (23.7, 25.5), (26.3, 28.1)], 1.0, 'deep'), ((-159.5, 3.8), (-164.9, 9.4), 15.1, 27.8, (2.4,), [(20.7, 22.2), (22.9, 25.1)], 1.0, 'ochre')]
FAR = [(-168, -10, -2.1, 35.6, 'cream'), (-168, -2.1, 1.1, 36.7, 'cream'), (-168, 1.1, 10, 34.4, 'pale')]
