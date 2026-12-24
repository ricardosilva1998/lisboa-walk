// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The lanes of Alfama below Portas do Sol, in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in"; same pieces as parts/alfama/near.js.
//   addAlfamaCore(scene, kit)   at once: floor.glb (carries the walking, shells of the houses), the church from afar and painted house rows.  full(): near.glb and the real rows
import { addRows } from '../chiado/rows.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^alfama_floor_(asphalt|sett|calcada|loose|grass|steps)/, NEAR = ['near', 'street', 'lanes', 'miguel'];

export async function addAlfamaCore(scene, kit) {
  const [houses, walls, floor, church] = await Promise.all([json('./data/houses.json'), json('./data/walls.json'), kit.load('alfama_core/floor.glb'), kit.load('alfama_core/miguel_far.glb')]), kinds = {};
  floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, houses), ground = kit.floor(floor, FLOOR, kinds); scene.add(floor, church); let real = [], job = 0, gone = false;
  return {
    ground, walls: [...rows.walls, ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }))], posts: [],
    async full(eye) { const my = ++job, all = await Promise.all(NEAR.map(n => kit.load(`alfama_core/${n}.glb`))); await rows.full(eye); if (gone || my !== job) { all.forEach(g => kit.drop(g)); return; } real = all; scene.add(...all); floor.visible = church.visible = false; },
    light() { job++; real.forEach(g => kit.drop(g)); real = []; rows.light(); floor.visible = church.visible = true; },
    update: eye => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); kit.drop(floor); kit.drop(church); },
  };
}
