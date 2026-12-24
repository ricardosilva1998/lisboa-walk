# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""One job for everything: paint, build and take the review pictures, each step in its own Blender.
python3 tools/slot.py blender -b --factory-startup -P parts/carmo/pictures.py -- [--paint rubble,worn] [--build near,far] [--views 357,front | all] [--tag t] [--width 900] [--samples 24]
Pictures land in cache/pics/<tag>-<view>.png.  Then, outside Blender: uv run -q --with pillow python parts/carmo/pictures.py sheet <tag> <out.jpg> <view>...   (render beside photo)
or: ... pictures.py pack <tag> <folder>   (the package for a reviewer)."""
import pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; PICS = HERE / 'cache/pics'
VIEWS = {**{p: ['--photo', p] for p in ('104', '210', '269', '478', '357', '470', '102', '110', '367')}, '298': ['--photo', '298', '--parts', 'carmo,west', '--far'],
    'door': ['--pos=-102.6,-174.2,28.9', '--look=-97,-173.4,28.9', '--mm', '22'], 'way': ['--pos=-116,-172.5,29.4', '--look=-98,-174.5,29.6', '--mm', '26'], 'roof': ['--pos=-86,-176.6,33.0', '--look=-98,-171.5,31.2', '--mm', '22'], 'front': ['--pos=-175.5,-157.2,31.9', '--look=-166,-155.6,33.6', '--mm', '24'], 'side': ['--pos=-116,-179.5,29.4', '--look=-113.9,-168,31', '--mm', '28'], 'nave': ['--pos=-141,-152.5,29.5', '--look=-137,-144,32', '--mm', '28']}
NAMES = {'104': '1-apse-from-the-east', '210': '2-front', '269': '3-nave', '478': '4-south-portal', '357': '5-south-aisle', '298': '6-from-rossio', 'front': '7-front-door-close', 'side': '8-south-portal-close', 'nave': '9-north-aisle-close', '110': '10-terraces-from-the-lift', 'way': '11-way-to-the-lift'}
def photo(v):
    for f in (f'carmo-{v}.jpg', f'{v}.jpg'):
        if (ROOT / 'reference/refs' / f).exists(): return ROOT / 'reference/refs' / f
def job(a):
    import bpy
    get = lambda k, d='': a[a.index(k) + 1] if k in a else d; one = lambda script, *x: subprocess.call([bpy.app.binary_path, '-b', '--factory-startup', '-P', str(HERE / script), '--', *x]); PICS.mkdir(parents=True, exist_ok=True); bad = 0
    if get('--paint'): bad += one('paint.py', *get('--paint').split(','))
    for b in filter(None, get('--build').split(',')): bad += one('build.py', *(['--far'] if b == 'far' else []))
    w = int(get('--width', '900')); views = get('--views'); views = list(NAMES) if views == 'all' else list(filter(None, views.split(',')))
    for v in views: x = VIEWS[v]; bad += one('preview.py', '--out', str(PICS / f"{get('--tag', 't')}-{v}.png"), *([] if '--parts' in x else ['--parts', 'carmo']), *x, *(['--width', str(w)] if '--photo' in x else ['--res', f'{w}x{w * 2 // 3}']), '--samples', get('--samples', '24'))
    sys.exit(bool(bad))
def sheet(tag, out, *views):
    from PIL import Image
    rows = []
    for v in views:
        r = Image.open(PICS / f'{tag}-{v}.png').convert('RGB'); p = photo({'side': '470'}.get(v, v)); rows.append([i.resize((round(i.width * 760 / i.height), 760)) for i in ([Image.open(p).convert('RGB')] if p else []) + [r]])
    W = Image.new('RGB', (max(sum(i.width for i in r) for r in rows), 760 * len(rows)))
    for y, r in enumerate(rows):
        x = 0
        for i in r: W.paste(i, (x, y * 760)); x += i.width
    W.save(out, quality=90)
def pack(tag, folder):
    from PIL import Image
    d = pathlib.Path(folder); d.mkdir(parents=True, exist_ok=True)
    for v, n in NAMES.items():
        for f, k in ((PICS / f'{tag}-{v}.png', 'render'), (photo({'side': '470'}.get(v, v)), 'photo'), *([(photo('792'), '12-way-older')] if v == 'way' else [])):
            if f: i = Image.open(f).convert('RGB'); i.thumbnail((1600, 1600)); i.save(d / (f'{k}-photo.jpg' if k[0] == '1' else f'{n}-{k}.jpg'), quality=88)
if __name__ == '__main__':
    if '--' in sys.argv: job(sys.argv[sys.argv.index('--') + 1:])
    else: {'sheet': sheet, 'pack': pack}[sys.argv[1]](*sys.argv[2:])
