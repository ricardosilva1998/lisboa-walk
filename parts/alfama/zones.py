# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The terraces of Santa Luzia and Portas do Sol, from the map (corners) and the laser (heights). Read by floors.py and view.py; no packages needed."""
POOL_GARDEN = [(649.9, -481.4), (655.9, -484.0), (657.9, -484.8), (662.9, -487.0), (663.8, -489.2), (662.6, -491.8), (654.9, -509.4), (654.1, -508.9), (651.5, -515.2), (647.2, -525.4), (635.7, -520.6), (638.9, -506.3), (643.3, -493.8), (644.4, -491.2)]
POOL = [(645.6, -505.1), (649.8, -506.8), (654.9, -494.0), (650.6, -492.4)]
GARDEN = [(703.1, -463.1), (695.5, -449.1), (680.2, -457.6), (678.2, -454.5), (670.3, -458.0), (666.8, -458.2), (660.4, -467.0), (661.0, -468.7), (661.5, -469.6), (674.0, -482.1), (688.2, -470.5)]
CAFE_ROOF = [(657.6, -474.8), (661.5, -469.6), (674.0, -482.1), (672.7, -483.1), (667.4, -486.9), (666.9, -486.1)]          # house 98550247: its roof is the cafe terrace at garden height
CAFE_LOW = [(653.56, -476.27), (657.78, -474.06), (657.6, -474.8), (666.9, -486.1), (667.4, -486.9), (663.6, -487.3), (662.9, -487.0), (657.9, -484.8), (655.89, -483.95)]          # terrace of the cafe behind the low white wall, z about 42.2: parasols, awning (photo 1111)
POOL_STEPS = [(650.18, -481.52), (652.15, -482.37)]          # upper edge of the steps from the pavement to the pool terrace, along the low block wall (map, photo 1111)
PORTAS = [(700.4, -430.3), (701.8, -429.5), (707.4, -426.0), (706.8, -424.4), (710.1, -411.3), (710.5, -408.4), (683.4, -367.7), (689.2, -364.4), (692.9, -362.3), (690.4, -357.4), (694.3, -355.9), (691.5, -350.4), (686.0, -358.9), (680.4, -367.1), (678.2, -371.0), (677.6, -372.9), (678.0, -375.6), (690.6, -408.3), (694.6, -417.9), (695.7, -424.4), (695.1, -426.8), (694.2, -428.9), (694.8, -430.0)]
MIRADOURO = [(694.8, -430.0), (698.2, -437.1), (709.6, -461.6), (718.4, -457.0), (719.1, -456.6), (709.3, -440.6), (706.3, -442.3), (702.7, -434.9), (700.4, -430.3)]     # roof terrace, z 43.5
LOWER = [(694.3, -355.9), (691.5, -350.4), (693.2, -347.9), (695.5, -344.2), (711.4, -356.0), (725.5, -352.0), (729.5, -366.9), (735.2, -377.9), (739.1, -385.9), (731.4, -389.6), (735.3, -397.7), (727.9, -400.3), (716.9, -403.5), (713.8, -396.9)]    # cafe terrace on the car park, z 39.45
RAMP = [(690.4, -357.4), (692.9, -362.3), (689.2, -364.4), (683.4, -367.7), (710.5, -408.4), (711.9, -406.4), (711.6, -404.3), (713.8, -396.9)]                              # way down to the car park between Portas do Sol and the lower terrace
Z_POOL, Z_GARDEN, Z_MIRA, Z_LOWER = 40.75, 44.9, 43.5, 39.45
def z_portas(x, y): return 43.19 + .0055*(x - 695.7) - .0100*(y + 401.7)
PATHS = [[(668.9, -457.8), (665.9, -462.7), (663.2, -468.9), (664.0, -471.1), (665.3, -472.3), (671.1, -477.8), (678.1, -472.1), (685.0, -466.0), (689.2, -463.8), (693.9, -461.2), (698.7, -459.2)], [(665.3, -472.3), (672.6, -467.6), (677.1, -464.4)], [(665.9, -462.7), (672.6, -467.6), (678.1, -472.1)], [(668.9, -457.8), (673.0, -460.3), (675.7, -461.8), (677.1, -461.4)], [(682.4, -461.1), (686.4, -458.5), (690.8, -455.8), (698.2, -451.0), (703.8, -460.6)], [(686.4, -458.5), (689.2, -463.8)], [(690.8, -455.8), (693.9, -461.2)], [(682.7, -464.1), (685.0, -466.0)]]
ROUND = ((679.6, -462.9), 2.9)
VINCENT, KIOSK = (701.0, -412.0), (703.4, -424.0)
# retaining wall of the square before Santo Antonio and the Se: map (barrier 1415310189), the laser shows the drop exactly on this line. Its top is level with the square
WALL = [(311.45, -563.96), (305.41, -575.66), (304.78, -577.32), (304.89, -579.09), (305.74, -580.7), (307.2, -581.81), (339.99, -601.1)]

# Portas do Sol, west side: the map gives the street 10 m more than photos 36, 96, 111, 120 show; the pavement with trees and tram stop reaches the track. Kerb from south to north, then what becomes pavement
KERB_WEST = [(680.95, -406.6), (681.0, -404.4), (680.2, -401.2), (677.9, -395.4), (675.4, -389.0), (672.6, -383.4), (669.6, -378.6), (667.6, -373.6), (667.0, -369.5), (667.1, -365.9)]
BAY = KERB_WEST + [(667.05, -365.75), (660.25, -368.35), (674.62, -404.15), (679.15, -402.55)]
WEST = [(666.5, -410.5), (649.6, -363.9), (650.0, -363.25), (668.3, -358.3), (669.5, -357.7), (671.2, -356.2), (671.5, -358.0), *KERB_WEST[::-1], (681.6, -409.5), (674.5, -413.0)]      # all pavement on that side: its height comes from the laser
STEPS_GAP = [(668.3, -358.4), (669.5, -357.7), (664.0, -350.2), (661.3, -348.3)]      # stair between the cream and the white house
LOW_WALL = [(643.3, -493.8), (647.2, -486.2), (649.9, -481.4)]      # block wall between the pavement and the pool terrace
# Rua Augusto Rosa, north side: retaining wall under Rua da Saudade (map: barrier 98618874; the laser shows terrace, 3 m of drop and the tip where both streets meet). The city has a house there that does not stand (a tree's crown in the laser) and a rough bank
SAUDADE_WALL = [(525.2, -566.2), (529.0, -565.95), (531.2, -565.2), (533.9, -564.45)]
SAUDADE_BANK = [(525.1, -566.6), (526.2, -566.85), (530.55, -566.85), (533.3, -566.75), (537.3, -567.0), (534.2, -565.75), (534.3, -564.3), (533.75, -564.35), (525.1, -563.35)]      # laid anew
SAUDADE_KERB = [(534.3, -564.3), (534.2, -565.75), (537.3, -567.0)]
SAUDADE_RIM = [(530.5, -564.5), (530.5, -562.5), (536.0, -560.8), (542.0, -563.2), (542.0, -568.5), (534.0, -568.5)]      # inside it the streets go down to the laser's height, from nothing here to all of it 2 m further in
SQUARE_ROAD = [(330, -584.5), (349.5, -582.5), (363, -602.5), (352, -612), (330, -605)]      # street beside the square before the Se: the city has it up to 40 cm too high along the wall
KERB_EAST = [(695.1, -426.8), (695.7, -424.4), (694.6, -417.9), (690.6, -408.3), (678.0, -375.6), (677.6, -372.9), (678.2, -371.0), (680.4, -367.1), (686.0, -358.9), (691.5, -350.4)]      # edge of the viewpoint square, south to north
# Largo do Limoeiro: the court behind the tree, the terrace 4.5 m above it and the stair between them. The laser shows a level court (33.5 to 34), an upright wall on y -562.6 and a flight along it from x 613 to 622; the simple city makes one slope of it. No photo: stone and railing are a guess
FORECOURT = [(591.1, -564.4), (614.1, -552.1), (628.5, -539.6), (622.3, -566.6), (621.5, -572.0), (613.6, -572.0), (612.2, -562.2)]      # whose ground is ours
COURT = [(611.4, -562.6), (611.4, -556.0), (614.1, -552.1), (626.6, -551.8), (623.7, -564.8), (612.4, -565.0)]      # what is laid anew there
FLIGHT = dict(x0=613.0, x1=622.2, y0=-562.5, y1=-559.4, low=33.62, high=38.06, steps=26)
def z_court(x, y): return 33.60 + .033*(x - 612.)
# Passage under the roof terrace from the stairs of Rua Norberto de Araujo to the stairs down to Beco de Santa Helena (map ways 142915529 and 142915538, 31 steps; the laser has the landing at 39.8 before it and 39.5 behind it). No photo: plain white walls are a guess
PASSAGE = dict(west=(698.65, -438.05), east=(702.55, -435.0), half=.95, z=(40.0, 39.5), top=42.2)      # middle of both doors in the wall lines, half the width, floor, ceiling
PASSAGE_STEPS = dict(line=[(702.75, -434.9), (711.9, -430.3)], width=2.4, s=[0, .6, 10.24], z=[39.5, 39.5, 34.15], n=31)
# Yard behind the passage and the lane beside it (Beco de Santa Helena) down to the stairs in the south: one floor of small stones over scraps of lawn, path and strip of the simple city. Heights: the laser's lane, the yard flatter than the laser (a bank of 2.4 m there), at the open ends the simple city's
YARD = [(700.4, -430.3), (707.4, -426.0), (706.8, -424.4), (709.95, -412.0), (711.75, -412.0), (711.95, -414.2), (711.6, -418.8), (713.2, -421.7), (718.3, -429.6), (714.3, -432.3), (714.9, -432.6), (707.7, -436.1), (710.1, -440.6), (709.3, -440.6), (706.3, -442.3), (702.7, -434.9)]
YARD_Z = [(709.9, -412, 35.46), (711.8, -412, 35.46), (710.5, -416, 35.15), (710.2, -420, 34.85), (712.5, -423, 34.5), (715.5, -426.2, 33.95), (714, -428, 34.0), (713, -430.8, 33.95), (718, -429.6, 33.12), (716.2, -431, 33.15), (714.5, -432.4, 33.5), (701.2, -430.4, 35.5), (704, -428.4, 35.1), (707.2, -426.3, 34.8), (707.3, -424.4, 34.75), (703.3, -435.9, 34.75), (706.4, -441.9, 34.85), (709.8, -440.6, 34.1), (707.9, -436.3, 34.3), (711, -434.6, 34.05)]
YARD_WALL = [(716.6, -428.2, 33.6), (712.55, -421.7, 34.6), (710.95, -419.0, 34.9), (711.5, -414.2, 35.3), (711.75, -410.9, 35.55)]      # low wall over the drop to the roofs, the lane on its left
# Stairs from Portas do Sol down to the cafe terrace, between the ramp and the terrace (map way 1026211996; laser 43.2 at the top, 39.4 after 8.5 m): s down along the terrace's edge, o from it towards the ramp
NORBERTO = [(693.7, -430.2), (696.8, -437.7), (706.9, -457.9)]      # stairs of Rua Norberto de Araujo, 2.6 m wide, the terrace's wall on their left
def beside(s, o): return 694.3 + .4295*s - .9031*o, -355.9 - .9031*s - .4295*o
FLIGHT_LOW = dict(length=8.4, width=2.65, steps=23)
# Upper end of Beco de Santa Helena, beside the ramp: flat and then falling to the lane as in the laser; the simple city has a bump of 0.6 m and a hollow there
HELENA = [(713.32, -398.5), (711.6, -404.3), (711.9, -406.4), (710.3, -408.4), (709.9, -410.4), (709.8, -412.0), (711.6, -412.0), (711.7, -410.8), (713.4, -410.3), (713.5, -404.3), (714.2, -399.0)]
HELENA_Z = [(-412.0, 35.46), (-410.4, 35.76), (-408.4, 36.2), (-406.4, 36.5), (-404.3, 36.53)]
# Rua Norberto de Araujo, soil between the steps and the garden's high wall: a planted bed behind a low wall (its outer edge first)
STEPS_EDGE = [(696.1, -444.0), (706.95, -461.35), (703.9, -462.98), (703.46, -463.42)]
STEPS_BED = [*STEPS_EDGE, (695.5, -449.1)]
# Covered way from Rua do Chao da Feira into Patio de Dom Fradique (map: way 245963597, building_passage): middle of the opening in the front r3310878_6 and in the face towards the yard, half the width, clear height
FRADIQUE = dict(west=(590.12, -351.31), east=(611.38, -343.93), half=1.3, high=3.0)
