// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Ground that looks used, for every place: import { lay } from '../ground/lay.js'; lay(floor, { outline, walls, posts });   How and why: parts/ground/NOTES.md
//   Shade grey instead of slate blue, broad patches and stains that never repeat, dirt and a dark joint where walls and posts meet the floor, dirt in the gutter. No triangles, no files, no draw calls: one small picture of distances, made here from the place's own lists and kerbs, and one of asphalt for the whole city. Asphalt gets its own stones, repairs, cracks and oil; the place's picture only gives its mean colour.
import * as THREE from 'three';

const REACH = 2, MOST = 2048, FLOOR = /sett|asphalt|calcada|kerb|lime|slab|polished|paving|pavement|floor_|^(field|ribbon|maze|ship)$|^carmo_(light|dark)$/i, SKIP = /paint|wline|white|glass|iron|metal|grass|lawn|soil|beach|water|shell|pit|rail|groove|lamp|mast|post|wood/i;      // REACH: metres the picture of distances knows; MOST: its longest side in points; never more than 1.5 million points, 6 MB

export function distances(outline, walls, posts, kerbs = [], most = MOST) {      // for every point of the place, 0 to REACH in 0 to 255: metres to the nearest foot of a wall or post (red) and to the nearest kerb's side (green), and that kerb's direction in 64 steps (blue)
  const xs = outline.map(p => p[0]), ys = outline.map(p => p[1]), x0 = Math.min(...xs) - 1, y0 = Math.min(...ys) - 1, wide = Math.max(...xs) + 1 - x0, deep = Math.max(...ys) + 1 - y0, m = Math.max(.2, wide / most, deep / most, Math.sqrt(wide * deep / 1.5e6)), w = Math.ceil(wide / m), h = Math.ceil(deep / m), d = new Uint8Array(4 * w * h).fill(255);
  const near = (c, ax, ay, bx, by, r, reach) => { const u = bx - ax, v = by - ay, l = u * u + v * v || 1, g = reach + r, way = Math.round((Math.atan2(v, u) / Math.PI + 1) * 64) % 64; for (let j = Math.max(0, Math.floor((Math.min(ay, by) - g - y0) / m)); j <= Math.min(h - 1, (Math.max(ay, by) + g - y0) / m); j++) for (let i = Math.max(0, Math.floor((Math.min(ax, bx) - g - x0) / m)); i <= Math.min(w - 1, (Math.max(ax, bx) + g - x0) / m); i++) { const x = x0 + (i + .5) * m, y = y0 + (j + .5) * m, t = Math.max(0, Math.min(1, ((x - ax) * u + (y - ay) * v) / l)), q = Math.max(0, Math.hypot(x - ax - t * u, y - ay - t * v) - r) / REACH * 255, k = 4 * (j * w + i); if (q < d[k + c]) { d[k + c] = q; if (c) d[k + 2] = way; } } };
  for (const q of walls) near(0, q.ax, q.ay, q.bx, q.by, 0, REACH); for (const q of posts) if (q.r < 1.5) near(0, q.x, q.y, q.x, q.y, q.r, REACH); for (const [ax, ay, bx, by] of kerbs) near(1, ax, ay, bx, by, 0, 1);
  return { d, w, h, box: [x0, y0, w * m, h * m] };
}

let grain; function* stones(n = 512) {      // asphalt from above, repeats without a seam. Red, 1 m wide: irregular stones of 5 to 10 mm in dark tar, 128 = the mean. Green, blue, 6 m wide: 0 to 6 cm to the nearest crack, plates of .2 m and of 2 m. Alpha: soft noise, 64 cells wide, for everything else
  const hash = (i, k) => { const v = Math.sin(i * 127.1 + k * 74.7) * 43758.5453; return v - Math.floor(v); }, d = new Uint8Array(4 * n * n).fill(255), v = new Float32Array(n * n); let sum = 0;
  const plates = function* (cells, seed, bend, put) { const c = new Float32Array(cells * cells * 4).map((_, i) => hash(i, seed)), T = 2 * Math.PI; for (let y = 0; y < n; y++) { yield; for (let x = 0; x < n; x++) { const X = x / n * T, Y = y / n * T, u = (x / n + bend * (Math.sin(7 * Y + 2 * X) + .6 * Math.sin(19 * Y - 5 * X) + .35 * Math.sin(43 * Y + 11 * X))) * cells, w = (y / n + bend * (Math.sin(6 * X + 1 + 3 * Y) + .6 * Math.sin(17 * X + 4 * Y) + .35 * Math.sin(41 * X - 13 * Y))) * cells, I = Math.floor(u), J = Math.floor(w); let a = 9, b = 9, k = 0, ax = 0, ay = 0, bx = 0, by = 0;
    for (let j = J - 1; j <= J + 1; j++) for (let i = I - 1; i <= I + 1; i++) { const m = 4 * ((j + cells) % cells * cells + (i + cells) % cells), qx = i + .1 + .8 * c[m] - u, qy = j + .1 + .8 * c[m + 1] - w, q = Math.hypot(qx, qy); if (q < a) { b = a; bx = ax; by = ay; a = q; ax = qx; ay = qy; k = m; } else if (q < b) { b = q; bx = qx; by = qy; } }
    put(y * n + x, (b * b - a * a) / 2 / Math.hypot(bx - ax, by - ay) / cells, c[k + 2]); } } };      // how far to the edge between the two nearest, in parts of the picture; the plate's own number
  yield* plates(130, 1, 0, (i, edge, who) => { sum += v[i] = Math.min(1, edge * 130 * 5) * (.35 + .5 * who + (who > .9 ? .6 : 0)); }); yield* plates(27, 2, .005, (i, edge) => { d[4 * i + 1] = Math.min(255, edge * 6 / .06 * 255); }); yield* plates(3, 3, .006, (i, edge) => { d[4 * i + 2] = Math.min(255, edge * 6 / .06 * 255); });
  v.forEach((q, i) => { d[4 * i] = Math.min(255, 128 * q / (sum / n / n) * .75 + 32); });
  const soft = t => t * t * (3 - 2 * t), at = (x, y) => hash((y % 64) * 64 + x % 64, 4); for (let y = 0; y < n; y++) { yield; for (let x = 0; x < n; x++) { const u = (x + .5) / n * 64, w = (y + .5) / n * 64, i = Math.floor(u), j = Math.floor(w), f = soft(u - i), g = soft(w - j); d[4 * (y * n + x) + 3] = 255 * ((at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g); } }
  return d;
}
export function grainOf(n) { const s = stones(n); let q; while (!(q = s.next()).done); return q.value; }
const keep = d => { grain = new THREE.DataTexture(d, 512, 512, THREE.RGBAFormat); Object.assign(grain, { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: true, anisotropy: 4, needsUpdate: true }); };      // one for the whole city
export async function asphalt(pause) { const s = stones(); let q; while (!(q = s.next()).done) await pause(); if (!grain) keep(q.value); }      // for the loading screen: the first street that came in walking stood still for it, 223 ms on Windows

export function kerbsOf(floor) {      // the upright sides of kerbs in the floor's own triangles, 3 to 25 cm high, as lines from above
  const out = [], seen = new Set(), p = [0, 1, 2].map(() => new THREE.Vector3()); floor.updateMatrixWorld(true);
  floor.traverse(o => { if (!o.isMesh || o.isInstancedMesh || !/kerb|stone|slab|mortar|sett|asphalt|calcada|lime|face|block|light|dark/i.test([o.material].flat()[0].name)) return; const P = o.geometry.attributes.position, I = o.geometry.index, n = I ? I.count : P.count;
    for (let i = 0; i < n; i += 3) { p.forEach((v, k) => v.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).applyMatrix4(o.matrixWorld)); const ys = p.map(v => v.y), high = Math.max(...ys) - Math.min(...ys); if (high < .03 || high > .25) continue; const [a, b, c] = p, flat = Math.abs((b.x - a.x) * (c.z - a.z) - (b.z - a.z) * (c.x - a.x)); let far = [a, b, 0]; for (const [q, r] of [[a, b], [b, c], [c, a]]) { const l = Math.hypot(q.x - r.x, q.z - r.z); if (l > far[2]) far = [q, r, l]; } if (far[2] < .05 || flat / far[2] > .3 * high) continue;      // seen from above it is a line
      const line = [far[0].x, -far[0].z, far[1].x, -far[1].z], key = line.map(v => Math.round(v * 10)).join(); if (!seen.has(key)) { seen.add(key); out.push(line); } } });
  return out;
}

const HEAD = /* glsl */`
uniform sampler2D groundFeet, groundGrain; uniform vec4 groundBox; uniform vec2 groundTurn; uniform float groundUse, groundFine; varying vec2 vGround;
float gHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float gNoise(vec2 p) { return textureLod(groundGrain, p / 64., 0.).a; }      // read, not calculated: about 24 of them for a point of asphalt
float gStain(vec2 p, float cell) { vec2 i = floor(p / cell), c = (i + .25 + .5 * vec2(gHash(i + 7.), gHash(i + 19.))) * cell; float r = cell * mix(.03, .22, pow(gHash(i + 31.), 4.)); return step(.45, gHash(i + 43.)) * (1. - smoothstep(r * .5, r, length(p - c) * (.75 + .5 * gNoise(p / (r + .02) * 1.3)))); }
vec3 gPatch(vec2 p, vec2 cell, vec2 least, vec2 most, float some, float px) { vec2 i = floor(p / cell), h = mix(least, most, vec2(gHash(i + 3.), gHash(i + 21.))) * cell, e = h - abs(p - (i + .5) * cell); float d = min(e.x, e.y) + .025 * (gNoise(p / .16) - .5), on = step(gHash(i + 71.), some); return on * vec3(smoothstep(0., .012 + px, d), (1. - smoothstep(.012, .018 + px, abs(d))) * min(1., .03 / max(px, 1e-4)), gHash(i + 47.)); }      // inside, tarred edge, which one
float gCrack(float d, float wide, float px) { return (1. - smoothstep(wide, wide + .004 + px, d * .06)) * min(1., 3. * wide / max(px, 1e-4)); }`;
const WEAR = /* glsl */`
{ vec2 p = vGround; float px = max(length(dFdx(p)), length(dFdy(p))), fine = 1. - smoothstep(.08, .4, px), calm = 1. - smoothstep(.04, .30, px); vec2 b = mat2(.80, .60, -.60, .80) * p; float broad = .5 + (gNoise(b / 7.3) - .5) * (.2 + .3 * calm) + (gNoise(b.yx / 2.7 + 40.) - .5) * .5 * calm, small = mix(.5, gNoise(p / .43 + 90.), fine);
  float tone = 1. + groundUse * (.34 * (broad - .5) + .16 * (small - .5));
  if (groundAsphalt) {
#ifdef USE_MAP
    diffuseColor.rgb *= texture2D(map, vMapUv, 9.).rgb / max(sampledDiffuseColor.rgb, vec3(.01));      // the picture's mean colour; its grain is drawn here, stone by stone
#endif
    vec2 s = mat2(groundTurn.x, -groundTurn.y, groundTurn.y, groundTurn.x) * p; float grit = 1. - smoothstep(.02, .08, px), old = smoothstep(.48, .80, gNoise(s / 6.7 + 50.) * .7 + gNoise(s / 1.3) * .3);
    vec3 mend = gPatch(s, vec2(9.1, 5.3), vec2(.10, .12), vec2(.40, .36), .45, px), pipe = gPatch(s + 60., vec2(31., 8.7), vec2(.15, .03), vec2(.45, .06), .5, px); if (pipe.x > mend.x) mend = pipe;
    tone *= 1. + grit * .62 * (texture2D(groundGrain, s).r * 1.992 - 1.) + .16 * (gNoise(s / .23 + 3.) - .5) * (1. - smoothstep(.06, .2, px));
    float lane = abs(fract(s.y / 3.3 + .02 * gNoise(s / 1.1)) - .5) * 3.3, worn = gNoise(s / 5.1 + 90.); vec4 net = texture2D(groundGrain, s / 6.);
    float crack = max(gCrack(net.b, .0025 + .0035 * worn, px) * smoothstep(.02, .10, old), gCrack(net.g, .0014, px) * smoothstep(.80, .97, worn) * .6);
    vec3 long_ = gPatch(s + 17., vec2(23., 4.7), vec2(.18, .30), vec2(.44, .47), .5, px);      // a whole lane laid anew, 8 to 20 m long, paler or darker
    float wheel = (1. - smoothstep(.12, .46, abs(lane - .9) + .22 * (gNoise(s / 1.9 + 21.) - .5))) * (.35 + .65 * gNoise(vec2(s.x / 11., s.y / 2.6) + 77.)) * (1. - smoothstep(.15, .6, px));      // where tyres run, 1.5 m apart
    crack *= 1. - .85 * long_.x; tone *= .93 * (1. + groundUse * long_.x * (long_.z > .5 ? .15 : -.17)) * (1. - .30 * groundUse * long_.y * (1. - mend.x)) * (1. + .17 * groundUse * wheel * (1. - .7 * mend.x));
    float oil = smoothstep(.52, .86, gNoise(s / .42 + 11.) * .62 + gNoise(s / .13 + 5.) * .38) * smoothstep(.55, .85, gNoise(s / 4.7 + 15.));      // drops where cars stand
    tone *= (1. - .41 * groundUse * crack * (1. - mend.x)) * (1. - groundUse * mend.x * (.38 * mend.z - .08)) * (1. - .45 * groundUse * mend.y) * (1. - .40 * groundUse * oil) * (1. - .20 * groundUse * (1. - smoothstep(.004, .006 + px, lane)) * min(1., .012 / max(px, 1e-4)) * smoothstep(.35, .6, gNoise(s / 7.7 + 33.)));
  }
  float spots = max(gStain(p, 1.7), gStain(p.yx + 11., 4.3)) * (.35 + .65 * gHash(floor(p / 1.7))); tone *= 1. - (groundAsphalt ? .08 : .30) * groundUse * spots;
  vec2 feet = texture2D(groundFeet, (p - groundBox.xy) / groundBox.zw).rg * ${REACH.toFixed(1)}; float d = feet.x, ragged = d + .30 * (mix(.5, gNoise(p / .21), fine) - .5) + .35 * (gNoise(p / 1.9 + 5.) - .5);
  float dirt = (1. - smoothstep(.02, .55, ragged)) * (.45 + .55 * gNoise(p / 3.1 + 60.)), joint = groundFine * (1. - smoothstep(.02, .05 + px, d));
  dirt = max(dirt, .75 * (1. - smoothstep(.03, .30, feet.y + .16 * (mix(.5, gNoise(p / .17 + 3.), fine) - .5) + .12 * (gNoise(p / 1.3 + 9.) - .5))) * (.4 + .6 * gNoise(p / 2.3 + 70.)));      // the gutter and the kerb's worn edge
  if (groundKerb && feet.y < .6) { float turn = floor(texelFetch(groundFeet, ivec2((p - groundBox.xy) / groundBox.zw * vec2(textureSize(groundFeet, 0))), 0).b * 255. + .5) / 64. * PI, q = dot(mod(p, 64.), vec2(cos(turn), sin(turn))) / 1.05, line = .5 - abs(fract(q) - .5);      // stones of about a metre: a joint of 8 mm, each stone its own tone
    tone *= (.92 + .16 * gHash(vec2(floor(q), turn))) * (1. - .5 * (1. - smoothstep(.004, .004 + px, line)) * min(1., .008 / max(px, 1e-4))); }
  diffuseColor.rgb *= tone * mix(vec3(1.), vec3(.58, .54, .47), dirt) * (1. - .55 * joint); }`;
const SHADE = /* glsl */`#include <lights_fragment_end>
{ float up = smoothstep(.3, .95, (vec4(normal, 0.) * viewMatrix).y); reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(1.13, .92, .63), up);  if (groundAsphalt) { reflectedLight.indirectSpecular *= mix(vec3(1.), vec3(1.07, .99, .88), up); reflectedLight.indirectDiffuse *= mix(1., 1.3, up); reflectedLight.indirectSpecular *= mix(1., 1.3, up); } }`;      // the shared light comes mostly from the side; numbers proven at Praça do Comércio against photos 268 and 1240

const put = (s, at, code) => { if (!s.includes(at)) throw new Error(`ground/lay.js: three.js changed, no ${at}`); return s.replace(at, code); };
// only the neutral grey in the shade, no wear, next to no cost: for a light floor.glb and streets without lay(). kit.load('x/floor.glb', { dress: g => shade(g) }). Never where the place corrects the blue itself
export function shade(floor, { only = FLOOR, skip = SKIP } = {}) {
  floor.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) { if (!only.test(m.name) || skip.test(m.name) || m.userData.laid) continue; m.userData.laid = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(), tar = /asphalt/i.test(m.name); m.customProgramCacheKey = () => `ground shade ${tar} ${key}`; m.needsUpdate = true;
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.fragmentShader = put(put(s.fragmentShader, '#include <common>', `#include <common>\n#define groundAsphalt ${tar}`), '#include <lights_fragment_end>', SHADE); }; } });
}

// use: how worn, 0 to 1.5. shade: false where the place already corrects it. only, skip: which materials are floor stone, by name
export function lay(floor, { outline, walls = [], posts = [], use = 1, shade = true, only = FLOOR, skip = SKIP }) {
  const { d, w, h, box } = distances(outline, walls, posts, kerbsOf(floor)), feet = new THREE.DataTexture(d, w, h, THREE.RGBAFormat); Object.assign(feet, { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, unpackAlignment: 1, needsUpdate: true });
  const [ax, ay, bx, by] = outline.reduce((best, a, i) => { const b = outline[(i + 1) % outline.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return l > best[4] ? [...a, ...b, l] : best; }, [0, 0, 1, 0, 0]), long = Math.hypot(bx - ax, by - ay), way = [(bx - ax) / long, (by - ay) / long], sharp = box[2] / w < .35;      // repairs lie along the place's longest side; distances coarser than 35 cm have no thin joint
  if (!grain) keep(grainOf());
  const mine = new Set(); floor.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (only.test(m.name) && !skip.test(m.name) && !m.userData.laid) mine.add(m); });
  const values = { groundUse: { value: +use.toFixed(2) }, groundFine: { value: sharp ? 1 : 0 }, groundTurn: { value: new THREE.Vector2(...way.map(v => +v.toFixed(5))) } };      // the place's own numbers are values, not source: all places share a few programs. Each used to have its own, about a second apiece for a graphics card on Windows
  for (const m of mine) { m.userData.laid = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `ground ${shade} ${/kerb/i.test(m.name)} ${/asphalt/i.test(m.name)} ${key}`; m.needsUpdate = true;      // kit.load has made the shader already
    m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.uniforms.groundFeet = { value: feet }; s.uniforms.groundGrain = { value: grain }; Object.assign(s.uniforms, values); s.uniforms.groundBox = { value: new THREE.Vector4(...box) };
      s.vertexShader = put(put(s.vertexShader, '#include <common>', '#include <common>\nvarying vec2 vGround;'), '#include <project_vertex>', '#include <project_vertex>\n{ vec4 g = modelMatrix * vec4(transformed, 1.); vGround = vec2(g.x, -g.z); }');
      s.fragmentShader = put(put(s.fragmentShader, '#include <common>', `#include <common>\n#define groundKerb ${/kerb/i.test(m.name)}\n#define groundAsphalt ${/asphalt/i.test(m.name)}${HEAD}`), '#include <map_fragment>', `#include <map_fragment>${WEAR}`); if (/asphalt/i.test(m.name)) s.fragmentShader = put(s.fragmentShader, '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(mix(nonPerturbedNormal, normal, .25));');      // the pictures' bumps look like leather close by
      if (shade) s.fragmentShader = put(s.fragmentShader, '#include <lights_fragment_end>', SHADE); }; }
  const [first] = mine; first?.addEventListener('dispose', () => feet.dispose()); return [...mine].map(m => m.name);
}
