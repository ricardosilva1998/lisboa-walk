// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The square at the end of the street: loads the accepted parts of Rossio (walk.json, one word per part) beside the running street page and draws them into the same picture.
// Rossio stays a scene of its own, with its own sun, shadow map, probes and baked light; the street keeps its own too. city/main.js calls it: see "Rossio" there.
import * as THREE from 'three';
import { rossio, get, B, R } from './rossio.js';
import { outside, TURN } from './town.js';
import { openBehind, leaveOut } from './behind.js';

// ---------- plain blocks and floor for what is not accepted yet, from the measured outlines in layout.json
const PLASTER = [.36, .325, .265], TILES = [.30, .17, .11], ROAD = [.17, .16, .145], PAVE = [.29, .27, .235], STONE = [.46, .43, .37];
const SOUTH = -99.2, FLAT = -98, SLOPE = -90;      // here the street's own paving begins, at z 0; the south pavement comes down to it between SLOPE and FLAT
const ROOFS = 12;      // from this height on you may see over the houses between street and square
const MOUTH = [29.6, 43.3], STREET_FRONTS = [17.1, 55.8];      // between the corner houses; and what the street page itself builds of the south row
const cut = (poly, axis, at, keep) => {      // the part of an outline on one side of a line (keep 1: above it, -1: below it)
  const out = [], side = p => keep * (p[axis] - at);
  poly.forEach((p, i) => { const q = poly[(i + 1) % poly.length], a = side(p), b = side(q); if (a >= 0) out.push(p); if (a * b < 0) { const t = a / (a - b); out.push([p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])]); } }); return out;
};
const inside = (poly, x, y) => { let odd = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const [a, b] = poly[i], [c, d] = poly[j]; if (b > y !== d > y && x < (c - a) * (y - b) / (d - b) + a) odd = !odd; } return odd; };
const BUILT = [-46.7, 48, -101.5, 99.6];      // Rossio in far/data/hide.json: outside it the simple city brings floor and houses
const rect = (x0, x1, y0, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
// kerbs from OpenStreetMap (ways 696491835, 1304323353, 1096772831 in reference/osm-local.txt)
const ISLAND = [[-13.4, -75.2], [-11.1, -75.9], [10.5, -76.3], [13.4, -75.9], [15.7, -74.8], [18, -73.1], [19.8, -70.9], [21.6, -67.8], [22.4, -65.2], [23, -62.4], [23.2, -.8], [23.6, 49.2], [23.6, 57.9], [22, 63.8], [18.7, 67.8], [13.7, 70.5], [9.1, 71.1], [-9.5, 70.9], [-12.8, 70.3], [-17.4, 67.9], [-20.1, 64.8], [-22.3, 58.1], [-22.4, -63.2], [-21.7, -67], [-19.7, -70.6], [-17.8, -72.6]];
const SOUTH_SIDE = [[-30.7, SOUTH], [-30.7, -89.9], [-26.9, -78], [-23, -78], [-19.9, -80.3], [-16.3, -81.8], [-10.6, -82.5], [13.2, -82.8], [18.1, -82.3], [22.4, -80.4], [23.4, -80.4], [24.9, -85.4], [27.1, -89.5], [29.5, -93], [33, -96.6], [36.8, -98.1], [64, -98.6], [64, SOUTH]];
const EAST_SIDE = [[75, -93.6], [75, 96], [49, 99.6], [-29.9, 99.6], [-46.8, 99.6], [-46.8, 97.8], [-32.8, 97.8], [-23.5, 90.2], [-14, 85.6], [-5.5, 84], [15.2, 84.1], [23.2, 82.5], [28.8, 79.2], [33.1, 72.9], [35.2, 65.4], [34.7, -1], [34.1, -77.7], [35.1, -82.9], [37.4, -87.4], [42.8, -92.1], [47.2, -93.5]];
const WEST_SIDE = rect(-75, -33.4, -101.5, 97.8), PAVEMENTS = [ISLAND, SOUTH_SIDE, EAST_SIDE, WEST_SIDE], KERB = .12;
const STAIRS = [[38.9, 41.9, -17.55, -7.2], [38.9, 41.9, 7.7, 14.95]];      // open to the metro, see parts/street/NOTES.md
const ramp = y => KERB * THREE.MathUtils.clamp((y - FLAT) / (SLOPE - FLAT), 0, 1), CELL = .2, floor = { at: new Map(), box: new THREE.Box3(), key: (x, y) => Math.floor(x / CELL) + 1e7 * Math.floor(y / CELL) };      // floor: height of the built paving per 20 cm square, and the box it fills. 1e7: with 1e4 the square came back every 2000 m to the west (Belém)
const height = (x, y) => floor.at.get(floor.key(x, y)) ?? (!floor.box.containsPoint(new THREE.Vector3(x, floor.box.min.y, -y)) && PAVEMENTS.some(p => inside(p, x, y)) ? ramp(y) : 0);

const blocks = {}, surroundings = L => async ({ scene, loaded, SHADOW, dots, twin }) => {
  const paint = (c, roughness = .8) => { const m = new THREE.MeshStandardMaterial({ color: new THREE.Color(...c), roughness }); Object.assign(m.defines, SHADOW, { PLAIN: '' }); return m; }, wall = paint(PLASTER), roof = paint(TILES), stone = paint(STONE), road = paint(ROAD, .9), pave = paint(PAVE, .9);
  let into = scene; const side = (name = 'around') => { into = blocks[name] ??= scene.add(new THREE.Group()).children.at(-1); };
  const add = (faces, material, casts = true) => {      // faces: outlines of [x, y, z], seen from the side where they run anticlockwise
    const pos = faces.flatMap(f => { const n = f.length === 4 || f.length === 3 ? null : 1; return n ? THREE.ShapeUtils.triangulateShape(f.map(p => new THREE.Vector2(p[0], p[1])), []).flatMap(t => t.flatMap(i => B(...f[i]).toArray())) : f.slice(2).flatMap((_, i) => [f[0], f[i + 1], f[i + 2]].flatMap(p => B(...p).toArray())); });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, material); m.castShadow = casts; m.receiveShadow = true; into.add(m); return m;
  };
  const round = poly => THREE.ShapeUtils.area(poly.map(p => new THREE.Vector2(...p))) < 0 ? [...poly].reverse() : poly, sides = (poly, z0, z1) => poly.map((p, i) => { const q = poly[(i + 1) % poly.length]; return [[...p, z0], [...q, z0], [...q, z1], [...p, z1]]; });
  const block = (poly, z0, z1, m) => { poly = round(poly); add([...sides(poly, z0, z1), poly.map(p => [...p, z1])], m); };
  const house = (poly, eave, ridge = eave) => {      // walls up to the eave, a roof that leans in
    poly = round(poly); if (ridge === eave) return block(poly, 0, eave, wall); add(sides(poly, 0, eave), wall); const mid = poly.reduce((s, p) => [s[0] + p[0] / poly.length, s[1] + p[1] / poly.length], [0, 0]);
    const top = poly.length === 4 ? poly.map(p => p.map((v, k) => v + Math.sign(mid[k] - v) * Math.min(4, Math.abs(mid[k] - v) * .6))) : poly.map(p => p.map((v, k) => v + (mid[k] - v) * .25));
    add([...poly.map((p, i) => { const j = (i + 1) % poly.length; return [[...p, eave], [...poly[j], eave], [...top[j], ridge], [...top[i], ridge]]; }), top.map(p => [...p, ridge])], roof);
  };
  // floor: road everywhere, pavements on it, but not where the accepted paving lies, over the metro stairs or where the street page has its own
  const without = ([x0, x1, y0, y1]) => poly => { const row = cut(cut(poly, 1, y1, -1), 1, y0, 1); return [cut(poly, 1, y1, 1), cut(poly, 1, y0, -1), cut(row, 0, x0, -1), cut(row, 0, x1, 1)].filter(p => p.length > 2); }, laid = floor.box, one = new THREE.Box3();
  scene.traverse(o => { if (o.isMesh && /^calcada_/.test(o.material.name)) laid.union(one.setFromObject(o)); });      // shortcut: takes the paving to fill its whole box; once it grows round the corner, cut along its real edge
  const lay = q => { const k = floor.key(q.x, -q.z); if (q.y > (floor.at.get(k) ?? 0)) floor.at.set(k, q.y); }; floor.add = (root, only, top, area) => dots(root, o => only.test(o.material.name) && (!area || new THREE.Box3().setFromObject(o).intersectsBox(area)), CELL * .7, q => { if (q.y < top && (!area || area.containsPoint(q))) lay(q); }); await floor.add(scene, /^(calcada_|signs_pave$)/, KERB + .06);      // top: stone balls are no floor
  const gaps = [...laid.isEmpty() ? [] : [without([laid.min.x, laid.max.x, -laid.max.z, -laid.min.z])], ...loaded.has('street') ? STAIRS.map(without) : []], ringed = p => gaps.reduce((all, g) => all.flatMap(g), [p]);
  let outer = false; const field = [rect(-200, 200, SOUTH, 250), rect(-200, STREET_FRONTS[0], -260, SOUTH), rect(STREET_FRONTS[1], 200, -260, SOUTH)], low = loaded.has('road') ? -.06 : 0;      // under the built road, which rises and falls by a few centimetres
  const within = ([x0, x1, y0, y1]) => poly => [cut(cut(cut(cut(poly, 0, x0, 1), 0, x1, -1), 1, y0, 1), 1, y1, -1)].filter(p => p.length > 2);
  for (const part of [within(BUILT), without(BUILT)]) { into = scene; if (outer) side(); outer = true;
  add(field.flatMap(part).flatMap(p => loaded.has('street') ? STAIRS.map(without).reduce((all, g) => all.flatMap(g), [p]) : [p]).map(p => round(p).map(q => [...q, low])), road, false);
  for (const p of PAVEMENTS.flatMap(part)) add(ringed(p).flatMap(q => [cut(q, 1, SLOPE, 1), cut(cut(q, 1, SLOPE, -1), 1, FLAT, 1), cut(q, 1, FLAT, -1)]).filter(q => q.length > 2).flatMap(q => { q = round(q); return [q.map(([x, y]) => [x, y, ramp(y)]), ...q.map((a, i) => { const b = q[(i + 1) % q.length]; return [[...a, -.06], [...b, -.06], [...b, ramp(b[1])], [...a, ramp(a[1])]]; })]; }), pave, false); }
  side();
  scene.traverse(o => { if (!o.isMesh || !/^road_/.test(o.material.name) || !o.geometry.index) return;      // the built road runs on under the pavements in the south, and its stones would show through where that comes down to the street. West of the south pavement (x -30.7) there is no street paving: Rua Áurea's mouth keeps them
    const P = o.geometry.attributes.position, I = o.geometry.index, v = new THREE.Vector3(), keep = [], shows = i => { v.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); return -v.z > SLOPE || (-v.z > SOUTH || v.x < -30.7) && !(floor.box.isEmpty() ? PAVEMENTS.some(p => inside(p, v.x, -v.z)) : floor.at.get(floor.key(v.x, -v.z)) > .03 && floor.at.get(floor.key(v.x, -v.z)) < .09); }; for (let i = 0; i < I.count; i += 3) { if (shows(I.getX(i)) || shows(I.getX(i + 1)) || shows(I.getX(i + 2))) keep.push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); }
    if (keep.length < I.count) { const g = new THREE.BufferGeometry(); Object.assign(g.attributes, o.geometry.attributes); g.setIndex(keep); o.geometry = g; } });
  // houses: the blocks of a side stand in a group of their own, which goes when its part comes (walk.json, later.json)
  side('south'); for (const u of L.south_facade.units) { const [a, b] = u.span, x0 = u.id === 'S2' ? a : u.id === 'L' ? STREET_FRONTS[1] : a, x1 = u.id === 'S2' ? STREET_FRONTS[0] : b; if (u.id === 'S1' || u.id === 'H') continue; const w = u.wall_y, eave = u.eave ?? { A: 15.5, L: 14.6 }[u.id]; house(rect(x0, x1, w - (/[SA]/.test(u.id) ? 22 : 12), w), eave, u.ridge ?? eave + (u.id === 'A' ? 2.8 : 4)); }
  side(); for (const [x0, x1] of [[-90, -41.9], [-28.65, -2.9], [2.9, 16]]) house(rect(x0, x1, -260, -124), 15.6, 19.8); house(rect(-52, -41.9, -124, -113.1), 15.8, 19.8); house(rect(-41.9, -28.65, -262, -250), 15.6);      // both sides of Rua Áurea and its far end
  house(rect(56, 120, -200, -115), 15.6, 19.8);
  side('east'); for (const u of L.east_facade.units) { const [[xn, yn], [xs, ys]] = u.wall; house([[xs, ys], [xs + u.depth, ys], [xn + u.depth, yn], [xn, yn]], u.eave, u.ridge); }
  side(); house(rect(73, 90, -90, 60), 15.6, 19.8);      // closes Rua do Amparo
  house(rect(-155, -95, 185, 200), 16, 20); house(rect(135, 150, 95, 165), 16, 20);      // far behind the two northern corners
  house(rect(100, 114, -118, -84), 15.6, 19.8);      // and the way out between the east row and the hotel
  const west = L.west_facade_rest, kept = loaded.has('buildings') ? -28 : -76.5;
  side('west'); for (const u of west.units) { const y0 = u.id === 'P' ? kept : u.span[0]; house(rect(west.x - 14, west.x - (u.id === 'T' ? 0 : .1), y0, u.span[1]), u.eave ?? 15.8, u.id === 'P' || u.id === 'C' ? undefined : 19.6); }
  if (loaded.has('buildings')) house(rect(-70, -56.9, -76.5, -28), 15.8, 19);      // behind the modelled fronts
  side(); house(rect(-70, -46.8, -130, -110), 15.8, 19);      // the foot of the hill behind Rua Áurea's corner
  side('west');  house(rect(-95, -78, -130, 95), 17, 22.5);      // closes Calçada do Carmo and Rua do Carmo
  side('north'); { const n = L.north_facade; house(rect(n.x[0], n.x[1], n.y, 129.1), n.parapet, n.ridge); block(rect(-8.3, 9.8, 93.9, n.y + .2), 0, n.cornice, stone); for (const s of Object.values(n.side_porches)) block(rect(...s), 0, 6, wall); }
  for (const b of L.surroundings.blocks) if (side(b.part === 'east' ? 'east' : undefined), b.outline) house(b.outline, b.eave, b.ridge ?? b.eave); else if (b.front) { const [p, q] = b.front, w = Math.sign(p[0]) * 20; block([p, q, [q[0] + w, q[1]], [p[0] + w, p[1]]], 0, b.eave, wall); }
  side('monument'); { const drum = (r0, r1, z0, z1, x = 0, y = 0, m = stone) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, z1 - z0, 32), m); o.position.copy(B(x, y, (z0 + z1) / 2)); o.castShadow = o.receiveShadow = true; into.add(o); };
    block(rect(-3.7, 3.7, -3.7, 3.7), 0, 2, stone); block(rect(-2.3, 2.3, -2.3, 2.3), 2, 7, stone); drum(1.45, 1.2, 7, 9); drum(1.05, .92, 9, 21.6); drum(.95, 1.4, 21.6, 23); drum(.6, .4, 23, 27.6); }      // the column, 27.6 m (parts/monument/NOTES.md)
  if (loaded.has('fountain')) twin('fountain', [0, L.fountain_north.centre[1] - L.fountain_south.centre[1]], /^rim_stain/); else { into = scene; const [x, y] = NORTH_BASIN; const o = new THREE.Mesh(new THREE.CylinderGeometry(7.6, 7.8, .8, 48), stone); o.position.copy(B(x, y, .45)); o.castShadow = o.receiveShadow = true; scene.add(o); block(rect(x - 1.1, x + 1.1, y - 1.1, y + 1.1), .8, 6, stone); }
};
const NORTH_BASIN = [0, 47.6];

const brands = !new URLSearchParams(location.search).has('nobrands');
const APART = { buildings: { first: /^(R_|shop_R)/, hill: /^carmo_hill/ }, west: { stair: /^carmo_(street|lamp)/ }, 'west/part_far': { stair_far: /^west_far_carmo_street/ } };      // what has to go by itself, before everything of one material becomes one mesh. first: the first house of the row, until parts/west brings it
const PIECES = { road: ['floor_x48'], calcada_square: ['floor_x48'], east: ['S3_back', 'N0_back', 'N2_back', 'far_church', 'far_cream', 'ginjinha_standin'], 'east/part_far': ['far_church', 'far_cream'], south: ['behind_W', 'A_street_end', 'A_street', 'A_behind', 'R_wall'], 'south/part_far': ['behind_W', 'A_street_end', 'A_street', 'A_behind', 'south_far_R'] };      // what a new place may take away while it stands (`replaces` in its place.json)
function tidy(name, root) {      // what another part or the street page stands for
  const at = new THREE.Vector3(), box = new THREE.Box3(), apart = {}; root.updateMatrixWorld(true);
  const all = []; root.traverse(o => { if (o.isMesh) all.push(o); });
  if (PIECES[name]?.includes('floor_x48')) for (const o of [...all]) { const P = o.geometry.attributes.position, I = o.geometry.index; if (!I) continue; const kept = [], east = [], out = i => { at.fromBufferAttribute(P, i).applyMatrix4(o.matrixWorld); return at.x > 47.99 && -at.z > -103.5 && -at.z < 3.5; };      // Rossio's floor in Rua da Betesga and Rua do Amparo: level, Praça da Figueira's own floor there falls with the street
    for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; (t.every(out) ? east : kept).push(...t); } if (!east.length) continue; const cut = o.clone(); cut.name = 'floor_x48'; cut.geometry = o.geometry.clone(); cut.geometry.setIndex(east); o.parent.add(cut); all.push(cut); if (kept.length) { o.geometry = o.geometry.clone(); o.geometry.setIndex(kept); } else { o.removeFromParent(); all.splice(all.indexOf(o), 1); } }
  for (const o of all) { const called = [o.name, o.parent.name];
    if (!brands && called.some(n => /^brand_/.test(n))) o.removeFromParent();
    else if (called.some(n => /^far_castle/.test(n))) o.removeFromParent();      // the simple city has the whole castle
    else if (name.startsWith('south')) { box.setFromObject(o).getCenter(at); if (o.material.name === 'south_floor') { o.removeFromParent(); continue; } if (at.x > STREET_FRONTS[0] && at.x < STREET_FRONTS[1] - 1) { (apart[name + ':houses'] ??= new THREE.Group()).attach(o); continue; } }      // the paving brings the floor of the passage. houses: the hotel and the shop corner, which the street page shows until the whole of south is there
    const piece = PIECES[name]?.find(p => called.some(n => n.startsWith(p))); if (piece) (apart[name + ':' + piece] ??= new THREE.Group()).attach(o);
    for (const [k, only] of Object.entries(APART[name] ?? {})) if (called.some(n => only.test(n))) (apart[k] ??= new THREE.Group()).attach(o); }
  return apart;
}

// ---------- the square on the street page
const marks = { at: 0, next: .02, since: performance.now() }, mark = (at, next = at) => Object.assign(marks, { at: Math.max(at, state.progress), next, since: performance.now() });      // done so far, and what is done after the step under way: in between the number creeps on, without reaching the next mark
export const state = { get progress() { return marks.at + Math.max(0, marks.next - marks.at) * .95 * (1 - Math.exp((marks.since - performance.now()) / 8000)); }, failed: '', whole: false };      // how far the square is, 0 to 1; whole: every side has come, or failed for good
export async function square({ renderer, camera: walker, slope = 0, town: city, scene: street, sky, target, ao, taa, eye }) {
  const [B4, L, names, later] = await Promise.all([openBehind(), get('/layout.json', 'json'), get('/app/walk.json', 'json'), get('/app/later.json', 'json').catch(e => { console.error('later.json is missing or broken, plain blocks stay', e); return []; })]), mySky = new THREE.Mesh(sky.geometry, sky.material); mySky.frustumCulled = false; mySky.renderOrder = 1; const camera = walker.clone(), VP = new THREE.Matrix4();      // Rossio's own camera: the street may lean its view (slope, metres per metre), Rossio stands level
  const follow = () => { camera.position.copy(walker.position); camera.position.y -= slope * (walker.position.z - TURN); camera.quaternion.copy(walker.quaternion); camera.projectionMatrix.copy(walker.projectionMatrix); camera.projectionMatrixInverse.copy(walker.projectionMatrixInverse); camera.updateMatrixWorld(); VP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); }; follow();
  const Q = await rossio({ renderer, camera, L, sky: mySky, names, around: surroundings(L), fog: street.fog.clone(), calm: true, tidy, budget: matchMedia('(pointer: coarse)').matches ? 480e6 : 700e6,      // sun maps, sky, mirror pictures and shapes take about 900 MB more
     step: (v, next) => mark(.6 * v, .6 * next), next: later, menu: city.then(async t => { while (t && !t.ready) await new Promise(r => setTimeout(r, 100)); }, () => {}) });
  // the eye of either page has its own idea of a bright wall: from constants to numbers that change on the way
  const tune = eye.fragmentShader.match(/SUNLIT = ([\d.]+);/), bias = eye.fragmentShader.match(/\((-[\d.]+) - sum \/ all\)/); if (!tune || !bias) throw new Error('EYE_FS changed: SUNLIT or the mean moved');
  const there = [+tune[1], +bias[1], eye.uniforms.widest.value]; eye.fragmentShader = eye.fragmentShader.replace(`const float ${tune[0]}`, 'uniform float SUNLIT, usual;').replace(bias[0], '(usual - sum / all)'); Object.assign(eye.uniforms, { SUNLIT: { value: there[0] }, usual: { value: there[1] } }); eye.needsUpdate = true;
  Object.assign(ao.uniforms.contact, { value: Q.contact }); Object.assign(ao.uniforms.contactBox, { value: Q.contactBox }); ao.uniforms.baked.value = Q.baked;

  // the simple city round it all (town.js), if it could be loaded. The plain blocks then only throw their shade
  const town = await city; let go; const done = new Promise(r => { go = r; });
  const seen = new THREE.Frustum(), box = (x0, x1, y0, y1, z1) => new THREE.Box3(new THREE.Vector3(x0, 0, -y1), new THREE.Vector3(x1, z1, -y0)), gate = box(...MOUTH, SOUTH - 3.5, SOUTH, 22), whole = box(-116, 85, SOUTH - 30, 130, 45), arco = box(-12, 25, -176, SOUTH - 30, 24), fronts = box(...STREET_FRONTS, SOUTH - 26, SOUTH, 24), strip = box(-64, 93, SOUTH - 3, -99.1, .1), prata = box(93, 126, -128, -95.5, 22);      // arco: what stands behind the Arco do Bandeira. strip: the street's paving along the south row
  const beside = (x, y) => Math.abs(x - 36.7 - (y + 100.5) * .01947) > 7.8 || y < -640, squareIn = (view, x, y, high = false) => (high || y > SOUTH - 4 || beside(x, y)) && (view.intersectsBox(whole) || view.intersectsBox(arco)) || view.intersectsBox(gate); if (town) town.squareIn = cam => squareIn(new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse), cam.coordinateSystem, cam.reversedDepth), cam.matrixWorld.elements[12], -cam.matrixWorld.elements[14]);      // beside: everywhere but in Rua Augusta itself you look past or over the rows, not through the mouth; what houses hide is left out in cull(). squareIn: for the car's mirrors too
  let things = []; const list = () => { things = []; Q.scene.updateMatrixWorld(true); Q.scene.traverse(o => { if (o.isMesh && o !== mySky) { const box = new THREE.Box3().setFromObject(o); things.push({ o, box, size: box.getSize(new THREE.Vector3()).length(), corner: o.parent === Q.others['south:houses'] || o.parent?.parent === Q.others['south:houses'] }); } }); }; list();
  const hides = (b, on = Q.sparing) => on && B4.hides(b.min.x, b.max.x, -b.max.z, -b.min.z, b.max.y), pools = Q.ponds.map(o => new THREE.Box3().setFromObject(o)); Q.sparing = false; Q.hides = hides; if (town) town.sight = { hides, water: c => !Q.sparing || B4.water(c) }; const lifted = new THREE.Box3(), hidesFlat = b => { lifted.copy(b); lifted.max.y += Math.max(town.drop(-b.min.z), town.drop(-b.max.z)); return hides(lifted); };      // sparing: false draws what houses hide too (parts/sky/behind.mjs compares both)
  let stale = false; const gaze = new THREE.Vector3(), left = new THREE.Vector2(), right = new THREE.Vector2();
  function cull(e) { Q.thin(e);      // from inside the street only what lies between the two corner houses is drawn
    const inStreet = -e.z < SOUTH - 4 && e.y < ROOFS && !beside(e.x, -e.z); left.set(MOUTH[0] - e.x, -SOUTH + 3 - e.z); right.set(MOUTH[1] - e.x, -SOUTH + 3 - e.z);
    for (const t of things) { let l = false, r = false; if (inStreet) for (const x of [t.box.min.x, t.box.max.x]) for (const z of [t.box.min.z, t.box.max.z]) { l ||= left.cross({ x: x - e.x, y: z - e.z }) >= 0; r ||= right.cross({ x: x - e.x, y: z - e.z }) <= 0; } t.o.visible = (!inStreet || l && r && t.box.min.z < 1 - SOUTH || t.corner) && t.size > .005 * t.box.distanceToPoint(e) && !hides(t.box, Q.sparing || e.x > 58); }      // .005: about ten pixels. x 58: from Praça da Figueira Rossio's pieces always follow the rule, also when it is off (294 views compared by Figueira)
  }
  // the light versions of the sides stand in for the full ones until these are there, and again from AFAR metres on. What a new place builds itself (`replaces` in its place.json) goes while it stands
  const CORNERS = ['W1a', 'W1an', 'W1b', 'W1bs', 'E1', 'E1n', 'lampE-120.93'];      // the street page's fronts and lamp where south's two houses stand (window.city.claim)
  const shades = () => { for (const [x0, x1, y0, h] of [[17.1, 29.4, -102.3, 18], [43.3, 55.8, -102.7, 20]]) { const o = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, h, y0 + 124.6), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); o.position.copy(B((x0 + x1) / 2, (y0 - 124.6) / 2, h / 2)); o.castShadow = true; o.name = 'corner shade'; street.add(o); } };      // unseen: these two houses stand in Rossio's scene, the street's own sun map would miss them
  const AUREA = ['R_wall', 'south_far_R', 'A_street_end'];      // south's stand-in for Rua Áurea ends in a bare wall at y -189: the simple city has the street and its houses. A_street, behind Arco do Bandeira, runs on to y -448 across every side street west of Rua Augusta: only to be seen from the square
  const LIGHT = Object.fromEntries(['south', 'west', 'east', 'north'].map(n => [n, n + '/part_far'])), AFAR = 150; let gone = '';
  function sides(shade) { const p = camera.position, distant = !shade && Math.hypot(Math.max(BUILT[0] - p.x, 0, p.x - BUILT[1]), Math.max(BUILT[2] + p.z, 0, -p.z - BUILT[3]), p.y) > AFAR, O = Q.others, stair = !town?.ready && (shade || -p.z < 87);      // Calçada do Carmo behind the west row: only while there is no simple city, which has the street and its houses
    const show = (o, on) => { if (o) o.visible = on; }; for (const [n, light] of Object.entries(LIGHT)) { const full = Q.roots[n], few = Q.roots[light]; show(full, !distant || !few); show(few, distant || !full); }
    { const full = Q.roots['restauradores/station'], few = Q.roots['restauradores/station_far'], away = !shade && Math.hypot(p.x + 91, -p.z - 107) > 70; show(full, !away || !few); show(few, away || !full); }      // Rossio station's front: the full one within 70 m, the light one beyond and until the full one is there
    const corners = Q.loaded.has('south'); show(O['south:houses'], corners && (!distant || !O['south/part_far:houses'])); show(O['south/part_far:houses'], corners && distant); show(O.stair, !distant && stair); show(O.stair_far, (distant || !Q.roots.west) && stair); for (const [part, names] of Object.entries(PIECES)) { const [side, light] = part.split('/'), on = light ? distant || !Q.roots[side] : !distant || !Q.roots[LIGHT[side]]; for (const n of names) show(O[part + ':' + n], on && !gone.split(',').includes(n) && !(town?.ready && AUREA.includes(n))); } }
  const goal = new THREE.Vector3(), fog = Q.scene.fog?.density; const draw = () => { const to = window.walk?.paused && window.walk.goal, now = `${town?.spots?.replaced ?? ''}`; Q.stream(to ? goal.set(to.x, 1.7, -to.y) : camera.position, performance.now()); if (now !== gone) { gone = now; stale = true; } if (Q.scene.fog) Q.scene.fog.density = fog * street.fog.density / .0006;      // the page thins it out as you rise      // the farther of the two first, so that nearby glass lies over it
    follow(); const y = -camera.position.z, inSquare = y > SOUTH, shadows = renderer.shadowMap, due = shadows.needsUpdate; seen.setFromProjectionMatrix(VP);
    const high = camera.position.y > ROOFS, drawSquare = squareIn(seen, camera.position.x, y, high) || y > -200 && Q.loaded.has('south') && seen.intersectsBox(fronts) || !town?.ready && inSquare, drawStreet = high || !inSquare || seen.intersectsBox(fronts) || seen.intersectsBox(strip) || seen.intersectsBox(prata);
    B4.look(camera.position.x, y, camera.position.y); const pool = drawSquare && inSquare && !pools.every(hides); taa.uniforms.moving.value = Q.water && (inSquare ? pool : drawSquare);
    const south = .5 + .5 * camera.getWorldDirection(gaze).z, near = THREE.MathUtils.smoothstep(y, SOUTH - 14 + 20 * south, SOUTH + 6 + 25 * south);      // at the mouth it matters what you look at: into the street, or out of it
     [eye.uniforms.SUNLIT.value, eye.uniforms.usual.value, eye.uniforms.widest.value] = [.75, -2.1, Q.widest(camera.position.x)].map((v, i) => THREE.MathUtils.lerp(there[i], v, near));
    const mine = first => { const due = shadows.needsUpdate; shadows.needsUpdate = stale; sides(stale); if (stale) { Q.thin(); for (const t of things) t.o.visible = true; } else cull(camera.position); stale = false; mySky.visible = first; Q.sun.shadow.radius = ao.uniforms.phase.value; renderer.setRenderTarget(target); renderer.render(Q.scene, camera); shadows.needsUpdate = due; }, theirs = first => { sky.visible = first; const back = town?.ready && !shadows.needsUpdate ? leaveOut(street, hidesFlat) : () => {}; renderer.render(street, walker); back(); sky.visible = true; };      // not while the street's shadow map is drawn: a hidden house still throws its shade
    if (pool) { shadows.needsUpdate = false; Q.renderMirror(VP); shadows.needsUpdate = due; } renderer.setRenderTarget(target);
    const open = town?.draw(ao.uniforms.phase.value); if (town?.ready) { renderer.autoClear = false; for (const f of inSquare ? [drawStreet && open && theirs, drawSquare && mine] : [drawSquare && mine, open && theirs]) f && f(false); if (town.over) renderer.render(town.over, town.camera); }
    else if (!inSquare) { if (drawSquare) mine(true); renderer.autoClear = !drawSquare; theirs(!drawSquare); } else { if (drawStreet) theirs(true); renderer.autoClear = !drawStreet; mine(!drawStreet); }
    renderer.autoClear = true;
  };
  Q.resize(target.width, target.height); const frame = () => new Promise(requestAnimationFrame); await frame(); await frame();      // the eye's new shader is made in a frame of its own
  { const { position: p } = camera, due = renderer.shadowMap.needsUpdate; renderer.shadowMap.needsUpdate = false;      // the basin's mirror once now: its first picture takes a third of a second, and it should not take it when you get there
    p.copy(B(12, -42, 1.74)); camera.lookAt(B(0, -50, .6)); camera.updateMatrixWorld(); Q.renderMirror(VP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse)); renderer.setRenderTarget(null); renderer.shadowMap.needsUpdate = due; await frame(); mark(.6, .6 + .4 / later.length); }
  // where you can walk, north of the street's corner houses
  const east = y => L.east_facade.units.map(u => u.wall).map(([a, b]) => a[0] + (b[0] - a[0]) * THREE.MathUtils.clamp((a[1] - y) / (a[1] - b[1]), 0, 1))[y > 0 ? 0 : 1], ROOM = .87;      // ROOM: how far the street page keeps you from its walls
  const keepOut = (x, y, [x0, x1, y0, y1]) => { const far = [x - x0 + R, x1 + R - x, y - y0 + R, y1 + R - y], i = far.indexOf(Math.min(...far)); return far[i] <= 0 ? [x, y] : [[x0 - R, y], [x1 + R, y], [x, y0 - R], [x, y1 + R]][i]; };
  const row = x => Math.max(-102.2, L.south_facade.units.find(u => x >= u.span[0] && x <= u.span[1])?.wall_y ?? -102.2) + ROOM;
  const place = (x, y) => {
    if (!Q.loaded.has('monument')) [x, y] = keepOut(x, y, [-3.7, 3.7, -3.7, 3.7]); if (Q.loaded.has('street')) for (const s of STAIRS) [x, y] = keepOut(x, y, s);
    x = Math.min(east(y) - R, Math.max(L.west_facade.x + R, x)); y = Math.min((Q.loaded.has('north') ? x > -16 && x < 17.5 ? 99.6 : 97 : 93.9) - R, y); [x, y] = Q.clear(x, y);
    const push = (cx, cy, r) => { const dx = x - cx, dy = y - cy, d = Math.hypot(dx, dy); if (d < r) { x = d ? cx + dx / d * r : cx + r; y = cy + dy / (d || 1) * r; } }; push(...NORTH_BASIN, 7.8 + R);
    const [w, e] = MOUTH, wall = -102.2; if (x < w || x > e) y = Math.max(y, row(x)); else if (y > wall) { push(w, wall, ROOM); push(e, wall, ROOM); }
    return [x, y];
  };
  const drop = o => { if (!o) return; Q.scene.remove(o); o.traverse(m => m.geometry?.dispose()); };      // a side's light version comes with the first files and stands there until the real one has arrived
  for (const [name, light] of Object.entries(LIGHT)) if (Q.loaded.has(light)) { drop(blocks[name]); if (name === 'west') drop(Q.others.first); list(); stale = true; }
  const missing = [], fill = async () => { for (const [i, name] of later.entries()) { mark(.6 + .4 * i / later.length, .6 + .4 * (i + 1) / later.length); try { await Q.more(name); } catch (e) { missing.push(name); console.error(`part "${name}" failed, its plain block stays`, e); continue; } drop(blocks[name]); if (name === 'west') drop(Q.others.first); if (name === 'south') { window.city.claim('south', CORNERS); shades(); } if (name === 'monument') await floor.add(Q.roots.monument, /marble/, .3); if (name === 'north') await floor.add(Q.roots.north, /^(pile|lioz|floor|ramp)$/, .99, box(-16, 17.6, 92, 99.5, 1)); list(); Q.survey(); stale = true; await frame(); } await frame(); await frame(); mark(1); state.whole = true; };      // what is not finished yet replaces its plain block while you walk
  const filled = fill(); filled.then(go); const together = (async () => {
    if (!town) return; while (!town.ready) await new Promise(r => setTimeout(r, 100)); for (const g of [blocks.around, Q.others.hill]) g?.traverse(o => { if (o.isMesh) outside(o); });      // the hill: the simple city and parts/carmo have it
    list();
    await town.join({ built: BUILT, height, paved: (x, y) => floor.at.get(floor.key(x, y)), environment: Q.scene.environment, casts: ['west', 'east', 'south', 'north'].map(n => blocks[n]).filter(Boolean), load: Q.load, warm: Q.warm, bring: Q.bring, forget: Q.forget, unload: Q.unload, survey: Q.survey, get, filled: done });
  })().catch(e => console.error('the new places did not come', e));
  return { ...Q, filled, missing, together, town, draw, place, height, begins: -102.2, get moving() { return taa.uniforms.moving.value || Q.sharpening(); }, get sparing() { return Q.sparing; }, set sparing(on) { Q.sparing = on; }, cams: L.cameras };
}
