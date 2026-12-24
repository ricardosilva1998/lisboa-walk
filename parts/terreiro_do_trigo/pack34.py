# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Trial copy for the cold pause run: r33go + Cebolas, Terreiro do Trigo, Santa Apolonia, both quays and the ferry station from their r34-files.txt + r34's city -> cache/r34/site.
python3 parts/terreiro_do_trigo/pack34.py      A clone, costs almost no space; the package itself is never changed. After parts/quay/cache/together.py. Delete the copy afterwards."""
import hashlib, json, pathlib, re, shutil, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]; BASE = R / 'parts/sky/cache/w/r33go/.public/site'; CITY = R / 'far/cache/next/far-r34b'; S = pathlib.Path(__file__).parent / 'cache/r34/site'; took, bad = {}, []
if S.exists(): shutil.rmtree(S)
S.parent.mkdir(exist_ok=True); subprocess.run(['cp', '-cR', BASE, S], check=True)
def put(src, to): to.parent.mkdir(parents=True, exist_ok=True); b = src.read_bytes(); to.write_bytes(b.replace(b'/node_modules/three/', b'/lib/three/') if to.suffix in ('.js', '.html') else b)      # a package has three.js in lib/
for n in ('cebolas', 'terreiro_do_trigo', 'santa_apolonia', 'quay', 'quay_east', 'sul_sueste'):
    rows = re.findall(r'^([0-9a-f]{12})[ +]+(\S+)(?: +-> +(\S+))?', (R / f'parts/{n}/r34-files.txt').read_text(), re.M); assert rows, n
    for h, f, to in rows:
        now = hashlib.sha256((R / f).read_bytes()).hexdigest()[:12]; to = to or f.replace('_public.glb', '.glb')
        if now != h: bad.append(f'{n} lists {h} {f}, the file is {now}')
        if took.setdefault(to, now) != now: bad.append(f'{n}: {to} comes twice, different')
        put(R / f, S / to)
for d in ('tiles', 'data'): shutil.rmtree(S / 'far' / d); subprocess.run(['cp', '-cR', CITY / d, S / 'far' / d], check=True)
for f in ('tiles.js', 'above.js'): put(CITY / f, S / 'far' / f)
p = S / 'app/places.json'; L = json.loads(p.read_text()); L.insert(L.index('madalena') + 1, 'cebolas'); L.insert(L.index('santa_apolonia'), 'terreiro_do_trigo'); L += ['quay', 'quay_east', 'sul_sueste']; p.unlink(); p.write_text(json.dumps(L))
for c in (['uv', 'run', '-q', '--with', 'shapely', '--with', 'numpy', 'python', 'parts/sky/walls.py', S], ['python3', 'parts/sky/clamp.py', S], ['python3', 'publish/files.py', S]):
    r = subprocess.run([str(a) for a in c], cwd=R, capture_output=True, text=True); print(c[-2], r.returncode, (r.stdout + r.stderr)[-200:].strip()); r.returncode and bad.append(f'{c[-2]} failed')
print(len(took), 'files,', len(L), 'places'); print(*bad or ['all as listed'], sep='\n'); sys.exit(bool(bad))
