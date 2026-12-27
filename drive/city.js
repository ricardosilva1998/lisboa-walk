// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the car stands on and runs into in the simple city: reads the loaded tiles of far/tiles.js.
//   const { ground, solid, sight, inSun } = streets(far, extra, also)      far: what openFar() gives
// also.shut(x, y): may nobody walk there? Where that is so and no wall is known, the car gets walls round it too (net). undefined: something moving, ask again. also.state(): changes when the answers may
const KIND = {
    asphalt: 'asphalt',
    sett: 'sett',
    tram: 'sett',
    tram_up: 'sett',
    rail: 'loose',
    ballast: 'loose',
    steps: 'steps',
    lane: 'sett',
    square: 'calcada',
    pavement: 'calcada',
    path: 'loose',
    green: 'grass',
    block: 'loose',
    quay: 'calcada',
    pool: 'loose',
    stone: 'calcada',
  },
  KERB = 0.27; // higher steps than this stop a car
const { abs, min, max, hypot, floor } = Math;

export function streets(far, extra = [], also = {}) {
  // also: { ground, solid } of parts that are not simple city: its ground { z, sx, sy, kind } counts first (sx, sy: slope, needed), its walls and posts are added
  also ??= {};
  // extra: more obstacles, such as parked cars and posts; walls among them are always looked at, so only a few
  const S = far.index.tile,
    KINDS = far.index.kinds,
    STONE = KINDS.indexOf('stone');
  let close = { x: 1e9, y: 0, n: -1, list: [] };
  function tilesAt(x, y) {
    if (abs(x - close.x) > 12 || abs(y - close.y) > 12 || close.n !== far.loaded.size || close.list.some((t) => !t.data))
      close = { x, y, n: far.loaded.size, list: [...far.loaded].filter((t) => x > t.x - 40 && x < t.x + S + 40 && y > t.y - 40 && y < t.y + S + 40) };
    return close.list;
  }
  function ground(x, y, top = Infinity) {
    const g = open(x, y, top);
    if (g || !also.shut) return g;
    if (!also.shut(x, y)) {
      const p = pit(x, y);
      return p && p.z <= top ? p : null;
    }
    // under some houses there is no ground: a tyre that comes a little way into the wall stands on the street beside it
    for (const d of [0.3, 0.6]) for (const [a, b] of SIDES) { const e = open(x + a * d, y + b * d, top); if (e) return e; }
    return null;
  }
  function open(x, y, top) {
    // like far.under, but with the slope, the rails and without looking through every tile: it is asked thousands of times a second
    let best = also.ground?.(x, y, top) ?? null;
    if (best) return best;
    for (const t of tilesAt(x, y)) {
      if (!t.data) continue; // just being unloaded
      if (!t.cells) far.under(x, y); // sorts the tile the first time
      if (!t.cells) continue;
      const { p, idx, kind } = t.data,
        X = (x - t.x + S / 2) * 100,
        Y = (y - t.y + S / 2) * 100,
        list = t.cells.get(floor(X / 800) * 1000 + floor(Y / 800));
      if (!list) continue;
      for (const i of list) {
        const a = 4 * idx[i],
          b = 4 * idx[i + 1],
          c = 4 * idx[i + 2],
          d = (p[b + 1] - p[c + 1]) * (p[a] - p[c]) + (p[c] - p[b]) * (p[a + 1] - p[c + 1]);
        if (!d) continue;
        const u = ((p[b + 1] - p[c + 1]) * (X - p[c]) + (p[c] - p[b]) * (Y - p[c + 1])) / d,
          v = ((p[c + 1] - p[a + 1]) * (X - p[c]) + (p[a] - p[c]) * (Y - p[c + 1])) / d;
        if (u < -1e-4 || v < -1e-4 || u + v > 1.0001) continue;
        const z = (u * p[a + 2] + v * p[b + 2] + (1 - u - v) * p[c + 2]) * 0.004 - 20;
        if (z > top || (best && z <= best.z)) continue;
        const za = p[a + 2] - p[c + 2],
          zb = p[b + 2] - p[c + 2],
          k = KINDS[kind[idx[i]]];
        let rail = 0;
        if (k === 'tram' || k === 'tram_up') {
          const across = (u * p[a + 3] + v * p[b + 3] + (1 - u - v) * p[c + 3]) / 8191 - 4; // the page draws the rails 0.55 m from the middle
          rail = max(0, 1 - abs(abs(across) - 0.55) / 0.13);
        }
        best = {
          z,
          sx: (((p[b + 1] - p[c + 1]) * za + (p[c + 1] - p[a + 1]) * zb) / d) * 0.4,
          sy: (((p[c] - p[b]) * za + (p[a] - p[c]) * zb) / d) * 0.4,
          kind: KIND[k],
          rail,
        };
      }
    }
    if (!best) {
      const g = far.beyond?.(x, y, top); // past the last tile: the land there carries the car too
      if (g) best = { z: g.z, sx: g.sx, sy: g.sy, kind: KIND[g.kind], rail: 0 };
    }
    return best;
  }

  // ---------- walls: the upright triangles of the houses, and of steps in the ground too high for a wheel
  const EDGE = 8;
  function sweep(out, p, idx, stride, [ox, oy, kx, kz], pick, least) {
    // upright triangles that share both ends seen from above belong together: one wall, cut into pieces of 2 m where its height changes
    const found = new Map(),
      at = (q) => [p[q] * kx + ox, p[q + 1] * kx + oy, p[q + 2] * kz - 20];
    for (let i = 0; i < idx.length; i += 3) {
      if (!pick(idx[i])) continue;
      const q = [at(stride * idx[i]), at(stride * idx[i + 1]), at(stride * idx[i + 2])],
        [A, B, C] = q,
        nx = (B[1] - A[1]) * (C[2] - A[2]) - (B[2] - A[2]) * (C[1] - A[1]),
        ny = (B[2] - A[2]) * (C[0] - A[0]) - (B[0] - A[0]) * (C[2] - A[2]),
        nz = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]),
        n = hypot(nx, ny);
      if (n < 1e-6 || abs(nz) > 0.25 * n) continue;
      const tx = -ny / n,
        ty = nx / n,
        s = q.map((v) => v[0] * tx + v[1] * ty),
        lo = s.indexOf(min(...s)),
        hi = s.indexOf(max(...s));
      if (s[hi] - s[lo] < 0.02) continue;
      const key = [q[lo][0], q[lo][1], q[hi][0], q[hi][1]].map((v) => Math.round(v * 20)).join();
      let w = found.get(key);
      if (!w) found.set(key, (w = { ax: q[lo][0], ay: q[lo][1], bx: q[hi][0], by: q[hi][1], nx: nx / n, ny: ny / n, tris: [] }));
      w.tris.push(q.map((v, j) => [(s[j] - s[lo]) / (s[hi] - s[lo]), v[2]]));
    }
    const heights = (w, t) => {
      let z0 = Infinity,
        z1 = -Infinity;
      for (const q of w.tris)
        for (let i = 0; i < 3; i++) {
          const [a, za] = q[i],
            [b, zb] = q[(i + 1) % 3];
          if (t < min(a, b) - 1e-6 || t > max(a, b) + 1e-6) continue;
          for (const z of abs(b - a) < 1e-6 ? [za, zb] : [za + ((zb - za) * (t - a)) / (b - a)]) ((z0 = min(z0, z)), (z1 = max(z1, z)));
        }
      return [z0, z1];
    };
    for (const w of found.values()) {
      const n = Math.max(1, Math.ceil(hypot(w.bx - w.ax, w.by - w.ay) / (least ? 2 : 1e9)));
      for (let i = 0; i < n; i++) {
        const [z0, z1] = n > 1 ? heights(w, (i + 0.5) / n) : [min(...w.tris.flat().map((v) => v[1])), max(...w.tris.flat().map((v) => v[1]))];
        if (z1 - z0 < least) continue;
        const f = (a, b, k) => a + ((b - a) * k) / n;
        out.push({ ax: f(w.ax, w.bx, i), ay: f(w.ay, w.by, i), bx: f(w.ax, w.bx, i + 1), by: f(w.ay, w.by, i + 1), nx: w.nx, ny: w.ny, z0, z1 });
      }
    }
  }
  function wallsOf(t) {
    const all = [],
      h = t.house,
      cells = new Map(),
      put = (o, x0, y0, x1, y1) => {
        for (let i = floor(x0 / EDGE); i <= floor(x1 / EDGE); i++)
          for (let j = floor(y0 / EDGE); j <= floor(y1 / EDGE); j++) {
            const k = i * 100003 + j;
            if (!cells.has(k)) cells.set(k, []);
            cells.get(k).push(o);
          }
      };
    if (h?.mesh) sweep(all, h.p, h.mesh.geometry.index.array, 4, [t.x - S / 2, t.y - S / 2, 0.008, 0.004], () => true, 0);
    sweep(all, t.data.p, t.mesh.geometry.index.array, 4, [t.x - S / 2, t.y - S / 2, 0.01, 0.004], (i) => t.data.kind[i] === STONE, KERB);
    // which ends are outer corners: a bend away from the street. Where two walls run on in line there is nothing to catch on
    const ends = new Map(),
      name = (x, y) => `${Math.round(x * 10)},${Math.round(y * 10)}`;
    for (const w of all)
      for (const [x, y, fx, fy] of [
        [w.ax, w.ay, w.bx, w.by],
        [w.bx, w.by, w.ax, w.ay],
      ]) {
        const k = name(x, y);
        if (!ends.has(k)) ends.set(k, []);
        ends.get(k).push({ w, x, y, fx, fy });
      }
    const met = (x, y) => [-0.1, 0, 0.1].flatMap((a) => [-0.1, 0, 0.1].flatMap((b) => ends.get(name(x + a, y + b)) ?? [])).filter((e) => hypot(e.x - x, e.y - y) < 0.07);
    for (const w of all)
      for (const [end, x, y] of [
        ['ca', w.ax, w.ay],
        ['cb', w.bx, w.by],
      ]) {
        const others = met(x, y).filter((e) => e.w !== w);
        if (others.some((e) => e.w.nx * w.nx + e.w.ny * w.ny > 0.93)) continue;
        const o = others.find((e) => (e.fx - x) * w.nx + (e.fy - y) * w.ny < -0.02);
        if (o) w[end] = [o.w.nx, o.w.ny];
        else if (!others.length) {
          const s = (end === 'ca' ? -1 : 1) / (hypot(w.bx - w.ax, w.by - w.ay) || 1); // nothing joins it: a free end
          w[end] = [(w.bx - w.ax) * s, (w.by - w.ay) * s];
        }
      }
    for (const w of all) put(w, min(w.ax, w.bx), min(w.ay, w.by), max(w.ax, w.bx), max(w.ay, w.by));
    if (h?.trunks) {
      const a = h.trunks.instanceMatrix.array;
      for (let i = 0; i < a.length; i += 16) {
        const tall = a[i + 5],
          r = max(0.12, hypot(a[i], a[i + 2]) * 0.06);
        if (tall) put({ x: a[i + 12], y: -a[i + 14], r, z0: a[i + 13], z1: a[i + 13] + 0.47 * tall }, a[i + 12] - r, -a[i + 14] - r, a[i + 12] + r, -a[i + 14] + r);
      }
    }
    return cells;
  }
  let turned = new WeakMap();
  function cornered(o) {
    // the parts' walls do not tell where their outer corners are; without that a bench or the corner of a house slips into the side of the car
    if (o.nx === undefined || o.vx !== undefined || o.ca || o.cb) return o;
    const met = (x, y, fx, fy) => {
      const others = also.solid(x, y, 0.5).filter((e) => e !== o && e.nx !== undefined).map(turn).flatMap((e) => [[e, e.ax, e.ay, e.bx, e.by], [e, e.bx, e.by, e.ax, e.ay]]).filter((e) => hypot(e[1] - x, e[2] - y) < 0.07);
      if (others.some(([e]) => e.nx * o.nx + e.ny * o.ny > 0.93)) return;
      const e = others.find(([, , , ex, ey]) => (ex - x) * o.nx + (ey - y) * o.ny < -0.02);
      if (e) return [e[0].nx, e[0].ny];
      if (others.length && !others.some(([e]) => e.nx * o.nx + e.ny * o.ny < -0.93)) return;
      const l = hypot(x - fx, y - fy) || 1; // the free end of a thin wall, or of one whose side wall is not listed: out past its end
      return [(x - fx) / l, (y - fy) / l];
    };
    const ca = met(o.ax, o.ay, o.bx, o.by), cb = met(o.bx, o.by, o.ax, o.ay);
    return ca || cb ? { ...o, ca, cb } : o;
  }
  let ready = new WeakMap();
  function facing(o) {
    let w = ready.get(o);
    if (!w) ready.set(o, (w = cornered(turn(o))));
    return w;
  }
  function turn(o) {
    // some houses list a front the wrong way round. Walkers do not notice, a car would drive in and its back would hold it. Something closed or no floor 1 to 1.6 m before the free side (nearer it is only the distance walkers keep, as at the Arco do Bandeira), and open street behind: turn it
    if (o.nx === undefined || o.vx !== undefined || !also.shut) return o;
    let w = turned.get(o);
    if (w) return w;
    const wrong = [0.25, 0.5, 0.75].every((t) => {
      const at = (d) => [o.ax + (o.bx - o.ax) * t + d * o.nx, o.ay + (o.by - o.ay) * t + d * o.ny];
      return [1, 1.6].some((d) => also.shut(...at(d)) || !open(...at(d), Infinity)) && [-0.45, -1.5].every((d) => also.shut(...at(d)) === false && open(...at(d), Infinity));
    });
    w = wrong ? { ...o, ax: o.bx, ay: o.by, bx: o.ax, by: o.ay, nx: -o.nx, ny: -o.ny, ca: o.cb, cb: o.ca } : o;
    turned.set(o, w);
    return w;
  }
  const own = (x, y, r) => (also.solid?.(x, y, r) ?? []).map(facing);
  const known = new WeakMap(); // by the triangles that are shown: hiding a street makes new ones
  function listed(x, y, r) {
    const out = new Set();
    for (const t of tilesAt(x, y)) {
      if (!t.data) continue;
      const key = t.mesh.geometry.index;
      if (!known.has(key)) known.set(key, wallsOf(t));
      const cells = known.get(key);
      for (let i = floor((x - r) / EDGE); i <= floor((x + r) / EDGE); i++)
        for (let j = floor((y - r) / EDGE); j <= floor((y + r) / EDGE); j++) for (const o of cells.get(i * 100003 + j) ?? []) out.add(o);
    }
    for (const o of extra) if (o.nx !== undefined || hypot(o.x - x, o.y - y) < r + 4) out.add(o);
    return [...out, ...own(x, y, r)];
  }
  // ---------- the net: hidden houses, basins and entrances to the metro have no walls of their own, only the walk knows that nobody gets in there. Squares of half a metre
  const SQ = 0.5,
    SIDES = [[1, 0], [0, 1], [-1, 0], [0, -1]];
  let squares = new Map(),
    walled = new Map(),
    state,
    asked = -1e9;
  function behind({ ax, ay, bx, by, nx, ny }, x, y) {
    // a wall holds from its free side only, as far as it is long, and answers for 1.2 m behind it. Half a metre in front of it is still its own: walkers keep a distance
    const l = hypot(bx - ax, by - ay) || 1,
      t = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / l,
      d = (x - ax) * nx + (y - ay) * ny;
    return d < 0.5 && d > -1.2 && t > -0.3 && t < l + 0.3;
  }
  const holding = new WeakMap();
  function holds(o) {
    // does it stand in the way of a car on its free side? A wall that ends at the height of the street, or begins above the roof, does not, and then the net has to
    let v = holding.get(o);
    if (v === undefined) {
      const g = open((o.ax + o.bx) / 2 + 0.6 * o.nx, (o.ay + o.by) / 2 + 0.6 * o.ny, Infinity);
      holding.set(o, (v = !g || (o.z1 > g.z + 0.3 && o.z0 < g.z + 1.2)));
    }
    return v;
  }
  function gap(x, y) {
    // no floor, and a closed place within 3 m: a hole between hidden houses. The river has no floor either, but nothing closed so near
    if (open(x, y, Infinity)) return false;
    const p = pit(x, y);
    return p === null || (!p && SIDES.some(([a, b]) => [1, 2, 3].some((d) => also.shut(x + a * d, y + b * d))));
  }
  let pits = new Map();
  function pit(x, y) {
    // no floor, with street all round: people on foot are held at its edge, so the car gets walls there too (null). A crack of a metre or so is no hole: the floor goes on. undefined: no hole but the river, or not known yet
    const k = floor(x * 2) * 100003 + floor(y * 2);
    if (pits.has(k)) return pits.get(k);
    const X = (floor(x * 2) + 0.5) / 2,
      Y = (floor(y * 2) + 0.5) / 2;
    let v;
    const to = [];
    for (const [a, b] of SIDES) {
      let end;
      for (let d = 0.5; d <= 30 && end === undefined; d += d < 4 ? 0.5 : 1) {
        const g = open(X + a * d, Y + b * d, Infinity);
        if (g) end = { d, ...g };
        else if (also.shut(X + a * d, Y + b * d)) end = null;
      }
      if (end === undefined) break;
      to.push(end);
    }
    if (to.length === 4) {
      v = null;
      const lines = [[to[0], to[2]], [to[1], to[3]]].map(([p, q]) => p && q && { z: (p.z * q.d + q.z * p.d) / (p.d + q.d), s: (p.z - q.z) / (p.d + q.d), long: p.d + q.d, w: 1 / min(p.d, q.d) }),
        [E, N] = lines,
        any = E || N;
      if (any && min(E?.long ?? 9, N?.long ?? 9) < 2 && lines.every((l) => !l || abs(l.s) < max(0.2, 0.3 / l.long)))
        v = { z: E && N ? (E.z * E.w + N.z * N.w) / (E.w + N.w) : any.z, sx: E?.s ?? 0, sy: N?.s ?? 0, kind: to.filter(Boolean).sort((p, q) => p.d - q.d)[0].kind, rail: 0 };
    }
    pits.set(k, v);
    return v;
  }
  function bare(i, j) {
    const k = i * 100003 + j;
    let v = squares.get(k);
    if (v !== undefined) return v;
    const x = (i + 0.5) * SQ,
      y = (j + 0.5) * SQ,
      shut = also.shut(x, y);
    if (shut === undefined) return false;
    v = (shut || gap(x, y)) && !listed(x, y, 1.2).some((o) => (o.nx === undefined ? hypot(o.x - x, o.y - y) < 0.6 + (o.r ?? 0) : behind(o, x, y) && holds(o)));
    squares.set(k, v);
    return v;
  }
  function wallsRound(i, j) {
    const k = i * 100003 + j;
    let w = walled.get(k);
    if (w) return w;
    w = [];
    const free = SIDES.map(([a, b]) => !bare(i + a, j + b));
    SIDES.forEach(([a, b], n) => {
      if (!free[n]) return;
      const x = (i + 0.5 + a / 2) * SQ,
        y = (j + 0.5 + b / 2) * SQ,
        h = SQ / 2,
        street = [0.25, 0.75, 1.25, 2, -0.25].map((d) => ground(x + a * d, y + b * d)).find(Boolean), // the floor of a street may end a metre before a hidden house
        z = street?.z;
      const o = { ax: x + b * h, ay: y - a * h, bx: x - b * h, by: y + a * h, nx: a, ny: b, z0: street ? z - 1 : -Infinity, z1: street ? z + (also.shut((i + 0.5) * SQ, (j + 0.5) * SQ) ? 3 : 1) : Infinity }; // over a mere hole the camera still sees
      if (free[(n + 3) % 4]) o.ca = SIDES[(n + 3) % 4];
      if (free[(n + 1) % 4]) o.cb = SIDES[(n + 1) % 4];
      w.push(o);
    });
    walled.set(k, w);
    return w;
  }
  function solid(x, y, r) {
    const out = listed(x, y, r);
    if (!also.shut || r > 8) return out; // further round than that only the R key looks, for roads
    const now = performance.now();
    if (now - asked > 300) {
      asked = now;
      const s = `${also.state?.()} ${far.loaded.size}`;
      if (s !== state || squares.size > 2e5) ((state = s), (squares = new Map()), (walled = new Map()), (turned = new WeakMap()), (ready = new WeakMap()), (pits = new Map()));
    }
    for (let i = floor((x - r) / SQ); i <= floor((x + r) / SQ); i++) for (let j = floor((y - r) / SQ); j <= floor((y + r) / SQ); j++) if (bare(i, j)) out.push(...wallsRound(i, j));
    return out;
  }
  function meets(o, ax, ay, dx, dy) {
    // where the way from a along d (0 to 1) crosses wall o
    if (o.nx === undefined) return;
    const ex = o.bx - o.ax,
      ey = o.by - o.ay,
      d = dx * ey - dy * ex;
    if (abs(d) < 1e-9) return;
    const t = ((o.ax - ax) * ey - (o.ay - ay) * ex) / d,
      s = ((o.ax - ax) * dy - (o.ay - ay) * dx) / d;
    if (t > 0 && t < 1 && s > -0.02 && s < 1.02) return t;
  }
  function round(o, ax, ay, dx, dy) {
    // the same for a thick post: monuments are made of them
    const l = dx * dx + dy * dy,
      t = ((o.x - ax) * dx + (o.y - ay) * dy) / l,
      off = (o.r + 0.2) ** 2 - (ax + dx * t - o.x) ** 2 - (ay + dy * t - o.y) ** 2;
    if (off <= 0) return;
    const from = t - Math.sqrt(off / l);
    if (from > 0 && from < 1) return from;
  }
  function boxed(o, ax, ay, dx, dy) {
    // the same for another car, with a hand's breadth round it
    const c = Math.cos(o.h),
      s = Math.sin(o.h);
    let from = 0,
      to = 1;
    for (const [p, d, half] of [
      [(ax - o.x) * c + (ay - o.y) * s, dx * c + dy * s, o.l + 0.2],
      [(ay - o.y) * c - (ax - o.x) * s, dy * c - dx * s, o.w + 0.2],
    ]) {
      if (abs(d) < 1e-9) {
        if (abs(p) > half) return;
        continue;
      }
      const a = (-half - p) / d,
        b = (half - p) / d;
      from = max(from, min(a, b));
      to = min(to, max(a, b));
    }
    if (from < to) return from;
  }
  function sight(ax, ay, bx, by, z) {
    // how far (0 to 1) one can see from a to b at height z before a wall or another car is in the way
    const dx = bx - ax,
      dy = by - ay;
    let best = 1;
    // the parts' own walls from a as well: a bus shows none to whoever asks from its inside, and the middle may lie there
    for (const o of [...solid((ax + bx) / 2, (ay + by) / 2, hypot(dx, dy) / 2 + 1), ...own(ax, ay, hypot(dx, dy) + 1)]) {
      if (o.l) {
        if (o.z1 > z - 0.6 && o.z0 < z) best = min(best, boxed(o, ax, ay, dx, dy) ?? 1);
        continue;
      }
      if (o.r !== undefined) {
        if (o.r > 0.4 && o.z1 > z - 0.6 && o.z0 < z) best = min(best, round(o, ax, ay, dx, dy) ?? 1);
        continue;
      }
      if (o.z1 < z || o.z0 > z || dx * o.nx + dy * o.ny > 0) continue;
      best = min(best, meets(o, ax, ay, dx, dy) ?? 1);
    }
    return best;
  }
  const inSun = (x, y, z, [sx, sy, sz]) => {
    // does a house stand between here and the sun
    for (let d = 2; d < 70; d += d < 20 ? 2 : 4) if (far.indoors(x + (sx / sz) * d, y + (sy / sz) * d, z + d)) return false;
    // the detailed houses: their walls up to 30 m above the car
    const up = min(30, (70 * sz) / hypot(sx, sy)),
      dx = (sx / sz) * up,
      dy = (sy / sz) * up;
    return !own(x + dx / 2, y + dy / 2, hypot(dx, dy) / 2 + 1).some((o) => {
      const h = z + meets(o, x, y, dx, dy) * up;
      return h > o.z0 && h < o.z1;
    });
  };
  return { ground, solid, sight, inSun, shut: also.shut };
}

// The R key: back onto a road for cars. Keeps the way that was driven, and from there looks for the nearest piece of road with room for the car.
export function wayBack({ ground, solid }) {
  const trail = []; // x, y, heading, height of the centre of gravity
  const road = (g) => !!g && (g.kind === 'asphalt' || g.kind === 'sett'),
    gap = (o, x, y) => {
      // metres to a wall, a post or another car
      if (o.nx === undefined) return hypot(o.x - x, o.y - y) - (o.r ?? hypot(o.l, o.w));
      const u = o.bx - o.ax,
        v = o.by - o.ay,
        t = max(0, min(1, ((x - o.ax) * u + (y - o.ay) * v) / (u * u + v * v || 1)));
      return hypot(x - o.ax - t * u, y - o.ay - t * v);
    };
  function free(x, y, h, z, near) {
    // how many metres (up to 20) the car could drive from there along h: level road over its whole width and nothing in the way
    const c = Math.cos(h),
      s = Math.sin(h);
    for (let d = 0; d < 20; d++) {
      const X = x + c * d,
        Y = y + s * d,
        g = ground(X, Y, z + 0.6);
      if (!road(g) || abs(g.z - z) > 0.45 || near.some((o) => o.z1 > g.z + 0.25 && o.z0 < g.z + 1.3 && gap(o, X, Y) < 1.2)) return d;
      for (const b of [-0.95, 0.95]) {
        const e = ground(X - s * b, Y + c * b, g.z + 0.4);
        if (!road(e) || abs(e.z - g.z - (g.sy * c - g.sx * s) * b) > 0.08) return d;
      }
      z = g.z;
    }
    return 20;
  }
  function lane(x, y, h, z) {
    // round x, y in wider and wider rings; the street runs where the longest free way is. No one-way streets: of its two directions the one nearer to h
    for (let r = 0; r <= 150; r += 2) {
      const n = Math.ceil(r * Math.PI) || 1;
      for (let i = 0; i < n; i++) {
        const X = x + r * Math.cos((2 * Math.PI * i) / n),
          Y = y + r * Math.sin((2 * Math.PI * i) / n),
          g = ground(X, Y, z + 0.5 + 0.3 * r);
        if (!road(g)) continue;
        const near = solid(X, Y, 22);
        if (near.some((o) => o.z1 > g.z + 0.25 && o.z0 < g.z + 1.3 && gap(o, X, Y) < 1.2)) continue;
        let best = [0];
        for (let k = 0; k < 24; k++) {
          const a = h + (k * Math.PI) / 24 - (k > 12 ? Math.PI : 0), // the nearer half first
            on = free(X, Y, a, g.z, near),
            back = on > 7 ? free(X, Y, a + Math.PI, g.z, near) : 0;
          if (back > 3 && on + back > best[0]) best = [on + back, a];
        }
        if (best[0] >= 24) return [X, Y, best[1], g.z + 0.5];
      }
    }
  }
  return {
    trail,
    lane,
    start: (...at) => trail.splice(0, 99, at),
    mark(car) {
      const [x, y, z] = car.p;
      if (car.hit || hypot(x - trail.at(-1)[0], y - trail.at(-1)[1]) < 5 || !car.wheels.every((w) => w.load > 800 && /asphalt|sett|calcada/.test(w.kind)) || car.axes()[2][2] < 0.93) return;
      trail.push([x, y, car.heading(), z]);
      if (trail.length > 60) trail.shift();
    },
    back(car) {
      // at least 10 m back along the way it came, and further back each time
      let s;
      do s = trail.length > 1 ? trail.pop() : trail[0];
      while (s && trail.length > 1 && hypot(s[0] - car.p[0], s[1] - car.p[1]) < 10);
      return !!s && car.place(...(lane(...s) ?? s));
    },
  };
}
