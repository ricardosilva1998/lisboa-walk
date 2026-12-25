// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Palácio de São Bento as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"), after the model of parts/santa_catarina. Main structure, 23 December: plain, right sizes, everything walkable.
// Everything is made in the page: floor.json (ground.py), houses.json and bodies.json (houses.py), palace.js, things.js; figures of the statues session, lamps and far trees (assets.py), near trees parts/trees_lamps/trees_sao_bento.glb.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows } from '../chiado/rows.js';
import { bodies } from '../sao_domingos/near.js';
import { mesh } from '../sao_roque/near.js';
import { M, tint } from '../santa_catarina/things.js';
import { clothe } from '../walls/surfaces.js';
import { lay as wear } from '../ground/lay-next.js';
import { saoBento } from '../windows/zones.js';
import { palace, SHADE } from './palace.js';
import { addThings, FOUNTAIN, LIONS, PALE, TURN } from './things.js';

const KIND = { calcada: 'calcada', sett: 'sett', road_sett: 'sett', asphalt: 'asphalt', gravel: 'loose', kerb: 'calcada', slabs: 'calcada', stair: 'steps', grass: 'grass' };
// colour, picture, size of the picture in metres
const LOOK = { calcada: [[.80, .745, .65], 'stones', 3.05], sett: [[.80, .74, .64], 'sett', 3.1, 1.2], road_sett: [[.50, .48, .46], 'sett', 3.75, 1.41], asphalt: [[.75, .75, .75], 'asphalt', 3], gravel: [[.84, .80, .92], 'gravel', 3], kerb: [[.50, .47, .42]], slabs: [[.80, .76, .69], 'slab', 3], stair: [[.86, .76, .67], 'tread', 4], grass: [[.50, .62, .30], 'cover', 2.5], wall: [[.80, .77, .70], 'wall', 2.4] };
const PICTURES = { stones: ['data/stones_c.webp', 'data/stones_n.webp'], sett: ['data/sett_c.webp', 'data/sett_n.webp'], cover: ['data/cover_c.webp'], wall: ['data/wall_c.webp'], slab: ['data/slab_c.webp'], tread: ['data/tread_c.webp'], asphalt: ['../chiado/tex/asphalt_color.webp'], gravel: ['../castle/tex/gravel.webp'] };      // the last two: table "Ready-made ground" in parts/ground/NOTES.md; without their bumps, the light version may load 3 MB
const WALLS = [{ of: 'sb_palace', look: 'palace_stone', kind: 'stone', much: .25, foot: 20.9, tone: [[.70, .665, .59]] }, { of: 'sb_palace', look: 'palace_stone', kind: 'stone', much: .15, foot: 20.8, tone: [SHADE], box: [-1400, -1000, 100, 500, 20, 29.2] }];      // tone: STONE of palace.js; the row in parts/walls/places.js has another material name and foot
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };

// The rows from afar, lighter: addRows leaves two triangles without area behind every window (its bars) and a flat stone surround .02 m in front of the wall; those, and the ends and undersides of small ledges, cannot be told apart beyond the place's edge
function lean(m) { const g = m.geometry, i = g.index.array, w = g.attributes.awin.array, p = g.attributes.position, keep = [], pane = (k) => k + 6 < i.length && w[4 * i[k + 6] + 2] > 0; for (let k = 0; k < i.length; k += 6) { const q = i.slice(k, k + 6); if (q[0] === q[1] && q[1] === q[2] || pane(k) && !w[4 * q[0] + 2]) continue; const [a, b, c] = [0, 1, 2].map((n) => new THREE.Vector3().fromBufferAttribute(p, q[n])), up = b.sub(a).cross(c.sub(a)), size = up.length(); if (size < .16 || size < 2 && up.y < -.5 * size) continue; keep.push(...q); } m.geometry.setIndex(keep); }

const LION = [{ of: 'sb_stone', look: 'palace_stone', kind: 'stone', much: .15, foot: 10, tone: [LIONS, PALE] }], COPING = [{ of: 'sb_stone', look: 'palace_stone', kind: 'stone', much: .15, foot: 10, tone: [PALE] }];
// clothe() brings the stone's own colour: take ours out, or both are multiplied and the wall turns brown (seen in the page, 24 December)
function own_colour(root, [{ tone: [[r, g, b]] }]) { root.traverse((o) => { if (o.isMesh && o.material.userData.wearMuch) o.material.color.setRGB(1 / r, 1 / g, 1 / b); }); }
// joints run with the palace's front, not with the map's north
function along(g, size) { const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, c = Math.cos(TURN), s = Math.sin(TURN); for (let i = 0; i < p.count; i++) if (n.getY(i) > .5) { const x = p.getX(i), y = -p.getZ(i); uv.setXY(i, (x * c + y * s) / size, (y * c - x * s) / size); } else uv.setXY(i, (p.getX(i) * c - p.getZ(i) * s) / size, p.getY(i) / size); }
// each step darker at the foot of its upright face, treads a little unlike each other: the lines one sees of a stair from below
function steps(o) { const g = o.geometry = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry, p = g.attributes.position, n = g.attributes.normal, c = new Float32Array(3 * p.count); for (let i = 0; i < p.count; i += 3) { const y = [0, 1, 2].map((k) => p.getY(i + k)), low = Math.min(...y), up = Math.abs(n.getY(i)) < .5; for (let k = 0; k < 3; k++) c.fill(up ? y[k] > low + .02 ? .92 : .38 : 1 + .05 * Math.sin(low * 97), 3 * (i + k), 3 * (i + k) + 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); }

export async function addSaoBento(scene, kit) {
  const data = (name) => json(new URL('./' + name, import.meta.url)), picture = async (file, space) => Object.assign(await new THREE.TextureLoader().loadAsync(new URL('./' + file, import.meta.url).href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const [{ outline }, plan, fronts, behind, roofs, few, ...sheets] = await Promise.all([data('place.json'), data('data/floor.json'), data('data/houses.json'), data('data/bodies.json'), data('../roofs/data/sao_bento_bodies.json'), kit.load('sao_bento/data/figures_far.glb'), ...Object.values(PICTURES).map((l) => Promise.all(l.map((f, i) => picture(f, i ? THREE.NoColorSpace : THREE.SRGBColorSpace))))]);
  const maps = Object.fromEntries(Object.keys(PICTURES).map((k, i) => [k, sheets[i]])), own = [], shapes = [], material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  const looks = Object.fromEntries(Object.entries(LOOK).map(([name, [rgb, sheet]]) => { const [map = null, normalMap = null] = maps[sheet] ?? []; return [name, material({ name: 'sb_' + name, map, normalMap, vertexColors: name === 'stair', color: new THREE.Color(...rgb) })]; }));
  const lay = (parts, name, feet) => { const g = Object.assign(new THREE.Group(), { name }); for (const [k, part] of Object.entries(parts)) { const [, , w = 1, h = w] = LOOK[k], o = Object.assign(mesh(k, part, plan.at, looks[k], [w, h]), { name: 'sb_' + k }); if (k === 'stair' || k === 'slabs') along(o.geometry, w); if (k === 'stair') steps(o); shapes.push(o.geometry); g.add(o); if (feet && KIND[k]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ name: k }))); } return g; };
  const feet = new THREE.Group(), floor = lay(plan.mesh, 'sb floor', feet), plain = lay(plan.far, 'sb floor from afar'); floor.visible = false;
  const ground = kit.floor(feet, /./, KIND), rows = addRows(scene, fronts, { near: 14, dense: true, windows: 14, roofs: roofs.map((r) => ({ ...r, fronts: fronts.map((f) => f.id).filter((id) => id.split('_')[0] === r.id.slice(10)) })) }), backs = Object.assign(bodies(behind, kit), { name: 'sb backs' }), things = addThings({ data: plan, material, ground }); rows.far.traverse((o) => o.name === 'rows_far' && lean(o));      // only our own rows: `scene` is the whole city, and a neighbour's houses are not ours to thin out (nor have they awin: with Estrela loaded first this place did not open, 25 December)
  const paint = material({ name: 'sb_palace', vertexColors: true, roughness: .85 }), solid = (g, m, name) => { shapes.push(g); return Object.assign(new THREE.Mesh(g, m), { name, castShadow: true, receiveShadow: true }); };
  const body = palace(null), block = solid(body.stone, paint, 'sb palace from afar');
  const shade = (g) => g.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (!o.material.map) Object.assign(o.material, { metalness: 0, roughness: .9 }); } });      // a model without a material counts as metal
  shade(few);
  const blocks = []; things.far.traverse((o) => o.isMesh && blocks.push(o)); for (const o of blocks) if (!o.geometry.index) o.geometry.setIndex([...Array(o.geometry.attributes.position.count).keys()]); clothe(things.far, LION); own_colour(things.far, LION); things.near.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && o.material.name === 'sb_stone' && !o.geometry.index) o.geometry.setIndex([...Array(o.geometry.attributes.position.count).keys()]); }); clothe(things.near, COPING); own_colour(things.near, COPING); const cut = []; things.near.traverse((o) => { if (o.isMesh && o.material.name === 'sb_stone') { Object.assign(o.material.defines, kit.defines); cut.push(o); } }); things.far.traverse((o) => { if (o.isMesh) { Object.assign(o.material.defines, kit.defines); cut.push(o); } });
  scene.add(plain, floor, backs, block, few, things.near, things.far);
  let real = null, job = 0;
  function raise(carved) { // the palace in full; its carved stone in three levels: to 25 m, to 80 m, beyond
    const kit_ = new Map(); carved.updateMatrixWorld(true); carved.traverse((o) => o.isMesh && kit_.set(o.name, o.geometry));
    const p = palace(kit_), glass = new THREE.MeshStandardMaterial({ name: 'sao_bento_pane', color: 0xffffff, vertexColors: true, roughness: .12 }); Object.assign(glass.defines, kit.defines);
    const group = Object.assign(new THREE.Group(), { name: 'sb palace' }), a = new THREE.Mesh(p.stone, paint), b = new THREE.Mesh(p.panes, glass); a.name = 'sb palace stone'; b.name = 'sb palace panes'; a.castShadow = a.receiveShadow = b.castShadow = b.receiveShadow = true;      // the panes too, or the sun shines through the palace onto both squares
    group.add(a, b); const bare = b.geometry; if (!saoBento(group, kit.defines)) throw new Error('sb: no windows found'); if (b.geometry !== bare) bare.dispose();
    a.geometry.setIndex([...Array(a.geometry.attributes.position.count).keys()]); clothe(group, WALLS); own_colour(group, WALLS); group.traverse((o) => o.isMesh && Object.assign(o.material.defines, kit.defines));      // block stone with rain and soot on the plain wall faces; a cloned material loses its defines
    const skins = []; group.traverse((o) => o.isMesh && skins.push(o));
    const sets = [...new Set(p.copies.map((c) => c.kind))].map((kind) => { const at = p.copies.filter((c) => c.kind === kind).map((c) => ({ m: c.at, x: new THREE.Vector3(0, 30, 0).applyMatrix4(new THREE.Matrix4().copyPosition(c.at)).setY(30), step: 2 })), level = [0, 1, 2].map((l) => { const o = Object.assign(new THREE.InstancedMesh(kit_.get(`${kind}_${l}`), paint, at.length), { name: `sb ${kind} ${l}`, castShadow: true, receiveShadow: true, frustumCulled: false }); group.add(o); return o; }); return { at, level }; });
    const deal = ({ at, level }) => level.forEach((o, l) => { let n = 0; for (const c of at) if (c.step === l) o.setMatrixAt(n++, c.m); o.count = n; o.visible = n > 0; o.instanceMatrix.needsUpdate = true; }); sets.forEach(deal);
    return { group, update(eye) { let any = false; for (const s of sets) { let change = false; for (const c of s.at) { const d = Math.hypot(c.x.x - eye.x, c.x.z - eye.z), l = d < 25 + (c.step < 1 ? 3 : 0) ? 0 : d < 80 + (c.step < 2 ? 5 : 0) ? 1 : 2; if (l !== c.step) { c.step = l; change = true; } } if (change) { deal(s); any = true; } } return any; },
      dispose() { group.removeFromParent(); for (const o of skins) { o.geometry.dispose(); if (o.material !== paint) o.material.dispose(); } for (const s of sets) for (const o of s.level) o.dispose(); } };
  }
  const plainly = (on) => { for (const o of [plain, block, few]) o.visible = on; floor.visible = things.near.visible = !on; };
  const place = {
    ground, things,
    walls: [...plan.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...things.walls, ...body.solids], posts: [...plan.trees.map(([x, y, z]) => ({ x, y, r: .3, z0: z - 1, z1: z + 3 })), ...things.posts],
    async full(eye) {
      if (real) return; const my = ++job, [figures, wood, carved] = await Promise.all([kit.load('sao_bento/data/figures.glb'), kit.load('trees_lamps/trees_sao_bento.glb'), kit.load('sao_bento/data/carved.glb'), rows.full(eye)]);
      if (my !== job) { for (const g of [figures, wood, carved]) kit.drop(g); return; }
      // 700 triangles a tree: the near shapes serve at every distance
      { const w = figures.getObjectByName('temperance').clone(), b = new THREE.Box3().setFromObject(w), c = b.getCenter(new THREE.Vector3()); w.name = 'sb fountain figure'; w.position.add(new THREE.Vector3(FOUNTAIN[0] - c.x, (ground(FOUNTAIN[0] + 2.5, FOUNTAIN[1])?.z ?? 18.4) + 4 - b.min.y, -FOUNTAIN[1] - c.z)); figures.add(w); }      // stand-in for the stone family of photo 316
      shade(figures); shade(wood); wood.traverse((o) => { if (/_far/.test(o.name)) o.visible = false; }); real = { figures, wood, carved, palace: raise(carved) }; scene.add(wood, real.palace.group, figures);
      plainly(false); place.update(eye ?? new THREE.Vector3(-1180, 12, -200));
    },
    light() { job++; if (real) { real.palace.dispose(); for (const g of [real.figures, real.wood, real.carved]) kit.drop(g); real = null; } rows.light(); plainly(true); },
    update(eye) { const a = rows.update(eye); return (real?.palace.update(eye) ?? false) || a; },
    dispose() { place.light(); rows.dispose(); kit.drop(few); scene.remove(plain, floor, backs, block, things.near, things.far); things.dispose(); for (const o of cut) { o.geometry.dispose(); o.material.dispose(); } backs.geometry.dispose(); backs.material.dispose(); for (const g of shapes) g.dispose(); for (const m of own) m.dispose(); for (const t of Object.values(maps).flat()) t.dispose(); },
  };
  wear(floor, { outline, walls: place.walls, posts: place.posts, use: .8 });      // shade grey instead of blue, dirt at walls and kerbs, repairs in the asphalt; both floors share these materials
  return place;
}
