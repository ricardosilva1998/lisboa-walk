// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Wear for house walls: clouds in the paint, rain runs, soot, pits, hair cracks, damp foot. One small picture for the whole city, computed here (nothing to download), no extra draw. How to use it: NOTES.md
import * as THREE from 'three';
import { plan } from './ledges.js';
import { HELP, WALLS } from './formulas.js';

const N = 512, asked = new URLSearchParams(globalThis.location?.search), USUAL = false, off = asked.has('cleanwalls');      // ?cleanwalls: the whole layer off, for comparing
export const everywhere = !off && (USUAL || asked.has('wear'));      // ?wear: in every house row, to look at. A place that wants it for good says so itself: addRows(…, { wear: 1 }).

// ---------- the picture: r clouds, g streaks (long along v), b grain with pits, a hair cracks (1 = crack). Tiles in both directions; r and g are spread evenly over 0..1, so a threshold is a share of the wall
export function* paint(n = N) {      // gives way at every `yield`: in one go it would be a jerk of 0.1 s
  let s = 11; const rnd = () => (s = Math.imul(s ^ s >>> 15, s | 1), s ^= s + Math.imul(s ^ s >>> 7, s | 61), ((s ^ s >>> 14) >>> 0) / 4294967296);
  const f = t => t * t * (3 - 2 * t);
  const mix = function* (list) { const out = new Float32Array(n * n); for (const [cu, cv, k] of list) { const g = Float32Array.from({ length: cu * cv }, rnd);      // cu x cv random values, smooth between them
    for (let j = 0; j < n; j++) { const v = j * cv / n, b = Math.floor(v), q = f(v - b), b0 = b % cv * cu, b1 = (b + 1) % cv * cu; for (let i = 0; i < n; i++) { const u = i * cu / n, a = Math.floor(u), p = f(u - a), a0 = a % cu, a1 = (a + 1) % cu; out[i + n * j] += k * ((g[a0 + b0] * (1 - p) + g[a1 + b0] * p) * (1 - q) + (g[a0 + b1] * (1 - p) + g[a1 + b1] * p) * q); } if (j % 32 === 31) yield; } } return out; };
  const even = function* (a) { const h = new Uint32Array(4096), M = a.length, S = M >> 3; let lo = 1e9, hi = -1e9; for (let i = 0; i < M; i++) { if (a[i] < lo) lo = a[i]; if (a[i] > hi) hi = a[i]; } yield; const k = 4095 / (hi - lo); for (let i = 0; i < M; i++) { h[(a[i] - lo) * k | 0]++; if (i % S === S - 1) yield; } for (let i = 1; i < 4096; i++) h[i] += h[i - 1]; for (let i = 0; i < M; i++) { a[i] = h[(a[i] - lo) * k | 0] / M; if (i % S === S - 1) yield; } return a; };
  const cloud = (yield* even(yield* mix([[4, 4, .5], [8, 8, .5], [16, 16, .34], [32, 32, .22], [64, 64, .15], [128, 128, .10]]))), run = (yield* even(yield* mix([[24, 2, .35], [56, 3, .45], [128, 5, .40], [256, 11, .16]]))), pits = (yield* even(yield* mix([[48, 48, .6], [128, 128, .5]]))), grain = yield* mix([[256, 256, .5], [128, 128, .5]]), ridge = yield* mix([[5, 5, .6], [11, 11, .3], [31, 31, .12], [90, 90, .04]]);
  const out = new Uint8Array(4 * n * n); yield;
  for (let i = 0; i < n * n; i++) { const pit = Math.max(0, pits[i] - .97) / .03; out[4 * i] = 255 * cloud[i]; out[4 * i + 1] = 255 * run[i]; out[4 * i + 2] = 255 * Math.min(1, Math.max(0, .5 + .5 * (grain[i] - .5) - .5 * Math.min(1, 2 * pit))); out[4 * i + 3] = 255 * Math.max(0, 1 - Math.abs(ridge[i] - .53) / .0035); if (i % 16384 === 16383) yield; }
  return out;
}
const slowly = (work, then) => { const step = () => { const t0 = performance.now(); let s; do s = work.next(); while (!s.done && performance.now() - t0 < 2); if (s.done) then?.(s.value); else setTimeout(step, 14); }; setTimeout(step); };      // 2 ms at a time, a frame between: nobody walking notices
let made; const picture = () => made ??= (() => { const all = new Uint8Array(4 * N * N); for (let i = 0; i < all.length; i++) all[i] = i % 4 === 3 ? 0 : 128;      // even grey until it is ready, after about a second
  const t = new THREE.DataTexture(all, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true;
  slowly(paint(), v => { all.set(v); t.needsUpdate = true; }); return t; })();

// w: place in the city, n: which way the wall faces (world), soil: 0..1 how much dirt gathers here (below ledges, at the foot), much: 0 restored .. 1 usual .. 1.6 neglected, kind: 1 stone, 2 plaster, 6 tiles
const GLSL = /* glsl */`
uniform sampler2D wearPic; uniform float wearMuch;
vec3 worn(vec3 w, vec3 n, float soil, float much, int kind, float calm, inout float rough) {      // calm: 1 = no runs, for faces a hand high
  vec2 p = abs(n.x) > abs(n.z) ? vec2(w.z, w.y) : vec2(w.x, w.y); if (abs(n.y) > .7) p = w.xz;
  float broad = texture2D(wearPic, p / 13.7 + .31).r, mid = texture2D(wearPic, mat2(.8, .6, -.6, .8) * p / 4.3).r, run = texture2D(wearPic, vec2((p.x + .05 * (mid - .5)) / 3.1, p.y / 11. + broad * .3)).g; run = mix(run, .5, calm); vec4 fine = texture2D(wearPic, mat2(.6, -.8, .8, .6) * p / 1.27);
  float cloud = .55 * broad + .45 * mid, pit = clamp(1. - 2.2 * fine.b, 0., 1.); vec3 c = vec3(1.);
  if (kind == 1) {      // limestone: brown washed down, grey growth, a few pits. The largest difference between our streets and the photos (Fanqueiros 13, 24, 28)
    float near_ = fine.r, dirty = smoothstep(.05, .5, soil); c *= 1. + much * (.10 * (mid - .5) + .14 * (near_ - .5) + .14 * (fine.b - .5)); c *= mix(vec3(1.), vec3(.74, .635, .50), min(.9, much * (.38 + .75 * dirty) * smoothstep(.36, .90, mid * .45 + run * .30 + near_ * .25)));
    c *= mix(vec3(1.), vec3(.52, .49, .445), min(.85, much * .62 * dirty * smoothstep(.42, .92, .45 * (1. - mid) + .30 * (1. - near_) + .25 * broad))); c *= 1. - .4 * min(1., much) * pit;      // grey only where the mask says dirt: joints, ledges, foot
  } else {      // paint: faded here, washed grey there, a hair crack where it is old; tiles greyed in broad bands
    c *= 1. + much * ((kind == 6 ? .20 : .34) * (cloud - .5) + .10 * (fine.b - .5)); c *= mix(vec3(1.), vec3(.80, .765, .70), min(.9, much * .65 * smoothstep(.45, .92, .7 * broad + .3 * run)));
    if (kind == 2) c *= 1. - .40 * min(1., much) * fine.a * smoothstep(.62, .74, mid); else c *= mix(vec3(1.), vec3(.72, .68, .58), min(.9, much * (.35 + .5 * smoothstep(.35, .9, .25 * run + .3 * mid + .45 * broad))));
  }
  float where = soil + .275 * mid + .165 * run + .11 * broad - .38 + .10 * (fine.b - .5);      // the mask says roughly where, clouds and runs move its edge: no straight ends
  float black = min(.85, smoothstep(0., .8, where) * smoothstep(0., .12, soil) * (.75 + .35 * run) * min(much, 1.25));
  c *= mix(vec3(1.), vec3(.43, .375, .30), black); if (n.y > .6) c *= 1. - .35 * much * mid;
  rough = min(1., rough + .15 * black + .10 * much * (mid - .5)); return c;
}`;
const hooked = (m, key, change) => { const was = m.onBeforeCompile, k = m.customProgramCacheKey.bind(m); m.onBeforeCompile = function (s, r) { was.call(this, s, r); s.uniforms.wearPic = { value: picture() }; s.uniforms.wearMuch = m.userData.wearMuch; change(s); }; m.customProgramCacheKey = () => k() + key; m.needsUpdate = true; return m; };
const swap = (s, a, b) => { if (!s.includes(a)) throw new Error('parts/walls/wear.js: the shader has changed, not found: ' + a); return s.replace(a, b); };

// A. The wall material and the shared pieces of city/look.js (Rua Augusta and all house rows of parts/chiado/rows.js). The house's own painted dirt says where, this says how
// much: a number, or { much, peel, scrawl }: how much plaster has come off (0 to 1), how many of the 2.3 m wide pieces of the foot carry an invented scribble (0 to 1)
export function wearHouse(m, much = 1) {
  const { much: k = much, peel = 0, scrawl = 0 } = typeof much === 'object' ? much : {}, f = v => Number(v).toFixed(2), old = peel || scrawl;
  if (off || !k) return m; m.userData.wearMuch = { value: k };
  return hooked(m, 'worn' + (old ? f(peel) + '/' + f(scrawl) : ''), s => { s.fragmentShader = swap(swap(s.fragmentShader, '#include <common>', '#include <common>\n' + GLSL + (old ? `vec4 pic(vec2 p) { return texture2D(wearPic, p); }\n${HELP}${WALLS}` : '')), 'float shade = clamp(vCol.a, 0., 1.);', (old ? /* glsl */`
#ifdef FACADE
  if (way < .5 && layer == 2 && abs(inverseTransformDirection(normalize(vNormal), viewMatrix).y) < .6) { vec2 q = vUv2 * wall.xy, w = fwidth(q); float e = .6 * max(w.x, w.y) + 1e-5, up = q.y; q.x += 17.3 * wall.x; vec3 c = diffuseColor.rgb;
    ${peel ? `c = sPlaster(c, q, up, 99., e, vec4(${f(peel)}, .25, .8, .9), mix(c, vec3(.50, .44, .38), .55), vec3(.30, .25, .20));` : ''} ${scrawl ? `if (up < 2.6) c = sScrawl(c, q, up, 99., e, vec4(${f(scrawl)}, 0., 0., 0.), vec3(1.), vec3(0.));` : ''} diffuseColor.rgb = c; }
#endif
  ` : '') + /* glsl */`if (way < .5 && (layer == 1 || layer == 2 || layer == 6)) { vec3 face = inverseTransformDirection(normalize(vNormal), viewMatrix); float soil = 0., much_ = wearMuch, calm = 0.;
#ifdef FACADE
    vec2 wp = vUv2 * wall.xy; soil = clamp(1.5 - 1.7 * texture2D(dirt, vUv2).g, 0., 1.) * (1. - smoothstep(.5, .7, abs(face.y)));
    soil *= mix(1., mix(.3, 1.1, smoothstep(.38, .62, textureLod(wearPic, vec2(wp.x / 11. + wall.x * .37, floor(wp.y / 3.) * .31), 2.).r)), smoothstep(1., 1.6, wp.y));      // soot below ledges is deep here and gone there; the foot stays
    if (layer == 1 && (wall.z < .5 || wp.y > wall.w)) { calm = .9; much_ *= .6; soil *= .45; }      // frames and ledges
    else if (layer == 1) {      // the blocks of city/look.js, the same sums: every block one tone, pale to ochre; dirt in the joints and at chipped edges (photos 13, 24, 28)
      float row = floor((wp.y - .55) / .51), long_ = .85 + .6 * fract(sin(row * 41.3 + wall.x) * 951.7), u = wp.x / long_ + fract(sin(row * 17.9 + wall.x) * 417.3), h = fract(sin(dot(vec2(floor(u), row), vec2(12.99, 78.23)) + wall.x) * 43758.5), h2 = fract(h * 57.31), px = max(fwidth(wp.x), fwidth(wp.y));
      vec2 at = vec2(vW.x + vW.z, vW.y);      // place in the street, not on the wall: wall.x stands still on the side faces of a pillar and the dirt would run across as a ring
      float e = min(abs(fract(u + .5) - .5) * long_ * 1.6, abs(fract((wp.y - .55) / .51 + .5) - .5) * .51), chip = texture2D(wearPic, at / 1.3).r, edge = smoothstep(.045, 0., e + .09 * (chip - .35)) * smoothstep(.40, .62, textureLod(wearPic, at / 2.7 + .17, 1.).r) * (1. - smoothstep(.03, .12, px));      // broken: some joints stay clean
      diffuseColor.rgb *= mix(vec3(1.), vec3(.93, .78, .56), min(.9, much_ * .75 * smoothstep(.30, .95, h2))) * (1. - .16 * min(1.2, much_) * fract(h * 91.7)); diffuseColor.rgb *= 1. - .30 * min(1.2, much_) * edge; soil = max(soil, .18 * edge); }
#else
    much_ *= mix(.3, 1.6, smoothstep(.25, .75, textureLod(wearPic, vec2((vW.x + vW.z) / 190., .37), 1.).r));      // shortcut: these copies do not know their house, so the strength changes every 10 to 20 m; give them the house's number when rows.js passes it on
    if (face.y < -.5) { soil = .95; if (layer == 2) much_ = max(much_, 1.); } else if (layer == 1) { calm = .85; soil = vLow < .001 ? .06 + .5 * smoothstep(-.07, -.2, vLow) : .3; }      // copies have no mask. Balcony slabs (20 cm, all below their own zero) darken to the lower edge; their undersides are plaster and sooty on every house (photos 13, 24)
#endif
#ifdef FACADE
    if (layer == 6) {      // tiles come off in groups, where the wall is bad; a few were replaced by ones that do not quite match
      vec2 id = floor(vUv2 * wall.xy / .14); float seen = 1. - smoothstep(.3, 1., max(fwidth(vUv2.x) * wall.x, fwidth(vUv2.y) * wall.y) / .14), h = fract(sin(dot(id, vec2(39.35, 11.14)) + wall.x) * 24634.6), bad = textureLod(wearPic, id * .14 / 7.3 + wall.x * .37, 3.).r;
      if (h < .22 * wearMuch * smoothstep(.86, .97, bad)) { vec2 in_ = fract(wp / .14); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.30, .27, .23) * (.8 + 2. * h) * (.8 + .4 * texture2D(wearPic, wp / .6).b) * (1. - .45 * max(smoothstep(.78, .98, in_.y), smoothstep(.18, .02, in_.x))), seen); roughnessFactor = mix(roughnessFactor, .95, seen); }
      else if (h > .985) diffuseColor.rgb *= mix(vec3(1.), vec3(1.06, 1., .84), seen); }
#endif
    diffuseColor.rgb *= worn(vW, face, soil, much_, layer, calm, roughnessFactor); }
  float shade = clamp(vCol.a, 0., 1.);`);
    s.fragmentShader = swap(s.fragmentShader, '#include <common>', '#include <common>\nvarying float vLow;'); s.vertexShader = swap(swap(s.vertexShader, '#include <common>', '#include <common>\nvarying float vLow;'), '#include <begin_vertex>', '#include <begin_vertex>\n vLow = position.z;'); });
}

// B. Any other wall with pictures of its own (GLB). ground: height of the pavement, or [z, slope east, slope north] of a plane through 0, 0; true metres. kind: 'stone', 'plaster', 'tiles'. calm: 0 to 1, how much of the rain streaks goes: on a large bare wall of one colour they read as corrugated iron (Calçada do Duque). under: picture of ledges.js
export function wear(m, { much = 1, kind = 'plaster', ground = 0, under = null, calm = 0 } = {}) {
  if (off || m.userData.wearMuch) return m; m.userData.wearMuch = { value: much }; const f = v => Number(v).toFixed(7), [g0, gx, gy] = Array.isArray(ground) ? ground : [ground, 0, 0], K = { stone: 1, plaster: 2, tiles: 6 }[kind];
  if (!K) throw new Error(`wear: no kind "${kind}"`);
  const text = `{ vec3 face = inverseTransformDirection(normalize(vNormal), viewMatrix); float foot = vWear.y - (${f(g0)} + ${f(gx)} * vWear.x - ${f(gy)} * vWear.z);
    float soil = max(.75 * smoothstep(1.1, 0., foot + .5 * texture2D(wearPic, vec2(vWear.x + vWear.z) * .11).r), ${under ? `max(${K === 1 ? '.3' : '0.'}, .95 * texture2D(wearUnder, vWearAt).r)` : '0.'}); diffuseColor.rgb *= worn(vWear, face, soil, wearMuch, ${K}, ${calm ? f(calm) : '0.'}, roughnessFactor); }`, more = under ? 'varying vec2 vWearAt; ' : '';
  return hooked(m, 'wear' + text, s => { if (under) s.uniforms.wearUnder = { value: under };
    s.vertexShader = swap(swap(s.vertexShader, '#include <common>', `#include <common>\nvarying vec3 vWear; ${more && more + 'attribute vec2 wearAt;'}`), '#include <project_vertex>', `#include <project_vertex>\n{ vec4 q = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n q = instanceMatrix * q;\n#endif\n vWear = (modelMatrix * q).xyz; ${under ? 'vWearAt = wearAt;' : ''} }`);
    s.fragmentShader = swap(swap(s.fragmentShader, '#include <common>', `#include <common>\nvarying vec3 vWear; ${more && more + 'uniform sampler2D wearUnder;'}\n` + GLSL), '#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + text); });
}

// C. The gables of painted houses (paintMesh() of parts/chiado/rows.js): a house whose front nobody sees stays painted even close by, and its gable was one flat colour over the worn walls round it. Bare wall there: the lowest cell of the picture. gableDown: metres below the verge
export function wearGables(m) {
  if (off) return m; m.userData.wearMuch = { value: 1 };
  return hooked(m, 'gables', s => {
    s.vertexShader = swap(swap(s.vertexShader, '#include <common>', '#include <common>\nattribute float gableDown; varying vec4 vGable;'), '#include <project_vertex>', '#include <project_vertex>\n vGable = vec4((modelMatrix * vec4(transformed, 1.)).xyz, gableDown);');
    s.fragmentShader = swap(swap(s.fragmentShader, '#include <common>', `#include <common>\nvarying vec4 vGable;\n${GLSL}vec4 pic(vec2 p) { return texture2D(wearPic, p); }\n${HELP}${WALLS}`), '#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
    if (vMapUv.y < .05) { vec3 face = inverseTransformDirection(normalize(vNormal), viewMatrix); if (abs(face.y) < .6) { vec2 p = vec2(dot(vGable.xz, normalize(vec2(-face.z, face.x))), vGable.y), w = fwidth(p); float e = .6 * max(w.x, w.y) + 1e-5; vec3 c = diffuseColor.rgb * vec3(1.45, 1.30, 1.28);      // lighter, or with the dirt on it the gable is an olive patch in the shade
      c = sPlaster(c, p, 99., vGable.w, e, vec4(.42, .22, 1., .8), vec3(.485, .423, .314), vec3(.205, .168, .124)); c = sRuns(c, p, 99., vGable.w, e, vec4(0., .55, 0., 0.), 0.); diffuseColor.rgb = c * worn(vGable.xyz, face, 0., wearMuch, 2, .7, roughnessFactor); } }`);
  });
}

// A whole model, before the graphics card gets it: kit.load(path, { dress: g => wearModel(g, o => options of wear() for this mesh, or nothing) }). Runs start by themselves below its sills, hoods, balconies and cornices
export function wearModel(root, pick, { reach } = {}) {
  if (off) return; const picked = []; root.traverse(o => { const how = o.isMesh && !o.isInstancedMesh && pick(o); if (how) picked.push([o, how]); }); if (!picked.length) return;
  const { map, fill } = plan(root, picked.map(([o]) => o), { reach }), own = new Map(), mine = new Set(picked.map(([o]) => o)), shared = new Set(); root.traverse(o => { if (o.isMesh && !mine.has(o)) shared.add(o.material); });
  for (const [o, how] of picked) { const k = o.material.uuid + JSON.stringify(how); if (!own.has(k)) { own.set(k, wear(shared.has(o.material) ? o.material.clone() : o.material, { ...how, under: map })); shared.add(o.material); } o.material = own.get(k); }      // a material that other meshes use too stays clean there
  slowly(fill());
}
