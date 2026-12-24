# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Builds this part: part.blend, part.glb; with --far the light version far.glb and floor.glb (exact ground for the feet).
python3 tools/slot.py blender -b --factory-startup -P parts/alecrim/build.py [-- --far] [-- --only street] [-- --shots]"""
import importlib, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from base import *
ALL = ['street', 'church', 'square', 'quintela', 'palace']
RADIUS = dict(lamp_post=.21, tram_pole=.18, bollard=.08, nettle=.18, pine=.3, washingtonia=.25); TREES = ('nettle', 'pine', 'washingtonia')
def walk(mods):
    """What one bumps into -> data/walk.json, form as in parts/cais_do_sodre/walk.py; the house rows bring their own walls."""
    S = json.loads((HERE / 'data/places.json').read_text()); W = [list(w) for m in mods for w in getattr(m, 'WALLS', [])]; P = [list(p) for m in mods for p in getattr(m, 'POSTS', [])]
    for k, r in RADIUS.items(): P += [[x, y, r * (s if k in TREES else 1), z - .3, z + (.93 if k == 'bollard' else 5.)] for x, y, z, w, s in S.get(k, [])]
    W, P = [[[round(float(q), 2) for q in w] for w in l] for l in (W, P)]; assert np.isfinite([q for l in (W, P) for w in l for q in w]).all()
    (HERE / 'data/walk.json').write_text(json.dumps(dict(walls=W, posts=P, trees={k: S[k] for k in TREES if k in S}), separators=(',', ':'))); print('WALK', len(W), 'walls', len(P), 'posts')
def main():
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None; b = Build(only or 'place'); mods = [importlib.import_module(n) for n in ([only] if only else ALL) if (HERE / f'{n}.py').exists()]
    for m in mods: m.pieces(b)
    n = b.save(HERE / 'cache' / only if only else HERE, 'far' if FAR else 'part')
    if not only and not FAR: walk(mods); import split; split.split()
    if '--shots' in sys.argv: import runpy; runpy.run_path(str(HERE / 'pictures.py'))['look'](None, HERE / 'shots')      # by path: other parts have a pictures.py too
    if FAR and not only: assert n <= 20000, f'light version too heavy: {n}'
if __name__ == '__main__': main()
