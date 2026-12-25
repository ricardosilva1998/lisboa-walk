# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Miradouro da Graça with the builder of parts/arte_antiga (stand.py, area.py): only the box is ours.
parts/alcantara/run.sh ../graca/make.py area | stand"""
import pathlib, runpy, shutil, sys
P = pathlib.Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'arte_antiga'), str(P / 'alcantara'), str(P.parent / 'tools')]
import area
area.BOX['graca'] = (660, -110, 960, 240)
if __name__ == '__main__':
    what = sys.argv[1]; sys.argv = [what, 'graca', *sys.argv[2:]]; src = (P / 'arte_antiga' / f'{what}.py')
    if what == 'area': text = src.read_text().replace('BOX = dict(', 'BOX = dict(graca=(660, -110, 960, 240), ', 1); exec(compile(text, str(src), 'exec'), {'__name__': '__main__', '__file__': str(src)})      # as a program it makes its own BOX
    else:
        import glb; mix = P / 'graca/cache/tex'; mix.mkdir(exist_ok=True); [shutil.copy(f, mix / f.name) for d in (P / 'alcantara/tex', P / 'graca/tex') for f in d.glob('*.webp')]; glb.TEX = mix; own = glb.Glb.picture; glb.Glb.picture = lambda self, f: own(self, {'diamond_n': 'paving_n', 'bands_n': 'paving_n', 'ashlar_n': 'plaster_n'}.get(f, f))      # one relief for all three pavings; their pictures and ours; everything ends up inside the glb
        runpy.run_path(str(src), run_name='__main__')
