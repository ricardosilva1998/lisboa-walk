# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Rua dos Sapateiros, first 60 m: every measured number. Not called plan.py: the kit of parts/south imports its own `plan`.
World: column at (0, 0), +Y north, +X east. z of houses is the PHOTO frame (level street, pavement about 0), because all photos were solved in it; `lift` moves each house as one block to the ramp of the real model.
Sources: 1016, 1949, 1025, 1029 (cameras.py), cinema 1959, 1961, 1965, 1968 (cache/front.py). Along the street the photos agree with each other within 0.3 m and lie up to 0.9 m south of the map; what you see from the arch follows the photos."""
import numpy as np
DEEP = dict(W=-15., E=15.4)                              # x of the back of both blocks
Y0, END, BASE = -112.5, -173.4, -2.0                     # arch face, last house corner, foot of every wall (the ground falls to -1.2)
WX, EX, DW, DE = -3.50, 4.40, .0205, .0156                # walls at the arch, drift west per metre going south [cache/solved.json; the brief rounds both to .020, that put the east row 12 cm off in both photos]
wx = lambda y: WX + DW * (y - Y0); ex = lambda y: EX + DE * (y - Y0)
# finished pavement: our ramp from the flat passage down to the true street (decided 22 December), then the laser scan
RAMP = [(-183.0, -1.25), (-178, -1.08), (-173, -1.12), (-168, -1.15), (-160, -1.10), (-151, -1.11), (-113.9, .075), (-113.05, .14), (-103.4, .14), (-103.05, .10)]      # 2 cm above the square's paving, which runs on under the passage to y -113 at .115 to .118: level with it the two flicker. At the Rossio end ours comes up from under it, so they cross in one line
FLAT = [(-183.0, 0.), (-173.5, 0.), (-120, -.10), (-115, -.02), (Y0, .10), (-103, .12)]          # the same pavement as the photos see it
PHOTO = False                                             # overlay.py sets it: street level, houses not lifted
def pave(y): t = FLAT if PHOTO else RAMP; return float(np.interp(y, *zip(*t)))
def road(y):
    """Roadway: flush with the pale setts at the arch, 12 cm below the kerb along the street, flush again at the raised crossing of Santa Justa."""
    return pave(y) - .12 * float(np.interp(y, [-171.8, -169.5, -118, -114.2], [0, 1, 1, 0]))
def lift(y0, y1): m = (y0 + y1) / 2; return 0. if PHOTO else float(np.interp(m, *zip(*RAMP)) - np.interp(m, *zip(*FLAT)))
CROSS = [(-12, -1.14), (-8, -1.15), (-4, -1.10), (0, -1.08), (6, -1.19), (10, -1.14), (16, -1.20)]          # Santa Justa at y -178 [laser]
KERB_E = [(-114, 2.70), (-135, 2.40), (-171, 1.80)]; KERB_W = [(-114, -2.00), (-135, -2.40), (-171, -3.10)]     # west one hidden by vehicles in every photo: 1.5 m from the wall [guess]
BAY = (-.10, -114.5, -128.0)                              # white line of the parking bay: x at its north end, y from, to
SEAM = -113.9                                             # pale setts of the passage end here
LOW = ((-140.0, -141.6), (-143.6, -145.2))                # lowered kerb, east [1016]

# ---- arch, south face (x, z); photo 1016, 1949, 1004. The study solved the face at y -111.9; for our seam at -112.5 the same sight lines give heights about 1 % of (z - 1.4) lower
ARCH = dict(field=(-3.02, 3.84), jamb=(-1.72, 2.58), spring=3.72, crown=5.10, portal=(-2.19, 3.05), impost=(3.43, 3.76), key=(.23, .60),
            win=(-.65, 1.46, 5.92, 10.47), ears=(-1.10, 1.90), upper=(-.44, 1.27, 11.71, 14.38), upears=(-.71, 1.53), slab=(-2.51, 3.33, 5.74, 5.92, .74), slab2=(-1.23, 2.04, 11.51, 11.71, .71),
            rail=1.01, posts=(-2.48, -2.05, -.72, -.24, 1.09, 1.54, 2.86, 3.30), posts2=(-1.20, -.88, -.42, .22, .58, 1.22, 1.68, 2.01), eave=15.19, under=14.70)
OGEE = [(-1.10, 9.75), (-1.10, 10.92), (-.43, 10.94), (-.32, 10.98), (-.29, 11.08), (-.12, 11.09), (-.05, 11.20), (.14, 11.23), (.24, 11.32), (.40, 11.41)]        # west half of the surround's top, up to the tip
CONSOLES, CONSOLES2 = (-1.97, 2.84), (-.78, 1.55)         # middles, lower and upper balcony
PASS = dict(x=(-2.15, 2.85), y=(-103.0, -111.9), spring=3.45, crown=5.50, sill=1.12, front=(-1.11, 2.24, 3.4, 4.84))

# ---- houses: y north, y south; bays = window axes; floors = (foot, head, kind) with the openings' width w
bays = lambda a, b, n: [a + (b - a) * (i + .5) / n for i in range(n)]
CINE = -120.10                                            # axis of the cinema
HOUSES = dict(
 W1=dict(side='W', y=(Y0, -125.2), bays=[CINE + 5.69, CINE + 2.84, CINE, CINE - 2.86], w=1.36, floors=[(5.50, 7.55, 'win'), (8.92, 11.05, 'win'), (12.52, 14.02, 'win')], under=14.20, top=14.85, out=.50, roof='setback', ridge=(24.4, -11), look='tired'),
 W2=dict(side='W', y=(-125.2, -144.2), bays=bays(-125.2, -144.2, 6), w=1.34, floors=[(3.62, 6.58, 'french'), (7.14, 10.12, 'french'), (11.50, 13.15, 'win')], under=13.45, top=14.05, out=.50, balconies=(1, 4), roof='attic', attic=(14.95, 16.35, 17.0), ridge=(23.7, -17), look='ragged'),
 W3=dict(side='W', y=(-144.2, -158.6), bays=bays(-144.2, -158.6, 5), w=1.30, floors=[(3.62, 6.45, 'french'), (7.14, 9.95, 'french'), (11.2, 13.0, 'win')], under=13.55, top=14.10, out=.45, long=(3.62, 7.14), roof='attic', attic=(14.8, 16.4, 17.0), ridge=(25.3, -11), look='tiles'),
 W4=dict(side='W', y=(-158.6, END), bays=bays(-158.6, END, 5), w=1.30, floors=[(3.75, 6.45, 'french'), (7.20, 9.85, 'french'), (10.95, 12.85, 'win')], under=13.55, top=14.15, out=.45, balconies=(1, 3), roof='slope', ridge=(20.7, -11), look='cream'),
 E1=dict(side='E', y=(-112.7, -125.2), bays=bays(-113.1, -125.2, 4), w=1.16, floors=[(5.40, 7.25, 'win'), (9.05, 10.90, 'win'), (12.62, 14.05, 'win')], course=4.15, under=14.15, top=14.95, out=.50, roof='slope', rail=True, ridge=(20.2, 9), look='cream'),
 E2=dict(side='E', y=(-125.2, -137.6), bays=bays(-125.2, -137.6, 4), w=1.20, floors=[(4.62, 7.25, 'shutter'), (8.75, 10.45, 'win'), (11.95, 13.40, 'win')], course=4.08, under=14.10, top=14.85, out=.50, roof='slope', rail=True, ridge=(19.0, 10), look='cream'),
 E3=dict(side='E', y=(-137.6, -147.3), bays=[-139.6, -142.6, -145.6], w=1.22, floors=[(4.42, 6.02, 'box'), (7.68, 9.22, 'box'), (10.95, 12.55, 'box')], course=3.95, under=13.55, top=14.20, out=.45, roof='flat', ridge=(21.6, 9), look='cream'),
 E4=dict(side='E', y=(-147.3, -173.5), bays=[-148.6 - 2.86 * i for i in range(9)], w=1.22, floors=[(4.42, 6.02, 'box'), (7.68, 9.22, 'box'), (10.95, 12.55, 'box')], course=3.90, under=13.55, top=14.20, out=.45, roof='slope', ridge=(21.7, 8.7), look='cream'))
# ground floors: (y of the middle, width, head above the pavement photo frame, kind). Kinds in rows.py
SHOPS = dict(
 W1=[(CINE + 5.80, 1.62, 3.95, 'housedoor')],              # no. 231; the rest is the cinema
 W2=[(-126.8, 1.55, 3.05, 'archshop'), (-129.95, 1.75, 3.10, 'tecidos'), (-133.1, 1.35, 3.05, 'carved'), (-136.3, 2.25, 3.10, 'condeixa'), (-139.5, 1.75, 2.75, 'tipico'), (-142.6, 1.75, 2.75, 'tipico')],
 W3=[(-145.6, 1.7, 2.85, 'shop'), (-148.5, 1.7, 2.85, 'shutter'), (-151.4, 1.35, 3.0, 'door'), (-154.3, 1.7, 2.85, 'shop'), (-157.2, 1.7, 2.85, 'shop')],
 W4=[(-160.1, 1.7, 2.85, 'shutter'), (-163.0, 1.35, 2.95, 'door'), (-166.0, 1.7, 2.85, 'shop'), (-169.0, 1.7, 2.85, 'shutter'), (-171.9, 1.5, 2.85, 'shop')],
 E1=[(-114.6, 1.15, 2.85, 'rounddoor'), (-117.6, 1.15, 2.85, 'roundwin'), (-120.6, 1.15, 2.85, 'roundwin'), (-123.6, 1.20, 2.90, 'rounddoor')],
 E2=[(-126.8, 1.15, 2.85, 'rounddoor'), (-129.9, 1.15, 2.85, 'roundwin'), (-133.0, 1.15, 2.85, 'rounddoor'), (-136.1, 1.15, 2.85, 'roundwin')],
 E3=[(-139.6, 1.20, 2.90, 'recess'), (-142.6, 1.20, 2.90, 'blind'), (-145.6, 1.20, 2.90, 'recess')],
 E4=[(-148.6, 1.2, 2.9, 'blind'), (-151.46, 1.2, 2.9, 'blind'), (-154.32, 1.2, 2.9, 'blind')] + [(-148.6 - 2.86 * i, 1.5, 2.8, 'awningshop') for i in range(3, 8)] + [(-171.48, 1.2, 2.85, 'rounddoor')])
# wall lanterns: side, y, reach from the wall to the lamp's axis, z of the arm
LAMPS = [('E', -124.80, 1.60, 6.52), ('E', -150.18, 1.53, 6.45), ('W', -138.27, 1.60, 6.49), ('W', -164.0, 1.55, 6.45)]
BOLLARDS = [(2.81, -123.5), (2.76, -125.4), (2.73, -127.0), (2.69, -129.9), (2.67, -131.6), (2.63, -134.1), (2.54, -138.8), (2.46, -143.9)]          # kerb side; ground.py sets them back onto the pavement
STRIPED = [(-.93, -114.5), (-.04, -115.6), (-.10, -118.1), (-.09, -120.4), (-.11, -122.5), (-.14, -125.1), (-.19, -127.4)]
