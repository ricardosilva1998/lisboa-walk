# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture of the zone: ours, neighbours, shared fronts, heights -> shots/01-plan.jpg. After build.py:
uv run -q --with numpy --with pillow python parts/douradores/plan.py"""
import json, pathlib; import numpy as np; from PIL import Image, ImageDraw, ImageFont
W = pathlib.Path(__file__).resolve().parent; P = W.parent; s = 9; X0, X1, CUT = 108, 188, -302; im = Image.new('RGB', (1500, 1760), 'white'); d = ImageDraw.Draw(im); font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
q = lambda x, y: ((x - X0) * s + 10, (-104 - y) * s + 20) if y > CUT else ((x - X0) * s + 770, (CUT - y) * s + 20)
def poly(pts, **k):
    m = np.mean([p[1] for p in pts]); up = m > CUT; d.polygon([((x - X0) * s + (10 if up else 770), ((-104 if up else CUT) - y) * s + 20) for x, y in pts], **k)
names = [('figueira', '#f3d9ee', 'Figueira'), ('fanqueiros', '#cfe2f6', 'Fanqueiros'), ('cross_assuncao_east', '#ffe3b0', 'Assunção (west)'), ('nicolau_east', '#cdeac0', 'São Nicolau (Conceição)'), ('conceicao_east', '#cdeac0', 'Conceição')]
for n, c, _ in names: poly(json.loads((P / n / 'place.json').read_text())['outline'], fill=c)
own = ['douradores_north', 'douradores_mid', 'douradores_south']; out = [json.loads((P / n / 'place.json').read_text())['outline'] for n in own]
for o in out: poly(o, fill='#e9c79a')
for n in own:
    Z = np.load(P / n / 'cache/floors.npz')
    for t, m in zip(Z['T'], Z['M']): poly([p[:2] for p in t], fill={'cubes': '#e8e2d4', 'sett': '#77716a'}.get(str(m), '#8f8a80'))
for o in out: o = o + o[:1]; [d.line([q(*a), q(*b)], fill='#c01818', width=3) for a, b in zip(o, o[1:]) if (a[1] > CUT) == (b[1] > CUT)]
shared = {'1400852', '96319790', '97476164'}
for n in own:
    for f in json.loads((P / n / 'data/houses.json').read_text()):
        a, b = f['a'], f['b']; col = '#7a20c0' if f['id'].split('_')[0] in shared else '#202020'
        if (a[1] > CUT) == (b[1] > CUT): d.line([q(*a), q(*b)], fill=col, width=5)
        if f['id'].split('_')[1][0] == 'D' and abs(a[1] - b[1]) > 7: x, y = q((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d.text((x + (8 if a[0] > 143 else -92), y - 7), f['id'].split('_')[0], fill=col, font=font(15))
for y, z in ((-120, .2), (-180, .6), (-235, .8), (-268, 1.0), (-334, -.4), (-400, -2.1), (-478, -3.9)): x, v = q(144.6 if y > -265 else 141.5, y); d.text((x - 14, v - 8), f'{z:+.1f}', fill='#c01818', font=font(15))
for t, x, y in (('Figueira', 150, -112), ('Fanqueiros', 172, -215), ('Fanqueiros', 172, -400), ('Rua de Santa Justa', 131, -178), ('Assunção (west)', 143, -261), ('Rua da Vitória', 146, -341), ('church', 116, -372), ('São Nicolau (Conceição session)', 127, -421), ('Conceição', 127, -495), ("Prata's houses, in city/", 110, -215)): d.text(q(x, y), t, fill='#003060', font=font(19))
for i, (c, t) in enumerate((('#c01818', 'red line: our three outlines (north, mid, south)'), ('#202020', 'black: our fronts'), ('#7a20c0', 'violet: only the front is ours, the house is a neighbour\'s'), ('#c01818', 'red numbers: ground in metres'))): d.text((780, 1660 + 24 * i), t, fill=c, font=font(18))
im.save(W / 'shots/01-plan.jpg', quality=88)
