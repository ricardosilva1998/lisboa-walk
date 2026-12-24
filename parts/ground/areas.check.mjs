// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/ground/areas.check.mjs     lists that cut whole pieces out of a floor (cds.js, duque.js), laid on the real floor.glb without a browser: how much lies, triangles, and a plan in cache/areas-*.json
import { readFileSync, writeFileSync } from 'node:fs'; import { floorOf } from '../../app/places.js'; import { load } from './borders.mjs'; import { strips } from './strew.js'; import { cds } from './cds.js'; import { duque } from './duque.js';
const json = f => JSON.parse(readFileSync(new URL(f, import.meta.url))), shoe = p => Math.abs(p.reduce((s, a, i) => { const b = p[(i + 1) % p.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0)) / 2;
for (const [name, file, only, list] of [['cds', 'cais_do_sodre/floor.glb', /^cds_ground_/, cds], ['duque', 'duque/floor.glb', /^duque_floor_(asphalt|sett|calcada)$/, (ground, g) => duque(json('../duque/data/stairs.json'), g)]]) {
  const g = await load(file), kinds = {}; g.updateMatrixWorld(true); g.traverse(o => { if (o.isMesh) kinds[o.material.name] = o.material.name; }); const ground = floorOf(g, only, kinds), all = {}; let n = 0, bad = 0;
  for (const [model, shapes] of Object.entries(list(ground, g))) { all[model] = []; shapes.forEach((s, i) => {
    const { position: p, uv, color } = strips(ground, [{ ...s, wear: 0 }]); let m = 0; for (let k = 0; k < p.length; k += 9) m += Math.abs((p[k + 3] - p[k]) * (p[k + 8] - p[k + 2]) - (p[k + 5] - p[k + 2]) * (p[k + 6] - p[k])) / 2;
    if (p.concat(uv, color).some(v => !Number.isFinite(v)) || p.length / 3 !== uv.length / 2 || p.length !== color.length) bad++; n += p.length / 9; all[model].push(...p.map(v => +v.toFixed(3)));
    const want = s.area ? shoe(s.area) : s.width * s.path.slice(1).reduce((l, q, j) => l + Math.hypot(q[0] - s.path[j][0], q[1] - s.path[j][1]), 0); console.log(name, model, i, `${m.toFixed(1)} of ${want.toFixed(1)} m2`); if (m < .1 * want) bad++; }); }
  writeFileSync(new URL(`./cache/areas-${name}.json`, import.meta.url), JSON.stringify(all)); console.log(name, n, 'triangles,', Object.keys(all).length, 'draws', bad ? `${bad} BAD` : 'AREAS OK'); if (bad) process.exitCode = 1;
}
