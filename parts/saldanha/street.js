// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The ground of the square, the monument, and everything that stands about in many copies. Data: floor.py; figures and trees: figures.py, trees.py. No dirt and no wear yet (wave 3)
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { lin, shade } from './kit.js';

// colour, picture, its size in metres, kind of ground for the steps' sound
const LOOK = {
  asphalt: [[.86, .86, .87], ['/parts/principe_real/data/asphalt_c.webp', '/parts/principe_real/data/asphalt_n.webp'], 6, 'asphalt'],
  paving: [[.80, .755, .67], ['/parts/principe_real/data/stones_c.webp', '/parts/principe_real/data/stones_n.webp'], 3.05, 'calcada'],
  green: [[.40, .56, .27], ['/parts/principe_real/data/lawn_c.webp'], 3, 'grass'],
  steps: [[.50, .47, .41], [], 1, 'steps'], kerb: [[.42, .39, .34], [], 1, 'calcada'],
};
export const MID = [236.3, 2254.3], FRONT = 264 * Math.PI / 180;      // the monument, by the laser's low steps; it looks down to the river (photos 22, 36, 37)
const STEPS = [[5.9, .28], [5.35, .56], [4.5, .92], [3.6, 1.28]];      // half width, height above the paving (photo 36)

export async function floorOf(plan, material) {
  const loader = new THREE.TextureLoader(), pictures = Object.fromEntries(await Promise.all([...new Set(Object.values(LOOK).flatMap((l) => l[1]))].map(async (u) => { const t = await loader.loadAsync(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (u.includes('_c.')) t.colorSpace = THREE.SRGBColorSpace; return [u, t]; })));
  const group = new THREE.Group(); group.name = 'saldanha ground';
  for (const [name, { p, i }] of Object.entries(plan.mesh)) {
    const [rgb, [map, bump], size] = LOOK[name], pos = new Float32Array(p.length), uv = new Float32Array(p.length / 3 * 2); for (let k = 0; k < p.length; k += 3) { const x = plan.at[0] + p[k] / 1000, y = plan.at[1] + p[k + 1] / 1000; pos.set([x, plan.at[2] + p[k + 2] / 1000, -y], k); uv.set([x / size, y / size], k / 3 * 2); }
    let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(i); if (/steps|kerb/.test(name)) g = g.toNonIndexed(); g.computeVertexNormals();
    const m = new THREE.Mesh(g, material({ name: 'saldanha_' + name, vertexColors: false, roughness: .93, color: new THREE.Color(...rgb), map: pictures[map] ?? null, normalMap: pictures[bump] ?? null })); m.name = 'saldanha ' + name; m.receiveShadow = true; group.add(m);
  }
  return { group, kinds: Object.fromEntries(Object.entries(LOOK).map(([n, l]) => ['saldanha_' + n, l[3]])), drop: () => Object.values(pictures).forEach((t) => t.dispose()) };
}

// ---------- black stone in the white paving (photos 37, 63, 893)
const arc = (r, a, b, step = 1.2) => { const n = Math.max(2, Math.ceil(Math.abs(b - a) * r / step)); return Array.from({ length: n + 1 }, (_, i) => { const t = a + (b - a) * i / n; return [MID[0] + r * Math.cos(t), MID[1] + r * Math.sin(t)]; }); };
export function bands(ground) {
  const out = [], white = ([x, y]) => ground(x, y)?.kind === 'calcada', lay = (path, width) => { let run = []; for (const q of [...path, null]) { if (q && white(q)) { run.push(q); continue; } if (run.length > 1) out.push({ path: run, width }); run = []; } };
  // round the monument: a broad ring, and long loops that swing out from it over the island
  lay(arc(9.2, 0, 2 * Math.PI, .6), 1.1); lay(arc(12.2, 0, 2 * Math.PI, .6), .35);
  for (let k = 0; k < 8; k++) { const c = k * Math.PI / 4 + FRONT, R = 6.2, at = 17.6; for (const r of [R, R - 1.7]) lay(Array.from({ length: 33 }, (_, i) => { const t = i / 32 * 2 * Math.PI, u = at + r * Math.cos(t) * 1.15, v = r * Math.sin(t); return [MID[0] + u * Math.cos(c) - v * Math.sin(c), MID[1] + u * Math.sin(c) + v * Math.cos(c)]; }), r === R ? .7 : .3); }
  // the round pavement before the houses: two lines with a zigzag between
  for (const r of [59.4, 63.6]) lay(arc(r, 0, 2 * Math.PI), .32); const n = 196; for (let i = 0; i < n; i++) { const at = (k, r) => { const t = k / n * 2 * Math.PI; return [MID[0] + r * Math.cos(t), MID[1] + r * Math.sin(t)]; }, a = at(i, i % 2 ? 60.2 : 62.8), b = at(i + 1, i % 2 ? 62.8 : 60.2); lay([a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], b], .26); }
  return out;
}

// ---------- the monument: x to the right seen from the front, y up from the paving, z to the front
const paint = (g, rgb) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); const c = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < c.length; i += 3) c.set(rgb, i); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };
const box = (x, y0, y1, z, w, d, rgb, w1 = w, d1 = d) => { const g = new THREE.BoxGeometry(1, 1, 1), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const up = p.getY(i) > 0; p.setXYZ(i, x + p.getX(i) * (up ? w1 : w), up ? y1 : y0, z + p.getZ(i) * (up ? d1 : d)); } const h = g.toNonIndexed(); h.computeVertexNormals(); return paint(h, rgb); };
export const place = (x, y, z, turn = 0, s = 1) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(s, s, s)).setPosition(x, z, -y);
export function monument(z, stone, metal, figures) {
  const pale = lin('e9e3d8'), line = shade(pale, .55), bronze = lin('39423b'), p = [], b = [], foot = STEPS.at(-1)[1], tier = (y0, y1, w, w1 = w, c = pale) => p.push(box(0, y0, y1, 0, w, w, c, w1, w1));
  // base, sloping shoulder, block with garlands, shaft with four columns, ledge, top
  tier(foot, foot + .22, 4.85); tier(foot + .22, 2.72, 4.6); tier(2.72, 2.86, 4.75); tier(2.86, 3.3, 4.5, 3.6); tier(3.3, 4.25, 3.4); tier(4.25, 4.4, 3.6); tier(4.4, 4.52, 3.3); tier(4.52, 7.95, 2.35, 2.2);
  for (const [x, w] of [[-1.18, .62], [1.18, .62]]) for (const y of [-1.18, 1.18]) { p.push(box(x, 4.52, 4.66, y, w, w, pale), box(x, 7.76, 7.95, y, w, w, pale), paint(new THREE.CylinderGeometry(.225, .265, 2.95, 12, 1, true).translate(x, 6.13, y), pale), paint(new THREE.CylinderGeometry(.32, .3, .1, 12, 1).translate(x, 4.71, y), pale), paint(new THREE.CylinderGeometry(.33, .24, .16, 12, 1, true).translate(x, 7.68, y), pale)); }
  tier(7.95, 8.45, 2.95); tier(8.45, 8.55, 3.1); for (let i = -5; i <= 5; i++) for (const s of [-1, 1]) p.push(box(i * .29, 8.55, 8.68, s * 1.62, .15, .16, pale), box(s * 1.62, 8.55, 8.68, i * .29, .16, .15, pale)); tier(8.55, 8.68, 3.1); tier(8.68, 8.86, 3.6, 3.85); tier(8.86, 8.96, 3.9); tier(8.96, 9.3, 2.9); tier(9.3, 9.8, 2.55); tier(9.8, 9.9, 2.65);
  for (let k = 0; k < 4; k++) { const m = new THREE.Matrix4().makeRotationY(k * Math.PI / 2), on = (list, g, rgb) => list.push(paint(g, rgb).applyMatrix4(m)), slab = (x, y, w, h, y0, d, rgb) => p.push(box(x, y - h / 2, y + h / 2, y0, w, d, rgb).applyMatrix4(m));
    for (const [w, h, y, at] of [[3.7, .9, 2.1, 2.305], [2.4, .55, 3.78, 1.705]]) { slab(0, y + h / 2, w, .035, at, .02, line); slab(0, y - h / 2, w, .035, at, .02, shade(pale, 1.05)); for (const s of [-1, 1]) slab(s * w / 2, y, .035, h, at, .02, line); }      // sunk panels
    // letters on the ledge as fine lines, no words
    if (k === 0) for (const [y, w] of [[8.32, 1.5], [8.12, 1.9]]) for (let x = -w / 2; x < w / 2; x += .13) slab(x, y, .07, .11, 1.485, .015, shade(pale, .3));
    on(b, new THREE.TorusGeometry(.72, .075, 5, 14, Math.PI).rotateZ(Math.PI).scale(1, .38, .8).translate(0, 4.02, 1.76), bronze); for (const s of [-1, 1]) on(b, new THREE.SphereGeometry(.12, 7, 5).scale(1, 1.2, .6).translate(s * .73, 4.02, 1.76), bronze), on(b, new THREE.BoxGeometry(.09, .36, .05).translate(s * .75, 3.83, 1.75), bronze);
    if (k === 0) continue;      // trophies on the three other sides: helmet, shield, crossed flags and swords, a hanging leaf
    on(b, new THREE.SphereGeometry(.2, 9, 7).scale(1, 1.15, .7).translate(0, 7.35, 1.2), bronze); on(b, new THREE.ConeGeometry(.09, .32, 5).rotateZ(.5).translate(-.1, 7.62, 1.2), bronze); on(b, new THREE.SphereGeometry(.34, 10, 8).scale(1, 1.35, .35).translate(0, 6.78, 1.17), bronze); on(b, new THREE.TorusGeometry(.36, .05, 5, 14).scale(1, 1.35, .8).translate(0, 6.78, 1.2), bronze);
    for (const s of [-1, 1]) { on(b, new THREE.CylinderGeometry(.028, .028, 1.7, 5).rotateZ(s * .42).translate(0, 6.85, 1.16), bronze); on(b, new THREE.ConeGeometry(.17, .62, 5).scale(1, 1, .4).rotateZ(s * .42 + Math.PI).translate(s * -.38, 7.3, 1.17), bronze); on(b, new THREE.SphereGeometry(.15, 6, 5).scale(1.2, .8, .5).translate(s * .3, 6.3, 1.17), bronze); } on(b, new THREE.ConeGeometry(.2, .75, 6).scale(1, 1, .45).rotateZ(Math.PI).translate(0, 5.95, 1.16), bronze); }
  p.push(box(0, foot, foot + .2, 2.75, 2.0, 1.5, pale), box(0, foot + .2, 2.75, 2.7, 1.75, 1.3, pale), box(0, 2.75, 2.9, 2.7, 1.95, 1.5, pale));      // the winged woman's own foot, with a bronze wreath
  b.push(paint(new THREE.TorusGeometry(.32, .1, 6, 14).scale(1, 1.15, .7).translate(0, 2.08, 3.38), bronze), paint(new THREE.SphereGeometry(.2, 8, 6).scale(1, 1.2, .4).translate(0, 2.08, 3.38), bronze));
  const g = new THREE.Group(); g.name = 'saldanha monument'; g.add(new THREE.Mesh(mergeGeometries(p), stone), new THREE.Mesh(mergeGeometries(b.map((q) => (q.index ? q.toNonIndexed() : q))), metal));
  if (figures) for (const [name, at, s] of [['duke', [0, 9.9, 0], 1.17], ['woman', [0, 2.9, 2.75], 1.78]]) { const f = figures.getObjectByName(name).clone(); f.position.set(...at); f.scale.setScalar(s); g.add(f); }
  g.applyMatrix4(place(...MID, z, FRONT + Math.PI / 2)); g.traverse((o) => { if (o.isMesh) o.castShadow = o.receiveShadow = true; }); return g;
}
// its broad steps belong to the floor: you can walk up
export function stairs(z, material) { const p = []; let low = -.1; STEPS.forEach(([w, h], i) => { p.push(box(0, low, h, 0, 2 * w, 2 * w, shade(lin('dcd5c8'), i % 2 ? 1 : .96))); low = h - .02; }); const m = new THREE.Mesh(mergeGeometries(p).applyMatrix4(place(...MID, z, FRONT + Math.PI / 2)), material({ name: 'saldanha_monument_steps', roughness: .85 })); m.castShadow = m.receiveShadow = true; return m; }
export function monumentWalls(z) { const m = place(...MID, 0, FRONT + Math.PI / 2), at = ([x, d]) => { const v = new THREE.Vector3(x, 0, d).applyMatrix4(m); return [v.x, -v.z]; }, ring = [[-2.4, 2.4], [-1, 2.4], [-1, 3.45], [1, 3.45], [1, 2.4], [2.4, 2.4], [2.4, -2.4], [-2.4, -2.4]].map(at); return ring.map((a, i) => { const b = ring[(i + 1) % ring.length]; return { ax: b[0], ay: b[1], bx: a[0], by: a[1], z0: z, z1: z + 9 }; }); }

// ---------- many copies: near the eye the fine model, further off the simple one
export function models(root) { const by = {}; root.updateMatrixWorld(true); root.traverse((o) => { if (!o.isMesh) return; let q = o; while (q.parent && q.parent !== root) q = q.parent; const base = o.matrixWorld.clone(); if (o.isInstancedMesh) { const one = new THREE.Matrix4(); o.getMatrixAt(0, one); base.multiply(one); } (by[q.name] ??= []).push({ geometry: o.geometry, material: o.material, base }); }); return by; }
export class Many {
  constructor(scene, items, fine, plain, reach, shadow = true) {      // items: matrices. fine or plain may be missing
    this.items = items; this.reach = reach; this.eye = null; this.group = new THREE.Group(); scene.add(this.group);
    this.sets = [fine, plain].map((parts, k) => (parts ?? []).map(({ geometry, material, base }) => { const m = new THREE.InstancedMesh(geometry, material, items.length); m.userData.base = base; m.count = 0; m.castShadow = shadow; m.receiveShadow = !k; m.frustumCulled = false; this.group.add(m); return m; }));
  }
  update(eye) { if (this.eye && Math.hypot(eye.x - this.eye.x, eye.z - this.eye.z) < 6) return false; (this.eye ??= new THREE.Vector3()).copy(eye); const e = new THREE.Matrix4(), n = [0, 0], both = this.sets[0].length && this.sets[1].length;
    for (const m of this.items) { const k = both ? +(Math.hypot(m.elements[12] - eye.x, m.elements[14] - eye.z) > this.reach) : +!this.sets[0].length; for (const o of this.sets[k]) o.setMatrixAt(n[k], e.multiplyMatrices(m, o.userData.base)); n[k]++; }
    this.sets.forEach((s, k) => { for (const o of s) { o.count = n[k]; o.visible = n[k] > 0; o.instanceMatrix.needsUpdate = true; if (n[k]) o.computeBoundingSphere(); o.frustumCulled = n[k] > 0; } }); return true; }
  dispose() { this.group.removeFromParent(); for (const s of this.sets) for (const o of s) o.dispose(); }
}
const KIND = [[/Tipuana/, 'tipuana'], [/Jacaranda/, 'jacaranda'], [/Pyrus|Prunus/, 'pear'], [/Platanus/, 'plane'], [/Styph|Koel/, 'pagoda']], some = (i, k = 1) => { const v = Math.sin(i * 12.9898 * k + k) * 43758.5453; return v - Math.floor(v); };
export function lists(plan) {      // name of the model -> its matrices
  const out = {}, put = (n, m) => (out[n] ??= []).push(m);
  plan.trees.forEach(([x, y, z, kind, h], i) => { const s = h / 9, w = s * (.85 + .3 * some(i)); put(KIND.find(([r]) => r.test(kind))?.[1] ?? 'lime', new THREE.Matrix4().makeRotationY(some(i, 2) * 6.283).scale(new THREE.Vector3(w, s, w)).setPosition(x, z, -y)); });
  plan.shrubs.forEach(([x, y, z], i) => put(`${some(i, 7) < .5 ? 'small_green' : some(i, 7) < .8 ? 'small_dark' : 'small_grey'}_${i % 2}`, place(x, y, z, some(i, 3) * 6.283, .8 + .5 * some(i, 5))));
  const stand = (n, l, s) => l.forEach(([x, y, z, d]) => put(n, place(x, y, z, d - Math.PI / 2, s)));
  stand('lamp', plan.lamps); const T = plan.things; stand('bench_back', T.bench); stand('shelter', T.shelter); stand('metro_post', T.metro); stand('hydrant_light', T.hydrant); stand('charger', T.charger); stand('kiosk_green', T.kiosk);
  return out;
}
