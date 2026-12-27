// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The simple city: loads square tiles by distance, hides what a detailed part replaces, answers "how high is the ground here and which street is it".
// Another page can use it too:  const far = await openFar(scene, { hide: true });  then far.follow(camera.position) once per frame.
// Our metres are x east, y north (towards the theatre), z up; three.js has x, z up as y, and -y as z.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const NAMES = [
    'asphalt',
    'sett',
    'tram',
    'rail',
    'ballast',
    'tram_up',
    'steps',
    'lane',
    'square',
    'pavement',
    'path',
    'green',
    'block',
    'quay',
    'pool',
    'stone',
  ],
  STONE = 15; // order of KINDS in build.py
const COLOURS = [
  '7d7870',
  '77736c',
  '716d67',
  '6e675d',
  '7d7466',
  'b3aa98',
  'b9b0a0',
  'a29f98',
  'c9c5bb',
  'b3b1a7',
  'b8a98c',
  '66743f',
  '9c8f78',
  'a9a69f',
  '4f8a99',
  '97938b',
];

// ---------- the baked light (light.py): the sun stands still, so shadow and sky light of the whole city fit in two small pictures
const LIGHT = {
  shadowTop: { value: null }, // height below which a point is in shadow
  skySeen: { value: null }, // share of the sky seen from the ground or roof there
  streetWall: { value: null }, // coarse, r: height of the houses round there, g: height of the ground
  lightBox: { value: new THREE.Vector4() },
  softEdge: { value: null }, // what lies on the ground there: light.py
  ours: { value: [0, 0, 0].map(() => new THREE.Vector4()) }, // up to three sides towards today's city: a point on each and the direction out of the piece; zero: this is that city
  softHere: { value: 0 }, // 0: this city's light.bin has no such layer
  live: { value: new THREE.Vector4(0, 0, 0, 0) }, // x, y, z, radius: here the page draws its own sharp shadows
};
async function readLight(packed) {
  const raw = await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),
    [w, h, w2, h2] = new Uint32Array(raw, 0, 4),
    [x0, y0] = new Float32Array(raw, 16, 2),
    b = new Uint8Array(raw, 24),
    n = w * h,
    m = n / 4,
    top = new Uint16Array(n),
    seen = new Uint8Array(m),
    wall = new Uint8Array(2 * w2 * h2);
  const plain = 2 * n + m + 2 * w2 * h2;
  if (b.length !== plain && b.length !== plain + n) throw new Error('light.bin is damaged');
  for (let j = 0, i = 0; j < h; j++)
    for (let k = 0, a = 0; k < w; k++, i++) top[i] = THREE.DataUtils.toHalfFloat((a = (a + b[i] + 256 * b[n + i]) & 65535) / 2.5 - 20);
  for (let j = 0, i = 0; j < h / 2; j++) for (let k = 0, a = 0; k < w / 2; k++, i++) seen[i] = 8 * (a = (a + b[2 * n + i]) & 255);
  for (let part = 0, i = 2 * n + m; part < 2; part++)
    for (let j = 0, o = 0; j < h2; j++) for (let k = 0, a = 0; k < w2; k++, o++) wall[2 * o + part] = a = (a + b[i++]) & 255;
  const soft = b.length > plain ? new Uint8Array(n) : null;
  if (soft) for (let j = 0, i = 0; j < h; j++) for (let k = 0, a = 0; k < w; k++, i++) soft[i] = a = (a + b[plain + i]) & 255;
  const picture = (a, w, h, format, type) => {
    const t = new THREE.DataTexture(a, w, h, format, type);
    t.unpackAlignment = 1;
    t.magFilter = t.minFilter = THREE.LinearFilter;
    t.needsUpdate = true;
    return t;
  };
  return {
    shadowTop: picture(top, w, h, THREE.RedFormat, THREE.HalfFloatType),
    skySeen: picture(seen, w / 2, h / 2, THREE.RedFormat, THREE.UnsignedByteType),
    streetWall: picture(wall, w2, h2, THREE.RGFormat, THREE.UnsignedByteType),
    lightBox: new THREE.Vector4(x0 - 0.5, y0 - 0.5, 2 * w, 2 * h),
    softEdge: soft && picture(soft, w, h, THREE.RedFormat, THREE.UnsignedByteType),
    softHere: soft ? 1 : 0,
    ours: [0, 0, 0].map(() => new THREE.Vector4()),
  };
}
const useLight = (l) => {
  for (const k in l) LIGHT[k].value = walking[k].value = l[k];
};
// a piece's own copy of a material: the same shader, with the piece's baked light. walking: for what stands round the walker, whose light changes with him
let whose = LIGHT;
const walking = { ...LIGHT, ...Object.fromEntries(['shadowTop', 'skySeen', 'streetWall', 'lightBox'].map((k) => [k, { value: null }])) };
function lit(m, light) {
  const q = m.clone();
  q.onBeforeCompile = (s, r) => {
    const was = whose;
    whose = light;
    m.onBeforeCompile(s, r);
    whose = was;
  };
  q.customProgramCacheKey = () => m.customProgramCacheKey();
  return q;
}
function addLight(s, lift = '.15', baked = false, shade = 'vec3(.68, .55, .43)') {
  // baked: never make room for the page's own shadows (crowns are too coarse to throw one on themselves)
  if (!LIGHT.shadowTop.value) return;
  // s: a Lambert shader with the world position in `at`. Sunlight times the baked shadow, sky light times the share of sky
  Object.assign(s.uniforms, whose);
  s.fragmentShader = s.fragmentShader
    .replace('#include <common>', '#include <common>\nuniform sampler2D shadowTop, skySeen, streetWall; uniform vec4 lightBox, live;')
    .replace(
      '#include <lights_fragment_end>',
      `#include <lights_fragment_end>
      { vec3 wn = inverseTransformDirection(normal, viewMatrix); float side = 1. - smoothstep(.2, .6, abs(wn.y)); vec2 q = vec2(at.x, -at.z) + vec2(wn.x, -wn.z) * 2.6 * side, uv = (q - lightBox.xy) / lightBox.zw;
        if (all(greaterThan(uv, vec2(0.))) && all(lessThan(uv, vec2(1.)))) {
          float inSun = smoothstep(-.7, .9, at.y + ${lift} - texture2D(shadowTop, uv).r), own = ${baked ? 'false' : 'live.w > 0.'} ? smoothstep(.8, 1., distance(at.xz, live.xz) / live.w) : 1.;
          vec2 wall = texture2D(streetWall, uv).rg * 255.; float up = side * clamp((at.y + 20. - wall.g) / max(3., wall.r / 4.), 0., 1.), open = mix(texture2D(skySeen, uv).r * 255. / 248., 1., up);
          reflectedLight.directDiffuse *= mix(1., inSun, own); reflectedLight.indirectDiffuse *= mix(${shade}, vec3(1.), open); } }`,
    );
}

// ---------- what only shows within about 60 m: one tiling picture of small stones, made here, and the rooms behind the windows
const NEAR = { stones: { value: null }, rooms: { value: null } };
function nearPictures() {
  const N = 512,
    G = 40, // stones along one side
    a = new Uint8Array(4 * N * N),
    r = (i, j, k) => {
      const v = Math.sin(((i + G) % G) * 127.1 + ((j + G) % G) * 311.7 + k * 74.7) * 43758.5453;
      return v - Math.floor(v);
    };
  for (let y = 0, o = 0; y < N; y++)
    for (let x = 0; x < N; x++, o += 4) {
      const u = (x / N) * G,
        v = (y / N) * G,
        i = Math.floor(u),
        j = Math.floor(v);
      let one = 9,
        two = 9,
        id = 0;
      for (let b = -1; b < 2; b++)
        for (let c = -1; c < 2; c++) {
          const d = Math.max(Math.abs(i + c + 0.5 + (r(i + c, j + b, 1) - 0.5) * 0.45 - u), Math.abs(j + b + 0.5 + (r(i + c, j + b, 2) - 0.5) * 0.45 - v));
          if (d < one) [two, one, id] = [one, d, r(i + c, j + b, 3)];
          else if (d < two) two = d;
        }
      a[o] = 255 * Math.min(1, Math.max(0, (two - one) * 5)); // 0 in the joint, 1 on the stone
      a[o + 1] = 255 * id;
      a[o + 2] = 255 * r(x, y * 1.37, 4);
      a[o + 3] = 255;
    }
  const t = new THREE.DataTexture(a, N, N);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.generateMipmaps = true;
  t.minFilter = THREE.LinearMipmapLinearFilter;
  t.magFilter = THREE.LinearFilter;
  t.anisotropy = 8;
  t.needsUpdate = true;
  NEAR.stones.value = t;
  NEAR.rooms.value = new THREE.TextureLoader().load('/city/shared/interiors_c.webp', undefined, undefined, () => {}); // dark rooms and curtains, 4 x 4; without it the panes stay black
  NEAR.rooms.value.colorSpace = THREE.SRGBColorSpace;
}

const GROUND_SHADE = 'mix(vec3(.49, .515, .495), vec3(.53, .66, .88), side)'; // the hand-built floors have their grey from shade() in parts/ground/lay-next.js
export function groundMaterial() {
  const m = new THREE.MeshLambertMaterial(),
    look = { value: COLOURS.map((c) => new THREE.Color('#' + c)) };
  m.onBeforeCompile = (s) => {
    s.uniforms.look = look;
    s.uniforms.stones = NEAR.stones;
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        `#include <common>\nattribute vec2 slope; attribute float kind, down, across; varying vec3 at, rel; varying float vKind, vAcross, vSteep;`,
      )
      .replace(
        '#include <defaultnormal_vertex>',
        `float upward = sqrt(max(0., 1. - dot(slope, slope))); vec3 transformedNormal = mat3(viewMatrix) * vec3(slope.x, down > .5 ? -upward : upward, -slope.y);`,
      )
      .replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>\nat = (modelMatrix * vec4(position, 1.)).xyz; rel = at - cameraPosition; vKind = kind; vSteep = length(slope); vAcross = across * 65535. / 8191. - 4.;`,
      );
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>\nuniform vec3 look[16]; uniform sampler2D stones, softEdge; uniform float softHere; uniform vec4 ours[3]; varying vec3 at, rel; varying float vKind, vAcross, vSteep;
      float h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.), f.x), f.y); }`,
      )
      .replace(
        '#include <color_fragment>',
        `int k = int(vKind + .5); vec3 c = look[k]; float px = length(fwidth(at)), near = 1. - smoothstep(.02, .12, px);
        vec2 mq = at.xz - vec2(-450., -1250.), ml = vec2(-250., -700.); float marques = 1. - smoothstep(330., 480., length(mq - ml * clamp(dot(mq, ml) / dot(ml, ml), 0., 1.))); if (k == 10 && marques > .5) { k = 9; c = mix(look[9], look[1], .35); }
        if (k > 6 && k < 13) { vec2 g = at.xz; float broad = n2(g / 7.3 + 3.), mid = n2(g / 2.1 + 17.), small = mix(n2(g / .55 + 41.), .5, smoothstep(.2, .8, px)), v = k == 11 ? 1. : k == 12 ? .5 : 0.;
          ${LIGHT.shadowTop.value ? 'vec2 su = (vec2(at.x, -at.z) - lightBox.xy) / lightBox.zw; if (softHere > .5 && all(greaterThan(su, vec2(0.))) && all(lessThan(su, vec2(1.)))) v = texture2D(softEdge, su).r;' : ''}
          float s = v + (mid - .5) * .16 + (n2(g / .8 + 7.) - .5) * .22 + (mix(n2(g / .19 + 61.), .5, smoothstep(.08, .3, px)) - .5) * .16, weeds = smoothstep(.56, .74, .55 * broad + .30 * n2(g / .9 + 23.) + .15 * small + .9 * smoothstep(.10, .34, vSteep));
          vec3 lawn = mix(look[11] * vec3(.86, .96, .74), look[11] * vec3(1.16, 1.10, 1.12), mid * .6 + small * .4); lawn = mix(lawn, vec3(.235, .205, .092), .85 * smoothstep(.42, .76, .5 * broad + .32 * mid + .18 * small)); lawn *= .86 + .28 * small;
          vec3 bare = look[12] * (.80 + .22 * broad + .20 * mid) * (.90 + .20 * small); bare = mix(bare, lawn, .75 * weeds);
          float fine_ = 1. - smoothstep(.006, .05, px); if (fine_ > 0.) { bare *= 1. + fine_ * (.34 * (n2(g * 17.) - .5) + .42 * (n2(g * 53.) - .5)); lawn *= 1. + fine_ * (.5 * (n2(g * vec2(41., 97.)) - .5) + .5 * (n2(g * vec2(89., 37.) + 9.) - .5)); }
          float green = k == 11 ? smoothstep(.56, .68, s) : k == 12 ? smoothstep(.72, .84, s) : smoothstep(.76, .86, s), earth = k > 10 ? 1. : .85 * smoothstep(.40, .50, s);
          if (k > 10 && softHere > .5) { vec2 t = g / 1.0 + .5 * vec2(step(.5, fract(g.y * .5)), 0.), tw = fwidth(g) + 1e-4, te = .5 - abs(fract(t) - .5); vec3 slab = vec3(.33, .315, .285) * (.80 + .22 * broad + .14 * mid) * (.93 + .12 * h2(floor(t)) * (1. - smoothstep(.2, .7, px))); slab *= 1. - .35 * (1. - smoothstep(.2, .6, px)) * max(1. - smoothstep(.006, .012 + tw.x, te.x), 1. - smoothstep(.006, .012 + tw.y, te.y)); slab *= 1. + (1. - smoothstep(.01, .06, px)) * .25 * (n2(g * 47.) - .5); bare = mix(slab, bare, smoothstep(.20, .30, v + .10 * (mid - .5))); }
          c = mix(mix(c, bare, earth), lawn, green); }      // steep ground between houses is overgrown
        c *= .93 + .10 * n2(at.xz * .35) + .06 * n2(at.xz * 2.1) * (1. - smoothstep(.2, 1., px)) + near * .05 * (h2(floor(at.xz * 9. + .37)) - .5) * (k == 15 ? 0. : 1.);
        if (k == 0) { float old = n2(at.xz * .13 + 7.), wear = n2(at.xz * .55) * .6 + n2(at.xz * 1.9) * .4, fine = 1. - smoothstep(.25, 1.2, px); c = mix(c, c * vec3(1.12, 1.10, 1.06), smoothstep(.42, .66, old)); c *= mix(1., .80 + .40 * wear, fine);
          vec2 q = floor(at.xz / vec2(5.3, 3.7)), f = fract(at.xz / vec2(5.3, 3.7)); float mend = step(.90, h2(q)) * step(.12, f.x) * step(f.x, .12 + .5 * h2(q + 3.) + .3) * step(.2, f.y) * step(f.y, .75); c *= 1. - .22 * mend * fine; }      // worn asphalt: paler stretches, stains, mended squares
        if (k == 0) { vec2 g = at.xz; float fresh = 1.; for (int i = 0; i < 3; i++) fresh = min(fresh, smoothstep(0., 40., -dot(g - ours[i].xy, ours[i].zw)));
          fresh = max(fresh, marques);
          if (fresh > 0.) { float mid = n2(g * .6), stone_ = 1. - smoothstep(.004, .03, px), grain = 1. - smoothstep(.015, .10, px), age = smoothstep(.40, .70, n2(g * .045 + 7.) * .75 + .25 * n2(g * .31)); vec3 a = mix(vec3(.120, .118, .116), vec3(.164, .160, .155), age) * (.88 + .24 * mid);
            a *= 1. + stone_ * .75 * (n2(g * 130.) - .5) + grain * .40 * (n2(g * 41.) - .5) + .10 * (n2(g * 5.3) - .5); a += stone_ * .11 * step(.86, h2(floor(g * 95.)));
            float vein = abs(n2(g * .33 + 3.) + .35 * n2(g * 1.3) + .06 * n2(g * 7.) - .70); a *= 1. - .50 * grain * (1. - smoothstep(.003, .010, vein)) * smoothstep(.50, .62, n2(g * .055 + 30.));      // cracks, sealed
            vec2 r = floor(g / vec2(11.3, 7.7)), h = fract(g / vec2(11.3, 7.7)); a *= 1. - .20 * step(.86, h2(r)) * step(.1, h.x) * step(h.x, .3 + .5 * h2(r + 3.)) * step(.2, h.y) * step(h.y, .6);
            c = mix(c, a, fresh); } }
        if (k == 15 && abs(abs(vAcross) - .25) < .1) c = vec3(.300, .298, .290) * (.84 + .16 * n2(at.xz * .4 + at.y) + .16 * n2(at.xz * 2.3 + at.y * 3.)) * (1. - .12 * (1. - smoothstep(.02, .10, px)) * n2(at.xz * 31. + at.y * 17.));      // tunnels and their ramps: concrete
        if (k == 0 && vAcross < -.5) { float m = (-.6 - vAcross) * 20., w = fwidth(m) + 1e-4, e = abs(fract(m / 2.5 + .5) - .5) * 2.5; c = mix(c, vec3(.70, .69, .65) * (.9 + .1 * n2(at.xz * 6.)), (1. - smoothstep(.05, .05 + w * 1.5, e)) * min(1., .10 / w) * (.55 + .40 * n2(at.xz * 2.7))); }      // parking bays, worn white lines (build.py, BAYS)
        if (k < 2 && vAcross > .5) { float m = (vAcross - 2.5) * 32. / 3., w = fwidth(m) + 1e-4, e = abs(fract(m) - .5), bar = mix(1. - smoothstep(.25 - w, .25 + w, e), .5, smoothstep(.4, 1., w)); c = mix(c, vec3(.74, .73, .69) * (.9 + .1 * n2(at.xz * 6.)), bar * (.72 + .26 * n2(at.xz * 2.7))); }      // a zebra crossing, half a metre white, half a metre road, worn by wheels
        if (k == 14 && vAcross < .5) { vec2 q = at.xz * vec2(1.3, 2.1); float soft = 1. - smoothstep(.05, .5, px), wave = (n2(q + n2(at.xz * .7) * 1.5) - .5) * .6 + (n2(q * 3.7) - .5) * .4, flat_ = clamp(1. + normalize(rel).y + wave * .10 * soft, 0., 1.), sky_ = .04 + .96 * pow(flat_, 5.);
          c = mix(vec3(.040, .068, .045), vec3(.22, .39, .54), sky_) * (.88 + .24 * n2(at.xz * .23)); }
        if (k == 14 && vAcross > .5) { float flat_ = 1. - clamp(-normalize(rel).y, 0., 1.); c = mix(vec3(.055, .085, .085), vec3(.13, .22, .33), flat_ * flat_ * flat_) * (.9 + .2 * n2(at.xz * vec2(.5, 1.6))); }      // an old dock: the river's water, not a basin's
        if (k == 15 && vAcross < -1.) { float m = (vAcross + 2.) / .075, w = fwidth(m); c = mix(vec3(.10), vec3(.025), smoothstep(.2, .3, abs(fract(m) - .5)) * (1. - smoothstep(.4, 1., w))); }      // a gully's iron bars
        if (k == 6) { float w = fwidth(at.y) / .165, e = abs(fract(at.y / .165) - .5); c *= mix(1. - .34 * smoothstep(.36 , .46, e) + .06 * smoothstep(.10, .02, e), .90, smoothstep(.25, .9, w)); }      // steps: one dark line per 16.5 cm of height
        if (k == 2 || k == 3 || k == 5) { float w = fwidth(vAcross), r = abs(abs(vAcross) - .55); c = mix(c, vec3(.17, .165, .16), (1. - smoothstep(.04, .04 + w * 1.5, r)) * min(1., .06 / max(w, 1e-4))); }      // two rails
        if (k == 1 || k == 2 || k == 5 || k == 7 || k == 8 || k == 9) c *= mix(1., k < 6 ? .85 : .70, 1. - smoothstep(0., 15., length(max(abs(at.xz - vec2(127.8, 55.)) - vec2(79.8, 73.), 0.))));      // Praça da Figueira is paved darker: ours goes over to its colours within 15 m
        float close = 1. - smoothstep(35., 60., distance(at, cameraPosition));
        if (close > 0.) { vec3 t = texture2D(stones, at.xz / 2.9).rgb;
          if (k == 1 || k == 2 || k == 5) { t = texture2D(stones, at.zx / 5.2).rgb; c *= mix(1., (.58 + .5 * t.r) * (.82 + .32 * t.g), close); }      // granite setts
          else if (k == 7 || k == 8 || k == 9) c *= mix(1., (.46 + .62 * t.r) * (.82 + .32 * t.g), close);      // small limestone cubes
          else if (k == 0) c *= mix(1., .84 + .32 * texture2D(stones, at.xz / 1.3).b, close);
          else if (k == 15) { vec3 up = normalize(cross(dFdx(rel), dFdy(rel))); vec2 n = normalize(up.xz + 1e-5); float q = dot(mod(at.xz, 64.), vec2(-n.y, n.x)) / 1.1, w = fwidth(q); c *= 1. - .45 * step(abs(up.y), .5) * close * near * (1. - smoothstep(.012, .012 + w, abs(fract(q) - .5))); }      // joints between kerb stones
          else if (k == 11 || k == 12) c *= mix(1., .80 + .4 * n2(at.xz * 7.), close); }
        vec3 face = normalize(cross(dFdx(rel), dFdy(rel))); float wall = k == 15 || k == 3 || k == 4 || k == 14 ? 0. : max(smoothstep(.70, .58, abs(face.y)), smoothstep(.86, .80, abs(face.y)) * smoothstep(.36, .46, vSteep)); if (softHere > .5 && (k == 11 || k == 12)) wall = smoothstep(.55, .45, abs(face.y)); // also the flatter triangle in the middle of a wall
        if (wall > 0.) { vec2 along = normalize(vec2(-face.z, face.x) + 1e-5), b = vec2(dot(mod(at.xz, 64.), along) / .62, at.y / .34), w = fwidth(b) + 1e-4; b.x += .5 * mod(floor(b.y), 2.); vec2 e = abs(fract(b) - .5);
          vec3 block = vec3(.40, .375, .32) * (.82 + .26 * h2(floor(b)) * (1. - smoothstep(.2, .7, w.x)) + .2 * n2(vec2(b.x * .3, at.y * .25))); block *= 1. - .35 * max(smoothstep(.45, .49, e.x), smoothstep(.43, .48, e.y)) * (1. - smoothstep(.12, .4, max(w.x, w.y))); if (at.x > -3500. && at.x < -2300. && at.z > -2000.) block = vec3(.47, .455, .42) * (.94 + .08 * n2(vec2(b.x * .2, at.y * .4)) + .05 * n2(vec2(b.x * 3., at.y * .5))) * (1. - .2 * smoothstep(.49, .497, abs(fract(b.x / 4.) - .5)) * (1. - smoothstep(.1, .3, w.x)));
          c = mix(c, block, wall); }      // a drop between two levels is a wall of stone, whatever lies above it
        diffuseColor.rgb = c;`,
      );
    addLight(s, '.15', false, GROUND_SHADE);
    s.fragmentShader = s.fragmentShader.replace('reflectedLight.directDiffuse *= mix(1., inSun, own);', 'if (abs(vAcross - .25) < .1 && (vKind < .5 || vKind > 14.5)) { reflectedLight.directDiffuse = vec3(0.); reflectedLight.indirectDiffuse = diffuseColor.rgb * vec3(.98, .92, .80) * .24; } else { reflectedLight.directDiffuse *= mix(1., inSun, own);').replace('vec3(1.), open); } }', 'vec3(1.), open); } } }');
  };
  return m;
}
const WALLS = ['e9dfc9', 'e4d6b4', 'f0ebe0', 'dfc58d', 'e2c9a5', 'd9a98a', 'd8b4a6', 'c98f78', 'cfd3c4', 'b9c7c4', 'd5cfc2', 'e8d9a8', 'bfa58c', 'dcd7cd'],
  // near the detailed places also: 15 plaster colours of the photographed houses (parts/*/data/houses.json, city/data), then three awning cloths. houses.py reads both lists
  MORE = [
    'eae8e1',
    'e8ddc5',
    'cfd3cf',
    'e3d0a7',
    'eacc85',
    'c3bfad',
    'd4b09c',
    'ceb687',
    'ddb563',
    '85a3c8',
    'b7997d',
    'da9e45',
    '6394a6',
    '7b8e72',
    'a5675a',
    '2f4a3a',
    '7a2e28',
    'e2d6bc',
  ],
  // tiles from new orange over faded pink to old brown, dark red and lichen grey; then flat roofs
  ROOFS =
    'a46954 ac715a 9a624f ac725b b0765d b0765d 936050 83564a a16955 ac725b 8b5f52 765148 9e634f af745d 936b5e 835e54 a36b56 b0765d 7c554b 8d665a a96f5a 946b5f 6c4a43 b0755d'.split(
      ' ',
    ),
  FLATS = 'a59c8f b5ada0 94908a a8816c bdb7ab 8b8a87 c4beb0 a39787'.split(' '); // faded walls, tiles, flat roofs
export function houseMaterial(fronts = '') {
  // windows are drawn here from two numbers per corner: how many windows along the wall, how many floors below the eave
  const m = new THREE.MeshLambertMaterial({ flatShading: true }),
    look = { value: [...WALLS, ...ROOFS, ...FLATS].map((c) => new THREE.Color('#' + c)) },
    more = { value: MORE.map((c) => new THREE.Color('#' + c)) };
  if (fronts) m.customProgramCacheKey = () => 'houses with modern fronts'; // three.js tells programs apart by the text of onBeforeCompile, the same for both
  m.onBeforeCompile = (s) => {
    s.uniforms.look = look;
    s.uniforms.more = more;
    s.uniforms.rooms = NEAR.rooms;
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        `#include <common>\nattribute float along, below, code, floors; varying vec3 at, rel; varying vec4 vHouse; varying float vKind;`,
      )
      .replace(
        '#include <begin_vertex>',
        `#include <begin_vertex>\nat = (modelMatrix * vec4(position, 1.)).xyz; rel = at - cameraPosition; vKind = floor(code / 32.); vHouse = vec4(along * 65535. / 256., below * 65535. / 1024. - 8., code - vKind * 32., floors);`,
      );
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        `#include <common>\nuniform vec3 look[46]; uniform vec3 more[18]; uniform sampler2D rooms; varying vec3 at, rel; // directions come from rel, and distances along a wall start at the next 64 m line: with the large numbers of at they flicker far from Rossio\n varying vec4 vHouse; varying float vKind;
      float h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
      float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.), f.x), f.y); }
      float box(vec2 p, vec2 a, vec2 b, vec2 w) { vec2 q = smoothstep(a - w, a + w, p) * (1. - smoothstep(b - w, b + w, p)); return q.x * q.y; }
      float bar(float x, float half_, float w) { return 1. - smoothstep(half_ - w, half_ + w, abs(x)); }
      // the Baixa, rebuilt after 1755: calm colours, a stone ground floor, one balcony line and a cornice
      float baixa() { return step(-75., at.x) * step(at.x, 250.) * step(100., at.z) * step(at.z, 660.); }
      float fine = 0., rails = 0.; // 1: a house near the detailed places, its balconies and eaves are real triangles; 1: it has balconies
      vec3 ink(int k) { return k % 3 == 0 ? vec3(.10, .20, .42) : k % 3 == 1 ? vec3(.12, .30, .22) : vec3(.50, .34, .10); }
      // a wall seen from the street, in metres: U from the middle of the window, H above the floor. The opening lies 20 cm deep and is looked into at an angle
      vec3 facade(vec3 c, float f, vec3 style, int k) {
        vec3 dx = dFdx(rel), dy = dFdy(rel), near_ = vec3(mod(at.xz, 64.), at.y).xzy, N = normalize(cross(dx, dy)), T = normalize(vec3(N.z, 0., -N.x) + 1e-6); vec2 p = vHouse.xy;
        vec2 e = vec2(dot(dx, T), dot(dy, T)), v = vec2(dx.y, dy.y), px_ = vec2(dFdx(p.x), dFdy(p.x)), py_ = vec2(dFdx(p.y), dFdy(p.y));
        float along = dot(px_, e) / max(dot(e, e), 1e-9), down = dot(py_, v) / max(dot(v, v), 1e-9); if (along < 0.) { T = -T; along = -along; }
        float bay = 1. / max(along, .05), tall = clamp(-1. / min(down, -.05), 2., 6.); vec2 q = fract(p), cell = floor(p); float row = cell.y, ground = step(f - 1., row), below_ = step(f, p.y);
        float U = (q.x - .5) * bay, H = (1. - q.y) * tall, own = h2(cell + float(k) * 7. + f * 13.); vec2 w = vec2(length(e), length(v)) * .7 + 1e-4;
        vec3 V = normalize(at - cameraPosition); vec2 deep = vec2(dot(V, T), V.y) / max(abs(dot(V, N)), .2);
        vec3 stone = vec3(.66, .62, .54) * (.94 + .1 * n2(at.xy * 3. + at.z)), wall = c * (.95 + .08 * n2(vec2(dot(near_, T), at.y) * 2.3) + .05 * n2(vec2(dot(near_, T), at.y) * 19.));
        if (style.y > .5 && fine * ground < .5) { vec2 t = vec2(dot(near_, T), at.y) / .15, r = abs(fract(t) - .5), i = mod(floor(t), 2.); float fade = .75 - .75 * smoothstep(.08, .35, max(fwidth(t.x), fwidth(t.y)));      // a tiled front
          vec3 ink = ink(k); float a = length(r), m = smoothstep(.05, .0, abs(a - .33)) + smoothstep(.12, .08, a) + smoothstep(.04, .0, abs(r.x - r.y)) * step(.33, a);
          wall = mix(mix(vec3(.70, .70, .66), ink, .38), mix(vec3(.72, .72, .68) * (.95 + .08 * h2(floor(t))), ink, clamp(m, 0., 1.)) * (1. - .35 * smoothstep(.46, .5, max(r.x, r.y))), fade); }
        wall *= 1. - .22 * smoothstep(.9, .0, p.y * tall) * n2(vec2(dot(near_, T) * 1.7, 3.)) - .14 * ground * smoothstep(1.4, .4, H);
        float pomb = baixa(); wall = mix(wall, stone * .93, pomb * ground);
        vec3 outc = wall; float fromTop = p.y * tall; outc = mix(outc, stone, step(fromTop, .34)); outc *= 1. - .4 * bar(fromTop - .38, .04, w.y);      // cornice
        outc = mix(outc, stone * .96, bar(H - .02, .07, w.y) * (1. - ground) * step(row, f - 1.5)); outc = mix(outc, stone * .86, max(below_, ground * (1. - smoothstep(.62 - w.y, .62 + w.y, H))));      // floor lines, stone foot
        float first = pomb * (1. - ground) * step(f - 2.5, row); outc = mix(outc, stone * .92, first * bar(H - .08, .12, w.y)); outc = mix(outc, stone, pomb * bar(fromTop - .62, .09, w.y));
        float pipe = step(4.5, mod(cell.x, 6.)) * (1. - fine * step(1.5, mod(cell.x, 8.)) * step(mod(cell.x, 8.), 3.5)) * bar(.5 * bay - U, .055, w.x) * (1. - below_); outc = mix(outc, c * .55, pipe);
        if (below_ > .5 || p.y < 0.) return outc;
        float entry = mix(step(.72, h2(vec2(cell.x + float(k), f))), 1. - step(.5, abs(mod(cell.x, 8.) - 3.)), fine), shop = ground * style.z * (1. - entry), door = ground * mix(mix(step(own, .62), max(entry, step(own, .18)), fine), entry, style.z), trade = h2(vec2(floor(cell.x / 3.), float(k) + f)), french = (1. - ground) * max(style.x, step(.5, h2(vec2(float(k), f))) * step(f - 2.5, row)); french = max(french, first); if (fine > .5) french = rails * (1. - ground) * max(style.x, step(f - 2.5, row));
        float half_ = min(mix(mix(.54, .60, ground), bay * .42, shop), bay * .42), lo = mix(mix(mix(.85, .10, french), 1.15, ground), mix(.0, .45, shop), max(door, shop)), hi = min(mix(mix(2.45, 2.55, ground), 2.75, shop) + fine * ground * clamp((tall - 3.6) * .6, 0., .9), tall - .35);
        float edge = mix(.15, .09, shop), frame = bar(U, half_ + edge, w.x) * smoothstep(lo - .12 - w.y, lo - .12 + w.y, H) * (1. - smoothstep(hi + edge - w.y, hi + edge + w.y, H)), open = bar(U, half_, w.x) * smoothstep(lo - w.y, lo + w.y, H) * (1. - smoothstep(hi - w.y, hi + w.y, H));
        vec3 paint = shop > .5 ? (trade < .3 ? vec3(.07, .13, .10) : trade < .5 ? vec3(.12, .045, .04) : trade < .7 ? vec3(.07, .09, .16) : trade < .85 ? vec3(.40, .37, .31) : vec3(.10, .09, .08)) * .7 : own < .3 ? vec3(.10, .19, .14) : own < .6 ? vec3(.52, .50, .45) : vec3(.24, .12, .08);
        outc = mix(outc, stone, frame); float in_ = mix(.20, .28, max(door, shop)); vec2 P = vec2(U, H) + deep * in_; vec3 inc;
        vec2 out_ = vec2(abs(P.x) - half_, max(lo - P.y, P.y - hi));
        if (max(out_.x, out_.y) > 0.) inc = stone * mix(.50, .34, step(out_.y, out_.x)) * (P.y < lo ? 1.5 : 1.);      // the sides of the opening
        else {  vec2 s = vec2(P.x / half_, (P.y - lo) / (hi - lo));
          if (door > .5) { vec2 panel = abs(fract(vec2(s.x * .5 + .5, s.y * .999) * vec2(2., 3.)) - .5); inc = paint * (.75 + .35 * smoothstep(.36, .40, max(panel.x, panel.y))) * (1. - .6 * bar(P.x, .012, w.x)); if (s.y > .84) inc = mix(vec3(.04), paint, step(.86, abs(s.x)) + step(s.y, .87)); }
          else { vec2 Q = vec2(P.x, P.y) + deep * .5, room = vec2(clamp(Q.x / half_ * .5 + .5, .02, .98), clamp((Q.y - lo) / (hi - lo), .02, .98)); float pick = floor(own * 15.99);
            vec3 inside_ = textureGrad(rooms, (vec2(mod(pick, 4.), floor(pick / 4.)) + room) / 4., vec2(e.x, v.x) * .12, vec2(e.y, v.y) * .12).rgb; if (shop > .5) inside_ = inside_ * .5 + mix(vec3(.10, .075, .045), vec3(.30, .26, .20), trade) * (.35 + .65 * smoothstep(1., .2, abs(room.x - .5) * 2.)) * (.4 + .6 * room.y) + step(room.y, .34) * step(.25, h2(floor(vec2(room.x * 9., trade * 50.)))) * .13 * mix(vec3(1., .86, .66), vec3(.55, .62, .70), h2(vec2(floor(room.x * 9.), trade))) * (.4 + h2(vec2(floor(room.x * 9.), trade + 2.)));      // a lit room and some goods in the window
           
            vec3 R = reflect(V, N); float fres = .05 + .75 * pow(1. - min(abs(dot(V, N)), 1.), 4.); inc = inside_ + mix(vec3(.12, .11, .10), vec3(.42, .52, .62), smoothstep(-.05, .35, R.y)) * fres;
            float bars = max(bar(half_ - abs(P.x), .06, w.x), max(bar(P.y - lo, .06, w.y), bar(P.y - hi, .06, w.y))); if (shop < .5) bars = max(bars, max(bar(P.x, .045, w.x), max(bar(s.y * (hi - lo) - (hi - lo) * .72, .03, w.y), bar(s.y * (hi - lo) - (hi - lo) * .36, .018, w.y)))); else bars = max(bars, max(bar(P.x - half_ * .3, .03, w.x), bar(P.y - 2.15, .03, w.y)));
            inc = mix(inc, shop > .5 ? paint : own > .6 ? paint : vec3(.60, .58, .53), clamp(bars, 0., 1.)); }
          inc *= .72 + .28 * smoothstep(0., .25, hi - P.y); }
        outc = mix(outc, inc, open);
        if (french > .5 && fine < .5) { float r = max(max(bar(H - 1.02, .022, w.y), bar(H - .14, .016, w.y)), bar(fract(U / .115 + .5) - .5, .07, w.x / .115) * step(.12, H) * step(H, 1.02)) * bar(U, half_ + .10, w.x); outc = mix(outc, vec3(.035, .045, .04), r * .95); }      // railing in front of the glass door
        if (shop > .5) { float sign = bar(U, half_ + .05, w.x) * bar(H - (hi + .22), .15, w.y); outc = mix(outc, mix(paint * 1.6, stone, step(.5, h2(vec2(cell.x, 9.)))), sign); }
        float slab = rails * fine * max(style.x, step(f - 1.5, row)) * step(.5, row); outc *= 1. - .32 * slab * smoothstep(.75, .0, q.y * tall) * bar(U, half_ + .35, .25); outc *= 1. - .30 * fine * smoothstep(1., .3, fromTop); // shade under a balcony and under the eave
        return outc; }${fronts}`,
      )
      .replace(
        '#include <color_fragment>',
        `int kind = int(vKind + .5), k = int(vHouse.z + .5); float px = length(fwidth(at)); vec3 c;
        if (kind == 1) { c = look[14 + k]; float old = n2(at.xz * .9) * .6 + n2(at.xz * 3.1) * .4, up = -vHouse.y; c *= .87 + .10 * mix(old, .5, smoothstep(.3, 1.5, px)) + .05 * smoothstep(0., 2.5, up);
          vec3 n = normalize(cross(dFdx(rel), dFdy(rel))); vec2 run = normalize(vec2(-n.z, n.x) + 1e-5);
          float age = h2(vec2(floor(vHouse.w + .5), float(k)) + 3.); c *= mix(vec3(1.), vec3(.62, .68, .62), smoothstep(.62, .92, age)); float patch_ = n2(at.xz * .13 + 17.), drip = n2(vec2(dot(mod(at.xz, 64.), run) * 1.1, up * .16)); c *= mix(vec3(1.06, 1.03, 1.), vec3(.60, .60, .62), smoothstep(.35, .95, patch_ * .55 + drip * .45 + age * .28) * (.45 + .4 * age)); float r = dot(mod(at.xz, 64.), run) / .24, w = fwidth(r); c *= 1. - .24 * (1. - smoothstep(.25, .8, w)) * smoothstep(.25, .5, abs(fract(r) - .5));
          float t = up / .16, wt = fwidth(t); c *= 1. - .07 * smoothstep(.36, .5, abs(fract(t) - .5)) * (1. - smoothstep(.2, .6, wt)); c *= 1. + .26 * (h2(floor(vec2(r, t)) + .5) - .5) * (1. - smoothstep(.25, .8, max(w, wt))); c *= .86 + .28 * h2(vec2(floor(vHouse.w + .5) * 3. + 11., float(k))); c *= 1. - .3 * (1. - smoothstep(.10, .16 + fwidth(up), up));
          vec2 cell = vec2(r * .24 / 3.4, up / 2.1), q = fract(cell), e = fwidth(cell) + 1e-4; float has = step(.80, h2(floor(cell) + floor(vHouse.w + .5) * 7. + float(k) * 3.)) * step(.3, up) * (1. - smoothstep(.15, .5, max(e.x, e.y))) * step(up, 4.2);
          c = mix(c, vec3(.42, .40, .37), has * box(q, vec2(.36, .30), vec2(.60, .78), e)); c = mix(c, vec3(.06, .08, .10), has * box(q, vec2(.385, .35), vec2(.575, .73), e)); }      // rows of tiles running down the slope
        else if (kind == 2) c = look[38 + k] * (.93 + .08 * n2(at.xz * 1.1) + .06 * n2(at.xz * 4.));
        else if (kind == 6) { vec2 p = vec2(vHouse.x, vHouse.y), w = fwidth(p); float thin = w.x + w.y * .3, bars = thin < .045 ? step(abs(fract(p.x / .115) - .5), max(.075, thin * 3.5)) : step(3.5, mod(floor(gl_FragCoord.x) + 2. * floor(gl_FragCoord.y), 4.)); // an iron railing, 1 m high; from afar every fourth point
          if (max(max(step(1. - max(.045, w.y), p.y), step(p.y, .08) * step(.05, p.y + w.y)), bars) < .5) discard; c = vec3(.035, .045, .04); }
        else if (kind == 7) { vec2 p = vHouse.xy, w = fwidth(p) + 1e-4; float pane = box(p, vec2(.14, .14), vec2(.86, .90), w) * (1. - max(bar(p.x - .5, .035, w.x), bar(p.y - .42, .02, w.y))); c = mix(vec3(.66, .63, .56), vec3(.07, .08, .09), pane); } // dormer
        else { fine = kind > 3 ? 1. : 0.; rails = kind == 4 ? 1. : 0.; if (fine < .5 && baixa() > .5 && k < 14) { int calm[14] = int[14](0, 1, 13, 11, 0, 1, 6, 6, 10, 13, 10, 11, 1, 13); k = calm[k]; }  // cream, light grey, faded yellow, few pinks, no white
          c = (k < 14 ? look[k] : more[k - 14]) * (.93 + .1 * n2(vec2(at.x + at.z, at.y) * .4)); float raw = floor(vHouse.w + .5), f = mod(raw, 32.);
          ${fronts && 'if (kind == 0 && k > 28) c = modern(k, f, int(mod(floor(raw / 32.), 4.)) + 4 * int(floor(vHouse.x / 64.)), step(128., raw)); else '}if ((kind == 0 || fine > .5) && f > .5) { vec3 plain = c; if (fine > .5 && mod(floor(raw / 64.), 2.) > .5) c = mix(vec3(.70, .70, .66), ink(k), .38); vec2 p = vHouse.xy, w = fwidth(p) * .7 + 1e-4, q = fract(p); float row = floor(p.y), g = step(f - 1., row), seen = step(0., p.y) * (1. - step(f, p.y)), blur = smoothstep(.25, .8, max(w.x, w.y));
            c = mix(c, vec3(.62, .58, .50), g * seen * baixa()); c *= mix(1., .86, g * seen); c = mix(c, vec3(.80, .77, .70), .55 * box(vec2(.5, p.y), vec2(0., -.02), vec2(1., .07), vec2(.01, w.y)));
            vec2 a = mix(vec2(.32, .20), vec2(.27, .26), g), b = mix(vec2(.68, .80), vec2(.73, .97), g); float frame = box(q, a - vec2(.05, .035), b + vec2(.05, .02), w), pane = box(q, a, b, w), cross_ = max(box(q, vec2(.485, 0.), vec2(.515, 1.), w), box(q, vec2(0., .43), vec2(1., .455), w));
            float own = h2(floor(p) + float(k) * 7. + f * 13.); float down = step(.66, own) * fract(own * 7.3); vec3 glass = mix(vec3(.10, .115, .135), vec3(.21, .245, .28), fract(own * 3.7) * .8); glass = mix(glass, vec3(.47, .45, .40), step(q.y, mix(a.y, b.y, down)) * (1. - g) * .85); glass = mix(glass, vec3(.62, .60, .55), cross_ * (1. - g) * .8);
            c *= 1. - .38 * smoothstep(.16 + w.y, .0, p.y) * seen; vec3 fine = mix(mix(c, vec3(.82, .79, .72), frame * .7), glass, pane), far_ = mix(c, vec3(.16, .165, .17), mix(.23, .34, g)); c = mix(c, mix(fine, far_, blur), seen);
            float close = 1. - smoothstep(50., 75., distance(at, cameraPosition)); if (close > 0.) c = mix(c, facade(plain, f, vec3(mod(floor(raw / 32.), 2.), mod(floor(raw / 64.), 2.), step(128., raw)), k), close); }
          if (kind != 3 && k < 29 && (f < .5 || vHouse.y < 0.)) { vec3 n = normalize(cross(dFdx(rel), dFdy(rel))); float h = dot(mod(at.xz, 64.), normalize(vec2(n.z, -n.x) + 1e-5)), runs = n2(vec2(h * 4.6, at.y * .09)) * (.55 + .6 * n2(vec2(h * .7, 3.))), old = n2(vec2(h * .28, at.y * .33) + 5.);      // blank walls and gables, not the cloth of the awnings (29 to 31)
            c = mix(c, vec3(.68, .65, .59), .20 + .35 * smoothstep(.45, .75, old)); c *= 1. - .30 * smoothstep(.42, .80, runs) - .10 * n2(vec2(h * 1.1, at.y * 1.3)); } }
        diffuseColor.rgb = c;`,
      );
    addLight(s);
  };
  return m;
}
function treeParts() {
  // shared crowns: 20 triangles far away, round ones with a trunk near by. One metre high and one wide, stretched per tree
  const crown = (n) => {
    const g = new THREE.IcosahedronGeometry(1, n),
      p = g.attributes.position,
      v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i);
      const s = 1 + 0.16 * Math.sin(v.x * 7 + v.y * 3) * Math.cos(v.z * 6 + v.y * 4);
      p.setXYZ(i, v.x * s, 0.64 + 0.36 * v.y * s, v.z * s);
    }
    g.setAttribute(
      'normal',
      new THREE.BufferAttribute(
        new Float32Array(p.array).map((q, i) => (i % 3 === 1 ? (q - 0.64) / 0.36 + 0.25 : q)),
        3,
      ),
    );
    return g;
  };
  const dome = new THREE.BufferGeometry(),
    ring = (r, y, turn) => Array.from({ length: 5 }, (_, i) => [r * Math.cos((i + turn) * 1.2566), y, -r * Math.sin((i + turn) * 1.2566)]).flat();
  dome.setAttribute('position', new THREE.Float32BufferAttribute([...ring(1, 0.42, 0), 0, 1.06, 0], 3)); // from far above five triangles are enough
  dome.setAttribute('normal', new THREE.Float32BufferAttribute([...ring(0.85, 0.5, 0), 0, 1, 0], 3));
  dome.setIndex([0, 1, 2, 3, 4].flatMap((i) => [i, (i + 1) % 5, 5]));
  const leaf = new THREE.MeshLambertMaterial({ color: 0xffffff }),
    bark = new THREE.MeshLambertMaterial({ color: 0x5a4c40 }),
    card = new THREE.MeshLambertMaterial({ alphaTest: 0.4 });
  card.color.setRGB(1.3, 1.25, 1.9); // its picture is grey, the trees' own green is made for leaf
  for (const m of [leaf, bark, card])
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 at;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nat = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz;');
      s.fragmentShader = s.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>\nvarying vec3 at; float h3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
          float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); vec2 e = vec2(0., 1.); return mix(mix(mix(h3(i), h3(i + e.yxx), f.x), mix(h3(i + e.xyx), h3(i + e.yyx), f.x), f.y), mix(mix(h3(i + e.xxy), h3(i + e.yxy), f.x), mix(h3(i + e.xyy), h3(i + 1.), f.x), f.y), f.z); }`,
        )
        .replace(
          '#include <color_fragment>',
          `#include <color_fragment>\nfloat close = 1. - smoothstep(60., 130., distance(at, cameraPosition)); if (close > 0.) diffuseColor.rgb *= mix(1., (.45 + .75 * n3(at * 2.3)) * (.70 + .6 * n3(at * 9.)), close);`,
        );
      if (m === card) {
        s.vertexShader = s.vertexShader.replace('varying vec3 at;', 'varying vec3 at; varying float vUp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvUp = position.y;');
        s.fragmentShader = s.fragmentShader
          .replace('varying vec3 at;', 'varying vec3 at; varying float vUp;')
          .replace('#include <alphatest_fragment>', '#include <alphatest_fragment>\ndiffuseColor.rgb = mix(vec3(.12, .085, .06), diffuseColor.rgb, smoothstep(.27, .31, vUp));'); // the trunk is brown, not the leaves' green times brown
      }
      addLight(s, '1.', true);
    };
  const wood = { dome, far: crown(0), near: crown(2), trunk: new THREE.CylinderGeometry(0.045, 0.07, 0.5, 6, 1, true).translate(0, 0.22, 0), leaf, bark };
  import('/parts/castle/far.js') // ragged crowns on a few cards, trunk included; until they are there, or without them, the balls
    .then(({ softCrown }) => {
      const { geometry, map } = softCrown();
      card.map = map;
      Object.assign(wood, { soft: geometry, card });
    })
    .catch(() => {});
  return wood;
}
const boxes = new WeakMap();
function boxAround(o) {
  // [west, south, east, north] of an outline, worked out once
  let b = boxes.get(o);
  if (!b)
    boxes.set(o, (b = [Math.min(...o.map((p) => p[0])), Math.min(...o.map((p) => p[1])), Math.max(...o.map((p) => p[0])), Math.max(...o.map((p) => p[1]))]));
  return b;
}
const within = new WeakMap(); // triangles of a tile -> outline -> 1 for each that lies inside
const inside = (x, y, o) => {
  const [w, s, e, n] = boxAround(o);
  if (x < w || x > e || y < s || y > n) return false; // most points are nowhere near: cheaper than walking the outline
  let c = false;
  for (let i = 0, j = o.length - 1; i < o.length; j = i++)
    if (o[i][1] > y !== o[j][1] > y && x < ((o[j][0] - o[i][0]) * (y - o[i][1])) / (o[j][1] - o[i][1]) + o[i][0]) c = !c;
  return c;
};

// the land beyond the map goes into the haze a little earlier than the city; from the streets it is bluer and darker than the sky, from above it runs into it
const HAZY = 'vec3 haze = fogColor * mix(vec3(.94, .92, .90), vec3(.26, .40, .64), 1. - smoothstep(60., 300., cameraPosition.y));\noutgoingLight = mix(outgoingLight, haze, 1. - exp(-pow(distance(at, cameraPosition) / 15000., 1.5)));\n#include <opaque_fragment>',
  FOG = 'gl_FragColor.rgb = mix(gl_FragColor.rgb, haze, 1. - exp(-fogDensity * fogDensity * vFogDepth * vFogDepth));', // the page's own fog, in the same colour
  LAND = { landMap: { value: null }, landBox: { value: new THREE.Vector4() } };
// small cities of their own, far from the rest (small.py): folder, middle, radius of their ground. They come when one gets near, and stand on a ring of land of their own out to RING (ring.py)
const SMALL = [
    ['/far-luz/', -2401.3, 5325.9, 400],
    ['/far-alvalade/', -134.0, 5580.9, 400],
  ],
  // pieces of the rest of Lisbon: folder and corners, turning left; convex, at most five; the sides towards today's city
  PIECES = [],
  BELT = 600, // metres of land of its own round a piece (ring.py)
  RING = 1000,
  COME = 1800; // metres from the edge of its ground
// (x, y) -> { z, sx, sy } on a net of triangles seen from above (points: x, y, z one after the other), or null. Small triangles in cells of 32 m, large ones in cells of 512 m, sorted when first asked
export function finder(P, T) {
  let nets = null;
  const sort = () => {
    nets = [32, 512].map((size) => ({ size, cells: new Map() }));
    for (let i = 0; i < T.length; i += 3) {
      const q = [T[i], T[i + 1], T[i + 2]],
        X = q.map((k) => P[3 * k]),
        Y = q.map((k) => P[3 * k + 1]),
        [x0, x1, y0, y1] = [Math.min(...X), Math.max(...X), Math.min(...Y), Math.max(...Y)],
        { size, cells } = nets[Math.max(x1 - x0, y1 - y0) < 64 ? 0 : 1];
      for (let a = Math.floor(x0 / size); a <= x1 / size; a++)
        for (let b = Math.floor(y0 / size); b <= y1 / size; b++) {
          const k = a * 100003 + b;
          if (!cells.has(k)) cells.set(k, []);
          cells.get(k).push(i);
        }
    }
  };
  return (x, y) => {
    if (!nets) sort();
    let best = null;
    for (const { size, cells } of nets)
      for (const i of cells.get(Math.floor(x / size) * 100003 + Math.floor(y / size)) ?? []) {
        const [a, b, c] = [3 * T[i], 3 * T[i + 1], 3 * T[i + 2]],
          d = (P[b + 1] - P[c + 1]) * (P[a] - P[c]) + (P[c] - P[b]) * (P[a + 1] - P[c + 1]);
        if (!d) continue;
        const u = ((P[b + 1] - P[c + 1]) * (x - P[c]) + (P[c] - P[b]) * (y - P[c + 1])) / d,
          v = ((P[c + 1] - P[a + 1]) * (x - P[c]) + (P[a] - P[c]) * (y - P[c + 1])) / d;
        if (u < -1e-4 || v < -1e-4 || u + v > 1.0001) continue;
        const [za, zb] = [P[a + 2] - P[c + 2], P[b + 2] - P[c + 2]],
          z = P[c + 2] + u * za + v * zb;
        if (!best || z > best.z) best = { z, sx: ((P[b + 1] - P[c + 1]) * za + (P[c + 1] - P[a + 1]) * zb) / d, sy: ((P[c] - P[b]) * za + (P[a] - P[c]) * zb) / d };
      }
    return best;
  };
}
export async function openFar(scene, { hide = false, base = '/far/', houses = true, around = true, land = around } = {}) {
  const get = async (f, as, tries = 4) => {
      try {
        const r = await fetch(f[0] === '/' ? f : base + f, { cache: 'no-cache' });
        if (!r.ok) throw new Error(`${f}: ${r.status}`);
        return await r[as]();
      } catch (e) {
        if (tries === 1) throw e;
        await new Promise((go) => setTimeout(go, 2000 / tries));
        return get(f, as, tries - 1);
      }
    },
    [index, streets, list, landmarks, light] = await Promise.all([
      ...['data/index.json', 'data/streets.json', 'data/hide.json', 'data/stands.json'].map((f) => get(f, 'json')),
      houses && get('data/light.bin', 'arrayBuffer'),
    ]);
  if (index.kinds.join() !== NAMES.join()) throw new Error('tiles.js and build.py disagree about the kinds of surface');
  if (!NEAR.stones.value) nearPictures();
  const S = index.tile,
    material = groundMaterial(),
    brick = houseMaterial(),
    wood = treeParts(),
    town = houses ? await get('data/houses.json', 'json') : { tiles: [], lamps: [] },
    built = new Map(town.tiles.map((q) => [q[0], q])),
    tiles = new Map(index.tiles.map(([id, x, y, z0, z1, n, m]) => [id, { id, x, y, z0, z1, n, m, state: 'away' }])),
    gone = new Set([...list.streets, ...list.houses].map(String)),
    loaded = new Set();
  let fetching = 0, // ground fetched without being drawn
    busy = 0,
    mainLight = null,
    bytes = 0,
    hiding = hide;
  if (light) {
    bytes += light.byteLength;
    useLight((mainLight = await readLight(light)));
  }
  const holes = SMALL.map(() => new THREE.Vector3()); // x, z, metres: where a small city stands with land of its own
  const noHoles = SMALL.map(() => new THREE.Vector3()),
    cut = PIECES.map(() => -1e9), // metres from the piece's sides within which the big land is not drawn
    beltCut = PIECES.map(() => cut.map(() => -1e9)), // the same for the belt of every piece: not on another's ground, and not where an earlier one has its belt
    cutFor = (i, on) => {
      cut[i] = on ? BELT - 2 : -1e9;
      beltCut.forEach((q, j) => (q[i] = on && i !== j ? (i < j ? BELT - 2 : 0) : -1e9));
    },
    sides = PIECES.flatMap(([, p]) =>
      [...p, p[0]].slice(0, 5).map(([x, y], i) => {
        const [X, Y] = p[(i + 1) % p.length],
          l = Math.hypot(X - x, Y - y);
        return new THREE.Vector4(x, -y, (Y - y) / l, (X - x) / l);
      }),
    ),
    outOf = (i, x, z) => Math.max(...sides.slice(5 * i, 5 * i + 5).map((q) => (x - q.x) * q.z + (z - q.y) * q.w)); // how far outside piece i
  let ringOf = null,
    landAt = null; // height of the land beyond the map
  if (around) {
    // the land beyond the map: a hazy backdrop, no detail
    const landOf = (q, triangles, holes) => {
    const g = new THREE.BufferGeometry(),
      m = new THREE.MeshLambertMaterial();
    g.setAttribute(
      'position',
      new THREE.Float32BufferAttribute(
        q.map((v, i) => (i % 3 === 0 ? v : i % 3 === 1 ? q[i + 1] : -q[i - 1])),
        3,
      ),
    );
    g.setIndex(triangles);
    g.computeVertexNormals();
    m.onBeforeCompile = (s) => {
      Object.assign(s.uniforms, LAND);
      s.uniforms.holes = { value: holes };
      s.uniforms.sides = { value: sides };
      s.uniforms.cut = { value: holes.cut ?? cut };
      if (!PIECES.length) (s.uniforms.sides.value = [new THREE.Vector4()]), (s.uniforms.cut.value = [-1e9]);
      // the sides of the map: a point on each and the way out
      s.uniforms.edge = {
        value: index.hull.map(([x, y], i) => {
          const [X, Y] = index.hull[(i + 1) % index.hull.length],
            l = Math.hypot(X - x, Y - y);
          return new THREE.Vector4(x, -y, (Y - y) / l, (X - x) / l);
        }),
      };
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 at;')
        .replace(
          '#include <begin_vertex>',
          `#include <begin_vertex>
          at = position;
          // the far rim closes the gap to the horizon for an eye high up (outside.py: rise); from lower down it is an uneven ridge
          float rim = smoothstep(9000., 15000., distance(position.xz, cameraPosition.xz)), ridge = .42 + .16 * sin(position.x * .00083 + 1.) + .10 * sin(position.x * .0021 + position.z * .0009) + .07 * sin(position.z * .0031 + position.x * .0043);
          transformed.y = mix(position.y, min(position.y, max(position.y * ridge, cameraPosition.y * 1.15)), rim);`,
        );
      s.fragmentShader = s.fragmentShader
        .replace(
          '#include <common>',
          `#include <common>\nvarying vec3 at; uniform sampler2D landMap; uniform vec4 landBox; uniform vec3 holes[${SMALL.length}]; uniform vec4 sides[${5 * PIECES.length || 1}]; uniform float cut[${PIECES.length || 1}]; uniform vec4 edge[${index.hull.length}]; float h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); } float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + 1.), f.x), f.y); }`,
        )
        .replace(
          '#include <color_fragment>',
          `for (int i = 0; i < ${SMALL.length}; i++) if (distance(at.xz, holes[i].xy) < holes[i].z) discard;
          for (int i = 0; i < ${PIECES.length}; i++) { float d = -1e9; for (int k = 0; k < 5; k++) d = max(d, dot(at.xz - sides[5 * i + k].xy, sides[5 * i + k].zw)); if (d < cut[i]) discard; }
          float px = length(fwidth(at)), blur = smoothstep(12., 40., px), wide = n2(at.xz * .0011) * .45 + n2(at.xz * .0037 + 9.) * .35 + n2(at.xz * .013) * .2, block = mix(n2(at.xz * .035), .5, blur), fine = mix(n2(at.xz * .11), .5, smoothstep(4., 14., px));
          float out_ = 0.; for (int i = 0; i < ${index.hull.length}; i++) out_ = max(out_, dot(at.xz - edge[i].xy, edge[i].zw));
          // rows of roofs with streets between them, a different way in every quarter; far away only their mean colour
          vec2 quarter = floor(at.xz / 420. + .6 * vec2(n2(at.xz * .003), n2(at.xz * .003 + 50.))); float turn = h2(quarter) * 3.14, near_ = 1. - smoothstep(4., 16., px); vec2 b = mat2(cos(turn), -sin(turn), sin(turn), cos(turn)) * (at.xz + 9. * vec2(n2(at.xz * .02), n2(at.xz * .02 + 7.))) / vec2(8., 14.), c = floor(b), e = abs(fract(b) - .5);
          float street = step(.42, e.y) + step(1.5, mod(c.x, 4.)) * step(mod(c.x, 4.), 2.5), tone = h2(c + quarter * 17.);
          vec3 house = mix(vec3(.34, .15, .095), vec3(.42, .27, .19), tone); house = mix(house, vec3(.50, .47, .42), step(.80, tone)); house *= .75 + .4 * step(.0, fract(b.x) - .5); house = mix(house, vec3(.17, .16, .15), clamp(street, 0., 1.)); house = mix(house, vec3(.10, .14, .05), step(.93, h2(c + 3.)));
          float gone = smoothstep(70., 260., px), roofs = mix(n2(at.xz * .021 + 20.), .5, gone), pale = mix(smoothstep(.58, .74, n2(at.xz * .012 + 33.)), .25, gone), leaf = mix(smoothstep(.60, .70, n2(at.xz * .0075 + 60.) * .8 + .2 * n2(at.xz * .04)), .18, gone); // quarters, big pale buildings, gardens
          vec3 mean = mix(mix(vec3(.25, .135, .092), vec3(.33, .21, .15), roofs) * (.70 + .5 * block), vec3(.38, .35, .30), pale * .7); mean = mix(mean, vec3(.11, .145, .06), leaf);
          vec3 city = mix(mean, house, near_ * .7), wood = mix(vec3(.075, .105, .042), vec3(.20, .185, .10), smoothstep(.35, .75, n2(at.xz * .004 + 70.))) * (.8 + .4 * fine);
          float high = smoothstep(95., 150., at.y) + smoothstep(.10, .26, length(normalize(cross(dFdx(at), dFdy(at))).xz)), town = (1. - smoothstep(2500., 11000., out_)) * .30 + wide;
          diffuseColor.rgb = mix(wood, city, smoothstep(.50, .66, town) * (1. - clamp(high, 0., 1.)));
          // where the laser has looked: its picture (land.py). The shadows are in it
          if (landBox.z > 0.) { vec4 seen = texture2D(landMap, vec2(at.x - landBox.x, -at.z - landBox.y) / landBox.zw); diffuseColor.rgb = mix(diffuseColor.rgb, seen.rgb * (.88 + .24 * fine), seen.a); }`,
        )
        // it goes into the haze earlier than the city, so that nobody looks for detail there
        .replace(
          '#include <opaque_fragment>',
          HAZY,
        )
        .replace('#include <fog_fragment>', FOG);
    };
    const land = new THREE.Mesh(g, m);
    land.frustumCulled = false;
    land.receiveShadow = false;
    land.name = 'far: land beyond the map';
    return land;
    };
    ringOf = (q, triangles, cut) => landOf(q, triangles, Object.assign([...noHoles], { cut: cut || PIECES.map(() => -1e9) }));
    const { points, triangles } = await get('data/outside.json', 'json');
    scene.add(landOf(points, triangles, holes));
    landAt = finder(points, triangles);
  }
  if (land && !around) landAt = await get('data/outside.json', 'json').then((q) => finder(q.points, q.triangles)); // a test without pictures
  // the picture of that land and plain blocks for its houses near the edge (land.py): fetched with the first tiles, and the start screen waits for them (owner, 23 December: nothing may pop up there)
  let landAsked = !around,
    landing = 0,
    blocks = null;
  async function loadLand() {
    landAsked = true;
    landing = 1;
    try {
      const [box, raw, map] = await Promise.all([get('data/land.json', 'json'), get('data/land.bin', 'arrayBuffer'), new THREE.TextureLoader().loadAsync(`${base}data/land.webp`)]);
      map.colorSpace = THREE.SRGBColorSpace;
      map.anisotropy = 8;
      LAND.landMap.value = map;
      LAND.landBox.value.set(box.x, box.y, box.w, box.h);
      scene.add((blocks = blocksOf(raw, box, PIECES.length > 0 && cut)));
    } catch (e) {
      console.warn(e); // the plain backdrop stays
    }
  }
  function blocksOf(raw, box, giveWay = false) {
      // walls and a low roof with one top: 12 triangles. part: 0 wall, 1 roof
      const q = new Uint16Array(raw),
        n = q.length / 8,
        C = [-0.5, -0.5, 0.5, -0.5, 0.5, 0.5, -0.5, 0.5],
        at = [],
        part = [];
      for (let i = 0; i < 4; i++) {
        const [a, b, c, d] = [C[2 * i], C[2 * i + 1], C[(2 * i + 2) % 8], C[(2 * i + 3) % 8]];
        at.push(a, 0, -b, c, 0, -d, c, 1, -d, a, 0, -b, c, 1, -d, a, 1, -b, a, 1, -b, c, 1, -d, 0, 1, 0);
        part.push(0, 0, 0, 0, 0, 0, 1, 1, 2); // 2: the top, raised in the shader
      }
      const g = new THREE.BufferGeometry(),
        m = new THREE.MeshLambertMaterial({ flatShading: true }),
        M = new THREE.Matrix4(),
        col = new THREE.Color(),
        tones = ['a8573c', 'c2704e', 'b56448', 'cc8462', 'c9bda8', 'b8ab98', 'd6cbb8'],
        groups = new Map(); // by squares of 2.5 km, so that those out of view are not drawn
      g.setAttribute('position', new THREE.Float32BufferAttribute(at, 3));
      g.setAttribute('part', new THREE.Float32BufferAttribute(part, 1));
      m.customProgramCacheKey = () => 'plain blocks' + !!giveWay;
      m.onBeforeCompile = (s) => {
        if (giveWay) (s.uniforms.sides = { value: sides }), (s.uniforms.cut = { value: giveWay });
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\nattribute float part; varying float roof, up, along; varying vec3 at; flat varying vec2 mid;')
          .replace(
            '#include <begin_vertex>',
            '#include <begin_vertex>\nmid = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xz; roof = min(part, 1.); up = transformed.y * length(instanceMatrix[1].xyz); along = transformed.x * length(instanceMatrix[0].xyz) + transformed.z * length(instanceMatrix[2].xyz); if (part > 1.5) transformed.y += min(3.5, .22 * min(length(instanceMatrix[0].xyz), length(instanceMatrix[2].xyz))) / length(instanceMatrix[1].xyz) * step(instanceColor.b, .3); at = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;',
          );
        s.fragmentShader = s.fragmentShader
          .replace('#include <common>', '#include <common>\nvarying float roof, up, along; varying vec3 at; flat varying vec2 mid;' + (giveWay ? ` uniform vec4 sides[${5 * PIECES.length}]; uniform float cut[${PIECES.length}];` : ''))
          .replace('#include <color_fragment>', `#include <color_fragment>\n${giveWay ? ` for (int i = 0; i < ${PIECES.length}; i++) { float d = -1e9; for (int k = 0; k < 5; k++) d = max(d, dot(mid - sides[5 * i + k].xy, sides[5 * i + k].zw)); if (d < cut[i]) discard; }` : ''}
            { vec2 w = vec2(along / 2.9, (up - 1.) / 3.1), f = fwidth(w), q = abs(fract(w) - vec2(.5, .55)); // windows, a mean tone where they are too small to see
              float glass = smoothstep(.2 + f.x, .2 - f.x, q.x) * smoothstep(.27 + f.y, .27 - f.y, q.y);
              if (roof < .999) diffuseColor.rgb = vec3(.70, .61, .49) * (1. - .75 * mix(glass, .2, smoothstep(.3, .8, max(f.x, f.y)))); }`)
          .replace('#include <opaque_fragment>', HAZY)
          .replace('#include <fog_fragment>', FOG);
      };
      for (let i = 0; i < n; i++) {
        const k = `${Math.floor(q[8 * i] / 5000)},${Math.floor(q[8 * i + 1] / 5000)}`;
        groups.has(k) ? groups.get(k).push(i) : groups.set(k, [i]);
      }
      const blocks = new THREE.Group();
      blocks.name = 'far: houses beyond the map';
      for (const list of groups.values()) {
        const mesh = new THREE.InstancedMesh(g, m, list.length);
        list.forEach((i, k) => {
          const [x, y, z, w, d, h, turn, tone] = q.subarray(8 * i, 8 * i + 8);
          M.makeRotationY(turn / 100)
            .scale(new THREE.Vector3(w / 100, h / 100, d / 100))
            .setPosition(x / 2 + box.x, z / 50 - 20, -(y / 2 + box.y));
          mesh.setMatrixAt(k, M);
          mesh.setColorAt(k, col.set('#' + tones[tone]));
        });
        blocks.add(mesh);
      }
      return blocks;
  }
  // ---------- small cities of their own
  const small = SMALL.map(([folder, x, y, r], i) => ({ folder, x, y, r, i, state: around ? 'away' : 'left out', tries: 0 }));
  small.push(...PIECES.map(([folder, poly], i) => ({ folder, poly, i, state: around ? 'away' : 'left out', tries: 0 })));
  function fences(ends) {
    // where a street stops: panels of sheet metal on feet of concrete, as round a building site
    const wide = 2.2,
      at = ends.flatMap(([x, y, z, a, w]) => {
        const n = Math.max(1, Math.round(w / wide));
        return Array.from({ length: n }, (_, k) => [x - Math.sin(a) * (k - (n - 1) / 2) * wide, y + Math.cos(a) * (k - (n - 1) / 2) * wide, z, a]);
      }),
      part = (w, h, d, x, y, z, c) => {
        const g = new THREE.BoxGeometry(w, h, d).translate(x, y, z),
          k = new THREE.Color(c);
        return g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(Array.from({ length: g.attributes.position.count }, () => [k.r, k.g, k.b]).flat()), 3));
      },
      ribs = Array.from({ length: 10 }, (_, k) => part(0.05, 1.85, 0.05, -0.99 + k * 0.22, 1.12, 0, k % 2 ? '#aab0b2' : '#b9bebf')),
      g = mergeGeometries([part(wide - 0.06, 1.85, 0.02, 0, 1.12, 0, '#b3b8ba'), ...ribs, part(0.24, 0.16, 0.7, -1.05, 0.08, 0, '#8f8d88'), part(0.05, 2.1, 0.05, -1.08, 1.05, 0, '#7e8486')]),
      mesh = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ vertexColors: true }), at.length),
      M = new THREE.Matrix4();
    at.forEach(([x, y, z, a], k) => {
      const e = under(x, y, z + 1.5)?.z ?? z;
      mesh.setMatrixAt(k, M.makeRotationY(a + Math.PI / 2).setPosition(x, e, -y));
    });
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    mesh.name = 'far: fences';
    return mesh;
  }
  let modern = null; // the houses of the small cities: with modern fronts
  async function openSmall(c) {
    c.state = 'coming';
    try {
      if (houses) modern ??= houseMaterial((await import('./fronts.js')).default);
      const d = c.folder + 'data/',
        [index_, streets_, town_, stands_, light_, land_, box, raw, ends] = await Promise.all([
          ...['index.json', 'streets.json', 'houses.json', 'stands.json'].map((f) => get(d + f, 'json')),
          houses && get(d + 'light.bin', 'arrayBuffer'),
          get(d + 'outside.json', 'json'),
          get(d + 'land.json', 'json'),
          get(d + 'land.bin', 'arrayBuffer'),
          get(d + 'ends.json', 'json'),
        ]);
      if (index_.kinds.join() !== NAMES.join() || index_.tile !== S) throw new Error(`${c.folder}: another kind of tiles`);
      Object.assign(streets, streets_);
      Object.assign(landmarks, stands_);
      for (const n in stands_) if (early.has(n)) stand(n, early.get(n));
      if (light_) {
        bytes += light_.byteLength;
        c.light = await readLight(light_);
        c.light.ours = [0, 0, 0].map(() => new THREE.Vector4(1e6, 0, 1, 0));
      }
      if (c.poly && c.light) {
        const own = { ...LIGHT, ...Object.fromEntries(Object.entries(c.light).map(([k, value]) => [k, { value }])) };
        own.ours = { value: [0, 1, 2].map((k) => sides[5 * c.i + PIECES[c.i][2][k]] ?? new THREE.Vector4(1e6, 0, 1, 0)) };
        Object.assign(c, { ground: lit(material, own), brick: lit(brick, own), own, wood: { ...wood } });
        for (const k of ['leaf', 'bark']) c.wood[k] = lit(wood[k], own);
        const [j, packed, picture] = await Promise.all([get(d + 'sheet.json', 'json'), get(d + 'sheet.bin', 'arrayBuffer'), new THREE.TextureLoader().loadAsync(d + 'sheet.webp')]);
        bytes += packed.byteLength;
        picture.colorSpace = THREE.SRGBColorSpace;
        picture.anisotropy = 8;
        const m = lit(sheetMaterial, own);
        m.map = picture;
        c.sheet = { sheet: j, heights: new Uint16Array(await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), m };
      }
      if (houses) {
        for (const [id, ...q] of town_.tiles) built.set(c.folder + id, [c.folder + id, ...q]);
        town.lamps.push(...town_.lamps);
        c.lamps = new Set(town_.lamps);
      }
      c.tiles = index_.tiles.map(([id, x, y, z0, z1, n, m]) => ({ id: c.folder + id, file: `${c.folder}tiles/${id}`, city: c.poly ? null : c, piece: c.poly ? c : null, x, y, z0, z1, n, m, state: 'away' }));
      for (const t of c.tiles) tiles.set(t.id, t);
      c.group = new THREE.Group();
      c.group.name = `far: round ${c.folder}`;
      c.group.add(ringOf(land_.points, land_.triangles, c.poly && beltCut[c.i]), blocksOf(raw, box, c.poly && beltCut[c.i]));
      c.group.visible = false;
      c.landAt = finder(land_.points, land_.triangles);
      c.ends = ends;
      scene.add(c.group);
      c.state = 'here';
    } catch (e) {
      console.warn(e);
      c.state = 'away';
      c.wait = performance.now() + Math.min(60000, 2000 * 2 ** ++c.tries);
      if (c.tries > 4) c.state = 'left out'; // the package has none, or it is lost: the plain land stays
    }
  }
  function closePiece(c) {
    c.group.visible = false;
    cutFor(c.i, false);
    scene.remove(c.group);
    c.group.traverse((o) => {
      if (o.isInstancedMesh) o.dispose();
      o.geometry?.dispose();
      o.material?.dispose();
    });
    for (const t of c.tiles) tiles.delete(t.id), built.delete(t.id);
    town.lamps = town.lamps.filter((q) => !c.lamps.has(q));
    for (const m of [c.ground, c.brick, c.sheet?.m, c.wood?.leaf, c.wood?.bark, c.wood?.card]) if (m && ![wood.leaf, wood.bark, wood.card].includes(m)) m.dispose();
    for (const t of [c.sheet?.m.map, ...['shadowTop', 'skySeen', 'streetWall', 'softEdge'].map((k) => c.light?.[k])]) t?.dispose();
    Object.assign(c, { state: 'away', light: null, ground: null, brick: null, own: null, wood: null, sheet: null, group: null, tiles: [], tries: 0 });
  }
  let away_ = false, // one stands in a small city
    near_ = '';
  const put_away = new Set(); // landmarks and river not drawn from there
  function tendSmall(eye, goal) {
    // returns how many are on their way to where one stands or flies
    let coming = 0,
      own = null,
      walker = null;
    for (const c of small) {
      if (c.state === 'left out') continue;
      if (c.poly) {
        const at = Math.min(outOf(c.i, eye.x, eye.z), goal ? outOf(c.i, goal.x, goal.z) : Infinity),
          far_ = Math.max(radius(eye.y), goal ? radius(goal.y) : 0);
        if (c.state === 'away' && at < far_ && !(c.wait > performance.now())) openSmall(c);
        if (c.state === 'coming') coming++;
        if (c.state !== 'here') continue;
        // it stands once every tile in reach does; from far away the plain land and its blocks are there again
        if (at > 1.3 * far_ + 600 && c.tiles.every((t) => t.state === 'away')) {
          closePiece(c);
          continue;
        }
        const reach = c.tiles.filter((t) => away(t, eye.x, -eye.z) < radius(eye.y)),
          stands = reach.length > 0 && (c.group.visible || reach.every((t) => t.state === 'here'));
        c.group.visible = stands;
        cutFor(c.i, stands);
        if (c.ends) c.group.add(fences(c.ends)), (c.ends = null);
        if (wood.card && !c.wood.card) Object.assign(c.wood, { soft: wood.soft, card: lit(wood.card, c.own) });
        if (c.light && outOf(c.i, eye.x, eye.z) < 0) walker = c.light;
        continue;
      }
      const d = Math.min(Math.hypot(eye.x - c.x, eye.z + c.y), goal ? Math.hypot(goal.x - c.x, goal.z + c.y) : Infinity) - c.r;
      if (c.state === 'away' && d < COME && !(c.wait > performance.now())) openSmall(c);
      if (c.state === 'coming') coming++;
      if (c.state !== 'here') continue;
      const stands = c.tiles.every((t) => t.state === 'here');
      if (c.group.visible !== stands) {
        c.group.visible = stands;
        holes[c.i].set(c.x, -c.y, stands ? RING - 2 : 0); // 2 m of the ring lie over the big land
      }
      if (stands && c.ends && c.tiles.every((t) => t.data)) {
        c.group.add(fences(c.ends));
        c.ends = null;
      }
      if (c.light && Math.hypot(eye.x - c.x, eye.z + c.y) < 1200 + c.r) (own = c.light), (near_ = c.folder.slice(5, -1));
    }
    away_ = own && eye.y < 200;
    if (away_ || put_away.size)
      for (const o of scene.children) {
        if (!/ far$|^river$/.test(o.name)) continue;
        const hide = away_ && o.name !== `${near_} far`;
        if (hide && o.visible) (o.visible = false), put_away.add(o);
        else if (!hide && put_away.delete(o)) o.visible = true;
      }
    own ??= mainLight;
    if (own && LIGHT.shadowTop.value !== own.shadowTop) useLight(own);
    walker ??= own;
    if (walker && walking.shadowTop.value !== walker.shadowTop) for (const k in walker) walking[k].value = walker[k];
    return coming;
  }
  // ---------- from far away the ground of a tile is a piece of one coarse sheet with a map of the surfaces on it (sheet.py)
  const GROUND = 950, // metres within which a tile gets its real ground
    DETAIL = 250, // metres within which balconies, eaves and dormers are drawn
    sheet = houses && (await get('data/sheet.json', 'json')),
    sheetMaterial = new THREE.MeshLambertMaterial({ alphaTest: 0.5 });
  let heights = null;
  if (sheet) {
    const packed = await get('data/sheet.bin', 'arrayBuffer');
    bytes += packed.byteLength;
    heights = new Uint16Array(await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
    sheetMaterial.map = await new THREE.TextureLoader().loadAsync(`${base}data/sheet.webp`);
    sheetMaterial.map.colorSpace = THREE.SRGBColorSpace;
    sheetMaterial.map.anisotropy = 8;
    sheetMaterial.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec3 at;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nat = position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 at;');
      addLight(s, '1.', true);
    };
  }
  function piece(t) {
    const { sheet: own, heights: high, m: with_ } = t.piece?.sheet ?? { sheet, heights, m: sheetMaterial },
      { x: x0, y: y0, w, h, step, nx } = own,
      N = S / step,
      g = new THREE.PlaneGeometry(S, S, N, N),
      p = g.attributes.position,
      uv = g.attributes.uv;
    for (let i = 0; i < p.count; i++) {
      const x = t.x + (i % (N + 1)) * step,
        y = t.y + S - Math.floor(i / (N + 1)) * step;
      p.setXYZ(i, x, high[((y - y0) / step) * nx + (x - x0) / step] / 250 - 20, -y);
      uv.setXY(i, (x - x0) / w, (y - y0) / h);
    }
    g.computeVertexNormals();
    const q = new THREE.Mesh(g, with_);
    q.matrixAutoUpdate = false;
    return q;
  }
  function lay(t, mesh, data) {
    // the ground of a tile, coarse (without data) or real, in place of the one before
    if (t.mesh) {
      scene.remove(t.mesh);
      t.mesh.geometry.dispose();
    }
    if (t.data) t.ground = t.data; // one can still stand on it when only the coarse sheet is drawn
    t.mesh = mesh;
    t.data = data;
    t.cells = null;
    mesh.frustumCulled = false;
    mesh.receiveShadow = true;
    scene.add(mesh);
  }
  const isGone = (way) => way && (gone.has(String(way)) || gone.has(streets[way]?.[0]));
  // landmarks whose far version stands here: our ground, houses and trees under it are not drawn, but still carry and stop whoever walks
  const early = new Map(), // stands already, but its small city has not said yet what makes room for it
    standing = [],
    covered = (x, y, what = 'ground') =>
      standing.some((q) => (what !== 'trees' || q.trees) && q[what === 'trees' ? 'ground' : what].some((o) => inside(x, y, o))),
    touches = (t) => standing.some((q) => q.box[0] < t.x + S + 60 && q.box[2] > t.x - 60 && q.box[1] < t.y + S + 60 && q.box[3] > t.y - 60);
  function stand(name, model) {
    const q = landmarks[name];
    if (!q) early.set(name, model);
    if (!q || standing.includes(q)) return;
    standing.push(q);
    if (model?.isObject3D) (q.floor = floorOf(q, model)), (q.within = model.userData.within);
    for (const t of loaded) if (touches(t)) resift(t);
    stood = hung = null;
  }
  // the ground a landmark brings, as heights every half metre: you walk on what you see. Only where it lies within 1.6 m of ours, so no roofs
  function floorOf(q, model) {
    const all = q.ground.flat();
    if (!all.length) return null;
    const x0 = Math.min(...all.map((p) => p[0])),
      y0 = Math.min(...all.map((p) => p[1])),
      w = Math.ceil((Math.max(...all.map((p) => p[0])) - x0) * 2) + 1,
      n = Math.ceil((Math.max(...all.map((p) => p[1])) - y0) * 2) + 1,
      z = new Map(),
      v = [0, 1, 2].map(() => new THREE.Vector3());
    model.updateMatrixWorld(true);
    model.traverse((o) => {
      if (!o.isMesh || o.isInstancedMesh) return;
      const g = o.geometry,
        pos = g.attributes.position,
        m = g.index?.count ?? pos.count;
      for (let i = 0; i < m; i += 3) {
        v.forEach((c, k) => c.fromBufferAttribute(pos, g.index ? g.index.getX(i + k) : i + k).applyMatrix4(o.matrixWorld));
        const [a, b, c] = v.map((c) => [(c.x - x0) * 2, (-c.z - y0) * 2, c.y]),
          d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
        const up = (k) => Math.abs((b[2] - a[2]) * (c[k] - a[k]) - (c[2] - a[2]) * (b[k] - a[k]));
        if (d < 1e-6 || 2 * Math.max(up(0), up(1)) > d) continue; // seen from below, or steeper than 45 degrees
        for (let k = Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]))); k <= Math.min(w - 1, Math.max(a[0], b[0], c[0])); k++)
          for (let j = Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]))); j <= Math.min(n - 1, Math.max(a[1], b[1], c[1])); j++) {
            const s = ((k - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (j - a[1])) / d,
              t = ((b[0] - a[0]) * (j - a[1]) - (k - a[0]) * (b[1] - a[1])) / d;
            if (s < -1e-6 || t < -1e-6 || s + t > 1.000001) continue;
            const key = j * w + k,
              here = a[2] + s * (b[2] - a[2]) + t * (c[2] - a[2]);
            z.has(key) ? z.get(key).push(here) : z.set(key, [here]);
          }
      }
    });
    return (x, y, ours) => z.get(Math.round((y - y0) * 2) * w + Math.round((x - x0) * 2))?.reduce((a, b) => (Math.abs(b - ours) < Math.abs(a - ours) ? b : a));
  }
  function kept(t, drawn = false) {
    // first corners of the triangles that are shown: without hidden streets and areas. null: all of them. drawn: also without what a landmark covers
    const { idx, runs, p, stay } = t.data ?? t.ground, // stay: pieces of a triangle whose middle lay outside the area (cutlines.py): it hides them no more than it hid the whole
      areas = list.areas
        .filter((a) => a.only !== 'trees')
        .map((a) => a.outline)
        .filter(
          (o) => o.some(([x]) => x > t.x - 1) && o.some(([x]) => x < t.x + S + 1) && o.some(([, y]) => y > t.y - 1) && o.some(([, y]) => y < t.y + S + 1),
        );
    drawn &&= touches(t);
    const hides = hiding && (areas.length || runs.some((r) => isGone(r[0])));
    if (!hides && !drawn) return null;
    const out = [],
      mid = (i, k) => (p[4 * idx[i] + k] + p[4 * idx[i + 1] + k] + p[4 * idx[i + 2] + k]) / 300 - S / 2;
    // which triangles lie inside an outline is worked out once: each place that opened did it again for all the others, 1 s of standing still on the way to Camões
    if (!within.has(idx)) within.set(idx, new Map());
    const known = within.get(idx),
      marks = !hides
        ? []
        : areas.map((o) => {
            if (!known.has(o)) {
              const m = new Uint8Array(idx.length / 3);
              for (let i = 0; i < idx.length; i += 3) m[i / 3] = inside(mid(i, 0) + t.x, mid(i, 1) + t.y, o);
              known.set(o, m);
            }
            return known.get(o);
          });
    for (const [way, , a, n] of runs)
      if ((!hides || !isGone(way)) && !(drawn && standing.some((q) => q.ids.includes(String(way)))))
        for (let i = 3 * a; i < 3 * (a + n); i += 3) {
          if (!(hides && !stay?.has(i / 3) && marks.some((m) => m[i / 3])) && !(drawn && covered(mid(i, 0) + t.x, mid(i, 1) + t.y))) out.push(i);
        }
    return out;
  }
  function sift(t) {
    const k = kept(t, true),
      { idx } = t.data;
    t.few = k ? k.filter((i) => i < 3 * t.data.few).length : t.data.few; // triangles without the kerbs
    return k ? new idx.constructor(k.flatMap((i) => [idx[i], idx[i + 1], idx[i + 2]])) : idx;
  }
  const unpack = async (f) => {
    const packed = await get(f, 'arrayBuffer');
    bytes += packed.byteLength;
    const raw = await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),
      h = new DataView(raw).getUint32(0, true);
    return [raw, JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, h))), 4 + h];
  };
  function addBalconies(h, slabs, houses) {
    // six numbers each (houses.py): the middle on the wall, angle, width, depth. Slab: 8 corners without its top, which hardly anybody sees; railing: 8 corners, u and v in metres
    const n = h.c.length,
      many = slabs.length / 6,
      grow = (a, k) => {
        const b = new a.constructor(a.length + k);
        b.set(a);
        return b;
      },
      [p, v, c, f] = [grow(h.p, 64 * many), grow(h.v, 16 * many), grow(h.c, 16 * many), grow(h.f, 16 * many)],
      idx = new Uint32Array(h.idx.length + 42 * many),
      faces = [
        0,
        1,
        5,
        0,
        5,
        4,
        1,
        2,
        6,
        1,
        6,
        5,
        2,
        3,
        7,
        2,
        7,
        6,
        0,
        3,
        2,
        0,
        2,
        1,
        ...[0, 1, 5, 0, 5, 4, 1, 2, 6, 1, 6, 5, 2, 3, 7, 2, 7, 6].map((i) => i + 8),
      ];
    idx.set(h.idx);
    let a = h.idx.length;
    for (const [id, at, k] of houses) h.extra.push([id, at, a / 3, 14 * k]) && (a += 42 * k);
    for (let i = 0; i < many; i++) {
      const [x, y, z, turn, w, deep_] = slabs.subarray(6 * i, 6 * i + 6),
        paint = deep_ < 20000 ? -1 : deep_ - 20000,
        deep = paint < 0 ? deep_ : 1100,
        solid = paint >> 2 === 1,
        dx = Math.cos(turn / 10000) / 8, // a millimetre in the units of p
        dy = Math.sin(turn / 10000) / 8;
      for (let j = 0; j < 16; j++) {
        const side = j % 4 < 2 ? -w / 2 : w / 2, // from the wall round the outside to the wall again
          rail = j > 7,
          top = j % 8 > 3,
          out = j % 4 === 1 || j % 4 === 2 ? deep - (rail ? 30 : 0) : 0,
          q = n + 16 * i + j;
        p[4 * q] = x + side * dx + out * dy;
        p[4 * q + 1] = y + side * dy - out * dx;
        p[4 * q + 2] = z + (rail ? (top ? 250 : 0) : top ? 0 : -32);
        p[4 * q + 3] = rail ? ([0, deep, deep + w, 2 * deep + w][j % 4] / 1000) * 256 : 0;
        v[q] = (rail && top ? 9 : 8) * 1024;
        c[q] = rail ? 6 * 32 : 3 * 32 + 10;
        if (paint >= 0 && (solid || !rail)) (c[q] = 30), (f[q] = (paint & 3) * 32), (p[4 * q + 3] = (1 + 64 * (paint >> 2)) * 256), (v[q] = 8 * 1024);
      }
      for (let j = 0; j < 42; j++) idx[h.idx.length + 42 * i + j] = n + 16 * i + faces[j];
    }
    return { p, v, c, f, idx };
  }
  const siftHouses = (h, drawn = false) => {
    // drawn: with balconies and eaves, without what a landmark covers. Otherwise what one can bump into
    const out = [];
    const near = drawn && touches(h);
    for (const [id, [x, y], a, n] of drawn ? [...h.runs, ...h.extra] : h.runs) {
      // a house goes as a whole, by the middle of its footprint, the same one the places use (data/houses.json)
      if (hiding && (isGone(id) || list.areas.some((o) => o.only !== 'trees' && inside(x, y, o.outline)))) continue;
      if (near && (covered(x, y, 'houses') || standing.some((q) => q.ids.includes(id)))) continue;
      for (let i = 3 * a; i < 3 * (a + n); i++) out.push(h.idx[i]);
    }
    return new h.idx.constructor(out);
  };
  function siftTrees(h) {
    // a hidden tree has size nothing
    [h.crowns, h.trunks].forEach((q, k) => {
      const a = q.instanceMatrix.array;
      a.set(h.full[k]);
      for (const i of h.grown ?? []) a.fill(0, 16 * i, 16 * i + 16); // a grown tree stands there
      if (hiding) for (let i = 0; i < a.length; i += 16) if (list.areas.some((o) => inside(a[i + 12], -a[i + 14], o.outline))) a.fill(0, i, i + 16);
      if (standing.length) for (let i = 0; i < a.length; i += 16) if (covered(a[i + 12], -a[i + 14], 'trees')) a.fill(0, i, i + 16);
      q.instanceMatrix.needsUpdate = true;
    });
  }
  // <number>.house: houses and trees. <number>.more, the same form: balconies, eaves, chimneys, dormers and awnings, fetched and drawn only close by
  async function readHouses(t, file) {
    const [raw, { n, m, trees, runs, extra = [], balconies = [] }, start] = await unpack(`${t.file ?? `tiles/${t.id}`}.${file}`);
    let o = start;
    let take = (T, k) => {
        const a = new T(raw, o, k);
        o += a.byteLength;
        return a;
      },
      p = take(Uint16Array, 4 * n),
      v = take(Uint16Array, n),
      tr = take(Uint16Array, 5 * trees);
    if (o % 4) o += 2;
    let c = take(Uint8Array, n),
      f = take(Uint8Array, n);
    if (n % 2) o += 2;
    const wide = n > 65535 ? 4 : 2,
      slabs = new Uint16Array(raw.slice(o + wide * m));
    let idx = new (wide > 2 ? Uint32Array : Uint16Array)(raw, o, m);
    if (slabs.length !== 6 * balconies.reduce((a, b) => a + b[2], 0)) throw new Error(`houses of tile ${t.id} are damaged`);
    if (slabs.length) ({ p, v, c, f, idx } = addBalconies({ p, v, c, f, idx, extra }, slabs, balconies));
    const h = { p, c, idx, runs, extra, tr, trees, x: t.x, y: t.y, meshes: [], near: null };
    if (idx.length) {
      const g = new THREE.BufferGeometry(),
        b = new THREE.InterleavedBuffer(p, 4),
        add = (name, a, norm) => g.setAttribute(name, new THREE.BufferAttribute(a, 1, norm));
      g.setAttribute('position', new THREE.InterleavedBufferAttribute(b, 3, 0));
      g.setAttribute('along', new THREE.InterleavedBufferAttribute(b, 1, 3, true));
      add('below', v, true);
      add('code', c);
      add('floors', f);
      h.mesh = new THREE.Mesh(g, t.city ? modern : brick);
      h.mesh.matrixAutoUpdate = false;
      h.mesh.matrix.set(0.008, 0, 0, t.x - S / 2, 0, 0, 0.004, -20, 0, -0.008, 0, -(t.y - S / 2), 0, 0, 0, 1);
      h.meshes.push(h.mesh);
    }
    return h;
  }
  async function loadHouses(t) {
    const h = await readHouses(t, 'house');
    if (t.state !== 'coming') return void h.mesh?.geometry.dispose();
    t.house = h;
    const { tr, trees } = h;
    if (trees) {
      const M = new THREE.Matrix4(),
        col = new THREE.Color(),
        many = (g, mat) => {
          const q = new THREE.InstancedMesh(g, mat, trees);
          q.matrixAutoUpdate = false;
          h.meshes.push(q);
          return q;
        };
      h.crowns = many(wood.far, (t.piece?.wood ?? wood).leaf);
      h.trunks = many(wood.trunk, (t.piece?.wood ?? wood).bark);
      h.trunks.visible = false;
      for (let i = 0; i < trees; i++) {
        const [x, y, z, hi, r] = tr.subarray(5 * i, 5 * i + 5),
          a = ((x * 7 + y * 13) % 628) / 100,
          w = r / 1000,
          tall = hi / 1000;
        M.makeRotationY(a)
          .scale(new THREE.Vector3(w, tall, w))
          .setPosition(x / 125 - S / 2 + t.x, z / 250 - 20.3, -(y / 125 - S / 2 + t.y)); // the trunk goes a little into the ground: it may slope
        h.crowns.setMatrixAt(i, M);
        h.trunks.setMatrixAt(i, M.scale(new THREE.Vector3((tall / w) * 0.36, 1, (tall / w) * 0.36)));
        const s = ((x * 31 + y * 17) % 97) / 97;
        h.crowns.setColorAt(i, col.setRGB(0.095 + 0.05 * s, 0.13 + 0.04 * s, 0.035 + 0.015 * s));
      }
      h.full = [h.crowns, h.trunks].map((q) => q.instanceMatrix.array.slice());
    }
    show(h);
  }
  const show = (h) => {
    for (const q of h.meshes) {
      q.frustumCulled = false;
      q.castShadow = true;
      scene.add(q);
    }
  };
  async function loadMore(t) {
    const h = t.house;
    busy++;
    h.asked = true;
    try {
      const more = await readHouses(t, 'more');
      if (t.house !== h) return void more.mesh?.geometry.dispose(); // the tile went away meanwhile
      show(more);
      h.more = more;
      h.meshes.push(...more.meshes);
      more.mesh?.geometry.setIndex(new THREE.BufferAttribute(siftHouses(more, true), 1)); // without the houses that are hidden
    } catch (e) {
      console.warn(e); // asked for again after a while
      h.wait = performance.now() + Math.min(30000, 1000 * 2 ** (h.tries = (h.tries ?? 0) + 1));
    } finally {
      h.asked = false;
      busy--;
    }
  }
  const boxOf = (t) =>
    new THREE.Box3(
      new THREE.Vector3(t.x - 60, t.z0, -(t.y + S + 60)),
      new THREE.Vector3(t.x + S + 60, Math.max(t.z1, built.get(t.id)?.[1] ?? 0) + 12, -(t.y - 60)),
    );
  async function groundOf(t) {
    const packed = await get(`${t.file ?? `tiles/${t.id}`}.tile`, 'arrayBuffer');
    bytes += packed.byteLength;
    const raw = await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(),
      h = new DataView(raw).getUint32(0, true),
      { n, m, runs, far: few = m / 3, stay } = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 4, h)));
    let o = 4 + h;
    const p = new Uint16Array(raw, o, 4 * n),
      slope = new Int8Array(raw, (o += 8 * n), 2 * n),
      kind = new Uint8Array(raw, (o += 2 * n), n),
      down = new Uint8Array(raw, (o += n), n),
      idx = n > 65535 ? new Uint32Array(raw.slice(o + n)) : new Uint16Array(raw.slice(o + n));
    if (idx.length !== m) throw new Error(`tile ${t.id} is damaged`);
    return { p, slope, kind, down, idx, runs, few, stay: stay && new Set(stay.flatMap(([a, k]) => Array.from({ length: k }, (_, i) => a + i))) };
  }
  async function load(t, close) {
    // close: with its real ground. A tile that already stands with the coarse one keeps standing until the real one is there
    const stands = t.state === 'here';
    t.state = 'coming';
    busy++;
    try {
      if (!stands && built.has(t.id)) await loadHouses(t);
      if (t.state !== 'coming') return;
      if (sheet && !close) {
        t.box = boxOf(t);
        lay(t, piece(t), null);
        t.state = 'here';
        t.tries = 0;
        resift(t);
        loaded.add(t);
        return;
      }
      const { p, slope, kind, down, idx, runs, few, stay } = await groundOf(t);
      if (t.state !== 'coming') return;
      const g = new THREE.BufferGeometry(),
        b = new THREE.InterleavedBuffer(p, 4),
        add = (name, a, size, norm) => g.setAttribute(name, new THREE.BufferAttribute(a, size, norm));
      g.setAttribute('position', new THREE.InterleavedBufferAttribute(b, 3, 0));
      g.setAttribute('across', new THREE.InterleavedBufferAttribute(b, 1, 3, true));
      add('slope', slope, 2, true);
      add('kind', kind, 1);
      add('down', down, 1);
      g.boundingSphere = new THREE.Sphere(new THREE.Vector3(S * 100, S * 100, ((t.z0 + t.z1) / 2 + 20) * 250), Infinity);
      const mesh = new THREE.Mesh(g, t.piece?.ground ?? material);
      mesh.matrixAutoUpdate = false;
      mesh.matrix.set(0.01, 0, 0, t.x - S / 2, 0, 0, 0.004, -20, 0, -0.01, 0, -(t.y - S / 2), 0, 0, 0, 1);
      t.box = boxOf(t);
      lay(t, mesh, { p, kind, idx, runs, few, stay });
      t.state = 'here';
      t.tries = 0;
      resift(t); // hidden parts may have been switched while it was coming
      loaded.add(t);
    } catch (e) {
      t.tries = (t.tries ?? 0) + 1;
      if (stands) {
        console.warn(e); // it stays coarse and is asked for again after a while
        t.state = 'here';
        t.wait = performance.now() + Math.min(30000, 1000 * 2 ** t.tries);
        return;
      }
      for (const q of t.house?.meshes ?? []) {
        scene.remove(q);
        q.dispose?.();
        if (q === t.house.mesh) q.geometry.dispose();
      }
      t.house = null;
      t.state = 'broken';
      setTimeout(() => (t.state = 'away'), Math.min(30000, 400 * 2 ** t.tries));
      if (t.tries === 6) console.warn(e); // it goes on trying, every half minute
    } finally {
      // a tile that did not arrive is asked for again
      busy--;
    }
  }
  function drop(t) {
    if (t.mesh) {
      scene.remove(t.mesh);
      t.mesh.geometry.dispose();
    }
    for (const q of t.house?.meshes ?? []) {
      scene.remove(q);
      if (q.isInstancedMesh) q.dispose();
      else q.geometry.dispose();
    }
    t.mesh = t.data = t.ground = t.cells = t.house = t.hidden = null;
    t.state = 'away';
    loaded.delete(t);
  }
  const away = (t, x, y) => Math.hypot(Math.max(t.x - x, 0, x - t.x - S), Math.max(t.y - y, 0, y - t.y - S)),
    view = new THREE.Frustum(),
    VP = new THREE.Matrix4();
  function radius(z) {
    return 1500 + 20 * Math.max(0, z - index.river);
  } // the higher you stand, the further you see
  // ---------- close by a tree with leaves takes the place of the plain crown: the castle's trees, stretched to the measured height and width
  const GROWN = 100, // metres
    MOST = 110; // trees at a time, about 1,150 triangles each
  let grove = null,
    stood = null;
  // lanterns on the walls, the nearest ones: a glass that narrows downwards, a roof, an arm to the wall
  const LANTERNS = 40;
  const lanterns = new THREE.InstancedMesh(
    mergeGeometries(
      [
        [new THREE.CylinderGeometry(0.2, 0.12, 0.42, 4, 1).rotateY(Math.PI / 4), 0.62, 0, [0.6, 0.58, 0.5]],
        [new THREE.CylinderGeometry(0.03, 0.25, 0.16, 4, 1).rotateY(Math.PI / 4), 0.62, 0.29, [0.02, 0.035, 0.03]],
        [new THREE.BoxGeometry(0.17, 0.05, 0.17), 0.62, -0.23, [0.02, 0.035, 0.03]],
        [new THREE.BoxGeometry(0.62, 0.035, 0.035), 0.31, -0.27, [0.02, 0.035, 0.03]],
        [new THREE.BoxGeometry(0.03, 0.5, 0.1), 0.02, -0.4, [0.02, 0.035, 0.03]],
        [new THREE.BoxGeometry(0.48, 0.03, 0.03).rotateZ(0.8), 0.18, -0.44, [0.02, 0.035, 0.03]],
      ].map(([g, x, y, c]) => {
        g = g.toNonIndexed().translate(x, y, 0);
        g.computeVertexNormals();
        return g.setAttribute('color', new THREE.Float32BufferAttribute(Array.from({ length: g.attributes.position.count }, () => c).flat(), 3));
      }),
    ),
    new THREE.MeshLambertMaterial({ vertexColors: true }),
    LANTERNS,
  );
  lanterns.material.onBeforeCompile = (s) => {
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 at;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nat = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 at;');
    whose = walking;
    addLight(s, '1.');
    whose = LIGHT;
  };
  lanterns.name = 'far: lanterns';
  lanterns.count = 0;
  lanterns.castShadow = true;
  lanterns.frustumCulled = false;
  scene.add(lanterns);
  let hung = null;
  function hang(eye) {
    if (hung && hung.hiding === hiding && hung.eye.distanceTo(eye) < 5) return;
    hung = { hiding, eye: eye.clone() };
    const near = town.lamps
      .map((q) => [Math.hypot(q[0] - eye.x, q[2] - eye.y, q[1] + eye.z), q])
      .filter(([d, q]) => d < 110 && !(hiding && list.areas.some((o) => o.only !== 'trees' && inside(q[0], q[1], o.outline))) && !covered(q[0], q[1], 'houses'))
      .sort((a, b) => a[0] - b[0])
      .slice(0, LANTERNS);
    near.forEach(([, q], i) => lanterns.setMatrixAt(i, new THREE.Matrix4().makeRotationY(q[3]).setPosition(q[0], q[2], -q[1])));
    lanterns.count = near.length;
    lanterns.instanceMatrix.needsUpdate = true;
  }
  async function plant() {
    grove = { kinds: {}, meshes: [], turns: 0 };
    // a copy of parts/castle/trees.glb, so that a new one there cannot stop the page here
    const { scene: all } = await new GLTFLoader().loadAsync(new URL('data/trees.glb', import.meta.url).href);
    all.traverse((o) => {
      const [, kind, v, what] = o.name.match(/_([a-z]+)_(\d)_(bark|leaf)$/) ?? [];
      if (!o.isMesh || !['small', 'olive', 'broad'].includes(kind)) return;
      const leafy = what === 'leaf',
        m = new THREE.MeshLambertMaterial({
          map: o.material.map,
          vertexColors: true,
          ...(leafy && { alphaTest: o.material.alphaTest || 0.4, side: THREE.DoubleSide }),
        }),
        q = new THREE.InstancedMesh(o.geometry, m, MOST);
      if (m.map) m.map.anisotropy = 8;
      m.onBeforeCompile = (s) => {
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\nvarying vec3 at;')
          .replace('#include <begin_vertex>', '#include <begin_vertex>\nat = (modelMatrix * instanceMatrix * vec4(position, 1.)).xyz;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 at;');
        if (leafy)
          // both sides of a leaf are lit as part of the crown, and small in the picture it does not thin out
          s.fragmentShader = s.fragmentShader
            .replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.'))
            .replace(
              '#include <alphatest_fragment>',
              'vec2 wide = fwidth(vMapUv) * 1024.; diffuseColor.a *= 1. + .4 * max(0., log2(max(wide.x, wide.y))); if (diffuseColor.a < .4) discard;',
            );
        else
          s.fragmentShader = s.fragmentShader.replace(
            '#include <map_fragment>',
            '#include <map_fragment>\ndiffuseColor.rgb = mix(vec3(.115, .095, .075), diffuseColor.rgb, .35);',
          ); // the bark is a pine's: softer for street trees
        whose = walking;
        addLight(s, '1.');
        whose = LIGHT;
      };
      q.name = `far: ${kind} ${v} ${what}`;
      q.count = 0;
      q.castShadow = q.receiveShadow = true;
      q.frustumCulled = false;
      scene.add(q);
      grove.meshes.push(q);
      const one = ((grove.kinds[kind] ??= [])[v - 1] ??= { parts: [] });
      one.parts.push(q);
      if (leafy) {
        o.geometry.computeBoundingBox();
        const { min, max } = o.geometry.boundingBox;
        one.tall = max.y;
        one.wide = (max.x - min.x + max.z - min.z) / 4;
      }
    });
    grove.ready = true;
    stood = null;
  }
  function grow(eye) {
    if (eye.y > 80 && !grove) return;
    if (!grove) return void plant().catch((e) => console.error(e)); // without them the plain trees stay
    if (!grove.ready || (stood && stood.n === loaded.size && stood.hiding === hiding && stood.eye.distanceTo(eye) < 5)) return;
    stood = { n: loaded.size, hiding, eye: eye.clone() };
    const found = [];
    for (const t of loaded) {
      const h = t.house;
      if (!h?.full || (away(t, eye.x, -eye.z) > GROWN && !h.grown?.size)) continue;
      const a = h.full[0],
        before = h.grown?.size ?? 0;
      h.grown = new Set();
      for (let i = 0; i < a.length; i += 16) {
        const d = Math.hypot(a[i + 12] - eye.x, a[i + 13] + 4 - eye.y, a[i + 14] - eye.z);
        if (d < GROWN && !(hiding && list.areas.some((o) => inside(a[i + 12], -a[i + 14], o.outline))) && !covered(a[i + 12], -a[i + 14], 'trees'))
          found.push([d, h, i / 16]);
      }
      h.stale = before > 0;
    }
    found.sort((a, b) => a[0] - b[0]);
    found.splice(MOST);
    const now = found
        .map(([, h, i]) => h.meshes[0].id + ':' + i)
        .sort()
        .join(),
      same = now === grove.now;
    grove.now = now;
    const count = new Map(),
      M = new THREE.Matrix4(),
      tint = new THREE.Color();
    for (const [, h, i] of found) {
      const a = h.full[0].subarray(16 * i, 16 * i + 16),
        w = Math.hypot(a[0], a[2]),
        tall = a[5],
        r = (((i * 37) % 101) + 0.5) / 101,
        soft = /green|path|block/.test(under(a[12], -a[14], a[13] + 2)?.kind),
        kind = tall < 5.5 ? 'small' : soft && w / tall > 0.5 && tall < 8 ? 'olive' : 'broad', // no olives in a paved street
        one = (grove.kinds[kind] ?? grove.kinds.broad)[i % 2],
        k = w / one.wide;
      h.grown.add(i);
      h.stale = true;
      M.makeRotationY(r * 6.283)
        .scale(new THREE.Vector3(k, tall / one.tall, k))
        .setPosition(a[12], a[13], a[14]);
      const n = count.get(one) ?? 0;
      count.set(one, n + 1);
      for (const q of one.parts) {
        q.setMatrixAt(n, M);
        q.setColorAt(n, q.material.alphaTest ? tint.setRGB(2.1 + 0.7 * r, 2 + 0.5 * r, 1.9) : tint.setRGB(1.15, 1.2, 1.3));
      }
    }
    for (const one of Object.values(grove.kinds).flat())
      for (const q of one.parts) {
        q.count = count.get(one) ?? 0;
        q.visible = q.count > 0;
        q.instanceMatrix.needsUpdate = true;
        if (q.instanceColor) q.instanceColor.needsUpdate = true;
      }
    for (const { house: h } of loaded)
      if (h?.stale) {
        h.stale = false;
        siftTrees(h);
      }
    if (!same) grove.turns++; // only when other trees stand there
  }
  function follow(eye, goal) {
    // goal (scene position, optional): the place the camera is flying to. Its tiles come first and stay, whatever the height of the eye
    grow(eye);
    hang(eye);
    // returns how many tiles are still missing
    const x = eye.x,
      y = -eye.z,
      R_ = radius(eye.y),
      want = [],
      more = [];
    let broken = 0;
    const towns = tendSmall(eye, goal);
    for (const t of tiles.values()) {
      const d = away(t, x, y),
        e = goal ? away(t, goal.x, -goal.z) : Infinity,
        R = t.city ? Math.min(R_, COME) : R_,
        r = goal ? (t.city ? COME : radius(goal.y)) : 0;
      if (t.state === 'broken' && (d < R || e < r)) broken++;
      const h = t.house,
        d3 = Math.hypot(d, Math.max(0, eye.y - t.z1)),
        close = !sheet || !!t.city || d3 < GROUND || e < GROUND;
      if (t.state === 'away' && (d < R || e < r)) want.push([goal ? e : d, t, close]);
      else if (t.state === 'here' && d > 1.2 * R + 200 && !(e < 1.2 * r + 200)) drop(t);
      else if (t.state === 'here' && close && !t.data && !(t.wait > performance.now())) want.push([goal ? e : d, t, close]);
      else if (t.state === 'here' && t.data && sheet && !t.city && d3 > 1.2 * GROUND + 100 && !(e < 1.2 * GROUND + 100)) lay(t, piece(t), null);
      if (h && !h.more && !h.asked && d3 < DETAIL + 80 && built.get(t.id)[4] && !(h.wait > performance.now())) more.push([d, t]);
    }
    want.sort((a, b) => a[0] - b[0]);
    for (const [, t, close] of want.slice(0, 8 - busy)) load(t, close).catch((e) => console.error(e));
    more.sort((a, b) => a[0] - b[0]);
    for (const [, t] of more.slice(0, Math.max(0, 8 - busy))) loadMore(t);
    // high up, as on the menu's map, everything seen can be clicked on: fetch the ground there, nearest first, without drawing it
    if (sheet && eye.y > 1500 && !want.length)
      for (const t of [...loaded]
        .filter((t) => !t.data && !t.ground && !t.asked && !(t.wait > performance.now()))
        .sort((a, b) => away(a, x, y) - away(b, x, y))
        .slice(0, 6 - fetching)) {
        t.asked = true;
        fetching++;
        groundOf(t)
          .then((d) => {
            if (t.state === 'here') t.ground = d;
          })
          .catch((e) => {
            console.warn(e);
            t.wait = performance.now() + 5000;
          })
          .finally(() => {
            t.asked = false;
            fetching--;
          });
      }
    if (!landAsked) loadLand().finally(() => (landing = 0)); // lost for good: the city opens without it
    const missing = want.length + more.length + busy + broken + landing + towns;
    if (blocks) blocks.visible = eye.y > 60 && !away_; // from the streets the city's own houses stand in front of them
    return missing;
  }
  function cull(camera, all = false) {
    // all: also what the camera does not see, for the moment a shadow map is drawn
    view.setFromProjectionMatrix(VP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse), camera.coordinateSystem, camera.reversedDepth);
    for (const t of loaded) {
      const on = (t.mesh.visible = all || view.intersectsBox(t.box)),
        d = Math.hypot(away(t, camera.position.x, -camera.position.z), Math.max(0, camera.position.y - t.z1)),
        g = t.mesh.geometry;
      if (t.data) g.setDrawRange(0, d > 500 ? 3 * t.few : Infinity); // no kerbs far away
      if (!t.house) continue;
      const near = d < 160;
      for (const q of t.house.meshes) q.visible = on && !(away_ && !t.city);
      if (away_ && !t.city) continue;
      if (t.house.more?.mesh) t.house.more.mesh.visible = on && d < DETAIL; // no balconies and eaves far away
      if (t.house.crowns) {
        const wood_ = t.piece?.wood ?? wood,
          soft = wood_.soft && camera.position.y < 400; // from high above, domes are enough
        t.house.crowns.geometry = soft ? wood.soft : near ? wood.near : d < 600 ? wood.far : wood.dome;
        t.house.crowns.material = soft ? wood_.card : wood_.leaf;
        t.house.trunks.visible = on && d < 400 && !soft;
      }
    }
  }
  const CELL = 8,
    N = S / CELL + 16; // triangles sorted into 8 m squares, made the first time somebody walks in a tile
  function cells(t) {
    const { p, idx, kind } = t.data ?? t.ground,
      c = (t.cells = new Map()),
      k = kept(t);
    for (let j = 0; j < (k?.length ?? idx.length / 3); j++) {
      const i = k ? k[j] : 3 * j;
      if (kind[idx[i]] === STONE) continue;
      const xs = [0, 1, 2].map((j) => p[4 * idx[i + j]] / 100 / CELL),
        ys = [0, 1, 2].map((j) => p[4 * idx[i + j] + 1] / 100 / CELL);
      for (let a = Math.floor(Math.min(...xs)); a <= Math.max(...xs); a++)
        for (let b = Math.floor(Math.min(...ys)); b <= Math.max(...ys); b++) {
          const k = a * 1000 + b;
          if (!c.has(k)) c.set(k, []);
          c.get(k).push(i);
        }
    }
    return c;
  }
  function beyond(x, y, top = Infinity) {
    // the land behind the last tile: where a street ends at the edge of the map one drives and walks on over it (owner: every way out leads on; Fontes Pereira de Melo, 27 December). null inside the map: a hole there stays a hole
    // shortcut: the plain blocks of houses out there have no walls; give them some when people drive that far
    if (inside(x, y, index.area)) return null;
    const c = small.find((q) => q.landAt && q.r && Math.hypot(x - q.x, y - q.y) < RING);
    if (c && Math.hypot(x - c.x, y - c.y) < c.r - 5) return null;
    const at = c?.landAt ?? landAt,
      g = at?.(x, y);
    if (!g) return null;
    if (!c) {
      // the last 14 m before the city take its own height, kerbs too: the drawn edge (meet.mjs) has a corner every 6 m only
      let near = null;
      index.area.forEach(([a, b], i) => {
        const [A, B] = index.area[(i + 1) % index.area.length],
          l = Math.hypot(A - a, B - b),
          t = Math.min(l - 0.5, Math.max(0.5, ((x - a) * (A - a) + (y - b) * (B - b)) / l)),
          q = [a + ((A - a) * t) / l, b + ((B - b) * t) / l],
          d = Math.hypot(x - q[0], y - q[1]);
        if (d < 14 && !(near?.d <= d)) near = { d, q, n: [(B - b) / l, (a - A) / l] };
      });
      if (near) {
        const { d, q, n } = near,
          k = inside(q[0] + n[0] * 0.3, q[1] + n[1] * 0.3, index.area) ? 0.3 : -0.3,
          low = at(q[0] - n[0] * k * 0.2, q[1] - n[1] * k * 0.2),
          city = low && surface(q[0] + n[0] * k, q[1] + n[1] * k, low.z + 2.5);
        if (city && low.z - city.z < 2.5) g.z += (city.z - low.z) * (1 - d / 14); // more is a wall, a quay or a bridge
      }
    }
    return g.z <= top && g.z > index.river + 1 ? { ...g, way: null, name: '', kind: 'path', open: true } : null;
  }
  const under = (x, y, top = Infinity) => surface(x, y, top) ?? beyond(x, y, top);
  function surface(x, y, top = Infinity) {
    // highest surface not above top: { z, way, name, kind }, or null over the river and where nothing is loaded
    let best = null;
    for (const t of loaded) {
      const ground = t.data ?? t.ground;
      if (!ground || x < t.x - 20 || x > t.x + S + 20 || y < t.y - 20 || y > t.y + S + 20) continue;
      const { p, idx, kind } = ground,
        X = (x - t.x + S / 2) * 100,
        Y = (y - t.y + S / 2) * 100;
      for (const i of (t.cells ?? cells(t)).get(Math.floor(X / 100 / CELL) * 1000 + Math.floor(Y / 100 / CELL)) ?? []) {
        const [a, b, c] = [4 * idx[i], 4 * idx[i + 1], 4 * idx[i + 2]],
          d = (p[b + 1] - p[c + 1]) * (p[a] - p[c]) + (p[c] - p[b]) * (p[a + 1] - p[c + 1]);
        if (!d) continue;
        const u = ((p[b + 1] - p[c + 1]) * (X - p[c]) + (p[c] - p[b]) * (Y - p[c + 1])) / d,
          v = ((p[c + 1] - p[a + 1]) * (X - p[c]) + (p[a] - p[c]) * (Y - p[c + 1])) / d;
        if (u < -1e-4 || v < -1e-4 || u + v > 1.0001) continue;
        const z = (u * p[a + 2] + v * p[b + 2] + (1 - u - v) * p[c + 2]) * 0.004 - 20;
        if (z <= top && (!best || z > best.z)) best = { z, i, t, kind: NAMES[kind[idx[i]]] };
      }
    }
    if (best) {
      const run = (best.t.data ?? best.t.ground).runs.find((r) => best.i / 3 >= r[2] && best.i / 3 < r[2] + r[3]);
      best.way = run?.[0] || null;
      best.name = streets[best.way]?.[0] ?? '';
      best.open = !!best.t.city; // in the small cities 'block' is the open ground round stadium and towers; in the big one it is a closed courtyard
      delete best.t;
      delete best.i;
      for (const q of standing) {
        if (!q.floor || !q.ground.some((o) => inside(x, y, o))) continue;
        const z = q.floor(x, y, best.z);
        if (!(Math.abs(z - best.z) < (q.within ?? 1.6))) continue;
        if (z <= top) best.z = z;
        else if (q.within) return null; // the floor one sees here is over one's head: behind a retaining wall
      }
    }
    return best;
  }
  function indoors(x, y, z) {
    // true where a house stands in the way of somebody walking at height z; an arched way through is open
    for (const t of loaded) {
      const h = t.house;
      if (!h || !h.mesh || x < t.x - 128 || x > t.x + S + 128 || y < t.y - 128 || y > t.y + S + 128) continue;
      if (!h.cells) {
        h.cells = new Map();
        const idx = siftHouses(h);
        for (let i = 0; i < idx.length; i += 3) {
          if (h.c[idx[i]] < 32 || h.c[idx[i]] >= 128) continue; // walls
          const q = [0, 1, 2].map((j) => 4 * idx[i + j]),
            X = q.map((j) => h.p[j] / 1000),
            Y = q.map((j) => h.p[j + 1] / 1000);
          for (let a = Math.floor(Math.min(...X)); a <= Math.max(...X); a++)
            for (let b = Math.floor(Math.min(...Y)); b <= Math.max(...Y); b++) {
              const k = a * 1000 + b;
              if (!h.cells.has(k)) h.cells.set(k, []);
              h.cells.get(k).push(q);
            }
        }
      }
      const X = (x - t.x + S / 2) * 125,
        Y = (y - t.y + S / 2) * 125,
        p = h.p;
      let roof = false,
        open = false;
      for (const [a, b, c] of h.cells.get(Math.floor(X / 1000) * 1000 + Math.floor(Y / 1000)) ?? []) {
        const s = (i, j) => (p[j] - p[i]) * (Y - p[i + 1]) - (p[j + 1] - p[i + 1]) * (X - p[i]),
          u = s(a, b),
          v = s(b, c),
          w = s(c, a);
        if (!((u >= 0 && v >= 0 && w >= 0) || (u <= 0 && v <= 0 && w <= 0)) || !(u + v + w)) continue; // a triangle without area holds nobody
        if (h.c[a / 4] >= 96)
          open ||= ((v * p[a + 2] + w * p[b + 2] + u * p[c + 2]) / (u + v + w)) * 0.004 - 20 > z + 1.8; // a ceiling high enough to stand under
        else if (p[a + 2] * 0.004 - 20 > z + 0.3) roof = true;
      }
      if (roof && !open) return true;
    }
    return false;
  }
  function resift(t) {
    const h = t.house;
    if (h?.mesh) {
      h.cells = null;
      h.mesh.geometry.setIndex(new THREE.BufferAttribute(siftHouses(h, true), 1));
    }
    h?.more?.mesh?.geometry.setIndex(new THREE.BufferAttribute(siftHouses(h.more, true), 1));
    if (h?.crowns) siftTrees(h);
    t.cells = null;
    if (t.data) t.mesh.geometry.setIndex(new THREE.BufferAttribute(sift(t), 1));
    t.hidden = hiding;
    t.sorted = outlinesNow(); // what it was sorted with: pages change list.areas without calling setHiding, and tiles arrive in between
  }
  const outlinesNow = () => list.areas.map((a) => a.outline);
  function setHiding(on) {
    // switched on or off: every tile. Otherwise only those that an outline touches which they were not sorted with, or one opening place stalls the picture
    const now = outlinesNow(),
      all = on !== hiding;
    hiding = on;
    for (const t of loaded) {
      const was = t.sorted ?? [];
      if (
        all ||
        (on &&
          [...now.filter((o) => !was.includes(o)), ...was.filter((o) => !now.includes(o))].some((o) => {
            const [w, s, e, n] = boxAround(o);
            return w < t.x + S + 60 && e > t.x - 60 && s < t.y + S + 60 && n > t.y - 60;
          }))
      )
        resift(t);
    }
    stood = hung = null;
  }
  return {
    index,
    small,
    streets,
    list,
    tiles,
    loaded,
    material,
    brick,
    live: LIGHT.live.value, // set to (x, y, z, radius) where the page draws its own shadow map: the baked shadow makes room for it
    follow,
    cull,
    under,
    beyond,
    indoors,
    radius,
    setHiding,
    stand, // the far version of a landmark (name of its folder) has loaded: leave out what it covers
    get hiding() {
      return hiding;
    },
    get turns() {
      return grove?.turns ?? 0; // goes up when other trees stand close by: time for a new shadow map
    },
    get bytes() {
      return bytes;
    },
  };
}
