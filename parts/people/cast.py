# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The people: every number that makes one invented person different from the next.
macro and targets are MPFB's (age 0.5 = 25 years, 0.75 = about 57, 1.0 = 90); nobody is modelled on a real person."""
COTTON = dict(mass=0.25, stiff=15, bend=0.5)
SHIRTING = dict(mass=0.25, stiff=20, bend=1.2)
DENIM = dict(mass=0.5, stiff=40, bend=6)
TWILL = dict(mass=0.4, stiff=30, bend=3)
CANVAS = dict(mass=0.45, stiff=40, bend=5)


WOMAN = dict(
    height=1.635, seed=11,
    macro=dict(gender=0.0, age=0.578, weight=0.52, muscle=0.42, cupsize=0.45, race=dict(caucasian=0.8, african=0.12, asian=0.08)),
    targets={'nose-hump-incr': 0.35, 'nose-scale-vert-incr': 0.25, 'nose-width2-incr': 0.2, 'l-cheek-bones-incr': 0.3, 'r-cheek-bones-incr': 0.3,
             'chin-width-decr': 0.25, 'mouth-scale-horiz-incr': 0.2, 'mouth-lowerlip-volume-incr': 0.2, 'head-oval': 0.3, 'forehead-scale-vert-decr': 0.2,
             'asym-nose-1-l': 0.3, 'asym-mouth-1-r': 0.25, 'asym-jaw-2-l': 0.3, 'asym-eye-3-r': 0.25, 'asym-brown-1-l': 0.3,
             'eye-left-closure': 0.5, 'eye-right-closure': 0.52, 'mouth-compression': 0.15},
    skin=('middleage_caucasian_female',), skin_tint=(0.94, 0.92, 0.90), mottle=0.05, skin_ratio=0.42, eyes='brown', brows='eyebrow006', lashes='eyelashes02', 
    shoes=dict(sole=(0.030, 0.024), toe=0.040, instep=0.062, heel=0.068, round=0.85, laces=5, colour=(0.70, 0.69, 0.65), sole_colour=(0.78, 0.77, 0.74), sock_colour=(0.6, 0.6, 0.58)),
    gaze=(22, 0), holds={'R': 'phone'},
    hair=dict(line='low', pole=(0, 0.93, -0.36), thick=0.006, gather=1.2, lump=0.25, wisps=0, tail=0.16, locks=0, fringe_step=3.0, colour=(0.018, 0.011, 0.007), light=(0.075, 0.046, 0.026), rough=0.62, bump=1.4, seed=3),
    clothes=[
        dict(name='tee', kind='top', hem=0.555, sleeve=0.03, ease=0.005, arm=[(0, 0.04)], neck_w=0.150, neck_ease=0.004, neck_scoop=0.10,
             skinned=True,   # a round-neck T-shirt, truly tucked in, sleeveless under the jacket (nobody sees its armholes)
             tris=900, fabric=dict(colour=(0.62, 0.60, 0.55), weave=1400, fleck=0.1, stitch_show=0.35, hem_w=0.016, seam_stitch=False, rough=0.9)),
        dict(name='jeans', kind='trousers', waist=0.612, ease=0.011, leg=[(0.03, 0.064), (0.285, 0.070), (0.46, 0.098)],
             longer=0.072, cloth=dict(mass=0.5, stiff=40, bend=3), pin={'waist': 1.0}, tris=3000, relax=1, hem_stiff=25,
             fabric=dict(colour=(0.058, 0.082, 0.135), fade=0.5, stitch=(0.42, 0.30, 0.14), stitch_show=0.45, weave=1100, fleck=0.35, folds=1.6, rough=0.88)),
        dict(name='jacket', kind='top', hem=0.505, sleeve=1.04, ease=0.028, arm=[(0, 0.066), (0.5, 0.056), (1.05, 0.040)], drape=0.6,
             neck_w=0.195, neck_ease=0.010, open=(0.035, 0.075), cloth=TWILL, pin={'neck': 1.0}, over=['tee', 'jeans'], tris=4000, relax=6, edge_passes=16,
             panels='shirt_jacket', fabric=dict(colour=(0.20, 0.23, 0.15), weave=900, fleck=0.2, stitch_show=0.6, seam_stitch=False, rough=0.85)),
    ],
    pose={
        'hips': [('y', -9), ('z', 6)], 'spine1': [('y', 5), ('x', 2)], 'spine2': [('y', 5), ('z', -4)], 'chest': [('y', 3), ('x', 4), ('z', -4)],
        'neck': [('x', 16), ('z', -5)], 'head': [('x', 20), ('z', -8), ('y', -3)],
        'thigh.L': [('y', 12), ('x', 2)], 'shin.L': [('x', 2)],
        'thigh.R': [('z', -14), ('x', -11), ('y', 17)], 'shin.R': [('x', 18)],
        'upper_arm.R': [('z', 22), ('x', -24), ('y', 12)], 'forearm.R': [('x', -72)], 'grip.R': {'fingers': (0.8, -0.55, 0.05)},
        'upper_arm.L': [('x', 6), ('y', -12)], 'forearm.L': [('x', -16), ('z', 12)], 'hand.L': [('across', 10)],
        'curl.R': {'thumb': (10, 10, 5), 'index': (-6, -4, 0), 'middle': (1, -2, 0), 'ring': (5, -1, 0), 'pinky': (-2, 0, 0)}, 'oppose.R': -37,
        'curl.L': {'thumb': (2, 4, 6), 'index': (4, 8, 6), 'middle': (10, 14, 8), 'ring': (16, 20, 10), 'pinky': (24, 26, 12)}, 'oppose.L': 0,     # the rest hand is cupped already
        'ground': ('R', (0.030, 0.024)),
        'world': {'foot.L': [('z', 8)], 'toe.L': [('z', 8)], 'foot.R': [('z', -24)], 'toe.R': [('z', -24)]},
    },
)
MAN = dict(
    height=1.722, seed=23,
    macro=dict(gender=1.0, age=0.755, weight=0.64, muscle=0.45, race=dict(caucasian=0.9, african=0.05, asian=0.05)),
    targets={'nose-scale-depth-incr': 0.35, 'nose-width3-incr': 0.3, 'nose-point-down': 0.3, 'head-square': 0.25, 'chin-jaw-drop-incr': 0.25,
             'neck-double-incr': 0.35, 'l-eye-bag-incr': 0.4, 'r-eye-bag-incr': 0.45, 'mouth-angles-down': 0.25, 'mouth-upperlip-volume-decr': 0.3,
             'l-ear-scale-incr': 0.3, 'r-ear-scale-incr': 0.3, 'eyebrows-trans-down': 0.3, 'stomach-tone-decr': 0.5,
             'asym-nose-2-r': 0.3, 'asym-mouth-2-l': 0.3, 'asym-jaw-1-r': 0.3, 'asym-eye-5-l': 0.3, 'asym-cheek-1-r': 0.3,
             'eye-left-closure': 0.22, 'eye-right-closure': 0.2, 'eye-left-slit': 0.2, 'eye-right-slit': 0.2},
    skin=('middleage_caucasian_male', 'old_caucasian_male', 0.5), skin_tint=(0.92, 0.88, 0.84), eyes='brown', brows='eyebrow001', lashes='eyelashes01', 
    shoes=dict(sole=(0.026, 0.011), heel_block=True, lip=0.003, toe=0.036, instep=0.058, heel=0.062, round=0.45, laces=4, bar=0.0018, colour=(0.10, 0.055, 0.03),
               sole_colour=(0.03, 0.025, 0.02), lace_colour=(0.06, 0.035, 0.02), sock_colour=(0.04, 0.045, 0.06), rough=0.35),
    gaze=(3, -6),
    hair=dict(line='receding', pole=(0, 0.45, 0.89), thick=0.006, lump=0.2, fringe_len=0.5, fringe_step=3.5, locks=90, lock_len=0.45, colour=(0.10, 0.10, 0.105), light=(0.42, 0.42, 0.43),
              grey=0.45, grey_colour=(0.6, 0.6, 0.61), rough=0.6, bump=3.5, seed=5),
    clothes=[
        dict(name='shirt', kind='top', hem=0.57, sleeve=0.03, ease=0.008, arm=[(0, 0.05)], drape=0.6, neck_drop=0.0,
             skinned=True,   # tucked in; sleeveless inside the jacket
             collar=(0.03, 0.042, 0.5),
             tris=1200, fabric=dict(colour=(0.50, 0.58, 0.68), weave=1500, fleck=0.1, stitch_show=0.4, rough=0.8)),
        dict(name='chinos', kind='trousers', waist=0.60, ease=0.014, leg=[(0.03, 0.074), (0.285, 0.082), (0.46, 0.108)],
             longer=0.075, cloth=TWILL, pin={'waist': 1.0}, tris=3000,
             fabric=dict(colour=(0.33, 0.28, 0.20), weave=1100, fleck=0.15, stitch_show=0.5, rough=0.85)),
        dict(name='jacket', kind='top', hem=0.50, sleeve=0.99, ease=0.026, arm=[(0, 0.078), (0.5, 0.07), (1.0, 0.056)], drape=0.8, neck_drop=0.03,
             open=(0.05, 0.08), cloth=CANVAS, pin={'neck': 1.0}, over=['shirt', 'chinos'], tris=4000, self=True,
             fabric=dict(colour=(0.035, 0.045, 0.07), weave=800, fleck=0.2, stitch_show=0.5, rough=0.8)),
    ],
    pose={
        'hips': [('z', -5), ('x', 2)], 'spine1': [('x', 2)], 'spine2': [('z', 5), ('x', 2)], 'chest': [('z', 6), ('x', 2)],
        'neck': [('x', 4), ('z', -4)], 'head': [('x', -2), ('z', -8), ('y', 2)],
        'thigh.L': [('x', -24), ('y', 2)], 'shin.L': [('x', 7)],
        'thigh.R': [('x', 15), ('y', -2)], 'shin.R': [('x', 30)],
        'upper_arm.R': [('x', -20), ('y', 5)], 'forearm.R': [('x', -28)],
        'upper_arm.L': [('x', 20), ('y', -6)], 'forearm.L': [('x', -12)],
        'curl.R': {'thumb': (5, 10, 10), 'index': (25, 32, 20), 'middle': (30, 36, 22), 'ring': (34, 38, 24), 'pinky': (38, 40, 26)},
        'curl.L': {'thumb': (5, 10, 10), 'index': (20, 28, 18), 'middle': (26, 32, 20), 'ring': (30, 34, 22), 'pinky': (34, 36, 24)},
        'world': {'foot.L': [('x', -14), ('z', 4)], 'toe.L': [('x', -10), ('z', 4)], 'foot.R': [('x', 42), ('z', -6)], 'toe.R': [('x', 2), ('z', -6)]},
    },
)
CAST = {'woman': WOMAN, 'man': MAN}
