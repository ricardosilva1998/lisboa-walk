// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node drive/moving.mjs: jumping (city/main.js) and the one key E (app/enter.js) in Node, in about 15 seconds, with the page's own code, real tiles and places and the real car. WALK=<folder> checks a patched copy, LISBON=<repo> when this file lies elsewhere. Lines with "!!" have failed.
// Not the page's own: the picture (nothing is drawn, only the decision to draw), the page's elements, and the menu, of which only "keeps every key while it is open" is played.
import module from 'node:module';
import { existsSync, readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';

const ROOT = process.env.LISBON ? resolve(process.env.LISBON) + '/' : new URL('..', import.meta.url).pathname,
  COPY = resolve(ROOT, process.env.WALK || '.') + '/',
  file = (p) => (existsSync(COPY + p) ? COPY + p : ROOT + p),
  text = (p) => readFileSync(file(p), 'utf8'),
  json = (p) => JSON.parse(text(p)),
  between = (s, a, b) => { const i = s.indexOf(a), j = b ? s.indexOf(b, i) : s.length; if (i < 0 || j < 0) throw new Error(`the page changed: "${a}" is gone`); return s.slice(i, j); },
  { hypot, abs, max, min, PI, sqrt } = Math,
  sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let bad = 0;
const say = (ok, what, value = '') => { if (!ok) bad++; console.log(ok ? '  ' : '!!', what, value); };

// ---------- a page without a browser
const blank = { data: new Uint8ClampedArray(4 * 2048 ** 2), addColorStop() {} },
  context = new Proxy({}, { get: (t, k) => t[k] ?? (() => blank), set: (t, k, v) => ((t[k] = v), true) });
class El {
  constructor() { this.found = {}; this.kids = []; this.style = {}; const on = new Set(); this.classList = { on, add: (c) => on.add(c), remove: (c) => on.delete(c), toggle: (c, v = !on.has(c)) => (v ? on.add(c) : on.delete(c)), contains: (c) => on.has(c) }; }
  querySelector(s) { return s === 'dialog[open]' ? null : (this.found[s] ??= new El()); }
  querySelectorAll() { return Array.from({ length: 9 }, () => new El()); }
  attachShadow() { return (this.root = new El()); }
  append(...k) { this.kids.push(...k); }
  appendChild(k) { this.kids.push(k); return k; }
  replaceChildren(...k) { this.kids = k; }
  get words() { return this.textContent ?? this.kids.map((k) => k.words ?? k).join(' '); }
  getContext() { return context; }
  insertAdjacentHTML() {} setAttribute() {} addEventListener() {} removeEventListener() {} focus() {} remove() {} getBoundingClientRect() { return {}; }
}
const lists = { true: [], false: [] }, canvas = new El();
let clock = Math.ceil(performance.now()), dialog = null, menuOpen = false, loop = null;
Object.assign(globalThis, {
  window: globalThis, innerWidth: 1280, innerHeight: 720, devicePixelRatio: 1,
  location: { search: '', href: 'http://lisbon/', origin: 'http://lisbon' },
  sessionStorage: { getItem: () => null, setItem() {}, removeItem() {} },
  addEventListener: (type, f, how) => lists[!!(how?.capture ?? how)].push([type, f]), removeEventListener() {},
  dispatchEvent(e) { let ended = false; const event = { type: e.type, code: e.code, key: e.key ?? '', repeat: !!e.repeat, metaKey: !!e.metaKey, ctrlKey: false, altKey: false, target: canvas, prevented: false, preventDefault() { this.prevented = true; }, stopPropagation() { ended ||= 'after'; }, stopImmediatePropagation() { ended = 'now'; } }; // the window's two turns: on the way down, on the way up
    for (const way of [true, false]) { if (ended) break; for (const [type, f] of [...lists[way]]) if (type === e.type && ended !== 'now') f(event); } return event; },
  document: { timeline: { get currentTime() { return clock; } }, body: new El(), hidden: false, activeElement: null, pointerLockElement: null, addEventListener() {}, removeEventListener() {}, querySelector: (s) => (s === 'dialog[open]' ? dialog : s === '#lisboa-menu' ? null : canvas), createElement: () => new El(),
    createElementNS: () => ({ width: 1, height: 1, addEventListener(k, f) { if (k === 'load') setTimeout(() => f.call(this), 1); }, removeEventListener() {}, set src(v) {} }) },
});
globalThis.Path2D = class {};
Object.defineProperty(navigator, 'userActivation', { value: { hasBeenActive: false } }); // no sound: drive/sound.js waits for a first click
addEventListener('keydown', (e) => { if (menuOpen) e.stopPropagation(); }, true); // as menu/menu.js does, before everybody else
const key = (code, more) => dispatchEvent({ type: 'keydown', code, key: code.replace('Key', '').toLowerCase(), ...more }), up = (code) => dispatchEvent({ type: 'keyup', code });

// ---------- the city from drive/route.mjs; what is patched, the car's files too, comes from the copy. "?real": the real drive.js instead of route's stand-in
let square0 = null;
globalThis.seenCity = (c) => { square0 = c.square; };
const mine = {
  resolve(s, c, next) {
    const real = c.parentURL?.endsWith('?real') && /^(\.|\/drive\/)/.test(s) ? '?real' : '';
    if (s === '/city/main.js') return { url: 'data:text/javascript,globalThis.city = globalThis.openCity()', shortCircuit: true, format: 'module' };
    if (s === '/app/car.js' && !square0) return { url: 'data:text/javascript,' + encodeURIComponent("export const addCar = async (w, c) => { globalThis.seenCity(c); return (await import('/app/car.js?first')).addCar(w, c); }"), shortCircuit: true, format: 'module' };
    if (s === '/app/car.js') s += '?real';
    if (/^\.\.?\//.test(s) && c.parentURL?.startsWith('file:') && (real || s !== './drive.js')) { // beside a patched file most others are still the repo's
      const p = new URL(s, c.parentURL).pathname;
      for (const at of [COPY, ROOT]) if (p.startsWith(at) && !p.includes('node_modules')) return { url: pathToFileURL(file(p.slice(at.length))).href + real, shortCircuit: true, format: 'module' };
    }
    if (/^\/(app|city|drive)\//.test(s) && !s.startsWith(ROOT)) return { url: pathToFileURL(file(s.slice(1).split('?')[0])).href + (real || (s.endsWith('?real') ? '?real' : '')), shortCircuit: true, format: 'module' };
    return next(s, c);
  },
};
const { registerHooks } = module;
module.registerHooks = (h) => { registerHooks(h); return registerHooks(mine); }; // asked before route's own
module.syncBuiltinESMExports();
if (!existsSync(COPY + 'app/town.js')) delete process.env.WALK; // only the patched files: the rest comes from the repo
const { T } = await import(pathToFileURL(ROOT + 'drive/route.mjs').href), THREE = await import('three'), road = await import('/city/road.js');

// ---------- city/main.js: its own text for walking, keys, the loop and window.city; round it only what it asks for
const MAIN = text('city/main.js'), WALK = text('app/walk.js'), ROSSIO = text('app/rossio.js'), L = json('layout.json'), drawn = { n: 0, y: 0, all: null },
  town = Object.create(T, { busy: { value: false }, river: { value: null }, spots: { get: () => T.spots && Object.create(T.spots, { mover: { value: null } }) } }), // no tram drives past: it would keep the picture awake
  camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.1, 700),
  renderer = new Proxy({ autoClear: true, shadowMap: {}, xr: {}, domElement: canvas, info: { render: {}, programs: [], reset() {} }, coordinateSystem: THREE.WebGLCoordinateSystem, getRenderTarget: () => null, setAnimationLoop: (f) => (loop = f), getContext: () => context }, { get: (t, k) => (k in t ? t[k] : () => {}) }),
  scene = new THREE.Scene(),
  square = new Function('THREE', 'L', 'solid', 'R', `const loaded = new Set(['monument', 'street', 'north']);
    ${between(ROSSIO, 'const CELL = .1, solid', '\n').replace(/solid = new Set\(\),?/, '')}\n ${between(ROSSIO, 'const [basinX', 'const SHADE_EDGE')}
    const Q = { loaded, clear }; ${between(WALK, 'const MOUTH =', '\n')}\n ${between(WALK, 'const STAIRS =', '\n')}\n ${between(WALK, 'const NORTH_BASIN =', '\n')}\n ${between(WALK, 'const east = y =>', 'const drop = o =>')} return place;`);
T.squareIn = () => false; // app/walk.js brings it: is Rossio in the mirror?
scene.add(new THREE.Mesh(T.dome.geometry, T.dome.material));
globalThis.openCity = () => new Function('THREE', 'S', 'R', 'road', 'town0', 'square0', 'camera', 'canvas', 'renderer', 'scene', 'drawn', `
  const { inside, works } = road, both = [S, R], middle = ({ axis: [[a, b], [c, d]] }) => y => a + (c - a) * (y - b) / (d - b), cx = middle(S), cx2 = middle(R), speedLine = () => new Proxy({}, { get: () => () => {} }), mid = [cx, cx2], OVER = cx2(-300) - cx(-300), home = (x, y) => +(x - cx(y) > OVER / 2), B = (x, y, z) => new THREE.Vector3(x, z, -y), $ = () => ({}), query = new URLSearchParams(''), help = {}, began = 0, loaded = new Map(), spent = 0, copies = 0;
  ${between(MAIN, 'let square = null, town = null', '\nfunction resize')}
  W = 1280; H = 720; town = town0; square = square0;
  ${between(MAIN, 'const wallAt =', 'const solids =')}\n ${between(MAIN, 'const solids =', '\n')}\n for (const [x, y] of works(R, cx2).posts) solids.push([x - cx(y), y, .32, .32]);
  const follow = () => {}, rehearse = 0, beneath = 0, claim = 0, bench = 0, eyeStops = 0, refill = 0, afterJump = 0; let more = false, opening = false; const todo = [], plan = [], from = 0;
  function renderFrame(force) { camera.updateMatrixWorld(); VP.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); ${between(MAIN, 'const own = window.walk?.car', '\n')}\n ${between(MAIN, 'const same = history', ' const j = frame')} drawn.n++; drawn.y = camera.position.y; drawn.all?.push(drawn.y); lastVP.copy(VP); history = true; }
  ${between(MAIN, '// ---------- walking', '// ---------- keeping the street')}
  ${between(MAIN, 'let shown = 0;', 'async function bench')}
  ${between(MAIN, 'window.city = {')} window.city.square = square; window.city.loading = { whole: true }; return window.city;`)(THREE, json('city/data/rua-augusta.json'), json('city/data/rua-da-prata.json'), road, town, Object.assign(square0, { place: square(THREE, L, square0.solid, 0.35), begins: -102.2, flow() {}, pictures: () => ({}) }), camera, canvas, renderer, scene, drawn);

location.search = '?car';
const walk = (globalThis.walk = {}), { game } = await import('/app/game.js');
const hints = { parts: null, mode: null }, HINTED = /walk\.hint/.test(text('app/enter.js')); // since version 11 the menu draws the line, app/enter.js only tells it
if (HINTED) walk.hint = (parts, mode) => Object.assign(hints, { parts, mode });
game(walk);
walk.goal = null; // nothing is loaded ahead here
for (let i = 0; !walk.car && i < 400; i++) { await sleep(25); if (loop) { clock += 16; loop(clock); } }
if (!walk.car) { console.log('!! no car after 10 s'); process.exit(1); }
const { me } = city, drive = walk.car, { car } = drive, tick = (n = 1, ms = 1000 / 64) => { while (n--) { clock += ms; loop(clock); } },
  board = HINTED ? null : document.body.kids.map((h) => h.root).filter((r) => r?.found.p).at(-1).found.p, // the line of text of app/enter.js
  line = () => (HINTED ? (hints.parts ?? []).map(({ key, text }) => [key ?? [], text].flat().join(' ')).join(' ') : board.classList.contains('on') ? board.words : ''),
  open = (on) => { menuOpen = on; walk.pause(on); },
  put = (x, y, a, b, z) => { walk.land({ x, y, z, look: [a, b] }); tick(40); };
open(false);

globalThis.probe = { T, city, me, walk, tick, put, key, up, line, drive, car, open, drawn };
if (process.env.PROBE) { await import(pathToFileURL(resolve(process.env.PROBE)).href); process.exit(0); }
// review 9: a bench and the corner of a house stop the car from every side, a hole in the floor is no pit, a leaning wall does not turn it over, and the camera sees the monument
{ const nap = ms => new Promise(r => setTimeout(r, ms)), { createCar } = await import('/drive/car.js'), W = drive.city, go = async (x, y) => { put(x + 6, y, x, y); for (let i = 0; i < 22; i++) { tick(4); await nap(20); } };
  let sd = 11; const rnd = () => ((sd = (sd * 48271) % 2147483647) / 2147483647), send = (x, y, h, v, st, each) => { const c = createCar({ ground: W.ground, solid: W.solid }); if (!c.place(x, y, h)) return; each(c, true); c.v = [Math.cos(h) * v, Math.sin(h) * v, 0]; c.holding = false; if (v < 0) { c.select = 'R'; c.gear = -1; } for (const w of c.wheels) w.spin = v / c.data.roll; for (let k = 0; k < 200; k++) { c.update(1 / 60, { gear: v < 0 ? 'R' : 'D', throttle: v < 0 ? .75 : 1, steer: st, keys: v > 0 }); each(c); } };
  const body = []; for (let a = -2.3; a <= 1.6; a += .3) for (const b of [-.85, -.45, 0, .45, .85]) body.push([a, b]);
  let far = 0, n = 0; for (const [X, Y, x0, x1, y0, y1] of [[-15, -41.65, -16.4, -13.6, -42.1, -41.2], [31.4, 99.6, 20, 31.4, 99.6, 110]]) { await go(X, Y); for (let i = 0; i < 40; i++) { const a = rnd() * 6.28, D = 6 + rnd() * 3, x = X + D * Math.cos(a), y = Y + D * Math.sin(a), v = (2 + rnd() * 7) * (rnd() < .5 ? -1 : 1), h = Math.atan2(Y - y, X - x) + (rnd() - .5) * .9 + (v < 0 ? PI : 0); if (T.shut(x, y, 0)) continue; n++; let out = false; send(x, y, h, v, [0, 1, -1][Math.floor(rnd() * 3)], (c, first) => { if (out) return; const t = c.heading(); for (const [p, q] of body) { const u = c.p[0] + p * Math.cos(t) - q * Math.sin(t), w = c.p[1] + p * Math.sin(t) + q * Math.cos(t), deep = Math.min(u - x0, x1 - u, w - y0, y1 - w); if (first && deep > 0) out = true; else if (!out) far = max(far, deep); } }); } }
  say(far < .3 && n > 60, 'a bench and a house corner hold from every side', `${n} drives, ${far.toFixed(2)} m in at the most`);
  await go(-112, 205); let low = 9, tip = 1; for (const [x, y, h] of [[-114, 199, 90], [-107, 185, 100], [-125, 212, 0], [-95, 216, 180], [-112, 232, 270]]) send(x, y, h / 57.3, 11, 0, c => { low = Math.min(low, c.p[2]); tip = Math.min(tip, c.axes()[2][2]); }); say(low > 3.2 && tip > .9, 'where the walk has no floor (Restauradores) the car does not fall through', `lowest ${low.toFixed(1)}, street 3.4 and up`);
  let over = 0; for (const [x, y, h, v, s] of [[294.3, 111, -21, 4, 1], [280.9, 130, -89, 4, 1], [295.1, 110.9, 145, 8, 1]]) { await go(x, y); for (const a of [-6, 0, 6]) for (const b of [-1.5, 0, 1.5]) { let t = 1; send(x, y, (h + a) / 57.3, v + b, s, c => { t = Math.min(t, c.axes()[2][2]); }); if (t < .7) over++; } } say(!over, 'off a step of 60 cm and along under its edge: it does not roll over', `${over} of 27`);
  await go(-126, 14); let up = 1; for (const [x, y, h, v] of [[-122, 7.6, 140, 11], [-122, 7.6, 148, 11], [-125, 12, 155, 11], [-125, 12, 165, 8], [-125, 12, 165, 14]]) send(x, y, h / 57.3, v, 0, c => { up = Math.min(up, c.axes()[2][2]); }); say(up > .8, 'the leaning wall by the station does not turn it over', up.toFixed(2));
  await go(0, 8); const see = W.sight(0, -9, 0, 0, 2.2); say(see < .8, 'the camera does not look out of the monument', see.toFixed(2)); }

// ---------- 1. jumping
const HIGH = 0.45, { floor } = Math;
put(36, -300, 36, -400);
{ const y0 = drawn.y, at = { ...me };
  tick(400); const rest = drawn.n; tick(20); say(drawn.n === rest, 'standing still the page rests');
  drawn.all = []; const e = key('Space'); tick(60); const top = max(...drawn.all) - y0, frames = drawn.all.findIndex((y, i) => i && y === y0);
  say(e.prevented, 'Space presses no button and scrolls nothing'); say(abs(top - HIGH) < 0.002, 'flat ground, standing: height', top.toFixed(4)); say(abs(frames / 64 - 0.606) < 0.03, '  back after', (frames / 64).toFixed(3) + ' s'); say(drawn.all.length >= 60, '  every picture in the air is drawn', drawn.all.length);
  say(drawn.y === y0 && me.x === at.x && me.y === at.y && me.z === at.z, '  eye and feet exactly as before');
  for (const fps of [20, 30, 144]) { drawn.all = []; key('Space'); tick(fps, 1000 / fps); say(abs(max(...drawn.all) - y0 - HIGH) < 0.02 && drawn.y === y0, `  at ${fps} pictures a second`, (max(...drawn.all) - y0).toFixed(3)); }
  clock = Math.ceil(clock); // whole pictures of 1/64 s from here on: two walks can be compared to the last digit
  const leaps = (press) => { drawn.all = [y0]; for (let i = 0; i < 180; i++) { press(i); tick(); } tick(40); return drawn.all.filter((y, i, l) => y > y0 && l[i - 1] === y0).length; };
  say(leaps((i) => i % 3 || key('Space', { repeat: i > 0 })) === 1, 'held for 3 s: one jump'); say(leaps((i) => i === 0 || i === 10 ? key('Space') : 0) === 1, 'pressed again in the air: no second jump'); say(leaps((i) => i % 60 || key('Space')) === 3, 'three presses, three jumps');
  for (const [what, f] of [['the menu opens', () => { open(true); tick(3); open(false); }], ['the window loses the focus', () => dispatchEvent({ type: 'blur' })], ['set down elsewhere', () => walk.land({ x: 36, y: -300, look: [36, -400] })]]) { key('Space'); tick(12); const h = drawn.y - y0; f(); tick(); say(h > 0.3 && abs(drawn.y - y0) < 1e-9, `${what} in the air: down at once`, h.toFixed(2)); }
  key('Space'); tick(12); open(true); tick(); say(abs(drawn.y - y0) < 1e-9, '  and behind the open menu too'); const held = key('Space'); open(false); tick(5); say(!held.prevented && abs(drawn.y - y0) < 1e-9, '  where Space belongs to the menu');
  drawn.all = null; }
// the same way twice, with and without jumping: every step must be the same
function way(x, y, a, b, seconds, jump, run) {
  put(x, y, a, b); const path = [], eye = () => drawn.y - me.z - 1.62; let low = Infinity, high = 0;
  key('KeyW'); if (run) key('ShiftLeft');
  for (let i = 0; i < seconds * 64; i++) { if (jump && i % 40 === 5) key('Space'); tick(); path.push([me.x, me.y, me.z]); high = max(high, eye()); low = min(low, T.under(me.x, me.y, walk.feet + 1.1)?.z ?? -Infinity); }
  up('KeyW'); up('ShiftLeft'); tick(60); return { path, low, high, gone: hypot(me.x - x, me.y - y), last: eye() };
}
function twice(what, args, seconds, test) {
  for (const run of [false, true]) { const [a, b] = [false, true].map((jump) => way(...args, seconds, jump, run)), same = a.path.every((p, i) => p.every((v, k) => v === b.path[i][k]));
    say(same && test(b, run) && abs(b.high - HIGH) < 0.02 && a.high < 1e-9 && abs(b.last) < 1e-9, `${what}, ${run ? 'running' : 'walking'}: every step the same with and without jumps`, `${b.gone.toFixed(1)} m, eye up to +${b.high.toFixed(2)}, lowest floor ${b.low.toFixed(2)}`); } }
twice('flat, Rua Augusta', [36, -300, 36, -400], 4, (r, run) => r.gone > (run ? 14 : 5));
twice('down and up the kerbs of Rua da Prata', [98.5, -300, 110, -300], 5, (r) => r.gone > 5 && new Set(r.path.map((p) => p[2].toFixed(1))).size > 1);
twice('against a house, Rua Augusta', [36, -300, 60, -300], 4, (r) => r.gone < 8);
twice('against the column of Rossio', [0, -12, 0, 0], 6, (r) => r.gone < 9);
twice('at the edge of the quay, 2.3 m above the shore', [45, -818, 45, -900], 5, (r) => r.gone < 7 && r.low > -7.5);
twice('in the arcade of Praça do Comércio', [-20, -633.6, 12.4, -634.25], 5, (r) => r.gone > 5 && r.low > -7);
twice('up the river steps', [20, -855, 20, -800], 6, (r) => r.gone > 5);

// ---------- 2. the key E: vehicles made of nothing, put where they are needed
const cars = [], made = (door, text = 'Get on') => { const v = { door, n: 0, left: 0, outs: 0, inside: false, line: () => [{ key: 'E', text: 'Get off' }], step() { v.steps = (v.steps ?? 0) + 1; if (v.inside) walk.camera.position.set(500, 50, 500); },
    offer: () => (v.door || v.note ? { ...(v.door && { door: v.door, far: v.far, go() { v.n++; v.inside = true; } }), line: [{ key: v.door ? 'E' : undefined, text }] } : null),
    leave() { v.left++; walk.land({ x: v.spot[0], y: v.spot[1], look: [0, 0] }); v.inside = false; }, out() { v.outs++; v.inside = false; } }; cars.push(v); walk.enter.add(v); return v; }; // it says "inside" until after walk.land: the worst order
const A = made(null, 'Get on A'), Bus = made(null, 'Get on B'), none = () => { for (const v of cars) Object.assign(v, { door: null, note: false }); },
  tryIt = (x, y, a, b) => { put(x, y, a, b); A.door = [a, b, T.under(a, b)?.z ?? walk.feet]; tick(20); const shown = line(), was = A.n; key('KeyE'); const got = A.n - was; if (A.inside) A.inside = false; none(); tick(20); return [shown, got]; };
for (const [what, ...p] of [['in the arcade, pier between', 56, -639, 56, -636.6], ['by the houses of the Chiado', -188, -160, -185.6, -160], ['kiosk in the detailed street', 46.9, -176.7, 46.9, -179.7]]) { const [shown, got] = tryIt(...p); say(!shown && !got, `a wall between feet and door, ${what}: no line, E does nothing`, shown); }
for (const [what, ...p] of [['out in the city', 0, -700, 2.4, -700], ['in the detailed street', 36, -300, 36, -302.4], ['in Rossio', 0, -20, 2.4, -20]]) { const [shown, got] = tryIt(...p); say(shown === 'E Get on A' && got === 1, `nothing between, ${what}: offered, one press gets in once`, shown); }
put(36, -300, 36, -400); { const z = walk.feet; A.door = [36, -302, z]; Bus.door = [36, -301, z]; tick(20); say(line() === 'E Get on B', 'two vehicles: the nearer one', line()); A.door = [36, -300.5, z]; key('KeyE'); say(A.n && A.inside && !Bus.inside, '  asked again at the press, not 250 ms ago'); A.inside = false;
  A.door = [36, -301, z + 2]; Bus.door = null; tick(20); say(!line(), 'a door 2 m higher: nothing'); none(); Bus.note = true; tick(20); say(line() === 'Get on B', 'only a notice: its text', line()); say(!key('KeyE').prevented, '  and E goes on to others'); A.door = [36, -301, z]; tick(20); say(line() === 'E Get on A', '  a door comes before a notice', line()); }
{ const was = A.n; for (const [what, more] of [['held down', { repeat: true }], ['with Cmd', { metaKey: true }]]) { key('KeyE', more); say(A.n === was, `E ${what}: nothing`); } dialog = {}; key('KeyE'); dialog = null; say(A.n === was, 'E while a dialog is open: nothing'); open(true); say(!line(), 'the menu opens: the line goes'); key('KeyE'); menuOpen = false; key('KeyE'); open(false); say(A.n === was, 'E in the menu, or while the walk rests: nothing'); tick(20);
  key('KeyW'); key('KeyE'); say(!city.keys.size, 'getting in: no walking key stays down'); tick(3); say(line() === 'E Get off' && walk.camera.position.x === 500, 'on board: its own line, it moves the camera', line()); A.spot = [36, -310]; const e = key('KeyE'); tick(3); say(A.left === 1 && A.outs === 0 && e.prevented && hypot(me.x - 36, me.y + 310) < 0.01, 'leaving ends in walk.land and is not thrown out once more', `at ${me.x.toFixed(2)}, ${me.y.toFixed(2)}`);
  A.door = [36, -311, walk.feet]; tick(20); key('KeyE'); tick(3); open(true); tick(3); open(false); walk.land({ x: 36, y: -400, look: [36, -500] }); tick(3); say(A.outs === 1 && !A.inside && hypot(me.x - 36, me.y + 400) < 0.01, 'on board, menu, another place: out once, and there', `at ${me.x.toFixed(2)}, ${me.y.toFixed(2)}`); none(); }

// ---------- 3. the Mégane, the real one
const by = () => { if (hypot(drive.car.p[0] - 107.2, drive.car.p[1] + 150) > 5) drive.place(107.2, -150, -PI / 2); put(108.8, -150.4, 100, -150.4); tick(20); }, where = () => hypot(me.x - car.p[0], me.y - car.p[1]);
// where the car is, for the order at E: the nearest point of its outline, `far` metres away, whichever way it stands
{ let off = 0, n = 0; for (const h of [0, 0.7, -PI / 2, 2.5]) { by(); drive.place(107.2, -150, h); tick(3); const [ox, oy] = drive.car.p; for (let k = 0; k < 24; k++) { const a = k * PI / 12, p = [ox + 3.4 * Math.cos(a), oy + 3.4 * Math.sin(a), drive.car.p[2]], o = drive.offer(...p); if (!o) continue; n++; const [x, y] = o.at, f = (x - ox) * Math.cos(h) + (y - oy) * Math.sin(h), l = (y - oy) * Math.cos(h) - (x - ox) * Math.sin(h); off = max(off, abs(hypot(p[0] - x, p[1] - y) - o.far), abs(l) - 0.9, abs(f) - 2.7); } } say(n > 60 && off < 0.01, 'the offer says where the car is: on its outline, `far` metres away', `${n} places, off by ${off.toFixed(3)}`); drive.place(107.2, -150, -PI / 2); }
by(); say(line() === 'E Drive', 'beside the car', line()); { const e = key('KeyE'); tick(5); say(drive.inside && e.prevented && line() === (HINTED ? 'E Get out' : ''), 'E gets in', line()); key('KeyE'); tick(5); say(!drive.inside && where() < 1.7, 'E gets out, beside the door and not where the camera was', where().toFixed(2) + ' m from its middle');
  const start = [me.x, me.y, me.z, ...car.p, walk.camera.fov]; let failed = 0; for (let i = 0; i < 100; i++) for (const on of [true, false]) { key('KeyE'); tick(5); if (drive.inside !== on) failed++; } const end = [me.x, me.y, me.z, ...car.p, walk.camera.fov], off = max(...start.map((v, i) => abs(v - end[i]))); say(!failed && off < 0.01, 'in and out a hundred times ends where it began', `${off.toExponential(1)} m, ${failed} presses lost`); tick(20); say(line() === 'E Drive', '  and offers itself again', line()); }
key('Space'); tick(8); key('KeyE'); tick(3); say(drive.inside && drawn.y === city.camera.position.y, 'getting in during a jump ends it: the eye is where the car puts it'); { dialog = {}; const e = key('KeyE'); dialog = null; tick(3); say(!e.prevented && drive.inside, '  a dialog over it: E does nothing, and the car leaves the key alone'); } { const e = key('Space'); up('Space'); tick(3); key('KeyE'); tick(5); say(e.prevented && !drive.inside && abs(drawn.y - me.z - 1.62) < 1e-9, '  no jump is left over after getting out, nor from the handbrake', (drawn.y - me.z - 1.62).toFixed(3)); }
by(); key('KeyE'); key('KeyW'); tick(150); up('KeyW'); { const v = car.speed; key('KeyE'); tick(20); const slower = car.speed; key('KeyE'); key('KeyW'); tick(30); up('KeyW'); say(v > 3 && slower < v && drive.inside && car.speed > slower, 'E while driving brakes, once more takes it back', `${(v * 3.6).toFixed(0)}, ${(slower * 3.6).toFixed(0)}, ${(car.speed * 3.6).toFixed(0)} km/h`); key('KeyE'); tick(400); say(!drive.inside && where() < 3.5, '  one press: stops and lets out', where().toFixed(2) + ' m'); }
// where it stands for visitors: at the kerb of Rossio's paved middle, from the road and from the paving
for (const [x, what] of [[-25.4, 'road'], [-21.8, 'paving']]) { drive.place(-23.6, 14, -PI / 2); tick(30); put(x, 13.6, -23.6, 13.6); tick(20); const text = line(); key('KeyE'); tick(5); const on = drive.inside; key('KeyE'); tick(5); say(/Drive/.test(text) && on && !drive.inside && where() < 1.7, `parked in Rossio, from the ${what}: in and out`, `${text} ${where().toFixed(2)} m`); }
by(); drive.place(107.2, -150, -PI / 2); tick(30); key('KeyE'); key('KeyW'); tick(60); up('KeyW'); open(true); tick(3); open(false); walk.land({ x: 36, y: -300, look: [36, -400] }); tick(3); say(!drive.inside && hypot(me.x - 36, me.y + 300) < 0.01 && abs(drawn.y - me.z - 1.62) < 1e-9, 'driving, menu, another place: there, on foot', `${me.x.toFixed(2)}, ${me.y.toFixed(2)}`);
for (const [b, what] of [[-4.3, 'in front of'], [4.3, 'behind']]) { drive.place(-23.6, 14, -PI / 2); tick(30); put(-23.6, 14 + b, -23.6, 14); tick(20); const text = line(); key('KeyE'); tick(5); const on = drive.inside; key('KeyE'); tick(5); say(/Drive/.test(text) && on && !drive.inside, `parked in Rossio, 2 m ${what} its bumper`, text); }
for (const [far, want] of [[3, 'Drive'], [0.5, 'Get on A']]) { drive.place(-23.6, 14, -PI / 2); tick(30); put(-23.6, 9.7, -23.6, 14); A.door = [me.x, me.y, walk.feet]; A.far = far; tick(20); say(line() === `E ${want}`, `2 m in front of the car, a tram ${far} m away whose door is "here": the nearer one`, line()); none(); A.far = undefined; }
{ drive.place(-23.6, 14, -PI / 2); put(-23.6, 25, -23.6, 14); tick(20); say(!/Drive/.test(line()), 'parked in Rossio, 9 m behind it: nothing', line()); }
{ const hosts = document.body.kids.filter((h) => h.root?.found['.dash']), seen = () => hosts.map((h) => h.style.display); by(); key('KeyE'); tick(5); open(true); const menu = seen(); open(false); const back = seen(); key('KeyE'); tick(5); say(hosts.length && menu.every((d) => d === 'none') && back.every((d) => !d), 'the menu opens while driving: nothing of the car shows through', `${menu} / ${back}`); }
// aground, a drive wheel in the air or the belly on a kerb: back the way it came it always gets out; against a wall nothing pushes
for (const [what, x, y, h, secs] of [['corner of the São Domingos terrace', 49, 127, 2.65, 3.6], ['  the same, steeper', 49, 127, 2.45, 3.6], ['walls below Rua do Carmo', -77.6, -256, 0.7, 3], ['Rua de Santa Justa', -49.5, -177.2, -3.11, 3]]) { put(x, y + 2.4, x, y); for (let i = 0; i < 20; i++) { tick(5); await sleep(25); }
  drive.place(x, y, h); put(x, y + 2.4, x, y); tick(6); drive.enter(); tick(3); const on = drive.inside; key('KeyW'); tick(Math.round(64 * secs)); up('KeyW'); tick(64); const [a, b] = car.p; key('KeyS'); tick(64 * 5); up('KeyS'); const back = hypot(car.p[0] - a, car.p[1] - b); key('KeyE'); tick(200); if (drive.inside) drive.out(); say(on && back > 1.5, `driven into the ${what.trim()}, then S for 5 s: it backs out`, back.toFixed(2) + ' m'); }
// what the driver reads when the menu draws the hints: the car tells it, and shows nothing of its own
if (HINTED) { const own = document.body.kids.map((h) => h.root).find((r) => r?.found['.dash']).found, quiet = () => !own['.say'].classList.contains('on'), keys = own['.keys'].classList; by(); say(hints.mode === null, 'beside the car: still the keys of somebody on foot', hints.mode); key('KeyE'); tick(5); say(hints.mode === 'car' && line() === 'E Get out' && keys.contains('off'), 'in the car: its keys, and its own row stays hidden', `${hints.mode}, ${line()}`);
  key('KeyT'); tick(2); say(line() === 'Stability control off' && quiet(), 'a short message goes to the menu', line()); await sleep(1900); tick(2); say(line() === 'E Get out', '  and gives way again', line()); key('KeyT'); await sleep(1900); tick(2);
  open(true); tick(2); say(hints.parts === null && hints.mode === 'car', 'the menu opens: no line, still the keys of the car', hints.mode); open(false); tick(2); key('KeyE'); tick(5); say(!drive.inside && hints.mode === null, 'out: the keys of somebody on foot again');
  put(49, 129.4, 49, 127); for (let i = 0; i < 20; i++) { tick(5); await sleep(25); } drive.place(49, 127, 2.65); put(49, 129.4, 49, 127); tick(6); drive.enter(); key('KeyW'); tick(64 * 8); say(line() === 'R Back on the road E Get out' && quiet(), 'pressing on in a corner: both ways out are named', line()); up('KeyW'); tick(20); await sleep(500); tick(2); say(line() === 'E Get out', '  and only as long as it holds', line()); drive.out(); tick(5); }
// houses without walls of their own: the street's floor ends up to a metre before them, and the wall must stand at the street's height all the same
for (const [what, x, y, h] of [['Rua do Arsenal', -188.75, -637.5, -PI / 2], ['Rua do Arsenal, further east', -152.75, -639.5, -PI / 2], ['the street at Largo de São Julião', -114.25, -587.5, PI / 2], ['the Chiado, 25 m up', -102.84, -108.45, 1.22], ['north of Restauradores', -39.5, 289.75, PI]]) { put(x, y, x + 9 * Math.cos(h), y + 9 * Math.sin(h)); for (let i = 0; i < 25; i++) { tick(5); await sleep(25); }
  const on = drive.place(x, y, h), z = car.p[2]; drive.enter(); let deep = 0; key('KeyW'); for (let i = 0; i < 64 * 4; i++) { tick(); if (!drive.city.ground(car.p[0], car.p[1], car.p[2] + 1)) deep++; } up('KeyW'); drive.out(); say(on && !deep && abs(car.p[2] - z) < 1.5, `straight at a house, ${what}: it stops`, `${hypot(car.p[0] - x, car.p[1] - y).toFixed(1)} m on, ${(car.p[2] - z).toFixed(1)} m higher`); }
// a place opens while the car is there, and its floor lies higher than the simple one did: the car comes up with it and does not fall through
for (const [what, x, y, h, inIt] of [['driving in the Chiado', -119, -165, -PI / 2, true], ['parked in the Chiado', -119, -165, -PI / 2, false], ['driving in Rossio', -28, 20, -PI / 2, true]]) { put(x, y + 2.6, x, y); for (let i = 0; i < 20; i++) { tick(5); await sleep(25); } drive.place(x, y, h); tick(200); const z = car.p[2]; if (inIt) drive.enter(); car.p[2] -= 0.6; tick(96); say(abs(car.p[2] - z) < 0.12 && car.axes()[2][2] > 0.97, `the floor comes up 60 cm, ${what}`, `${(car.p[2] - z).toFixed(2)} m from where it stood`); if (drive.inside) drive.out(); }
// a gap between hidden houses where there is no floor and the walk says nothing: the car must not sink its nose in and be caught
for (const [what, x, y, h] of [['west end of Rua do Arsenal', -214.1, -634.1, -1.57], ['the same gap, 2 m on', -212, -634.1, -1.57]]) { put(x, y + 3, x, y - 9); for (let i = 0; i < 25; i++) { tick(5); await sleep(25); } drive.place(x, y, h); drive.enter(); const z = car.p[2]; key('KeyW'); tick(64 * 4); up('KeyW'); const low = car.p[2] - z, [a, b] = car.p; key('KeyS'); tick(64 * 5); up('KeyS'); const back = hypot(car.p[0] - a, car.p[1] - b); drive.out(); say(low > -0.25 && back > 3, `into the gap and back out, ${what}`, `${low.toFixed(2)} m lower, ${back.toFixed(1)} m back`); }
// a house front that is listed the wrong way round: the car drove in from the street and its back then held it
{ put(-147, -583, -147, -570); for (let i = 0; i < 25; i++) { tick(5); await sleep(25); } let caught = 0; for (const x of [-147.6, -146.7, -145.8]) { const h = x < -146 ? 1.42 : PI / 2; drive.place(x, -583, h); drive.enter(); key('KeyW'); tick(64 * 5); up('KeyW'); const [a, b] = car.p; if (a > -146.5 && b > -577) caught++; let way = 0; key('KeyS'); for (let i = 0; i < 64 * 5; i++) { tick(); way = max(way, hypot(car.p[0] - a, car.p[1] - b)); } up('KeyS'); if (way < 3) caught++; drive.out(); } say(!caught, 'never behind a wall listed the wrong way round', `${caught} times`); }
// tail to the Arco do Bandeira: its wall was turned round by mistake, and the camera stood in the pillar: a blank picture
{ put(0, -90, 0, -80); for (let i = 0; i < 25; i++) { tick(5); await sleep(25); } const into = []; for (const x of [-4, -3, -1, 1, 3, 5]) { drive.place(x, -95.9, PI / 2); if (!drive.inside) drive.enter(); drive.view = 'chase'; tick(64 * 2); const y = -walk.camera.position.z; if (y < -101.4) into.push(`${x}: ${y.toFixed(1)}`); } drive.out(); tick(5); say(!into.length, 'tail to the Arco do Bandeira: the camera stays before its wall', into.join(', ')); }
// houses whose walls the camera sees over or past: it comes nearer to the car instead of standing deep inside
{ const T0 = T, shut = (x, y, z) => (T0.detailed(x, y) ? !globalThis.probe.city.free(x, y) : T0.shut(x, y, z)), into = []; for (const [x, y, d] of [[106.4, -332.5, 173], [127.7, -483.9, 30], [-103.9, -178.6, 166]]) { put(x, y + 3, x, y); for (let i = 0; i < 25; i++) { tick(5); await sleep(25); } drive.place(x, y, d * PI / 180); if (!drive.inside) drive.enter(); drive.view = 'chase'; tick(64 * 3); const c = walk.camera.position; if ([[0, 0], [0.8, 0], [-0.8, 0], [0, 0.8], [0, -0.8]].every(([a, b]) => shut(c.x + a, -c.z + b, car.p[2] - 0.5))) into.push(`${x} ${y}`); drive.out(); tick(5); } say(!into.length, 'the camera never stands deep inside a house', into.join(', ')); }
// left somewhere: it stays while you are near it or near its own place, and goes home when you are far from both
{ const home = [-23.6, 14], at = () => hypot(car.p[0] - home[0], car.p[1] - home[1]); drive.place(107.2, -150, -PI / 2); put(108.8, -150.4, 100, -150.4); tick(40); const near = at(); put(-10, -30, 0, -30); tick(40); const seen = at(); put(36, -400, 36, -500); tick(40); say(near > 100 && seen > 100 && at() < 1, 'left in Rua da Prata: stays while you are near it or near Rossio, goes home when you are far away', `${near.toFixed(0)}, ${seen.toFixed(0)}, ${at().toFixed(1)} m from its place`); }
// between car and house, where the walk feels a wall at the car's middle door: E lets you in where it let you out
{ put(100.46, -245.35, 101.3, -244.7); for (let i = 0; i < 25; i++) { tick(5); await sleep(25); } drive.place(101.3, -244.7, 127 * PI / 180); tick(60); put(100.46, -245.35, 101.3, -244.7); tick(20); const text = line(); key('KeyE'); up('KeyE'); tick(5); say(/Drive/.test(text) && drive.inside, 'E between car and wall in Rua da Prata', text);
  // while it rolls nobody needs to read how to get out: the line lay over the back of the car
  drive.place(107.2, -150, -PI / 2); if (!drive.inside) drive.enter(); tick(30); const still = JSON.stringify(drive.line); tick(64 * 9); const read = drive.line; key('KeyW'); tick(64 * 3); const rolling = JSON.stringify(drive.line), v = car.speed; up('KeyW'); say(/Get out/.test(still) && v > 5 && !read && !/Get out/.test(rolling), 'E Get out is written for eight seconds while it stands, not while it drives', rolling); drive.out(); tick(5); }
// left alone it falls asleep after two seconds: a bus that swings into it in a bend must still push it aside, not drive through it
{ const src = text('parts/vehicles/near.js'), i = src.indexOf('export function walls('), walls = new Function(`return (${src.slice(i + 7, src.indexOf('\n}', i) + 2)})`)(), v = T.spots.all.find((p) => p.folder === 'vehicles'), was = v.up; put(110.4, -152, 107, -152); drive.place(107.2, -150, -PI / 2); tick(64 * 5);
  const w = { x: car.p[0] + 0.93 + 1.28 - 0.4, y: -138 }, x0 = car.p[0]; let deep = 0; // its side runs 40 cm inside the car's
  v.up = { solid: (x, y, r) => (hypot(x - w.x, y - w.y) < 14 + r ? walls([w.x, w.y], [0, -1], [-6, 6, 1.28], -9, 12, 4).filter((o) => { const c = o.bx - o.ax, d = o.by - o.ay, k = max(0, min(1, ((x - o.ax) * c + (y - o.ay) * d) / (c * c + d * d))); return hypot(x - o.ax - k * c, y - o.ay - k * d) <= r; }) : []) };
  for (let k = 0; k < 64 * 6; k++) { w.y -= 4 / 64; tick(); if (abs(car.p[1] - w.y) < 5) deep = max(deep, 0.93 + 1.28 - abs(car.p[0] - w.x)); }
  v.up = was; say(abs(car.p[0] - x0) > 0.25, 'a bus runs into the car left alone: it is pushed aside', `moved ${(car.p[0] - x0).toFixed(2)} m, still inside ${deep.toFixed(2)} m`); }
{ let pressed = 0; navigator.getGamepads = () => [{ connected: true, mapping: 'standard', axes: [0, 0, 0, 0], buttons: Array.from({ length: 16 }, (_, i) => ({ value: i === 3 ? pressed : 0 })) }]; drive.place(107.2, -150, -PI / 2); by(); pressed = 1; tick(5); const got = drive.inside; pressed = 0; tick(5); pressed = 1; tick(5); say(got && !drive.inside, 'the controller gets in and out by the same way'); navigator.getGamepads = () => []; }
{ let alone; const { addDriving } = await import('/drive/join.js?real'), keys = new Set(), at = [36, -300], set = []; const other = await addDriving({ camera: new THREE.PerspectiveCamera(), scene: new THREE.Scene(), renderer, far: T.far, keys, feet: walk.feet, wanted: false, flying: false, at: () => at, go: (p) => set.push(p), toggle() {}, beforeDraw: (f) => (alone = f) }, { at: [38, -300, -PI / 2], also: { ground: T.own, solid: () => [] } });
  for (let i = 0; i < 60; i++) { clock += 16; alone(); } key('KeyE'); const got = other.inside; clock += 16; alone(); key('KeyE'); for (let i = 0; i < 9; i++) { clock += 16; alone(); } say(got && !other.inside && set.length === 1, 'without app/enter.js, as on /drive/: the car has its own E'); }
console.log(bad ? `NOT GOOD: ${bad}` : 'all good'); process.exit(bad ? 1 : 0);
