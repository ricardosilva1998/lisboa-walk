# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""First sample: the straight quay with its promenade, 50 m furnished -> sample.glb, data/sample_trees.json.     ./run.sh sample.py"""
import json
import numpy as np
from study import HERE
import kit, quay, things
L = quay.edge(); m = quay.quay(L); quay.promenade(m, L, 0, L.L, text_at=6., inner=18.)
quay.strip(m, L, 'path', 0, L.L, np.linspace(18, 60, 8), -.02, lambda x, y, o: np.array((.75, .74, .72))*(.75 + .45*quay.cloud(x, y, 61))[..., None], 3)
t = things.furnish(m, L, 60, 300); (HERE / 'data/sample_trees.json').write_text(json.dumps(np.round(t, 2).tolist())); kit.write('sample.glb', dict(sample=m), prefix='santos_')
