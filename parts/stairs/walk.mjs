// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The walker of the game without a browser: `step` and `touching` are read out of app/around.js, so a change there is tested too.
import { readFileSync } from 'node:fs';
import * as places from '../../app/places.js';
const code = readFileSync(new URL('../../app/around.js', import.meta.url), 'utf8'), take = name => { const m = code.match(new RegExp(`^  const ${name} = .*$`, 'm')); if (!m) throw new Error(`app/around.js has no line 'const ${name}' any more`); return m[0]; };
/** ground(x, y, top) => { z } or null; walls, posts as a place gives them */
export function visitor(ground, walls, posts = []) {
  const solid = places.obstacles(walls, posts), high = z => t => t.z0 < z + 1.6 && t.z1 > z + .3, shut = (x, y, z) => solid(x, y, .05).some(high(z));
  const more = { crosses: (x, y, X, Y, z) => !!places.meets && solid((x + X) / 2, (y + Y) / 2, Math.hypot(X - x, Y - y) / 2).some(t => t.nx !== undefined && high(z)(t) && places.meets(x, y, X, Y, t)) }, step = new Function('under', 'shut', 'more', `${take('touching')}\n${take('step')}\nreturn step;`)(ground, shut, more);      // more: only asked after patches/crossing.py
  /** walks towards a list of points in pieces of 15 cm, as app/town.js does. { x, y, z, there, jump: biggest change of height, way: [[x, y, z]...] } */
  return function go(from, to, z = ground(...from)?.z) {
    if (z === undefined) throw new Error('no ground at the start'); let [x, y] = from, jump = 0; const way = [[x, y, z]]; for (const [gx, gy] of to) { let left = 60 + Math.hypot(gx - x, gy - y) * 14, best = 1e9, still = 0; while (left-- > 0) { const d = Math.hypot(gx - x, gy - y); if (d < .12) break; if (d < best - .02) { best = d; still = 0; } else if (++still > 25) break; const s = Math.min(.15, d), r = step(x, y, (gx - x) / d * s, (gy - y) / d * s, z, () => false); if (!r) break; jump = Math.max(jump, Math.abs(r[2] - z)); [x, y, z] = r; way.push([x, y, z]); } }
    const e = to.at(-1); return { x, y, z, jump, way, there: Math.hypot(e[0] - x, e[1] - y) < .5 }; };
}
