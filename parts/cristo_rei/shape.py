# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Place and main sizes of Cristo Rei, shared by far.py and build.py. Own frame: x east, y true north (the front, towards Lisbon), z as in the project. Sources in NOTES.md."""
import math
CENTRE = (-3853.1, -2850.9)                       # the middle of the base in project metres
TURN = math.radians(-18.1)                        # own frame to project frame, about z
FOOT, TOP = 103.9, 180.9                          # ground at the base, edge of the platform
WIDE, SLIM = 11.87, 8.32                          # half width of the base at FOOT and TOP
GATE, ARCH = 2.78, 175.0                          # half width of the four openings, top of their round arches
CHAPEL, DOOR = 121.0, 109.3                       # top of the chapel between the pillars, top of its marble door block
FLOOR, TABLE = 179.85, 181.9                      # visitor floor behind the parapet (its top is TOP), top of the table the figure stands on
DOORSTEP, PLAZA = 104.1, 103.5                    # floor at the four doors, paved ground round the base
half = lambda z: WIDE + (SLIM - WIDE)*(z - FOOT)/(TOP - FOOT)
# outline of the south bank in far.bin, project metres: inside it the made-up backdrop (far/data/outside.json) has to be hidden or lowered
BANK = [(-5080, -2400), (-5080, -3020), (-4430, -3320), (-2850, -3470), (-2440, -3040), (-2440, -2400)]
# height of the ground by distance from the axis (laser, away from the four paths)
GROUND = [(11, 103.5), (15, 103.49), (22, 103.44), (27, 103.35), (30, 103.3), (33, 103.16), (36, 102.89), (39, 102.55), (42, 102.22), (45, 101.82), (48, 101.56)]
EDGE = 48.                                         # the near version ends on this circle
SAINTS = {'lucas': ('São Lucas', 1, 1), 'marcos': ('São Marcos', -1, 1), 'mateus': ('São Mateus', -1, -1), 'joao': ('São João', 1, -1)}; SAINT_AT = 12.9     # name, corner (+x east, +y north); only Luke's place is known, photo 65
ROUND = 900                                                # so far reaches round.bin, the finer ground, houses and trees round the near version (near.js has the same number)
# olive trees in own frame (x, y, height), tops found in the laser scan; the trees part grows them
OLIVES = [(-7, -46, 2.9), (-13, -45, 3.0), (8, -45, 2.7), (14, -44, 2.0), (-18, -43, 2.9), (-26, -39, 3.6), (-13, -34, 1.8), (13, -33, 2.2), (-32, -32, 3.3), (-17, -32, 2.4), (18, -30, 1.8), (33, -30, 1.8), (-23, -28, 2.8), (-37, -27, 3.3), (24, -27, 1.8), (37, -24, 1.8), (-28, -23, 1.8), (28, -22, 1.8), (-40, -19, 2.9), (-31, -19, 1.9), (31, -17, 1.8), (40, -17, 2.0), (-43, -13, 1.8), (-34, -13, 2.0), (42, -12, 2.3), (34, -11, 2.4), (-36, -8, 2.5), (35, -8, 2.3), (-44, -6, 2.3), (43, -5, 2.5), (-43, 5, 1.8), (42, 6, 2.1), (-36, 8, 2.9), (36, 9, 2.6), (-40, 13, 1.8), (-34, 14, 2.7), (40, 14, 1.8), (34, 15, 2.7), (-37, 18, 1.9), (-32, 19, 3.2), (-28, 23, 3.3), (-33, 24, 2.5), (27, 25, 2.9), (-24, 27, 3.6), (-28, 29, 2.9), (21, 30, 1.8), (-18, 32, 2.9), (27, 32, 1.8), (16, 33, 2.3), (-13, 34, 2.9), (10, 35, 2.5), (-7, 36, 3.2), (-5, 39, 3.4), (9, 40, 1.8)]
