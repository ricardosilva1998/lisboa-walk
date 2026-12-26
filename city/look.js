// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Materials of the generated streets. Rossio's own shader changes (app/shaders.js: soft sun, honest bumps, share of indirect light) stay as they are; this adds
// the light volume, wall textures without unwrapping, rooms behind the windows and the paving.
import * as THREE from 'three';
import { paneShader } from '../parts/windows/glass.js';
import { wearHouse } from '../parts/walls/wear.js';
import { cloth, FOLD } from '../parts/windows/show.js';
import { HELP, TILES, CHOOSE } from '../parts/walls/formulas.js';

// Light from the sky and from the houses opposite: a grid of small probes along the street (main.js photographs it from the finished houses). Three textures, one per
// colour; each holds the mean light and its direction. 3 probes across each of the two streets, 4 up, NY along, and the grid wraps round as you walk.
export const NX = 6, NZ = 4, NY = 14, STEP = 12, TOP = 16.5, HALF = 5.6;
export const shared = { volR: { value: null }, volG: { value: null }, volB: { value: null }, axis: { value: new THREE.Vector4() }, probeAt: { value: new THREE.Vector3() }, sharp: { value: null }, phase: { value: 0 }, detail: { value: null }, setts: { value: null }, wares: { value: null }, rooms: { value: null } };
const COMMON = /* glsl */`
uniform sampler3D volR, volG, volB; uniform vec4 axis; uniform vec3 probeAt; varying vec3 vW;
float eastOf(vec3 w) { return w.x - (axis.x + axis.y * w.z); }      // metres east of the first street's middle; the second runs axis.z further east, and beyond axis.w it is the nearer one
float acrossStreet(vec3 w) { float s = eastOf(w); return s > axis.w ? s - axis.z : s; }
float lowHit = 0.;      // set by around(): 1 where the mirrored ray ends on the ground or low on a wall
vec3 around(vec3 w, vec3 R) {      // a mirrored ray meets the houses opposite or the ground: direction from the picture of the street (taken at probeAt) to that spot. A place in another street looks as if it lay in this one
  float t = acrossStreet(w), s = eastOf(w) - 36.3, half_ = abs(t) < 8. ? 6.6 : abs(s) < 4.5 ? 3.4 : 1e3, c = abs(t) < 8. ? t : abs(s) < 4.5 ? s : 0., far = min(max((half_ - (R.x > 0. ? c : -c)) / max(abs(R.x), 1e-3), .05), R.y < 0. ? max(w.y, .02) / -R.y : 1e4);
  vec3 hit = vec3(c, w.yz) + R * far; lowHit = 1. - smoothstep(2.2, 4.2, hit.y); return normalize(mix(normalize(hit - vec3(0., probeAt.yz)), R, smoothstep(16., 20., hit.y))); }
vec3 volume(vec3 w, vec3 n) {
  const float H = ${HALF.toFixed(1)}; float s0 = eastOf(w); vec3 c = vec3(clamp(s0 / H, -1., 1.) + 1.5 + clamp((s0 - H) / (axis.z - 2. * H), 0., 1.) + clamp((s0 - axis.z) / H + 1., 0., 2.), 3. * pow(clamp(w.y / ${TOP.toFixed(1)}, 0., 1.), .625) + .5, -w.z / ${STEP.toFixed(1)}) / vec3(${NX}., ${NZ}., ${NY}.);
  vec4 s = vec4(1., n * .6667), r = texture(volR, c), g = texture(volG, c), b = texture(volB, c); return max(vec3(dot(r, s), dot(g, s), dot(b, s)), .12 * vec3(r.x, g.x, b.x));
}`;
function envChunk() {
  const src = THREE.ShaderChunk.envmap_physical_pars_fragment, a = 'vec3 getIBLIrradiance( const in vec3 normal ) {', b = 'reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );';
  if (!src.includes(a) || !src.includes(b)) throw new Error('three shader changed: envmap_physical_pars_fragment');
  return src.replace(a, 'vec3 getIBLIrradiance( const in vec3 normal ) { return PI * 1.25 * volume(vW, normalize((vec4(normal, 0.) * viewMatrix).xyz)); }\n vec3 skyIrradiance( const in vec3 normal ) {')
    .replace(b, b + /* glsl */`
      reflectVec = around(vW, reflectVec);`);
}
const put = (s, ...pairs) => { for (let i = 0; i < pairs.length; i += 2) { if (!s.includes(pairs[i])) throw new Error('shader hook missing: ' + pairs[i]); s = s.replace(pairs[i], pairs[i + 1]); } return s; };
const hook = (m, vertex, fragment, extra = {}, key = '') => {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, shared, extra);
    s.vertexShader = vertex(s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 p = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\n p = instanceMatrix * p;\n#endif\n vW = (modelMatrix * p).xyz; }`));
    s.fragmentShader = fragment(s.fragmentShader.replace('#include <common>', '#include <common>\n' + COMMON).replace('#include <envmap_physical_pars_fragment>', envChunk()));
  };
  m.customProgramCacheKey = () => key; return m;
};

// Everything solid. Vertices: acol = square root of the colour + shade, akind = detail map, roughness, plain/metal/light, takes the house's colour; alook (copies only) = that colour + a random number.
const SOLID_V = s => put(s, '#include <common>', '#include <common>\nattribute vec4 acol, akind; varying vec4 vCol; varying vec4 vKind;\n#ifdef USE_INSTANCING\nattribute vec4 alook;\n' + cloth + '#endif',
  '#include <begin_vertex>', `#include <begin_vertex>\n vCol = vec4(acol.rgb * acol.rgb, acol.a); vKind = akind * 255.;\n#ifdef USE_INSTANCING\n if (akind.a > .5) vCol.rgb *= alook.rgb; else if (abs(akind.r * 255. - 1.) < .5) vCol.rgb *= (.76 + .18 * fract(alook.a * 7.3)) * (normal.z < -.5 ? .52 : 1.);      // stone brackets and slabs: each its own age, sooty underneath\n ${FOLD}\n#endif`);
const SOLID_F = s => put(s, '#include <common>', /* glsl */`#include <common>
varying vec4 vCol, vKind; uniform highp sampler2DArray detail; uniform sampler2D wares; uniform float phase; varying vec2 vUv2;
const float SIZE[4] = float[4](1.7, 2.6, .9, 1.1);
#ifdef FACADE
uniform sampler2D dirt; uniform vec4 wall, tiles;      // tiles: colour of the pattern, which pattern
      // wall: length and height in metres, 1 for a ground floor of cut stone, its top
${HELP}${TILES}
#endif`,
  '#include <map_fragment>', /* glsl */`diffuseColor.rgb = clamp(vCol.rgb, 0., 4.); int layer = int(vKind.x + .5); float way = vKind.z;
#ifdef VEIL      // railings too far away to draw bar by bar: the share of the view they cover, dithered, smoothed over time by TAA
  if (fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * phase, vec2(.06711056, .00583715)))) > vCol.a) discard;
#endif
  if (layer == 5) diffuseColor.rgb *= pow(texture2D(wares, vUv2).rgb, vec3(2.2));`,
  '#include <roughnessmap_fragment>', 'float roughnessFactor = vKind.y / 255.;', '#include <metalnessmap_fragment>', 'float metalnessFactor = way > .5 && way < 1.5 ? 1. : 0.;',
  '#include <normal_fragment_maps>', /* glsl */`#include <normal_fragment_maps>
  if (layer > 0 && layer < 5) {      // stone, plaster, clay, wood: laid on from the side the surface faces, in metres of the street
    vec3 nw = normalize((vec4(normal, 0.) * viewMatrix).xyz), an = abs(nw), dx = dFdx(vW), dy = dFdy(vW), T, B2; vec2 q, qx, qy;
    if (an.y > .6) { q = vW.xz; qx = dx.xz; qy = dy.xz; T = vec3(1., 0., 0.); B2 = vec3(0., 0., 1.); } else if (an.x > an.z) { q = vW.zy; qx = dx.zy; qy = dy.zy; T = vec3(0., 0., 1.); B2 = vec3(0., 1., 0.); } else { q = vW.xy; qx = dx.xy; qy = dy.xy; T = vec3(1., 0., 0.); B2 = vec3(0., 1., 0.); }
    float k = 1. / SIZE[layer - 1]; if (layer == 4) q = q.yx; vec3 d = textureGrad(detail, vec3(q * k, float(layer - 1)), qx * k, qy * k).rgb; vec3 broad = textureGrad(detail, vec3(q * k * .173 + .37, float(layer - 1)), qx * k * .173, qy * k * .173).rgb; float wide = broad.b;
    diffuseColor.rgb *= mix(1., d.b * 2., layer == 3 ? .8 : 1.) * mix(1., wide * 2., .8);
    vec2 slope = (d.rg - .5) * 2. + (broad.rg - .5) * (layer == 2 ? 1.4 : .5); nw = normalize(nw + (T * slope.x + B2 * slope.y) * (layer == 2 ? .9 : .7)); normal = normalize((viewMatrix * vec4(nw, 0.)).xyz);
  }
#ifdef FACADE
  if (layer == 6 && tiles.a > 20.5) {      // patterns 21 to 28: parts/walls/formulas.js
    vec2 p = vUv2 * wall.xy, w = fwidth(p); float e = .6 * max(w.x, w.y) + 1e-5; vec3 g = diffuseColor.rgb, k = tiles.rgb, c = g; ${CHOOSE}
    vec2 id = floor(p / .14); diffuseColor.rgb = c; roughnessFactor = .24; normal = normalize(normal + (viewMatrix * vec4(0., sh(id) - .5, sh(id + 7.) - .5, 0.)).xyz * .022 * (1. - smoothstep(.02, .08, e))); }
  else if (layer == 6) {      // glazed tiles, 14 cm square; from far their mean colour
    vec2 p = vUv2 * wall.xy / .14, id = floor(p), q = abs(fract(p) - .5), w = fwidth(p); float far = clamp(max(w.x, w.y) * 1.6 - .25, 0., 1.), h = fract(sin(dot(id, vec2(12.99, 78.23))) * 43758.5), h2_ = fract(h * 91.7), e = max(w.x, w.y) * .7 + .01, m;
    if (tiles.a > 19.5) {      // 20: yellow flower in dark leaves, blue curls where four tiles meet (Rua da Conceição 109 to 119; parts/walls/next/star.py draws the same formula)
      vec2 c = abs(fract(p) - .5), k = .5 - c; float r = length(c), hi = max(c.x, c.y), lo = min(c.x, c.y), out_ = smoothstep(.27 - e, .27 + e, r), gold = smoothstep(.125 + e, .125 - e, hi), leaf = smoothstep(e, -e, r - .225 - .075 * cos(8. * atan(c.y, c.x + 1e-5))) * (1. - gold);
      m = max(smoothstep(.034 + e, .034 - e, abs(length(k - .15) - .09)) * smoothstep(-.02 - e, -.02 + e, max(k.x, k.y) - .15), max(smoothstep(.11 + e, .11 - e, k.x + k.y), smoothstep(.03 + e, .03 - e, hi - lo) * out_)); m = max(m, smoothstep(.03 + e, .03 - e, abs(lo - .06)) * smoothstep(.05 + e, .05 - e, abs(hi - .38))) * (1. - gold) * (1. - leaf);
      diffuseColor.rgb = mix(mix(diffuseColor.rgb, vec3(.010, .022, .047), mix(leaf, .11, far)), vec3(.52, .26, .012), mix(gold, .06, far)); }
    else if (tiles.a < 1.5) { float a = q.x + q.y, c = length(q - .5); m = max(smoothstep(.36 + e, .36 - e, a) * smoothstep(.20 - e, .20 + e, a), max(smoothstep(.10 + e, .10 - e, a), smoothstep(.24 + e, .24 - e, c))); }
    else if (tiles.a < 2.5) { m = max(smoothstep(.09 + e, .09 - e, abs(q.x - q.y)), smoothstep(.42 - e, .42 + e, max(q.x, q.y))); }
    else if (tiles.a > 3.5) { vec2 t = fract(p); float up = vUv2.y * wall.y, tri = smoothstep(1. - e * 1.4, 1. + e * 1.4, t.x + t.y); m = tri;
      if (tiles.a > 4.5 && tiles.a < 5.5) { if (up < 7.7) { float s = fract((p.y + abs(fract(p.x * .5) - .5) * 2.) * .5); m = smoothstep(.25 + e * .5, .25 - e * .5, abs(s - .5)); } else if (up > 14.2) m = step(.72, h) * smoothstep(.10 + e, .10 - e, abs(t.x - t.y)); }
      if (tiles.a > 6.5) { float r = length(q), a = atan(t.y - .5, t.x - .5); m = max(smoothstep(.06 + e, .06 - e, abs(r - .30 - .05 * cos(8. * a))), smoothstep(.13 + e, .13 - e, r) * smoothstep(.05 - e, .05 + e, r)); float rust = smoothstep(.17 + e, .17 - e, length(.5 - q)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.27, .12, .085), mix(rust, .10, far)); m *= 1. - rust; } }
    else m = max(smoothstep(.16 + e, .16 - e, min(q.x, q.y)) * smoothstep(.40 + e, .40 - e, max(q.x, q.y)), smoothstep(.12 + e, .12 - e, length(q - .5)));
    diffuseColor.rgb = mix(diffuseColor.rgb, tiles.rgb, mix(m, tiles.a > 19.5 ? .25 : .44, far)) * mix(.86 + .24 * h, .98, far); float joint = max(smoothstep(.5 - .025 - w.x, .5 - .01, q.x), smoothstep(.5 - .025 - w.y, .5 - .01, q.y)) * (1. - far); diffuseColor.rgb *= 1. - .40 * joint; if (h2_ > .996) diffuseColor.rgb = mix(vec3(.30, .28, .25), diffuseColor.rgb, far);
    roughnessFactor = mix(.22, .5, max(joint, far)); normal = normalize(normal + (viewMatrix * vec4(0., h - .5, h2_ - .5, 0.)).xyz * .022 * (1. - far)); }
  { vec4 d = mix(texture2D(dirt, vUv2), vec4(.88), smoothstep(.5, .7, abs(inverseTransformDirection(normalize(vNormal), viewMatrix).y))); diffuseColor.rgb *= d.rgb * d.rgb * 1.3; roughnessFactor = min(1., roughnessFactor + .25 * (1. - d.g));
    if (wall.z > .5 && layer == 1) { vec2 p = vUv2 * wall.xy, w = fwidth(p); if (p.y < wall.w) {      // blocks of 1.1 x 0.51 m with real, thin joints; each block its own tone
      float lod = max(0., log2(563. * max(w.x, w.y))); p += (textureLod(detail, vec3(p * .55, 0.), lod).rg - .5) * .022; float row = floor((p.y - .55) / .51), long_ = .85 + .6 * fract(sin(row * 41.3 + wall.x) * 951.7), u = p.x / long_ + fract(sin(row * 17.9 + wall.x) * 417.3), gone = smoothstep(.40, .62, textureLod(detail, vec3(p * .23 + .4, 0.), lod).b); vec2 id = vec2(floor(u), row), e = vec2(abs(fract(u + .5) - .5) * long_, abs(fract((p.y - .55) / .51 + .5) - .5) * .51); float h = fract(sin(dot(id, vec2(12.99, 78.23)) + wall.x) * 43758.5);
      vec2 j = smoothstep(vec2(.005) + w, vec2(.002), e) * min(vec2(1.), .009 / max(w, vec2(.0001))); diffuseColor.rgb *= (.80 + .32 * h) * (1. - mix(.60, .18, gone) * max(j.x * step(w.x, .05), j.y)); } } }
#endif
  float shade = clamp(vCol.a, 0., 1.);
#ifdef VEIL
  shade = 1.;
#endif
      // on slivers thinner than a pixel it runs far past 0..1 and shows as white dots
  bool lit = way > 1.5 && way < 2.5; if (lit) { shade = 1.; roughnessFactor = 1.; }`,
  '#include <emissivemap_fragment>', 'if (lit) { float lamp = smoothstep(.12, .3, max(diffuseColor.r, max(diffuseColor.g, diffuseColor.b))); totalEmissiveRadiance = mix(vec3(dot(diffuseColor.rgb, vec3(.3, .5, .2))), diffuseColor.rgb, mix(.75, 1., lamp)) * mix(1.95, 4., lamp); diffuseColor.rgb = vec3(0.); }',
    '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= shade; reflectedLight.indirectSpecular *= shade * shade * (lit ? 0. : way > 2.5 ? .15 : 1.); if (way > 2.5) reflectedLight.indirectDiffuse += diffuseColor.rgb * 1.3 * volume(vW + vec3(0., 1.5, 0.), -normalize((vec4(normal, 0.) * viewMatrix).xyz));      // cloth: the light from its other side comes through');
const UV2 = s => put(s, 'varying vec3 vW;', 'varying vec3 vW; varying vec2 vUv2;', '#include <uv_vertex>', '#include <uv_vertex>\n vUv2 = uv;');
export function solid(defines = {}, dirt, wall, tiles, much = 0) {      // much: how worn, 0 as before, .15 restored .. 1.6 neglected (parts/walls)
  const m = new THREE.MeshStandardMaterial({ roughness: 1 }); m.defines = { ...m.defines, OPAQUE: '', ...defines }; m.shadowSide = THREE.FrontSide;
  return wearHouse(hook(m, s => SOLID_V(UV2(s)), SOLID_F, dirt ? { dirt: { value: dirt }, wall: { value: wall }, tiles: { value: tiles } } : {}, 'city' + Object.keys(defines)), much);
}

// Printed signs and posters, all from one sheet (signs.py)
export function sign(map) {
  const m = new THREE.MeshStandardMaterial({ map, alphaTest: .5, roughness: .45 }); m.defines.OPAQUE = ''; return hook(m, s => s, s => s, {}, 'citysign');
}
// Upstairs panes: the kit's sheet of 16 dim rooms, moved a hand's width behind the glass, and the street mirrored on top. acol.r tells the panes apart.
export function glass() {
  const m = new THREE.MeshPhysicalMaterial({ roughness: .03, ior: 1.8 }); m.defines.OPAQUE = '';
  return hook(m, s => put(UV2(s), '#include <common>', '#include <common>\nattribute vec4 acol, alook; flat varying vec2 vPane;', '#include <begin_vertex>', '#include <begin_vertex>\n vPane = vec2(acol.r, alook.w);'), s => put(s, '#include <common>', '#include <common>\nuniform sampler2D rooms; varying vec2 vUv2; flat varying vec2 vPane;      // flat: rounding at the edge of a pane would pick another room for single pixels\nfloat h1(float x) { return fract(sin(x * 91.17) * 43758.5453); }',
    '#include <normal_fragment_maps>', /* glsl */`#include <normal_fragment_maps>
    { vec3 nw = normalize((vec4(normal, 0.) * viewMatrix).xyz), U = normalize(cross(vec3(0., 1., 0.), nw)), d = normalize(vW - cameraPosition); float into = max(-dot(d, nw), .12); vec2 uvr = vUv2 + vec2(dot(d, U) / 1.2, d.y / 2.2) / into * .13; uvr = clamp(uvr, .03, .97); if (h1(vPane.y) > .5) uvr.x = 1. - uvr.x;
      float cell = floor(h1(vPane.y + 3.1) * 16.); vec2 size = vec2(textureSize(rooms, 0)); vec2 a = dFdx(vUv2) / 4., b = dFdy(vUv2) / 4.; diffuseColor.rgb = pow(textureGrad(rooms, (vec2(mod(cell, 4.), floor(cell / 4.)) + uvr) / 4., a, b).rgb, vec3(2.2)) * .8;
      float p = h1(vPane.x * 7. + vPane.y) - .5, r = h1(vPane.x * 13. + vPane.y * 3.) - .5; nw = normalize(nw + U * p * .018 + vec3(0., r * .014, 0.) + .0012 * vec3(0., sin(vW.y * 7. + vW.z * 4.3), sin(vW.z * 5.1 + vW.x * 3.7 + vW.y * 3.))); normal = normalize((viewMatrix * vec4(nw, 0.)).xyz); }`), {}, 'cityglass');
}
// The other upstairs panes, for rows that ask for them (parts/windows): rooms, curtains and the houses opposite, computed. alook.w is the window's number.
export function windows(across) {
  const m = new THREE.MeshPhysicalMaterial({ roughness: .04 }); m.defines.OPAQUE = '';
  return hook(m, s => put(UV2(s), '#include <common>', '#include <common>\nattribute vec4 acol, alook; flat varying vec2 vPane;', '#include <begin_vertex>', '#include <begin_vertex>\n vPane = vec2(acol.r, alook.w);'),
    s => paneShader(s, { at: 'vUv2 * vec2(1.25, 2.2)', size: 'vec2(1.25, 2.2)', id: 'vPane.y', pane: 'vPane.y + vPane.x * 7.' }, 'varying vec2 vUv2; flat varying vec2 vPane;'), { winAcross: { value: across } }, 'citywindows');
}
export function pane() {      // shop glass and lamp glass: only mirrors
  const m = new THREE.MeshPhysicalMaterial({ roughness: .03, ior: 1.9, transparent: true, opacity: .05, color: 0, depthWrite: false }); m.defines.GLASS = ''; m.defines.PROBE = 'probeAt';
  return hook(m, s => s, s => put(s, '#include <common>', '#include <common>\nuniform samplerCube sharp; uniform sampler2DArray detail;', '#include <lights_physical_pars_fragment>', /* glsl */`#include <lights_physical_pars_fragment>
vec3 streetIn(vec3 R) {      // parasols and tables stand between the picture's eye and the ground: drawn sharp they fold and break there, so the low part is soft
  vec3 c = textureCube(sharp, R).rgb;
#ifdef ENVMAP_TYPE_PMREM
  c = mix(c, textureLod(envMap, envMapRotation * R, roughnessToMip(.36)).rgb, lowHit);
#endif
  return c; }`, '#include <aomap_fragment>', /* glsl */`{      // mirror the street in full sharpness, each pane a little out of true
      vec3 V = normalize(vW - cameraPosition), N = normalize((vec4(normal, 0.) * viewMatrix).xyz); N = normalize(N + .0035 * vec3(sin(vW.z * 2.1 + vW.y * 1.3), sin(vW.y * 2.7 + vW.z * .9 + vW.x), sin(vW.x * 2.3 + vW.y * 1.1))); vec3 R = reflect(V, N); R = around(vW, R); reflectedLight.indirectSpecular = (.08 + .92 * pow(1. - min(abs(dot(V, N)), 1.), 5.)) * streetIn(R); vec2 g = vec2(vW.x + vW.z, vW.y); float dust = smoothstep(.46, .66, texture(detail, vec3(g * vec2(.9, .28), 1.)).b) * (.35 + .65 * smoothstep(1.5, .3, vW.y)) + .25 * smoothstep(.5, .7, texture(detail, vec3(g * 2.3, 0.)).b); reflectedLight.indirectSpecular += dust * .035 * volume(vW, N); }`), {}, 'citypane')      // dust: wiped, rained on, touched;
}

// ---------- paving
// One 2 m square of small hand-cut stones, drawn once on the graphics card: r height, g b way to the stone's middle, a a random number per stone.
export const STONES = /* glsl */`varying vec2 uv_; const float N = 30.;
vec2 h2(vec2 p) { p = mod(p, N); return fract(sin(vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)))) * 43758.5453); }
void main() { vec2 p = uv_ * N; p.y += .30 * sin(uv_.x * 6.28318 * 2. + 1.) + .13 * sin(uv_.x * 6.28318 * 5.); p.x += .15 * sin(uv_.y * 6.28318 * 3.);      // squarish stones in rows that wander, as the paver laid them
  float best = 9.; vec2 m = vec2(0.), id = vec2(0.); float r0 = floor(p.y);
  for (int y = -1; y <= 1; y++) { float row = r0 + float(y), shift = h2(vec2(row, 11.)).x, c0 = floor(p.x - shift);
    for (int x = -1; x <= 1; x++) { vec2 g = vec2(c0 + float(x), row), a = h2(g), b = h2(g + vec2(1., 0.)), c = h2(g + 7.); float l = g.x + shift + (a.x - .5) * .44, r = g.x + 1. + shift + (b.x - .5) * .44, gap = .015 + .05 * c.x * c.x;
      vec2 mid = vec2((l + r) * .5, row + .5 + (a.y - .5) * .12), half_ = vec2((r - l) * .5 - gap, .5 - .015 - .055 * c.y * c.y), d = p - mid; float w = (c.x - .5) * .22; d = vec2(d.x + w * d.y, d.y - w * d.x + (c.y - .5) * .18 * d.x); float round_ = .10 + .10 * a.y; vec2 q = abs(d) - half_ + round_; float s = length(max(q, 0.)) + min(max(q.x, q.y), 0.) - round_;
      if (s < best) { best = s; m = mid - p; id = g; } } }
  float h = smoothstep(.015, -.13, best) * (.86 + .14 * h2(id + 3.).x); gl_FragColor = vec4(h, m * .5 + .5, h2(id).x); }`;
export function paving(extra) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1 }); m.defines.OPAQUE = '';
  return hook(m, s => s, s => put(s, 'float eastOf(vec3 w)', /* glsl */`
uniform sampler2D stones, chain, band, laid, key; uniform float laidAt; uniform highp sampler2DArray detail; uniform vec4 bands[6]; uniform int nBands; uniform vec4 crossings; uniform vec2 sideHalf;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float line(float x, float half_, float w) { return smoothstep(half_ + w, half_ - w, abs(x)); }
// what lies where: x dark stone 0..1, y slab stone 0..1, z kind of slab
const float SILL = 101.4, SLABS = 2.19;      // where Rossio's floor ends; three rows of slabs follow in the mouth of Rua Augusta (photo 223)
vec3 lay(vec2 p, float w) {      // p: metres across (east) and along (south)
  float a = abs(p.x), dark = 0., slab = 0., kind = 0.; w = max(w, .0008);
  float y2 = p.y - .0187 * max(0., p.x - 6.62);      // the side streets run a little askew
  float cross_ = 0.; for (int i = 0; i < 7; i++) cross_ = max(cross_, step(sidesAt(i).x, y2) * step(y2, sidesAt(i).y));
  if (p.x > axis.w) { float t = p.x - axis.z; if (abs(t) <= 6.62) {      // Rua da Prata: a dark line and a Greek key along each kerb (photos 155, 169, 144)
    float d = t > 0. ? t - 4.35 : -2.60 - t, k0 = t > 0. ? .82 : 2.27; vec2 u = vec2((d - k0) / .96, p.y / 1.52); dark = t > 0. ? line(d - .395, .125, w) : line(d - 1.77, .15, w); if (u.x > 0. && u.x < 1.) dark = max(dark, w > .02 ? texture2D(key, u).r : smoothstep(.35, .65, textureLod(key, u, 0.).r)); return vec3(dark, 0., 0.); } }
  float K = p.x > 0. ? .37 : 0., c1 = floor(p.y / 1.05 + K + .8), up = 4.05 + .030 * (hash(vec2(c1, 3.)) - .5), lo = 3.70 + .024 * (hash(vec2(c1, 5.)) - .5);      // no two kerb stones are equally wide
  if (p.x < axis.w && p.y < (a < 6.85 ? SILL - .4 : SILL)) { if (p.y > 99.2) return vec3(0.); return vec3(p.y < 92. ? 1. : 0., 0., 0.); }
  if (a < 6.85 && p.y < SILL + SLABS) return vec3(0., 1., 3.);
  if (a > 6.62 && cross_ > .5) {      // side street: dark lines along both walls, plain stones between them (photo 318)
    float e = 9.; for (int i = 0; i < 7; i++) e = min(e, min(abs(y2 - sidesAt(i).x), abs(y2 - sidesAt(i).y)));
    return vec3(max(max(line(e - .40, .10, w), line(e - 1.75, .13, w)), e > 1.75 ? line(a - 6.75, .13, w) : 0.), 0., 0.); }
  if (p.x > 32.9 && p.x < 39.75) { float e = min(p.x - 32.9, 39.75 - p.x); return vec3(max(line(e - .40, .10, w), line(e - 1.75, .13, w)), 0., 0.); }      // Rua dos Correeiros
  if (a > 6.62) return vec3(line(a - 6.75, .13, w), 0., 0.);
  if (cross_ > .5) { float e = 9.; for (int i = 0; i < 7; i++) e = min(e, min(abs(p.y - sidesAt(i).x - .45), abs(p.y - sidesAt(i).y + .45))); return vec3(line(e, .14, w), 0., 0.); }
  if (a > 6.42) return vec3(0., 1., 1.);
  if (a > up) { float s = a - 4.05; dark = max(1. - smoothstep(.25 - w, .25 + w, s), smoothstep(2.12 - w, 2.12 + w, s)); vec2 u = vec2((s - .25) / 1.87, p.y / 3.05); if (p.x < 0.) u.y = -u.y; if (p.x < 0. && abs(p.y - laidAt) < 1.15 && s > .27 && s < 2.1) return vec3(texture2D(laid, clamp(vec2((laidAt - p.y) / 1.5 + .5, (s - .36) / .5), 0., 1.)).r, 0., 0.); dark = max(dark, w > .02 ? texture2D(chain, u).r : smoothstep(.35, .65, textureLod(chain, u, 0.).r)); return vec3(dark, 0., 0.); }
  if (a > lo) return vec3(0., 1., 2.);
  if (a > 3.40) return vec3(1., 0., 0.);
  float near = 99.; vec2 q = vec2(0.); for (int i = 0; i < nBands; i++) { float d = p.y - max(bands[i / 4][i % 4], SILL + SLABS + 1.6); if (abs(d) < abs(near)) near = d; }
  if (abs(near) < 1.55) { dark = line(abs(near) - 1.40, .13, w); if (abs(near) < 1.27) { vec2 u = vec2(p.x / 6.8 + .5, near / 2.54 + .5); dark = max(dark, w > .02 ? texture2D(band, u).r : smoothstep(.35, .65, textureLod(band, u, 0.).r)); } return vec3(dark, 0., 0.); }
  vec2 g = vec2((p.x + 3.4) / 4.533 + p.y / 5.1, (p.x + 3.4) / 4.533 - p.y / 5.1); g = abs(fract(g + .5) - .5) * 3.39; dark = max(line(g.x, .11, w), line(g.y, .11, w)); return vec3(dark, 0., 0.);
}
float eastOf(vec3 w)`.replace('// what lies where', 'uniform vec2 sides[7]; vec2 sidesAt(int i) { return sides[i]; }\n// what lies where'),
    '#include <roughnessmap_fragment>', 'float roughnessFactor = .6;', '#include <normal_fragment_maps>', /* glsl */`#include <normal_fragment_maps>
  float open = 1., polish = 0.;
  { vec2 p = vec2(eastOf(vW), vW.z), dx = dFdx(p), dy = dFdy(p); if (abs(p.x) > 3.3) p.x += .016 * (fract(sin(floor(p.y / 1.05 + .37) * 71.3) * 917.3) - .5);      // the kerb was never laid quite straight
    float w = .5 * length(max(abs(dx), abs(dy))), foot = sqrt(length(dx) * length(dy)), size_ = 2.;
    if (abs(p.x - axis.z) > 6.7) { float y2 = p.y - .0187 * max(0., p.x - 6.62), in_ = -1.; for (int i = 0; i < 7; i++) in_ = max(in_, min(y2 - sidesAt(i).x, sidesAt(i).y - y2)); if (in_ > (abs(p.x) < 6.62 ? .45 : 1.75)) size_ = 3.; }      // where vans drive, in and across the side streets, the stones are cut half as big again (photo 318); the change lies under the dark line
    vec2 q = p / size_, qx = dx / size_, qy = dy / size_; vec4 st = textureGrad(stones, q, qx, qy), at = textureLod(stones, q, 0.); vec2 mid = p + (at.gb - .5) * 2. * (size_ / 30.);
    vec3 l0 = lay(mix(mid, p, p.x < -3.3 && abs(p.y - laidAt) < 1.15 ? .85 : .42), .0008), l1 = lay(p, w); float far = smoothstep(.015, .045, foot), soft = smoothstep(.005, .022, foot); if (l0.y != l1.y) l0 = l1; vec3 l = l1.y > .5 ? l1 : mix(l0, l1, far);
    vec3 nw = vec3(0., 1., 0.); vec2 slope = vec2(0.); vec3 big = textureGrad(detail, vec3(p * .11, 0.), dx * .11, dy * .11).rgb, fine = textureGrad(detail, vec3(p * .9, 0.), dx * .9, dy * .9).rgb; float worn = big.b * 2.; vec2 pq = p * .021; worn *= mix(1., textureGrad(detail, vec3(pq + .3, 1.), dx * .021, dy * .021).b * 2., .8);
    if (l.y > .5) {      // slabs: kerb, sill along the houses, the pinkish strip at Rossio's end
      vec2 size = l.z > 2.5 ? vec2(1.15, .73) : vec2(9., 1.05), cell = vec2(p.x, p.y) / size; if (l.z > 2.5) { cell.y = max(p.y - SILL, .04) / size.y; float row = floor(cell.y); size.x *= .85 + .5 * hash(vec2(row, 5.)); cell.x = p.x / size.x + hash(vec2(row, 9.)); } else cell += vec2(p.x > 0. ? 3. : 0., (p.x > 0. ? .37 : 0.) + l.z * .4); vec2 id = floor(cell), f = abs(fract(cell) - .5) * size; float tone = hash(id + l.z);
      vec2 toEdge = size * .5 - f; float joint = l.z > 2.5 ? min(toEdge.x, toEdge.y) : min(toEdge.y, l.z > 1.5 ? min(abs(abs(p.x) - 3.70), abs(abs(p.x) - 4.05)) : 1.); { float bite = textureGrad(detail, vec3(p * .43 + .2, 0.), dx * .43, dy * .43).b, crack = hash(id + 31.) > (l.z > 2.5 ? .93 : .80) ? abs(dot(fract(cell) - .5, normalize(vec2(.35, 1.))) * 1.05 + .05 * (bite - .5)) : 1.; joint = min(joint - .035 * smoothstep(.52, .75, bite), crack); }      // knocked edges, here and there a broken slab
      joint = smoothstep(.004 - w, .012 + w, joint);
      float kind = hash(id + 5.); vec3 c = l.z > 2.5 ? kind < .38 ? vec3(.345, .270, .230) : kind < .68 ? vec3(.350, .300, .225) : vec3(.330, .305, .265) : vec3(.40, .37, .31); diffuseColor.rgb = c * (.68 + .42 * tone) * mix(1., worn, .5) * (fine.b * 2.) * mix(.35, 1., joint);
      if (l.z > 2.5) { float blot = textureGrad(detail, vec3(p * .37 + .6, 1.), dx * .37, dy * .37).b, edge_ = exp(-max(0., min(toEdge.x, toEdge.y)) / .05); diffuseColor.rgb *= mix(1., smoothstep(.25, .70, blot) * .62 + .62, .9) * (1. - .28 * edge_ * smoothstep(.3, .6, big.b)); }      // trodden dirt: blotches, darker towards the joints
      roughnessFactor = .5 - .1 * tone; slope = (fine.rg - .5) * .25 + (vec2(hash(id + 11.), hash(id + 17.)) - .5) * .05;
    } else {
      float r0 = mix(at.a, .5, far), top = mix(st.r, .80, smoothstep(.02, .05, foot));
      vec3 light = mix(vec3(.44, .345, .205), vec3(.60, .49, .31), r0) * (r0 > .93 ? .72 : 1.), black = vec3(.050, .052, .056) * (.7 + .8 * r0); light *= 1. - .20 * far; light *= mix(1., .80 + .40 * textureGrad(detail, vec3(p * .31 + .11, 1.), dx * .31, dy * .31).b, .9); light = mix(light, dot(light, vec3(.3, .55, .15)) * vec3(1.04, 1., .89), .85 * (1. - smoothstep(106., 150., p.y)) * step(p.x, axis.w));      // Rossio's stones are greyer: the yellow comes in over the first houses
      vec3 c = mix(light, black, l.x);
      float over = 0.; { float y2 = p.y - .0187 * max(0., p.x - 6.62) + 2.4 * (big.b - .5); for (int i = 0; i < 7; i++) over = max(over, smoothstep(sidesAt(i).x - 1.4, sidesAt(i).x - .3, y2) * (1. - smoothstep(sidesAt(i).y - .5, sidesAt(i).y + .6, y2))); }
      if (over > 0.) {      // where the side streets cross, the sun lies on it: vans and feet have left dirt, dips and mended places that show from the whole block away (photo 318)
        float n1 = textureGrad(detail, vec3(p * .083 + .2, 1.), dx * .083, dy * .083).b, n2 = textureGrad(detail, vec3(p * vec2(.21, .34) + .7, 1.), dx * vec2(.21, .34), dy * vec2(.21, .34)).b, dip = smoothstep(.54, .66, n1 + .35 * (n2 - .5)), rows = textureGrad(detail, vec3(p * vec2(.16, 1.1), 0.), dx * vec2(.16, 1.1), dy * vec2(.16, 1.1)).b;
        float gap_ = smoothstep(.80, .35, textureGrad(stones, q, qx * .5, qy * .5).r) * (1. - smoothstep(.06, .16, foot));      // joints, drawn one step sharper than the rest so that they carry down the block
        c *= mix(1., mix(.72, .46, soft) * clamp(1. + 5. * (n1 - .5) + 4. * (n2 - .5) + 2.5 * (rows - .5), .50, 1.45) * (1. - .45 * dip) * (1. - .55 * gap_), over); }
      { vec2 m = mix(mid, p, soft); float a = textureGrad(detail, vec3(m * .061 + .55, 1.), dx * .061, dy * .061).b + .5 * textureGrad(detail, vec3(m * .19 + .15, 1.), dx * .19, dy * .19).b - .25; c *= 1. + .16 * smoothstep(.55, .66, a) - .17 * smoothstep(.45, .34, a); }      // taken up and laid again: no straight edges, whole stones belong to the one or the other
      vec3 dust = mix(vec3(.13, .115, .095), vec3(.30, .265, .21), smoothstep(.35, .65, big.b + .5 * (fine.b - .5))); diffuseColor.rgb = mix(dust * (.75 + .5 * worn * .5), c * mix(1., fine.b * 2., .8), smoothstep(.15, .55, top)); diffuseColor.rgb *= mix(1., worn, .55); 
      float e = 2. / 1024.; vec2 hgt = vec2(textureGrad(stones, q + vec2(e, 0.), qx, qy).r, textureGrad(stones, q + vec2(0., e), qx, qy).r) - st.r;
      slope = -hgt * 1.1 * (1. - far) + (fract(vec2(at.a * 7.31, at.a * 13.7)) - .5) * .045 * (1. - soft) + (big.rg - .5) * .10; polish = smoothstep(.40, 1.05, worn) * mix(.45 + .4 * smoothstep(.2, .9, fract(at.a * 5.3)), .72, soft) * smoothstep(.3, .8, top);      // feet polish the tops of some stones, in some places
      roughnessFactor = mix(.70, .22, polish); open = mix(.62, 1., smoothstep(0., .6, top));
    }
    float wall = 6.55 - abs(acrossStreet(vW)); if (wall > 0. && lay(vec2(6.5, p.y - .0187 * max(0., p.x - 6.62)), .001).y > .5) { open *= 1. - .38 * exp(-wall / .35); diffuseColor.rgb *= 1. - .22 * exp(-wall / .25); }
    { vec2 g = floor(p * 2.1); vec2 o = fract(p * 2.1) - .5 - (vec2(hash(g), hash(g + 9.)) - .5) * .7; float spot = smoothstep(.032, .024, length(o) + .006 * sin(atan(o.y, o.x) * 3. + hash(g) * 6.)) * step(.62, hash(g + 4.)); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.085, .08, .075), spot * .75 * (1. - far)); }      // old chewing gum
    nw = normalize(vec3(slope.x, 1., slope.y)); normal = normalize((viewMatrix * vec4(nw, 0.)).xyz); }`,
    '#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= open; reflectedLight.indirectSpecular *= (.22 + 1.9 * polish) * open * open;'), extra, 'citypaving');
}

// ---------- the carriageway: asphalt with white paint. zebra: where the crossings are, metres south
export function road(zebra, middle) {
  const m = new THREE.MeshStandardMaterial({ roughness: 1 }); m.defines.OPAQUE = '';
  return hook(m, s => s, s => put(s, '#include <common>', /* glsl */`#include <common>
uniform highp sampler2DArray detail; uniform sampler2D setts; uniform float zebra[${zebra.length}]; uniform float middle; float band_(float x, float half_, float w) { return smoothstep(half_ + w, half_ - w, abs(x)); }`,
    '#include <roughnessmap_fragment>', 'float roughnessFactor = .82;', '#include <normal_fragment_maps>', /* glsl */`#include <normal_fragment_maps>
  { vec2 p = vec2(eastOf(vW) - axis.z, vW.z), dx = dFdx(p), dy = dFdy(p); float w = max(.004, .5 * length(max(abs(dx), abs(dy)))), far = smoothstep(.01, .05, w);
    vec3 fine = textureGrad(detail, vec3(p * 1.7, 0.), dx * 1.7, dy * 1.7).rgb, mid = textureGrad(detail, vec3(p * .31 + .2, 1.), dx * .31, dy * .31).rgb, big = textureGrad(detail, vec3(p * .043, 1.), dx * .043, dy * .043).rgb;
    bool side_ = p.y > 493.5 && p.y < 509.; float laid_ = smoothstep(w + .01, -w - .01, p.y - 117. - 3.2 * (big.r - .5) - 1.1 * (mid.g - .5)), open_ = 1. - laid_;      // Rua da Conceição runs across. Praça da Figueira's setts run on into the street's mouth and end where the asphalt was laid over them (photo 37)
    vec2 q = side_ ? vec2(p.y - 501.4 - .016 * (vW.x - 75.), vW.x) : p, dq = side_ ? vec2(length(vec2(dx.y, dy.y)), length(vec2(dx.x, dy.x))) : vec2(length(vec2(dx.x, dy.x)), length(vec2(dx.y, dy.y)));      // across and along the lanes
    float rail = side_ ? abs(q.x) - 1.47 : q.x - 2.30, lane_ = side_ ? 1e3 : q.x + .8;
    float grit = fract(sin(dot(floor(p * 90.), vec2(12.9898, 78.233))) * 43758.5453), wheel = open_ * max(exp(-pow((abs(lane_) - .75) / .28, 2.)), exp(-pow((abs(rail) - .78) / .22, 2.))), oil = open_ * max(exp(-pow(lane_ / .35, 2.)), .7 * exp(-pow(rail / .30, 2.)));
    vec3 c = vec3(.118, .120, .122) * (.62 + .76 * big.b) * (.74 + .52 * mid.b) * (.62 + .76 * fine.b) * mix(.62 + .76 * grit, 1., smoothstep(.002, .010, w)); c *= 1. + .22 * wheel * (.4 + mid.b) - .42 * oil * smoothstep(.40, .62, mid.b);      // the wheels polish the stones light, oil drips between them
    // the strip round the rails is younger and darker, laid in lengths; its edge is sealed with tar (photo 155)
    float n_ = floor(q.y / 27. + .3 * float(side_)), tone = fract(sin(n_ * 41.7 + 3.) * 4758.5), edge_ = abs(rail) - 1.16 - .10 * tone + .05 * (mid.r - .5), joint = abs(fract(q.y / 27. + .3 * float(side_) + .5) - .5) * 27.; float strip_ = open_ * smoothstep(w + .012, -w - .012, edge_);
    c *= mix(1., .58 + .26 * tone, strip_); float tar = open_ * max(smoothstep(.022 + w, .012, abs(edge_)) * smoothstep(.44, .56, mid.b), strip_ * smoothstep(.022 + w, .012, joint));
    // dug up and closed again: rectangles with a tar edge
    vec2 cell = vec2(2.35, 8.), id_ = floor(q / cell + vec2(.2, .37)), f_ = (fract(q / cell + vec2(.2, .37)) - .5) * cell; float h = fract(sin(dot(id_, vec2(41.3, 289.1))) * 4758.5), h2 = fract(h * 57.), h3 = fract(h * 311.);
    if (h > .58 && open_ > .5) { vec2 half_ = vec2(.35 + .72 * h2, .5 + 3.1 * h3 * h3), d2 = abs(f_) - half_; float d = max(d2.x, d2.y); c *= mix(1., h2 > .75 ? 1.28 : .62 + .2 * h3, smoothstep(w + .01, -w - .01, d)); tar = max(tar, smoothstep(.020 + w, .010, abs(d)) * .8); }
    // cracks, some of them filled with tar: lines where a slow noise crosses its middle
    float cn = textureGrad(detail, vec3(p * .11 + .6, 1.), dx * .11, dy * .11).b, cm = abs(cn - .5) / max(fwidth(cn), 1e-5) * 2. * w, some = smoothstep(.50, .62, big.r); tar = max(tar, open_ * smoothstep(.016 + w, .004, cm) * some * .85 * smoothstep(.05, .02, w));
    float cn2 = textureGrad(detail, vec3(p * .37 + .1, 1.), dx * .37, dy * .37).b; c *= 1. - open_ * .45 * smoothstep(.004 + w, .001, abs(cn2 - .5) / max(fwidth(cn2), 1e-5) * 2. * w) * smoothstep(.5, .62, big.g) * (1. - far);
    vec2 di = floor(p * .9), dp = fract(p * .9) - .5; float dh = fract(sin(dot(di, vec2(127.1, 311.7))) * 43758.5); c *= 1. - open_ * .5 * step(.90, dh) * smoothstep(.10 + .12 * fract(dh * 91.), .02, length((dp - .5 * (vec2(fract(dh * 170.), fract(dh * 370.)) - .5)) * (side_ ? vec2(.45, 1.) : vec2(1., .45))) + .16 * (mid.g - .5));      // drops of oil
    // the square's setts: its picture is 7.5 m along the rows and 33 rows (3.4375 m) up, in strips of 9, 9, 9 and 6 rows, each shifted (parts/figueira/ground.py)
    { float up_ = -p.y / 3.4375, n9 = floor(fract(up_) * 33. / 9.) + 4. * floor(up_); vec4 s_ = textureGrad(setts, vec2(vW.x / 7.5 + fract(sin(n9 * 12.9898) * 43758.5), up_), vec2(dx.x / 7.5, -dx.y / 3.4375), vec2(dy.x / 7.5, -dy.y / 3.4375)); c = mix(c, s_.rgb * (.8 + .4 * big.b), laid_ * s_.a); }
    c = mix(c, vec3(.021, .021, .022), tar * .8);
    c = mix(c, vec3(.115, .092, .062) * (.6 + .8 * fine.b), open_ * .5 * exp(-pow((abs(abs(rail) - .48) - .06) / .05, 2.)) * smoothstep(.50, .66, mid.b));      // sand and rust beside the rails
    float paint = 0.; if (p.x > -2.6 && p.x < 4.35) { float close_ = 1e3; for (int i = 0; i < ${zebra.length}; i++) { float d = p.y - zebra[i]; if (abs(d) < abs(close_)) close_ = d; }
      paint = band_(close_, 1.5, w) * band_(abs(fract(p.x + .35) - .5) - 0., .26, w) * step(-2.35, p.x) * step(p.x, 4.1); paint = max(paint, band_(close_ - 3.5, .17, w) * step(-2.4, p.x) * step(p.x, 4.15));
      if (p.y > 120. && p.y < 636. && !(p.y > 484. && p.y < 509.)) { float before_ = step(3.5, close_) * step(close_, 13.); paint = max(paint, band_(p.x - middle, .055, w) * step(4., abs(close_)) * max(before_, band_(mod(p.y, 4.6) - 2.3, .95, w))); } }
    if (side_) { float x = eastOf(vW); paint = max(paint, band_(abs(fract(q.x + .5) - .5), .25, w) * band_(x, 4.6, w) * step(abs(q.x + .45), 3.0)); paint = max(paint, max(band_(x + 7.4, .2, w) * step(-.35, q.x), band_(x - 7.4, .2, w) * step(q.x, -.55)) * step(abs(q.x + .45), 3.1)); }      // where Rua Augusta crosses (photo 341), with the line to stop at on each lane's own side
    paint *= smoothstep(.20, .42, mid.b + .35 * (fine.b - .5) + .12) * (1. - .35 * wheel * mid.b); diffuseColor.rgb = mix(c, vec3(.60, .60, .57) * (.8 + .3 * fine.b), paint * .93); roughnessFactor = mix(mix(mix(.92, .74, wheel * .6), .5, tar * .7), .6, paint);
    vec2 slope = (fine.rg - .5) * .5 * (1. - far) + (mid.rg - .5) * .12; normal = normalize((viewMatrix * vec4(normalize(vec3(slope.x, 1., slope.y)), 0.)).xyz); }`,
    '#include <aomap_fragment>', 'reflectedLight.indirectSpecular *= .4; reflectedLight.directSpecular *= .25;')      /* rough stone in tar hardly shines: with the full sheen sunlit asphalt looks like concrete */, { zebra: { value: zebra }, middle: { value: middle } }, 'cityroad');
}
