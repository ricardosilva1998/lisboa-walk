// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// This place in the real walk: every room on foot from the street door and from the passage, as a visitor does it, and what the page draws there (draws, triangles, longest pause; pauses count only on a quiet machine)
// At every point the room must also be drawn, not black: the page shows only two places in full, so this place loads its rooms itself.
// python3 tools/slot.py --pics node parts/santo_antao/page.mjs [other places, as sao_domingos] [--out folder [--only door,court]]: afterwards also the pictures of views.json      (CHROME: slot.py sends it to the MacBook)
import { mkdirSync, readFileSync } from 'node:fs'; import { parseArgs } from 'node:util'; import { walkPage } from '../../tools/walkpage.mjs';
const { values: o, positionals } = parseArgs({ allowPositionals: true, options: { out: { type: 'string' }, only: { type: 'string' } } });
const A = [8.1, 251.5], d = [0.31096, -0.95042], W = (u, v) => [A[0] + d[0] * u - d[1] * v, A[1] + d[1] * u + d[0] * v], C = [12.37, 16.89], c = (x, y) => W(C[0] + x, C[1] + y);      // frame of the Casa do Alentejo, middle of its courtyard
const LOBBY = [W(10.95, 1.79), W(12.35, 3.21)];      // inside the street door: a glazed lobby, only the leaf towards the hall's right side stands open (1.01 m)
const WAYS = {
  'Alentejo: door, hall, stair, courtyard': [W(10.9, 0.3), ...LOBBY, W(11.4, 9.8), c(-1, -5.4), c(-0.8, -4.4), c(-0.8, -2.6), c(-1.7, 0), c(0, 2.4)],
  'Alentejo: up the steps, round the walk': [c(0, 2.4), c(0, 5), c(4.9, 5.2), c(5.6, 0), c(3, 0), c(2, -2), c(-1, -5.4)],
  'Alentejo: back out to the door': [c(-1, -5.4), W(11.4, 9.8), ...LOBBY.toReversed(), W(10.9, 0.3)],
  'Tronco: passage, yard, back': [[-51, 399], [-60.3, 396.4], [-64, 398], [-70, 411], [-64, 398], [-60.3, 396.4], [-51, 399]],
};
const places = ['santo_antao', ...positionals].join(','), w = await walkPage(places, { width: 1280, height: 853 }), at = () => w.run('({ x: city.me.x, y: city.me.y })'); let bad = 0;
// is the room behind this door drawn, and its black panel gone?
const drawn = (k) => w.run(`(() => { let room = false, black = false; city.square.town.scene.traverseVisible((o) => { if (o.isMesh) { room ||= o.name.startsWith('${k}__'); black ||= o.name.startsWith('shut${k}'); } }); return room && !black; })()`);
const come = async (k) => { for (let i = 0; i < 300 && !(await drawn(k)); i++) await new Promise((r) => setTimeout(r, 200)); if (!(await drawn(k))) throw new Error(`${k} is not drawn at its own door: ` + w.errors.join('\n').slice(0, 1500)); };
try {
  await w.go([...W(10.9, 0.3), 2.6], [...W(11.6, 3.6), 2.6]); await come('inside');
  await w.run(`window.gaps = []; window.long = []; { let seen = {}; let last = performance.now(); (function f() { const n = performance.now(); gaps.push(n - last); const i = city.renderer.info, now = { shaders: i.programs.length, pictures: i.memory.textures, shapes: i.memory.geometries }; if (n - last > 100) long.push(Math.round(n - last) + ' ms at ' + city.me.x.toFixed(1) + ',' + city.me.y.toFixed(1) + Object.keys(now).filter((k) => now[k] !== seen[k]).map((k) => ' ' + k + ' ' + seen[k] + '>' + now[k]).join('')); seen = now; last = n; requestAnimationFrame(f); })(); }`);      // long: where the picture stood still, and what came to the graphics card in that moment
  for (const [name, way] of Object.entries(WAYS)) {
    const room = name.startsWith('Tronco') ? 'passage' : 'inside', g0 = await w.run(`city.square.town.spots.ground(${way[0]}, 9)?.z ?? null`); let z = g0 ?? 0, low = z, high = z, stuck = null, black = 0; await w.go([...way[0], z + 1.62], [...way[1], z + 1.62]); await come(room); await w.run('gaps.length = long.length = 0');
    for (const to of way.slice(1)) {
      let p = await at(), left = Math.hypot(to[0] - p.x, to[1] - p.y);
      for (let n = 0; left > 0.35 && n < 40; n++) {
        const g = await w.run(`city.square.town.spots.ground(${p.x}, ${p.y}, ${z + 1})?.z ?? null`); if (g !== null) z = g; low = Math.min(low, z); high = Math.max(high, z);
        await w.run(`{ const t = city.square.town, f = t.drop(${p.y}); city.setCamera({ pos: [${p.x}, ${p.y}, ${z + 1.62} - f], look: [${to}, ${z + 1.62} - f], mm: 24 }); }`); await w.run(`city.walk('f', ${Math.min(1, Math.max(0.2, left / 3))})`);
        p = await at(); left = Math.hypot(to[0] - p.x, to[1] - p.y);
      }
      if (!(await drawn(room))) black++;
      if (left > 0.35) { stuck = `${left.toFixed(1)} m before ${to.map((v) => v.toFixed(1))}, at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}`; break; }
    }
    const pause = await w.run('Math.round(Math.max(...gaps))'), s = await w.run('city.stats()'); if (stuck || black) bad++;
    console.log(stuck ? 'STUCK' : black ? 'BLACK' : 'ok   ', name, stuck ?? '', black ? `room not drawn at ${black} points` : '', `| floor ${low.toFixed(2)} to ${high.toFixed(2)} | ${(s.triangles / 1e6).toFixed(2)} M / ${s.calls} | longest pause ${pause} ms`);
    for (const l of await w.run('long')) console.log('        pause', l);
  }
  if (o.out) {
    mkdirSync(o.out, { recursive: true });
    for (const [name, [pos, look, mm]] of Object.entries(JSON.parse(readFileSync(new URL('./views.json', import.meta.url))))) {
      if (o.only && !o.only.split(',').includes(name)) continue;
      await w.shot(`${o.out}/${name}.jpg`, pos, look, mm); const s = await w.run('city.stats()'); console.log('picture', name.padEnd(18), `${(s.triangles / 1e6).toFixed(2)} M / ${s.calls}`);
    }
  }
  if (w.errors.length) { bad++; console.log('errors on the page:', [...new Set(w.errors)].join('\n').slice(0, 2000)); }
} catch (e) { bad++; console.log('FAILED', e.message); } finally { await w.close(); }
process.exit(bad ? 1 : 0);
