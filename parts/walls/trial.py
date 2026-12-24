# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/walls/trial.py      a copy of the walk made of links (cache/trial/), in which only our changes to files of other teams are real files. Their files stay as they are.
patches/<name>.json: {file: [[old text, new text], ...]}. Every old text must stand there exactly once, or the owner has changed the file and the patch has to be looked at again.
python3 parts/walls/trial.py --apply <name>      for the OWNER of the files: writes that patch into the real files."""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]; HERE = pathlib.Path(__file__).resolve().parent; T = HERE / 'cache/trial'
OTHERS = ['parts/windows/rows.json', 'parts/roofs/patches/rows.json', 'parts/roofs/patches/fanqueiros.json']      # the joint proof of walls, windows and roofs (3 KITS, 23 December); same form
def changed(name, texts={}):
    for file, swaps in json.loads((ROOT / name if '/' in name else HERE / f'patches/{name}.json').read_text()).items():
        s = texts.get(file) or (ROOT / file).read_text()
        for a, b in swaps:
            if s.count(a) != 1: sys.exit(f'{name}: {file} has changed, {s.count(a)} times: {a[:90]}')
            s = s.replace(a, b)
        yield file, s
def links(real, copy):          # a real folder full of links to the entries of another one
    if copy.is_symlink(): copy.unlink()
    copy.mkdir(exist_ok=True, parents=True)
    for p in real.iterdir():
        q = copy / p.name
        if not q.exists() and not q.is_symlink(): q.symlink_to(p)
if __name__ == '__main__':
    if '--apply' in sys.argv:
        for file, s in list(changed(sys.argv[-1])): (ROOT / file).write_text(s); print('written', file)
        sys.exit()
    texts = {}
    for name in [p.stem for p in sorted((HERE / 'patches').glob('*.json'))] + OTHERS:
        for file, s in list(changed(name, texts)): texts[file] = s
    links(ROOT, T)
    for file, s in texts.items():
        d = pathlib.Path(file).parent
        for q in [*reversed(d.parents)][1:] + [d]: links(ROOT / q, T / q)
        q = T / file; q.unlink(missing_ok=True); q.write_text(s)
    print('trial walk:', T, *texts)
