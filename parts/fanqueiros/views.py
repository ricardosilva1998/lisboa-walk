# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Cameras for walkview.mjs: eye 1.65 m over our floor, true heights -> views.json.   uv run -q --with numpy python parts/fanqueiros/views.py"""
import json, pathlib, sys; import lay
g = lambda x, y: (lay.road if lay.kw(y) < x < lay.ke(y) else lay.pave)(x, y)
V = dict(north=(180.5, -112, 177.5, -170, 4, 24), justa=(176, -150, 183, -200, 5, 22), stairs=(178.5, -194, 200, -195, 4, 22), assuncao=(181, -262, 165, -258, 3, 22), nicolau=(176.5, -330, 184, -345, 5, 20), up=(180.8, -420, 172, -370, 5, 22),
    conceicao=(176.5, -478, 179, -515, 3, 22), conceicao_e=(178, -503, 198, -503, 2.5, 22), south=(178, -560, 174, -640, 2, 24), shops=(174.5, -285, 184.5, -300, 2.4, 24), cebolas=(178, -636, 176, -655, 1, 22), back=(170, -652, 180, -600, 6, 20))
if sys.argv[1:]: V = {f'v{i}': tuple(float(q) for q in c.replace('>', ',').split(',')) for i, c in enumerate(sys.argv[1].split(';'))}      # x,y>x,y,height over the floor there,mm;...: only printed
out = {k: [[x, y, round(float(g(x, y)) + 1.65, 2)], [u, v, round(float(g(u, v)) + h, 2)], mm] for k, (x, y, u, v, h, mm) in V.items()}
if sys.argv[1:]: print(json.dumps(out)); sys.exit()
json.dump(out, open(pathlib.Path(__file__).with_name('views.json'), 'w')); print(len(V), 'cameras')
