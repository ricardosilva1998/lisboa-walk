# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Heights of both cross streets' floors against their neighbours along each border (ours minus theirs, metres): uv run -q --with numpy python parts/baixa_cross/seams.py"""
import pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; F = R / 'parts/fanqueiros/seams.py'; sys.path.insert(0, str(F.parent)); src = F.read_text(); src = src[:src.index("ours = tris(")] + src[src.index("def line("):src.index("line('Figueira'")]
exec(compile(src, str(F), 'exec'), G := {'__file__': str(F), '__name__': 'seams'})
line, along, tris = G['line'], G['along'], G['tris']
G['ours'] = tris('parts/cross_justa/floor.glb')
line('Justa / Áurea', 'parts/aurea/floor.glb', along((-43.3, -179.42), (-30.6, -179.42), 25), (0, .05))
line('Justa / Sapateiros', 'parts/sapateiros/floor.glb', along((-4, -182.72), (2.2, -182.72), 25), (0, .05))
line('Justa / Sapat. west', 'parts/sapateiros/floor.glb', along((-8.02, -174), (-8.02, -182), 15), (.05, 0))
line('Justa / Sapat. east', 'parts/sapateiros/floor.glb', along((8.02, -174), (8.02, -182), 15), (-.05, 0))
G['ours'] = tris('parts/cross_vitoria/floor.glb')
line('Vitória / Crucifixo', 'parts/crucifixo/floor.glb', along((-73, -334.5), (-73, -342.5), 20), (-.05, 0))
G['ours'] = tris('parts/cross_assuncao/floor.glb')
line('Assunção / Crucifixo', 'parts/crucifixo/floor.glb', along((-68.9, -254.6), (-69.09, -261.3), 20), (-.05, 0))
G['ours'] = tris('parts/cross_assuncao_east/floor.glb')
line('Assunção / Fanqueiros', 'parts/fanqueiros/floor.glb', along((159.78, -257), (159.78, -265.6), 20), (.05, 0))
