// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Our floor against the ground beyond it as the page puts them together (near.js moves our corners with meet()), every 10 cm along every open border, neighbours light or full: no step over 5 cm but at a kerb of theirs.
// node parts/municipio/border.check.mjs [folder of the simple city; without one: the city of r33]
import { load, city } from '../ground/borders.mjs'; import { floorOf } from '../../app/places.js'; import * as THREE from 'three'; import { readFileSync } from 'node:fs';
globalThis.requestAnimationFrame ??= f => setTimeout(f);
const J = n => JSON.parse(readFileSync(new URL(`../${n}`, import.meta.url))), eye = new THREE.Vector3(-150, -4.4, 600), next = city([-320, -690, -70, -530], process.argv[2] ?? 'far/cache/next/far-2200'), inside = (o, x, y) => { let on = false; for (let i = 0, j = o.length - 1; i < o.length; j = i++) if (o[i][1] > y !== o[j][1] > y && x < (o[j][0] - o[i][0]) * (y - o[i][1]) / (o[j][1] - o[i][1]) + o[i][0]) on = !on; return on; };
const stand = async (n, full, ground) => { const s = J(`${n}/place.json`), kit = { load, floor: floorOf, drop() {}, bring() {}, defines: {}, renderer: n === 'comercio' ? undefined : { capabilities: { getMaxAnisotropy: () => 1 } }, far: new THREE.Group(), ground, toSun: new THREE.Vector3(-.766, .643, .025) }, up = await (await import(`../${n}/near.js`))[s.add](new THREE.Scene(), kit); if (full) await up.full?.(eye); return { at: (x, y) => up.ground(x, y), o: s.outline, up }; };
let bad = 0;
for (const [title, names, full] of [['city alone', [], 0], ['neighbours light', ['comercio', 'rua_comercio_west', 'sao_carlos'], 0], ['Comércio full', ['comercio', 'rua_comercio_west', 'sao_carlos'], 1], ['neighbours later', ['comercio', 'rua_comercio_west', 'sao_carlos'], 0]]) {
  const all = []; for (const n of names) all.push(await stand(n, full && n === 'comercio', next));
  let here = title !== 'neighbours later'; const beyond = (x, y) => here && all.find(p => inside(p.o, x, y))?.at(x, y) || next(x, y), us = await stand('municipio', false, beyond), rows = []; here = true; us.up.update(eye, 2);
  for (const [ax, ay, bx, by] of J('municipio/data/walk.json').open) { const l = Math.hypot(bx - ax, by - ay), nx = (by - ay) / l * .06, ny = -(bx - ax) / l * .06; for (let d = .05; d < l; d += .1) { const x = ax + (bx - ax) * d / l, y = ay + (by - ay) * d / l; for (const s of [1, -1]) { const a = us.at(x + nx * s, y + ny * s), b = us.at(x - nx * s, y - ny * s) ? null : beyond(x - nx * s, y - ny * s); if (a && b && Math.abs(a.z - b.z) < 1) rows.push([a.z - b.z, x, y]); } } }
  const high = rows.filter(q => Math.abs(q[0]) > .05), most = rows.reduce((m, q) => Math.abs(q[0]) > Math.abs(m[0]) ? q : m, [0]); bad += high.length > rows.length * .05;
  console.log(title.padEnd(18), rows.length, 'spots,', high.length, 'over 5 cm, most', most.map(v => +v.toFixed(2)).join(' '), high.length ? '| at ' + [...new Set(high.map(q => `${Math.round(q[1])},${Math.round(q[2])}`))].slice(0, 12).join(' ') : '');
}
console.log(bad ? 'FAIL' : 'ok'); process.exit(bad ? 1 : 0);
