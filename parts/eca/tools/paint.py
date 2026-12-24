# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the bronzes, painted with numpy by the tools of the King José; no photo in them: zsh parts/arch_men/tools/py.sh parts/eca/tools/paint.py <part> [pieces] -> parts/<part>/tex/. Special places of a part: colour(P, name, points, normals) in its colours.py."""
import importlib.util, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.dont_write_bytecode = True; part = sys.argv[1]; HERE = ROOT / 'parts' / part
_s = importlib.util.spec_from_file_location('king_paint', ROOT / 'parts/king_jose/paint.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P); P.TEX, P.CACHE = HERE / 'tex', HERE / 'cache'; P.TEX.mkdir(exist_ok=True); sys.path.insert(0, str(HERE)); sys.modules.pop('model', None); import model, colours
P.shade = lambda s: P.edges(s) * (1 - .42 * (1 - s.ao)) * (1 - .22 * (1 - s.small)); P.figure_at = lambda name, s: colours.paint(P, name, s)
save_ = P.save; P.save = lambda name, a, q=88, half=False: save_(name, a, q - 8, half)
if __name__ == '__main__':
    for k in sys.argv[2:] or model.PIECES: P.figure(k)
