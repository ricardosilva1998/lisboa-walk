// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Lawn, bare ground and plain wall for every place: no picture of its own, nothing to download but 'props/skin.glb' (blades and stones). List and pictures: docs/objects-rest-of-lisbon.md
//   import { lawn, bare, wall, tufts } from '../props/skin.js';
//   const floor = await kit.load('x/floor.glb', { dress: g => { lawn(g, { only: /_grass$/ }); bare(g, { only: /_soil$/ }); wall(g, { only: /_plaster$/, floor: /_floor_/ }); } });
//   const green = await tufts(scene, kit, floor, { lawn: /_grass$/, bare: /_soil$/ });      then green.update(eye) in the place's update, green.dispose() in light() and dispose()
// lawn: dry 0 watered .. 1 August, uneven 0 bowling green .. 1.5 meadow.   bare: grass 0 .. 1, stones 0 .. 1, tone [r, g, b] linear.   wall: much 0 restored .. 1 usual .. 1.6 neglected, calm as in walls/wear.js, moss 0 .. 1
//   kit.load('props/road_kit.glb', { dress: g => used(g) })      street objects that stand on their own origin: dirt at the foot, rain, scratches, chips, faded paint, left-overs of stickers; every copy differs, also instances. A switch for wave 3: much 0 clean (nothing is touched) .. 1 used; only: which materials (glass stays clean)
// dry and grass of tufts must be the numbers given to lawn and bare, or blades and ground do not match.
// Where a lawn ends, one of two (finds the end of the lawn itself, or lines: [[[x, y], ...], ...] in map metres with the lawn on the left; where: (x, y) => false leaves a stretch out):
//   scene.add(rim(floor, { lawn: /_grass$/ }));      worn: thin grass, earth, small stones, wide .3 m on the average, never even. A Group of 50 m pieces that rest over 90 m away; to drop it: traverse(o => { o.geometry?.dispose(); o.material?.dispose(); })
//   scene.add(await kit.load('ground/kerb.glb', { dress: kerb(floor, { lawn: /_grass$/ }) }));      parks: a low kerb of single stones on the path's side of the line, .12 wide, .08 high
// Lawn and ground need a material with a picture (its blades and grains stay, its colour does not) and faces that look up.
import * as THREE from 'three';
import { wearModel } from '../walls/wear.js';
const num = v => Number(v).toFixed(4), vec = a => `vec3(${a.map(num).join(', ')})`, put = (s, at, code) => { if (!s.includes(at)) throw new Error(`props/skin.js: three.js changed, no ${at}`); return s.replace(at, code); };
const NOISE = /* glsl */`
float kHash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
uniform sampler2D kTile;
vec3 kRead(vec4 t) { return vec3(t.x, (t.yz * 255. - 128.) / 80.); }
vec3 kNoise(vec2 p) { return kRead(texture(kTile, p / 256.)); }`;      // value, slope east, slope south
// where grass is dry, lush, or has given way: the same sums for the ground and for the blades standing on it
// The noise as a picture of 256 x 256 knots, made once for all places: reading it costs a fraction of working it out in every pixel (1.6 to 2.7 ms a frame at Monte)
let tile; const noise = () => { if (tile) return tile; const K = 256, N = 512, k = new Float32Array(K * K), d = new Uint8Array(4 * N * N); let q = 77; for (let i = 0; i < K * K; i++) { q = q + 0x6d2b79f5 | 0; let t = Math.imul(q ^ q >>> 15, q | 1); t ^= t + Math.imul(t ^ t >>> 7, t | 61); k[i] = ((t ^ t >>> 14) >>> 0) / 4294967296; }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const f = x & 1 ? .75 : .25, g = y & 1 ? .75 : .25, i = x >> 1, j = y >> 1, I = (i + 1) % K, J = (j + 1) % K, a = k[j * K + i], b = k[j * K + I], c = k[J * K + i], e = a - b - c + k[J * K + I], u = f * f * (3 - 2 * f), v = g * g * (3 - 2 * g), o = 4 * (y * N + x); d[o] = 255 * (a + (b - a) * u + (c - a) * v + e * u * v); d[o + 1] = 128 + 80 * 6 * f * (1 - f) * (b - a + e * v); d[o + 2] = 128 + 80 * 6 * g * (1 - g) * (c - a + e * u); d[o + 3] = 255; }
  tile = new THREE.DataTexture(d, N, N); tile.wrapS = tile.wrapT = THREE.RepeatWrapping; tile.magFilter = THREE.LinearFilter; tile.minFilter = THREE.LinearMipmapLinearFilter; tile.generateMipmaps = true; tile.anisotropy = 4; tile.needsUpdate = true; return tile; };
const GREEN = /* glsl */`
vec3 kGreen(vec2 p, float dry, out float thin) { float broad = kNoise(p / 7.3 + 3.).x, mid = kNoise(p / 2.1 + 17.).x, small = kNoise(p / .55 + 41.).x, d = smoothstep(.62 - .5 * dry, 1.05 - .5 * dry, .5 * broad + .32 * mid + .18 * small);
  thin = smoothstep(.74, .88, .55 * kNoise(p / 3.7 + 71.).x + .45 * mid + .16 * dry * small);
  vec3 c = mix(vec3(.070, .118, .026), vec3(.118, .158, .042), mid * .6 + small * .4); c = mix(c, vec3(.052, .105, .030), smoothstep(.66, .8, kNoise(p / 1.3 + 90.).x) * .7); return mix(c, vec3(.235, .205, .092), .85 * d); }
float kGrown(vec2 p, float much) { return smoothstep(.66 - .42 * much, .80 - .42 * much, .55 * kNoise(p / 2.9 + 7.).x + .30 * kNoise(p / .8 + 23.).x + .15 * kNoise(p / .21).x); }`;
const HERE = '\n{ vec4 g_ = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n g_ = instanceMatrix * g_;\n#endif\n vSkin = (modelMatrix * g_).xyz - skinMid; }', FINE = /* glsl */`float px = max(length(dFdx(p)), length(dFdy(p))), fine = 1. - smoothstep(.02, .10, px); vec3 own = vec3(1.);
#ifdef USE_MAP
  own = clamp(sampledDiffuseColor.rgb / max(textureLod(map, vMapUv, 9.).rgb, vec3(.02)), .25, 2.5); own = mix(vec3(1.), own, smoothstep(.6, .85, abs(normalize(cross(dFdx(vSkin), dFdy(vSkin))).y)));      // the pictures are laid from above and smear on steep ground
#endif
`;
const LAWN = o => /* glsl */`{ vec2 p = vSkin.xz; ${FINE} float thin; vec3 c = kGreen(p, ${num(o.dry)}, thin); float blade = kNoise((p + vSkin.y * .7) * vec2(150., 60.)).x * .5 + kNoise((p + vSkin.y * .7) * vec2(47., 118.) + 9.).x * .5;
  c *= mix(vec3(1.), mix(vec3(dot(own, vec3(.33))), own, .4), .8) * mix(1., .55 + .9 * blade, fine); c = mix(c, vec3(.215, .162, .100) * (.75 + .5 * kNoise(p / .13).x), .8 * thin);
#ifdef FLAT_SHADED
  vec3 face_ = normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))); face_ *= sign(face_.z);
#else
  vec3 face_ = normalize(vNormal);
#endif
  float low = 1. - clamp(dot(normalize(vViewPosition), face_), 0., 1.); diffuseColor.rgb = c * mix(1., 1.22, low * low); }`;      // seen flat, one looks at the lit tips and not into the gaps
const BUMP = k => /* glsl */`{ vec2 p = vSkin.xz; vec2 h = kNoise(p / 2.6 + 5.).yz * .42 / 2.6 + kNoise(p / .9 + 11.).yz * .10 / .9 + kNoise(p / .23 + 29.).yz * .018 / .23 * (1. - smoothstep(.02, .10, max(length(dFdx(p)), length(dFdy(p))))); normal = mix(nonPerturbedNormal, normal, smoothstep(.6, .85, abs(normalize(cross(dFdx(vSkin), dFdy(vSkin))).y))); normal = normalize(normal + (viewMatrix * vec4(-h.x, 0., -h.y, 0.)).xyz * ${num(k)}); }`;
const BARE = o => /* glsl */`{ vec2 p = vSkin.xz; ${FINE} float broad = kNoise(p / 5.1).x, mid = kNoise(p / 1.3 + 13.).x, small = kNoise(p / .17 + 31.).x, thin; vec3 c = ${vec(o.tone)} * (.72 + .34 * broad + .22 * mid) * mix(1., .72 + .56 * small, 1. - smoothstep(.05, .3, px)); c = mix(c, c * vec3(1.32, 1.27, 1.18), smoothstep(.5, .75, broad * .6 + mid * .4)); c *= mix(vec3(1.), mix(vec3(dot(own, vec3(.33))), own, .3), .7);      // trodden earth is paler
  float g = kGrown(p, ${num(o.grass)}); vec3 green = kGreen(p, .75, thin) * mix(1., .5 + kNoise(p * vec2(150., 60.)).x, fine); c = mix(c, green, .82 * g);
  for (int k = 0; k < 2; k++) { float s = k == 0 ? .085 : .034; vec2 q = p / s + float(k) * 7.3, i = floor(q); float h = kHash(i + 5.); if (h > ${num(.42 * o.stones)} * (.4 + 1.2 * mid)) continue; vec2 d = fract(q) - .5 - .3 * (vec2(kHash(i + 11.), kHash(i + 17.)) - .5); float a = 6.28 * kHash(i + 23.); d = mat2(cos(a), sin(a), -sin(a), cos(a)) * d; float r = length(d * vec2(1., 1.45)) * (1. + .16 * cos(3. * atan(d.y, d.x) + a)) / (.16 + .20 * kHash(i + 3.)), e = max(px / s * 4., .08);
    c = mix(c, c * .55, (1. - smoothstep(1., 1.35, r)) * (1. - g) * fine); c = mix(c, mix(vec3(.30, .275, .23), vec3(.52, .49, .43), kHash(i + 29.)) * (.85 + .3 * d.y / .3), (1. - smoothstep(1. - e, 1. + e, r)) * (1. - .8 * g) * (1. - smoothstep(.01, .05, px))); }
  diffuseColor.rgb = c; }`;
const SOLID = /* glsl */`
float kNoise3(vec3 p) { float z = floor(p.z), f = p.z - z; f *= f * (3. - 2. * f); vec2 dx = dFdx(p.xy) / 256., dy = dFdy(p.xy) / 256.; return mix(textureGrad(kTile, (p.xy + z * vec2(37.7, 17.3)) / 256., dx, dy).x, textureGrad(kTile, (p.xy + (z + 1.) * vec2(37.7, 17.3)) / 256., dx, dy).x, f); }`;      // for walls: runs on round every corner and curve
const WALL = o => /* glsl */`{ vec3 n_ = abs(vSkinN); if (n_.y < .6 && vSkinUp.y > .5) { vec2 t = normalize(vec2(-vSkinN.z, vSkinN.x) + 1e-5), p = vec2(dot(vSkin.xz, t), vSkinUp.x); float px = max(length(dFdx(p)), length(dFdy(p))), up = vSkinUp.x, down = vSkinUp.y - 1., M = ${num(o.much)}; vec3 c = diffuseColor.rgb; float tone = dot(c, vec3(.33));
    float a = kNoise3(vSkin / 3.1 + 300.), b = kNoise3(vSkin / .8 + 900.), s = kNoise3(vSkin / .19 + 2100.), g = kNoise3(vSkin / .045 + 9000.) * (1. - smoothstep(.01, .05, px)) + .5 * smoothstep(.01, .05, px);
    vec2 q = vec2(p.x / 6.7, .5), i = floor(q); float h = kHash(i + 71.); vec2 half_ = vec2(.7 + 1.5 * kHash(i + 3.), .35 + .65 * kHash(i + 13.)), mid_ = vec2((i.x + .5) * 6.7 + 1.6 * (kHash(i + 5.) - .5), .5 + half_.y + .5 * kHash(i + 7.)), e2 = half_ - abs(p - mid_); float in_ = min(e2.x, e2.y) + .10 * (b - .5) + .05 * (s - .5);
    c = mix(c, mix(vec3(tone), c, .45) * (h < .2 ? .80 : 1.13), smoothstep(-.015, .025 + px, in_) * step(h, .42) * min(1., M) * .8);      // a piece painted over, never quite the same white
    float soak = 1. - smoothstep(.10, .85 + .9 * a, up + .30 * (b - .5)), splash = 1. - smoothstep(.02, .22 + .34 * b, up + .12 * (s - .5));
    c *= mix(vec3(1.), vec3(.70, .645, .55), min(1., M) * soak * (.45 + .55 * b)); c *= mix(vec3(1.), vec3(.38, .33, .25), min(1., M) * splash * (.6 + .4 * s));
    c = mix(c, vec3(.075, .088, .036) * (.6 + .8 * g), ${num(o.moss)} * (1. - smoothstep(.0, .05 + .20 * b * a, up + .05 * (s - .5))) * .8);
    c = mix(c, c * .25 + vec3(.40, .385, .35) * .75, min(1., M) * .5 * smoothstep(.62, .74, a * .5 + b * .5) * smoothstep(.25, .5, up) * (1. - smoothstep(.7, 1.3, up)));      // salt above the damp
    float bad = .34 * b + .26 * s + .22 * a + .18 * kNoise3(vSkin / .075 + 5000.) - .74 + .13 * exp(-2.2 * up) * min(1.3, M), off_ = smoothstep(.0, .010 + .5 * px, bad); c = mix(c, vec3(.32, .28, .22) * (.75 + .5 * g), off_ * .9); c *= 1. - .30 * off_ * (1. - smoothstep(.0, .035, bad)) * (1. - smoothstep(.02, .08, px));      // paint gone, old render below, in the shade of its broken edge
    float drip = kNoise(vSkin.xz / .16 + 300.).x * .6 + kNoise(vSkin.xz / .9 + 80.).x * .4; c *= mix(vec3(1.), vec3(.50, .47, .42), min(1., M) * .75 * (1. - smoothstep(.0, .12 + 1.1 * drip * drip, down)) * (.4 + .6 * b));
    diffuseColor.rgb = c; } }`;

const middle = root => root.userData.skinMid ??= new THREE.Box3().setFromObject(root).getCenter(new THREE.Vector3()).divideScalar(64).round().multiplyScalar(64).setY(0);      // 6 km from the middle of the map a float is too coarse for blades. One for the whole file: ground and blades count alike
function hook(root, only, name, mark, { head, vertex = '', body, normal }) {
  const mine = new Set(); root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh) for (const m of [o.material].flat()) if (only.test(m.name) && !m.userData.skin) mine.add(m); });
  const mid = middle(root);
  for (const m of mine) { m.userData.skin = name; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `skin ${mark} ${key}`; m.needsUpdate = true;
    m.onBeforeCompile = function (s, r) { make.call(this, s, r); s.uniforms.skinMid = { value: mid }; s.uniforms.kTile = { value: noise() };
      s.vertexShader = put(put(s.vertexShader, '#include <common>', `#include <common>\nuniform vec3 skinMid; varying vec3 vSkin; ${head ?? ''}`), '#include <project_vertex>', `#include <project_vertex>${HERE}${vertex}`);
      s.fragmentShader = put(put(s.fragmentShader, '#include <common>', `#include <common>\nvarying vec3 vSkin; ${(head ?? '').replace(/attribute[^;]*;/g, '')}${NOISE}${GREEN}${/wall|used/.test(name) ? SOLID : ''}`), '#include <color_fragment>', `#include <color_fragment>\n${body}`);
      if (/lawn|bare|rim/.test(name)) s.fragmentShader = put(s.fragmentShader, '#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.specularF90 = .06; material.specularColor *= .3; material.specularColorBlended *= .3;');      // blades and crumbs shade each other: without this a lawn seen flat mirrors the sky and turns mint
      if (normal) s.fragmentShader = put(s.fragmentShader, '#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${normal}`); }; }
  return [...mine].map(m => m.name);
}
export function lawn(root, { only = /_(grass|lawn)/, dry = .35, uneven = 1 } = {}) { const o = { dry, uneven }; return hook(root, only, 'lawn', 'lawn' + JSON.stringify(o), { body: LAWN(o), normal: uneven && BUMP(uneven) }); }
export function bare(root, { only = /_(soil|earth|dirt)/, grass = .45, stones = .6, tone = [.285, .215, .142] } = {}) { const o = { grass, stones, tone }; return hook(root, only, 'bare', 'bare' + JSON.stringify(o), { body: BARE(o), normal: BUMP(.8) }); }


// where the lawn ends: [[x, z], ...] with the lawn on the left, closed ones end where they begin
function border(G) {
  const seen = new Map(), next = new Map(), k = p => Math.round(p[0] * 50) + ' ' + Math.round(p[1] * 50), out = []; let rest = 0;
  for (const t of G.all) for (let i = 0; i < 3; i++) { const a = t[i], b = t[(i + 1) % 3], q = [k(a), k(b)].sort().join(); seen.set(q, seen.has(q) ? null : [a, b]); }
  for (const e of seen.values()) { if (!e) continue; let [a, b] = e; const l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .02) continue; const nx = (b[1] - a[1]) / l * .05, nz = -(b[0] - a[0]) / l * .05, n = Math.ceil(l), at = f => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f];
    for (let i = 0; i < n; i++) { const p = at(i / n), q = at((i + 1) / n), m = at((i + .5) / n), L = !!G.at(m[0] + nx, m[1] + nz), R = !!G.at(m[0] - nx, m[1] - nz); if (L === R) continue; const [f, g] = L ? [p, q] : [q, p]; next.has(k(f)) ? next.get(k(f)).push([f, g]) : next.set(k(f), [[f, g]]); rest++; } }      // both sides lawn: two of its triangles that do not share a corner
  const ends = new Set([...next.values()].flat().map(e => k(e[1]))), starts = [...next.keys()].filter(q => !ends.has(q));
  while (rest) { const from = starts.pop() ?? [...next].find(([, v]) => v.length)[0]; if (!next.get(from)?.length) continue; const line = [next.get(from)[0][0]]; for (let q = from, e; (e = next.get(q)?.pop()); q = k(e[1])) { line.push(e[1]); rest--; } out.push(line); }
  return out;
}
// rows across the line, every `step` metres: x, z, metres from the start, the way to the lawn (mitred)
function rows(root, { lawn: green = /_(grass|lawn)/, lines, where = () => true }, step) {
  const G = ground(root, green), A = ground(root, /./), all = lines ? lines.map(l => l.map(([x, y]) => [x, -y])) : border(G), out = [];
  const flush = r => { if (r.length > 1) out.push(r); };
  for (const l of all) { const left = i => { const a = l[i], b = l[i + 1]; if (!a || !b) return null; const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [(b[1] - a[1]) / d, -(b[0] - a[0]) / d]; }, round = Math.hypot(l[0][0] - l.at(-1)[0], l[0][1] - l.at(-1)[1]) < .03, end = l.length - 1; let row = [], s = 0;
    for (let i = 0; i <= end; i++) { const p = left(i - 1) ?? (round ? left(end - 1) : left(i)), q = left(i) ?? (round ? left(0) : p), m = Math.min(1.6, 1 / Math.max(.1, 1 + p[0] * q[0] + p[1] * q[1])), n = [(p[0] + q[0]) * m, (p[1] + q[1]) * m], b = l[i + 1], d = b ? Math.hypot(b[0] - l[i][0], b[1] - l[i][1]) : 0, parts = Math.max(1, Math.ceil(d / step - .01));
      for (let j = 0; j < (b ? parts : 1); j++) { const f = j / parts, x = l[i][0] + (b ? b[0] - l[i][0] : 0) * f, z = l[i][1] + (b ? b[1] - l[i][1] : 0) * f, w = j ? q : n; if (!where(x, -z)) { flush(row); row = []; continue; }
        const y = (G.at(x + w[0] * .06, z + w[1] * .06) ?? A.at(x + w[0] * .06, z + w[1] * .06))?.y; if (y === undefined) { flush(row); row = []; continue; } row.push({ x, z, y, s: s + d * f, n: w }); } s += d; }
    flush(row); }
  return { out, high: (x, z, y) => { const g = A.at(x, z, y + .25); return g && Math.abs(g.y - y) < .2 ? g.y : null; } };
}
const RIM = w => /* glsl */`{ vec2 p = vSkin.xz; float d = vRim, a = kNoise(p / 1.1 + 200.).x, b = kNoise(p / .27 + 57.).x - .5, c = kNoise(p / .07 + 11.).x - .5, in_ = ${num(w)} * (.15 + 1.7 * a) + .22 * b + .07 * c - d, out_ = ${num(w)} * 1.5 * kNoise(p / .7 + 400.).x * kNoise(p / 2.3 + 31.).x + .12 * b + .09 * c + d;
  float hard = max(length(dFdx(p)), length(dFdy(p))); diffuseColor.a = d > 0. ? smoothstep(-.03, .12, in_) : .92 * smoothstep(-.01 - hard, .06 + hard, out_); }`;
// A long line in pieces of 50 m, each drawn only when in view and nearer than 90 m, where it is a pixel wide: drawn whole, the lawns of a park cost 270,000 triangles from everywhere
const TILE = 50, SEEN = 90, tileOf = (x, z) => Math.floor(x / TILE) + ' ' + Math.floor(z / TILE);
function tiles(name, parts, material) {      // parts: Map tile -> { position: [], ..., index: [] }
  const all = new THREE.Group(); all.name = name;
  for (const { index, ...list } of parts.values()) { const g = new THREE.BufferGeometry(), P = list.position, mid = new THREE.Box3().setFromArray(P).getCenter(new THREE.Vector3()); for (let i = 0; i < P.length; i += 3) { P[i] -= mid.x; P[i + 1] -= mid.y; P[i + 2] -= mid.z; }
    for (const [n, a] of Object.entries(list)) g.setAttribute(n, new THREE.Float32BufferAttribute(a, { uv: 2, skinRim: 1 }[n] ?? 3)); if (index) g.setIndex(index);
    const mesh = new THREE.Mesh(g, material), lod = new THREE.LOD(); mesh.name = name; mesh.receiveShadow = true; lod.position.copy(mid); lod.addLevel(mesh, 0); lod.addLevel(new THREE.Object3D(), SEEN, .05); all.add(lod); }
  return all;
}
export function rim(root, { wide = .3, grass = .5, stones = .8, tone = [.25, .19, .125], ...o } = {}) {
  const { out, high } = rows(root, o, .6), parts = new Map(), cols = [1.9 * wide + .1, .02, -.02, -.9 * wide];
  for (const row of out) {
    const R = row.map(r => cols.flatMap(c => { const x = r.x + r.n[0] * c, z = r.z + r.n[1] * c, y = high(x, z, r.y); return y === null ? [r.x, r.y + .008, r.z, 0] : [x, y + .008, z, c]; }));      // where nothing lies outside, the strip has no width
    const even = (a, b) => { for (let i = a + 1; i < b; i++) { const f = (row[i].s - row[a].s) / (row[b].s - row[a].s); if (R[i].some((v, k) => Math.abs(R[a][k] + (R[b][k] - R[a][k]) * f - v) > .012)) return false; } return true; };
    for (let a = 0, b; a + 1 < R.length; a = b) { for (b = a + 1; b + 1 < R.length && b - a < 10 && even(a, b + 1);) b++;      // straight and even: one long piece, up to 6 m
      const k = tileOf(row[a].x, row[a].z); if (!parts.has(k)) parts.set(k, { position: [], normal: [], skinRim: [], index: [] }); const { position: P, normal: N, skinRim: D, index: I } = parts.get(k), at = P.length / 3;
      for (const r of [a, b]) { const u = new THREE.Vector3(R[r][0] - R[r][12], R[r][1] - R[r][13], R[r][2] - R[r][14]), n = u.lengthSq() < 1e-6 ? new THREE.Vector3(0, 1, 0) : u.cross(new THREE.Vector3(R[b][4] - R[a][4], R[b][5] - R[a][5], R[b][6] - R[a][6])).normalize(); if (n.y < 0) n.negate(); if (n.y < .1) n.set(0, 1, 0); for (let j = 0; j < 4; j++) { P.push(...R[r].slice(4 * j, 4 * j + 3)); D.push(R[r][4 * j + 3]); N.push(n.x, n.y, n.z); } }
      for (let j = 0; j < 3; j++) I.push(at + j, at + j + 1, at + j + 4, at + j + 1, at + j + 5, at + j + 4); } }
  const m = new THREE.MeshStandardMaterial({ name: 'skin_rim', roughness: 1, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -4 }), all = tiles('skin_rim', parts, m), q = { grass, stones, tone }; all.userData.skinMid = middle(root);
  hook(all, /^skin_rim$/, 'rim', 'rim' + JSON.stringify([wide, q]), { head: 'attribute float skinRim; varying float vRim;', vertex: '\nvRim = skinRim;', body: BARE(q) + RIM(wide) }); return all;
}
export const kerb = (root, { wide = .12, high = .08, ...o } = {}) => g => {
  const R = rows(root, o, 1), parts = new Map(), bevel = .012; let id = 0;
  for (const row of R.out) for (let i = 0; i + 1 < row.length; i++) { const e = [row[i], row[i + 1]], l = Math.hypot(e[1].x - e[0].x, e[1].z - e[0].z); if (l < .05) continue; const at = tileOf(e[0].x, e[0].z); if (!parts.has(at)) parts.set(at, { position: [], normal: [], uv: [], color: [] }); const { position: P, normal: N, uv: U, color: C } = parts.get(at), r = k => { const v = Math.sin(++id * 127.1 + k) * 43758.5453; return v - Math.floor(v); }, tone = .84 + .26 * r(1), up = .010 * (r(2) - .5), u = 7 * r(3), gap = Math.min(.004, l / 8) / l;
    const ends = e.map((q, k) => { const f = k ? 1 - gap : gap, x = e[0].x + (e[1].x - e[0].x) * f, z = e[0].z + (e[1].z - e[0].z) * f, y = R.high(q.x - q.n[0] * (wide + .05), q.z - q.n[1] * (wide + .05), q.y) ?? q.y, top = Math.max(q.y, y) + high + up + .006 * (r(4 + k) - .5), foot = Math.min(q.y, y) - .06; return [[0, foot], [0, top], [bevel - wide, top], [-wide, top - bevel], [-wide, foot]].map(([d, h]) => [x + q.n[0] * d, h, z + q.n[1] * d]); });      // lawn side, top, broken edge, path side
    const quad = (a, b, c, d, v, w) => { const n = new THREE.Vector3().subVectors(new THREE.Vector3(...b), new THREE.Vector3(...a)).cross(new THREE.Vector3().subVectors(new THREE.Vector3(...d), new THREE.Vector3(...a))).normalize().toArray(); for (const [q, s, t] of [[a, 0, v], [b, l, v], [c, l, w], [a, 0, v], [c, l, w], [d, 0, w]]) { P.push(...q); N.push(...n); U.push((u + s) / 2.4, t / 2.4); C.push(tone, tone, tone * .98); } };
    const [a, b] = ends; let v = 0; for (let k = 0; k < 4; k++) { const w = v + Math.hypot(a[k + 1][0] - a[k][0], a[k + 1][1] - a[k][1], a[k + 1][2] - a[k][2]); quad(b[k], a[k], a[k + 1], b[k + 1], v, w); v = w; }
    quad(a[4], a[3], a[1], a[0], 0, wide); quad(b[0], b[1], b[3], b[4], 0, wide); }
  const old = []; g.traverse(o => { if (o.isMesh) old.push(o); }); const { material } = old[0]; material.vertexColors = true; for (const o of old) { o.geometry.dispose(); o.removeFromParent(); } g.add(tiles('skin_kerb', parts, material));
};

const USED = M => /* glsl */`{ vec3 n_ = abs(vSkinN), c = diffuseColor.rgb; float tone = dot(c, vec3(.3, .5, .2)), up = vUsed.x, one = vUsed.y, two = fract(one * 7.31), px = max(length(dFdx(vSkin)), length(dFdy(vSkin))), near = 1. - smoothstep(.002, .012, px), M = ${num(M)} * (.6 + .8 * one); vec2 t = normalize(vec2(-vSkinN.z, vSkinN.x) + 1e-4), p = vec2(dot(vSkin.xz, t) + 40. * one, up); float side = 1. - smoothstep(.5, .8, n_.y);
  float a = kNoise3(vSkin / .55 + 40. * one), b = kNoise3(vSkin / .13 + 300.), s = kNoise3(vSkin / .035 + 900.), g = kNoise3(vSkin / .009 + 2000.);
  c = mix(c, vec3(tone) * 1.12 + .018, min(.7, M * (.16 + .34 * a * two + .16 * (1. - side)))); c *= 1. + min(1., M) * (.20 * a - .10);      // the sun has bleached it, unevenly
  vec3 dust = vec3(.200, .172, .130) * (.7 + .5 * b);
  float foot = (1. - smoothstep(.02, .22 + .55 * a, up + .10 * (b - .5))) * side; c = mix(c, dust * .62, min(.85, M * foot * (.45 + .45 * s)));      // splashed up from the street
  c = mix(c, dust, min(.6, M * (1. - side) * step(0., vSkinN.y) * (.22 + .5 * b)));      // dust on everything flat
  float run = kNoise(p * vec2(1. / .035, 1. / .8)).x * .6 + kNoise(p * vec2(1. / .11, 1. / 1.7) + 50.).x * .4; c *= mix(vec3(1.), vec3(.52, .50, .46), min(.9, M * side * smoothstep(.52, .80, run) * .75));
  float worn = .38 * s + .22 * b + .22 * a + .18 * g - .708 + .05 * M + .05 * (1. - smoothstep(.0, .5, up)), off_ = smoothstep(.0, .012 + 3. * px, worn); vec3 bare_ = mix(vec3(.105, .052, .026), vec3(.24, .23, .22), step(.55, b) * .8) * (.7 + .6 * g); c = mix(c, bare_, off_ * .85 * step(.03, M));      // paint gone: rust, or the grey underneath
  float line_ = 0.; for (int k = 0; k < 2; k++) { float w = 1.1 + 1.7 * float(k) + 6. * one; vec2 q = mat2(cos(w), sin(w), -sin(w), cos(w)) * p; vec3 h = kNoise(q * vec2(1. / .30, 1. / .021) + 17. * float(k)); line_ += (1. - smoothstep(.0, .035, abs(h.x - .5))) * step(.70, kNoise(q / .17 + 80.).x); } c = mix(c, vec3(tone) * .5 + vec3(.20, .195, .185), min(.7, line_ * M * .5) * near * side);
  vec2 cell = vec2(.42, .55), i = floor(p / cell); float h = kHash(i + 31. * one); if (h < .10 * M && up > .7 && up < 2.1) { vec2 m = (i + .3 + .4 * vec2(kHash(i + 5.), kHash(i + 9.))) * cell, z = vec2(.035, .025) * (.7 + kHash(i + 3.)), e = z - abs(p - m) + .012 * (b - .5) + .010 * (s - .5); c = mix(c, vec3(.44, .42, .37) * (.65 + .5 * s), smoothstep(.0, .002 + px, min(e.x, e.y)) * side * .8 * step(.38, s * .6 + b * .4)); }      // a sticker somebody tore off
  diffuseColor.rgb = c; }`;
export function used(root, { only = /^(?!.*glass)/, much = 1 } = {}) { return much <= 0 ? [] : hook(root, only, 'used', 'used' + much, { head: 'varying vec3 vSkinN; varying vec2 vUsed;', vertex: `
{ vec4 o_ = vec4(0., 0., 0., 1.); vec3 m_ = objectNormal;
#ifdef USE_INSTANCING
 o_ = instanceMatrix * o_; m_ = mat3(instanceMatrix) * m_;
#endif
 o_ = modelMatrix * o_; vSkinN = normalize(mat3(modelMatrix) * m_); vUsed = vec2((modelMatrix * vec4(0., 1., 0., 0.)).y * transformed.y, fract(sin(dot(floor(o_.xz * 10. + .5), vec2(12.9898, 78.233))) * 43758.5453)); }`, body: USED(much) }); }

// every triangle that looks up, in squares of 2 m
function ground(root, only) {
  const grid = new Map(), v = new THREE.Vector3(), all = []; root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh || o.isInstancedMesh || !only.test(o.material.name)) return; const P = o.geometry.attributes.position, I = o.geometry.index, n = I ? I.count : P.count;
    for (let i = 0; i < n; i += 3) { const t = [0, 1, 2].map(k => { v.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).applyMatrix4(o.matrixWorld); return [v.x, v.z, v.y]; }), [a, b, c] = t, D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]); if (Math.abs(D) < 1e-6) continue; t.D = D; t.kind = o.material.name; all.push(t); const x = t.map(p => p[0]), z = t.map(p => p[1]);
      for (let i = Math.floor(Math.min(...x) / 2); i <= Math.max(...x) / 2; i++) for (let j = Math.floor(Math.min(...z) / 2); j <= Math.max(...z) / 2; j++) { const k = i * 65536 + j; grid.has(k) ? grid.get(k).push(t) : grid.set(k, [t]); } } });
  const at = (x, z, near = 1e9) => { let best = null; for (const t of grid.get(Math.floor(x / 2) * 65536 + Math.floor(z / 2)) ?? []) { const [a, b, c] = t, u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (z - c[1])) / t.D, w = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (z - c[1])) / t.D; if (u < -1e-5 || w < -1e-5 || u + w > 1.00001) continue; const y = u * a[2] + w * b[2] + (1 - u - w) * c[2]; if (y < near && (!best || y > best.y)) best = { y, t }; } return best; };
  return { all, at };
}
// The wall cut by an upright plane through one of its corners, followed from piece to piece down (way -1) or up (1), over doors and windows up to 3.2 m; also where it leans
function faces(picked) {
  const grid = new Map(), v = new THREE.Vector3();
  for (const o of picked) { const P = o.geometry.attributes.position, I = o.geometry.index, m = I ? I.count : P.count;
    for (let i = 0; i < m; i += 3) { const t = [0, 1, 2].map(k => v.fromBufferAttribute(P, I ? I.getX(i + k) : i + k).applyMatrix4(o.matrixWorld).toArray()), [a, b, c] = t, n = [(b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]), (b[2] - a[2]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[2] - a[2]), (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])], l = Math.hypot(...n), h = Math.hypot(n[0], n[2]); if (l < 1e-6 || h < .7 * l) continue; t.x = n[0] / h; t.z = n[2] / h; const q = k => t.map(e => e[k]);
      for (let x = Math.floor((Math.min(...q(0)) - .01) / 2); x <= (Math.max(...q(0)) + .01) / 2; x++) for (let z = Math.floor((Math.min(...q(2)) - .01) / 2); z <= (Math.max(...q(2)) + .01) / 2; z++) { const k = x * 65536 + z; grid.has(k) ? grid.get(k).push(t) : grid.set(k, [t]); } } }
  const cut = (x, z, nx, nz) => { const out = [], seen = new Set(); for (const d of [0, -1.2, 1.2]) for (const t of grid.get(Math.floor((x + nx * d) / 2) * 65536 + Math.floor((z + nz * d) / 2)) ?? []) { if (seen.has(t) || t.x * nx + t.z * nz < .5) continue; seen.add(t); const s = t.map(p => (p[2] - z) * nx - (p[0] - x) * nz), lo = Math.min(...s), hi = Math.max(...s); if (lo > .004 || hi < -.004) continue; const e = Math.min(.004, (hi - lo) / 2), at = Math.min(hi - e, Math.max(lo + e, 0)), q = [];
      for (let i = 0; i < 3; i++) { const j = (i + 1) % 3; if (s[i] > at === s[j] > at) continue; const f = (at - s[i]) / (s[j] - s[i]), g = k => t[i][k] + (t[j][k] - t[i][k]) * f; q.push([g(1), (g(0) - x) * nx + (g(2) - z) * nz]); } if (q.length === 2) out.push(q[0][0] < q[1][0] ? q : [q[1], q[0]]); } return out; };
  const columns = new Map();
  return (x, y, z, nx, nz) => { const k = [x, z, nx, nz].map(q => Math.round(q * 50)).join(); let S = columns.get(k); if (!S) columns.set(k, S = cut(x, z, nx, nz)); const go = way => { let h = y, off = 0; for (let k = 0; k < 200; k++) { let best = null; for (const [a, b] of S) { const near = way < 0 ? b : a, end = way < 0 ? a : b, inside = a[0] - .02 <= h && b[0] + .02 >= h, gap = way * (near[0] - h); if (way * (end[0] - h) < .005) continue; const o = inside ? a[1] + (b[1] - a[1]) * Math.min(1, Math.max(0, (h - a[0]) / (b[0] - a[0] + 1e-9))) : near[1]; if (inside ? Math.abs(o - off) > .12 : gap < 0 || gap > 3.2 || Math.abs(o - off) > .35) continue; const cost = inside ? 0 : gap; if (!best || cost < best.cost || cost === best.cost && way * (end[0] - best.end[0]) > 0) best = { cost, end }; } if (!best) break; [h, off] = best.end; } return [h, off]; }; return [go(-1), go(1)[0]]; };
}
// floor: materials of the ground in the same file; the foot of the wall is where it meets them, else the wall's own lowest point there
export function wall(root, { only = /plaster|wall/, floor = /floor/, much = 1, calm = .5, moss = .5, kind = 'plaster' } = {}) {
  const G = ground(root, floor), v = new THREE.Vector3(), n = new THREE.Vector3(), known = new Map(), taken = new Set(), picked = []; root.traverse(o => { if (o.isMesh && !o.isInstancedMesh && only.test(o.material.name) && !o.material.userData.skin) picked.push(o); });
  for (const o of picked) { if (taken.has(o.geometry)) { o.geometry = o.geometry.clone(); o.geometry.userData = { ...o.geometry.userData }; } taken.add(o.geometry); if (!o.geometry.attributes.normal) o.geometry.computeVertexNormals(); }      // a mesh drawn twice stands on two different grounds
  const many = picked.reduce((q, o) => q + o.geometry.attributes.position.count, 0); if (many > 3e4) console.warn(`skin.js wall(): ${many} corners take about ${Math.round(many / 5e4)} s; meant for plain walls, house fronts take walls/wear.js`);
  const ends = faces(picked), todo = [];
  for (const o of picked) { const { position: P, normal: N } = o.geometry.attributes, up = new Float32Array(2 * P.count).fill(1);
    for (let i = 0; i < P.count; i++) { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); n.fromBufferAttribute(N, i).transformDirection(o.matrixWorld); const l = Math.hypot(n.x, n.z); if (l < .5) continue; const nx = n.x / l, nz = n.z / l, key = [v.x, v.y, v.z, nx, nz].map(q => Math.round(q * 50)).join(); let e = known.get(key);
      if (!e) { const [[low, off], top] = ends(v.x, v.y, v.z, nx, nz); let foot = low; for (const r of [.12, .4, .9]) { const g = G.at(v.x + nx * (off + r), v.z + nz * (off + r), top + .05); if (g && g.y < low + 6 && g.y > low - (low > v.y - .01 || r < .2 ? 3.2 : .6)) { foot = g.y; break; } } known.set(key, e = { foot, top, low, met: foot !== low, x: v.x, z: v.z, nx, nz }); }
      todo.push([up, i, v.y, e]); }
    o.geometry.setAttribute('skinUp', new THREE.BufferAttribute(up, 2)); }      // (height above the foot, 1 + distance to the top; 0 = no such numbers, left as it is). shortcut: straight between the corners of the wall's triangles; a foot that rises in steps along one long triangle is met only at its ends
  const met = [...known.values()].filter(e => e.met); for (const e of known.values()) if (!e.met && e.top - e.low > .5) { let near = 4; for (const q of met) { if (q.nx * e.nx + q.nz * e.nz < .8 || q.foot < e.low || q.foot > e.low + 6 || q.foot > e.top - .3) continue; const d = Math.hypot(q.x - e.x, q.z - e.z); if (d < near) { near = d; e.foot = q.foot; } } }      // no ground in front of this corner: as at the nearest corner that has some
  for (const [up, i, y, e] of todo) { up[2 * i] = y - e.foot; up[2 * i + 1] = 1 + Math.max(0, e.top - y); }
  wearModel(root, o => picked.includes(o) && { kind, much, calm, ground: -999 }); const names = new Set(picked.map(o => o.material));
  const o = { much, moss }, head = 'attribute vec2 skinUp; varying vec2 vSkinUp; varying vec3 vSkinN;'; return hook(root, { test: m => [...names].some(k => k.name === m) }, 'wall', 'wall' + JSON.stringify(o), { head, vertex: '\nvSkinUp = skinUp; vSkinN = normalize(mat3(modelMatrix) * objectNormal);', body: WALL(o) });
}

// A blade's back is as light as its front (no turned normals). Blades, weeds and stones round the walker, 7 m far: thicker along every edge of the lawn. One draw for the blades, one for the stones
const REACH = 7, CELL = 1.5, PER = { lawn: 26, stone: 1.6, edge: 11 };      // a square metre; edge: a metre
export async function tufts(scene, kit, root, { lawn: green = /^$/, bare: soil = /^$/, dry = .35, grass = .45, stones = .6 } = {}) {
  const G = ground(root, { test: m => green.test(m) || soil.test(m) }), model = await kit.load('props/skin.glb'); model.updateMatrixWorld(true); const mid = middle(root), cells = new Map(), T = new THREE.Object3D(); T.rotation.order = 'YXZ';
  const rnd = s => () => { s = Math.imul(s ^ s >>> 15, s | 1); s ^= s + Math.imul(s ^ s >>> 7, s | 61); return ((s ^ s >>> 14) >>> 0) / 4294967296; };
  const rim = new Map(); { const seen = new Map(), k = p => Math.round(p[0] * 50) + ' ' + Math.round(p[1] * 50); for (const t of G.all) if (green.test(t.kind)) for (let i = 0; i < 3; i++) { const a = t[i], b = t[(i + 1) % 3], q = [k(a), k(b)].sort().join(); seen.has(q) ? seen.set(q, null) : seen.set(q, [a, b]); }
    for (const e of seen.values()) { if (!e) continue; const [a, b] = e, l = Math.hypot(b[0] - a[0], b[1] - a[1]); if (l < .02) continue; const m = Math.max(1, Math.round(l * PER.edge)), r = rnd(Math.round(a[0] * 977 + b[1] * 331) | 1), nx = (b[1] - a[1]) / l * .06, nz = -(b[0] - a[0]) / l * .06;
      for (let i = 0; i < m; i++) { const f = (i + r()) / m, x = a[0] + (b[0] - a[0]) * f, z = a[1] + (b[1] - a[1]) * f, L = !!G.at(x + nx, z + nz), R = !!G.at(x - nx, z - nz); if (L === R) continue; const s = (L ? 1 : -1) * (.1 + .5 * r()), c = Math.floor(x / CELL) * 65536 + Math.floor(z / CELL), q = [x + nx * s, a[2] + (b[2] - a[2]) * f, z + nz * s, r() * 6.283, .8 + .7 * r()]; rim.has(c) ? rim.get(c).push(q) : rim.set(c, [q]); } } }      // an edge only where the lawn ends, not where two of its triangles do not share a corner
  const fill = (i, j) => { const r = rnd((i * 73856093 ^ j * 19349663) | 1), out = { blade: [], stone: [] }; const n = CELL * CELL * PER.lawn;
    for (let k = 0; k < n; k++) { const x = (i + r()) * CELL, z = (j + r()) * CELL, y = r(), s = .55 + .75 * r() * r(), g = G.at(x, z); if (g) out.blade.push(x, g.y, z, y * 6.283, s, green.test(g.t.kind) ? 0 : 1); }
    for (let k = 0; k < CELL * CELL * PER.stone * stones; k++) { const x = (i + r()) * CELL, z = (j + r()) * CELL, y = r(), s = .3 + .9 * r() ** 3, g = G.at(x, z); if (g && soil.test(g.t.kind)) out.stone.push(x, g.y, z, y * 6.283, s, 1); }
    for (const [x, y, z, t, s] of rim.get(i * 65536 + j) ?? []) out.blade.push(x, y, z, t, s, 2); return out; };
  const MAX = { blade: 5000, stone: 500 }, sets = {}; for (const kind of ['blade', 'stone']) { const o = model.getObjectByName(kind), g = o.geometry, m = o.material, set = sets[kind] = new THREE.InstancedMesh(g, m, MAX[kind]); set.at = o.matrixWorld.clone(); g.setAttribute('skinKind', new THREE.InstancedBufferAttribute(new Float32Array(MAX[kind]), 1)); set.name = 'skin_' + kind; set.count = 0; set.frustumCulled = false; set.receiveShadow = true; set.castShadow = false;
    if (m.userData.skin) continue; m.userData.skin = kind; const make = m.onBeforeCompile, key = m.customProgramCacheKey(), text = JSON.stringify([kind, dry, grass]); m.customProgramCacheKey = () => `skin ${text} ${key}`;
    m.onBeforeCompile = function (s, q) { make.call(this, s, q); s.uniforms.skinMid = { value: mid }; s.uniforms.kTile = { value: noise() };
      s.vertexShader = put(put(s.vertexShader, '#include <common>', `#include <common>\nuniform vec3 skinMid; attribute float skinKind; varying vec3 vBlade;${NOISE}${GREEN}`), '#include <begin_vertex>', `#include <begin_vertex>\n{ vec3 foot = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xyz; vec2 p = foot.xz - skinMid.xz; float away = distance(foot, cameraPosition), thin, size = 1. - smoothstep(${num(REACH * .5)}, ${num(REACH - .6)}, away); vec3 c = kGreen(p, skinKind > .5 && skinKind < 1.5 ? .75 : ${num(dry)}, thin);
        ${kind === 'blade' ? `if (skinKind < .5) size *= (1. - thin) * (.45 + .9 * kNoise(p / 1.7 + 50.).x); else if (skinKind < 1.5) size *= 1.25 * smoothstep(.25, .6, kGrown(p, ${num(grass)})); vBlade = c * (.70 + .60 * color.r); transformed.xz *= 1. + away * .10;` : 'vBlade = mix(vec3(.27, .245, .20), vec3(.46, .43, .37), kHash(p * 31.));'} transformed *= size; }`);
      s.fragmentShader = put(put(put(s.fragmentShader, '#include <common>', '#include <common>\nvarying vec3 vBlade;'), '#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb = vBlade;'), '#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n#ifdef DOUBLE_SIDED\nnormal *= faceDirection; nonPerturbedNormal = normal;\n#endif'); }; m.needsUpdate = true; }
  model.clear(); model.add(...Object.values(sets)); scene.add(model); let last = null, dead = false;
  const update = eye => { const x = eye.x, z = eye.z; if (dead || last && Math.hypot(x - last[0], z - last[1]) < 1.2) return; last = [x, z]; const n = { blade: 0, stone: 0 }, I = Math.floor(x / CELL), J = Math.floor(z / CELL), R = Math.ceil(REACH / CELL), near = [];
    for (let i = I - R; i <= I + R; i++) for (let j = J - R; j <= J + R; j++) { const d = Math.hypot((i + .5) * CELL - x, (j + .5) * CELL - z); if (d < REACH + 1) near.push([d, i, j]); } near.sort((a, b) => a[0] - b[0]);
    if (cells.size > 900) cells.clear();
    for (const [, i, j] of near) { const k = i * 65536 + j; if (!cells.has(k)) cells.set(k, fill(i, j)); const c = cells.get(k); for (const kind of ['blade', 'stone']) { const set = sets[kind], q = c[kind], K = set.geometry.attributes.skinKind; for (let a = 0; a < q.length && n[kind] < MAX[kind]; a += 6) { T.position.set(q[a], q[a + 1] - .004, q[a + 2]); T.rotation.y = q[a + 3]; T.scale.setScalar(q[a + 4]); T.updateMatrix(); set.setMatrixAt(n[kind], T.matrix.multiply(set.at)); K.array[n[kind]++] = q[a + 5]; } } }
    for (const kind of ['blade', 'stone']) { const set = sets[kind]; set.count = n[kind]; set.visible = n[kind] > 0; set.instanceMatrix.needsUpdate = true; set.geometry.attributes.skinKind.needsUpdate = true; } };
  return { group: model, sets, update, dispose() { if (dead) return; dead = true; for (const s of Object.values(sets)) s.dispose(); kit.drop(model); } };
}
