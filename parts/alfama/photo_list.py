# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""data/photos.md: every photo we have looked at, with author and licence, from docs/city/photos/alfama-castle.json."""
import json, pathlib, re
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]; L = json.loads((R / 'docs/city/photos/alfama-castle.json').read_text()); rows = []
for f in sorted((R / 'reference/refs/alfama').glob('alfama-castle-*.jpg'), key=lambda f: int(f.stem.split('-')[-1])): n = int(f.stem.split('-')[-1]); p = L[n]; rows.append(f"| {n} | {p[0].removeprefix('File:')[:70]} | {p[3]} | {p[2]} | {p[1][:10]} |")
(H / 'data/photos.md').write_text('# Photos looked at (nothing copied from them), folder `reference/refs/alfama/`\n\n| n | file on Wikimedia Commons | author | licence | date |\n|---|---|---|---|---|\n' + '\n'.join(rows) + '\n'); print(len(rows), rows[20], rows[-1])
