// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Stairs, retaining walls and railings for a place in the walk. How to use: NOTES.md, "Ten lines". Shapes: shapes.js.
import * as THREE from 'three';
import { lean } from './bars.js';
import { join, walker, BARS } from './shapes.js';
import { PATTERNS, inked, solid } from './patterns.js';
export { along, flight, terrace, railing, join, lane, lines, pier, edge } from './shapes.js';

// Strokes of a pattern may cover 85 % at a flat angle, plain bars 55 %: the walk mixes in linear light, where 55 % still leaves a bright wall at 70 % of its brightness and the pattern seemed to end at SWAP
const SWAP = 10;      // metres: nearer than this bars are iron, beyond it a picture. A bar of 16 mm is 1.7 points wide there on a screen of 1080 lines, so neither the change nor a flicker shows
const pictures = new Map(), picture = (path, colour) => { let t = pictures.get(path); if (!t) { t = new THREE.TextureLoader().load(path); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (colour) t.colorSpace = THREE.SRGBColorSpace; pictures.set(path, t); } return t; };
let drawing = Promise.resolve();
function drawn(name, w, h, ink) {      // see-through picture by formula: ink(x, y) = 1 where there is iron. Its smaller sizes hold the average, so the railing keeps its darkness at any distance
  let t = pictures.get(name); if (t) return t; const d = new Uint8Array(4 * w * h).map((_, i) => i % 4 < 3 ? 255 : 0), n = 3;
  t = new THREE.DataTexture(d, w, h); t.wrapS = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; pictures.set(name, t);
  drawing = drawing.then(async () => {      // empty at first, then a few rows a frame, one picture after the other: 'rings' in one go held the page for half a second
    let since = performance.now(); for (let j = 0; j < h; j++) {
      for (let i = 0; i < w; i++) { let a = 0; for (let k = 0; k < n * n; k++) a += ink((i + (k % n + .5) / n) / w, (j + (Math.floor(k / n) + .5) / n) / h); d[4 * (i + w * j) + 3] = Math.round(255 * a / (n * n)); }
      if (performance.now() - since > 6) { await new Promise(r => setTimeout(r, 16)); since = performance.now(); } }
    t.needsUpdate = true; }); return t;
}
const bar = (x) => Math.abs(x - .5) * BARS.step < BARS.thick / 2 ? 1 : 0;

// Walls: the kerb's picture 2.4 m wide looked like marble from across the street (Praca da Alegria, 25 December). So: a third of its spots, laid in courses of .36 m with joints and a tone for each stone; joints fade out before they flicker
const COURSES = `{ vec2 q = vMapUv * 2.4 / vec2(.78, .36), w = fwidth(q); /* before the shift of each course, which jumps */ float row = floor(q.y); q.x += .37 * mod(row * 1.7, 2.3) + .12 * sin(row * 5.1); vec2 cell = vec2(floor(q.x), row), e = abs(fract(q) - .5); float r = fract(sin(dot(cell, vec2(12.9898, 78.233))) * 43758.5453);
    float j = max(smoothstep(.5 - .006 - w.x, .5 - .006 + w.x, e.x), smoothstep(.5 - .013 - w.y, .5 - .013 + w.y, e.y)) * (1. - smoothstep(.12, .45, max(w.x, w.y)));
    diffuseColor.rgb = mix(diffuse * vColor.rgb * vec3(.581, .516, .447), diffuseColor.rgb, .32) * (.86 + .24 * r) * mix(vec3(1.), vec3(1.03, 1., .94), fract(r * 7.)) * (1. - .42 * j); }`;
const CALM = 'diffuseColor.rgb = mix(diffuse * vColor.rgb * vec3(.581, .516, .447), diffuseColor.rgb, .45);';      // steps and copings: under half of the picture's blue and pink spots
/** Materials of the kit. own: { stone, paving, wall, side, iron } as [r, g, b] (multiplies the picture) or a finished material. */
export function materials(kit, own = {}, patterns = Object.keys(PATTERNS)) {
  const make = (name, colour, map, bump, more = {}) => { if (own[name]?.isMaterial) return own[name]; const m = new THREE.MeshStandardMaterial({ name: 'stairs_' + name, color: new THREE.Color(...own[name] ?? colour), vertexColors: true, roughness: .85, map: map && picture(map, true), normalMap: bump ? picture(bump) : null, ...more }); Object.assign(m.defines, kit.defines); return m; };
  const C = '/parts/calcada_square/tex/kerb_color.webp', N = '/parts/calcada_square/tex/kerb_normal.webp', iron = make('iron', [.020, .026, .023], null, null, { roughness: .55, metalness: .2 }), change = (m, code, key) => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', code + '\n#include <alphatest_fragment>'); }; m.customProgramCacheKey = () => key; return m; };
  const colour = own.iron?.isMaterial ? own.iron.color.toArray() : own.iron ?? [.020, .026, .023], veil = (name, map) => { const m = make(name, colour, null, null, { map, transparent: true, depthWrite: false, side: THREE.DoubleSide, roughness: .7 }); m.color.setRGB(...colour); return m; }, fades = (name, map) => change(veil(name, map), `diffuseColor.a = ${lean('diffuseColor.a', name === 'veil' ? .55 : .85)} * smoothstep(${(SWAP - .5).toFixed(1)}, ${(SWAP + .5).toFixed(1)}, length(vViewPosition));`, name === 'veil' ? 'stairs_veil' : 'stairs_lace');
  return { stone: own.stone?.isMaterial ? own.stone : change(make('stone', [1, .97, .90], C, N), CALM, 'stairs_stone'), iron, side: own.side?.isMaterial ? own.side : change(make('side', [.88, .84, .76], C, N), CALM, 'stairs_side'), wall: own.wall?.isMaterial ? own.wall : change(make('wall', [.90, .86, .77], C, N), COURSES, 'stairs_wall'), paving: make('paving_calcada', [1, 1, 1], '/parts/ground/tex/pale_c.webp', '/parts/ground/tex/pale_n.webp'),
    bar: change(Object.assign(make('bar', colour, null, null, { roughness: .55, metalness: .2 })), `if (length(vViewPosition) > ${(SWAP + .5).toFixed(1)}) discard;`, 'stairs_bar'), veil: fades('veil', drawn('veil', 32, 4, bar)), ...Object.fromEntries(patterns.map(p => ['lace_' + p, fades('lace_' + p, drawn('lace_' + p, 192, 256, inked(p)))])) };
}
const SIZE = { stone: 2.4, side: 2.4, wall: 2.4, paving: 3 };      // metres of one picture; veil and lace count in rounds

/** Meshes of a finished piece: one for each material, x east, y up, z south as in the walk */
export function meshes(piece, mats) {
  return Object.entries(piece.parts).filter(([, p]) => p.idx.length).map(([name, p]) => {
    const g = new THREE.BufferGeometry(), k = 1 / (SIZE[name] ?? 1), flip = a => { const o = new Float32Array(a.length); for (let i = 0; i < a.length; i += 3) { o[i] = a[i]; o[i + 1] = a[i + 2]; o[i + 2] = -a[i + 1]; } return o; }; g.setAttribute('position', new THREE.BufferAttribute(flip(p.pos), 3)); g.setAttribute('normal', new THREE.BufferAttribute(flip(p.nor), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(p.uv, v => v * k), 2)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(p.col), 3)); g.setIndex(p.idx);
    const o = new THREE.Mesh(g, mats[name]); o.name = 'stairs_' + name; o.castShadow = !/veil|lace/.test(name); o.receiveShadow = true; o.matrixAutoUpdate = false; return o; });
}
const forms = new Map(), ROOM = 6, SEEN = SWAP + .5 + ROOM * .87;      // metres: rounds in one block of ROOM are one draw, shown while any of it can be nearer than the change-over to the picture
/** The solid iron of patterns, as copies of one round */
export function copies(list, mat) {
  const boxes = new Map(); for (const c of list) { const k = [c.pattern, ...c.o.map(v => Math.floor(v / ROOM))].join(); boxes.has(k) ? boxes.get(k).push(c) : boxes.set(k, [c]); }
  return [...boxes.values()].map(B => { const { pattern } = B[0], p = PATTERNS[pattern]; let g = forms.get(pattern); if (!g) { const s = solid(pattern); g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', s.pos, 3], ['normal', s.nor, 3], ['uv', s.uv, 2], ['color', s.col, 3]]) g.setAttribute(k, new THREE.BufferAttribute(new Float32Array(a), n)); g.setIndex(s.idx); forms.set(pattern, g); }
    const lod = new THREE.LOD(), m = new THREE.InstancedMesh(g, mat, B.length), o = [0, 1, 2].map(k => B.reduce((s, c) => s + c.o[k], 0) / B.length), M = new THREE.Matrix4(); lod.position.set(o[0], o[2], -o[1]); m.name = 'stairs_' + pattern; m.castShadow = m.receiveShadow = true;
    B.forEach((c, i) => { const l = Math.hypot(c.x[0], c.x[1]), e = [c.x[0] / l, c.x[1] / l]; m.setMatrixAt(i, M.set(c.x[0] / p.w, 0, e[1], c.o[0] - o[0], c.x[2] / p.w, c.h / p.h, 0, c.o[2] - o[2], -c.x[1] / p.w, 0, e[0], o[1] - c.o[1], 0, 0, 0, 1)); }); m.computeBoundingSphere(); lod.addLevel(m, 0).addLevel(new THREE.Object3D(), SEEN); return lod; });
}
/** One call for a place: pieces = [flight(...), terrace(...), railing(...)]. Returns { group, walls, ground, over(floor), clear(root, only), dispose() } */
export function addStairs(scene, kit, pieces, own) {
  const all = join(pieces), mats = materials(kit, own, [...new Set(Object.keys(all.parts).filter(k => k.startsWith('lace_')).map(k => k.slice(5)))]), group = new THREE.Group(), ground = walker(all.floors); group.name = 'stairs'; group.add(...meshes(all, mats), ...copies(all.copies, mats.bar)); scene.add(group);
  return { group, walls: all.walls, ground, over: floor => over(ground, floor), clear: (root, only) => clear(root, only, all.floors), dispose() { group.removeFromParent(); group.traverse(o => o.isInstancedMesh ? o.dispose() : o.geometry?.dispose()); for (const [k, m] of Object.entries(mats)) if (!own?.[k]?.isMaterial) m.dispose(); } };
}
/** The place's own ground with the stairs in it. A floor more than 1.8 m above the steps is a bridge and keeps its right. */
export const over = (stairs, floor) => (x, y, top = Infinity) => { const s = stairs(x, y, top), f = floor(x, y, top); return s && !(f && f.z > s.z + 1.8) ? s : f ?? s; };

/** Cuts the ground along the edges of the stairs, so that no paving swells through the steps and no ragged edge is left. root: your model; only: names of the ground's materials. Returns how many triangles were touched. */
export function clear(root, only, floors) {
  root.updateMatrixWorld(true); const Q = floors.map(f => [f.ar, f.br, f.bl, f.al]), box = Q.map(q => [Math.min(...q.map(p => p[0])), Math.max(...q.map(p => p[0])), Math.min(...q.map(p => p[1])), Math.max(...q.map(p => p[1]))]), heights = floors.map(f => [Math.min(f.z0, f.z1) - 1.5, Math.max(f.z0, f.z1) + 1.8]); let touched = 0;
  root.traverse(o => {
    if (!o.isMesh || !only.test(o.material.name)) return; if (o.isInstancedMesh) throw new Error(`stairs: ${o.name} is instanced ground, it cannot be cut`); const g = o.geometry, names = Object.keys(g.attributes), P = g.attributes.position, I = g.index, n = I ? I.count : P.count, v = new THREE.Vector3(), keep = [], extra = []; let hit = 0;
    const corner = i => { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); return { x: v.x, y: -v.z, z: v.y, a: names.map(k => { const A = g.attributes[k]; return Array.from({ length: A.itemSize }, (_, c) => A.getComponent(i, c)); }) }; }, between = (p, q, t) => ({ x: p.x + (q.x - p.x) * t, y: p.y + (q.y - p.y) * t, z: p.z + (q.z - p.z) * t, a: p.a.map((s, k) => s.map((w, c) => w + (q.a[k][c] - w) * t)) });
    for (let i = 0; i < n; i += 3) {
      const id = [0, 1, 2].map(k => I ? I.getX(i + k) : i + k), T = id.map(corner), x0 = Math.min(...T.map(p => p.x)), x1 = Math.max(...T.map(p => p.x)), y0 = Math.min(...T.map(p => p.y)), y1 = Math.max(...T.map(p => p.y)), z = (T[0].z + T[1].z + T[2].z) / 3; let left = [T], cut = false;
      Q.forEach((q, j) => { const b = box[j]; if (x1 <= b[0] || x0 >= b[1] || y1 <= b[2] || y0 >= b[3] || z < heights[j][0] || z > heights[j][1]) return; const next = [];
        for (const poly of left) { let rest = poly; const off = []; for (let e = 0; e < 4 && rest.length; e++) { const [ax, ay] = q[e], [bx, by] = q[(e + 1) % 4], l = Math.hypot(bx - ax, by - ay) || 1, side = p => ((bx - ax) * (p.y - ay) - (by - ay) * (p.x - ax)) / l, inn = [], out = []; rest.forEach((p, k) => { const r = rest[(k + 1) % rest.length], s = side(p), t = side(r); (s > 0 ? inn : out).push(p); if (s > 0 !== t > 0) { const m = between(p, r, s / (s - t)); inn.push(m); out.push(m); } }); if (out.length > 2) off.push(out); rest = inn.length > 2 ? inn : []; }
          if (Math.abs(rest.reduce((a, p, k) => { const r = rest[(k + 1) % rest.length]; return a + p.x * r.y - r.x * p.y; }, 0)) > 2e-4) { cut = true; next.push(...off); } else next.push(poly); } left = next; });
      if (!cut) keep.push(...id); else { hit++; for (const poly of left) for (let k = 2; k < poly.length; k++) extra.push(poly[0], poly[k - 1], poly[k]); }
    }
    if (!hit) return; touched += hit; const h = new THREE.BufferGeometry(); names.forEach((k, c) => { const A = g.attributes[k], out = new Float32Array((keep.length + extra.length) * A.itemSize); let w = 0; for (const i of keep) for (let s = 0; s < A.itemSize; s++) out[w++] = A.getComponent(i, s); for (const p of extra) for (const s of p.a[c]) out[w++] = s; h.setAttribute(k, new THREE.BufferAttribute(out, A.itemSize)); }); h.name = g.name; o.geometry = h; g.dispose();
  });
  return touched;
}
