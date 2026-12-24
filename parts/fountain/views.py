# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Several test pictures in one Blender job, each made by tools/render.py: blender -b --factory-startup -P parts/fountain/views.py -- <views.json> [name,name]
views.json: {"parts": "fountain/cache/trial_x", "out": "parts/fountain/cache/<folder>", "res": "900x700", "seconds": 20, "views": {"name": ["x,y,z", "x,y,z", mm, ev]}}; paths from the project root."""
import gc, json, pathlib, runpy, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; a = sys.argv[sys.argv.index('--') + 1:]; c = json.loads((ROOT / a[0]).read_text()); only = [*dict.fromkeys(a[1].split(',') + c.get('also', []))] if a[1:] else c['views']
(ROOT / c['out']).mkdir(parents=True, exist_ok=True)
for name in only:
    pos, look, mm, ev = c['views'][name]
    sys.argv = ['blender', '--', '--out', str(ROOT / c['out'] / f'{name}.png'), '--parts', c['parts'], f'--pos={pos}', f'--look={look}', '--mm', str(mm), '--ev', str(ev), '--res', c.get('res', '900x700'), '--samples', '64', '--seconds', str(c.get('seconds', 20))]
    runpy.run_path(str(ROOT / 'tools/render.py'), run_name='__main__'); gc.collect()      # its file lock goes with its variables: without this the next picture waits for ever
