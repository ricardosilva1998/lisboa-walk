// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua de São José, piece jose_one: houses 34-42 to 86-94 and 47-51 to 99-107 with the crossing of Rua das Pretas and Rua do Telhal, as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
// Everything is made in the page from data/: floor.json (ground.py), houses.json and roofs.json (houses.py); house rows, roofs, side walls and parked cars are the shared kits.
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { sideWalls } from '../holes/side.js';
import { kerb } from '../kerb/kerb.js';
import { mesh } from '../sao_roque/near.js';
import { street } from './street.js';

const KIND = { calcada: 'calcada', kerb: 'calcada', sett: 'sett', sett_arm: 'sett', mark: 'sett', earth: 'loose' };
// colour, picture, its size in metres, turned by (radians): the rows of setts lie across each street
const LOOK = { calcada: [[.80, .745, .65], 'stones', [3.05, 3.05], .35], kerb: [[.46, .43, .37]], sett: [[.50, .48, .44], 'sett', [3.75, 1.41], .33], sett_arm: [[.50, .48, .44], 'sett', [3.75, 1.41], -1.12], mark: [[.80, .78, .72]], joint: [[.13, .12, .10]], earth: [[.30, .24, .17]] };
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const TOP = 13.75;      // top of the wall before the open plot 44-44A: a guess, no photo shows it

// Between high walls the page gives a floor only blue sky light; here the light thrown back by the fronts comes on top (after canyon() in parts/carmo_streets/near.js)
const UP = [2.5, 2.05, 1.55], EDGE = [1.55, 1.28, .97], MOUTHS = [[-98.9, 604.8], [-128.3, 694.2], [-129.6, 647.2], [-103.5, 657.7]];      // at the four street ends a little less, measured against the simple city's floor (tools/seams.py)
function canyon(m) {
  m.customProgramCacheKey = () => 'jose canyon ' + UP + EDGE;
  m.onBeforeCompile = (s) => { const at = '#include <lights_fragment_end>'; if (!s.fragmentShader.includes(at)) throw new Error('jose_c: three.js changed, no lights_fragment_end'); s.fragmentShader = s.fragmentShader.replace(at, `${at}\n { vec2 w = ((vec4(-vViewPosition, 1.) - viewMatrix[3]) * viewMatrix).xz; float far = 99.; ${MOUTHS.map(([x, y]) => `far = min(far, distance(w, vec2(${x.toFixed(1)}, ${(-y).toFixed(1)})));`).join(' ')} reflectedLight.indirectDiffuse *= mix(vec3(1.), mix(vec3(${EDGE}), vec3(${UP}), smoothstep(2.5, 13., far)), smoothstep(.15, .95, (vec4(normal, 0.) * viewMatrix).y)); }`); };
  return m;
}
// Plain bars as in photos 01, 03 and 05 for the far railings: the row kit draws circles there, but bars close by
function bars(old) {
  const c = new OffscreenCanvas(128, 256), x = c.getContext('2d'); x.fillStyle = '#101314'; for (const u of [0, 32, 64, 96]) x.fillRect(u + 12, 0, 6, 256); for (const [v, h] of [[0, 16], [34, 8], [236, 14]]) x.fillRect(0, v, 128, h);
  const m = old.clone(), t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; m.map = t; m.onBeforeCompile = old.onBeforeCompile; m.customProgramCacheKey = old.customProgramCacheKey; return m;
}

export async function addJoseC(scene, kit) {
  const picture = async (url, space) => Object.assign(await new THREE.TextureLoader().loadAsync(url.href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const S = THREE.SRGBColorSpace, N = THREE.NoColorSpace;
  const [data, houses, roofs, stones, stonesN, sett, settN] = await Promise.all([json(new URL('./data/floor.json', import.meta.url)), json(new URL('./data/houses.json', import.meta.url)), json(new URL('./data/roofs.json', import.meta.url)), picture(new URL('./data/stones_c.webp', import.meta.url), S), picture(new URL('./data/stones_n.webp', import.meta.url), N), picture(new URL('./data/sett_c.webp', import.meta.url), S), picture(new URL('./data/sett_n.webp', import.meta.url), N)]);
  const maps = { stones: [stones, stonesN], sett: [sett, settN] }, own = [], floor = new THREE.Group(); floor.name = 'jc floor';
  const material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  for (const [name, part] of Object.entries(data.mesh)) {
    const [rgb, pic, size = [1, 1], turn = 0] = LOOK[name], o = mesh(name, part, data.at, canyon(material({ name: 'jc_' + name, color: new THREE.Color(...rgb), map: maps[pic]?.[0] ?? null, normalMap: maps[pic]?.[1] ?? null }))), p = o.geometry.attributes.position, uv = o.geometry.attributes.uv, [c, s] = [Math.cos(turn), Math.sin(turn)];
    if (pic) for (let i = 0; i < p.count; i++) { const x = p.getX(i) - data.at[0], y = -p.getZ(i) - data.at[1]; uv.setXY(i, (x * c + y * s) / size[0], (y * c - x * s) / size[1]); }
    o.name = 'jc_' + name; floor.add(o);
  }
  const feet = new THREE.Group(); for (const o of floor.children) if (KIND[o.name.slice(3)]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshStandardMaterial({ name: o.name.slice(3) })));
  const ground = kit.floor(feet, /./, KIND);
  // the last balcony of Rua do Telhal 1-5 stands inside the plain house next door
  const tidy = (h) => {
    const { a, b, id } = h.f, L = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], along = (q) => (q.at.x - a[0]) * t[0] + (-q.at.z - a[1]) * t[1];
    h.list = h.list.filter((q) => !(id === 'jc_t1b' && along(q) > 15.6 && /^(bal_|flowers)/.test(q.name)));
  };
  const rows = addRows(scene, houses, { near: 14, dense: true, street: 7, wear: .1, roofs, dress: tidy });
  const [ring, bed] = data.plot, side = sideWalls([      // bare walls: both sides of the open plot, its front wall, the south side of 34-42, the north side of 86-94 (photo 02)
    { a: [-94.62, 633.86], b: [-106.02, 627.56], z: bed - .3, top: 26.4, paint: 'd3c4a8', windows: 2, patches: 0 }, { a: [-109.28, 638.35], b: [-101.18, 642.14], z: bed - .3, top: 24.9, paint: 'd8c6b0', windows: 1, roof: false, patches: 0 },
    { a: [-109.35, 638.4], b: [-106.05, 627.5], z: 10.3, top: TOP, paint: 'cfc6b2', windows: 0, roof: false, pipe: false, patches: 0 }, { a: [-97.75, 610.22], b: [-78.95, 618.28], z: 11, top: 26.4, paint: 'd8c4a6', windows: 5, roof: false, patches: 0 },      // 34-42 over the yard beside it
    { a: [-107.98, 700.95], b: [-125.0, 695.35], z: 10, top: 19.3, paint: 'e3e0d8', windows: 0, roof: false, patches: 0 }]);
  const own_ = street({ houses, ground, plot: [...ring, TOP] }), things = new THREE.Mesh(own_.geometry, material({ name: 'jc_things', vertexColors: true, roughness: .7 })); things.name = 'jc things'; things.castShadow = things.receiveShadow = true;
  // every side of every house keeps the eye out; rings run anticlockwise, the free side lies to the right
  const walls = [...own_.walls, ...roofs.filter((r) => r.id !== 'jc_t2s').flatMap((r) => r.ring.map((p, i) => { const q = r.ring[(i + 1) % r.ring.length]; return { ax: q[0], ay: q[1], bx: p[0], by: p[1], z0: r.foot, z1: r.z }; }))];
  const LIGHTS = [[-122.42, 661.2, -.29, .96], [-124.37, 645.72, -.945, -.33], [-109.54, 658.05, .857, .515]], HYDRANT = [-110.05, 647.95], METER = [-130.7, 690.3];      // traffic lights look towards the cars that come
  const posts = [...own_.posts, ...LIGHTS.map(([x, y]) => [x, y, .12]).concat([[...HYDRANT, .18], [...METER, .25]]).map((p) => { if (!Array.isArray(p)) return p; const z = ground(p[0], p[1]).z; return { x: p[0], y: p[1], r: p[2], z0: z - .5, z1: z + 2.5 }; })];
  // cars in one row on the west side; the street runs one way, north to south (photo 01)
  // a name plate on the plain wall beside a corner, above the ground floor; end 0 = left end of the front, 1 = right
  const corner = (id, end, text) => { const { a, b, base, band } = houses.find((h) => h.id === 'jc_' + id), L = Math.hypot(b[0] - a[0], b[1] - a[1]), t = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = [t[1], -t[0]], s = end ? L - .5 : .5; return { at: [a[0] + t[0] * s + n[0] * .06, a[1] + t[1] * s + n[1] * .06, base + band + 1.7], face: n, text }; };
  const row = kerb(ground, [{ line: [[-128.95, 683.8], [-128.0, 680.3], [-124.9, 670.2], [-122.3, 662.2]], full: .9, bikes: .03, ends: 1.5, seed: 5, free: [[...METER, .5]], signs: [] }, { line: [[-116.55, 640.7], [-114.65, 636], [-111.95, 629.5]], full: .9, vans: 0, ends: 1, seed: 11, signs: [] },
    { line: [[-119, 667.5], [-122.9, 681.2], [-126.6, 694.2]], cars: false, against: true, signs: [{ at: 14.3, kind: 'no_parking', turn: 180 }] }], { posts, walls, open: 0, names: [corner('p1a', 1, 'RUA DE|SÃO JOSÉ'), corner('p1b', 0, 'RUA DAS|PRETAS'), corner('t1b', 0, 'RUA DO|TELHAL'), corner('t1a', 1, 'RUA DE|SÃO JOSÉ')] });
  walls.push(...row.walls); posts.push(...row.posts);
  scene.add(floor, side, things);
  let near = null, job = 0, lattice = null;
  // the traffic lights come as instances for another street: only their shape is used
  const pick = (root, name) => { const o = root.getObjectByName(name), m = o.isMesh ? o : o.children[0]; return new THREE.Mesh(m.geometry, m.material); }, set = (o, [x, y, fx, fy], group) => { const c = o.clone(); c.position.set(x, ground(x, y).z, -y); c.rotation.y = Math.atan2(fx, -fy); c.traverse((m) => { m.castShadow = m.receiveShadow = true; }); group.add(c); };
  return {
    ground, walls, posts,
    async full(eye) {
      if (near) return; const my = ++job, [lights, road] = await Promise.all([kit.load('trees_lamps/lights_aurea.glb'), kit.load('props/road_kit.glb'), rows.full(), row.load(kit)]);
      if (my !== job) return void (kit.drop(lights), kit.drop(road));
      rows.common.looks.lattice = lattice ??= bars(rows.common.looks.lattice); rows.update(eye ?? new THREE.Vector3(-118, 12, -650));
      const group = new THREE.Group(), light = pick(lights, 'traffic_light'); for (const l of LIGHTS) set(light, l, group); set(pick(road, 'hydrant_light'), [...HYDRANT, -.5, .86], group); set(pick(road, 'meter'), [...METER, .96, .29], group);
      near = { lights, road, group }; scene.add(group, row.root);
    },
    light() { job++; if (near) { scene.remove(near.group, row.root); kit.drop(near.lights); kit.drop(near.road); near = null; } row.drop(kit); rows.light(); },
    update(eye) { const a = rows.update(eye), b = near ? row.update(eye) : false; return a || b; },
    dispose() { this.light(); rows.dispose(); lattice?.map.dispose(); lattice?.dispose(); scene.remove(floor, side, things); for (const o of [...floor.children, ...side.children, things]) o.geometry.dispose(); for (const o of side.children) o.material.dispose(); for (const m of own) m.dispose(); for (const t of [stones, stonesN, sett, settN]) t.dispose(); },
  };
}
