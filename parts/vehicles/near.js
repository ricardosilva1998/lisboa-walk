// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The trams in the shared walk (parts/sky/NOTES.md, "How a new place plugs in"): lines 12, 15, 25 and 28 run on their rails, buses 728, 736 and 759 on the road (run.js: speed, stops, giving way).
// near.next.js = near.js with the Cascais train, the ferries and the buses. It takes near.js's place once the trams are online and this has passed the same browser test.
// The outline in place.json follows the lines and has no area on purpose: this place owns no ground and hides nothing. No full(), so it takes none of the page's two real places.
import * as THREE from 'three';
import { display } from './sign.js';
import { SIZES, traffic } from './run.js';
import { addTrain } from './train.js';
import { addFerry } from './ferry.js';
import { riding, TURN } from './ride.js';
import { addBoard } from './board.js';

const LOAD = 270, SHADE = 60, CELL = .5; // metres from the eye: the file, the shade on the street; width of a cell of that sheet
const AXLE = .9905, POLE = { foot: .71, tip: 3.77, high: 3.515, long: 3.82 }, WIRE = 5.8; // see "Running the tram" in NOTES.md. shortcut: one wire height; Alfama's own wire hangs 20 cm lower
const JOINT = 2.067, BOGIE = 9.28; // line 15, from its middle: see "Running the line 15 tram"
const BUS_LAMPS = { lamp_head: [[1, .9, .75], 5], lamp_tail: [[1, .02, .012], .8], lamp_brake: [[1, .02, .012], 0], lamp_inside: [[1, .95, .85], .7] }, BUS_GLASS = 'if (h.y < 1.3 || h.y > 2.25) return 0.; float k = fract(h.z / 1.4); return .5 * step(.06, k);';
// levels: drawn up to these distances, near, middle, far shapes. bodies: boxes that throw the shade, each in its own frame (x right, y up from the rail, z back); under: half the dark patch below it, and how dark; glass: its panes, nearly clear for who rides; bits: what stands out of the first body, in the shade on the street only: mirrors, box on the roof
export const KINDS = { // load: the name stands in the call, publish/build.py looks for it there
  28: {
    load: (kit, how) => kit.load('vehicles/tram_walk.glb', how), name: 'tram_', levels: [32, 80, 230], cells: 28, glass: 'tram_glass', hide: ['inside_0'], inside: (kit, how) => kit.load('vehicles/inside/tram28/inside.glb', how), wheel: .355, roof: 2.6,
    bodies: [[1.13, .62, 2.66, 2.62], [.92, .62, 2.66, 3.66], [.55, .62, 2.95, 3.9], [1.09, 2.6, 2.95, 3.4]].map(([x, y, Y, z]) => [[-x, y, -z], [x, Y, z]]), // the body gets narrower towards its ends: one box as wide as the middle darkened half its sunny outside (check/shade.py)
    under: [.85, 3.7, .7], wheels: true,
    lit: { lamp_head: [[1, 1, 1], 6], lamp_tail: [[1, .02, .012], .8], lamp_inside: [[1, .8, .52], 1] }, brake: ['lamp_tail', 2, .8],
    pane: `if (h.y < 1.56 || h.y > 2.5) return 0.;
  if (abs(h.x) < 1.) return step(.06, abs(abs(h.x) - .42));      // the ends: three windows
  float along = abs(h.z); if (along > 2.64) return step(2.95, along) * step(along, 3.55);      // the doors
  float k = fract((h.z + 2.424) / .808); return step(.1, k) * step(k, .9);`,
  },
  15: {
    load: (kit, how) => kit.load('vehicles/out/articulado.glb', how), name: 'articulado_', levels: [28, 80, 220], cells: 60, wheel: .295, roof: 3,
    bodies: [[[-1.1, .2, -9.3], [1.1, 3.2, -.2]], [[-1.17, .2, -1.8], [1.17, 3.2, 1.8]], [[-1.1, .2, .2], [1.1, 3.2, 9.3]]], under: [1.1, 0, .85], wheels: false,
    lit: { lamp_head: [[1, .9, .75], 6], lamp_tail: [[1, .02, .012], 1], lamp_brake: [[1, .02, .012], 0], lamp_inside: [[1, .9, .75], .8] }, brake: ['lamp_brake', 1, 0],
    pane: 'if (h.y < 1.2 || h.y > 2.45) return 0.; float k = fract(h.z / 1.5); return .3 * step(.07, k);', // dark glass
  },
  b12: {
    load: (kit, how) => kit.load('vehicles/out/bus12.glb', how), name: 'bus12_', levels: [30, 90, 260], cells: 44, hide: ['inside_0', ...['door1_a', 'door1_b', 'door2_a', 'door2_b'].flatMap((d) => [`${d}_0_1`, `${d}_0_2`])], soft: .75 /* strength of the baked shade: at 1 seats and floor are nearly black by day */, inside: (kit, how) => kit.load('vehicles/inside/bus12/inside.glb', how), wheel: .478, roof: 2.95,
    bodies: [[[-1.2, .3, -5.9], [1.2, 3.05, 5.95]]], bits: [[[1.27, 2, -6.2], [1.47, 2.5, -6]], [[-1.47, 2, -6.2], [-1.27, 2.5, -6]], [[-.66, 3, -1.7], [.66, 3.25, .92]]], under: [1.15, 0, .85], wheels: false, axles: [3.27, -2.61], row: (line, s) => (line === '736' ? (s < TURN[736] ? 1 : 0) : s < TURN[759] ? 5 : 4),
    lit: BUS_LAMPS, brake: ['lamp_brake', 1.6, 0], pane: BUS_GLASS,
  },
  b18: {
    load: (kit, how) => kit.load('vehicles/out/bus18.glb', how), name: 'bus18_', levels: [30, 90, 260], cells: 60, wheel: .478, roof: 2.95,
    bodies: [[[-1.2, .3, -8.85], [1.2, 3.05, 1.45]], [[-1.2, .3, .02], [1.2, 3.05, 7.35]]], bits: [[[1.28, 2, -9.05], [1.48, 2.65, -8.85]], [[-1.48, 2, -9.05], [-1.28, 2.65, -8.85]], [[-.6, 3, -4.2], [.6, 3.15, -2.3]]], under: [1.15, 0, .85], wheels: false, axles: [6.265, .42, -5.57], joint: -1.46, row: (line, s) => (s < TURN[728] ? 2 : 3),
    lit: BUS_LAMPS, brake: ['lamp_brake', 1.6, 0], pane: BUS_GLASS,
  },
};

export const toLine = (x, y, { ax, ay, bx, by }) => { const u = bx - ax, v = by - ay, t = Math.max(0, Math.min(1, ((x - ax) * u + (y - ay) * v) / (u * u + v * v))); return Math.hypot(x - ax - t * u, y - ay - t * v); };
// walls round a car, clockwise seen from above: the free side is outside
export function walls([x, y], [u, v], [back, front, half], z0 = -20, z1 = 20, speed = 0) {      // speed: metres a second along u; the car (drive/car.js) is hit by a wall that moves, and by its corners (ca, cb: what the neighbour looks at)
  const c = [[back, half], [front, half], [front, -half], [back, -half]].map(([f, l]) => [x + u * f - v * l, y + v * f + u * l]);
  const n = [[-v, u], [u, v], [v, -u], [-u, -v]];
  return c.map(([ax, ay], i) => { const [bx, by] = c[(i + 1) % 4], [nx, ny] = n[i]; return { ax, ay, bx, by, z0, z1, nx, ny, ca: n[(i + 3) % 4], cb: n[(i + 1) % 4], vx: u * speed, vy: v * speed }; });
}

// Does the sun reach a point of the tram, or of the street beside it? The page's sun maps are drawn only now and then, so a tram that moves is left out of them and works out its own shade: boxes with a roof, and windows the light goes through.
// w: the point, d: towards the sun, both in the scene; tramFrame: from the scene into each body's own metres
const vec = (v) => `vec3(${v.map((x) => x.toFixed(3)).join()})`;
const sunFor = ({ bodies, roof, pane, plain }, street = false) => /* glsl */`
#define BODIES ${bodies.length}
uniform mat4 tramFrame[BODIES];
const vec3 LOW[BODIES] = vec3[BODIES](${bodies.map((b) => vec(b[0])).join()}), HIGH[BODIES] = vec3[BODIES](${bodies.map((b) => vec(b[1])).join()});
float tramPane(vec3 h) {      // is there glass where the ray goes through the wall?
  ${pane}
}
float tramSun(vec3 w, vec3 to) {
  float left = 1.;
  for (int i = 0; i < BODIES; i++) {
    vec3 d = mat3(tramFrame[i]) * to, q = (tramFrame[i] * vec4(w, 1.)).xyz + d * .08; ${plain ? `q.y = min(q.y, ${(roof - .1).toFixed(2)});` : `if (q.y > ${roof.toFixed(2)}) continue;`}      // above it lies the roof itself, in the sun; seen from inside (plain) that is wood under the roof, or the street's sun and shade flicker over it
    vec3 e = sign(d) * max(abs(d), 1e-4), lo = (LOW[i] - q) / e, hi = (HIGH[i] - q) / e, a = min(lo, hi), b = max(lo, hi);
    float t0 = max(a.x, max(a.y, a.z)), t1 = min(b.x, min(b.y, b.z)); if (t1 < 0. || t0 > t1) continue;
    float glass = (t0 > 0. ? tramPane(q + e * t0) : 1.) * tramPane(q + e * t1);${street ? `
    vec3 h = q + e * (max(t0, 0.) + t1) * .5; float end = ${bodies.length > 1 ? 'i == 0 ? h.z - LOW[i].z : HIGH[i].z - h.z' : 'min(h.z - LOW[i].z, HIGH[i].z - h.z)'}; glass = 1. - (1. - glass) * smoothstep(0., .4, t1 - max(t0, 0.)) * smoothstep(0., .14, end);      // round edges: where the ray only cuts a corner of the box it passes` : ''}
    left *= glass;
  }
  return left;
}`;
// paint, glass and lamps of the tram: its own shade, and alpha 2 on the one vehicle the page's blend over time follows (`mover`; drive/smear.js). The blend knows one movement only: with all marked, a standing train took the movement of a tram behind it and showed ghosts
const TRAIN = false; // the Cascais train waits for the rails of `cais_platforms` and `santos`: over the simple city's painted lines it floats 20 cm
const OUT = []; // lines left out for now, for example ['15_west', '15_east']
export function without(lines, out) { // the same traffic without some lines: nobody waits for a tram that is not there
  if (out.length) { for (const n of out) delete lines.lines[n]; lines.follow = lines.follow.filter((f) => !out.includes(f[0]) && !out.includes(f[3])); lines.shared = lines.shared.map((z) => z.filter(([n]) => !out.includes(n))); }
  return lines;
}
const CAR = { at: [1.5, 0, -2], wide: .95 }; // the Mégane (drive/): three points along its middle from its own p, half its width
export const AIR = .25; // in the squares the walls stand this much farther out, or a visitor stands with the eyes in the paint
const PICTURES = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap'];
// yellow paint in the sun: in a shaded street the page opens its eye, and its film curve then turns bright yellow into cream (saturation .26, photos .9). So the paint takes half the sun and keeps its own hue; 0 for every other colour
const PAINT = 'float tramYellow(vec3 c) { return smoothstep(.4, .48, c.g / max(c.r, 1e-4)) * smoothstep(.55, .8, 1. - c.b / max(c.r, 1e-4)); }';
const dressed = new WeakSet(); // many parts share a material: only once each, a second time the lines it looks for are gone
export function dress(m, frame, toSun, kind) { // kind.plain: wood and cloth inside, not to be taken for the yellow paint
  if (dressed.has(m)) return; dressed.add(m); frame.marks ??= { value: 0 };
  const make = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => {
    make?.call(m, s, r);
    Object.assign(s.uniforms, { tramFrame: frame, tramToSun: { value: toSun }, tramMarks: frame.marks });
    const put = (from, to) => { if (!s.fragmentShader.includes(from)) return console.error('vehicles: the page\'s shader has changed: ' + from); s.fragmentShader = s.fragmentShader.replace(from, to); };
    const lights = THREE.ShaderChunk.lights_fragment_begin, was = 'sunShadow( directionalShadowMap[ 0 ]';
    if (lights.includes(was)) {
      put('void main() {', `uniform vec3 tramToSun;\n${sunFor(kind)}\n${PAINT}\nvoid main() {`);
      put('#include <lights_fragment_begin>', lights.replace(was, 'tramSun(((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xyz, tramToSun) * (1. - .5 * ' + (kind.plain ? '0.' : 'tramYellow(diffuseColor.rgb)') + ') * ' + was));
      if (!m.transparent && !kind.plain) put('#include <opaque_fragment>', '{ const vec3 W = vec3(.2126, .7152, .0722); outgoingLight = mix(outgoingLight, diffuseColor.rgb * dot(outgoingLight, W) / max(dot(diffuseColor.rgb, W), 1e-4), .75 * tramYellow(diffuseColor.rgb)); }\n#include <opaque_fragment>');
    }
    if (!m.transparent) { put('void main() {', 'uniform float tramMarks;\nvoid main() {'); put('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a = 2. * tramMarks;'); }
  };
  m.customProgramCacheKey = () => 'tram ' + kind.name + m.transparent + !!kind.plain;
}
// Rossio and the streets are painted after the vehicles, through their panes, and no tint holds them back. This draws nothing and only keeps them out, in a share of the picture's 4 samples per point: an even fade in four small steps. With whole points left out at random the pane showed a pattern of dots in motion
const veil = () => new THREE.ShaderMaterial({ transparent: true, colorWrite: false, alphaToCoverage: true, uniforms: { share: { value: 0 } }, vertexShader: 'void main() { gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float share; void main() { gl_FragColor = vec4(0., 0., 0., share); }' });
// lamp glasses keep their reflections (NOTES, "For whoever loads the cars"); for everything called glass the page does it
export const cure = (m) => { if (/lens/.test(m.name) && m.transparent) Object.assign(m, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, depthWrite: false }); };

// the shade on the street: a sheet that lies on the ground round the tram and only darkens. It is drawn after everything else (town.over), or Rossio and the streets would paint over it
function sheet(light, toSun, kind) {
  const CELLS = kind.cells;
  const g = new THREE.PlaneGeometry(CELLS * CELL, CELLS * CELL, CELLS, CELLS).rotateX(-Math.PI / 2), frame = { value: kind.bodies.map(() => new THREE.Matrix4()) }, map = () => light?.shadow.map?.depthTexture ?? light?.shadow.map?.texture ?? null;
  const mesh = new THREE.Mesh(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4,
    blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, // the walk keeps its light share in alpha
    uniforms: { tramFrame: frame, toSun: { value: toSun }, sunMap: { value: map() }, toMap: { value: light?.shadow.matrix ?? new THREE.Matrix4() } },
    vertexShader: 'varying vec3 w; void main() { vec4 p = modelMatrix * vec4(position, 1.); w = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    fragmentShader: `uniform mat4 toMap; uniform vec3 toSun; uniform sampler2D sunMap; varying vec3 w;
${sunFor(kind, !!kind.bits)}
${kind.bits ? `const vec3 MIN[3] = vec3[3](${kind.bits.map((b) => vec(b[0])).join()}), MAX[3] = vec3[3](${kind.bits.map((b) => vec(b[1])).join()});
float bitSun(vec3 w, vec3 to) { vec3 d = mat3(tramFrame[0]) * to, q = (tramFrame[0] * vec4(w, 1.)).xyz, e = sign(d) * max(abs(d), 1e-4); float left = 1.; for (int i = 0; i < 3; i++) { vec3 lo = (MIN[i] - q) / e, hi = (MAX[i] - q) / e, a = min(lo, hi), b = max(lo, hi); left *= 1. - smoothstep(0., .1, min(b.x, min(b.y, b.z)) - max(0., max(a.x, max(a.y, a.z)))); } return left; }` : ''}
bool tramNear(vec3 to) { // could any part of the sun be hidden here? One look at boxes 20 cm bigger spares most of the ground the 8 looks below
  for (int i = 0; i < BODIES; i++) { vec3 d = mat3(tramFrame[i]) * to, q = (tramFrame[i] * vec4(w, 1.)).xyz, e = sign(d) * max(abs(d), 1e-4), lo = (LOW[i] - ${kind.bits ? 'vec3(.34)' : '.2'} - q) / e, hi = (HIGH[i] + ${kind.bits ? 'vec3(.34)' : '.2'} - q) / e, a = min(lo, hi), b = max(lo, hi); if (min(b.x, min(b.y, b.z)) >= max(0., max(a.x, max(a.y, a.z)))) return true; }
  return false;
}
void main() {
  vec3 c = (toMap * vec4(w, 1.)).xyz, side = normalize(cross(toSun, vec3(0., 1., .01)));
  bool shaded = tramNear(toSun); float sun = shaded ? 0. : 1., houses = 0.;
  if (shaded) for (int i = 0; i < 8; i++) { float a = float(i) * 2.4, r = ${kind.bits ? '.010' : '.006'} * sqrt((float(i) + .5) / 8.); vec3 to = normalize(toSun + r * (cos(a) * side + sin(a) * vec3(0., 1., 0.))); sun += tramSun(w, to)${kind.bits ? ' * bitSun(w, to)' : ''} / 8.; }      // a sun with a breadth: sharp near the wheels, softer far off
  bool on = all(greaterThan(c.xy, vec2(.002))) && all(lessThan(c.xy, vec2(.998)));
  if (shaded) for (int i = 0; i < 4; i++) houses += on ? step(c.z - .0002, textureLod(sunMap, c.xy + (vec2(i & 1, i >> 1) - .5) * .0016, 0.).r) / 4. : .25;      // where a house already throws its shade there is no sun to take away
  float off = 9., wheel = 0.;
  for (int i = 0; i < BODIES; i++) {
    vec3 q = (tramFrame[i] * vec4(w, 1.)).xyz; vec2 mid = (LOW[i].xz + HIGH[i].xz) / 2., k = abs(q.xz - mid) - vec2(${kind.under[0].toFixed(2)}, ${kind.under[1] ? kind.under[1].toFixed(2) : '(HIGH[i].z - LOW[i].z) / 2.'}); off = min(off, length(max(k, 0.)) + min(max(k.x, k.y), 0.));
    ${kind.wheels ? 'wheel = 1. - smoothstep(0., .2, length(max(abs(vec2(abs(q.x) - .47, abs(q.z) - .99)) - vec2(.05, .08), 0.)));' : ''}
  }
  float under = 1. - smoothstep(-.5, .75, off); if (!shaded && under <= 0. && wheel <= 0.) discard;
  gl_FragColor = vec4(0., 0., 0., 1. - (1. - ${kind.under[2].toFixed(2)} * under) * (1. - .6 * wheel) * (1. - .68 * (1. - sun) * houses));
}`,
  }));
  mesh.frustumCulled = false;
  mesh.name = 'tram shade';
  return { mesh, frame, at: null, CELLS, sun: () => { mesh.material.uniforms.sunMap.value ??= map(); } }; // sun: made early, before the page has drawn its sun map
}

export async function addTrams(scene, kit) {
  const read = async (path) => { const r = await fetch(path); if (!r.ok) throw new Error(`${path}: ${r.status}`); return r.json(); };
  const lines = without(await read('/parts/vehicles/traffic.json'), OUT), run = traffic(lines), { tracks } = run;
  const how = { dress, cure, toLine, walls }, others = (await Promise.all([...(TRAIN ? [addTrain] : []), addFerry].map((add) => add(scene, kit, how).catch((e) => console.error('vehicles: one kind is left out', e))))).filter(Boolean); // the trams run also when the train or the ferry fails
  const { toSun } = kit, light = scene.children.find((o) => o.isDirectionalLight && o.intensity > 0), all = run.trams.map((t) => { const n = String(lines.lines[t.line].kind); return { t, n, kind: KINDS[n], T: () => tracks[t.line], car: null, d: Infinity, heights: new Map() }; });
  const pool = {}; for (const n in KINDS) pool[n] = { file: null, root: null, spare: [], shades: [], used: 0, where: new THREE.Box3(new THREE.Vector3().setScalar(9e3), new THREE.Vector3().setScalar(9e3)) }; // where: round the nearest one, tells the page how sharp the pictures must be (userData.where)
  let time = 0;

  // ---------- one tram out of the file: its own materials (own place, own signs, own brake lamps), shapes and pictures are shared
  function make(root, n) {
    const kind = KINDS[n], group = new THREE.Group(), body = root.clone(), frame = { value: kind.bodies.map(() => new THREE.Matrix4()) }, mine = new Map(), signs = {}, brakes = [], car = { group, frame, signs, brakes, mine, panes: [], veils: [], level: -1, doors: [], wheels: [], steer: [], parts: [] };
    group.rotation.order = 'YXZ'; group.visible = false; group.add(body); scene.add(group);
    car.levels = [0, 1, 2].map((i) => body.getObjectByName(`${kind.name}LOD${i}`));
    if (car.levels.some((o) => !o)) throw new Error(`${kind.name}: a level is missing`);
    body.traverse((o) => {
      if (o.userData.open_degrees && (n !== '28' || /door_[fr]r_/.test(o.name))) car.doors.push([o, o.userData.open_degrees * Math.PI / 180]);
      if ((kind.axles ? /^wheel_/ : /wheel_.*(front|rear)_\d$/).test(o.name)) { car.wheels.push(o); if (o.userData.steer_degrees) { o.rotation.order = 'YXZ'; car.steer.push(o); } }
      if (!o.isMesh) return;
      o.castShadow = false; o.receiveShadow = true; o.userData.where = pool[n].where;
      const was = o.material;
      if (!mine.has(was)) {
        const m = was.clone(); m.defines = { ...was.defines }; dress(m, frame, toSun, kind); mine.set(was, m);
        const [colour, strength] = kind.lit[m.name] ?? []; if (colour) { m.emissive.setRGB(...colour); m.emissiveIntensity = strength; }
        if (m.name === kind.brake[0]) brakes.push(m); if (m.name === kind.glass) car.glass = m; if (m.transparent && /glass/.test(m.name) && !/inside/.test(m.name)) car.panes.push([m, m.opacity, m.specularIntensity ?? 1]);
        if (/^sign_/.test(m.name)) { m.map = m.emissiveMap = m.map.clone(); signs[m.name] = m; }
      }
      o.material = mine.get(was);
    });
    car.levels.forEach((l, i) => { l.visible = false; car.parts.push(Object.fromEntries((kind.axles ? ['body2', 'bellows1', 'bellows2', 'bellows3'] : n === '28' ? ['body', 'pole_foot', 'pole', 'pole_rope'] : ['front', 'middle', 'rear', 'bogie_1', 'bogie_3', ...['front', 'rear'].flatMap((q) => [1, 2, 3].map((k) => `bellows_${q}${k}`))]).map((k) => [k, l.getObjectByName(`${k}_${i}`) ?? l.getObjectByName(`${kind.name}${k}_${i}`)]))); });
    if (!kind.glass) car.levels[0].traverse((o) => { if (o.isMesh && car.panes.some(([m]) => m === o.material)) car.veils.push(o); }); car.veils = car.veils.map((o) => { const q = new THREE.Mesh(o.geometry, veil()); q.renderOrder = 9; q.visible = false; o.add(q); return q; });
    if (n === '15') { body.position.z -= BOGIE; }
    if (n !== '28') for (const p of car.parts) for (const o of Object.values(p)) if (o) o.rotation.order = 'YXZ';
    return car;
  }
  const get = (n) => { const p = pool[n], kind = KINDS[n]; p.file ??= kind.load(kit, { dress: (root) => root.traverse((o) => { if (o.isMesh) { o.userData.where = p.where; cure(o.material); dress(o.material, { value: kind.bodies.map(() => new THREE.Matrix4()) }, toSun, kind); } }) }).then((root) => (p.root = root), (e) => { console.error('the tram did not load, next try in 15 s', e); setTimeout(() => (p.file = null), 15000); }); };
  // the good inside (kind.inside: its file, `hide`: what it replaces) is there once per kind: it comes when a vehicle stands at a stop near the eye, and moves into the one somebody rides. It stays there afterwards, so nothing changes behind the glass when they get off
  const rooms = {};
  function room(o) {
    const { car, kind, n } = o; if (!kind.inside) return;
    const r = (rooms[n] ??= { file: null, parts: null, car: null, frame: { value: kind.bodies.map(() => new THREE.Matrix4()), marks: { get value() { return rooms[n].car?.frame.marks.value ?? 0; } } } }); // marks: moves with the vehicle it is in, or signs and cloth smear while it drives
    r.file ??= kind.inside(kit, { dress: (root) => root.traverse((q) => { if (q.isMesh) { q.castShadow = false; q.receiveShadow = true; q.userData.where = pool[n].where; cure(q.material); if (q.material.name === 'sign_next') r.say = display(q.material); if (kind.soft && q.material.aoMap) q.material.aoMapIntensity = kind.soft; if (q.material.name === 'lamp_inside') { q.material.emissive.setRGB(1, .95, .86); q.material.emissiveIntensity = 1; } /* seen from the seat they are white, from the street warm */ dress(q.material, r.frame, toSun, { ...kind, plain: true }); } }) }).then((root) => { root.traverse((q) => { if (q.material?.transparent) Object.assign(q.material, { ...(q.material.blending === THREE.NormalBlending && { blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor }), blendSrcAlpha: q.material.name === 'note' ? THREE.OneFactor : THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor }); }); /* the page's blend reads the alpha: panes keep the mark of what is behind them, a paper on a pane adds its own 1 and so moves with the vehicle (1.05 to 3.5) */ r.parts = [...(root.children.length === 1 && !root.children[0].isMesh && /^Scene$|^$/.test(root.children[0].name) ? root.children[0] : root).children]; }, (e) => { console.error('the inside did not load, next try in 15 s', e); setTimeout(() => (r.file = null), 15000); });
    if (r.parts && ride.on === o) r.say?.(ride.next());
    if (!r.parts || ride.on !== o || r.car === car) return;
    const show = (c, on) => { for (const name of kind.hide) { const q = c.levels[0].getObjectByName(name); if (q) q.visible = on; } };
    if (r.car) show(r.car, true); show(car, false); r.car = car; r.frame.value = car.frame.value;
    for (const q of r.parts) { const home = /_0$/.test(q.name) ? car.levels[0].getObjectByName(q.name) : null; /* only the vehicle's own parts end so: a shape inside the hidden old inside is called `inside` too */ if (home && !q.isMesh) { q.position.set(0, 0, 0); q.quaternion.identity(); } (home && !q.isMesh ? home : car.parts[0].body ?? car.levels[0]).add(q); } // a node named like one of the vehicle hangs on that one (a door leaf), the rest on the body
  }
  // the page swaps the pictures of the file's own materials for sharper or smaller ones and throws the old ones away: the trams' materials follow
  const follow = (car) => { for (const [was, m] of car.mine) for (const k of PICTURES) if (was[k] && was[k].source !== m[k]?.source) {
    if (m !== car.signs[m.name]) m[k] = was[k];
    else if (k === 'map') { const c = was.map.clone(); c.offset = m.map.offset; m.map.dispose(); m.map = m.emissiveMap = c; }
  } };

  // ---------- heights along a line, one a metre, read from the ground while a tram comes near; a place that opens there brings a new floor, so they are asked again
  function height(o, s) {
    const T = o.T(), i = Math.floor(s); let z = 0;
    for (let j = i - 2; j <= i + 3; j++) {
      let h = o.heights.get(j);
      if (!h || time - h.at > 3) { const [x, y] = T.at(j), beside = o.heights.get(j - 1) ?? o.heights.get(j + 1), g = kit.ground(x, y, beside ? beside.z + 1.2 : Infinity) ?? kit.ground(x, y); if (!g) return null; o.heights.set(j, h = { z: g.z, at: time }); }
      z += h.z * (3 - Math.abs(s - j)) / 9;
    }
    if (o.heights.size > 60) for (const j of o.heights.keys()) if (Math.abs(j - s) > 20) o.heights.delete(j);
    return z + .006;
  }
  const v3 = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0), floor = new Map(), yaw = (u) => Math.atan2(-u[0], u[1]), turn = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  const heading = (a, b) => { const l = Math.hypot(a[0] - b[0], a[1] - b[1]); return [(a[0] - b[0]) / l, (a[1] - b[1]) / l]; };
  function pose(o, level) {
    const { t, car, kind } = o; if (!(kind.axles ? poseBus : o.n === '28' ? poseSmall : poseBig)(o, car.parts[level])) return false;
    for (const w of car.wheels) w.rotation.x = -(t.went / kind.wheel) % (2 * Math.PI);
    for (const [door, open] of car.doors) door.rotation.y = open * t.doors;
    for (const m of car.brakes) m.emissiveIntensity = kind.brake[t.brakes ? 1 : 2];
    return true;
  }
  function poseSmall(o, k) {
    const { t, car } = o, T = o.T(), a = T.at(t.s + AXLE), b = T.at(t.s - AXLE), za = height(o, t.s + AXLE), zb = height(o, t.s - AXLE);
    if (za === null || zb === null) return false;
    const u = o.u = heading(a, b), { group } = car;
    o.p = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; o.z = (za + zb) / 2; o.climb = (za - zb) / (2 * AXLE); o.parts = [[o.p, u, [-SIZES[28].back, SIZES[28].front, 1.25]]];
    group.position.set(o.p[0], o.z, -o.p[1]); group.rotation.set(Math.atan2(za - zb, 2 * AXLE), yaw(u), 0); group.updateMatrixWorld(true);
    for (const m of car.frame.value) m.copy(group.matrixWorld).invert();
    car.signs.sign_front.map.offset.y = T.front / 8; car.signs.sign_rear.map.offset.y = T.rear / 8;
    // the pole trails: its tip lies under the wire, which hangs over the middle of the track
    if (!k.pole) return true;
    const tip = T.at(t.s - POLE.tip), side = (tip[0] - o.p[0]) * u[1] - (tip[1] - o.p[1]) * u[0];
    k.pole_foot.rotation.y = Math.atan2(side, POLE.tip - POLE.foot); k.pole.rotation.x = -Math.asin((WIRE - POLE.high) / POLE.long);
    k.body.updateWorldMatrix(false, true);
    const d = k.body.worldToLocal(k.pole.localToWorld(v3.set(0, -.05, 3.65))).sub(k.pole_rope.position); k.pole_rope.scale.y = d.length(); k.pole_rope.quaternion.setFromUnitVectors(up, d.normalize());
    return true;
  }
  // a bus: two axles of the front body on the line, the front wheels turn into the bend; behind the joint the last axle follows the line
  function poseBus(o, k) {
    const { t, car, kind } = o, T = o.T(), [f, m, e] = kind.axles, a = T.at(t.s + f), b = T.at(t.s + m), za = height(o, t.s + f), zb = height(o, t.s + m), { group } = car;
    if (za === null || zb === null) return false;
    const u = o.u = heading(a, b), tilt = Math.atan2(za - zb, f - m), own = yaw(u), box = SIZES[o.n];
    const p = o.p = [a[0] - u[0] * f, a[1] - u[1] * f]; o.z = za - f * Math.tan(tilt); o.climb = Math.tan(tilt);
    group.position.set(p[0], o.z, -p[1]); group.rotation.set(tilt, own, 0); o.parts = [[p, u, [kind.joint ?? -box.back, box.front, 1.3]]];
    const steer = Math.max(-.7, Math.min(.7, turn(yaw(heading(T.at(t.s + f + .4), T.at(t.s + f - .4))) - own))); for (const w of car.steer) w.rotation.y = steer;
    if (k.body2) {
      const J = [p[0] + u[0] * kind.joint, p[1] + u[1] * kind.joint], long = kind.joint - e; let near = -kind.joint, far = near + 2 * long;
      for (let i = 0; i < 24; i++) { const d = (near + far) / 2, q = T.at(t.s - d); Math.hypot(q[0] - J[0], q[1] - J[1]) < long ? (near = d) : (far = d); }
      const ze = height(o, t.s - near); if (ze === null) return false;
      const v = heading(J, T.at(t.s - near)), bend = turn(yaw(v) - own), zJ = o.z + kind.joint * Math.tan(tilt), lean = Math.atan2(zJ - ze, long) - tilt;
      k.body2.rotation.set(lean, bend, 0); for (let i = 1; i <= 3; i++) k[`bellows${i}`]?.rotation.set(lean * i / 4, bend * i / 4, 0);
      o.parts.push([J, v, [-box.back - kind.joint, 0, 1.3]]);
    }
    const row = kind.row(t.line, t.s) / 8; for (const n in car.signs) car.signs[n].map.offset.y = row;
    group.updateMatrixWorld(true); [group, k.body2].forEach((q, i) => q && car.frame.value[i].copy(q.matrixWorld).invert());
    return true;
  }
  // three bodies: the short middle one lies on its bogie, the long ones hang between a joint and their own bogie (NOTES, follow())
  function poseBig(o, k) {
    const { t, car } = o, T = o.T(), dir = (s) => heading(T.at(s + .95), T.at(s - .95)), z = [t.s, t.s + BOGIE, t.s - BOGIE].map((s) => height(o, s));
    if (z.includes(null)) return false;
    const p = o.p = T.at(t.s), u = o.u = dir(t.s), { group } = car, tilt = Math.atan2(z[1] - z[2], 2 * BOGIE), own = yaw(u); o.z = z[0]; o.climb = Math.tan(tilt);
    group.position.set(p[0], z[0], -p[1]); group.rotation.set(tilt, own, 0); o.parts = [[p, u, [-JOINT, JOINT, 1.25]]];
    for (const [name, d, bogie] of [['front', 1, 'bogie_1'], ['rear', -1, 'bogie_3']]) {
      const J = [p[0] + u[0] * d * JOINT, p[1] + u[1] * d * JOINT]; let a = JOINT, b = 14;
      for (let i = 0; i < 24; i++) { const m = (a + b) / 2, q = T.at(t.s + d * m); Math.hypot(q[0] - J[0], q[1] - J[1]) < BOGIE - JOINT ? (a = m) : (b = m); }
      const v = d > 0 ? heading(T.at(t.s + a), J) : heading(J, T.at(t.s - a)), bend = turn(yaw(v) - own), zJ = z[0] + d * JOINT * Math.tan(tilt), lean = Math.atan2(d * (z[d > 0 ? 1 : 2] - zJ), BOGIE - JOINT) - tilt;
      k[name].rotation.set(lean, bend, 0); if (k[bogie]) k[bogie].rotation.y = turn(yaw(dir(t.s + d * a)) - yaw(v));
      for (let i = 1; i <= 3; i++) k[`bellows_${name}${i}`]?.rotation.set(lean * i / 4, bend * i / 4, 0);
      o.parts.push([J, v, d > 0 ? [0, 10.05, 1.25] : [-10.05, 0, 1.25]]);
    }
    car.signs.sign_front.map.offset.y = T.front / 8;      // the file shows Pç. Figueira, one strip up is Algés
    group.updateMatrixWorld(true); ['front', 'middle', 'rear'].forEach((n, i) => car.frame.value[i].copy(k[n].matrixWorld).invert());
    return true;
  }
  function lay(o, q) { const { CELLS } = q; // the sheet lies on fixed places of the ground, half a metre apart, so that few heights are asked while the tram moves
    const lean = toSun.y > .05 ? 1.7 / toSun.y : 0, X = Math.round((o.p[0] - toSun.x * lean) / CELL), Y = Math.round((o.p[1] + toSun.z * lean) / CELL), key = `${X},${Y}`;
    q.frame.value = o.car.frame.value; q.sun();
    if (q.at === key && time - q.seen < 3) return;
    q.at = key; q.seen = time; let left = 160; // so many heights in one picture, the rest in the next ones: 4000 at once stop the picture
    if (floor.size > 20000) floor.clear();
    const z = (i, j) => { // what is not a street there (a wall, a drop) counts as the plane the tram stands on
      const n = i * 1e5 + j, plane = o.z + o.climb * ((i * CELL - o.p[0]) * o.u[0] + (j * CELL - o.p[1]) * o.u[1]); let v = floor.get(n);
      if ((!v || time - v.at > 12) && left > 0) { left--; floor.set(n, v = { z: kit.ground(i * CELL, j * CELL, plane + 1)?.z ?? -99, at: time + (Math.abs(i * 7 + j * 3) % 40) / 10 }); }
      if (!v) q.at = null;
      return !v || Math.abs(v.z - plane) > .9 ? plane : v.z;
    };
    const P = q.mesh.geometry.attributes.position, h = CELLS / 2;
    for (let r = 0, n = 0; r <= CELLS; r++) for (let c = 0; c <= CELLS; c++, n++) { const i = X + c - h, j = Y + h - r; P.setY(n, Math.max(z(i, j), z(i - 1, j), z(i + 1, j), z(i, j - 1), z(i, j + 1)) + .012); } // the highest next to it: over a kerb the sheet does not dip under the pavement
    P.needsUpdate = true; q.mesh.position.set(X * CELL, 0, -Y * CELL); q.mesh.updateMatrixWorld();
  }

  // The page asks `moving` in every picture, also while it rests and does not call update(): the traffic goes on in both, or nobody at a stop would ever see a tram come
  const eyeWas = new THREE.Vector3(0, 1e4, 0); let clock = performance.now(), hear = null;
  let asked = false; // the page asks `mover` first in a picture and calls update() after it, just before it draws: until then nothing moves on and the mark stays, or the blend follows nobody and every text on a bus shows twice
  function tick(own) {
    if ((ride.on || asked) && !own) return; // somebody rides: only their own step moves the time, once in a picture and before the eye is set, or the vehicle shakes round them. While the menu is open there is no step and all stands still
    const now = performance.now(), dt = Math.min((now - clock) / 1000, own ? .1 : .5); clock = now; time += dt;
    const { car, paused } = globalThis.walk ?? {}, you = ride.on || paused || car?.inside ? [] : [[eyeWas.x, -eyeWas.z]]; // who drives: the car counts, not the camera behind it
    if (car?.car?.p) { const { p } = car.car, h = car.car.heading(); for (const f of CAR.at) you.push([p[0] + f * Math.cos(h), p[1] + f * Math.sin(h), CAR.wide]); } // also when it stands somewhere, left alone
    for (let left = dt; left > 1e-6; left -= .05) run.step(Math.min(left, .05), you);
    for (const o of others) o.tick(dt);
    if (hear) hear.step?.(all, eyeWas); else if (globalThis.walk && !paused) { hear = {}; Promise.all([import('./tram28.js'), import('/menu/sounds.js')]).then(([m, s]) => { if (hear) hear = m.tramSound(s.ears, s.bell); }, (e) => console.error('the trams make no sound', e)); } // only once somebody stands in the street
  }
  const view = new THREE.Frustum(), lens = new THREE.Matrix4(), ball = new THREE.Sphere(new THREE.Vector3(), 13);
  const seen = (x, y, z) => { const cam = globalThis.city?.town?.camera; if (!cam) return true; view.setFromProjectionMatrix(lens.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); ball.center.set(x, z + 1.5, -y); return view.intersectsSphere(ball); };
  const over = (o) => { const T = globalThis.city?.town, home = T ? (T.over ??= new THREE.Scene()) : scene; if (o.parent !== home) home.add(o); };
  // the shade's shader, one per kind, is made before a vehicle is near: made in view it stopped the picture for up to 317 ms. In the scene and the sort of picture it is drawn in, or it counts as another shader. Until it is ready there is no shade (dark)
  const { renderer } = kit, like = renderer && new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
  Promise.all(Object.entries(pool).map(async ([n, p]) => {
    const { mesh } = p.shades[0] = sheet(light, toSun, KINDS[n]); mesh.visible = false; over(mesh);
    if (renderer) { const was = renderer.getRenderTarget(); let made; try { renderer.setRenderTarget(like); made = renderer.compileAsync(mesh, new THREE.PerspectiveCamera(), mesh.parent); } finally { renderer.setRenderTarget(was); } await made; }
  }).map((made, i) => made.catch((e) => console.error('the shade was not prepared', e)).then(() => { Object.values(pool)[i].dark = true; }))).then(() => like?.dispose());
  const within = (o, x, y, m) => o.parts.some(([p, u, [back, front, side]]) => { const f = (x - p[0]) * u[0] + (y - p[1]) * u[1], l = (y - p[1]) * u[0] - (x - p[0]) * u[1]; return f > back - m && f < front + m && Math.abs(l) < side + m; });
  const shown = () => all.filter((o) => o.car && o.car.group.visible);
  const ride = riding({ all, run, tick: () => tick(true), pose: (o) => pose(o, o.car.level), ready: (o) => { const ok = height(o, o.t.s + SIZES[o.n].front + 4) !== null; if (!ok) clock = performance.now(); return ok; } });
  let board = null, marked = null; const mark = (f) => { if (marked) marked.marks.value = 0; marked = f; if (f) f.marks.value = 1; };
  return {
    run, trams: all, others, // for tests
    ride,
    ground: () => null,
    walls: [],
    posts: [],
    solid: (x, y, r) => [...others.flatMap((o) => o.solid(x, y, r)), ...all.flatMap((o) => (o.p && !o.out && o.d < 60 && Math.hypot(x - o.p[0], y - o.p[1]) < 14 + r ? o.parts.flatMap(([p, u, [back, front, side]]) => { const f = (x - p[0]) * u[0] + (y - p[1]) * u[1], l = (y - p[1]) * u[0] - (x - p[0]) * u[1], off = Math.hypot(Math.max(0, back - f, f - front), Math.max(0, Math.abs(l) - side)), box = [back, front, side], all = () => walls(p, u, box, o.z - 1, o.z + 4, o.t.v); /* the air is round at the corners: square, they caught on a corner that is not there */ return r < .1 ? (off <= r + Math.min(AIR, o.gap - .0501) ? all() : []) : off ? all().filter((w) => toLine(x, y, w) <= r) : []; }) : []))], // somebody inside is let out; in the squares app/around.js feels with points (r .05), lets you come within 5 cm of any wall, and a point inside is in the wall
    get coming() { return Object.values(pool).some((p) => p.file && !p.root); }, // for the loading page (app/places.js, opening)
    get moving() { tick(); return others.map((o) => o.moving(seen)).includes(true) || all.some((o) => { const { t, kind } = o; if (!(t.v > 0 || (t.doors > 0 && t.doors < 1)) || !pool[o.n].root) return false; const [x, y] = o.T().at(t.s); return Math.hypot(x - eyeWas.x, y + eyeWas.z) < kind.levels[2] && seen(x, y, o.z ?? eyeWas.y - 1.6); }); },
    get mover() { asked = false; tick(); asked = true; let best = null; for (const o of shown()) if (o.t.v > 0 && o.d < (best?.d ?? 90)) best = o; if (best) pose(best, best.car.level); const m = others.map((o) => o.mover).filter(Boolean).sort((a, b) => a.d - b.d)[0]; const of = m && !(best?.d <= m.d) ? m : best && { frame: best.car.frame, matrix: best.car.group.matrixWorld }; mark(of?.frame); return of?.matrix ?? null; }, // the nearest one that moves, for the page's blend over time
    update(eye) {
      board ??= addBoard(globalThis.walk, ride); eyeWas.copy(eye); tick(); if (!asked) mark(null); asked = false; // app/enter.js may come after the place. Not asked: somebody drives, and the car is what the blend follows
      const land = globalThis.walk?.paused && globalThis.walk.goal; // behind the menu and the loading page: what drives where the visitor will land is made ready there, not in the first seconds of the walk
      for (const n in pool) { pool[n].used = 0; pool[n].near = Infinity; }
      for (const o of all) {
        const p = pool[o.n], { t, kind } = o, T = o.T(), [x, y] = T.at(t.s); let d = Math.hypot(x - eye.x, y + eye.z, eye.y - (o.z ?? eye.y));
        if ((o.n === '15' || o.n === 'b18') && d < LOAD) for (const k of o.n === '15' ? [-BOGIE, BOGIE] : [-6, 6]) { const [a, b] = T.at(t.s + k); d = Math.min(d, Math.hypot(a - eye.x, b + eye.z, eye.y - (o.z ?? eye.y))); }
        o.d = d; const level = kind.levels.findIndex((m) => d < m);
        if (d < LOAD || land && Math.hypot(x - land.x, y - land.y) < LOAD) get(o.n);
        if (level < 0 || !p.root) { o.out = false; if (o.car) { o.car.group.visible = false; p.spare.push(o.car); o.car = null; } if (d > LOAD) { o.p = null; o.heights.clear(); } continue; }
        o.car ??= p.spare.pop() ?? make(p.root, o.n);
        const { car } = o;
        if (level !== car.level) { car.level = level; car.levels.forEach((l, i) => (l.visible = i === level)); }
        if (board && (ride.on === o || (d < 40 && o.t.stands > 0))) room(o);
        if (car.glass) car.glass.opacity = ride.on === o ? .12 : 1; // from outside tinted and mirroring, from the seat a grey veil over the whole view
        car.group.visible = pose(o, level); follow(car);
        o.gap = o.p && o.parts ? Math.min(...o.parts.map(([p, u, [back, front, side]]) => { const f = (eye.x - p[0]) * u[0] + (-eye.z - p[1]) * u[1], l = (-eye.z - p[1]) * u[0] - (eye.x - p[0]) * u[1]; return Math.max(f - front, back - f, Math.abs(l) - side); })) : AIR; // metres from the eye to its paint: the air round it ends just before who stands closer, or step() feels walls on every side and lets them in; .0501, no more, or who keeps pushing gains a little with every step
        if (!level) { // close up one sees nothing but window: from 3 m to 1 m it mirrors more and more, or who stands beside it seems to sit inside (shots/309)
          const n = ride.on === o ? 0 : Math.max(0, Math.min(1, (3 - o.gap) / 2)); for (const [m, clear, mirror] of car.panes) { m.ior = 1.5 + (m === car.glass ? .8 : .3) * n; m.specularIntensity = mirror + (1 - mirror) * n; if (m !== car.glass) m.opacity = clear + (.88 - clear) * n; }
          for (const q of car.veils) { q.visible = n > 0; q.material.uniforms.share.value = n; }
        }
        o.out = o.p && !globalThis.walk?.car?.inside && Math.abs(eye.y - o.z) < 4 && within(o, eye.x, -eye.z, o.out ? .4 : -.02); // somebody inside it: it lets them through until they are clear of it, or they are held until it drives off. Not who drives: their camera may be inside while the car is not
        if (!(p.near < d)) { p.near = d; if (o.p) p.where.setFromCenterAndSize(v3.set(o.p[0], o.z + 1.5, -o.p[1]), ball.center.set(3, 3, 3)); }
        if (d < SHADE && car.group.visible && p.dark) { const q = (p.shades[p.used] ??= sheet(light, toSun, kind)); p.used++; over(q.mesh); q.mesh.visible = true; lay(o, q); }
      }
      for (const n in pool) pool[n].shades.forEach((q, i) => { if (i >= pool[n].used) q.mesh.visible = false; });
      for (const o of others) o.update(eye, over);
      return false;
    },
    dispose() {
      board?.dispose(); hear?.dispose?.(); hear = null;
      for (const o of others) o.dispose();
      for (const c of [...all.map((o) => o.car).filter(Boolean), ...Object.values(pool).flatMap((p) => p.spare)]) { c.group.traverse((o) => o.isMesh && o.material.dispose()); for (const m of Object.values(c.signs)) m.map.dispose(); c.group.removeFromParent(); }
      for (const q of Object.values(pool).flatMap((p) => p.shades)) { q.mesh.removeFromParent(); q.mesh.geometry.dispose(); q.mesh.material.dispose(); }
    },
  };
}
