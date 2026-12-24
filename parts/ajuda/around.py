# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The simple city's ground within 14 m outside our open borders, for near.check.mjs.   sh parts/ajuda/run.sh around.py -> cache/around.json"""
import json, land, shapely
t = land.CT; d = shapely.distance(land.OPENS, shapely.points(t.mean(1)[:, :2])); t = t[d < 14]; (land.HERE / 'cache/around.json').write_text(json.dumps(t.round(3).tolist())); print(len(t), 'triangles')
