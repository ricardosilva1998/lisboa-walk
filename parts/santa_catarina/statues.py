# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The near Adamastor of the statues session (parts/statues/cache, 23 December) as one file -> adamastor.glb, in its own frame; near.js puts it at ADAMASTOR. After the model of parts/sao_roque/statues.py.
uv run -q --with numpy --with pillow --with scipy python parts/santa_catarina/statues.py"""
import pathlib, shutil, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; S = HERE.parent / 'statues'; sys.path.insert(0, str(HERE.parent / 'bica')); sys.dont_write_bytecode = True
import glb
KEEP = HERE / 'data/adamastor'; KEEP.mkdir(exist_ok=True); glb.TEX = KEEP; g = glb.Glb(); n = 0
for name, rough, metal in (('stone', .92, 0), ('bronze', .5, .5), ('plate', .8, 0)):
    file = f'adamastor_{name}'
    for a, b in ((f'cache/{file}.npz', f'{name}.npz'), (f'tex/{file}.webp', f'{name}_b.webp'), (f'tex/{file}_n.webp', f'{name}_n.webp')):
        if (S / a).exists(): shutil.copyfile(S / a, KEEP / b)      # our own copy: theirs is a cache folder
    d = np.load(KEEP / f'{name}.npz'); f, v, uv = d['f'], d['v'].astype(float) * 100, d['uv'].astype(float)      # in centimetres: the writer melts corners that are 0.01 apart
    uv[..., 1] = 1 - uv[..., 1]      # their pictures count v from the bottom, glTF from the top: before, a third of the stone showed the empty filling (review, 24 December)
    q, i = np.unique(np.round(v[f].reshape(-1, 3), 2), axis=0, return_inverse=True); i = i.reshape(-1, 3); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); a = np.zeros((len(q), 3)); [np.add.at(a, i[:, k], c) for k in range(3)]
    ok = (np.linalg.norm(a, axis=1) > 1e-6)[i].all(1); print(name, 'left out, two faces back to back:', (~ok).sum()); f, uv = f[ok], uv[ok]
    n += g.mesh('adamastor_' + name, v[f], (1, 1, 1), 'sc_adamastor_' + name, rough, smooth=name != 'plate', uv=uv, tex=name); g.J['nodes'][-1]['scale'] = [.01] * 3; g.J['materials'][-1]['pbrMetallicRoughness']['metallicFactor'] = metal
g.save(HERE / 'adamastor.glb'); print(n, 'triangles', (HERE / 'adamastor.glb').stat().st_size // 1000, 'kB')
