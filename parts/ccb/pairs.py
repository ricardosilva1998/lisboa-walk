# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our pictures next to their photos, for looking only: uv run -q --with pillow python parts/ccb/pairs.py <folder of walkview> [<name> ...]   -> <folder>/pair-<name>.jpg"""
import pathlib, sys
from PIL import Image
at = pathlib.Path(sys.argv[1]); refs = pathlib.Path(__file__).resolve().parents[2] / 'reference/refs'
PHOTO = {'606-fountain': 606, '645-young-trees': 645, '636-garden-from-padrao': 636, '642-garden-north': 642, '309-southeast-corner': 309, '7-flag-poles': 7, '9-northeast-corner': 9, '6-theatre': 6, '461-inner-square-west': 461, '233-stage-tower': 233, '236-inner-square': 236, '12-court': 12, '11-ramp-street': 11}
for n in sys.argv[2:] or PHOTO:
    pics = [Image.open(at / f'{n}.jpg'), *(Image.open(f) for f in [next(iter(refs.glob(f'ccb-{PHOTO.get(n)}.jpg')), None)] if f)]
    pics = [p.convert('RGB').resize((round(p.width * 760 / p.height), 760)) for p in pics]
    out = Image.new('RGB', (sum(p.width for p in pics) + 10 * len(pics), 760)); x = 0
    for p in pics: out.paste(p, (x, 0)); x += p.width + 10
    out.save(at / f'pair-{n}.jpg', quality=88)
