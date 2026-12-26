// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua de São José, north piece (nos. 112-187), in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addJoseB(scene, kit)   at once: floor.glb (carries the walking), things.glb (ground floors the house kit does not have, grilles, racks, cables), the fronts from far.  full(): part.glb, the fronts, parked cars and signs
import { addRows } from '../chiado/rows.js';
import { kerb } from '../kerb/kerb.js';
import { dress } from './dress.mjs';

const json = async (p) => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^jose_floor_(sett|calcada)/;

export async function addJoseB(scene, kit) {
  const [houses, roofs, solid, spots, far, things] = await Promise.all([json('./data/houses.json'), json('./data/roofs.json'), json('./data/solid.json'), json('./data/spots.json'), kit.load('jose_b/floor.glb'), kit.load('jose_b/things.glb')]);
  const kinds = {};
  far.traverse((o) => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, houses, { near: 14, dense: true, street: 7, dress, roofs, wear: .3 });
  const ground = kit.floor(far, FLOOR, kinds);
  const walls = [...rows.walls, ...solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))];
  const posts = solid.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 }));
  const row = kerb(ground, spots.lines, { posts, walls, names: spots.names, open: 0 });
  walls.push(...row.walls);
  posts.push(...row.posts);
  for (const [name, x, y, z, turn] of spots.spots) rows.spot(name, x, y, z, turn);
  let real = null, job = 0, gone = false;
  scene.add(far, things);
  return {
    ground,
    walls,
    posts,
    busy: () => rows.busy(),
    async full(eye) {
      const my = ++job, [part] = await Promise.all([kit.load('jose_b/part.glb'), row.load(kit)]);
      await rows.full(eye);
      if (gone || my !== job) { kit.drop(part); if (gone) row.drop(kit); return; }
      real = part;
      scene.add(part, row.root);
      far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); real = null; row.drop(kit); rows.light(); far.visible = true; },
    update(eye) { const moved = real && row.update(eye); return rows.update(eye) || moved; },
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); kit.drop(things); },
  };
}
