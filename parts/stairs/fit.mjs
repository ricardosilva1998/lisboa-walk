// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/stairs/fit.mjs [name] [folder of a far build]      does an edge() wall cover the drop of the simple city's ground? Cuts across the wall every metre with the city's real ground, no browser.
import { readFileSync } from 'node:fs'; import { resolve } from 'node:path';
const ROOT = new URL('../..', import.meta.url).pathname, [name = 'alegria', folder = 'far'] = process.argv.slice(2), FAR = resolve(ROOT, folder), file = u => u.startsWith('/far/') ? FAR + u.slice(4) : ROOT + u.slice(1);
globalThis.fetch = async u => { const b = readFileSync(file(u)); return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) }; };
globalThis.document = { createElementNS: () => ({ addEventListener: (t, f) => t === 'load' && setTimeout(f), removeEventListener() {} }) }; globalThis.self = globalThis;
const { openFar } = await import(FAR + '/tiles.js'), far = await openFar({ add() {}, remove() {} }, { around: false }), { WALL, level } = await import('./orders.js');
const near = async ([x, y]) => { const eye = { x, y: 81, z: -y, clone: () => eye, distanceTo: () => 0 }; while (far.follow(eye)) await new Promise(r => setTimeout(r, 2)); };
let bad = 0; const f = v => v === undefined ? '  - ' : v.toFixed(1);
for (const [n, d] of JSON.parse(readFileSync(new URL(`data/${name}.json`, import.meta.url))).entries()) { const s = d.high === 'l' ? 1 : -1, half = WALL.thick / 2, T = level(d.top), off = { bulge: [], gap: [], buried: [] };
  for (let i = 0; i < d.line.length; i++) { const a = d.line[Math.max(0, i - 1)], b = d.line[Math.min(d.line.length - 1, i + 1)], p = d.line[i], l = Math.hypot(b[0] - a[0], b[1] - a[1]), N = [-(b[1] - a[1]) / l * s, (b[0] - a[0]) / l * s]; if (d.top[i] - d.foot[i] < WALL.least) continue; await near(p);
    const z = t => far.under(p[0] + N[0] * (t + WALL.lean), p[1] + N[1] * (t + WALL.lean))?.z, top = T[i] + WALL.above;      // t: metres from the middle of the wall towards the upper side
    if (z(-half - .03) > d.foot[i] + .6) off.bulge.push([i, z(-half - .03) - d.foot[i]]); if (z(half + .03) < top - 1.1) off.gap.push([i, top - z(half + .03)]); if (z(half + .1) > top + .02) off.buried.push([i, z(half + .1) - top]);
    if (process.argv.includes('--all')) console.log(n, i, p.map(v => v.toFixed(1)).join(), 'top', f(d.top[i]), 'foot', f(d.foot[i]), '| ground', [-1.2, -.6, -.4, -.25, 0, .25, .4, .6, 1.2].map(t => f(z(t))).join(' ')); }
  const say = (k, w) => { if (off[k].length) { if (k !== 'gap') bad++; console.log(`${name} ${n}: ${w} at ${off[k].length} points:`, off[k].map(([i, v]) => `${i} (${d.line[i].map(q => Math.round(q))}) ${v.toFixed(2)}`).slice(0, 14).join('; ')); } };
  say('bulge', 'the city\'s ground stands out in front of the wall'); say('gap', 'the upper ground lies more than 1.1 m below the coping, one sees the back of the wall'); say('buried', 'the upper ground covers the coping'); }
console.log(bad ? 'NOT covered' : 'OK'); process.exit(bad ? 1 : 0);
