# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One man from his fine shape to a light mesh with a picture sheet, by the tools of the King José and Pombal: SLOT_HERE=1 python3 tools/slot.py blender -b --factory-startup -P parts/arch_men/sculpt.py -- ww -> cache/ww.npz"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True
_s = importlib.util.spec_from_file_location('pombal_sculpt', HERE.parent / 'pombal/sculpt.py'); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); sys.path.insert(0, str(HERE)); sys.modules.pop('model', None)
FROM = dict(ww=('model', 'man_ww', .011, 10000, 1024), w=('model', 'man_w', .012, 10000, 1024), e=('model', 'man_e', .012, 10000, 1024), ee=('model', 'man_ee', .011, 10000, 1024))
Q.FROM = FROM; Q.K.HERE = HERE; Q.K.PIECES = {k: v[2:] for k, v in FROM.items()}
if __name__ == '__main__': Q.K.run(sys.argv[sys.argv.index('--') + 1])
