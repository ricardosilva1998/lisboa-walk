// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua Nova do Almada in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addNovaDoAlmada(scene, kit)   at once: floor.glb (carries the walking), house rows from far (data/houses.json).  full(): part.glb, the rows
import { addRows } from '../chiado/rows.js';
import { dress } from './dress.mjs';
import { lay, shade } from '../ground/lay-next.js';
import { rails } from '../ground/rails.js';

const json = async (p) => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^nova_do_almada_floor_(asphalt|sett|calcada|steps)/;

export async function addNovaDoAlmada(scene, kit) {
  const [{ outline }, houses, roofs, walk, far] = await Promise.all([json('./place.json'), json('./data/houses.json'), json('./data/roofs.json'), json('./data/walk.json'), kit.load('nova_do_almada/floor.glb')]);
  const kinds = {};
  far.traverse((o) => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = houses.length ? addRows(scene, houses, { street: 9, dress, roofs }) : null;
  // some kerb faces of the simple city lean: a slit of a few cm with no floor in it, so the floor beside it answers
  const floor = kit.floor(far, FLOOR, kinds), ground = (x, y, top) => floor(x, y, top) ?? floor(x - .04, y, top) ?? floor(x + .04, y, top) ?? floor(x - .08, y, top);
  shade(far);
  let real = null, job = 0, gone = false;
  scene.add(far);
  return {
    ground,
    walls: [...rows?.walls ?? [], ...walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))],
    posts: [],
    async full(eye) {
      const my = ++job, part = await kit.load('nova_do_almada/part.glb');
      await rows?.full(eye);
      if (gone || my !== job) return kit.drop(part);
      lay(part, { outline, walls: [...rows?.walls ?? [], ...walk.walls.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by }))] });
      rails(part);
      real = part;
      scene.add(part);
      far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); real = null; rows?.light(); far.visible = true; },
    update: (eye) => rows?.update(eye),
    dispose() { gone = true; this.light(); rows?.dispose(); kit.drop(far); },
  };
}
