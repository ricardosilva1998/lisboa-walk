# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/memorial/pack.py. Meshopt, by the tool of the King José, at most 4 MB; the page needs the decoder."""
import pathlib
here = pathlib.Path(__file__).resolve().parent; s = (here.parent / 'king_jose/pack.py').read_text().replace("(HERE / 'part.glb', HERE / 'figures.glb')", "[HERE / 'memorial.glb']").replace('12.5', '4'); exec(compile(s, str(here / 'pack.py'), 'exec'), {'__file__': str(here / 'pack.py')})
