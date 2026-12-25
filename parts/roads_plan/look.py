# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Pictures of the painted roads in a copy of the page:  python3 parts/roads_plan/look.py <page copy: parts/roads_plan/cache/page = cp -RP far/cache/look/piece> <paint folder> <out folder> '[[[x,y,z],[look],mm],...]' [bare]
Heights are true ones. bare: without the paint, for before and after."""
import json, os, shutil, subprocess, sys
R = '.'; site, paint, out, views = sys.argv[1:5]; root = f'{R}/{site}'; D = f'{R}/{out}'; os.makedirs(D, exist_ok=True)
shutil.rmtree(f'{root}/paint', ignore_errors=True); shutil.copytree(f'{R}/{paint}', f'{root}/paint'); shutil.copy2(f'{R}/parts/roads_plan/paint.js', f'{root}/paint/paint.js')
f = lambda p: '[%s,%s,%s-city.square.town.drop(%s)]' % (p[0], p[1], p[2], p[1]); c = ['{pos:%s,look:%s,mm:%s}' % (f(p), f(l), m) for p, l, m in json.loads(views)]
add = '' if 'bare' in sys.argv else "const { addPaint } = await import('/paint/paint.js'), P = await addPaint(q.town.scene, '/paint/'); const at = %s; for (const [x, y] of at) while (P.follow(x, y)) await wait(.1);" % json.dumps([p[:2] for p, _, _ in json.loads(views)])
js = '(async () => { const q = city.square, wait = s => new Promise(r => setTimeout(r, s * 1000)); await q.filled; await q.together; for (let i = 0; !q.town.spots && i < 100; i++) await wait(.1); city.setCamera(%s); %s await wait(8); return "paint " + q.town.scene.children.filter(o => o.name === "road_paint").length; })()' % (c[0], add)
r = subprocess.run(['python3', 'tools/slot.py', '--pics', 'node', 'parts/sky/cache/w/cshot2.mjs', '--res', '1280x853', '--js', js, '--cams', ';'.join(c), '--shot', D], cwd=R, env={**os.environ, 'ROOT': root + '/', 'PAGE': 'places='}, capture_output=True, text=True)
print('\n'.join(l[:600] for l in (r.stdout + r.stderr).split('\n') if not l.startswith(('[warn', '{pos'))))
