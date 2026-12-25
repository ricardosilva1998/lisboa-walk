# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The metro's app lines, kept beside the real files until a train runs. python3 next.py  writes next/ (changed copies, patch, sums) from today's app/ and menu/.
# python3 next.py <site folder> <name>  does the same against that package, into <name>/ (next113: 11.3's start set).
import pathlib, subprocess, hashlib, sys, shutil
T = pathlib.Path(__file__).resolve().parent; R = T.parent.parent
if len(sys.argv) > 1: R = pathlib.Path(sys.argv[1]).resolve()
O = T / (sys.argv[2] if len(sys.argv) > 2 else 'next')
EDITS = {
    'app/game.js': [('walk.enter = m.addEnter(walk, city);', "walk.enter = m.addEnter(walk, city); import('./metro.js').then(d => d.addDoor(walk));"),
                    ('return { x: p ? p[0] : x, y: p ? p[1] : y,', 'return { x: walk.below?.x ?? (p ? p[0] : x), y: walk.below?.y ?? (p ? p[1] : y),')],
    'app/town.js': [('far.follow(to && window.walk.covered ? to', 'far.follow(to && (window.walk.covered || window.walk.below) ? to'),      # the city stays round the stairs while you are below
                    ('feet = detailed(me.x, me.y) ? null : T.ground(me.x, me.y)', 'feet = detailed(me.x, me.y) ? null : T.under(me.x, me.y, me.z + drop(me.y) + .5)?.z ?? T.ground(me.x, me.y)'),
                    ('const goal = window.walk?.paused ? window.walk.goal : null', 'const goal = window.walk?.paused ? window.walk.goal : window.walk?.below ?? null')],
    'menu/menu.js': [('box.hidden = !set.mini; if (set.mini) sheet.mini(box, w);', 'box.hidden = !set.mini || !!walk.below; if (!box.hidden) sheet.mini(box, w);'),
                     ('walk.land({ x: t.x, y: t.y, look: t.look }); };', 'walk.below = null; walk.land({ x: t.x, y: t.y, look: t.look }); };')],      # picked on the map from below: you are up again
    'menu/controls.js': [('const w = walk.where(), s = stopNear', 'if (walk.below) return null; const w = walk.where(), s = stopNear')],
}
patch, sums = '', []
for file, edits in EDITS.items():
    base = (R / file).read_text(); new = base
    for old, to in edits: assert new.count(old) == 1 or old.startswith('const goal') and new.count(old), (file, old, new.count(old)); new = new.replace(old, to)
    out = O / file; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(new)
    patch += subprocess.run(['diff', '-u', '--label', 'a/' + file, '--label', 'b/' + file, str(R / file), str(out)], capture_output=True, text=True).stdout
    sums.append(f'{file}: base {hashlib.sha256(base.encode()).hexdigest()[:12]} -> next {hashlib.sha256(new.encode()).hexdigest()[:12]}')
door = O / 'app/metro.js'
if O != T / 'next': shutil.copy(T / 'next/app/metro.js', door)      # the door is written by hand, in next/
sums.append(f'app/metro.js: new {hashlib.sha256(door.read_bytes()).hexdigest()[:12]}')
(O / 'metro.patch').write_text(patch); (O / 'sums.txt').write_text('\n'.join(sums) + '\n')
print('\n'.join(sums))
