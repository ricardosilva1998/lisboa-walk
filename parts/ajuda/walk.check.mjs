// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// [WALK=<site>] node parts/ajuda/walk.check.mjs [0.6]      every way of ways.json with the page's own step, no browser, about a minute. 0.6: turns as loosely as look.mjs --walk
import { readFileSync } from 'node:fs'; import { resolve } from 'node:path';
process.env.WALK = resolve(process.env.WALK ?? '.') + '/'; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=ajuda' };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), NEAR = +(process.argv[2] ?? .3);
const P = T.spots.all.find(q => q.folder === 'ajuda'); let bad = 0, clock = performance.now();
const load = async (x, y) => { const eye = new Vector3(x, 5, -y), t0 = performance.now(); let gone = 1; for (let i = 0; i < 3 || (gone || T.spots.busy || !P.up) && performance.now() - t0 < 15000; i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, clock += 300, null); await new Promise(r => setTimeout(r, 5)); } return gone; };
for (const [n, path] of Object.entries(JSON.parse(readFileSync('parts/ajuda/ways.json')))) { let [x, y] = path[0], at = [x, y]; await load(x, y); let z = T.under(x, y)?.z, why = z === undefined ? 'no floor at start' : '';
  for (const [i, [u, v]] of path.slice(1).entries()) { for (let k = 0, still = 0; !why; k++) { const d = Math.hypot(u - x, v - y); if (d < (i === path.length - 2 ? 1.2 : NEAR)) break; if (Math.hypot(x - at[0], y - at[1]) > 40) { await load(x, y); at = [x, y]; }
      const s = Math.min(.1, d), was = [x, y], to = T.step(x, y, (u - x) / d * s, (v - y) / d * s, z, () => false); if (to) [x, y, z] = to; still = Math.hypot(x - was[0], y - was[1]) < s / 10 ? still + 1 : 0; if (still > 40 || k > 2500) why = `stuck at ${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)} to ${u}, ${v}`; } if (why) break; }
  if (why) bad++; console.log(why ? 'BAD' : 'ok ', n, why); }
console.log('bad', bad); process.exit(bad ? 1 : 0);
