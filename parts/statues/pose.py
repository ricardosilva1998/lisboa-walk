# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Poses the pool figures in Blender and freezes their skin for quick.py (cache/skin<sex>.npz), so that a change of pose, grip or face shaping can be seen in the clay
preview before a build. No mesh, no bake, no pictures; writes no game file. From the project root:
python3 parts/statues/q.py first && python3 tools/slot.py blender -b --factory-startup -P parts/statues/pose.py -- triton[,mermaid]"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
import figures
for n in sys.argv[sys.argv.index('--') + 1].split(','): figures.pool_figure(.008, dict(triton=0, mermaid=1)[n]); print('POSED', n, flush=True)
