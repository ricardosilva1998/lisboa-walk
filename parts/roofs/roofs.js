// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// One roof tool for every house of the city: any outline from the map, tiles, eaves, party walls, dormers, chimneys. How to use it: NOTES.md.
//   addRoofs(scene, list, { defines })   one mesh for near, one for far
//   build(list, far)                     the geometry alone (runs in Node: roofs.check.mjs)
// Shape: every free side of the outline carries one sloping plane (two for a mansard) and a roof is the lowest of them. An outline with inner corners is covered by overlapping convex
// pieces, and the highest piece wins: that gives the valleys. The same rule as far/houses.py, so both have the same ridge.
// Map coordinates (x, y, z up) everywhere; only push() turns them into three.js (x, z, -y).
import * as THREE from 'three';

const TILE = 1, METAL = 2, EDGE = 3, RIDGE = 4, PLAIN = 0, GLASS = 5, SOOT = 6;      // what the material draws
export const REDS = 'ad6a4c b4775a a2624a b98468 9a5d48 8a5342 a87258 94694f a55c43 9d7a66'.split(' ');      // tiles from new orange to old brown: the first ones of far/tiles.js, so that near and far agree
const OVER = .5, PARTY = .2, RAISE = .28;      // metres: eave in front of the wall, half a party wall, its height above the tiles
const BAKED = new THREE.Color(.78, .68, .60);      // sky light and the film curve turn a sunlit red to pink: deeper and warmer than the colour asked for
const WHITE = 'd9d4c8', STONE = 'c9c1b0', LIME = 'cfc8b8', ZINC = '7d868b', LIMES = ['e4dfd2', 'dcd6c6', 'e2d8bd', 'd8d3c8', 'e6ddc6', 'cfc9bb', 'dfcfae'];      // party walls: whitewash, cream, pale yellow

// ---------- convex polygons whose corners carry a tag for the edge that starts there: [x, y, tag]
const area = P => P.reduce((s, p, i) => { const q = P[(i + 1) % P.length]; return s + p[0] * q[1] - q[0] * p[1]; }, 0) / 2;
function cut(P, [a, b, c], tag) {      // what lies on a x + b y + c >= 0; the new edge gets the tag
  const out = [];
  P.forEach((p, i) => {
    const q = P[(i + 1) % P.length], u = a * p[0] + b * p[1] + c, v = a * q[0] + b * q[1] + c;
    if (u >= 0) out.push(p);
    if (u >= 0 !== v >= 0) { const t = u / (u - v); out.push([p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, u >= 0 ? tag : p[2]]); }
  });
  return out.length > 2 && area(out) > 1e-5 ? out : null;
}
const minus = (f, g) => f.map((v, i) => v - g[i]), neg = f => f.map(v => -v), at = (f, x, y) => f[0] * x + f[1] * y + f[2];

function split(P, f, tag) {      // like cut(), for outlines with inner corners: gives every part on that side
  const n = P.length, d = P.map(p => { const v = at(f, p[0], p[1]); return Math.abs(v) < 1e-6 ? 0 : v; }), chains = [];
  if (d.every(v => v >= 0)) return [P];
  if (d.every(v => v <= 0)) return [];
  const start = d.findIndex((v, i) => v < 0 && d[(i + 1) % n] >= 0), where = p => -f[1] * p[0] + f[0] * p[1], ends = [];
  let chain = null;
  for (let k = 0; k < n; k++) {
    const i = (start + k) % n, j = (i + 1) % n, p = P[i], q = P[j], t = d[i] / (d[i] - d[j]), m = [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t];
    if (d[i] < 0 && d[j] >= 0) { chain = d[j] > 0 ? [[...m, p[2]]] : []; ends.push([where(d[j] > 0 ? m : q), chains.length, 0]); }
    if (d[j] >= 0) chain.push(q.slice());
    if (d[i] >= 0 && d[j] < 0) { if (d[i] > 0) chain.push([...m, tag]); else chain.at(-1)[2] = tag; ends.push([where(d[i] > 0 ? m : p), chains.length, 1]); chains.push(chain); }
  }
  ends.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const mate = new Map(); for (let i = 0; i + 1 < ends.length; i += 2) { mate.set(ends[i].slice(1).join(), ends[i + 1]); mate.set(ends[i + 1].slice(1).join(), ends[i]); }
  const out = [], done = new Set();
  for (let c = 0; c < chains.length; c++) { if (done.has(c)) continue; const part = []; for (let k = c; k !== undefined && !done.has(k);) { done.add(k); part.push(...chains[k]); k = mate.get(k + ',1')?.[1]; } if (part.length > 2 && area(part) > .01) out.push(part); }
  return out;
}
const line = (p, q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]), a = -(q[1] - p[1]) / l, b = (q[0] - p[0]) / l; return [a, b, -a * p[0] - b * p[1]]; };      // metres to the left of p to q
function pieces(P, seen = new Set()) {      // convex parts that overlap and cover the outline: at an inner corner the lines of both its walls are drawn on through the house
  const key = P.map(p => p[0].toFixed(3) + ' ' + p[1].toFixed(3)).sort().join(); if (seen.has(key)) return []; seen.add(key);
  const n = P.length, inner = P.map((p, k) => k).filter(k => at(line(P[(k + n - 1) % n], P[k]), ...P[(k + 1) % n]) < -1e-4); if (!inner.length) return [P];
  const both = k => { const o = P[(k + n - 1) % n], A = line(o, P[k]), B = line(P[k], P[(k + 1) % n]); return { rest: split(P, neg(A), 0).some(R => split(R, neg(B), 0).length), parts: [...split(P, A, o[2]), ...split(P, B, P[k][2])] }; };
  const all = inner.map(both), one = all.find(q => !q.rest); return (one ? one.parts : all.flatMap(q => q.parts)).flatMap(R => pieces(R, seen));      // a corner that leaves a third part over (a U) needs the other corners too
}
const within = (P, x, y, e) => P.every((p, i) => at(line(p, P[(i + 1) % P.length]), x, y) > -e);

// ---------- the shape of one roof
// r: { ring [[x, y] ...] anticlockwise, sides 'e...' one letter each, z wall top, pitch, top, mansard [rise, run] }
//   e eave   b slope without an eave, our wall down to the ground (back wall, gutter)   n slope without an eave or a wall (a built front with a parapet stands there)   w parapet, the slope behind it   p party wall   g gable that stands free
export function tidy(r) {      // anticlockwise, no double corners, neighbours in one line made one side; r.dorm keeps its side
  let R = r.ring.map((p, i) => [p[0], p[1], r.sides?.[i] ?? 'e', i]); if (area(R) < 0) R = R.map((p, i) => { const q = R[(i + R.length - 1) % R.length]; return [p[0], p[1], q[2], q[3]]; }).reverse();
  R = R.filter((p, i) => { const q = R[(i + 1) % R.length]; return Math.hypot(p[0] - q[0], p[1] - q[1]) > .05; });
  for (let i = 0; i < R.length && R.length > 3;) { const o = R[(i + R.length - 1) % R.length], q = R[(i + 1) % R.length]; if (o[2] === R[i][2] && Math.abs(at(line(o, q), R[i][0], R[i][1])) < .02) R.splice(i, 1); else i++; }
  return R;
}
const bends = l => l.filter((p, i) => { const a = l[i - 1], b = l[i + 1]; if (!a || !b) return true; const k = Math.hypot(p[0] - a[0], p.length > 2 ? p[1] - a[1] : 0) / (Math.hypot(b[0] - a[0], p.length > 2 ? b[1] - a[1] : 0) || 1), z = p.length - 1; return Math.abs(a[z] + (b[z] - a[z]) * k - p[z]) > .002; });      // drops the points in the middle of a straight line, height last
export function shape(r) {
  const R = tidy(r), pitch = r.pitch ?? .45, lift = r.lift ?? (r.mansard ? .1 : pitch * OVER + .1), z = r.z + lift, planes = [], sides = R.map((p, i) => { const q = R[(i + 1) % R.length], f = line(p, q); return { i, was: p[3], kind: p[2], a: p, b: q, L: Math.hypot(q[0] - p[0], q[1] - p[1]), n: [f[0], f[1]], t: [f[1], -f[0]], f }; });
  const add = (side, s, z0, kind) => planes.push({ side, s, kind, f: [side.f[0] * s, side.f[1] * s, side.f[2] * s + z0] }) - 1;
  for (const s of sides) if (/[ebwn]/.test(s.kind)) { const steep = r.mansard; s.own = steep ? [add(s, r.mansard[0] / r.mansard[1], z, r.metal === false ? TILE : METAL), add(s, pitch, z + r.mansard[0] - pitch * r.mansard[1], r.metal === 'all' ? METAL : TILE)] : [add(s, pitch, z, r.metal ? METAL : TILE)]; }
  const lid = r.top || !planes.length ? planes.push({ side: null, s: 0, kind: PLAIN, f: [0, 0, z + (r.top ?? 0)] }) - 1 : -1;
  let parts = pieces(R.map((p, i) => [p[0], p[1], i])); parts = parts.filter((P, k) => !parts.some((Q, m) => m !== k && P.every(p => within(Q, p[0], p[1], 1e-4)) && (m < k || !Q.every(p => within(P, p[0], p[1], 1e-4)))));
  const cover = parts.map(P => { const mine = new Set(P.flatMap(p => sides[p[2]].own ?? [])); if (lid >= 0) mine.add(lid); if (!mine.size) sides.forEach(s => s.own?.forEach(k => mine.add(k))); return { P, mine: [...mine], edges: P.map((p, i) => line(p, P[(i + 1) % P.length])) }; });
  const faces = [], walls = [];
  cover.forEach(({ P, mine }, k) => {
    for (const i of mine) {
      let F = P.map(p => [p[0], p[1], 'rim']); for (const j of mine) if (F && j !== i) { const g = minus(planes[j].f, planes[i].f); F = Math.hypot(g[0], g[1]) < 1e-9 ? (g[2] > 0 || g[2] === 0 && i < j ? F : null) : cut(F, [g[0], g[1], g[2] + (i < j ? 1e-9 : 0)], j); }
      let left = F ? [F] : [];
      cover.forEach((m, q) => { if (q === k) return; const e = q < k ? 1e-7 : -1e-7, inner = [...m.edges.map(f => [f[0], f[1], f[2] + e]), ...m.mine.map(j => minus(planes[j].f, planes[i].f)).map(f => [f[0], f[1], f[2] + e])];      // where the other piece is higher
        left = left.flatMap(G => { const keep = []; for (const f of inner) { if (!G) break; if (Math.hypot(f[0], f[1]) < 1e-9) { if (f[2] < 0) { keep.push(G); G = null; } continue; } const out = cut(G, neg(f), 'join'); if (out) keep.push(out); G = cut(G, f, 'join'); } return keep; }); });
      for (const G of left) faces.push({ plane: i, P: G.map(p => [p[0], p[1], at(planes[i].f, p[0], p[1]), p[2]]) });
    }
  });
  const inwards = (s, p, q) => { const t = ((p[0] + q[0]) / 2 - s.a[0]) * s.t[0] + ((p[1] + q[1]) / 2 - s.a[1]) * s.t[1]; return t > 0 && t < s.L; };
  // the edge of the roof along each side: [metres along it, height] from corner to corner. Asked from the faces that touch it
  for (const s of sides) { const pts = []; for (const { P } of faces) P.forEach((p, i) => { const q = P[(i + 1) % P.length]; if (Math.abs(at(s.f, p[0], p[1])) < 2e-4 && Math.abs(at(s.f, q[0], q[1])) < 2e-4 && inwards(s, p, q)) for (const c of [p, q]) { const t = (c[0] - s.a[0]) * s.t[0] + (c[1] - s.a[1]) * s.t[1]; if (t > -.001 && t < s.L + .001) pts.push([t, c[2]]); } }); s.edge = pts.sort((a, b) => a[0] - b[0]).filter((p, i, l) => !i || p[0] - l[i - 1][0] > 1e-3 || Math.abs(p[1] - l[i - 1][1]) > 1e-3); }
  // inside an outline with party walls one piece can end higher than its neighbour: a wall closes the step
  cover.forEach(({ P, mine }) => P.forEach((p, i) => { const s = sides[p[2]], q = P[(i + 1) % P.length]; if (s.own) return; const mid = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], t = c => (c[0] - s.a[0]) * s.t[0] + (c[1] - s.a[1]) * s.t[1]; if (t(mid) > 0 && t(mid) < s.L) return;
    const h = (x, y) => Math.min(...mine.map(j => at(planes[j].f, x, y))), n = 8; walls.push(bends(Array.from({ length: n + 1 }, (_, k) => { const x = p[0] + (q[0] - p[0]) * k / n, y = p[1] + (q[1] - p[1]) * k / n; return [x, y, h(x, y)]; }))); }));
  return { R, sides, planes, faces, walls, z, pitch, height: (x, y) => { let best = -Infinity; for (const c of cover) { if (c.edges.some(f => f[0] * x + f[1] * y + f[2] < -1e-6)) continue; let h = Infinity; for (const j of c.mine) { const f = planes[j].f, v = f[0] * x + f[1] * y + f[2]; if (v < h) h = v; } if (h > best) best = h; } return best; } };
}

// ---------- triangles
class Sheet {
  constructor(room = 4096) { this.n = 0; this.a = Array.from({ length: 4 }, () => new Float32Array(3 * room)); }      // position, normal, colour, roof; typed from the start, so that the end costs no conversion
  grow() { this.a = this.a.map(o => { const b = new Float32Array(2 * o.length); b.set(o); return b; }); }
  face(pts, out, kind, colour, v, seed = 0) {      // a flat polygon, turned to look towards out; v: what the material counts along (metres up the slope, along a ridge)
    let n = [0, 0, 0]; pts.forEach((p, i) => { const q = pts[(i + 1) % pts.length]; n[0] += (p[1] - q[1]) * (p[2] + q[2]); n[1] += (p[2] - q[2]) * (p[0] + q[0]); n[2] += (p[0] - q[0]) * (p[1] + q[1]); });
    const l = Math.hypot(...n); if (l < 1e-6) return; n = n.map(c => c / l); const back = n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0; if (back) n = n.map(c => -c);
    const c = colour.isColor ? colour : new THREE.Color('#' + colour), w = Array.isArray(v) ? v : pts.map(() => v ?? 0);
    for (let i = 1; i + 1 < pts.length; i++) for (const k of back ? [0, i + 1, i] : [0, i, i + 1]) { const p = pts[k], j = 3 * this.n++; if (j + 3 > this.a[0].length) this.grow(); const [P, N, C, R] = this.a; P[j] = p[0]; P[j + 1] = p[2]; P[j + 2] = -p[1]; N[j] = n[0]; N[j + 1] = n[2]; N[j + 2] = -n[1]; C[j] = c.r; C[j + 1] = c.g; C[j + 2] = c.b; R[j] = kind; R[j + 1] = w[k]; R[j + 2] = seed; }
  }
  box(mid, x, y, z0, z1, colour, kind = PLAIN, tip = 0) {      // x, y: half sides as vectors
    const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [mid[0] + i * x[0] + j * y[0], mid[1] + i * x[1] + j * y[1]]), o = [neg(y), x, y, neg(x)];
    c.forEach((p, i) => { const q = c[(i + 1) % 4]; this.face([[...p, z0], [...q, z0], [...q, z1], [...p, z1]], [...o[i], 0], kind, colour, [z0 - z1, z0 - z1, 0, 0]); });
    this.face(c.map((p, i) => [...p, z1 + (i > 1 ? tip : 0)]), [0, 0, 1], kind, colour);
  }
  done() { const g = new THREE.BufferGeometry(); ['position', 'normal', 'color', 'roof'].forEach((k, i) => g.setAttribute(k, new THREE.BufferAttribute(this.a[i].slice(0, 3 * this.n), 3))); return g; }
}
const shade = (hex, k) => new THREE.Color('#' + hex).multiplyScalar(k);

export function put(S, r, far, M = shape(r)) {
  const { sides, planes, faces, z } = M, seed = r.seed ?? [...String(r.id ?? '')].reduce((a, c) => Math.imul(a, 31) + c.charCodeAt(0) | 0, 7) >>> 0; let dice = seed % 2147483646 + 1; const rnd = () => (dice = dice * 16807 % 2147483647) / 2147483647, own = seed % 97 / 97;
  const red = new THREE.Color('#' + (r.colour ?? REDS[seed % REDS.length])).multiply(BAKED), metal = new THREE.Color('#' + (r.sheet ?? ZINC)), wall = r.wall ?? LIMES[seed % LIMES.length], rim = shade(wall, .97), look = { [TILE]: red, [METAL]: metal, [PLAIN]: new THREE.Color('#a39a8c') };
  for (const { plane, P } of faces) { const p = planes[plane], run = p.side ? Math.hypot(1, p.s) : 1; S.face(P.map(c => c.slice(0, 3)), [0, 0, 1], p.kind, look[p.kind], P.map(c => p.side ? at(p.side.f, c[0], c[1]) * run : 0), own); }

  // ridges and hips: a row of round tiles in lime. Each edge belongs to two faces, the one with the lower number draws it
  if (!far) for (const { plane, P } of faces) P.forEach((p, i) => { const j = p[3]; if (!(j > plane)) return; const q = P[(i + 1) % P.length], a = planes[plane], b = planes[j], d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], l = Math.hypot(...d); if (l < .15) return;
    if (a.side && a.side === b.side) { const n = [-a.side.n[0], -a.side.n[1]]; S.face([[p[0], p[1], p[2] - .12], [q[0], q[1], q[2] - .12], [q[0] + n[0] * .12, q[1] + n[1] * .12, q[2] + .02], [p[0] + n[0] * .12, p[1] + n[1] * .12, p[2] + .02]], [...n, -.2], PLAIN, WHITE); S.face([[p[0] + n[0] * .12, p[1] + n[1] * .12, p[2] + .02], [q[0] + n[0] * .12, q[1] + n[1] * .12, q[2] + .02], [q[0] - n[0] * .1, q[1] - n[1] * .1, q[2] + .08], [p[0] - n[0] * .1, p[1] - n[1] * .1, p[2] + .08]], [0, 0, 1], PLAIN, WHITE); return; }      // the kerb where a mansard changes its slope
    const h = Math.hypot(d[0], d[1]), s = [-d[1] / h, d[0] / h], ring = [[-.13, -.05], [-.075, .075], [.075, .075], [.13, -.05]], on = (c, [w, u]) => [c[0] + s[0] * w, c[1] + s[1] * w, c[2] + u]; for (let k = 0; k < 3; k++) S.face([on(p, ring[k]), on(q, ring[k]), on(q, ring[k + 1]), on(p, ring[k + 1])], [s[0] * (k - 1), s[1] * (k - 1), 1], ...r.metal && (!r.mansard || r.metal === 'all') ? [PLAIN, metal] : [RIDGE, red], [0, l, l, 0], own); });

  // sides
  const n = sides.length, floor = r.foot ?? r.z - .4, out = (s, p, d, h) => [p[0] - s.n[0] * d, p[1] - s.n[1] * d, h];
  const mitre = (s, o, end, d) => {      // corner of the eave d metres in front of the wall: meets the next side's eave, or stops square at a party wall
    const p = end ? s.b : s.a; if (o.kind !== 'e') return [p[0] - s.n[0] * d, p[1] - s.n[1] * d]; const k = 1 + s.n[0] * o.n[0] + s.n[1] * o.n[1]; if (k < .15) return [p[0] - s.n[0] * d, p[1] - s.n[1] * d]; return [p[0] - (s.n[0] + o.n[0]) * d / k, p[1] - (s.n[1] + o.n[1]) * d / k]; };
  sides.forEach((s, i) => {
    const o = sides[(i + n - 1) % n], q = sides[(i + 1) % n], a = s.a, b = s.b, front = [-s.n[0], -s.n[1], 0];
    if (s.kind === 'e') {
      const slope = r.mansard ? 0 : M.pitch, edge = z - slope * OVER, A = mitre(s, o, 0, OVER), B = mitre(s, q, 1, OVER), run = -OVER * Math.hypot(1, slope), kind = r.mansard || r.metal ? PLAIN : TILE, tone = kind === TILE ? red : new THREE.Color('#' + STONE);
      S.face([[a[0], a[1], z], [b[0], b[1], z], [...B, edge], [...A, edge]], [0, 0, 1], kind, tone, [0, 0, run, run], own);
      S.face([[...A, r.z], [...B, r.z], [...B, edge + .035], [...A, edge + .035]], front, kind === TILE && !far ? EDGE : PLAIN, kind === TILE ? red : tone, [0, 0, edge + .035 - r.z, edge + .035 - r.z], own);
      S.face([[a[0], a[1], r.z], [b[0], b[1], r.z], [...B, r.z], [...A, r.z]], [0, 0, -1], PLAIN, shade(wall, .8));
      for (const [side, p, c, e] of [[o, a, A, -1], [q, b, B, 1]]) if (side.kind !== 'e') S.face([[p[0], p[1], r.z], [...c, r.z], [...c, edge], [p[0], p[1], z]], [s.t[0] * e, s.t[1] * e, 0], PLAIN, wall);
    } else if (s.kind === 'b' || s.kind === 'n') { const h = s.kind === 'n' ? r.z - .3 : floor; S.face([[a[0], a[1], h], [b[0], b[1], h], [b[0], b[1], z], [a[0], a[1], z]], front, PLAIN, wall); }
    else if (s.kind === 'w') {      // parapet: outside flush with the wall, inside down to the tiles
      const h = r.z + (r.parapet ?? .9), d = -.28, A = mitre(s, { ...o, kind: o.kind === 'w' ? 'e' : '' }, 0, d), B = mitre(s, { ...q, kind: q.kind === 'w' ? 'e' : '' }, 1, d);
      S.face([[a[0], a[1], r.z], [b[0], b[1], r.z], [b[0], b[1], h], [a[0], a[1], h]], front, PLAIN, r.wall ?? WHITE); S.face([[a[0], a[1], h], [b[0], b[1], h], [...B, h], [...A, h]], [0, 0, 1], PLAIN, STONE); S.face([[...A, r.z], [...B, r.z], [...B, h], [...A, h]], [...s.n, 0], PLAIN, r.wall ?? WHITE);
    } else {      // party wall or free gable: the wall up to the roof's edge, and its top a hand above the tiles
      const up = s.kind === 'p' ? r.raise ?? RAISE : .07, w = s.kind === 'p' ? PARTY : .16, E = bends(s.edge), on = (t, d) => [a[0] + s.t[0] * t + s.n[0] * d, a[1] + s.t[1] * t + s.n[1] * d];
      for (let k = 0; k + 1 < E.length; k++) { const [t0, h0] = E[k], [t1, h1] = E[k + 1]; if (t1 - t0 < 1e-3) continue;
        S.face([[...on(t0, 0), Math.min(floor, h0)], [...on(t1, 0), Math.min(floor, h1)], [...on(t1, 0), h1 + up], [...on(t0, 0), h0 + up]], front, PLAIN, wall, [Math.min(floor, h0) - h0, Math.min(floor, h1) - h1, 0, 0]);
        S.face([[...on(t0, 0), h0 + up], [...on(t1, 0), h1 + up], [...on(t1, w), h1 + up], [...on(t0, w), h0 + up]], [0, 0, 1], PLAIN, s.kind === 'p' ? rim : red);
        S.face([[...on(t0, w), h0 - .25], [...on(t1, w), h1 - .25], [...on(t1, w), h1 + up], [...on(t0, w), h0 + up]], [...s.n, 0], PLAIN, rim); }
      for (const [t, h, e] of E.length ? [[...E[0], -1], [...E.at(-1), 1]] : []) S.face([[...on(t, 0), h - .3], [...on(t, w), h - .3], [...on(t, w), h + up], [...on(t, 0), h + up]], [s.t[0] * e, s.t[1] * e, 0], PLAIN, rim);
    }
  });
  for (const W of M.walls) for (let k = 0; k + 1 < W.length; k++) for (const e of [1, -1]) S.face([[W[k][0], W[k][1], z - .3], [W[k + 1][0], W[k + 1][1], z - .3], W[k + 1], W[k]], [-(W[k + 1][1] - W[k][1]) * e, (W[k + 1][0] - W[k][0]) * e, 0], PLAIN, wall);

  for (const [side, every = 9, reach = 3.6] of far ? [] : r.rack ?? []) {      // open steel canopy without a covering: tapered arms from the wall, three long pipes over them
    const s = sides.find(q => q.was === side); if (!s) throw new Error(`roof ${r.id}: rack on side ${side}, which does not exist`);
    const p = (t, d, h) => [s.a[0] + s.t[0] * t - s.n[0] * d, s.a[1] + s.t[1] * t - s.n[1] * d, h], top = r.z - .05, steel = '8b8d8a', m = Math.max(1, Math.round((s.L - 1) / every));
    for (let i = 0; i <= m; i++) { const t = .5 + (s.L - 1) * i / m, w = .09; for (const e of [-1, 1]) S.face([p(t + e * w, 0, top - .95), p(t + e * w, reach, top - .4), p(t + e * w, reach, top + .1), p(t + e * w, 0, top)], [s.t[0] * e, s.t[1] * e, 0], PLAIN, steel); for (const [d0, h0, d1, h1, o] of [[0, top, reach, top + .1, 1], [0, top - .95, reach, top - .4, -1]]) S.face([p(t - w, d0, h0), p(t + w, d0, h0), p(t + w, d1, h1), p(t - w, d1, h1)], [0, 0, o], PLAIN, steel); S.face([p(t - w, reach, top - .4), p(t + w, reach, top - .4), p(t + w, reach, top + .1), p(t - w, reach, top + .1)], [-s.n[0], -s.n[1], 0], PLAIN, steel); }
    for (const d of [reach * .55, reach * .8, reach - .05]) S.box(p(s.L / 2, d, 0), [s.t[0] * s.L / 2, s.t[1] * s.L / 2], [s.n[0] * .05, s.n[1] * .05], top + .1, top + .2, '6f716e');
  }
  for (const [side, t0, t1, from, plaster] of r.low ?? []) { const s = M.sides.find(q => q.was === side && t0 < q.L) ?? M.sides.find(q => q.was === side); if (!s) continue; const p = (t, h) => [s.a[0] + s.t[0] * t + s.n[0] * .03, s.a[1] + s.t[1] * t + s.n[1] * .03, h]; S.face([p(t0, from), p(t1, from), p(t1, r.z), p(t0, r.z)], [-s.n[0], -s.n[1], 0], PLAIN, shade(plaster, .9)); }      // a front lower than the roof's edge: its wall goes on up to it
  for (const d of r.dorm ?? []) dormer(S, M, r, d, far, red, own);
  const plain = far || r.lean;      // lean: stacks as plain blocks and no aerials, for places with hundreds of roofs
  for (const [x, y, turn = 0, w = 1.1, h = 1.2, head = w > 1.2 ? 'tiles' : 'pots', deep = .54] of r.chimney ?? chimneys(M, rnd)) {      // broad plastered blocks, black from smoke. head: 'tiles' a little tiled roof, 'slab' a stone slab over dark openings, 'pots'
    const c = Math.cos(turn), k = Math.sin(turn), top = M.height(x, y) + h, u = [c * w / 2, k * w / 2], v = [-k * deep / 2, c * deep / 2], by = (q, m) => q.map(e => e * m), wide = (q, m) => by(q, 1 + m / Math.hypot(...q)); if (!Number.isFinite(top)) continue; const lime = shade(WHITE, .66 + .26 * rnd()); S.box([x, y], u, v, top - h - 1.1, top, lime, SOOT);
    if (head === 'tiles') { const U = wide(u, .1), V = wide(v, .13), at4 = (i, e, z) => [x + i * U[0] + e * V[0], y + i * U[1] + e * V[1], z], up = top + .1 + deep * .42; for (const e of [-1, 1]) S.face([at4(-1, e, top + .02), at4(1, e, top + .02), at4(1, 0, up), at4(-1, 0, up)], [e * V[0], e * V[1], 1], TILE, red, [-.6, -.6, 0, 0], own); for (const e of [-1, 1]) S.face([at4(e, -1, top + .02), at4(e, 1, top + .02), at4(e, 0, up)], [e * U[0], e * U[1], 0], SOOT, lime); if (!plain) S.face([at4(-1, -1, top + .02), at4(1, -1, top + .02), at4(1, 1, top + .02), at4(-1, 1, top + .02)], [0, 0, -1], PLAIN, shade(STONE, .4)); continue; }
    if (plain) continue; if (head === 'slab') { S.box([x, y], by(u, .86), by(v, .8), top, top + .24, '171412'); for (const e of [-1, 0, 1]) S.box([x + u[0] * e * .9, y + u[1] * e * .9], u.map(q => q / w * .16), by(v, .94), top, top + .24, lime, SOOT); S.box([x, y], wide(u, .08), wide(v, .08), top + .24, top + .33, shade(STONE, .7), SOOT); continue; }
    S.box([x, y], by(u, 1.12), by(v, 1.25), top, top + .09, shade(STONE, .7), SOOT); const pots = Math.max(1, Math.min(4, Math.round(w / .42))); for (let i = 0; i < pots; i++) { const t = ((i + .5) / pots - .5) * 2, m = [x + u[0] * t, y + u[1] * t]; S.box(m, [c * .09, k * .09], [-k * .09, c * .09], top + .09, top + .38 + .12 * rnd(), shade(REDS[1], .55 + .3 * rnd())); }
  }
  for (const [x, y, w = .8, h = 1.1] of r.light ?? []) {      // a window lying in the slope
    const f = faces.map(q => planes[q.plane]).filter(p => p.side).sort((a, b) => Math.abs(at(a.f, x, y) - M.height(x, y)) - Math.abs(at(b.f, x, y) - M.height(x, y)))[0]; if (!f) continue; const { n: N, t: T } = f.side, k = h / Math.hypot(1, f.s) / 2, c = (i, j, e) => { const X = x + T[0] * i * w / 2 + N[0] * j * k, Y = y + T[1] * i * w / 2 + N[1] * j * k; return [X, Y, at(f.f, X, Y) + e]; };
    const q = (g, e) => [[-g, -g], [g, -g], [g, g], [-g, g]].map(([i, j]) => c(i, j, e)); S.face(q(1, .1), [0, 0, 1], PLAIN, ZINC); S.face(q(.82, .115), [0, 0, 1], GLASS, '1c242b'); for (const [i, j, i2, j2] of [[-1, -1, 1, -1], [1, -1, 1, 1], [1, 1, -1, 1], [-1, 1, -1, -1]]) S.face([c(i, j, -.05), c(i2, j2, -.05), c(i2, j2, .1), c(i, j, .1)], [T[0] * (i + i2) + N[0] * (j + j2), T[1] * (i + i2) + N[1] * (j + j2), 0], PLAIN, shade(ZINC, .8)); }
  for (const [x, y, w, l, turn = 0, h = 1.1] of r.lantern ?? []) {      // glass pyramid on a low kerb
    const c = Math.cos(turn), k = Math.sin(turn), u = [c * w / 2, k * w / 2], v = [-k * l / 2, c * l / 2], z0 = M.height(x, y), foot = z0 + .15, C = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([i, j]) => [x + i * u[0] + j * v[0], y + i * u[1] + j * v[1], foot]); S.box([x, y], u, v, z0 - 1.2, foot, WHITE);
    C.forEach((p, i) => { const q = C[(i + 1) % 4]; S.face([p, q, [x, y, foot + h]], [(p[0] + q[0]) / 2 - x, (p[1] + q[1]) / 2 - y, .5], GLASS, '4c5a60'); }); }
  for (const [x, y, h = 2.2] of plain ? [] : r.aerial ?? []) { const z0 = M.height(x, y), a = 6.28 * rnd(), c = Math.cos(a), k = Math.sin(a); S.box([x, y], [.018, 0], [0, .018], z0 - .2, z0 + h, '6f7072'); S.box([x, y], [c * .5, k * .5], [-k * .012, c * .012], z0 + h - .12, z0 + h - .1, '6f7072'); for (const t of [-.4, -.2, 0, .2, .4]) S.box([x + c * t, y + k * t], [c * .01, k * .01], [-k * (.3 + .2 * t), c * (.3 + .2 * t)], z0 + h - .115, z0 + h - .105, '6f7072'); }
}

function chimneys(M, rnd) {      // stacks grow out of party walls near the ridge, one or two to a wall, no two alike; a house that stands free has one beside its ridge
  const out = [], one = (x, y, turn, room) => { const w = Math.min(room, .8 + 1.9 * rnd() ** 1.5), k = rnd(); out.push([x, y, turn, w, 1 + 1.1 * rnd(), w > 1.1 ? k < .62 ? 'tiles' : 'slab' : k < .6 ? 'pots' : 'slab', .5 + .4 * rnd()]); };
  for (const s of M.sides) if (s.kind === 'p' && s.L > 5 && s.edge.length > 1 && rnd() < .85) { const top = s.edge.reduce((a, b) => b[1] > a[1] ? b : a)[0], way = rnd() < .5 ? -1 : 1, turn = Math.atan2(s.t[1], s.t[0]); for (const e of rnd() < .4 ? [way, -way] : [way]) { const t = top + e * (1.4 + 1.8 * rnd()); if (t > 1.6 && t < s.L - 1.6) one(s.a[0] + s.t[0] * t + s.n[0] * .45, s.a[1] + s.t[1] * t + s.n[1] * .45, turn, 2.7); } }
  if (!out.length && !M.sides.some(s => s.kind === 'p')) { let best = null; for (const { plane, P } of M.faces) if (M.planes[plane].side) for (const p of P) if (!best || p[2] > best.p[2]) best = { p, s: M.planes[plane].side }; if (best && best.p[2] - M.z > 1) one(best.p[0] - best.s.n[0] * 1.1, best.p[1] - best.s.n[1] * 1.1, Math.atan2(best.s.t[1], best.s.t[0]), 1.6); }
  return out;
}

// d: { side (number in r.ring), at metres along it, kind 'gable' 'hip' 'shed', w, h, back metres behind the wall, colour, window [w, h] }
export function seat(M, r, d) {      // the side that carries dormer d and the metres along it. When tidy() joined its side to the one before, it is the same spot on the joined side
  const s = M.sides.find(q => q.was === d.side && d.at <= q.L + .01) ?? M.sides.find(q => q.was === d.side); if (s) return [s, d.at];
  const a = r.ring[d.side], b = r.ring[(d.side + 1) % r.ring.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), p = [0, 1].map(k => a[k] + (b[k] - a[k]) * d.at / l), along = q => (p[0] - q.a[0]) * q.t[0] + (p[1] - q.a[1]) * q.t[1], q = M.sides.find(q => Math.abs(at(q.f, ...p)) < .05 && along(q) > 0 && along(q) < q.L);
  return [q, q && along(q)];
}
function dormer(S, M, r, d, far, red, own) {
  const [s, along] = seat(M, r, d); d = { ...d, at: along }; if (!s?.own) throw new Error(`roof ${r.id}: dormer on side ${d.side}, which carries no slope`);
  const kind = d.kind ?? 'hip', [W, H] = { gable: [1.7, 1.75], hip: [2.3, 2.3], shed: [1.2, 1.0] }[kind], w = (d.w ?? W) / 2, f = d.back ?? (kind === 'shed' ? 1.6 : .35), colour = d.colour ?? WHITE, on = (t, o, z) => [s.a[0] + s.t[0] * (d.at + t) + s.n[0] * o, s.a[1] + s.t[1] * (d.at + t) + s.n[1] * o, z];
  // the roof under the dormer's width, o metres behind the wall, until it falls again: every 10 cm. No dormer rises over its roof: it would run out behind it
  const prof = [], step = .1; for (let o = f; o < 30; o += step) { let g = Infinity; for (const t of [-w - .2, 0, w + .2]) { const q = on(t, o, 0); g = Math.min(g, M.height(q[0], q[1])); } if (prof.length && g < prof.at(-1)) break; prof.push(g); }
  const ridge = prof.at(-1), deep = z => { const k = prof.findIndex(g => g >= z); return k < 1 ? k ? f + step * prof.length : f : f + step * (k - (prof[k] - z) / (prof[k] - prof[k - 1])); };      // how far back it stands as high as z
  const z0 = prof[0], rise = kind === 'shed' ? 0 : (d.rise ?? (kind === 'hip' ? .32 : .55)) * (w + .2), zt = Math.min(z0 + (d.h ?? H), ridge - rise - (kind === 'shed' ? .2 : .1)), h = zt - z0, zr = zt + rise, front = [-s.n[0], -s.n[1], 0]; if (h < .8) return;      // too little roof behind it
  const b0 = deep(zt), b1 = deep(zr) + .05, e = kind === 'shed' ? .06 : .2, eave = kind === 'hip' ? .3 : .16;
  const [gw, gh] = d.window ?? [Math.min(1.05, 2 * w - .5), h - (kind === 'hip' ? .55 : .5)], g0 = z0 + (h - gh) * (kind === 'hip' ? .35 : .5);
  S.face([on(-w, f, z0 - .15), on(w, f, z0 - .15), on(w, f, zt), on(-w, f, zt)], front, PLAIN, colour);
  for (const q of [-1, 1]) S.face([on(q * w, f, z0 - .15), on(q * w, b0, zt - .02), on(q * w, b0, zt), on(q * w, f, zt)], [s.t[0] * q, s.t[1] * q, 0], METAL, shade(colour.isColor ? colour.getHexString() : colour, .92));
  (S.panes ?? S).face([on(-gw / 2, f - .015, g0), on(gw / 2, f - .015, g0), on(gw / 2, f - .015, g0 + gh), on(-gw / 2, f - .015, g0 + gh)], front, GLASS, '20272c');
  if (!far) for (const [a, b, c, k] of [[-gw / 2 - .07, -gw / 2 + .04, 0, gh], [gw / 2 - .04, gw / 2 + .07, 0, gh], [-.045, .045, 0, gh], [-gw / 2, gw / 2, -.06, .05], [-gw / 2, gw / 2, gh - .05, gh + .07], [-gw / 2, gw / 2, gh * .62, gh * .62 + .035], [-gw / 2, gw / 2, gh * .32, gh * .32 + .03]]) S.face([on(a, f - .035, g0 + c), on(b, f - .035, g0 + c), on(b, f - .035, g0 + k), on(a, f - .035, g0 + k)], front, PLAIN, d.sash ?? 'e4e1d8');
  const run = p => Math.hypot(p[0] - s.a[0], p[1] - s.a[1]);
  if (kind === 'shed') { const b = deep(zt + .12); S.face([on(-w - e, f - .12, zt), on(w + e, f - .12, zt), on(w + e, b, zt + .12), on(-w - e, b, zt + .12)], [0, 0, 1], PLAIN, WHITE); S.face([on(-w - e, f - .12, zt - .07), on(w + e, f - .12, zt - .07), on(w + e, f - .12, zt), on(-w - e, f - .12, zt)], front, PLAIN, WHITE); for (const q of [-1, 1]) S.face([on(q * (w + e), f - .12, zt - .07), on(q * (w + e), b, zt + .05), on(q * (w + e), b, zt + .12), on(q * (w + e), f - .12, zt)], [s.t[0] * q, s.t[1] * q, 0], PLAIN, WHITE); return; }
  const low = zt - e * rise / (w + e), F = f - eave, N = kind === 'hip' ? w + e : 0, slope = Math.hypot(w + e, rise), bl = deep(low);
  for (const q of [-1, 1]) { S.face([on(q * (w + e), F, low + .05), on(q * (w + e), bl, low + .05), on(0, b1, zr + .05), on(0, F + N, zr + .05)], [s.t[0] * q, s.t[1] * q, 2], TILE, red, [0, 0, slope, slope], own);
    S.face([on(q * (w + e), F, low - .05), on(q * (w + e), bl, low - .05), on(q * (w + e), bl, low + .075), on(q * (w + e), F, low + .075)], [s.t[0] * q, s.t[1] * q, 0], far ? PLAIN : EDGE, red, [0, 0, .125, .125], own); }
  S.face([on(-w - e, F, low - .05), on(w + e, F, low - .05), on(w + e, bl, low - .05), on(-w - e, bl, low - .05)], [0, 0, -1], PLAIN, shade(LIME, .8));
  if (kind === 'hip') { S.face([on(-w - e, F, low + .05), on(w + e, F, low + .05), on(0, F + N, zr + .05)], [...front.slice(0, 2), 2], TILE, red, [0, 0, Math.hypot(N, rise)], own); S.face([on(-w - e, F, low - .05), on(w + e, F, low - .05), on(w + e, F, low + .075), on(-w - e, F, low + .075)], front, far ? PLAIN : EDGE, red, [0, 0, .125, .125], own); }
  else { S.face([on(-w, f, zt), on(w, f, zt), on(0, f, zr)], front, PLAIN, colour); for (const q of [-1, 1]) { S.face([on(q * (w + e), F, low - .05), on(0, F, zr - .05), on(0, F, zr + .06), on(q * (w + e), F, low + .06)], front, PLAIN, colour); S.face([on(q * (w + e), F, low - .05), on(0, F, zr - .05), on(0, f, zr - .05), on(q * (w + e), f, low - .05)], [0, 0, -1], PLAIN, shade(LIME, .7)); } }
  if (!far) { const tube = (p, q, side) => { for (const [i, j, o] of [[-1, 0, -1], [0, 1, 1]]) { const c = [[-.1, -.03], [0, .07], [.1, -.03]], P = (m, k) => [m[0] + side[0] * c[k][0], m[1] + side[1] * c[k][0], m[2] + c[k][1]]; S.face([P(p, i + 1), P(q, i + 1), P(q, j + 1), P(p, j + 1)], [side[0] * o, side[1] * o, 1], RIDGE, red, [0, Math.hypot(q[0] - p[0], q[1] - p[1]), Math.hypot(q[0] - p[0], q[1] - p[1]), 0], own); } }, tip = on(0, F + N, zr + .05); tube(tip, on(0, b1, zr + .05), s.t); if (N) for (const q of [-1, 1]) tube(on(q * (w + e), F, low + .05), tip, [(s.t[0] + q * s.n[0]) * .707, (s.t[1] + q * s.n[1]) * .707]); }
}

export function build(list, far = false) { const S = new Sheet(); for (const r of list) try { put(S, r, far); } catch (e) { throw new Error(`roof ${r.id}: ${e.message}`, { cause: e }); } return S.done(); }

// ---------- the material: tiles, metal sheet, rims and plaster, all drawn from the position. No picture to load. Whatever is finer than a pixel fades to its mean
const byDefines = new Map();
export function material(defines = {}) {
  const id = JSON.stringify(defines); if (byDefines.has(id)) return byDefines.get(id);
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .92, side: THREE.DoubleSide, name: 'roofs' }); Object.assign(m.defines, defines); byDefines.set(id, m);
  m.customProgramCacheKey = () => 'roofs'; m.onBeforeCompile = s => {
    const swap = (t, a, b) => { if (!t.includes(a)) throw new Error('shader hook missing: ' + a); return t.replace(a, b); };
    s.vertexShader = swap(swap(s.vertexShader, '#include <common>', '#include <common>\nattribute vec3 roof; varying vec3 vRoof, vAt, vUp;'), '#include <begin_vertex>', '#include <begin_vertex>\nvRoof = roof; vAt = (modelMatrix * vec4(position, 1.)).xyz; vUp = normalize(mat3(modelMatrix) * normal);');
    s.fragmentShader = swap(swap(swap(swap(s.fragmentShader, '#include <common>', `#include <common>
varying vec3 vRoof, vAt, vUp; vec3 roofBump = vec3(0.); float roofRough = .92;
float rh(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float rn(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(rh(i), rh(i + vec2(1, 0)), f.x), mix(rh(i + vec2(0, 1)), rh(i + 1.), f.x), f.y); }`),
      '#include <color_fragment>', `#include <color_fragment>
{ int kind = int(vRoof.x + .5); float own = vRoof.z, v = vRoof.y; vec2 way = vUp.xz / max(length(vUp.xz), 1e-4), along = vec2(-way.y, way.x); float u = dot(vAt.xz, along);
  if (kind == 1) {      // canal tiles: ribs 21 cm apart down the slope, a row every 36 cm
    vec2 q = vec2(u / .21, v / .36 + 40.), w = fwidth(q); float fx = 1. - smoothstep(.34, .95, w.x), fy = 1. - smoothstep(.34, .95, w.y), a = 6.2832 * q.x, rib = .5 + .5 * cos(a), row = fract(q.y + .16 * rib * fx);
    vec2 id = vec2(floor(q.x + .5), floor(q.y + .16 * rib * fx)); float h = rh(id + own * 91.), h2 = rh(id * 1.7 + 13.), both = fx * fy;
    float age = .25 + .75 * rh(vec2(own * 41., 3.7)), old = rn(vec2(u * .55, v * .28) + own * 50.), wide = rn(vec2(u, v) * .21 + own * 20.), mend = smoothstep(.70, .76, rn(floor(vec2(q.x / 5., q.y / 3.)) * .83 + own * 70.));      // weather in long patches; a mended patch keeps to whole tiles
    vec3 c = diffuseColor.rgb; c *= mix(1., .80 + .40 * h, both); c *= .80 + .30 * old; c = mix(c, c * vec3(.62, .66, .70), smoothstep(.42, .75, wide) * .7);      // soot and lichen
    float cover = age * (.10 + .62 * smoothstep(.38, .80, rn(vec2(u * .42, v * .24) + own * 83.) * .7 + rn(vec2(u, v) * 1.3 + own * 11.) * .3)), black = step(1. - cover, rh(id * 2.3 + 57.)); c = mix(c, vec3(.060, .052, .048) * (.7 + .8 * h), mix(cover * .62, black * (.45 + .4 * h), both));      // whole tiles gone grey-black, in drifts, more on an old roof
    c *= 1. - .34 * age * smoothstep(.52, .82, rn(vec2(u * 2.1, v * .16) + own * 29.));      // rain has drawn the dirt down the slope
    c = mix(c, c * vec3(1.15, 1.05, .95), mend * .8); c *= 1. - step(.90, h2) * both * (.30 + .35 * h); c = mix(c, vec3(.50, .24, .14), step(h2, .022) * both * .3);      // single tiles: dark ones, few new ones, both close to their neighbours or it looks like confetti
   
    c *= mix(.80 - .06 * age, .42 - .16 * age + (.62 + .16 * age) * smoothstep(.0, .62, rib), fx) * mix(.95, 1. - (.30 + .22 * age) * smoothstep(.80, .97, row), fy);      // the pan lies in shade; a thin shadow under each row, half as strong
    diffuseColor.rgb = c; vec3 T = vec3(along.x, 0., along.y), U = normalize(cross(T, vUp)); roofBump = T * (sin(a) * .62 * fx + (h - .5) * .16 * both) + U * ((row - .5) * .10 * fy);
  } else if (kind == 2) {      // sheet metal with standing seams
    float q = u / .52, w = fwidth(q), f = 1. - smoothstep(.1, .5, w), e = abs(fract(q) - .5); diffuseColor.rgb *= (.86 + .22 * rn(vec2(u * .8, vAt.y * .35) + own * 30.)) * (1. - .35 * f * smoothstep(.44, .47, e)); roofBump = vec3(along.x, 0., along.y) * f * .5 * smoothstep(.43, .5, e) * sign(fract(q) - .5); roofRough = .6;
  } else if (kind == 3) {      // the tiles' ends along the eave: arches, filled with lime
    float q = u / .21, w = fwidth(q), x = (fract(q + .5) - .5) * .21, f = 1. - smoothstep(.3, .8, w), top = vRoof.y, r = length(vec2(x, (top - .02) * .95));
    float arch = .055 + .05 * (.5 + .5 * cos(6.2832 * q)); if (f > .5 && top > arch + .03) discard;
    vec3 c = diffuseColor.rgb * (.78 + .3 * rh(vec2(floor(q + .5), own * 60.))); c = mix(c, vec3(.42, .39, .34), .7 * f * step(r, .062) * step(.0, top)); c = mix(c, diffuseColor.rgb * .25, f * smoothstep(.075, .1, abs(x))); diffuseColor.rgb = mix(diffuseColor.rgb * .62, c, f);
  } else if (kind == 4) {      // ridge tiles, 40 cm each, bedded in lime
    float q = v / .4, w = fwidth(q), f = 1. - smoothstep(.2, .7, w), id = floor(q); diffuseColor.rgb *= (.92 + .28 * (rh(vec2(id, own * 77.)) - .5) * f) * 1.06; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.42, .36, .30), f * (.08 + .26 * rh(vec2(id, own * 31.))) * smoothstep(.40, .47, abs(fract(q) - .5)));
  } else if (kind == 0) {      // plaster: rain runs from the rim down, no round clouds
    float d = rn(vec2(u * .9, vAt.y * .5)) * .6 + rn(vec2(vAt.x + vAt.z, vAt.y * .4) * 2.7) * .4; diffuseColor.rgb *= (.90 + .16 * d) * (1. - (.10 + .34 * exp(v * .45)) * smoothstep(.46, .80, rn(vec2(u * 2.3, vAt.y * .13) + own * 17.) * .7 + d * .3)); }
  else if (kind == 6) {      // chimney plaster: smoke from the top down, rain streaks, bare patches
    float n = rn(vec2(u * 2.6, vAt.y * .7) + own * 9.), run = rn(vec2(u * 7., vAt.y * .5)), g = clamp(exp(v * .9) * .55 + smoothstep(.42, .8, n) * .55 + smoothstep(.5, .85, run) * .35, 0., 1.); diffuseColor.rgb *= mix(vec3(1.), vec3(.20, .20, .205), g * .85); }
  else roofRough = .12;
}`), '#include <roughnessmap_fragment>', 'float roughnessFactor = roofRough;'), '#include <normal_fragment_maps>', '#include <normal_fragment_maps>\nnormal = normalize(normal - (viewMatrix * vec4(roofBump, 0.)).xyz * faceDirection);');
  };
  return m;
}

// ---------- in a place's near.js
// Built in pieces: after BIT milliseconds the next frame gets its turn, so nobody feels it while walking. ready: the far roofs stand; full() resolves when the near ones do
const BIT = 2.5, pause = () => new Promise(r => globalThis.requestAnimationFrame ? requestAnimationFrame(r) : setTimeout(r));
// windows: metres to the houses opposite: the panes of the dormers get curtains and rooms from parts/windows/glass.js, one more draw for the place. shortcut: off by default until somebody has seen it in the page, then write 60 here
export function addRoofs(scene, list, { defines, windows = 0 } = {}) {
  list = list.filter(r => r.ring);      // without a ring: the roof comes with a neighbouring street, the list only names the fronts
  let away = null, near = null, job = 0, gone = false, full = false; const api = { worst: 0, took: 0 };      // milliseconds: the longest piece, all together
  const mesh = async (far, on) => { const S = new Sheet(list.length * (far ? 400 : 800)); if (!far && windows) S.panes = new Sheet(256); let t = performance.now(); const lap = () => { const d = performance.now() - t; api.worst = Math.max(api.worst, d); api.took += d; }; const rest = async () => { lap(); await pause(); t = performance.now(); return on(); }; for (const r of list) { const wide = r.ring.length > 12; if ((wide || performance.now() - t > BIT) && !await rest()) return null; const M = shape(r); if (wide && !await rest()) return null; put(S, r, far, M); } lap(); await pause(); if (!on()) return null; t = performance.now();
    const m = new THREE.Mesh(S.done(), material(defines)); m.name = far ? 'roofs_far' : 'roofs'; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false;
    if (S.panes?.n) { const { glaze } = await import('../windows/glass.js'); if (!on()) { m.geometry.dispose(); return null; } t = performance.now(); const g = new THREE.Mesh(S.panes.done(), new THREE.MeshStandardMaterial({ name: 'roofs_pane' })); g.name = 'roofs_panes'; g.receiveShadow = true; m.add(g); api.panes = glaze(m, { match: /^roofs_pane$/, across: windows, defines: defines ?? {} }); }
    scene.add(m); lap(); return m; };
  const ready = mesh(true, () => !gone).then(m => { away = m; if (m) m.visible = !full; });
  Object.assign(api, {
    ready,
    async full() { const my = ++job; if (!near) { const m = await mesh(false, () => my === job && !gone); if (!m) return; near = m; } full = true; if (away) away.visible = false; },
    light() { job++; full = false; if (near) { scene.remove(near); near.traverse(o => o.geometry?.dispose()); near = null; } if (away) away.visible = true; },
    dispose() { gone = true; api.light(); if (away) { scene.remove(away); away.geometry.dispose(); } },
  });
  return api;
}

// ---------- for a model made in Blender whose roof has the right shape and the wrong tiles: every mesh under root whose material is named like that gets ours. Flat slopes only, not tiles that are modelled
export function retile(root, name, { colour = REDS[0], defines } = {}) {      // colour: one hex, or a list from which each mesh takes one
  let n = 0; root.updateMatrixWorld(true); root.traverse(o => {
    if (!o.isMesh || o.isInstancedMesh || !name.test(o.material.name)) return;
    const from = o.geometry.toNonIndexed().attributes.position, P = from.count, g = new THREE.BufferGeometry(), pos = new Float32Array(3 * P), nor = new Float32Array(3 * P), col = new Float32Array(3 * P), roof = new Float32Array(3 * P), T = [0, 1, 2].map(() => new THREE.Vector3()), N = new THREE.Vector3(), W = new THREE.Vector3(), turn = new THREE.Matrix3().getNormalMatrix(o.matrixWorld).invert(), red = new THREE.Color('#' + (Array.isArray(colour) ? colour[n % colour.length] : colour)).multiply(BAKED);
    for (let i = 0; i < P; i += 3) {
      T.forEach((v, k) => { v.fromBufferAttribute(from, i + k); v.toArray(pos, 3 * (i + k)); v.applyMatrix4(o.matrixWorld); }); N.subVectors(T[1], T[0]).cross(W.subVectors(T[2], T[0])).normalize(); const steep = Math.hypot(N.x, N.z), up = steep > 1e-3 ? new THREE.Vector3(-N.x * N.y, steep * steep, -N.z * N.y).divideScalar(steep) : new THREE.Vector3(1, 0, 0), own = N.clone().applyMatrix3(turn).normalize();
      T.forEach((v, k) => { own.toArray(nor, 3 * (i + k)); red.toArray(col, 3 * (i + k)); roof.set(N.y > .05 ? [TILE, v.dot(up), n * .37 % 1] : [PLAIN, -9, n * .37 % 1], 3 * (i + k)); }); }      // -9: plaster darkens towards its rim at 0, and a height above the sea came out black
    for (const [k, a] of Object.entries({ position: pos, normal: nor, color: col, roof })) g.setAttribute(k, new THREE.BufferAttribute(a, 3)); o.geometry = g; o.material = material(defines); n++; });
  return n;      // how many meshes; 0: no material of that name
}
