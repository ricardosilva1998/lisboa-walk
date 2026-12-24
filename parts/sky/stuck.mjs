// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/sky/stuck.mjs [--reach]   Walks the way between Largo do Carmo and the lift with the page's own step() and the real walls, in Node. Prints where a visitor stays stuck, and from how many spots along the way fewer than two of eight headings lead out.
globalThis.location = { search: '?places=carmo,lift,carmo_streets' };
const { T, absent } = await import('../../drive/route.mjs'); if (absent.length) console.log('not loaded:', absent.join());
const W3 = (u, v) => { const a = 7.85 * Math.PI / 180; return [-168.05 + u * Math.cos(a) - v * Math.sin(a), -153 + u * Math.sin(a) + v * Math.cos(a)]; }, H = (p, q) => [-96.2 + .949 * p - .316 * q, -167.3 - .316 * p - .949 * q];      // as in parts/lift/walkway.mjs
const up = (s = 0) => [H(-1.5, 6.25 + s), H(1, 6.25 + s), H(1, 1.1), H(7, 1.07), H(7.4, 2.6), H(8.2, 5.2), [-86, -176.72], [-80.5, -176.85], [-74, -177]], STAIRS = [H(1, 6.25), H(1, 1.1), ...up().slice(3)], ROUTES = { up: [W3(62, -28), ...up()], down: [...STAIRS].reverse(), left: [W3(62, -28), ...up(-.6)], right: [W3(62, -28), ...up(.6)] };
const floors = (x, y) => { const all = []; for (let g = T.under(x, y); g; g = T.under(x, y, g.z - 1.5)) all.push(g.z); return all; };
const away = (x, y, z, long) => { let n = 0; for (let k = 0; k < 8; k++) { let p = [x, y, z]; const c = Math.cos(k * Math.PI / 4), s = Math.sin(k * Math.PI / 4); for (let i = 0; i < 60; i++) p = T.step(p[0], p[1], c * .025, s * .025, p[2], () => false) ?? p; if (Math.hypot(p[0] - x, p[1] - y) > long) n++; } return n; };
let bad = 0; for (const speed of [.025, .1]) for (const [name, way] of Object.entries(ROUTES)) {
  let [x, y] = way[0], z = name === 'down' ? floors(x, y)[0] : floors(x, y).at(-1), tight = 0, seen = 0, stuck = null;
  for (const [a, b] of way.slice(1)) { let still = 0; while (Math.hypot(a - x, b - y) > .35 && still < 40) { const d = Math.hypot(a - x, b - y), was = [x, y], to = T.step(x, y, (a - x) / d * speed, (b - y) / d * speed, z, () => false); if (to) [x, y, z] = to; still = Math.hypot(x - was[0], y - was[1]) < speed / 10 ? still + 1 : 0; if (++seen % 8 === 0 && away(x, y, z, .3) < 2) tight++; if (seen > 6000) break; }
    if (Math.hypot(a - x, b - y) > .35) { stuck = [a, b]; break; } }
  if (stuck || tight) bad++; console.log(stuck ? 'STUCK' : 'ok   ', speed, name.padEnd(6), x.toFixed(1), y.toFixed(1), z.toFixed(2), stuck ? 'towards ' + stuck.map(v => v.toFixed(1)) + ', headings out: ' + away(x, y, z, .3) : '', 'tight spots', tight);
}
console.log(bad ? bad + ' ways with trouble' : 'stuck ok'); process.exit(bad ? 1 : 0);
