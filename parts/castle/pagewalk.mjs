// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walks ways.json in the real page, with the page's own steps, and says where it stops (CHROME: tools/walkpage.mjs).
// SLOT_LIMIT=360 python3 tools/slot.py --pics node parts/castle/pagewalk.mjs [walk|stairs [name,-name ... [numbers]]]      walk: without the five pictures; stairs: eight pictures of the long stairs instead (or only some: 125). -name: the other way round. After parts/alcantara/look.mjs
import { mkdirSync, readFileSync } from 'node:fs'; import { walkPage } from '../../tools/walkpage.mjs';
const ways = JSON.parse(readFileSync(new URL('ways.json', import.meta.url), 'utf8')), out = 'parts/castle/cache/walk'; mkdirSync(out, { recursive: true });
const w = await walkPage('castle', { width: 1920, height: 1080 }); let bad = 0;
const CAMS = [[[455, -333, 78.7], [463, -347, 73.5]], [[452, -344, 78.65], [468, -339, 77.6]], [[446, -318, 78.65], [468, -320, 79.5]], [[424, -325, 78.5], [462, -335, 78.4]], [[424, -346, 78.6], [433, -364, 76.6]]], // the square's south-east corner and south tip
  STAIRS = [[[477, -112.56, 96.07], [463, -84, 80]], [[475.03, -108.63, 95.2], [452, -61, 70]], [[463.93, -85.56, 81.85], [449, -50, 70]], [[448.2, -53.4, 67.22], [458, -73, 73]], [[446.2, -55.5, 67.22], [455, -60.3, 65.9]], [[452.2, -57.5, 67.22], [436, -20, 62]], [[438, -78, 80], [461, -82, 77]], [[466.3, -104.4, null], [474, -104, 90]]]; // the long stairs: from the wall walk, top step, half way, up from the tower, tower's parapet, view from the tower, from the west in the air, from the yard; null: eye 1.62 m over the ground
try {
  const stairs = process.argv[2] === 'stairs'; if (process.argv[2] !== 'walk') for (const [i, [pos, look]] of (stairs ? STAIRS : CAMS).entries()) if (process.argv[4]?.includes(i) ?? true) { pos[2] ??= 1.62 + await w.run(`city.square.town.spots.ground(${pos[0]}, ${pos[1]}, 92)?.z ?? city.square.town.ground(${pos[0]}, ${pos[1]})`); await w.shot(`${out}/${stairs ? 's' : 'v'}${i}.jpg`, pos, look, 24); console.log('picture', i, JSON.stringify(await w.run('(({ fps, triangles, calls }) => ({ fps, triangles, calls }))(city.stats())'))); }
  for (const name of (process.argv[3] ?? 'santa-cruz-square,square-park,park-yard,espirito-santo-bridge,-santa-cruz-square,cozinhas-park,long-stairs,-long-stairs').split(',')) {
    const p = name[0] === '-' ? [...ways[name.slice(1)]].reverse() : ways[name], z0 = await w.run(`city.square.town.spots.ground(${p[0]}, 95)?.z ?? city.square.town.ground(${p[0]})`), t0 = Date.now(); let m, stuck = null, low = 1e9, high = -1e9;
    await w.go([...p[0], z0 + 1.62], [...p[1], z0 + 1.62]); await w.run("city.keys.add('run')");
    for (const [x, y] of p.slice(1)) {
      for (let i = 0; i < 40; i++) {
        m = await w.run('({ x: city.me.x, y: city.me.y, z: city.me.z + city.square.town.drop(city.me.y) })'); low = Math.min(low, m.z); high = Math.max(high, m.z); const d = Math.hypot(x - m.x, y - m.y); if (d < .7) break;
        await w.run(`{ const t = city.square.town, d = t.drop(${m.y}); city.setCamera({ pos: [${m.x}, ${m.y}, ${m.z} + 1.62 - d], look: [${x}, ${y}, ${m.z} + 1.62 - d], mm: 24 }); }`);
        const e = await w.run(`(async () => { await city.walk('f', ${Math.min(d / 4, 4)}); return { x: city.me.x, y: city.me.y }; })()`); if (Math.hypot(e.x - m.x, e.y - m.y) < .15) break;
      }
      if (Math.hypot(x - m.x, y - m.y) >= 1.5) { stuck = [x, y]; break; }
    }
    if (stuck) bad++; console.log(stuck ? 'STUCK' : 'ok   ', name, `at ${m.x.toFixed(1)}, ${m.y.toFixed(1)}, height ${m.z.toFixed(2)}${stuck ? ', on the way to ' + stuck : ''}; heights ${low.toFixed(1)} to ${high.toFixed(1)}, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
    await w.shot(`${out}/${name.replace(/^-/, 'back-')}.jpg`); await w.run("city.keys.delete('run')");
  }
  // from the street straight at our walls: one has to stop in front of them (without lines in walls.json one stood inside and saw the world from below)
  for (const [name, a, b] of [['terrace wall from Rua de Santa Cruz', [470.6, -338.5], [462, -336.5]], ['the same, further up', [476.5, -315], [468, -312.5]], ['spur wall from the east', [463.5, -76], [455, -80]], ['wall moura from the south', [510, -349], [510, -339]]]) {
    const z = await w.run(`city.square.town.spots.ground(${a}, 95)?.z ?? city.square.town.ground(${a})`); await w.go([...a, z + 1.62], [...b, z + 1.62]);
    const e = await w.run(`(async () => { await city.walk('f', 3); return { x: city.me.x, y: city.me.y, z: city.me.z + city.square.town.drop(city.me.y), near: city.square.town.spots.solid(city.me.x, city.me.y, .6).length, touching: city.square.town.spots.solid(city.me.x, city.me.y, .04).length }; })()`), far = Math.hypot(e.x - b[0], e.y - b[1]), ok = far > 2.5 && !e.touching; if (!ok) bad++;
    console.log(ok ? 'stops' : 'FAULT', name, `at ${e.x.toFixed(2)}, ${e.y.toFixed(2)}, height ${e.z.toFixed(2)}, lines within 0.6 m: ${e.near}`); await w.shot(`${out}/stop-${name.replace(/\W+/g, '-')}.jpg`);
  }
  if (w.errors.length) console.log('page errors:', w.errors.slice(0, 8).join('\n'));
} finally { await w.close(); }
process.exit(bad ? 1 : 0);
