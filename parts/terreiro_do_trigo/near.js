// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Alfama's river front (Chafariz d'El-Rei, Terreiro do Trigo, Museu do Fado, cruise terminal) in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addTrigo(scene, kit)   at once: floor.glb (carries the walking), marks_far.glb, painted house rows.  full(): near.glb and the real rows
import { addRows } from '../chiado/rows.js';
import { glaze } from '../windows/glass.js';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';
import { retile } from '../roofs/roofs.js';
import { clothe } from '../walls/surfaces.js';
const DRESS = { dress: g => clothe(g, 'terreiro_do_trigo') };      // stained marble of the fountain, concrete of the terminal
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^trigo_floor_(asphalt|sett|calcada|loose|grass)/;

export async function addTrigo(scene, kit) {
  const [houses, solid, { outline }, floor, marks] = await Promise.all([json('./data/houses.json'), json('./data/solid.json'), json('./place.json'), kit.load('terreiro_do_trigo/floor.glb'), kit.load('terreiro_do_trigo/marks_far.glb', DRESS)]);
  const kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const ground = kit.floor(floor, FLOOR, kinds), rows = addRows(scene, houses), far = [floor, marks], panes = { across: 40, defines: kit.defines }; glaze(marks, { ...panes, frame: 'white' }); scene.add(...far); let real, twin;
  const alone = on => { let top = scene; while (top.parent) top = top.parent; twin ??= top.getObjectByName('terreiro_do_trigo far'); if (twin) twin.visible = !on; }; alone(true);      // the map's own version of this place steps aside while this one stands
  const dress = g => { DRESS.dress(g); lay(g, { outline, walls: solid.walls.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by })), posts: solid.posts.map(([x, y, r]) => ({ x, y, r })), use: .8, only: /^trigo_(asphalt|basalt|sett|calcada|slab|kerb)$/ }); age(g, { only: /^trigo_basalt$/, relaid: .7, sunk: .5, moss: .25 }); age(g, { only: /^trigo_slab$/, relaid: .4, sunk: .5, oil: .4 }); };      // dirt at walls and kerbs, relaid pieces, hollows (parts/ground)
  let job = 0, gone = false;
  return {
    ground, walls: [...rows.walls.filter((_, i) => !houses[i].open), ...solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts: solid.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, [near, green] = await Promise.all([kit.load('terreiro_do_trigo/near.glb', { dress }), kit.load('trees_lamps/trigo_green.glb')]); near.add(green); await rows.full(eye);
      const hedge = green.getObjectByName('bougain'); hedge.position.x -= .58; hedge.position.z -= 1.28; hedge.updateMatrix();      // 1.4 m back: our order named the lower wall, the terrace's stands a metre behind it
      if (gone || my !== job) { kit.drop(near); return; }
      for (const o of near.getObjectsByProperty('isInstancedMesh', true)) if (o.name.includes('young_far')) o.removeFromParent();      // 336 whole trees are 95,000 triangles; the 12-triangle ones looked like green diamonds
      glaze(near, panes); retile(near, /^trigo_clay$/, { colour: 'a8654f', defines: kit.defines }); if (real) kit.drop(real); real = near; scene.add(real); far.forEach(g => g.visible = false);
    },
    light() { job++; if (real) kit.drop(real); real = undefined; rows.light(); far.forEach(g => g.visible = true); },
    update(eye) { alone(true); rows.update(eye); },
    dispose() { gone = true; this.light(); alone(false); rows.dispose(); far.forEach(g => kit.drop(g)); },
  };
}
