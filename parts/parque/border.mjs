// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/parque/border.mjs      heights of the avenue's real floor along our common line -> data/border_avenida.json [x, y, z], for land.py. Run again when avenida builds a new ground.
import { readFileSync, writeFileSync } from 'node:fs'; import * as THREE from 'three'; import { load, PARTS } from './offline.mjs'; import { floorOf } from '../../app/places.js';
const { outline } = JSON.parse(readFileSync(new URL('parque/place.json', PARTS))), { outline: them } = JSON.parse(readFileSync(new URL('avenida/place.json', PARTS)));
const g = await load('avenida/ground_5.glb'), floor = floorOf(g, /av_(asphalt|paint|sett|field|rosette|ribbon|kerb|stone|soil|grass|rim|join|band|black|marques|ship)/), out = [];
const far = (x, y) => Math.min(...them.map(([ax, ay], i) => { const [bx, by] = them[(i + 1) % them.length], u = bx - ax, v = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * u + (y - ay) * v) / (u * u + v * v))); return Math.hypot(x - ax - t * u, y - ay - t * v); }));
outline.forEach((a, i) => { const b = outline[(i + 1) % outline.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let s = 0; s < l; s += 1) { const x = a[0] + (b[0] - a[0]) * s / l, y = a[1] + (b[1] - a[1]) * s / l; if (far(x, y) > .1) continue;
  const u = (b[1] - a[1]) / l, v = -(b[0] - a[0]) / l, z = [[u, v], [-u, -v], [0, 0]].map(([p, q]) => floor(x + p * .12, y + q * .12)?.z).find(z => z !== undefined); if (z !== undefined) out.push([x, y, z].map(k => +k.toFixed(3))); } });
writeFileSync(new URL('parque/data/border_avenida.json', PARTS), JSON.stringify(out)); const Z = out.map(p => p[2]); console.log(out.length, 'points', Math.min(...Z), Math.max(...Z));
