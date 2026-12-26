// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Avenida da Liberdade as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"). A kilometre long: floor and hand-made houses come and go by section while one walks, small things and trees stand as copies that are dealt out again every few metres.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows, complete, farMesh, walls } from '../chiado/rows.js';
import { modern } from './modern.js';
import { mark, material as afarLook } from './afar.js';
import { offices as officeGlass } from '../windows/offices.js';
import { offices as slabs } from '../walls/offices.js';
import { addStairs } from '../stairs/stairs.js';
import { alegria } from '../stairs/orders.js';
import { glaze } from '../windows/glass.js';
import { sideWalls } from '../holes/side.js';
import { wearModel } from '../walls/wear.js';
import { lay, shade } from '../ground/lay-next.js';
import { earth } from '../ground/earth.js';
import { mow } from './lawn.js';
import { kerb } from '../kerb/kerb.js';
import { clipped, posters, slabs as walled, twin } from './street.js';

const ACROSS = 0;      // new window glass of parts/windows: metres to the houses on the other side, which it mirrors: 80. 0: off, until windows' speed runs in three streets are accepted (docs/steps/next.md, 23 December)
const NEAR = 150, FAR = 230, STEP = 5;                  // metres along the avenue at which a section comes and goes; metres one walks before copies are dealt out again
// per kind: near version up to here, further version up to there
const TREE = /^(plane|nettle|date_palm|washingtonia|coral|oak)/, REACH = { coral: [31, 85], oak: [31, 85], plane: [18, 57], nettle: [18, 57], date_palm: [36, 85], washingtonia: [36, 85], lamp: [28, 260], mast: [25, 300], bench: [17, 130], fence: [12, 62], bollard: [18, 80], bin_: [18, 90], hedge: [30, 220], signal: [30, 160], kiosk: [45, 400], booth: [45, 400], clump: [6, 50], panel: [26, 200], stop: [26, 90], sign: [26, 140], litter: [15, 42], memorial: [70, 2000], yew: [40, 400], bust: [40, 200] };
const STONES = { only: /^av_(asphalt|sett|field|rosette|ribbon|kerb|join|band|marques|ship|soil|grass)$/, skip: /^$/ };      // no blue floor in the shade (parts/ground); every section of the floor wears these materials of stuff.glb
// parked cars on the house side of the side lanes (parts/kerb), the way the traffic goes; the lines come from cache/tools/lines.py
const PARKED = [[[-153.47, 511.77], [-167.52, 559.95], [-169.82, 567.99], [-179.21, 600.10]], [[-302.30, 733.48], [-273.79, 633.46]], [[-267.44, 903.54], [-293.0, 991.4]], [[-391.64, 1038.68], [-371.67, 969.51]]], SHAPES = ['hatch', 'suv', 'saloon'];      // three of the kit's six shapes: each one costs draws
const ALONG = [[-160, 400], [-187, 496], [-177, 499], [-150, 403]];      // asphalt with stones, repairs and wheel tracks like the other streets (parts/ground lay()) instead of soft clouds; it wants an outline: a piece of the avenue gives the direction, walls and their dirt we leave out, so its picture of distances stays tiny
const get = async (u) => (await fetch(u)).json();

// Copies of one mesh, dealt out anew from a list of matrices. With a sphere round them: a kind that is all behind the camera (the avenue seen from over the join) is not drawn
class Copies {
  constructor(scene, parts, most, shadow) { this.most = most; this.meshes = parts.map(({ geometry, material }) => { const m = new THREE.InstancedMesh(geometry, material, most); m.count = 0; m.frustumCulled = false; m.castShadow = shadow; m.receiveShadow = true; m.matrixAutoUpdate = false; scene.add(m); return m; }); this.n = 0; }
  start() { this.n = 0; }
  put(e, o) { if (this.n < this.most) { for (const m of this.meshes) m.instanceMatrix.array.set(e, 16 * this.n); this.n++; } }
  end() { for (const m of this.meshes) { m.count = this.n; m.visible = this.n > 0; m.frustumCulled = this.n > 0; if (this.n) m.computeBoundingSphere(); m.instanceMatrix.clearUpdateRanges(); m.instanceMatrix.addUpdateRange(0, 16 * this.n); m.instanceMatrix.needsUpdate = true; } }
  dispose() { for (const m of this.meshes) { m.removeFromParent(); m.dispose(); } }
}
const each = (o, f) => o.traverse((m) => m.isMesh && f(m));

// Bed plants grow out of the ground between 44.5 and 32 m: copies are dealt out every STEP metres up to REACH.clump, so one that comes in (50 - 5 = 45 m at the nearest) is still of size nothing and none pops up
const rise = (m) => { if (m.userData.rise) return; m.userData.rise = true; const make = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => `avenida rise ${key}`; m.needsUpdate = true;
  m.onBeforeCompile = (s, r) => { make.call(m, s, r); const at = '#include <begin_vertex>'; if (!s.vertexShader.includes(at)) throw new Error('avenida/near.js: three.js changed, no begin_vertex'); s.vertexShader = s.vertexShader.replace(at, `${at}
#ifdef USE_INSTANCING
  transformed *= 1. - smoothstep(32., 44.5, distance((modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xz, cameraPosition.xz));
#endif`); }; };
// ?nobrands: shop names go before anything is joined
const nameless = (root) => { if (!new URLSearchParams(globalThis.location?.search).has('nobrands')) return root; const out = []; root.traverse((o) => /^brand_/.test(o.name) && out.push(o)); for (const o of out) { o.removeFromParent(); each(o, (m) => m.geometry.dispose()); } return root; };
// A geometry as plain floats, in world coordinates: colours come as bytes in one file and words in another, and only like arrays merge
const flat32 = (m, keep) => { const g = new THREE.BufferGeometry(); for (const [k, a] of Object.entries(m.geometry.attributes)) { if (keep && !keep.includes(k)) continue; const out = new Float32Array(a.count * a.itemSize); for (let i = 0; i < a.count; i++) for (let c = 0; c < a.itemSize; c++) out[i * a.itemSize + c] = a.getComponent(i, c); g.setAttribute(k, new THREE.BufferAttribute(out, a.itemSize)); } if (m.geometry.index) g.setIndex(m.geometry.index.clone()); return g.applyMatrix4(m.matrixWorld); };
// ... and where only some carry an opacity with the colour, the others get a full one
const merged = (parts) => { if (parts.some((g) => g.attributes.color?.itemSize === 4)) for (const g of parts) { const c = g.attributes.color; if (c?.itemSize !== 3) continue; const out = new Float32Array(c.count * 4).fill(1); for (let i = 0; i < c.count; i++) out.set(c.array.subarray(3 * i, 3 * i + 3), 4 * i); g.setAttribute('color', new THREE.BufferAttribute(out, 4)); } return mergeGeometries(parts); };
const OTHERS = { west: 'avenida_water', east: 'avenida_water', ponds: 'avenida_water', memorial: 'memorial', statues_north: 'writers', statues_south: 'writers_south' }, folder = (h) => OTHERS[h.file] ?? 'avenida';      // grottoes, ponds, war memorial and statues are other sessions'
// Statues that share one file (`at` in data/things.json, statues.py) become one mesh each, so that only those close by cost their triangles: child k of the result is the statue at at[k]
const apart = (root, at) => { const each_ = at.map(() => new THREE.Group()), list = []; each(root, (m) => list.push(m)); for (const m of list) { const p = m.geometry.attributes.position, I = m.geometry.index.array, by = at.map(() => []); for (let i = 0; i < I.length; i += 3) { const d = at.map(([x, y]) => Math.hypot(p.getX(I[i]) - x, p.getZ(I[i]) + y)); by[d.indexOf(Math.min(...d))].push(I[i], I[i + 1], I[i + 2]); }
  by.forEach((idx, k) => { if (!idx.length) return; const used = new Map(), g = new THREE.BufferGeometry(); for (const i of idx) if (!used.has(i)) used.set(i, used.size); for (const [n, a] of Object.entries(m.geometry.attributes)) { const out = new Float32Array(used.size * a.itemSize); for (const [i, j] of used) for (let c = 0; c < a.itemSize; c++) out[j * a.itemSize + c] = a.getComponent(i, c); g.setAttribute(n, new THREE.BufferAttribute(out, a.itemSize)); } g.setIndex(idx.map((i) => used.get(i)));
    const one = new THREE.Mesh(g, m.material); one.name = m.name; one.castShadow = one.receiveShadow = true; one.matrixAutoUpdate = false; each_[k].add(one); }); m.removeFromParent(); m.geometry.dispose(); } root.add(...each_); return each_; };
// All meshes of a hand-made house that share a material become one: one draw call a material
function joined(root) {
  root.updateMatrixWorld(true); const by = new Map(); each(root, (m) => { if (!by.has(m.material)) by.set(m.material, []); by.get(m.material).push(m); });
  for (const [material, list] of by) { const keep = Object.keys(list[0].geometry.attributes).filter((k) => list.every((m) => m.geometry.attributes[k]));
    const one = merged(list.map((m) => flat32(m, keep))); if (!one) { for (const m of list) m.castShadow = m.receiveShadow = true; continue; }      // cannot be joined: stays as it came
    for (const m of list) { m.removeFromParent(); m.geometry.dispose(); } const m = new THREE.Mesh(one, material); m.name = material.name; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; root.add(m); }
}

// Everything seen from far (painted rows, offices, the hand-made houses' far versions) is one mesh a file or section, each drawn again for the shadow:
// those whose plain materials look alike are drawn as one. The originals stay (their .visible is still switched) but on no layer
const look = (o) => { const m = o.material; return m.map || m.normalMap || m.transparent ? m.uuid : [m.type, m.color.getHex(), m.emissive?.getHex(), m.emissiveIntensity, m.roughness, m.metalness, m.side, m.vertexColors, Object.keys(m.defines ?? {}), o.castShadow, o.receiveShadow, Object.keys(o.geometry.attributes).sort()].join(); };
const seen = (o) => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
function crowd(list, scene) {
  let homes = [], herds = [];
  const drop = () => { for (const h of herds) { h.one.removeFromParent(); h.one.geometry.dispose(); } for (const o of homes) o.layers.mask = o.userData.mask; homes = []; herds = []; };
  return { drop, update() {
    const now = list();
    if (now.length !== homes.length || now.some((o, i) => o !== homes[i])) { drop(); homes = now; const by = new Map(); for (const o of homes) { o.userData.mask = o.layers.mask; if (!o.geometry.attributes.position?.count) continue; const k = look(o); if (!by.has(k)) by.set(k, []); by.get(k).push(o); }
      for (const all of by.values()) { if (all.length < 2) continue; const parts = all.map((o) => { o.updateWorldMatrix(true, false); return flat32(o); }), g = merged(parts); if (!g) continue;
        const one = new THREE.Mesh(g, all[0].material); one.name = all[0].name; one.castShadow = all[0].castShadow; one.receiveShadow = all[0].receiveShadow; one.matrixAutoUpdate = false; scene.add(one); for (const o of all) o.layers.disableAll(); herds.push({ all, parts, one, was: '' }); } }
    for (const h of herds) { const on = h.all.map((o) => +seen(o)).join(''); if (on === h.was) continue; h.was = on; const I = h.one.geometry.index; let n = 0, first = 0; h.parts.forEach((g, i) => { if (on[i] === '1') for (const k of g.index.array) I.array[n++] = first + k; first += g.attributes.position.count; }); I.needsUpdate = true; h.one.geometry.setDrawRange(0, n); h.one.visible = n > 0; }
  } };
}

import { pondWater, pondFlow } from '../avenida_water/water.js';
export async function addAvenida(scene, kit) {
  const own = (o) => { const m = new THREE.MeshStandardMaterial(o); Object.assign(m.defines, kit.defines); return m; };      // materials made here need the page's sun shadow
  const matt = (was, much) => { const m = new THREE.MeshPhysicalMaterial(); THREE.MeshStandardMaterial.prototype.copy.call(m, was); m.defines = { ...was.defines, PHYSICAL: '' }; m.onBeforeCompile = was.onBeforeCompile; m.customProgramCacheKey = was.customProgramCacheKey; m.specularIntensity = much; plain.push(m); return m; };      // the same material that mirrors less of the open sky the page lends to everything, also to what stands under trees
  // a pond under trees mirrors crowns and gaps of sky, not the open sky the page lends to everything (photos 267, 405): the mirrored ray is followed up to the leaves, 9 m above
  const under = (m) => { const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = (s, r) => { was.call(m, s, r); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
{ vec3 q = inverseTransformDirection(reflect(-normalize(vViewPosition), normalize(mix(nonPerturbedNormal, normal, .3))), viewMatrix), p = cameraPosition - (vec4(vViewPosition, 0.) * viewMatrix).xyz; vec2 c = (p + q * 9. / max(q.y, .12)).xz;
  float leaf = sin(c.x * .9 + 2. * sin(c.y * .37)) + sin(c.y * 1.1 + 2. * sin(c.x * .43)) + .6 * sin(c.x * 3.1 + c.y * 2.3) + .5 * sin(c.y * 5.3 - c.x * 4.1) + .4 * sin(c.x * 9.7 + c.y * 8.1);
  radiance *= mix(vec3(.10, .13, .05), vec3(.55), smoothstep(.4, 2.6, leaf)); }`); }; m.customProgramCacheKey = () => key + 'avunder'; return m; };
  // trees.py lays the trunk of a middle tree on the leaf sheet (bark strip at its foot, uv.y > .93), so the page's sun through leaves turns it golden: here it gets a plain material of its own.
  // The strip smeared sideways and was tinted mint (mid= in trees.py), so the trunk wears the near tree's bark, once round and 1.6 m along; TONE undoes BARK_MID and that tint.
  const TONE = { plane: [.95, .80, .65] };
  const barked = (root) => { const trunks = []; each(root, (m) => /_mid/.test(m.name + m.parent.name) && /leaf/.test(m.material.name) && !m.userData.barked && trunks.push(m));
    for (const m of trunks) { const g = m.geometry, uv = g.attributes.uv, I = g.index.array, wood = [], leaf = []; for (let i = 0; i < I.length; i += 3) (uv.getY(I[i]) > .93 && uv.getY(I[i + 1]) > .93 ? wood : leaf).push(I[i], I[i + 1], I[i + 2]); m.userData.barked = true; if (!wood.length) continue;
      const kind = m.material.name.replace('trees_leaf_', ''), near = looks['trees_' + kind], bark = looks['bark_' + m.material.name] ??= own({ map: near?.map ?? m.material.map, normalMap: near?.normalMap ?? null, vertexColors: true, roughness: .92, color: near ? new THREE.Color(...(TONE[kind] ?? [.81, .81, .81])) : new THREE.Color().setScalar(.65) }), w = new THREE.BufferGeometry();
      if (near) { const y = g.attributes.position, own_ = uv.clone(), V = wood.map((i) => uv.getY(i)), lo = V.reduce((a, b) => Math.min(a, b)), hi = V.reduce((a, b) => Math.max(a, b)); for (const i of new Set(wood)) own_.setXY(i, (uv.getY(i) - lo) / (hi - lo), y.getY(i) / 1.6); g.userData.bark = own_; } for (const [k, a] of Object.entries(g.attributes)) w.setAttribute(k, k === 'uv' && g.userData.bark || a); w.setIndex(wood); g.setIndex(leaf); if (!plain.includes(bark)) plain.push(bark); bark.name = 'av_bark';
      const one = new THREE.Mesh(w, bark); one.name = m.name; one.position.copy(m.position); one.quaternion.copy(m.quaternion); one.scale.copy(m.scale); one.userData.barked = true; m.parent.add(one); } };
  // flat tree pictures seen edge-on were a vertical streak, the seam down every far tree: faded (parts/props/NOTES.md, FADE)
  const fade = (root) => each(root, (m) => { const was = m.material; if (!/^trees_far/.test(was.name)) return; let f = looks['fade_' + was.name]; if (!f) { f = looks['fade_' + was.name] = was.clone(); f.defines = { ...was.defines }; const before = was.onBeforeCompile, key = was.customProgramCacheKey();
      f.onBeforeCompile = (s, r) => { before.call(f, s, r); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.a *= smoothstep(.2, .55, abs(dot(normalize(cross(dFdx(vViewPosition), dFdy(vViewPosition))), normalize(vViewPosition))));\nif (diffuseColor.r > diffuseColor.g) { float b = dot(diffuseColor.rgb, vec3(.3, .5, .2)); diffuseColor.rgb = b * vec3(1.05, 1., .82); }'); }; f.customProgramCacheKey = () => key + 'avfade2'; plain.push(f); } m.material = f; });
  const bare = (o) => { o.removeFromParent(); each(o, (m) => m.geometry.dispose()); };
  const giveBack = (g) => { each(g, (m) => { m.material = m.userData.own ?? m.material; }); if (g.userData.more) kit.drop(g.userData.more); kit.drop(g); };      // floor sections borrow the materials of stuff.glb: drop() would free their pictures too; houses with new glass (parts/windows) give up the old glass's picture only with its material back
  const [T, H, bodies, fronts, light, afar] = await Promise.all([get(new URL('./data/things.json', import.meta.url)), get(new URL('./data/height.json', import.meta.url)), get(new URL('./data/bodies.json', import.meta.url)), get(new URL('./data/houses.json', import.meta.url)), kit.load('avenida/light.glb'), kit.load('avenida/afar.glb')]);
  const looks = {}, plain = [], twins = [], afarLooks = {}; let yard = null;
  const weathered = (g) => each(g, (m) => { if (!/_wall$/.test(m.material.name)) return; mark(m); const side = m.material.side, l = afarLooks[side] ??= Object.assign(afarLook(kit.defines), { side }); if (!plain.includes(l)) plain.push(l); m.material = l; });      // far versions of the houses: windows, weather and railings by afar.js
  const low = addStairs(scene, kit, alegria(await get('/parts/stairs/data/alegria.json')));      // garden walls at Praça da Alegria, 10 m outside our outline: the square belongs to no place; only with the city's ground from build far-2200 on
  fade(afar);      // twins: materials made here with the pictures of one of stuff.glb. The page swaps a picture for a larger or smaller one and throws the old away; a twin on no mesh at that moment kept the dead one (white or black water)
  const su = (x, y) => { const a = x - H.o[0], b = y - H.o[1]; return [a * H.a[0] + b * H.a[1], a * H.a[1] - b * H.a[0]]; };      // as map.py
  const green = own({ name: 'av_park', vertexColors: true, roughness: 1 }), park = new THREE.Group(); const patch = new THREE.BufferGeometry(); patch.setAttribute('position', new THREE.Float32BufferAttribute(T.gaps.flatMap((t) => [0, 3, 6].flatMap((i) => [t[i], t[i + 2], -t[i + 1]])), 3)); patch.setAttribute('color', new THREE.Float32BufferAttribute(T.gaps.flatMap((t) => [0, 1, 2].flatMap(() => [[.27, .25, .21], [.065, .11, .026], [.33, .32, .29]][t[9]])), 3)); patch.computeVertexNormals(); const hole = new THREE.Mesh(patch, green), theirs = kit.floor(hole, /av_park/); park.add(hole);      // gaps.py: the city's ground that went with the park, but lies outside it, and under the ways through houses
  scene.add(park); hole.receiveShadow = true;
  T.hand.push({ file: 'ponds', s: 16, span: [-76, 109] });      // or in data/things.json
  scene.add(light); const floors = T.cuts.slice(1).map((_, i) => light.getObjectByName('light_' + i)); each(light, (m) => { m.receiveShadow = true; m.geometry.computeVertexNormals(); });
  const offices = fronts.filter((f) => f.style && f.style !== 'marques'), inPart = (f, i) => i === Math.max(0, T.cuts.findLastIndex((c, k) => k < T.cuts.length - 1 && f.s >= c)), officesFar = floors.map((_, i) => { const m = farMesh(offices.filter((f) => inPart(f, i)).map(complete)); Object.assign(m.material.defines, kit.defines); scene.add(m); return m; }); let officesNear = [];      // both lists by section
  const wetted = (g) => each(g, (m) => { if (m.material.name === 'pond_water') { pondWater(m.material); m.castShadow = false; } });
  const rows = addRows(scene, fronts.filter((f) => !f.style), { windows: ACROSS }), far = await Promise.all(T.hand.map(async (h) => { const g = await kit.load(h.file === 'figures' ? 'pombal/far.glb' : `${folder(h)}/${h.file}_far.glb`); joined(nameless(g)); if (h.file === 'ponds') wetted(g); if (folder(h) === 'avenida' && h.file !== 'figures') weathered(g); if (h.at) h.light = apart(g, h.at); scene.add(g); return g; })), farMeshes = []; for (const g of far) each(g, (m) => farMeshes.push(m));
  // the houses round the Marques are seen whole from across the square: in full from s 600 on, further down the painted stand-in
  const round = fronts.filter((f) => f.style === 'marques'), roundMesh = modern(round, own({ vertexColors: true, roughness: .8 }), officeGlass(own({ vertexColors: true, roughness: .06, metalness: 0 }), ACROSS)); scene.add(...roundMesh); const roundFar = farMesh(round.map(complete)); Object.assign(roundFar.material.defines, kit.defines); scene.add(roundFar);
  const painted = crowd(() => [...(rows.group.visible ? rows.group.children.filter((o) => o.name === 'rows_far') : []), ...officesFar, roundFar, ...farMeshes], scene);
  // what stands behind the 11 m of the house rows: plain bodies
  const body = new THREE.Group(); body.name = 'avenida_bodies'; { const pos = [], nor = [], col = [], v = new THREE.Vector3(), tone = [[.27, .15, .10], [.45, .42, .37]];      // roof, wall
    for (const { ring, z0, z1 } of bodies) { const g = new THREE.ExtrudeGeometry(new THREE.Shape(ring.map(([x, y]) => new THREE.Vector2(x, y))), { depth: z1 - z0, bevelEnabled: false }).rotateX(-Math.PI / 2).translate(0, z0, 0), p = g.attributes.position, n = g.attributes.normal;
      for (const { start, count, materialIndex } of g.groups) for (let i = start; i < start + count; i++) { pos.push(...v.fromBufferAttribute(p, i)); nor.push(...v.fromBufferAttribute(n, i)); col.push(...tone[materialIndex]); } g.dispose(); }
    const g = new THREE.BufferGeometry(); for (const [k, a] of [['position', pos], ['normal', nor], ['color', col]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, 3)); const m = new THREE.Mesh(g, own({ vertexColors: true, roughness: .9 })); plain.push(m.material); m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; body.add(m); scene.add(body); }
  // their walls on open ground: a picture of windows, 4 by 2 of them (3.2 m by 3.3 m each), so that no bare slab stands in a side street
  { const W = 256, H_ = 128, px = new Uint8Array(W * H_ * 4), pos = [], nor = [], uv = [];
    for (let y = 0; y < H_; y++) for (let x = 0; x < W; x++) { const c = x >> 6, r = y >> 6, X = (x & 63) - 32 + .5, Y = (y & 63), a = Math.abs(X), blind = [0, 38, 0, 24, 30, 0, 46, 0][c + r * 4]; let t = [255, 255, 255];
      if (a < 15 && Y > 11 && Y < 54) t = Y < 14 ? [225, 222, 215] : [250, 246, 238]; if (a < 11 && Y > 14 && Y < 50) t = a < 1 || a > 9.5 || Y > 48 || Y < 16 ? [232, 230, 226] : Y > 50 - blind ? [205, 200, 188] : [92, 102, 112]; px.set([...t, 255], (y * W + x) * 4); }
    for (const { z0, z1, open } of bodies) for (const [ax, ay, bx, by] of open) { const l = Math.hypot(bx - ax, by - ay), n = Math.max(1, Math.round(l / 3.2)) / 4, k = Math.floor((z1 - z0 - 6.2) / 3.3), hi = z1 - .4, lo = hi - k * 3.3; if (k < 1) continue;
      const q = [[ax, lo, -ay, 0, 0], [bx, lo, -by, n, 0], [bx, hi, -by, n, k / 2], [ax, hi, -ay, 0, k / 2]], out = [(by - ay) / l, 0, (bx - ax) / l]; for (const i of [0, 1, 2, 0, 2, 3]) { pos.push(...q[i].slice(0, 3)); uv.push(...q[i].slice(3)); nor.push(...out); } }
    const map = new THREE.DataTexture(px, W, H_); map.wrapS = map.wrapT = THREE.RepeatWrapping; map.colorSpace = THREE.SRGBColorSpace; map.magFilter = THREE.LinearFilter; map.minFilter = THREE.LinearMipmapLinearFilter; map.generateMipmaps = true; map.anisotropy = 8; map.needsUpdate = true;
    const g = new THREE.BufferGeometry(); for (const [k, a, w] of [['position', pos, 3], ['normal', nor, 3], ['uv', uv, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, w)); const mat = own({ map, color: new THREE.Color(.45, .42, .37), roughness: .85, side: THREE.DoubleSide }), m = new THREE.Mesh(g, mat); mat.addEventListener('dispose', () => map.dispose()); plain.push(mat); m.receiveShadow = true; m.matrixAutoUpdate = false; m.name = 'avenida_windows'; body.add(m); }
  // end walls of the hand-built houses 49, 29 and 26 (their own face inwards: nothing to see from the side streets), with the line of their roofs, and strips on the ends of 29, which stands 10 cm before its neighbours; last: the slot beside the hotel at the public stair
  const ends = sideWalls([{ a: [-246.26, 478.69], b: [-242.70, 466.19], z: 28, top: [[0, 29.9], [.5, 29.9], [1.9, 35.4], [8, 39.4], [13, 39.6]], windows: 2, roof: false }, { a: [-237.63, 449.08], b: [-225.39, 452.56], z: 28, top: [[0, 39.6], [5, 39.4], [11.1, 35.4], [12.6, 29.9]], windows: 0, roof: false, pipe: false },
    { a: [-231.37, 427.67], b: [-218.99, 431.21], z: 28, top: [[0, 36.6], [4, 36.4], [11.3, 33.2], [12.5, 28.8]], windows: 0, roof: false, pipe: false }, { a: [-127.89, 438.36], b: [-114.56, 442.12], z: 6.4, top: [[0, 25.5], [.7, 25.5], [1.1, 29.9], [6.3, 32.1], [13.8, 31.1]], windows: 0, roof: false, pipe: false },
    { a: [-224.86, 452.8], b: [-225.6, 452.59], z: 6.4, top: 28.8, windows: 0, roof: false, pipe: false }, { a: [-220.8, 430.68], b: [-218.86, 431.22], z: 6.4, top: 28.8, windows: 0, roof: false, pipe: false }, { a: [-344.6, 828.2], b: [-345.3, 826.9], z: 15.5, top: 39.4, windows: 0, roof: false, pipe: false }]);
  { // back of the palace no. 26 towards Largo da Anunciada, seen from the whole Largo: floors, colours and cornices of its side front (no26.py). No photo of it found, the windows are ours
    const a = [-115.42, 469.82], b = [-118.3, 483.12], L = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [d[1], -d[0]], out = { pos: [], nor: [], col: [] }, panes = { pos: [], nor: [], col: [] }, at = (u, o) => [a[0] + d[0] * u + n[0] * o, a[1] + d[1] * u + n[1] * o], STONE = 'c3c1b9';
    const face = (q, o, paint, to = out) => { const c = new THREE.Color('#' + paint).toArray(); for (const k of [0, 1, 2, 0, 2, 3]) { const [x, y] = at(q[k][0], o); to.pos.push(x, q[k][1], -y); to.nor.push(n[0], 0, -n[1]); to.col.push(...c); } }, flat = (u0, z0, u1, z1, o, paint, to) => face([[u0, z0], [u1, z0], [u1, z1], [u0, z1]], o, paint, to);
    const ledge = (z0, z1, o) => { flat(0, z0, L, z1, o, STONE); for (const [z, up] of [[z0, -1], [z1, 1]]) { const q = [[0, 0], [L, 0], [L, o], [0, o]].map(([u, v]) => { const [x, y] = at(u, v); return [x, z, -y]; }); for (const i of up > 0 ? [3, 2, 1, 3, 1, 0] : [0, 1, 2, 0, 2, 3]) { out.pos.push(...q[i]); out.nor.push(0, up, 0); out.col.push(.5, .49, .44); } } };
    face([[0, 25.5], [7, 25.5], [7, 32], [0, 31]], 0, '6f6d69'); face([[7, 25.5], [12.8, 25.5], [12.3, 29.8], [7, 32]], 0, '6f6d69'); flat(0, 6.4, L, 11.5, 0, STONE); flat(0, 11.8, L, 25.1, 0, 'b0604f'); ledge(11.5, 11.8, .14); ledge(20.85, 21.6, .5); ledge(25.1, 25.5, .36);
    for (const u of [4.2, 7.6, 11]) for (const [z0, z1] of [[8.35, 10.45], [12.4, 15.25], [17.4, 20.1], [22.7, 24.45]]) { flat(u - .85, z0 - .22, u + .85, z1 + .24, .05, STONE); flat(u - .62, z0, u + .62, z1, .08, 'd9d6cd', panes); const m = z0 + .62 * (z1 - z0); for (const [p, q] of [[-.55, -.03], [.03, .55]]) for (const [s, t] of [[z0 + .07, m - .03], [m + .03, z1 - .07]]) flat(u + p, s, u + q, t, .11, '39424a', panes); }
    // the panes apart: glass gets no dirt of the wall and shines a little
    for (const [part, worn] of [[out, true], [panes, false]]) { const g = new THREE.BufferGeometry(); for (const [k, v] of [['position', part.pos], ['normal', part.nor], ['color', part.col]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, 3)); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ name: worn ? 'side_plaster' : 'side_panes', vertexColors: true, roughness: worn ? .94 : .3, metalness: 0 })); m.name = 'palace_back'; m.castShadow = worn; m.receiveShadow = true; ends.add(m); if (worn) wearModel(ends, (o) => o === m && { kind: 'plaster', much: 1, ground: 6.7 }); } }
  for (const m of ends.children) { m.material.defines = { ...m.material.defines, ...kit.defines }; m.matrixAutoUpdate = false; } scene.add(ends);
  const level = (x, y) => { const [s, u] = su(x, y), i = (s - H.s0) / H.step, j = (u - H.u0) / H.step; if (i < 0 || j < 0 || i >= H.ns - 1 || j >= H.nu - 1) return null; const I = i | 0, J = j | 0, a = i - I, b = j - J, z = H.z, n = H.nu, at = (p, q) => z[p * n + q] / 100; return at(I, J) * (1 - a) * (1 - b) + at(I + 1, J) * a * (1 - b) + at(I, J + 1) * (1 - a) * b + at(I + 1, J + 1) * a * b; };
  const cars = kerb((x, y) => { const z = level(x, y); return z === null ? null : { z }; }, PARKED.map((line) => ({ line, full: .85, vans: 0, bikes: 0, signs: [] })), { open: 1, posts: T.posts.map(([x, y, r]) => ({ x, y, r })) });      // level() is the road itself, pavements lie .12 above it
  for (let i = cars.things.length; i--;) if (!SHAPES.includes(cars.things[i].kind)) { cars.things.splice(i, 1); cars.boxes.splice(i, 1); cars.walls.splice(4 * i, 4); }
  const lie = new THREE.Quaternion(), slope = new THREE.Vector3(), tilted = (x, y) => { const d = 1.5, at = (a, b, z) => level(a, b) ?? z, z = at(x, y, 0); return lie.setFromUnitVectors(up, slope.set(at(x - d, y, z) - at(x + d, y, z), 2 * d, at(x, y + d, z) - at(x, y - d, z)).normalize()); };      // leaves lie on the slope
  // all copies as matrices in the page's frame (y up)
  const kinds = {}, m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), p3 = new THREE.Vector3(), s3 = new THREE.Vector3();
  const BED = ['strap_dark', 'strap', 'mound', 'strap_dark'], things = {};      // the plants of parts/props/beds.glb where place.py put its own four kinds (photos 267, 282, 264); the big ones round the grottoes are flax, every ninth a giant strelitzia; of the leaves by the water only every second, or no earth is seen between them
  for (const [name, list] of Object.entries(T.things)) { const c = /^clump_(\d)_(\d)$/.exec(name); if (!c) { things[name] = list; continue; } list.forEach(([x, y, z, t, k], i) => { const big = c[1] === '0' && k > 1.6, tall = big && i % 9 === 0; if (!big && c[1] < 2 && i % 2) return; (things[`clump_${big ? tall ? 'strelitzia' : 'flax' : BED[c[1]]}_${c[2]}`] ??= []).push([x, y, z, t, big ? k * (tall ? .3 : .42) : k]); }); }
  for (const [name, list] of Object.entries(things)) { const f = name.startsWith('clump') ? 'clump' : name.replace(/(_\d)+$/, ''); kinds[name] = { family: f, x: Float32Array.from(list, (o) => o[0]), y: Float32Array.from(list, (o) => o[1]), m: list.map(([x, y, z, t, k]) => (f === 'fence' ? s3.set(k, 1, 1) : s3.setScalar(k), m4.compose(p3.set(x, z, -y), f === 'litter' ? q4.setFromAxisAngle(up, t).premultiply(tilted(x, y)) : q4.setFromAxisAngle(up, t), s3).toArray())) }; }
  const sets = {}, last = new THREE.Vector3(1e9, 0, 0), named = (root, out = {}) => { each(root, (m) => { let n = m; while (n.parent !== root && !/_(near|mid|far)/.test(n.name)) n = n.parent; (out[n.name] ??= []).push(m); }); return (name) => Object.entries(out).filter(([n]) => n === name || n.startsWith(name + '_')).flatMap(([, v]) => v); };
  const flat = named(afar); for (const [name, k] of Object.entries(kinds)) if (TREE.test(name)) sets[name] = { afar: new Copies(scene, flat(name + '_far'), k.m.length, false) };
  const wood = Object.entries(T.park).map(([name, list]) => { const c = new Copies(scene, flat(name + '_far'), list.length, false), tone = new THREE.Color(); c.start(); list.forEach(([x, y, z, t, k], i) => { const a = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1, b = a * 7.31 % 1; c.put(m4.compose(p3.set(x, z, -y), q4.setFromAxisAngle(up, t), s3.set(k * (.85 + .4 * b), k * (.75 + .5 * a), k * (.85 + .4 * b))).elements); for (const m of c.meshes) m.setColorAt(i, tone.setRGB(.7 + .55 * a, .75 + .45 * b, .7 + .3 * a)); }); c.end(); return c; });      // Parque Eduardo VII, only looked at
  const deal = (eye) => {
    for (const [name, k] of Object.entries(kinds)) { const set = sets[name]; if (!set) continue; const [a, b] = REACH[k.family], full = !!set.near; for (const c of Object.values(set)) c.start();
      for (let i = 0; i < k.m.length; i++) { const d = Math.hypot(k.x[i] - eye.x, k.y[i] + eye.z); (full && d < a ? set.near : full && d < b ? set.mid : set.afar)?.put(k.m[i]); }
      for (const c of Object.values(set)) c.end(); }
    for (const c of wood) for (const m of c.meshes) m.count = Math.ceil(c.n * Math.min(1, Math.max(.12, .12 + .88 * (su(eye.x, -eye.z)[0] - 600) / 350)));      // from the lower avenue an eighth fills the hill, all of them from s 950 on
    last.copy(eye);
  };
  deal(last);
  const sections = floors.map((f, i) => ({ i, f, from: T.cuts[i], to: T.cuts[i + 1], real: null, busy: false })), hand = T.hand.map((h, i) => ({ ...h, far: h.at ? {} : far[i], real: null, busy: false }));      // statues switch one by one (`alone`), never as a group
  const steps = kit.floor(new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(T.terrace.flat().flatMap(([x, y, z]) => [x, z, -y]), 3)), new THREE.MeshBasicMaterial({ name: 'steps' })), /steps/);
  const RIM = [[0, 0], ...[0, 1, 2, 3, 4, 5, 6, 7].map((k) => [.15 * Math.cos(k * Math.PI / 4), .15 * Math.sin(k * Math.PI / 4)])];      // place.json hides the simple city's park, for walking too: what is seen there carries (`floors` in place.json). RIM: over the cracks at its edge
  const lawn = (x, y, top) => { for (const [a, b] of RIM) { const h = theirs(x + a, y + b, top); if (h) return h; } return null; };
  // a way through a house (`gate`): the front has a hole there, and two walls run to the yard behind
  const passage = (f) => { const [w] = walls([complete(f)]), L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), d = [(f.b[0] - f.a[0]) / L, (f.b[1] - f.a[1]) / L], at = (x, y) => [f.a[0] + d[0] * x + d[1] * y, f.a[1] + d[1] * x - d[0] * y], line = (p, q) => ({ ...w, ax: p[0], ay: p[1], bx: q[0], by: q[1] }), [g0, g1, , deep] = f.gate; return [line(f.b, at(g1, 0)), line(at(g0, 0), f.a), line(at(g0, 0), at(g0, -deep)), line(at(g1, -deep), at(g1, 0))]; };
  let on = false, gone = false, stuff = null, beds = null, news = false;
  const inside = (x, y) => { let odd = false; for (let i = 0, j = H.outline.length - 1; i < H.outline.length; j = i++) { const [ax, ay] = H.outline[i], [bx, by] = H.outline[j]; if (ay > y !== by > y && x < ((bx - ax) * (y - ay)) / (by - ay) + ax) odd = !odd; } return odd; };
  // one file of ours at a time in the page's loading line, the nearest first: files are unpacked one after the other, and a second place asked for meanwhile must not wait behind all our houses
  const off = (h, s) => h.span ? Math.max(h.span[0] - s, s - h.span[1], 0) : Math.abs(h.s - s);
  let loading = false, here = 0;
  function fetchNext() {
    if (loading || gone || !on || !stuff) return; let best = null, least = Infinity;
    for (const q of sections) { const d = Math.max(q.from - here, here - q.to, 0); if (!q.real && !q.busy && d < NEAR && d < least) { best = () => section(q); least = d; } }
    for (const h of hand) { const d = off(h, here); if (!h.real && !h.busy && d < reach(h) && d < least) { best = () => house(h); least = d; } }
    if (best) { loading = true; best().finally(() => { loading = false; }).then(fetchNext); }
  }
  const reach = (h) => h.file === 'ponds' ? 60 : folder(h) === 'avenida_water' ? 130 : h.file === 'lambertini' ? 26 : /^(heritage|mayer|east\d+|no\d+a?)$/.test(h.file) ? 40 : h.file === 'shop' || h.at ? 60 : 95, CLOSE = 42;
  const alone = (eye) => { for (const h of hand) if (h.at) h.at.forEach(([x, y], k) => { const close = !!h.heavy && Math.hypot(eye.x - x, eye.z + y) < CLOSE; if (h.light[k].visible === close) { h.light[k].visible = !close; news = true; } if (h.heavy) h.heavy[k].visible = close; }); };
  async function section(q) {
    q.busy = true; const g = await kit.load(`avenida/ground_${q.i}.glb`); if (gone || !on) { q.busy = false; return kit.drop(g); }
    each(g, (m) => { m.userData.own = m.material; m.material = looks[m.material.name] ?? m.material; m.geometry.computeVertexNormals(); m.receiveShadow = true; m.castShadow = false; m.matrixAutoUpdate = false; m.updateMatrix(); });
    await kit.ready?.(g).catch(console.error); q.busy = false; if (gone || !on) return giveBack(g);      // our surfaces' shaders are made unseen (app/places.js); busy until then, or it is loaded twice
    q.ground = kit.floor(g, /av_(asphalt|paint|sett|field|rosette|ribbon|kerb|stone|soil|grass|rim|join|band|black|marques|ship)/); q.real = g; scene.add(g); q.f.visible = false; news = true;
  }
  async function house(h) { h.busy = true; const g = await kit.load(h.file === 'figures' ? 'pombal/top.glb' : `${folder(h)}/${h.file}.glb`), rest = h.file === 'figures' && await kit.load('pombal/groups.glb'); if (rest) { g.add(rest); g.userData.more = rest; } if (gone || !on) { h.busy = false; return giveBack(g); } joined(nameless(g)); if (h.file === 'ponds') wetted(g); const parts = h.at && apart(g, h.at); if (ACROSS && folder(h) === 'avenida' && h.file !== 'marques' && h.file !== 'figures') { each(g, (m) => { m.userData.own = m.material; }); glaze(g, { across: ACROSS, defines: kit.defines }); }
    await kit.ready?.(g).catch(console.error); h.busy = false; if (gone || !on) return giveBack(g); if (parts) h.heavy = parts;      // only now: `alone` hides a statue's far version as soon as there is a near one
    h.jets = null; each(g, (m) => { if (m.material.userData.flow) { h.jets = m.material; m.castShadow = false; } }); h.real = g; scene.add(g); h.far.visible = false; news = true; }
  const place = {
    ground(x, y, top = Infinity) {
      if (!inside(x, y)) return lawn(x, y, top); const step = steps(x, y, top); if (step) return step;      // the monument's terrace lies over our floor
      const [s] = su(x, y); for (const q of sections) if (q.real && s >= q.from - 30 && s <= q.to + 30) { const g = q.ground(x, y, top); if (g) return g; }
      const z = level(x, y); return z === null || z + .12 > top ? lawn(x, y, top) : { z: z + .12, sx: 0, sy: 0, kind: 'calcada' };
    },
    walls: [...low.walls, ...cars.walls, ...[...T.walls, ...T.sides ?? []].map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...rows.walls, ...[...offices, ...round].flatMap((f) => f.gate ? passage(f) : walls([complete(f)]))], posts: T.posts.map(([x, y, r, z0, z1]) => ({ x, y, r, z0, z1 })),
    async full() {
      on = true; await rows.full(); if (!stuff) { stuff = await kit.load('avenida/stuff.glb', { dress: (g) => { lay(g, { outline: ALONG, only: /^av_asphalt$/, skip: /^$/ }); each(g, ({ material: m }) => { if (m.name === 'av_asphalt') Object.assign(m, { roughnessMap: null, metalnessMap: null, roughness: .88, metalness: 0 }); }); shade(g, STONES); earth(g); mow(g); } }); if (gone) return; }
      if (!beds) { beds = await kit.load('props/beds.glb'); if (gone) return; each(beds, (m) => { const c = /^strap_\d/.test(m.name) && m.geometry.attributes.color; if (!c) return; for (let i = 0; i < c.count; i++) c.setXYZ(i, c.getX(i) * .55, c.getY(i) * .85, c.getZ(i) * 1.4); c.needsUpdate = true; }); }      // the bright leaves were neon yellow in the walk's light; needsUpdate: the page has the file on the graphics card already
      for (const g of [stuff, beds]) each(g, (m) => { const n = m.material.name; if (/^(trees|av)_leaf/.test(n) && !m.material.isMeshPhysicalMaterial) m.material = looks[n]?.isMeshPhysicalMaterial ? looks[n] : matt(m.material, .25); looks[n] ??= m.material; });
      if (!looks.av_water.isMeshPhysicalMaterial) { const was = looks.av_water; twins.push([looks.av_water = under(matt(was, .8)), was]); looks.av_water.roughness = .05; looks.av_water.color.setRGB(.72, .72, .55); }
      if (!yard) {      // yard behind the passage at (-155, 567) and gap between the houses at (-391, 1007): the simple city has bare ground there, yard.py; the avenue's own paving goes on without a cut, a little above it
        const t = await get(new URL('./data/yard.json', import.meta.url)); if (gone) return; const was = looks.av_field, mat = own({ map: was.map, normalMap: was.normalMap, color: was.color, roughness: was.roughness, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }), g = new THREE.BufferGeometry(), pt = t.flatMap((q) => [0, 3, 6].map((i) => q.slice(i, i + 3))); twins.push([mat, was]); plain.push(mat);
        g.setAttribute('position', new THREE.Float32BufferAttribute(pt.flatMap(([x, y, z]) => [x, z, -y]), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(pt.flatMap(([x, y]) => ((q) => [q[1] / 3, 1 - q[0] / 3])(su(x, y))), 2)); g.computeVertexNormals(); mat.name = 'av_field'; yard = new THREE.Mesh(g, mat); shade(yard, STONES); yard.name = 'avenida_yard'; yard.receiveShadow = true; yard.matrixAutoUpdate = false; scene.add(yard); }
      barked(stuff); fade(stuff);
      each(beds, (m) => rise(m.material));
      if (!looks.street) { looks.street = true; const parts = named(stuff), own_ = {}, wear = (n, test, change) => { for (const m of parts(n)) if (test.test(m.material.name)) { const k = n.replace(/_(near|far)$/, '') + m.material.name; plain.push(own_[k] ??= change(twin(m.material))); m.material = own_[k]; } };
        for (const e of ['_near', '_far']) { wear('hedge' + e, /leaf/, (m) => clipped(m)); wear('yew' + e, /leaf/, (m) => clipped(m, .75)); } wear('panel_near', /glass/, posters); wear('panel_far', /./, posters); each(stuff, (m) => { if (m.material.name === 'av_stone' && !m.material.userData.walled) walled(m.material).userData.walled = true; });
        for (const e of ['_near', '_far']) for (const { geometry: { attributes: { normal, color } } } of parts('sign' + e)) { for (let i = 0; i < normal.count; i++) if (normal.getZ(i) < -.5) color.setXYZ(i, .15, .155, .16); color.needsUpdate = true; } }      // way signs: grey metal behind, not a second white board
      const all = named(stuff), piece = (n) => { if (!n.startsWith('clump_')) return all(n); const own = []; each(beds, (m) => m.name === n.slice(6).replace('_near', '') && own.push(m)); return own; };      // beds.glb: strap_0 is the near form of strap_0_far
      for (const [name, k] of Object.entries(kinds)) { const set = (sets[name] ??= {}), n = k.m.length; if (set.near) continue; const tree = TREE.test(name); set.near = new Copies(scene, piece(name + '_near'), Math.min(n, 220), name !== 'litter'); set.mid = new Copies(scene, piece(name + (tree ? '_mid' : '_far')), Math.min(n, 700), tree); }
      if (!officesNear.length) { const stone = own({ vertexColors: true, roughness: .75 }), glass = officeGlass(own({ vertexColors: true, roughness: .06, metalness: 0 }), ACROSS); plain.push(stone, glass);
        for (const q of sections) { const mine = offices.filter((f) => inPart(f, q.i)); officesNear.push(modern(mine, stone, glass)); slabs(officesNear.at(-1)[0], mine); await new Promise((r) => setTimeout(r)); if (gone) return; } scene.add(...officesNear.flat()); }
      await cars.load(kit); if (gone || !on) return cars.drop(kit); scene.add(cars.root);
      last.set(1e9, 0, 0); news = true;
    },
    light() { on = false; cars.drop(kit); if (yard) yard.visible = false; rows.light(); painted.drop(); for (const m of officesNear.flat()) bare(m); officesNear = []; for (const m of officesFar) m.visible = true; for (const q of [...sections, ...hand]) if (q.real) { giveBack(q.real); q.real = q.heavy = null; (q.f ?? q.far).visible = true; } for (const h of hand) for (const g of h.light ?? []) g.visible = true; for (const s of Object.values(sets)) for (const l of ['near', 'mid']) { s[l]?.dispose(); delete s[l]; } last.set(1e9, 0, 0); },
    update(eye) {
      if (cars.update(eye)) news = true; rows.update(eye); if (yard) yard.visible = on && (Math.hypot(eye.x + 140, eye.z + 570) < 150 || Math.hypot(eye.x + 400, eye.z + 1006) < 120); low.group.visible = Math.hypot(eye.x + 318, eye.z + 590) < 170; for (const [m, was] of twins) { m.map = was.map; m.normalMap = was.normalMap; } const [s] = su(eye.x, -eye.z);
      here = s; if (on && stuff) for (const q of sections) { const d = Math.max(q.from - s, s - q.to, 0); if (q.real && d > FAR) { giveBack(q.real); q.real = null; q.f.visible = true; } }
      for (const q of [...sections, ...hand]) { const f = q.f ?? q.far; if (q.real && f.visible) { f.visible = false; news = true; } }      // app/places.js puts back what was seen before a rest: a piece that came in meanwhile stands, so its light version stays away
      roundFar.visible = !(roundMesh[0].visible = roundMesh[1].visible = s > 600);
      officesNear.forEach((pair, i) => { const q = sections[i], close = Math.max(q.from - s, s - q.to, 0) < 90; officesFar[i].visible = !close; for (const m of pair) m.visible = close; });
      if (on) for (const h of hand) if (h.real && off(h, s) > reach(h) + 4) { giveBack(h.real); h.real = h.jets = h.heavy = null; h.far.visible = true; } alone(eye);
      for (const h of hand) if (h.file === 'ponds' && h.jets) pondFlow(h.jets, performance.now() / 1000); painted.update(); fetchNext(); for (const h of hand) if (h.jets?.map) h.jets.map.offset.y = (performance.now() / 1000 * h.jets.userData.flow[1]) % 1;
      if (Math.hypot(eye.x - last.x, eye.z - last.z) > STEP) { deal(eye); news = true; }
      const n = news; news = false; return n;
    },
    dispose() { gone = true; place.light(); rows.dispose(); for (const s of Object.values(sets)) for (const c of Object.values(s)) c.dispose(); for (const c of wood) c.dispose(); bare(body); low.dispose(); if (yard) bare(yard); each(ends, (m) => m.material.dispose()); bare(ends); for (const m of roundMesh) { bare(m); m.material.dispose(); } for (const m of [...officesFar, roundFar]) { bare(m); m.material.dispose(); } for (const m of plain) m.dispose(); for (const g of [light, afar, ...far]) kit.drop(g); scene.remove(park); patch.dispose(); green.dispose(); for (const g of [stuff, beds]) if (g) kit.drop(g); },
  };
  return place;
}
