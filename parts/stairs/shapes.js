// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Stairs, walls and railings as plain numbers: no three.js, so that the browser (stairs.js), Node and Blender builds (stairs.py) make the same thing.
// City metres: x east, y north, z up. Each function returns { parts, walls, floors }: parts = { material: { pos, nor, uv, col, idx } }, walls = what stops a walker (app/places.js), floors = the surface to walk on.

import { PATTERNS, solid as iron } from './patterns.js';

const lerp = (a, b, t) => a + (b - a) * t, mix = (p, q, t) => [lerp(p[0], q[0], t), lerp(p[1], q[1], t)], gap = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1]);
const dice = seed => () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const level = (g, x, y, other) => { const z = typeof g === 'function' ? g(x, y) : g; return Number.isFinite(z) ? z : other; };
const fail = text => { throw new Error('stairs: ' + text); };

function bag() {
  const parts = {}, take = mat => parts[mat] ??= { pos: [], nor: [], uv: [], col: [], idx: [] };
  function face(mat, P, uv, col = 1) {      // flat, corners counterclockwise seen from outside. col: one tone for all, or one per corner; a tone is a number or [r, g, b]
    const n = [0, 0, 0]; for (let i = 0; i < P.length; i++) { const a = P[i], b = P[(i + 1) % P.length]; n[0] += (a[1] - b[1]) * (a[2] + b[2]); n[1] += (a[2] - b[2]) * (a[0] + b[0]); n[2] += (a[0] - b[0]) * (a[1] + b[1]); }
    const l = Math.hypot(...n); if (l < 1e-7) return; const g = take(mat), k = g.pos.length / 3;
    P.forEach((p, i) => { const c = Array.isArray(col) && col.length === P.length ? col[i] : col; g.pos.push(...p); g.nor.push(n[0] / l, n[1] / l, n[2] / l); g.uv.push(...uv[i]); g.col.push(...typeof c === 'number' ? [c, c, c] : c); });
    for (let i = 2; i < P.length; i++) g.idx.push(k, k + i - 1, k + i);
  }
  return { parts, face };
}
export function join(...all) {      // several pieces into one
  const out = { parts: {}, walls: [], floors: [], copies: [] };
  for (const s of all.flat(9)) { out.walls.push(...s.walls); out.floors.push(...s.floors); out.copies.push(...s.copies ?? []); for (const [m, g] of Object.entries(s.parts)) { const o = out.parts[m] ??= { pos: [], nor: [], uv: [], col: [], idx: [] }, k = o.pos.length / 3; for (const a of ['pos', 'nor', 'uv', 'col']) for (const v of g[a]) o[a].push(v); for (const i of g.idx) o.idx.push(i + k); } }
  return out;
}
// What stops a walker, the free side on the left from a to b. The game walks in pieces of 15 cm and feels a line only within 5 cm (app/around.js, touching): a single line can be stepped over. So there are lines every 9 cm through the thickness, away from the free side.
const barrier = (walls, a, b, z0, z1, thick = .2) => { const l = gap(a, b); if (l < .01) return; const n = Math.ceil(thick / .09), u = (b[1] - a[1]) / l * thick / n, v = -(b[0] - a[0]) / l * thick / n; for (let i = 0; i <= n; i++) walls.push({ ax: a[0] + u * i, ay: a[1] + v * i, bx: b[0] + u * i, by: b[1] + v * i, z0, z1 }); };

// ---------------------------------------------------------------- a lane of the map into stations
/** line [[x, y]...], width in metres, height(x, y). Finds the landings itself. Returns stations for flight(), foot first. from, to: heights of the street at the two ends of the line, where they are known better. */
export function along(line, width, height, { from, to, flat = .09 } = {}) {
  let P = line.map(p => [p[0], p[1]]).filter((p, i, a) => !i || gap(p, a[i - 1]) > .05), s = [0]; P.forEach((p, i) => i && s.push(s[i - 1] + gap(P[i - 1], p))); const L = s.at(-1); if (!(L > .5)) fail('line too short');
  const at = d => { let i = 1; while (i < s.length - 1 && s[i] < d) i++; return mix(P[i - 1], P[i], (d - s[i - 1]) / (s[i] - s[i - 1])); };
  const n = Math.max(4, Math.round(L / .5)), D = Array.from({ length: n + 1 }, (_, i) => L * i / n); let z = D.map(d => level(height, ...at(d), NaN)); const known = D.map((_, i) => i).filter(i => Number.isFinite(z[i])); if (known.length < 2) fail('no ground under the line');
  z = z.map((v, i) => { if (Number.isFinite(v)) return v; const b = known.find(k => k > i) ?? known.at(-1), a = known.findLast(k => k < i) ?? known[0]; return a === b ? z[a] : lerp(z[a], z[b], (i - a) / (b - a)); });
  z = z.map((_, i) => { const w = z.slice(Math.max(0, i - 1), i + 2).sort((a, b) => a - b); return w[w.length >> 1]; }); if (from !== undefined) z[0] = from; if (to !== undefined) z[n] = to;
  if (z[0] > z[n]) { const back = d => { const w = width(L - d); return Array.isArray(w) ? [w[1], w[0]] : w; }, r = along([...line].reverse(), typeof width === 'function' ? back : Array.isArray(width) ? [width[1], width[0]] : width, height, { from: to, to: from, flat }); return r; }
  const top = z[n]; z = z.map(v => Math.min(top, v)); for (let i = 1; i <= n; i++) z[i] = Math.max(z[i], z[i - 1]);
  const keep = new Set([0, n]), cut = (a, b) => { let worst = .10, k = -1; for (let i = a + 1; i < b; i++) { const e = Math.abs(z[i] - lerp(z[a], z[b], (i - a) / (b - a))); if (e > worst) { worst = e; k = i; } } if (k > 0) { keep.add(k); cut(a, k); cut(k, b); } }; cut(0, n);
  let S = [...keep].sort((a, b) => a - b).map(i => ({ d: D[i], z: z[i] })); for (let i = 1; i < s.length - 1; i++) if (S.every(q => Math.abs(q.d - s[i]) > .3)) { const j = S.findIndex(q => q.d > s[i]); S.splice(j, 0, { d: s[i], z: lerp(S[j - 1].z, S[j].z, (s[i] - S[j - 1].d) / (S[j].d - S[j - 1].d)) }); }
  for (let i = 1; i < S.length; i++) if (i < S.length - 1 && (S[i].z - S[i - 1].z) / (S[i].d - S[i - 1].d) < flat) S[i].z = S[i - 1].z;      // nearly level: a landing; the step after it takes the rest
  return S.map(({ d, z }) => { const a = at(Math.max(0, d - .6)), b = at(Math.min(L, d + .6)), l = gap(a, b), o = at(d), w = typeof width === 'function' ? width(d) : width, [wl, wr] = Array.isArray(w) ? w : [w / 2, w / 2], v = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l]; return { l: [o[0] + v[0] * wl, o[1] + v[1] * wl], r: [o[0] - v[0] * wr, o[1] - v[1] * wr], z }; });
}

// ---------------------------------------------------------------- 1. stairs
const steps = (dz, rise) => dz < .02 ? 0 : Math.max(1, Math.round(dz / rise), Math.ceil(dz / .205 - 1e-6));      // steps between two stations
/** Stairs from line to line. Either foot: [[x, y], [x, y]] (left and right of someone going up), head: the same, z0, z1; or stations: [{ l, r, z }...], foot first; two stations of one height are a landing.
 *  rise: wished height of a step. landing: { every: steps, length: m } puts landings into a long flight between two lines.
 *  kind: 'stone' (whole slabs) or 'calcada' (stone edge, small paving behind it). sides: one word or { l, r }: 'cheek' (low wall that climbs with the steps), 'open' (closed to the ground), 'house' (a wall stands there already).
 *  cheek: { w, h }: thickness, height over the edges of the steps. gutter: null or { side: 'l' | 'r' | 'middle', w }: smooth ramp for water, prams, bicycles.
 *  band: { inset, w }: only 'calcada': a dark band in the small paving on both sides, inset metres from the edge, w wide (Calcada do Duque photo 1345); not in the light form.
 *  ground: height(x, y) or one height of what lies beside it. rails: [{ side, kind, h, runs }], as railing(); runs: true leaves the landings free. draw: false gives only the floor and the walls, for steps that are already modelled. light: true for the view from far. */
export function flight(o) {
  const { rise = .165, landing, kind = 'stone', cheek = {}, gutter, ground, rails = [], band, draw = true, light = false, seed = 1, tone = [1, 1, 1] } = o, sides = typeof o.sides === 'object' ? o.sides : { l: o.sides ?? 'open', r: o.sides ?? 'open' }, { w: thick = .3, h: over = .12 } = cheek;
  let S = o.stations ?? [{ l: o.foot[0], r: o.foot[1], z: o.z0 }, { l: o.head[0], r: o.head[1], z: o.z1 }]; if (S.length < 2 || !(S.at(-1).z > S[0].z)) fail('the first line must be the lower one');
  if (landing) S = S.flatMap((b, i) => { if (!i) return [b]; const a = S[i - 1], L = (gap(a.l, b.l) + gap(a.r, b.r)) / 2, dz = b.z - a.z, parts = Math.ceil(Math.round(dz / rise) / landing.every); if (parts < 2 || L < parts * landing.length * 2) return [b]; const n = Math.max(parts, Math.round(dz / rise)), run = (L - (parts - 1) * landing.length) / L, out = [], put = (t, z) => out.push({ l: mix(a.l, b.l, t), r: mix(a.r, b.r, t), z }); let done = 0; for (let k = 1; k <= parts; k++) { done = Math.round(n * k / parts); const t = run * done / n + (k - 1) * landing.length / L; if (k < parts) { put(t, a.z + dz * done / n); put(t + landing.length / L, a.z + dz * done / n); } } return [...out, b]; });
  const { parts, face } = bag(), walls = [], floors = [], rnd = dice(seed); let far = 0;
  for (let i = 1; i < S.length; i++) {
    const a = S[i - 1], b = S[i], cross = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); if ([[a.l, a.r, b.r], [a.r, b.r, b.l], [b.r, b.l, a.l], [b.l, a.l, a.r]].some(t => cross(...t) <= 0)) fail(`left and right are changed over, or the bend is too tight, at (${a.l.map(v => v.toFixed(1))})`);
    const dz = b.z - a.z, L = (gap(a.l, b.l) + gap(a.r, b.r)) / 2, W = (gap(a.l, a.r) + gap(b.l, b.r)) / 2; if (dz < 0) fail('goes down again'); const n = steps(dz, rise), h = n ? dz / n : 0, run = n ? L / n : L; if (n && run < .2) fail(`steeper than a stair: ${dz.toFixed(2)} m up in ${L.toFixed(2)} m at (${a.l.map(v => v.toFixed(1))})`);
    floors.push({ al: a.l, ar: a.r, bl: b.l, br: b.r, z0: a.z, z1: b.z });
    const side = (u, t) => mix(mix(a.l, b.l, t), mix(a.r, b.r, t), u), q = (u, d, z) => [...side(u, d / L), z], along_ = far; far += L;
    if (draw) for (let k = 0; k < (n || 1); k++) {
      const z = a.z + h * (n ? k + 1 : 0), d0 = run * k, d1 = run * (k + 1), last = k === (n || 1) - 1, back = d1 + (last ? 0 : .022), edge = kind === 'calcada' && n && !light ? Math.min(.13, run * .4) : 0;
      let u = 0; const first = !n;
      while (u < 1 - 1e-6) {      // stone by stone across
        let v = light || !edge && !n ? 1 : u + (1.3 + .9 * rnd()) / W; if (1 - v < .5 / W) v = 1; const own = .9 + .16 * rnd(), warm = 1 + .05 * (rnd() - .5), tint = (f, c) => { const m = .5 + .5 * Math.cos(Math.PI * Math.min(1, Math.abs(2 * c - 1) ** 3)), g = f * own * (.80 + .20 * m); return [tone[0] * g * warm, tone[1] * g, tone[2] * g * (2 - warm) * .98]; };
        const cols = light ? 1 : Math.max(1, Math.round((v - u) * W / .8)), row = (d, z_, f) => Array.from({ length: cols + 1 }, (_, i) => { const c = lerp(u, v, i / cols), e = !light && (i === 0 && u > 0 || i === cols && v < 1) ? .86 : 1; return { p: q(c, Math.min(d, L), z_), t: tint(f * e, c), u: c * W, w: along_ + d }; });
        const lay = (mat, A, B, up) => { for (let i = 0; i < cols; i++) { const c = [A[i], A[i + 1], B[i + 1], B[i]], uv = c.map((e, j) => up ? [e.u + own * 7, e.p[2] + own * 3] : [e.u + own * 7, e.w + own * 3]); face(mat, c.map(e => e.p), uv, c.map(e => e.t)); } };
        if (first) lay(kind === 'calcada' ? 'paving' : 'stone', row(d0, z, .92), row(back, z, .92));
        else if (light) { lay('stone', row(d0, z - h, .62), row(d0, z, .8), true); lay(kind === 'calcada' ? 'paving' : 'stone', row(d0, z, .95), row(back, z, .9)); }
        else { const R = [row(d0 + .02, z - h - .01, .46), row(d0 + .02, z - .050, .70), row(d0, z - .044, .60), row(d0, z - .010, 1.0), row(d0 + .010, z, 1.06), row(d0 + (edge || run * .5), z, 1.0)]; for (let j = 1; j < R.length; j++) lay('stone', R[j - 1], R[j], j < 5); if (!edge || !band) lay(edge ? 'paving' : 'stone', R[5], row(back, z, .72));
          else { const cuts = d => { const w = gap(side(0, Math.min(d, L) / L), side(1, Math.min(d, L) / L)), c = v => Math.max(u, Math.min(1, v / w)), hold = x => Math.min(v, Math.max(u, x)); return [u, ...[band.inset, band.inset + band.w, w - band.inset - band.w, w - band.inset].map(x => hold(c(x))), v]; }, D = [d0 + edge, back], C = D.map(cuts);      // the dark band runs through the small stones only, the stone edges stay whole
            for (let i = 0; i < 5; i++) if (C[0][i + 1] - C[0][i] > 1e-4 || C[1][i + 1] - C[1][i] > 1e-4) { const e = i % 2 ? .13 : 1, pt = (j, m) => { const c = C[j][m]; return { p: q(c, Math.min(D[j], L), z), t: tint(e * (j ? .72 : 1), c), uv: [c * W + own * 7, along_ + D[j] + own * 3] }; }, K = [pt(0, i), pt(0, i + 1), pt(1, i + 1), pt(1, i)]; face('paving', K.map(k => k.p), K.map(k => k.uv), K.map(k => k.t)); } } }
        u = v;
      }
      for (const [w, sgn] of [[0, 1], [1, -1]]) {      // closed to the ground on both sides
        const p0 = q(w, d0, z), p1 = q(w, Math.min(back, L), z), low = p => Math.min(level(ground, p[0], p[1], z - h - .5), a.z + h * k) - .3, f0 = low(p0), f1 = low(p1), P = [[p0[0], p0[1], f0], [p1[0], p1[1], f1], p1, p0]; if (sgn > 0) P.reverse();
        face('side', P, P.map(p => [p === p0 || p[0] === p0[0] && p[1] === p0[1] ? along_ + d0 : along_ + d1, p[2]]), P.map(p => (p[2] === z ? .85 : .55)));
      }
    }
  }
  // what stands beside and on it: lines that climb with the edges of the steps
  const line = (u, out = 0) => S.map(s => { const w = gap(s.l, s.r), t = (w * u + out) / w; return [...mix(s.l, s.r, t), s.z]; }), got = [];
  for (const [w, k, sgn] of [[0, 'l', -1], [1, 'r', 1]]) {
    if (sides[k] === 'cheek') got.push(terrace({ line: line(w, sgn * thick / 2), top: (p, z) => z + over + (p.first ? 0 : rise * .5), foot: ground, thick, coping: { h: .1, out: .025 }, seed: seed + w, tone, light, solid: 1.1, draw }));
    else if (sides[k] === 'open') { const E = line(w); for (let i = 1; i < E.length; i++) {      // so that nobody steps off beside it, or up from below: closed where a step and the ground beside it differ by more than 28 cm, up to four steps in one piece
      const n = steps(E[i][2] - E[i - 1][2], rise), m = n || Math.max(1, Math.round(gap(E[i - 1], E[i]) / 1.2)); let run = null; const shut = () => { if (run) barrier(walls, ...(w ? [run.a, run.b] : [run.b, run.a]), run.lo - .2, run.hi + 1.1); run = null; };
      for (let j = 0; j < m; j++) { const [p, r] = [j / m, (j + 1) / m].map(t => mix(E[i - 1], E[i], t)), z = lerp(E[i - 1][2], E[i][2], n ? (j + 1) / m : 0), g = [level(ground, p[0], p[1], S[0].z), level(ground, r[0], r[1], S[0].z)], lo = Math.min(z, ...g), hi = Math.max(z, ...g); if (hi - lo > .28) run = { a: run?.a ?? p, b: r, lo: Math.min(lo, run?.lo ?? lo), hi: Math.max(hi, run?.hi ?? hi), n: (run?.n ?? 0) + 1 }; else shut(); if (run?.n === 4) shut(); }
      shut(); } }
    else if (sides[k] !== 'house') fail(`side '${sides[k]}': cheek, open or house`);
  }
  if (gutter && draw) { const w = gutter.w ?? .4, W = gap(S[0].l, S[0].r), u = gutter.side === 'l' ? w / 2 / W : gutter.side === 'r' ? 1 - w / 2 / W : .5; got.push({ ...terrace({ line: line(u), top: (p, z) => z + rise * .55 + .02, foot: (x, y, z) => z - rise, thick: w, coping: null, tone: tone.map(v => v * .9), seed, light, draw }), walls: [] }); }
  const runs = L => { const out = []; let on = [L[0]]; for (let i = 1; i < L.length; i++) if (L[i][2] - L[i - 1][2] > .02) on.push(L[i]); else { out.push(on); on = [L[i]]; } return [...out, on].filter(l => l.length > 1 && gap(l[0], l.at(-1)) > 1.2); };      // the stretches with steps, without the landings
  for (const r of rails) { const W = Math.min(...S.map(s => gap(s.l, s.r))), sgn = r.side === 'l' ? -1 : 1, on = r.side !== 'middle' && sides[r.side] === 'cheek', u = r.side === 'l' ? 0 : r.side === 'r' ? 1 : .5; if (r.side === 'middle' && W < 2.4) fail(`a rail in the middle of ${W.toFixed(1)} m leaves no room to walk`); for (const L of (r.runs ? runs : l => [l])(line(u, r.side === 'middle' ? 0 : sgn * (on ? thick / 2 : -.08)))) got.push(railing({ kind: 'handrail', ...r, line: L.map(([x, y, z], i) => [x, y, z + (on ? over + (i ? rise * .5 : 0) + .1 : 0)]), light, draw })); }
  return join({ parts, walls, floors }, got);
}

// ---------------------------------------------------------------- 2. walls with a coping
/** Wall that follows a line [[x, y] or [x, y, z]...] over its whole length. top: height, or (point, z of the line) => height; without it z of the line + h. foot: height(x, y) or a height of the lower ground; the wall goes 40 cm into it.
 *  h: height over the line (a parapet is h: 1). coping: { h, out } or null. ends: one word or [first, last]: 'flat', 'pillar', 'slope' (comes down to the ground over the last 2 m). A line whose last point is its first is a closed ring.
 *  thick: metres. solid: how far above its top the wall still stops people, so that nobody steps off it from the higher side; without it .9 where the drop is over 30 cm, else 0. */
export function terrace(o) {
  const { foot, h = 0, thick = .4, seed = 1, tone = [1, 1, 1], light = false, solid, draw = true, coping = { h: .14, out: .05 } } = o, ends = Array.isArray(o.ends) ? o.ends : [o.ends ?? 'flat', o.ends ?? 'flat'], { parts, face } = bag(), walls = [], rnd = dice(seed);
  let P = o.line.filter((p, i, a) => !i || gap(p, a[i - 1]) > .02); if (P.length < 2) fail('a wall needs two points'); const ring = P.length > 3 && gap(P[0], P.at(-1)) < .02; if (ring) P = [...P.slice(0, -1), P[0]];
  const Q = [], total = P.reduce((s, p, i) => i ? s + gap(P[i - 1], p) : 0, 0); let d = 0;
  P.forEach((p, i) => { if (i) { const a = P[i - 1], l = gap(a, p), n = Math.max(1, Math.ceil(l / (light ? 4 : 1))); for (let k = 1; k < n; k++) Q.push({ p: [...mix(a, p, k / n), a[2] === undefined ? undefined : lerp(a[2], p[2], k / n)], d: d + l * k / n }); d += l; } Q.push({ p, d, corner: true, first: i === 0 }); });
  const N = Q.length, dir = (a, b) => { const l = gap(a, b) || 1; return [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; };
  Q.forEach((q, i) => {
    const a = Q[i ? i - 1 : ring ? N - 2 : 0].p, b = Q[i < N - 1 ? i + 1 : ring ? 1 : i].p, u = i || ring ? dir(a, q.p) : dir(q.p, b), v = i < N - 1 || ring ? dir(q.p, b) : u, m = [-(u[1] + v[1]) / 2, (u[0] + v[0]) / 2], l = m[0] ** 2 + m[1] ** 2; q.n = [m[0] / Math.max(l, .25), m[1] / Math.max(l, .25)];      // sharp corner: cut off instead of running out into a spike
    q.top = typeof o.top === 'function' ? o.top({ x: q.p[0], y: q.p[1], first: q.first }, q.p[2]) : o.top ?? q.p[2] + h; if (!Number.isFinite(q.top)) fail(`the wall has no height at (${q.p[0]}, ${q.p[1]})`);
    q.lo = w => { const x = q.p[0] + q.n[0] * w, y = q.p[1] + q.n[1] * w; return Math.min(typeof foot === 'function' ? foot(x, y, q.p[2]) ?? q.top - .6 : foot ?? q.top - .6, q.top - .05); };
    if (!ring) for (const [e, near] of [[ends[0], q.d], [ends[1], total - q.d]]) if (e === 'slope' && near < 2) q.top = lerp(Math.max(q.lo(thick / 2), q.lo(-thick / 2)) + .06, q.top, near / 2);
  });
  const guard = q => q.top - Math.min(q.lo(thick / 2), q.lo(-thick / 2)) > .3 ? .9 : 0;
  const c = coping && !light ? coping : null, at = (q, w, z) => [q.p[0] + q.n[0] * w, q.p[1] + q.n[1] * w, z], shade = (z, lo, hi) => (.62 + .38 * Math.min(1, Math.max(0, (z - lo) / Math.min(.9, hi - lo + .01)))), T = q => q.top - (c?.h ?? 0);
  if (draw) for (let i = 1; i < N; i++) {
    const a = Q[i - 1], b = Q[i], own = .93 + .12 * rnd(), col = f => tone.map(v => v * f * own);
    for (const s of [1, -1]) { const w = s * thick / 2, la = a.lo(w) - .4, lb = b.lo(w) - .4, P4 = [at(a, w, la), at(b, w, lb), at(b, w, T(b)), at(a, w, T(a))], uv = [[a.d, la], [b.d, lb], [b.d, T(b)], [a.d, T(a)]], cc = [.55, .55, shade(T(b), lb + .4, T(b)) * .9, shade(T(a), la + .4, T(a)) * .9].map(col); if (s > 0) { P4.reverse(); uv.reverse(); cc.reverse(); } face('wall', P4, uv, cc); }
    const e = thick / 2 + (c?.out ?? 0), sec = c ? [[thick / 2, 0], [e, .005], [e, c.h - .012], [e - .012, c.h], [-e + .012, c.h], [-e, c.h - .012], [-e, .005], [-thick / 2, 0]] : [[thick / 2, 0], [-thick / 2, 0]];
    for (let k = 1; k < sec.length; k++) { const [w0, z0] = sec[k - 1], [w1, z1] = sec[k]; face(c ? 'stone' : 'wall', [at(a, w0, T(a) + z0), at(b, w0, T(b) + z0), at(b, w1, T(b) + z1), at(a, w1, T(a) + z1)].reverse(), [[w0 + z0, a.d], [w0 + z0, b.d], [w1 + z1, b.d], [w1 + z1, a.d]].reverse().map(([x, y]) => [y, x]), col(k === 1 || k === 7 ? .5 : k === 4 || !c ? 1 : .9)); }
  }
  if (!ring) for (const [q, w, s] of [[Q[0], ends[0], -1], [Q[N - 1], ends[1], 1]]) {
    const z0 = Math.min(q.lo(thick / 2), q.lo(-thick / 2)) - .4, e = thick / 2 + (c?.out ?? 0), cap = (mat, wide, a, b) => { const P4 = [at(q, wide, a), at(q, -wide, a), at(q, -wide, b), at(q, wide, b)]; if (s > 0) P4.reverse(); face(mat, P4, P4.map(p => [p[0] + p[1], p[2]]), P4.map(p => p[2] === a ? .6 : .9)); };
    if (draw) { cap('wall', thick / 2, z0, T(q)); if (c) cap('stone', e, T(q), q.top); }
    if (w === 'pillar') { const u = [q.n[1] * s, -q.n[0] * s], r = thick / 2 + .08, m = [q.p[0] + u[0] * (r - .02), q.p[1] + u[1] * (r - .02)], block = (r_, a, b, f) => { const K = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [m[0] + (q.n[1] * i + q.n[0] * j) * r_, m[1] + (-q.n[0] * i + q.n[1] * j) * r_]); for (let j = 0; j < 4; j++) { const p = K[j], n = K[(j + 1) % 4], l = gap(p, n); face('stone', [[...p, a], [...n, a], [...n, b], [...p, b]], [[0, a], [l, a], [l, b], [0, b]], [f * .8, f * .8, f, f].map(v => tone.map(t => t * v))); } face('stone', K.map(p => [...p, b]), K, 1); face('stone', K.map(p => [...p, a]).reverse(), K, .5); return K; }; if (draw) { block(r, z0, q.top + .28, .95); block(r + .045, q.top + .28, q.top + .38, 1); } const K = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [m[0] + (q.n[1] * i + q.n[0] * j) * r, m[1] + (-q.n[0] * i + q.n[1] * j) * r]); K.forEach((p, j) => barrier(walls, K[(j + 1) % 4], p, z0, q.top + Math.max(.38, solid))); }
    else if (w !== 'flat' && w !== 'slope') fail(`end '${w}': flat, pillar or slope`); else { const [a, b] = [at(q, thick / 2, 0), at(q, -thick / 2, 0)]; barrier(walls, ...(s > 0 ? [a, b] : [b, a]), z0, q.top + (solid ?? guard(q))); }
  }
  for (let i = 1; i < N; i++) for (const s of [1, -1]) { const a = Q[i - 1], b = Q[i], p = at(a, s * thick / 2, 0), r = at(b, s * thick / 2, 0), z0 = Math.min(a.lo(s * thick / 2), b.lo(s * thick / 2)) - .4; barrier(walls, ...(s > 0 ? [p, r] : [r, p]), z0, Math.max(a.top, b.top) + (solid ?? Math.max(guard(a), guard(b))), thick / 2); }
  return { parts, walls, floors: [] };
}

// ---------------------------------------------------------------- 3. railings
const CORNERS = [[0, 0], [1, 0], [1, 1], [0, 1]];
export const BARS = { step: .125, thick: .016 };      // metres: one bar to the next, its width
/** Railing along [[x, y, z]...], z = the floor it stands on. kind: 'bars', a pattern of patterns.js ('scrolls', 'rings', 'vases', 'crosses'), 'handrail' (posts and two tubes, for stairs), 'double' (two tubes side by side, joined by a bow at each end, one row of posts: the usual one in the middle of Lisbon's public stairs), 'parapet' (stone, a terrace() 1 m high). every: metres between posts.
 *  Thin bars are real iron up to about 10 m and a see-through picture with the same share of iron beyond: 'bar' and 'veil' or 'lace_<pattern>' change over in the shader of stairs.js. solid: false when a wall stands there already. feet(x, y, z): height of the stone under a post, where a thin coping or step would show a post that goes 20 cm down. copies: where rounds of a pattern stand, as solid iron: { pattern, o: start, x: along one round, h: its height }. */
export function railing(o) {
  const { kind = 'bars', h = kind === 'handrail' || kind === 'double' ? .92 : 1.02, every = kind === 'handrail' ? 1.5 : kind === 'double' ? 1.8 : PATTERNS[kind]?.posts ?? 2.4, light = false, solid = true, draw = true } = o; if (kind === 'parapet') return terrace({ thick: .28, coping: { h: .12, out: .04 }, foot: (x, y, z) => z, ...o, h }); const pattern = PATTERNS[kind]; if (!pattern && kind !== 'bars' && kind !== 'handrail' && kind !== 'double') fail(`railing '${kind}': bars, ${Object.keys(PATTERNS).join(', ')}, handrail, double or parapet`);
  const { parts, face } = bag(), walls = [], copies = [], P = o.line.filter((p, i, a) => !i || gap(p, a[i - 1]) > .02); if (P.length < 2 || P.some(p => !Number.isFinite(p[2]))) fail('a railing needs two points with heights');
  const tube = (mat, a, b, w, t = w) => {      // four-sided, closed at the ends
    const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], l = Math.hypot(...d), f = Math.hypot(d[0], d[1]), s = f > 1e-6 ? [-d[1] / f, d[0] / f, 0] : [side[0], side[1], 0], u = [(d[1] * s[2] - d[2] * s[1]) / l, (d[2] * s[0] - d[0] * s[2]) / l, (d[0] * s[1] - d[1] * s[0]) / l], K = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [0, 1, 2].map(c => s[c] * i * w / 2 + u[c] * j * t / 2)), put = (p, k) => [0, 1, 2].map(c => p[c] + k[c]);
    for (let i = 0; i < 4; i++) { const m = K[i], n = K[(i + 1) % 4]; face(mat, [put(a, m), put(a, n), put(b, n), put(b, m)], [[0, 0], [w, 0], [w, l], [0, l]]); } if (mat !== 'bar') { face(mat, [...K].reverse().map(k => put(a, k)), CORNERS); face(mat, K.map(k => put(b, k)), CORNERS); }
  };
  let side = [1, 0]; const post = p => tube('iron', [p[0], p[1], o.feet ? Math.min(p[2], o.feet(...p)) - .04 : p[2] - .2], [p[0], p[1], p[2] + h], kind === 'handrail' ? .036 : .045);
  for (let i = 1; i < P.length; i++) {
    const a = P[i - 1], b = P[i], l = gap(a, b), step = pattern?.w ?? BARS.step, per = pattern && every < Infinity ? Math.max(1, Math.round(every / step)) : 0, n = Math.max(1, Math.round(l / every)), m = per && l > every * .7 ? n * per : Math.max(1, Math.round(l / step)), at = (t, z = 0) => [...mix(a, b, t), lerp(a[2], b[2], t) + z]; side = [-(b[1] - a[1]) / l, (b[0] - a[0]) / l];
    if (solid) { const c = Math.max(1, Math.round(l / 1.5)); for (let k = 0; k < c; k++) { const p = at(k / c), q = at((k + 1) / c), z0 = Math.min(p[2], q[2]) - .2, z1 = Math.max(p[2], q[2]) + h; barrier(walls, p, q, z0, z1, .1); barrier(walls, q, p, z0, z1, .1); } }
    if (!draw) continue; if (kind === 'double') {      // Calcada do Duque photos 8, 23, 26
      const w = .085, out = [(b[0] - a[0]) / l, (b[1] - a[1]) / l], off = (p, s, e = 0) => [p[0] + side[0] * w * s + out[0] * e, p[1] + side[1] * w * s + out[1] * e, p[2]]; for (const s of [1, -1]) tube('iron', off(at(0, h), s), off(at(1, h), s), .042);
      for (const [p, e, end] of [[at(0, h), -1, i === 1], [at(1, h), 1, i === P.length - 1]]) if (end && !light) { const A = [off(p, 1), off(p, .72, .06 * e), off(p, 0, .09 * e), off(p, -.72, .06 * e), off(p, -1)]; for (let j = 1; j < 5; j++) tube('iron', A[j - 1], A[j], .042); }
      for (let k = i > 1 ? 1 : 0; k <= n; k++) { const p = at(k / n); tube('iron', [p[0], p[1], p[2] - .2], [p[0], p[1], p[2] + h - .09], .042); if (!light) for (const s of [1, -1]) tube('iron', [p[0], p[1], p[2] + h - .1], off([p[0], p[1], p[2] + h - .01], s), .026); } continue; }
    for (let k = i > 1 ? 1 : 0; k <= n; k++) post(at(k / n)); tube('iron', at(0, h), at(1, h), kind === 'handrail' ? .042 : .055, kind === 'handrail' ? .042 : .022);
    if (kind === 'handrail') { if (!light) tube('iron', at(0, h * .5), at(1, h * .5), .028); continue; }
    tube('iron', at(0, .10), at(1, .10), .034, .016);
    const lo = .10; face(pattern ? 'lace_' + kind : 'veil', [at(0, lo), at(1, lo), at(1, h), at(0, h)], [[0, 0], [m, 0], [m, 1], [0, 1]]);      // seen from both sides, one bar in the middle of each round of the picture
    if (!light) for (let k = 0; k < m; k++) if (pattern) copies.push({ pattern: kind, o: at((k + .5) / m, lo), x: [(b[0] - a[0]) / m, (b[1] - a[1]) / m, (b[2] - a[2]) / m], h: h - lo }); else tube('bar', at((k + .5) / m, lo), at((k + .5) / m, h), BARS.thick);
  }
  return { parts, walls, floors: [], copies };
}

/** Round stone pier [x, y, z] for a lamp (Arte Antiga photos 574, 586): moulded foot, shaft that tapers, cap; the lamp stands on z + h. r: shaft at the bottom. square: [dx, dy] = plain square post with a cap along that direction, r = half its width. */
export function pier(p, { h = 1.2, r = .25, square, sides = square ? 4 : 16, tone = [1, 1, 1], draw = true } = {}) {
  const { parts, face } = bag(), walls = [], a0 = square ? Math.atan2(square[1], square[0]) + Math.PI / 4 : 0, R = square ? [[r, -.3], [r, h - .17], [r * 1.16, h - .15], [r * 1.16, h - .02], [r * 1.10, h]].map(([a, z]) => [a * Math.SQRT2, z]) : [[r * 1.42, -.3], [r * 1.42, .13], [r * 1.34, .16], [r * 1.34, .20], [r * 1.12, .27], [r * 1.04, .30], [r, .32], [r * .88, h - .15], [r * .98, h - .13], [r * .98, h - .11], [r * 1.14, h - .08], [r * 1.14, h - .02], [r * 1.06, h]], q = (i, [a, z]) => [p[0] + a * Math.cos(a0 + i * 2 * Math.PI / sides), p[1] + a * Math.sin(a0 + i * 2 * Math.PI / sides), p[2] + z];
  if (draw) { for (let k = 1; k < R.length; k++) for (let i = 0; i < sides; i++) { const u = v => v * 2 * Math.PI / sides * r, f = Math.min(1, .7 + .3 * Math.max(0, R[k][1]) / .3); face('stone', [q(i, R[k - 1]), q(i + 1, R[k - 1]), q(i + 1, R[k]), q(i, R[k])], [[u(i), R[k - 1][1]], [u(i + 1), R[k - 1][1]], [u(i + 1), R[k][1]], [u(i), R[k][1]]], tone.map(t => t * f)); } const T = Array.from({ length: sides }, (_, i) => q(i, R.at(-1))); face('stone', T, T, tone); }
  for (let i = 0; i < 8; i++) barrier(walls, q((i + 1) * sides / 8, [r * 1.2, 0]), q(i * sides / 8, [r * 1.2, 0]), p[2] - .3, p[2] + h, .1);
  return { parts, walls, floors: [], copies: [] };
}

// ---------------------------------------------------------------- walking
/** Height of the stairs at a point: an even slope from line to line, so that the eye glides instead of jumping. { z, sx, sy, kind } or null. */
export function walker(floors) {
  const G = floors.map(f => { const o = [f.ar, f.br, f.bl, f.al], u = gap(f.al, f.ar), v = gap(f.bl, f.br), na = [(f.al[1] - f.ar[1]) / u, (f.ar[0] - f.al[0]) / u], nb = [(f.bl[1] - f.br[1]) / v, (f.br[0] - f.bl[0]) / v]; return { f, o, na, nb, x0: Math.min(...o.map(p => p[0])), x1: Math.max(...o.map(p => p[0])), y0: Math.min(...o.map(p => p[1])), y1: Math.max(...o.map(p => p[1])) }; }), E = .02;
  return (x, y, top = Infinity) => {
    let best = null; for (const { f, o, na, nb, x0, x1, y0, y1 } of G) {
      if (x < x0 - E || x > x1 + E || y < y0 - E || y > y1 + E) continue; if (!o.every((p, i) => { const q = o[(i + 1) % 4], l = gap(p, q) || 1; return ((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) / l > -E; })) continue;
      const s = Math.sign((f.br[0] - f.ar[0]) * na[0] + (f.br[1] - f.ar[1]) * na[1]) || 1, da = Math.max(0, s * ((x - f.ar[0]) * na[0] + (y - f.ar[1]) * na[1])), db = Math.max(0, -s * ((x - f.br[0]) * nb[0] + (y - f.br[1]) * nb[1])), t = da / (da + db || 1), z = lerp(f.z0, f.z1, t); if (z > top || best && best.z >= z) continue;
      const slope = (f.z1 - f.z0) / (da + db || 1); best = { z, sx: s * na[0] * slope, sy: s * na[1] * slope, kind: 'calcada' };
    } return best; };
}
/** Every copy of a pattern written out as solid iron in parts.bar: for Blender and for drawings. The browser draws them as copies. */
export function written(s) {
  const out = join(s), made = {}; out.copies = []; const bar = out.parts.bar ??= { pos: [], nor: [], uv: [], col: [], idx: [] };
  for (const { pattern, o, x, h } of s.copies ?? []) { const p = PATTERNS[pattern], m = made[pattern] ??= iron(pattern), l = Math.hypot(x[0], x[1]), e = [x[0] / l, x[1] / l], k = bar.pos.length / 3; for (let i = 0; i < m.pos.length; i += 3) { const u = m.pos[i] / p.w, d = m.pos[i + 2]; bar.pos.push(o[0] + x[0] * u + e[1] * d, o[1] + x[1] * u - e[0] * d, o[2] + x[2] * u + m.pos[i + 1] / p.h * h); const [a, b, c] = m.nor.slice(i, i + 3); bar.nor.push(e[0] * a + e[1] * c, e[1] * a - e[0] * c, b); bar.uv.push(0, 0); bar.col.push(1, 1, 1); } for (const i of m.idx) bar.idx.push(i + k); }
  if (!bar.idx.length) delete out.parts.bar; return out;
}
/** Loose pieces [[x,y,z],[x,y,z]], in any order or direction -> long lines with only the points that matter (`loose` metres), for railing and terrace. Ends closer than `near` are one point, also over a `jump` in height. Along steps: loose .17 draws the line through their corners. */
export function lines(pieces, { near = .12, loose = .03, jump = .3 } = {}) {
  const left = pieces.filter(([a, b]) => Math.hypot(a[0] - b[0], a[1] - b[1]) > .02).map(p => [...p]), is = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]) < near && Math.abs(a[2] - b[2]) < jump, out = [];
  while (left.length) { const L = left.pop(); for (const front of [false, true]) for (;;) { const e = front ? L[0] : L.at(-1), k = left.findIndex(([a, b]) => is(a, e) || is(b, e)); if (k < 0) break; const [a, b] = left.splice(k, 1)[0], n = is(a, e) ? b : a; if (front) L.unshift(n); else L.push(n); } out.push(L); }
  const thin = L => { if (L.length < 3) return L; const a = L[0], b = L.at(-1), u = b.map((v, i) => v - a[i]), q = u[0] * u[0] + u[1] * u[1]; let far = q < near * near ? Infinity : loose, at = q < near * near ? L.length >> 1 : 0; if (!at) for (let i = 1; i < L.length - 1; i++) { const t = Math.max(0, Math.min(1, ((L[i][0] - a[0]) * u[0] + (L[i][1] - a[1]) * u[1]) / q)), d = Math.hypot(...L[i].map((v, k) => v - a[k] - t * u[k])); if (d > far) { far = d; at = i; } } return at ? [...thin(L.slice(0, at + 1)).slice(0, -1), ...thin(L.slice(at))] : [a, b]; };
  return out.map(thin);
}
/** Stations for flight() from a lane measured by lane.py: { line, step, z, left, right }, one height and the room on both sides every `step` metres. part: [from, to] in metres along the line, wide: most room on one side; other words as in along(). */
export function lane({ line, step, z, left, right }, { part, wide = Infinity, ...opts } = {}) {
  const S = [0]; line.forEach((p, i) => i && S.push(S[i - 1] + gap(line[i - 1], p))); const at = (list, d) => { const k = Math.max(0, Math.min(list.length - 1.001, d / step)), i = Math.floor(k); return lerp(list[i], list[i + 1], k - i); };
  const where = (x, y) => { let best = Infinity, d = 0; for (let i = 1; i < line.length; i++) { const a = line[i - 1], b = line[i], l = S[i] - S[i - 1], t = Math.max(0, Math.min(1, ((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / l / l)), e = Math.hypot(x - lerp(a[0], b[0], t), y - lerp(a[1], b[1], t)); if (e < best) { best = e; d = S[i - 1] + t * l; } } return d; };
  const [d0, d1] = part ?? [0, S.at(-1)], pt = d => { let i = 1; while (i < S.length - 1 && S[i] < d) i++; return mix(line[i - 1], line[i], (d - S[i - 1]) / (S[i] - S[i - 1])); }, on = part ? [pt(d0), ...line.filter((_, i) => S[i] > d0 + .1 && S[i] < d1 - .1), pt(d1)] : line;
  return along(on, d => [Math.min(wide, at(left, d0 + d)), Math.min(wide, at(right, d0 + d))], (x, y) => at(z, where(x, y)), opts);
}
/** Retaining wall from an edge measured by edge.py: { line, top, foot, high } -> terrace() along it. Ends lower than `least` metres are left out, there the ground runs up by itself. above: how far the coping stands over the upper ground. lean: metres the wall is moved onto the upper ground (below 0: onto the lower), where every centimetre of the lane counts. Other words as in terrace(). */
export function edge({ line, top, foot, high }, { least = .45, above = .12, lean = 0, ...rest } = {}) {
  const tall = top.map((t, i) => t - foot[i] >= least), a = tall.indexOf(true), b = tall.lastIndexOf(true); if (a < 0 || b - a < 1) fail('nowhere high enough for a wall'); const L = line.slice(a, b + 1), F = foot.slice(a, b + 1);
  const low = (x, y) => { let best = Infinity, z = F[0]; for (let i = 1; i < L.length; i++) { const p = L[i - 1], q = L[i], l = gap(p, q) || 1, t = Math.max(0, Math.min(1, ((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / l / l)), e = Math.hypot(x - lerp(p[0], q[0], t), y - lerp(p[1], q[1], t)); if (e < best) { best = e; z = lerp(F[i - 1], F[i], t); } } return z; };
  const to = (high === 'l' ? 1 : -1) * lean, M = L.map((p, i) => { const q = L[Math.max(0, i - 1)], r = L[Math.min(L.length - 1, i + 1)], l = gap(q, r) || 1; return [p[0] - (r[1] - q[1]) / l * to, p[1] + (r[0] - q[0]) / l * to]; });
  return terrace({ solid: .9, seed: 3, ...rest, line: M.map((p, i) => [...p, top[a + i]]), h: above, foot: low });
}
