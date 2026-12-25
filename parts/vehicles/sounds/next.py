# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The lines near.js needs for the trams' sound. python3 -I parts/vehicles/sounds/next.py [near.js]  writes next/near.js and next/near.patch; stops if a line has changed. Not online before the owner has listened, and only together with menu/sounds.js.
import hashlib, pathlib, subprocess, sys
T = pathlib.Path(__file__).resolve().parent; base = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else T.parent / 'car/near.js').resolve(); new = was = base.read_text()
for old, to in (('    for (const o of others) o.tick(dt);\n', "    for (const o of others) o.tick(dt);\n    if (hear) hear.step?.(all, eyeWas); else if (globalThis.walk && !paused) { hear = {}; Promise.all([import('./tram28.js'), import('/menu/sounds.js')]).then(([m, s]) => { if (hear) hear = m.tramSound(s.ears, s.bell); }, (e) => console.error('the trams make no sound', e)); } // only once somebody stands in the street\n"),
                ("Vector3(0, 1e4, 0); let clock = performance.now();", "Vector3(0, 1e4, 0); let clock = performance.now(), hear = null;"),
                ('      board?.dispose();\n', '      board?.dispose(); hear?.dispose?.(); hear = null;\n')):
    assert new.count(old) == 1, (old, new.count(old)); new = new.replace(old, to)
(T / 'next').mkdir(exist_ok=True); (T / 'next/near.js').write_text(new)
(T / 'next/near.patch').write_text(subprocess.run(['diff', '-u', '--label', 'a/parts/vehicles/near.js', '--label', 'b/parts/vehicles/near.js', base, T / 'next/near.js'], capture_output=True, text=True).stdout)
for n, t in (('near.js before', was), ('near.js after', new), ('tram28.js', (T / 'tram28.js').read_text())): print(hashlib.sha256(t.encode()).hexdigest()[:12], n)
