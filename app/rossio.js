// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rossio itself: loads the parts, gives them their light, shadows and shade, and says where you can walk. Used by main.js (the page /) and by walk.js (the street page /city/).
import { asphalt } from '../parts/ground/lay-next.js';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { MeshoptSimplifier } from 'three/addons/libs/meshopt_simplifier.module.js';
import { slimMap } from './shaders.js';
import { nameless } from './places.js';
import { shrink } from './shrink.js';
import { picture } from './files.js';

// Pictures painted in code (dirt on the walls, papers in windows) are painted by the processor. On the graphics card Chrome had the driver build a program for each new kind of stroke, in the middle of the walk: over a second on Windows
{ const make = OffscreenCanvas.prototype.getContext; OffscreenCanvas.prototype.getContext = function (kind, how) { return make.call(this, kind, kind === '2d' ? { willReadFrequently: true, ...how } : how); }; }
export const get = (url, as) => fetch(url, { cache: 'no-cache' }).then(r => { if (!r.ok) throw new Error(`${url}: ${r.status}`); return r[as](); });
export const B = (x, y, z) => new THREE.Vector3(x, z, -y);   // Blender (Z up) to three (Y up), same as Blender's glTF export
export const SUN = 4.2, SUN_COLOR = [1, .96, .90], SHADOW_M = 78, SHADOW_NEAR = 20, SHADOW_FAR = 180, R = .35;      // light: same numbers as tools/render.py. R: how close your middle comes to a wall
export const westWall = toSun => ({ x: '-46.8', h: '19.0', slope: (toSun.y / -toSun.x).toFixed(4), from: '-98.', to: '102.' });
const numbers = a => { const f = new Float32Array(a.count * a.itemSize); for (let i = 0, n = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) f[n++] = a.getComponent(i, c); return f; };      // as plain numbers: compressed files hold them as scaled integers

// sky: the page's sky mesh, or one that shares its material. around(add): puts up what stands round the parts. calm: load beside a running page, in short steps, so that it keeps its frame rate, and one part after the other as listed. step(share, next): how far it is, 0 to 1, and how far after what comes now. tidy(name, root): takes out of a part what something else replaces; what it returns, { key: group }, stays apart as others[key]. next: parts that more() will ask for, fetched meanwhile. menu: from then on all files come at once. A name is a folder in parts/, or folder/file. budget: bytes on the graphics card for the parts' pictures. They then arrive small and sharpen near the visitor, see stream(); 0: all in full size at once
export async function rossio({ renderer, camera, L, sky, names, around, fog, calm = false, step = () => {}, tidy = () => ({}), budget = 0, next = [], menu = Promise.resolve() }) {
let due = calm ? 0 : Infinity; const { port1, port2 } = new MessageChannel(), waiting = []; port1.onmessage = () => waiting.shift()();      // timers would wait 4 ms each time
const breathe = async () => { await new Promise(r => { waiting.push(r); port2.postMessage(0); }); due = performance.now() + (window.walk?.covered ? 30 : window.walk?.hurry ? 12 : 5); };      // behind the loading screen in longer bites, right after a jump without one in middling ones
const scene = new THREE.Scene(), sun = new THREE.DirectionalLight(new THREE.Color(...SUN_COLOR), SUN), toSun = B(...L.sun.to_sun_xyz).normalize(); scene.fog = fog;
{ // one square map over the corner, its facade and everything that throws a shadow into it
  const c = B(-8, -52, 0).addScaledVector(new THREE.Vector3(toSun.y, -toSun.x, 0).normalize(), 9.5);
  sun.target.position.copy(c); sun.position.copy(c).addScaledVector(toSun, 100); sun.castShadow = true;
  sun.shadow.mapSize.setScalar(Math.min(8192, renderer.capabilities.maxTextureSize)); sun.shadow.normalBias = .015;
  Object.assign(sun.shadow.camera, { left: -SHADOW_M / 2, right: SHADOW_M / 2, top: SHADOW_M / 2, bottom: -SHADOW_M / 2, near: SHADOW_NEAR, far: SHADOW_FAR });
  slimMap(sun); scene.add(sun, sun.target);
}
let wide = null; if (calm) {      // a second, coarse map of the whole square for what lies beyond the first. It hangs on a lamp without light, so that three draws it and hands it to every shader
  wide = new THREE.DirectionalLight(0, 0); const eye = wide.shadow.camera, all = new THREE.Box3(), dark = new THREE.Box3(), p = new THREE.Vector3(); wide.target.position.copy(B(0, 0, 0)); wide.position.copy(toSun).multiplyScalar(260); eye.position.copy(wide.position); eye.lookAt(wide.target.position); eye.updateMatrixWorld(); const seen = eye.matrixWorld.clone().invert();
  for (let i = 0; i < 8; i++) { all.expandByPoint(p.copy(B(i & 1 ? 76 : -72, i & 2 ? 132 : -126, i & 4 ? 24 : 0)).applyMatrix4(seen)); dark.expandByPoint(p.copy(B(i & 1 ? 76 : -175, i & 2 ? 132 : -126, i & 4 ? 60 : -4)).applyMatrix4(seen)); }      // what gets shadows, and what may throw them
  Object.assign(eye, { left: all.min.x, right: all.max.x, bottom: all.min.y, top: all.max.y, near: -dark.max.z, far: -dark.min.z }); const w = Math.max(all.max.x - all.min.x, all.max.y - all.min.y); Object.assign(eye, { left: (all.min.x + all.max.x - w) / 2, right: (all.min.x + all.max.x + w) / 2, bottom: (all.min.y + all.max.y - w) / 2, top: (all.min.y + all.max.y + w) / 2 });
  wide.castShadow = true; wide.shadow.mapSize.setScalar(4096); wide.shadow.normalBias = .06; wide.userData.size = w; slimMap(wide); scene.add(wide, wide.target);
}
const west = westWall(toSun), SHADOW = { ...wide && { WIDE_SIZE: wide.userData.size.toFixed(1), WIDE_RANGE: (wide.shadow.camera.far - wide.shadow.camera.near).toFixed(1) }, SHADOW_SIZE: SHADOW_M.toFixed(1), SHADOW_RANGE: (SHADOW_FAR - SHADOW_NEAR).toFixed(1), WEST_X: west.x, WEST_H: west.h, WEST_SLOPE: west.slope, WEST_FROM: west.from, WEST_TO: west.to };      // for shaders.js: on the street page the street has other numbers

// ---------- parts
const dir = async d => { const r = await fetch(d, { cache: 'no-cache' }); return r.ok ? [...(await r.text()).matchAll(/href="([^"]+)"/g)].map(m => m[1]) : null; };
const folders = calm ? null : await dir('/parts/');      // only the test page reads python's folder listings, to find out what is built; walk.json is exact and works on any host. shortcut: no baked light there yet, say so in walk.json once a part has it
let baked = false; const loaded = new Set(), loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), flowing = [], waterTime = { value: 0 }, ponds = [], pond = { mirror: { value: null }, mirrorLevel: { value: -99 }, mirrorProj: { value: camera.projectionMatrix } }; let water = false;
const CELL = .1, solid = new Set(), cell = (x, y) => Math.floor(x / CELL) + 5000 + 10000 * (Math.floor(y / CELL) + 5000);   // floor plan of what you bump into
const between = (v, [a, b]) => v >= a && v <= b;
const groundAt = (x, y) => between(x, L.west_pavement.x) || between(x, L.square_paving.x) && y >= L.square_paving.south_edge_y ? L.ground_z.pavement_and_square : L.ground_z.road;
async function dots(root, pick, step, mark, area = null) {      // calls mark with points spread over every triangle of the chosen meshes, at most step apart. area: a box, triangles outside it are passed over
  const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()], q = new THREE.Vector3(), about = new THREE.Box3();
  root.updateMatrixWorld(true); const all = []; root.traverse(o => { if (o.isMesh && !/leaf|leaves/i.test(o.material.name) && pick(o)) all.push(o); });
  for (const o of all) {
    if (area && !about.setFromObject(o).intersectsBox(area)) continue; const { position: P } = o.geometry.attributes, I = o.geometry.index, n = I ? I.count : P.count;
    for (let i = 0; i < n; i += 3) {
      if (!(i & 63)) { if (performance.now() > due) await breathe(); }
      v.forEach((p, k) => p.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).applyMatrix4(o.matrixWorld)); if (area && !about.setFromPoints(v).intersectsBox(area)) continue;
      const m = Math.ceil(Math.max(v[0].distanceTo(v[1]), v[1].distanceTo(v[2]), v[2].distanceTo(v[0])) / step);
      for (let a = 0; a <= m; a++) for (let b = 0; b <= m - a; b++) mark(q.set(0, 0, 0).addScaledVector(v[0], a / m).addScaledVector(v[1], b / m).addScaledVector(v[2], 1 - (a + b) / m));
    }
  }
}
// where one stands at the theatre: seven steps, the portico and its two ramps are floor, not walls (sizes: parts/north/sizes.py)
const portico = (x, y) => y > 92.3 && y < 99.6 ? .85 * (y < 95.35 ? +(x > -6.4 && x < 8.1) : 1 - THREE.MathUtils.clamp(Math.max(-8.04 - x, x - 9.56) / 6.9, 0, 1)) : 0;
const block = (root, only = /./, stand = () => 0) => {      // marks every 10 cm square with something 0.3 to 1.7 m above the pavement, or above what one stands on (stand: metres over the pavement), in it
  const low = L.ground_z.pavement_and_square + .3, high = low + 1.4;
  let last; return dots(root, o => only.test(o.name) || only.test(o.parent.name), CELL * .7, q => { const up = stand(q.x, -q.z); if (q.y >= low + up && q.y <= high + up) { const c = cell(q.x, -q.z); if (c !== last) solid.add(last = c); } }, new THREE.Box3(new THREE.Vector3(-1e4, low, -1e4), new THREE.Vector3(1e4, high + 1, 1e4)));
}
// Contact shade: the sky that chair legs, benches, stands and posts hide from the ground beside them. Too fine for the baked light and hidden from the
// screen-space shade, so it is worked out once from above: per 5 cm square the underside and top of what stands there, then how much sky each square sees.
const SH = .05, shade = { x0: L.corner.x[0] - 2, y0: L.corner.y[0] - 2, w: Math.ceil((L.corner.x[1] - L.corner.x[0] + 4) / SH), h: Math.ceil((L.corner.y[1] - L.corner.y[0] + 4) / SH) };
shade.low = new Uint8Array(shade.w * shade.h).fill(255); shade.top = new Uint8Array(shade.w * shade.h);      // centimetres above the ground, 255: nothing there
async function footprint(root) {      // things up to 6 m across: furniture, shelters, posts, door frames. Walls, trees and the ground itself are in the baked light or too big to matter here
  const box = new THREE.Box3(), size = new THREE.Vector3(), { x0, y0, w, h, low, top } = shade;
  await dots(root, o => !o.material.transparent && !(o.material.transmission > 0) && Math.max(box.setFromObject(o).getSize(size).x, size.z) <= 6 && size.y > .1, SH * .7, q => {
    const x = Math.floor((q.x - x0) / SH), y = Math.floor((-q.z - y0) / SH), z = q.y - groundAt(q.x, -q.z); if (x < 0 || y < 0 || x >= w || y >= h || z < .02 || z > 2.3) return;
    const i = x + w * y, cm = Math.round(z * 100); if (cm < low[i]) low[i] = cm; if (cm > top[i]) top[i] = cm;
  }, new THREE.Box3(new THREE.Vector3(x0, -9, -y0 - h * SH), new THREE.Vector3(x0 + w * SH, 9, -y0)));
}
// Sky hidden by parasols and awnings from things without baked light (tables, chairs, stands: copies that share one mesh). Where the cloth hangs is noted
// per 25 cm square while loading; coverAt then looks out in 60 directions, spread as the light falls on a level surface.
const RS = .25, cloth = new Map(), clothKey = (x, y) => Math.floor(x / RS) + 1e4 * Math.floor(y / RS), covered = new Map();
const hangCloth = root => dots(root, o => o.material.name === 'canvas', RS * .7, q => { const k = clothKey(q.x, -q.z), c = cloth.get(k); if (!c) cloth.set(k, [q.y, q.y]); else { c[0] = Math.min(c[0], q.y); c[1] = Math.max(c[1], q.y); } });
let table = null; function tableOfCloth() {      // the same as a flat list of numbers, lowest and highest cloth of each square: a map is ten times slower
  if (table?.size === cloth.size) return table; const xs = [...cloth.keys()].map(k => [k - 1e4 * Math.round(k / 1e4), Math.round(k / 1e4)]), lo = i => xs.reduce((m, p) => Math.min(m, p[i]), Infinity), hi = i => xs.reduce((m, p) => Math.max(m, p[i]), -Infinity), x = lo(0), y = lo(1), w = hi(0) - x + 1, h = hi(1) - y + 1, at = new Float64Array(2 * w * h).fill(NaN);
  let i = 0; for (const c of cloth.values()) { const [a, b] = xs[i++]; at.set(c, 2 * (a - x + w * (b - y))); } return table = { size: cloth.size, x, y, w, h, at }; }
function coverAt(x, y, z) {      // 0: open sky, 1: all hidden
  if (z >= cloth.get(clothKey(x, y))?.[0]) return 0;      // the cloth itself and what sticks out above it
  const k = [x, y, z].map(v => Math.round(v / RS)).join(); if (covered.has(k)) return covered.get(k); let hid = 0; const near = tableOfCloth(), X = x / RS - near.x, Y = y / RS - near.y, FAR = 7 / RS + 1; if (X < -FAR || Y < -FAR || X > near.w + FAR || Y > near.h + FAR) { covered.set(k, 0); return 0; }
  for (let e = 0; e < 5; e++) for (let a = 0; a < 12; a++) {
    const flat = Math.sqrt((e + .5) / 5), rise = Math.sqrt(1 - flat * flat), dx = Math.cos(a * .5236 + e) * flat, dy = Math.sin(a * .5236 + e) * flat;
    for (let r = .1; r < 7; r += .1) { const a = Math.floor((x + dx * r) / RS) - near.x, b = Math.floor((y + dy * r) / RS) - near.y; if (a < 0 || b < 0 || a >= near.w || b >= near.h) continue; const i = 2 * (a + near.w * b), h = z + rise * r; if (h >= near.at[i] && h <= near.at[i + 1] + .1) { hid++; break; } }
  }
  covered.set(k, hid / 60); return hid / 60;
}
async function coverUnlit() {
  const m = new THREE.Matrix4(), p = new THREE.Vector3(), c = new THREE.Vector3();
  const all = []; scene.traverse(o => all.push(o));
  for (const o of all) {
    if (!o.isMesh || o === sky || o.material.lightMap || o.material.transparent || o.material.name === 'canvas' || 'LEAF' in (o.material.defines ?? {})) continue;
    const { position: P } = o.geometry.attributes, n = o.isInstancedMesh ? o.count : P.count; let any = false; o.geometry.computeBoundingBox(); o.geometry.boundingBox.getCenter(c);      // copies are judged by the top of their box: a parasol by its cloth, a table by its plate
    const v = new Float32Array(n); for (let i = 0; i < n; i++) { if (performance.now() > due) await breathe(); if (o.isInstancedMesh) { o.getMatrixAt(i, m); p.copy(c).setY(o.geometry.boundingBox.max.y).applyMatrix4(m); } else p.fromBufferAttribute(P, i); p.applyMatrix4(o.matrixWorld); const h = cloth.size && p.y < 3 ? coverAt(p.x, -p.z, p.y) : 0; any ||= h > 0; v[i] = h; }
    if (!any) continue;
    const g = new THREE.BufferGeometry(); g.index = o.geometry.index; Object.assign(g.attributes, o.geometry.attributes); g.boundingBox = o.geometry.boundingBox; g.boundingSphere = o.geometry.boundingSphere;      // shares the numbers, adds one
    g.setAttribute('cover', new (o.isInstancedMesh ? THREE.InstancedBufferAttribute : THREE.BufferAttribute)(v, 1)); o.geometry = g;
  }
}
async function contactShade() {      // red: share of the sky a square sees (cosine weighted, 8 ways round, 1.2 m out); green: the same blurred to about what a baked lightmap holds
  const { w, h, low, top } = shade, REACH = 24, BINS = 30, n = w * h, out = new Uint8Array(2 * n).fill(255), gw = Math.ceil(w / REACH), busy = new Uint8Array(gw * (Math.ceil(h / REACH) + 2)), ways = [], bits = b => { let c = 0; while (b) { b &= b - 1; c++; } return c; };
  for (let a = 0; a < 8; a++) for (let r = 0; r < REACH; r++) { const dx = Math.round(Math.cos(a * .7854 + .3) * r), dy = Math.round(Math.sin(a * .7854 + .3) * r); ways.push(dx + w * dy, Math.max(Math.hypot(dx, dy), .5) * SH); }
  for (let i = 0; i < n; i++) if (low[i] < 255) busy[Math.floor(i % w / REACH) + gw * Math.floor(i / w / REACH)] = 1;      // only squares within reach of something are worked out
  for (let y = REACH; y < h - REACH; y++) { if (performance.now() > due) await breathe(); for (let x = REACH; x < w - REACH; x++) {
    const i = x + w * y, g = Math.floor(x / REACH) + gw * Math.floor(y / REACH); let open = 0;
    if (!(busy[g - gw - 1] | busy[g - gw] | busy[g - gw + 1] | busy[g - 1] | busy[g] | busy[g + 1] | busy[g + gw - 1] | busy[g + gw] | busy[g + gw + 1])) continue;
    for (let a = 0; a < 8; a++) {
      let hid = 0;      // one bit per equal share of light, from the horizon up
      for (let r = 0; r < REACH; r++) {
        const k = i + ways[2 * (a * REACH + r)], l = low[k]; if (l === 255) continue;
        const d = ways[2 * (a * REACH + r) + 1], t0 = l * .01 / d, t1 = (top[k] * .01 + .02) / d; hid |= (2 << Math.min(BINS - 1, Math.floor(BINS * t1 * t1 / (1 + t1 * t1)))) - (1 << Math.floor(BINS * t0 * t0 / (1 + t0 * t0)));
      }
      open += BINS - bits(hid);
    }
    out[2 * i] = Math.round(255 * open / (8 * BINS));
  } }
  const line = new Float32Array(Math.max(w, h));      // green: red blurred 11 squares wide, across then down, twice (about 20 cm: what is left of a contact shadow in a denoised bake)
  for (let pass = 0; pass < 4; pass++) { const down = pass & 1, len = down ? h : w;
    for (let r = 0; r < (down ? w : h); r++) { if (performance.now() > due) await breathe(); const at = j => 2 * (down ? r + w * j : j + w * r);
      for (let j = 0; j < len; j++) line[j] = out[at(j) + (pass ? 1 : 0)];
      for (let j = 0; j < len; j++) { let sum = 0; for (let k = -5; k <= 5; k++) sum += line[Math.min(len - 1, Math.max(0, j + k))]; out[at(j) + 1] = sum / 11; } } }
  const t = new THREE.DataTexture(out, w, h, THREE.RGFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
const former = new WeakMap(), blobs = new Map();      // former: a source that resize() has replaced -> its picture. blobs: source of a picture -> the packed file it came from, to unpack it again in another size
async function keep({ parser, scene: root }) { const { textures = [], images = [] } = parser.json; for (const [t, { textures: i } = {}] of parser.associations) { if (!t.isTexture || i === undefined) continue; const im = images[textures[i].extensions?.EXT_texture_webp?.source ?? textures[i].source]; if (im?.bufferView === undefined || blobs.has(t.source)) continue; blobs.set(t.source, { blob: new Blob([await parser.getDependency('bufferView', im.bufferView)], { type: im.mimeType }), w: t.image.width, h: t.image.height, root }); } }
const others = {}, roots = {}, paving = new Map(), packed = (name, priority) => { const [folder, file = 'part'] = name.split('/'); return fetch(`/parts/${folder}/${file}.glb?v=${Date.now()}`, { priority }).then(r => { if (!r.ok) throw new Error(`${name}: ${r.status}`); return r.arrayBuffer(); }); };      // ?v: python's server lets the browser keep old files
const early = new Map(), asked = new Set(); menu.then(() => { for (const n of [...calm ? names : [], ...next]) if (!asked.has(n)) early.set(n, packed(n, next.includes(n) ? 'low' : 'auto').catch(() => null)); });      // all on their way at once, while the first are unpacked, but not before the menu can be used: they would take the line from the city. null: asked for once more when its turn comes.
async function loadPart(name, into = scene) {
  const [folder] = name.split('/'); asked.add(name);
  const files = folders && (folders.includes(name + '/') ? await dir(`/parts/${name}/`) : []);
  if (files && !files.includes('part.glb')) return console.info(`part "${name}" is not built yet, skipped`);
  const stamp = '?v=' + Date.now();        // python's server lets the browser keep old files
  const [gltf, tiles, light] = await Promise.all([(early.get(name) ?? Promise.resolve(null)).then(async b => { early.delete(name); return loader.parseAsync(b ?? await packed(name), `/parts/${folder}/`); }),
    ...(files?.includes('lightmap.json') ? [get(`/parts/${name}/lightmap.json`, 'json'), picture(`/parts/${name}/lightmap.webp${stamp}`)] : [])]);
  if (light) { baked = true; light.colorSpace = THREE.SRGBColorSpace; light.flipY = false; light.channel = 1; light.generateMipmaps = false; light.minFilter = THREE.LinearFilter; }
  if (budget) await keep(gltf); const apart = tidy(name, gltf.scene);
  if (folder.startsWith('calcada')) for (const g of [gltf.scene, ...Object.values(apart)]) g.traverse(o => { if (!o.isMesh) return; const k = o.material.name; if (paving.has(k)) o.material = paving.get(k); else paving.set(k, o.material); });      // the pieces of the paving share the pictures of the first
  if (['signs', 'trees_lamps', 'street', 'monument', 'north', 'props'].includes(name)) await block(gltf.scene, /./, name === 'north' ? portico : undefined); else if (/^(buildings|east)$/.test(name)) await block(gltf.scene, /table|chair|parasol/); else if (folder.startsWith('calcada')) await block(gltf.scene, /ball/);      // walls and the basin come from layout.json
  if (!shade.done && name !== 'road' && name !== 'fountain') await footprint(gltf.scene);
  await hangCloth(gltf.scene);
  const root = await prepare(gltf.scene, tiles, light, /^(fountain|trees_lamps)$/.test(name)); into.add(root); for (const [k, g] of Object.entries(apart)) into.add(others[k] = await prepare(g, tiles, light)); roots[name] = root; loaded.add(name); if (folder.startsWith('calcada')) loaded.add('calcada');
}
const MAIN = 1, MIRROR = 2;      // layers: 0 is drawn everywhere, MAIN not in the basin's mirror picture, MIRROR only there
const PROBE_AT = { square: [-14, -52, 3], street: [-31, -52, 3], east: [45, 20, 4] }, PROBES = Object.fromEntries(Object.entries(PROBE_AT).map(([k, [x, y, z]]) => [k, `vec3(${x}., ${z}., ${-y}.)`]));      // where the two pictures of the surroundings are taken; glass needs the place in its shader
const thinned = [];      // trees, jets and bronze: heavy things and their light copies, which also stand in for them from afar: { fine, rough, box }. On walls and roofs a light copy shows: dark streaks and holes
const reflecting = [];      // what the basin's mirror picture may show, with the box each thing fills
const STREET = -27, EAST = 40, westLooks = [], eastLooks = [], middle = new THREE.Box3(), centre = new THREE.Vector3();   // things west of here reflect the shaded street, the rest the sunny square
async function crownShade(geometry, scale) {      // scale: metres per unit, compressed files have their own units; leaves deep in a crown see less sky: counts the leaf area in 0.4 m boxes, then looks out from each box in ten directions
  if (geometry.attributes.leafSky) return;
  const P = geometry.attributes.position, I = geometry.index, S = .4, STEP = .5; geometry.computeBoundingBox();
  const lo = geometry.boundingBox.min.clone().multiplyScalar(scale), n = geometry.boundingBox.max.clone().multiplyScalar(scale).sub(lo).divideScalar(S).ceil().addScalar(1), at = (x, y, z) => x < 0 || y < 0 || z < 0 || x >= n.x || y >= n.y || z >= n.z ? -1 : x + n.x * (y + n.y * z);
  const area = new Float32Array(n.x * n.y * n.z), [a, b, c] = [0, 0, 0].map(() => new THREE.Vector3()), box = p => at(Math.floor((p.x - lo.x) / S), Math.floor((p.y - lo.y) / S), Math.floor((p.z - lo.z) / S));
  for (let i = 0; i < I.count; i += 3) { if (performance.now() > due) await breathe();
    [a, b, c].forEach((v, k) => v.fromBufferAttribute(P, I.getX(i + k)).multiplyScalar(scale)); const mid = a.clone().add(b).add(c).divideScalar(3), size = b.sub(a).cross(c.sub(a)).length() / 2; area[box(mid)] += size;
  }
  const ways = [[0, 1, 0, 1.6], [0, -1, 0, .3], ...[0, 1, 2, 3].flatMap(k => [[Math.cos(k * 1.571), 1, Math.sin(k * 1.571), 1], [Math.cos(k * 1.571 + .785), .15, Math.sin(k * 1.571 + .785), .7]])].map(([x, y, z, w]) => [new THREE.Vector3(x, y, z).normalize(), w]);
  const seen = new Float32Array(area.length).fill(-1), total = ways.reduce((s, w) => s + w[1], 0), look = (x, y, z, i) => { if (seen[i] >= 0) return seen[i]; let sum = 0;      // only boxes beside a leaf are asked for: a mesh of many trees is mostly air
    for (const [d, w] of ways) { let leaf = 0; for (let r = 1; r < 16; r++) { const k = at(Math.round(x + d.x * r * STEP / S), Math.round(y + d.y * r * STEP / S), Math.round(z + d.z * r * STEP / S)); if (k < 0) break; leaf += area[k]; } sum += w * Math.exp(-.3 * leaf / S ** 3 * STEP); }   // .3: half of each card is empty, leaves face every way
    return seen[i] = sum / total; };
  const sees = new Float32Array(P.count); for (let i = 0; i < P.count; i++) { if (performance.now() > due) await breathe();
    a.fromBufferAttribute(P, i).multiplyScalar(scale).sub(lo).divideScalar(S).subScalar(.5); let s = 0, w = 0; const f = a.clone().floor();
    for (let k = 0; k < 8; k++) { const [X, Y, Z] = [f.x + (k & 1), f.y + (k >> 1 & 1), f.z + (k >> 2)], j = at(X, Y, Z), q = (1 - Math.abs(a.x - X)) * (1 - Math.abs(a.y - Y)) * (1 - Math.abs(a.z - Z)); if (j >= 0) { s += q * look(X, Y, Z, j); w += q; } }
    sees[i] = w ? s / w : 1;
  }
  geometry.setAttribute('leafSky', new THREE.BufferAttribute(sees, 1));
}
async function prepare(root, tiles, light, soft, guest, join = true) {      // guest: defines of another scene's sun maps, for a place of its own (app/places.js): no basin mirrors it, nothing in it lies in Rossio's west row
  root.updateMatrixWorld(true); const shared = new Map(), seen = new Set(), meshes = []; root.traverse(o => { if (o.isMesh) meshes.push(o); });
  for (const o of meshes) {
    o.receiveShadow = true;
    if (!seen.has(o.material)) {
      const m = o.material; seen.add(m); m.defines ??= {}; Object.assign(m.defines, guest ?? SHADOW); m.shadowSide = THREE.DoubleSide;
      for (const k in m) if (m[k]?.isTexture) m[k].anisotropy = renderer.capabilities.getMaxAnisotropy();
      if (m.alphaTest > 0) m.alphaToCoverage = true;
      m.forceSinglePass = true;      // three draws a see-through two-sided thing twice and looks its program up again each time: about 1 ms for 15 panes, measured
      if (/leaf|leaves/i.test(m.name)) { m.defines.LEAF = ''; m.defines.LEAF_LIGHT = `vec4(${(m.userData.leaf_light ?? [.6, .66, .6, .45]).map(v => (+v).toFixed(4))})`; }      // sun shines through: custom property leaf_light = [share reflected, through red, green, blue]
      if (o.geometry.attributes._rough) m.defines.ROUGH_WEAR = '';          // the road's tyre tracks and dusty gutters
      if (m.transmission > 0) { Object.assign(m, { transparent: true, depthWrite: false, opacity: 1 - .85 * m.transmission, transmission: 0 }); }      // real transmission would draw the whole street once more
      if (m.transparent && /glass/i.test(m.name)) { m.defines.GLASS = ''; m.defines.PROBE = PROBES.square; m.metalness = 0; if (!guest && middle.setFromObject(o).getCenter(centre).x > EAST) { m.defines.PROBE = PROBES.east; eastLooks.push(m); } if (!m.map) m.color.setScalar(0); m.normalMap = null; }      // 4 % mirror face on, full at a flat angle, however clear the pane (shopglass is exported as metal). A pane with a picture (dirt, dots, print) keeps it in full; a plain one gets no colour of its own, or a matte film lies over the room behind. Its waviness comes from shaders.js: an 8 bit normal map of so faint a slope arrives in steps, and the mirrored skyline breaks into squares
      const { flow, ripple } = m.userData;                                   // custom properties of the Blender material
      if (flow || ripple) { water = true; Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ConstantAlphaFactor, blendDstAlpha: THREE.ConstantAlphaFactor, blendAlpha: 8 }); }   // lifts the picture's alpha above 1: TAA_FS knows this pixel moves
      if (flow) { for (const k in m) if (m[k]?.isTexture) { m[k] = m[k].clone(); m[k].wrapS = m[k].wrapT = THREE.RepeatWrapping; flowing.push([m[k].offset, flow]); } }
      if (ripple) { m.defines.RIPPLE = (1.7 * ripple).toFixed(4); m.defines.POOL = `vec2(${L.fountain_south.centre[0].toFixed(2)}, ${(-L.fountain_south.centre[1]).toFixed(2)})`; m.defines.RING = '2.3';      // where the curtain meets the water, metres from the middle (fountain's water_curtain)
        m.onBeforeCompile = s => { Object.assign(s.uniforms, pond, { waterTime }); }; }
      if (/blots|decal/i.test(m.name)) Object.assign(m, { depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });   // stains lying on the ground
    }
    if ('LEAF' in (o.material.defines ?? {})) await crownShade(o.geometry, o.matrixWorld.getMaxScaleOnAxis());
    if ('RIPPLE' in (o.material.defines ?? {})) { ponds.push(o); o.renderOrder = -1; pond.mirrorLevel.value = middle.setFromObject(o).min.y; }   // shortcut: one mirror, at the lowest level water; a second basin needs its own. Drawn before the other water: sorted by its centre it painted over the falling drops
    o.castShadow = !(o.material.transparent || o.material.transmission > 0 || !guest && /^N\w*_(lantern|aircon\w*)_/.test(o.userData.name ?? o.name));   // glass and water let the sun through; the small things on the east row's north block lie in the coarse sun map, which made ink blots of their shadows
    if (o.isInstancedMesh || o.children.length) continue;
    const tile = o.geometry.attributes.uv1 && tiles && (tiles.tiles[o.userData.name] ?? tiles.tiles[o.parent.userData.name]);
    const mirrored = o.matrixWorld.determinant() < 0, west = !guest && middle.setFromObject(o).getCenter(centre).x < STREET, k = [o.geometry.uuid, o.material.uuid, !!tile, mirrored, west].join();
    if (!shared.has(k)) shared.set(k, { list: [], places: [], mirrored, west }); const g = shared.get(k); g.list.push(o); if (tile) g.places.push(tile);
  }
  if (!join) return root;      // a place picks its things by name
  // copies become one draw call; with a lightmap each copy carries the place of its own tile
  const looks = new Map(), flip = new THREE.Matrix4().makeScale(-1, 1, 1);
  const look = (material, lit, west, placed = true) => {      // placed: each copy brings the place of its tile; otherwise it is already in the mesh's lightmap UV
    if (!lit && !west) return material; const k = [material.uuid, lit, west, placed].join(); if (looks.has(k)) return looks.get(k);
    const m = material.clone(); m.defines = { ...material.defines }; m.onBeforeCompile = material.onBeforeCompile; looks.set(k, m); if (west) { westLooks.push(m); if ('GLASS' in m.defines) m.defines.PROBE = PROBES.street; }
    if (eastLooks.includes(material)) eastLooks.push(m); if (lit) { Object.assign(m, { lightMap: light, lightMapIntensity: Math.PI * tiles.max }); if (placed) m.defines.LM_TILES = ''; } return m;
  };
  const tiny = x => { x.geometry.boundingSphere ?? x.geometry.computeBoundingSphere(); return x.geometry.boundingSphere.radius * x.matrixWorld.getMaxScaleOnAxis() < .9; };      // too small to matter in the rippled mirror picture
  const instance = ({ list, places, mirrored, west }) => {
    const o = list[0], lit = places.length > 0; let { geometry } = o; const material = look(o.material, lit, west);
    if (!lit && list.length < 4) { for (const x of list) { x.material = material; if (tiny(x)) x.layers.set(MAIN); } return; }
    if (lit) { geometry = new THREE.BufferGeometry().copy(geometry); geometry.setAttribute('lmTile', new THREE.InstancedBufferAttribute(new Float32Array(places.flat()), 4)); }
    const many = new THREE.InstancedMesh(geometry, material, list.length); many.castShadow = o.castShadow; many.receiveShadow = true; many.name = o.userData.name ?? o.name;
    if (mirrored) many.scale.x = -1; if (tiny(o)) many.layers.set(MAIN);
    list.forEach((x, i) => { many.setMatrixAt(i, mirrored ? flip.clone().multiply(x.matrixWorld) : x.matrixWorld); x.removeFromParent(); }); root.add(many);
  };
  // A draw call costs far more here than its triangles (about 16 microseconds each, measured), so everything that is not a set of 4 or more copies
  // is joined into one mesh per material, in world units, with its lightmap place written into the UV.
  const joined = new Map();
  for (const group of shared.values()) {
    const { list, places, west } = group, o = list[0], m = o.material;
    const many = calm && !places.length ? list.length * (o.geometry.index?.count ?? 0) > 60000 : list.length >= 4;      // on the street page few draw calls matter more than memory: copies of something small are joined too
    if (many || m.transparent || 'RIPPLE' in (m.defines ?? {}) || !o.geometry.index) { instance(group); continue; }      // see-through things must stay apart to be drawn back to front
    const k = [m.uuid, places.length > 0, west, o.castShadow, tiny(o), Object.keys(o.geometry.attributes).sort()].join(); if (!joined.has(k)) joined.set(k, []);
    list.forEach((x, i) => joined.get(k).push({ list: [x], places: places[i] ? [places[i]] : [], mirrored: group.mirrored, west }));
  }
  for (const members of joined.values()) {
    if (members.length < 2) { instance(members[0]); continue; }
    const pieces = []; for (const { list: [x], places: [tile] } of members) { if (performance.now() > due) await breathe();
      const g = new THREE.BufferGeometry(), index = Uint32Array.from(x.geometry.index.array);
      for (const [name, a] of Object.entries(x.geometry.attributes)) g.setAttribute(name, new THREE.BufferAttribute(numbers(a), a.itemSize));
      if (x.matrixWorld.determinant() < 0) for (let i = 0; i < index.length; i += 3) [index[i + 1], index[i + 2]] = [index[i + 2], index[i + 1]];      // a mirrored copy keeps its front in front
      g.setIndex(new THREE.BufferAttribute(index, 1)); g.applyMatrix4(x.matrixWorld);
      if (tile) { const u = g.attributes.uv1.array; for (let i = 0; i < u.length; i += 2) { u[i] = u[i] * tile[2] + tile[0]; u[i + 1] = u[i + 1] * tile[3] + tile[1]; } }
      pieces.push(g);
    }
    const { list: [o], places, west } = members[0], one = new THREE.Mesh(mergeGeometries(pieces), look(o.material, places.length > 0, west, false));
    one.castShadow = o.castShadow; one.receiveShadow = true; one.name = (o.userData.name ?? o.name) + ' and others'; root.add(one); if (tiny(o)) one.layers.set(MAIN);
    for (const { list: [x] } of members) x.removeFromParent(); for (const g of pieces) g.dispose();
  }
  // The mirror picture is half size and bent by ripples, and its cost is its triangles (about 4.5 ms per million, measured): heavy meshes go into it at a tenth of theirs.
  if (guest) { root.updateMatrixWorld(true); return root; }
  const heavy = []; root.traverse(o => { if (o.isMesh && o.layers.mask === 1 && o.geometry.index?.count > 12000 && !o.material.transparent && !(o.material.alphaTest > 0)) heavy.push(o); });
  for (const o of heavy) { if (performance.now() > due) await breathe();
    const P = o.geometry.attributes.position, flat = numbers(P), all = Uint32Array.from(o.geometry.index.array), want = Math.floor(all.length / 30) * 3;
    let [index] = MeshoptSimplifier.simplify(all, flat, 3, want, .03 / o.matrixWorld.getMaxScaleOnAxis(), ['ErrorAbsolute']);
    if (index.length > all.length / 4) [index] = MeshoptSimplifier.simplifySloppy(all, flat, 3, null, want, 1);      // meshes cut into many UV islands hardly shrink the careful way
    if (index.length > all.length / 2) continue;
    const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(o.geometry.attributes)) g.setAttribute(k, a); g.setIndex(new THREE.BufferAttribute(index, 1)); g.boundingSphere = o.geometry.boundingSphere; g.boundingBox = o.geometry.boundingBox;
    const rough = o.clone(); rough.geometry = g; rough.layers.set(MIRROR); o.layers.set(MAIN); o.parent.add(rough); if (soft) thinned.push({ fine: o, rough, box: new THREE.Box3().setFromObject(o) });
  }
  root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh && o.layers.mask & (1 | 1 << MIRROR)) reflecting.push({ o, box: new THREE.Box3().setFromObject(o) }); });
  return root;
}
await MeshoptSimplifier.ready;
const get1 = n => loadPart(n).catch(e => console.error(`part "${n}" failed`, e)); if (calm) for (const [i, n] of names.entries()) { step(.6 * i / names.length, .6 * (i + 1) / names.length); await get1(n); } else await Promise.all(names.map(get1)); step(.6, .7); await coverUnlit(); step(.7, .75);
await around({ scene, loaded, SHADOW, dots, twin });
const mirror = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); pond.mirror.value = mirror.texture;
step(.75, .8); const contact = await contactShade(); shade.done = true; step(.8, .95);

async function send(t, most) {      // a big picture in strips: the browser turns colours into linear ones on the main thread, 140 ms for 4096 x 4096 at once
  const gl = renderer.getContext(), ROWS = 256, k = most / Math.max(t.image.width, t.image.height); if (k < 1 && t.image instanceof ImageBitmap) t.source.data = await shrink(t.image, t.image.width * k, t.image.height * k);
  const im = t.image; if (!(im instanceof ImageBitmap) || im.width * im.height <= 2 ** 20) return renderer.initTexture(t);
  if (window.walk?.covered) return renderer.initTexture(t);      // nobody sees the picture stand still: cutting the strips costs more than all the rest
  t.source.dataReady = false; renderer.initTexture(t);      // only takes the room
  for (let y = 0; y < im.height; y += ROWS) { const h = Math.min(ROWS, im.height - y), strip = await createImageBitmap(im, 0, y, im.width, h, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); await breathe(); at(() => gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, y, im.width, h, gl.RGBA, gl.UNSIGNED_BYTE, strip)); strip.close(); }
  if (t.generateMipmaps) at(() => gl.generateMipmap(gl.TEXTURE_2D)); t.source.dataReady = true;
  function at(f) { renderer.state.bindTexture(gl.TEXTURE_2D, renderer.properties.get(t).__webglTexture); renderer.state.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); renderer.state.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); renderer.state.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); renderer.state.pixelStorei(gl.UNPACK_ALIGNMENT, 4); f(); renderer.state.unbindTexture(); }      // through three, which remembers these switches: set behind its back, the next drawn picture arrives upside down
}
// The graphics card's side of the browser does its work in a line of its own: a surface drawn for the first time takes it 20 to 60 ms, and our 5 ms bites put twenty of them there at once, so the next picture waited 0.6 to 1.3 s (walk past the Comércio, 24 December). So: one at a time, the next when the card is through, but only while the card is quick (slow: how long that took lately, ms; 13 on a calm Mac mini, 184 on a busy MacBook): there all that waiting left Rua Garrett plain for 46 s.
// empty: the first use of a shader asks the card's side for its log, and the page stands until everything before it in that line is done: 10 times 150 ms in a row on Rua Augusta, 2 s in all on the way to Camões. Waiting for the line first takes as long, but the walk goes on.
let slow = 0; async function through() { if (window.walk?.covered || slow > 60) { slow *= .97; return breathe(); } return empty(); }
async function empty() { const gl = renderer.getContext(), f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0), from = performance.now(); gl.flush(); do await new Promise(r => setTimeout(r, 4)); while (gl.getSyncParameter(f, gl.SYNC_STATUS) !== gl.SIGNALED && performance.now() - from < 2000); gl.deleteSync(f); slow += (Math.min(300, performance.now() - from) - slow) / 10; due = performance.now() + 5; }
const APART = 5, sent = new Set();      // a layer of their own for things on their way in
const SMALL = 512;
let asks = true; const within = async (seconds, jobs) => { let t, since = performance.now(); const all = Promise.all(jobs.map(j => j.then(() => { since = performance.now(); }))); if (asks) await Promise.race([all, new Promise(f => { t = setInterval(() => { if (performance.now() - since > seconds * 1000) { asks = false; f(); } }, 500); })]); else all.catch(() => {}); clearInterval(t); };      // seconds: how long nothing at all may get ready. It was the time for all together, and one slow start on Windows, where a shader takes many times longer, switched the waiting off for the whole visit: every later place then stopped the picture (24 December). asks: false once a card never says that its shaders are ready; then nobody waits for that any more
const kept = new WeakSet();      // shaders already made stay when their place goes: the next one that needs the same finds it ready
const tried = new WeakMap(), untried = o => { const form = `${!!o.isInstancedMesh}${!!o.instanceColor}`; let any = false; for (const p of renderer.properties.get(o.material)?.programs?.values() ?? []) { const s = tried.get(p) ?? new Set(); if (!s.has(form)) { any = true; tried.set(p, s.add(form)); } } return any; };      // a shader this kind of mesh has not been drawn with yet
async function warm(root = scene, most = budget ? SMALL : Infinity, home = scene, lamps = [sun, wide]) {      // pictures, shapes and shaders go to the graphics card one by one, not all in the first frame that shows the square
  let heap = 0; const all = [], eye = new THREE.PerspectiveCamera(), like = { type: THREE.HalfFloatType }; eye.layers.set(APART); for (const l of lamps) l?.layers.enable(APART); root.traverse(o => { if (o.isMesh) all.push(o); });
  const tests = [new THREE.WebGLRenderTarget(4, 4, { ...like, samples: 4, depthTexture: new THREE.DepthTexture(4, 4, THREE.FloatType) }), new THREE.WebGLRenderTarget(4, 4, home === scene ? like : { ...like, depthTexture: new THREE.DepthTexture(4, 4, THREE.FloatType) })], uploaded = [], was = all.map(o => [o, o.visible, o.frustumCulled, o.layers.mask]); for (const o of all) { o.layers.set(APART); o.visible = false; o.frustumCulled = false; }
  for (const o of all) { for (const k in o.material) { const t = o.material[k]; if (t?.isTexture && t.image && !t.isRenderTargetTexture && !sent.has(t)) { sent.add(t); await send(t, most); uploaded.push(t); if ((heap += t.image.width * t.image.height) > 2e6) { heap = 0; await through(); } else await breathe(); } } }      // no image yet: still on its way, three.js sends it when it is there (Duque and Mouraria did not open, 23 December)
  home.updateMatrixWorld(true); const still = f => mine(() => { home.matrixWorldAutoUpdate = false; try { return f(); } finally { home.matrixWorldAutoUpdate = true; } });      // nothing has moved, and working out all places again for each small draw is slow. Only for that moment: in the shared scene tiles come and the lamps move meanwhile
  const ready = async list => { const made = []; for (const o of list) { made.push(still(() => { renderer.setRenderTarget(tests[0]); return renderer.compileAsync(o, eye, home); })); if (performance.now() > due) await breathe(); } await within(30, made); let end = performance.now() + 30000; for (const m of new Set(list.map(o => o.material))) for (const p of renderer.properties.get(m).programs?.values() ?? []) { if (!kept.has(p)) { kept.add(p); p.usedTimes++; } while (asks && !p.isReady() && performance.now() < end) await new Promise(f => setTimeout(f, 10)); end = Math.max(end, performance.now() + 30000); } }; await ready(all);      // three waits for one shader of a surface only; a surface on two kinds of mesh has two
      // the browser makes several at once
  const drawn = new Set(); for (const o of all) { const k = o.material.uuid + !!o.isInstancedMesh + !!o.instanceColor, first = !drawn.has(k); drawn.add(k); const fresh = first && untried(o) && !window.walk?.covered; if (fresh) await empty(); for (const t of tests) { o.visible = true; still(() => { renderer.setRenderTarget(t); renderer.render(home, eye); }); o.visible = false; if (fresh && t === tests[0]) await empty(); } /* the card sets a new surface up for each of the two targets, on the Mac mini 75 ms each: not both in one picture */ if (first) await through(); else if (performance.now() > due) await breathe(); }
  const kinds = new Map(); for (const o of (root.shapes ?? []).flat()) { const a = o.geometry.attributes; kinds.set([o.material.uuid, !!o.isInstancedMesh, !!o.instanceColor, a.color?.itemSize, !!a.tangent, Object.keys(o.geometry.morphAttributes)].join(), o); } if (kinds.size) await ready([...kinds.values()].filter(o => o.material.isMaterial));      // a known surface on a shape with other colours is another shader: 155 ms of waiting in one picture on Windows (24 December)
  for (const lot of root.shapes ?? []) { if (lot.filter(untried).length && !window.walk?.covered) await empty(); const old = lot.map(o => [o, o.visible, o.frustumCulled, o.layers.mask]); for (const o of lot) { o.visible = true; o.frustumCulled = false; o.layers.set(APART); } still(() => { renderer.setRenderTarget(tests[1]); renderer.render(home, eye); }); for (const [o, v, f, l] of old) { o.visible = v; o.frustumCulled = f; o.layers.mask = l; } await through(); }
  for (const [o, v, f, l] of was) { o.visible = v; o.frustumCulled = f; o.layers.mask = l; } for (const t of tests) t.dispose(); for (const t of uploaded) t.image.close?.();      // the graphics card has them now
}

// ---------- sky light and reflections: the sky first, then the finished corner seen from the square and from the street
let fresh = false, streetSky = null, eastSky = null; const shadows = renderer.shadowMap, disc = sky.material.uniforms.disc, mine = f => { const due = shadows.needsUpdate, was = disc.value; shadows.needsUpdate = fresh; fresh = false; disc.value = 0; const v = f(); shadows.needsUpdate = due; disc.value = was; renderer.setRenderTarget(null); return v; };      // the street page may be waiting for its own shadow map, and shares the sky
{
  const pmrem = new THREE.PMREMGenerator(renderer), only = new THREE.Scene(); only.add(sky);
  const first = mine(() => pmrem.fromScene(only, 0, .1, 10, { size: calm ? 1024 : 256 }));      // 1024: as the pictures below, so that the shaders need not be made twice
  scene.environment = first.texture; scene.add(sky); await asphalt(async () => { if (performance.now() > due) await breathe(); }); if (calm) await warm(); step(.95, 1); fresh = true;
  const cube = new THREE.WebGLCubeRenderTarget(1024, { type: THREE.HalfFloatType }), small = new THREE.WebGLCubeRenderTarget(512, { type: THREE.HalfFloatType }), eye = new THREE.CubeCamera(.1, 700, cube); scene.add(eye); eye.layers.enable(MAIN); camera.layers.enable(MAIN);      // small: only the glass of the east row uses it, a quarter of the memory
  const from = async (at, cube) => {
    eye.position.copy(B(...at)); eye.updateMatrixWorld(); if (eye.coordinateSystem !== renderer.coordinateSystem) { eye.coordinateSystem = renderer.coordinateSystem; eye.updateCoordinateSystem(); eye.updateMatrixWorld(); }
    for (let f = 0; f < 6; f++) { mine(() => { renderer.setRenderTarget(cube, f); renderer.render(scene, eye.children[f]); }); if (calm) await breathe(); }
    return mine(() => pmrem.fromCubemap(cube.texture).texture);
  };
  const square = await from(PROBE_AT.square, cube), street = streetSky = await from(PROBE_AT.street, cube); eastSky = await from(PROBE_AT.east, small); scene.environment = square; for (const m of westLooks) { m.envMap = street; m.needsUpdate = true; } for (const m of eastLooks) { m.envMap = eastSky; m.needsUpdate = true; }
  first.dispose(); cube.dispose(); small.dispose(); scene.remove(eye); pmrem.dispose();
}

const under = new THREE.PerspectiveCamera(), seenBy = new THREE.Frustum(), surface = new THREE.Plane(), corner4 = new THREE.Vector4(); under.matrixAutoUpdate = false; under.layers.enable(MIRROR);
function renderMirror(VP) {      // the corner as seen from below the basin's surface, sampled by mirrored() in shaders.js
  if (!ponds.length) return; const y = pond.mirrorLevel.value; seenBy.setFromProjectionMatrix(VP);
  if (camera.position.y < y || !ponds.some(o => seenBy.intersectsObject(o))) return;
  const inv = under.matrixWorldInverse.set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1).premultiply(camera.matrixWorldInverse).premultiply(new THREE.Matrix4().makeScale(-1, 1, 1));   // two flips keep the front of each triangle in front
  under.matrix.copy(inv).invert(); under.matrixWorld.copy(under.matrix); under.matrixWorldAutoUpdate = false;
  const e = under.projectionMatrix.copy(camera.projectionMatrix).elements, n = surface.set(camera.up, -y).applyMatrix4(inv), c = corner4.set(n.normal.x, n.normal.y, n.normal.z, n.constant);   // Lengyel: the near plane is the water, so nothing below it shows
  const s = 2 / (c.x * Math.sign(c.x) / e[0] + c.y * Math.sign(c.y) / e[5] - c.z + c.w * (1 + e[10]) / e[14]);
  e[2] = c.x * s; e[6] = c.y * s; e[10] = c.z * s + 1; e[14] = c.w * s; under.projectionMatrixInverse.copy(under.projectionMatrix).invert();
  sun.shadow.radius = 200;      // tells sunShadow() in shaders.js that one look at the shadow map will do here
  // A point z above the water is mirrored at the share h / (h + z) of the way from the eye to it (h: eye above the water). Things whose mirror image misses the basin are left out:
  // every draw costs, and most of the corner is low and far away.
  const eye = camera.position, h = eye.y - y, hidden = [...ponds], pool = ponds.map(o => new THREE.Box3().setFromObject(o)).reduce((a, b) => a.distanceToPoint(eye) <= b.distanceToPoint(eye) ? a : b), px = (pool.min.x + pool.max.x) / 2, pz = (pool.min.z + pool.max.z) / 2, reach = (pool.max.x - pool.min.x) / 2 + 2;
  for (const { o, box } of reflecting) {
    if (!o.visible) continue; const dx = (box.min.x + box.max.x) / 2 - eye.x, dz = (box.min.z + box.max.z) / 2 - eye.z, a = h / (h + Math.max(box.max.y - y, 0)), b = h / (h + Math.max(box.min.y - y, 0));
    const t = Math.min(b, Math.max(a, ((px - eye.x) * dx + (pz - eye.z) * dz) / (dx * dx + dz * dz + 1e-9)));      // nearest point to the basin's middle on the line of mirror images
    if (box.max.y <= y || Math.hypot(eye.x + dx * t - px, eye.z + dz * t - pz) > reach + b * Math.hypot(box.max.x - box.min.x, box.max.z - box.min.z) / 2) hidden.push(o);
  }
  for (const o of hidden) o.visible = false; renderer.setRenderTarget(mirror); renderer.render(scene, under); for (const o of hidden) o.visible = true;
}

const [basinX, basinY] = L.fountain_south.centre, basinR = L.fountain_south.basin_outer_radius;
function clear(x, y) {      // out of the basin and off everything that stands on the ground
  const push = (cx, cy, m) => { const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy); if (d < m) { x = d ? cx + dx / d * m : cx + m; y = d ? cy + dy / d * m : cy; } };
  push(basinX, basinY, basinR + R);
  for (let pass = 0; pass < 4; pass++) {      // out of the nearest solid square first, so you slide along things
    let best = R, bx, by; const X = Math.floor(x / CELL), Y = Math.floor(y / CELL);
    for (let i = X - 4; i <= X + 4; i++) for (let j = Y - 4; j <= Y + 4; j++) {
      const cx = (i + .5) * CELL, cy = (j + .5) * CELL, d = Math.hypot(x - cx, y - cy); if (d < best && solid.has(cell(cx, cy))) { best = d; bx = cx; by = cy; }
    }
    if (bx === undefined) break; push(bx, by, R + .001);
  }
  return [x, y];
}
const SHADE_EDGE = -46.8 + 17.3 * -toSun.x / toSun.y;      // where the shadow of the west houses ends at eye height
function twin(name, [dx, dy], drop) {      // the same thing again in another place, sharing everything
  const all = [], copy = new THREE.Group(); roots[name].updateMatrixWorld(true); roots[name].traverse(o => { if (o.isMesh && !drop.test(o.material.name)) all.push(o); }); copy.position.copy(B(dx, dy, 0));
  const copies = new Map(), wet = new Map(), other = m => { if (wet.has(m)) return wet.get(m); let c = m; for (const k in m) { const t = m[k], f = t?.isTexture && flowing.find(([o]) => o === t.offset); if (!f) continue; if (c === m) { c = m.clone(); c.defines = { ...m.defines }; c.onBeforeCompile = m.onBeforeCompile; } c[k] = t.clone(); c[k].offset.addScaledVector(new THREE.Vector2(...f[1]).normalize(), .37); flowing.push([c[k].offset, f[1]]); } wet.set(m, c); return c; };      // its water runs out of step with the first one's
  for (const o of all) { const c = o.clone(false); copies.set(o, c); c.material = other(o.material); c.matrixAutoUpdate = false; c.matrix.copy(o.matrixWorld); copy.add(c);
    if ('RIPPLE' in (c.material.defines ?? {})) { const m = c.material; c.material = m.clone(); c.material.defines = { ...m.defines, POOL: `vec2(${(L.fountain_south.centre[0] + dx).toFixed(2)}, ${(-L.fountain_south.centre[1] - dy).toFixed(2)})` }; c.material.onBeforeCompile = m.onBeforeCompile; c.renderOrder = o.renderOrder; ponds.push(c); } }
  scene.add(copy); copy.updateMatrixWorld(true); for (const t of [...thinned]) if (copies.has(t.fine)) thinned.push({ fine: copies.get(t.fine), rough: copies.get(t.rough), box: new THREE.Box3().setFromObject(copies.get(t.fine)) }); for (const o of copy.children) if (o.layers.mask & (1 | 1 << MIRROR)) reflecting.push({ o, box: new THREE.Box3().setFromObject(o) });
}
function thin(at) { for (const { fine, rough, box } of thinned) { if (fine.layers.mask & 1 << APART) continue; const far = at && box.distanceToPoint(at) > 50; fine.layers.mask = far ? 0 : 1 << MAIN; rough.layers.mask = 1 << MIRROR | (far ? 1 << MAIN : 0); } }      // for a picture from there; without a place: all in full, as the shadow map wants it
// ---------- pictures by distance: full size (at most 2048) within 25 m, half of that to 60 m, SMALL to 160 m, half of that beyond; the farthest give way when the budget is used up
const going = new Map(); let pictures = [], used = 0, looked = 0, landed = 0, freed = false; const bytes = (p, side) => { const k = Math.min(1, side / Math.max(p.w, p.h)); return p.w * p.h * k * k * 16 / 3; };
function survey() {      // which picture hangs where; to be done again when a part has come or gone
  if (!budget) return; const all = new Map(), met = new Set(); for (const root of [scene, ...homes]) root.updateMatrixWorld(true);      // homes too: a place moves things out of what it loaded and makes materials of its own
  for (const root of [scene, ...homes, ...guests]) root.traverse(o => { if (!o.isMesh || met.has(o)) return; met.add(o); let box; for (const k in o.material) { const t = o.material[k], p = t?.isTexture && (blobs.get(t.source) ?? former.get(t.source)); if (!p) continue; if (!all.has(p)) { all.set(p, p); p.side ??= SMALL; p.uses = []; p.boxes = []; } if (!blobs.has(t.source)) p.stale = true; p.uses.push([o.material, k]); p.boxes.push(box ??= o.userData.where ?? new THREE.Box3().setFromObject(o)); } });
  for (const [s, p] of blobs) if (p.uses && !all.has(p)) {      // without uses: still on its way in
    if (guests.has(p.root)) { all.set(p, p); continue; }      // its place still has it, only not hung up at this moment: thrown away here, the roofs of the Comércio were black (23 December)
    for (const [m, k] of p.uses) m[k]?.dispose(); blobs.delete(s); }
  pictures = [...all.keys()]; used = pictures.reduce((n, p) => n + bytes(p, p.side), 0);
}
function stream(at, now) {      // once per frame; changes one picture at a time, behind the loading picture four, and there each asks for the next itself, for pictures are drawn only every 400 ms (27 December) (after the first jump 600 waited, 8 a second: blurred for 40 s, 24 December). landed: load() asks for a survey half a second later, when the place has moved what it loaded to its spot; measured at once it counted as far away and stayed blurred (Cristo Rei)
  if (landed && now > landed + 500) { landed = 0; freed = true; } if (freed) { freed = false; survey(); }      // freed: once for all that unload() took away; one survey for each of the Avenida's pieces stopped the picture for 163 ms (Windows, 24 December)
  const soon = window.walk?.covered || window.walk?.hurry; if (going.size >= (soon ? 4 : 1) || now - looked < (soon ? 0 : 100)) return; looked = now; const fit = d => d < 25 ? 2048 : d < 60 ? 1024 : d < 160 ? SMALL : SMALL / 2, least = p => Math.min(SMALL, p.want ?? SMALL); let sum = 0;
  for (const p of pictures) { p.d = Math.min(...p.boxes.map(b => b.distanceToPoint(at))); p.want = p.side > fit(p.d) ? Math.min(p.side, fit(p.d / 1.25)) : fit(p.d); sum += bytes(p, least(p)); } pictures.sort((a, b) => a.d - b.d);
  for (const p of pictures) { while (p.want > SMALL && sum + bytes(p, p.want) - bytes(p, SMALL) > budget) p.want /= 2; sum += bytes(p, p.want) - bytes(p, least(p)); }
  const differs = p => !going.has(p) && bytes(p, p.want) !== bytes(p, p.side), held = [...going].reduce((n, [p, side]) => n + Math.max(0, bytes(p, side) - bytes(p, p.side)), used), up = pictures.find(p => p.want > p.side && differs(p)), down = pictures.findLast(p => p.want < p.side && differs(p)), next = pictures.find(p => p.stale && !going.has(p)) ?? (up && (!down || held + bytes(up, up.want) - bytes(up, up.side) <= budget) ? up : down); if (!next) return;
  going.set(next, next.want); resize(next, next.want).catch(e => { console.warn('a picture keeps its size', e); next.w = next.h = 1; }).finally(() => { going.delete(next); if (window.walk?.covered) stream(at, performance.now()); }); if (window.walk?.covered) stream(at, now);
}
async function resize(p, side) {      // stale: a surface that hung on nothing at the last change still wears the old picture, whose data is gone: black for the whole visit (Martim Moniz' slabs, 24 December). survey() finds it, and the picture is made once more for all
  p.stale = false;
  const k = Math.min(1, side / Math.max(p.w, p.h)), image = await shrink(p.blob, p.w * k, p.h * k), source = new (THREE.TextureSource ?? THREE.Source)(image), made = new Map(); source.needsUpdate = true;
  for (const [m, key] of p.uses) { const t = m[key]; if (made.has(t)) continue; const c = t.clone(); c.source = source; c.offset = t.offset; if (made.size) renderer.initTexture(c); else await send(c, Infinity); sent.add(c); made.set(t, c); }      // offset: jets move theirs. No needsUpdate: clone() has set it, and once more on the new source would send the same picture again for every material that has it (42 times, 176 MB)
  for (const [m, key] of p.uses) if (made.has(m[key])) m[key] = made.get(m[key]);
  for (const t of made.keys()) { blobs.delete(t.source); former.set(t.source, p); sent.delete(t); t.dispose(); } blobs.set(source, p); used += bytes(p, side) - bytes(p, p.side); p.side = side; image.close(); source.dataReady = false;      // empty from here on: a clone of it would send it once more ("source data has been detached", 24 December; the card kept its pixels)
}
async function more(name) {      // one more part while the page runs: unseen until all of it is on the graphics card. The caller redraws the shadow map
  const group = new THREE.Group(), known = westLooks.length, knownEast = eastLooks.length; await loadPart(name, group); for (const m of westLooks.slice(known)) m.envMap = streetSky; for (const m of eastLooks.slice(knownEast)) m.envMap = eastSky; const root = roots[name]; delete roots[name]; scene.add(group);      // not in roots before it can be drawn: whoever asks there (sides() in walk.js) takes the light version away, and the whole row was gone for seconds
  try { await warm(group); } catch (e) { scene.remove(group); loaded.delete(name); throw e; } roots[name] = root; survey();
}
// parts of other places, in a scene of their own but within the same budget. load: ready to be shown, not yet in the scene
const guests = new Set(), homes = new Set();
const ahead = new Map(), fetchPlace = (path, priority = 'auto') => fetch('/parts/' + path.split('?')[0] + '?v=' + Date.now(), { priority }).then(r => { if (!r.ok) throw new Error(`${path}: ${r.status}`); return r.arrayBuffer(); }), bring = path => { if (!ahead.has(path)) ahead.set(path, fetchPlace(path, 'low').catch(() => null)); return ahead.get(path); }, forget = path => ahead.delete(path);      // bring: a file that load() will ask for soon, fetched while Rossio is still being unpacked. null: asked for once more then
let line = Promise.resolve();      // files may come side by side, but they are unpacked and made ready one after the other: each takes a bite out of every frame, and pictures not yet on the card fill the memory
async function load(path, home, lamps, defines, { join = false, dress = null } = {}) {      // dress(root): what a place changes in shapes and materials, before the graphics card gets them; done afterwards everything would be made a second time, in the middle of the walk
  const early = ahead.get(path); ahead.delete(path); const packed = Promise.resolve(early).then(b => b ?? fetchPlace(path)), before = line; packed.catch(() => {}); let done; line = new Promise(r => { done = r; }); await before;
  try {
    const gltf = await loader.parseAsync(await packed, '/parts/' + path.replace(/[^/]*$/, '')); nameless(gltf.scene); if (budget) await keep(gltf); dress?.(gltf.scene); const root = await prepare(gltf.scene, null, null, false, defines, join); homes.add(home); home.add(root);
    try { await warm(root, undefined, home, lamps); } finally { home.remove(root); } guests.add(root); landed = performance.now(); return root;
  } finally { done(); }
}
function unload(root) { root.removeFromParent(); guests.delete(root); root.traverse(o => { if (!o.isMesh) return; o.geometry.dispose(); o.dispose?.(); for (const k in o.material) if (o.material[k]?.isTexture) { o.material[k].dispose(); sent.delete(o.material[k]); } o.material.dispose(); }); freed = true; }
survey();
return { load, bring, forget, unload, warm: (root, home, lamps) => warm(root, Infinity, home, lamps), more, thin, stream, survey, sharpening: () => going.size > 0, pictures: () => ({ MB: Math.round(used / 1e6), waiting: pictures.filter(p => p.want && bytes(p, p.want) !== bytes(p, p.side)).length, blurred: pictures.filter(p => p.d < 60 && p.want > p.side && bytes(p, p.want) !== bytes(p, p.side)).length, sharp: pictures.filter(p => p.side > 1024).length, of: pictures.length }), roots, others, scene, sun, toSun, loaded, baked, water, contact, contactBox: new THREE.Vector4(shade.x0, shade.y0, 1 / (shade.w * SH), 1 / (shade.h * SH)), shadeAt: (x, y) => contact.image.data[2 * (Math.floor((x - shade.x0) / SH) + shade.w * Math.floor((y - shade.y0) / SH))] / 255,      // 1: open sky
  solid, groundAt, clear, ponds, renderMirror, widest: x => THREE.MathUtils.lerp(1.1, 2.2, THREE.MathUtils.smoothstep(SHADE_EDGE + 5 - x, 0, 12)),      // how far the eye opens
  resize: (w, h) => mirror.setSize(w >> 1, h >> 1), flow: sec => { waterTime.value += sec; for (const [o, f] of flowing) o.set((o.x + f[0] * sec) % 1, (o.y + f[1] * sec) % 1); } };
}
