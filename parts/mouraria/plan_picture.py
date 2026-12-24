# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan of the place over the laser heights, by Alfama's plan_picture.py run on our data.   uv run -q --with numpy --with pillow python parts/mouraria/plan_picture.py [x0 x1 y0 y1 px_per_m out]"""
import importlib.util, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.argv[1:] = sys.argv[1:] or ['430', '690', '-50', '215', '6', str(HERE / 'shots/01-plan.png')]
exec(compile((HERE.parent / "alfama/plan_picture.py").read_text(), "plan_picture", "exec"))      # its "from study import *" finds ours first
