# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Reference photos of Rua da Madalena from Wikimedia (free licences), screen size, for looking only -> cache/photos/<nn>.jpg and data/photos.md.
/usr/bin/lockf -k .slotphotos.lock python3 parts/madalena/photos.py"""
import json, pathlib, subprocess, time
H = pathlib.Path(__file__).resolve().parent; R = H.parents[1]
WANT = ['48813670951', '48813820177', '9447075968', '24832922448', '37817817745', '53853401016', 'Laurent de Walick', '(6) - Jun 2008', '(7) - Jun 2008', 'Casa de Laf', 'self-service, Rua da Madalena (ext', '27320953897', '28319971128', '40385265590', '41291055025', '42145736752', 'a row of houses on the Rua da Mad', 'Rua do Regedor 3', 'southern part', 'the Rua da Madalena.JPG', '34942545432', '34942640862', '35067362746', '35979293820', '35067339036', 'Rua da Conceição - Rua da Madalena', 'tramwaj 561']
rows = json.loads((R / 'docs/city/photos/baixa-grid.json').read_text()); out = ['# Photos of Rua da Madalena looked at (none is used as a texture)', '', '| No | File on Commons | Date | Licence | Author |', '|---|---|---|---|---|']
for i, w in enumerate(WANT, 1):
    r = next(r for r in rows if w in r[0]); f = H / f'cache/photos/{i:02}.jpg'; out.append(f'| {i:02} | {r[0]} | {r[1]} | {r[2]} | {r[3]} |')
    if not f.exists():
        subprocess.run(['curl', '-sfL', '-A', 'reference-photo-script/1.0', '-o', f, r[9].replace('/500px-', '/1280px-')]); time.sleep(.7)
(H / 'data/photos.md').write_text('\n'.join(out) + '\n')
