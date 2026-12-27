// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node far/beyond.check.mjs     Does every street of the simple city lead on where the map ends? Looks at the whole outline of the map every 2 m: where a street or path reaches it, the land behind must carry (beyond() in tiles.js) within 25 cm of its height, for the walk and for the car (drive/city.js). No browser, half a minute
// Fault planted 27 December: without the land (land: false) 161 streets are named
import { readFileSync } from 'node:fs';
const ROOT = new URL('..', import.meta.url).pathname, read = f => readFileSync(ROOT + f), json = f => JSON.parse(read(f));
globalThis.fetch = async u => { const b = read(u.slice(1)); return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
globalThis.document = { createElementNS: () => ({ addEventListener: (t, f) => t === 'load' && setTimeout(f), removeEventListener() {} }) }; globalThis.self = globalThis;
const { openFar } = await import(ROOT + 'far/tiles.js'), { streets } = await import(ROOT + 'drive/city.js'), far = await openFar({ add() {}, remove() {} }, { around: false, land: true }), car = streets(far), area = json('far/data/index.json').area;
const near = async (x, y) => { const eye = { x, y: 81, z: -y, clone: () => eye, distanceTo: () => 0 }; while (far.follow(eye)) await new Promise(r => setTimeout(r, 2)); };
const turn = Math.sign(area.reduce((s, [x, y], i) => { const [X, Y] = area[(i + 1) % area.length]; return s + x * Y - X * y; }, 0)), ends = new Map(); let spots = 0;
for (let i = 0; i < area.length; i++) {
  const [a, b] = [area[i], area[(i + 1) % area.length]], L = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], out = [u[1] * turn, -u[0] * turn];
  for (let t = 3; t < L - 3; t += 2) {
    const x = a[0] + u[0] * t, y = a[1] + u[1] * t; if (t % 100 < 2 || t === 3) await near(x, y);
    const at = d => [x + out[0] * d, y + out[1] * d], here = far.under(...at(-.4)); if (!here || !/asphalt|sett|tram|lane|square|pavement|path|steps/.test(here.kind)) continue; spots++;
    const seen = [.1, 1, 4, 12, 40].map(d => [far.under(...at(d), here.z + 30), car.ground(...at(d), here.z + 30)]), bad = seen.findIndex(([f, c], k) => !f || !c || Math.abs(f.z - c.z) > .02 || k < 1 && Math.abs(f.z - here.z) > .25);
    if (bad >= 0) { const n = `${here.name || here.kind} ${i}`; if (!ends.has(n)) ends.set(n, [x.toFixed(0), y.toFixed(0), here.z.toFixed(2), JSON.stringify(seen.map(([f]) => f && +f.z.toFixed(2)))]); }
  }
}
for (const [n, v] of ends) console.log('BAD', n, ...v); console.log(spots, 'spots where a street meets the end of the map,', ends.size, 'streets that do not lead on'); process.exit(ends.size > 11 ? 1 : 0);      // 11: walls, bridges and the river bank, judged by their heights only, 27 December (Lost Dogs, Avenida Infante Dom Henrique ...)
