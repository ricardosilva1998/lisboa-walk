// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Calçada do Duque in the shared walk (parts/sky/NOTES.md, "How a new place plugs in"). At once: floor.glb (ground between the flights, walls, bodies), the steps in their light form, the house rows from far; full(): part.glb, steps with worn edges, the rows
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { rest } from '../ground/rest.js';
import { spread } from '../ground/strew.js';
import { duque } from '../ground/duque.js';
import { addStairs, flight } from '../stairs/stairs.js';
import { duqueCourt, duqueBar, DARK_RED } from '../stairs/orders.js';
import { shade } from '../ground/lay-next.js';
import { clothe } from '../walls/surfaces.js';
import { stand, ROOM } from '../baixa_cross/cross.js';
const FLOOR = /^duque_floor_(asphalt|sett|calcada)$/, json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };

const dress = g => { shade(g); clothe(g, 'duque'); };      // old lime plaster without streaks: on a big wall without windows they read as ribs (review, 24 December)
// the page lets every wall throw its shadow with both sides: at the flat sun of the garden wall the front then shades itself in fine upright ribs (24 December; as parts/comercio/near.js)
const alone = g => { g.traverse(o => { if (o.isMesh && /^duque_plaster_/.test(o.material.name)) o.material.shadowSide = THREE.BackSide; }); return g; };

export async function addDuque(scene, kit) {
  const [houses, solid, flights, all, far, props] = await Promise.all([json('./data/houses.json'), json('./data/walls.json'), json('./data/stairs.json'), json('./data/things.json'), kit.load('duque/floor.glb', { dress }).then(alone), kit.load('props/cafe_baixa.glb')]);
  const kinds = {}; far.traverse(o => { const m = o.isMesh && FLOOR.exec(o.material.name); if (m) kinds[o.material.name] = m[1]; });
  await rest(); const floor = kit.floor(far, FLOOR, kinds), under = (x, y) => floor(x, y)?.z, steps = light => addStairs(scene, kit, flights.map((stations, i) => flight({ stations, kind: 'calcada', rise: .146, sides: 'house', ground: under, light, seed: i + 1, band: [3, 4].includes(i) ? undefined : { inset: 1.05, w: .3 }, rails: [{ side: 'middle', kind: 'double', light }] })));
  const roofs = await json('./data/roofs.json'); await rest(); const rows = addRows(scene, houses, { street: 6, wear: 1, roofs }), list = all.filter(t => t[0] !== 'lamp'); await rest(); const things = stand(props, list); await rest(); const low = steps(true); await rest(); scene.add(far, things); const cafe = on => things.children.forEach(o => { if (!/^parasol/.test(o.name)) o.visible = on; }); cafe(false);      // from afar only the parasols
  for (const [kind, x, y, z, turn] of all) if (kind === 'lamp') rows.spot('lamp', x, y, z, turn);
  const at = solid.posts.filter(p => p[2] === .17), M = new THREE.Matrix4();      // where the stone posts really stand: three were ordered a little off
  let rails = [], real = null, high = null, job = 0, gone = false;
  return {
    ground: low.over(floor), walls: [...rows.walls, ...low.walls, ...solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))],
    posts: [...solid.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })), ...list.map(([kind, x, y, z]) => { const [r, h] = ROOM[kind.split('_')[0]]; return { x, y, r, z0: z, z1: z + h }; })],
    async full(eye) { const my = ++job, part = alone(await kit.load('duque/part.glb', { dress })); part.add(...await Promise.all(spread(kit, floor, duque(flights, far)))); const green = await kit.load('trees_lamps/duque_things.glb'); part.add(green); green.traverse(o => { if (o.isInstancedMesh && /^stone_post/.test(o.name)) { at.forEach((p, i) => o.setMatrixAt(i, M.makeTranslation(p[0], p[4] - 1.15, -p[1]))); o.instanceMatrix.needsUpdate = true; o.computeBoundingSphere(); } }); await rows.full(eye); if (gone || real || my !== job) return kit.drop(part); real = part; high = steps(false); rails = [addStairs(scene, kit, duqueCourt({ back: true })), addStairs(scene, kit, duqueBar(), { iron: DARK_RED })]; scene.add(part); far.visible = low.group.visible = false; cafe(true); },
    light() { job++; if (real) { kit.drop(real); high.dispose(); rails.forEach(r => r.dispose()); } real = high = null; rows.light(); far.visible = low.group.visible = true; cafe(false); },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); low.dispose(); rows.dispose(); things.removeFromParent(); things.children.forEach(o => o.dispose()); kit.drop(props); kit.drop(far); },
  };
}
