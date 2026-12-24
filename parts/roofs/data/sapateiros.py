# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Roofs of Rua dos Sapateiros: uv run -q --with numpy python parts/roofs/data/sapateiros.py -> sapateiros.json. Houses, wall lines and heights: parts/sapateiros/street.py. Slopes: its ridge heights (laser), not steeper than tiles hold."""
import json, pathlib, sys
here = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(here.parents[1] / "sapateiros"))
import street as S

REDS = dict(W1="9c6a58", W2="a2624a", W3="b0705a", W4="94694f", E1="ad6a4c", E2="8a5342", E3="a55c43", E4="b4775a"); R = []
for k, h in S.HOUSES.items():
    west = h["side"] == "W"; y0, y1 = h["y"]; up = S.lift(y0, y1); back = 1.6 if h["roof"] == "setback" else .04 if h["roof"] == "attic" else 0; wall = S.wx if west else S.ex; x = lambda y: float(wall(y)) + (-back if west else back)
    top = {"setback": 17.6, "attic": 17.03}.get(h["roof"], h["top"]) + up; end = "e" if y1 < -173 else "p"; deep = S.DEEP[h["side"]]
    ring, sides = ([[x(y1), y1], [x(y0), y0], [deep, y0], [deep, y1]], "epb" + end) if west else ([[x(y0), y0], [x(y1), y1], [deep, y1], [deep, y0]], "e" + end + "bp")
    r = dict(id=k, z=round(top, 2), ring=[[round(c, 2) for c in p] for p in ring], sides=sides, pitch=round(min(.62, max(.42, (h["ridge"][0] + up - top) / (abs(h["ridge"][1]) - 3.8 - back))), 2), colour=REDS[k], foot=round(top - 4, 2), drop=[.7, round(top + .03, 2)])
    at = lambda y: abs(y - (y1 if west else y0))
    if k == "E3": r.update(mansard=[3.4, .6], metal=True, sheet="6a6f72", dorm=[dict(side=0, at=round(at(y), 2), kind="shed", w=1.7, h=2.0, back=.12, window=[1.2, 1.6]) for y in h["bays"]])      # its top storey has windows: a row of dormers in the sheet
    if k in ("W4", "E4"): r["dorm"] = [dict(side=0, at=round(at(y), 2), kind="hip", w=1.9, h=1.7) for y in h["bays"][1:-1:2]]
    if k in ("W2", "E2"): r["light"] = [[-7.2 if west else 7.6, round((y0 + y1) / 2, 1), .8, 1.1]]
    if k in ("W3", "E1"): r["aerial"] = [[-8 if west else 9, round((y0 + y1) / 2 + 2, 1), 2.2]]
    R.append(r)
(here / "sapateiros.json").write_text("[\n" + ",\n".join(map(json.dumps, R)) + "\n]\n")
