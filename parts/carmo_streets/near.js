// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua do Carmo in the shared walk. Form: parts/sky/NOTES.md, "How a new place plugs in".
//   at once: floor_light.glb (carries the walking), painted houses. full(): floor.glb, sample.glb and the plain houses of parts/chiado/rows.js
import * as THREE from 'three';
import { addRows, prepare } from '../chiado/rows.js';
import { lightHouses } from './openings.js';
import { addPassage, gap, noBack, passage, sides } from './passage.js';
import { mirrorLook } from './panes.js';
import { bodies } from '../sao_domingos/near.js';
import { grandella } from './grandella.js';
const json = async (p) => { const r = await fetch(new URL(p, import.meta.url)); if (!r.ok) throw new Error(`${p}: ${r.status}`); return r.json(); };
export const KINDS = { carmo_light: 'calcada', carmo_dark: 'calcada', carmo_sett: 'sett', carmo_far: 'calcada' };

// The shared shade light was photographed in Rossio and Rua Augusta: it comes mostly from the side, so whatever looks up got half a wall's light, and blue (pavement like dark gravel, steps like slate; REVIEW2, 2 and 3).
// In this narrow street the strip of sky overhead and the sunlit fronts above light the ground: more and warmer light for faces that look up, faded out towards Rossio and Rua Garrett, whose floors keep the shared light.
const UP = '3.6, 3.05, 2.45', ROOFTOP = '1.45, 1.22, .92';      // the second for the paving and lawn 17 m up, under the open sky: only less blue
function canyon(root) {
  root.traverse((o) => { if (!o.isMesh) return;
    for (const m of [o.material].flat()) { if (m.userData.canyon || !/^carmo_(light|dark|kerb|sett|dirt_decal|far|far_apron|stone|stone_up)$|^(west|east)_(stone|wall)_|^west_(pave|lawn)$/.test(m.name)) continue; m.userData.canyon = true; m.needsUpdate = true; const up = /^west_(pave|lawn)$/.test(m.name) ? ROOFTOP : UP;      // kit.load has already made the shader: without needsUpdate the change is never seen
      const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `carmo canyon ${up} ${key}`;
      m.onBeforeCompile = (s, r) => { make.call(m, s, r); const at = '#include <lights_fragment_end>'; if (!s.fragmentShader.includes(at)) throw new Error('carmo_streets: three.js changed, no lights_fragment_end'); s.fragmentShader = s.fragmentShader.replace(at, `${at}
{ float up = smoothstep(.15, .95, (vec4(normal, 0.) * viewMatrix).y), z = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).z; reflectedLight.indirectDiffuse *= mix(vec3(1.), vec3(${up}), up * smoothstep(99., 116., z) * (1. - smoothstep(262., 281., z))); }`); }; } });
  return root;
}
// Pictures that several of our glb files use are not in the files (slim.py): userData.shared of a material says which picture belongs where. One copy each, from tex/.
const PICTURES = { stone2_normal: new URL('./tex/stone2_normal.webp', import.meta.url), plaster_normal: new URL('./tex/plaster_normal.webp', import.meta.url), stone2_color: new URL('./tex/stone2_color.webp', import.meta.url), plaster_color: new URL('./tex/plaster_color.webp', import.meta.url), east_clay: new URL('./tex/east_clay.webp', import.meta.url),
  paint_color: new URL('./tex/paint_color.webp', import.meta.url), paint_orm: new URL('./tex/paint_orm.webp', import.meta.url), gold_color: new URL('./tex/gold_color.webp', import.meta.url), gold_orm: new URL('./tex/gold_orm.webp', import.meta.url), grime: new URL('./tex/grime.webp', import.meta.url) };
const WAY = ['stone2_color', 'stone2_normal', 'plaster_normal'];      // the steps of passage.js have them from the start: a new surface later would stop the walk
async function pictures(names) {
  const load = new THREE.TextureLoader(); return Object.fromEntries(await Promise.all(Object.entries(PICTURES).filter(([n]) => names(n)).map(async ([n, u]) => { const t = await load.loadAsync(u.href); Object.assign(t, { flipY: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, name: n }); return [n, t]; })));
}
function lend(root, own, floor) {      // clones share the picture and its place on the graphics card, and go with the glb
  root.traverse((o) => { if (!o.isMesh) return;
    for (const m of [o.material].flat()) { const list = m.userData.shared; if (!list || m.userData.lent) continue; m.userData.lent = true; m.needsUpdate = true;
      for (const [slot, d] of Object.entries(list)) { const from = own[d.name] ?? floor?.[d.name]; if (!from) throw new Error(`carmo_streets: no picture ${d.name} for ${m.name}`);
        const t = from.clone(); t.channel = d.channel; t.repeat.fromArray(d.repeat); t.offset.fromArray(d.offset); t.colorSpace = /^(map|emissiveMap)$/.test(slot) ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.needsUpdate = true;
        m[slot] = t; if (slot === 'roughnessMap') m.metalnessMap = t; if (slot === 'normalMap') m.normalScale.setScalar(d.scale); } } });
  return root;
}
// The wall pictures of the plain houses have 7 to 14 mm a pixel, soft at arm's length: fine grain of the shared stone and plaster pictures over it (only what is finer than a hand), through the same places as their relief
function grain(root, own) {
  root.traverse((o) => { if (!o.isMesh) return;
    for (const m of [o.material].flat()) { const k = /^(?:east|west)_(stone|wall)_/.exec(m.name); if (!k || m.userData.grain || !m.normalMap) continue; m.userData.grain = true; m.needsUpdate = true;
      if (m.name.startsWith('east_')) m.color.setRGB(...(k[1] === 'stone' ? [1.19, 1.21, 1.28] : [1.08, 1.12, 1.20]));      // photo 46: the base of E8 has 0.81 of W10's light and red/blue 1.13; ours had 0.65 and 1.42
      const make = m.onBeforeCompile, key = m.customProgramCacheKey(), map = own[k[1] === 'stone' ? 'stone2_color' : 'plaster_color']; m.customProgramCacheKey = () => `carmo grain ${key}`;
      m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.uniforms.grainMap = { value: map }; const put = (at, code) => { if (!s.fragmentShader.includes(at)) throw new Error(`carmo_streets: three.js changed, no ${at}`); s.fragmentShader = s.fragmentShader.replace(at, `${at}\n${code}`); };
        put('#include <common>', 'uniform sampler2D grainMap;'); put('#include <map_fragment>', '{ float a = texture2D(grainMap, vNormalMapUv).g, b = textureLod(grainMap, vNormalMapUv, 5.).g; diffuseColor.rgb *= clamp(1. + 1.7 * (a / max(b, .05) - 1.), .6, 1.3); }'); }; } });
  return root;
}
// Railings are drawn with bars of 2 cm: beyond some 15 m they grow with the distance so that they do not fade to pale lace. No triangles, only the corners move outwards
function railings(root) {
  root.traverse((o) => { if (!o.isMesh) return;
    for (const m of [o.material].flat()) { if (m.userData.rail || !/^(east|west)_(iron|greeniron)(_thin)?$/.test(m.name)) continue; m.userData.rail = true; m.needsUpdate = true;
      const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `carmo rail ${key}`;
      m.onBeforeCompile = (s, r) => { make.call(m, s, r); const at = '#include <begin_vertex>'; if (!s.vertexShader.includes(at)) throw new Error('carmo_streets: three.js changed, no begin_vertex'); s.vertexShader = s.vertexShader.replace(at, `${at}\ntransformed += normalize(objectNormal) * clamp((distance(cameraPosition, (modelMatrix * vec4(transformed, 1.)).xyz) - 9.) * .0004, 0., .011);`); }; } });
  return root;
}
// Tyre lines, repairs and marks round the iron (tex/wear.webp, made by wear.py), laid over the setts by the place in the street: column = -4..4 m across, row = 8..200 m up the street. The pavements have a picture of their own: tex/pave.webp, left half off -6.6..-2.6 m, right half 2.6..6.6 m.
const AXIS = [[-54.4, -96.2], [-56.4, -102], [-57.6, -105.5], [-79.2, -169.5], [-82.9, -180.2], [-104.1, -242.9], [-118.2, -284.7], [-119.6, -290.8]];
function wear(root, map, pave) {
  let s0 = 0; const legs = AXIS.slice(1).map(([x, y], i) => { const [ax, ay] = AXIS[i], l = Math.hypot(x - ax, y - ay), n = `vec2(${ax}, ${ay}), vec2(${(x - ax) / l}, ${(y - ay) / l}), ${l.toFixed(3)}, ${s0.toFixed(3)}`; s0 += l; return `leg(p, ${n}, best, so);`; }).join(' ');
  root.traverse((o) => { if (!o.isMesh) return;
    for (const m of [o.material].flat()) { if (m.userData.wear || !/^carmo_(sett|far|light|dark)$/.test(m.name)) continue; const foot = /light|dark/.test(m.name); m.userData.wear = true; m.needsUpdate = true; if (!foot) m.color.multiply(new THREE.Color(1.05, 1, .955));      // setts red/blue 0.85 to 0.9 as in photo 46
      const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `carmo wear ${foot} ${key}`;
      m.onBeforeCompile = (s, r) => { make.call(m, s, r); s.uniforms.wearMap = { value: foot ? pave : map };
        const put = (at, code) => { if (!s.fragmentShader.includes(at)) throw new Error(`carmo_streets: three.js changed, no ${at}`); s.fragmentShader = s.fragmentShader.replace(at, `${at}\n${code}`); };
        put('#include <common>', `uniform sampler2D wearMap;
void leg(vec2 p, vec2 a, vec2 u, float len, float s0, inout float best, inout vec2 so) { vec2 v = p - a; float t = clamp(dot(v, u), 0., len), d = distance(v, u * t); if (d < best) { best = d; so = vec2(s0 + t, u.x * v.y - u.y * v.x); } }`);
        put('#include <color_fragment>', `vec4 worn = vec4(.5, 0., 0., 0.);
{ vec3 w = (vec4(-vViewPosition, 1.) - viewMatrix[3]).xyz * mat3(viewMatrix); vec2 p = vec2(w.x, -w.z), so = vec2(0.); float best = 1e9; ${legs}
  ${foot ? 'float a = clamp(abs(so.y), 2.63, 6.57); if (so.x > 8. && so.x < 200.) worn.r = texture2D(wearMap, vec2(so.y > 0. ? .5 + (a - 2.6) / 8. : (6.6 - a) / 8., (so.x - 8.) / 192.)).g;' : 'vec4 t = texture2D(wearMap, vec2((so.y + 4.) / 8., (so.x - 8.) / 192.)); if (abs(so.y) < 3.9 && so.x > 8. && so.x < 200.) worn = t;'} }
diffuseColor.rgb = mix(mix(diffuseColor.rgb, vec3(.092, .092, .094), worn.g), vec3(.22, .21, .19), worn.b) * worn.r * 2.;`);
        put('#include <roughnessmap_fragment>', 'roughnessFactor = clamp(roughnessFactor * (1. - .28 * worn.a), .3, 1.);');
      }; } });
  return root;
}
// The lift's two long flights of steps (parts/lift/build.py, terrace(): 28 treads from 6.10 down to its terrace, the northern flight without the two top ones). The lift answers for them only while its full version stands; these are the same treads, for the light one (place.json, `floors`)
export function flights(x, y, top) {
  const c = Math.cos(-1.7 * Math.PI / 180), s = Math.sin(-1.7 * Math.PI / 180), dx = x + 58.4, dy = y + 177.5, u = dx * c + dy * s, v = Math.abs(dy * c - dx * s), north = dy * c - dx * s > 0;
  if (v < 2.1 || v > (north ? 4.8 : 4.45) || u < (north ? -19.15 : -21.3) || u > .7) return null;
  const z = 6.1 - .1625 * Math.max(north ? 2 : 0, Math.floor((u + 20.965) / .775)); return z <= (top ?? Infinity) ? { z, sx: 0, sy: 0, kind: 'calcada' } : null;
}
// The roof of the arcade house: a walk 17.7 m up behind the parapet, reached from the church terrace by a ramp (west.py, garden). u: metres downhill from its south end, o: metres in front of (minus: behind) the front
const ROOF = { a: [-84.828, -171.21], t: [.3213, .94699], at: (u, o) => [ROOF.a[0] + ROOF.t[0] * u + ROOF.t[1] * o, ROOF.a[1] + ROOF.t[1] * u - ROOF.t[0] * o] };
function roofWalk(x, y, top) {
  const dx = x - ROOF.a[0], dy = y - ROOF.a[1], u = dx * ROOF.t[0] + dy * ROOF.t[1], o = dx * ROOF.t[1] - dy * ROOF.t[0], edge = u < 40.39 ? -8.35 : -8.29 - (u - 40.39) * .48; if (u < 0 || u > 45.84 || o > -.4 || o < edge) return null;
  const z = o > -6.2 ? 17.7 : 17.7 + 2.6 * Math.min(1, Math.max(0, (u - 5.84) / 34.46)); return z <= (top ?? Infinity) ? { z, sx: 0, sy: 0, kind: 'calcada' } : null;
}
const ROOF_WALLS = [[0, -.6, 45.84, -.6, 17.6, 19], [0, 0, 0, -8.4, 17.6, 19.5], [45.84, 0, 45.84, -10.8, 17.6, 23], [0, -8.35, 40.39, -8.35, 17.6, 21.4], [5.84, -6.27, 45.84, -6.27, 17.6, 21.4]].map(([u, o, v, q, z0, z1]) => { const [ax, ay] = ROOF.at(u, o), [bx, by] = ROOF.at(v, q); return { ax, ay, bx, by, z0, z1 }; });
// The part of a body west of x (Sutherland-Hodgman against one line); edges of `front` stay without a wall, the new cut edge gets one
export function westOf(g, x) {
  const p = [], front = [];
  g.p.forEach((a, k) => {
    const b = g.p[(k + 1) % g.p.length], open = g.front.includes(k), put = (v, bare) => { if (bare) front.push(p.length); p.push(v); };
    if (a[0] <= x) put(a, open);
    if (a[0] <= x !== b[0] <= x) put([x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])], open && b[0] <= x);
  });
  return { ...g, p, front };
}
function apron(tris, kit) {
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(tris.flat().flatMap(([x, y, z]) => [x, z, -y]), 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: 'carmo_far_apron', color: new THREE.Color(.37, .325, .26), roughness: .9 })); Object.assign(m.material.defines, kit.defines); m.receiveShadow = true; return m;
}

// a block over four corners (counter-clockwise): top and sides
const box4 = (q, z0, z1) => [[0, 1, 2], [0, 2, 3]].map((t) => t.map((i) => [...q[i], z1])).concat(q.flatMap((a, i) => { const b = q[(i + 1) % 4]; return [[[...a, z0], [...b, z0], [...b, z1]], [[...a, z0], [...b, z1], [...a, z1]]]; }));

// The sides of E5 and E6 to the Santa Justa lift, painted, for the simple form only (east.glb and east2.glb have them modelled): from Rua Áurea and on the lift's terrace other places are the two shown in full, and the bodies had bare walls there (25 December)
const liftSides = (houses) => [['E5', [-75.1, -172.2], [-57.9, -172.5], [5.7, 4.6, 3.4, 2.5, 1.8], [2.2, 5.4, 8.6, 11.8, 15], [true, false]], ['E6', [-57.5, -181.8], [-78.2, -181.4], [1.8, 2.5, 3.6, 4.8, 6.1], [1.7, 5.2, 8.7, 12.2, 15.7, 19.1], [false, true]]].map(([id, a, b, z, bays, corner]) => ({ ...houses.find((f) => f.id === id), id: `${id}s`, a, b, z, bays, corner, shops: undefined, dorm: [], pipe: 0 }));

export async function addCarmoStreets(scene, kit) {
  const [walk, houses, special, gone, light] = await Promise.all([json(new URL('./data/walk.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/special.json', import.meta.url)), json(new URL('./data/bodies.json', import.meta.url)), kit.load('carmo_streets/floor_light.glb')]);
  // sample.glb, w3.glb, west.glb and w5.glb replace W1, W2, W3 and W5; the other special fronts keep the painted version also from near
  // east.glb and east2.glb (east.py, east2.py) replace E1 to E6 and E8
  const own = (f) => /^W[1235]/.test(f.id), west = [...special, ...houses].filter(own), east = (f) => /^E([1-68]|8a)$/.test(f.id), aside = (f) => /^96321689_(aurea|corner)$/.test(f.id), rows = addRows(scene, houses.filter((f) => !east(f) && !own(f) && !aside(f)), { dress: noBack }), south = addRows(scene, houses.filter(aside)), mine = [...houses, ...special].filter(east).concat(liftSides(houses)), rest = special.filter((f) => !own(f) && !east(f)), row = addRows(scene, mine), later = addRows(scene, rest), sample = addRows(scene, west);
  // Rua Áurea stands into the backs of E2 and E3 (place.json there, `replaces`): each of those two is there whole and cut at Áurea's back wall; the cut one shows, and has the name, while Áurea stands
  const under = ['96295426', '96295449'], backs = bodies(gone.filter((g) => !under.includes(g.id) && !g.full), kit), split = gone.filter((g) => under.includes(g.id)).map((g) => ({ name: `carmo_body_${g.id}`, whole: bodies([g], kit), short: bodies([westOf(g, -56.5)], kit) })), cut = split.flatMap((s) => [s.whole, s.short]);
  // Bodies that step back behind their modelled walls while the full version stands (`full` in bodies.json, houses.py: FULL); from afar the body itself is the wall
  let grand = null; const deep = gone.filter((g) => g.full).map((g) => ({ id: g.id, whole: bodies([g], kit), back: bodies([{ ...g, ...g.full }], kit) })); for (const d of deep) { d.back.visible = false; cut.push(d.whole, d.back); }
  // parts/aurea_south builds Grandella's side in Rua Áurea and the first 13 m of Rua da Assunção: while it stands, our body ends at x -57.5 and our two rows there (`south`) rest. Known by a node of its floor.glb
  // By their shapes, not by `visible`: while we rest, app/places.js puts every `visible` back as it was before full() and does not call update(), so `watch` looks too
  let taken = false; const theirs = () => scene.children.some((o) => o.getObjectByName('aurea_south_floor_near_or_far')), big = gone.find((g) => g.id === '96321689'), grandella_ = deep.find((d) => d.id === '96321689'), shapes = [[grandella_.whole, big], [grandella_.back, { ...big, ...big.full }]].map(([m, g]) => [m, m.geometry, bodies([westOf(g, -57.5)], kit)]);
  const look = () => { if (theirs() === taken) return false; taken = !taken; for (const [m, all, short] of shapes) m.geometry = taken ? short.geometry : all; south.far.geometry.setDrawRange(0, taken ? 0 : Infinity); if (taken) south.light(); return true; };
  const swap = (aurea) => { for (const s of split) for (const [m, on] of [[s.whole, !aurea], [s.short, aurea]]) Object.assign(m, { visible: on, name: on ? s.name : '' }); }; swap(false);
  for (const [r, list] of [[rows, houses.filter((f) => !east(f) && !own(f) && !aside(f))], [south, houses.filter(aside)], [row, mine], [later, rest], [sample, west]]) { r.far.geometry.dispose(); r.far.geometry = lightHouses(prepare(list), kit.defines).geometry; }
  for (const r of [row, later, sample]) Object.assign(r.far.material.defines ??= {}, kit.defines);
  const strip = apron(await json(new URL('./data/apron.json', import.meta.url)), kit);      // the city's ground just outside our floor, always seen and walked on
  // Top landing of the lift's southern steps, 1 cm under the real tread. shortcut: only for the lift's simple model of 11:43, whose steps begin half a metre too far in; parts/lift/far.glb of 14:25 has them right, so remove this once that file is online
  const landing = apron(box4([[-79.923,-181.313],[-78.883,-181.344],[-78.813,-178.995],[-79.853,-178.964]], 5.5, 6.09), kit); landing.material.color.setRGB(.13, .135, .145); landing.name = 'carmo landing'; strip.add(landing);
  light.add(strip); canyon(light);
  const wearMap = await new THREE.TextureLoader().loadAsync(new URL('./tex/wear.webp', import.meta.url).href); Object.assign(wearMap, { flipY: false, premultiplyAlpha: false, anisotropy: 8 }); wear(light, wearMap);
  const paveMap = await new THREE.TextureLoader().loadAsync(new URL('./tex/pave.webp', import.meta.url).href); Object.assign(paveMap, { flipY: false, anisotropy: 8 }); let shared = null;
  const ground = kit.floor(light, /^carmo_far/, KINDS);
  backs.material.shadowSide = THREE.DoubleSide;      // their back walls and roofs face the sun: without this only the thin front casts shade, and a line of light runs along its foot
  for (const m of cut) m.material.shadowSide = THREE.DoubleSide;
  const some = await pictures((n) => WAY.includes(n)), way = addPassage(kit, some); scene.add(light, backs, way, ...cut);
  scene.add(strip);
  const picture = await new THREE.TextureLoader().loadAsync(new URL('./tex/mirror.webp', import.meta.url).href); Object.assign(picture, { colorSpace: THREE.SRGBColorSpace, wrapS: THREE.RepeatWrapping, anisotropy: 8 });
  const looks = { glass: mirrorLook(picture), mirror: mirrorLook(picture, 'mirror') };
  const mirrored = (g) => { g.traverse((o) => { if (!o.isMesh) return; if (/carmo_shopglass|GLASS/i.test(o.material.name) || o.name.endsWith('_glass')) o.material = looks.glass; else if (o.material.name === 'carmo_mirror') o.material = looks.mirror; }); return g; };
  let real = [], job = 0, over = false;
  let tick = 0; const blank = (off) => scene.traverse((o) => { if (/^armazens_carmo_side_(?!tile)/.test(o.name)) o.visible = !off; });
  const show = (on) => { light.visible = sample.far.visible = row.far.visible = !on; if (grand) { later.far.visible = !on; grand.visible = on; } for (const d of deep) { d.back.visible = on && (d.id !== '96321689' || !!grand); d.whole.visible = !d.back.visible; } };
  const watch = setInterval(look, 500); watch.unref?.();      // unref: only in Node, so that a check ends
  return {
    ground: (x, y, top) => roofWalk(x, y, top) ?? passage(x, y, top) ?? ground(x, y, top) ?? flights(x, y, top), // shortcut: walking stays on the light floor, whose heights are the full one's within 2 cm
    walls: walk.walls.flatMap(gap).map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })).concat(ROOF_WALLS, sides()),
    posts: walk.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full(eye) {
      const my = ++job, got = await Promise.all(['floor', 'sample', 'east', 'east2', 'w3', 'west', 'w5'].map((n) => kit.load(`carmo_streets/${n}.glb`)));
      shared ??= { ...some, ...await pictures((n) => !WAY.includes(n)) };
      await rows.full(eye); if (!taken) await south.full(eye);
      if (over || my !== job) return got.forEach((g) => kit.drop(g));
      real = got; for (const g of got.slice(1)) mirrored(g).traverse((o) => { if (/^carmo_((east|west)_)?goods$/.test(o.material?.name)) Object.assign(o.material, { transparent: false, depthWrite: true, alphaTest: .4, needsUpdate: true }); });      // behind glass that is see-through itself: cut out, not blended
      if (!grand) { const own = (name, color) => { const t = shared[name].clone(); if (color) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
        grand = canyon(grandella(special.find((f) => f.id === 'E7'), { glass: looks.glass, defines: kit.defines, stone: { map: own('stone2_color', true), normalMap: own('stone2_normal') } })); scene.add(grand); }
      const floor = {}; got[0].traverse((o) => { if (o.isMesh && o.material.name === 'carmo_light') Object.assign(floor, { light_color: o.material.map, light_normal: o.material.normalMap }); });
      for (const g of got) canyon(grain(railings(lend(g, shared, floor)), shared)); wear(got[0], wearMap, paveMap);
      const signs = {}; got[2].traverse((o) => { if (/^(sign_optica|brand_multiopticas)/.test(o.name)) signs[o.name.slice(0, 5)] = o; }); if (signs.sign_) signs.sign_.visible = !signs.brand;      // ÓPTICA only where the shop's own name is left out
      const far = got[1].getObjectByName('sample_capital_2'), lean = got[4].getObjectByName('w3_capital'); if (far && lean) { const c = lean.clone(); c.position.set(0, 0, 0); c.quaternion.identity(); far.add(c); }      // the capital beside W3's own arches is only a place in sample.glb and takes their version: half the triangles
      scene.add(...got);
      show(true);
    },
    light() { job++; real.forEach((g) => kit.drop(g)); real = []; rows.light(); south.light(); show(false); blank(false); },
    update(eye) {
      const turned = tick % 30 === 0 && look(); if (tick % 30 === 0 && !taken && real.length) south.full(eye);      // does nothing when they stand already; Áurea may have gone while we rested
      const aurea = scene.children.some((o) => o.getObjectByName('far_WS')), moved = split.some((s) => s.whole.visible === aurea);      // far_WS: a node of aurea/far.glb, in the scene as long as that place stands
      if (moved) swap(aurea);
      rows.update(eye); if (!taken) south.update(eye);
      // Chiado closes the end of our E8 with a blank wall until the real one is there (parts/chiado, armazens_carmo_side_*); its roof stays. Looked up now and then, because Chiado comes and goes by itself
      if (tick++ % 30 === 0) blank(real.length > 0);
      return moved || turned;
    },
    dispose() { over = true; clearInterval(watch); this.light(); for (const r of [rows, south, row, later, sample]) r.dispose(); kit.drop(light); picture.dispose(); wearMap.dispose(); paveMap.dispose(); for (const t of Object.values(shared ?? some)) t.dispose(); for (const m of Object.values(looks)) m.dispose(); for (const [, all, short] of shapes) { all.dispose(); short.geometry.dispose(); } for (const m of [backs, way, ...way.children, ...cut]) { scene.remove(m); m.geometry.dispose(); m.material.map?.dispose(); m.material.normalMap?.dispose(); m.material.dispose(); } if (grand) { scene.remove(grand); grand.traverse((o) => { if (!o.isMesh) return; o.geometry.dispose(); if (o.material !== looks.glass) { o.material.map?.dispose(); o.material.normalMap?.dispose(); o.material.dispose(); } }); } scene.remove(strip); for (const m of [strip, landing]) { m.geometry.dispose(); m.material.dispose(); } },
  };
}
