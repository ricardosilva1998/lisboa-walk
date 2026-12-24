// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node app/trips.test.mjs [folder,folder]: every trip from every card of the menu, the middle of every place and the start screen to every card and every place, with the real rules of places.js, the real outlines and cards, and made-up models. A trip whose places never all come leaves the visitor on the loading screen for ever
// Without names: all places that have a place.json, more than any release holds, and the list of app/places.json
import assert from 'node:assert'; import { existsSync, readdirSync, readFileSync } from 'node:fs'; import { registerHooks } from 'node:module'; import * as THREE from 'three';
const root = new URL('..', import.meta.url), json = f => JSON.parse(readFileSync(new URL(f, root)));
globalThis.make = async (scene, kit) => { await kit.load('x'); return { ground: () => null, full: async () => {}, light() {}, dispose() {} }; };
registerHooks({ resolve: (s, c, next) => /^\/parts\/\w+\/near\.js$/.test(s) ? { url: 'data:text/javascript,export const add = globalThis.make;', shortCircuit: true } : next(s, c) });
const { places } = await import('./places.js'), cards = json('menu/places.json').filter(p => p.stand && p.state !== 'shut'), START = { name: 'START', stand: [390, -1540], h: 330 };
async function trips(names) {
  const scene = new THREE.Scene(); scene.userData.defines = {}; const town = { scene, hide() {}, redraw() {}, answer() {} }, bad = []; let now = 1000, longest = 0, n = 0;
  const P = await places({ names, get: async u => ({ ...json(u.slice(1)), add: 'add' }), town, load: async () => new THREE.Group(), drop() {}, survey() {}, below: () => null });
  const step = async (at, goal) => { P.follow({ x: at.stand[0], y: at.h ?? 2, z: -at.stand[1] }, .1, now += 300, goal); await new Promise(r => setImmediate(r)); }, eye = p => ({ x: p.stand[0], y: p.stand[1] });
  const rest = async at => { for (let k = 0, quiet = 0; k < 200 && quiet < 3; k++) { await step(at, null); quiet = P.busy ? 0 : quiet + 1; } }, go = async (a, b) => { globalThis.walk = { covered: true }; const { x, y } = eye(b); for (let k = 0; k < 120; k++) { if (P.share(x, y).done === 1) { longest = Math.max(longest, k); return true; } await step(a, { x, y }); } return false; };
  const mid = a => (Math.min(...a) + Math.max(...a)) / 2, spots = [...cards, ...P.all.map(p => ({ name: 'middle of ' + p.folder, stand: [mid(p.outline.map(q => q[0])), mid(p.outline.map(q => q[1]))] }))];
  for (const a of [START, ...spots]) for (const b of spots) if (a !== b) { await rest(a); n++; if (!await go(a, b)) bad.push(`${a.name} > ${b.name} (waits for ${P.share(...b.stand.slice(0, 2)).next})`); }
  delete globalThis.walk; return { n, bad, longest }; }
const every = readdirSync(new URL('parts/', root)).filter(f => existsSync(new URL(`parts/${f}/place.json`, root))), sets = process.argv[2] ? [process.argv[2].split(',')] : [json('app/places.json'), every]; let ok = true;
for (const names of sets) { const { n, bad, longest } = await trips(names); console.log(`${bad.length ? 'BAD ' : 'ok  '} ${names.length} places, ${bad.length} of ${n} trips never get ready, the longest takes ${longest} changes`); for (const b of bad.slice(0, 5)) console.log('     ' + b); ok &&= !bad.length; }
assert(ok, 'trips that never land');
