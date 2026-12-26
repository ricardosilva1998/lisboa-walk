// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The river Tagus and all water by the shore, for every page. One line, before the first picture is drawn:
//   import { addRiver } from '/parts/river/water.js';  const river = addRiver(scene, { level: -10, toSun, sky, cull: far.cull });
// It works by itself from then on (scene.onBeforeRender). It reads the shore, the depth and the shadows from whatever stands in the scene, so a new quay, step, beach or pillar needs nothing here.
// Our metres: x east, y north, z up are x, -z, y here. NOTES.md explains every step.
import * as THREE from 'three';

// the river lies only south of this line (metres east, north), 8 m or so inland of every quay, dock and beach: gardens and pits in the city lie as low as the water, and the sheet of water runs on under the land. From the river's outline in the map
const SHORE = [[-17200, 745], [-10300, 1010], [-9150, 980], [-8900, 860], [-8700, 780], [-8450, 670], [-8400, 631], [-8250, 663], [-8095, 486], [-8065, 491], [-8035, 451], [-7945, 570], [-7605, 123], [-7600, 10], [-7450, -30], [-7300, -8], [-7255, -129], [-7165, -168], [-6985, -168], [-6975, -280], [-6820, -269], [-6815, -241], [-6805, -125], [-6600, -153], [-6595, -287], [-6150, -338], [-6145, -232], [-5912, -232], [-5710, -250], [-5705, -365], [-3835, -555], [-3805, -408], [-3470, -408], [-3465, -683], [-3200, -707], [-3195, -453], [-3185, -381], [-2325, -480], [-2210, -590], [-2170, -563], [-2030, -619], [-1990, -537], [-1825, -549], [-1810, -493], [-1685, -501], [-1680, -602], [-1645, -617], [-1635, -526], [-1025, -586], [-855, -763], [-300, -811], [-70, -801], [110, -803], [125, -893], [175, -925], [340, -886], [350, -826], [655, -779], [665, -837], [695, -844], [705, -881], [836, -832], [838, -715], [913, -715], [915, -802], [1110, -728], [1770, -280], [2030, -169], [2290, 8], [2500, 140], [3000, 700], [3800, 1900], [5000, 4500], [6000, 7500], [8000, 40000]]; // the last points: upstream, roughly, so the estuary stays
const SHORE_Y = /* glsl */ `float shoreY_(float x) { const vec2 k[${SHORE.length}] = vec2[](${SHORE.map(([a, b]) => `vec2(${a}., ${b}.)`).join()}); int a = 0, b = ${SHORE.length - 1}; for (int i = 0; i < ${Math.ceil(Math.log2(SHORE.length))}; i++) { int m = (a + b) / 2; if (k[m].x <= x) a = m; else b = m; } return mix(k[a].y, k[b].y, clamp((x - k[a].x) / max(k[b].x - k[a].x, 1.), 0., 1.)); }
`;

// sandy shores as thick lines (x, z to x, z, half width): brown water, a white wash and wet sand instead of green stone. Ribeira das Naus to the Cais das Colunas (parts/cais_do_sodre/plan.py), the cove of the Torre de Belém (its NOTES.md)
// shortcut: two places by hand; a new beach needs a line here
const SANDS = [[-180, 843, -25, 843, 14], [-7108.3, 232.2, -7037.4, 269.3, 28]];
const fromSand = (p, list = SANDS) => list.map(([x, z, X, Z, w]) => { const [a, b] = [X - x, Z - z], v = `(${p} - vec2(${x.toFixed(1)}, ${z.toFixed(1)}))`, l = `vec2(${a.toFixed(1)}, ${b.toFixed(1)})`; return `length(${v} - ${l} * clamp(dot(${v}, ${l}) / ${(a * a + b * b).toFixed(1)}, 0., 1.)) - ${w}.`; }).reduce((a, b) => `min(${a}, ${b})`); // metres outside the nearest

// ---------- wet band: what stands in the water is dark and green up to the last high tide. Goes into three's own materials, which keep their first shader for good: so it happens on import, before anything is drawn
{
  const level = -10;

  THREE.ShaderChunk.opaque_fragment =
    /* glsl */ `#if (defined(LAMBERT) || defined(STANDARD) || defined(PHONG)) && !defined(AFLOAT)      // what floats rises with the tide and has no band: material.defines.AFLOAT = ''
  { vec3 wet_ = (vec4(-vViewPosition, 0.) * viewMatrix).xyz + cameraPosition; float up_ = wet_.y - (${level.toFixed(2)});
    if (up_ < 1.7) { vec2 q_ = wet_.xz; const vec2 k_[${SHORE.length}] = vec2[](${SHORE.map(([a, b]) => `vec2(${a}., ${b}.)`).join()}); int a_ = 0, b_ = ${SHORE.length - 1}; for (int o_ = 0; o_ < ${Math.ceil(Math.log2(SHORE.length))}; o_++) { int m_ = (a_ + b_) / 2; if (k_[m_].x <= q_.x) a_ = m_; else b_ = m_; }
      float by_ = clamp((mix(k_[a_].y, k_[b_].y, clamp((q_.x - k_[a_].x) / max(k_[b_].x - k_[a_].x, 1.), 0., 1.)) + q_.y) / 3., 0., 1.), run_ = sin(q_.x * 1.7 + 2. * sin(q_.y * .9)) * sin(q_.y * 2.3 + q_.x * .6), slow_ = sin(q_.x * .23 + 1.7 * sin(q_.y * .19)), top_ = 1.15 + .16 * run_ + .22 * slow_;
      float tide_ = 1. - smoothstep(top_ - .14, top_ + .05, up_), weed_ = 1. - smoothstep(.25, .75 + .2 * run_, up_), damp_ = smoothstep(-.3, -.05, up_) * (1. - smoothstep(.05, .32 + .06 * run_, up_)), grit_ = 0.; vec3 g_ = vec3(mod(q_, 512.), up_ + 50.); float px_ = length(fwidth(g_)); for (int o_ = 0; o_ < 3; o_++) { float f_ = 2.3 * pow(3.1, float(o_)); vec3 c_ = floor(g_ * f_), t_ = fract(g_ * f_); t_ *= t_ * (3. - 2. * t_); float v_ = 0.; for (int k_ = 0; k_ < 8; k_++) { vec3 b_ = vec3(k_ & 1, (k_ >> 1) & 1, k_ >> 2), h_ = fract((c_ + b_) * .1031); h_ += dot(h_, h_.zyx + 31.32); vec3 m_ = mix(1. - t_, t_, b_); v_ += m_.x * m_.y * m_.z * fract((h_.x + h_.y) * h_.z); } grit_ += mix(v_, .5, smoothstep(.25, 1., px_ * f_)) * vec3(.5, .3, .2)[o_]; }
      float pale_ = mix(.3, 1., smoothstep(.04, .22, dot(diffuseColor.rgb, vec3(.3, .6, .1)))); pale_ *= by_; top_ += .5 * (grit_ - .5) - .1 * run_; tide_ = 1. - smoothstep(top_ - .2, top_ + .06, up_); tide_ *= pale_; weed_ *= pale_; damp_ *= pale_; float level_ = smoothstep(.93, .995, abs(normalize(cross(dFdx(wet_), dFdy(wet_))).y)), sand_ = level_ * (1. - smoothstep(0., 6., ${fromSand('q_')})); tide_ *= 1. - sand_; weed_ *= 1. - sand_; // stone that is painted dark already gets little more
      vec3 dry_ = outgoingLight; outgoingLight *= mix(vec3(1.), vec3(.42, .40, .35), tide_) * mix(vec3(1.), vec3(.62, .64, .52), weed_) * mix(1., .5, damp_) * mix(1., .55 + .9 * grit_, tide_); outgoingLight *= mix(vec3(1.), vec3(.66, .61, .55), sand_ * by_ * (1. - smoothstep(.12, .3 + .06 * run_, up_)));
      // growth: near black where it dries at every tide, olive and green lower down. On treads only in patches, photos 530 and 501
      { const vec3 grey_ = vec3(.3, .6, .1); float lit_ = dot(dry_, grey_) / max(dot(diffuseColor.rgb, grey_), .03), green_ = smoothstep(.45, .75, grit_ + .22 * slow_ + .10 * run_ + .25 * weed_ - .12), much_ = mix(tide_ * smoothstep(.25, .6, grit_ + .3 * weed_ + .1), weed_ * smoothstep(.5, .75, grit_ + .25 * slow_), level_);
        outgoingLight = mix(outgoingLight, min(lit_, 3.) * mix(vec3(.040, .034, .022), vec3(.056, .062, .024), green_) * (.25 + 1.5 * grit_), .8 * much_); }
      float flat_ = 1. - abs(dot(normalize(vViewPosition), normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))))); vec3 shine_ = min(reflectedLight.indirectDiffuse / max(diffuseColor.rgb, vec3(.03)), vec3(.6)) * smoothstep(-.3, -.05, up_) * (1. - smoothstep(.02, .16, up_)) * level_ * smoothstep(.52, .60, grit_) * .3 * (1. - .8 * sand_) * by_ * pow(flat_, 5.); outgoingLight = min(outgoingLight + shine_, max(outgoingLight, .75 * dry_)); } } // the last wet film mirrors the sky that shines there, in patches; not on rough or sloping ground, never as bright as dry stone
#endif
` + THREE.ShaderChunk.opaque_fragment;
}

export function wetBand() {} // done by the import; other pages still call it

const RIVER = [-0.98962, -0.1437]; // the way the tide runs out under the bridge (three's x, z)
const PIERS = [
  // the bridge's two tower blocks: x, z, half their width across the stream, half their length along it
  [-3878.3, 1044.5, 10.4, 19.4],
  [-4023.9, 2046.9, 10.4, 19.4],
];
const WIND = new THREE.Vector2(0.2, 0.98).normalize(); // summer afternoon: from the north-north-west

// ---------- waves: three square tiles whose sizes share no common multiple, each a sum of 32 real waves at their real speed
const TILES = [
  { size: 97, long: 15, short: 2.6, steep: 0.0038, turn: 0.3, veer: 0 },
  { size: 17.3, long: 3.4, short: 0.62, steep: 0.012, turn: -0.5, veer: 0.5 },
  { size: 3.07, long: 0.85, short: 0.13, steep: 0.017, turn: 1.1, veer: -0.4 },
];
const WAVES = 32,
  MICRO = 0.006; // steep: mean square slope of a tile; MICRO: of everything smaller
function seeded(a) {
  return () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
function makeWaves({ size, long, short, steep, turn, veer }, random) {
  const blow = WIND.angle() - turn + veer, // older wind and wind off the hills: three main directions, else the ripples join to bands
    out = [],
    used = new Set(),
    unit = (2 * Math.PI) / size;
  for (let i = 0; out.length < WAVES; i++) {
    const length = long * (short / long) ** ((out.length + random()) / WAVES),
      spread = (random() + random() + random() - 1.5) * 2.8, // wide: crossing wavelets, not combed ones
      a = blow + spread,
      m = Math.round((size / length) * Math.cos(a)),
      n = Math.round((size / length) * Math.sin(a)),
      name = `${m} ${n}`;
    if ((!m && !n) || (used.has(name) && i < 400)) continue;
    used.add(name);
    const kx = m * unit,
      ky = n * unit,
      k = Math.hypot(kx, ky);
    out.push({ kx, ky, k, speed: Math.sqrt(9.81 * k + 7.3e-5 * k ** 3), phase: random() * 2 * Math.PI, slope: Math.exp(-0.3 * spread * spread) * (0.6 + 0.8 * random()) });
  }
  const scale = Math.sqrt((2 * steep) / out.reduce((s, w) => s + w.slope ** 2, 0));
  for (const w of out) w.slope *= scale;
  return out;
}

// ---------- soft noise that repeats without a seam, four kinds in one small picture made here
function makeGrain() {
  const N = 256,
    data = new Uint8Array(4 * N * N),
    random = seeded(7);
  for (let c = 0; c < 4; c++) {
    const sum = new Float32Array(N * N);
    for (let cells = 4 + 2 * (c & 1), weight = 1; cells <= 64; cells *= 2, weight *= 0.52) {
      const v = Float32Array.from({ length: cells * cells }, random);
      for (let y = 0, o = 0; y < N; y++)
        for (let x = 0; x < N; x++, o++) {
          const u = (x / N) * cells,
            w = (y / N) * cells,
            i = Math.floor(u),
            j = Math.floor(w),
            f = (u - i) ** 2 * (3 - 2 * (u - i)),
            g = (w - j) ** 2 * (3 - 2 * (w - j)),
            at = (a, b) => v[((b + cells) % cells) * cells + ((a + cells) % cells)];
          sum[o] += weight * ((at(i, j) * (1 - f) + at(i + 1, j) * f) * (1 - g) + (at(i, j + 1) * (1 - f) + at(i + 1, j + 1) * f) * g);
        }
    }
    let lo = Infinity,
      hi = -Infinity;
    for (const s of sum) {
      lo = Math.min(lo, s);
      hi = Math.max(hi, s);
    }
    sum.forEach((s, o) => (data[4 * o + c] = (255 * (s - lo)) / (hi - lo)));
  }
  const t = new THREE.DataTexture(data, N, N);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.magFilter = THREE.LinearFilter;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.generateMipmaps = true;
  t.needsUpdate = true;
  return t;
}

// ---------- small full-screen steps
const PASS = 'varying vec2 uv_; void main() { uv_ = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)),
  quadCam = new THREE.OrthographicCamera(); // a plain Camera fails with a reversed depth buffer
quad.frustumCulled = false;
const pass = (fragmentShader, uniforms, defines = {}) =>
  new THREE.ShaderMaterial({ vertexShader: PASS, fragmentShader, uniforms, defines, depthTest: false, depthWrite: false, toneMapped: false });
const target = (size, format, o = {}) =>
  new THREE.WebGLRenderTarget(size, size, {
    format,
    type: THREE.HalfFloatType,
    minFilter: THREE.LinearFilter,
    magFilter: THREE.LinearFilter,
    depthBuffer: false,
    ...o,
  });

// the basins behind quays ([x east, y north]). First the Docas de Santo Amaro, from parts/docas/map.json
// shortcut: one mask over all of them, 1.7 m per pixel over the 6.8 km from Belém to the Doca da Marinha; one mask each if a basin's edge ever looks coarse
const BASINS = [[[-3529, -713], [-3525, -681], [-3516, -683], [-3510, -616], [-3518, -615], [-3526, -614], [-3538, -613], [-3536, -594], [-3536, -593], [-3638, -584], [-3643, -580], [-3645, -576], [-3647, -572], [-3646, -565], [-3643, -559], [-3639, -556], [-3633, -554], [-3582, -559], [-3577, -558], [-3571, -556], [-3561, -550], [-3552, -541], [-3542, -547], [-3539, -542], [-3548, -536], [-3546, -535], [-3493, -449], [-3507, -422], [-3530, -424], [-3756, -449], [-3763, -539], [-3760, -541], [-3695, -548], [-3685, -552], [-3681, -558], [-3679, -564], [-3681, -570], [-3684, -574], [-3687, -577], [-3692, -578], [-3790, -569], [-3790, -574]],
  [[-2264, -625], [-3166, -545], [-3184, -529], [-3173, -414], [-2386, -483], [-2262, -564], [-2264, -575], [-2270, -586], [-2253, -592]], // Doca de Alcântara, from the map (relation 18400952)
  [[-6033, -349], [-6038, -345], [-6123, -338], [-6128, -333], [-6131, -251], [-6121, -241], [-6018, -251], [-5989, -261], [-5989, -254], [-5917, -260], [-5925, -354], [-5976, -349], [-5987, -349], [-5995, -355], [-5997, -363]], // Doca de Belém (15467029)
  [[371, -900], [362, -894], [358, -871], [370, -852], [374, -848], [463, -833], [638, -801], [647, -852], [573, -867], [534, -875], [492, -887], [488, -883], [429, -892]], // Doca da Marinha (way 1226716239)
  [[889, -723], [910, -775], [861, -792], [842, -743]], // dock beside the cruise terminal, corners from parts/terreiro_do_trigo
];

// ---------- still water: white inside the outlines ([x east, y north] in our metres, a basin or marina), grown 3 m so it is calm right up to the walls
function makeCalm(outlines) {
  const all = outlines.flat(),
    box = new THREE.Vector4(0, 0, 0, 0),
    c = document.createElement('canvas');
  c.width = c.height = 1;
  const g = c.getContext('2d', { willReadFrequently: true });
  if (all.length) {
    const xs = all.map((p) => p[0]),
      ys = all.map((p) => p[1]),
      [x0, x1, y0, y1] = [Math.min(...xs) - 20, Math.max(...xs) + 20, Math.min(...ys) - 20, Math.max(...ys) + 20],
      w = (c.width = Math.min(4096, Math.ceil(x1 - x0))),
      h = (c.height = Math.min(1024, Math.ceil(y1 - y0)));
    box.set(x0, y0, 1 / (x1 - x0), 1 / (y1 - y0));
    g.fillStyle = '#000';
    g.fillRect(0, 0, w, h);
    g.setTransform(w * box.z, 0, 0, -h * box.w, -x0 * w * box.z, y1 * h * box.w);
    g.fillStyle = g.strokeStyle = '#fff';
    g.lineWidth = 6;
    for (const o of outlines) {
      g.beginPath();
      o.forEach(([x, y]) => g.lineTo(x, y));
      g.closePath();
      g.fill();
      g.stroke();
    }
  } else g.fillRect(0, 0, 1, 1);
  const map = new THREE.CanvasTexture(c);
  map.generateMipmaps = false;
  map.minFilter = THREE.LinearFilter;
  map.format = THREE.RedFormat;
  return { calmMap: { value: map }, calmBox: { value: box } };
}

// ---------- charts: the scene seen straight down (where is land, how deep is the water, how far is the shore) and along the sunlight (what throws a shadow on the water)
const DEEP = -40;
class Chart {
  constructor(size, res) {
    this.size = size;
    this.res = res;
    this.shape = target(res, THREE.RedFormat, { depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
    this.jump = [0, 1].map(() => target(res, THREE.RGFormat, { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }));
    this.bed = target(res, THREE.RGBAFormat); // only used of the near chart, see BED
    this.field = target(res, THREE.RGFormat); // height of the ground against the water, metres to the nearest land
    this.shade = target(res, THREE.RedFormat, { type: THREE.UnsignedByteType, depthBuffer: true, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    this.box = { value: new THREE.Vector4(0, 0, 0, 0) }; // middle x, z, 1 / size of what field shows, size. 0: nothing yet
    this.shadeBox = { value: new THREE.Vector4(0, 0, 0, 0) };
    this.forget();
  }
  forget() {
    this.box.value.z = this.shadeBox.value.z = 0;
    this.jobs = { shape: true, shade: true };
    this.last = -1e9;
  }
}
const lookDown = new THREE.ShaderMaterial({
  toneMapped: false,
  uniforms: { level: { value: 0 }, shading: { value: 0 }, cut: { value: null }, holes: { value: 0 } }, // cut: the picture whose clear parts are holes, below the value `holes`
  vertexShader: /* glsl */ `uniform float level; varying float up; varying vec2 uv_;
  void main() { vec4 p = vec4(position, 1.); uv_ = uv;
    #ifdef USE_INSTANCING
      p = instanceMatrix * p;
    #endif
    vec4 w = modelMatrix * p; up = w.y - level; gl_Position = projectionMatrix * viewMatrix * w; }`,
  fragmentShader: 'uniform float shading, holes; uniform sampler2D cut; varying float up; varying vec2 uv_; void main() { if (holes > 0. && texture2D(cut, uv_).a < holes) discard; gl_FragColor = vec4(mix(up, 1., shading), 0., 0., 1.); }',
});

// the rows of repeated tiles wander by up to 40 m, so no straight grid shows from the air
const BEND = 'vec2 bend(vec2 p) { return 80. * (textureLod(grain, p / 2900., 1.).rg - .5); }';
const lookSun = lookDown.clone(); // a shadow falls from both sides of a sheet; ground seen from behind is not drawn, so it is not there
lookSun.side = THREE.DoubleSide;
lookSun.uniforms.shading.value = 1;
const SURFACE_VS = /* glsl */ `
uniform vec3 eye; uniform float level, reach, first, rise, time; uniform sampler2D wave0, wave1, grain, field0; uniform vec4 turn0, turn1, box0, calmBox; uniform sampler2D calmMap; varying vec3 rel; varying float up_;
float fall(float a, float b, float x) { return 1. - smoothstep(b, a, x); } // smoothstep downwards; with its edges swapped it is not defined on every graphics card
vec2 tile(vec2 p, vec4 t) { return mat2(t.x, t.y, -t.y, t.x) * p; }
${BEND}
void main() {
  float r = position.z == 0. ? 0. : first * pow(reach / first, position.z), gap = r * .05; vec2 p = position.xy * r; float h = 0.;
  if (r < 500.) { vec2 q = p + bend(p + eye.xz); h = textureLod(wave0, tile(q, turn0) / ${TILES[0].size.toFixed(2)} + turn0.zw, log2(max(gap * ${(256 / TILES[0].size).toFixed(3)}, 1.))).z + textureLod(wave1, tile(q, turn1) / ${TILES[1].size.toFixed(2)} + turn1.zw, log2(max(gap * ${(256 / TILES[1].size).toFixed(3)}, 1.))).z * (1. - smoothstep(20., 60., r)); h *= 1. - smoothstep(200., 500., r);
    vec2 c = vec2(p.x + eye.x - box0.x, box0.y - p.y - eye.z) * box0.z + .5; if (box0.z > 0. && r < 90. && c == clamp(c, .01, .99)) { float deep = -textureLod(field0, c, 0.).r; h = mix(h, .075 * sin(time * .85 + 9. * textureLod(grain, (p + eye.xz) / 61., 2.).r) + .02 * sin(time * 1.9 + 14. * textureLod(grain, (p + eye.xz) / 23., 2.).g), fall(1.3, .3, deep) * step(-.5, deep)); } } up_ = h * rise;
  h *= 1. - textureLod(calmMap, (vec2(p.x + eye.x, -p.y - eye.z) - calmBox.xy) * calmBox.zw, 0.).r;
  rel = vec3(p.x, level - eye.y + h * rise, p.y); if (position.z == 1.) rel.y = max(rel.y, .0002 * r); // the last ring stands up to the horizon: from a hill the underside of the sky showed there as a dark line
  gl_Position = projectionMatrix * vec4(mat3(viewMatrix) * rel, 1.);
}`;
const SURFACE_FS = /* glsl */ `
uniform vec3 eye, toSun, sunLight, skyLight, haze; uniform float level, time, density, mirrorOn; uniform sampler2D wave0, wave1, wave2, grain, field0, field1, bed0, shade0, shade1, mirror, mirrorDepth; uniform samplerCube heaven;
uniform sampler2D calmMap; uniform vec4 calmBox, turn0, turn1, turn2, turn3, turn4, box0, box1, shadeBox0, shadeBox1, piers[2]; uniform vec2 wind, stream; uniform mat4 mirrorProj, mirrorBack; varying vec3 rel; varying float up_;
float fall(float a, float b, float x) { return 1. - smoothstep(b, a, x); } // smoothstep downwards; with its edges swapped it is not defined on every graphics card
vec2 tile(vec2 p, vec4 t) { return mat2(t.x, t.y, -t.y, t.x) * p; }
${BEND}
${SHORE_Y}float bias_;
vec4 waves(sampler2D m, vec2 p, float size, vec4 t, float gain) { vec4 w = texture2D(m, tile(p, t) / size + t.zw, bias_); w.xy = vec2(t.x * w.x + t.y * w.y, -t.y * w.x + t.x * w.y); w.w = max(w.w - dot(w.xy, w.xy), 0.) * gain * gain; w.xy *= gain; return w; }
vec2 chartUv(vec4 b, vec2 p) { vec2 q = (p - b.xy) * b.z; return vec2(q.x + .5, .5 - q.y); }
float cells(vec2 p) { // 0 on the walls between bubbles
  ivec2 i = ivec2(floor(p)); vec2 f = fract(p); float a = 9., b = 9.; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { uvec2 k = uvec2(i + ivec2(x, y)) * uvec2(1597334677u, 3812015801u); uint m = (k.x ^ k.y) * 1597334677u; m ^= m >> 15; m *= 2246822519u; m ^= m >> 13; vec2 o = vec2(m & 1023u, (m >> 10) & 1023u) / 1023.; float d = length(vec2(x, y) + .5 + .42 * sin(6.2832 * o + time * .7) - f); if (d < a) { b = a; a = d; } else b = min(b, d); } return b - a; }
float inside(vec4 b, vec2 uv) { vec2 e = min(uv, 1. - uv); return b.z == 0. ? 0. : smoothstep(0., .06, min(e.x, e.y)); }
float shaded(vec2 p) { vec2 a = chartUv(shadeBox0, p), b = chartUv(shadeBox1, p); float i = inside(shadeBox0, a), j = inside(shadeBox1, b), s = 0.; if (j > 0.) s = texture2D(shade1, b).r * j; if (i > 0.) s = mix(s, texture2D(shade0, a).r, i); return s; }
vec3 sky(vec3 r, float rough) { return textureLod(heaven, vec3(r.x, max(r.y, .004), r.z), rough).rgb; }
vec2 toMirror(vec3 p) { vec4 q = mirrorProj * vec4(p, 1.); return clamp(q.xy / q.w * .5 + .5, .002, .998); }
vec4 thing(vec2 uv, vec3 p) { // what the mirror picture shows here: its place and how far it is from p. 0: nothing there
  float d = textureLod(mirrorDepth, uv, 0.).r; if (d == FAR_DEPTH) return vec4(0.);
  #ifndef REVERSED
    d = d * 2. - 1.;
  #endif
  vec4 h = mirrorBack * vec4(uv * 2. - 1., d, 1.); h /= h.w; return vec4(h.xyz, distance(h.xyz, p)); }
float met(vec4 h, vec3 p, vec3 ray) { return h.w > 0. ? 1. - smoothstep(.12, .4, distance(h.xyz, p + ray * h.w) / h.w) : 0.; } // does the ray really go there? Steps at your feet hide part of the mirror picture
void main() {
  float dist = length(rel); vec3 v = -rel / dist; vec2 at = rel.xz + eye.xz;
  // no water under the city: without this it shows at the far horizon inland, and the whole river is worked out in Rossio for nothing
  if (-at.y > shoreY_(at.x) + 8. && at.x > -17200.) discard; // west of Cascais there is only sea (the land of far/data/outside.json ends at -17180)
  // low down and well inland (Rossio), houses and hills hide the water far off, but its sliver at the horizon still counts as "in view". The hills keep it all
  if (dist > 3000. && eye.y - level < 30. && -eye.z > shoreY_(eye.x) + 200.) discard; vec2 along = vec2(dot(at, wind), dot(at, vec2(-wind.y, wind.x)));
  float px_ = length(fwidth(at)); bias_ = mix(-.65, .6, smoothstep(20., 160., dist)); // crisp close by, calm from afar
  // ---------- the shore
  vec2 uv0 = chartUv(box0, at), uv1 = chartUv(box1, at); float in0 = inside(box0, uv0), in1 = inside(box1, uv1), shore = 4000., ground = ${DEEP}.; vec2 inland = vec2(0.); float beach = 0., cover = 1., slope_;
  if (in1 > 0.) shore = mix(4000., texture2D(field1, uv1).g, in1);
  if (in0 > 0.) { vec2 f = texture2D(field0, uv0).rg; float cap = box0.w * .22; shore = mix(shore, min(f.g, max(shore, cap)), in0 * step(f.g, cap)); ground = f.r;
    vec4 g = texture2D(bed0, uv0); slope_ = ground + g.r; cover = g.g; inland = g.ba; beach = cover * step(${DEEP + 1}., ground) * fall(1.5, .5, -ground);
  } else slope_ = ground;
  // on steps the water does not end at a tread's edge: its front follows the slope as a whole, with bays and tongues
  float front = ground; if (in0 > 0. && ground > ${DEEP + 1}. && ground < .6 && dist < 200.)
    front = max(ground, min(ground + .06, slope_ + .03 + .13 * (.65 * texture2D(grain, at / 19.).g + .35 * texture2D(grain, at / 4.3).r - .5)));
  float film = up_ - front;
  vec2 lee_ = chartUv(box1, at - wind * 220.); float lee = mix(4000., texture2D(field1, lee_).g, inside(box1, lee_));
  // ---------- wind lanes, gusts, smooth patches, the wake of the bridge's pillars
  vec4 wide = texture2D(grain, at / 3700. + time * 2e-5), lane = texture2D(grain, vec2(along.x / 4300., along.y / 970.) + time * vec2(-9e-4, 2e-5)), gust = texture2D(grain, vec2(along.x / 520., along.y / 170.) + time * vec2(-4e-3, 3e-4)), fine = texture2D(grain, vec2(along.x / 83., along.y / 37.) + time * vec2(-1e-2, 1e-3));
  float air = .30 * wide.r + .34 * lane.g + .24 * gust.b + .12 * fine.a, far_ = smoothstep(900., 4000., dist), blow = mix(smoothstep(.26, .74, air), .5, .8 * far_), slick = smoothstep(.50, .85, .7 * texture2D(grain, vec2(dot(at, stream) / 7100., dot(at, vec2(-stream.y, stream.x)) / 610.) + .22 * (wide.gb - .5)).r + .3 * gust.r) * (1. - .8 * far_);
  float high = smoothstep(30., 120., eye.y - level), force = mix(mix(.55, .74, high), mix(1.28, 1.14, high), blow) * mix(1., mix(.55, .8, high), slick) * mix(.55, 1., smoothstep(0., 420., lee)); float boil = 0., wake = 0., px = sqrt(length(dFdx(at)) * length(dFdy(at)));
  for (int i = 0; i < 2; i++) { vec2 q = at - piers[i].xy; float u = dot(q, stream), w = dot(q, vec2(-stream.y, stream.x)) + 14. * (gust.g - .5) * smoothstep(20., 300., u), half_ = piers[i].z + .045 * max(u, 0.); if (u > -30. && u < 1500.) { float fade = smoothstep(-30., 10., u) * exp(-u / 480.), core = exp(-w * w / (half_ * half_)), rim = exp(-pow((abs(w) - half_) / (5. + .02 * u), 2.)); force *= 1. - .55 * core * fade; force *= 1. + .5 * rim * fade; boil += core * fade; }
    // foam, at least about a pixel wide: a thin edge round the block, water piled up in front of it, two lines from its front corners, a trail behind
    if (u > -40. && u < 520. && abs(w) < 110.) { float side = abs(dot(q, vec2(-stream.y, stream.x))), long_ = piers[i].w, wide_ = piers[i].z, d = length(max(vec2(abs(u) - long_, side - wide_), 0.)), run = max(u + long_, 0.);
      float edge = .85 * exp(-d / max(.9, 1.3 * px)), bow = 1.05 * exp(-d / max(3.2, 2.2 * px)) * smoothstep(-.8, -1., u / long_), arms = .85 * exp(-run / 95.) * step(-long_, u) * exp(-pow((abs(w) - wide_ - 1. - .13 * run) / (max(1.2, px) + .03 * run), 2.)), tail = .78 * smoothstep(long_ - 1., long_ + 5., u) * exp(-max(u - long_, 0.) / 150.) * exp(-w * w / (half_ * half_));
      vec2 g = vec2(u - time * 1.1, w); float bits = .45 * texture2D(grain, g / vec2(41., 13.)).a + .3 * texture2D(grain, g / vec2(9., 3.7)).g + .25 * texture2D(grain, g / 1.9).b, much = max(max(edge, bow), max(arms, tail)); wake = max(wake, smoothstep(1. - much, 1.35 - much, bits)); } }
  float cove = ${fromSand('at', SANDS.slice(1))}, away = min(cove, ${fromSand('at', SANDS.slice(0, 1))}), sand = fall(6., 0., away), murky = max(away, 0.) / 60. * exp2(3. * (gust.r - .5) + 2. * (fine.b - .5)), mud = fall(700., 300., away) / (1. + murky * murky); // photo 607: brown thins out slowly and in patches
  // ---------- waves
  float calm_ = textureLod(calmMap, (vec2(at.x, -at.y) - calmBox.xy) * calmBox.zw, 0.).r;
  float low = mix(.55, 1.12, smoothstep(0., 900., lee)) * mix(.8, 1.1, blow) * (.75 + .5 * texture2D(grain, along / vec2(810., 210.) - time * vec2(.002, 0.)).g), mid = mix(.7, 1., force) * (.75 + .5 * texture2D(grain, along / vec2(390., 96.) - time * vec2(.004, 0.)).r); // waves come in groups
  low *= 1. - .85 * calm_; mid *= 1. - .8 * calm_; force *= 1. - .7 * calm_; // behind quays: ripples only
  // the two long wave sets take turns leading, by patches: at equal strength their crossing looks woven from the bridge
  float turn_ = smoothstep(.35, .65, texture2D(grain, at / 530. + .3).b);
  vec2 q_ = rel.xz + bend(at); vec4 a = waves(wave0, q_, ${TILES[0].size.toFixed(2)}, turn0, low * .78 * mix(1.3, .6, turn_) * (.7 + .6 * texture2D(grain, at / 61.).r)), a2 = waves(wave0, q_, ${(TILES[0].size * 1.618).toFixed(2)}, turn3, low * .66 * mix(.55, 1.35, turn_)), b = waves(wave1, q_, ${TILES[1].size.toFixed(2)}, turn1, mid), c = waves(wave2, q_, ${TILES[2].size.toFixed(2)}, turn2, force);
  { float k = mix(1., .65, smoothstep(120., 450., dist)); b.w += (1. - k * k) * dot(b.xy, b.xy); b.xy *= k; } // from afar two crossing sets of small waves look woven: more of them becomes roughness
  { float sharp = .5 * (1. - smoothstep(40., 160., dist)); b.xy *= 1. + sharp * clamp(b.z / .025, -.8, 1.6); c.xy *= 1. + sharp * clamp(c.z / .007, -.8, 1.6); } // crests are sharper than troughs
  if (dist < 150.) { vec4 e = waves(wave2, q_, .97, turn4, 1.25 * force * (1. - smoothstep(50., 150., dist))); c.xy += e.xy; c.w += e.w; }
  vec2 s = a.xy + a2.xy + b.xy + c.xy; float lost = a.w + a2.w + b.w + c.w + ${MICRO} * force * force + .0006;
  // small swell that runs up the shore
  float foam = 0.; if (in0 > 0. && dist < 260. && (shore < 14. || beach > 0.)) { float off = mix(shore, max(-slope_, 0.) / .045, beach), ph = off * 1.35 + time * 1.15 + 4. * texture2D(grain, at / 71.).r + mix(3.5, .8, beach) * fine.r + beach * (1.9 * texture2D(grain, at / 14.).g + 1.1 * texture2D(grain, at / 5.3).b), part = max(smoothstep(.36, .58, texture2D(grain, at / 23. + 7.).a), .75 * sand), run = exp(-off / mix(4.5, 7., beach)) * smoothstep(.0, mix(.5, 3.5, beach), off) * in0, w = sin(ph); s += inland * run * mix(.16, .30 * (.35 + .65 * part), beach) * (cos(ph) + .5 * cos(2. * ph + .6)); // over a shallow bottom they line up along the shore and break
    // how much foam: a rim at walls and pillars, low breakers with a trail behind them, the front that runs up
    float behind = fract((ph - 1.5708) / 6.2832), bits = texture2D(grain, at / 5.).a, much = (.24 + .22 * part) * exp(-max(shore - .1, 0.) / .15) + (1. - beach) * (.45 * exp(-off / 1.5) * smoothstep(.55, 1., w) + .22 * exp(-off / 4.5) * smoothstep(.85, 1., w));
    much = max(much, beach * exp(-off / 9.) * part * mix(.9 * exp(-14. * behind) + .22 * exp(-3. * behind) + .9 * smoothstep(.97, 1., behind), 1.5 * exp(-9. * behind) + .45 * exp(-3. * behind) + 1.5 * smoothstep(.97, 1., behind), sand) * (.55 + .7 * bits));
    if (sand > 0.) { vec2 t = vec2(1.5 / float(textureSize(field0, 0).x), 0.); float fall_ = length(vec2(texture2D(field0, uv0 + t).r - texture2D(field0, uv0 - t).r, texture2D(field0, uv0 - t.yx).r - texture2D(field0, uv0 + t.yx).r)) / (2. * t.x * box0.w); much = max(much, sand * step(${DEEP + 1}., ground) * fall(.2, .04, film) * fall(1.8, .4, film / max(fall_, .02)) * (.5 + 1.2 * bits)); } // the white wash on sand never quite stops, and is no wider than 2 m on flat sand
    much = max(much, step(${DEEP + 1}., ground) * .8 * fall(.06, .01, film) * smoothstep(.45, .7, bits)); much = min(much, mix(1.4, mix(.8, 1.15, sand), beach)) * mix(.45, 1., smoothstep(25., 45., cove)) * in0 * fall(150., 50., dist) * smoothstep(0., .02, film);
    if (much > .03) { // it goes to and fro with the wash
      vec2 q = at - inland * .38 * w + .2 * (texture2D(grain, at / 1.3 + time * .02).rg - .5); float net = .4; if (px_ < .14) { net = (.5 * (1. - smoothstep(0., .24, cells(q / .31))) + .5 * (1. - smoothstep(0., .4, cells(q / .085 + 9.)))) * (.55 + .9 * textureGrad(grain, q / .37, dFdx(at) / .37, dFdy(at) / .37).g); net = mix(net, .6 * texture2D(grain, q / 1.7 + 3.).b + .4 * texture2D(grain, q / .53).r, .9 * beach * (1. - .6 * sand)); net = mix(net, .4, smoothstep(.03, .14, px_)); } // on steps: broken froth, not white threads
      foam = smoothstep(1. - much, 1.7 - much, net + .15 * much); } }
  foam = max(foam, wake) * (1. - .9 * calm_);
  // ---------- which facets you see: at flat angles those that lean towards you
  float steep = sqrt(lost), flat_ = length(v.xz) / max(v.y, 1e-3), all = ${(2 * 0.74 ** 2 * TILES[0].steep).toFixed(5)} * low * low + ${TILES[1].steep} * mid * mid + ${(TILES[2].steep + MICRO).toFixed(4)} * force * force; vec2 to = v.xz / max(length(v.xz), 1e-4);
  float lean = min(all * flat_, 1.15 * sqrt(all)) - dot(s, to), hide = 1. / flat_; { float x = clamp((lean + hide) / .1, -20., 20.); lean = .1 * log(1. + exp(x)) - hide; if (x >= 20.) lean = -dot(s, to) + min(all * flat_, 1.15 * sqrt(all)); } // the back of a wave is hidden by its front
  vec3 n = normalize(vec3(to * (lean + dot(s, to)) - s, 1.).xzy);
  float cosine = clamp(dot(n, v), 0., 1.), F = .02 + .98 * pow(1. - cosine, 5. * exp(-1.2 * steep)); F *= 1. - .5 * F * fall(600., 100., dist); // softly: a hard limit makes flat patches with straight edges
  // blue: under a very deep blue sky the river stays greener than the sky, as in the photos
  vec3 r = reflect(-v, n); /* seen from above, a ray that dips below the horizon meets the next wave: folding it there drew the pale horizon as a thin line */ r.y = length(vec2(r.y, .25 * smoothstep(.05, .45, v.y))); float lod = clamp(1.5 + 14. * steep, 0., 6.); vec3 blue = sky(r, lod); { float l = dot(blue, vec3(.3, .6, .1)); blue = mix(vec3(l), blue, min(1., 1.4 * l / max(blue.b - blue.r, 1e-4))); } vec3 above = blue * mix(vec3(.53, .54, .54), vec3(.88, .84, .79), fall(.12, .0, v.y)); // part of what a wave reflects is the next wave, not the sky
  float dark = shaded(at + s * 1.5), sunny = 1. - dark;
  // ---------- mirror picture of quays, houses, bridge
  float block = 0.; if (mirrorOn > 0.) { // a rough mirror: mostly smeared up and down, and only the broad waves push it aside, else it breaks into loose dots
    vec3 p = vec3(at.x, level, at.y); vec4 m = vec4(0.); vec2 u_ = toMirror(p); float rough = sqrt(all), calm = mix(.4, .25, smoothstep(4., 70., dist)); vec2 vary = textureLod(grain, at / 11., 2.).gb;
    vec2 sway = vec2(.05 * (vary.y - .5) * smoothstep(20., 90., dist) * fall(300., 150., dist), 0.); vec2 base = to * min(all * flat_,   .8 * rough) - (a.xy + a2.xy + b.xy + .25 * c.xy) * calm, side = vec2(-to.y, to.x); float l = clamp(.4 + log2(1. + rough * 22. + 3. * smoothstep(150., 900., dist)), 0., 4.);
    float sum = 0.; for (float i = .5; i < 6.; i += 2.) { /* three rays, each a little more blurred: six looked the same and cost .4 ms more */ /* sway: else the corner of a house stands as a ruled line in the water */ vec3 ri = reflect(-v, normalize(vec3(base + to * (i - 2.5) * .5 * rough + side * (mod(i * 2., 3.) - 1.) * mix(.14, .2, smoothstep(100., 500., dist)) * rough, 1.).xzy)); float w = .05 + smoothstep(-.01, .008, ri.y); ri.y = max(abs(ri.y), .002); // rays that point down into the water hardly count
      vec2 uv; vec4 h; float hit = 0., go = 260.; int j = 2; if (shore < 120. && dist < 80. + 80. * vary.x) { go = 1.2 * shore + 1.3 * exp2(1.5 + 1.5 * sin(20. * vary.y + 2.4 * i)); j = 0; } // first about as far as the shore is, each ray a little different: one reach for all left straight seams
      for (; j < 4; j++) { uv = toMirror(p + ri * go) + sway; h = thing(uv, p); hit = met(h, p, ri); if (hit >= .5) break; if (j % 2 == 0 && h.w > 0.) go = h.w; else { if (go == 260.) break; go = 260.; j |= 1; } }
      vec2 e = min(uv, 1. - uv); m += hit * w * textureLod(mirror, uv, l) * smoothstep(-.001, .1, min(e.x, e.y)); sum += w; }
    m /= sum;
    m *= mirrorOn; block = m.a; above = above * (1. - m.a) + mix(vec3(dot(m.rgb, vec3(.3, .6, .1))), m.rgb, .85) * mix(.5, .55, fall(.12, 0., v.y)); }
  // ---------- light out of the water: green-grey silt, more sand near the shore
  float silt = exp(-shore / (12. + 75. * wide.b * lane.r)) * (.35 + .8 * gust.r) + .13 * smoothstep(.52, .57, texture2D(grain, vec2(dot(at, stream) / 6100., dot(at, vec2(-stream.y, stream.x)) / 830.) + .15 * (wide.gb - .5)).g) + .38 * exp(-shore / (90. + 480. * lane.r)) + .34 * boil; vec3 body = mix(vec3(.011, .046, .049), vec3(.052, .088, .053), clamp(silt, 0., 1.)); body = mix(body, vec3(.150, .125, .062), .85 * mud);
  vec3 inWater = body * (sunLight * toSun.y * mix(.10, 1., sunny) + skyLight) * .3183 * mix(1., .6, in0 * exp(-shore / .5)) * (1. - .45 * block) * (1. + .3 * (a.z + a2.z) + .6 * dot(s, -toSun.xz));
  // ---------- sun path
  vec3 h = normalize(v + toSun); vec2 off = h.xz / h.y + s; float V = lost * mix(1., .42, smoothstep(150., 900., dist)), D = exp(-dot(off, off) / V) / (3.1416 * V), Fh = .02 + .98 * pow(1. - clamp(dot(h, v), 0., 1.), 5.), glint = 1.; // from afar the calmer water between the gusts makes the core
  if (dist > 40.) { float cell = exp2(floor(log2(max(sqrt(length(dFdx(at)) * length(dFdy(at))), .02) * 1.5))); vec2 g = at / cell, i = floor(g); uvec2 k = uvec2(ivec2(i)) * uvec2(1597334677u, 3812015801u); uint m = (k.x ^ k.y) * 1597334677u; m ^= m >> 15; m *= 2246822519u; m ^= m >> 13; vec3 q = vec3(m & 1023u, (m >> 10) & 1023u, (m >> 20) & 1023u) / 1023.; // single waves that catch the sun, each for a moment
    float on = pow(.5 + .5 * sin(6.2832 * (q.x + time * (.25 + .5 * q.y))), 12.) * q.z * q.z * (.25 + 1.5 * smoothstep(.35, .7, texture2D(grain, g / 37.).b)) * fall(.75, .1, length(g - i - .5 + .3 * (q.yx - .5))); float steep_ = smoothstep(.25, .6, v.y), W = V + .5 * all; // seen from high above: few bright sparks on blue; the even glow showed the weave of the waves
    vec2 o = h.xz / h.y + .5 * s; glint = mix(1., mix(.3, .1, steep_) + 24. * on * mix(1., min(exp(-dot(o, o) / W) / (3.1416 * W * max(D, 1e-9)), 1e3), steep_), max(smoothstep(40., 250., dist), steep_ * smoothstep(40., 70., dist)) * (1. - .85 * smoothstep(1500., 4500., dist))); }
  vec3 sparkle = sunLight * min(Fh * D / (4. * max(v.y, .05 + .45 * steep) * pow(h.y, 4.)), 60.) * mix(.6, .85, smoothstep(300., 1500., dist)) * glint * sunny * sunny;
  // ---------- clear enough to see the ground just under the surface
  float deep = max(up_ - slope_, 0.), murk = ground < ${DEEP + 1}. ? 1. : max(1. - exp(-deep * 2.1 * (1. + .8 / max(v.y, .25))), smoothstep(.2, .6, ground)); murk = mix(1., murk, cover); float through = murk * (1. - F); vec3 c_ = above * F + inWater * through + sparkle; float alpha = clamp(F + through + .4 * sparkle.g, .02, 1.); // glitter over clear water covers the ground, else it turns to grey flakes
  c_ /= alpha;
  vec3 froth = vec3(.74, .77, .76) * (sunLight * toSun.y * sunny + skyLight) * .3183; c_ = mix(c_, froth, foam * .8); alpha = mix(alpha, 1., foam); if (ground > ${DEEP + 1}. && ground < .2) alpha *= smoothstep(0., .04, film); // the last film of water on a step has no edge
  if (dist > 5000.) c_ = mix(c_, sky(vec3(-v.x, .02, -v.z), 2.), .65 * smoothstep(5000., 30000., dist)); // the horizon melts into the sky instead of cutting it
  gl_FragColor = vec4(mix(c_, haze, 1. - exp(-density * density * dist * dist)), alpha);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export function addRiver(scene, { level = -10, toSun, sky, cull = null, mirrorReach = 1300, calm = BASINS }) {
  // one river a scene: two sheets at the same height fight for every pixel. A page that asks again (its own, on top of far/) gets the first
  if (scene.userData.river) return scene.userData.river;
  const random = seeded(25),
    grain = makeGrain(),
    reversed = { value: null },
    waves = TILES.map((t) => makeWaves(t, random)),
    waveTargets = TILES.map(() => {
      const t = target(256, THREE.RGBAFormat, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping });
      t.texture.anisotropy = 4;
      return t;
    }),
    waveStep = pass(
      `uniform vec4 w[${WAVES}]; uniform float p[${WAVES}]; varying vec2 uv_; void main() { vec2 s = vec2(0.); float h = 0.; for (int i = 0; i < ${WAVES}; i++) { float a = 6.2831853 * dot(w[i].xy, uv_) + p[i]; s += w[i].xy * w[i].z * cos(a); h += w[i].w * sin(a); } gl_FragColor = vec4(s, h, dot(s, s)); }`,
      { w: { value: null }, p: { value: null } },
    ),
    waveValues = waves.map((list, i) => {
      const unit = (2 * Math.PI) / TILES[i].size;
      return { w: list.map((q) => new THREE.Vector4(q.kx / unit, q.ky / unit, (q.slope / q.k) * unit, q.slope / q.k)), p: new Float32Array(WAVES) };
    }),
    seed = pass('uniform sampler2D shape; varying vec2 uv_; void main() { gl_FragColor = vec4(texture2D(shape, uv_).r > .02 ? floor(gl_FragCoord.xy) : vec2(-1.), 0., 1.); }', { shape: { value: null } }),
    spread = pass(
      'uniform sampler2D from; uniform int hop; void main() { ivec2 c = ivec2(gl_FragCoord.xy), top = textureSize(from, 0) - 1; vec2 best = vec2(-1.); float d = 1e9; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) { ivec2 q = c + ivec2(x, y) * hop; if (any(lessThan(q, ivec2(0))) || any(greaterThan(q, top))) continue; vec2 s = texelFetch(from, q, 0).rg; if (s.x < 0.) continue; vec2 e = s - vec2(c); float l = dot(e, e); if (l < d) { d = l; best = s; } } gl_FragColor = vec4(best, 0., 1.); }',
      { from: { value: null }, hop: { value: 1 } },
    ),
    gather = pass(
      `uniform sampler2D shape, from; uniform float texel; void main() { ivec2 c = ivec2(gl_FragCoord.xy); vec2 s = texelFetch(from, c, 0).rg; float low = 1e3; for (int y = -1; y < 2; y++) for (int x = -1; x < 2; x++) low = min(low, texelFetch(shape, clamp(c + ivec2(x, y), ivec2(0), textureSize(shape, 0) - 1), 0).r); gl_FragColor = vec4(low < ${DEEP + 1}. ? ${DEEP}. : low, s.x < 0. ? 4000. : max(distance(s, vec2(c)) - .5, 0.) * texel, 0., 1.); }`, // beside a wall there is no bottom to be seen: the lowest neighbour counts
      { shape: { value: null }, from: { value: null }, texel: { value: 1 } },
    ),
    // the ground around, averaged over a metre: how much higher it is than here, how much of it goes on without a wall (0 at the outer edge of steps), which way is inland.
    // Once per map with many looks; a few looks per pixel left straight lines on the water, and cost more
    bed = pass(
      `uniform sampler2D field; uniform float size; varying vec2 uv_; void main() { vec2 f = textureLod(field, uv_, 0.).rg; float N = 48., R = max(1., 1.5 * size / float(textureSize(field, 0).x)), sum = 0., n = 1.; vec2 up = vec2(0.), off = vec2(0.);
        for (float i = .5; i < N; i++) { vec2 d = sqrt(i / N) * vec2(cos(i * 2.39996), sin(i * 2.39996)), h = textureLod(field, uv_ + d * R / size, 0.).rg; d.y = -d.y; float w = 1. - smoothstep(.25, .4, abs(h.r - f.r)); sum += w * (h.r - f.r); n += w; up += w * d * (h.r - f.r); off -= d * h.g; }
        up *= 192. / N; off *= 4. / (N * R); float cover = smoothstep(.55, 1., n / (N + 1.)), beach = cover * step(${DEEP + 1}., f.r) * (1. - smoothstep(.5, 1.5, -f.r));
        gl_FragColor = vec4(f.r < ${DEEP + 1}. ? 0. : sum / n, cover, mix(off / max(length(off), .5), up / max(length(up), .1), beach)); }`,
      { field: { value: null }, size: { value: 1 } },
    ),
    charts = [new Chart(160, 1024), new Chart(8192, 2048)],
    down = new THREE.OrthographicCamera(),
    mirrorCam = new THREE.PerspectiveCamera(),
    mirror = new THREE.WebGLRenderTarget(960, 540, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, depthTexture: new THREE.DepthTexture(960, 540, THREE.FloatType) }),
    heaven = new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }),
    heavenCam = new THREE.CubeCamera(0.1, 10, heaven),
    u = {
      eye: { value: new THREE.Vector3() },
      toSun: { value: toSun.clone().normalize() },
      sunLight: { value: new THREE.Color(0) },
      skyLight: { value: new THREE.Color(0) },
      haze: { value: new THREE.Color() },
      density: { value: 0 },
      level: { value: level },
      time: { value: 0 },
      reach: { value: 40000 },
      first: { value: 1 },
      rise: { value: 1 },
      grain: { value: grain },
      heaven: { value: heaven.texture },
      wind: { value: WIND },
      stream: { value: new THREE.Vector2(...RIVER) },
      piers: { value: PIERS.map((p) => new THREE.Vector4(...p)) },
      mirror: { value: mirror.texture },
      mirrorDepth: { value: mirror.depthTexture },
      mirrorOn: { value: 0 },
      mirrorProj: { value: new THREE.Matrix4() },
      mirrorBack: { value: new THREE.Matrix4() },
      ...makeCalm(calm),
    };
  waveTargets.forEach((t, i) => (u['wave' + i] = { value: t.texture }));
  const turns = [TILES[0].turn, TILES[1].turn, TILES[2].turn, TILES[0].turn - 0.42, TILES[2].turn - 0.9],
    sizes = [TILES[0].size, TILES[1].size, TILES[2].size, TILES[0].size * 1.618, 0.97];
  turns.forEach((a, i) => (u['turn' + i] = { value: new THREE.Vector4(Math.cos(a), Math.sin(a), 0, 0) }));
  bed.uniforms.field.value = charts[0].field.texture;
  charts.forEach((c, i) => {
    u['field' + i] = { value: c.field.texture };
    if (!i) u.bed0 = { value: c.bed.texture };
    u['shade' + i] = { value: c.shade.texture };
    u['box' + i] = c.box;
    u['shadeBox' + i] = c.shadeBox;
    c.shade.texture.anisotropy = 4;
  });

  // ---------- the surface: rings round the camera, close together near you
  const RINGS = 112,
    SPOKES = 168,
    p = [],
    idx = [];
  for (let i = 0; i <= RINGS; i++) for (let j = 0; j < SPOKES; j++) p.push(Math.cos((j / SPOKES) * 2 * Math.PI), Math.sin((j / SPOKES) * 2 * Math.PI), i / RINGS);
  for (let i = 0; i < RINGS; i++)
    for (let j = 0; j < SPOKES; j++) {
      const a = i * SPOKES + j,
        b = i * SPOKES + ((j + 1) % SPOKES);
      idx.push(a, b, a + SPOKES, b, b + SPOKES, a + SPOKES);
    }
  const geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3)).setIndex(idx),
    river = new THREE.Mesh(geometry, new THREE.ShaderMaterial({ uniforms: u, vertexShader: SURFACE_VS, fragmentShader: SURFACE_FS, transparent: true, side: THREE.DoubleSide, defines: { FAR_DEPTH: '1.' } }));
  river.name = 'river';
  river.frustumCulled = false;
  river.renderOrder = -1; // after everything solid, before other see-through things
  scene.add(river);
  // For the realistic walk (update() is called): an alpha above 3.5 means "this moves by itself" (1.05 to 3.5 is the car, drive/smear.js), so its smoothing over time leaves the water sharp (TAA_FS in app/shaders.js, made for the fountain).
  // The sky behind the water has alpha 0 there, so a second draw writes the mark: alpha only, the colour stays.
  const mark = new THREE.Mesh(geometry, new THREE.ShaderMaterial({ uniforms: u, defines: river.material.defines, vertexShader: SURFACE_VS, fragmentShader: 'void main() { gl_FragColor = vec4(0., 0., 0., 4.); }', transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.ZeroFactor }));
  mark.frustumCulled = false;
  mark.renderOrder = -0.99;
  mark.visible = false;
  river.add(mark);

  // ---------- is any water in the picture? If not, nothing below is worked out
  let queries = [], // one for each time the water is drawn in a picture
    drawn = 0,
    asked = false,
    waiting = false,
    byHand = false,
    seen = true,
    near = [], // for each of them: did that picture start at your feet?
    close = true, // water seen in two such pictures in a row
    wet = true, // and in the last one
    busy = false,
    main = false;
  river.onBeforeRender = (renderer, _, camera) => {
    if (busy || !main || waiting) return;
    const gl = renderer.getContext();
    gl.beginQuery(gl.ANY_SAMPLES_PASSED, (queries[drawn] ??= gl.createQuery()));
    asked = true;
    // the realistic walk draws what lies beyond 600 m first, without the houses in front: water seen there may be hidden, and is too far for a mirror picture. From the matrix, camera.near is not kept up to date there
    const e = camera.projectionMatrix.elements;
    near[drawn] = e[14] / (e[10] + (reversed.value ? 1 : -1)) < 100;
  };
  river.onAfterRender = (renderer) => {
    if (!asked) return;
    const gl = renderer.getContext();
    gl.endQuery(gl.ANY_SAMPLES_PASSED);
    asked = false;
    drawn++;
  };
  // The card answers some pictures late: turn to the river fast and its reflection popped in after 7 of them. So the map is asked first: does the view point at water within 600 m, newly or after a turn?
  let looked = null, // which way, when the mirror was last switched on for that
    until = 0; // the mirror stays on until then
  const shoreAt = (x) => {
    const i = Math.max(1, SHORE.findIndex((p) => p[0] >= x)),
      [a, b] = [SHORE[i - 1], SHORE[i]];
    return a[1] + (b[1] - a[1]) * Math.min(1, Math.max(0, (x - a[0]) / (b[0] - a[0])));
  };
  // metres to the river on the map, in any direction; 0 beyond the shore's line
  function offShore(x, y) {
    if (y < shoreAt(x)) return 0;
    let best = Infinity;
    for (let i = 1; i < SHORE.length; i++) {
      const [a, b] = SHORE[i - 1],
        u = SHORE[i][0] - a,
        v = SHORE[i][1] - b,
        t = Math.min(1, Math.max(0, ((x - a) * u + (y - b) * v) / (u * u + v * v)));
      best = Math.min(best, Math.hypot(x - a - t * u, y - b - t * v));
    }
    return best;
  }
  const shot = new THREE.Matrix4(); // where the camera stood for the last mirror picture
  let age = Infinity, // pictures since then
    lens = 0;
  function stale(camera, every) {
    const e = camera.matrixWorld.elements,
      s = shot.elements;
    // seen, but more than 150 m from the water, every third picture will do: the water looks it up with the matrices of that time. Not after a turn of 4 degrees, a jump or another lens: the old picture does not reach that far
    if (!fresh && ++age < every && (every > 3 || (lens === camera.projectionMatrix.elements[0] && e[8] * s[8] + e[9] * s[9] + e[10] * s[10] > 0.9976 && Math.hypot(e[12] - s[12], e[13] - s[13], e[14] - s[14]) < 3))) return false;
    shot.copy(camera.matrixWorld);
    lens = camera.projectionMatrix.elements[0];
    age = 0;
    return true;
  }
  function newly(camera, paused) {
    const e = camera.matrixWorld.elements,
      way = Math.atan2(-e[8], -e[10]);
    if (![-0.8, -0.4, 0, 0.4, 0.8].some((t) => [10, 60, 200, 600].some((d) => -(e[14] + Math.cos(way + t) * d) < shoreAt(e[12] + Math.sin(way + t) * d)))) return (looked = null), false;
    if (looked !== null && !paused && Math.cos(way - looked) > 0.95) return false; // 18 degrees
    looked = way;
    return true;
  }
  function answer(gl) {
    if (!drawn) return;
    waiting = true;
    const all = queries.slice(0, drawn);
    if (!all.every((q) => gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE))) return;
    seen = all.some((q) => gl.getQueryParameter(q, gl.QUERY_RESULT));
    // at the steps, facing the houses, a hair of water shows in 3 of 120 pictures, and each kept the mirror on for a second
    const now = all.some((q, i) => near[i] && gl.getQueryParameter(q, gl.QUERY_RESULT));
    close = now && wet;
    wet = now;
    waiting = false;
    drawn = 0;
  }

  const draw = (renderer, material, to) => {
    quad.material = material;
    renderer.setRenderTarget(to);
    renderer.render(quad, quadCam);
  };
  const Y = new THREE.Vector3(),
    M = new THREE.Matrix4(),
    plane = new THREE.Vector4(),
    size = new THREE.Vector2();
  // a mirrored ray starts at the water and runs away from you: with no water on the way to a thing, it never shows in the mirror. True when you and all of it stand more than 20 m inland of the shore between (when you are far, its middle: all that is left of a square then are its quay edges, and their reflection lies on the river's side); not where the size is unknown or children hang on it
  function inland(o, far) {
    if (!o.isMesh || !o.frustumCulled || o.children.length) return false;
    const ball = o.boundingSphere === undefined ? o.geometry.boundingSphere : o.boundingSphere;
    if (!ball) return false;
    Y.copy(ball.center).applyMatrix4(o.matrixWorld);
    const r = far ? 0 : ball.radius * o.matrixWorld.getMaxScaleOnAxis(),
      { x, z } = u.eye.value,
      south = Math.min(-z, -Y.z - r) - 20,
      west = Math.min(x, Y.x - r),
      east = Math.max(x, Y.x + r);
    return south > shoreAt(west) && south > shoreAt(east) && SHORE.every(([a, b]) => a < west || a > east || b < south);
  }
  let turn = 0;
  function hidden(what, then, dry = 0) {
    if (dry) turn = (turn + 1) % 40;
    // draw the scene without water, sky and see-through things
    // 'shade' also leaves out sheets with cut-out holes (the far ground over the river): the shadow drawing would fill the holes
    // 'solid' keeps those holes open: over the river such a sheet lies 1 m above the water and counted as land, up to a straight line at its last tile
    const off = [], cut = [], holes = (map, below) => { lookDown.uniforms.cut.value = map; lookDown.uniforms.holes.value = below; lookDown.uniformsNeedUpdate = true; };
    scene.traverseVisible((o) => {
      if (o === river || o === sky || (what && (o.isLight || !o.material ? false : o.material.transparent || o.material.isShaderMaterial || o.geometry?.isInstancedBufferGeometry)) || (what === 'shade' && o.material?.alphaTest && o.material.map && !o.isInstancedMesh)) off.push(o);
      else if (dry && o.id % 40 !== turn && inland(o, dry > 150)) off.push(o); // a fortieth of them in every picture: what the card draws in the mirror for the first time must not all come at once by the shore
      else if (what === 'solid' && o.material?.alphaTest && o.material.map && !o.isInstancedMesh) cut.push([o, o.onBeforeRender, o.onAfterRender]);
    });
    for (const [o] of cut) { o.onBeforeRender = () => holes(o.material.map, o.material.alphaTest); o.onAfterRender = () => holes(null, 0); }
    for (const o of off) o.visible = false;
    try {
      then();
    } finally {
      for (const o of off) o.visible = true;
      for (const [o, before, after] of cut) { o.onBeforeRender = before; o.onAfterRender = after; }
    }
  }
  function survey(renderer, camera, chart, job) {
    // one look down; the sunlight look leans the whole scene along the rays until the shadow lies under its owner
    const half = chart.size / 2,
      { x, z } = chart.next,
      sun = u.toSun.value,
      shade = job === 'shade';
    down.left = down.bottom = -half;
    down.right = down.top = half;
    down.near = 0;
    down.far = shade ? 299.6 : 60;
    down._reversedDepth = reversed.value;
    down.updateProjectionMatrix();
    down.position.copy(camera.position);
    down.matrixAutoUpdate = down.matrixWorldAutoUpdate = false;
    const top = level + (shade ? 300 : 12); // below decks and roofs, above every quay
    down.matrixWorldInverse.set(1, 0, 0, -x, 0, 0, -1, z, 0, 1, 0, -top, 0, 0, 0, 1);
    if (shade) down.matrixWorldInverse.multiply(M.set(1, -sun.x / sun.y, 0, (level * sun.x) / sun.y, 0, 1, 0, 0, 0, -sun.z / sun.y, 1, (level * sun.z) / sun.y, 0, 0, 0, 1));
    down.matrixWorld.copy(down.matrixWorldInverse).invert();
    lookDown.uniforms.level.value = level;
    cull?.(down);
    renderer.setClearColor(0, 1);
    hidden(shade ? 'shade' : 'solid', () => {
      scene.overrideMaterial = shade ? lookSun : lookDown;
      renderer.setRenderTarget(shade ? chart.shade : chart.shape);
      if (!shade) {
        const gl = renderer.getContext();
        gl.clearBufferfv(gl.COLOR, 0, [DEEP, 0, 0, 1]);
        renderer.state.buffers.depth.setMask(true);
        renderer.clearDepth();
        renderer.autoClear = false;
      }
      renderer.render(scene, down);
      renderer.autoClear = true;
      scene.overrideMaterial = null;
    });
    if (!shade) {
      seed.uniforms.shape.value = gather.uniforms.shape.value = chart.shape.texture;
      let [from, to] = chart.jump;
      draw(renderer, seed, from);
      for (let hop = chart.res / 2; hop >= 1; hop /= 2) {
        spread.uniforms.from.value = from.texture;
        spread.uniforms.hop.value = hop;
        draw(renderer, spread, to);
        [from, to] = [to, from];
      }
      gather.uniforms.from.value = from.texture;
      gather.uniforms.texel.value = chart.size / chart.res;
      draw(renderer, gather, chart.field);
      if (chart === charts[0]) {
        bed.uniforms.size.value = chart.size;
        draw(renderer, bed, chart.bed);
      }
    }
    (shade ? chart.shadeBox : chart.box).value.set(x, z, 1 / chart.size, chart.size);
  }
  function reflect(renderer, camera, dry) {
    // the scene from as far below the water as you are above it, only what stands out of the water
    renderer.getDrawingBufferSize(size).multiplyScalar(0.5).floor();
    if (mirror.width !== size.x || mirror.height !== size.y) mirror.setSize(size.x, size.y);
    mirrorCam.copy(camera, false);
    mirrorCam.matrixAutoUpdate = mirrorCam.matrixWorldAutoUpdate = false;
    const [wide, , , , , tall] = camera.projectionMatrix.elements; // not camera.fov: a page may set the matrix alone
    mirrorCam.aspect = tall / wide;
    mirrorCam.zoom = 1;
    mirrorCam.clearViewOffset();
    mirrorCam.fov = 2 * Math.atan(1.35 / tall) * 180 / Math.PI; // waves near you mirror what stands above your picture
    mirrorCam.far = mirrorReach + 8 * Math.max(0, camera.position.y - level);
    mirrorCam._reversedDepth = reversed.value;
    mirrorCam.updateProjectionMatrix();
    // flip up and down in the world, then left and right in the picture, so that front faces stay front faces
    M.set(1, 0, 0, 0, 0, -1, 0, 2 * level, 0, 0, 1, 0, 0, 0, 0, 1);
    mirrorCam.matrixWorld.copy(M).multiply(camera.matrixWorld).multiply(M.makeScale(-1, 1, 1));
    mirrorCam.position.setFromMatrixPosition(mirrorCam.matrixWorld);
    mirrorCam.matrixWorldInverse.copy(mirrorCam.matrixWorld).invert();
    cull?.(mirrorCam);
    mirrorCam.far = camera.far;
    mirrorCam.updateProjectionMatrix();
    const e = mirrorCam.projectionMatrix.elements;
    u.mirrorProj.value.multiplyMatrices(mirrorCam.projectionMatrix, mirrorCam.matrixWorldInverse);
    Y.set(0, 1, 0).transformDirection(mirrorCam.matrixWorldInverse);
    plane.set(Y.x, Y.y, Y.z, level - u.eye.value.y); // height above the water in the mirror camera's own space
    const far = (Math.sign(plane.x) || 1) * (plane.x / e[0]) + (Math.sign(plane.y) || 1) * (plane.y / e[5]) - plane.z + plane.w / camera.far;
    // the near side of what is drawn becomes the water itself
    plane.multiplyScalar((reversed.value ? 1 : 2) / Math.max(far, 1e-3));
    const k = reversed.value ? -1 : 1;
    e[2] = k * plane.x;
    e[6] = k * plane.y;
    e[10] = k * plane.z + (reversed.value ? -1 : 1);
    e[14] = k * plane.w;
    mirrorCam.projectionMatrixInverse.copy(mirrorCam.projectionMatrix).invert();
    u.mirrorBack.value.multiplyMatrices(mirrorCam.matrixWorld, mirrorCam.projectionMatrixInverse);
    renderer.setClearColor(0, 0);
    hidden('', () => {
      renderer.setRenderTarget(mirror);
      renderer.render(scene, mirrorCam);
    }, dry);
  }
  function heavens(renderer) {
    // the page's own sky as light from every side, without the sun's disc: that one glitters by itself
    const sun = sky.material.uniforms?.toSun,
      was = sun?.value;
    if (sun) sun.value = new THREE.Vector3(0, -1, 0);
    heavenCam.update(renderer, sky);
    if (sun) sun.value = was;
  }

  let before = null,
    fresh = true,
    lit = false,
    things = 0,
    listening = false;
  function forget() {
    fresh = true;
    queries = [];
    drawn = 0;
    asked = waiting = false;
    seen = close = wet = true;
    charts.forEach((c) => c.forget());
  }
  const earlier = scene.onBeforeRender;
  scene.onBeforeRender = function (renderer, s, camera, to) {
    if (busy) return;
    earlier?.call(this, renderer, s, camera, to);
    main = camera.isPerspectiveCamera && !camera.parent?.isCubeCamera;
    if (main && !byHand) picture(renderer, camera);
  };
  function picture(renderer, camera) {
    // everything that is worked out once per picture
    if (!listening) {
      listening = true;
      renderer.domElement.addEventListener('webglcontextrestored', forget);
    }
    const now = performance.now(),
      paused = now - (before ?? 0) > 200,
      dt = Math.min(Math.max(now - (before ?? now), 0), 100) / 1000; // asleep or slow: the water waits
    before = now;
    if (reversed.value === null) {
      reversed.value = renderer.state.buffers.depth.getReversed();
      river.material.defines.FAR_DEPTH = reversed.value ? '0.' : '1.';
      if (reversed.value) river.material.defines.REVERSED = 1;
    }
    u.eye.value.setFromMatrixPosition(camera.matrixWorld);
    const { x, y, z } = u.eye.value,
      high = Math.max(y - level, 0.3);
    u.first.value = Math.max(0.35, 0.2 * high);
    turns.forEach((a, i) => {
      const t = u['turn' + i].value,
        X = t.x * x - t.y * z,
        Z = t.y * x + t.x * z,
        one = (v) => v / sizes[i] - Math.floor(v / sizes[i]);
      t.z = one(X);
      t.w = one(Z);
    });
    answer(renderer.getContext());
    if (newly(camera, paused) || close) until = now + 1000;
    if (now < until) seen = true;
    const covered = !!globalThis.walk?.covered, // the walk's loading screen hides the picture
      off = offShore(x, -z);
    if (!seen && !fresh && !(covered && off < 1000)) return;
    u.time.value += dt;

    const state = {
      target: renderer.getRenderTarget(),
      face: renderer.getActiveCubeFace(),
      alpha: renderer.getClearAlpha(),
      color: renderer.getClearColor(new THREE.Color()),
      auto: renderer.shadowMap.autoUpdate,
      needs: renderer.shadowMap.needsUpdate,
      clear: renderer.autoClear,
    };
    busy = true;
    renderer.shadowMap.autoUpdate = renderer.shadowMap.needsUpdate = false;
    renderer.autoClear = true;
    let moved = false;
    try {
      if (!lit) {
        lit = true;
        scene.traverse((o) => {
          if (o.isDirectionalLight && u.sunLight.value.r === 0) u.sunLight.value.copy(o.color).multiplyScalar(o.intensity);
          if (o.isHemisphereLight) u.skyLight.value.copy(o.color).multiplyScalar(o.intensity);
        });
      }
      if (scene.fog) {
        u.haze.value.copy(scene.fog.color);
        u.density.value = scene.fog.density ?? 0;
      }
      if (fresh) heavens(renderer);
      waves.forEach((list, i) => {
        const { w, p } = waveValues[i];
        list.forEach((q, j) => (p[j] = (q.phase = (q.phase - q.speed * dt) % (2 * Math.PI))));
        waveStep.uniforms.w.value = w;
        waveStep.uniforms.p.value = p;
        draw(renderer, waveStep, waveTargets[i]);
      });
      // charts: at most one look down per picture
      if (things !== scene.children.length) {
        things = scene.children.length;
        charts.forEach((c) => (c.jobs = { shape: true, shade: true }));
      }
      const wide = 160 * 2 ** Math.max(0, Math.ceil(Math.log2(high / 28)));
      for (const [i, c] of charts.entries()) {
        const want = i ? c.size : Math.min(wide, 2560),
          drift = Math.hypot(x - (c.next?.x ?? 1e9), z - (c.next?.z ?? 1e9));
        if (drift > c.size * 0.14 || want !== c.size) {
          c.size = want;
          c.next = { x, z };
          c.jobs = { shape: true, shade: true };
          c.last = -1e9;
        }
        const job = c.jobs.shape ? 'shape' : c.jobs.shade ? 'shade' : null;
        if (!job || (job === 'shape' && now - c.last < 900)) continue;
        if (job === 'shape') c.last = now;
        c.jobs[job] = false;
        survey(renderer, camera, c, job);
        moved = true;
        break;
      }
      const { smoothstep } = THREE.MathUtils,
        low = 1 - smoothstep(high, 230, 330), // from the deck of Cristo Rei (190 m) the towers still show in the water, photo 407
        // `close` also counts water between 600 and 700 m, where the walk's near picture ends: from a street too far to make out a reflection, from high places not
        far = covered ? 1 : Math.max(1 - smoothstep(off, 500, 600), smoothstep(high, 40, 60));
      u.mirrorOn.value = now >= until ? 0 : low * far;
      // unseen mirror pictures: what the card draws in it for the first time stops the walk, so it must not all come at once where the mirror starts. Under the loading screen also before the card has answered whether there is water
      const every = u.mirrorOn.value > 0 ? (off > 150 && !covered ? 3 : 1) : !low ? 0 : now < until ? 60 : covered && off < 1000 ? 10 : 0;
      if (!every) age = Infinity;
      else if (stale(camera, every)) {
        // the unseen pictures keep what stands inland, they are there to draw everything once
        reflect(renderer, camera, u.mirrorOn.value > 0 && !covered ? off : 0);
        moved = true;
      }
      fresh = false;
    } finally {
      busy = false;
      renderer.shadowMap.autoUpdate = state.auto;
      renderer.shadowMap.needsUpdate = state.needs;
      renderer.autoClear = state.clear;
      renderer.setClearColor(state.color, state.alpha);
      renderer.setRenderTarget(state.target, state.face);
      if (moved) cull?.(camera, state.needs); // back to what the page wants to see
    }
  }
  // defined apart: Object.assign would copy the answer of this moment, not ask each time
  Object.defineProperty(river, 'inView', { get: () => seen });
  return (scene.userData.river = Object.assign(river, {
    steps: [waveStep, seed, spread, gather, bed, lookDown, lookSun], // for the test page
    update(renderer, camera) {
      // for a page that draws one picture in several parts: call it once per picture, before the first part, with a camera that sees all of it
      byHand = mark.visible = true;
      picture(renderer, camera);
    },
    refresh: () => charts.forEach((c) => (c.jobs = { shape: true, shade: true })), // something was moved, shown or hidden by the shore
  }));
}
