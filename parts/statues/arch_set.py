# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Makes a numbered set of the arch's figures for parts/arch: the accepted cache/arch_<name>[_far]_new.npz under their plain names, each a little lighter so that it stands in the tone of the stone round it.
python3.13 parts/statues/arch_set.py 2   -> parts/statues/cache/arch_set_2/ ; never write into a set that was handed over: take the next number. Then: cache/arch_check.py <folder>"""
import pathlib, sys
import numpy as np
C = pathlib.Path(__file__).resolve().parent / 'cache'
LIGHT = dict(glory=1.42, valour=1.05, genius=1.10, river_e=1.28)      # linear; reviewer of the arch, 23 December: figure against nearby stone .63 (photos .94) for Glory, .54 (.69) for the right river god, the left one right as it is; set 2 had 1.30 for Valour and Genius: too light beside Glory
def lighter(c, k):
    x = c / 255.; x = np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4) * k; x = np.minimum(x, .80 + .1 * np.tanh((x - .80) / .1)) if k > 1 else x; return np.clip(np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055) * 255 + .5, 0, 255).astype('u1')
if __name__ == '__main__':
    assert abs(int(lighter(np.array([188.]), 1)[0]) - 188) <= 1 and 214 <= lighter(np.array([188.]), 1.42)[0] <= 220
    out = C / f'arch_set_{int(sys.argv[1])}'; out.mkdir()      # fails when the set is already there
    for p in sorted(C.glob('arch_*_new.npz')):
        z = dict(np.load(p)); n = p.stem[5:-4]; z['col'] = lighter(z['col'].astype(float), LIGHT.get(n.removesuffix('_far'), 1.)); np.savez_compressed(out / f'arch_{n}.npz', **z); print(n, len(z['f']))
