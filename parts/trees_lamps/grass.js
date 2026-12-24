// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The shared grass of the kit: patches of colour from noise, blade detail and relief from a picture drawn here in code, standing blades near the visitor.
//   import { grass } from '../trees_lamps/grass.js';
//   const lawn = grass(mesh, { kind: 'mown', posts });   // your lawn mesh: its triangles are the ground; kind 'mown' | 'dry' | 'bank' | 'soil' (a planted bed's earth); posts: [[x, y, r]] metres of trunks and posts, long grass stands round them
//   scene.add(lawn);   lawn.userData.update(eye) each frame (eye: the true position your zone's update gets, not city.camera.position, which leans);   lawn.userData.dispose()
// Without a mesh of your own: grass(outline([[x, y], ...], z), ...). The mesh's material is replaced; the blades are one extra draw.
// Place the mesh before the call (tufts are kept in world metres) and add the tufts to a parent that is never moved. Looked at so far: 'mown' only.
import * as THREE from 'three';

export const KINDS = {      // yellow, bare: thresholds on the noise (share of dry patches mown 20 %, dry 75 %, bank 55 %; of earth 3, 12, 8 %); per: tufts a square metre; h: blade height in metres
  mown: { yellow: .634, bare: .815, per: 28, h: [.04, .085] }, dry: { yellow: .386, bare: .697, per: 22, h: [.05, .13] },
  bank: { yellow: .465, bare: .728, per: 16, h: [.10, .30] }, soil: { yellow: .37, bare: .237, per: 3, h: [.04, .14] },
};
const RADIUS = 8, FADE = 5.5, CELL = 2, MOST = 9000, BLADES = 13, INSET = .11, TILE = 1.1;      // INSET: the edge tufts stand this far in from the lawn's border, clear of the kerb

const random = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// one tile of turf seen from above, drawn blade by blade (TILE metres, wraps round): r, g of the normal's lean, b brightness (128 = the lawn's own)
export function turf(size = 512, strokes = 9000) {
  const rnd = random(11), high = new Float32Array(size * size), light = new Float32Array(size * size).fill(.55), wrap = v => (v % size + size) % size;
  for (let k = 0; k < strokes; k++) {
    const x = rnd() * size, y = rnd() * size, a = rnd() * 6.283, len = 7 + rnd() * 16, wide = 1.2 + rnd() * 1.6, top = k / strokes, bright = .65 + rnd() * .9, c = Math.cos(a), sn = Math.sin(a);      // later strokes lie on top
    for (let t = 0; t <= len; t++) {
      const f = t / len, w = wide * (1 - f * .8), h = top * .6 + f * .4;
      for (let o = -w; o <= w; o++) { const i = wrap(Math.round(y + sn * t + c * o)) * size + wrap(Math.round(x + c * t - sn * o)); if (h >= high[i]) { high[i] = h; light[i] = bright * (.6 + .65 * f); } }
    }
  }
  const mean = light.reduce((a, v) => a + v, 0) / light.length, data = new Uint8Array(size * size * 4), at = (x, y) => high[wrap(y) * size + wrap(x)], byte = v => Math.max(0, Math.min(255, Math.round(v)));
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) data.set([byte(128 + (at(x - 1, y) - at(x + 1, y)) * 300), byte(128 + (at(x, y - 1) - at(x, y + 1)) * 300), byte(128 * light[y * size + x] / mean), 255], 4 * (y * size + x));
  return data;
}
let picture = null;
function turfTexture() {
  if (picture) return picture;
  picture = new THREE.DataTexture(turf(), 512, 512); picture.wrapS = picture.wrapT = THREE.RepeatWrapping; picture.generateMipmaps = true; picture.minFilter = THREE.LinearMipmapLinearFilter; picture.magFilter = THREE.LinearFilter; picture.anisotropy = 8; picture.needsUpdate = true;
  return picture;
}

const LIFT = 'totalEmissiveRadiance += diffuseColor.rgb * .11;';      // the shade a little lighter; in the sun it hardly counts
const NOISE = /* glsl */`
float gh(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x); }
float gn(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(gh(i), gh(i + vec2(1, 0)), f.x), mix(gh(i + vec2(0, 1)), gh(i + vec2(1, 1)), f.x), f.y); }
vec3 grassColour(vec2 p, float yellow, float bare) {
  float big = .62 * gn(p * .11) + .38 * gn(p * .43 + 17.);      // patches of 9 m and 2 m
  vec3 c = mix(vec3(.088, .128, .040), vec3(.240, .200, .085), smoothstep(yellow - .05, yellow + .05, big + .14 * gn(p * 6. + 3.) - .07) * .85);
  c *= .78 + .44 * gn(p * 2.7 + 5.);
  float earth = .66 * gn(p * .8 + 31.) + .34 * gn(p * 3.9 + 7.);
  return mix(c, vec3(.155, .122, .070) * (.8 + .4 * gn(p * 11.)), .7 * smoothstep(bare - .05, bare + .09, earth + .09 * gn(p * 17.) - .045));      // worn, not a hole
}
`;

function ground(kind, was) {
  const k = KINDS[kind], { side, polygonOffset, polygonOffsetFactor, polygonOffsetUnits } = [was].flat()[0];      // the place's own way of laying the lawn stays
  const m = new THREE.MeshStandardMaterial({ roughness: .96, name: 'kit_' + kind, side, polygonOffset, polygonOffsetFactor, polygonOffsetUnits });
  m.onBeforeCompile = s => {
    s.uniforms.gTurf = { value: turfTexture() };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 gAt;').replace('#include <project_vertex>', '#include <project_vertex>\ngAt = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 gAt;\nuniform sampler2D gTurf;' + NOISE).replace('#include <color_fragment>', `#include <color_fragment>
      vec4 gA = texture2D(gTurf, gAt.xz / ${TILE.toFixed(2)}), gB = texture2D(gTurf, mat2(.80, .60, -.60, .80) * gAt.xz / ${(TILE * 1.73).toFixed(3)});      // twice, turned and larger: no repeat to see
      diffuseColor.rgb = grassColour(gAt.xz, ${k.yellow.toFixed(3)}, ${k.bare.toFixed(3)}) * (gA.b * gB.b * 4.016);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${LIFT}`)
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
      vec2 gLean = (gA.rg - .5) + mat2(.80, -.60, .60, .80) * (gB.rg - .5);
      normal = normalize(normal + mat3(viewMatrix) * vec3(gLean.x, 0., gLean.y) * .9);`);
  };
  m.customProgramCacheKey = () => 'kit_grass_' + kind;
  return m;
}

function blades(kind) {
  const k = KINDS[kind], m = new THREE.MeshStandardMaterial({ roughness: .8, side: THREE.DoubleSide, name: 'kit_blades_' + kind });
  m.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 gAt; varying float gUp, gOne; varying vec3 gFace;' + NOISE).replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 root = instanceMatrix[3].xyz; gAt = root.xz; gUp = position.y; gOne = gh(root.xz * 37.); gFace = normalize(mat3(instanceMatrix) * normal); transformed *= 1. - smoothstep(${FADE.toFixed(1)}, ${RADIUS.toFixed(1)}, distance(root.xz, cameraPosition.xz));`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 gAt; varying float gUp, gOne; varying vec3 gFace;' + NOISE)
      .replace('#include <color_fragment>', `#include <color_fragment>
      // each tuft its own brightness and yellowness (gOne), dark at the foot
      diffuseColor.rgb = grassColour(gAt, ${k.yellow.toFixed(3)}, 9.) * mix(vec3(1.), vec3(1.25, 1.1, .7), gOne * gOne) * (.75 + .5 * fract(gOne * 7.3)) * (.62 + 1.0 * gUp);`)
      .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>\n${LIFT}`)
      .replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(mat3(viewMatrix) * normalize(vec3(0., 1., 0.) + .45 * gFace * (gl_FrontFacing ? 1. : -1.)));');      // mostly lit as the ground, a little by its own side
  };
  m.customProgramCacheKey = () => 'kit_blades_' + kind;
  return m;
}

// one tuft, height 1, a patch about 0.18 m across at width 1: thin blades, each a triangle leaning its own way
export function tuft() {
  const P = [], rnd = random(3);
  for (let i = 0; i < BLADES; i++) {
    const a = i * 2.39996, far = Math.sqrt((i + .5) / BLADES) * .085, x = Math.cos(a) * far, z = Math.sin(a) * far, to = rnd() * 6.283, out = .012 + rnd() * .04, high = .55 + rnd() * .45, w = .0032 + rnd() * .0018, c = Math.cos(to), s = Math.sin(to);
    P.push(x - s * w, 0, z + c * w, x + s * w, 0, z - c * w, x + c * out, high, z + s * out);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return g;
}

const key = (x, z) => Math.floor(x / CELL) + ',' + Math.floor(z / CELL);

// the ground cut into pieces no longer than a cell, and its outer edge, by cell: nothing is sown until the visitor comes near
function plots(mesh) {
  const cells = new Map(), g = mesh.geometry, P = g.attributes.position, I = g.index, n = (I ? I.count : P.count) / 3, v = new THREE.Vector3();
  const cell = (x, z) => { const k = key(x, z); return cells.get(k) ?? cells.set(k, { tris: [], edges: [] }).get(k); };
  const flat = (a, b) => Math.hypot(b[0] - a[0], b[2] - a[2]), mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  const split = (a, b, c) => {      // halve the longest side until the piece is small
    const l = [flat(a, b), flat(b, c), flat(c, a)], m = Math.max(...l);
    if (m <= CELL) { cell((a[0] + b[0] + c[0]) / 3, (a[2] + b[2] + c[2]) / 3).tris.push(...a, ...b, ...c); return; }
    if (l[1] === m) [a, b, c] = [b, c, a]; else if (l[2] === m) [a, b, c] = [c, a, b];
    const h = mid(a, b); split(a, h, c); split(h, b, c);
  };
  const edges = new Map(), id = p => `${Math.round(p[0] * 50)},${Math.round(p[1] * 50)},${Math.round(p[2] * 50)}`;
  mesh.updateWorldMatrix(true, false);
  for (let t = 0; t < n; t++) {
    const q = [0, 1, 2].map(i => v.fromBufferAttribute(P, I ? I.getX(3 * t + i) : 3 * t + i).applyMatrix4(mesh.matrixWorld).toArray());
    const [ux, uy, uz] = [0, 1, 2].map(i => q[1][i] - q[0][i]), [wx, wy, wz] = [0, 1, 2].map(i => q[2][i] - q[0][i]);
    const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx, len = Math.hypot(nx, ny, nz);
    if (len < 2e-6 || Math.abs(ny) < .5 * len) continue;      // walls and kerb faces grow nothing
    split(...q);
    for (let i = 0; i < 3; i++) { const a = q[i], b = q[(i + 1) % 3], k = [id(a), id(b)].sort().join(); if (edges.has(k)) edges.delete(k); else edges.set(k, [a, b, q[(i + 2) % 3]]); }
  }
  for (const [a, b, third] of edges.values()) {      // an edge used once is the lawn's border
    const len = flat(a, b); if (len < 1e-3) continue;
    let ox = (b[2] - a[2]) / len, oz = -(b[0] - a[0]) / len; if ((third[0] - a[0]) * ox + (third[2] - a[2]) * oz > 0) { ox = -ox; oz = -oz; }
    const parts = Math.ceil(len / CELL), at = f => [0, 1, 2].map(i => a[i] + (b[i] - a[i]) * f);
    for (let i = 0; i < parts; i++) { const p = at(i / parts), r = at((i + 1) / parts), m = mid(p, r); cell(m[0], m[2]).edges.push([...p, ...r, ox, oz]); }
  }
  return cells;
}

// one cell's tufts, in world metres; a tuft reaches about INSET, so none stands nearer the border (nothing over a kerb); a taller, denser row just inside breaks the ruled line
const clear = (x, z, borders) => borders.every(([ax, , az, bx, , bz]) => { const ux = bx - ax, uz = bz - az, t = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz || 1))); return Math.hypot(x - ax - ux * t, z - az - uz * t) >= INSET - 1e-6; });
function sow({ tris, edges }, k, name, borders) {
  const [i, j] = name.split(',').map(Number), rnd = random(Math.imul(i, 73856093) ^ Math.imul(j, 19349663) ^ 7), out = [];
  const put = (x, y, z, size) => out.push(x, y, z, size, rnd() * 6.283), high = f => k.h[0] + (k.h[1] - k.h[0]) * f;
  for (let t = 0; t < tris.length; t += 9) {
    const [x, y, z, x1, y1, z1, x2, y2, z2] = tris.slice(t, t + 9), ux = x1 - x, uy = y1 - y, uz = z1 - z, wx = x2 - x, wy = y2 - y, wz = z2 - z;
    let count = Math.hypot(uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx) / 2 * k.per; count = Math.floor(count) + (rnd() < count % 1 ? 1 : 0);
    while (count--) { let a = rnd(), b = rnd(); if (a + b > 1) { a = 1 - a; b = 1 - b; } const px = x + ux * a + wx * b, pz = z + uz * a + wz * b, tall = high(rnd() ** 2); if (clear(px, pz, borders)) put(px, y + uy * a + wy * b, pz, tall); }
  }
  for (const [ax, ay, az, bx, by, bz, ox, oz] of edges) {
    const len = Math.hypot(bx - ax, bz - az);
    for (let s = rnd() * .05; s < len; s += .05 + rnd() * .05) { const f = s / len, o = -INSET - rnd() * .03, px = ax + (bx - ax) * f + ox * o, pz = az + (bz - az) * f + oz * o, tall = 1.8 * high(rnd()); if (clear(px, pz, borders)) put(px, ay + (by - ay) * f, pz, tall); }      // longer against the stone
  }
  return out;
}

// cells: the ground; sown: tufts made so far; at(name): a cell's tufts, sown on the first call
export function sower(mesh, kind) {
  const cells = plots(mesh), sown = new Map();
  const borders = name => { const [i, j] = name.split(',').map(Number), out = []; for (let a = -2; a <= 2; a++) for (let b = -2; b <= 2; b++) out.push(...cells.get(i + a + ',' + (j + b))?.edges ?? []); return out; };
  return { cells, sown, at: name => { let t = sown.get(name); if (!t && cells.has(name)) sown.set(name, t = sow(cells.get(name), KINDS[kind], name, borders(name))); return t; } };
}

// the cells round the eye, nearest first, so that the cap below only ever cuts the far, faded ones
const REACH = Math.ceil(RADIUS / CELL) + 1, AROUND = [];
for (let i = -REACH; i <= REACH; i++) for (let j = -REACH; j <= REACH; j++) AROUND.push([i, j]);
AROUND.sort((a, b) => a[0] ** 2 + a[1] ** 2 - b[0] ** 2 - b[1] ** 2);

export function grass(mesh, { kind = 'mown', posts = [] } = {}) {
  if (!KINDS[kind]) throw new Error(`grass: no kind "${kind}", there are ${Object.keys(KINDS)}`);
  const lawn = sower(mesh, kind), was = mesh.material, k = KINDS[kind], rnd = random(5), round = [];
  for (const [px, py, r] of posts) for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283 + rnd() * .2, d = r + .05 + rnd() * .12; round.push(px + Math.cos(a) * d, -py + Math.sin(a) * d, k.h[1] * (1 + rnd() * .7), rnd() * 6.283); }      // x, z (page axes), height, turn
  const heights = new Map();      // the ground height at a post, from the nearest tuft sown beside it
  mesh.material = ground(kind, was); mesh.receiveShadow = true;
  const tufts = new THREE.InstancedMesh(tuft(), blades(kind), MOST); tufts.name = 'kit_tufts'; tufts.count = 0; tufts.frustumCulled = false; tufts.receiveShadow = true; tufts.castShadow = false;
  const M = tufts.instanceMatrix.array; let at = null;
  const put = (n, x, y, z, h, a) => { const wide = .9 + .35 * Math.abs(Math.sin(a * 5)), c = Math.cos(a) * wide, s = Math.sin(a) * wide; M.set([c, 0, -s, 0, 0, h, 0, 0, s, 0, c, 0, x, y - .005, z, 1], 16 * n); };
  tufts.userData.update = eye => {
    if (at && Math.hypot(eye.x - at.x, eye.z - at.z) < .7 && Math.abs(eye.y - at.y) < 1) return false;
    at = eye.clone(); let n = 0; const cx = Math.floor(eye.x / CELL), cz = Math.floor(eye.z / CELL);
    for (const [i, j] of AROUND) {
      const list = lawn.at(cx + i + ',' + (cz + j)); if (!list) continue;
      for (let q = 0; q < list.length && n < MOST; q += 5) {
        const x = list[q], y = list[q + 1], z = list[q + 2], h = list[q + 3], a = list[q + 4];
        if (Math.hypot(x - eye.x, z - eye.z) > RADIUS || Math.abs(y - eye.y) > 30) continue;
        put(n++, x, y, z, h, a);
      }
    }
    for (let q = 0; q < round.length && n < MOST; q += 4) {
      const x = round[q], z = round[q + 1]; if (Math.hypot(x - eye.x, z - eye.z) > RADIUS) continue;
      let y = heights.get(q); if (y === undefined) { let best = .5; for (const di of [-1, 0, 1]) for (const dj of [-1, 0, 1]) { const l = lawn.at(Math.floor(x / CELL) + di + ',' + (Math.floor(z / CELL) + dj)); if (l) for (let t = 0; t < l.length; t += 5) { const d = Math.hypot(l[t] - x, l[t + 2] - z); if (d < best) { best = d; y = l[t + 1]; } } } if (y !== undefined) heights.set(q, y); }
      if (y !== undefined) put(n++, x, y, z, round[q + 2], round[q + 3]);
    }
    if (lawn.sown.size > 600) for (const name of lawn.sown.keys()) { const [i, j] = name.split(',').map(Number); if (Math.hypot(i - cx, j - cz) > 2 * REACH) lawn.sown.delete(name); }      // forget the far ones: they come back the same
    tufts.count = n; tufts.visible = n > 0; tufts.instanceMatrix.clearUpdateRanges(); tufts.instanceMatrix.addUpdateRange(0, 16 * n); tufts.instanceMatrix.needsUpdate = true; return true;
  };
  tufts.userData.dispose = () => { tufts.removeFromParent(); tufts.geometry.dispose(); tufts.material.dispose(); mesh.material.dispose(); mesh.material = was; tufts.dispose(); };
  return tufts;
}

// a lawn mesh from an outline in project metres (x east, y north) at height z, in the page's axes (y up, z south)
export function outline(points, z) {
  const flat = points.map(([x, y]) => new THREE.Vector2(x, y)), tris = THREE.ShapeUtils.triangulateShape(flat, []);
  const P = tris.flatMap(t => { const [a, b, c] = t.map(i => flat[i]), ccw = (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x) > 0; return (ccw ? [a, b, c] : [a, c, b]).flatMap(p => [p.x, z, -p.y]); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.computeVertexNormals(); return new THREE.Mesh(g);
}
