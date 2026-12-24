# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Real shop names in a packed site: python3 names.py <site> <part> name [name ...]
Looks through every file of parts/<part> for the names (any case, with and without accents) and for objects called brand_. Words painted into a picture are not found: look at the views for those. Ends with 1 if something is found."""
import sys, json, struct, unicodedata
from pathlib import Path
site, part, *names = sys.argv[1:]; root = Path(site) / 'parts' / part
plain = lambda s: unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()
files = [f for f in root.rglob('*') if f.is_file()] if root.is_dir() else []
if not files: sys.exit(f'nothing in {root}: this package does not have {part}')
bad = 0
for f in files:
    raw = f.read_bytes()
    text = raw[20:20 + struct.unpack('<I', raw[12:16])[0]].decode('utf8', 'replace') if raw[:4] == b'glTF' else raw.decode('utf8', 'ignore') if f.suffix in ('.js', '.json', '.txt', '.svg') else ''
    if raw[:4] == b'glTF': text = json.dumps(json.loads(text), ensure_ascii=False)      # escaped accents become letters
    hits = [n for n in names if plain(n) in plain(text) + ' ' + plain(f.name)] + ['brand_'] * (raw[:4] == b'glTF' and 'brand_' in text)
    if hits: bad += 1; print('FOUND', f.relative_to(site), hits)
print(len(files), 'files looked through,', bad, 'with a name'); sys.exit(bool(bad))
