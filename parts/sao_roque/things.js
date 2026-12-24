// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The hand-made things of the place, built in the page: railing of the garden, benches. church(), fountain() and the rest follow the photos (STUDY.md).
import * as THREE from 'three';
import { church, museum } from './church.js';
import { EDGE, garden, largo, near as nearLine } from './garden.js';
import { meshes } from './front.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const M = (x, y, z, turn = 0) => new THREE.Matrix4().makeRotationY(turn).setPosition(x, z, -y);
export const box = (w, h, d) => { const g = new THREE.BoxGeometry(w, h, d).toNonIndexed(); return g; };
const tint = (g, rgb) => { const n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) c.set(rgb, 3 * i); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };

// a railing along [ax, ay, az, bx, by, bz]: two bars and an upright every `step` metres
export function railing(lines, step = .125, h = 1) {
  const parts = [], spots = [];
  for (const [ax, ay, az, bx, by, bz] of lines) {
    const l = Math.hypot(bx - ax, by - ay); if (l < .05) continue;
    const turn = Math.atan2(by - ay, bx - ax), pitch = Math.atan2(bz - az, l), full = Math.hypot(l, bz - az);
    for (const [z, t] of [[h, .05], [h - .14, .028], [.12, .028]]) parts.push(box(full, t, t).applyMatrix4(new THREE.Matrix4().makeRotationZ(pitch)).applyMatrix4(M((ax + bx) / 2, (ay + by) / 2, (az + bz) / 2 + z, turn)));
    const n = Math.max(1, Math.round(l / step)); for (let i = 0; i < n; i++) { const t = (i + .5) / n; spots.push([ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t, turn, i % 16 === 0]); }
  }
  return { bars: mergeGeometries(parts), spots };
}
function bush() {
  const pos = [], nor = [], col = [], g = new THREE.IcosahedronGeometry(.115, 0), p = g.attributes.position, v = new THREE.Vector3(), t = new THREE.Vector3(), w = new THREE.Vector3(); let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); pos.push(v.x, v.y + .15, v.z); v.normalize(); nor.push(...v); col.push(.03, .045, .015); }
  for (let i = 0; i < 44; i++) { const h = 1 - 1.75 * (i + .5) / 44, a = i * 2.4, r = Math.sqrt(1 - h * h); v.set(r * Math.cos(a), h, r * Math.sin(a)); t.set(rnd() - .5, rnd() - .2, rnd() - .5).cross(v).normalize(); w.copy(v).multiplyScalar(.5).add(t.clone().cross(v)).normalize(); const at = v.clone().multiplyScalar(.105 + .03 * rnd()).add(new THREE.Vector3(0, .16, 0)), l = .085 + .035 * rnd(), k = .6 + .8 * rnd(), n = v.clone().add(new THREE.Vector3(0, .35, 0)).normalize();
    for (const [x, y] of [[-.42, 0], [.42, 0], [0, 1]]) { pos.push(...at.clone().addScaledVector(t, x * l).addScaledVector(w, y * l)); nor.push(...n); col.push(.10 * k + (i % 7 ? 0 : .07), .155 * k, .038 * k); } }
  return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)).setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)).setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
}
export const rest = () => new Promise((r) => setTimeout(r));      // all of it at once held up a walker on the Rossio by .22 s (24 December): the next picture comes in between
export async function addThings({ data, material, pictures, ground }) {
  const near = new THREE.Group(), light = new THREE.Group(), iron = material({ name: 'sr_iron', color: new THREE.Color(.035, .05, .04), roughness: .6, metalness: .3 }), gone = [];
  const { bars, spots } = railing(data.fence.filter(([ax, ay, , bx, by]) => nearLine(EDGE, (ax + bx) / 2, (ay + by) / 2) > .45).map(([ax, ay, az, bx, by, bz]) => { const up = ax < -372 && ay > 284 ? .1 /* on the coping of the street wall */ : 0; return [ax, ay, az + up, bx, by, bz + up]; })), put = (g, m, to, name) => { const o = new THREE.Mesh(g, m); o.name = name; o.castShadow = o.receiveShadow = true; to.add(o); gone.push(g); return o; };
  put(bars, iron, near, 'sr rail');
  const up = new THREE.CylinderGeometry(.009, .009, .86, 4, 1, true).translate(0, .5, 0), many = new THREE.InstancedMesh(up, iron, spots.length); spots.forEach(([x, y, z], i) => many.setMatrixAt(i, M(x, y, z))); many.castShadow = true; many.name = 'sr rail uprights'; near.add(many); gone.push(up);
  // stone, render, doors: pictures are neutral, the colour comes from here
  const skin = (name, rgb, map, o) => material({ name: 'sr_' + name, color: new THREE.Color(...rgb), map: map ?? null, ...o });
  const S = { render: skin('render', [.86, .84, .78], pictures.render), stone: skin('stone', [1.14, 1.12, 1.06], pictures.lioz), plaster: skin('plaster', [1.14, 1.04, .95], pictures.clean), cream: skin('cream', [1.16, 1.10, .90], pictures.clean), wood: skin('wood', [.085, .035, .025], null, { roughness: .6 }), clay: skin('clay', [.80, .72, .62], pictures.clay), door: skin('door', [.045, .06, .04], null, { roughness: .6 }), glass: skin('glass', [.03, .035, .04], null, { roughness: .12, metalness: .2 }), white: skin('white', [.72, .71, .66]), pale: skin('pale', [.42, .43, .42], null, { roughness: .3 }), dark: skin('dark', [.02, .02, .02]) };
  for (const [to, simple] of [[near, false], [light, true]]) { await rest(); const fronts = church(simple); await rest(); for (const o of meshes([...fronts, ...museum(simple)], S, 'sr church')) { to.add(o); gone.push(o.geometry); } }
  const H = (x, y) => ground(x, y, 99)?.z ?? 0; await rest(); const G = garden(H, data); await rest(); const L = largo(H, data); await rest(); for (const k of ['fronts', 'posts', 'walls']) G[k].push(...L[k]); Object.assign(S, { iron, green: skin('green', [.035, .075, .045], null, { roughness: .6 }), hedge: skin('hedge', [.16, .26, .07], pictures.lawn), moss: skin('moss', [.16, .14, .10], pictures.render), rock: skin('rock', [.30, .25, .20], pictures.render), rough: skin('rough', [.62, .59, .52], pictures.render), bowl: skin('bowl', [.72, .66, .54], pictures.render), counter: skin('counter', [.62, .57, .48], pictures.render), metal: skin('metal', [.30, .36, .40], null, { roughness: .55, metalness: .15 }), setts: skin('setts', [.98, .94, .85], pictures.stones, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), earth: skin('earth', [.27, .19, .125], pictures.render, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), tin: skin('tin', [.20, .25, .29], null, { roughness: .5, metalness: .2 }), water: skin('water', [.05, .085, .07], null, { roughness: .08 }), band: skin('band', [.10, .105, .115], pictures.stones, { polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }) });
  for (const o of meshes(G.fronts, S, 'sr garden')) { if (/band|water|earth|setts/.test(o.name)) o.castShadow = false; near.add(o); gone.push(o.geometry); }
  await rest();
  // the low hedges: one small bush, many times; leaves point outwards and are lit like a ball
  const shrub = bush(), leaves = material({ name: 'sr_bush', vertexColors: true, side: THREE.DoubleSide, roughness: .85 }), low = new THREE.InstancedMesh(shrub, leaves, G.bushes.length), c = new THREE.Color(); gone.push(shrub);
  G.bushes.forEach(([x, y, z], i) => { const a = i * .618 % 1, b = i * .7549 % 1; low.setMatrixAt(i, M(x + .05 * (a - .5), y + .05 * (b - .5), z - .02, i * 2.4).scale(new THREE.Vector3(.85 + .3 * a, .8 + .4 * b, .85 + .3 * a))); low.setColorAt(i, c.setRGB(.85 + .5 * a, .85 + .3 * b, .8)); }); low.castShadow = low.receiveShadow = true; low.name = 'sr bushes'; near.add(low);
  // statues.glb (statues.py): where each piece stands [x, y, z, which way it looks]; the arms hang on the museum, 2.15 m over its eaves
  const out = Math.atan2(-.967, -.254), priest = [-331.95, 55.05], seller = [-334.2, 37.6]; G.posts.push(...[[priest, .8], [seller, .4]].map(([[x, y], r]) => ({ x, y, r, z0: H(x, y) - .3, z1: H(x, y) + 3 })));
  const poet = G.plinths[0], seafarer = G.plinths.reduce((a, b) => (Math.hypot(b[0] - poet[0], b[1] - poet[1]) > Math.hypot(a[0] - poet[0], a[1] - poet[1]) ? b : a));
  const statues = { seller: [...seller, H(...seller), 2.6], priest: [...priest, H(...priest), out], priest_stone: [...priest, H(...priest), out], poet, seafarer, arms: [-322.45 - .254 * .2, 58.75 - .967 * .2, 63.65, out] };
  const place = (g) => { for (const o of [...g.children]) { const [x, y, z, turn] = statues[o.name.slice(7)], m = new THREE.Group(); m.position.set(x, z, -y); m.rotation.y = turn; m.add(o); g.add(m); o.castShadow = o.receiveShadow = true; } };
  return { near, light, statues: place, walls: G.walls, posts: G.posts, dispose() { for (const g of gone) g.dispose(); many.dispose(); low.dispose(); } };
}
