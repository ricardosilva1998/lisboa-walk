// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the list of the kit cannot say about 96321663_w: arches over its narrow ground-floor openings, and wider green frames round the windows of its two upper rows (photos 1336, 1331).
// Used by near.js.
const HOUSE = '96321663_w', DEEP = -.07, FACE = .07;
function piece(quads, col, kind) {      // quads: corners counterclockwise from outside, [o, y, z]
  const pos = [], nor = [], idx = [];
  for (const q of quads) { const n = pos.length / 3, [u, v] = [1, 2].map(i => q[i].map((x, k) => x - q[0][k])), c = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...c) || 1; for (const p of q) { pos.push(...p); nor.push(...c.map(x => x / l)); } idx.push(n, n + 1, n + 2, n, n + 2, n + 3); }
  const n = pos.length / 3, all = v => Uint8Array.from({ length: 4 * n }, (_, i) => v[i % 4]), solid = { pos: new Float32Array(pos), nor: new Float32Array(nor), col: all(col), kind: all(kind), uv: new Uint16Array(2 * n), idx: Uint32Array.from(idx) };
  return [{ solid }, { solid }];
}
const arc = (w, h, rise, n = 14) => Array.from({ length: n + 1 }, (_, i) => { const t = 2 * i / n - 1; return [t * w / 2, h - rise + rise * Math.sqrt(1 - t * t)]; });      // from left to right
function arch(w, h = 3.2, rise = .5) {      // the stone between a square opening and its arch
  const p = arc(w, h, rise), q = []; for (let i = 0; i + 1 < p.length; i++) { const [[a, s], [b, t]] = [p[i], p[i + 1]]; q.push([[FACE, a, s], [FACE, b, t], [FACE, b, h + .01], [FACE, a, h + .01]], [[DEEP, a, s], [DEEP, b, t], [FACE, b, t], [FACE, a, s]]); }
  return q;
}
function frame(w, h, rise, f = .075, o = -.11) {      // over the outer frame of the sash, which shows only 4.5 cm; and the bar under the top light
  const zm = h * .68, box = (a, b, c, d) => [[o, a, c], [o, b, c], [o, b, d], [o, a, d]], q = [box(-w / 2, -w / 2 + f, 0, h - rise), box(w / 2 - f, w / 2, 0, h - rise), box(-w / 2, w / 2, 0, f), box(-w / 2, w / 2, zm - .035, zm + .035)];
  const p = arc(w, h, rise); for (let i = 0; i + 1 < p.length; i++) q.push([[o, p[i][0], p[i][1] - f], [o, p[i + 1][0], p[i + 1][1] - f], [o, ...p[i + 1]], [o, ...p[i]]]); return q;
}
export function dress(h, P) {
  if (h.id !== HOUSE) return;
  if (!P.almada_house) { const stone = [...[.60, .56, .49].map(v => 255 * Math.sqrt(v)), 255], s = P.re[0].solid; let i = 0; while (!s.kind[4 * i + 3]) i++; const col = s.col.slice(4 * i, 4 * i + 4), kind = s.kind.slice(4 * i, 4 * i + 4);      // painted wood as the kit has it, takes the house's colour
    P.almada_house = piece(arch(1.3), stone, [1, 166, 0, 0]); P.almada_shutter = P.almada_display = piece(arch(2.2), stone, [1, 166, 0, 0]);      // as wide as the kit's door, shutter and shop window before they are scaled
    P.almada_re = piece(frame(1.2, 2.1, 0), col, kind); P.almada_sg = piece(frame(1.15, 1.75, .13), col, kind); }
  // the wide shop window at the corner stays square
  for (const q of [...h.list]) if (['house', 'shutter', 'display', 're', 'sg'].includes(q.name) && !(q.name === 'display' && Math.hypot(...q.m.elements.slice(4, 7)) > .8)) h.list.push({ ...q, name: 'almada_' + q.name });
}
