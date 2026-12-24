# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""tools/render.py for the trial in cache/trial/ (build.py -- ... tex@trial blend@trial): same light, same arguments, part.blend stays untouched.
python3 tools/slot.py blender -b --factory-startup -P parts/monument/look.py -- --out x.png --pos x,y,z --look x,y,z --mm 43"""
import pathlib
P = pathlib.Path(__file__).resolve().parents[2] / 'tools/render.py'; src = P.read_text(); a = "ROOT / 'parts' / p / 'part.blend'"; assert a in src, 'tools/render.py has changed'
import sys; sys.argv += ['--parts', 'monument']
src = src.replace(a, "ROOT / 'parts' / p / 'cache/trial/part.blend'").replace('b.parent.name for b', 'b.parents[2].name for b'); exec(compile(src, str(P), 'exec'), {'__file__': str(P), '__name__': '__main__'})
