// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Where a visitor can go and what stands in the way, without a browser (some seconds): node parts/torre_belem/floors.mjs
// Runs near.js on the finished part.glb, far.glb and floor.glb. Writes floor.json (walls and boulders, for near.js) and eyes.json (for lean.mjs).
// Fails when the floor people stand on is missing or lies elsewhere than what they see: then they would sink.
import { readFileSync, writeFileSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { floorOf } from '../../app/places.js';
import { addNearTorreBelem, addTorreBelem } from './near.js';

const HERE = new URL('./', import.meta.url),
  io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
async function group(file) {
  const all = new THREE.Group(),
    mats = new Map();
  for (const n of (await io.read(new URL(file, HERE).pathname)).getRoot().listNodes())
    for (const p of n.getMesh()?.listPrimitives() ?? []) {
      const g = new THREE.BufferGeometry(),
        name = p.getMaterial().getName(),
        at = p.getAttribute('POSITION'),
        v = new Float32Array(3 * at.getCount());
      for (let i = 0, e = []; i < at.getCount(); i++) v.set(at.getElement(i, e), 3 * i);
      g.setAttribute('position', new THREE.BufferAttribute(v, 3)).setIndex(new THREE.BufferAttribute(Uint32Array.from(p.getIndices().getArray()), 1));
      if (!mats.has(name)) mats.set(name, Object.assign(new THREE.MeshStandardMaterial(), { name }));
      const o = new THREE.Mesh(g, mats.get(name));
      o.name = n.getName();
      o.applyMatrix4(new THREE.Matrix4().fromArray(n.getWorldMatrix()));
      all.add(o);
    }
  return all;
}
globalThis.fetch = async (u) => {
  const f = readFileSync(new URL('../..' + new URL(u, HERE).pathname.replace(/^.*(?=\/parts\/)/, ''), HERE));
  return { ok: true, json: async () => JSON.parse(f), arrayBuffer: async () => f.buffer };
};
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture();
const kit = { load: (f) => group(f.split('/')[1]), floor: floorOf, drop() {} },
  place = await addTorreBelem(new THREE.Scene(), kit), // light version only
  near = addNearTorreBelem(new THREE.Scene(), new THREE.Group());
GLTFLoader.prototype.loadAsync = async () => ({ scene: await group('part.glb') });
await near.load();
console.time('walk');

const turn = (-27.6 * Math.PI) / 180, // place.py
  S = 0.25,
  X = (i, j) => [-7079.82 + S * (i * Math.cos(turn) - j * Math.sin(turn)), -264.03 + S * (i * Math.sin(turn) + j * Math.cos(turn))];
const asked = new Map(); // every place is asked for from up to four sides
const free = (x, y, h) => {
  const k = `${x},${y},${h}`;
  if (!asked.has(k)) asked.set(k, clear(x, y, h));
  return asked.get(k);
};
const clear = (x, y, h) => {
  if (near.inside(x, y, h)) return false;
  // small disc: the shared walk keeps its own distance from every wall; a railing is thinner than one step
  for (const r of [0.07, 0.14, 0.2]) for (let a = 0; a < 24; a++) if (near.inside(x + r * Math.cos((a * Math.PI) / 12), y + r * Math.sin((a * Math.PI) / 12), h)) return false;
  return true;
};
// from the quay: up 1.1 m, down 1.2 m, steps of 25 cm, as the walk does
const key = (i, j, h) => `${i},${j},${Math.round(h)}`,
  begin = [40 / S, 21.5 / S, -7.85],
  todo = [begin],
  seen = new Set([key(...begin)]),
  out = [],
  runs = new Map();
while (todo.length) {
  const [i, j, h] = todo.pop();
  out.push([i, j, h]);
  for (const [di, dj] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const p = [i + di, j + dj],
      [x, y] = X(...p),
      [u, v] = [p[0] * S, p[1] * S];
    if (Math.hypot(u - 0.7, v + 18) > 76) continue;
    const g = near.under(x, y, h + 1.1),
      room = u > 7 && u < 9.6 && v < -3.2 && v > -8 && h < -7; // the dark room behind the door is only for looking in
    if (!g || room || g.z < h - 1.2 || !free(x, y, g.z)) {
      const k = [di, dj, di ? i : j].join();
      if (!runs.has(k)) runs.set(k, []);
      runs.get(k).push([di ? j : i, h]);
    } else if (!seen.has(key(...p, g.z))) {
      seen.add(key(...p, g.z));
      todo.push([...p, g.z]);
    }
  }
}
// walls: every edge one may not cross, in project metres with the free side on the left
const walls = [];
for (const [k, list] of runs) {
  const [di, dj, line] = k.split(',').map(Number),
    lines = [];
  list.sort((a, b) => a[0] - b[0]);
  for (const [t, h] of list) {
    const l = lines.find((l) => t - l.b <= 1 && Math.abs(h - l.h) < 0.5);
    if (l) Object.assign(l, { b: t, h, lo: Math.min(l.lo, h), hi: Math.max(l.hi, h) });
    else lines.push({ a: t, b: t, h, lo: h, hi: h });
  }
  for (const { a, b, lo, hi } of lines) {
    const at = (t) => (di ? X(line + di / 2, t) : X(t, line + dj / 2)),
      e = [at(a - 0.5), at(b + 0.5)];
    if (!(di > 0 || dj < 0)) e.reverse(); // going up v with the free side at lower u, and so on
    walls.push([...e[0], ...e[1], lo - 0.1, hi + 1.8].map((c) => +c.toFixed(2)));
  }
}
console.timeEnd('walk');
// the outermost edge of the sand may lie a millimetre beside the test point: then ask 5 cm further on
const stand = (x, y, top) => [[0, 0], [0.05, 0], [-0.05, 0], [0, 0.05], [0, -0.05]].map(([a, b]) => place.ground(x + a, y + b, top)?.z).find((z) => z !== undefined) ?? null;
const gaps = out.map(([i, j, h]) => [+(i * S).toFixed(2), +(j * S).toFixed(2), +h.toFixed(2), stand(...X(i, j), h + 1.1)]),
  none = gaps.filter((q) => q[3] === null),
  off = gaps.filter((q) => q[3] !== null && Math.abs(q[3] - q[2]) > 0.05);
console.log(out.length, 'places,', walls.length, 'walls; the floor people stand on is missing at', none.length, 'places, more than 5 cm off what they see at', off.length);
if (process.argv.includes('--gaps')) writeFileSync(new URL('cache/gaps.json', HERE), JSON.stringify([...none, ...off]));
// the footbridge up to the door, the sand and the quays must be reachable, the river not
const got = (u, v, z) => out.some(([i, j, h]) => Math.abs(i * S - u) < 0.6 && Math.abs(j * S - v) < 0.6 && Math.abs(h - z) < 0.5),
  bad = Object.entries({ bridge: [37.1, 18, -7.85], 'end of the bridge': [14, 3.7, -7.68], door: [8.4, -2, -7.48], sand: [0, 20, -8.7], 'west quay': [-50, 28, -6.6], 'east quay': [60, 16, -6.6] }).filter(([, q]) => !got(...q));
if (out.length < 80000 || bad.length) throw new Error(`cannot walk to: ${bad.map((b) => b[0])} (${out.length} places)`);
// boulders above the knee: x, y, radius, foot, top. Here and not from stones.json, which only the full version needs
const posts = JSON.parse(readFileSync(new URL('stones.json', HERE)))
  .filter((r) => r[7] > 0.35)
  .map(([, x, y, z, , a, b, c]) => [x, y, 0.8 * Math.min(a, b), z - c, z + 0.8 * c].map((v) => +v.toFixed(2)));
writeFileSync(new URL('floor.json', HERE), JSON.stringify({ walls, posts }));
const eyes = new Map();
for (const [i, j, h] of out) eyes.set([i, j].map((c) => Math.round((c * S) / 2)) + ',' + Math.round(h), [...X(i, j), h + 1.6].map((c) => +c.toFixed(1)));
writeFileSync(new URL('eyes.json', HERE), JSON.stringify([...eyes.values()]));
if (none.length || off.length > out.length / 200) throw new Error('the floor has holes: see --gaps');
