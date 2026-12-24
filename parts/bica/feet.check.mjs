// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// How far the plinth's lower edge hangs above the pavement before each front, and whether the pavement reaches the wall.   node parts/bica/feet.check.mjs [folder with floor.glb and houses.json]
import { readFileSync } from 'node:fs'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { floorOf } from '../../app/places.js'; import { bender, prepare } from '../chiado/rows.js';
const d = process.argv[2] ?? 'parts/bica', b = readFileSync(`${d}/${'floor.glb'}`), glb = await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), ''), ground = floorOf(glb.scene, /^bica_floor_(sett|calcada|steps|edge)$/);
const H = prepare(JSON.parse(readFileSync(process.argv[3] ?? `${d}/data/houses.json`))); let n = 0, open = 0, high = [];
for (const f of H) { const L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), u = [(f.b[0] - f.a[0]) / L, (f.b[1] - f.a[1]) / L], o = [u[1], -u[0]], B = bender(f); let worst = 0, at = 0, none = 0, m = 0;
  for (let y = .1; y < L; y += .2) { const p = r => [f.a[0] + u[0] * y + o[0] * r, f.a[1] + u[1] * y + o[1] * r], g = ground(...p(.3)), near = ground(...p(.13)); if (!g) continue; m++; n++; if (!near) none++; const z = f.base + B.ground(y) - g.z; if (Number.isNaN(z)) throw new Error('no height ' + f.id); if (z > worst) { worst = z; at = y; } }
  open += none; if (m) high.push([worst, f.id, at, L, none, m]); }
high.sort((a, b) => b[0] - a[0]); console.log(n, 'spots,', open, 'where the floor does not reach the wall; plinth higher than .15 m above the floor at', high.filter(q => q[0] > .15).length, 'of', high.length, 'fronts');
for (const [w, id, at, L, no, m] of high.slice(0, 24)) console.log(id.padEnd(18), 'plinth hangs', w.toFixed(2), 'at', at.toFixed(1), 'of', L.toFixed(1), 'open', no, '/', m);
