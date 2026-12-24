// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Campo das Cebolas in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addCebolas(scene, kit)   at once: floor.glb (carries the walking; backs and simple forms of the big pieces), painted house rows, far trees.  full(): near.glb, bicos.glb, church.glb, rows, trees
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const FLOOR = /^cebolas_floor_(asphalt|sett|calcada|loose|grass|steps)/, REAL = ['near', 'bicos', 'church'], STEPS = [26, 200];      // metres: trees in full, then middle; far (flat cards with several pale trunks) only in the light version
const line = w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }), post = p => ({ x: p[0], y: p[1], r: p[2], z0: p[3], z1: p[4] });

export async function addCebolas(scene, kit) {
  const [open, houses, solid, walls, trees, terraces, floor, wood] = await Promise.all([json('./data/open.json'), json('./data/houses.json'), json('./data/solid.json'), json('./data/solid_houses.json'), json('./data/trees_placed.json'), json('./data/terraces.json'), kit.load('cebolas/floor.glb'), kit.load('cebolas/trees_far.glb')]);
  const kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, houses, { near: 14, dense: true, street: 12, wear: 1 }), up = new THREE.Vector3(0, 1, 0), M = trees.map(t => new THREE.Matrix4().compose(new THREE.Vector3(t.x, t.z, -t.y), new THREE.Quaternion().setFromAxisAngle(up, t.turn), new THREE.Vector3(t.wide, t.high, t.wide)));
  // Coping along the dock: a strip of stone 30 cm wide, 2 cm under the ground beyond. Without the quay's own paving the simple city's ledge lies up to 11 cm above our edge and is in places only a few centimetres wide: one saw the river between them.
  // The ground beyond loads on its own, so the strip asks again every second; our own floor stays silent then, or it would answer itself (as in fanqueiros/near.js)
  let ground = kit.floor(floor, FLOOR, kinds), known = '', wait = 1, real = [];
  const spots = open.edges.flatMap(([ax, ay, bx, by], e) => { const L = Math.hypot(bx - ax, by - ay), n = Math.ceil(L / .5), o = [(by - ay) / L * open.side, (ax - bx) / L * open.side]; return Array.from({ length: n + 1 }, (_, i) => ({ e, x: ax + (bx - ax) * i / n, y: ay + (by - ay) * i / n, o })); });
  let stone = null; floor.traverse(o => { if (o.isMesh && o.material.name === 'cebolas_floor_sett') stone ??= o.material; });
  const strip = new THREE.Mesh(new THREE.BufferGeometry(), stone); strip.name = 'cebolas_coping'; strip.receiveShadow = true; strip.visible = false;      // only in the full version: from far nobody sees the gap
  const at = ({ x, y, o }, d) => kit.ground(x + o[0] * d, y + o[1] * d)?.z;
  const join = () => {
    if (!strip.visible) return;
    const own = ground, first = (s, ...d) => { for (const v of d) { const z = at(s, v); if (z !== undefined) return z; } }; ground = null;
    const now = spots.filter((_, i) => i % 8 === 0).map(s => first(s, .02, .1, .2)?.toFixed(2)).join();      // every fourth metre tells whether something new has come
    if (now === known) { ground = own; return; } known = now;
    const out = spots.map(s => { const a = first(s, .02, .1, .2, .3); return [a, first(s, .3, .2) ?? a]; }); ground = own;
    out.forEach((v, i) => { if (v[0] !== undefined) return; for (let k = 1; k < 20; k++) for (const n of [i - k, i + k]) if (spots[n]?.e === spots[i].e && out[n][0] !== undefined && !out[n].lent) { v[0] = v[1] = out[n][0]; v.lent = true; return; } });      // no ledge here: the height of the nearest one
    const pos = [], idx = [], col = []; let before = -1;
    spots.forEach((s, i) => {
      const z = own?.(s.x - s.o[0] * .05, s.y - s.o[1] * .05)?.z ?? open.z, near = v => v !== undefined && Math.abs(v - z) < .6 ? v : z, a = near(out[i][0]) - .02, b = near(out[i][1]) - .02, k = pos.length / 3;
      for (const [d, h] of [[-.01, z - .15], [-.01, a], [.2, a], [.3, b]]) { pos.push(s.x + s.o[0] * d, h, -s.y - s.o[1] * d); col.push(.36, .34, .30); }
      if (s.e === before) for (let q = 0; q < 3; q++) idx.push(k - 4 + q, k + q, k - 3 + q, k - 3 + q, k + q, k + 1 + q);
      before = s.e;
    });
    strip.geometry.dispose(); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(idx); strip.geometry = g.toNonIndexed(); strip.geometry.computeVertexNormals(); g.dispose();
  };
  scene.add(strip);
  for (const [name, x, y, z, turn] of terraces.spots) rows.spot(name, x, y, z, turn, name === 'parasol' ? { tint: [.80, .78, .72] } : {});
  scene.add(floor); let job = 0, gone = false, last = null, level = trees.map(() => 2), sets = [null, null, null];
  function copies(group, shadow) {      // one InstancedMesh for every mesh of a kind; which trees it shows is set by deal()
    const out = []; group.updateMatrixWorld(true);
    for (const name of new Set(trees.map(t => t.kind))) { const src = group.getObjectByName(name); if (!src) { console.error(`trees: no "${name}"`); continue; } const n = trees.filter(t => t.kind === name).length;
      src.traverse(o => { if (!o.isMesh) return; const m = new THREE.InstancedMesh(o.geometry, o.material, n); m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false; m.count = 0; m.name = name; out.push(m); scene.add(m); }); }
    return out;
  }
  function deal() { sets.forEach((set, l) => set?.forEach(m => { let k = 0; trees.forEach((t, i) => { if (t.kind === m.name && level[i] === l) m.setMatrixAt(k++, M[i]); }); m.count = k; m.instanceMatrix.needsUpdate = true; })); }
  sets[2] = copies(wood, false); deal();
  const free = g => kit.drop(g);
  return {
    ground: (x, y, top) => ground?.(x, y, top) ?? null, walls: [...rows.walls.filter((_, i) => !houses[i].open), ...walls.map(line), ...solid.walls.map(line)], posts: [...solid.posts.map(post), ...terraces.posts.map(post), ...trees.map(t => ({ x: t.x, y: t.y, r: .22, z0: t.z - .2, z1: t.z + 2.4 }))],
    async full(eye) {
      const my = ++job, all = await Promise.all([...REAL.map(n => kit.load(`cebolas/${n}.glb`)), kit.load('cebolas/trees_mid.glb'), kit.load('cebolas/trees_near.glb')]); await rows.full(eye);
      if (gone || my !== job) { all.forEach(free); return; }
      real = all; all.slice(0, REAL.length).forEach(g => scene.add(g)); sets[1] = copies(all[REAL.length], true); sets[0] = copies(all[REAL.length + 1], true); last = null; floor.visible = false; strip.visible = true; join();
    },
    light() { job++; for (const l of [0, 1]) { sets[l]?.forEach(m => { m.removeFromParent(); m.dispose(); }); sets[l] = null; } real.forEach(free); real = []; rows.light(); level.fill(2); deal(); floor.visible = true; strip.visible = false; },
    update(eye, dt = 0) {
      if ((wait -= dt) < 0) { wait = 1; join(); }
      const r = rows.update(eye); if (!sets[0] || last && last.distanceTo(eye) < 2) return r; last = eye.clone(); let change = false;
      trees.forEach((t, i) => { const d = Math.hypot(t.x - eye.x, t.y + eye.z), l = level[i], w = d < STEPS[0] - (l > 0 ? 3 : 0) ? 0 : d < STEPS[1] - (l > 1 ? 5 : 0) ? 1 : 2; if (w !== l) { level[i] = w; change = true; } });
      if (change) deal(); return r || change;
    },
    dispose() { gone = true; this.light(); sets[2].forEach(m => { m.removeFromParent(); m.dispose(); }); rows.dispose(); strip.removeFromParent(); strip.geometry.dispose(); free(floor); free(wood); },
  };
}
