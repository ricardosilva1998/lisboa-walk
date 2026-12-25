// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Mégane (drive/) in the shared scene: game.js calls addCar once Rossio and the new places are there. drive/city.js knows the simple city's ground and walls; this adds those of the detailed parts.
import * as THREE from 'three';
import { obstacles } from './places.js';
import { addDriving } from '/drive/join.js';

const START = [107.2, -150, -Math.PI / 2];      // Rua da Prata, at the kerb, a minute from Rossio

const KINDS = { asphalt: 'asphalt', sett: 'sett', tram: 'sett', grass: 'grass', green: 'grass', steps: 'steps', gravel: 'loose', path: 'loose' };      // the others drive like calçada
const box = (x0, x1, y0, y1, z1 = 25) => [[x0, y0, x0, y1], [x0, y1, x1, y1], [x1, y1, x1, y0], [x1, y0, x0, y0]].map(([ax, ay, bx, by]) => ({ ax, ay, bx, by, z0: -9, z1 }));      // the free side is outside, on the left from a to b

const ring = o => { const area = o.reduce((s, [x, y], i) => { const [a, b] = o[(i + 1) % o.length]; return s + x * b - a * y; }, 0), way = area > 0 ? [...o].reverse() : o; return way.flatMap(([ax, ay], i) => { const [bx, by] = way[(i + 1) % way.length], n = Math.ceil(Math.hypot(bx - ax, by - ay) / 5) || 1, at = k => [ax + (bx - ax) * k / n, ay + (by - ay) * k / n]; return Array.from({ length: n }, (_, k) => { const [a, b] = at(k), [c, d] = at(k + 1); return { ax: a, ay: b, bx: c, by: d }; }); }); };      // free outside: once round clockwise. Pieces of 5 m: each has one height, and the ground slopes

export async function standing(solid, inside) {      // Rossio's floor plan is a set of 10 cm squares: what hangs together and is no house becomes a post, or a box if it is long
  const seen = new Set(), take = c => solid.has(c) && !seen.has(c) && !!seen.add(c), posts = [], walls = [], at = c => [(c % 10000) - 5000, Math.floor(c / 10000) - 5000];
  let due = performance.now() + 5, n = 0; const rest = async () => { if (!(++n & 255) && performance.now() > due) { await new Promise(r => setTimeout(r)); due = performance.now() + 5; } };      // hundreds of thousands of squares: 5 ms in each picture
  for (const start of solid) { await rest(); if (!take(start)) continue; const todo = [start], [X, Y] = at(start); let x0 = X, x1 = X, y0 = Y, y1 = Y;
    while (todo.length) { await rest(); const c = todo.pop(), [x, y] = at(c); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (take(c + i + 10000 * j)) todo.push(c + i + 10000 * j); }
    const [a, b, c, d] = [x0, x1 + 1, y0, y1 + 1].map(v => v / 10), w = b - a, h = d - c; if (Math.max(w, h) > 8 || inside((a + b) / 2, (c + d) / 2)) continue;
    if (Math.max(w, h) < 1) posts.push({ x: (a + b) / 2, y: (c + d) / 2, r: Math.max(w, h) / 2, z0: -1, z1: 3 }); else walls.push(...box(a, b, c, d, 3)); }
  return { posts, walls };
}

export async function addCar(walk, city) {
  const T = city.town, Q = city.square, L = await fetch('/layout.json').then(r => r.json()), [px0, px1] = L.square_paving.x, walls = [], W = L.west_facade.x;
  for (const [y0, y1] of [[-88.7, -4.2], [4, 86.65]]) walls.push(...box(W - 21, W, y0, y1));      // the houses round Rossio: rows with the side streets left open
  for (const { wall: [[xa, ya], [xb, yb]], depth } of L.east_facade.units) walls.push({ ax: xb, ay: yb, bx: xa, by: ya, z0: -9, z1: 25 }, { ax: xa, ay: ya, bx: xa + depth, by: ya, z0: -9, z1: 25 }, { ax: xb + depth, ay: yb, bx: xb, by: yb, z0: -9, z1: 25 });
  for (const { span: [x0, x1], wall_y: y } of L.south_facade.units) walls.push(...box(x0, x1, y - 6, y));
  walls.push(...box(...L.north_facade.x, L.north_facade.y, 123), ...box(-9, 10.5, 93, L.north_facade.y));      // the theatre and its portico with the steps
  const things = await standing(Q.solid, (x, y) => x > px0 && x < px1 && y > L.square_paving.south_edge_y && y < 69), posts = [...things.posts, ...city.posts()];      // inside the paved middle the kerb of drive/join.js keeps the car out anyway
  const ours = obstacles([...walls, ...things.walls], posts), shut = obstacles((T.spots?.all ?? []).flatMap(p => (p.noCars ?? []).flatMap(ring)), []);
  const solid = (x, y, r) => { const kerbs = shut(x, y, r); for (const k of kerbs) if (!k.set) { const a = T.under(k.ax, k.ay), b = T.under(k.bx, k.by); k.set = !!(a && b); k.z1 = k.set ? Math.max(a.z, b.z) + .9 : -99; } return [...ours(x, y, r), ...T.spots?.solid(x, y, r) ?? [], ...kerbs]; };      // a closed area ends at a low edge, over which the camera sees
  const ground = (x, y, top) => { const g = T.own(x, y, top); return g && { rail: 0, ...g, z: g.z + (g.kind === 'sett' && y > -101.5 ? .06 : 0), kind: KINDS[g.kind] ?? 'calcada' }; };      // Rossio's cobbles stand 3 to 6 cm above the height its floor plan gives
  const flat = new THREE.PerspectiveCamera(), sky = city.scene.children.find(o => o.geometry === T.dome.geometry); flat.matrixAutoUpdate = flat.matrixWorldAutoUpdate = false; flat.layers.enable(1);
  const draw = cam => {      // what a mirror shows: the three scenes in the same depth, as town.js and walk.js draw them for the visitor
    const { renderer } = city, { autoClear, shadowMap } = renderer, due = shadowMap.needsUpdate; shadowMap.needsUpdate = false; T.dome.visible = true; renderer.render(T.scene, cam); T.dome.visible = renderer.autoClear = false;
    flat.projectionMatrix.copy(cam.projectionMatrix); flat.projectionMatrixInverse.copy(cam.projectionMatrixInverse); flat.matrixWorld.copy(cam.matrixWorld); flat.matrixWorldInverse.copy(cam.matrixWorldInverse); if (T.squareIn(cam)) renderer.render(Q.scene, flat);
    flat.matrixWorld.elements[13] -= T.drop(-cam.matrixWorld.elements[14]); flat.matrixWorldInverse.copy(flat.matrixWorld).invert();      // only the streets are built flat
    sky.visible = false; renderer.render(city.scene, flat); sky.visible = true; renderer.autoClear = autoClear; shadowMap.needsUpdate = due; };
  const held = [], stage = Object.assign(Object.create(T.scene), { add: (...o) => { held.push(...o); return stage; } });      // it goes to the graphics card piece by piece before anyone sees it, or the picture stands still for two seconds
  const drive = await addDriving(walk, { at: START, also: { ground, solid }, draw, scene: stage }); await drive.reflect([START[0], START[1], T.ground(START[0], START[1]) ?? 0]); for (const o of held) { T.scene.add(o); await Q.warm(o, T.scene, [T.sun, T.wide, T.light]); } drive.place(...START);
  (T.over = new THREE.Scene()).add(drive.shadow);      // painted last (walk.js): under Rossio and the streets it would vanish
  const map = document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('.mini'); if (map) setInterval(() => { map.style.translate = drive.inside && drive.view === 'seat' ? '0 calc(100% - 96px)' : ''; map.style.transition = 'translate .3s'; }, 200);      // from the seat the small map would cover the left mirror: only its top looks out
  const { sound } = drive, start = sound.start; sound.start = () => { if (!walk.paused) start.call(sound); };
  // out at once, wherever it is and however fast: someone chose another place on the map. Without room beside it the car goes back to where it stood at first
  return Object.assign(drive, { out() { const { p } = drive.car; for (const at of [[p[0], p[1], drive.car.heading(), p[2] + 1], START]) { if (!drive.inside) return; drive.place(...at); drive.leave(); } } });
}
