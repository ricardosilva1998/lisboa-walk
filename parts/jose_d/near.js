// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua de São José, south piece (jose_d), in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking), painted house rows, plain roofs. full(): the houses of parts/chiado/rows.js with roofs of parts/roofs, parked cars and posts of parts/kerb, things.glb
import { addRows } from '../chiado/rows.js';
import { kerb } from '../kerb/kerb.js';
import { sideWalls } from '../holes/side.js';
import { lay } from '../ground/lay.js';
import { strew, dashes } from '../ground/strew.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const KINDS = { jose_floor_sett: 'sett', jose_floor_calcada: 'calcada', jose_floor_kerb_calcada: 'calcada' };

const LOOK = { jose_floor_sett: [1.5, 1.32, 1.12], jose_floor_calcada: [1.45, 1.36, 1.2], jose_apron: [1.45, 1.36, 1.2] };      // the shared pictures are dark and bluish; photos 03 to 05 show greyer setts and pale limestone, and so does the ground next door

export async function addJoseD(scene, kit) {
  const [{ outline }, houses, roofs, street, floor, wall] = await Promise.all([json('./place.json'), json('./data/houses.json'), json('./data/roofs.json'), json('./data/street.json'), kit.load('jose_d/floor.glb', { join: true }), kit.load('jose_d/wall.glb', { join: true })]);
  floor.traverse(o => { if (LOOK[o.material?.name]) o.material.color.setRGB(...LOOK[o.material.name]); });
  const ground = kit.floor(floor, /^jose_floor_(sett|calcada|kerb_calcada)$/, KINDS), rows = addRows(scene, houses, { near: 14, dense: true, street: 7, windows: 7, wear: .25, roofs });
  const walls = [...rows.walls, ...street.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts = street.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 }));
  const row = kerb(ground, street.kerbs, { posts, walls, names: street.names, open: .1 });
  lay(floor, { outline, walls: rows.walls, posts, use: .5 });
  const ends = sideWalls(street.sides, kit.defines); scene.add(floor, wall, ends); for (const [name, x, y, z, turn] of street.spots) rows.spot(name, x, y, z, turn);
  let real = [], job = 0, built = 0, gone = false;
  const free = () => { for (const g of real) kit.drop(g); if (real.length) row.drop(kit); real = []; };
  return {
    ground, walls: [...walls, ...row.walls], posts: [...posts, ...row.posts], busy: rows.busy,
    get moving() { if (rows.busy()) built = performance.now(); return performance.now() - built < 900; },      // or houses finished while one stands still stay half transparent
    async full(eye) {
      const my = ++job, got = await Promise.all([kit.load('jose_d/things.glb', { join: true }), kit.load('ground/paint.glb', { dress: strew(ground, street.dashes.flatMap(l => dashes(l, .3, .5).map(path => ({ path, width: .11, step: .3, tone: [.8, .78, .7] })))) }), rows.full(eye), row.load(kit)]);
      if (gone || my !== job) { kit.drop(got[0]); kit.drop(got[1]); return; }
      free(); real = [got[0], got[1]]; scene.add(...real, row.root); this.update(eye);
    },
    light() { job++; free(); rows.light(); },
    update(eye) { if (!eye) return false; const a = rows.update(eye), b = real.length ? row.update(eye) : false; return a || b; },
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(floor); kit.drop(wall); kit.drop(ends); },
  };
}
