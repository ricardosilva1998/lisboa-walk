# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Sá da Bandeira: metres; origin = middle of the lowest step on the ground, z up; the general looks to -y, x is to his left (right in the photos)."""
AT, TURN, Z = (-839.2, -509.6), -18.8, -6.15      # place in the city: middle and direction of the fence round it (OSM way 996203678), ground from the laser scan; he looks 19 degrees west of south
STEPS = ((3.0, .32), (2.65, .62), (2.28, .92))      # half width, top
LEDGE, SOCLE, DIE, TOP, PLATE = 1.60, 2.20, 4.10, 4.55, 4.67      # heights: ledge of the lions and the mother, foot of the pedestal, its smooth part, cornice, bronze plate under the general
# name: (photo, eye, point looked at, half the picture's height there in metres, crop of the photo as shares: left, top, right, bottom)
CAMS = {'45': ('45', (.1, -14., 1.6), (.05, 0, 4.72), 5.1, (0, 0, 1, 1)), '48': ('48', (-1.2, -11., 1.6), (.2, 0, 4.4), 5.0, (.25, .0, .85, 1.)), 'left': (None, (9., -9., 1.7), (0, 0, 4.4), 5.0, None), 'back': (None, (-4., 13., 1.7), (0, 0, 4.4), 5.0, None),
        'top45': ('45', (.1, -14., 1.6), (.15, 0, 6.90), 2.16, (.28, .08, .76, .50)), 'top48': ('48', (-1.2, -11., 1.6), (.2, 0, 6.90), 2.16, (.41, .02, .65, .43)), 'low45': ('45', (.1, -14., 1.6), (.0, 0, 2.18), 1.48, (.22, .63, .82, .92)), 'low48': ('48', (-1.2, -11., 1.6), (.2, 0, 2.18), 1.48, (.36, .58, .70, .92))}
# piece: (module, function, fine cell, triangles, picture sheet, triangles of the far version)
PIECES = dict(general=('general', 'general', .010, 14000, 2048, 600), genius=('general', 'genius', .010, 5400, 1024, 250), mother=('low', 'mother', .010, 11300, 2048, 500), lion_l=('low', 'lion_l', .011, 3800, 1024, 160), lion_r=('low', 'lion_r', .011, 3800, 1024, 160), plate=('stone', 'plate', .012, 150, 512, 24))
# places that keep more triangles: (middle, radius, triangles)
FINE = dict(general=[((-.21, -.10, 7.42), .26, 2200), ((.33, -.35, 7.51), .20, 2200)], genius=[((.36, -.09, 6.25), .21, 1100), ((.80, -.12, 6.78), .30, 1300), ((.37, -.29, 5.79), .11, 450)], mother=[((-.10, -1.76, 2.14), .24, 2900), ((.05, -1.50, 2.75), .24, 1500), ((-.365, -1.04, 3.115), .18, 900), ((-.245, -1.955, 1.945), .16, 600), ((.53, -2.22, 1.04), .19, 800), ((-.14, -1.725, 2.44), .17, 1000)])
