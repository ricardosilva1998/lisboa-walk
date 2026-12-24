// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Santa Apolónia: station, square, houses opposite. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addApolonia(scene, kit)   at once: floor.glb (carries the walking), station, long sides and museum from far, painted house rows.  full(): paving with pinwheels, the real station with its hall (one can walk in), the real museum, the real rows
// Museu Militar: parts/museu_militar. blocks: warehouses, backs of the row houses. trees: models of parts/cebolas, our own places. things (lamps, road lines, white gallery) stay in both versions. Not here yet: cars, a train. Not in app/places.json before main says so.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows } from '../chiado/rows.js';
import { wearModel } from '../walls/wear.js';
import { lay } from '../ground/lay.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, FLOOR = /^apolonia_floor_(asphalt|sett|calcada|loose|grass)/, DIR = 'santa_apolonia/';
// the station's frame, as in station.py: o out of the front, y from its north corner A to its river corner B
const A = [1312.3, -439.2], B = [1338.4, -482.4], E = Math.hypot(B[0] - A[0], B[1] - A[1]), D = [(B[0] - A[0]) / E, (B[1] - A[1]) / E], at = (o, y) => [A[0] + o * D[1] + y * D[0], A[1] - o * D[0] + y * D[1]];
export const other = (() => {      // mirror about the station's middle line: sides.glb is the river side, its mirror image the north side
  const [mx, my] = at(0, E / 2), [a, b] = D, k = 2 * (mx * a + my * b);      // p' = p - 2 ((p - m).d) d, with three's axes (x, z, -y)
  return new THREE.Matrix4().set(1 - 2 * a * a, 0, 2 * a * b, k * a, 0, 1, 0, 0, 2 * a * b, 0, 1 - 2 * b * b, -k * b, 0, 0, 0, 1);
})();
const twice = g => { const m = g.clone(); m.matrixAutoUpdate = false; m.matrix.copy(other); m.matrixWorldNeedsUpdate = true; const both = new THREE.Group(); both.add(g, m); return both; };
const dress = g => wearModel(g, o => (/_all/.test(o.name) || /walls/.test(o.name) && /plain$/.test(o.material.name)) && { kind: 'plaster', much: 1, ground: -6.2 });

// Under the station's roof: the page gives every surface the whole open sky, which mirrored blue and laid a white veil over floor, walls and trains (seen in the browser, 23 December). In here mirrors keep a quarter of it and the light loses its blue, the floor under the skylights gets a quarter more; how bright a place is stands in the vertex colours (indoor.py)
const ROOM = `{ vec3 w = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz; vec2 q = vec2(w.x - ${A[0].toFixed(3)}, -w.z + ${(-A[1]).toFixed(3)});
  float o = dot(q, vec2(${D[1].toFixed(6)}, ${(-D[0]).toFixed(6)})), y = dot(q, vec2(${D[0].toFixed(6)}, ${D[1].toFixed(6)})), room = smoothstep(-160., -146., o) * step(o, -.35) * step(12.9, y) * step(y, 37.6) * step(w.y, 5.);
  radiance = mix(radiance, luminance(radiance) * vec3(.25, .245, .23), room); irradiance = mix(irradiance, luminance(irradiance) * vec3(1.035, 1., .94) * (1. + .25 * max(0., inverseTransformDirection(geometryNormal, viewMatrix).y)), room); }`;
const roofed = (g, only = /./) => { const done = new Set(); g.traverse(o => { const m = o.material; if (!o.isMesh || !m.isMeshStandardMaterial || done.has(m) || !only.test(m.name)) return; done.add(m); const make = m.onBeforeCompile, key = m.customProgramCacheKey.call(m); m.onBeforeCompile = function (s, r) { make.call(this, s, r); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\n' + ROOM); }; m.customProgramCacheKey = () => key + 'apolonia room'; }); return g; };

// Many meshes to one per material (few draws): list of [mesh, matrix, name of the new mesh]
const meshes = g => { const l = []; g.updateWorldMatrix(true, true); g.traverse(o => { if (o.isMesh) l.push(o); }); return l; }, plain = (a, n) => { const v = new Float32Array(a.count * n); for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) v[n * i + c] = a.getComponent(i, c); return new THREE.BufferAttribute(v, n); };
function gather(g, list, out) {
  const sorts = new Map(); for (const [o, M, name, car] of list) { const q = o.geometry.clone(); q.userData = { car }; for (const [k, a] of Object.entries(q.attributes)) q.setAttribute(k, plain(a, a.itemSize)); q.applyMatrix4(M); if (!sorts.has(name)) sorts.set(name, [o.material, []]); sorts.get(name)[1].push(q); }
  for (const [name, [m, parts]] of sorts) { const o = new THREE.Mesh(mergeGeometries(parts), m); let from = 0; o.userData.cars = parts.map(p => { const n = p.index?.count ?? 0, c = [...p.userData.car ?? [], from, n]; from += n; return c; }); parts.forEach(p => p.dispose()); o.name = name; o.receiveShadow = true; out.add(o); }
}
// Signs, screens, machines, benches and clocks of the hall: parts/props/station_hall.glb, places from hall.py
const furnish = places => g => {
  const all = meshes(g), out = new THREE.Group(), up = new THREE.Vector3(0, 1, 0), of = (o, n) => { for (; o; o = o.parent) if (o.name === n) return true; return false; };
  gather(g, places.flatMap(([n, x, y, z, turn]) => { const M = new THREE.Matrix4().makeRotationAxis(up, turn).setPosition(x, z, -y), mine = all.filter(o => of(o, n)); if (!mine.length) console.error('station_hall.glb: no ' + n); return mine.map(o => [o, M.clone().multiply(o.matrixWorld), 'hall_' + o.material.name]); }), out);
  out.children.forEach(({ material: m }) => { if (m.name !== 'st_glow') m.color.multiplyScalar(.8); }); out.name = 'hall furniture'; g.clear(); g.add(roofed(out));
};
// Trains standing at the buffers (photo 635), noses to the hall: the red 2300/2400 on the right, the Alfa Pendular on the left (never the yellow Cascais train, it does not run here). One mesh per material, so they cost few draws; the operator's signs stay their own brand_ mesh.
// line: the track, [out of the front, along it] as in data/tracks.json; every car stands on it by itself. The FULL cars nearest to the visitor are in full detail, the others in the middle one: with three, a car changes when its end is about 25 m away. Both levels lie in one mesh and only its index is written anew, so the draws stay the same
export const RAIL = -6.14, NOSE = -30.75, FULL = 3, TRAINS = [
  { file: 'vehicles/out/train2.glb', line: [[-28.59, 29.72], [-35.83, 29.64], [-156.56, 29.03], [-164.11, 28.99], [-292.4, 28.56]] },
  { file: 'vehicles/out/alfa.glb', line: [[-27.51, 20.34], [-34.74, 20.26], [-156.53, 21.39], [-164.45, 21.45], [-300.64, 19.96]] }];
const GLOW = { lamp_inside: [[1, .93, .8], .9], lamp_tail: [[1, .02, .012], .5] };      // as parts/vehicles/train.js; red lamps while it stands (photo 635)
export const across = (line, o) => { let k = 1; while (k < line.length - 1 && o < line[k][0]) k++; const [[a, u], [b, v]] = [line[k - 1], line[k]]; return u + (v - u) * (o - a) / (b - a); };
export const parked = ({ line }) => g => {      // the whole file goes in, the parked train comes out
  g.updateMatrixWorld(true); const out = new THREE.Group(), cars = [0, 1].map(k => g.getObjectByName('train_LOD' + k)?.children.filter(c => /^car\d/.test(c.name)).sort((a, b) => a.position.z - b.position.z)); if (!cars[0]?.length || cars[0].length !== cars[1]?.length) throw new Error('train: no cars');
  const middle = [];
  gather(g, cars[0].flatMap((c, i) => {
    const d = c.position.z, [a, b] = [8.5, -8.5].map(e => at(NOSE - d + e, across(line, NOSE - d + e))), M = new THREE.Matrix4().makeRotationY(Math.atan2(b[0] - a[0], a[1] - b[1])).setPosition((a[0] + b[0]) / 2, RAIL, -(a[1] + b[1]) / 2).multiply(new THREE.Matrix4().makeTranslation(0, 0, -d)); middle.push([(a[0] + b[0]) / 2, -(a[1] + b[1]) / 2]);
    return [c, cars[1][i]].flatMap((car, l) => meshes(car).map(o => [o, M.clone().multiply(o.matrixWorld), /^brand_/.test(o.name) || /^brand_/.test(o.parent.name) ? 'brand_apolonia_train' : 'train_' + o.material.name, [i, l]]));
  }), out); out.children.forEach(({ material: m }) => { if (m.name === 'train_skin') m.color.multiplyScalar(.8); if (GLOW[m.name]) { m.emissive.setRGB(...GLOW[m.name][0]); m.emissiveIntensity = GLOW[m.name][1]; } });      // .8: under the roof, as indoor.py
  const all = out.children.map(o => o.geometry.index.array.slice()); let last = '';
  g.userData.nearest = eye => {      // true when a car changed its level
    const near = middle.map(([x, z], i) => [Math.hypot(x - eye.x, z - eye.z), i]).sort((a, b) => a[0] - b[0]).slice(0, FULL).map(q => q[1]).sort(); if (String(near) === last) return false; last = String(near);
    out.children.forEach((o, k) => { const x = o.geometry.index; let n = 0; for (const [i, l, from, count] of o.userData.cars) if (near.includes(i) === (l === 0)) { x.array.set(all[k].subarray(from, from + count), n); n += count; } x.needsUpdate = true; o.geometry.setDrawRange(0, n); }); return true;
  };
  const [x, y] = at(0, E / 2); g.userData.nearest({ x, z: -y });      // until the first update: as seen from the front
  out.name = 'apolonia train'; g.clear(); g.add(roofed(out));      // in place, as `dress`: before the page prepares materials
};
// Trees as in parts/cebolas/near.js: one InstancedMesh for every mesh of a kind; 0 near, 1 middle, 2 far
function forest(scene, list, wood) {
  const up = new THREE.Vector3(0, 1, 0), M = list.map(t => new THREE.Matrix4().compose(new THREE.Vector3(t.x, t.z, -t.y), new THREE.Quaternion().setFromAxisAngle(up, t.turn), new THREE.Vector3(t.wide, t.high, t.wide))), level = list.map(() => 2), sets = [null, null, null]; let last = null;
  const copies = (group, shadow) => { const out = []; group.updateMatrixWorld(true); for (const name of new Set(list.map(t => t.kind))) { const src = group.getObjectByName(name); if (!src) { console.error(`trees: no "${name}"`); continue; } const n = list.filter(t => t.kind === name).length; src.traverse(o => { if (!o.isMesh) return; const m = new THREE.InstancedMesh(o.geometry, o.material, n); m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false; m.count = 0; m.name = name; out.push(m); scene.add(m); }); } return out; };
  const deal = () => sets.forEach((set, l) => set?.forEach(m => { let k = 0; list.forEach((t, i) => { if (t.kind === m.name && level[i] === l) m.setMatrixAt(k++, M[i]); }); m.count = k; m.instanceMatrix.needsUpdate = true; })), clear = l => { sets[l]?.forEach(m => { m.removeFromParent(); m.dispose(); }); sets[l] = null; };
  sets[2] = copies(wood, false); deal();
  return {
    take(near, mid) { sets[0] = copies(near, true); sets[1] = copies(mid, true); last = null; }, light() { clear(0); clear(1); level.fill(2); deal(); }, dispose() { [0, 1, 2].forEach(clear); },
    update(eye) { if (!sets[0] || last && last.distanceTo(eye) < 2) return false; last = eye.clone(); let change = false; list.forEach((t, i) => { const d = Math.hypot(t.x - eye.x, t.y + eye.z), l = level[i], w = d < 26 - (l > 0 ? 3 : 0) ? 0 : d < 200 - (l > 1 ? 5 : 0) ? 1 : 2; if (w !== l) { level[i] = w; change = true; } }); if (change) deal(); return change; },
  };
}

export async function addApolonia(scene, kit) {
  const load = (f, o) => kit.load(DIR + f, o), [place, houses, solid, more, things, trees, hallThings, roofs, floor, front, side, blocks, props, museum, wood] = await Promise.all([json('./place.json'), json('./data/houses.json'), json('./data/solid.json'), json('./data/blocks.json'), json('./data/things.json'), json('./data/trees_placed.json'), json('./data/hall_things.json'), json('./data/roofs.json'), load('floor.glb'), load('station_far.glb', { dress }), load('sides_far.glb', { dress }), load('blocks_far.glb'), load('things.glb'), kit.load('museu_militar/museum_far.glb'), kit.load('cebolas/trees_far.glb')]);
  const kinds = {}; floor.traverse(o => { if (o.isMesh && FLOOR.test(o.material.name)) kinds[o.material.name] = FLOOR.exec(o.material.name)[1]; });
  const ground = kit.floor(floor, FLOOR, kinds), rows = addRows(scene, houses, { roofs: roofs.map(r => ({ ...r, sides: r.sides.replaceAll('b', 'n') })) /* back walls stand in blocks.glb, with windows */ }), sides = twice(side), far = [floor, front, sides, blocks, museum], walls = [...rows.walls, ...[...solid.walls, ...more.walls].map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 }))], posts = [...solid.posts, ...things.posts, ...trees.map(t => [t.x, t.y, .22, t.z - .2, t.z + 2.4])].map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })); scene.add(...far, props); const green = forest(scene, trees, wood);
  const tubes = []; props.traverse(o => { if (o.name === 'lamps') tubes.push(o); }); if (!tubes.length) console.error('things.glb: no lamps');      // plain lamps, for the light version only: station_lines.glb brings the real ones and the overhead wires
  let job = 0, gone = false, real, got = [];
  const back = () => { real?.removeFromParent(); got.forEach(g => kit.drop(g)); real = undefined; got = []; };
  return {
    ground, walls, posts,
    async full(eye) {
      const my = ++job, now = await Promise.all([load('ground.glb', { dress: g => { lay(g, { outline: place.outline, walls, posts }); roofed(g, /hall|marble|ballast|rail|steel|sleeper/); } }), load('station.glb', { dress }), load('sides.glb', { dress }), load('hall.glb', { dress: roofed }), load('blocks.glb'), kit.load('museu_militar/museum.glb'), kit.load('props/station_hall.glb', { dress: furnish(hallThings) }), kit.load('props/station_lines.glb', { dress: roofed }), ...TRAINS.map(t => kit.load(t.file, { dress: parked(t) })), ...['near', 'mid'].map(n => kit.load(`cebolas/trees_${n}.glb`)), rows.full(eye)]); now.pop();
      if (gone || my !== job) { now.forEach(g => kit.drop(g)); return; }
      back(); got = now; real = new THREE.Group(); real.add(now[0], now[1], twice(now[2]), ...now.slice(3, -2)); green.light(); green.take(now.at(-2), now.at(-1)); scene.add(real); far.forEach(g => { g.visible = false; }); tubes.forEach(o => { o.visible = false; });
    },
    light() { job++; green.light(); back(); rows.light(); [...far, ...tubes].forEach(g => { g.visible = true; }); },
    update(eye) { const a = rows.update(eye), b = green.update(eye), c = got.map(g => g.userData.nearest?.(eye)).some(Boolean); return a || b || c; },
    dispose() { gone = true; this.light(); rows.dispose(); green.dispose(); sides.removeFromParent(); [floor, front, side, blocks, props, museum, wood].forEach(g => kit.drop(g)); },
  };
}
