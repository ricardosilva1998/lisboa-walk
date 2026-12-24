# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Map, laser and simple city round Rua Nova do Almada, cut once -> data/osm.json, cache/scan.npz, cache/city.npz (local files only).
python3 tools/slot.py uv run -q --with rasterio --with pyproj --with numpy --with shapely python parts/nova_do_almada/study.py"""
import pathlib
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]
src = (R / 'parts/alfama/study.py').read_text().replace('X0, X1, Y0, Y1, STEP = 240, 800, -700, -300, .5', 'X0, X1, Y0, Y1, STEP = -170, -60, -560, -280, .5')
assert '-170, -60' in src; exec(compile(src, 'alfama/study.py', 'exec'), globals())      # in our own names, so parts/alfama/simple.py can import X0.. from here
