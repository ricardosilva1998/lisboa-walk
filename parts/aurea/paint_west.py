# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures for the west row and the road paint. uv run -q --with numpy --with pillow --with scipy python parts/aurea/paint_west.py
wstock: cut-out goods, wroom: dark shop walls; both cut from rendered pictures of parts/east and parts/carmo_streets (read only), places in data/stock.json. wdirt: edirt at a lighter dose. wline: worn road paint."""
import sys, pathlib, json; sys.path.insert(0, 'tools'); import guard
import numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as blur
HERE = pathlib.Path(__file__).resolve().parent; TEX = HERE / 'tex'; P = HERE.parent; assert HERE.name == 'aurea'; N = 2048
E, C, C2 = [Image.open(P / f).convert('RGBA') for f in ('east/tex/stock_c.webp', 'carmo_streets/tex/east_goods.webp', 'carmo_streets/tex/east2_goods.webp')]
e = lambda c, r: (E, (c * 512, 512 + r * 896, c * 512 + 512, 1408 + r * 896)); g = lambda I, c, r: (I, (c * 512, r * 512, c * 512 + 512, r * 512 + 512))
GOODS = {**{f'tee{i}': (E, (i * 256, 0, i * 256 + 256, 512), 230) for i in range(16)}, 'cakes0': (*e(0, 2), 400), 'cakes1': (*e(6, 3), 400), 'coats0': (*e(1, 2), 330), 'coats1': (*e(3, 2), 330), 'rails': (*e(2, 2), 330), 'folded': (*e(4, 2), 330), 'jars': (*e(4, 3), 340), 'seats': (*e(7, 1), 330), 'shoes0': (*e(0, 3), 340),
         'pumps': (*g(C, 0, 0), 480), 'china': (*g(C, 1, 0), 480), 'boxes': (*g(C, 3, 0), 480), 'dolls0': (*g(C, 0, 1), 480), 'lamps0': (*g(C, 1, 1), 480), 'bags': (*g(C, 3, 1), 480), 'dolls1': (*g(C, 3, 2), 480), 'china2': (*g(C, 1, 2), 480), 'boots': (*g(C2, 1, 0), 480), 'lamps1': (*g(C2, 2, 1), 480), 'bags2': (*g(C2, 3, 3), 480)}          # sheet, cell, width in the new sheet
ROOMS = dict(plates=(0, 0), tees=(1, 1), cafe=(0, 2), clothes=(1, 2), shoes=(0, 3), tea=(1, 3))          # column and row in parts/east/tex/goods_c
def bled(a):
    """Colour runs on under the clear parts, so no dark rims at a distance."""
    c, k = a[..., :3].astype('f4'), a[..., 3:].astype('f4') / 255; s = np.dstack([blur(c[..., i] * k[..., 0], 6) for i in range(3)]) / (blur(k[..., 0], 6)[..., None] + 1e-3); return np.dstack([np.where(k > .5, c, np.clip(s, 0, 255)), k * 255]).astype('u1')
def stock():
    W = Image.new('RGBA', (N, N)); x = y = row = 6; row = 0; D = {}; items = []
    for n, (I, q, w) in GOODS.items(): c = I.crop(q); b = c.getchannel('A').point(lambda v: 255 * (v > 90)).getbbox(); assert b, n; c = c.crop(b); items.append((n, c.resize((round(c.width * (s := min(1, .8 * w / c.width))), round(c.height * s)), Image.LANCZOS)))
    for n, c in sorted(items, key=lambda q: -q[1].height):
        if x + c.width + 8 > N: x, y, row = 6, y + row + 10, 0
        assert y + c.height + 4 < N, ('sheet full', n); W.paste(c, (x, y)); D[n] = [x / N, 1 - (y + c.height) / N, (x + c.width) / N, 1 - y / N, c.width / c.height]; x += c.width + 10; row = max(row, c.height)
    Image.fromarray(bled(np.asarray(W)), 'RGBA').save(TEX / 'wstock_c.webp', quality=80, method=6, exact=True); (HERE / 'data/stock.json').write_text(json.dumps({k: [round(v, 5) for v in q] for k, q in D.items()}))
def rooms():
    G = Image.open(P / 'east/tex/goods_c.webp').convert('RGB'); W = Image.new('RGB', (N, 1152))
    for i, (c, r) in enumerate(ROOMS.values()): W.paste(G.crop((c * 1024, r * 384, c * 1024 + 1024, r * 384 + 384)), (i % 2 * 1024, i // 2 * 384))
    W.save(TEX / 'wroom_c.webp', quality=78, method=6)
def dirt(): a = np.asarray(Image.open(TEX / 'edirt_c.webp').convert('RGBA').resize((1024, 1024), Image.LANCZOS)).copy(); a[..., 3] = (a[..., 3] * .55).astype('u1'); Image.fromarray(a, 'RGBA').save(TEX / 'wdirt_c.webp', quality=60, method=6, exact=True)
def line():
    """Old road paint, 2 x 2 m: greyed, rubbed off along the wheels and flaked down to the asphalt."""
    n = 512; r = np.random.default_rng(28); f = lambda s: (lambda q: q / q.std())(blur(r.normal(0, 1, (n, n)), s, mode='wrap')); a, b, c = f(1.1), f(5), f(40); hole = a + .8 * b + .7 * c > 1.9; v = .60 + .025 * a + .035 * b + .05 * c; q = np.dstack([v, v * .985, v * .94, np.where(hole, 0., 1.)]); Image.fromarray((np.clip(q, 0, 1) * 255).astype('u1'), 'RGBA').save(TEX / 'wline_c.webp', quality=80, method=6, exact=True); print('paint gone', hole.mean().round(3))
if __name__ == '__main__': stock(); rooms(); dirt(); line(); print({p.name: p.stat().st_size for p in TEX.glob('w*')})
