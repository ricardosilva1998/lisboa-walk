// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// One cross street of the Baixa in the shared walk (parts/sky/NOTES.md, "How a new place plugs in"). At once: floor.glb (carries the walking, backs and roofs) and the house rows from far; full(): part.glb and the rows. In the cross streets part.glb stands from the start
import * as THREE from 'three';
import { lay, shade } from '../ground/lay-next.js';
import { addRows } from '../chiado/rows.js';
import { rest } from '../ground/rest.js';
import { key, keyStones } from '../ground/key.js';
import { spread } from '../ground/strew.js';
import { LISTS } from '../ground/baixa.js';
import { clothe } from '../walls/surfaces.js';
export const ROOM = { parasol: [.06, 2.2], table: [.4, .9], chair: [.27, .8] };      // radius and height to bump into
export function stand(root, list) {      // tables, chairs and parasols of data/things.json, one draw call a kind (as in parts/douradores/street.js)
  const group = new THREE.Group(), m = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1);
  for (const kind of new Set(list.map(t => t[0]))) root.getObjectByName(kind).traverse(o => { if (!o.isMesh) return;
    const mine = list.filter(t => t[0] === kind), many = new THREE.InstancedMesh(o.geometry, o.material, mine.length); many.name = kind; many.castShadow = many.receiveShadow = true;
    mine.forEach(([, x, y, z, turn], i) => many.setMatrixAt(i, m.compose(new THREE.Vector3(x, z, -y), q.setFromAxisAngle(up, turn), one))); many.computeBoundingSphere(); group.add(many); });
  return group;
}
// Shop openings of the simple houses: distant() in city/build.js paints them flat and almost black. Here: a lit window with bars and goods, a door or a shutter just in front of each. far: the mesh of farMesh(), whose first corners per house are two walls, then four per opening
export function shopfaces({ list, far }, defines) {
  const at = far.geometry.attributes.position, ix = far.geometry.index, pos = [], col = [], c = new THREE.Color(), p = [0, 1, 2, 3].map(() => new THREE.Vector3()), n = new THREE.Vector3(), v = new THREE.Vector3(), q = new THREE.Vector3();
  list.forEach((f, i) => { let first = Infinity; const [from, to] = far.userData.spans[i]; for (let k = from; k < to; k++) first = Math.min(first, ix.getX(k));
    f.shops.forEach(([, w, h, kind], j) => { p.forEach((o, k) => o.fromBufferAttribute(at, first + 8 + 4 * j + k)); if (Math.abs(p[0].distanceTo(p[1]) - w) > .05) throw new Error('shopfaces: corners of farMesh() are in another order'); n.copy(p[1]).sub(p[0]).cross(v.copy(p[3]).sub(p[0])).normalize();
      const plate = (u0, u1, v0, v1, out, low, high = low) => { for (const [x, y] of [[u0, v0], [u1, v0], [u1, v1], [u0, v0], [u1, v1], [u0, v1]]) { v.lerpVectors(p[0], p[1], x / w).lerp(q.lerpVectors(p[3], p[2], x / w), y / h).addScaledVector(n, out); pos.push(v.x, v.y, v.z); c.set(y === v0 ? low : high); col.push(c.r, c.g, c.b); } }, r = k => { const s = Math.sin(12.9 * (i * 17 + j * 5 + k) + 3) * 43758.5; return s - Math.floor(s); };
      if (kind === 'shutter') for (let k = 0; k < 16; k++) plate(0, w, k * h / 16, (k + 1) * h / 16, .015, '#4c6a63', '#7d9690');
      else if (kind === 'house') { const leaf = ['#24382f', '#4a2c28'][Math.floor(r(1) * 2)]; plate(0, w, 0, h * .76, .015, leaf); plate(.12, w / 2 - .06, .25, h * .7, .02, '#1a2a23', leaf); plate(w / 2 + .06, w - .12, .25, h * .7, .02, '#1a2a23', leaf); plate(0, w, h * .76, h, .015, '#7b8790'); plate(0, w, h * .75, h * .78, .025, leaf); }
      else { plate(0, w, 0, h, .015, '#8a7560', '#d9bd98'); for (let k = 0; k < 5; k++) { const x = .2 + (w - .65) * (k + .3 * r(k)) / 4.3, t = .7 + .8 * r(k + 9); plate(x, x + .28, .4, t, .02, ['#5d6f86', '#e4ded2', '#8c4a3c', '#3f4f45', '#b9925a'][Math.floor(5 * r(k + 20))]); } for (const [a, b, d, e] of [[0, w, 0, .36], [0, .08, 0, h], [w - .08, w, 0, h], [w / 2 - .035, w / 2 + .035, 0, h], [0, w, h * .74, h * .74 + .07], [0, w, h - .08, h]]) plate(a, b, d, e, .025, '#33312d'); }
    }); });
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .6 })); Object.assign(m.material.defines, defines); m.receiveShadow = true; m.name = 'shopfaces'; return m;
}
const grey = { dress: g => shade(g) };      // no blue floors in the shade (parts/ground)
export const cross = (place, furnished, also) => async (scene, kit) => {      // furnished: lanterns and cafe terraces of data/things.json; also: { file, posts: [[x, y, radius, z0, z1], ...] }, a delivered file in project coordinates
  const json = async p => { const r = await fetch(new URL(`../${place}/${p}`, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = new RegExp(`^${place}_floor_(asphalt|sett|calcada|steps)`);
  const [{ outline }, houses, walls, far] = await Promise.all([json('place.json'), json('data/houses.json'), json('data/walls.json'), kit.load(`${place}/floor.glb`, grey)]);
  const kinds = {}; far.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  await rest(); const rows = houses.length ? addRows(scene, houses, { street: 9, wear: 1, windows: /^cross_/.test(place) ? 9 : undefined /* from afar with frames and rooms: our corner house opposite the lift was a blank box beside Rua Áurea (review, 24 December) */, roofs: await json('data/roofs.json') }) : null; await rest(); const ground = kit.floor(far, FLOOR, kinds); scene.add(far); await rest();
  const shops = null;      // farMesh() paints them itself now (parts/windows/far_shops.js) if (shops) rows.far.add(shops);      // shown and hidden with the simple houses
  const all = furnished ? await json('data/things.json') : [], list = all.filter(t => t[0] !== 'lamp'), props = list.length ? await kit.load('props/cafe_baixa.glb') : null; await rest(); const things = props && stand(props, list); if (things) scene.add(things);
  for (const [kind, x, y, z, turn] of all) if (kind === 'lamp') rows.spot('lamp', x, y, z, turn);
  const stones = /^cross_(justa|vitoria|assuncao)$/.test(place) ? await keyStones() : null, worn = g => { if (place === 'cross_vitoria') clothe(g, place); /* dirt on the church */ lay(g, { outline, walls: [...(rows?.walls ?? []), ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3] }))], only: /_floor_(asphalt|sett|calcada(_\w+)?)$/ }); if (stones) key(g, stones); /* Rua Áurea's pattern goes on over the crossing */ };      // as Rua Áurea south beside it
  const paved = /^cross_/.test(place) ? await kit.load(`${place}/part.glb`, { dress: worn }) : null; if (paved) { scene.add(paved); far.visible = false; }      // the real floor from the start (1,000 to 10,000 triangles): only the two nearest places are shown in full, and one stood on bare grey in the middle of Assunção (24 December). Not for Áurea south and Douradores, which use this code too and were tested with the bare one
  let real = null, job = 0, gone = false;
  return {
    ground, walls: [...(rows?.walls ?? []), ...walls.map(w => ({ ax: w[0], ay: w[1], bx: w[2], by: w[3], z0: w[4], z1: w[5] }))], posts: list.map(([kind, x, y, z]) => { const [r, h] = ROOM[kind.split('_')[0]]; return { x, y, r, z0: z, z1: z + h }; }).concat((also?.posts ?? []).map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 }))),
    async full(eye) { const my = ++job, got = await Promise.all([...(paved ? [] : [kit.load(`${place}/part.glb`, { dress: worn })]), ...(also ? [kit.load(also.file)] : []), ...spread(kit, ground, LISTS[place] ?? {})]); await rows?.full(eye); if (gone || real || my !== job) return got.forEach(g => kit.drop(g)); real = got; if (got.length) scene.add(...got); far.visible = false; },
    light() { job++; real?.forEach(g => kit.drop(g)); real = null; rows?.light(); far.visible = !paved; },
    update: eye => rows?.update(eye),
    dispose() { gone = true; this.light(); shops?.geometry.dispose(); shops?.material.dispose(); rows?.dispose(); if (things) { things.removeFromParent(); things.children.forEach(o => o.dispose()); kit.drop(props); } if (paved) kit.drop(paved); kit.drop(far); },
  };
};
