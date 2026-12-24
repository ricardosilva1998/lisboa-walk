# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/pombal/pack.py. Meshopt, by the tool of the King José; the page needs the decoder."""
import pathlib
here = pathlib.Path(__file__).resolve().parent; s = (here.parent / 'king_jose/pack.py').read_text().replace("(HERE / 'part.glb', HERE / 'figures.glb')", "[f for f in (HERE / 'top.glb', HERE / 'groups.glb') if f.exists()]").replace('12.5', '8'); exec(compile(s, str(here / 'pack.py'), 'exec'), {'__file__': str(here / 'pack.py')})
