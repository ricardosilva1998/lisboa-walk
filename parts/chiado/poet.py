# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The bronze of the poet Chiado, made by the statues session (parts/statues, 23 December) -> glb/poet.glb, glb/poet_light.glb (with a plain pedestal). No Blender. The pedestal in full: monuments.py, chiado_statue.
uv run -q --with numpy python parts/chiado/poet.py      after a new line from them; shape and pictures belong together, never mix old and new files"""
import math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; PARTS = HERE.parent; sys.path.insert(0, str(PARTS / 'bairro_alto')); sys.dont_write_bytecode = True
import glb
S = PARTS / 'statues'; AT, TURN = (-349.5, -271.4, 32.24), math.radians(174)      # top of the stone; monuments.py CHIADO
def place(v): c, s = math.cos(TURN), math.sin(TURN); return np.c_[v[:, 0]*c - v[:, 1]*s + AT[0], v[:, 0]*s + v[:, 1]*c + AT[1], v[:, 2] + AT[2]]
def pedestal():      # outline of monuments.py b_chiado_statue(), six steps, without mouldings
    prof = [(1.02, 29.95), (1.02, 30.54), (.88, 30.54), (.76, 30.75), (.68, 30.75), (.68, 31.5), (.94, 31.75), (.94, 31.9), (.68, 32.13), (.66, 32.24)]; a = math.radians(84); T = []
    ring = lambda r, z: [(x*math.cos(a) - y*math.sin(a) + AT[0], x*math.sin(a) + y*math.cos(a) + AT[1], z) for x, y in ((r, -r*1.08), (r, r*1.08), (-r, r*1.08), (-r, -r*1.08))]
    for p, q in zip(prof, prof[1:]):
        A, B = ring(*p), ring(*q)
        for i in range(4): j = (i + 1) % 4; T += [(A[i], A[j], B[j]), (A[i], B[j], B[i])]
    top = ring(*prof[-1]); return np.array(T + [(top[0], top[1], top[2]), (top[0], top[2], top[3])])
glb.TEX.update(poet_b=S / 'tex/poet.webp', poet_n=S / 'tex/poet_n.webp', poet_orm=S / 'tex/poet_orm.webp')
d = np.load(S / 'cache/poet.npz'); g = glb.Glb(); T = place(d['v'].astype(float))[d['f']]; n = g.mesh('chiado_poet', T, 1., 'chiado_poet', 1., d['uv'].astype(float)*[1, -1] + [0, 1], 'poet', crease=-2)      # -2: round everywhere, the relief picture was made on that
m = g.J['materials'][-1]; m['pbrMetallicRoughness'] |= dict(metallicFactor=1., metallicRoughnessTexture=dict(index=g.picture('poet_orm'))); m['occlusionTexture'] = dict(index=g.picture('poet_orm')); assert n <= 12000; g.save(HERE / 'glb/poet.glb')
d = np.load(S / 'cache/poet_far.npz'); g = glb.Glb(); far = g.mesh('poet_light', place(d['v'].astype(float))[d['f']], (d['col'][d['f']]/255.)**2.2, 'chiado_poet_far', .5, crease=-2); g.mesh('poet_light_stone', pedestal(), (.50, .47, .40), 'chiado_poet_stone', .9); g.save(HERE / 'glb/poet_light.glb')
print('triangles', n, far, 'kB', [round((HERE / f'glb/{f}.glb').stat().st_size/1e3) for f in ('poet', 'poet_light')])
