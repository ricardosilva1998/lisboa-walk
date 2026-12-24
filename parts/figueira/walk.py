#!/usr/bin/env python3
# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# python3 parts/figueira/walk.py [from [to]]      walks routes from..to (all by default; split over three runs side by side) of data/routes.json (check.mjs writes it) on foot in the shared page: a way out another part or the simple city closes shows here
import json, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[2]
js = """(async () => { await city.square.filled; await city.square.together; const wait = s => new Promise(r => setTimeout(r, s * 1000)), out = [];
for (const [name, path] of Object.entries(%s)) { for (const back of [false, true]) { const P = back ? [...path].reverse() : path; let [x, y] = P[0], stuck = null;
  city.setCamera({ pos: [x, y, 1.7], look: [P[1][0], P[1][1], 1.7] }); await wait(.3);
  for (const [tx, ty] of P.slice(1)) { for (let n = 0; n < 200 && !stuck; n++) { const d = Math.hypot(tx - x, ty - y); if (d < .15) break; city.setCamera({ pos: [x, y, 1.7], look: [tx, ty, 1.7] }); const at = await city.walk('f', Math.min(d / 1.5 + .05, 2)); x = at.x; y = at.y; if (Math.hypot(tx - at.x, ty - at.y) > d - .05) {      // a post or trunk dead ahead: step round it as a person would, to one side then the other
      for (const turn of [.9, -.9, 1.5, -1.5]) { const h = Math.atan2(ty - y, tx - x) + turn; city.setCamera({ pos: [x, y, 1.7], look: [x + Math.cos(h) * 5, y + Math.sin(h) * 5, 1.7] }); const s = await city.walk('f', .7); city.setCamera({ pos: [s.x, s.y, 1.7], look: [tx, ty, 1.7] }); const on = await city.walk('f', 1); x = on.x; y = on.y; if (Math.hypot(tx - x, ty - y) < d - .5) break; }
      if (Math.hypot(tx - x, ty - y) > d - .3) stuck = [+x.toFixed(1), +y.toFixed(1), 'toward', tx, ty]; } } if (stuck) break; }
  out.push((stuck ? 'STUCK ' : 'walked ') + name + (back ? ' back' : ' out') + (stuck ? ' at ' + stuck.join(' ') : ' to ' + x.toFixed(1) + ' ' + y.toFixed(1))); } }
return out.join(' | '); })()""" % json.dumps(dict(list(json.loads((R / 'parts/figueira/data/routes.json').read_text()).items())[slice(*(int(a) for a in sys.argv[1:3]) if sys.argv[1:] else (None,))]))
W = R / 'parts/sky/cache/w'
sys.exit(subprocess.run(['python3', 'tools/slot.py', '--pics', 'node', W / 'cshot2.mjs', '--res', '640x360', '--js', js, '--cams', '{pos:[115,-40,2],look:[110,-60,5],mm:24}', '--shot', R / f"parts/figueira/cache/walk{''.join(sys.argv[1:2])}"], cwd=R, env={**__import__('os').environ, 'ROOT': f'{R}/', 'PAGE': 'places=figueira'}).returncode)
