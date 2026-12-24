// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Mouraria, the lanes between Martim Moniz and the castle hill, in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addMouraria(scene, kit)   at once: light.glb (floor that carries the walking, never drawn; everything in plain colours), house rows from afar.  full(): near.glb and the houses of parts/chiado/rows.js
import { addRows } from '../chiado/rows.js';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';
import { addStairs, edge } from '../stairs/stairs.js';
import { mouraria } from '../stairs/orders.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^mouraria_floor_(asphalt|sett|calcada|loose|grass|steps)/;

export async function addMouraria(scene, kit) {
  const [{ outline }, ledges, houses, roofs, solid, { spots }, far] = await Promise.all([json('./place.json'), json('../stairs/data/mouraria.json'), json('./data/houses.json'), json('./data/roofs.json'), json('./data/solid.json'), json('./data/spots.json'), kit.load('mouraria/light.glb')]);
  const rows = addRows(scene, houses, { near: 20, roofs }), kinds = {}; for (const [name, x, y, z, turn, s, tint] of spots) rows.spot(name, x, y, z, turn, { s, tint });
  far.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) { kinds[o.material.name] = k[1]; o.visible = false; } }); scene.add(far);
  const worn = g => { lay(g, { outline, walls: [...rows.walls, ...solid.walls.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by }))], posts: solid.posts.map(([x, y, r]) => ({ x, y, r })), use: 1.2, only: /^mouraria_floor_(calcada|sett|steps)/ }); age(g, { only: /^mouraria_floor_calcada_lane$/, relaid: .6, sunk: .6, moss: .5 }); age(g, { only: /^mouraria_floor_steps_tread$/, sunk: .8, moss: .4 }); };      // dirt at walls and kerbs, relaid pieces, hollows, moss (parts/ground)
  const garden = edge({ line: [[525.4, 4.42], [528, 3.92], [530, 3.52], [530.85, 2.98]], top: [32, 32, 32, 32], foot: [28.9, 29, 29.1, 29.15], high: 'r' }, { above: 0, thick: .3, coping: { h: .1, out: .04 } });      // garden wall between two houses at the Coleginho, before the torn upper edge of the bank
  const low = addStairs(scene, kit, [mouraria(ledges), garden]);      // low walls with a coping beside steps in the ground, for light and full
  let real = null, job = 0, gone = false;
  return {
    ground: kit.floor(far, FLOOR, kinds), posts: solid.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), walls: [...rows.walls, ...solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...low.walls],
    async full(eye) {
      const my = ++job, part = await kit.load('mouraria/near.glb', { dress: worn }); await rows.full(eye);
      if (gone || my !== job) { kit.drop(part); return; }
      if (real) kit.drop(real); scene.add(real = part); far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); real = null; rows.light(); far.visible = true; },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); low.dispose(); kit.drop(far); },
  };
}
