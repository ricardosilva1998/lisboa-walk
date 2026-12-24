# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Our ground from the scripts Mouraria's lanes were made with, set to our box, border and streets: when their owner improves them we get it with the next run.
U="uv run -q --with rasterio --with pyproj --with numpy --with scipy --with shapely>=2.1 --with pillow python parts/bairro_alto/ground.py"
$U study      -> data/osm.json, cache/scan.npz       $U outline -> data/outline.json, place.json       (floors follow)"""
import pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; FROM = ROOT / 'parts/mouraria'
sys.path[:0] = [str(HERE), str(FROM), str(ROOT / 'tools')]; sys.dont_write_bytecode = True
BORDER = [(-735, -80), (-738, -104), (-722, -113), (-700, -129), (-680, -133), (-700, -150), (-690, -175), (-560, -235), (-512, -235), (-512, -188), (-392, -188), (-376, -208), (-352, -208), (-338, -140), (-331, -90), (-324, -40), (-322, 7), (-352, 7), (-372, 12), (-372, 190), (-600, 200), (-640, 60), (-690, -60)]      # as AREA in houses_study.py
SWAP = {'study.py': [('X0, X1, Y0, Y1, STEP = 400, 700, -60, 230, .5', 'X0, X1, Y0, Y1, STEP = -760, -310, -260, 220, .5')],
        'outline.py': [("p = load(f'parts/{n}/place.json')", "p = load(f'parts/{n}/place.json') if n != 'santa_catarina' else load('parts/santa_catarina/data/plan.json')"), ("load('parts/mouraria/data/osm.json')", "load('parts/bairro_alto/data/osm.json')"), ("('martim_moniz', 'castle', 'alfama')", "('chiado', 'sao_roque', 'bica', 'alecrim', 'santa_catarina')"), ("'name': 'Mouraria', 'add': 'addMouraria'", "'name': 'Bairro Alto', 'add': 'addBairroAlto'"), ('$DRAWN', f'DRAWN = Polygon({BORDER})'),
        ('if __name__ == \'__main__\':\n', '''if __name__ == '__main__':      # the border follows whole houses: those with their middle in our area are ours, the others are cut out
    import shapely as _s; F_ = footprints(); N_ = union([o.buffer(.3) for o in neighbours()]); FRONTS_ = {h['id'].split('_')[0] for h in load('parts/bairro_alto/data/houses.json')}; in_ = {k for k, f in F_.items() if (DRAWN.contains(Point(f[1], f[2])) or k.lstrip('wr') in FRONTS_) and not N_.contains(Point(f[1], f[2]))}
    DRAWN = DRAWN.union(union([F_[k][0].buffer(.05) for k in in_ if F_[k][0].area < 1500])).difference(union([f[0].buffer(.05) for k, f in F_.items() if k not in in_])).difference(N_).buffer(-.4).buffer(.4)
    DRAWN = max(getattr(DRAWN, 'geoms', [DRAWN]), key=lambda g: g.area); DRAWN = Polygon(DRAWN.exterior)
'''),
        ("assert Polygon(out['outline']).is_valid", "O = O.difference(union(neighbours())); O = O.buffer(-.01, join_style='mitre').buffer(.01, join_style='mitre'); O = max(getattr(O, 'geoms', [O]), key=lambda g: g.area); O = _s.set_precision(Polygon(O.exterior), .001); again = shapely.contains_xy(O, *m.T); print('after repair', O.geom_type, 'lost middles', int((own & ~again).sum()), 'foreign', int((taken & again).sum()), 'holes filled', int((again & ~own).sum())); out['outline'] = [[round(x, 3), round(y, 3)] for x, y in O.exterior.coords[:-1]]; assert Polygon(out['outline']).is_valid")]}
def run(name):
    src = (FROM / name).read_text().replace('HERE = pathlib.Path(__file__).resolve().parent', f'HERE = pathlib.Path({str(HERE)!r})')
    for old, new in SWAP[name]:
        if old == '$DRAWN': i = src.index('DRAWN = Polygon('); j = src.index('def neighbours', i); src = src[:i] + new + '\n' + src[j:]; continue
        assert src.count(old) == 1, f'{name} changed: {old}'; src = src.replace(old, new)
    if name == 'outline.py': src = src[:src.index("    S = 6; im = Image.open")]      # its plan picture is Mouraria's; ours: plan_picture()
    exec(compile(src, str(FROM / name), 'exec'), {'__name__': '__main__', '__file__': str(FROM / name)})
def plan_picture():
    import json
    from PIL import Image, ImageDraw
    L = lambda p: json.loads((ROOT / p).read_text()); S = 4; im = Image.new('RGB', (450*S, 480*S), '#dfe3e6'); d = ImageDraw.Draw(im); P = lambda c: [((x + 760)*S, (220 - y)*S) for x, y in c]
    d.polygon(P(L('parts/bairro_alto/place.json')['outline']), fill='#f6e9b8')
    for n, c in (('chiado', '#cfe3cf'), ('sao_roque', '#d9cfe8'), ('bica', '#f0cfc4'), ('alecrim', '#c9d9ee')): d.polygon(P(L(f'parts/{n}/place.json')['outline']), fill=c)
    d.polygon(P(L('parts/santa_catarina/data/plan.json')['outline']), fill='#e6d3e0')
    for w in L('parts/bairro_alto/data/osm.json')['ways']:
        if 'building' in w['tags'] and len(w['p']) > 3: d.polygon(P(w['p']), outline='#777777')
    for f in L('parts/bairro_alto/data/houses.json'): d.line(P([f['a'], f['b']]), fill='#c02020', width=4)
    (HERE / 'shots').mkdir(exist_ok=True); im.save(HERE / 'shots/01-plan.png')
if __name__ == '__main__': run(sys.argv[1] + '.py') if sys.argv[1] != 'plan' else plan_picture()
