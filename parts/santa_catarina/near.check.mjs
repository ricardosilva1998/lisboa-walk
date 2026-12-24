// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/santa_catarina/near.check.mjs [list]      the place without a browser: every way through it and out into each street, triangles and draws from ten places, nothing left at the end (after parts/principe_real/near.check.mjs)
import { existsSync, readFileSync } from 'node:fs';
import assert from 'node:assert';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = (f) => setTimeout(f, 0);
globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
const pixels = (w, h) => ({ data: new Uint8ClampedArray(4 * w * h) }), ctx = new Proxy({}, { get: (t, k) => (k in t ? t[k] : k === 'createImageData' ? pixels : k === 'getImageData' ? (x, y, w, h) => pixels(w, h) : /Gradient/.test(k) ? () => ({ addColorStop() {} }) : () => {}), set: (t, k, v) => ((t[k] = v), true) });
globalThis.OffscreenCanvas = class { constructor(w, h) { this.width = w; this.height = h; } getContext() { return ctx; } };
globalThis.fetch = async (u) => { const b = readFileSync(String(u)[0] === '/' ? new URL('../..' + u, import.meta.url) : new URL(u)); return { ok: true, json: async () => JSON.parse(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
THREE.TextureLoader.prototype.loadAsync = async (u) => { assert(!String(u).startsWith('file:') || existsSync(new URL(u)), u); return new THREE.Texture(); };
const root = new URL('../..', import.meta.url).pathname, { floorOf, obstacles } = await import(root + 'app/places.js'), { addSantaCatarina } = await import('./near.js'), bare = false, missing = new Set();
const quiet = console.error; console.error = () => {}; // Node cannot open the pictures inside a GLB
const loaded = new Set(), scene = new THREE.Scene(), kit = { defines: {}, ground: () => null, floor: floorOf, drop: (g) => { g.traverse((o) => loaded.delete(o)); g.removeFromParent(); }, load: async (f) => { if (bare && f.startsWith('principe_real') || !existsSync(root + 'parts/' + f)) { missing.add(f); throw new Error('not there: ' + f); } const b = readFileSync(root + 'parts/' + f), g = (await new GLTFLoader().parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; g.name = f; loaded.add(g); return g; } };
const place = await addSantaCatarina(scene, kit), solid = obstacles(place.walls, place.posts), read = (f) => JSON.parse(readFileSync(new URL(f, import.meta.url)));
if (typeof place.moving !== 'boolean') throw new Error('moving');
for (const w of [...place.walls, ...place.posts]) assert(Object.values(w).every(Number.isFinite) && w.z1 > w.z0, JSON.stringify(w));
const inside = (l, x, y) => { let on = false; for (let i = 0, j = l.length - 1; i < l.length; j = i++) if (l[i][1] > y !== l[j][1] > y && x < (l[j][0] - l[i][0]) * (y - l[i][1]) / (l[j][1] - l[i][1]) + l[i][0]) on = !on; return on; };
const { outline } = read('place.json');
const WAYS = { // both ends lie in a neighbour's ground, unless the way ends here
  'Rua de Santa Catarina to Largo do Calhariz': [[-881, -173.5], [-868, -179], [-840, -193], [-818, -204], [-808, -200], [-795, -205.5], [-786, -206], [-775, -200], [-760, -188], [-745, -177.5], [-722, -161.5], [-712, -155], [-700, -147], [-686, -137.5], [-672, -128.5]],
  'terrace: street, esplanade, stair, kiosk, gate, street': [[-849.5, -192.6], [-850, -197.5], [-848.6, -206], [-845.4, -216], [-841.2, -228], [-832, -240.5], [-825.56, -241.7], [-819.56, -235.46], [-815.5, -235.6], [-816.21, -231.95], [-810.6, -226.1], [-816, -219.5], [-818.5, -210], [-814, -203]],
  'esplanade to its south end': [[-841.2, -228], [-833, -242], [-822, -251]],
  'lane to the palace': [[-818.5, -210], [-816, -219.5], [-803, -229], [-788, -238]],
  'upper square': [[-808, -208], [-800, -212], [-790, -219], [-787, -213], [-780, -205]],
  'Combro stair, Rua Doutor Luis de Almeida e Albuquerque': [[-727.5, -90.5], [-740, -103], [-757, -118], [-756, -123], [-740, -135], [-722, -149], [-713, -154]],
  'Hera stair, Travessa de Santa Catarina, bend': [[-783, -106], [-770, -112.5], [-760, -118.5], [-763, -124], [-776, -137], [-791, -151], [-800, -168], [-806, -178], [-808, -186], [-808, -200]],
  'Rua do Sol': [[-808, -143.2], [-798, -148.5], [-791, -151]],
  'Portuguesa stair, Rua do Almada, Cabral': [[-776, -200], [-776, -206.8], [-762, -215], [-752, -221.5], [-750, -226], [-757, -238], [-766, -251], [-765, -252], [-761.5, -254.8]],
  'Rua do Almada north': [[-750, -222], [-745, -217], [-737.5, -206]],
  'Laranjeira stair': [[-755, -183], [-750, -185.5], [-742.5, -190.2]],
  'Sequeiro stair, Rua do Almada': [[-719.5, -158.5], [-718.45, -162.82], [-708.8, -169.8], [-704, -165], [-697.5, -156], [-694, -150], [-693, -145]],
  'Rua do Almada down to Bica': [[-708.8, -169.8], [-712.5, -174.5], [-721, -187]],
};
function walk(name, line) { let z = null, metres = 0, aside = 0, high = 0, ends = 0, last = null, where = null;
  for (let k = 1; k < line.length; k++) { const [a, b] = [line[k - 1], line[k]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.ceil(l / .1), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l];
    for (let i = 0; i <= n; i++) { const x = a[0] + (b[0] - a[0]) * i / n, y = a[1] + (b[1] - a[1]) * i / n, here = inside(outline, x, y); if (last !== null && here !== last) ends++; last = here; if (!here) { z = null; continue; }
      const free = (d) => { const [X, Y] = [x - u[1] * d, y + u[0] * d], f = place.ground(X, Y); return f && (z === null || Math.abs(f.z - z) < .37) && !solid(X, Y, .28).some((t) => t.z0 < f.z + 1.6 && t.z1 > f.z + .3); }, d = [0, .25, -.25, .5, -.5, .75, -.75, 1, -1, 1.5, -1.5, 2, -2].find(free);
      if (d === undefined) { const f = place.ground(x, y); fails.push(`${name}: closed at ${x.toFixed(1)}, ${y.toFixed(1)}: ${f ? `floor ${f.z.toFixed(2)} after ${z?.toFixed(2)}` : 'no floor'} ${JSON.stringify(solid(x, y, .28)[0] ?? '')}`); break; }
      const f = place.ground(x - u[1] * d, y + u[0] * d); if (z !== null && Math.abs(f.z - z) > high) { high = Math.abs(f.z - z); where = [x, y].map(Math.round); } z = f.z; metres += l / n; aside = Math.max(aside, Math.abs(d)); } }
  console.log(`${name}: ${Math.round(metres)} m, highest step ${high.toFixed(2)} at ${where}, aside ${aside}, out of our ground ${ends}x`); return metres; }
const fails = []; let total = 0; for (const [n, l] of Object.entries(WAYS)) total += walk(n, l); console.log(Math.round(total), 'm of ways'); if (fails.length) console.log(fails.join('\n'));
const low = place.things.posts.filter((p) => { const g = place.ground(p.x, p.y); return !g || Math.abs(p.z0 + .5 - g.z) > .3; }); console.log('things whose foot is not on the ground:', low.length, JSON.stringify(low.slice(0, 5)));
const seen = () => { let tris = 0, draws = 0; scene.traverseVisible((o) => { if (o.isMesh && (o.count ?? 1)) { const g = o.geometry, n = Math.min(g.drawRange.count, (g.index ?? g.attributes.position).count) / 3; draws += Array.isArray(o.material) ? o.material.length : 1; tris += n * (o.isInstancedMesh ? o.count : 1); } }); return [Math.round(tris), draws]; };
await new Promise((r) => setTimeout(r, 600)); // the far roofs are built in pieces
const light = seen(); console.log('light:', ...light, 'triangles, draws'); if (process.argv.includes('light')) { const l = []; scene.traverseVisible((o) => o.isMesh && l.push([Math.round((o.geometry.index ?? o.geometry.attributes.position).count / 3 * (o.isInstancedMesh ? o.count : 1)), o.name])); console.log(l.sort((a, b) => b[0] - a[0]).join('\n')); }
const SPOTS = { 'esplanade north': [-848, -206], 'esplanade middle': [-843, -222], 'below the giant': [-834, -236], 'south end': [-822, -250], kiosk: [-815, -236], 'upper square': [-797, -212], bend: [-808, -196], 'museum gate': [-793, -205], 'Travessa de Santa Catarina': [-776, -137], 'top of Combro stair': [-757, -120], 'Marechal Saldanha': [-745, -177], fork: [-712, -155], 'Calhariz': [-686, -138], 'Portuguesa foot': [-750, -224], 'west end': [-868, -179] }, eye = ([x, y]) => new THREE.Vector3(x, 1.65 + place.ground(x, y).z, -y);
await place.full(eye(SPOTS.kiosk)); let worst = [0, 0]; for (const [n, p] of Object.entries(SPOTS)) { place.update(eye(p)); const s = seen(); worst = worst.map((v, i) => Math.max(v, s[i])); console.log(n.padEnd(28), ...s); }
if (process.argv.includes('list')) { const l = []; scene.traverseVisible((o) => o.isMesh && l.push([Math.round((o.geometry.index ?? o.geometry.attributes.position).count / 3 * (o.isInstancedMesh ? o.count : 1)), o.name])); console.log(l.sort((a, b) => b[0] - a[0]).slice(0, 30).join('\n')); }
place.light(); assert.deepEqual(seen(), light, 'the light version is not as before'); await place.full(eye(SPOTS.bend)); place.dispose(); assert.equal(loaded.size, 0, 'still loaded'); assert.equal(scene.children.length, 0, 'left in the scene: ' + scene.children.map((o) => o.name));
assert(!fails.length && !low.length, 'ways or things'); assert(light[0] <= 30000 && light[1] <= 20, 'light version over the budget'); assert(worst[0] <= 1e6 && worst[1] <= 250, 'over the budget: ' + worst); console.log('ok');
