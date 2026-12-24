// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Bica street with its lift in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addBica(scene, kit)   at once: floor.glb (carries the walking, backs, station, cars), house rows from far.  full(): part.glb, the rows
import { addRows } from '../chiado/rows.js';
import { wearModel } from '../walls/wear.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^bica_floor_(sett|calcada|steps|edge)$/;

// both yellow fronts get the dirt of the walls kit. ground: a plane through the feet of the two fronts, 8.75 m apart in height
const dress = g => wearModel(g, o => o.material.name === 'bica_plaster' && { kind: 'plaster', much: 1, ground: [222.4439, 0.1786, 0.2466] });

// The foot of a house, from the plinth down into the ground, took the dirtiest line of the wall's dirt picture: a black wedge along the sloping pavement. It takes the picture at 80 cm (as parts/alecrim/near.js),
// and the strip under the plinth (eight corners a piece, last in the wall: bendWall() in parts/chiado/rows.js) goes 6.4 m down instead of 1.4
function cleanFoot(h) {
  for (const g of [h.full, h.light]) {
    const { uv, position: p, acol } = g.attributes, strip = (i, x) => Math.abs(p.getX(i) - x) < .0005;
    for (let i = 0; i < uv.count; i++) if (uv.getY(i) < 0) uv.setY(i, .8 / h.wall.y);
    for (let i = p.count - 8; i >= 0 && strip(i, .102) && strip(i + 5, .102) && strip(i + 6, -.05); i -= 8) {
      p.setZ(i, p.getZ(i) - 5); p.setZ(i + 1, p.getZ(i + 1) - 5);
      for (let k = i; k < i + 8; k++) { uv.setY(k, .8 / h.wall.y); acol.array[4 * k + 3] = Math.max(236, acol.array[4 * k + 3]); }
    }
    g.computeBoundingSphere();
  }
}

export async function addBica(scene, kit) {
  const [houses, walls, far] = await Promise.all([json('./data/houses.json'), json('./data/walls.json'), kit.load('bica/floor.glb', { dress })]);
  const kinds = {}; far.traverse(o => { const m = o.isMesh && FLOOR.exec(o.material.name); if (m) kinds[o.material.name] = m[1] === 'edge' ? 'calcada' : m[1]; });
  const rows = addRows(scene, houses, { dress: cleanFoot }), ground = kit.floor(far, FLOOR, kinds); scene.add(far); far.traverse(o => { if (o.name === 'bica_walk') o.visible = false; }); let real = null, job = 0, gone = false;
  return {
    ground, walls: [...rows.walls, ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }))], posts: [],
    async full(eye) {
      const my = ++job, part = await kit.load('bica/part.glb', { dress }); await rows.full(eye);
      if (gone || my !== job) return kit.drop(part);
      real = part; scene.add(part); far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); real = null; rows.light(); far.visible = true; },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); },
  };
}
