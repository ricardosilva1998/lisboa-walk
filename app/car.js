// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The Mégane (drive/) in the shared scene: game.js calls addCar once Rossio and the new places are there. drive/city.js knows the simple city's ground and walls; this adds those of the detailed parts.
import * as THREE from 'three';
import { obstacles } from './places.js';
import { addDriving } from '/drive/join.js';

const START = [-23.6, 14, -Math.PI / 2];      // Rossio, at the kerb of the paved middle beside the column, out of the way of buses and trams

const KINDS = { asphalt: 'asphalt', sett: 'sett', tram: 'sett', grass: 'grass', green: 'grass', steps: 'steps', gravel: 'loose', path: 'loose' };      // the others drive like calçada
const box = (x0, x1, y0, y1, z1 = 25) => [[x0, y0, x0, y1], [x0, y1, x1, y1], [x1, y1, x1, y0], [x1, y0, x0, y0]].map(([ax, ay, bx, by]) => ({ ax, ay, bx, by, z0: -9, z1 }));      // the free side is outside, on the left from a to b

const ring = o => { const area = o.reduce((s, [x, y], i) => { const [a, b] = o[(i + 1) % o.length]; return s + x * b - a * y; }, 0), way = area > 0 ? [...o].reverse() : o; return way.flatMap(([ax, ay], i) => { const [bx, by] = way[(i + 1) % way.length], n = Math.ceil(Math.hypot(bx - ax, by - ay) / 5) || 1, at = k => [ax + (bx - ax) * k / n, ay + (by - ay) * k / n]; return Array.from({ length: n }, (_, k) => { const [a, b] = at(k), [c, d] = at(k + 1); return { ax: a, ay: b, bx: c, by: d }; }); }); };      // free outside: once round clockwise. Pieces of 5 m: each has one height, and the ground slopes

export async function standing(solid, inside) {      // Rossio's floor plan is a set of 10 cm squares: what hangs together and is no house becomes a post, or a box if it is long
  const seen = new Set(), take = c => solid.has(c) && !seen.has(c) && !!seen.add(c), posts = [], walls = [], at = c => [(c % 10000) - 5000, Math.floor(c / 10000) - 5000];
  let due = performance.now() + 5, n = 0; const rest = async () => { if (!(++n & 255) && performance.now() > due) { await new Promise(r => setTimeout(r)); due = performance.now() + 5; } };      // hundreds of thousands of squares: 5 ms in each picture
  for (const start of solid) { await rest(); if (!take(start)) continue; const todo = [start], metres = new Set(), [X, Y] = at(start); let x0 = X, x1 = X, y0 = Y, y1 = Y;
    while (todo.length) { await rest(); const c = todo.pop(), [x, y] = at(c); metres.add(Math.floor(x / 10) + 1000 * Math.floor(y / 10)); x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (take(c + i + 10000 * j)) todo.push(c + i + 10000 * j); }
    const [a, b, c, d] = [x0, x1 + 1, y0, y1 + 1].map(v => v / 10), w = b - a, h = d - c; if (Math.max(w, h) > 8) { if (inside((a + b) / 2, (c + d) / 2)) for (const m of metres) { const i = ((m + 500) % 1000 + 1000) % 1000 - 500; posts.push({ x: i + .5, y: (m - i) / 1000 + .5, r: .5, z0: -1, z1: 3 }); } continue; }      // the monument and the fountains: a post for each square metre
    if (Math.max(w, h) < 1) posts.push({ x: (a + b) / 2, y: (c + d) / 2, r: Math.max(w, h) / 2, z0: -1, z1: 3 }); else walls.push(...box(a, b, c, d, 3)); }
  return { posts, walls };
}

export async function addCar(walk, city) {
  const T = city.town, Q = city.square, L = await fetch('/layout.json').then(r => r.json()), [px0, px1] = L.square_paving.x, walls = [], W = L.west_facade.x;
  for (const [y0, y1] of [[-88.7, -4.2], [4, 86.65]]) walls.push(...box(W - 21, W, y0, y1));      // the houses round Rossio: rows with the side streets left open
  for (const { wall: [[xa, ya], [xb, yb]], depth } of L.east_facade.units) walls.push({ ax: xb, ay: yb, bx: xa, by: ya, z0: -9, z1: 25 }, { ax: xa, ay: ya, bx: xa + depth, by: ya, z0: -9, z1: 25 }, { ax: xb + depth, ay: yb, bx: xb, by: yb, z0: -9, z1: 25 });
  for (const { span: [x0, x1], wall_y: y } of L.south_facade.units) walls.push(...box(x0, x1, y - 6, y));
  walls.push(...box(...L.north_facade.x, L.north_facade.y, 123), ...box(-9, 10.5, 93, L.north_facade.y));      // the theatre and its portico with the steps
  const things = await standing(Q.solid, (x, y) => x > px0 && x < px1 && y > L.square_paving.south_edge_y && y < 69), posts = [...things.posts, ...city.posts()];      // the car may drive onto the paved middle: what stands there stops it
  const ours = obstacles([...walls, ...things.walls], posts), noCars = obstacles((T.spots?.all ?? []).flatMap(p => (p.noCars ?? []).flatMap(ring)), []);
  const solid = (x, y, r) => { const kerbs = noCars(x, y, r); for (const k of kerbs) if (!k.set) { const a = T.under(k.ax, k.ay), b = T.under(k.bx, k.by); k.set = !!(a && b); k.z1 = k.set ? Math.max(a.z, b.z) + .9 : -99; } return [...ours(x, y, r), ...T.spots?.solid(x, y, r) ?? [], ...kerbs]; };      // a closed area ends at a low edge, over which the camera sees
  const ground = (x, y, top) => { const g = T.own(x, y, top); return g && { rail: 0, ...g, z: g.z + (g.kind === 'sett' && g.name === 'Praça Dom Pedro IV' ? .06 : 0), kind: KINDS[g.kind] ?? 'calcada' }; };      // Rossio's cobbles stand 3 to 6 cm above the height its floor plan gives
  const lines = T.spots?.all.find(p => p.folder === 'vehicles'), traffic = (x, y, r) => lines?.up?.solid?.(x, y, r) ?? [];      // the car brakes for trams and buses by itself
  const shut = (x, y) => { if (traffic(x, y, .05).length) return undefined; if (T.detailed(x, y)) return !city.free(x, y); const g = T.under(x, y); return T.shut(x, y, g?.z ?? 0); }, state = () => T.spots?.held;      // where nobody can walk the car gets walls too, if it knows none there: fountains, metro, houses that are hidden, houses without ground (net in drive/city.js)
  const flat = new THREE.PerspectiveCamera(), sky = city.scene.children.find(o => o.geometry === T.dome.geometry); flat.matrixAutoUpdate = flat.matrixWorldAutoUpdate = false; flat.layers.enable(1);
  const draw = cam => {      // what a mirror shows: the three scenes in the same depth, as town.js and walk.js draw them for the visitor
    const { renderer } = city, { autoClear, shadowMap } = renderer, due = shadowMap.needsUpdate; shadowMap.needsUpdate = false; T.dome.visible = true; renderer.render(T.scene, cam); T.dome.visible = renderer.autoClear = false;
    flat.projectionMatrix.copy(cam.projectionMatrix); flat.projectionMatrixInverse.copy(cam.projectionMatrixInverse); flat.matrixWorld.copy(cam.matrixWorld); flat.matrixWorldInverse.copy(cam.matrixWorldInverse); if (T.squareIn(cam)) renderer.render(Q.scene, flat);
    flat.matrixWorld.elements[13] -= T.drop(-cam.matrixWorld.elements[14]); flat.matrixWorldInverse.copy(flat.matrixWorld).invert();      // only the streets are built flat
    sky.visible = false; renderer.render(city.scene, flat); sky.visible = true; renderer.autoClear = autoClear; shadowMap.needsUpdate = due; };
  const held = [], stage = Object.assign(Object.create(T.scene), { add: (...o) => { held.push(...o); return stage; } });      // it goes to the graphics card piece by piece before anyone sees it, or the picture stands still for two seconds
  const drive = await addDriving(walk, { at: START, also: { ground, solid, shut, state }, traffic, draw, scene: stage }); await drive.reflect([START[0], START[1], T.ground(START[0], START[1]) ?? 0]); for (const o of held) { T.scene.add(o); await Q.warm(o, T.scene, [T.sun, T.wide, T.light]); } drive.place(...START);
  (T.over = new THREE.Scene()).add(drive.shadow);      // painted last (walk.js): under Rossio and the streets it would vanish
  const map = document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('.mini'); if (map) setInterval(() => { map.style.scale = drive.inside && drive.view === 'seat' ? '.76' : ''; map.style.transformOrigin = '0 100%'; map.style.transition = 'scale .3s'; }, 200);      // from the seat the small map would cover the left mirror: smaller, under it
  const here = document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('.here'); if (here) setInterval(() => { here.style.translate = drive.inside ? '0 -170px' : ''; here.style.visibility = drive.inside && drive.view === 'seat' ? 'hidden' : ''; }, 200);      // above the speed, not behind it. In the seat the car's own screen names the street
  addEventListener('blur', () => drive.veil(!!walk.paused));      // walk.pause sends it, for on and off
  const how = document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('.hud .how'); if (how) setInterval(() => { if (drive.inside) how.hidden = true; }, 200);      // how to walk makes room for how to drive
  const plain = Object.getOwnPropertyDescriptor(drive, 'line').get, inWay = () => {      // a tram or bus has stood before the car for seconds, and the car brakes for it too: both would wait for ever. Its nose ahead of the driver: back, else on (parts/vehicles/ride.js, held)
    const { p, speed } = drive.car, h = Math.abs(speed) < 1 ? lines?.up?.ride?.held?.(p[0], p[1]) : null; if (!h) return null; const a = drive.car.heading(), ahead = (h.at[0] - p[0]) * Math.cos(a) + (h.at[1] - p[1]) * Math.sin(a) > 0;
    return [{ key: ahead ? 'S' : 'W', text: `${ahead ? 'Reverse' : 'Drive on'} to let the ${h.n} pass` }]; };
  Object.defineProperty(drive, 'line', { get: () => { const l = plain.call(drive); return l && !l[0].key ? l : inWay() ?? l; } });      // a short word of the car itself first
  drive.car.most = () => { const { p, speed } = drive.car, a = drive.car.heading(), way = speed < 0 ? -1 : 1; return (T.spots?.ahead?.(p[0], p[1], way * Math.cos(a), way * Math.sin(a)) === false ? 30 : 50) / 3.6; };      // the owner, 25 December: driven fast, the city does not keep up. 50 in the city, 30 where the street ahead is not there yet; reached softly (gently() in drive/car.js)
  const { sound } = drive, start = sound.start; sound.start = () => { if (!walk.paused) start.call(sound); };
  // out at once, wherever it is and however fast: someone chose another place on the map. Without room beside it the car goes back to where it stood at first
  return Object.assign(drive, { out() { const { p } = drive.car; for (const at of [[p[0], p[1], drive.car.heading(), p[2] + 1], START]) { if (!drive.inside) return; drive.place(...at); drive.leave(); } } });
}
