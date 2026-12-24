# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""What far.stand takes away under each landmark and finished place: data/hide.json, "stands" -> data/stands.json. build.py calls it; alone it takes seconds and changes no tile.
uv run -q --with numpy --with "shapely>=2.1" python far/stands.py"""

import json
import numpy as np, shapely
from osm import HERE, landmarks, load, number


def stands(T, L, A):
    marks = {}
    for k, v in landmarks().items():
        piers_ = [shapely.get_coordinates(L[i].buffer((number(T[i], "width") or 3) / 2 + 0.4, cap_style="square")).tolist() for i in v["piers"] if i in L]
        q = {"ground": v["ground"] + piers_, "houses": v["houses"], "ids": v["ids"]}
        q = {n: [[[round(c, 1) for c in p] for p in o] for o in a] if n != "ids" else a for n, a in q.items()}
        around = np.array([p for o in q["ground"] + q["houses"] for p in o] or [(0, 0)])
        q["box"] = [*around.min(0), *around.max(0)]
        for i in q["ids"]:
            if i in A:
                x0, y0, x1, y1 = A[i][1].bounds
                one = [x0, y0, x1, y1]
                q["box"] = one if q["box"][0] == q["box"][2] else [min(a, b) if n < 2 else max(a, b) for n, (a, b) in enumerate(zip(q["box"], one))]
        q["box"] = [round(float(v)) for v in q["box"]]
        q["trees"] = v["trees"]
        marks[k] = q
    (HERE / "data/stands.json").write_text(json.dumps(marks, separators=(",", ":")))


if __name__ == "__main__":
    nodes, P, refs, T, L, A = load()
    stands(T, L, A)
