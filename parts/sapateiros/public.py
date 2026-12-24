# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part_public.glb: part.glb without the brand_ objects, for the online version. Runs after every export; the work is done by east's script (imported, not changed)."""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'east')); sys.dont_write_bytecode = True
import east_public; from east_public import public
import importlib.util, re
spec = importlib.util.spec_from_file_location('south_public', HERE.parent / 'south/public.py'); south = importlib.util.module_from_spec(spec); spec.loader.exec_module(south)      # prune() only, on our own file
read = east_public.read
def with_images(f): j, d = read(f); [j.setdefault(k, []) for k in ('images', 'textures')]; return j, d      # flat colours have no pictures at all
east_public.read = south.read = with_images; south.NAMES = re.compile('merendinha|licorista|bacalhoeiro|adega|animat|tipico|condeixa|chineza|feira|brand', re.I)      # every real name in this street
SRC, DST = HERE / 'part.glb', HERE / 'part_public.glb'; assert HERE.name == 'sapateiros' and DST.resolve().is_relative_to(HERE), DST
if __name__ == '__main__': public(SRC, DST); south.prune(DST)
