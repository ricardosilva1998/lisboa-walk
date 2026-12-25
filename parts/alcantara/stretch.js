// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// One piece of the riverside in the shared walk (rocha, alcantara, junqueira). Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor.glb (carries the walking, always there), trees over 16 m.   full(): part.glb (rails, wires, window bars, rocks) and the near trees
import * as THREE from 'three';
import { addTrees } from './trees.js';
import { lay } from '../ground/lay.js';
import { spread, parallel } from '../ground/strew.js';
import { age } from '../ground/age.js';
import { LISTS, AGE } from '../ground/riverside.js';
import { glaze } from '../windows/glass.js';
import { wearModel } from '../walls/wear.js';
const KINDS = { asphalt: 'asphalt', concrete: 'calcada', yard: 'calcada', gravel: 'gravel', paving: 'calcada', grass: 'grass', track: 'gravel', bank: 'calcada', hidden: 'steps' }, FLOOR = /^riv_floor_/, WOOD = 'cais_do_sodre/trees_';
// shared kits: paving on small stones and asphalt (13:06) and glass (15:10) are released by 3 KITS, 23 December; dirt stays off until main has seen its pictures, ?kits in the address to look at it
// glass by name: riv_glass = house windows, riv_tall_glass = station fronts, museum, sheds: bars of their own and left as plain dark glass, no room behind (house rooms showed curtains, halls were as pale as the wall; photos 806, 714, 616), riv_band_glass = office house 155614383 beside the swing bridge
const KITS = new URLSearchParams(globalThis.location?.search).has('kits');
// quay: file of parts/props with this place's bollards and lamps, in the order of data/order_spots.json; heights from there, so they follow every build.
// trees: file of parts/trees_lamps with trees of this place's own (nodes <kind> and <kind>_far); instead: the kinds of data/trees.json they stand for.
const EDGE = [[-3018, -264.7], [-3000, -266.7], [-2980, -269.7], [-2960, -273.2], [-2940, -277.3], [-2920, -282.2], [-2909, -284.9]], worn = (a, b, width) => ({ path: [a, b], width, tone: [1.05, 1.03, .98], step: 4 });      // south edge of Avenida 24 de Julho at the museum
const PAVED = { alcantara: { worn: [worn([-2875.62, -346.79], [-2870.52, -289.01], 25), worn([-3012.7, -324.63], [-2887.69, -335.68], 14), { area: [[-3433.5, -548.62], [-3354.7, -555.59], [-3391.21, -522.24], [-3430.86, -518.74]], turn: -.0881, tone: [1.25, 1.22, 1.15] }],      // round the Museu do Oriente, photo 802: setts and Portuguese paving instead of the port's slabs; last one: the station's forecourt from ground/riverside.js up to the track, photo 806
  pale: [{ path: parallel(EDGE, -4.2), width: 7.6, step: 3 }, { path: [[-3012, -287.7], [-2892, -298.3]], width: 3.4, step: 3 }], kerb: [{ path: parallel(EDGE, -.2), width: .32, step: 3 }] } };
const listed = (folder, floor) => { const l = { ...LISTS[folder] }; for (const [k, v] of Object.entries(PAVED[folder] ?? {})) l[k] = [...(l[k] ?? []), ...v.map(s => s.area ? { ...s, of: floor } : s)]; return l; };
export async function addStretch(scene, kit, folder, { trees: file, instead = [], quay } = {}) {
  const json = async f => { const r = await fetch(new URL(`../${folder}/data/${f}.json`, import.meta.url)); if (!r.ok) throw new Error(`${folder}/data/${f}.json: ${r.status}`); return r.json(); };
  const dress = g => wearModel(g, o => /^riv_plaster$/.test(o.material.name) && { kind: 'plaster', much: .8, ground: -6.2 });
  const [spots, walls, places, { outline }, far, wood, own] = await Promise.all([quay && json('order_spots'), json('walk'), json('trees'), json('../place'), kit.load(`${folder}/floor.glb`, KITS ? { dress } : {}), kit.load(`${WOOD}far.glb`), file && kit.load(file)]), kinds = Object.fromEntries(Object.entries(KINDS).map(([k, v]) => [`riv_floor_${k}`, v]));
  const ground = kit.floor(far, FLOOR, kinds), lines = walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), trees = addTrees(Object.fromEntries(Object.entries(places).filter(([k]) => !instead.includes(k)))), all = Object.values(places).flat(), eye0 = new THREE.Vector3(1e6, 0, 0), posts = [...all.map(([x, y, z, , s]) => ({ x, y, r: .2 * s, z0: z - .5, z1: z + 2.5 })), ...(quay ? [...spots.bollards.map(p => [...p, .28]), ...spots.street_lamps.map(p => [...p, .15])] : []).map(([x, y, z, , r]) => ({ x, y, r, z0: z - .5, z1: z + 2.5 }))]; let real = null, job = 0, gone = false;
  far.traverse(o => { if (o.material?.name === 'riv_floor_hidden') o.visible = false; }); lay(far, { outline, walls: lines, posts, use: .7, only: /^riv_floor_(asphalt|paving)$/ }); for (const how of AGE[folder] ?? []) age(far, how); glaze(far, { match: /^riv_glass$/, across: 60, frame: 'white', stone: .12, defines: kit.defines }); glaze(far, { match: /^riv_band_glass$/, across: 200, frame: 'white', defines: kit.defines });
  const close = on => own?.traverse(o => { if (o.isMesh) { o.visible = (/_far$/.test(o.name) || /_far$/.test(o.parent.name)) !== on; o.castShadow = on; o.receiveShadow = true; } }); close(false); if (own) scene.add(own);
  trees.take(wood); trees.set(eye0, false); scene.add(far, trees.group);
  const stand = g => { const m = new THREE.Matrix4(); g.traverse(o => { if (!o.isInstancedMesh) return; const list = spots[o.name === 'lamps' ? 'street_lamps' : 'bollards']; for (let i = 0; i < o.count; i++) if (list[i]) { o.getMatrixAt(i, m); m.elements[13] = list[i][2]; o.setMatrixAt(i, m); } o.castShadow = o.receiveShadow = true; }); };
  const light = () => { job++; trees.drop(); real?.forEach(g => kit.drop(g)); real = null; close(false); trees.set(eye0, false); };
  return {
    ground, walls: lines, posts,
    async full(eye) { const my = ++job, got = await Promise.all([kit.load(`${folder}/part.glb`), kit.load(`${WOOD}near.glb`), ...(quay ? [kit.load(quay, { dress: stand })] : []), ...spread(kit, ground, listed(folder, far), { then: g => lay(g, { outline, walls: lines, posts, use: .7 }) })]); if (gone || my !== job) return got.forEach(g => kit.drop(g)); real = got; scene.add(got[0], ...got.slice(2)); trees.take(got[1]); close(true); trees.set(eye ?? eye0, true); },
    light, update: eye => !!real && trees.set(eye, true),
    dispose() { gone = true; light(); kit.drop(trees.group); kit.drop(wood); if (own) kit.drop(own); kit.drop(far); },
  };
}
