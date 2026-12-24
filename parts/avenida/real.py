# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the avenue in the walk's own page, /city/?places=avenida: the only ones good for colour and for reviewers.
python3 parts/avenida/real.py pond,lane,theatre      cameras of view.py (cams.json); PAGE=places=avenida,restauradores for the join (cameras join_*); writes cache/r/<camera>.jpg and prints how the place loaded, its size and steps at its edge
Page driver and script are our own copies in page/ (made from the sky session's; its scratch files change under us, 23 December). APP: folder to serve, e.g. cache/pubroot for what visitors get. BENCH=1 measures the speed instead (alone on this Mac, --web): ms per frame of every camera."""
import json, os, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]; APP = pathlib.Path(os.environ.get('APP', ROOT)); OUT = HERE / 'cache' / os.environ.get('OUT', 'r'); OUT.mkdir(exist_ok=True)
BENCH = 'BENCH' in os.environ; names = sys.argv[1].split(','); C = json.loads(pathlib.Path(os.environ.get('CAMS', HERE / 'cams.json')).read_text()); SLOPE = json.loads((ROOT / 'city/data/rua-augusta.json').read_text())['slope']; flat = lambda p: [p[0], p[1], round(p[2] - SLOPE * (p[1] + 101.4), 2)]      # the page counts heights along Rua Augusta's slope (app/town.js)
one = lambda n: '{pos:%s,look:%s,mm:%s}' % (flat(C[n][0]), flat(C[n][1]), C[n][2])
# every camera twice: the first visit loads the section round it, the second is the picture
r = subprocess.run(['python3', 'tools/slot.py', *(['--web'] if BENCH else ['--pics']), 'node', os.environ.get('SHOT', str(HERE / 'page/shot.mjs')), *(['--bench'] if BENCH else []), '--res', '1280x853', '--js', pathlib.Path(os.environ.get('REALJS', HERE / 'page/real.js')).read_text(), '--cams', ';'.join(one(n) for n in names for _ in (0, 1)), '--shot', str(OUT)], cwd=ROOT, env={**os.environ, 'ROOT': str(APP), 'PAGE': os.environ.get('PAGE', 'places=avenida')}, capture_output=True, text=True)
for l in (r.stdout + r.stderr).splitlines():
    if l.startswith('{pos') and not BENCH: continue
    print(l[:700] if 'REALJS' not in os.environ else l)
shots = [l.split('}', 1)[1].strip() for l in r.stdout.splitlines() if l.startswith('{pos')]; shots = [' | '.join(shots[i:i + 4]) for i in range(0, len(shots), 4)] if BENCH else shots[1::2]      # speed: ms and fps of both visits
for i, n in enumerate(names):
    p = OUT / f'v{2 * i + 1}.png'
    if p.exists(): subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '88', str(p), '--out', str(OUT / f'{n}.jpg')], capture_output=True); p.unlink(); (OUT / f'v{2 * i}.png').unlink(missing_ok=True); print(n, shots[i] if i < len(shots) else '')
sys.exit(r.returncode)
