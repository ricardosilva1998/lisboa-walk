// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Every way of ways.json, there and back, with the page's own step and all neighbours, without a browser; like tools/waysout.mjs it waits for ground and places, here every 10 m of the way.     [WALK=site PLACES=a,b] node parts/santos/offwalk.mjs [names]
import { readFileSync } from 'node:fs'; import { Vector3 } from 'three';
process.env.WALK ??= new URL('cache/nx/', import.meta.url).pathname; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + (process.env.PLACES ?? 'santos,rocha,cais_do_sodre,cais_platforms,cais_ferry') };
const { T } = await import('../../drive/route.mjs'), { away } = await import('/app/places.js'), only = process.argv[2]?.split(','), ways = JSON.parse(readFileSync(new URL('ways.json', import.meta.url))), no = () => false; let bad = 0;
async function here(x, y) {      // what is still missing round this point
  const near = T.spots.all.filter(p => away(p.outline, x, y) < 15), eye = new Vector3(x, 5, -y), t0 = performance.now(); let gone = 1;
  for (let i = 0; i < 3 || (gone || T.spots.busy || near.some(p => !p.up && p.tries < 2)) && performance.now() - t0 < 15000; i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, t0 + i * 300, null); await new Promise(r => setTimeout(r, 10)); }
  return [...near.filter(p => !p.up).map(p => p.folder), ...gone ? [gone + ' tiles'] : []];
}
async function go(path) {
  let [x, y] = path[0], lost = await here(x, y), z = T.under(x, y)?.z, last = [x, y], used = new Set(); if (lost.length) return 'not loaded ' + lost; if (z === undefined) return 'no floor at the start';
  for (const [u, v] of path.slice(1)) for (let still = 0; ;) {
    const d = Math.hypot(u - x, v - y); if (d < .3) break;
    if (Math.hypot(x - last[0], y - last[1]) > 10) { lost = await here(x, y); if (lost.length) return `not loaded ${lost} at ${x.toFixed(1)}, ${y.toFixed(1)}`; last = [x, y]; }
    const s = Math.min(.1, d), was = [x, y], to = T.step(x, y, (u - x) / d * s, (v - y) / d * s, z, no); if (to) [x, y, z] = to;
    still = Math.hypot(x - was[0], y - was[1]) < s / 10 ? still + 1 : 0; if (still > 40) return `stuck at ${x.toFixed(2)}, ${y.toFixed(2)}, height ${z.toFixed(2)}, on the way to ${u}, ${v}`;
  }
}
for (const [n, w] of Object.entries(ways)) if (!only || only.includes(n)) for (const back of [0, 1]) { const why = await go(back ? [...w].reverse() : w); if (why) bad++; console.log(why ? 'BAD' : 'ok ', n, back ? 'back' : 'there', why ?? ''); }
console.log(bad ? bad + ' bad' : 'all ways open'); process.exit(bad ? 1 : 0);
