# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The statues session's pieces for this zone (parts/statues/cache, delivered 23 December) as one file -> statues.glb, each at zero with its front along +x; near.js puts them in place.
uv run -q --with numpy --with pillow --with scipy python parts/sao_roque/statues.py"""
import pathlib, shutil, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; S = HERE.parent / 'statues'; sys.path.insert(0, str(HERE.parent / 'bica')); sys.dont_write_bytecode = True
import glb
KEEP = HERE / 'data/statues'; KEEP.mkdir(exist_ok=True); glb.TEX = KEEP; g = glb.Glb(); n = 0
for name, file, mat, rough, metal in (('seller', 'seller', 'sr_bronze', .5, .5), ('priest', 'priest', 'sr_bronze', .5, .5), ('priest_stone', 'priest_stone', 'sr_pink', .8, 0), ('poet', 'bust_garden_poet', 'sr_marble', .7, 0), ('seafarer', 'bust_garden_seafarer', 'sr_marble', .7, 0), ('arms', 'crest_roque', 'sr_arms', .85, 0)):
    if (S / f'cache/{file}.npz').exists(): shutil.copyfile(S / f'cache/{file}.npz', KEEP / f'{file}.npz')      # our own copy: theirs is a cache folder
    d = np.load(KEEP / f'{file}.npz'); f, v = d['f'], d['v'].astype(float) * 100      # in centimetres: the writer melts corners that are 0.01 apart
    q, i = np.unique(np.round(v[f].reshape(-1, 3), 2), axis=0, return_inverse=True); i = i.reshape(-1, 3); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); a = np.zeros((len(q), 3)); [np.add.at(a, i[:, k], c) for k in range(3)]
    ok = (np.linalg.norm(a, axis=1) > 1e-6)[i].all(1); print(name, 'left out, two faces back to back:', (~ok).sum()); f, uv = f[ok], d['uv'].astype(float)[ok] if 'uv' in d.files else None
    kw = dict(uv=uv, tex='arms') if name == 'arms' else {}
    if kw:
        for a, b in (('', '_b'), ('_n', '_n')): shutil.copyfile(S / f'tex/{file}{a}.webp', KEEP / f'arms{b}.webp') if (S / f'tex/{file}{a}.webp').exists() else None
    n += g.mesh('statue_' + name, v[f], d['col'].astype(float)[f] if 'col' in d.files else (1, 1, 1), mat, rough, smooth=True, **kw); g.J['nodes'][-1]['scale'] = [.01] * 3; g.J['materials'][-1]['pbrMetallicRoughness']['metallicFactor'] = metal
    print(name, len(f), 'box', (v.min(0) / 100).round(2), (v.max(0) / 100).round(2))
g.save(HERE / 'statues.glb'); print(n, 'triangles', (HERE / 'statues.glb').stat().st_size // 1000, 'kB')
