// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Rua de São José between 131 and 187, with the mouth of Rua do Carrião, as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in").
// Ground: data/floor.json (ground.py). Fronts: data/houses.json (houses.py) through parts/chiado/rows.js. What that kit lacks: extras.js. Parked cars and signs: parts/kerb.
import * as THREE from 'three';
import { addRows } from '../chiado/rows.js';
import { kerb } from '../kerb/kerb.js';
import { build } from './extras.js';

const KIND = { sett: 'sett', calcada: 'calcada', kerb: 'calcada', joint: 'calcada', far_sett: 'sett', far_calcada: 'calcada' }, LOOK = { sett: [[.62, .60, .57], 'sett', 4.7, 1.77], calcada: [[.80, .765, .70], 'stones', 7.2, 7.2], kerb: [[.48, .455, .41]], joint: [[.13, .12, .105]] };
LOOK.far_sett = [[.50, .46, .41], 'sett', 4.7, 1.77]; LOOK.far_calcada = [[.62, .575, .50], 'stones', 3.05, 3.05]; LOOK.far_block = [[.40, .33, .25], 'stones', 3.05, 3.05]; LOOK.far_kerb = [[.42, .37, .30]];      // close to the simple city's paving
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };

// metres along and across the street: the setts lie in rows across it, also round its bends
function along(line, x, y) { let best = [1e9], s = 0; for (let i = 0; i + 1 < line.length; i++) { const [a, b] = [line[i], line[i + 1]], u = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(...u), k = ((x - a[0]) * u[0] + (y - a[1]) * u[1]) / l, t = Math.min(i + 2 < line.length ? l : 1e9, Math.max(i ? 0 : -1e9, k)), d = Math.hypot(x - a[0] - u[0] * t / l, y - a[1] - u[1] * t / l); if (d < best[0]) best = [d, s + t, Math.sign(u[0] * (y - a[1]) - u[1] * (x - a[0]))]; s += l; } return [best[0] * best[2], best[1]]; }
function mesh(name, { v, f }, plan, material, [w, h] = [1, 1]) {
  const at = plan.at, p = new Float32Array(3 * f.length), uv = new Float32Array(2 * f.length); f.forEach((i, k) => p.set([at[0] + v[3 * i] / 100, v[3 * i + 2] / 100, -at[1] - v[3 * i + 1] / 100], 3 * k));
  const g = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3)); g.computeVertexNormals();
  if (!/kerb|joint/.test(name)) { const [a, b] = plan.lane, u = [b[0] - a[0], b[1] - a[1]], l = Math.hypot(...u); for (let k = 0; k < f.length; k += 3) { const q = [0, 1, 2].map((i) => [p[3 * (k + i)], -p[3 * (k + i) + 2]]), m = [0, 1].map((c) => (q[0][c] + q[1][c] + q[2][c]) / 3), into = ((m[0] - a[0]) * u[0] + (m[1] - a[1]) * u[1]) / l > .2 && Math.abs((m[0] - a[0]) * u[1] - (m[1] - a[1]) * u[0]) / l < 2.2; q.forEach((c, i) => { const [x, y] = into ? along(plan.lane, ...c) : along(plan.line, ...c); uv.set([x / w, y / h], 2 * (k + i)); }); } }
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); return Object.assign(new THREE.Mesh(g, material), { name: 'jo_' + name, receiveShadow: true });
}

// the shared light comes mostly from the side: without this paving in the shade turns slate blue (numbers of parts/ground/lay.js, whose dirt belongs to wave 3)
const grey = (m) => { m.onBeforeCompile = (s) => { const at = '#include <lights_fragment_end>', was = s.fragmentShader; s.fragmentShader = was.replace(at, `${at}\n{ float up = smoothstep(.3, .95, (vec4(normal, 0.) * viewMatrix).y); reflectedLight.indirectDiffuse *= mix(vec3(.72, .70, .64), vec3(1.13, .92, .63), up); }`); if (s.fragmentShader === was) throw new Error('jose_a: three.js changed'); }; m.customProgramCacheKey = () => 'jose floor'; return m; };

// Railings further off are a picture with large rings (rows.js, shared by all places), ours have upright bars from close by: the same picture with bars, for our rows only
function bars() {
  const c = new OffscreenCanvas(128, 256), x = c.getContext('2d'); x.strokeStyle = '#101314'; x.lineWidth = 8; x.beginPath(); for (const u of [16, 48, 80, 112]) { x.moveTo(u, 0); x.lineTo(u, 256); } x.stroke();
  x.lineWidth = 14; x.beginPath(); for (const v of [8, 212, 248]) { x.moveTo(0, v); x.lineTo(128, v); } x.stroke(); return Object.assign(new THREE.CanvasTexture(c), { wrapS: THREE.RepeatWrapping, colorSpace: THREE.SRGBColorSpace, anisotropy: 8 });
}
export async function addJoseA(scene, kit) {
  const data = (name) => json(new URL('./' + name, import.meta.url)), pic = async (file, space) => Object.assign(await new THREE.TextureLoader().loadAsync(new URL('./' + file, import.meta.url).href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const [plan, houses, roofs, cars, ...sheets] = await Promise.all([data('data/floor.json'), data('data/houses.json'), data('data/roofs.json'), data('data/rows.json'), pic('data/sett_c.webp', THREE.SRGBColorSpace), pic('data/sett_n.webp', THREE.NoColorSpace), pic('data/stones_c.webp', THREE.SRGBColorSpace), pic('data/stones_n.webp', THREE.NoColorSpace)]);
  const dairy = await new THREE.ImageLoader().loadAsync(new URL('./data/dairy.webp', import.meta.url).href);
  const maps = { sett: sheets.slice(0, 2), stones: sheets.slice(2) }, own = [], shapes = [], material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; }, show = (g, m, name, shadow = true) => { shapes.push(g); return Object.assign(new THREE.Mesh(g, m), { name: 'jo ' + name, castShadow: shadow, receiveShadow: true }); };
  const floor = Object.assign(new THREE.Group(), { name: 'jo floor' }), feet = new THREE.Group();
  for (const [name, part] of Object.entries(plan.mesh)) { const [rgb, sheet, w, h] = LOOK[name], [map = null, normalMap = null] = maps[sheet] ?? [], o = mesh(name, part, plan, grey(material({ name: 'jo_' + name, map, normalMap, color: new THREE.Color(...rgb) })), [w, h]); shapes.push(o.geometry); floor.add(o); if (!/kerb$/.test(name) || KIND[name]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ name }))); }
  const ground = kit.floor(feet, /./, KIND), rows = addRows(scene, houses.map(({ own: _, ...f }) => f), { near: 26, dense: true, roofs, windows: 7 });
  const made = build(houses, ground, dairy), paint = material({ name: 'jo_paint', vertexColors: true, roughness: .8 }), pictures = material({ name: 'jo_pictures', map: made.sheet, roughness: .75 });
  const always = Object.assign(new THREE.Group(), { name: 'jo made' }), near = Object.assign(new THREE.Group(), { name: 'jo near', visible: false });
  always.add(show(made.solid, paint, 'fronts'), show(made.pics, pictures, 'pictures', false), ...made.tiled.map(([g, map], i) => show(g, material({ name: 'jo_tiles_' + i, map, roughness: .5 }), 'tiles ' + i, false)));
  near.add(show(made.near, paint, 'things'), show(made.nearPics, pictures, 'small pictures', false), show(made.thin, paint, 'cables and racks', false)); scene.add(floor, always, near);
  for (const [name, x, y, turn = 0, s = 1] of cars.spots) rows.spot(name, x, y, (ground(x, y)?.z ?? 11) + .012, turn, { s, tint: [.16, .16, .17] });
  for (const [x, y, z, turn, s] of cars.lanterns) rows.spot('lamp', x, y, z, turn, { s });
  let railing; const rails = () => rows.group.traverse(o => { if (!o.material?.alphaHash || o.material === railing) return; if (!railing) { const m = o.material; own.push(railing = Object.assign(m.clone(), { map: bars(), onBeforeCompile: m.onBeforeCompile, customProgramCacheKey: m.customProgramCacheKey })); } o.material = railing; });
  const place = {
    ground, walls: plan.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), posts: [...made.posts],
    async full(eye) { if (real) return; const my = ++job; await Promise.all([rows.full(eye), row.load(kit)]); rails(); if (my !== job) { row.drop(kit); return; } real = true; scene.add(row.root); near.visible = true; },
    light() { job++; if (real) { row.root.removeFromParent(); row.drop(kit); real = false; } rows.light(); near.visible = false; },
    update(eye) { const a = rows.update(eye); if (a) rails(); return real ? row.update(eye) || a : a; },
    dispose() { place.light(); rows.dispose(); scene.remove(floor, always, near); for (const g of shapes) g.dispose(); for (const m of own) { m.map?.dispose(); m.normalMap?.dispose(); m.dispose(); } },
  };
  let real = false, job = 0; const row = kerb(ground, cars.lines, { open: 0, names: cars.names, posts: [...place.posts], walls: [...place.walls] }); place.walls.push(...row.walls); place.posts.push(...row.posts);
  return place;
}
