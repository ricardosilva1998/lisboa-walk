// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua da Madalena in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addMadalena(scene, kit)   at once: floor.glb (carries the walking, backs and roofs), house rows from far.  full(): part.glb, the rows
import { addRows } from '../chiado/rows.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^madalena_floor_(asphalt|sett|calcada|steps)/;

const gap = (w, f) => { if (!f.open) return [w]; const L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), at = s => [f.a[0] + (f.b[0] - f.a[0]) * s / L, f.a[1] + (f.b[1] - f.a[1]) * s / L], [p, q] = [at(f.open[0]), at(f.open[1])];      // the stair passage: the front's wall in two pieces
  return [{ ...w, bx: q[0], by: q[1] }, { ...w, ax: p[0], ay: p[1] }]; };

export async function addMadalena(scene, kit) {
  const [houses, walls, posts, far] = await Promise.all([json('./data/houses.json'), json('./data/walls.json'), json('./data/posts.json'), kit.load('madalena/floor.glb')]);
  const kinds = {}; far.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, houses), ground = kit.floor(far, FLOOR, kinds); scene.add(far); let real = null, job = 0, gone = false;
  houses.filter(f => !f.id.endsWith('_back') && Math.abs(f.b[0] - f.a[0]) < 2 && f.a[0] < 232).forEach((f, i) => { if (i % 2) return;      // a lantern on every other front along the street
    const u = .12, x = f.a[0] + (f.b[0] - f.a[0]) * u, y = f.a[1] + (f.b[1] - f.a[1]) * u; rows.spot('lamp', x, y, f.base + 6.4, Math.atan2(f.a[0] - f.b[0], f.b[1] - f.a[1])); });
  return {
    ground, walls: [...rows.walls.flatMap((w, i) => gap(w, houses[i])), ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }))], posts: posts.map(([x, y, z]) => ({ x, y, r: .06, z0: z, z1: z + 1 })),
    async full(eye) {
      const my = ++job, part = await kit.load('madalena/part.glb'); await rows.full(eye);
      if (gone || my !== job) return kit.drop(part);
      real = part; scene.add(part); far.visible = false;
    },
    light() { job++; if (real) kit.drop(real); real = null; rows.light(); far.visible = true; },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(far); },
  };
}
