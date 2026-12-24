# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""After build.py: python3 parts/eca/tools/pack.py <part>. Meshopt, by the tool of the King José; the page needs the decoder."""
import pathlib, sys
k = pathlib.Path(__file__).resolve().parents[2] / 'king_jose/pack.py'; f = k.parents[1] / sys.argv[1] / 'part.glb'; s = k.read_text().replace("(HERE / 'part.glb', HERE / 'figures.glb')", f"[pathlib.Path({str(f)!r})]").replace('12.5', '4.5'); exec(compile(s, str(k), 'exec'), {'__file__': str(k)})
