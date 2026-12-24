// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What a house of ours gets after city/build.js has built it and before its meshes are made (option `dress` of parts/chiado/rows.js). Shared pieces stay as they are: changed copies go under their own names.
//   windows: bright white bars, also in the plain version from 22 m on (photos 37, 90, 93); 'sg' windows get their round arch in both versions (photo 61: 28 cm of rise)
//   fields of houses.json: clean 0..1 = freshly painted, blush = [colour, how many] big soft patches in the plaster, line = thin dark line round the window frames (photo 90)
import * as THREE from 'three';
const HIGH = { fr: 2.75, re: 2.1, lo: 1.8, sg: 1.75, br: 2.75, brw: 2.25 }, HALF = { fr: .625, re: .6, lo: .6, sg: .575, br: .575, brw: .65 }, TOP = 4.12, RISE = .28, OWN = ' figueira';

function sash(d) {      // kind[3]: takes the house's colour (outer frame); the rest are the bars
  const col = d.col.slice(); for (let i = 0; i < col.length; i += 4) if (d.kind[i + 3]) col[i + 3] = Math.max(col[i + 3], 205); else { col[i] = col[i + 1] = 233; col[i + 2] = 229; col[i + 3] = Math.max(col[i + 3], 238); } return { ...d, col };
}
function thick(d) {      // bars 1 cm thicker and matte, or they are gone from 20 m
  const pos = d.pos.slice(), kind = d.kind.slice(); for (let i = 0; i < pos.length / 3; i++) if (pos[3 * i + 2] > .01) { for (let k = 0; k < 3; k++) pos[3 * i + k] += .006 * d.nor[3 * i + k]; if (kind[4 * i + 3]) kind[4 * i + 1] = 235; } return { ...d, pos, kind };
}
function sparse(d, keep) {      // flower boxes: from 26 m on every leaf is smaller than a pixel
  const idx = []; for (let i = 0; i < d.idx.length; i += 3) if (i / 3 % keep === 0) idx.push(d.idx[i], d.idx[i + 1], d.idx[i + 2]); return { ...d, idx: Uint32Array.from(idx) };
}
export function pieces(P) {
  if (P['re' + OWN]) return; for (const n in HIGH) P[n + OWN] = P[n].map(l => ({ ...l, solid: sash(l.solid) }));
  P['flowers' + OWN] = P.flowers.map((l, k) => k ? { ...l, solid: sparse(l.solid, 3) } : l);
}
function append(g, faces, L, H, drop) {      // faces: { p: corners [o, y, z] against the clock from outside, c: colour (square root, 0..255) and shade, layer, rough }
  if (!faces.length) return; const add = { position: [], normal: [], acol: [], akind: [], uv: [] }, idx = [...g.index.array]; let n = g.attributes.position.count;
  for (const { p, c, layer = 1, rough = 158 } of faces) { const [a, b, d] = p.map(q => new THREE.Vector3(...q)), N = b.clone().sub(a).cross(d.clone().sub(a)).normalize(); for (const q of p) { add.position.push(...q); add.normal.push(N.x, N.y, N.z); add.acol.push(...c); add.akind.push(layer, rough, 0, 0); add.uv.push(q[1] / L, (q[2] + drop) / H); } for (let i = 2; i < p.length; i++) idx.push(n, n + i - 1, n + i); n += p.length; }
  for (const k in add) { const a = g.attributes[k], all = new a.array.constructor(a.array.length + add[k].length); all.set(a.array); all.set(add[k], a.array.length); g.setAttribute(k, new THREE.BufferAttribute(all, a.itemSize, a.normalized)); } g.setIndex(idx); g.computeBoundingSphere();
}
function stoneAt(g, y, z) {      // colour of the window stone just above an opening
  const p = g.attributes.position, c = g.attributes.acol.array; for (let i = 0; i < p.count; i++) if (p.getX(i) > .035 && Math.abs(p.getY(i) - y) < .9 && p.getZ(i) > z && p.getZ(i) < z + .32 && g.attributes.akind.array[4 * i] === 1) return [c[4 * i], c[4 * i + 1], c[4 * i + 2]]; return [208, 204, 192];
}
// The back corner of N0 stood 45 cm out in Rua do Amparo, before the wall of parts/east: that end now runs back inside the block. The same for W1, 7 cm in a doorway of Rua da Betesga. West row: clay 15 % darker, as the renovated block behind it (photo 20)
function trim(f, g) {
  const p = g.attributes.position, c = g.attributes.acol, k = g.attributes.akind; for (let i = 0; i < p.count; i++) {
    const inward = { N0: .95, W1: .4 }[f.id]; if (inward && p.getX(i) < -.6 && p.getY(i) < 1) p.setY(i, p.getY(i) + inward * Math.min(1, -p.getX(i) / 11));
    if (/^W\d/.test(f.id) && k.array[4 * i] === 3) for (let j = 0; j < 3; j++) c.array[4 * i + j] *= .92; }      // .92: colours are square roots of light
}
// L, side of the lilac house: its roof and cornice are those of parts/south. Away with everything above the eave or deeper than the shops
function roofless(f, h) {
  for (const g of [h.full, h.light]) { const p = g.attributes.position, idx = []; for (let i = 0; i < g.index.count; i += 3) { const t = [0, 1, 2].map(k => g.index.getX(i + k)); if (t.every(v => p.getZ(v) < f.eave + .32 && p.getX(v) > -4)) idx.push(...t); } g.setIndex(idx); }
  for (let i = h.list.length; i--;) if (h.list[i].name === 'eave') h.list.splice(i, 1);
}
export function dress(f, h, P) {
  if (f.id === 'L') roofless(f, h);
  trim(f, h.full); trim(f, h.light); pieces(P); const inv = h.M.clone().invert(), at = new THREE.Matrix4(), over = [], H = h.H - 3.9, drop = TOP - (f.band ?? TOP), sq = v => Math.round(255 * Math.sqrt(v)); let r = f.n + 1; const dice = () => (r = r * 16807 % 2147483647) / 2147483647;
  for (const q of h.list) {
    if (f.rail === 'green' && /^(run|bal|bow)_/.test(q.name)) { P['green ' + q.name] ??= P[q.name].map(l => ({ ...l, solid: thick(l.solid) })); q.name = 'green ' + q.name; q.look = [.030, .115, .075, q.look[3]]; }      // painted railings (photo 37): not the black ones of `dense`
    if (q.name === 'flowers') q.name += OWN; const high = HIGH[q.name]; if (!high) continue;
    const e = at.multiplyMatrices(inv, q.m).elements, [y, z, s] = [e[13], e[14], Math.hypot(e[4], e[5], e[6])], top = z + high, w = HALF[q.name] * s;
    if (q.name === 'sg') { const c = stoneAt(h.light, y, top), dark = q.look.slice(0, 3).map(sq), arc = Array.from({ length: 9 }, (_, i) => { const t = i / 4 - 1; return [y + t * w, top - RISE * t * t]; });
      for (let i = 0; i < 8; i++) { const [[y0, z0], [y1, z1]] = [arc[i], arc[i + 1]]; over.push({ p: [[.049, y0, z0], [.049, y1, z1], [.049, y1, top + .02], [.049, y0, top + .02]], c: [...c, 255] }, { p: [[-.2, y0, z0], [-.2, y1, z1], [.049, y1, z1], [.049, y0, z0]], c: [...c, 150] }, { p: [[-.112, y0, z0 - .055], [-.112, y1, z1 - .055], [-.112, y1, z1], [-.112, y0, z0]], c: [...dark, 205], layer: 0, rough: 107 }); } }
    if (f.line) { const a = y - w - .33, b = y + w + .33, lo = z - .23, hi = top + .36, t = .022, c = [92, 92, 94, 255]; for (const [y0, y1, z0, z1] of [[a, b, lo - t, lo], [a, b, hi, hi + t], [a - t, a, lo - t, hi + t], [b, b + t, lo - t, hi + t]]) over.push({ p: [[.012, y0, z0], [.012, y1, z0], [.012, y1, z1], [.012, y0, z1]], c, layer: 0, rough: 200 });
      for (const [y0, y1, z0, z1] of [[y - w, y - w + .06, z, top], [y + w - .06, y + w, z, top], [y - w, y + w, z, z + .06], [y - w, y + w, top - .06, top]]) over.push({ p: [[-.1, y0, z0], [-.1, y1, z0], [-.1, y1, z1], [-.1, y0, z1]], c: [44, 46, 47, 240], layer: 0, rough: 107 }); }      // black outer frame (photo 90)
    if (f.joinery === 'white') for (let k = 0; k < 3; k++) q.look[k] = [.82, .82, .79][k];
    q.name += OWN;
  }
  if (f.id === 'L') { const c = [...stoneAt(h.light, f.bays[0], f.floors[0][0] + HIGH.re), 255], a = f.L - 1, b = f.L, t = f.eave + .3; over.push({ p: [[.05, a, -.3], [.05, b, -.3], [.05, b, t], [.05, a, t]], c }, { p: [[-.02, a, -.3], [.05, a, -.3], [.05, a, t], [-.02, a, t]], c }, { p: [[.05, b, -.3], [-.4, b, -.3], [-.4, b, t], [.05, b, t]], c }, { p: [[-.02, 4.4, -.05], [.16, 4.4, -.05], [.16, 6, -.05], [-.02, 6, -.05]], c }, { p: [[.16, 4.4, -.3], [.16, 6, -.3], [.16, 6, -.05], [.16, 4.4, -.05]], c }); }      // corner stone (photo 37); a stone at the foot of the wall, where between our floor and the simple city's a gap 10 cm wide is left (see `hide` in place.json)
  append(h.full, over, f.L, H, drop); append(h.light, over, f.L, H, drop);
  const D = h.dirt, x = D.x; if (f.blush) { x.save(); x.globalCompositeOperation = 'multiply'; for (let i = 0; i < f.blush[1]; i++) { const u = dice() * D.c.width, v = (.12 + .55 * dice()) * D.c.height, R = (1.6 + 2.6 * dice()) * D.k, g = x.createRadialGradient(u, v, 0, u, v, R); g.addColorStop(0, `rgba(${f.blush[0]},.85)`); g.addColorStop(.55, `rgba(${f.blush[0]},.5)`); g.addColorStop(1, `rgba(${f.blush[0]},0)`); x.fillStyle = g; x.fillRect(u - R, v - R, 2 * R, 2 * R); } x.restore(); }
  if (f.clean) D.rect(0, f.L, TOP + .2, D.H, '#fff', f.clean);
}
