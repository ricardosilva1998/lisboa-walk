# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of our three floors against their neighbours' (ours minus theirs, metres): uv run -q --with numpy python parts/douradores/seams.py"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; F = R / 'parts/fanqueiros/seams.py'; sys.path.insert(0, str(F.parent)); src = F.read_text(); src = src[:src.index("ours = tris(")] + src[src.index("def line("):src.index("line('Figueira'")]
exec(compile(src, str(F), 'exec'), G := {'__file__': str(F), '__name__': 'seams'}); line, along, tris = G['line'], G['along'], G['tris']
G['ours'] = tris('parts/douradores_north/floor.glb')
line('Figueira', 'parts/figueira/floor.glb', along((142.6, -118.5), (147.9, -118.5), 20), (0, .05))
line('Santa Justa / Fanqueiros', 'parts/fanqueiros/floor.glb', along((160.62, -172), (160.62, -190), 30), (.13, 0))
line('north / Assunção', 'parts/cross_assuncao_east/floor.glb', along((140.6, -256.5), (146, -256.5), 20), (0, -.05))
G['ours'] = tris('parts/douradores_mid/floor.glb')
line('mid / Assunção', 'parts/cross_assuncao_east/floor.glb', along((140.5, -265.56), (145.8, -265.56), 20), (0, .08))
line('Vitória / Fanqueiros', 'parts/fanqueiros/floor.glb', along((158.65, -337.6), (158.65, -345), 20), (.05, 0))
line('mid / São Nicolau', 'parts/nicolau_east/floor.glb', along((137.9, -400.7), (144, -400.7), 20), (0, -.05))
G['ours'] = tris('parts/douradores_south/floor.glb')
line('south / São Nicolau', 'parts/nicolau_east/floor.glb', along((137, -448.4), (143.3, -448.4), 20), (0, .05))
line('south / Conceição', 'parts/conceicao_east/floor.glb', along((136.5, -479.9), (142.9, -479.9), 20), (0, -.05))
