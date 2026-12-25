// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What stands along a kerb, many copies in few draws: six kinds of cars, a van, three two-wheelers, signs, bollards, street name plates. Used through kerb.js.
// The six cars are ONE file, the finished hatchback of parts/vehicles, bent into other proportions while it loads (KINDS): nothing more to download, all share their surfaces.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const s = (a, b, v) => { const t = Math.min(1, Math.max(0, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
// metres. base: between the axles; front, tail: longer overhangs; high: roof; hood: bonnet; lift: body off the ground; wheel: larger wheels; back: roof runs so much further back; screen: windscreen further forward; deck: boot of a saloon; scale: everything, wheels too; share: how often
export const KINDS = {
  hatch: { share: 22, long: 4.05, wide: 1.73 },
  city: { base: -.20, front: -.10, tail: -.12, high: .06, scale: .96, share: 22, long: 3.48, wide: 1.66 },
  estate: { base: .12, front: .04, tail: .32, back: .16, share: 9, long: 4.53, wide: 1.73 },
  suv: { base: .06, tail: .08, high: .13, hood: .06, lift: .06, wheel: 1.08, back: .10, scale: 1.05, clad: true, share: 20, long: 4.41, wide: 1.82 },
  saloon: { base: .10, front: .06, tail: .34, deck: true, high: -.03, share: 19, long: 4.55, wide: 1.73 },
  mpv: { base: .14, front: -.06, tail: .14, high: .20, back: .20, screen: .26, share: 8, long: 4.27, wide: 1.73 },
};
// [x, h, t]: side, height, metres backwards from the middle between the axles (as in hatch.py). Round the wheel arches (t 0.9 to 1.6, h below 0.7) nothing is stretched
export function bend(k, x, h, t) {
  const f = k.scale ?? 1, axle = Math.sign(t) * 1.255;
  if (x * x > .3 && Math.hypot(t - axle, h - .308) < .332) { const w = k.wheel ?? 1; return [x * f, h * w * f, (axle * (1 + (k.base ?? 0) / 2.51) + (t - axle) * w) * f]; }      // the wheel itself stays on the ground
  const up = s(.93, 1.02, h), roof = s(1.0, 1.42, h), low = (k.tail ?? 0) * s(1.585, 1.645, t);
  let q = t + (k.base ?? 0) * (s(-.72, .72, t) - .5) - (k.front ?? 0) * s(-1.56, -1.95, t) * (1 - up);
  q += k.deck ? low * (1 - s(.985, 1.045, h)) - .10 * roof * s(.7, 1.5, t) : low * (1 - up) + up * ((k.tail ?? 0) * s(1.10, 1.56, t) + (k.back ?? 0) * roof * s(.8, 1.5, t));
  q -= (k.screen ?? 0) * roof * s(.35, -.55, t);
  const hood = (k.hood ?? 0) * s(.62, .86, h) * s(-.3, -1.0, t), g = h + (k.high ?? 0) * s(.95, 1.45, h) + hood * (1 - up) + (k.lift ?? 0);
  return [x * f, g * f, q * f];
}
function shaped(k, g) {      // glTF: x, height, forwards (= -t)
  const p = g.attributes.position, n = g.attributes.normal, P = new Float32Array(3 * p.count), N = new Float32Array(3 * p.count), e = .002;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), h = p.getY(i), t = -p.getZ(i), a = bend(k, x, h, t), b = bend(k, x, h + e, t), c = bend(k, x, h, t + e), f = k.scale ?? 1;
    P[3 * i] = a[0]; P[3 * i + 1] = a[1]; P[3 * i + 2] = -a[2];
    const hh = (b[1] - a[1]) / e, th = (b[2] - a[2]) / e, ht = (c[1] - a[1]) / e, tt = (c[2] - a[2]) / e, nh = n.getY(i), nt = -n.getZ(i), D = hh * tt - th * ht, u = n.getX(i) / f, v = (tt * nh - th * nt) / D, w = (hh * nt - ht * nh) / D, l = Math.hypot(u, v, w) || 1;      // inverse transposed
    N[3 * i] = u / l; N[3 * i + 1] = v / l; N[3 * i + 2] = -w / l;
  }
  return new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(P, 3)).setAttribute('normal', new THREE.BufferAttribute(N, 3)).setAttribute('uv', g.attributes.uv).setIndex(g.index);
}

export const PAINT = { white: [1.25, 1.24, 1.2], silver: [1, 1, 1], grey: [.28, .29, .3], dark: [.12, .125, .135], black: [.05, .05, .055], blue: [.07, .13, .3], red: [.5, .045, .04], green: [.10, .15, .12] };
const NOSE = { near: 9, middle: 40, end: 260 }, FULL = 2, PLAIN = 5;      // a car is drawn in full, simpler, simplest up to so many metres; at most two in full and three simpler: 24, 7 and 1.5 thousand triangles
const BIKE = { near: 7, middle: 25, end: 130 }, POST = { near: 22, end: 170 };

// Paint: dust and splashes by height, different on each copy; dark plastic round the wheels of the suv; the plain plate of the simpler levels. home: where the point sat on the unbent car, w: 1 dark plastic, 2 plate
const dusty = m => { const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => key + 'kerb'; m.onBeforeCompile = (S, r) => {
  was.call(m, S, r); const put = (part, at, text) => { if (!S[part].includes(at)) throw new Error('kerb cars: three.js changed its shader: ' + at); S[part] = S[part].replace(at, text); };
  put('vertexShader', '#include <common>', '#include <common>\nattribute vec4 home; varying vec4 vHome; varying float vOwn;');
  put('vertexShader', '#include <begin_vertex>', '#include <begin_vertex>\nvHome = home; vOwn = 0.;\n#ifdef USE_INSTANCING\nvOwn = fract(sin(dot(instanceMatrix[3].xz, vec2(12.9898, 78.233))) * 43758.5453);\n#endif');
  put('fragmentShader', '#include <common>', `#include <common>
varying vec4 vHome; varying float vOwn;
float kerbDice(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
float kerbCloud(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(mix(kerbDice(i), kerbDice(i + vec3(1, 0, 0)), f.x), mix(kerbDice(i + vec3(0, 1, 0)), kerbDice(i + vec3(1, 1, 0)), f.x), f.y), mix(mix(kerbDice(i + vec3(0, 0, 1)), kerbDice(i + vec3(1, 0, 1)), f.x), mix(kerbDice(i + vec3(0, 1, 1)), kerbDice(i + 1.), f.x), f.y), f.z); }
float kerbDust, kerbDark, kerbPlate, kerbFlat = 0.;`);
  put('fragmentShader', '#include <color_fragment>', `#include <color_fragment>
  { vec3 q = vHome.xyz; float r = length(vec2(abs(q.z) - 1.255, q.y - .308)), n = kerbCloud(q * vec3(5., 9., 5.) + vOwn * 40.), m = kerbCloud(q * vec3(28., 9., 28.) + vOwn * 9.);
    #if defined( USE_COLOR ) || defined( USE_INSTANCING_COLOR ) || defined( USE_COLOR_ALPHA )
    kerbFlat = max(step(1.05, vColor.g), step(vColor.g * 4., vColor.r));      // white and red are plain paint, the others metallic
    #endif
    kerbPlate = step(1.5, vHome.w); kerbDark = (1. - kerbPlate) * step(.5, vHome.w) * max(step(r, .405), step(q.y, .315));
    kerbDust = (1. - kerbPlate) * (.25 + .9 * vOwn) * clamp(.55 * smoothstep(.62, .18, q.y + .16 * n) * (.6 + .6 * m) + .5 * smoothstep(.62, .36, r) * smoothstep(.75, .3, q.y) * m + .07 * n * smoothstep(.55, 1.1, q.y), 0., .8);
    diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.022, .022, .023), kerbDark); 
    if (kerbPlate > .5) {      // blue strip and six pairs of even strokes, no letters: the same near and far
      vec2 u = vec2(q.z > 0. ? .26 + q.x : .26 - q.x, q.y - (q.z > 0. ? .535 : .465)), w = fwidth(u) + 1e-5; float ink = 0.;
      for (int i = 0; i < 12; i++) { float at = .092 + .1445 * float(i / 4) + .052 * float((i / 2) % 2) + .022 * float(i % 2); ink += clamp((.0045 - abs(u.x - at)) / w.x + .5, 0., 1.) * min(1., .009 / w.x); }
      ink *= clamp((.031 - abs(u.y)) / w.y + .5, 0., 1.); diffuseColor.rgb = mix(vec3(.62, .62, .58), vec3(.03), min(ink, 1.)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.02, .06, .32), clamp((.042 - u.x) / w.x + .5, 0., 1.)); } diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.27, .235, .19), kerbDust); }`);
  put('fragmentShader', '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = mix(roughnessFactor, .8, max(kerbDust, max(kerbDark, kerbPlate)));');
  put('fragmentShader', '#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor *= 1. - max(kerbDust, max(kerbDark, max(kerbPlate, kerbFlat)));');
  if (S.fragmentShader.includes('#include <lights_physical_fragment>')) put('fragmentShader', '#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= 1. - max(kerbDust, max(kerbDark, kerbPlate));\n#endif');
}; };
// What a car mirrors: the page's picture of the sky knows no houses, white cars came out of it. Only what looks up finds sky. open: 0 in a lane 11 m wide (as parts/sapateiros_south/cars.js), 1 on a wide avenue
const mirrored = (m, open) => { const was = m.onBeforeCompile, key = m.customProgramCacheKey(), f = v => v.toFixed(3); m.customProgramCacheKey = () => `${key}kerb sky ${f(open)}`; m.onBeforeCompile = (S, r) => { was.call(m, S, r); const at = '#include <lights_fragment_maps>'; if (!S.fragmentShader.includes(at)) throw new Error('kerb cars: three.js changed its shader');
  S.fragmentShader = S.fragmentShader.replace(at, `${at}
  { float up = smoothstep(${f(-.1 - .1 * open)}, ${f(1 - .45 * open)}, inverseTransformDirection(reflect(-geometryViewDir, geometryNormal), viewMatrix).y); vec3 k = vec3(mix(${f(.13 + .05 * open)}, ${f(.5 + .6 * open)}, up * up)); const vec3 grey = vec3(.2126, .7152, .0722);
    radiance = mix(vec3(dot(radiance, grey)), radiance, ${f(.4 + .3 * open)}) * k;
    #ifdef USE_CLEARCOAT
      clearcoatRadiance = mix(vec3(dot(clearcoatRadiance, grey)), clearcoatRadiance, ${f(.4 + .3 * open)}) * k;
    #endif
  }`); }; };

const plain = (a, n) => { const v = new Float32Array(a.count * n); for (let i = 0; i < a.count; i++) for (let c = 0; c < n; c++) v[n * i + c] = a.getComponent(i, c); return new THREE.BufferAttribute(v, n); };
const baked = (o, keep = ['position', 'normal', 'uv']) => { const g = new THREE.BufferGeometry(); for (const k of keep) { const a = o.geometry.attributes[k]; if (a) g.setAttribute(k, plain(a, k === 'color' ? 3 : a.itemSize)); } g.setIndex(new THREE.BufferAttribute(Uint32Array.from(o.geometry.index.array), 1)); return g.applyMatrix4(o.matrixWorld); };
const NAMES = /^(sign_[a-z_]+?|bollard|wheelie|litter|scooter|vespa|moto)(_mid|_far)?(?=(_\d+)?$)/;
const LEVEL = /_([012])(?:_\d+)?$/, levelOf = o => { let q = o; while (q && !LEVEL.test(q.name)) q = q.parent; if (!q) throw new Error(`kerb cars: ${o.name} has no level`); return +LEVEL.exec(q.name)[1]; };
const SAME = { lamp_day: 'lamp_head', lamp_reverse: 'lamp_head', lamp_brake: 'lamp_tail' };      // unlit they look alike: fewer draws

// Street name plates in the Lisbon way, white stone with black letters (as details.name_plate of parts/props): one shape for all of them. names: [{ at: [x, y, z] middle on the wall, face: [nx, ny] out of the wall, text: 'RUA DO|SALITRE' }]
export function plates(names, letters) {
  const P = [], N = [], T = [], C = [], I = [], white = [.66, .64, .59], [bu, bv] = letters.blank;
  for (const { at: [x, y, z], face, text } of names) {
    const l = Math.hypot(...face), n = [face[0] / l, 0, -face[1] / l], e = [-face[1] / l, 0, -face[0] / l], em = .1, rows = text.toUpperCase().split('|'), wide = c => c === ' ' ? .28 : (letters[c] ?? letters.A)[0] + .03, W = rows.map(q => [...q].reduce((a, c) => a + wide(c), 0)), w = Math.max(...W) * em + .1, rh = 1.2 * em, h = rh * rows.length + .05, D = .022;      // e: to the right of who reads it
    for (const c of rows.join('')) if (c !== ' ' && !letters[c]) throw new Error(`kerb: no letter ${c} in ${text}`);
    const quad = (Q, m, uv, tone = 1) => { const k = P.length / 3; Q.forEach(([a, b, d], i) => { P.push(x + e[0] * a + n[0] * d, z + b, -y + e[2] * a + n[2] * d); N.push(...m); T.push(...uv[i]); C.push(...white.map(v => v * tone)); }); I.push(k, k + 1, k + 2, k, k + 2, k + 3); }, none = Array(4).fill([bu, bv]), front = (a, b, c, d, uv = none) => quad([[a, b, D], [c, b, D], [c, d, D], [a, d, D]], n, uv);
    front(-w / 2, -h / 2, w / 2, -h / 2 + .025); front(-w / 2, h / 2 - .025, w / 2, h / 2);
    rows.forEach((q, i) => { const v = h / 2 - .025 - rh * (i + 1); let u = -W[i] * em / 2; front(-w / 2, v, u, v + rh); for (const c of q) { const a = wide(c) * em, L = letters[c]; if (L) { const g = .00075, [, u0, u1, v0, v1] = L; front(u, v, u + a, v + rh, [[u0 - g, v0], [u1 + g, v0], [u1 + g, v1], [u0 - g, v1]]); } else front(u, v, u + a, v + rh); u += a; } front(u, v, w / 2, v + rh); });
    const E = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]], up = [0, 1, 0], neg = v => v.map(q => -q); [neg(up), e, up, neg(e)].forEach((m, i) => { const [a, b] = E[i], [c, d] = E[(i + 1) % 4]; quad([[a, b, 0], [c, d, 0], [c, d, D], [a, b, D]], m, none, .8); });
  }
  return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)).setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)).setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)).setAttribute('color', new THREE.Float32BufferAttribute(C, 3)).setIndex(I);
}

/** things: [{ kind, home: Matrix4, tint: [r, g, b] }]. Returns { root, update(eye), free() }; the caller adds root and gives it to kit.drop */
export async function standing(kit, things, { open = .6, names = [] } = {}) {
  const models = new Map(), of = k => things.filter(t => t.kind === k), add = (into, kind, level, geometry, material, tinted) => {
    const mine = of(kind), m = new THREE.InstancedMesh(geometry, material, mine.length); m.name = `kerb_${kind}_${level}_${material.name}`; m.count = 1; m.instanceMatrix.array.fill(0);      // one copy of size 0 until update(): with none the graphics card would prepare nothing
    if (tinted) mine.forEach((t, i) => m.setColorAt(i, new THREE.Color().setRGB(...t.tint)));
    if (!models.has(kind)) models.set(kind, [[], [], []]); models.get(kind)[level].push(m); into.add(m); };
  const cars = things.filter(t => t.kind in KINDS || t.kind === 'van'), kinds = new Set(things.map(t => t.kind)), rest = [...kinds].filter(k => !(k in KINDS) && k !== 'van');
  const glossy = g => { for (const m of new Set(g)) { if (m.name === 'paint' || m.name === 'van_paint') { dusty(m); m.normalMap = null;  /* the glitter: app/shaders.js makes roughness of it before its strength counts, dark paint in the sun came out as grain */ } mirrored(m, open); if (m.name === 'glass') { m.ior = 1.5; m.opacity = .87; } if (/glass/.test(m.name)) Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }); m.needsUpdate = true; } };      // glass mirrors at full strength: parts/vehicles/NOTES.md
  const flagged = (g, w, at) => { const h = new Float32Array(4 * g.attributes.position.count); for (let i = 0; i < h.length / 4; i++) { for (let c = 0; c < 3; c++) h[4 * i + c] = at.getComponent(i, c); h[4 * i + 3] = w; } return g.setAttribute('home', new THREE.BufferAttribute(h, 4)); };
  // wheels, body and lamps of one level joined by surface, once for all kinds
  const sorted = (g, van) => { const out = [new Map(), new Map(), new Map()], looks = new Map(); g.updateMatrixWorld(true); g.traverse(o => { if (o.isMesh && !looks.has(o.material.name)) looks.set(o.material.name, o.material); });
    g.traverse(o => { if (!o.isMesh) return; const l = levelOf(o), into = SAME[o.material.name] ?? o.material.name, plate = into === 'plate', to = plate ? 'paint' : into, b = baked(o); if (!out[l].has(to)) out[l].set(to, []); if (to === 'paint' || to === 'van_paint') flagged(b, plate ? 2 : 0, b.attributes.position); out[l].get(to).push(b); });
    glossy([...looks.values()]); g.clear(); return out.map(m => [...m].map(([name, list]) => [looks.get(name), list.length > 1 ? mergeGeometries(list) : list[0]])); };
  const carDress = g => { const parts = sorted(g); for (const kind of Object.keys(KINDS)) if (kinds.has(kind)) parts.forEach((list, l) => list.forEach(([m, b]) => {
    const w = shaped(KINDS[kind], b); if (b.attributes.home) { const h = b.attributes.home.clone(); if (KINDS[kind].clad) for (let i = 0; i < h.count; i++) if (h.getW(i) < .5) h.setW(i, 1); w.setAttribute('home', h); } add(g, kind, l, w, m, m.name === 'paint'); })); };
  const vanDress = g => { sorted(g).forEach((list, l) => list.forEach(([m, b]) => add(g, 'van', l, b, m, m.name === 'van_paint'))); };
  const thingDress = g => { g.updateMatrixWorld(true); const all = []; g.traverse(o => { if (o.isMesh) all.push(o); }); const node = new Map(all.map(o => { let q = o; while (q.parent && q.parent !== g && !NAMES.test(q.name)) q = q.parent; return [o, NAMES.exec(q.name)?.[0]]; })); g.clear();
    for (const kind of rest) ['', '_mid', '_far'].forEach((tail, l) => { const mine = all.filter(o => node.get(o) === kind + tail); if (!mine.length) { if (!l) throw new Error('kerb: no ' + kind); return; } for (const o of mine) add(g, kind, l, baked(o, ['position', 'normal', 'uv', 'color']), o.material, /scooter|vespa|moto|bollard/.test(kind)); });
    if (names.length) { const m = new THREE.Mesh(plates(names, letters), all.find(o => o.material.name === 'props_detail').material); m.name = 'kerb_names'; g.add(m); } };
  const letters = names.length ? await (await fetch(new URL('./letters.json', import.meta.url))).json() : null;
  // the dark patch under a car: in the shade nothing else ties it to the road
  const n = 32, dark = new Uint8Array(4 * n * n); for (let i = 0; i < n * n; i++) { const u = Math.abs((i % n + .5) / n * 2 - 1), v = Math.abs((Math.floor(i / n) + .5) / n * 2 - 1), soft = t => s(0, 1, (1 - t) / .35); dark[4 * i + 3] = 190 * soft(u) * soft(v); }
  const map = new THREE.DataTexture(dark, n, n), low = things.filter(t => t.under); map.magFilter = map.minFilter = THREE.LinearFilter; map.needsUpdate = true;
  const under = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2).translate(0, .02, 0), new THREE.MeshBasicMaterial({ name: 'car_shade', map, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 }), Math.max(1, low.length)); under.name = 'kerb_shade'; under.instanceMatrix.array.fill(0);
  const files = await Promise.all([[Object.keys(KINDS).some(k => kinds.has(k)), 'vehicles/out/hatch.glb', carDress], [kinds.has('van'), 'vehicles/out/van.glb', vanDress], [rest.length + names.length, 'kerb/things.glb', thingDress]].filter(f => f[0]).map(([, f, dress]) => kit.load(f, { dress: g => { dress(g); if (dress !== thingDress && low.length && !under.parent) g.add(under); } })));
  const top = new THREE.Group(); top.name = 'kerb'; files.forEach(f => top.add(f));
  under.castShadow = false; for (const levels of models.values()) for (const list of levels) for (const m of list) m.castShadow = !m.material.transparent && !/lamp|plate|film/.test(m.material.name);
  const at = things.map(t => new THREE.Vector3().setFromMatrixPosition(t.home)), t4 = new THREE.Matrix4(), size = new THREE.Vector3(), index = new Map([...kinds].map(k => [k, things.flatMap((t, i) => t.kind === k ? [i] : [])])), carNo = things.flatMap((t, i) => cars.includes(t) ? [i] : []); let last = null, state = '';
  const update = eye => {
    if (last && last.distanceTo(eye) < 1) return false; last = eye.clone(); const far = at.map(p => p.distanceTo(eye)), rank = new Map(carNo.toSorted((a, b) => far[a] - far[b]).map((i, k) => [i, k]));
    const deal = things.map((t, i) => { const d = far[i], r = rank.get(i); if (r !== undefined) return d < NOSE.near && r < FULL ? 0 : d < NOSE.middle && r < PLAIN ? 1 : d < NOSE.end ? 2 : 3; const R = models.get(t.kind)[1].length ? BIKE : POST; return d < R.near ? 0 : R.middle && d < R.middle ? 1 : d < R.end ? 2 : 3; }), key = deal.join(''); if (key === state) return false; state = key;
    for (const [kind, levels] of models) levels.forEach((list, l) => { const mine = index.get(kind).filter(i => deal[i] === l); for (const m of list) { m.count = mine.length; m.visible = mine.length > 0; mine.forEach((i, k) => { m.setMatrixAt(k, things[i].home); if (m.instanceColor) m.instanceColor.setXYZ(k, ...things[i].tint); }); m.boundingSphere = m.boundingBox = null; m.instanceMatrix.needsUpdate = true; if (m.instanceColor) m.instanceColor.needsUpdate = true; } });
    under.count = 0; things.forEach((t, i) => { if (t.under && deal[i] < 3) under.setMatrixAt(under.count++, t4.copy(t.home).scale(size.set(t.under[0], 1, t.under[1]))); }); under.visible = under.count > 0; under.boundingSphere = null; under.instanceMatrix.needsUpdate = true; return true;
  };
  return { root: top, update, free: () => { for (const levels of models.values()) levels.flat().forEach(m => m.dispose()); under.dispose(); map.dispose(); } };
}
