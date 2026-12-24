# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Openings of Casa dos Bicos, read off ceb-a1385 (2022, straight on; numbers are pixels of its crop, four times enlarged) and ceb-a466; width 19.1 m from the map, eave 9.3 from the laser.
u metres from the left end, z project height. n lights with columns; head: round ogee trefoil twin flat; rise above the springing z1. The hanging banner of 2022 is left out; the wall behind it (u 3.7-6.5, second row) is seen on no photo we have."""
Z0, Z1, SQ = -6.85, 9.2, .277
U = lambda x: (x - 50)/69.6
Z = lambda y: 9.2 - (y - 78)*.01486
STRINGS = [Z(370), Z(680), Z(912)]
def o(x0, x1, top, low, rise=0., **k): return dict(u0=U(x0), u1=U(x1), z0=Z(low), z1=Z(top) - rise, rise=rise, **k)
GREY = dict(grey=True, frame=.30); DOOR = dict(door=True, frame=.22)
OPEN = [o(205, 317, 163, 347, .95, head='trefoil', corbel=True, **GREY), o(565, 675, 163, 347, .95, head='trefoil', corbel=True, **GREY), o(1007, 1112, 168, 307, .32, n=2, col=.24, head='round', **GREY), o(1200, 1305, 168, 307, .32, n=2, col=.24, head='round', **GREY),
    o(205, 317, 494, 655, .42, head='twin', **GREY), o(508, 842, 440, 662, .70, n=3, col=.20, head='round', **GREY), o(1007, 1112, 458, 620, .55, head='twin', **GREY), o(1200, 1305, 458, 620, .55, head='twin', **GREY),
    o(163, 238, 748, 840, frame=.2), o(632, 712, 748, 840, frame=.2), o(820, 875, 780, 832, frame=.14, iron=True), o(945, 1022, 752, 845, frame=.2), o(1215, 1272, 770, 845, frame=.2),
    o(143, 243, 957, 1160, **DOOR, lattice=True), o(333, 422, 957, 1160, **DOOR, lattice=True), o(612, 728, 968, 1160, .42, head='ogee', lattice=True, **DOOR), o(820, 905, 978, 1160, **DOOR, lattice=True), o(943, 1062, 957, 1160, **DOOR, lattice=True), o(1138, 1252, 968, 1160, .42, head='ogee', lattice=True, **DOOR)]
