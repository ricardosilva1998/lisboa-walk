// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça dos Restauradores as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"). Floor, stairs and street things: square.py. Houses by hand: their own files. Plain rows: data/houses.json with parts/chiado/rows.js.
import { rest } from '../ground/rest.js';
import { shade } from '../ground/lay-next.js';
import { mow } from '../avenida/lawn.js';
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows } from '../chiado/rows.js';
import { sideWalls } from '../holes/side.js';
import { glaze } from '../windows/glass.js';

// Rua das Portas de Santo Antão: we hide these houses but front only their other sides. The first THEIRS stand on São Domingos' own fronts, 20 cm inside, and go while that place is there; nobody else builds the others.
const THEIRS = 9,
  JOINS = [[-6.59, 270.15, 0.97, 1.12, -8.93, 260.57, 0.94, 1.22], [0.17, 237.27, 0.53, 0.71, 3.61, 230.76, 0.46, 0.67], [10.84, 206.33, 0.03, 0.15, 12.04, 203.39, 0.02, 0.14]]; // mouths of the side streets, twice x y, our floor's height, the simple city's: a riser of paving between the two, 60 cm longer at each end, as long as those walls stand
const SIDE = [
  { a: [-31.99, 261.25], b: [-6.62, 270.82], z: 0.7, top: 15.8 },
  { a: [-6.62, 270.82], b: [-12.47, 286.25], z: 0.7, top: 15.8 },
  { a: [-6.11, 235.11], b: [-0.28, 237.7], z: 0.5, top: 15.1 },
  { a: [-0.28, 237.7], b: [-3.21, 245.59], z: 0.5, top: 15.1 },
  { a: [-3.2, 245.57], b: [-5.74, 250.56], z: 0.5, top: 15.5 },
  { a: [22.21, 167.4], b: [20.57, 171.87], z: -0.8, top: 16.5 },
  { a: [29.56, 134.83], b: [25.23, 150.17], z: -1.1, top: 14.8 },
  { a: [-29.16, 262.17], b: [-29.27, 262.47], z: 0.7, top: 14.9, windows: 0, roof: false, pipe: false },
  { a: [-2.29, 236.38], b: [-2.5, 236.86], z: 0.5, top: 6.3, windows: 0, roof: false, pipe: false },
  { a: [-7.45, 239.55], b: [-5.75, 235.05], z: 6.0, top: 15.1, windows: 0, roof: false, pipe: false },
  { a: [-36.3, 356.28], b: [-40.7, 369.63], z: 1.7, top: 20.8 },
  { a: [-40.7, 369.63], b: [-43.4, 370.6], z: 1.9, top: 20.8, windows: 0, roof: false, pipe: false },
  { a: [-45.78, 381.82], b: [-45.2, 383.59], z: 2.1, top: 19.1, windows: 0, roof: false, pipe: false },
  { a: [-45.2, 383.59], b: [-49.03, 394.67], z: 2.1, top: 19.1 },
  { a: [-49.03, 394.67], b: [-59.86, 392.03], z: 2.1, top: 19.1 },
  { a: [-59.86, 392.03], b: [-65.13, 390.04], z: 2.1, top: 19.1, windows: 0, roof: false, pipe: false },
  { a: [-65.13, 390.04], b: [-77.71, 384.32], z: 2.1, top: 19.1 },
  { a: [-77.71, 384.32], b: [-80.69, 382.97], z: 2.1, top: 19.1, windows: 0, roof: false, pipe: false },
  { a: [-118.55, 406.8], b: [-116.8, 400.15], z: 5.7, top: 9.9, windows: 0, roof: false, pipe: false }];      // the yard between two houses on the Avenida: no ground inside
const json = async (f) => (await fetch(new URL(f, import.meta.url))).json(),
  BUILT = ['eden', 'foz', 'avenida', 'backs', 'boulevard', 'condes', 'north', 'east', 'pavers', 'obelisk', 'largo'], // each has <name>.glb and <name>_far.glb
  HOUSE_NEAR = 60, // metres to a hand-built house: the real one up to here, back to its light version 5 m further on
  STOCK_NEAR = 28, // metres: full signals, shelters and kiosk up to here, thinned ones beyond
  SMALL = ['globe', 'bollard', 'bin', 'block'], SMALL_FAR = 90, // knee-high things: not drawn beyond this many metres
  THIN = 0.08, // metres: a thinned thing keeps one point in each cube of this size
  PANE = /^(rest_(foz_|condes_)?pane|glass)$/, // house windows; shops, the hotel's green glass and the lamps keep their own
  EDGE = [48, 49, 50, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66], // trees of data/floor.json beside the theatre and along the east side: one walks past them while the place is in its light version, so there too they have leaves
  TREE_NEAR = 38, // metres: full trees up to here, simpler ones beyond
  FLOOR = /^(asphalt|slab|sett|field|maze|dark|kerb|wide|pit|ring|paint|grass|ribbon|ship|basalt|soil)$/,
  KIND = { asphalt: 'asphalt', paint: 'asphalt', sett: 'sett', grass: 'grass', soil: 'loose', pit: 'loose' };

// leaves have no shine (a white veil over the crown otherwise) and one normal for both sides of a card, as in parts/ccb/near.js
function leaf(m, defines) { // only for the test page view.html: matt leaves; a standard material, the page teaches its sun shadow to that kind only
  const l = new THREE.MeshStandardMaterial({ name: m.name, map: m.map, alphaTest: m.alphaTest, roughness: 1, side: THREE.DoubleSide, vertexColors: m.vertexColors }), chunk = THREE.ShaderChunk;
  Object.assign(l.defines, defines);
  l.customProgramCacheKey = () => 'restauradores leaf';
  l.onBeforeCompile = (s) => {
    s.fragmentShader = s.fragmentShader
      .replace('#include <normal_fragment_begin>', chunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.'))
      .replace('#include <lights_physical_fragment>', chunk.lights_physical_fragment + '\nmaterial.specularColor = material.specularColorBlended = vec3(0.); material.specularF90 = 0.;');
  };
  return l;
}

// How much sky each point of the far tree crowns sees: rossio.js's crownShade, only for the boxes the points touch.
// That one walks every 0.4 m box round the whole mesh: 20 million for crowns spread over the square, about 50 s before anything else of the place loads
async function crownSky(geometry) { // in short pieces: 57 ms at once on Windows
  const P = geometry.attributes.position, I = geometry.index, S = 0.4, STEP = 0.5;
  geometry.computeBoundingBox();
  const lo = geometry.boundingBox.min, n = geometry.boundingBox.max.clone().sub(lo).divideScalar(S).ceil().addScalar(1),
    at = (x, y, z) => (x < 0 || y < 0 || z < 0 || x >= n.x || y >= n.y || z >= n.z ? -1 : x + n.x * (y + n.y * z));
  const area = new Map(), [a, b, c] = [0, 0, 0].map(() => new THREE.Vector3());
  for (let i = 0; i < I.count; i += 3) {
    if (i % 384 === 0) await rest();
    [a, b, c].forEach((v, k) => v.fromBufferAttribute(P, I.getX(i + k)));
    const m = a.clone().add(b).add(c).divideScalar(3).sub(lo).divideScalar(S).floor(), key = at(m.x, m.y, m.z);
    area.set(key, (area.get(key) ?? 0) + b.sub(a).cross(c.sub(a)).length() / 2);
  }
  const ways = [[0, 1, 0, 1.6], [0, -1, 0, 0.3], ...[0, 1, 2, 3].flatMap((k) => [[Math.cos(k * 1.571), 1, Math.sin(k * 1.571), 1], [Math.cos(k * 1.571 + 0.785), 0.15, Math.sin(k * 1.571 + 0.785), 0.7]])].map(([x, y, z, w]) => [new THREE.Vector3(x, y, z).normalize(), w]),
    total = ways.reduce((s, w) => s + w[1], 0), seen = new Map();
  function open(x, y, z) {
    const key = at(x, y, z);
    if (seen.has(key)) return seen.get(key);
    let sum = 0;
    for (const [d, w] of ways) {
      let leaf = 0;
      for (let r = 1; r < 16; r++) { const k = at(Math.round(x + d.x * r * STEP / S), Math.round(y + d.y * r * STEP / S), Math.round(z + d.z * r * STEP / S)); if (k < 0) break; leaf += area.get(k) ?? 0; }
      sum += w * Math.exp(-0.3 * leaf / S ** 3 * STEP);
    }
    seen.set(key, sum / total);
    return sum / total;
  }
  const sees = new Float32Array(P.count);
  for (let i = 0; i < P.count; i++) {
    if (i % 32 === 0) await rest();
    a.fromBufferAttribute(P, i).sub(lo).divideScalar(S).subScalar(0.5);
    const f = a.clone().floor();
    let s = 0, w = 0;
    for (let k = 0; k < 8; k++) {
      const X = f.x + (k & 1), Y = f.y + ((k >> 1) & 1), Z = f.z + (k >> 2), q = (1 - Math.abs(a.x - X)) * (1 - Math.abs(a.y - Y)) * (1 - Math.abs(a.z - Z));
      if (at(X, Y, Z) >= 0) { s += q * open(X, Y, Z); w += q; }
    }
    sees[i] = w ? s / w : 1;
  }
  geometry.setAttribute('leafSky', new THREE.BufferAttribute(sees, 1));
}

// A house comes in dozens of named objects: one mesh per material draws the same with a third of the calls. Real names (brand_) stay apart.
// Materials with no picture differ only in colour and gloss: the colour goes into the points and one material serves all of like gloss
const plain = (m) => !(m.map || m.normalMap || m.roughnessMap || m.metalnessMap || m.aoMap || m.emissiveMap || m.transparent || m.alphaTest || m.emissive?.getHex()),
  gloss = (r) => (r < 0.2 ? Math.round(r * 20) : r < 0.7 ? 'satin' : 'matt'), // glass-like ones keep their own
  triangles = (g) => (g.index ?? g.attributes.position).count / 3;
const kind = (o) => o.name.replace(/^brand_/, '').split('__')[0]; // which stock thing a mesh belongs to, its logo too
export function joined(group, of = () => '') { // of: what may not be melted together
  const by = new Map();
  group.updateMatrixWorld(true);
  group.traverse((o) => { if (!o.isMesh || /brand_/.test(o.name)) return; const g = o.geometry, m = o.material, k = of(o) + !!g.index + (plain(m) ? ['plain', m.side, Math.round(m.metalness * 2), gloss(m.roughness)].join() : m.uuid + Object.keys(g.attributes).sort().map((n) => n + g.attributes[n].itemSize + g.attributes[n].array.constructor.name + g.attributes[n].normalized)); by.has(k) ? by.get(k).push(o) : by.set(k, [o]); });
  for (const list of by.values()) {
    if (list.length < 2) continue;
    let { material } = list[0];
    const mixed = plain(material) && new Set(list.map((o) => o.material)).size + new Set(list.map((o) => Object.keys(o.geometry.attributes).sort().join())).size > 2;
    const parts = list.map((o) => {
      const g = o.geometry.clone().applyMatrix4(o.matrixWorld);
      if (!mixed) return g;
      const own = o.material.vertexColors && g.attributes.color, c = o.material.color, color = new Float32Array(3 * g.attributes.position.count);
      for (let i = 0; i < color.length / 3; i++) color.set(own ? [c.r * own.getX(i), c.g * own.getY(i), c.b * own.getZ(i)] : [c.r, c.g, c.b], 3 * i);
      for (const n of Object.keys(g.attributes)) if (n !== 'position' && n !== 'normal') g.deleteAttribute(n);
      return g.setAttribute('color', new THREE.BufferAttribute(color, 3));
    });
    if (mixed) { // a clone forgets what the walk has taught the material
      const rough = list.reduce((a, o) => a + o.material.roughness * triangles(o.geometry), 0) / list.reduce((a, o) => a + triangles(o.geometry), 0), old = material;
      material = old.clone(); material.defines = { ...old.defines }; material.onBeforeCompile = old.onBeforeCompile; material.color.setScalar(1); material.vertexColors = true; material.roughness = rough;
    }
    const one = new THREE.Mesh(mergeGeometries(parts), material);
    one.name = list[0].name; one.castShadow = list.some((o) => o.castShadow); one.receiveShadow = list.some((o) => o.receiveShadow);
    for (const o of list) { o.removeFromParent(); o.geometry.dispose(); }
    group.add(one);
  }
  return group;
}

// The same points, fewer triangles: all points of one small cube become one, what shrinks to nothing goes
export function thinned(geometry, cell) {
  const p = geometry.attributes.position, first = new Map(), seen = new Set(), index = [], I = geometry.index.array,
    to = Array.from({ length: p.count }, (_, i) => { const k = [p.getX(i), p.getY(i), p.getZ(i)].map((v) => Math.round(v / cell)).join(); return first.get(k) ?? (first.set(k, i), i); });
  for (let i = 0; i < I.length; i += 3) {
    const t = [to[I[i]], to[I[i + 1]], to[I[i + 2]]], low = t.indexOf(Math.min(...t)), k = [t[low], t[(low + 1) % 3], t[(low + 2) % 3]].join();
    if (t[0] === t[1] || t[1] === t[2] || t[2] === t[0] || seen.has(k)) continue;
    seen.add(k); index.push(...t);
  }
  const g = new THREE.BufferGeometry();
  for (const [n, a] of Object.entries(geometry.attributes)) g.setAttribute(n, a);
  g.setIndex(index);
  return g;
}

// publish/build.py takes the GLB files from "files" in place.json (written by place_json.py) and the data files from this line; near.check.mjs compares the first with what is loaded:
// new URL('./data/things.json') new URL('./data/floor.json') new URL('./data/houses.json')
export async function addRestauradores(scene, kit) {
  const [things, floorData, houses] = await Promise.all(['./data/things.json', './data/floor.json', './data/houses.json'].map(json)),
    far = new THREE.Group(),
    near = new THREE.Group();
  scene.add(far, near);
  near.visible = false;
  // no blue road, zebra stripes or kerb strip in the shade (parts/ground), and lawns without the picture's weave (parts/avenida)
  const grey = {
    dress(g) {
      shade(g, { only: /^(asphalt|slab|sett|field|maze|kerb|ribbon|ship|paint|basalt)$/, skip: /^$/ });
      mow(g);
      g.traverse((o) => o.material?.name === 'basalt' && o.material.color.setRGB(0.053, 0.048, 0.04)); // the strip shines in the sky's blue, which shade() leaves alone
    },
  };
  const get = async (f, to, how) => { const g = await kit.load('restauradores/' + f, how); to.add(g); return g; };
  const house = (n) => (g) => { joined(g, (o) => (PANE.test(o.material.name) ? 'glass' : '')); glaze(g, { match: PANE, across: n === 'largo' ? 20 : 60, defines: kit.defines }); return g; };
  const both = new THREE.Group(); scene.add(both);
  const theirs = sideWalls(SIDE.slice(0, THEIRS)).children.slice(), side = [...theirs, ...sideWalls(SIDE.slice(THEIRS)).children];
  const pave = new THREE.BufferGeometry(), at = JOINS.flatMap(([ax, ay, a0, a1, bx, by, b0, b1]) => {
    const l = Math.hypot(bx - ax, by - ay), u = (ay - by) / l, v = (bx - ax) / l, rim = [[-0.15, a0 - 0.05, b0 - 0.05], [0.04, a1 - 0.01, b1 - 0.01], [0.5, a1 - 0.02, b1 - 0.02]].map(([o, za, zb]) => [[ax + u * o - v * 0.6, za, -ay - v * o - u * 0.6], [bx + u * o + v * 0.6, zb, -by - v * o + u * 0.6]]);
    return [0, 1].flatMap((i) => [rim[i][0], rim[i][1], rim[i + 1][1], rim[i][0], rim[i + 1][1], rim[i + 1][0]]).flat();
  });
  for (const [k, v] of [['position', at], ['normal', at.map((_, i) => +(i % 3 === 1))], ['color', at.map(() => 0.3)]]) pave.setAttribute(k, new THREE.Float32BufferAttribute(v, 3));
  pave.setAttribute('wearAt', new THREE.Float32BufferAttribute(new Array(at.length / 3 * 2).fill(0), 2)); // the clean corner of the dirt picture (parts/walls/ledges.js)
  theirs[0].geometry = mergeGeometries([theirs[0].geometry, pave]);
  for (const m of side) { Object.assign(m.material.defines ??= {}, kit.defines); both.add(m); }
  const give = () => { const stay = !scene.children.some((o) => o.name === 'unmirrored'); if (theirs[0].visible === stay) return false; for (const m of theirs) m.visible = stay; return true; }; // 'unmirrored': an object of São Domingos, in the scene as long as that place is
  const [floor, wood, , ...plain] = await Promise.all([get('floor_light.glb', far, grey), kit.load('restauradores/trees.glb'), get('hall.glb', both), ...BUILT.map((n) => get(n + '_far.glb', far).then(house(n)))]);
  floor.updateMatrixWorld(true);
  floor.traverse((o) => { // the rough crowns and stems of EDGE go
    if (!o.isMesh || !/^(crown|bark)$/.test(o.material.name)) return;
    const { position: P } = o.geometry.attributes, I = o.geometry.index, v = new THREE.Vector3(), keep = [];
    for (let i = 0; i < I.count; i += 3) { v.fromBufferAttribute(P, I.getX(i)).applyMatrix4(o.matrixWorld); if (!EDGE.some((k) => Math.hypot(floorData.trees[k][0] - v.x, floorData.trees[k][1] + v.z) < 5)) keep.push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); }
    o.geometry.setIndex(keep);
  });
  const crowns = [];
  floor.traverse((o) => { // the far crowns are lit like leaves here: under a "leaf" name the page shades them itself, see crownSky
    if (!o.isMesh || o.material.name !== 'crown') return;
    crowns.push(crownSky(o.geometry));
    Object.assign(o.material.defines ??= {}, { LEAF: '', LEAF_LIGHT: 'vec4(.6, .66, .6, .45)' });
    o.material.needsUpdate = true;
  });
  await Promise.all(crowns);
  const kinds = [], green = new Map(); // names: tree_<shape>_<level>__<material>; the walk's own leaf materials (LEAF) stay as they are
  wood.updateMatrixWorld(true);
  wood.traverse((o) => {
    if (!o.isMesh) return;
    if (o.material.alphaTest && !('LEAF' in (o.material.defines ?? {}))) { if (!green.has(o.material)) green.set(o.material, leaf(o.material, kit.defines)); o.material = green.get(o.material); }
    const [, shape, level] = o.name.match(/^tree_(\d)_(near|mid)/);
    kinds.push({ o, shape: +shape, level, own: o.matrixWorld.clone() });
  });
  const stand = (t, i, m = new THREE.Matrix4()) => { const [x, y, z, size] = floorData.trees[i]; return m.makeRotationAxis(new THREE.Vector3(0, 1, 0), i * 2.4).scale(new THREE.Vector3(1, 1, 1).multiplyScalar(size ?? 0.86 + 0.05 * (i % 5))).setPosition(x, z, -y).multiply(t.own); };
  const edge = new THREE.Group(); edge.name = 'edge trees'; far.add(edge);
  for (const t of kinds) if (t.level === 'mid') { const at = EDGE.filter((i) => i % 3 === t.shape), many = new THREE.InstancedMesh(t.o.geometry, t.o.material, at.length); at.forEach((i, n) => many.setMatrixAt(n, stand(t, i))); many.castShadow = many.receiveShadow = true; many.computeBoundingSphere(); edge.add(many); }
  const papers = [], // every plain house, for the notices and posters on it
    aside = [], // plain fronts nobody sees from the square: the block's side on the Largo (behind the station), and Rua 1.º de Dezembro's east side from beyond y 190 (Rossio's painted wall stands behind it)
    rows = addRows(scene, houses, { windows: 20, dress(h) { const x = h.mid.x, y = -h.mid.z; papers.push(h); if (y < 95 && (x < -94 || (x > -72 && x < -60))) aside.push([h, x < -94 ? 105 : 190]); } }),
    far0 = kit.floor(floor, FLOOR, KIND),
    walk = steps(things.walk);
  for (const [name, x, y, z, turn, tint] of things.cafe) rows.spot(name, x, y, z, turn, { tint });
  let real = null, trees = null, was = '', flat = far0, homes = null; // homes: [real house, light version, its box]
  const stuff = []; // the instanced things

  // The half-ball stones: hewn by hand, so no two alike. Lumps and facets in the one shape; size, turn, tilt and tone for each place. No more triangles or draws.
  const chance = (...k) => { const v = Math.sin(k.reduce((a, q, i) => a + q * [127.1, 311.7, 74.7, 53.9][i], 1.7)) * 43758.5453; return v - Math.floor(v); };
  function hewn(geometry) {
    const g = geometry.toNonIndexed(), p = g.attributes.position, smooth = g.attributes.normal.clone();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = [x, y, z].map((v) => Math.round(v * 200)), by = y > 0.03 ? 0.036 : 0.01, d = [1, 2, 3].map((n) => by * (chance(...k, n) - 0.5)); // each way by itself: no even ribs
      p.setXYZ(i, x + d[0], y + d[1], z + d[2]);
    }
    g.computeVertexNormals(); // flat facets, softened with the dome's own
    const n = g.attributes.normal, a = new THREE.Vector3(), b = new THREE.Vector3();
    for (let i = 0; i < n.count; i++) { a.fromBufferAttribute(n, i).lerp(b.fromBufferAttribute(smooth, i), 0.35).normalize(); n.setXYZ(i, a.x, a.y, a.z); }
    g.setIndex([...Array(p.count).keys()]);
    return g;
  }
  function uneven(x, y) { // [matrix in the thing's own frame, tone] by the place alone
    const r = (i) => chance(x, y, i) - 0.5, size = 1 + 0.2 * r(1), tone = 0.9 + 0.3 * r(5);
    const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(0.14 * r(2), 6.3 * r(3), 0.14 * r(4))).scale(new THREE.Vector3(size, size * (1 + 0.16 * r(6)), size));
    return [m, new THREE.Color(tone * (1 + 0.06 * r(7)), tone, tone * (1 - 0.06 * r(7)))];
  }
  function instanced(group, spots, name = kind) { // one draw call per material for all copies of a thing
    const out = [], m = new THREE.Matrix4(), up = new THREE.Vector3(0, 1, 0);
    group.updateMatrixWorld(true);
    group.traverse((o) => { if (o.isMesh) out.push(o); });
    for (const o of out) {
      const at = spots[name(o)] ?? [], odd = name(o) === 'globe' ? at.map(([x, y]) => uneven(x, y)) : null,
        all = at.map(([x, y, z, turn = 0, s = 1], i) => { m.makeRotationAxis(up, (turn * Math.PI) / 180).scale(new THREE.Vector3(s, s, s)).setPosition(x, z, -y); if (odd) m.multiply(odd[i][0]); return m.multiply(o.matrixWorld).clone(); });
      const keep = o.material.transparent || ['block', 'kiosk'].includes(name(o)); // thinned, glass turns into white boards and few or one-off things into rolls (review 2)
      const shape = odd ? hewn(o.geometry) : o.geometry;
      const [full, far] = [shape, keep ? shape : thinned(shape, THIN)].map((g) => {
        const many = new THREE.InstancedMesh(g, o.material, Math.max(1, at.length));
        many.name = o.name;
        all.forEach((a, i) => { many.setMatrixAt(i, a); if (odd) many.setColorAt(i, odd[i][1]); });
        many.castShadow = many.receiveShadow = true;
        many.computeBoundingSphere(); // round all its places, so it holds for any choice of them
        near.add(many);
        return many;
      });
      full.count = at.length; far.count = 0; full.visible = !!at.length; far.visible = false;
      stuff.push({ full, far, small: SMALL.includes(name(o)) || o.name.startsWith('brand_'), at, all, odd, was: '' });
      o.removeFromParent();
    }
    return group;
  }
  function sort(eye) { // which copy of a thing is drawn full, by distance
    let changed = false;
    for (const t of stuff) {
      const close = t.at.map(([x, y]) => { const d = Math.hypot(x - eye.x, y + eye.z); return d < STOCK_NEAR ? true : t.small && d > SMALL_FAR ? null : false; }), key = close.join();
      if (key === t.was) continue;
      t.was = key; changed = true;
      for (const [many, want] of [[t.full, true], [t.far, false]]) {
        let n = 0;
        t.all.forEach((a, i) => { if (close[i] !== want) return; if (t.odd) many.setColorAt(n, t.odd[i][1]); many.setMatrixAt(n++, a); });
        many.count = n; many.visible = n > 0 && many.geometry.index.count > 0; many.instanceMatrix.needsUpdate = true; if (many.instanceColor) many.instanceColor.needsUpdate = true;
      }
    }
    return changed;
  }
  async function build() {
    const [fine, , stock, , ...houses] = await Promise.all([get('floor.glb', near, grey), get('things.glb', near).then((g) => joined(g)), kit.load('restauradores/stock.glb'), rows.full(), ...BUILT.map((n) => get(n + '.glb', near).then(house(n)))]);
    instanced(joined(stock, kind), things.spots);
    flat = kit.floor(fine, FLOOR, KIND);
    trees = kinds.map((t) => { const many = new THREE.InstancedMesh(t.o.geometry, t.o.material, floorData.trees.length); many.castShadow = many.receiveShadow = true; many.frustumCulled = false; near.add(many); return { ...t, many }; });
    homes = houses.map((g, i) => [g, plain[i], new THREE.Box3().setFromObject(g)]);
    return [stock];
  }
  function plant(eye) { // which tree is drawn how, by distance
    const level = floorData.trees.map(([x, y, , size]) => { const d = Math.hypot(x - eye.x, y + eye.z); return d < TREE_NEAR ? 'near' : size && d > SMALL_FAR + 30 ? 'none' : 'mid'; }) /* the Largo's small trees go like the small things */, key = level.join();
    if (key === was) return false;
    was = key;
    const m = new THREE.Matrix4();
    for (const t of trees) {
      let n = 0;
      floorData.trees.forEach((_, i) => { if (i % 3 === t.shape && level[i] === t.level) t.many.setMatrixAt(n++, stand(t, i, m)); });
      t.many.count = n; t.many.instanceMatrix.needsUpdate = true;
    }
    return true;
  }
  function choose(eye) { // each hand-built house by its own distance
    let changed = false;
    for (const [g, light, box] of homes) {
      const d = Math.hypot(Math.max(box.min.x - eye.x, 0, eye.x - box.max.x), Math.max(box.min.z - eye.z, 0, eye.z - box.max.z)), on = d < HOUSE_NEAR + (g.visible ? 5 : 0);
      if (g.visible !== on || light.visible === on) { g.visible = on; light.visible = !on; changed = true; }
    }
    return changed;
  }
  let from = null;
  function hide(eye) { // after rows.update, which sets a front only when its step changes; from above (over 25 m) all stand
    if (from && from.distanceTo(eye) < 2) return false;
    from = eye.clone();
    let changed = false;
    for (const [h, y] of aside) for (const [i, o] of [h.fullMesh, h.lightMesh, h.painted].entries()) { if (!o) continue; const on = h.step === i && !(-eye.z > y && eye.y < 25); if (o.visible !== on) { o.visible = on; changed = true; } }
    for (const h of papers) { // one draw per house for a few sheets of paper: only within 70 m; taken out of h.boards, or rows.js shows them again at every step
      if (h.boards?.length) { h.papers = h.boards; h.boards = []; }
      const on = h.step < 2 && h.mid.distanceTo(eye) - h.span < 70;
      for (const o of h.papers ?? []) if (o.visible !== on) { o.visible = on; changed = true; }
    }
    return changed;
  }
  const show = (on) => { near.visible = on; floor.visible = edge.visible = !on; if (!on) for (const g of plain) g.visible = true; };
  const drop = () => { if (!real) return; const r = real; real = null; flat = far0; r.then((g) => { for (const x of [...near.children, ...(g ?? [])]) if (trees?.some((t) => t.many === x)) x.dispose(); /* shape and leaf pictures are shared with EDGE */ else kit.drop(x); near.clear(); stuff.length = 0; trees = homes = null; was = ''; }); };
  const wall = ([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 });

  return {
    ground(x, y, top = Infinity) { return walk(x, y, top) ?? flat(x, y, top); }, // stairs lie in the holes of the floor
    walls: [...things.walls.map(wall), ...SIDE.map(({ a, b, z, top }) => wall([...a, ...b, z, top])), ...rows.walls],
    posts: [...things.posts, ...things.spots.block.flatMap(([x, y, , a]) => [-.8, .8].map((d) => [x - d * Math.sin(a * Math.PI / 180), y + d * Math.cos(a * Math.PI / 180), .4]))] // both ends of the stone benches, 2.4 m long
      .map(([x, y, r]) => ({ x, y, r, z0: -2, z1: 20 })),
    async full() { real ??= build(); await real; await rows.full(); if (real) show(true); },
    light() { show(false); rows.light(); aside.length = papers.length = 0; from = null; drop(); },
    update(eye, dt) { const a = rows.update(eye, dt), e = hide(eye), f = give(), b = trees ? plant(eye) : false, c = homes && near.visible ? choose(eye) : false, d = near.visible ? sort(eye) : false; return !!(a || b || c || d || e || f); },
    dispose() { drop(); for (const g of [...far.children, ...both.children, wood]) if (g !== edge) kit.drop(g); far.removeFromParent(); both.removeFromParent(); near.removeFromParent(); rows.dispose(); },
  };
}

// Treads and ramp as a ground function: things.walk = triangles [[x, y, z] x 3] in the holes of the floor
export function steps(tris) {
  const T = tris.map(([a, b, c]) => { const d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]); return { a, b, c, d }; }).filter((t) => Math.abs(t.d) > 1e-6);
  return (x, y, top) => {
    let best = null;
    for (const { a, b, c, d } of T) {
      const u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / d, v = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / d, w = 1 - u - v;
      if (u < -1e-6 || v < -1e-6 || w < -1e-6) continue;
      const z = u * a[2] + v * b[2] + w * c[2];
      if (z <= top && (!best || z > best.z)) best = { z, kind: 'steps', sx: (a[2] * (b[1] - c[1]) + b[2] * (c[1] - a[1]) + c[2] * (a[1] - b[1])) / d, sy: (a[2] * (c[0] - b[0]) + b[2] * (a[0] - c[0]) + c[2] * (b[0] - a[0])) / d };
    }
    return best;
  };
}
