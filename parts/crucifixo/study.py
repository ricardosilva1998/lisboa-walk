# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map, laser and simple city round Rua do Crucifixo, cut once -> data/osm.json, cache/scan.npz, cache/city.npz.
python3 tools/slot.py uv run -q --with rasterio --with pyproj --with numpy --with shapely python parts/crucifixo/study.py"""
import json, pathlib, runpy, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]
src = (R / 'parts/alfama/study.py').read_text().replace('X0, X1, Y0, Y1, STEP = 240, 800, -700, -300, .5', 'X0, X1, Y0, Y1, STEP = -135, -25, -520, -235, .5')      # the same study, another box
assert '-135, -25' in src; g = dict(__file__=str(H / 'study.py'), __name__=__name__); exec(compile(src, 'alfama/study.py', 'exec'), g); globals().update({k: g[k] for k in ('X0', 'X1', 'Y0', 'Y1', 'STEP', 'scan', 'at')}); HERE, ROOT = H, R
CITY = H / 'cache/r34'; CITY.mkdir(parents=True, exist_ok=True)      # where parts/alfama/simple.py finds the simple city: the folder with our link `far`. Another city: change the name below
if not (CITY / 'far').is_symlink(): (CITY / 'far').symlink_to(R / 'far/cache/next/far-2200')
