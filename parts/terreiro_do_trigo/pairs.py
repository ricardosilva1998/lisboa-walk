# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our picture beside the photo it is compared with -> cache/pair-<camera>.jpg (never committed: photos stay out of git).   ./run.sh pairs.py [camera ...]"""
import json, re, sys
from PIL import Image
from study import HERE, ROOT
for k in sys.argv[1:] or json.loads((HERE / 'cams.json').read_text()):
    n = re.match(r'\d+', k); a, b = HERE / f'shots/v-{k}.jpg', ROOT / f'reference/refs/trigo-{n[0]}.jpg' if n else None
    if not a.exists() or not b or not b.exists(): print('no pair', k); continue
    q = [Image.open(p).convert('RGB') for p in (a, b)]; q = [i.resize((round(i.width*760/i.height), 760)) for i in q]; im = Image.new('RGB', (q[0].width + q[1].width + 8, 760)); im.paste(q[0], (0, 0)); im.paste(q[1], (q[0].width + 8, 0)); im.save(HERE / f'cache/pair-{k}.jpg', quality=88); print(k, im.size)
