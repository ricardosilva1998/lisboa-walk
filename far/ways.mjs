// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node far/ways.mjs [from x] [to x]     walks every way of cache/ways.json (ways.py) in both directions with the rules of main.js, without a browser. Where the walk ends it looks
// for a way round within 45 m; BLOCKED means there is none. Loads the real tiles.js, but not the landmarks. About 10 minutes for all, so run stretches side by side.
import { readFileSync } from 'node:fs';
const ROOT = new URL('..', import.meta.url).pathname,
  BODY = 0.45;
globalThis.fetch = async (u) => {
  const b = readFileSync(ROOT + u.slice(1));
  return { ok: true, json: async () => JSON.parse(b), arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.length) };
};
// pictures count as loaded at once
globalThis.document = { createElementNS: () => ({ addEventListener: (type, f) => type === 'load' && setTimeout(f), removeEventListener() {} }) };
globalThis.self = globalThis;
const { openFar } = await import(ROOT + 'far/tiles.js'),
  far = await openFar({ add() {}, remove() {} }, { around: false }),
  from = +(process.argv[2] ?? -1e9),
  to = +(process.argv[3] ?? 1e9);
async function near([x, y]) {
  const eye = { x, y: 81, z: -y, clone: () => eye, distanceTo: () => 0 };
  while (far.follow(eye)) await new Promise((r) => setTimeout(r, 2));
}
const touching = (x, y, z) => {
    let n = far.indoors(x, y, z) ? 20 : 0;
    for (let a = 0; a < 12; a++) if (far.indoors(x + BODY * Math.cos((a * Math.PI) / 6), y + BODY * Math.sin((a * Math.PI) / 6), z)) n++;
    return n;
  },
  ground = ([x, y], bridge) => {
    let s = far.under(x, y),
      low = s;
    while (!bridge && s && (s = far.under(x, y, s.z - 2))) low = s;
    return low;
  },
  stand = (p, bridge) => {
    const g = ground(p, bridge);
    return g && !touching(...p, g.z) ? g.z : null;
  };
function step(w, [tx, ty]) {
  // move() of main.js at 6 m/s, straight towards a point
  const d = Math.hypot(tx - w.x, ty - w.y) || 1,
    vx = ((tx - w.x) / d) * 0.2,
    vy = ((ty - w.y) / d) * 0.2,
    now = touching(w.x, w.y, w.z);
  for (let turn = 0; turn < 80; turn += 8)
    for (const t of turn ? [turn, -turn] : [0]) {
      const r = (t * Math.PI) / 180,
        k = Math.cos(r),
        x = w.x + (vx * k - vy * Math.sin(r)) * k,
        y = w.y + (vy * k + vx * Math.sin(r)) * k,
        g = far.under(x, y, w.z + 1.1);
      if (!g || g.z < w.z - 1.2 || touching(x, y, w.z) > now) {
        w.why = !g ? 'no ground' : g.z < w.z - 1.2 ? `a drop of ${(w.z - g.z).toFixed(1)} m` : 'a house';
        continue;
      }
      Object.assign(w, { x, y, z: g.z });
      return true;
    }
  return false;
}
function wayRound(p, i, bridge) {
  // from the last free point before p[i] to the first one after it, never more than 45 m away
  let a = i - 3,
    b = i + 3;
  while (a >= 0 && stand(p[a], bridge) === null) a--;
  while (b < p.length && stand(p[b], bridge) === null) b++;
  if (a < 0 || b >= p.length) return 'at its end';
  const S = 0.25,
    seen = new Set(),
    goal = stand(p[b], bridge),
    todo = [[...p[a], stand(p[a], bridge)]];
  for (let n = 0; todo.length && n < 60000; n++) {
    const [x, y, z] = todo.pop();
    if (Math.hypot(x - p[b][0], y - p[b][1]) < 0.6 && Math.abs(z - goal) < 1.5) return 'way round';
    for (const [X, Y] of [
      [x + S, y],
      [x - S, y],
      [x, y + S],
      [x, y - S],
    ]) {
      const k = Math.round(X / S) * 1e6 + Math.round(Y / S);
      if (seen.has(k) || Math.hypot(X - p[i][0], Y - p[i][1]) > 45) continue;
      const g = far.under(X, Y, z + 1.1);
      if (!g || g.z < z - 1.2) continue;
      seen.add(k);
      if (!touching(X, Y, g.z)) todo.push([X, Y, g.z]);
    }
  }
  return 'BLOCKED';
}
const count = {};
let km = 0;
for (const [id, kind, name, bridge, line] of JSON.parse(readFileSync(new URL('cache/ways.json', import.meta.url)))) {
  if (line[0][0] < from || line[0][0] >= to) continue;
  const told = new Set();
  await near(line[line.length >> 1]);
  for (const p of [line, [...line].reverse()]) {
    let i = 0,
      w = null,
      idle = 0;
    const put = (k) => {
        for (w = null; k < p.length && !w; k++) {
          const z = stand(p[k], bridge);
          if (z !== null) [w, i] = [{ x: p[k][0], y: p[k][1], z }, k];
        }
        return w;
      },
      tell = (why, at) => {
        const place = Math.round(at[0] / 8) + ':' + Math.round(at[1] / 8);
        if (told.has(place)) return;
        told.add(place);
        const k = p.reduce((b, q, j) => (Math.hypot(q[0] - at[0], q[1] - at[1]) < Math.hypot(p[b][0] - at[0], p[b][1] - at[1]) ? j : b), 0),
          how = wayRound(p, k, bridge);
        count[how] = (count[how] ?? 0) + 1;
        if (how !== 'way round')
          console.log(how.padEnd(10), id, kind, name || '-', `at ${at.map((v) => v.toFixed(1)).join(' ')}: ${why}, metre ${k} of ${p.length}`);
      };
    if (!put(0)) {
      tell('nowhere to stand', p[0]);
      continue;
    }
    if (i > 3) tell(`the first ${i} m`, p[0]);
    while (i < p.length - 1) {
      while (i < p.length - 1 && Math.hypot(p[i][0] - w.x, p[i][1] - w.y) < 2.2) i++;
      const left = () => Math.hypot(p[i][0] - w.x, p[i][1] - w.y),
        before = left();
      if (i >= p.length - 1 && before < 2.5) break;
      const ok = step(w, p[i]);
      idle = !ok || before - left() < 0.02 ? idle + 1 : 0;
      if (ok && idle < 46) continue;
      tell(ok ? 'gets no further' : w.why, [w.x, w.y]);
      if (!put(Math.min(i + 5, p.length))) break;
      idle = 0;
    }
    km += p.length / 1000;
  }
}
console.log(`${km.toFixed(0)} km walked,`, count);
