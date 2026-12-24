# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What tex.py and common.py both know about the pictures in tex/."""
SIZE = dict(soil=2., paint=3., render=2., resin=1., painted=1.28, brick=1.44, glaze=2.4, slabs=4.8, lime=3.2, stone=3., river=2.6, paving=3., rooftile=3.44, grass=1.6, marble=3.)              # metres per picture
GAIN = dict(brick=1.65, stone=1.4, rooftile=1.65, paving=1.2, river=1.2)              # a tint cannot go above 1 in a glb, so tex.py saves these pictures that much brighter; look() takes it off again
