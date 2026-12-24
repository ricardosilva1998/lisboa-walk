// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Palácio de Belém, Praça Afonso de Albuquerque, riding school and coach museum in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking), marks_far.glb and the painted far version of the house rows.  full(): PARTS and the real rows
import { addRows } from '../chiado/rows.js';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';
import { addRoofs } from '../roofs/roofs.js';
import { wearModel } from '../walls/wear.js';
import { glaze } from '../windows/glass.js';
import { belem, museum } from '../windows/zones.js';

const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^belemp_floor_(asphalt|sett|calcada|loose|grass)/;
const worn = o => o.material.name === 'belemp_gardenwall' && { kind: 'plaster', much: 1, ground: -6.1 };

export async function addBelemPalace(scene, kit) {
  const [place, solid, fronts, list, floor, marks] = await Promise.all([json('./place.json'), json('./data/solid.json'), json('./data/houses.json'), json('./data/roofs.json'), kit.load('belem_palace/floor.glb'), kit.load('belem_palace/marks_far.glb')]);
  const kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const walls = solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts = solid.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ground = kit.floor(floor, FLOOR, kinds), far = [floor, marks], rows = addRows(scene, fronts, { near: 14, dense: true }), roofs = addRoofs(scene, list, { defines: kit.defines });
  scene.add(...far); let real = [], job = 0, gone = false;
  return {
    ground, walls, posts,
    async full(eye) {
      const my = ++job, got = await Promise.all([
        kit.load('belem_palace/near.glb', { dress: g => { wearModel(g, worn); lay(g, { outline: place.outline, walls, posts }); age(g, { only: /^belemp_floor_gravel$/, sunk: .7, moss: .3 }); age(g, { only: /^belemp_sett(_dark)?$/, relaid: .6, sunk: .5, oil: .3 }); return g; } }),
        kit.load('belem_palace/things.glb', { join: true }),
        kit.load('belem_palace/pines.glb', { join: true }),
        kit.load('belem_palace/oranges.glb', { join: true }),
        kit.load('trees_lamps/belem_square.glb'),
        kit.load('props/tram_belem_palace.glb'),
      ]);
      await Promise.all([rows.full(eye), roofs.full()]);
      if (gone || my !== job) return got.forEach(g => kit.drop(g));
      belem(got[0], kit.defines); museum(got[0], kit.defines);      // palace and museum first: the line below takes every pane that is left
      glaze(got[0], { across: 60, frame: 'white', defines: kit.defines });
      real.forEach(g => kit.drop(g)); real = got; scene.add(...got); far.forEach(g => g.visible = false);
    },
    light() { job++; real.forEach(g => kit.drop(g)); real = []; rows.light(); roofs.light(); far.forEach(g => g.visible = true); },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); roofs.dispose(); far.forEach(g => kit.drop(g)); },
  };
}
