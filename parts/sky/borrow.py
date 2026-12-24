# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Finishes a package whose files partly came straight from a team's folder (swap.py, lines with <): python3 parts/sky/borrow.py <site>
1. place.json without "early" (the models fetched while Rossio is unpacked): made as publish/build.py does.
2. Pictures and data a borrowed module names in full ('/parts/calcada_square/tex/kerb_color.webp') and that are not there: copied from the repo. Models are not copied: they may hold logos, so a missing one stops here."""
import json, pathlib, re, shutil, sys
R = pathlib.Path(__file__).resolve().parents[2]
def models(name, text):      # publish/build.py's own function: importing that file would start a whole build
    src = (R / 'publish/build.py').read_text(); i = src.index('def models('); space = {'ROOT': R, 're': re, 'str': str}; exec(src[i:src.index('\nfor name in PLACES')], space); return space['models'](name, text)
def early(site, name):
    p = site / f'parts/{name}'; sheet = json.loads((p / 'place.json').read_text())
    if 'early' in sheet: return None
    text = ''.join(f.read_text() for f in sorted(p.glob('*.js'))); got = [*dict.fromkeys(sheet.get('files', []) + (models(name, text) if re.search(r'load\(', text) else []))]
    got = got or sorted(f'{name}/{g.stem}' for g in p.glob('*.glb') if not g.stem.endswith('_public'))      # Conceição's seven streets load through a shared module: `${place}/floor.glb`
    lost = [m for m in got if not (site / f'parts/{m}.glb').exists()]; assert not lost, f'{name}: no model {lost}'
    (p / 'place.json').write_text(json.dumps({**sheet, 'early': got})); return got
def pictures(site, repo=R):
    want = {m for f in (site / 'parts').rglob('*.js') for m in re.findall(r"""['"`]/(parts/[\w./-]+\.(?:webp|png|jpg|json|bin|glb))(?:\?[^'"`]*)?['"`]""", f.read_text())}; lost = sorted(m for m in want if not (site / m).exists())
    models = [m for m in lost if m.endswith('.glb')]; assert not models, f'models missing: {models}'
    for m in lost: (site / m).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(repo / m, site / m)
    return lost
if __name__ == '__main__':
    import tempfile      # self-check first
    with tempfile.TemporaryDirectory() as d:
        s, r = pathlib.Path(d) / 's', pathlib.Path(d) / 'r'; (s / 'parts/a').mkdir(parents=True); (r / 'parts/b').mkdir(parents=True); (r / 'parts/b/x.webp').write_text('x'); (s / 'parts/lift').mkdir(); (s / 'parts/lift/part.glb').write_text('')
        (s / 'parts/a/place.json').write_text('{"name": "A"}'); (s / 'parts/a/near.js').write_text("kit.load('lift/part.glb', {}); const C = '/parts/b/x.webp';")
        assert early(s, 'a') == ['lift/part'] and early(s, 'a') is None and pictures(s, r) == ['parts/b/x.webp'] and pictures(s, r) == []
        (s / 'parts/c').mkdir(); (s / 'parts/c/place.json').write_text('{}'); (s / 'parts/c/near.js').write_text("street('c')"); [(s / f'parts/c/{n}.glb').write_text('') for n in ('part', 'floor')]; assert early(s, 'c') == ['c/floor', 'c/part']
    site = pathlib.Path(sys.argv[1])
    for n in json.loads((site / 'app/places.json').read_text()):
        got = early(site, n)
        if got is not None: print('early list for', n, got)
    print('pictures and data copied:', *pictures(site) or ['none'])
