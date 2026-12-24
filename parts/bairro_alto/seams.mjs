// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/bairro_alto/seams.mjs      the neighbours' floor heights along our outline -> data/seams.json [[x, y, z], ...]; floors.py brings our streets to them. Run it when a neighbour's floor changes
import { readFileSync, writeFileSync } from 'node:fs'; import * as THREE from 'three'; import { load } from '../ground/borders.mjs'; import { floorOf } from '../../app/places.js';
const json = f => JSON.parse(readFileSync(new URL(f, import.meta.url))), us = json('./place.json').outline, out = [], count = {};
const inside = (o, x, y) => { let on = false; for (let i = 0, j = o.length - 1; i < o.length; j = i++) if (o[i][1] > y !== o[j][1] > y && x < (o[j][0] - o[i][0]) * (y - o[i][1]) / (o[j][1] - o[i][1]) + o[i][0]) on = !on; return on; };
const turn = Math.sign(us.reduce((t, p, i) => { const q = us[(i + 1) % us.length]; return t + p[0] * q[1] - p[1] * q[0]; }, 0)) * .15;
for (const n of ['chiado', 'bica', 'sao_roque', 'santa_catarina']) {
  const s = json(`../${n}/place.json`), kit = { load, floor: floorOf, drop() {}, bring() {}, defines: {}, renderer: { capabilities: { getMaxAnisotropy: () => 1 } }, far: new THREE.Group(), ground: () => null, toSun: new THREE.Vector3(-.766, .643, .025) }, { ground } = await (await import(`../${n}/near.js`))[s.add](new THREE.Scene(), kit); count[n] = 0;
  us.forEach((p, i) => { const e = us[(i + 1) % us.length], l = Math.hypot(e[0] - p[0], e[1] - p[1]); if (l < .02) return; const nx = (e[1] - p[1]) / l * turn, ny = -(e[0] - p[0]) / l * turn, m = Math.max(1, Math.round(l / .5));
    for (let c = 0; c < m; c++) { const t = (c + .5) / m, x = p[0] + (e[0] - p[0]) * t, y = p[1] + (e[1] - p[1]) * t; if (!inside(s.outline, x + nx, y + ny)) continue; const h = ground(x + nx, y + ny); if (h) { out.push([x, y, h.z - nx * (h.sx ?? 0) - ny * (h.sy ?? 0)].map(v => +v.toFixed(3))); count[n]++; } } });
}
writeFileSync(new URL('./data/seams.json', import.meta.url), JSON.stringify(out)); console.log('points along each neighbour', count); process.exit(0);
