# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture of the four places: ours, neighbours, fronts, heights, orders -> shots/00-plan.jpg. After build.py:
uv run -q --with numpy --with pillow python parts/baixa_cross/plan.py"""
import json, pathlib; import numpy as np; from PIL import Image, ImageDraw, ImageFont
W = pathlib.Path(__file__).resolve().parent; P = W.parent; S = 14; OURS = ['cross_justa', 'cross_assuncao', 'cross_vitoria', 'cross_assuncao_east']; im = Image.new('RGB', (1980, 1760), 'white')
NEAR = dict(aurea=('#cfe2f6', 'Rua Áurea'), sapateiros=('#d9d2f0', 'Sapateiros'), aurea_south=('#cdeac0', 'Áurea south'), crucifixo=('#f3d9ee', 'Crucifixo'), fanqueiros=('#cfe2f6', 'Fanqueiros'), douradores_north=('#e9c79a', 'Douradores'), douradores_mid=('#e9c79a', 'Douradores'))
font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n); COL = dict(cubes='#e8e2d4', slab='#f0d9a8', sett='#77716a', asphalt='#55555c')
def panel(title, x0, x1, y0, y1, ox, oy, heights, texts):      # one window of the map, cut at its edges
    a = Image.new('RGB', (int((x1 - x0) * S), int((y1 - y0) * S)), '#fafafa'); d = ImageDraw.Draw(a); q = lambda p: ((p[0] - x0) * S, (y1 - p[1]) * S)
    for n, (c, t) in NEAR.items():
        f = P / n / 'place.json'
        if f.exists(): d.polygon([q(p) for p in json.loads(f.read_text())['outline']], fill=c)
    for n in OURS:
        Z = np.load(P / n / 'cache/floors.npz') if (P / n / 'cache/floors.npz').exists() else None; o = json.loads((P / n / 'place.json').read_text())['outline']; d.polygon([q(p) for p in o], fill='#ffe9c4')
        for t, m in zip(Z['T'], Z['M']): d.polygon([q(p) for p in t], fill=COL.get(str(m), '#a09a90'))
        d.line([q(p) for p in o + o[:1]], fill='#c01818', width=3)
        for h in json.loads((P / n / 'data/houses.json').read_text()):
            d.line([q(h['a']), q(h['b'])], fill='#202020', width=6)
            if h['id'].split('_')[1] in ('JS', 'VN', 'VS'): x, y = q(((h['a'][0] + h['b'][0]) / 2, h['a'][1])); d.text((x - 38, y + (12 if h['id'][-2:] != 'VN' else -30)), h['id'].split('_')[0], fill='#202020', font=font(17))
    d.line([q((-65.9, -333.5)), q((-56.6, -333.6))], fill='#202020', width=6)      # the church front (vitoria_church.py) is in no list
    for x, y, z in heights: u, v = q((x, y)); d.text((u - 18, v - 9), f'{z:+.1f}', fill='#c01818', font=font(18))
    for t, x, y in texts: d.text(q((x, y)), t, fill='#103060', font=font(20))
    im.paste(a, (ox, oy + 34)); ImageDraw.Draw(im).text((ox, oy + 4), title, fill='black', font=font(24))
panel('Rua de Santa Justa', -76, 16, -201, -169, 10, 10, [(-24, -178, -1.0), (10.5, -178, -1.0), (-37, -190, -1.3)], [('Rua Áurea', -41, -173), ('Sapateiros', -5, -174), ('lift, Carmo', -72, -178)])
panel('Rua da Assunção, west: ground only', -76, 16, -268, -248, 10, 520, [(-66, -258, -.6), (-20, -258, -2.0), (8, -258, -2.0)], [('Áurea south', -41, -249.5), ('Crucifixo', -75, -251)])
panel('Assunção, east: ground only', 124, 164, -270, -250, 1340, 520, [(131, -261, -.2), (143, -261, .9), (157, -261, 2.3)], [('Douradores', 139, -251), ('Fanqueiros', 156, -268)])
panel('Rua da Vitória', -76, 16, -364, -303, 10, 860, [(-70, -338, .3), (-50, -338, -2.2), (-14, -339, -3.0), (-40, -312, -2.9)], [('Áurea south', -42, -304), ('church', -64, -330), ('large slabs', -24, -337), ('97035229: house of Áurea south', -33, -311)])
d = ImageDraw.Draw(im)
for i, (c, t) in enumerate((('#c01818', 'red line: our four outlines'), ('#202020', 'black: our house fronts, with their numbers'), ('#c01818', 'red numbers: ground in metres'), ('#103060', 'other colours: neighbours, from their own files'), ('#103060', 'white: the simple city or city/'))): d.text((1340, 900 + 32 * i), t, fill=c, font=font(22))
im.save(W / 'shots/00-plan.jpg', quality=88)
