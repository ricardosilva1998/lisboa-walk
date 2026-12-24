# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""The Commons photos this place is built from, for looking only -> cache/m/sao-domingos-<n>.jpg (n = row in docs/city/photos/sao-domingos.json, with author and licence)
python3 parts/sao_domingos/photos.py            |   uv run -q --with pillow python parts/sao_domingos/photos.py sheet      contact sheets cache/sheet<k>.jpg"""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; M = HERE / 'cache/m'
WANT = [55, 330, 157, 303, 98, 158, 69, 335, 51, 379, 122, 304, 40, 41, 42, 302, 333, 123, 326, 329, 325, 327, 328, 334, 305, 310, 311, 314, 316, 324, 331, 17, 16, 19, 124, 156, 150, 151, 205, 245, 293, 312, 313, 315, 345, 346, 347, 349, 360, 363, 375, 376, 377, 388, 56, 53, 58, 67, 354, 295, 21, 72, 152, 70, 321]
if sys.argv[1:] != ['sheet']:
    sys.path.insert(0, str(ROOT / 'docs/city')); import photos as P
    for i in WANT:
        try: P.get('sao-domingos', [str(i), '--to', str(M), '--w', '1280'])
        except Exception as e: print(i, e, flush=True)
else:
    from PIL import Image, ImageDraw
    fs = [f for f in (M / f'sao-domingos-{i}.jpg' for i in WANT) if f.exists()]; W, H, C, N = 480, 370, 4, 12
    for k in range(0, len(fs), N):
        S = Image.new('RGB', (W * C, H * (N // C))); d = ImageDraw.Draw(S)
        for j, f in enumerate(fs[k:k + N]): im = Image.open(f).convert('RGB'); im.thumbnail((W - 4, H - 4)); p = (j % C * W, j // C * H); S.paste(im, p); d.rectangle((*p, p[0] + 50, p[1] + 14), fill='black'); d.text(p, f.stem[13:], fill='yellow')
        S.save(HERE / f'cache/sheet{k // N}.jpg', quality=82)
