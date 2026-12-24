// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/nova_do_almada/check.mjs: near.js without a browser, the neighbours' floors and the simple city (cache/city.json, floor.py) round it. No hole, no step over 10 cm, borders included.
// A kerb of the simple city that runs along our border (13.5 cm there today) is counted apart, not as a failure. Neighbours are taken as built: some bend their floor to ours when both stand.
import assert from 'node:assert/strict'; import { readFileSync, existsSync } from 'node:fs'; import * as THREE from 'three'; import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'; import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { floorOf } from '../../app/places.js';
import { registerHooks } from 'node:module'; registerHooks({ resolve: (f, c, next) => next(/^\/(parts|app)\//.test(f) ? new URL('../..' + f, import.meta.url).href : f, c) });
const { meet } = await import('../comercio/near.js');
const HERE = new URL('./', import.meta.url), PARTS = new URL('../', import.meta.url);
globalThis.fetch = async u => { const b = String(u).endsWith('/data/houses.json') ? '[]' : readFileSync(new URL(u));   // ground only: the house kit needs a browser (rows.check.mjs checks the houses)
  return { ok: true, json: async () => JSON.parse(b) }; };
const bare = o => { if (Array.isArray(o)) return o.map(bare); if (o && typeof o === 'object') return Object.fromEntries(Object.entries(o).filter(([k]) => !/Texture$|^images$|^textures$|^samplers$/.test(k)).map(([k, v]) => [k, bare(v)])); return o; };
async function load(path) {
  const f = readFileSync(new URL(path, PARTS)), n = f.readUInt32LE(12), j = Buffer.from(JSON.stringify(bare(JSON.parse(f.subarray(20, 20 + n))))), pad = Buffer.concat([j, Buffer.alloc(-j.length & 3, 32)]), head = Buffer.alloc(20), rest = f.subarray(20 + n);
  head.write('glTF'); head.writeUInt32LE(2, 4); head.writeUInt32LE(20 + pad.length + rest.length, 8); head.writeUInt32LE(pad.length, 12); head.write('JSON', 16); const all = Buffer.concat([head, pad, rest]);
  return (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(all.buffer.slice(all.byteOffset, all.byteOffset + all.length), '')).scene;
}
// the simple city, and the floors of the neighbours that stand
const tris = JSON.parse(readFileSync(new URL('cache/city.json', HERE))), pos = new Float32Array(tris.length * 9);
tris.forEach((t, i) => { for (let k = 0; k < 3; k++) pos.set([t[3 * k], t[3 * k + 2], -t[3 * k + 1]], 9 * i + 3 * k); });
const cityMesh = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(pos, 3)), new THREE.MeshBasicMaterial()); cityMesh.material.name = 'city';
const city = floorOf(cityMesh, /^city$/), near = [], roots = [];
for (const [file, only] of [['crucifixo/floor.glb', /^crucifixo_floor_/], ['sao_carlos/floor.glb', /^sc_floor_/], ['conceicao_west/floor.glb', /^conceicao_west_floor_/], ['municipio/floor.glb', /^municipio_plain_/], ['chiado/glb/floor_light.glb', /^far_/]]) {
  assert(existsSync(new URL(file, PARTS)), 'neighbour floor missing: ' + file); roots.push([file.split('/')[0], await load(file), only]); near.push(floorOf(roots.at(-1)[1], only));
}
const outside = (x, y, top) => { let g = null; for (const f of near) { const h = f(x, y, top); if (h && !(g?.z >= h.z)) g = h; } return g ?? city(x, y, top); };
const scene = new THREE.Scene(), kit = { load, floor: floorOf, drop: g => g.removeFromParent(), ground: outside, defines: {} }, { addNovaDoAlmada } = await import('./near.js'), up = await addNovaDoAlmada(scene, kit);
// Teatro São Carlos and Praça do Município bend their floors to the ground round them once ours stands (their walk.json, comercio's meet)
roots.forEach(([place, root, only], i) => { if (place === 'sao_carlos' || place === 'municipio') { meet(root, JSON.parse(readFileSync(new URL(place + '/data/walk.json', PARTS).pathname.replace('sao_carlos/data/', 'sao_carlos/'))).open, (x, y, top) => up.ground(x, y, top) ?? city(x, y, top)); near[i] = floorOf(root, only); } });
const O = JSON.parse(readFileSync(new URL('place.json', HERE))).outline, D = JSON.parse(readFileSync(new URL('data/osm.json', HERE)));
const inside = (P, x, y) => { let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) if ((P[i][1] > y) !== (P[j][1] > y) && x < (P[j][0] - P[i][0]) * (y - P[i][1]) / (P[j][1] - P[i][1]) + P[i][0]) c = !c; return c; };
const houses = [...D.ways.filter(w => 'building' in w.tags && w.p.length > 3).map(w => w.p), ...D.areas.filter(w => 'building' in w.tags).map(w => w.p[0])];
const edgeDist = (x, y) => Math.min(...O.map(([ax, ay], i) => { const [bx, by] = O[(i + 1) % O.length], dx = bx - ax, dy = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy))); return Math.hypot(ax + t * dx - x, ay + t * dy - y); }));
// inside: no hole, no step between points .2 m apart
const xs = O.map(p => p[0]), ys = O.map(p => p[1]), S = .2; let holes = [], steps = [], n = 0;
for (let x = Math.min(...xs) + .05; x < Math.max(...xs); x += S) for (let y = Math.min(...ys) + .05; y < Math.max(...ys); y += S) {
  if (!inside(O, x, y) || edgeDist(x, y) < .03) continue; n++; const a = up.ground(x, y); if (!a) { holes.push([+x.toFixed(1), +y.toFixed(1)]); continue; }
  for (const [u, v] of [[x + S, y], [x, y + S]]) { if (!inside(O, u, v)) continue; const b = up.ground(u, v); if (!b || Math.abs(b.z - a.z) <= .08) continue; let last = a.z, jump = 0; for (let k = 1; k <= 10; k++) { const c = up.ground(x + (u - x) * k / 10, y + (v - y) * k / 10); if (!c) continue; if (Math.abs(c.z - last) > Math.abs(jump)) jump = c.z - last; last = c.z; } if (Math.abs(jump) > .1) steps.push([+x.toFixed(1), +y.toFixed(1), +jump.toFixed(3)]); }      // a step is a sudden jump: looked at again every 2 cm
}
// borders: 6 cm inside against 6 cm outside, wherever no house stands behind
let worst = 0, border = [], kerbs = [], gaps = [], m = 0;
O.forEach(([ax, ay], i) => {
  const [bx, by] = O[(i + 1) % O.length], L = Math.hypot(bx - ax, by - ay); let nx = (by - ay) / L, ny = -(bx - ax) / L;
  if (inside(O, (ax + bx) / 2 + nx * .06, (ay + by) / 2 + ny * .06)) [nx, ny] = [-nx, -ny];
  for (let s = .1; s < L - .05; s += .2) {
    const x = ax + (bx - ax) * s / L, y = ay + (by - ay) * s / L, u = x + nx * .06, v = y + ny * .06; if (houses.some(h => inside(h, x + nx * .6, y + ny * .6) || inside(h, u, v)) || up.walls.some(w => { const dx = w.bx - w.ax, dy = w.by - w.ay, t = Math.max(0, Math.min(1, ((x - w.ax) * dx + (y - w.ay) * dy) / (dx * dx + dy * dy))); return Math.hypot(w.ax + t * dx - x, w.ay + t * dy - y) < .15; })) continue;
    const a = up.ground(x - nx * .06, y - ny * .06); if (!a) continue; const b = outside(u, v, a.z + 1); m++;
    if (!b) { gaps.push([+x.toFixed(1), +y.toFixed(1)]); continue; } const d = Math.abs(b.z - a.z); const own = Math.abs((city(u, v, a.z + 1)?.z ?? 1e9) - (city(x - nx * .06, y - ny * .06, a.z + 1)?.z ?? -1e9)), at = [+x.toFixed(2), +y.toFixed(2), +(b.z - a.z).toFixed(3)]; if (d > .1 && own > .1 && d <= own + .01) kerbs.push(at); else { worst = Math.max(worst, d); if (d > .1) border.push(at); }
  }
});
// the near model lies where one walks
await up.full(new THREE.Vector3(-119, 1, 440)); const fine = floorOf(scene.children.find(c => c.visible), /^nova_do_almada_floor_(asphalt|sett|calcada(?!_kerb)|steps)/); let off = 0;
for (let y = -540; y < -322; y += 1.7) for (let x = -124; x < -115; x += .9) { const a = up.ground(x, y), b = fine(x, y); if (inside(O, x, y) && a) off = Math.max(off, b ? Math.abs(a.z - b.z) : 9); }
const show = l => l.length + (l.length ? ' e.g. ' + JSON.stringify(l.filter((_, i) => i % Math.ceil(l.length / 8) === 0)) : '');
console.log(`inside: ${n} points, holes ${show(holes)}, steps over 10 cm ${show(steps)}`);
console.log(`borders: ${m} points, no ground beyond ${show(gaps)}, over 10 cm ${show(border)}, city kerbs along the border ${show(kerbs)}, worst ${(worst * 100).toFixed(1)} cm`);
console.log(`near model against walked floor: ${(off * 100).toFixed(1)} cm`);
assert(n > 40000 && m > 100 && !holes.length && !steps.length && !gaps.length && !border.length && off < .02); console.log('ok');
