# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of Santa Apolónia from the city's CC0 layers and the laser scan: parts/saldanha/plan.py with our box.
uv run -q --with numpy --with rasterio --with pyproj --with pillow python parts/santa_apolonia/plan.py      -> data/city.json, shots/01-plan.jpg"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'saldanha')); sys.dont_write_bytecode = True
import plan
plan.HERE, plan.SUFFIX = HERE, ''; plan.X0, plan.X1, plan.Y0, plan.Y1 = 880, 1900, -800, 60
if __name__ == '__main__': plan.main()
