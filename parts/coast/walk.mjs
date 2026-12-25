// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walks data/ways.json there and back in the real page (/city/) with its own keys and mouse, tries places where one must be stopped, and measures the frames.
// python3 tools/slot.py --web node parts/coast/walk.mjs [out folder]      (CHROME: see tools/walkpage.mjs). The place need not be in app/places.json.
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'; import { join } from 'node:path';
import { walkPage } from '../../tools/walkpage.mjs';
const out = process.argv[2] ?? 'parts/coast/cache/walk', ways = JSON.parse(readFileSync(new URL('data/ways.json', import.meta.url))); mkdirSync(out, { recursive: true });
// from, towards, seconds, most metres one may get
const SHUT = { 'railing of the promenade': [[-21868, 5894], [-21868, 5870], 5, 12], 'parapet of the west stairs': [[-22038, 6020], [-22028, 6020], 4, 6], 'into the sea': [[-21850, 5850], [-21850, 5700], 20, 70] };
const w = await walkPage('coast', { width: 1920, height: 1080 }), log = []; let bad = 0; const say = t => { console.log(t); log.push(t); };
try {
  const t0 = Date.now(); await w.go([-21881, 5880, -5.6], [-21876, 5893, -5.6]);
  for (let i = 0; !(await w.run(`(p => !!p?.up && !!p.full)(city.square.town.spots.all.find(p => p.folder === 'coast'))`)); i++) { if (i > 200) throw new Error('place not there: ' + w.errors.join('\n').slice(0, 900)); await new Promise(r => setTimeout(r, 200)); }
  say(`full form there after ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  await w.run(`window.gaps = []; { let l = performance.now(); (function f() { const n = performance.now(); gaps.push(n - l); l = n; requestAnimationFrame(f); })(); }
    window.steer = ([x, y]) => { const v = city.camera.getWorldDirection(city.camera.position.clone()), a = Math.atan2(-v.z, v.x), b = Math.atan2(y - city.me.y, x - city.me.x), d = Math.atan2(Math.sin(b - a), Math.cos(b - a)); city.renderer.domElement.dispatchEvent(new MouseEvent('mousemove', { movementX: -d / .0018, buttons: 1, bubbles: true })); };
    window.key = (code, down) => dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', { code }));
    window.feet = () => city.camera.position.y - ${1.62} + city.square.town.drop(city.me.y);
    window.follow = async (path, limit) => { key('KeyW', 1); key('ShiftLeft', 1); const t = performance.now(); let lo = 99, hi = -99, i = 1; for (; i < path.length; i++) { let best = 1e9, since = performance.now(); for (;;) { const d = Math.hypot(path[i][0] - city.me.x, path[i][1] - city.me.y), n = performance.now(), z = feet(); lo = Math.min(lo, z); hi = Math.max(hi, z); if (d < .6) break; if (d < best - .05) { best = d; since = n; } if (n - since > 2000 || n - t > limit * 1000) { key('KeyW'); key('ShiftLeft'); return { stuck: i, x: city.me.x, y: city.me.y, z, lo, hi }; } steer(path[i]); await new Promise(r => setTimeout(r, 30)); } } key('KeyW'); key('ShiftLeft'); return { x: city.me.x, y: city.me.y, z: feet(), lo, hi, s: (performance.now() - t) / 1000 }; }; 0`);
  const put = async ([x, y], [u, v]) => { const z = await w.run(`city.square.town.ground(${x}, ${y})`); if (z === null) throw new Error('no floor at ' + [x, y]); await w.go([x, y, z + 1.62], [u, v, z + 1.62]); await w.run('gaps.length = 0'); };
  const frames = async () => { const g = JSON.parse(await w.run('JSON.stringify(gaps)')).sort((a, b) => a - b); return g.length ? `frame ${g[g.length >> 1].toFixed(1)} ms, 95 % under ${g[Math.floor(g.length * .95)].toFixed(0)}, longest ${g.at(-1).toFixed(0)}, over 100 ms: ${g.filter(v => v > 100).length}` : 'no frames'; };
  for (const [name, way] of Object.entries(ways)) for (const [dir, path] of [['there', way], ['back', [...way].reverse()]]) {
    await put(path[0], path[1]); const a = await w.run('feet()'), r = await w.run(`follow(${JSON.stringify(path)}, 60)`), f = await frames(); if (r.stuck) bad++;
    say(`${r.stuck ? 'STUCK' : 'ok   '} ${name} ${dir}: ${(a + 10.3).toFixed(1)} -> ${(r.z + 10.3).toFixed(1)} m above the sea (lowest ${(r.lo + 10.3).toFixed(1)}, highest ${(r.hi + 10.3).toFixed(1)}) at ${r.x.toFixed(1)}, ${r.y.toFixed(1)}${r.stuck ? ' on the way to point ' + r.stuck : ''} | ${f}`);
    await w.shot(join(out, `${name}-${dir}.jpg`));
  }
  for (const [name, [from, to, s, most]] of Object.entries(SHUT)) { await put(from, to); await w.run(`follow([${JSON.stringify(from)}, ${JSON.stringify(to)}], ${s})`); const m = await w.run('({ x: city.me.x, y: city.me.y, z: feet() })'), d = Math.hypot(m.x - from[0], m.y - from[1]); if (d > most) bad++; say(`${d > most ? 'NOT STOPPED' : 'stopped'} ${name}: ${d.toFixed(1)} m, ${(m.z + 10.3).toFixed(1)} m above the sea`); await w.shot(join(out, name.replaceAll(' ', '-') + '.jpg')); }
  say(`page errors: ${w.errors.length ? [...new Set(w.errors)].slice(0, 6).join(' | ') : 'none'}`);
} catch (e) { bad++; say('FAILED ' + e.message); } finally { writeFileSync(join(out, 'walk.txt'), log.join('\n') + '\n'); await w.close(); }
process.exit(bad ? 1 : 0);
