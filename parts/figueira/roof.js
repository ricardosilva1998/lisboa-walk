// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the house rows have no option for: roofs, dormers, balusters. One mesh with vertex colours. It takes no sun shadow, so everything under an eave is painted darker here.
//   roofs(houses, defines)    the mesh
//   sashes(houses, rows)      windows of S5's dormers, copies of a piece of dress.js. Once, before rows.full
//   strip(rows)               takes the house tool's chimneys and balcony brackets out of the walls. After every rows.full
// West row: photos 90, 91. North: 61, 92, 93. East: 226. South: 37, 38.
// In a house: o out of the wall, y along it from a, z above its eave
import * as THREE from 'three';
const TILE = '#a85a3c', WEST = '#9b5a40', WHITE = '#d8d3c6', SHADE = '#5a3326', STONE = '#d3ccbc', SLATE = '#667a83', TRIM = '#8298a0', CREAM = '#dcc698', GLASS = '#2c3640';
const BALUSTER = [[.07, 0], [.1, .22], [.045, .55], [.045, .8], [.075, .96]];      // radius, height: fat belly low down
const HIP = [[0, 0, 0], [-.3, .3, .45], [-1.5, 1.5, 2.6], [-5, 5, 4.6], [-11, 0, 0]];      // o, metres in from the end, z above the eave: the mitre of the mansard in city/build.js
const TOP = [[.04, .55], [-.3, 1.15], [-.8, 1.95], [-1.5, 3.0], [-3, 4.15], [-5.2, 5]], BOTTOM = [[.04, 0], [-.3, .3], [-.8, 1.2], [-1.5, 2.45], [-3, 3.3], [-5.2, 4.4]];      // curved fire wall of the west row, side view
const FACE = [[-.28, .02], [-.33, .9], [-.42, 1.9], [-.48, 2.6], [-.5, 2.9]], EDGE = [[-.5, 2.9, .55], [-.24, 2.99, .8], [-.18, 3.08, 1.1], [-.18, 3.2, 1.05], [-.32, 3.27, 1]];      // slate floor of S5: slope (in front of the tool's own attic) and moulding above it
const HOOD = [[-.98, 2.57], [-.88, 2.53], [-.5, 2.6], [-.18, 2.7], [.18, 2.7], [.5, 2.6], [.88, 2.53], [.98, 2.57]];      // y, z of the curved dormer top
const FIRE = [[.05, .75], [-.5, 1.05], [-2.6, 3.0], [-4.2, 4.0], [-5.2, 4.2], [-7.5, 3.2]];      // dark fire wall between E2 and E3, upper edge
const tint = (c, k) => new THREE.Color(c).multiplyScalar(k), slope = o => .55 - (o + .45) * .5165, back = z => -.45 - (z - .55) / .5165;      // the tiled roof of city/build.js: height at o, and o at a height
const frame = h => { const L = Math.hypot(h.b[0] - h.a[0], h.b[1] - h.a[1]); return { L, ux: (h.b[0] - h.a[0]) / L, uy: (h.b[1] - h.a[1]) / L, E: h.base + h.eave }; };

export function roofs(houses, defines) {
  const pos = [], col = [], by = id => houses.find(h => h.id === id); let dice = 7; const rnd = () => (dice = dice * 16807 % 2147483647) / 2147483647;
  const put = (at, colour, v) => { const c = Array.isArray(colour) ? colour.map(q => new THREE.Color(q)) : v.map(() => colour).map((q, i, a) => i ? null : new THREE.Color(q)), k = i => c[i] ?? c[0]; for (let i = 1; i + 1 < v.length; i++) for (const j of [0, i, i + 1]) { pos.push(...at(v[j])); const q = k(j); col.push(q.r, q.g, q.b); } };      // colour: one, or one for each corner
  const fill = (colour, ...v) => put(([x, y, z]) => [x, z, -y], colour, v);      // x, y, z of the map
  const inside = h => { const { L, ux, uy, E } = frame(h), [cl, cr] = h.corner ?? [], face = (colour, ...v) => put(([o, y, z]) => [h.a[0] + ux * y + uy * o, E + z, -(h.a[1] + uy * y - ux * o)], colour, v), lo = o => cl ? -o : 0, hi = o => cr ? L + o : L;
    const box = (c, o0, o1, y0, y1, z0, z1, under = .5) => { face(c, [o1, y0, z0], [o1, y1, z0], [o1, y1, z1], [o1, y0, z1]); for (const y of [y0, y1]) face(tint(c, .85), [o0, y, z0], [o1, y, z0], [o1, y, z1], [o0, y, z1]); face(c, [o0, y0, z1], [o1, y0, z1], [o1, y1, z1], [o0, y1, z1]); face(tint(c, under), [o0, y0, z0], [o1, y0, z0], [o1, y1, z0], [o0, y1, z0]); };
    return { L, E, lo, hi, cl, cr, face, box, along: (colour, o0, z0, o1, z1) => face(colour, [o0, lo(o0), z0], [o0, hi(o0), z0], [o1, hi(o1), z1], [o1, lo(o1), z1]) }; };
  // one hipped roof over a block: A B C D round its edge, AB the front. A little uneven, the rows of tiles are drawn by tiles()
  function hipped(A, B, C, D, z, pitch, colour) {
    const mid = (p, q) => [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], m = mid(A, D), n = mid(B, C), l = Math.hypot(n[0] - m[0], n[1] - m[1]), w = Math.min(l / 2 - .01, (Math.hypot(A[0] - D[0], A[1] - D[1]) + Math.hypot(B[0] - C[0], B[1] - C[1])) / 4), d = [(n[0] - m[0]) / l * w, (n[1] - m[1]) / l * w], R = [m[0] + d[0], m[1] + d[1], z + pitch * w], T = [n[0] - d[0], n[1] - d[1], z + pitch * w], mix = (p, q, t) => p.map((v, i) => v + (q[i] - v) * t);
    for (const [p, q, r, s] of [[A, B, T, R], [B, C, T, T], [C, D, R, T], [D, A, R, R]]) { const P = [p[0], p[1], z], Q = [q[0], q[1], z], cols = Math.round(Math.hypot(P[0] - Q[0], P[1] - Q[1]) / 2.4), rows = Math.round(w / .42); for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const at = (a, b) => mix(mix(P, s, b / rows), mix(Q, r, b / rows), a / cols); fill(tint(colour, .95 + .07 * rnd()), at(j, i), at(j + 1, i), at(j + 1, i + 1), at(j, i + 1)); } }
  }
  function posts(F, y0, y1, o, z, k, sides, colour = STONE) {      // stone balusters from y0 to y1; k: their size
    const n = Math.max(1, Math.round((y1 - y0) / .27)), s = (y1 - y0) / n, a = 2 * Math.PI / sides; for (let j = 0; j < n; j++) for (let q = 0; q + 1 < BALUSTER.length; q++) for (let t = 0; t < sides; t++) F.face(colour, ...[[q, t], [q, t + 1], [q + 1, t + 1], [q + 1, t]].map(([g, i]) => [o + BALUSTER[g][0] * Math.cos(i * a), y0 + (j + .5) * s + BALUSTER[g][0] * Math.sin(i * a), z + k * BALUSTER[g][1]]));
  }
  const pane = (F, o, y, w, z0, z1) => { F.face(WHITE, [o, y - w, z0], [o, y + w, z0], [o, y + w, z1], [o, y - w, z1]); for (const e of [-1, 1]) F.face(GLASS, [o + .015, y + e * .03, z0 + .07], [o + .015, y + e * (w - .06), z0 + .07], [o + .015, y + e * (w - .06), z1 - .07], [o + .015, y + e * .03, z1 - .07]); };

  // ---------- west row (WEST: the house tool's clay after dress.js has darkened it): tiled caps that jut out over the dormers, curved white fire walls, the two hipped ends
  const west = houses.filter(h => /^W\d$/.test(h.id));
  west.forEach((h, p) => {
    const { L, face } = inside(h);
    if (!p) for (let i = 1; i < 4; i++) face(WEST, HIP[0], HIP[i], HIP[i + 1]);
    if (p === west.length - 1) for (let i = 1; i < 4; i++) face(WEST, ...[HIP[0], HIP[i], HIP[i + 1]].map(([o, d, z]) => [o, L - d, z]));
    h.bays.forEach((y, j) => {
      const n = 9 * p + j;
      if (h.dorm.includes(j)) {
        for (const e of [-1, 1]) { const s = v => y + v * e; face(WEST, [-.04, s(1.1), 2.66], [-1.0, y, 3.24], [-2.6, y, 3.24], [-1.7, s(1.1), 2.66]); face(tint(WEST, .8), [-.04, s(1.1), 2.54], [-1.7, s(1.1), 2.54], [-1.7, s(1.1), 2.66], [-.04, s(1.1), 2.66]); face(tint(WEST, .3), [-.04, s(1.1), 2.54], [-1.7, s(1.1), 2.54], [-1.7, s(1), 2.54], [-.04, s(1), 2.54]); face(WHITE, [-.42, s(.74), .55], [-.42, s(.74), 2.3], [-1.4, s(.74), 2.3], [-.5, s(.74), .75]);
          face([tint(WHITE, .5), tint(WHITE, .8), tint(WHITE, .8), tint(WHITE, .5)], [-.42, s(.74), 2.28], [-.14, s(1), 2.46], [-1.5, s(1), 2.46], [-1.4, s(.74), 2.28]); face(WHITE, [-.14, s(1), 2.46], [-1.5, s(1), 2.46], [-1.5, s(1.02), 2.54], [-.12, s(1.02), 2.54]); }
        face(WEST, [-.04, y - 1.1, 2.66], [-.04, y + 1.1, 2.66], [-1.0, y, 3.24]); face(tint(WEST, .3), [-.04, y - 1.1, 2.54], [-.04, y + 1.1, 2.54], [-.14, y + 1, 2.54], [-.14, y - 1, 2.54]); for (let q = 0; q < 11; q++) face(tint(WEST, q % 2 ? .6 : 1), [-.04, y - 1.1 + .2 * q, 2.54], [-.04, y - .9 + .2 * q, 2.54], [-.04, y - .9 + .2 * q, 2.66], [-.04, y - 1.1 + .2 * q, 2.66]); face([tint(WHITE, .5), tint(WHITE, .5), tint(WHITE, .8), tint(WHITE, .8)], [-.34, y - .74, 2.28], [-.34, y + .74, 2.28], [-.14, y + 1, 2.46], [-.14, y - 1, 2.46]); face(WHITE, [-.14, y - 1, 2.46], [-.14, y + 1, 2.46], [-.12, y + 1.02, 2.54], [-.12, y - 1.02, 2.54]);
      } else if (n && n % 4 === 0) {
        const at = ([o, z], e) => [o, y + .16 * e, z];
        for (let i = 0; i + 1 < TOP.length; i++) { for (const e of [-1, 1]) face(WHITE, at(BOTTOM[i], e), at(TOP[i], e), at(TOP[i + 1], e), at(BOTTOM[i + 1], e)); face(WHITE, at(TOP[i], -1), at(TOP[i], 1), at(TOP[i + 1], 1), at(TOP[i + 1], -1)); }
        face(WHITE, at(BOTTOM[0], -1), at(BOTTOM[0], 1), at(TOP[0], 1), at(TOP[0], -1));
      }
    });
  });

  { const { face } = inside(by('N0')); for (let i = 1; i < 4; i++) face(TILE, ...[HIP[0], HIP[i], HIP[i + 1]].map(([o, d, z]) => [o, o < -10 ? .95 : d, z])); }      // its open end stood as a spike against the sky; the back corner as in dress.js

  // ---------- whole blocks: north, from the front roofs to the backs on the lane; S5; S1 and S2, whose back is open
  const first = by('NA'), last = by('NE'), front = x => first.a[1] + (last.b[1] - first.a[1]) * (x - first.a[0]) / (last.b[0] - first.a[0]);
  for (const h of houses) if (/^N.b$/.test(h.id)) { const { ux, uy, E } = frame(h), f = by(h.id.slice(0, 2)), rear = [h.a, h.b].map((p, i) => { const s = h.id === 'NEb' && !i ? 5 : h.id === 'NAb' && i ? -5 : 0; return [p[0] - 5 * uy + s * ux, p[1] + 5 * ux + s * uy, E + 2.95]; });      // ends 5 m in, where the hips of the two corners begin: it stood out over them
    fill(TILE, ...rear, ...[rear[1], rear[0]].map(([x]) => [x, front(x) + 5, f.base + f.eave + 2.35])); }
  function block([fl, fr, sl, sr], inset, up, pitch, tile, wall, drop) {      // fronts left and right, sides left and right as seen from the square; up: roof's edge above the eave
    const A = [fl.a[0] - inset, fl.a[1] - inset], B = [fr.b[0] + inset, fr.b[1] - inset], C = [sr.b[0] + inset, sr.b[1]], D = [sl.a[0] - inset, sl.a[1]], z = Math.max(fl.base, fr.base) + fl.eave + up; hipped(A, B, C, D, z, pitch, tile);
    if (drop) for (const [p, q] of [[A, B], [B, C], [D, A]]) fill(WHITE, [...p, z], [...q, z], [...q, z - drop], [...p, z - drop]);
    fill(wall, [sl.a[0], sl.a[1] - .04, 0], [sr.b[0], sr.b[1] - .04, 0], [sr.b[0], sr.b[1] - .04, z], [sl.a[0], sl.a[1] - .04, z]);
  }
  block(['S5', 'S5', 'S5l', 'S5r'].map(by), .3, 3.27, .4, '#6f503f', '#a79c84');
  block(['S1', 'S2', 'S1l', 'S2r'].map(by), .62, 2.62, .36, '#9f5338', '#c3bfb4', .4);

  // ---------- S5: slate floor with moulded dormers, stone balusters between the iron rail (photo 37). The side fronts plainer
  for (const h of ['S5', 'S5l', 'S5r'].map(by)) {
    const F = inside(h), { L, lo, hi, cl, cr, face, box } = F, plain = h.id !== 'S5', n = Math.round(L / .45), at = (o, t) => lo(o) + (hi(o) - lo(o)) * t;
    for (let j = 0; j < n; j++) { const y = (j + .5) * L / n, near = Math.min(...h.bays.map(b => Math.abs(b - y))), k = (.8 + .35 * rnd()) * (near < 1.15 ? .82 : 1); for (let i = 0; i + 1 < FACE.length; i++) { const [o0, z0] = FACE[i], [o1, z1] = FACE[i + 1], a = tint(SLATE, k * [.72, .95, 1.05, .9][i]), b = tint(SLATE, k * [.95, 1.05, .9, .6][i]); face([a, a, b, b], [o0, at(o0, j / n), z0], [o0, at(o0, (j + 1) / n), z0], [o1, at(o1, (j + 1) / n), z1], [o1, at(o1, j / n), z1]); } }
    for (let i = 0; i + 1 < EDGE.length; i++) F.along(tint(TRIM, EDGE[i + 1][2] * (i ? 1 : .6)), EDGE[i][0], EDGE[i][1], EDGE[i + 1][0], EDGE[i + 1][1]);
    const wall = z => { for (let i = 0; i + 1 < FACE.length; i++) if (z <= FACE[i + 1][1]) return FACE[i][0] + (FACE[i + 1][0] - FACE[i][0]) * (z - FACE[i][1]) / (FACE[i + 1][1] - FACE[i][1]); return -.5; };
    for (const y of h.bays) {
      face('#101416', [-.24, y - .54, .1], [-.24, y + .54, .1], [-.24, y + .54, 2.28], [-.24, y - .54, 2.28]);
      for (const e of [-1, 1]) { const s = v => y + v * e, side = [[.7, .02], [.7, 1.7], [.82, 2.2], [.82, 2.55]]; face(TRIM, [-.04, s(.51), .02], ...side.map(([a, z]) => [-.04, s(a), z]), [-.04, s(.51), 2.55]); face(tint(TRIM, .5), [-.04, s(.51), .02], [-.24, s(.51), .02], [-.24, s(.51), 2.25], [-.04, s(.51), 2.25]);
        for (let i = 0; i < 3; i++) { const [[a, z], [b, w]] = [side[i], side[i + 1]]; face(tint(TRIM, i > 1 ? .5 : .75), [-.04, s(a), z], [wall(z), s(a), z], [wall(w), s(b), w], [-.04, s(b), w]); }
        if (!plain) box(tint(TRIM, 1.12), -.04, .05, Math.min(s(.58), s(.79)), Math.max(s(.58), s(.79)), 1.95, 2.42); }
      face(tint(TRIM, .62), [-.04, y - .51, 2.25], [-.04, y + .51, 2.25], [-.04, y + .51, 2.55], [-.04, y - .51, 2.55]); face(tint(TRIM, .4), [-.04, y - .51, 2.25], [-.24, y - .51, 2.25], [-.24, y + .51, 2.25], [-.04, y + .51, 2.25]); face(tint(TRIM, .9), [-.04, y - .51, .02], [-.04, y + .51, .02], [-.04, y + .51, .14], [-.04, y - .51, .14]);
      for (let i = 0; i + 1 < HOOD.length; i++) { const [[a, z], [b, w]] = [HOOD[i], HOOD[i + 1]].map(([v, q]) => [y + v, q]); face(tint(TRIM, .38), [-.5, a, z], [.14, a, z], [.14, b, w], [-.5, b, w]); face(tint(TRIM, 1.2), [.14, a, z], [.14, b, w], [.17, b, w + .12], [.17, a, z + .12]); face(tint('#b4bab2', 1), [.17, a, z + .12], [.17, b, w + .12], [-.5, b, w + .15], [-.5, a, z + .15]); if (i > 0 && i < 6) face(tint(TRIM, .55), [-.04, a, 2.5], [-.04, b, 2.5], [-.04, b, w], [-.04, a, z]); }
      for (const e of [0, 7]) { const [v, z] = HOOD[e]; face(TRIM, [-.5, y + v, z], [.14, y + v, z], [.17, y + v, z + .12], [-.5, y + v, z + .15]); }
      if (!plain) { const r = [[0, -.13], [.15, -.02], [.1, .12], [0, .2], [-.1, .12], [-.15, -.02]].map(([v, z]) => [.17, y + v, 2.76 + z]); r.forEach((p, i) => face(tint('#a9b3ae', i < 3 ? .8 : 1), p, r[(i + 1) % 6], [.25, y, 2.8])); }      // the ornament on top
    }
    const parts = h.bays.slice(1).map((b, i) => [(b + h.bays[i]) / 2 - .78, (b + h.bays[i]) / 2 + .78]); if (cl) parts.unshift([-.46, h.bays[0] - .8]); if (cr) parts.push([h.bays.at(-1) + .8, L + .46]);
    for (const [a, b] of parts) { box('#b9b3a4', .27, .47, a, b, .12, .27); box('#c4bfb1', .25, .49, a - .02, b + .02, .98, 1.1); for (const y of [a, b - .16]) box('#b9b3a4', .28, .46, y, y + .16, .27, .98); posts(F, a + .16, b - .16, .37, .27, .74, plain ? 4 : 5, '#a8a293'); }
  }

  // ---------- NE: tiled gables, close to each other, the fifth with two windows, none over the last two windows (photo 92)
  { const F = inside(by('NE')), { face, box } = F, f = -1.15, lip = -.68; [1.2, 4, 6.8, 9.6, 13.1, 16.6, 19.4].forEach((y, i) => {
      const wide = i === 4, a = wide ? 1.5 : .92, half = a + .36, top = wide ? 3.15 : 2.92, under = v => top - .19 - .62 * Math.abs(v), low = top - .62 * half, barge = '#ebe6d8';
      face([CREAM, CREAM, tint(CREAM, .62), tint(CREAM, .5), tint(CREAM, .62)], [f, y - a, .8], [f, y + a, .8], [f, y + a, under(a)], [f, y, under(0)], [f, y - a, under(a)]);
      for (const e of [-1, 1]) { const s = v => y + v * e, t = tint(TILE, .92 + .16 * rnd()); face(tint(CREAM, .8), [f, s(a), .85], [f, s(a), under(a)], [back(under(a)), s(a), under(a)]);
        for (let q = 0; q < 4; q++) { const u = q / 4, w = (q + 1) / 4, p = (k, j) => { const z = low + (top - low) * k; return [j ? Math.max(-5.3, back(z)) : lip, s(half * (1 - k)), z]; }; face(tint(t, q % 2 ? .86 : 1), p(u, 0), p(w, 0), p(w, 1), p(u, 1)); }
        face(tint(CREAM, .5), [lip, y, top - .17], [lip, s(half), low - .17], [-3.6, s(half), low - .17], [-3.6, y, top - .17]); face(barge, [lip, y, top], [lip, s(half), low], [lip, s(half), low - .2], [lip, y, top - .2]); face(tint(barge, .8), [lip, s(half), low], [lip, s(half), low - .17], [back(low) , s(half), low - .17], [back(low), s(half), low]); }
      for (const v of wide ? [-.68, .68] : [0]) { const c = i === 2 ? '#24392f' : '#e6e1d2', w = .46; box(tint(barge, .8), f, f + .1, y + v - w - .04, y + v + w + .04, 1.82, 1.98); for (let q = 0; q < 6; q++) face(tint(c, q % 2 ? .88 : .95), [f + .03, y + v - w, .9 + q * .155], [f + .03, y + v + w, .9 + q * .155], [f + .03, y + v + w, 1.055 + q * .155], [f + .03, y + v - w, 1.055 + q * .155]); }
    }); box('#6d6f70', -3.1, -2.95, 11.2, 11.35, 1.8, 3.3); }

  // ---------- east row (photo 226): dark fire wall with a white stack, green lantern and one low chimney on E2; small dormers behind the parapet of E3 and E4
  { const F = inside(by('E3')), { face, box } = F, dark = '#5b4d42'; for (let i = 0; i + 1 < FIRE.length; i++) { const [[o, z], [p, w]] = [FIRE[i], FIRE[i + 1]]; for (const y of [-.17, .17]) face([tint(dark, .8), tint(dark, .8), dark, dark], [o, y, z - 1.4], [p, y, w - 1.4], [p, y, w], [o, y, z]); face(tint(dark, 1.25), [o, -.17, z], [o, .17, z], [p, .17, w], [p, -.17, w]); }
    face(tint(dark, 1.15), [.05, -.17, 0], [.05, .17, 0], [.05, .17, .75], [.05, -.17, .75]); box('#dcd8ce', -4.5, -3.5, .17, .95, 1.9, 4.75); box('#7a5b49', -4.6, -3.4, .08, 1.05, 4.75, 4.9);
    const G = inside(by('E2')), y = by('E2').bays[5] + 1.3; G.box('#2f4d36', -4.6, -2.8, y - 1.4, y + 1.4, 1.6, 3.6); for (const [p, q] of [[[-2.7, -1.5], [-2.7, 1.5]], [[-2.7, 1.5], [-4.7, 1.5]], [[-2.7, -1.5], [-4.7, -1.5]], [[-4.7, -1.5], [-4.7, 1.5]]]) G.face('#93a39c', [p[0], y + p[1], 3.6], [q[0], y + q[1], 3.6], [-3.7, y, 4.25]); const c = by('E2').bays[7] + .8; G.box('#b3a596', -3.6, -2.8, c - .42, c + .42, 1.6, 3.0); G.box('#8d7a6a', -3.65, -2.75, c - .47, c + .47, 3.0, 3.1); }
  for (const h of ['E3', 'E4'].map(by)) { const F = inside(h), { face } = F, f = -.8, ARCH = [[-.45, 1.62], [-.3, 1.84], [0, 1.95], [.3, 1.84], [.45, 1.62]], free = h.bays.filter((_, i) => !h.tops?.includes(i)).slice(0, h.id === 'E4' ? 1 : 9);
    for (const y of free) { face(CREAM, [f, y - .45, .6], [f, y + .45, .6], ...[...ARCH].reverse().map(([v, z]) => [f, y + v, z])); for (const e of [-1, 1]) face(tint(CREAM, .85), [f, y + .45 * e, .65], [f, y + .45 * e, 1.62], [back(1.62), y + .45 * e, 1.62]); for (let i = 0; i < 4; i++) { const [[a, z], [b, w]] = [ARCH[i], ARCH[i + 1]]; face('#cfc8b6', [f + .08, y + a * 1.08, z + .03], [f + .08, y + b * 1.08, w + .03], [back(w), y + b, w], [back(z), y + a, z]); } pane(F, f + .02, y, .31, .75, 1.6); }
    if (h.id === 'E3') for (const y of [1.2, 9.5, 11.7]) { const o = -3.1, z = slope(o); face(WHITE, [o, y - .42, z - .1], [o, y + .42, z - .1], [o, y + .42, z + .8], [o, y - .42, z + .8]); pane(F, o + .02, y, .3, z + .12, z + .68); for (const e of [-1, 1]) face(tint(WHITE, .85), [o, y + .42 * e, z], [o, y + .42 * e, z + .8], [back(z + .8), y + .42 * e, z + .8]); face(tint(WHITE, .95), [o + .06, y - .47, z + .82], [o + .06, y + .47, z + .82], [-4.7, y + .47, z + .84], [-4.7, y - .47, z + .84]); } }

  for (const h of houses) {
    if (h.id === 'L') continue;      // roof of parts/south
    const F = inside(h), { L, face, along } = F;
    if (h.roof === 'tile' || h.roof === 'mansard') along(SHADE, -.28, .18, -.47, .57);      // city/build.js leaves a slit between the eave tiles and the roof slope
    if (h.roof === 'tile' && !h.tops) { along(tint(TILE, .8), -.63, .5, -.63, .79); along(TILE, -.63, .79, -1.1, slope(-1.1) + .01); }      // the ends of the eave tiles stood as loose dots against the sky
    if (h.roof === 'tile' && !h.tops && F.cr) for (const v of [[[.5, L + .5, .1], [.12, L - .75, .83], [-.8, L - .8, .98]], [[.5, L + .5, .1], [-.75, L + .12, .83], [-.8, L - .8, .98]], [[.12, L - .75, .83], [-.8, L - .8, .98], [-.3, L - 1.6, .6]], [[-.75, L + .12, .83], [-.8, L - .8, .98], [-1.6, L - .3, .6]], [[.5, L + .5, .1], [.12, L - .75, .83], [.12, L - .75, .2]], [[.5, L + .5, .1], [-.75, L + .12, .83], [-.75, L + .12, .2]]]) face(tint(TILE, .85), ...v);      // at a corner two rows of them cross and stuck out as spikes: a thick end of the hip over them
    if (h.id === 'S4' || h.id === 'S4r') { const n = Math.round(L / .24), s = L / n, z = -2.86; along('#e2ded2', .24, z - .13, .24, z - .02); along(tint(STONE, .5), .03, z - .16, .24, z - .13);      // a small roof under the top floor
      for (let i = 0; i < n; i++) { const y = i * s, c = tint(TILE, .85 + .3 * rnd()), up = [[0, 0], [.3, .07], [.6, .07], [.8, 0]]; for (let q = 0; q < 3; q++) face(q === 1 ? c : tint(c, .75), [.3, y + up[q][0] * s, z + up[q][1]], [.3, y + up[q + 1][0] * s, z + up[q + 1][1]], [.03, y + up[q + 1][0] * s, z + .13 + up[q + 1][1]], [.03, y + up[q][0] * s, z + .13 + up[q][1]]); face(tint(TILE, .3), ...up.map(([a, b]) => [.3, y + a * s, z + b])); face(tint(TILE, .5), [.29, y + .8 * s, z], [.29, y + s, z], [.03, y + s, z + .13], [.03, y + .8 * s, z + .13]); } }
    if (h.id === 'NA') for (const [z0, height, width, colour, open] of [[4.2, 2.1, 1.2, '#1f3d34'], [11.75, 1.75, 1.15, '#5c8c78'], [14.4, 2.1, 1.2, '#5c8c78', 2]]) h.bays.forEach((y, j) => {      // roller shutters, photo 61
      if (j === open) return; const tall = z0 < 5 && j === 1 ? 2.75 : height, z = z0 - h.eave;
      for (let q = 0, n = Math.round(tall / .16); q < n; q++) face(tint(colour, q % 2 ? 1 : .7), ...[[-width / 2 + .07, q], [width / 2 - .07, q], [width / 2 - .07, q + 1], [-width / 2 + .07, q + 1]].map(([d, k]) => [-.04, y + d, z + .04 + (tall - .08) * k / n]));
    });
    if (h.crown) for (let i = 0, n = Math.max(1, Math.round(L / 3)), p = L / n; i < n; i++) posts(F, i * p + .21, (i + 1) * p - .21, -.14, .28, 1, 5);      // stone balusters between the posts of city/build.js (photos 61, 93)
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9, side: THREE.DoubleSide })); Object.assign(m.material.defines, defines); tiles(m.material); m.name = 'figueira_roofs'; m.castShadow = true; return m;      // takes no shadow: at this sun it only gets streaks
}

// Rows of clay tiles on every sloping face in a clay colour, drawn by the material: channels 22 cm apart down the slope, a dark edge every 40 cm. Finer than a pixel they fade to their mean
function tiles(material) {
  material.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vRoof;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoof = position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vRoof;').replace('#include <color_fragment>', `#include <color_fragment>
    { vec3 n = normalize(cross(dFdx(vRoof), dFdy(vRoof))); n *= sign(n.y); float flat_ = length(n.xz);
      if (flat_ > .02 && n.y > .55 && vColor.r > 2.7 * vColor.b) {
        vec2 down = n.xz / flat_, along = vec2(-down.y, down.x), q = vec2(dot(vRoof.xz, along) / .22, dot(vRoof.xz, down) / (.4 * n.y)), w = fwidth(q);
        float gap = .5 + .5 * cos(6.2832 * q.x), edge = smoothstep(.72, .98, fract(q.y)), h = fract(sin(dot(floor(q), vec2(12.99, 78.23))) * 43758.5);
        diffuseColor.rgb *= mix(.84, 1.12 - .75 * gap * gap, 1. - smoothstep(.35, .8, w.x)) * mix(.93, 1. - .42 * edge, 1. - smoothstep(.35, .8, w.y)) * mix(1., .86 + .28 * h, 1. - smoothstep(.35, .8, max(w.x, w.y))) * 1.15;
      } }`); };
  material.customProgramCacheKey = () => 'figueira tiles';
}
export function sashes(houses, rows) {
  // 're figueira': the window with white bars of dress.js
  for (const h of houses) if (/^S5[lr]?$/.test(h.id)) { const { ux, uy, E } = frame(h); for (const y of h.bays) { rows.spot('re figueira', h.a[0] + ux * y + uy * .06, h.a[1] + uy * y - ux * .06, E + .13, Math.atan2(-ux, uy), { tint: [.010, .060, .042] }); rows.extras.at(-1).m.scale(new THREE.Vector3(1, .85, 1.02)); } }
}

// Both are baked into the wall mesh by city/build.js: chimneys 3 to 5 m behind the wall, brackets every 1.05 m under a long balcony (option ledge)
export function strip(rows) {
  const walls = rows.group.children.filter(o => o.material.defines && 'FACADE' in o.material.defines); if (walls.length !== 2 * rows.list.length) return console.warn('figueira: parts/chiado/rows.js has changed, chimneys and brackets stay');
  walls.forEach((o, n) => { const h = rows.list[n >> 1], p = o.geometry.attributes.position, I = o.geometry.index.array, keep = [], long = h.ledge ? h.floors.filter((q, k) => k && q[2] === 'c').map(q => q[0]) : [];
    const chimney = i => p.getX(i) > -4.9 && p.getX(i) < -2.9 && p.getZ(i) > h.eave + 1.1, bracket = (i, z) => { const y = (p.getY(i) - .75) / 1.05; return p.getZ(i) < z - .19 && p.getZ(i) > z - .56 && Math.abs(y - Math.round(y)) * 1.05 < .13; };
    for (let i = 0; i < I.length; i += 3) { const t = [I[i], I[i + 1], I[i + 2]]; if (t.every(chimney) || long.some(z => t.every(v => bracket(v, z)) && Math.max(...t.map(v => p.getY(v))) - Math.min(...t.map(v => p.getY(v))) < .3)) continue; keep.push(...t); }
    o.geometry.setIndex(keep); });
}
