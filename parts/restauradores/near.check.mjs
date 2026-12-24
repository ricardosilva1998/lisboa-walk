// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// [PUBLIC=1] [PART=rest|chimneys] node parts/restauradores/near.check.mjs [places.js]      (PUBLIC=1: with the packed files visitors get)  the plug-in with its real files, without a browser: loads near and light, walks the floor and the stairs with the page's own ground and obstacle code (44 cm wide, steps up to 25 cm), ends with nothing left loaded. About 20 s
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import assert from 'node:assert';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { read, stamp } from './pack.mjs';
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = (f) => setTimeout(f, 0);
globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
const pixels = (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }), ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : k === 'createImageData' ? pixels : k === 'getImageData' ? (x, y, w, h) => pixels(w, h) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (t, k, v) => ((t[k] = v), true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
globalThis.fetch = async (u) => { const b = readFileSync(String(u)[0] === '/' ? new URL('../..' + u, import.meta.url) : new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture();
const root = new URL('../..', import.meta.url).pathname, old = root + 'parts/sky/cache/w/', page = process.argv[2] ?? [root + 'app/places.js', ...(existsSync(old) ? readdirSync(old).sort().reverse().map((d) => old + d + '/app/places.js') : [])].find(existsSync);
const { floorOf, obstacles } = await import(page), { addRestauradores } = await import('./near.js');
const quiet = console.error; console.error = () => {}; // Node cannot open the pictures inside a GLB
const asked = new Set(), loaded = new Set(), scene = new THREE.Scene(), kit = { defines: {}, ground: () => null, floor: floorOf, drop: (g) => { loaded.delete(g); g.removeFromParent(); g.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); o.material.dispose(); } }); /* as unload() in app/rossio.js */ }, load: async (f) => { asked.add(f); const b = readFileSync(root + 'parts/' + (process.env.PUBLIC ? f.replace('.glb', '_public.glb') : f)), g = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; g.name = f; loaded.add(g); return g; } };
const place = await addRestauradores(scene, kit), first = loaded.size, solid = obstacles(place.walls, place.posts), outline = JSON.parse(readFileSync(new URL('./place.json', import.meta.url))).outline;
{ // the side walls on São Domingos' fronts stand only while that place is not there
  const eye = new THREE.Vector3(-5, 3, -270), up = () => { place.update(eye, 0.1); const w = []; scene.traverse((o) => { if (/^side_wall/.test(o.name)) w.push(o.visible); }); return w.filter(Boolean).length; }, all = up(), other = new THREE.Group();
  other.name = 'unmirrored'; scene.add(other); const less = up(); other.removeFromParent();
  assert(all > less && less > 0 && up() === all, `side walls: ${all} alone, ${less} beside São Domingos`);
  assert(readFileSync(root + 'parts/sao_domingos/near.js', 'utf8').includes("name = 'unmirrored'"), 'São Domingos no longer has the object near.js looks for');
}
for (const w of place.walls) assert(Object.values(w).every((v) => typeof v !== 'number' || Number.isFinite(v)), JSON.stringify(w));
const WAYS = { 'Rossio, west of the theatre': [-45, 106], 'station side': [-61, 98], 'station doors': [-84, 105], 'behind the theatre': [29, 132], 'Travessa do Forno': [9, 204], 'Jardim do Regedor': [0, 233], 'Santo Antao': [-9, 265], 'Condes': [-46, 376], 'Avenida, west side': [-195, 402], 'Avenida, west garden': [-171, 402], 'Avenida, middle': [-161, 402], 'Avenida, east garden': [-140, 402], 'Avenida, east side': [-117, 402], 'obelisk island': [-110, 262], 'stair foot': [-62, 201], 'stair top': [-68, 209], 'terrace': [-84, 210], 'Glória, past the bend': [-253, 301], 'Glória, at the stop': [-200, 338], 'Rua 1.º de Dezembro, south end': [-73, 7], 'Largo do Duque do Cadaval': [-112, 35], 'Largo, mouth': [-99, 7], 'Largo, head of the stair': [-111.5, 74] };
const S = 0.25, R = 0.22, STEP = 0.25, key = (i, j) => i * 1e4 + j;
let walked; function walk(what) {
  const [x0, y0] = WAYS['Rossio, west of the theatre'], z0 = place.ground(x0, y0); assert(z0, 'no floor at the start');
  const seen = new Map([[key(x0 / S, y0 / S), z0.z]]), q = [[x0 / S, y0 / S, z0.z]], steps = [];
  while (q.length) {
    const [i, j, z] = q.pop();
    for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const k = key(i + a, j + b), x = (i + a) * S, y = (j + b) * S; if (seen.has(k)) continue;
      const f = place.ground(x, y, z + 0.5); if (!f) continue;
      if (solid(x, y, R).some((t) => t.z0 < f.z + 1.6 && t.z1 > f.z + 0.3)) continue;
      if (Math.abs(f.z - z) > STEP) { steps.push([Math.round(x), Math.round(y)].join()); continue; }
      seen.set(k, f.z); q.push([i + a, j + b, f.z]);
    }
  }
  walked = seen; const shut = Object.entries(WAYS).filter(([, [x, y]]) => { for (let a = -8; a <= 8; a++) for (let b = -8; b <= 8; b++) if (seen.has(key(Math.round(x / S) + a, Math.round(y / S) + b))) return false; return true; }).map(([n]) => n);
  const low = [...seen.values()].reduce((m, v) => Math.min(m, v), 9); console.log(`${what}: ${Math.round(seen.size * S * S)} m2 walked, lowest ${low.toFixed(1)}, steps over ${STEP} m near ${[...new Set(steps)].slice(0, 12).join(' ')}`, shut.length ? 'SHUT: ' + shut : 'every way open');
  return shut;
}
async function chimneys() { // every chimney of the plain houses stands on or under a roof, and its foot is not seen from any place where one can walk (every 10 m)
  const { prepare, house } = await import('../chiado/rows.js'), { loadPieces } = await import('../../city/build.js'), P = await loadPieces(async (u, as) => (await fetch(u))[as]()), all = [], feet = [], ray = new THREE.Raycaster(), v = new THREE.Vector3(), down = new THREE.MeshBasicMaterial(), bad = [];
  const facts = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url))), own = facts('./data/houses.json'), ours = new Set(own.map((f) => f.id));
  for (const f of prepare([...own, ...facts('../sao_domingos/data/houses.json').filter((f) => !ours.has(f.id))])) { // Sao Domingos builds some of the fronts round our corners
    const g = house(f, P); let s; while (!(s = g.next()).done); const h = s.value, p = h.full.attributes.position, z0 = f.eave + 1.2, [stack, rest] = [[], []], mine = [];
    for (let i = 0, n = h.full.index.array; i < n.length; i += 3) { // a chimney: nothing else is so small, so high and so far behind the wall
      const t = [n[i], n[i + 1], n[i + 2]], y = t.map((k) => p.getY(k)), z = t.map((k) => p.getZ(k)), is = t.every((k) => p.getX(k) < -2) && Math.min(...z) > z0 - 0.01 && Math.max(...z) < f.eave + 4.4 && Math.max(...y) - Math.min(...y) < 1.2;
      (is ? stack : rest).push(...t); if (is) for (const k of t) if (p.getZ(k) < z0 + 0.03) { let m = mine.find((q) => Math.abs(q[1] / q[2] - p.getY(k)) < 1.3); if (!m) mine.push((m = [0, 0, 0])); m[0] += p.getX(k); m[1] += p.getY(k); m[2]++; }
    }
    for (const [what, idx] of [['chimney', stack], ['house', rest]]) { const g = new THREE.BufferGeometry(); g.setAttribute('position', p); g.setIndex(idx); const m = new THREE.Mesh(g, down); m.name = what; m.matrixAutoUpdate = false; m.matrix.copy(h.M); m.matrixWorld.copy(h.M); all.push(m); }
    const front = new THREE.Mesh(new THREE.BoxGeometry(0.55, f.L, f.eave + 0.6), down); front.matrixWorld.copy(h.M).multiply(new THREE.Matrix4().setPosition(-0.175, f.L / 2, (f.eave + 0.6) / 2)); all.push(front); // windows and eaves tiles are copies, not in the wall: this closes their holes
    if (ours.has(f.id)) for (const [x, y, n] of mine) feet.push([f.id, y / n, new THREE.Vector3(x / n, y / n, z0 + 0.1).applyMatrix4(h.M)]);
  }
  const boxed = (list, C = 6) => { // the same triangles in world places, one small mesh per 6 m box: a ray then looks only into the boxes it crosses
    const cells = new Map(), t = [0, 1, 2].map(() => new THREE.Vector3());
    for (const m of list) { const P = m.geometry.attributes.position, I = m.geometry.index?.array ?? [...Array(P.count).keys()], flip = m.matrixWorld.determinant() < 0; // a mirrored house keeps its front sides
      for (let i = 0; i < I.length; i += 3) { t.forEach((v, k) => v.fromBufferAttribute(P, I[i + k]).applyMatrix4(m.matrixWorld)); const k = [m.name === 'chimney', ...['x', 'y', 'z'].map((a) => Math.floor((t[0][a] + t[1][a] + t[2][a]) / 3 / C))].join(); if (!cells.has(k)) cells.set(k, []); for (const v of flip ? [t[0], t[2], t[1]] : t) cells.get(k).push(v.x, v.y, v.z); } }
    return [...cells].map(([k, p]) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, down); m.name = k.startsWith('true') ? 'chimney' : 'house'; return m; });
  };
  const plain = boxed(all.splice(0)); all.push(...plain); const real = []; scene.updateMatrixWorld(true); scene.traverse((o) => { if (o.isMesh && !o.isInstancedMesh) for (let q = o; q; q = q.parent) if (/^restauradores\/(?!floor|things|hall|trees|stock)\w+\.glb/.test(q.name) && !/_far/.test(q.name)) { const m = new THREE.Mesh(o.geometry, down); m.matrixWorld.copy(o.matrixWorld); real.push(m); break; } }); all.push(...boxed(real));
  const hit = (o, d, back, what = all) => { down.side = back ? THREE.DoubleSide : THREE.FrontSide; ray.set(o, v.set(...d).normalize()); return ray.intersectObjects(what, false); };
  const eyes = []; for (const [k, z] of walked) { const i = Math.round(k / 1e4), j = k - 1e4 * i; if (i % 40 === 0 && j % 40 === 0) eyes.push(new THREE.Vector3(i * S, z + 1.65, -j * S)); }
  for (const [id, y, foot] of feet) {
    const up = hit(foot, [0, 1, 0], true).some((h) => h.object.name !== 'chimney'), under = up || hit(foot, [0, -1, 0], true).find((h) => h.object.name !== 'chimney')?.distance; // under a roof, or at most 0.3 m above one
    if (!up && !(under < 0.4)) bad.push(`${id}: foot at ${y.toFixed(1)} is ${under?.toFixed(1)} m above the roof`);
    const seen = (e, what) => { const h = hit(e, foot.clone().sub(e), false, what)[0]; return h?.object.name === 'chimney' && h.distance > e.distanceTo(foot) - 1.2; }, from = eyes.find((e) => e.distanceTo(foot) < 130 && seen(e, plain) && seen(e, all)); if (from) bad.push(`${id}: foot at ${y.toFixed(1)} seen from ${Math.round(from.x)}, ${Math.round(-from.z)}`);
  }
  if (process.env.LIST) console.log(bad.join('\n')); console.log(feet.length, 'chimneys of the plain houses,', bad.length ? 'WRONG: ' + bad.join('; ') : 'all on a roof'); return bad;
}
const PART = process.env.PART, T0 = performance.now(), took = (n) => console.log(`  (${n} after ${((performance.now() - T0) / 1000).toFixed(0)} s)`); // PART=chimneys | rest: two halves to run side by side
const a = PART === 'chimneys' ? [] : walk('light'); await place.full(); took('full'); const b = walk('near'); took('walked'); const c = PART === 'rest' ? [] : await chimneys(); took('chimneys'); if (PART === 'chimneys') { assert.deepEqual([...b, ...c], []); console.log('ok'); process.exit(0); } place.update(new THREE.Vector3(-125, 6, -250), 0.016);
let tris = 0, draws = 0; scene.traverse((o) => { if (o.isMesh) { draws++; tris += ((o.geometry.index ?? o.geometry.attributes.position).count / 3) * (o.isInstancedMesh ? o.count : 1); } }); console.log('in the scene with light and near:', Math.round(tris), 'triangles,', draws, 'draws');
const heavy = [];
for (const [n, x, y] of [['middle', -125, 250], ['south end', -85, 140], ['north end', -160, 390], ['behind the theatre', 0, 120], ['Largo do Duque do Cadaval', -112, 35], ['Rua 1.º de Dezembro', -73, 40]]) { // what stands visible, all round; each hand-built house exactly once
  place.update(new THREE.Vector3(x, 6, -y), 0.016); let v = 0, d = 0; const up = new Map(); scene.traverseVisible((o) => { if (o.isMesh) { d++; v += ((o.geometry.index ?? o.geometry.attributes.position).count / 3) * (o.isInstancedMesh ? o.count : 1); } const m = o.name.match(/^restauradores\/(?!floor|things|hall|trees|stock)(\w+?)(_far)?\.glb/); if (m) up.set(m[1], (up.get(m[1]) ?? 0) + 1); });
  console.log(`${n}: ${Math.round(v)} triangles, ${d} draws all round`); if (v >= 1e6 || d >= 250) heavy.push(n); for (const [h, k] of up) assert.equal(k, 1, `${h} stands ${k} times seen from ${n}`); assert(up.size > 4);
}
for (const [n, x, y, top, z] of [['road behind the wall', -124.9, 25, 9, 7.4], ['passage under the deck', -138, 48.5, 12, 9.4], ['deck', -140, 58, 18, 15.55]]) { const g = place.ground(x, y, top); assert(g && Math.abs(g.z - z) < 0.6, `${n}: ${g?.z}`); } // reached through the simple city only
{ // the release script takes the files named in place.json, without logos
  const named = JSON.parse(readFileSync(new URL('./place.json', import.meta.url))).files.map((f) => f + '.glb');
  assert.deepEqual([...named].sort(), [...asked].sort(), 'files in place.json is not what is loaded: run place_json.py');
  for (const f of [...named, 'restauradores/station.glb', 'restauradores/station_far.glb']) { const p = root + 'parts/' + f, q = p.replace('.glb', '_public.glb'); assert(existsSync(q) && read(q).J.asset.extras?.from === stamp(p), f + ' has no packed file of this build: run pack.mjs'); assert(!readFileSync(q).includes('brand_'), f + ' would go online with logos'); }
}
const edge = scene.getObjectByName('edge trees'); let lost = 0; assert.equal(edge.visible, false, 'edge trees stand twice'); edge.traverse((o) => { if (o.isMesh) { o.geometry.addEventListener('dispose', () => lost++); o.material.addEventListener('dispose', () => lost++); } });
place.light(); await new Promise((r) => setTimeout(r, 50)); assert(edge.visible && edge.children.reduce((n, o) => n + o.count, 0) === 14 && !lost, 'the trees of EDGE keep their leaves in the light version'); assert.equal(loaded.size, first, 'near files stay loaded: ' + [...loaded].map((g) => g.name)); place.dispose(); assert.equal(loaded.size, 0, 'still loaded: ' + [...loaded].map((g) => g.name)); assert.equal(scene.children.length, 0, 'left in the scene');
for (const n of ['eden', 'avenida', 'foz', 'boulevard', 'backs', 'condes']) assert(readFileSync(new URL(`./${n}_far.glb`, import.meta.url)).includes(`rest_farfront_${n}`), `${n}_far.glb has no picture of its fronts: run farpic.py`);
for (const f of ['stock.glb', 'trees.glb']) { // the walk melts meshes that share a material: each thing needs its own
  const b = readFileSync(new URL(f, import.meta.url)), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))), of = new Map();
  for (const m of j.meshes) { const k = m.primitives[0].material, n = m.name.split('__')[0]; assert.equal(of.get(k) ?? n, n, `${f}: ${n} shares a material with ${of.get(k)}`); of.set(k, n); }
}
assert.deepEqual([...a, ...b, ...c, ...heavy], []);
 console.log('ok');
