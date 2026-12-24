# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Shapes that floor.py (plain Python) and plaza.py (Blender) share: ramps and stairs of the car park, bollards."""
RAMP = [(-213.74, -597.2), (-214.68, -601.25), (-214.93, -621.57), (-220.33, -621.5), (-220.07, -601.18), (-219.2, -597.2)]      # down to the car park, from the north
RAMP2 = [(-155.17, -544.7), (-155.52, -573.12), (-156.88, -576.26), (-160.06, -577.4), (-159.65, -544.7)]      # out of it, up to the north
WELLS = [(-176.5, -636.0, -167.0, -633.4), (-219.0, -584.2, -216.9, -579.8)]      # stairs of the car park
BOLLARDS = [(-176 - 3.0 * i, -643.75 + .0207 * 3 * i) for i in range(12)] + [(-176 - 3.0 * i, -637.7) for i in range(9)] + [(-204.6, -616 - 3 * i) for i in range(6)] + [(-157.6, -590.2), (-155.6, -590.2), (-153.6, -590.2), (-157.6, -637.4), (-155.6, -637.4), (-153.6, -637.4)] + [(-104 - 3 * i, -638.7) for i in range(12)]
