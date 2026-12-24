# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Plan picture: our outline, neighbours, flights, fronts, heights, orders -> shots/00-plan.jpg. After build.py: uv run -q --with numpy --with shapely --with pillow python -W ignore parts/duque/plan.py"""
import json, math; import numpy as np; from PIL import Image, ImageDraw, ImageFont
import duque as D
S = 10; X0, X1, Y0, Y1 = -326, -126, -36, 84; im = Image.new('RGB', ((X1 - X0) * S, (Y1 - Y0) * S + 120), '#fafafa'); d = ImageDraw.Draw(im); q = lambda p: ((p[0] - X0) * S, (Y1 - p[1]) * S); font = lambda n: ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', n)
for i, w in D.MAP.items():
    if 'building' in w['tags'] and len(w['p']) > 3: d.polygon([q(p) for p in w['p']], fill='#e6e6e6', outline='#c4c4c4')
for n, c in (('sao_roque', '#cfe2f6'), ('restauradores', '#d9d2f0'), ('bairro_alto', '#cdeac0'), ('carmo_streets', '#f3d9ee')): d.polygon([q(p) for p in json.loads((D.R / f'parts/{n}/place.json').read_text())['outline']], fill=c)
o = json.loads((D.W / 'place.json').read_text())['outline']; d.polygon([q(p) for p in o], fill='#ffe9c4')
for h in D.HOUSES: d.polygon([q(p) for p in D.ring(h)], fill='#ecc58e', outline='#a07040'); c = D.house(h).representative_point(); d.text((q((c.x, 0))[0] - 40, q((0, c.y))[1] - 8), str(h), fill='#503010', font=font(15))
Z = np.load(D.W / 'cache/floors.npz')
for t, m in zip(Z['T'], Z['M']): d.polygon([q(p) for p in t], fill={'sett': '#8d867e', 'cubes': '#efe9da'}.get(str(m), '#a09a90'))
for f in D.FLIGHTS:
    for a, b in zip(f, f[1:]):
        n = max(1, round((b['z'] - a['z']) / .146)); L = lambda u, v, t: (u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t); d.polygon([q(a['l']), q(a['r']), q(b['r']), q(b['l'])], fill='#f4b183')
        for k in range(n + 1): d.line([q(L(a['l'], b['l'], k / n)), q(L(a['r'], b['r'], k / n))], fill='#a04a10', width=1)
d.line([q(p) for p in o + o[:1]], fill='#c01818', width=3)
for f in json.loads((D.W / 'data/houses.json').read_text()): d.line([q(f['a']), q(f['b'])], fill='#202020', width=5)
for f in D.FLIGHTS:
    for e, k in ((f[0], 1), (f[-1], -1)): x, y = q(((e['l'][0] + e['r'][0]) / 2, (e['l'][1] + e['r'][1]) / 2)); d.text((x - 16, y - 9), f"{e['z']:.1f}", fill='#c01818', font=font(16))
for t, x, y in (('São Roque', -324, 45), ('Restauradores', -164, 60), ('station, not ours', -178, 70), ('Rua do Duque', -209, 13), ('Rua da Condessa', -242, 17), ('Oliveira ao Carmo', -268, 11), ('Calçada do Carmo', -146, -14), ('red school', -232, 72), ('red bar', -148, 9), ('shed', -160, 22), ('red wall', -193, 36), ('garden', -232, 54)): d.text(q((x, y)), t, fill='#103060', font=font(19))
N = [(-235.96, 42.15), (-229, 45.6), (-178, 31), (-277, 16), (-220, 37), (-166, 7.5), (-303.5, 3), (-234.75, 37), (-216, 39.6), (-152.5, 7.5)]
for i, p in enumerate(N): x, y = q(p); d.ellipse([x - 13, y - 13, x + 13, y + 13], fill='#103060'); d.text((x - (5 if i < 9 else 10), y - 10), str(i + 1), fill='white', font=font(18))
for i, (c, t) in enumerate((('#c01818', 'red line: our outline, 6,067 m2; red numbers: height in metres'), ('#a04a10', 'orange: eight flights, stairs kit, 13.2 to 47.8 m'), ('#202020', 'black: our 74 house fronts'), ('#103060', 'blue circles: lines of ORDERS.md; pale colours: neighbours'))): d.text((14 + 980 * (i % 2), (Y1 - Y0) * S + 18 + 44 * (i // 2)), t, fill=c, font=font(26))
im.save(D.W / 'shots/00-plan.jpg', quality=88)
