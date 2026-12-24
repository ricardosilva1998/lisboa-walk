// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua do Alecrim, Rua das Flores, Rua and Praça de São Paulo in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: far.glb, floor.glb (exact ground for the feet, never drawn), light house rows, far trees. full(): part.glb, square.glb (church and fountain), the real rows, near trees.
// The tree files are those of parts/cais_do_sodre (nettle tree for the limes); addTrees is a copy of the one there.
import * as THREE from 'three';
import { addRows, farMesh } from '../chiado/rows.js';
import { glaze } from '../windows/glass.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
const above = eye => eye.y > 2 && eye.y < 45 && eye.x > -600 && eye.z < 520;      // up in Rua do Alecrim and Rua das Flores the square 10 to 30 m below is behind houses: church, fountain and its trees rest. From the bridge over Rua de São Paulo, the Bica side and the air you see them
const ACROSS = 12;      // metres to the houses opposite, for the windows of parts/windows
const FLOOR = /^cds_ground_(asphalt|sett|calcada|loose|grass|steps)/, NEAR = 32, MID = 110;      // metres from which a tree shows its middle and far shape

// Trees: every kind is there in three levels, one InstancedMesh per mesh. set(eye) deals the copies out again after 6 m of walking.
function addTrees(places) {
  const kinds = {}, at = new THREE.Vector3(), turn = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), size = new THREE.Vector3(), m = new THREE.Matrix4(), all = new THREE.Group(), NAME = /^([a-z]+)_(near|mid|far)_/;
  function take(group) { group.traverse(o => {      // a file with some of the levels
    const [, kind, level] = NAME.exec(o.name) ?? NAME.exec(o.parent?.name) ?? []; if (!o.isMesh || !places[kind]) return;
    const many = new THREE.InstancedMesh(o.geometry, o.material, places[kind].length); many.castShadow = level !== 'far'; many.receiveShadow = true; many.name = o.name; many.frustumCulled = false; many.count = 0; all.add(many); ((kinds[kind] ??= { near: [], mid: [], far: [] })[level]).push(many);
  }); last = null; }
  function drop() { for (const k of Object.values(kinds)) for (const l of ['near', 'mid']) { for (const o of k[l]) { all.remove(o); o.dispose(); } k[l] = []; } last = null; }
  let last = null;
  return { group: all, take, drop, set(eye, near) {      // near: also the two better levels
    if (last && last.near === near && Math.hypot(eye.x - last.x, eye.z - last.z) < 6) return false; last = { x: eye.x, z: eye.z, near };
    for (const [kind, levels] of Object.entries(kinds)) {
      const n = { near: 0, mid: 0, far: 0 }, rest = near && above(eye);
      for (const [x, y, z, w, s] of places[kind]) {
        if (rest && z < -3) continue;
        const d = Math.hypot(x - eye.x, -y - eye.z), level = !near ? 'far' : d > MID ? 'far' : d > NEAR ? 'mid' : 'near'; m.compose(at.set(x, z, -y), turn.setFromAxisAngle(up, w * Math.PI / 180), size.setScalar(s)); for (const o of levels[level]) o.setMatrixAt(n[level], m); n[level]++;
      }
      for (const level in n) for (const o of levels[level]) { o.count = n[level]; o.instanceMatrix.needsUpdate = true; }
    }
    return true;
  } };
}

// The foot of a house goes 90 cm into the ground and took the dirtiest line of the wall's dirt picture: on a slope a black gap under every house. It now takes the picture at 80 cm, the middle of a stone block
function cleanFoot(h) {
  for (const { attributes: { uv, position: p, normal, acol, akind } } of [h.full, h.light]) {
    let stone = -1; for (let i = 0; i < p.count && stone < 0; i++) if (p.getX(i) > .07 && p.getX(i) < .101 && normal.getX(i) > .5 && akind.array[4 * i] === 1) stone = i;      // a corner of the plinth
    for (let i = 0; i < uv.count; i++) {
      const under = uv.getY(i) < 0; if (under) uv.setY(i, .8 / h.wall.y);
      if (!under && Math.abs(p.getX(i) - .102) > .0005 || normal.getX(i) < .5) continue;      // the two strips in the ground have the wall's paint, one also the shade of a dark door corner: under every door a painted board. They get the plinth's stone
      if (stone >= 0) for (let k = 0; k < 4; k++) { acol.array[4 * i + k] = acol.array[4 * stone + k]; akind.array[4 * i + k] = akind.array[4 * stone + k]; }
      acol.array[4 * i + 3] = Math.max(236, acol.array[4 * i + 3]);
    }
  }
}

const stand = g => { g.position.set(-466, 22.64, 331); g.rotation.y = 66 * Math.PI / 180; return g; };      // Eça de Queirós and Truth (parts/eca, its near.js has the same place), in the garden of Largo do Barão de Quintela

export async function addAlecrim(scene, kit) {
  const [houses, walk, roofs, light, forest, feet, ecaFar] = await Promise.all([json('./data/houses.json'), json('./data/walk.json'), json('./data/roofs.json'), ...['alecrim/far', 'cais_do_sodre/trees_far', 'alecrim/floor'].map(n => kit.load(`${n}.glb`, { join: n === 'alecrim/far' })), kit.load('eca/far.glb', { join: false, dress: stand })]); light.add(stand(ecaFar));
  const kinds = {}; feet.traverse(o => { const k = o.isMesh && FLOOR.exec(o.material.name); if (k) kinds[o.material.name] = k[1]; });
  const rows = addRows(scene, houses, { near: 28, dress: cleanFoot, wear: 1, windows: ACROSS, roofs });
  const trees = addTrees(walk.trees), eye0 = new THREE.Vector3(-590, 0, 460); trees.take(forest); trees.set(eye0, false); scene.add(light, trees.group);
  const free = g => { scene.remove(g); kit.drop ? kit.drop(g) : g.traverse(o => o.geometry?.dispose()); }; let real = null, job = 0, gone = false;
  // Houses beyond 60 m or so are one mesh each: twelve neighbours that are all that far stand as one (at the lift station 40 draws instead of 111)
  let blocks = null; const drop = () => { blocks?.forEach(b => { rows.group.remove(b.one); b.one.geometry.dispose(); }); blocks = null; };
  function gather() {
    if (!blocks) { const kids = rows.group.children, own = kids.flatMap((o, i) => o.name === 'rows_far' ? [[kids[i - 2], kids[i - 1], o]] : []); blocks = []; for (let i = 0; i < own.length; i += 12) { const one = farMesh(rows.list.slice(i, i + 12), scene.userData.defines ?? {}, ACROSS); one.material.dispose(); one.material = rows.far.material; one.name = 'rows_block'; blocks.push({ one, own: own.slice(i, i + 12) }); } blocks.forEach(b => rows.group.add(b.one)); }
    for (const { one, own } of blocks) { const away = own.map(([full, light]) => !full.visible && !light.visible); one.visible = away.every(Boolean); own.forEach(([, , far], i) => { far.visible = away[i] && !one.visible; }); }
  }
  const show = eye => { real[1].visible = !above(eye); };
  return {
    ground: kit.floor(feet, FLOOR, kinds), walls: [...rows.walls, ...walk.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) { const my = ++job, [g, down, wood, eca] = await Promise.all(['alecrim/part', 'alecrim/square', 'cais_do_sodre/trees_near'].map(n => kit.load(`${n}.glb`, { join: n !== 'cais_do_sodre/trees_near' })).concat(kit.load('eca/part.glb', { join: false, dress: stand }))); await rows.full(eye); if (gone || my !== job) return [g, down, wood, eca].forEach(free); glaze(g, { across: ACROSS, defines: kit.defines }); real = [g, down, wood, stand(eca)]; scene.add(g, down, eca); trees.take(wood); light.visible = false; gather(); show(eye ?? eye0); trees.set(eye ?? eye0, true); },
    light() { job++; drop(); trees.drop(); real?.forEach(free); real = null; rows.light(); light.visible = true; trees.set(eye0, false); },
    update(eye) { const a = rows.update(eye); if (a && blocks) gather(); const b = real && trees.set(eye, true); if (b) show(eye); return !!(a || b); },
    dispose() { gone = true; this.light(); rows.dispose(); free(ecaFar); free(light); free(trees.group); free(forest); free(feet); },
  };
}
