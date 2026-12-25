# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/props/catalogue.check.py: every call in the catalogue is readable without eval, everything else is refused."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent)); sys.dont_write_bytecode = True
import catalogue as c
refs = [r for rows in c.LIST.values() for row in rows for r in row[2:4] if r and '.glb#' not in r]
for r in refs: c.call(r)
assert c.call("cafe.table(round_=True, bare=(.35,.34,.33))") == ('cafe', 'table', [], {'round_': True, 'bare': (.35, .34, .33)}) and c.call('details.delivery(1)')[2] == [1]
for bad in ("__import__('os').system('x')", "cafe.os.system('x')", "os.system('x')", "cafe.__loader__('x')", "cafe.chair(open('x'))", "cafe.chair(**{'a': 1})", "cafe.chair", "[cafe.chair()]"):
    try: c.call(bad)
    except ValueError: continue
    raise AssertionError('let through: ' + bad)
print('OK', len(refs), 'calls')
