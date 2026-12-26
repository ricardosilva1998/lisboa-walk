// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node drive/route.mjs [folder]: the first public drive (drive/route.md), checked in Node with the real tiles, the finished parts, the places that are switched on and the real physics. folder: a copy of the walk to check instead of app/, from the project's folder, such as parts/sky/cache/w/walk9. Ends with an error when a big spot exists. A second word, aurea,figueira, switches on more places.
import { registerHooks } from 'node:module';
import { readFileSync, existsSync, mkdirSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
import { spawn, execFileSync } from 'node:child_process';

// One that grows past 10 GB keeps places it has left: it ends here instead of filling the Mac (24 December 2026: a walk through five places grew to 38 GB in ten minutes).
setInterval(() => { const m = process.memoryUsage(), gb = (m.heapTotal + m.external) / 1e9; if (gb > 10) { console.error(`route: STOPPED at ${gb.toFixed(0)} GB. Walk one way per process, or throw away the places left behind.`); process.exit(3); } }, 2000).unref();

// Every script that loads the city here takes 1 to 3 GB: three at once on this Mac, two more while half of the memory is free (24 December 2026: 20 teams started theirs together and the memory alarm went off).
// tools/waysout.mjs shares the same places. The system holds the place and frees it when this script ends, however it ends. Children of a script that has a place do not wait.
if (!process.env.WAYSOUT_SLOT) {
  mkdirSync('/tmp/waysout-slots', { recursive: true });
  const hold = (n) => new Promise((done) => {
      const c = spawn('/usr/bin/lockf', ['-kst', '0', '/tmp/waysout-slots/lock' + n, '/bin/sh', '-c', 'echo; exec cat >/dev/null'], { stdio: ['pipe', 'pipe', 'ignore'] });
      c.once('error', () => done(false)).once('exit', () => done(false));
      c.stdout.once('data', () => { for (const x of [c, c.stdin, c.stdout]) x.unref(); done(true); });
    }),
    free = () => +execFileSync('/usr/bin/memory_pressure', ['-Q'], { encoding: 'utf8' }).match(/(\d+)%/)[1];
  for (let told = false; !process.env.WAYSOUT_SLOT; told = true) {
    for (const n of [1, 2, 3, 4, 5]) if ((n < 4 || free() >= 50) && (await hold(n))) { process.env.WAYSOUT_SLOT = n; break; }
    if (process.env.WAYSOUT_SLOT) break;
    if (!told) console.error('route: all places for walking calculations are taken, waiting');
    await new Promise((r) => setTimeout(r, 1000 + Math.random() * 1000));
  }
}

const ROOT = new URL('..', import.meta.url).pathname,
  MAIN = process.argv[1] === new URL(import.meta.url).pathname,
  COPY = resolve(ROOT, (MAIN && process.argv[2]) || process.env.WALK || '.') + '/', // the shared scene that is checked; WALK=folder for scripts that import this file
  own = (p) => COPY !== ROOT && /^parts\/[^/]+\//.test(p) && existsSync(COPY + p.split('/', 2).join('/') + '/near.js'), // a place the copy has: what is missing there is missing online too, so it is not taken from the project (26 December 2026, tools/faults.py)
  file = (p) => (!p.startsWith('drive/') && (existsSync(COPY + p) || own(p)) ? COPY + p : ROOT + p), // the car's own files are always the ones in this folder
  { hypot, atan2, abs, min, max, PI, cos, sin, round, ceil } = Math;

// ---------- the page's modules without a page: addresses from the root, no pictures, and drive.js (model, cameras) replaced by a stub that hands over ground and walls
registerHooks({
  resolve(s, c, next) {
    if (s === './drive.js') return { url: 'data:text/javascript,export const addDrive = async (o) => (globalThis.joined = o, { car: { p: [0, 0, 0] }, place: () => true, each() {}, veil() {}, async reflect() {}, get line() { return null; }, inside: false, sound: { start() {} }, shadow: new o.scene.stub() })', shortCircuit: true };
    if (s === 'three') return next(pathToFileURL(ROOT + 'node_modules/three/build/three.module.js').href, c);
    if (s.startsWith('three/addons/')) return next(pathToFileURL(ROOT + 'node_modules/three/examples/jsm/' + s.slice(13)).href, c);
    if (s.startsWith('/') && !s.startsWith(ROOT)) return { url: pathToFileURL(file(s.slice(1).split('?')[0])).href, shortCircuit: true, format: 'module' };
    return next(s, c);
  },
});
if (!existsSync(COPY + 'app/town.js')) throw new Error(`no walk in ${COPY}`);
globalThis.Request = class extends Request {
  constructor(u, o) {
    super(String(u).startsWith('/') ? 'file://' + u : u, o); // Node knows no address without a host
  }
};
globalThis.fetch = async (u) => {
  const p = String(u.url ?? u).replace(/^file:\/\//, '').split('?')[0],
    f = p.startsWith(ROOT) ? p : file(p.replace(/^\//, ''));
  return existsSync(f) ? new Response(readFileSync(f)) : new Response('', { status: 404 });
};
globalThis.self = globalThis;
globalThis.addEventListener ??= () => {};
globalThis.window ??= {}; // town.js asks for window.walk
globalThis.location ??= { search: MAIN && process.argv[3] ? `?places=${process.argv[3]}` : '' };
globalThis.ProgressEvent ??= class {};
globalThis.requestAnimationFrame ??= (f) => setTimeout(() => f(performance.now()), 1);
globalThis.createImageBitmap ??= async () => ({ width: 1, height: 1, close() {} });
const blank = { data: new Uint8ClampedArray(4 * 2048 ** 2), addColorStop() {} }, // one for all: some places read their pictures dot by dot
  context = new Proxy({}, { get: (t, k) => t[k] ?? (() => blank), set: (t, k, v) => ((t[k] = v), true) });
globalThis.OffscreenCanvas ??= class { constructor(width, height) { Object.assign(this, { width: Math.trunc(width), height: Math.trunc(height) }); } getContext() { return context; } };
globalThis.document ??= {
  timeline: { currentTime: 0 },
  querySelector: () => null,
  createElementNS: () => ({ width: 1, height: 1, addEventListener(k, f) { if (k === 'load') setTimeout(() => f.call(this), 1); }, removeEventListener() {}, set src(v) {} }),
  createElement: () => ({ getContext: () => context }),
};
const THREE = await import('three'),
  { GLTFLoader } = await import('three/addons/loaders/GLTFLoader.js'),
  { MeshoptDecoder } = await import('three/addons/libs/meshopt_decoder.module.js'),
  json = (p) => JSON.parse(readFileSync(file(p))),
  text = (p) => readFileSync(file(p), 'utf8'),
  between = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i); if (i < 0 || j < 0) throw new Error(`the page changed: "${a}" is gone`); return s.slice(i, j); },
  S = json('city/data/rua-augusta.json'),
  P = json('city/data/rua-da-prata.json'),
  L = json('layout.json'),
  B = (x, y, z) => new THREE.Vector3(x, z, -y);

// ---------- the simple city and the two built streets
const { split, inside, works } = await import('/city/road.js'),
  { openTown } = await import('/app/town.js'),
  street = new THREE.Scene(),
  camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 700),
  over = P.axis[1][0] - S.axis[1][0],
  renderer = { autoClear: true, shadowMap: {}, xr: {}, info: { programs: [] }, render() {}, compile: () => new Set(), compileAsync: async () => {}, clearDepth() {}, clear() {}, getRenderTarget: () => null, setRenderTarget() {}, getDrawingBufferSize: (v) => v.set(1280, 720), getSize: (v) => v.set(1280, 720), getPixelRatio: () => 1, getViewport: (v) => v, setViewport() {}, properties: { get: (m) => ({ currentProgram: true, __version: m.version }) }, state: { buffers: { depth: { setMask() {} } } } },
  sky = new THREE.Mesh(new THREE.SphereGeometry(1), new THREE.MeshBasicMaterial());
sky.material.uniforms = { disc: { value: 0 } };
THREE.PMREMGenerator.prototype.fromScene = () => ({ texture: null, dispose() {} }); // the sky's light is only for the picture
split(P.road.outline, [[-27, 165, -99.2, -700], [71, 165, -8, -99.2]], P.road.drop).forEach((g, i) => {
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial());
  m.name = i ? 'road' : 'pavement';
  street.add(m);
});
camera.position.set(35, 1.6, 300);
export const T = await openTown({ renderer, camera, slope: S.slope, axis: S.axis, over, floor: (x, y) => (inside(P.road.outline, x, y) ? -P.road.drop : 0), east: P.east, church: P.church, bare() {}, scene: street, sky, toSun: B(...L.sun.to_sun_xyz) });
if (T.river) T.river.update = () => {};
for (const until = Date.now() + 90000; !T.ready || T.missing; ) {
  if (Date.now() > until) throw new Error(`the simple city is not complete: ${T.missing} tiles missing`);
  T.draw(0);
  await new Promise((r) => setTimeout(r, 30));
}

// ---------- Rossio: floor heights and what stands there, worked out by the page's own code from the same files
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
export async function part(name) {
  // without its pictures, Node cannot unpack them
  const b = readFileSync(file(`parts/${name}.glb`)),
    n = b.readUInt32LE(12),
    j = JSON.parse(b.subarray(20, 20 + n));
  for (const k of ['images', 'textures', 'samplers']) delete j[k];
  j.materials = j.materials?.map((m) => ({ name: m.name, alphaMode: m.alphaMode }));
  for (const k of ['extensionsUsed', 'extensionsRequired']) j[k] = j[k]?.filter((e) => /meshopt|quantization|instancing/i.test(e));
  const head = Buffer.from(JSON.stringify(j)),
    c = Buffer.concat([head, Buffer.alloc((4 - (head.length % 4)) % 4, 32)]),
    out = Buffer.concat([b.subarray(0, 20), c, b.subarray(20 + n)]);
  out.writeUInt32LE(out.length, 8);
  out.writeUInt32LE(c.length, 12);
  return (await loader.parseAsync(out.buffer.slice(out.byteOffset, out.byteOffset + out.length), '')).scene;
}
const R = text('app/rossio.js'),
  { solid: squares, dots, block } = new Function('THREE', 'L', `const due = Infinity, breathe = () => {}; ${between(R, 'const CELL = .1, solid', '// Contact shade')} return { solid, dots, block };`)(THREE, L),
  { height, floor } = new Function('THREE', `${between(text('app/walk.js'), 'const SOUTH =', 'const blocks = {}')} return { height, floor, KERB };`)(THREE),
  lay = (root, only, top) => dots(root, (o) => only.test(o.material.name), 0.2 * 0.7, (q) => { const k = floor.key(q.x, -q.z); if (q.y < top && q.y > (floor.at.get(k) ?? 0)) floor.at.set(k, q.y); }),
  box = new THREE.Box3();
for (const name of [...json('app/walk.json').filter((n) => !/far$|^south/.test(n)), 'monument', 'east', 'north']) {
  const root = await part(name.includes('/') ? name : name + '/part');
  root.updateMatrixWorld(true);
  root.traverse((o) => { if (o.isMesh && /^calcada_/.test(o.material.name)) floor.box.union(box.setFromObject(o)); });
  await lay(root, name === 'monument' ? /marble/ : /^(calcada_|signs_pave$)/, name === 'monument' ? 0.3 : 0.18);
  if (/^(signs|trees_lamps|street|monument|north)$/.test(name)) await block(root);
  else if (/^(buildings|east)$/.test(name)) await block(root, /table|chair|parasol/);
  else if (name.startsWith('calcada')) await block(root, /ball/);
}
await T.join({ built: [-46.7, 48, -101.5, 99.6], height, paved: (x, y) => floor.at.get(floor.key(x, y)), environment: null, casts: [], load: async (path, home, lamps, defines, { dress } = {}) => { const root = await part(path.replace(/\.glb(\?.*)?$/, '')); dress?.(root); return root; }, bring: async () => {}, unload() {}, survey() {}, warm: async () => {}, get: async (p) => json(p.slice(1)), filled: Promise.resolve() });
T.far.setHiding(true);

// ---------- the places that are switched on: the page's own code opens them, one after the other, from a spot within 400 m of the whole route
const on = [...new Set([...json('app/places.json'), ...(new URLSearchParams(location.search).get('places')?.split(',') ?? [])])],
  { away } = await import('/app/places.js'),
  spots = (T.spots?.all ?? []).filter((p) => away(p.outline, 35, -300) < 400); // the page opens the others only when somebody goes there
for (let now = performance.now(), until = Date.now() + 180000; Date.now() < until && spots.some((p) => !p.up && !p.tries); now += 300) {
  for (const p of spots) if (p.up) p.up.full = p.up.update = null; // the finished houses and the trams are only for the picture: ground and walls stand after opening
  T.spots.follow(new THREE.Vector3(35, 1.6, 300), 0, now);
  await new Promise((r) => setTimeout(r, 30));
}
export const absent = on.filter((n) => { const p = (T.spots?.all ?? []).find((q) => q.folder === n); return !p || (spots.includes(p) && !p.up); }); // their ground and walls are not in the check

// ---------- the car's own view of all that: app/car.js and drive/join.js as they are
const cx = (y) => P.axis[0][0] + ((P.axis[1][0] - P.axis[0][0]) * (y - P.axis[0][1])) / (P.axis[1][1] - P.axis[0][1]),
  stands = P.houses.flatMap((h) => (h.shops ?? []).filter((s) => s[3] === 'souvenird').map((s) => ({ x: h.x[0] + (h.side === 'W' ? 0.1 : -0.1), y: s[0], r: 0.4, z0: -20, z1: 20 }))), // shortcut: goods in front of shops at the house's first corner, none of them stands in a road
  posts = [...works(P, cx).posts.map(([x, y]) => ({ x, y, r: 0.12, z0: -20, z1: 20 })), ...stands],
  scene = new THREE.Scene();
T.scene.stub = THREE.Object3D;
scene.add(new THREE.Mesh(T.dome.geometry, sky.material));
let tick;
const walk = { camera: T.camera, renderer, far: T.far, scene: T.scene, keys: new Set(), wanted: false, flying: false, at: () => [0, 0], go() {}, toggle() {}, beforeDraw: (f) => (tick = f) };
await (await import('/app/car.js')).addCar(walk, { town: T, square: { solid: squares, scene, warm: async () => {} }, scene, renderer, free: () => true, posts: () => posts });
for (const y of [50, -100, -250, -400, -550]) {
  T.camera.position.set(35, 1.6, -y); // its posts stand up when somebody comes near
  for (let i = 0; i < 21; i++) tick();
}
export const { ground, solid } = globalThis.joined;

const { line, STEP, pilot } = await import('/drive/route-line.js');
export { line, street };

// ---------- 1. the ground under the line and 1 m to each side, and what stands in the way
const found = [],
  note = (size, what, x, y, z, name, value) => {
    // one spot of a kind within 5 m counts once, with its worst value
    const old = found.find((f) => f.what === what && hypot(f.x - x, f.y - y) < (/picture/.test(what) ? 25 : 5));
    if (!old) found.push({ size, what, x, y, z, name, value, n: 1 });
    else if ((old.n++, abs(value) > abs(old.value))) Object.assign(old, { size: size === 'big' ? size : old.size, x, y, z, name, value });
  },
  hits = (o, x, y, z) => {
    // metres from a point to wall or post o, if it stands at the height of the car's body
    if (!(o.z1 > z + 0.25 && o.z0 < z + 1.3)) return Infinity;
    if (o.r !== undefined) return hypot(x - o.x, y - o.y) - o.r;
    const u = o.bx - o.ax, v = o.by - o.ay, t = max(0, min(1, ((x - o.ax) * u + (y - o.ay) * v) / (u * u + v * v || 1)));
    return hypot(x - o.ax - t * u, y - o.ay - t * v);
  };
const painted = (await import('/app/places.js')).floorOf(await part('road/part'), /./), // Rossio's road as it is drawn
  gone = T.spots.replaced.includes('floor_x48'), // Figueira has its own floor there and app/walk.js (PIECES, tidy) takes Rossio's away
  was = [null, null, null];
export const kinds = {};
line.forEach((p, i) => {
  const nx = -sin(p.h), ny = cos(p.h);
  [0, 1, -1].forEach((side, k) => {
    const x = p.x + nx * side, y = p.y + ny * side,
      last = was[k],
      any = ground(x, y),
      g = last && any?.z > last.z + 1.5 ? ground(x, y, last.z + 0.4) : any; // higher than that: something to drive under
    if (!g) return void (last && note('big', 'no ground', x, y, last.z, p.name, side));
    if (!side) {
      p.z = g.z;
      (kinds[p.name] ??= {})[g.kind] = (kinds[p.name][g.kind] ?? 0) + STEP;
    }
    const seen = !(gone && x > 47.99 && y > -103.5 && y < 3.5) && painted(x, y, g.z + 1.5);
    if (seen && abs(g.z - seen.z) > 0.045) note(abs(g.z - seen.z) > 0.2 ? 'big' : 'small', g.z > seen.z ? 'car floats over the picture' : 'car sunk in the picture', x, y, g.z, p.name, g.z - seen.z);
    if (last) {
      const jump = g.z - last.z - ((g.sx + last.g.sx) / 2) * (x - last.x) - ((g.sy + last.g.sy) / 2) * (y - last.y);

      if (abs(jump) > 0.03) note(abs(jump) > 0.2 ? 'big' : abs(jump) > 0.05 ? 'medium' : 'small', 'step', x, y, g.z, p.name, jump);
      else if (hypot(g.sx - last.g.sx, g.sy - last.g.sy) > 0.06) note('small', 'slope jumps', x, y, g.z, p.name, hypot(g.sx - last.g.sx, g.sy - last.g.sy));
      was[k] = { x, y, z: g.z, g };
    } else was[k] = { x, y, z: g.z, g };
    if (!/asphalt|sett/.test(g.kind)) note('medium', `wrong ground: ${g.kind}`, x, y, g.z, p.name, side);
  });
  if (i % 5 || p.z === undefined) return;
  // free width: how far a straight cut across the lane goes before a wall, a post or a kerb of more than 3 cm
  const all = solid(p.x, p.y, 6),
    free = [1, -1].map((side) => {
      let z = p.z;
      for (let d = 0.05; d < 5; d += 0.05) {
        const x = p.x + nx * side * d, y = p.y + ny * side * d, g = ground(x, y, z + 0.4);
        if (all.some((o) => hits(o, x, y, z) < 0.03)) return [d, 'wall'];
        if (!g || abs(g.z - z) > 0.03) return [d, 'kerb'];
        z = g.z;
      }
      return [5, ''];
    });
  p.free = free;
  const wide = free[0][0] + free[1][0];
  if (wide < 2.6) note(wide < 2 && free.every((f) => f[1] === 'wall') ? 'big' : 'medium', 'narrow', p.x, p.y, p.z, p.name, wide);
  const near = min(...all.map((o) => hits(o, p.x, p.y, p.z)));
  if (near < 1.1) note('big', 'wall or post in the lane', p.x, p.y, p.z, p.name, near);
});

// ---------- 2. the real physics along it, only throttle, brake and steering
const { createCar } = await import('/drive/car.js');
export function drive(top, each) {
  const car = createCar({ ground, solid }),
    out = { top, stuck: [], hits: [], air: [], peak: [], seconds: 0, off: 0, scrape: 0, fastest: 0 },
    spot = () => [car.p[0], car.p[1], car.p[2] - 0.55].map((v) => +v.toFixed(1)),
    keep = (list, value, better = (a, b) => abs(a) > abs(b)) => {
      const at = spot(), old = list.find((o) => hypot(o.at[0] - at[0], o.at[1] - at[1]) < 4);
      if (!old) list.push({ at, value });
      else if (better(value, old.value)) Object.assign(old, { at, value });
    };
  car.place(line[0].x, line[0].y, line[0].h);
  let i = 0, still = 0, vz = 0, air = 0, slow = 0, quiet = 2;
  const dt = 1 / 240;
  for (; out.seconds < 900; out.seconds += dt) {
    const [x, y] = car.p, v = car.speed;
    while (i < line.length - 1 && hypot(line[i + 1].x - x, line[i + 1].y - y) <= hypot(line[i].x - x, line[i].y - y)) i++;
    if (i > line.length - 60) break;
    car.update(dt, pilot(car, i, top));
    out.off = max(out.off, hypot(line[i].x - x, line[i].y - y));
    out.fastest = max(out.fastest, v * 3.6);
    if (car.hit > 0.3) keep(out.hits, car.hit);
    car.hit = 0;
    if (car.scrape > 0.05) out.scrape = max(out.scrape, car.scrape);
    car.scrape = 0;
    // over 50 ms the sett's own roughness mostly cancels out; a kerb or a step does not
    slow += ((car.v[2] - vz) / dt - slow) * (dt / 0.02);
    vz = car.v[2];
    if (out.seconds > quiet && abs(slow) > 3.5) keep(out.peak, slow / 9.81);
    air = car.wheels.some((w) => !w.load) ? air + dt : 0;
    if (out.seconds > quiet && air > 0.02) keep(out.air, air);
    still = abs(v) < 0.4 ? still + dt : 0;
    if (still > 6 || car.p[2] < line[i].z - 1 || car.upside()) {
      // cannot go on, fallen through, or on its roof: noted, and set down 10 m further on to see the rest
      out.stuck.push({ at: spot(), value: car.p[2] - 0.55 - line[i].z });
      i = min(line.length - 1, i + 100);
      car.place(line[i].x, line[i].y, line[i].h);
      still = vz = air = slow = 0;
      quiet = out.seconds + 2;
    }
    each?.(car, out);
  }
  return out;
}

// ---------- 3. the R key from places without a road: the car must stand on a street for cars, along it, free, and drive on
const { wayBack } = await import('/drive/city.js');
export function rescued(x, y, z = -6) {
  const car = createCar({ ground, solid }),
    way = wayBack({ ground, solid }),
    g = ground(x, y);
  way.start(x, y, 0, (g?.z ?? z) + 0.55);
  car.p = [x, y, z - 3];
  way.back(car);
  for (let i = 0; i < 60; i++) car.update(1 / 60, {});
  const at = [car.p[0], car.p[1]],
    road = car.wheels.filter((w) => w.load > 800 && /asphalt|sett/.test(w.kind)).length;
  for (let i = 0; i < 150; i++) car.update(1 / 60, { throttle: 0.4 });
  const far = hypot(car.p[0] - at[0], car.p[1] - at[1]);
  return { at, turned: car.heading(), away: hypot(at[0] - x, at[1] - y), far, good: road === 4 && !car.hit && far > 4 && car.axes()[2][2] > 0.93 };
}

if (MAIN) {
  const place = (f) => `${f.x.toFixed(1)}, ${f.y.toFixed(1)}, ${f.z.toFixed(2)}`,
    runs = [30, 50].map((v) => drive(v));
  console.log(`Walk checked: ${COPY}app/ · places in the check: ${spots.filter((p) => p.up).map((p) => p.folder).join(', ') || 'NONE'} · too far from the route: ${on.filter((n) => !absent.includes(n) && !spots.some((p) => p.folder === n)).join(', ') || 'none'}`);
  for (const n of absent) console.log(`!!!!!!!! PLACE NOT LOADED: ${n}. Its ground and walls are missing from everything below`);
  for (const size of ['big', 'medium', 'small']) for (const f of found.filter((q) => q.size === size)) console.log(size.padEnd(7), f.what.padEnd(26), place(f).padEnd(24), f.name.padEnd(20), f.value.toFixed(3), `(${f.n} samples)`);
  console.log(`${round(line.length * STEP)} m checked. Metres of each kind of ground:`, JSON.stringify(kinds, (k, v) => (typeof v === 'number' ? round(v) : v)));
  for (const r of runs) {
    console.log(`${r.top} km/h: ${r.stuck.length ? 'NOT the whole route' : 'whole route'}, ${round(r.seconds)} s, at most ${r.off.toFixed(2)} m off the line, body on the ground ${r.scrape.toFixed(2)}`);
    for (const k of ['stuck', 'hits', 'air', 'peak']) console.log(`  ${{ stuck: 'could not go on (m above the road)', hits: 'knocks (m/s)', air: 'a wheel off the ground (s)', peak: 'up or down (g)' }[k]}:`, r[k].map((q) => `${q.value.toFixed(2)} at ${q.at.join(',')}`).join(' · ') || 'none');
  }
  let lost = 0;
  for (const [name, x, y] of [['middle of Rossio', 0, 0], ['Rua Augusta', 36, -300], ['courtyard in the Baixa', 70, -300], ['Praça do Comércio', 30, -740], ['river', 30, -860], ['courtyard by the Carmo', -120, -150]]) {
    const q = rescued(x, y);
    if (!q.good) lost++;
    console.log(`R from ${name}:`, q.good ? 'on a road' : 'NOT GOOD', `at ${q.at.map((v) => v.toFixed(1)).join(', ')}, ${round((q.turned * 180) / PI)} deg, ${q.away.toFixed(0)} m away, drives on ${q.far.toFixed(1)} m`);
  }
  const big = lost + absent.length + found.filter((f) => f.size === 'big').length + runs.reduce((n, r) => n + r.stuck.length + r.hits.filter((h) => h.value > 1).length, 0);
  console.log(big ? `NOT GOOD: ${big} big` : 'no big spot');
  process.exit(big ? 1 : 0);
}
