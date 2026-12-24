// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The shared boats of every marina and quay.   const boats = await addBoats(kit, berths);  scene.add(boats.group);  every frame boats.update(eye, seconds);  at the end boats.dispose()
//   berths: [x, y, z, turn, length, width, 'dock' | 'yard', end]   project metres; z water level or top of the cradle; the bow points to (-sin turn, cos turn); end: 1 when the pontoon is at the bow, -1 at the stern, 2 along the left side, 0 no ropes. A ninth value names a kind.
//   boats.glb: seven kinds, each whole, middle and thin; one draw for each kind and level in view; the river's mirror gets light copies of the nearest dozen. Colours and loose gear differ per boat (attribute _LOOK, build.py).
import * as THREE from 'three';
const KINDS = { sail_11: [11, 3.6, .96], sail_8: [8, 2.75, .59], cabin: [7.4, 2.75, .71], covered: [6.4, 2.45, .65], open: [4.8, 1.85, .44], tagus: [14, 4.2, .62], rib: [4.9, 2.05, .29] }, LEVELS = ['whole', 'middle', 'thin'], WHOLE = 8, NEAR = 32, MIDDLE = 75, MANY = 60, MIRROR = 12, RIVER = -10;      // at most 8 whole boats, and none beyond 32 m; the nearest 60 at most are more than thin
const hex = (...c) => c.map(h => new THREE.Color(h)), P = {      // photos riverside 1940, 2008, 2208 of Doca de Belem: most hulls white, sail covers blue, sand and a few red
  white: hex('#e4e3dc', '#dedbd0', '#e8e8e4', '#dbd6c6'), dark: hex('#141c33', '#1d2a4a', '#123a33', '#5d1a1c', '#2c3036', '#7f9bb0', '#cfc6a6'), cloth: hex('#1b3a86', '#16265a', '#2350a0', '#c9b48a', '#d8cbb0', '#7d2320', '#1f4a39', '#8d9196', '#2a2d33'),
  trim: hex('#1c3270', '#8c1d1f', '#20242c', '#1f5a4c', '#a58a4a', '#5e6f86'), furl: hex('#e6e1d3', '#1b2b5c', '#ddd6c4', '#15203f', '#ece9e0', '#7b2422'), foul: hex('#1a2130', '#5a1f1a', '#1c3a30', '#20304f'), varnish: hex('#16110e', '#1d1712'), band: hex('#b9341f', '#2f6f9e', '#d6b24a'), sail: hex('#6d2f1c', '#8a4a26'), tube: hex('#8f8c80', '#3a3d42', '#b7b1a0', '#5d6167', '#a8531f') };
const GEAR = { hood: 1, bow: 2, stern: 3, flag: 4, buoy: 5, engine: 6, awning: 7, tent: 8, side: 9, sun: 10 }, MOVES = 1 << 11;
function dice(seed) { let a = seed >>> 0; return () => { a = a + 0x6d2b79f5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const pick = (r, list) => list[Math.floor(r() * list.length)];

/** Which boat lies at each berth: kind, size, colours, gear. Length and width of the berth are the most a boat may have, engine and rudder included; a shorter one lies at the jetty's end. The same list gives the same boats every time; neighbours never look alike. */
const faded = (c, k) => { const t = Math.min(.7, .3 * c.r + .6 * c.g + .1 * c.b + .12); return c.clone().lerp(new THREE.Color(t, t * .98, t * .94), k); };      // years of sun
export function choose(berths) {
  const out = []; let old = 0;
  berths.forEach(([x, y, z, turn, length, width, where = 'dock', end = 0, kind], i) => {
    const r = dice(Math.round(x * 97) * 31 + Math.round(y * 89) + i * 7919), beside = out.filter(o => Math.hypot(o.x - x, o.y - y) < 7.5); let b; if (where === 'dock' && !kind && r() < .09) return;      // some berths are empty
    const age = kind === 'tagus' ? .4 : r() < .12 ? .8 + .2 * r() : .12 + .4 * r();      // one in eight has been left alone for years
    for (let go = 0; go < 24; go++) {
      const q = r(), k = kind ?? (length > 12.6 && old < 1 && where === 'dock' && r() < .3 ? 'tagus' : length >= 9.6 ? (q < .74 ? 'sail_11' : q < .93 ? 'sail_8' : 'cabin') : length >= 7.8 ? (q < .7 ? 'sail_8' : q < .85 ? 'cabin' : 'covered') : length >= 7.2 ? (q < .4 ? 'cabin' : q < .75 ? 'sail_8' : q < .9 ? 'covered' : 'rib') : q < .4 ? 'covered' : q < .62 ? 'cabin' : q < .78 ? 'open' : 'rib'), wood = k === 'tagus';
      const white = !wood && r() < (k === 'covered' ? .65 : .9), hull = wood ? pick(r, P.varnish) : k === 'rib' ? pick(r, P.tube) : pick(r, white ? P.white : P.dark), cover = pick(r, P.cloth), trim = wood ? pick(r, P.band) : white ? pick(r, P.trim) : P.white[0], furl = wood ? pick(r, P.sail) : r() < .3 && k !== 'covered' ? cover : pick(r, P.furl), foul = pick(r, P.foul), tent = k === 'sail_8' && r() < .22;
      let gear = 0; const on = (g, yes) => { if (yes) gear |= 1 << GEAR[g]; }; const kept = age < .7; on('hood', kept && !tent && r() < (k === 'sail_11' ? .8 : .35)); on('flag', kept && r() < .28); on('buoy', r() < .5); on('engine', r() < .6); on('awning', kept && r() < .22); on('tent', tent); on('sun', r() < .08); on('side', end === 2); on('bow', where === 'dock' && end === 1); on('stern', where === 'dock' && end < 0);
      const [L, B, aft] = KINDS[k], sy = Math.min(1.12, length / (L + aft)) * (1 - .20 * r()), sx = Math.min(1.1, width / B, sy * 1.08) * (1 - .04 * r()), half = L * sy / 2, side = end === 2 ? (width - B * sx) / 2 : 0, at = end === 1 ? length / 2 - half : end < 0 ? half + aft * sy - length / 2 : aft * sy / 2;      // at: middle of the boat along its bow, from the middle of the berth
      b = { berth: i, x: x - at * Math.sin(turn) - side * Math.cos(turn), y: y + at * Math.cos(turn) - side * Math.sin(turn), z, turn, kind: k, scale: [sx, sy, sy ** .6 * (.96 + .08 * r())], age, mast: wood ? 1 : .86 + .26 * r(), hull, cover, trim, furl, foul, gear, paint: [faded(hull, .22 * age), faded(cover, .65 * age), faded(trim, .5 * age), faded(furl, .4 * age), foul], rocks: where === 'dock', phase: r() * 6.28, slow: .8 + .45 * r() };
      if (!beside.some(o => o.kind === k && (o.hull === hull && o.cover === cover || o.cover === cover && o.trim === trim))) break;
    }
    if (b.kind === 'tagus') old++; out.push(b);
  });
  return out;
}
const below = c => c.isPerspectiveCamera && c.matrixWorld.elements[13] < RIVER;      // the camera of the river's mirror picture (parts/river/water.js, reflect)
/** Level of every boat seen from eye: the nearest eight whole, then middle, then thin. */
export function levels(boats, eye) {
  const d = boats.map((b, i) => [Math.hypot(b.x - eye.x, b.y - eye.y), i]).sort((a, b) => a[0] - b[0]), out = new Uint8Array(boats.length); d.forEach(([m, i], n) => { out[i] = n < WHOLE && m < NEAR ? 0 : n < MANY && m < MIDDLE ? 1 : 2; }); return out;
}
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(0, 0, 0, 'YXZ'), S = new THREE.Vector3(), T = new THREE.Vector3();
/** Place of a boat at a time: it rolls about a degree and lifts a little, each in its own time. */
export function place(b, seconds = 0) {
  const s = b.rocks ? seconds * b.slow : 0, n = b.rocks ? b.kind === 'open' || b.kind === 'covered' ? 1.5 : 1 : 0; E.set(n * .004 * Math.sin(.9 * s + 2 * b.phase), b.turn + n * .004 * Math.sin(.31 * s + b.phase), n * (.011 * Math.sin(1.15 * s + b.phase) + .006 * Math.sin(1.9 * s + 3 * b.phase)));
  return M.compose(T.set(b.x, b.z + n * .018 * Math.sin(.8 * s + 1.7 * b.phase), -b.y), Q.setFromEuler(E), S.set(b.scale[0], b.scale[1], b.scale[2]));
}
// A graphics card takes 16 inputs per corner and the page needs some itself: five colours, age, mast and gear travel in two. A colour is one number, 8 bits each of the square roots.
const INPUT = `attribute vec4 _look, aPaint, aRest;      // aPaint: hull, cover, trim, furl; aRest: foul, age, mast, gear
vec3 tint(float v) { vec3 c = mod(floor(vec3(v / 65536., v / 256., v)), 256.) / 255.; return c * c; }
`, pack = c => [c.r, c.g, c.b].reduce((v, x) => v * 256 + Math.round(255 * Math.sqrt(Math.min(1, Math.max(0, x)))), 0);
const HIDE = 'if (g_ > 0 && ((int(aRest.w + .5) >> g_) & 1) == 0) transformed = vec3(0., -.2, 0.); if (transformed.y > 3.) transformed.y = 3. + (transformed.y - 3.) * aRest.z;';      // gear this boat has not; masts of different heights
/* grime: also in look.py (grime), change both. y: along the boat, h: above the water, hull: 1 on the hull */
const GRIME = `vec3 grime(vec3 c, float y, float h, float hull, float metal, float age) {
  float a = .5 + .5 * sin(7.3 * y + 2.1 * sin(3.7 * y)), b = .5 + .5 * sin(11. * y + 4. * sin(2.3 * y)) * sin(17.7 * y + 1.);
  float line = hull * exp(-max(h - .05, 0.) / (.05 + .20 * age * (.5 + a))) * (.35 + .65 * age), streak = hull * age * .5 * pow(b, 6.);
  return c * mix(vec3(1.), vec3(.40, .39, .25), line) * (1. - streak * .5) * mix(vec3(1.), vec3(.74, .72, .64), (1. - metal) * age * (.6 + .4 * a)); }
`;
function paint(m) {      // colours, roughness and gear per boat; hulls are washed: without the dark tide mark of parts/river/water.js
  const make = m.onBeforeCompile, whole = THREE.ShaderChunk.opaque_fragment, at = whole.lastIndexOf('#ifdef OPAQUE'); m.customProgramCacheKey = () => 'boats 6'; m.vertexColors = true;
  m.onBeforeCompile = (s, r) => {
    make?.call(m, s, r); s.vertexShader = INPUT + `varying float vMoves; varying vec3 vPaint; varying vec4 vBoat; varying vec2 vLook;\n` + s.vertexShader
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        { int p_ = int(_look.x * 8. + .5), g_ = int(_look.w * 16. + .5); vPaint = p_ == 0 ? vec3(1.) : tint(p_ == 1 ? aPaint.x : p_ == 2 ? aPaint.y : p_ == 3 ? aPaint.z : p_ == 4 ? aPaint.w : aRest.x); vLook = _look.yz; vMoves = step(${MOVES}., aRest.w); vBoat = vec4(-position.z, position.y, p_ == 1 ? 1. : 0., aRest.y); ${HIDE} }`);
    s.fragmentShader = 'varying float vMoves; varying vec3 vPaint; varying vec4 vBoat; varying vec2 vLook;\n' + GRIME + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb = grime(diffuseColor.rgb * vPaint, vBoat.x, vBoat.y, vBoat.z, vLook.y, vBoat.w);').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vLook.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vLook.y;'); s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', `${at >= 0 ? whole.slice(at) : '#include <opaque_fragment>'}
      if (vMoves > .5) gl_FragColor.a = 32.;`);      // "this moves by itself" for the page's blend over time, as the river's mark (above 3.5, also where only one of four samples is a stay); without it masts leave ghosts. Never in the river's mirror: it takes alpha as cover, up to 1, and the water turns black
  };
  m.needsUpdate = true; return m;
}
function shade() {      // the shadow leaves out the same gear
  const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); d.customProgramCacheKey = () => 'boats shadow 3';
  d.onBeforeCompile = s => { s.vertexShader = INPUT + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\n { int g_ = int(_look.w * 16. + .5); ${HIDE} }`); }; return d;
}
export async function addBoats(kit, berths) {
  const glb = await kit.load('boats/boats.glb'), boats = choose(berths), group = new THREE.Group(), shape = {}, sets = {}, shadow = shade(); group.name = 'boats'; let material;
  glb.updateMatrixWorld(true); glb.traverse(o => { if (o.isMesh) for (let n = o; n; n = n.parent) if (/^(whole|middle|thin)_/.test(n.name)) { shape[n.name] = o; break; } });
  for (const k of Object.keys(KINDS)) {
    const n = boats.filter(b => b.kind === k).length; if (!n) continue;
    sets[k] = [...LEVELS, 'mirror'].map(l => {
      const s = shape[`${l === 'mirror' ? 'middle' : l}_${k}`]; if (!s?.geometry.attributes._look) throw new Error(`boats.glb: ${l}_${k} is missing or has no _LOOK`); material ??= paint(s.material); const room = Math.min(n, l === 'whole' ? WHOLE : l === 'mirror' ? MIRROR : n), g = new THREE.BufferGeometry().copy(s.geometry), m = new THREE.InstancedMesh(g, material, room); const p = g.attributes.position, far = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) far.set([p.getX(i), p.getY(i), p.getZ(i)], i * 3); g.setAttribute('position', new THREE.BufferAttribute(far, 3)); g.applyMatrix4(s.matrixWorld); g.computeBoundingBox(); g.boundingBox.max.y *= 1.2;      // published files keep positions as whole numbers from -1 to 1: metres do not fit in them
      for (const a of ['aPaint', 'aRest']) g.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array(room * 4), 4));
      m.name = `boats ${l} ${k}`; m.castShadow = l === 'whole' || l === 'middle'; m.customDepthMaterial = shadow; m.onBeforeRender = (r, s, camera) => { if (below(camera) !== (l === 'mirror')) m.count = 0; }; m.onAfterRender = () => { m.count = m.userData.who.length; }; m.receiveShadow = true; m.boundingSphere = new THREE.Sphere(); m.count = 0; m.visible = false; m.userData.who = []; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); group.add(m); return m;
    });
  }
  let last;
  const sort = eye => {
    const lv = levels(boats, eye), all = Object.values(sets).flat(); all.forEach(m => { m.userData.who = []; }); boats.forEach((b, i) => sets[b.kind][lv[i]].userData.who.push(b)); [...boats].sort((a, b) => Math.hypot(a.x - eye.x, a.y - eye.y) - Math.hypot(b.x - eye.x, b.y - eye.y)).slice(0, MIRROR).forEach(b => sets[b.kind][3].userData.who.push(b));
    for (const m of all) { const g = m.geometry.attributes; m.userData.who.forEach((b, i) => { const [foul, ...four] = [b.paint[4], ...b.paint.slice(0, 4)].map(pack); g.aPaint.array.set(four, i * 4); g.aRest.array.set([foul, b.age, b.mast, b.gear | (b.rocks && !/thin|mirror/.test(m.name) ? MOVES : 0)], i * 4); }); for (const a of ['aPaint', 'aRest']) g[a].needsUpdate = true; m.count = m.userData.who.length; m.visible = m.count > 0; m.boundingSphere.setFromPoints(m.userData.who.map(b => new THREE.Vector3(b.x, b.z, -b.y))).radius += 22; }      // 22 m: the tallest mast
  };
  return {
    group, boats,
    update(eye, seconds = performance.now() / 1000) {
      const moved = !last || Math.hypot(eye.x - last.x, eye.y - last.y) > 3; if (moved) { last = { x: eye.x, y: eye.y }; sort(eye); }
      for (const [k, list] of Object.entries(sets)) list.forEach((m, l) => { if (!m.visible || l === 2 && !moved) return; m.userData.who.forEach((b, i) => m.setMatrixAt(i, place(b, seconds))); m.instanceMatrix.needsUpdate = true; });      // far boats keep still
    },
    dispose() { group.children.forEach(m => { m.dispose(); m.geometry.dispose(); }); shadow.dispose(); group.removeFromParent(); kit.drop(glb); },
  };
}
