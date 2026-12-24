// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/holes/dump.mjs --places a,b --stations <file.json> --out <file> [--light] [--rossio] [--over <folder>]      (--over: files in there, by the same path, go before the project's own: an older or a repaired state)
// The walk's own files without a browser: runs each place's near.js (the first one in full, its neighbours light, or full too with a + before the name) and the simple city (far/tiles.js) in Node and writes every triangle that would be drawn in a box, as it stands for an eye at one spot. Stations: [{ at: [x, y], box: [x0, y0, x1, y1] }, ...], all in one run, written as <file>-0, <file>-1 ...
// <file>.bin: 9 float32 per triangle (x east, y north, z up), then one uint32 per triangle: its mesh. <file>.json: the meshes and the state of the places. tools/holes.py reads both. Stand-ins for the browser as in parts/restauradores/near.check.mjs
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { parseArgs } from 'node:util';
const root = new URL('../..', import.meta.url).pathname;
registerHooks({ resolve: (s, c, next) => next(s.startsWith('/') && !existsSync(s) && existsSync(root + s.slice(1).split('?')[0]) ? 'file://' + root + s.slice(1) : s, c) });      // '/city/road.js' is the page's address
const THREE = await import('three'), { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'), { MeshoptDecoder } = await import('three/addons/libs/meshopt_decoder.module.js');
const { values: o } = parseArgs({ options: { places: { type: 'string', default: '' }, stations: { type: 'string' }, out: { type: 'string' }, light: { type: 'boolean' }, rossio: { type: 'boolean' }, over: { type: 'string' }, walk: { type: 'string' } } });
globalThis.self ??= globalThis; globalThis.requestAnimationFrame = f => setTimeout(f, 0);
globalThis.createImageBitmap = async () => ({ width: 4, height: 4, close() {} });
const real = f => { const names = f.endsWith('.glb') ? [f.replace(/\.glb$/, '_public.glb'), f] : [f]; for (const from of [o.over && o.over + '/', root]) if (from) for (const n of names) if (existsSync(from + n)) return from + n; return root + f; };      // the _public file goes online where there is one (publish/build.py)
const pixels = (w, h) => ({ width: w, height: h, data: new Uint8ClampedArray(4 * w * h) }), ctx = new Proxy({}, { get: (t, k) => k in t ? t[k] : k === 'createImageData' ? pixels : k === 'getImageData' ? (x, y, w, h) => pixels(w, h) : k === 'measureText' ? () => ({ width: 10 }) : /Gradient|Pattern/.test(String(k)) ? () => ({ addColorStop() {} }) : () => {}, set: (t, k, v) => (t[k] = v, true) });
const Canvas = class { constructor(w = 4, h = 4) { this.width = w; this.height = h; } getContext() { return ctx; } };
globalThis.OffscreenCanvas = Canvas; const blank = new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => '' : k === 'then' ? undefined : blank, set: () => true, apply: () => blank });      // a button or panel of the page: takes everything, does nothing
globalThis.document ??= { createElement: t => t === 'canvas' ? new Canvas() : blank, createElementNS: () => new Canvas(), body: blank }; globalThis.addEventListener ??= () => {}; globalThis.removeEventListener ??= () => {};
globalThis.fetch = async u => { const s = String(u?.url ?? u).split('?')[0], p = s.startsWith('file:') ? decodeURIComponent(new URL(s).pathname) : s, f = real([o.over && o.over + '/', root].reduce((q, r) => r && q.startsWith(r) ? q.slice(r.length) : q, p).replace(/^\//, '')), b = existsSync(f) ? readFileSync(f) : null; return { ok: !!b, status: b ? 200 : 404, json: async () => JSON.parse(b), text: async () => String(b), blob: async () => new Blob([b]), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
THREE.TextureLoader.prototype.loadAsync = async () => new THREE.Texture(); THREE.TextureLoader.prototype.load = (u, done) => { const t = new THREE.Texture(); done && setTimeout(() => done(t), 0); return t; };
const said = [], note = (...a) => said.push(a.map(x => x?.message ?? String(x)).join(' ').slice(0, 300)); console.error = console.warn = note;      // Node cannot open the pictures inside a GLB
process.on('unhandledRejection', e => note('unhandled', e));

const { floorOf, nameless } = await import(root + 'app/places.js'), { openFar } = await import(real('far/tiles.js'));      // --over with a new simple city: its program belongs to its data
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), read = async f => { const b = readFileSync(real('parts/' + f)), g = (await loader.parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; g.name = f; return nameless(g, true) ?? new THREE.Group(); };
let coming = 0; GLTFLoader.prototype.load = function (u, ok, _, no) { coming++; read(String(u).split('?')[0].replace(/^\/?parts\//, '')).then(scene => ok({ scene, scenes: [scene], animations: [], parser: { json: {} } })).catch(e => no?.(e)).finally(() => coming--); };      // files a part fetches itself
const stations = o.walk ? [{ at: [0, -200], box: [0, 0, 0, 0] }] : JSON.parse(readFileSync(o.stations)), [x, y] = stations[0].at, names = o.places.split(',').filter(Boolean), state = {}, ups = []; const parse = async (f, how) => { coming++; try { const g = await read(f); how?.dress?.(g); return g; } finally { coming--; } };      // dress: like load() in app/rossio.js, Carmo lays its whole square in there

const city = new THREE.Scene(); city.name = 'city';
const far = await openFar(city, { hide: true, around: false }), floors = [], inside = (r, px, py) => { let odd = false; for (let k = 0, j = r.length - 1; k < r.length; j = k++) { const [a, c] = r[k], [d, e] = r[j]; if (c > py !== e > py && px < (d - a) * (py - c) / (e - c) + a) odd = !odd; } return odd; };
const below = (px, py, top = Infinity) => { let g = null; for (const p of floors) if (p.of.some(o => inside(o, px, py))) { const f = p.up.ground?.(px, py, top); if (f && !(g?.z >= f.z)) g = f; } const s = g ?? far.under(px, py, top); return s && { sx: 0, sy: 0, kind: 'calcada', ...s }; };      // as under() in app/around.js: the places answer first, then the simple city; meet() bends floors to it (Municipio, 23 December)
if (!o.rossio) far.list.areas = far.list.areas.filter(a => !/^Rossio/.test(a.name)); far.list.areas = far.list.areas.filter(a => !/Rua Augusta/.test(a.name));      // Rua Augusta itself is not here (city/): the simple one stands in for it
const eye = new THREE.Vector3(x, 0, -y), patience = async () => { for (let i = 0, still = 0; i < 4000 && still < 3; i++) { still = far.follow(eye) ? 0 : still + 1; await new Promise(r => setTimeout(r, 5)); } };
await patience(); eye.y = (far.under(x, y)?.z ?? 0) + 1.65;
const hidden = () => far.setHiding(true), scenes = [[city, 'city']];
if (o.rossio) { const g = new THREE.Scene(); const OF = { 'south/part_far': [-40, -190, 60, -95], 'west/part_far': [-75, -110, -35, 95], 'east/part_far': [35, -110, 90, 95], 'north/part_far': [-60, 75, 75, 125], 'restauradores/station_far': [-110, 60, -45, 135] };      // like sides() in app/walk.js: the sides of the square in full near by
  const close = r => r && stations.some(({ at: [px, py] }) => Math.hypot(Math.max(r[0] - px, 0, px - r[2]), Math.max(r[1] - py, 0, py - r[3])) < 60);
  for (const f of JSON.parse(readFileSync(root + 'app/walk.json'))) { const q = close(OF[f]) ? f.replace('_far', '') : f; g.add(await parse(q + (q.includes('/') ? '' : '/part') + '.glb')); } g.traverse(q => { if (/^(R_wall|south_far_R|A_street_end|ginjinha_standin)/.test(q.name)) q.visible = false; }); scenes.push([g, 'rossio']); }
for (const asked of names) {
  const name = asked.replace('+', '');
  const d = JSON.parse(readFileSync(real(`parts/${name}/place.json`))), scene = new THREE.Scene(), renderer = { capabilities: { getMaxAnisotropy: () => 8, maxTextureSize: 8192 }, shadowMap: {}, getContext: () => ({}), initTexture() {}, compileAsync: async () => {}, compile() {}, getRenderTarget: () => null, setRenderTarget() {}, render() {}, info: { memory: {}, render: {} } };
  const kit = { defines: {}, toSun: new THREE.Vector3(.5, .6, .4), renderer, far, ground: below, floor: floorOf, load: parse, drop: g => g.removeFromParent() };
  try {
    if (name === 'cristo_rei') await (await import(root + 'parts/cristo_rei/far.js')).addFarCristoRei(scene);      // the page has the far monument first, near.js asks for it
    const up = await (await import(real(`parts/${name}/near.js`)))[d.add](scene, kit); state[name] = 'light';
    floors.push({ up, of: d.line ? [] : [d.outline, ...d.floors ?? []] });      // before full(), like p.up in app/places.js
    far.list.areas.push(...[...d.line ? [] : [d.outline], ...d.hide ?? []].map(outline => ({ name: d.name, outline, place: name }))); hidden();
    if (!o.light && up.full && (asked === names[0] || asked[0] === '+')) { await up.full(eye); state[name] = 'full'; }
    ups.push([name, up]);
  } catch (e) { state[name] = 'failed: ' + (e.stack ?? e).toString().slice(0, 400); }
  scenes.push([scene, name]);
}

if (o.walk) { console.log(JSON.stringify(state)); await (await import('./gates.mjs')).default({ out: o.walk, scenes, THREE, ups, far, places: Object.fromEntries(names.map(n => [n.replace('+', ''), JSON.parse(readFileSync(real(`parts/${n.replace('+', '')}/place.json`)))])), follow: async at => { eye.set(at[0], 0, -at[1]); await patience(); eye.y = (far.under(...at)?.z ?? 0) + 1.65; for (const [, up] of ups) for (let i = 0; up.update && i < 60; i++) { up.update(eye, .1); await new Promise(r => setTimeout(r, 1)); } await patience(); hidden(); } }); process.exit(0); }
for (const [n, { at, box: [X0, Y0, X1, Y1] }] of stations.entries()) {
eye.set(at[0], 0, -at[1]); await patience(); eye.y = (far.under(...at)?.z ?? 0) + 1.65;
for (const [name, up] of ups) try { for (let i = 0, still = 0; up.update && i < 1500 && still < 12; i++) { up.update(eye, .1); await new Promise(r => setTimeout(r, 2)); still = coming ? 0 : still + 1; } } catch (e) { state[name] = 'failed: ' + (e.stack ?? e).toString().slice(0, 400); }      // pieces that come by distance
await patience(); hidden();
const meshes = [], tris = [], own = [], count = {}, ball = new THREE.Sphere(), v = [0, 1, 2].map(() => new THREE.Vector3()), m = new THREE.Matrix4(), one = new THREE.Matrix4();
for (const [scene, place] of scenes) {
  scene.updateMatrixWorld(true);
  scene.traverseVisible(q => {
    if (!q.isMesh || !(q.layers.mask & 1)) return; const g = q.geometry, P = g.attributes.position, I = g.index; if (!P) return;
    const mats = [q.material].flat(), n = I ? I.count : P.count, end = Math.min(n, g.drawRange.start + g.drawRange.count), path = []; for (let r = q; r; r = r.parent) if (r.name && r !== scene) path.unshift(r.name);
    if (!q.isInstancedMesh) { if (!g.boundingSphere) g.computeBoundingSphere(); ball.copy(g.boundingSphere).applyMatrix4(q.matrixWorld); const [cx, cy, r] = [ball.center.x, -ball.center.z, ball.radius]; if (cx - r > X1 || cx + r < X0 || cy - r > Y1 || cy + r < Y0) return; }
    const first = meshes.length; mats.forEach((t, i) => meshes.push({ place, name: path.join(' / '), material: t.name || t.type, side: t.side, glass: !!(t.transparent || t.transmission > 0 || t.opacity < 1), cut: !!(t.alphaTest || t.alphaHash || t.alphaToCoverage), map: !!t.map, colour: t.color ? [t.color.r, t.color.g, t.color.b] : [.6, .6, .6], unseen: t.visible === false || t.colorWrite === false }));
    const part = mats.length > 1 ? g.groups : [{ start: 0, count: n, materialIndex: 0 }];
    for (let c = 0; c < (q.isInstancedMesh ? q.count : 1); c++) {
      m.copy(q.matrixWorld); if (q.isInstancedMesh) { q.getMatrixAt(c, one); m.multiply(one); } if (!m.elements.slice(0, 12).some(Boolean)) continue;
      const turned = m.determinant() < 0, had = own.length;
      for (const s of part) for (let i = Math.max(s.start, g.drawRange.start); i + 2 < Math.min(s.start + s.count, end); i += 3) {
        v.forEach((p, k) => p.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).applyMatrix4(m)); const [a, b, d] = turned ? [v[0], v[2], v[1]] : v;
        if (Math.min(a.x, b.x, d.x) > X1 || Math.max(a.x, b.x, d.x) < X0 || Math.min(-a.z, -b.z, -d.z) > Y1 || Math.max(-a.z, -b.z, -d.z) < Y0) continue;
        tris.push(a.x, -a.z, a.y, b.x, -b.z, b.y, d.x, -d.z, d.y); own.push(first + (s.materialIndex ?? 0));
      }
      count[place] = (count[place] ?? 0) + own.length - had;
    }
  });
}
// what should stand there: every house and all ground of the simple city, also what the places hide. <file>.want.bin: houses, 9 float32 per triangle, then one uint32 per triangle (index into `houses`), then the ground's triangles
const S = far.index.tile, houses = [], hTri = [], hOwn = [], gTri = [];
for (const t of far.loaded) {
  if (t.x - S > X1 || t.x + S < X0 || t.y - S > Y1 || t.y + S < Y0) continue;
  const put = (to, p, i, flat) => to.push(p[4 * i] * flat + t.x - S / 2, p[4 * i + 1] * flat + t.y - S / 2, p[4 * i + 2] * .004 - 20);
  if (t.house) for (const [id, mid, a, n] of t.house.runs) { for (let i = 3 * a; i < 3 * (a + n); i++) put(hTri, t.house.p, t.house.idx[i], .008); for (let i = 0; i < n; i++) hOwn.push(houses.length); houses.push([String(id), ...mid]); }
  const d = t.data ?? t.ground; if (d) for (const i of d.idx) put(gTri, d.p, i, .01);
}
writeFileSync(`${o.out}-${n}` + '.want.bin', Buffer.concat([Float32Array.from(hTri), Uint32Array.from(hOwn), Float32Array.from(gTri)].map(a => Buffer.from(a.buffer))));
writeFileSync(`${o.out}-${n}` + '.bin', Buffer.concat([Buffer.from(Float32Array.from(tris).buffer), Buffer.from(Uint32Array.from(own).buffer)]));
writeFileSync(`${o.out}-${n}` + '.json', JSON.stringify({ at, river: far.index.river, count, state, triangles: own.length, wanted: hOwn.length, ground: gTri.length / 9, houses, meshes, said: [...new Set(said)].slice(0, 30) }));
console.log(o.places || 'city', n, JSON.stringify(count), own.length, 'triangles', meshes.length, 'meshes', JSON.stringify(state));
}
process.exit(0);
