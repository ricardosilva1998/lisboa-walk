// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// House fronts that run along a path (straight, bent or round corners), made in the page. Everything is given as s: metres along the front from its left end seen from the street, y: metres out of the wall, z: height in the city.
// Two skins: stone (walls, frames, iron, with colours) and glass (awin, awid as parts/windows/offices.js and glass.js want them).
import * as THREE from 'three';
import { windowId } from '../windows/glass.js';

export const lin = (hex, k = 1) => [0, 2, 4].map((i) => (parseInt(hex.slice(i, i + 2), 16) / 255) ** 2.2 * k);
export const shade = (c, k) => c.map((v) => v * k);
export const dice = (text) => { let h = [...text].reduce((a, c) => (Math.imul(a, 31) + c.charCodeAt(0)) | 0, 7); return () => { h = Math.imul(h ^ (h >>> 15), 1 | h); h = (h + Math.imul(h ^ (h >>> 7), 61 | h)) ^ h; return ((h ^ (h >>> 14)) >>> 0) / 4294967296; }; };

export class Skin {
  constructor() { Object.assign(this, { pos: [], nor: [], col: [], uv: [], idx: [], win: [], wid: [] }); }
  corner(p, n, c, u, v, w = [0, 0, 0, 0], id = 0) { this.pos.push(p[0], p[2], -p[1]); this.nor.push(n[0], n[2], -n[1]); this.col.push(c[0], c[1], c[2]); this.uv.push(u, v); this.win.push(...w); this.wid.push(id); return this.pos.length / 3 - 1; }
  quad() { const k = this.pos.length / 3 - 4; this.idx.push(k, k + 1, k + 2, k, k + 2, k + 3); }
  get triangles() { return this.idx.length / 3; }
  mesh(material, name, panes) { const g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.pos, 3], ['normal', this.nor, 3], ['color', this.col, 3], ['uv', this.uv, 2], ...(panes ? [['awin', this.win, 4], ['awid', this.wid, 1]] : [])]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); g.setIndex(this.idx); const m = new THREE.Mesh(g, material); m.name = name; m.castShadow = m.receiveShadow = true; return m; }
}

export class Path {
  constructor(pts, z) {
    this.p = pts; this.z = z; this.s = [0]; this.t = []; for (let i = 1; i < pts.length; i++) { const d = [pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]], l = Math.hypot(...d); this.s.push(this.s[i - 1] + l); this.t.push([d[0] / l, d[1] / l]); }
    this.len = this.s.at(-1); const N = this.t.map(([a, b]) => [b, -a]), last = N.length;
    this.turn = pts.map((_, i) => i && i < last ? Math.atan2(this.t[i - 1][0] * this.t[i][1] - this.t[i - 1][1] * this.t[i][0], this.t[i - 1][0] * this.t[i][0] + this.t[i - 1][1] * this.t[i][1]) * 180 / Math.PI : 0);
    this.m = pts.map((_, i) => { const a = N[Math.max(0, i - 1)], b = N[Math.min(last - 1, i)], k = Math.max(.3, 1 + a[0] * b[0] + a[1] * b[1]); return i && i < last ? [(a[0] + b[0]) / k, (a[1] + b[1]) / k] : i ? N[last - 1] : N[0]; });      // where a point y out of the wall lies at a corner: y * m
    this.n = N; this.v = pts.map((_, i) => Math.abs(this.turn[i]) < 40 && i && i < last ? (([x, y]) => { const l = Math.hypot(x, y); return [x / l, y / l]; })([N[i - 1][0] + N[i][0], N[i - 1][1] + N[i][1]]) : null);
  }
  seg(s) { let k = 0; while (k < this.t.length - 1 && s >= this.s[k + 1] - 1e-6) k++; return k; }
  cut(a, b) { const out = []; for (let k = 0; k < this.t.length; k++) { const u = Math.max(a, this.s[k]), v = Math.min(b, this.s[k + 1]); if (v - u > 1e-4) out.push([k, u, v]); } return out; }
  at(k, s, y) { const f = (s - this.s[k]) / (this.s[k + 1] - this.s[k]), [a, b] = [k, k + 1].map((i) => [this.p[i][0] + this.m[i][0] * y, this.p[i][1] + this.m[i][1] * y]); return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]; }
  out(k, s) { const f = (s - this.s[k]) / (this.s[k + 1] - this.s[k]), a = this.v[k] ?? this.n[k], b = this.v[k + 1] ?? this.n[k], x = a[0] + (b[0] - a[0]) * f, y = a[1] + (b[1] - a[1]) * f, l = Math.hypot(x, y); return [x / l, y / l]; }
  foot(s) { const u = Math.min(1, Math.max(0, s / this.len)) * (this.z.length - 1), i = Math.min(this.z.length - 2, u | 0); return this.z[i] + (this.z[i + 1] - this.z[i]) * (u - i); }
  // stretches between sharp corners; round corners (short pieces, more than 9 degrees each) are stretches of their own
  get zones() {
    const sharp = (i) => Math.abs(this.turn[i] ?? 0) >= 50, arc = this.t.map((_, k) => this.s[k + 1] - this.s[k] < 4 && [k, k + 1].some((i) => !sharp(i) && Math.abs(this.turn[i]) >= 9)), out = [];
    this.t.forEach((_, k) => { const l = out.at(-1); if (l && !sharp(k) && l.arc === arc[k] && (arc[k] || Math.abs(this.turn[k]) <= 24)) l.b = this.s[k + 1]; else out.push({ a: this.s[k], b: this.s[k + 1], arc: arc[k] }); });
    out.forEach((z, i) => { z.i = i; z.len = z.b - z.a; }); return out;
  }
}

export class Front {      // draws on one path into the skins S and G
  constructor(path, skins, name, fine) { Object.assign(this, { F: path, ...skins, name, fine, r: dice(name), office: 0 }); }
  face(k, pts, n, c, S = this.S) { for (const [s, y, z, q] of pts) { const p = this.F.at(k, s, y), o = q ?? n; S.corner([...p, z], o, c, s, z); } S.quad(); }
  flat(a, b, z0, z1, y, c, S = this.S, z2 = z0, z3 = z1) { if (b - a < 1e-3 || Math.max(z1 - z0, z3 - z2) < 1e-3) return; const L = b - a; for (const [k, u, v] of this.F.cut(a, b)) { const f = (u - a) / L, g = (v - a) / L, n = [...this.F.out(k, u), 0], m = [...this.F.out(k, v), 0]; this.face(k, [[u, y, z0 + (z2 - z0) * f, n], [v, y, z0 + (z2 - z0) * g, m], [v, y, z1 + (z3 - z1) * g, m], [u, y, z1 + (z3 - z1) * f, n]], n, c, S); } }
  top(a, b, y0, y1, z, c, down) { for (const [k, u, v] of this.F.cut(a, b)) this.face(k, down ? [[u, y0, z], [v, y0, z], [v, y1, z], [u, y1, z]] : [[u, y1, z], [v, y1, z], [v, y0, z], [u, y0, z]], [0, 0, down ? -1 : 1], c); }
  side(s, y0, y1, z0, z1, c, right) { const k = this.F.seg(right ? s - .01 : s + .01), t = this.F.t[k], n = right ? [t[0], t[1], 0] : [-t[0], -t[1], 0]; this.face(k, right ? [[s, y1, z0], [s, y0, z0], [s, y0, z1], [s, y1, z1]] : [[s, y0, z0], [s, y1, z0], [s, y1, z1], [s, y0, z1]], n, c); }
  box(a, b, y0, y1, z0, z1, c, open) { this.flat(a, b, z0, z1, y1, c); this.side(a, y0, y1, z0, z1, shade(c, .97)); this.side(b, y0, y1, z0, z1, shade(c, .97), true); if (open) return; this.top(a, b, y0, y1, z1, c); this.top(a, b, y0, y1, z0, shade(c, .8), true); }
  free(pts, c, S = this.S, win) {      // any flat piece from [s, y, z] corners, counter-clockwise seen from outside
    const P = pts.map(([s, y, z]) => [...this.F.at(this.F.seg(s === this.F.len ? s - .01 : s), s, y), z]), [a, b, d] = P, u = [0, 1, 2].map((i) => b[i] - a[i]), v = [0, 1, 2].map((i) => d[i] - a[i]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1, k = S.pos.length / 3;
    P.forEach((p, i) => S.corner(p, n.map((q) => q / l), c, pts[i][0], pts[i][2], win?.[i], win?.id)); for (let i = 2; i < P.length; i++) S.idx.push(k, k + i - 1, k + i);
  }
  // one window: columns under its upper edge, so that a pane can end in an arch. id under 8: a home with curtains, 8 to 12: an office; room: 1 shop, 2 restaurant, 3 bright hall
  glass(o, y) {
    const id = 64 * (o.room ?? 0) + (this.office ? this.office + .002 + .96 * this.r() : windowId(this.name, o.s0, o.z0)), w = o.s1 - o.s0, h = o.z1 - o.z0, k = .018 + .02 * this.r(), c = o.tint ?? [k * .85, k, k * 1.1], S = this.G;
    for (const [a, b, t0, t1] of this.crown(o)) for (const [q, u, v] of this.F.cut(a, b)) { const f = (u - a) / (b - a), g = (v - a) / (b - a), za = t0 + (t1 - t0) * f, zb = t0 + (t1 - t0) * g, n = [...this.F.n[q], 0]; for (const [s, z] of [[u, o.z0], [v, o.z0], [v, zb], [u, za]]) S.corner([...this.F.at(q, s, y), z], n, c, s, z, [s - o.s0, z - o.z0, w, h], id); S.quad(); }
  }
  crown({ s0, s1, z1, rise = 0 }, grow = 0) {      // [from, to, height left, height right]
    if (!rise) return [[s0 - grow, s1 + grow, z1 + grow, z1 + grow]]; const m = this.fine ? 8 : 4, c = (s0 + s1) / 2, w = (s1 - s0) / 2, out = [];
    const at = (i) => { const a = Math.PI * (1 - i / m); return [c + (w + grow) * Math.cos(a), z1 - rise + (rise + grow) * Math.sin(a)]; }; for (let i = 0; i < m; i++) { const [a, t0] = at(i), [b, t1] = at(i + 1); out.push([a, b, t0, t1]); } return out;
  }
  // wall from a to b with holes. o: { s0, s1, z0, z1, rise, deep, cols, rows, frame, sur: [width, out, colour], sill, shut, blind, room, kind }
  wall(a, b, z0, z1, holes, c) {
    let at = a; for (const o of [...holes].sort((p, q) => p.s0 - q.s0)) { this.flat(at, o.s0, z0, z1, 0, c); this.flat(o.s0, o.s1, z0, o.z0, 0, c); for (const [u, v, t0, t1] of this.crown(o)) this.flat(u, v, t0, z1, 0, c, this.S, t1, z1); this.window(o, c); at = o.s1; } this.flat(at, b, z0, z1, 0, c);
  }
  window(o, c) {
    const { s0, s1, z0, z1, rise = 0, deep = .2, cols = 2, rows = 1, frame = [.62, .61, .57] } = o, y = -deep, w = s1 - s0, r = this.r, in_ = shade(o.reveal ?? o.sur?.[2] ?? c, .9), spring = z1 - rise, fine = this.fine;
    this.side(s0, y, 0, z0, spring, in_, true); this.side(s1, y, 0, z0, spring, in_); this.top(s0, s1, y, 0, z0, in_); for (const [u, v, t0, t1] of this.crown(o)) this.free([[u, y, t0], [v, y, t1], [v, 0, t1], [u, 0, t0]], shade(in_, .8));
    if (o.kind === 'board') this.flat(s0, s1, z0, z1, y, o.leaf ?? frame); else if (o.kind === 'door') this.door(o, y); else if (o.kind !== 'void') {
      this.glass(o, y); if (fine) { const t = .055, bar = (a, b, p, q) => this.box(a, b, y, y + .05, p, q, frame, true); bar(s0, s0 + t, z0, spring); bar(s1 - t, s1, z0, spring); this.box(s0, s1, y, y + .05, z0, z0 + t * 1.5, frame); if (!rise) this.box(s0, s1, y, y + .05, z1 - t, z1, frame);
        for (let i = 1; i < cols; i++) { const x = s0 + w * i / cols; bar(x - t / 2 - (cols === 2 ? .015 : 0), x + t / 2 + (cols === 2 ? .015 : 0), z0, z1 - rise * .1); } for (let i = 1; i <= rows - (rise ? 0 : 1); i++) { const z = z0 + (spring - z0) * i / rows; this.box(s0, s1, y, y + .045, z - t / 2, z + t / 2, frame); }
        if (rise) for (const [u, v, t0, t1] of this.crown(o)) this.free([[u, y + .05, t0 - .07], [v, y + .05, t1 - .07], [v, y + .05, t1], [u, y + .05, t0]], frame); }
      if (o.blind && r() < o.blind[0]) { const q = .15 + .8 * r() ** 1.5; this.flat(s0 + .03, s1 - .03, z1 - (z1 - z0) * q, z1, y + .07, shade(o.blind[1], .9 + .15 * r())); } }
    if (o.sur) { const [q, d, k] = o.sur; if (rise) { const inner = this.crown(o), outer = this.crown(o, q); this.box(s0 - q, s0, 0, d, z0, spring, k, true); this.box(s1, s1 + q, 0, d, z0, spring, k, true); inner.forEach(([a, b, t0, t1], i) => { const [A, B, T0, T1] = outer[i]; this.free([[a, d, t0], [b, d, t1], [B, d, T1], [A, d, T0]], k); if (fine) { this.free([[A, d, T0], [B, d, T1], [B, 0, T1], [A, 0, T0]], k); this.free([[a, 0, t0], [b, 0, t1], [b, d, t1], [a, d, t0]], shade(k, .8)); } }); }
      else { this.box(s0 - q, s0, 0, d, z0, z1, k, true); this.box(s1, s1 + q, 0, d, z0, z1, k, true); this.box(s0 - q, s1 + q, 0, d, z1, z1 + q, k); } }
    if (o.sill) this.box(s0 - .12, s1 + .12, 0, .1, z0 - .1, z0, o.sur?.[2] ?? shade(c, 1.05)); if (o.hood) { const k = o.sur?.[2] ?? c, q = o.sur?.[0] ?? 0; this.box(s0 - q - .12, s1 + q + .12, 0, .26, z1 + q + .12, z1 + q + .26, k); }
    if (o.shut) for (const [a, b] of [[s0 - w * .5 - .04, s0 - .04], [s1 + .04, s1 + w * .5 + .04]]) { this.box(a, b, .01, .055, z0, z1, o.shut); if (fine) for (const [u, v] of [[.06, .48], [.54, .95]]) this.flat(a + .06, b - .06, z0 + (z1 - z0) * u, z0 + (z1 - z0) * v, .058, shade(o.shut, .55)); }
    if (o.rail) this.rail(s0 - .02, s1 + .02, .02, z0, o.rail.h ?? .9, o.rail);
  }
  door(o, y) { const { s0, s1, z0, z1, rise = 0 } = o, c = o.leaf ?? [.03, .05, .04], w = s1 - s0, spring = z1 - rise, head = rise ? spring : Math.max(z0 + 2.1, z1 - .7); for (const [u, v, t0, t1] of this.crown(o)) this.flat(u, v, z0, t0, y, shade(c, .5), this.S, z0, t1); if (!this.fine) return; for (const [a, b] of w > 1.25 ? [[s0, s0 + w / 2], [s0 + w / 2, s1]] : [[s0, s1]]) { this.box(a + .02, b - .02, y, y + .05, z0, head, c); for (const [p, q] of [[.06, .3], [.36, .62], [.68, .95]]) this.box(a + .12, b - .12, y + .05, y + .075, z0 + (head - z0) * p, z0 + (head - z0) * q, shade(c, p > .3 ? .6 : 1.2)); } this.box(s0, s1, y, y + .07, head, head + .08, c); for (let i = 1; i < 6; i++) this.box(s0 + w * i / 6 - .012, s0 + w * i / 6 + .012, y, y + .04, head + .08, z1 - .08 - rise * .25, c, true); }
  // railing: iron (upright bars), stone (balusters), glass, bars (lying tubes), wall
  rail(a, b, y, z, h, { kind = 'iron', c = [.02, .022, .022], ends = 0 } = {}) {
    if (kind === 'wall') { this.box(a, b, y - .1, y, z, z + h, c); if (ends) for (const [s, q] of [[a, 0], [b, 1]]) this.side(s, 0, y, z, z + h, c, !!q); return; }
    if (kind === 'glass') { for (const [k, u, v] of this.F.cut(a, b)) for (const n of [1, -1]) { const N = this.F.n[k].map((q) => q * n), pts = [[u, z + .06], [v, z + .06], [v, z + h - .04], [u, z + h - .04]]; for (const [s, q] of n > 0 ? pts : pts.reverse()) this.G.corner([...this.F.at(k, s, y), q], [...N, 0], c, s, q); this.G.quad(); } this.box(a, b, y - .025, y + .025, z + h - .04, z + h, [.45, .46, .46]); if (ends) for (const [s, q] of [[a, 0], [b, 1]]) { this.side(s, 0, y, z + .06, z + h - .04, c, !!q); this.side(s, 0, y, z + .06, z + h - .04, c, !q); } return; }
    if (kind === 'stone') { this.box(a, b, y - .16, y, z + h - .12, z + h, c); this.box(a, b, y - .14, y - .02, z, z + .1, c); const n = Math.max(1, Math.round((b - a) / (this.fine ? .24 : .6))); for (let i = 0; i < n; i++) { const s = a + (b - a) * (i + .5) / n, w = this.fine ? .06 : .12; this.box(s - w, s + w, y - .13, y - .03, z + .1, z + h - .12, c, true); if (this.fine) this.flat(s + w, s - w, z + .1, z + h - .12, y - .13, c); } if (ends) for (const [s, q] of [[a, 0], [b, 1]]) { this.side(s, 0, y, z, z + h, c, !!q); this.side(s, 0, y, z, z + h, c, !q); } return; }
    const t = .02; this.box(a, b, y - .045, y, z + h - .035, z + h, c); if (!this.fine) { this.box(a, b, y - .02, y, z + .06, z + .1, c, true); const n = Math.max(1, Math.round((b - a) / .5)); for (let i = 0; i <= n; i++) { const s = a + (b - a) * i / n; this.box(s - .02, s + .02, y - .02, y, z, z + h, c, true); } return; }
    this.box(a, b, y - .03, y, z + .07, z + .1, c); if (kind === 'bars') { for (let i = 1; i < 6; i++) this.box(a, b, y - .025, y, z + h * i / 6, z + h * i / 6 + .025, c); for (const s of [a, b - .04]) this.box(s, s + .04, y - .04, y, z, z + h, c); }
    else { const n = Math.max(1, Math.round((b - a) / .125)); for (let i = 0; i <= n; i++) { const s = a + (b - a) * i / n, k = this.F.seg(Math.min(s, this.F.len - .01)), q = .009, N = [...this.F.n[k], 0]; this.face(k, [[s - q, y - t, z], [s + q, y - t, z], [s + q, y - t, z + h], [s - q, y - t, z + h]], N, c); this.face(k, [[s + q, y - t - .004, z], [s - q, y - t - .004, z], [s - q, y - t - .004, z + h], [s + q, y - t - .004, z + h]], N.map((v) => -v), c); }
      this.box(a, b, y - .03, y, z + h * .74, z + h * .74 + .022, c); }
    if (ends) for (const [s, q] of [[a, 0], [b, 1]]) { const n = Math.round(y / .125); for (const e of [0, 1]) { this.side(s, 0, y, z + h - .035, z + h, c, !!e); this.side(s, 0, y, z + .07, z + .1, c, !!e); } for (let i = 1; i < n; i++) for (const e of [0, 1]) this.side(s, y * i / n - .01, y * i / n + .01, z, z + h, c, !!e); }
  }
  // balcony slab with railing on three sides. z: its floor
  balcony(a, b, z, d, stone, rail, { thick = .16, corbels = 0, h = 1 } = {}) { this.box(a, b, 0, d, z - thick, z, stone); if (corbels) this.box(a + .05, b - .05, 0, d * .8, z - thick - .08, z - thick, stone); for (let i = 0; i < corbels; i++) { const s = a + .2 + (b - a - .4) * (corbels > 1 ? i / (corbels - 1) : .5); this.box(s - .1, s + .1, 0, d * .62, z - thick - .32, z - thick - .08, stone); this.box(s - .1, s + .1, 0, d * .32, z - thick - .55, z - thick - .32, stone); } this.rail(a + .04, b - .04, d - .04, z, h, { ends: 1, ...rail }); }
  cornice(a, b, z, c, size = 1) { for (const [d, p, q] of [[.12, -.55, -.38], [.28, -.38, -.2], [.46, -.2, 0]]) this.box(a, b, 0, d * size, z + p * size, z + q * size, c); }
  pier(a, b, z0, z1, d, c, joints) { this.box(a, b, 0, d, z0, z1, c); if (joints && this.fine) for (let z = z0 + joints; z < z1 - .1; z += joints) this.box(a - .005, b + .005, 0, d + .004, z, z + .025, shade(c, .55), true); }
  awning(a, b, z, d, c) { const drop = .75; this.free([[a, d, z - drop], [b, d, z - drop], [b, .02, z], [a, .02, z]], c); this.free([[a, d, z - drop - .22], [b, d, z - drop - .22], [b, d, z - drop], [a, d, z - drop]], shade(c, .9)); this.free([[b, d, z - drop], [a, d, z - drop], [a, .02, z - .01], [b, .02, z - .01]].map(([s, y, q]) => [s, y, q - .01]), shade(c, .5)); }
  // ground floor of shops: glass between piers, one house door. The panes follow the slope: sill above the highest pavement of their bay
  shops(a, b, top, { c, bay = 4.4, pier = .5, frame = [.05, .055, .06], sign, awn = 0, door = 0, leaf, head = .75, base }) {
    const n = Math.max(1, Math.round((b - a) / bay)), w = (b - a) / n, F = this.F, low = Math.min(...F.z) - 1.2; for (let i = 0; i < n; i++) { const s = a + i * w, e = s + w, lo = Math.max(F.foot(s + .4), F.foot(e - .4)), hi = top - head, p = Math.min(pier, w * .2) / 2, isDoor = door && i === door - 1;
      const o = isDoor ? { s0: s + w / 2 - .75, s1: s + w / 2 + .75, z0: lo + .02, z1: Math.min(hi, lo + 3.1), kind: 'door', leaf, deep: .3, sur: [.16, .05, shade(c, 1.05)] } : { s0: s + p, s1: e - p, z0: lo + .32, z1: hi, deep: .28, cols: Math.max(2, Math.round((w - 2 * p) / 1.5)), rows: 1, frame, room: 1 };
      this.wall(s, e, low, top, [o], c); if (isDoor) continue; this.box(s + p, e - p, -.28, -.2, lo + .06, lo + .34, shade(frame, .8)); if (this.fine) this.box(s + p, e - p, -.27, -.2, hi - .55, hi - .5, frame); if (sign) this.box(s + p, e - p, 0, .09, hi + .06, hi + head - .16, sign); if (awn && this.r() < awn) this.awning(s + p, e - p, hi + .02, 1.3, this.awn ?? [.35, .03, .03]); }
    if (base) this.box(a, b, 0, .04, low, Math.max(F.foot(a), F.foot(b)) + .3, base); }
  end(s, z0, z1, c, right, deep = 12) { this.side(s, -deep, 0, z0, z1, c, right); }
}
