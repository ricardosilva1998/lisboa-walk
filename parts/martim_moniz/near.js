// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Martim Moniz in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   addMartimMoniz(scene, kit)   at once: light.glb (floor that carries the walking, buildings in plain colours), house rows from afar, trees and shrubs as plain crowns, the pines on the hill. full(): part.glb, houses of parts/chiado/rows.js, plants.glb
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { sideWalls } from '../holes/side.js';
import { addStairs, edge } from '../stairs/stairs.js';
const json = async p => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); }, KIND = /^martim_floor_(asphalt|sett|calcada|loose|grass|steps)/;
const TREE = { near: [0, 32], mid: [32, 90], far: [90, 1e9] }, REACH = { nettle: TREE, park: TREE, pale: TREE, shrub: { near: [0, 11], mid: [11, 42], far: [42, 1e9] }, bed: { near: [0, 14], mid: [14, 75] } }, STEP = 4;      // metres: from where to where a plant is shown with every leaf, plainer, as a picture; looked at again after a walk of STEP

// Still water of the channel and the star pool. The walk's own water mirrors one basin, Rossio's; here what lies round the water is known, so the mirrored ray is followed by hand: the wall fountain with its helmets, the steel plates over the star, a dark line of trees, the sky.
const WAVES = /* glsl */`
  uniform float mmTime;
  vec3 mmAt() { return ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz; }
  vec3 mmWave(vec3 p, out float lost) { vec2 q = p.xz + .22 * sin(p.zx * 1.1 + vec2(0., 1.7) + mmTime * .13), g = vec2(0.), sx = dFdx(p.xz), sy = dFdy(p.xz); lost = 0.;
    for (int i = 0; i < 9; i++) { float f = float(i), k = 3.1 * pow(1.42, f), a = f * 2.399; vec2 d = vec2(cos(a), sin(a)); float amp = .016 * (.4 + .6 * sin(dot(q, d.yx) * k * .21 + f)), seen = 1. - smoothstep(.7, 2.4, k * max(abs(dot(d, sx)), abs(dot(d, sy)))); g += d * amp * seen * cos(dot(d, q) * k - mmTime * sqrt(9.81 * k) + f * 1.9); lost += amp * amp * (1. - seen); }
    return normalize(vec3(-g.x, 1., -g.y)); }`,
  MIRROR = /* glsl */`{
  vec3 P = mmAt(), V = normalize(P - cameraPosition); float lost; vec3 N = mmWave(P, lost); if (dot(vec2(P.x - 285., -P.z - 94.95), vec2(.6401, .7683)) >= 60.) N = normalize(N + vec3(0., 1.2, 0.));
  vec2 q = vec2(P.x - 285., -P.z - 94.95), sv = vec2(dot(q, vec2(.6401, .7683)), dot(q, vec2(-.7683, .6401)));
  vec3 own = max(diffuseColor.rgb, vec3(1e-3)), sky = reflectedLight.indirectDiffuse / own, sun = reflectedLight.directDiffuse / own, all = vec3(0.); bool channel = sv.x < 60.; float soft = .012 + .8 * sqrt(lost);
  for (int k = 0; k < 12; k++) {      // twelve rays a little apart, wider where the waves are finer than a pixel: what is mirrored runs together at its edges, as on real ripples
  float turn = float(k) * 2.399; vec3 seen = radiance, R = reflect(V, normalize(N + soft * sqrt((float(k) + .5) / 12.) * vec3(cos(turn), 0., sin(turn)))); R.y = abs(R.y) + .004; vec2 d2 = vec2(R.x, -R.z), d = vec2(dot(d2, vec2(.6401, .7683)), dot(d2, vec2(-.7683, .6401)));
  float az = atan(d.y, d.x), trees = .15 + .035 * sin(az * 9.) + .025 * sin(az * 23. + 1.) + .012 * sin(az * 61.);      // tops of the crowns round the square, as a slope
  seen = mix(vec3(.030, .038, .016) * (sky + .35 * sun), seen, smoothstep(trees - .02, trees + .02, R.y / length(R.xz)));
  if (channel) { float t = ((sv.x < 17.9 ? 17.9 : 19.05) - sv.x) / d.x, v = sv.y + d.y * t, h = P.y + R.y * t; bool wall = v > -15.8 && v < -2.8 || v > .9 && v < 5.85 || v > 8.9 && v < 21.2;
    if (sv.x > 17.8 && sv.x < 19.15) t = -1.; float cone = abs(fract(v / .62) - .5) * .62 + max(0., h - 5.7) * .2;
    if (t > 0. && wall) { vec3 stone = mix(vec3(.38, .31, .24), vec3(.18, .15, .12), .5 + .5 * sin(v * 3.1 + sin(h * 9.))) * (sky + (sv.x < 17.9 ? .8 : .1) * sun); if (h < 5.42) seen = stone * smoothstep(3.6, 4.05, h); else if (h < 6.15 && cone < .15) seen = vec3(.22, .19, .14) * (sky + .7 * sun); } }
  else { float up_ = R.y / length(R.xz), row = fract(az * 2.6 + .35), side = step(.22, d.y / length(d)) * step(.16, row);      // the white blocks behind the trees on the north-west side (135)
    if (up_ > trees && up_ < side * .40) seen = vec3(.52, .51, .48) * (sky + .55 * sun) * (up_ > .37 ? 1. : 1. - .72 * step(.42, fract(up_ * 21.)) * step(.45, fract(row * 9.)));
    vec2 c = sv - vec2(146.5, 2.6); float t = (7.9 - P.y) / R.y; c += d * t; float a = atan(c.y, c.x); if (length(c) < 4.6 + 2.6 * cos(a * 8.)) seen = vec3(.05, .045, .035) * sky; }
  all += min(seen, vec3(4.)); }
  vec3 body = channel ? vec3(.018, .030, .024) : mix(vec3(.046, .098, .080), vec3(.036, .080, .068), .5 + .5 * sin(P.x * .7 + sin(P.z * .9))); body *= sky + .6 * sun;
  float up = clamp(dot(-V, N), 0., 1.), F = channel ? .03 + .90 * pow(1. - up, 4.) : .03 + .46 * pow(1. - up, 3.5); vec3 glint = vec3(0.);
  #if NUM_DIR_LIGHTS > 0
  { vec3 L = (vec4(directionalLights[0].direction, 0.) * viewMatrix).xyz, H = normalize(L - V); float c = max(dot(N, H), 0.), s2 = .0011 + 1.5 * lost, D = exp(-(1. - c * c) / (c * c * 2. * s2)) * min(1., .0022 / s2); glint = (channel ? 2.2 : .5) * D * sun; }      // the sun lies on the waves in soft connected streaks
  #endif
  outgoingLight = body * (1. - F) + all / 12. * F + glint; diffuseColor.a = channel ? mix(.90, 1., F) : mix(.74, 1., min(1., F * 1.4)); }
`;
function water(m) {
  if (m.userData.mm) return; m.userData.mm = true; m.roughness = .04; m.metalness = 0; const time = { value: 0 }, was = m.onBeforeCompile, key = m.customProgramCacheKey?.();
  m.onBeforeCompile = (s, r) => { was?.call(m, s, r); s.uniforms.mmTime = time; const f = s.fragmentShader; s.fragmentShader = f.replace('void main() {', WAVES + '\nvoid main() {').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n{ float l; normal = normalize((viewMatrix * vec4(mmWave(mmAt(), l), 0.)).xyz); }').replace('#include <opaque_fragment>', MIRROR + '#include <opaque_fragment>'); };
  m.customProgramCacheKey = () => 'martim water' + key; m.needsUpdate = true; return () => { time.value = performance.now() / 1000 % 3600; };
}

// Thirty years of feet and weather on the ground, drawn in the shader: it costs no file size and never repeats. The paving stays pale (136, 138, 141): faint grime in patches of several metres, cleaner lines where people cross the square, each slab nearly the same tone, gum, small spots; repairs in the asphalt; road paint worn through (photos 136, 138, 272).
const GROUND = { slab: 'SLAB', slabf: 'SLAB', calcada: 'PAVE', calcadac: 'PAVE', kerb: 'PAVE', lioz: 'PAVE', concrete: 'PAVE', tread: 'PAVE', riser: 'PAVE', sett: 'SETT', asphalt: 'ROAD', white: 'PAINT' }, OWN = /^(kerb|lioz|concrete|tread|riser|white)$/;      // OWN: buildings use the same material, so the ground takes a copy
// Where wheels run over the zebra crossings (data/osm.json: the crossing nodes that ground.py paints): x, y, direction of driving, and in LANES where a lane's middle lies beside the street line.
const ZEBRA = [[406.8,252.4,.411,.912,1],[372.7,265.2,.998,-.06,2],[336.5,103.7,.618,.787,3],[465.4,197.2,.311,.95,2],[443.2,217.2,-.491,-.871,2],[393.8,261.2,-.77,-.638,1],[398.4,243.6,-.77,.638,2],[395.2,246.2,-.776,.631,2],[296.2,31.7,.348,.937,2],[239.6,81.1,.4,-.917,2],[287.9,45.4,.978,-.21,2],[291.7,46,.988,.156,2],[285.9,152.8,-.63,-.777,2],[226.5,83.2,-.674,-.738,2],[384.5,161.2,.611,.792,2],[445,208.8,.765,-.644,2],[335.9,214.7,-.65,-.76,2]],
  LANES = `const vec4 mmZ[${ZEBRA.length}] = vec4[](${ZEBRA.map(z => `vec4(${z.slice(0, 4).map(v => v.toFixed(3))})`)}); const float mmMid[${ZEBRA.length}] = float[](${ZEBRA.map(z => z[4] % 2 ? '0.' : '1.6')});`;
const AGE = /* glsl */`
  vec3 mmSpot() { return ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz; }
  float mmHash(vec2 p) { vec3 q = fract(p.xyx * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float mmSoft(vec2 p, float px) { vec2 i = floor(p), f = p - i; f *= f * (3. - 2. * f); return mix(mix(mix(mmHash(i), mmHash(i + vec2(1., 0.)), f.x), mix(mmHash(i + vec2(0., 1.)), mmHash(i + 1.), f.x), f.y), .5, smoothstep(.4, 1.1, px)); }      // px: pixels' size in patches; what is finer than a pixel turns into its mean
  float mmWay(vec2 p, vec2 a, vec2 b) { vec2 d = b - a; return 1. - smoothstep(.4, 2.8, length(p - a - d * clamp(dot(p - a, d) / dot(d, d), 0., 1.))); }`,
  WORN = /* glsl */`{
  vec3 P = mmSpot(); vec2 g = vec2(P.x - 285., -P.z - 94.95), q = vec2(dot(g, vec2(.6401, .7683)), dot(g, vec2(-.7683, .6401)));      // metres along and across the square
  float px = .5 * (length(dFdx(P)) + length(dFdy(P))), big = .5 * mmSoft(q * .075 + 3.1, px * .075) + .3 * mmSoft(q * .27 + 7.7, px * .27) + .2 * mmSoft(q * 1.1, px * 1.1), fine = .6 * mmSoft(q * 4.3, px * 4.3) + .4 * mmSoft(q * 13., px * 13.); vec3 c = diffuseColor.rgb;
#ifdef MM_PAINT
  float left = smoothstep(.34, .60, .40 * mmSoft(q * 1.7, px * 1.7) + .32 * mmSoft(mat2(.8, .6, -.6, .8) * q * 13., px * 13.) + .28 * mmSoft(mat2(.28, .96, -.96, .28) * q * 61., px * 61.));
  float wheel = 0.;
  for (int i = 0; i < mmZ.length(); i++) { vec2 r = vec2(P.x, -P.z) - mmZ[i].xy, d = mmZ[i].zw; float s = dot(r, vec2(-d.y, d.x)); if (abs(dot(r, d)) > 2.4 || abs(s) > 8.) continue;      // lanes of 3.2 m, two tyre tracks 1.7 m apart in each
    float w = abs(mod(s - mmMid[i] + 1.6, 3.2) - 1.6); wheel = 1. - smoothstep(.22, .48, abs(w - .85) + .22 * (mmSoft(q * 2.3, px * 2.3) - .5) + .12 * (fine - .5)); break; }
  left *= 1. - .92 * wheel;
  c = mix(vec3(.105, .101, .096), c * vec3(.50, .475, .42) * (.55 + .9 * fine), mix(.10, .02, wheel) + .70 * left); c *= 1. - .18 * wheel; roughnessFactor = .86 - .08 * wheel;
#else
  float walked = 0., grime = smoothstep(.36, .66, big + .30 * (fine - .5)), spill = 0.;
  { vec2 s = q / 2.9, i = floor(s); float h = mmHash(i + 17.), r = .04 + .17 * h * h, d = length(s - i - .3 - .4 * vec2(mmHash(i + 31.), mmHash(i + 53.))) * 2.9 + .10 * (mmSoft(q * 5.1, px * 5.1) - .5) + .05 * (fine - .5); spill = step(mmHash(i + 71.), .45) * (smoothstep(r + .05 + px, r - .05 - px, d) * (.45 + .55 * smoothstep(r - .08, r, d))) * (.35 + .65 * mmHash(i + 97.)); }
#ifdef MM_ROAD
  { vec2 s = q / 9.7, i = floor(s), e = abs(s - i - .5) * 9.7 - vec2(.5 + 2.6 * mmHash(i + 5.), .35 + .9 * mmHash(i + 9.)); float d = max(e.x, e.y), on = step(mmHash(i + 13.), .4); c *= 1. - on * (.24 * smoothstep(px, -px, d) + .35 * smoothstep(.025 + px, 0., abs(d)) * min(1., .03 / px)); }      // squares cut out and filled again, tarred edges
  c *= mix(1.12, .80, grime) * (1. - .45 * spill); roughnessFactor = clamp(roughnessFactor - .10 * spill, 0., 1.);
#else
#ifdef MM_SLAB
  vec2 w = q + 2.4 * (vec2(mmSoft(q * .13, px), mmSoft(q * .13 + 40., px)) - .5);
  walked = max(max(mmWay(w, vec2(-8., -1.), vec2(122., -9.5)), mmWay(w, vec2(26., 15.), vec2(124., 15.))), max(mmWay(w, vec2(25., -26.), vec2(61., 27.)), max(mmWay(w, vec2(61., -26.), vec2(25., 27.)), mmWay(w, vec2(91., -26.), vec2(124., 10.)))));      // through the gaps between the lawns and along the square
#ifdef USE_MAP
  { vec2 u = vMapUv * 8., i = floor(u), e = .5 - abs(u - i - .5); float h = mmHash(i + 211.), d = min(e.x, e.y) * .8, near_ = 1. - smoothstep(.25, 1.2, px); c *= 1. + near_ * (.09 * (h - .5) + (h > .95 ? .04 : h < .05 ? -.10 : 0.));
    c *= 1. - .08 * exp(-d / .020) * (.35 + .9 * fine) * min(1., .04 / px); }      // the joint itself is in the picture
#endif
  c *= vec3(.89, .89, .90);
#elif defined(MM_SETT)
  c *= vec3(.88, .87, .85);
#else
  c *= vec3(.90, .875, .83);
#endif
  grime = clamp(grime + .12 - .85 * walked, 0., 1.); c *= 1. - .07 * smoothstep(.50, .68, mmSoft(q * .55 + 11., px * .55) + .25 * (mmSoft(q * 2.1, px * 2.1) - .5));      // stains a metre or two across: still there from 30 m
  c *= mix(vec3(1.02), vec3(.90, .888, .865), grime) * (.96 + .08 * fine) * (1. - .34 * spill * vec3(.9, 1., 1.1)); roughnessFactor = clamp(roughnessFactor - .13 * walked + .10 * grime - .08 * spill, .3, 1.);
  { vec2 s = q * 3.1, i = floor(s); float r = .008 + .014 * mmHash(i + 131.), d = length(s - i - .15 - .7 * vec2(mmHash(i + 151.), mmHash(i + 173.))) / 3.1; c = mix(c, vec3(.075, .070, .065), .72 * step(mmHash(i + 191.), .16 + .12 * grime + .26 * walked) * smoothstep(r + .002 + px, r - .002 - px, d) * min(1., r * r / (px * px))); }      // gum
#endif
#endif
  float wet = (1. - smoothstep(10., 12.5, length(q) + 2.5 * (mmSoft(q * .9, px * .9) - .5))) * (1. - smoothstep(.2, 1.5, q.x)); c *= 1. - .38 * wet; roughnessFactor = mix(roughnessFactor, .1, wet);
  diffuseColor.rgb = c; }
`;
function wear(root) {
  const copies = {};
  root.traverse(o => {
    const k = o.isMesh && /^mm_(?:floor|side)_([a-z]+)$/.exec(o.name)?.[1], kind = GROUND[k]; if (!kind) return;
    if (OWN.test(k)) o.material = copies[o.material.uuid] ??= o.material.clone(); const m = o.material; if (m.userData.mm) return; m.userData.mm = true;
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('void main() {', `#define MM_${kind}\n${kind === 'PAINT' ? LANES : ''}${AGE}\nvoid main() {`).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + WORN); };
    m.customProgramCacheKey = () => 'martim ' + kind; m.needsUpdate = true;
  });
}

// The jets as white broken water (photo 236): a dense core, round it a torn veil that falls back, loose drops. Colour of the mesh = data from jets() in water.py: height 0..1, kind (0 core, .5 veil, 1 drop), way round.
// shortcut: they stand still as in a photo; the walk blends frames and smears a moving pattern into a ghost here. Move them once the blending knows moving water outside Rossio (TAA `moving` in app/walk.js).
function foam(root) {
  root.traverse(o => {
    if (!o.isMesh || o.material.name !== 'mm_spray') return;
    const m = o.material = o.material.clone(); m.transparent = true; m.side = THREE.DoubleSide; m.color.setRGB(1, 1, 1);
    m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('void main() {', AGE + '\nvoid main() {').replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
  { vec3 P = mmSpot(); float up = vColor.r, veil = step(.25, vColor.g), drop = step(.75, vColor.g), k = 26. * length(fwidth(P));
    vec2 q = vec2(vColor.b * mix(4., 9., veil) + P.x * 4., P.y * mix(6., 11., up)); float n = .62 * mmSoft(q, k) + .38 * mmSoft(q * vec2(2.9, 3.3) + 9., k * 2.9), f = mmSoft(q * vec2(5., 3.2) + 31., k * 4.);
    float gap = mix(.32 + .26 * smoothstep(.70, 1., up), .50 + .10 * smoothstep(.55, 0., up) + .10 * smoothstep(.80, 1., up), veil), e = n + .30 * (f - .5), thick = max(drop, smoothstep(gap, gap + .24, e)), a = max(drop, smoothstep(gap - .02, gap + .05, e)); if (a < .3) discard;
    diffuseColor.rgb = mix(vec3(.32, .35, .38), vec3(.93, .95, .97), clamp(thick * .45 + 1.1 * (f - .25), 0., 1.)); diffuseColor.a = a * mix(.55, .97, thick); roughnessFactor = .62; }`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  { vec3 P = mmSpot(); vec2 q = vec2(vColor.b * 22. + P.x * 9., P.y * 30.); float k = 60. * length(fwidth(P)); normal = normalize(normal * .8 + vec3(0., 0., .5) + 1.5 * vec3(mmSoft(q, k) - .5, mmSoft(q + 40., k) - .5, 0.)); }      // broken surface: no closed highlight anywhere`); };
    m.customProgramCacheKey = () => 'martim spray'; m.needsUpdate = true;
  });
}

export async function addMartimMoniz(scene, kit) {
  const [houses, extra, solid, plants, size, far] = await Promise.all([json('./data/houses.json'), json('./data/spots.json'), json('./data/solid.json'), json('./data/plants.json'), json('./data/plant_size.json'), kit.load('martim_moniz/light.glb')]);
  const rows = addRows(scene, houses), kinds = {}; for (const [name, x, y, z, turn, s, tint] of extra.spots) rows.spot(name, x, y, z, turn, { s, tint });
  far.traverse(o => { const k = o.isMesh && KIND.exec(o.material.name); if (k) { kinds[o.material.name] = k[1]; o.visible = false; } });
  far.traverse(o => { const c = o.isMesh && o.material.name === 'martim_view' && o.geometry.attributes.color; if (c) for (let i = 0; i < c.count; i++) { const v = [c.getX(i), c.getY(i), c.getZ(i)], k = Math.max(...v) > .38 && Math.min(...v) > .5 * Math.max(...v) ? .82 : 1; c.setXYZ(i, v[0] * k, v[1] * k, v[2] * k); } });      // pale paving seen from afar as dark as wear() makes it near by
  const side = sideWalls([{ a: [414.4, 40.1], b: [404.2, 36.8], z: 26.2, top: 31.9, windows: 2, roof: false, paint: 'dad0b5', pipe: false }]); scene.add(side);      // 98307933 above its low neighbour: part.glb's wall begins at 31.8 only
  const bank = addStairs(scene, kit, edge({ line: [[466.15, 110.75], [467.1, 111], [468.3, 110.3], [470, 109.85], [472, 109.65], [474.3, 109.25]], top: Array(6).fill(13.3), foot: [11.95, 10.9, 10.15, 9.7, 9.25, 9.15], high: 'r' }, { above: 0, thick: .35, coping: { h: .12, out: .04 } }));      // retaining wall of the upper yard beside Casa da Severa, before the bank that rose like a pyramid
  let real = [], flow = null, job = 0, gone = false, grove = null, last = null;
  const free = g => { scene.remove(g); kit.drop ? kit.drop(g) : g.traverse(o => { if (o.isMesh) { o.geometry.dispose(); o.dispose?.(); } }); };
  function plant(glb, levels) {      // one InstancedMesh for each kind, shape, level and material; `sort` hands every plant to the level its distance asks for
    const group = new THREE.Group(), sets = new Map(), up = new THREE.Vector3(0, 1, 0), at = plants.map(([kind, shape, x, y, z, h, turn, wide = 1]) => { const k = h / size[`${kind}_${shape}`]; return new THREE.Matrix4().compose(new THREE.Vector3(x, z, -y), new THREE.Quaternion().setFromAxisAngle(up, turn * Math.PI / 180), new THREE.Vector3(k * wide, k, k * wide)); }), of = {};
    plants.forEach((p, i) => (of[`${p[0]}_${p[1]}`] ??= []).push(i));
    glb.updateMatrixWorld(true); glb.traverse(o => { const m = o.isMesh && /^plant_(\w+?_\d)_(near|mid|far)_/.exec(o.name + '_') || o.isMesh && /^plant_(\w+?_\d)_(near|mid|far)_/.exec((o.parent?.name ?? '') + '_'); if (!m || !of[m[1]] || !levels.includes(m[2])) return;
      const c = new THREE.InstancedMesh(o.geometry, o.material, of[m[1]].length); c.receiveShadow = true; c.castShadow = o.material.name !== 'trees_far'; c.frustumCulled = false; group.add(c); sets.set(c, { list: of[m[1]], level: m[2], own: o.matrixWorld.clone() }); });
    const t = new THREE.Matrix4(); group.sort = eye => { for (const [c, { list, level, own }] of sets) { let n = 0; for (const i of list) { const p = plants[i], d = eye ? Math.hypot(p[2] - eye.x, p[3] + eye.z) : 1e6; if (eye) { const [a, b] = REACH[p[0]][level]; if (d < a || d >= b) continue; } else continue; /* from outside the place the plain crowns in light.glb stand there */ c.setMatrixAt(n++, t.multiplyMatrices(at[i], own)); } c.count = n; c.visible = n > 0; c.instanceMatrix.needsUpdate = true; } };
    group.sort(null); return group;
  }
  const trees = plant(far, ['far']); far.traverse(o => { if (o.isMesh && /^plant_/.test(o.name)) o.visible = false; }); const pines = far.getObjectByName('martim_pines'); scene.add(far, trees); if (pines) scene.add(pines);      // they stand 400 m away, in both versions
  const show = on => { far.visible = !on; trees.sort(on ? last : null); };
  return {
    ground: kit.floor(far, KIND, kinds), posts: [...solid.posts, ...extra.posts].map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    walls: [...rows.walls, ...solid.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...bank.walls],
    async full(eye) {
      const my = ++job, [part, wood] = await Promise.all(['part', 'plants'].map(n => kit.load(`martim_moniz/${n}.glb`))); await rows.full(eye);
      if (gone || my !== job) { free(part); free(wood); return; }
      wear(part); foam(part);
      part.traverse(o => { if (o.isMesh && /water_surface/.test(o.material.name)) { flow = water(o.material) ?? flow; o.renderOrder = -1; } });
      grove = plant(wood, ['near', 'mid']); grove.sort(eye); last = eye?.clone?.() ?? null; scene.add(part, grove); real = [part, grove, wood]; show(true);
    },
    light() { job++; real.forEach(free); real = []; grove = last = null; rows.light(); show(false); },
    update(eye) {
      flow?.();
      const moved = rows.update(eye); if (!grove || last && last.distanceTo(eye) < STEP) return moved;
      last = eye.clone(); grove.sort(eye); trees.sort(eye); return true;
    },
    dispose() { gone = true; this.light(); rows.dispose(); bank.dispose(); free(side); free(trees); if (pines) free(pines); free(far); },
  };
}
