# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Does the browser ask for every model file with the version number? Rossio, the car, then Chiado. Run in a package folder:
python3 tools/slot.py --pics zsh parts/sky/pack/stamp-check.sh <package folder>     (needs CHROME, from slot.py)"""
import pathlib, sys
src = pathlib.Path('publish/check.mjs').read_text().split('\n')
a = next(i for i, l in enumerate(src) if l.startswith("  if (only('walk'))")); b = next(i for i, l in enumerate(src) if l.startswith('} finally'))
test = r"""  await until('window.joined?.car || window.drive || performance.getEntriesByType("resource").some(e => /megane/.test(e.name))', 60);
  await js("walk.land({ x: -438.2, y: -222.6, look: [-450.4, -229.2, 38] })"); await until('asked.some(u => /chiado.glb.floor\\.glb/.test(u))', 90); await sleep(3000);
  const all2 = [...new Set(await js('return asked'))].filter(u => /\/parts\/.*\.glb/.test(u)), bare = all2.filter(u => !/\?v=\d{12}$/.test(u));
  for (const u of all2.filter(u => /megane|chiado.glb.floor/.test(u))) console.log('ask ', u.replace(/^https?:..[^/]*/, ''));
  console.log('numbers', [...new Set(all2.map(u => u.split('?v=')[1]))].join(' '), 'model files', all2.length, 'without a number:', bare.map(u => u.replace(/^https?:..[^/]*/, '')).join(' ') || 'none');
  for (const f of ['chiado/glb/floor.glb', 'chiado/glb/floor_light.glb', 'vehicles/megane.glb']) must(all2.some(u => u.includes('/parts/' + f + '?v=')), f + ' asked for with a number');"""
out = '\n'.join(src[:a] + [test] + src[b:])
nav = "await send('Page.navigate', { url: url + '/menu/' });"; assert out.count(nav) == 1
out = out.replace(nav, "await send('Page.addScriptToEvaluateOnNewDocument', { source: 'window.asked = []; new PerformanceObserver(l => { for (const e of l.getEntries()) asked.push(e.name); }).observe({ type: \"resource\", buffered: true });' }); " + nav)
pathlib.Path('publish/stamp-check.mjs').write_text(out)
