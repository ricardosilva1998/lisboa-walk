// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// PROBE=drive/reach.mjs [WALK=<folder>] node drive/moving.mjs: where can the car get to? About a minute, no browser.
// 1. From its parking place everywhere it can roll to, over kerbs, 95 cm from every wall: nowhere may lie where nobody can walk, or it drives through something that is drawn.
// 2. Random keys from many places (SEED=<n>): never in a closed place, never under the ground, the visitor always gets out beside it.
// 3. Getting out beside walls and basins.
const { T, city, me, walk, tick, put, key, up, drive, car } = globalThis.probe,
  { hypot, abs, max, min, floor, round, PI } = Math,
  shut = (x, y, z) => (T.detailed(x, y) ? !city.free(x, y) : T.shut(x, y, z)),
  sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let bad = 0;
const say = (ok, what, value = '') => { if (!ok) bad++; console.log(ok ? '  ' : '!!', what, value); };
for (const y of [-60, -150, -300, -450, -600]) { put(36, y, 36, y - 10); for (let i = 0; i < 12; i++) { tick(5); await sleep(30); } }
drive.place(-23.6, 14, -PI / 2);

{
  const D = 0.6, X0 = -70, X1 = 235, Y0 = -860, Y1 = 100, W = Math.ceil((X1 - X0) / D), H = Math.ceil((Y1 - Y0) / D),
    away = (o, x, y) => { if (o.ax === undefined) return hypot(x - o.x, y - o.y) - (o.r ?? 1); const u = o.bx - o.ax, v = o.by - o.ay, t = max(0, min(1, ((x - o.ax) * u + (y - o.ay) * v) / (u * u + v * v || 1))); return hypot(x - o.ax - t * u, y - o.ay - t * v); },
    stops = (x, y, z) => drive.city.solid(x, y, 0.95).some((o) => o.z1 > z + 0.15 && o.z0 < z + 1.2 && away(o, x, y) < 0.95),
    Z = new Float32Array(W * H).fill(NaN), known = new Uint8Array(W * H), closed = [], start = round((-28 - X0) / D) + W * round((14 - Y0) / D);
  Z[start] = 0; known[start] = 1; let list = [start], n = 0;
  while (list.length) { const next = []; for (const c of list) { n++; for (const s of [1, -1, W, -W]) { const k = c + s, i = k % W, j = floor(k / W); if (k < 0 || j >= H || known[k] || abs(i - (c % W)) > 1) continue; const x = X0 + i * D, y = Y0 + j * D, g = drive.city.ground(x, y, Z[c] + 0.8); if (!g || abs(g.z - Z[c]) > 0.3) continue; known[k] = 1; if (stops(x, y, g.z)) continue; Z[k] = g.z; next.push(k); if (shut(x, y, g.z)) closed.push([x, y]); } } list = next; }
  const area = closed.length * D * D; say(n * D * D > 60000, 'streets it can roll to', round(n * D * D) + ' m2'); say(area < 12, 'of them where nobody can walk', area.toFixed(0) + ' m2 ' + closed.slice(0, 5).map((p) => p.map(round)).join(' '));
  const got = (x, y) => Z[round((x - X0) / D) + W * round((y - Y0) / D)] === Z[round((x - X0) / D) + W * round((y - Y0) / D)];
  for (const [what, x, y] of [['Rossio west', -28, 0], ['Praça da Figueira', 104, -50], ['Rua da Prata', 104, -300], ['Rua dos Fanqueiros', 172, -300], ['Rua Áurea', -36, -300], ['Praça do Comércio', 0, -760]]) say([0, 1, 2, 3, -1, -2, -3].some((d) => got(x + d, y) || got(x, y + d)), 'open: ' + what);
}

// the whole car on open ground, or it starts inside a wall
const fits = (X, Y, h) => [-2.4, -2, -1.6, -1.2, -0.8, -0.4, 0, 0.4, 0.8, 1.2, 1.6, 2, 2.4].every((l) => [-1.1, -0.6, 0, 0.6, 1.1].every((w) => { const a = X + l * Math.cos(h) - w * Math.sin(h), b = Y + l * Math.sin(h) + w * Math.cos(h), g = T.under(a, b); return g && !shut(a, b, g.z); }));
let seed = +process.env.SEED || 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648, KEYS = ['KeyW', 'KeyS', 'KeyA', 'KeyD', 'Space'];
const worst = { closed: [0], under: [0], out: [0] }, note = (k, v, ...at) => { if (v > worst[k][0]) worst[k] = [v, at.map((a) => (typeof a === 'number' ? +a.toFixed(1) : a)).join()]; };
for (const [x, y] of [[-23.6, 14], [-10, -30], [36, -30], [53, -180.5], [104, -300], [104, -50], [172, -300], [-36, -300], [0, -700], [0, -181], [-119, -165], [-125, -200], [-190, -260], [0, -500], [150, -600], [-60, 95]]) {
  if (drive.inside) drive.out();
  put(x + 2.4, y, x, y); for (let i = 0; i < 8; i++) { tick(5); await sleep(20); }
  let set = false; for (let i = 0; !set && i < 400; i++) { const h = rnd() * 6.28, X = x + (rnd() - 0.5) * i / 20, Y = y + (rnd() - 0.5) * i / 20; set = fits(X, Y, h) && drive.place(X, Y, h); }
  if (!set) { console.log('   no room to start near', x, y); continue; }
  tick(8); drive.enter(); let inside = 0;
  for (let s = 0; s < 90; s++) {
    KEYS.forEach(up); if (rnd() < 0.8) key('KeyW'); else key('KeyS'); if (rnd() < 0.5) key(rnd() < 0.5 ? 'KeyA' : 'KeyD'); if (rnd() < 0.1) key('Space');
    for (let i = 0; i < 32; i++) { tick(); const [a, b, c] = car.p, g = T.under(a, b, c + 1.5); if (g) note('under', g.z - c, a, b, c); if (!T.spots.all.some((p) => p.folder === 'vehicles' && p.up?.solid(a, b, 0.05).length)) inside = shut(a, b, c - 0.5) ? inside + 1 / 64 : 0; note('closed', inside, a, b); }
  }
  KEYS.forEach(up); const at = [...car.p]; tick(200); if (drive.inside) drive.out(); tick(5); note('out', drive.inside ? 99 : hypot(me.x - car.p[0], me.y - car.p[1]), x, y);
}
say(worst.closed[0] < 0.3, 'random driving: longest with its middle in a closed place, s', worst.closed.map((v) => v.toFixed?.(2) ?? v).join(' at '));
say(worst.under[0] < 0.2, 'deepest under the ground, m', worst.under.map((v) => v.toFixed?.(2) ?? v).join(' at '));
// close beside something closed, nose in any direction: whoever gets out stands on open ground
let outs = 0, wrong = [];
for (const [x, y] of [[0, 45], [0, -45], [40, -12], [40, 12], [24, -140], [-119, -165], [158, -372], [104, -300]]) {
  put(x, y, x, y - 5); for (let i = 0; i < 8; i++) { tick(5); await sleep(20); }
  for (let n = 0, i = 0; n < 12 && i < 600; i++) {
    const a = rnd() * 6.28, d = rnd() * 16, X = x + d * Math.cos(a), Y = y + d * Math.sin(a), h = rnd() * 6.28;
    if (!fits(X, Y, h) || !drive.city.solid(X, Y, 2.5).length || !drive.place(X, Y, h)) continue;
    n++; tick(8); if (!drive.enter()) continue; tick(4); drive.out(); tick(8);
    const g = T.under(me.x, me.y); outs++; if (!g || shut(me.x, me.y, g.z)) wrong.push([X, Y, me.x, me.y].map((v) => v.toFixed(1)).join());
  }
}
say(outs > 50 && !wrong.length, 'got out beside walls and basins', `${outs} times, into a closed place ${wrong.length} ${wrong.slice(0, 5).join(' | ')}`);
say(worst.out[0] < 4, 'getting out: farthest from the middle of the car, m', worst.out.map((v) => v.toFixed?.(2) ?? v).join(' from '));
console.log(bad ? `NOT GOOD: ${bad}` : 'all good'); process.exit(bad ? 1 : 0);
