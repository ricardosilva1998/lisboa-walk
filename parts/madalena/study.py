# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map, laser and simple city round Rua da Madalena, cut once -> data/osm.json, cache/scan.npz, cache/city.npz.
python3 tools/slot.py uv run -q --with rasterio --with pyproj --with numpy --with shapely python parts/madalena/study.py"""
import json, pathlib, runpy, sys
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]
src = (R / 'parts/alfama/study.py').read_text().replace('X0, X1, Y0, Y1, STEP = 240, 800, -700, -300, .5', 'X0, X1, Y0, Y1, STEP = 185, 290, -670, -70, .5')      # the same study, another box
assert '185, 290' in src; g = dict(__file__=str(H / 'study.py'), __name__=__name__); exec(compile(src, 'alfama/study.py', 'exec'), g); globals().update({k: g[k] for k in ('X0', 'X1', 'Y0', 'Y1', 'STEP', 'scan', 'at')}); HERE, ROOT, CITY = H, R, R      # CITY: our ground comes from the project's own simple city, not from Alfama's frozen one
