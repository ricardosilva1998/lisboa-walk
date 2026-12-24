# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""tools/zonecheck.py for our zone, its browser part on the copy of the walk named in ROOT (zone.mjs).   ROOT=parts/santa_apolonia/cache/root STEPS=seams,ways python3 parts/santa_apolonia/zone.py --with vehicles"""
import pathlib, sys
f = pathlib.Path(__file__).resolve().parents[2] / 'tools/zonecheck.py'; s = f.read_text(); a = "'node', 'tools/zonecheck.mjs', '--place'"; assert s.count(a) == 1, 'zonecheck.py has changed'
sys.argv = [str(f), 'santa_apolonia', *sys.argv[1:]]; exec(compile(s.replace(a, "'node', 'parts/santa_apolonia/zone.mjs', '--place'"), str(f), 'exec'), {'__name__': '__main__', '__file__': str(f)})
