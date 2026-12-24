# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""blender -b --factory-startup -P parts/vehicles/build.py -- [--only hatch,tuk] [--stage hatch@x,y,heading tuk@...] [--lod 0] [--draft]
Writes out/<vehicle>.glb and stage/part.blend. Textures: tex.py (runs by itself when tex/ is empty; -- --textures remakes them)."""
import argparse, math, pathlib, subprocess, sys
import bpy
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
a = argparse.ArgumentParser(); a.add_argument('--only', default='hatch,tuk'); a.add_argument('--stage', nargs='*', default=[]); a.add_argument('--lod', type=int, default=0); a.add_argument('--draft', action='store_true', help='one level, stage only'); a.add_argument('--textures', action='store_true')
o = a.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
if o.textures or not (HERE / 'tex').exists(): subprocess.run(['uv', 'run', '-q', '--with', 'numpy', '--with', 'pillow', 'python', str(HERE / 'tex.py')], check=True)
bpy.ops.wm.read_factory_settings(use_empty=True); import kit
kit.vehicles(o)
