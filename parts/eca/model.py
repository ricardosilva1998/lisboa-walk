# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Eça de Queirós and Truth: metres; origin = middle of the slab on the lawn, z up; they look to -y, x is to their left (right in the photos)."""
import numpy as np
AT, TURN, Z = (-466., -331.), 66., 22.64      # place in the city: laser scan; square to Rua do Alecrim (Alecrim session), so -y turns to 24 degrees south of east; the lawn falls from 22.71 to 22.39 under the slab
# name: (photo, eye, point looked at, half the picture's height there in metres, crop of the photo as shares: left, top, right, bottom)
CAMS = {'1438': ('1438', (1.5, -7.0, 1.7), (.1, 0, 1.85), 2.05, (.44, .19, .86, .93)), '1403': ('1403', (2.6, -3.9, 1.6), (.1, 0, 1.75), 2.05, (.08, .19, .86, .99)), '1474': ('1474', (-.7, -3.9, 1.5), (.0, 0, 1.95), 1.95, (.0, .02, 1., 1.)), 'back': (None, (-3.5, 5.0, 1.7), (0, 0, 1.8), 2.1, None)}
# piece: (module, function, fine cell, triangles, picture sheet, triangles of the far version)
PIECES = dict(writer=('group', 'writer', .010, 11500, 1024, 500), truth=('group', 'truth', .010, 18000, 2048, 900), rock=('group', 'rock', .012, 9000, 2048, 350), slab=('model', 'slab', .012, 300, 1024, 24))
def slab(h):
    from people import sdf
    return sdf.Field((-1.45, -1.32, -.53), (1.45, 1.32, .16), h).add((np.array((-1.375, -1.25, -.45)), np.array((1.375, 1.25, .12)), lambda X, Y, Z: np.maximum(np.maximum(np.abs(X) - 1.375, np.abs(Y) - 1.25), np.maximum(Z - .12, -.45 - Z))), .01)
# places that keep more triangles: (middle, radius, triangles)
FINE = dict(truth=[((-1.158, -.494, 2.530), .155, 800), ((.578, -.036, 2.988), .155, 800), ((-.481, -.054, 3.151), .215, 2800)], writer=[((-.318, .147, 3.562), .215, 2800)])
# far version: bits with triangles of their own (function, triangles)
MORE = dict(truth=[('far_hand_r', 110), ('far_hand_l', 110)])
