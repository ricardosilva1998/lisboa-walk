# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Ground and plain house shells of the lanes without Blender: cache/floors.npz, cache/shell.npz -> near.glb, floor.glb.   $U parts/alfama_core/ground.py [folder for a trial]
Same names, colours and pictures as parts/alfama/build.py --place alfama_core made; part.blend (for Blender pictures) still comes from there."""
import pathlib, subprocess, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
from glb import Glb, noise
A, SQ = HERE.parent / 'alfama/tex', HERE.parent / 'calcada_square/tex'
KIND = dict(sett='sett', cubes='calcada', kerb='calcada', skirt='calcada', yard='loose', soil='grass', step='steps')
TINT = dict(sett=(1, 1, 1), cubes=(1, 1, 1), kerb=(.92, .9, .86), yard=(.62, .60, .57), soil=(.13, .10, .08), step=(.93, .91, .87), skirt=(.74, .67, .57))      # skirt: rough old stone, as the town wall in photos 362 and 384
LOOK = dict(sett=(.125, .125, .13), cubes=(.40, .385, .355), kerb=(.40, .385, .355), yard=(.26, .23, .19), soil=(.10, .085, .055), step=(.42, .40, .37))      # from afar one colour per kind; skirts are not seen there
own = lambda k: (A / f'{k}_c.webp', A / f'{k}_n.webp'); sq = lambda k: (SQ / f'{k}_color.webp', SQ / f'{k}_normal.webp'); soil = (HERE.parent / 'castle/tex/gravel.webp', HERE.parent / 'castle/tex/gravel_n.webp')
LOOKS = dict(sett=('sett', own('sett'), .62), cubes=('cubes', own('cubes'), .72), kerb=('kerb', sq('kerb'), .75), skirt=('blocks', own('blocks'), .85), step=('lioz', sq('lioz'), .7), yard=('soil', soil, .95), soil=('soil', soil, .95))
def main(out):
    F, S = (np.load(HERE / f'cache/{n}.npz') for n in ('floors', 'shell')); T, K, U = F['T'].astype(float), F['M'].astype(object), F['uv'].astype(float); K = K.astype(str); near, far, n = Glb(), Glb(), [0, 0]
    y = np.flatnonzero(K == 'yard'); road = T[K == 'sett'][:, :, :2].reshape(-1, 2)      # pavement, not sand, within 14 m of a street
    if len(road): from scipy.spatial import cKDTree; K[y[cKDTree(road).query(T[y][:, :, :2].reshape(-1, 2))[0].reshape(-1, 3).min(1) < 14]] = 'cubes'
    for k in np.unique(K):
        m = K == k; t = T[m]; q = t[:, :, :2].reshape(-1, 2); name, tex, rough = LOOKS[k]; tint = np.array(TINT[k])*np.clip(1 + .10*noise(q, 9, 3) + .09*noise(q, 2.6, 4), 0, 2)[:, None]; uv = U[m]*(1.2/3.2 if k == 'skirt' else 1); uv[..., 1] = 1 - uv[..., 1]
        n[0] += near.mesh(f'floor_{KIND[k]}_{k}', t, tint.reshape(-1, 3, 3), 'alfama_' + name, rough, uv, tex, smooth=k in ('sett', 'cubes', 'yard', 'soil'))
    shell = S['T'].astype(float), np.repeat(S['C'].astype(float)[:, None], 3, 1); n[0] += near.mesh('shell', *shell, 'alfama_shell', .9, double=True)
    for kind in sorted(set(KIND.values())):
        m = np.isin(K, [k for k in LOOK if KIND[k] == kind])
        if m.any(): n[1] += far.mesh('light_' + kind, T[m], np.repeat(np.array([LOOK[k] for k in K[m]])[:, None], 3, 1), 'alfama_floor_' + kind, .9, smooth=True, double=True)
    far.mesh('light_shell', *shell, 'alfama_shell', .9, double=True); near.save(out / 'near.glb.new'); raw, slim = out / 'floor_raw.glb', out / 'floor_slim.glb'; far.save(raw)
    subprocess.run([str(HERE.parents[1] / 'node_modules/.bin/gltf-transform'), 'simplify', str(raw), str(slim), '--ratio', '0', '--error', '.0001', '--lock-border', 'true'], check=True, stdout=subprocess.DEVNULL)      # flat neighbours joined, at most about 2 cm off
    raw.unlink(); slim.replace(out / 'floor.glb'); (out / 'near.glb.new').replace(out / 'near.glb'); print('near', n[0], 'triangles, floor before joining', n[1], *(f'{f} {(out / f).stat().st_size/1e6:.2f} MB' for f in ('near.glb', 'floor.glb')))
if __name__ == '__main__': o = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE; main(o)
