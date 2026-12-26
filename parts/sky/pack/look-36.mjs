// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of the new places in a package, and what stands in each view.   python3 tools/slot.py --pics node parts/sky/pack/look-36.mjs <site folder> <out> [name,...]      (CHROME: tools/walkpage.mjs)
import { spawn } from 'node:child_process'; import { mkdirSync, readFileSync } from 'node:fs'; import { resolve } from 'node:path'; import { walkPage } from '../../../tools/walkpage.mjs';
const [site, out, only] = process.argv.slice(2), read = f => JSON.parse(readFileSync(f)), V = {}, add = (place, file, names) => { const d = read(file); for (const n of names) { const v = d[n]; V[`${place}-${n}`] = Array.isArray(v) ? v : [v.pos, v.look, v.mm ?? 24]; } };
add('monte', 'parts/monte/data/views.json', ['below', 'stairs', 'terrace', 'arrive']); add('graca', 'parts/graca/data/views.json', ['below', 'stairs', 'front', 'terrace']);
add('alfama', 'parts/alfama/cams.json', ['garden', 'st_hill', 'se_front', 'saud_long']); add('alfama_core', 'parts/alfama_core/cams.json', ['12-miguel-front', '14-rua-miguel', '17-chafariz']);
add('estrela', 'parts/estrela/views.json', ['front', 'square', 'street', 'bento']); add('alcantara', 'parts/alcantara/views.json', ['alc-gare', 'alc-port', 'alc-museum', 'viaduct', 'city-wall', 'rocha-gare']);
V['bento-front'] = [[-1440, 330, null], [-1500, 352, 47], 22]; const S = read('parts/sao_vicente/page.json').views; for (const n of ['square', 'street-to-arch', 'west-gap']) { const [x, y, a, b, up] = S[n]; V['vicente-' + n] = [[x, y, null], [a, b, up], 24, true]; }      // null: on the ground
V['alfama-hole-a'] = [[618, -340.5, 60.6], [610, -345.5, 59], 24]; V['alfama-hole-b'] = [[717, -429, null], [713, -421, null], 24, true];      // where the city's ground stays (stay36.py)
for (const [n, x, y] of [['alcantara', -3280, -373], ['rocha', -1747, -491], ['rocha2', -1823, -539]]) V['trees-' + n] = [[x + 7, y - 4, null], [x, y, null], 24, true];      // trees that stood above the ground (r36a6)
if (process.env.VIEWS) { for (const k in V) delete V[k]; Object.assign(V, read(process.env.VIEWS)); }      // other views: {name: [[x, y, z or null: on the ground], [x, y, z], mm, true: look's z counts from the ground]}
const PORT = 50000 + process.pid % 8000, server = spawn('python3', ['tools/serve.py', PORT, resolve(site)], { stdio: 'ignore' }); process.on('exit', () => server.kill()); mkdirSync(out, { recursive: true });
const w = await walkPage('vehicles', { width: 1280, height: 853 }), sleep = ms => new Promise(r => setTimeout(r, ms)); let bad = 0;
try {
  w.errors.length = 0; await w.run(`location.href = 'http://127.0.0.1:${PORT}/city/?nobrands&places=${read(site + '/app/places.json').join()}'`);
  for (let i = 0; !(await w.run(`location.port === '${PORT}' && !!window.city?.square?.town?.spots`).catch(() => false)); i++) { if (i > 600) throw new Error('the package did not get ready: ' + w.errors.join('\n')); await sleep(300); }
  await w.run(`document.querySelectorAll('p').forEach(p => { p.style.display = 'none'; })`);
  for (const [n, [pos, look, mm, up]] of Object.entries(V)) {
    if (only && !only.split(',').some(k => n.startsWith(k))) continue; let [x, y, z] = pos, to = [...look]; to[2] ??= -1.2;
    if (z === null) { await w.go([x, y, 90], [to[0], to[1], 80]); for (let i = 0; i < 150; i++) { z = await w.run(`city.square.town.spots.ground(${x}, ${y}, 199)?.z ?? city.square.town.ground(${x}, ${y})`); if (z !== null && await w.run(`!city.square.town.spots.coming(${x}, ${y}) && !city.square.town.missing`)) break; await sleep(300); } if (z === null) { console.log('BAD ', n, 'no ground'); bad++; continue; } z += 1.62; if (up) to[2] += z; }
    await w.go([x, y, z], [to[0] + .5, to[1] + .5, to[2]], mm);
    for (let i = 0; i < 100; i++) { if (await w.run(`(() => { const s = city.square.town.spots, l = [...s.all].sort((a, b) => a.d - b.d).slice(0, 2); return !s.busy && l.every(p => p.full || p.d > 150); })()`)) break; await sleep(300); }      // the two nearest places in full
    await sleep(1500); await w.shot(`${out}/${n}.jpg`, [x, y, z], to, mm);
    console.log(n, JSON.stringify(await w.run(`(() => { const s = city.square.town.spots.all, i = city.renderer.info.render; return [s.filter(p => p.full).map(p => p.folder).join(), (i.triangles / 1e6).toFixed(2) + ' M', i.calls + ' draws']; })()`)));
  }
  console.log('page errors:', w.errors.length, [...new Set(w.errors)].slice(0, 8).join('\n')); bad += w.errors.length;
} finally { await w.close(); }
process.exit(bad ? 1 : 0);
