// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua dos Douradores in the shared walk, three pieces of one kind (near.js joins them) (parts/sky/NOTES.md, "How a new place plugs in"). At once: floor.glb (carries the walking) and the house rows from far; full(): part.glb and the rows
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { lay } from '../ground/lay-next.js';
import { blank } from '../walls/blank.js';
const WIDE = 6.5; // metres to the houses opposite
const ROOM = { cafe_table: [0.36, 0.9], cafe_chair: [0.27, 0.9] }; // radius, height to bump into; the posts: 0.06, 1
function stand(root, list) { // posts, tables and chairs of data/things.json, one draw call for every mesh and kind
  const group = new THREE.Group(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(), one = new THREE.Vector3(1, 1, 1);
  for (const kind of new Set(list.map((t) => t[0]))) {
    const mine = list.filter((t) => t[0] === kind);
    root.getObjectByName(kind).traverse((o) => {
      if (!o.isMesh) return;
      const many = new THREE.InstancedMesh(o.geometry, o.material, mine.length); many.castShadow = many.receiveShadow = true; many.name = kind;
      mine.forEach(([, x, y, z, turn, lean], i) => many.setMatrixAt(i, m.compose(new THREE.Vector3(x, z, -y), q.setFromEuler(e.set(lean, turn, 0, 'XYZ')), one)));
      many.computeBoundingSphere(); group.add(many);
    });
  }
  return group;
}
export const street = (folder) => async (scene, kit) => {
  const place = `douradores_${folder}`;
  const json = async (p) => { const r = await fetch(new URL(`./${folder}/${p}` + '.json', import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
  const FLOOR = new RegExp(`^${place}_floor_(asphalt|sett|calcada|steps)`), kinds = {};
  const [{ outline }, houses, walls, roofs, far] = await Promise.all([json('place'), json('data/houses'), json('data/walls'), json('data/roofs'), kit.load(`douradores/${folder}/floor.glb`)]);
  far.traverse((o) => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const rows = addRows(scene, houses, { near: 14, street: WIDE, wear: 1, windows: WIDE, roofs: roofs.length ? roofs : null });
  // wall lanterns every 15 m, the two sides in turn (photo 501)
  for (const f of houses) {
    if (!/_D[EW]/.test(f.id)) continue;
    const dx = f.b[0] - f.a[0], dy = f.b[1] - f.a[1], l = Math.hypot(dx, dy), east = f.id.includes('_DE');
    for (let k = -40; k > -500; k -= 15) { const y = k - (east ? 7.5 : 0), d = (y - f.a[1]) / dy; if (d * l > 0.8 && d * l < l - 0.8) rows.spot('lamp', f.a[0] + dx * d, y, f.base + (f.eave < 9 ? 4 : 5.6), Math.atan2(-dx, dy)); }
  }
  const ground = kit.floor(far, FLOOR, kinds); scene.add(far);
  const wall = place === 'douradores_north' ? blank('100546805') : null; if (wall) scene.add(wall); // bare wall above the low house (photo 503)
  const list = place === 'douradores_north' ? await json('data/things') : [], props = list.length ? await kit.load('props/douradores.glb') : null, things = props && stand(props, list);
  if (things) scene.add(things);
  const posts = list.map(([kind, x, y, z]) => { const [r, h] = ROOM[kind] ?? [0.06, 1]; return { x, y, r, z0: z, z1: z + h }; });
  const feet = [...rows.walls, ...walls.map((w) => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }))];
  const worn = (g) => lay(g, { outline, walls: feet, posts: posts.filter((p) => p.r < 0.1), only: /_floor_(sett|calcada(_kerb|_face)?)$/ }); // wear and dirt: parts/ground/NOTES.md; not under chairs and tables
  let real = null, job = 0, gone = false;
  return {
    ground, posts, walls: feet,
    async full(eye) { const my = ++job, part = await kit.load(`douradores/${folder}/part.glb`, { dress: worn }); await rows.full(eye); if (gone || my !== job) return kit.drop(part); real = part; scene.add(part); far.visible = false; },
    light() { job++; if (real) kit.drop(real); real = null; rows.light(); far.visible = true; },
    update: (eye) => rows.update(eye),
    dispose() { gone = true; this.light(); rows.dispose(); wall?.removeFromParent(); if (things) { things.removeFromParent(); things.children.forEach((o) => o.dispose()); kit.drop(props); } kit.drop(far); },
  };
};
