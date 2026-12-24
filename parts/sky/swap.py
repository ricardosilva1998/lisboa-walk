# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""A new package from a tested one with only the named files exchanged: python3 parts/sky/swap.py r16 r17 <list.txt>
list.txt: one path under site/ per line (app/walk.js, or a folder ending in /). `lift/part.glb < parts/lift/cache/x.glb`: that file instead of the one in the folder.
The folder as it is now is packed once beside it (parts/sky/cache/w/fresh), so that an exchanged file has gone through publish/build.py like all others."""
import pathlib, shutil, subprocess, sys
W = pathlib.Path(__file__).resolve().parent / 'cache/w'; base, new, listing = sys.argv[1:4]
want = [l.split('#')[0].strip() for l in open(listing)]; want = [w for w in want if w]; assert not (W / new).exists(), f'{new} is there already: a tested package stays as it is'
if '--packed' not in sys.argv: shutil.rmtree(W / 'fresh', ignore_errors=True); subprocess.run([str(W / 'pack.sh'), 'fresh'], check=True)
(W / new / '.public').mkdir(parents=True); subprocess.run(['cp', '-Rc', W / base / '.public/site', W / new / '.public/site'], check=True); site, fresh = W / new / '.public/site', W / 'fresh/.public/site'
for f in ('Caddyfile', 'Dockerfile', '.railwayignore'): shutil.copyfile(W / base / '.public' / f, W / new / '.public' / f)
R = pathlib.Path(__file__).resolve().parents[2]; (W / new / 'tools').symlink_to(R / 'tools'); shutil.copytree(R / 'publish', W / new / 'publish')      # a copy: check.mjs looks for the package beside itself
for w in want:
    to, _, src = (x.strip() for x in w.partition('<')); src = pathlib.Path(src) if src else fresh / to; assert src.exists(), f'{src} is not there'
    if src.is_dir(): shutil.rmtree(site / to, ignore_errors=True); shutil.copytree(src, site / to)
    else: (site / to).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, site / to)
    print('exchanged', to)
subprocess.run(['uv', 'run', '-q', '--with', 'pillow', 'python', '-I', 'publish/names.py', str(site)], check=True); subprocess.run([sys.executable, 'publish/files.py', str(site)], check=True)
print('still different from the folder:'); subprocess.run(f"diff -rq '{site}' '{fresh}' | sed 's#{site}#{new}#g; s#{fresh}#folder#g' | head -60", shell=True)
