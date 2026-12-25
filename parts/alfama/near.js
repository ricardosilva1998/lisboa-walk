// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Alfama, the tram 28 way, in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addAlfama(scene, kit)   at once: floor.glb (carries the walking, shells of houses), painted house rows, the churches from far.  full(): near.glb, things.glb, rows, the churches
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { wearModel } from '../walls/wear.js';
// Solid bands. The walk feels a wall only within 5 cm of its line and steps 15 cm, so it slipped through a single line (20:07): lines every 9 cm, from the street face inwards.
// Chao da Feira: the castle's terrace wall, whose far version is only a picture (the near castle has its own, the two do not disturb each other); Rua da Saudade: the low end of its retaining wall, where the drop alone does not stop one
const band = (P, z0, z1) => P.slice(1).flatMap(([x, y], i) => Array.from({ length: 9 }, (_, k) => [x, y + k * .09, P[i][0], P[i][1] + k * .09, z0, z1]));
const BANDS = [...band([[479.4, -341.7], [499.2, -343.6], [522, -344.1], [544.1, -344.6], [566.9, -346]], 62, 69), ...band([[529, -566.25], [531.2, -565.5], [533.7, -564.8]], 29, 33)];
// the palace and its stone tower have no tall chimneys (photos 31, 33): taken out of the walls the house tool made
function trim(o, houses) {
  if (!o.isMesh || o.isInstancedMesh) return; const e = o.matrix.elements, f = houses.find(q => /^w98550235_[35]$/.test(q.id) && Math.abs(e[12] - q.a[0]) < .01 && Math.abs(e[14] + q.a[1]) < .01); if (!f?.eave && !f?.top) return;
  const g = o.geometry, p = g.attributes.position, top = f.top - (f.base ?? Math.max((Math.max(...f.z) + Math.min(...f.z)) / 2, Math.max(...f.z) - 1.22)) + 1.1, high = i => p.getX(i) > -4.9 && p.getX(i) < -2.9 && p.getZ(i) > top, old = g.index.array, keep = [];
  for (let i = 0; i < old.length; i += 3) if (!(high(old[i]) && high(old[i + 1]) && high(old[i + 2]))) keep.push(old[i], old[i + 1], old[i + 2]); g.setIndex(keep);
}
// the covered way into Patio de Dom Fradique starts in this front: its shutter, the sill and the dark box behind it go, view.py fradique() stands there
const WAY = 'r3310878_6', gap = f => { const [y, w, h] = f.shops[0]; return [y - w / 2, y + w / 2, h]; };
function open(h) {
  if (h.f.id !== WAY) return; const [a, b, top] = gap(h.f), from = new THREE.Matrix4().copy(h.M).invert(), at = new THREE.Vector3(); let gone = 0;
  h.list = h.list.filter(q => { at.setFromMatrixPosition(q.m).applyMatrix4(from); const out = q.name === 'shutter' && at.y > a && at.y < b; gone += out; return !out; }); if (gone !== 1) console.error('covered way: shutters taken out', gone);
  for (const k of ['full', 'light']) { const g = h[k], p = g.attributes.position, old = g.index.array, keep = [], sill = i => p.getX(i) > -.65 && p.getX(i) < .12 && p.getY(i) > a - .02 && p.getY(i) < b + .02 && p.getZ(i) < .16, inside = i => p.getX(i) < -.2 && p.getY(i) > a - 1.1 && p.getY(i) < b + 1.1 && p.getZ(i) < top + .6, back = i => p.getX(i) < -.35;
    for (let i = 0; i < old.length; i += 3) { const t = [old[i], old[i + 1], old[i + 2]]; if (!(t.every(inside) && t.some(back)) && !t.every(sill)) keep.push(...t); } g.setIndex(keep); }
}
const beside = (w, f) => { const [a, b] = gap(f), p = s => [w.bx + (w.ax - w.bx) * s / f.L, w.by + (w.ay - w.by) * s / f.L]; return [[b, f.L], [0, a]].map(([s, e]) => { const [bx, by] = p(s), [ax, ay] = p(e); return { ...w, ax, ay, bx, by }; }); };      // rows.js walls run from b to a
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^alfama_floor_(asphalt|sett|calcada|loose|grass|steps)/;
const FAR = ['floor', 'se_far', 'antonio_far', 'luzia_far'], NEAR = ['near', 'things', 'se', 'antonio', 'luzia', 'street'];

// soft stains on the lime wash of the terrace walls; darker foot along the yard behind the passage (plane of its ground, 70 cm off at most)
const worn = o => o.material.name === 'alfama_whitewash' && { kind: 'plaster', much: .8, calm: .7, ground: /^portas_edge/.test(o.name) || /^portas_edge/.test(o.parent?.name) ? [168.251, -.2902, -.1699] : 0 }, DRESS = { near: { dress: g => wearModel(g, worn) } };
export async function addAlfama(scene, kit) {
  const [houses, solid, things, churches, ...far] = await Promise.all([json('./data/houses.json'), json('./data/solid.json'), json('./data/things.json'), json('./data/churches.json'), ...FAR.map(n => kit.load(`alfama/${n}.glb`))]);
  const floor = far[0], kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, houses, { dress: open }), ground = kit.floor(floor, FLOOR, kinds); scene.add(...far); let real = [], job = 0, gone = false;
  const free = g => kit.drop(g), line = w => Array.isArray(w) ? { ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] } : w, post = p => Array.isArray(p) ? { x: p[0], y: p[1], r: p[2], z0: p[3], z1: p[4] } : p;
  function spread(kit_) {      // one InstancedMesh for every mesh of a thing that stands in several places
    const out = new THREE.Group(), by = Map.groupBy(things.instances, i => i.node), at = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1); kit_.updateMatrixWorld(true);
    for (const [name, list] of by) { const src = kit_.getObjectByName(name); if (!src) { console.error(`things.glb has no "${name}"`); continue; } const home = src.matrixWorld.clone().invert();
      src.traverse(o => { if (!o.isMesh) return; const m = new THREE.InstancedMesh(o.geometry, o.material, list.length), rel = home.clone().multiply(o.matrixWorld); list.forEach((i, k) => m.setMatrixAt(k, at.compose(new THREE.Vector3(i.x, i.z, -i.y), new THREE.Quaternion().setFromAxisAngle(up, i.rot * Math.PI / 180), one).multiply(rel))); m.castShadow = m.receiveShadow = true; m.name = name; m.computeBoundingSphere(); out.add(m); }); }
    return out;
  }
  // the cathedral and Santo Antonio carved only from close by: from Chao da Feira, 220 m off, all that carving cost 2 to 5 ms a frame. Metres to the building's outline; 10 m between on and off, so that it does not flicker
  const pairs = ['se', 'antonio'].map(n => { const simple = far[FAR.indexOf(n + '_far')], { min, max } = new THREE.Box3().setFromObject(simple); return [NEAR.indexOf(n), simple, e => Math.hypot(Math.max(min.x - e.x, 0, e.x - max.x), Math.max(min.z - e.z, 0, e.z - max.z))]; });
  function carved(eye) { let turned = false; if (real.length) for (const [i, simple, away] of pairs) { const g = real[i], on = away(eye) < (g.visible ? 130 : 120); if (g.visible !== on) { g.visible = on; simple.visible = !on; turned = true; } } return turned; }
  return {
    ground, walls: [...rows.walls.flatMap((w, i) => rows.list[i].id === WAY ? beside(w, rows.list[i]) : [w]), ...solid.walls.map(line), ...churches.walls.map(line), ...BANDS.map(line)], posts: [...solid.posts, ...things.posts, ...churches.posts].map(post),
    async full(eye) {
      const my = ++job, all = await Promise.all(NEAR.map(n => kit.load(`alfama/${n}.glb`, DRESS[n]))); await rows.full(eye); rows.group.children.forEach(o => trim(o, houses));
      if (gone || my !== job) { all.forEach(free); return; }
      all[NEAR.indexOf('se')].traverse(o => { if (/^se_(door|net)$/.test(o.material?.name)) o.frustumCulled = false; });      // app/behind.js takes the cathedral's door, 8 m deep in its porch, for hidden by its own front, and one looked through the church (REVIEW.md M6)
      const copies = spread(all[1]); real = [...all, copies]; for (const g of real) if (g !== all[1]) scene.add(g); far.forEach(g => g.visible = false);
    },
    light() { job++; real.forEach(free); real = []; rows.light(); far.forEach(g => g.visible = true); },
    update(eye) { const a = rows.update(eye), b = carved(eye); return a || b; },
    dispose() { gone = true; this.light(); rows.dispose(); far.forEach(free); },
  };
}
