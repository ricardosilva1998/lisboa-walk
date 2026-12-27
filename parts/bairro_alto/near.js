// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Bairro Alto: the lanes, with Rua do Loreto, Calhariz and Combro, in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addBairroAlto(scene, kit)   at once: light.glb (floor that carries the walking, never drawn; the ground in plain colours), house rows from afar.  full(): near.glb and the houses of parts/chiado/rows.js
import * as THREE from 'three';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';
import { addRows } from '../chiado/rows.js';
import { clothe } from '../walls/surfaces.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^bairro_floor_(asphalt|sett|calcada|loose|grass|steps)/;
const REACH = 45;      // metres to which posts are drawn

// The strip of wall under every sill (last pieces of each wall: bendWall() in parts/chiado/rows.js) takes the plaster's colour: red wedges on the pavement of every steep lane. Here it becomes the stone of the plinth, without the painted dirt
function stoneFoot(h) {
  for (const g of [h.full, h.light]) {
    const { uv, position: p, acol, akind } = g.attributes, is = (i, x) => Math.abs(p.getX(i) - x) < .0005; let n = p.count; while (n >= 8 && is(n - 8, .102) && is(n - 3, .102) && is(n - 2, -.05)) n -= 8;
    let from = -1, lit = -1; for (let i = 0; i < n; i++) if (Math.abs(p.getX(i) - .1) < .001 && p.getZ(i) < 1.2 && acol.getW(i) > lit) { from = i; lit = acol.getW(i); } if (from < 0) continue;
    for (let i = n; i < p.count; i++) { uv.setY(i, .8 / h.wall.y); for (const a of [acol, akind]) for (let k = 0; k < a.itemSize; k++) a.array[a.itemSize * i + k] = a.array[a.itemSize * from + k]; }
  }
}

export async function addBairroAlto(scene, kit) {
  const [{ outline }, houses, solid, { posts, poles }, far] = await Promise.all([json('./place.json'), json('./data/houses.json'), json('./data/solid.json'), json('./data/spots.json'), kit.load('bairro_alto/light.glb', { dress: g => clothe(g, 'bairro_back') })]);
  const rows = addRows(scene, houses, { near: 12, dense: true, street: 7, reach: 115, dress: stoneFoot }), kinds = {};
  far.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) { kinds[o.material.name] = k[1]; o.visible = false; } }); scene.add(far);
  const plain = []; far.traverse(o => { if (o.isMesh && /^bairro_far/.test(o.material.name)) plain.push(o); }); const show = v => { for (const o of plain) o.visible = v; };      // the ground in plain colours; bairro_back (houses inside the blocks) always stays
  const iron = new THREE.MeshStandardMaterial({ color: 0x24272b, roughness: .55 }); Object.assign(iron.defines, kit.defines);
  const post = new THREE.InstancedMesh(new THREE.LatheGeometry([[.001, .92], [.036, .905], [.045, .87], [.045, .80], [.052, .79], [.052, .76], [.045, .75], [.045, 0]].map(p => new THREE.Vector2(...p)), 8), iron, 400), m = new THREE.Matrix4(); post.name = 'posts'; post.count = 0; post.frustumCulled = false; post.castShadow = post.receiveShadow = true; scene.add(post);      // plain iron posts (1097, 1103)
  const worn = g => { g.traverse(o => { if (o.isMesh && o.material.name === 'bairro_core') { Object.assign(o.material, { colorWrite: false, depthWrite: false, side: THREE.DoubleSide }); o.receiveShadow = false; } }); lay(g, { outline, walls: [...rows.walls, ...solid.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by }))], posts: posts.map(([x, y]) => ({ x, y, r: .06 })), use: 1.2, only: /^alfama_(asphalt|cubes|kerb|sett)$/ }); age(g, { only: /^alfama_sett$/, relaid: .7, sunk: .7, oil: .4, moss: .4 }); clothe(g, 'bairro_alto'); };      // dirt at walls and kerbs, relaid pieces, hollows, moss (parts/ground)
  let real = null, job = 0, gone = false, last = null;
  let built = -1e4;
  return {
    ground: kit.floor(far, FLOOR, kinds), posts: [...posts.map(([x, y, z]) => ({ x, y, r: .06, z0: z - .2, z1: z + .92 })), ...poles.map(([x, y, z, r]) => ({ x, y, r, z0: z - .2, z1: z + 6 }))],      // poles: what the tram wires hang from
    walls: [...rows.walls.filter((w, i) => !houses[i].open), ...solid.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))],
    busy: rows.busy,
    get moving() { if (rows.busy()) built = performance.now(); return performance.now() - built < 900; },      // the page averages the picture while you stand still, and starts anew only when a place is `moving`: houses finished meanwhile stayed half transparent (24 December)
    async full(eye) {
      const my = ++job, [part, ...things] = await Promise.all(['bairro_alto/near.glb', 'trees_lamps/lanterns_bairro.glb', 'props/tram_bairro_alto.glb'].map((p, i) => kit.load(p, i ? {} : { dress: worn }))); await rows.full(eye);      // lanterns stand where data/spots.json says (things.py): tell small-objects when it changes
      if (gone || my !== job) { for (const g of [part, ...things]) kit.drop(g); return; }
      part.add(...things);
      if (real) kit.drop(real); scene.add(real = part); show(false); last = null; if (eye) this.update(eye);
    },
    light() { job++; if (real) kit.drop(real); real = null; post.count = 0; rows.light(); show(true); },
    update(eye) {
      const changed = rows.update(eye); if (!real || last && last.distanceTo(eye) < 3) return changed; last = eye.clone(); let n = 0;
      for (const [x, y, z] of posts) if (n < 400 && Math.hypot(x - eye.x, y + eye.z) < REACH) post.setMatrixAt(n++, m.makeTranslation(x, z, -y));
      post.count = n; post.instanceMatrix.needsUpdate = true; return true;
    },
    dispose() { gone = true; this.light(); rows.dispose(); scene.remove(post); post.geometry.dispose(); iron.dispose(); kit.drop(far); },
  };
}
