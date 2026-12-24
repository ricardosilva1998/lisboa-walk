# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""People's own test render: tools/render.py itself (same light, colour, lock), plus one extra .blend of people.
blender -b --factory-startup -P parts/people/render.py -- --out x.png [--people parts/people/people.blend] [--parts calcada] --pos=x,y,z --look=x,y,z --mm 50 [--ev 1]
--parts defaults to none (plain ground). People are not part of the street model yet, so they never live in a part.blend."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
argv = sys.argv[sys.argv.index('--') + 1:]
people = ROOT / 'parts/people/people.blend'
if '--people' in argv: i = argv.index('--people'); people = pathlib.Path(argv[i + 1]).resolve(); del argv[i:i + 2]
if not any(a.startswith('--parts') for a in argv): argv += ['--parts', '']
sys.argv = sys.argv[:sys.argv.index('--') + 1] + argv
src = (ROOT / 'tools/render.py').read_text()
hook = "loaded = {b.parent.name for b in blends}"
assert src.count(hook) == 1, 'tools/render.py changed: fix the hook in parts/people/render.py'
src = src.replace(hook, f"blends.append(pathlib.Path({str(people)!r})); " + hook)
exec(compile(src, str(ROOT / 'tools/render.py'), 'exec'), {'__name__': '__main__', '__file__': str(ROOT / 'tools/render.py')})
