# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The square's tree kinds, one of each on the origin, 9 m high -> trees.glb (nodes <kind>, <kind>_far; near.js sets the copies). Made with parts/trees_lamps/zone_trees.py; three kinds of ours: tipuana, pagoda tree, narrow pear.
uv run -q --with numpy --with pillow --with rasterio --with pyproj python parts/saldanha/trees.py"""
import importlib.util, pathlib, sys
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; s = importlib.util.spec_from_file_location('zone_trees', HERE.parent / 'trees_lamps/zone_trees.py'); Z = importlib.util.module_from_spec(s); s.loader.exec_module(Z)
Z.KINDS |= dict(tipuana=(300, (1.15, 1.7), 4.7, 3.6, 2.4, (.300, .430, .095)), pagoda=(290, (.95, 1.4), 3.9, 2.8, 2.2, (.215, .380, .100)), pear=(260, (.75, 1.1), 2.0, 1.9, 1.7, (.225, .400, .085)))
Z.listed = lambda zone: [(0., 0., 0., 9., k) for k in ('tipuana', 'jacaranda', 'pear', 'plane', 'pagoda', 'lime')]; Z.OUT = HERE / 'cache'; Z.build('saldanha', {}); (HERE / 'cache/trees_saldanha.glb').replace(HERE / 'trees.glb'); print((HERE / 'trees.glb').stat().st_size // 1000, 'KB')
