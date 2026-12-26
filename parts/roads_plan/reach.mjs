// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Proof that every street can be reached from Rossio, on the finished tiles, without a browser:   node parts/roads_plan/reach.mjs <piece> [foot|car] [old]
// Spreads from Rossio over squares of 60 cm: on foot with the rules of far/ways.mjs (up 1.1 m, down 1.2 m), by car with drive/city.js (step 0.27 m, bank 0.5, 95 cm from every wall).
// TILES=<folder> with index.json and *.tile, *.house (default: far/cache/uncut, the simple city before it is cut along the detailed places); DATA=<folder>/data (default far/data).
// NEW=<folder with data/ and tiles/>: the new piece, stands beside today's city (city's far/cache/next/far-<piece>). Several pieces at once: reach.mjs saldanha,arroios car with NEW=<folder>,<folder>
// "old": only as far as the joints of today's city. Lists what is not reached: way, name, metres, where; full list in parts/roads_plan/cache/<piece>-<mode>.json
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
const NEW = process.env.NEW?.split(',') ?? [], ROOT = new URL('../..', import.meta.url).pathname, HERE = ROOT + 'parts/roads_plan/', [piece, mode = 'foot', part] = process.argv.slice(2), TILES = process.env.TILES ?? ROOT + 'far/cache/uncut', DATA = process.env.DATA ?? ROOT + 'far/data', CAR = mode === 'car';
globalThis.fetch = async (u) => {
  let f = ROOT + u.replace(/^\//, '');
  if (u === '/far/data/index.json' && existsSync(TILES + '/index.json')) f = TILES + '/index.json';
  else if (u.startsWith('/far/tiles/')) f = TILES + '/' + u.slice(11);
  else if (u.startsWith('/far/data/')) f = DATA + '/' + u.slice(10);
  else if (/^\/new\d+\/data\/light\.bin$/.test(u)) f = DATA + '/light.bin'; // city's new light has a layer more; walking does not need it
  else if (u.startsWith('/new')) f = NEW[+u.slice(4).split('/')[0]] + '/' + u.split('/').slice(2).join('/');
  if (!existsSync(f) && !u.startsWith('/new')) f = ROOT + 'far/tiles/' + u.split('/').pop(); // balconies are kept only there
  const b = readFileSync(f);
  return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
};
globalThis.document = { createElementNS: () => ({ addEventListener: (type, f) => type === 'load' && setTimeout(f), removeEventListener() {} }) }; // pictures count as loaded at once
globalThis.self = globalThis;
const { openFar } = await import(ROOT + 'far/tiles.js'), { streets } = await import(ROOT + 'drive/city.js'),
  scene = { add() {}, remove() {} }, open = await Promise.all(['/far/', ...NEW.map((_, i) => `/new${i}/`)].map((base) => openFar(scene, { around: false, base }))), roads = open.map((f) => streets(f)),
  highest = (l) => l.reduce((a, b) => (b && !(a && a.z >= b.z) ? b : a), null),
  far = { under: (...q) => highest(open.map((f) => f.under(...q))), indoors: (...q) => open.some((f) => f.indoors(...q)), follow: (e) => open.reduce((n, f) => n + f.follow(e), 0) },
  road = { ground: (...q) => highest(roads.map((r) => r.ground(...q))), solid: (...q) => roads.flatMap((r) => r.solid(...q)) },
  L = piece.split(',').map((p) => JSON.parse(readFileSync(HERE + `cache/${p}-lines.json`))).reduce((a, b) => ({ ...a, box: a.box.map((v, i) => (i < 2 ? Math.min : Math.max)(v, b.box[i])), old: [...new Map([...a.old, ...b.old].map((r) => [r[0], r])).values()], new: [...a.new, ...b.new], joints: [...a.joints, ...b.joints], beyond: [...a.beyond, ...b.beyond] })), { abs, hypot, floor, ceil, round, min, max, cos, sin, PI } = Math,
  D = 0.6, [X0, Y0, X1, Y1] = L.box, W = ceil((X1 - X0) / D), H = ceil((Y1 - Y0) / D), at = (x, y) => round((x - X0) / D) + W * round((y - Y0) / D),
  ways = [...L.old, ...(part === 'old' ? [] : L.new)].filter((r) => !CAR || r[6]); // also roads where only some may drive: the car's own parking place is in one

// where to look: 13 m round every street
const look = new Uint8Array(W * H), R = ceil(13 / D);
for (const r of ways) for (const [x, y] of r[5]) { const i = round((x - X0) / D), j = round((y - Y0) / D); for (let b = max(0, j - R); b <= min(H - 1, j + R); b++) { const w = floor(Math.sqrt(R * R - (b - j) ** 2)), a = max(0, i - w), e = min(W - 1, i + w); if (e >= a) look.fill(1, a + W * b, e + 1 + W * b); } }

const levels = [0, 1, 2].map(() => new Float32Array(W * H).fill(NaN)), // up to three floors one above the other
  known = (k, z) => { for (const l of levels) { if (Number.isNaN(l[k])) return false; if (abs(l[k] - z) < 1) return true; } return true; },
  mark = (k, z) => { for (const l of levels) if (Number.isNaN(l[k])) { l[k] = z; return; } },
  ring = Array.from({ length: 8 }, (_, a) => [0.45 * cos(a * PI / 4), 0.45 * sin(a * PI / 4)]),
  away = (o, x, y) => { if (o.ax === undefined) return hypot(x - o.x, y - o.y) - (o.r ?? 1); const u = o.bx - o.ax, v = o.by - o.ay, t = max(0, min(1, ((x - o.ax) * u + (y - o.ay) * v) / (u * u + v * v || 1))); return hypot(x - o.ax - t * u, y - o.ay - t * v); },
  step = CAR
    ? (x, y, z) => { const g = road.ground(x, y, z + 0.8); if (!g || abs(g.z - z) > 0.3 || hypot(g.sx, g.sy) > 0.5) return null; return road.solid(x, y, 0.95).some((o) => o.z1 > g.z + 0.15 && o.z0 < g.z + 1.2 && away(o, x, y) < 0.95) ? null : g.z; }
    : (x, y, z) => { const g = far.under(x, y, z + 1.1); if (!g || g.z < z - 1.2 || far.indoors(x, y, g.z) || ring.some(([a, b]) => far.indoors(x + a, y + b, g.z))) return null; return g.z; };
async function near(x, y) { const eye = { x, y: 81, z: -y, clone: () => eye, distanceTo: () => 0 }; for (const f of open) delete f.loaded[Symbol.iterator]; while (far.follow(eye)) await new Promise((r) => setTimeout(r, 2));
  for (const f of open) { const here = [...f.loaded].filter((t) => t.x > x - 460 && t.x < x + 204 && t.y > y - 460 && t.y < y + 204); f.loaded[Symbol.iterator] = () => here.values(); } } // the rules of tiles.js then look only at tiles that can matter in this square of 64 m: the same answers, sooner

if (process.env.WHY) { // WHY=<way>,<way> or all: no spreading, only where and why the middle of these ways is shut
  for (const r of ways.filter((q) => process.env.WHY === 'all' ? L.new.includes(q) : process.env.WHY.split(',').includes(String(q[0])))) {
    const p = r[5], out = []; let z = null; console.log(r[0], r[1], r[2], p[0].map(round).join(), 'to', p.at(-1).map(round).join());
    for (let i = 0; i + 1 < p.length; i++) { await near(...p[i]); const l = hypot(p[i + 1][0] - p[i][0], p[i + 1][1] - p[i][1]); for (let s = 0; s < l; s += D) { const x = p[i][0] + (p[i + 1][0] - p[i][0]) * s / l, y = p[i][1] + (p[i + 1][1] - p[i][1]) * s / l, from = z ?? r[7]?.[i] ?? far.under(x, y, 1e3)?.z ?? 0, g = step(x, y, from); if (g !== null) { z = g; continue; }
      const q = road.ground(x, y, from + 3), o = q && road.solid(x, y, 0.95).find((w) => w.z1 > q.z + 0.15 && w.z0 < q.z + 1.2 && away(w, x, y) < 0.95); out.push(`${x.toFixed(1)},${y.toFixed(1)}: ${!q ? 'no road' : abs(q.z - from) > 0.3 ? `step ${(q.z - from).toFixed(2)}` : hypot(q.sx, q.sy) > 0.5 ? `slope ${hypot(q.sx, q.sy).toFixed(2)}` : o ? `wall ${o.z0?.toFixed?.(1)} to ${o.z1?.toFixed?.(1)}, road ${q.z.toFixed(1)}` : '?'}`); z = q?.z ?? null; } }
    console.log('  ', out.length ? `${out.length} spots: ` + out.slice(0, 6).join(' | ') : 'free all along'); }
  process.exit(0); }
const C = 64, todo = new Map(), put = (k, z) => { const i = k % W, j = floor(k / W), c = floor(i * D / C) + 1000 * floor(j * D / C); if (!todo.has(c)) todo.set(c, []); todo.get(c).push([k, z]); };
const start = CAR ? [107.2, -150] : [-20, -10]; await near(...start); // the nearest free spot to it: the simple city's houses stand a little differently from the detailed ones
{ let k; for (let r = 0; r < 15 && k === undefined; r += D) for (let a = 0; a < 24 && k === undefined; a++) { const x = start[0] + r * cos(a * PI / 12), y = start[1] + r * sin(a * PI / 12), g = far.under(x, y); if (g && step(x, y, g.z) !== null) { k = at(x, y); mark(k, g.z); put(k, g.z); console.log('starts at', x.toFixed(1), y.toFixed(1), g.z.toFixed(2)); } } if (k === undefined) throw new Error('no free spot to start'); }
let n = 1, last = 0;
while (todo.size && !(process.env.MOST && n > +process.env.MOST)) {
  let c = last; if (!todo.has(c)) { let best = Infinity; for (const q of todo.keys()) { const d = hypot(q % 1000 - last % 1000, floor(q / 1000) - floor(last / 1000)); if (d < best) [best, c] = [d, q]; } } // the nearest piece of ground with open ends: few tiles come and go
  last = c; const list = todo.get(c); todo.delete(c); await near(X0 + (c % 1000 + 0.5) * C, Y0 + (floor(c / 1000) + 0.5) * C);
  while (list.length) { const [k, z] = list.pop(), i = k % W; for (const s of [1, -1, W, -W]) { const q = k + s, a = q % W, b = floor(q / W); if (q < 0 || b >= H || abs(a - i) > 1 || !look[q]) continue; if (known(q, z) && levels.some((l) => abs(l[q] - z) < (CAR ? 0.3 : 1))) continue; const g = step(X0 + a * D, Y0 + b * D, z); if (g === null || known(q, g)) continue; mark(q, g); n++; if (floor(a * D / C) + 1000 * floor(b * D / C) === c) list.push([q, g]); else put(q, g); } }
}
console.log(`${mode}: ${round(n * D * D)} m2 reached from Rossio`);

const got = (x, y, r = 2.5, z = null) => { const e = ceil(r / D), i = round((x - X0) / D), j = round((y - Y0) / D); for (let b = -e; b <= e; b++) for (let a = -e; a <= e; a++) { const k = i + a + W * (j + b); if (a * a + b * b <= e * e && i + a >= 0 && i + a < W && j + b >= 0 && j + b < H && levels.some((l) => z === null ? !Number.isNaN(l[k]) : abs(l[k] - z) < 3.5)) return true; } return false; },
  inside = ([x, y]) => x > X0 + 5 && x < X1 - 5 && y > Y0 + 5 && y < Y1 - 5;
let bad = 0;
if (part === 'old') {
  const lost = [], short = [], [[ax, ay], [bx, by]] = L.edge, before = ([x, y]) => (bx - ax) * (y - ay) - (by - ay) * (x - ax) < 0; // on today's side of the edge
  for (const j of L.joints) { const r = L.old.find((q) => String(q[0]) === j.way); if (!r || (CAR ? !r[4] : !(r[3] || r[4]))) continue; const inner = r[5].filter((p) => { const d = hypot(p[0] - j.at[0], p[1] - j.at[1]); return d > 6 && d < 25 && before(p); }); const name = `${j.name || j.kind} (${j.way}) at ${j.at.slice(0, 2)}`;
    if (!inner.length) short.push(name); // only a few metres stick out of the piece: today's city has nothing to prove, the whole piece has
    else if (!inner.some(([x, y]) => got(x, y))) lost.push(`${name}; of the way before it: ${r[5].map((p) => got(...p) ? 'x' : '.').join('')}`); }
  bad = lost.length; console.log(bad ? `!! joints not reached: ${bad}` : 'every joint is reached'); for (const l of lost) console.log('   ', l); console.log(`too short to judge from this side: ${short.length}`); for (const l of short) console.log('   ', l);
} else {
  const out = [], sum = { m: 0, lost: 0 };
  const beyond = new Set(L.beyond), later = [];
  for (const [id, name, kind, foot, car, p, , z] of L.new) { if (CAR ? !car : !foot) continue; const miss = p.filter((q, i) => inside(q) && !got(...q, 2.5, z?.[i])); sum.m += 5 * p.length; if (!beyond.has(id)) sum.lost += 5 * miss.length; if (miss.length > 1 || miss.length === p.length) (beyond.has(id) ? later : out).push({ id, name, kind, m: 5 * miss.length, of: 5 * p.length, at: miss[miss.length >> 1] }); }
  out.sort((a, b) => b.m - a.m); bad = out.length; writeFileSync(HERE + `cache/${piece}-${mode}.json`, JSON.stringify(out, null, 1));
  console.log(`${piece}: ${(sum.m / 1000).toFixed(1)} km of streets, not reached ${(sum.lost / 1000).toFixed(1)} km in ${bad} ways, and in ${later.length} ways that hang together with the rest only beyond the edge: ${later.map((o) => o.name || o.id).join(', ')}`); for (const o of out.slice(0, 40)) console.log('  ', o.id, o.kind, o.name || '-', `${o.m} of ${o.of} m at ${o.at.map(round)}`);
}
process.exit(bad ? 1 : 0);
