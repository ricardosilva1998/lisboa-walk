# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""part_public.glb: part.glb without the brand_ objects, for the online version; the work is done by the scripts of Rua dos Sapateiros, south and east (imported, not changed)."""
import importlib.util, pathlib, re, sys
sys.dont_write_bytecode = True; HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent / 'east'))
spec = importlib.util.spec_from_file_location('sap_public', HERE.parent / 'sapateiros/public.py'); sap = importlib.util.module_from_spec(spec); spec.loader.exec_module(sap)
sap.south.NAMES = re.compile('alehop|ale.hop|lifthotel|tempo|nata|normal|chineza|guimar|amalia|vogue|castro|rossioplaza|feira|brand', re.I)          # every real name in this street
SRC, DST = HERE / 'part.glb', HERE / 'part_public.glb'; assert HERE.name == 'aurea' and DST.resolve().is_relative_to(HERE), DST
if __name__ == '__main__': sap.public(SRC, DST); sap.south.prune(DST)
