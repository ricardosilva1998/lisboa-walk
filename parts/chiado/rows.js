// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Plain house rows for any place: the houses of Rua Augusta (city/build.js) on any front line and on sloping streets, built in the page from a list of fronts. How to use it: parts/chiado/NOTES.md, "House rows".
// The browser builds them (about 11 ms a house), so a place brings a few kB of data and all places share one set of pieces and pictures. Runs in Node too (rows.check.mjs).
import * as THREE from 'three';
import { bars, sides, leaning } from '../stairs/bars.js';
import { flatWindows } from '../windows/glass.js';
import { farShops } from '../windows/far_shops.js';
import { B, hex, random, loadPieces, geometry, front, distant, windowed, others, corners, clearRooms } from '../../city/build.js';
import { addRoofs } from '../roofs/roofs.js';
import { everywhere, wearGables } from '../walls/wear.js';
import { vary, only, cellOf, cloth, fitting } from '../windows/show.js';

const TOP = 4.12, seed = s => [...s].reduce((a, c) => Math.imul(a, 31) + c.charCodeAt(0) | 0, 7), ROOM = /^(clothes|souvenir|gold|cafe|cakes|empty)d?$/;      // TOP: height of the ground floor in city/build.js; ROOM: windows with a room 7 m deep behind them
const PLASTER = ['e6d9b8', 'e9e2d0', 'd9c08a', 'dfb9a0', 'c9d3d6', 'e8e6df', 'd8cfae', 'c98f78'], TRADES = ['clothes', 'display', 'cafe', 'gold', 'clothesd', 'souvenir', 'cakes', 'display'];

// ---------- data: fills in what a front does not say
export function complete(f) {
  const r = random(seed(f.id)), L = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), band = f.band ?? TOP, z = Array.isArray(f.z) ? f.z : [f.z ?? 0], hi = Math.max(...z), base = f.base ?? Math.max((hi + Math.min(...z)) / 2, hi - band + 2.9), eave = f.eave ?? f.top - base;      // the uphill end of a ground floor keeps at least 2.9 m
  if (!(L > 1) || !(eave > band)) throw new Error(`front ${f.id}: length ${L.toFixed(1)}, eave ${eave} above its floor ${base}`);
  const n = Math.max(1, Math.round(L / (f.pitch ?? 3.1))), bays = f.bays ?? Array.from({ length: n }, (_, i) => (i + .5) * L / n), gap = bays.length > 1 ? Math.min(...bays.slice(1).map((v, i) => v - bays[i])) : L;
  const up = Math.max(1, f.upper ?? Math.round((eave - band - .6) / 3.3)), step = (eave - band - .75) / up, style = ['bars', 'lace'][Math.floor(r() * 2)];
  const floors = f.floors ?? Array.from({ length: up }, (_, k) => { const last = k === up - 1, tall = step > 3.25 && !(last && up > 2); return [band + (tall ? .28 : step > 2.9 ? .85 : .6) + k * step, tall ? 'fr' : step > 2.9 ? 're' : 'sg', tall ? k === 0 && r() < .35 ? 'c' : 'e' : null, style]; });
  const door = Math.floor(r() * bays.length), start = Math.floor(r() * 8), w = Math.min(2.2, gap - .85), h = Math.min(3.2, band - .75), shops = f.shops ?? bays.map((y, i) => i === door && bays.length > 1 ? [y, 1.3, h, 'house'] : [y, w, h, TRADES[(start + i) % 8]]);
  return { soft: .35, plaster: PLASTER[Math.floor(r() * PLASTER.length)], joinery: r() < .5 ? 'green' : 'white', rail: 'iron', wear: .15 + .35 * r(), age: ['fresh', 'streaks', 'patches', 'soot'][Math.floor(r() * 4)], roof: 'tile', dorm: [], ground: '', head: 'cut', pipe: 1 + Math.floor(r() * 2), n: Math.floor(r() * 90), no: 1 + Math.floor(r() * 90), ...f, ...(floors.length ? {} : { ac: 0 }),      // no upper floor, no air conditioner: city/build.js would look for its floor and stop
    L, z, base, band, eave, bays, floors, shops: shops.map(s => ROOM.test(s[3]) && (f.corner?.[0] && s[0] - s[1] * .66 < 1 || f.corner?.[1] && L - s[0] - s[1] * .66 < 1) ? windowed(s) : s) };      // a room right at the corner would stick out into the other street's windows
}

// House numbers as Lisbon deals them: they climb away from the river (north) or, in cross streets, to the west, odd on the left hand, even on the right; about one every 3.6 m (296 in the 550 m of Rua Augusta), so they rise along a row and never come twice. Fills f.nos, one entry a shop, for the front doors.
// A number the data give (`no`) stays: the first door has it, further doors of the same front get letters (47, 47A), in the direction in which the numbers climb
export function numbers(list, given = () => false) {
  const next = new Map(), seen = new Set(), way = new Map(), last = new Set(); for (const f of list) { const g = list.find(g => g !== f && Math.hypot(g.a[0] - f.b[0], g.a[1] - f.b[1]) < .3 && ((g.b[0] - g.a[0]) * (f.b[0] - f.a[0]) + (g.b[1] - g.a[1]) * (f.b[1] - f.a[1])) / f.L / g.L > .94); if (g && !last.has(g)) { next.set(f, g); last.add(g); } }      // fronts in one line, also a gently bent one, run the same way
  for (const f of [...list.filter(f => !last.has(f)), ...list]) { const row = []; for (let g = f; g && !seen.has(g); g = next.get(g)) { seen.add(g); row.push(g); } for (const g of row) way.set(g, [row.at(-1).b[0] - f.a[0], row.at(-1).b[1] - f.a[1]]); }
  const doors = []; for (const f of list) { f.nos = []; const u = (f.b[0] - f.a[0]) / f.L, v = (f.b[1] - f.a[1]) / f.L, [du, dv] = way.get(f), tall = Math.abs(dv) >= Math.abs(du), own = given(f), up = own ? f.no % 2 === 1 : tall ? dv > 0 : du < 0, mine = f.shops.flatMap((s, i) => s[3] === 'house' ? [[s[0], i]] : []).sort((p, q) => up ? p[0] - q[0] : q[0] - p[0]);      // up: they climb from a to b, so the houses stand on the left
    mine.forEach(([y, i], k) => { if (own) f.nos[i] = f.no + (k ? String.fromCharCode(64 + k) : ''); else { const x = f.a[0] + u * y, z = f.a[1] + v * y; doors.push({ f, i, side: +tall + 2 * up, p: tall ? z : -x, q: tall ? x : z, odd: up }); } }); }
  doors.sort((a, b) => a.p - b.p); const low = [-1, 1].map(s => Math.min(...doors.filter(d => d.side % 2 === (s > 0 ? 1 : 0)).map(d => d.p)));
  doors.forEach((d, k) => { d.no = 2 * Math.floor((d.p - low[d.side % 2]) / 3.6) + (d.odd ? 1 : 2); for (let j = k - 1; j >= 0 && d.p - doors[j].p < 40; j--) { const e = doors[j]; if (e.side === d.side && Math.abs(e.q - d.q) < 3 + d.p - e.p) d.no = Math.max(d.no, e.no + 2); } d.f.nos[d.i] = d.no; });
  return list;
}
// a room 7 m deep must not come out of another front of the list (narrow houses, wings): such a shop gets a shallow window
export function prepare(fronts) {
  // The sharp tip of one house (under 90 degrees) is a corner, whether the data say so or not: a side wall there lies in the front round the tip and closes its windows. The data name the right angles
  const row = f => { const l = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]); return [(f.b[0] - f.a[0]) / l, (f.b[1] - f.a[1]) / l]; }, tips = corners(fronts); fronts.forEach((f, i) => fronts.forEach((g, k) => { if (Math.hypot(f.b[0] - g.a[0], f.b[1] - g.a[1]) > .1 || !(Math.abs(f.top - g.top) < .6)) return; const [u, v] = row(f), [p, q] = row(g); if (u * q - v * p > .1 && u * p + v * q < 0) tips[i][1] = tips[k][0] = true; })); fronts = fronts.map((f, i) => tips[i].some((t, k) => t && !f.corner?.[k]) ? { ...f, corner: tips[i] } : f);
  const list = fronts.map(complete), beside = others(list).map(g => ({ ...g, L: Math.hypot(g.b[0] - g.a[0], g.b[1] - g.a[1]) })) /* fronts of other lists at our corners */; numbers(list, f => fronts[list.indexOf(f)].no !== undefined);
  // A shop's room is wider than its opening (.66 of the width to each side). At a corner with openings on both streets it must end behind the other one's glass (.30 m) or door (.40 m), or it stands there as a dark strip
  for (const f of list) f.shops = f.shops.map(s => { let w = s[1]; for (const [p, k, from] of [[f.a, 'b', s[0]], [f.b, 'a', f.L - s[0]]]) if (from < 2 && !/^(house|shutter)$/.test(s[3])) for (const g of [...list, ...beside]) { if (g === f || Math.hypot(g[k][0] - p[0], g[k][1] - p[1]) > .3) continue;
    const next = g.shops.filter(q => (k === 'b' ? g.L - q[0] : q[0]) < 2); const [ux, uy, vx, vy] = [f.b[0] - f.a[0], f.b[1] - f.a[1], g.b[0] - g.a[0], g.b[1] - g.a[1]], sharp = Math.max(0, -(ux * vx + uy * vy) / Math.abs(ux * vy - uy * vx));      // corners under 90 degrees: the back of the window, 1.15 m deep, comes nearer
    if (next.length) w = Math.min(w, Math.max(.7, (from - (next.some(q => q[3] === 'house') ? .4 : .3) - 1.15 * Math.min(1, sharp)) / .66)); } return w < s[1] ? [s[0], w, ...s.slice(2)] : s; });
  for (const f of list) { const u = [(f.b[0] - f.a[0]) / f.L, (f.b[1] - f.a[1]) / f.L], at = p => [(p[0] - f.a[0]) * u[0] + (p[1] - f.a[1]) * u[1], (p[1] - f.a[1]) * u[0] - (p[0] - f.a[0]) * u[1]], lines = [...list, ...beside].filter(g => g !== f && Math.hypot(g.a[0] - f.a[0], g.a[1] - f.a[1]) < g.L + f.L + 9).map(g => [at(g.a), at(g.b)]);      // y along the front, d into the house
    const through = (y0, y1) => lines.some(([[p, d], [q, e]]) => { let t0 = 0, t1 = 1; for (const [s, w, lo, hi] of [[p, q - p, y0, y1], [d, e - d, .3, 7.3]]) { if (Math.abs(w) < 1e-9) { if (s < lo || s > hi) return false; continue; } const a = (lo - s) / w, b = (hi - s) / w; t0 = Math.max(t0, Math.min(a, b)); t1 = Math.min(t1, Math.max(a, b)); } return t0 < t1; });
    f.shops = f.shops.map(s => ROOM.test(s[3]) && through(s[0] - s[1] * .66, s[0] + s[1] * .66) ? windowed(s) : s);
    const cot = (y, d) => d > .3 ? Math.min(3, Math.max(0, y / d)) : 0; f.cut = [...f.skew ?? [0, 0], f.deep ?? 11];      // skew: the outline's own side where no front of the list stands (metres inwards a metre back)
    for (const g of [...list, ...beside]) if (g !== f) { if (Math.hypot(g.b[0] - f.a[0], g.b[1] - f.a[1]) < .1) f.cut[0] = cot(...at(g.a)); if (Math.hypot(g.a[0] - f.b[0], g.a[1] - f.b[1]) < .1) { const [y, d] = at(g.b); f.cut[1] = cot(f.L - y, d); } }      // corners that are not right-angled, and houses less than 11 m deep: the back must not come out of the front round the corner
    for (const t of [.15, .5, .85]) for (const [[p, d], [q, e]] of lines) { const y = t * f.L, k = (y - p) / (q - p); if (k > 0 && k < 1 && d + (e - d) * k > .5) f.cut[2] = Math.min(f.cut[2], d + (e - d) * k); }
    // A front round a cut-off corner (it does not touch this one) lies in the line of our side wall: turn that wall in, half a metre behind the front, or it closes its windows
    for (const [[p, d], [q, e]] of lines) { if (Math.abs(e - d) < .95 * Math.hypot(q - p, e - d) || Math.hypot(p - f.L, d) < .1 || Math.hypot(q, e) < .1) continue;
      const s = e > d ? 1 : 0, in_ = v => (v = p + (q - p) * (v - d) / (e - d), s ? f.L - v : v), near = Math.max(Math.min(d, e), 0) + .8, far = Math.min(Math.max(d, e), f.cut[2]); if (far > near && Math.abs(in_(near)) < .6) f.cut[s] = Math.max(f.cut[s], Math.min(.35, Math.max((in_(near) + .5) / near, (in_(far) + .5) / far))); }
    // The plain back wall alone (hold) stops 1.5 m short of a front on the other street, or it stands in that front's doors and windows. Roof, chimneys and side walls keep the whole depth, or they are squeezed (Martim Moniz, 23 December)
    const n = Math.max(3, Math.ceil(f.L / 1.5)), fars = []; for (let i = 0; i < n; i++) { let m = 99; for (const [[p, d], [q, e]] of lines) { if (Math.hypot(q, e) < .1 || Math.hypot(p - f.L, d) < .1) continue; const y = (.08 + .84 * i / (n - 1)) * f.L, k = (y - p) / (q - p), far = d + (e - d) * k; if (k > 0 && k < 1 && far > 1) m = Math.min(m, far); } fars.push(m); }
    const far = fars.sort((a, b) => a - b)[Math.floor(n * .3)]; if (far < 99) f.hold = Math.min(f.cut[2], Math.max(far - 1.5, far / 2, 1)); }
  clearRooms(list); return list;
}

// ---------- slope: the street climbs, the first floor stays level, and the ground floor takes up the difference. Every opening has a level sill at its uphill end, one step above the pavement at the other
export function bender(f) {      // f from complete(). z: height in the frame of city/build.js -> height above f.base
  const at = y => { const u = Math.min(1, Math.max(0, y / f.L)) * (f.z.length - 1), i = Math.min(f.z.length - 2, Math.floor(u)); return (f.z.length < 2 ? f.z[0] : f.z[i] + (f.z[i + 1] - f.z[i]) * (u - i)) - f.base; };
  const doors = f.shops.map(([y, w]) => [y, w]), low = f.floors.filter(q => q[0] < f.band - 1).flatMap(q => (q[5] ?? f.bays).map(y => [Array.isArray(y) ? y[0] : y, 1.25])).filter(q => !doors.some(d => Math.abs(d[0] - q[0]) < (d[1] + q[1]) / 2)), flat = [...doors, ...low].map(([y, w]) => [Math.max(0, y - w / 2 - .2), Math.min(f.L, y + w / 2 + .2)]).sort((a, b) => a[0] - b[0]).map(([a, b]) => [a, b, Math.max(at(a), at((a + b) / 2), at(b)) + .02]), knots = [[0, at(0)], ...flat.flatMap(([a, b, g]) => [[a, g], [b, g]]), [f.L, at(f.L)]].sort((p, q) => p[0] - q[0]);
  const ground = y => { const o = flat.find(q => y >= q[0] - .001 && y <= q[1] + .001); if (o) return o[2]; if (y <= 0) return knots[0][1]; for (let i = 0; i + 1 < knots.length; i++) if (y <= knots[i + 1][0]) return knots[i][1] + (knots[i + 1][1] - knots[i][1]) * (y - knots[i][0]) / (knots[i + 1][0] - knots[i][0] || 1); return knots.at(-1)[1]; };
  const k = f.band / TOP, lift = (y, z) => { if (z >= TOP) return z - TOP + f.band; const s = z < 0 ? z : z * k; return s + ground(y) * (1 - Math.max(0, s) / f.band); };
  return { ground, lift, knots };
}
const raised = f => { const d = TOP - f.band; return d ? { ...f, band: undefined, eave: f.eave + d, floors: f.floors.map(q => [q[0] < f.band - 1 ? q[0] * TOP / f.band : q[0] + d, ...q.slice(1)]), shops: f.shops.map(s => [s[0], s[1], s[2] * TOP / f.band, ...s.slice(3)]), strings: f.strings?.map(q => q.map(v => v + d)) } : f; };      // shortcut: a low ground floor is built at 4.12 m and pressed together, letters with it; take f.band in city/build.js once it knows the field

export const within = (f, x, y, back, low) => { if (x > -.75 || !f.cut) return [x, y]; const X = Math.max(x, .1 - (back && f.hold || f.cut[2])), [in0, in1] = low && f.cover || [0, 0], a = -X * f.cut[0], b = f.L + X * f.cut[1], mid = (a + b) / 2, lo = a > b ? a : Math.min(mid, a + in0), hi = a > b ? b : Math.max(mid, b - in1);      // low: in the ground floor, where the windows round the corner look in
  return [X, lo > hi ? (lo + hi) / 2 : Math.min(hi, Math.max(lo, y))]; };
function bendWall(g, f, b) {      // the wall mesh, and a new foot in the ground, cut at every opening
  const p = g.attributes.position, m = g.attributes.normal; for (let i = 0; i < p.count; i++) { const z = p.getZ(i); p.setZ(i, b.lift(p.getY(i), z)); p.setXY(i, ...within(f, p.getX(i), p.getY(i), p.getX(i) < -10.9 && m.getX(i) < -.99, z < TOP - .01)); }
  const ks = b.knots.filter((q, i, a) => !i || q[0] - a[i - 1][0] > .001), n0 = p.count, foot = p.array.length && ks.length - 1; let from = 0, lit = -1; for (let i = 0; i < n0; i++) if (Math.abs(p.getX(i) - .045) < .001 && g.attributes.uv.getY(i) >= 0 && g.attributes.acol.getW(i) > lit) { from = i; lit = g.attributes.acol.getW(i); }      // the least shaded vertex of the ground floor's face lends its colour: the first one can lie in a dark door corner
  const add = { position: [], normal: [], acol: [], akind: [], uv: [] }, idx = [...g.index.array], C = g.attributes.acol.array.slice(4 * from, 4 * from + 4), K = g.attributes.akind.array.slice(4 * from, 4 * from + 4), H = f.eave + .7;
  for (let i = 0; i < foot; i++) { const [y0, z0] = ks[i], [y1, z1] = ks[i + 1], n = n0 + 8 * i; for (const [x, y, z, up] of [[.102, y0, z0 - 1.4, 0], [.102, y1, z1 - 1.4, 0], [.102, y1, z1, 0], [.102, y0, z0, 0], [.102, y0, z0, 1], [.102, y1, z1, 1], [-.05, y1, z1, 1], [-.05, y0, z0, 1]]) { add.position.push(x, y, z); add.normal.push(1 - up, 0, up); add.acol.push(...C); add.akind.push(...K); add.uv.push(y / f.L, .30 / H); } idx.push(n, n + 1, n + 2, n, n + 2, n + 3, n + 4, n + 5, n + 6, n + 4, n + 6, n + 7); }      // flush with the plinth (.10): further back it is a black slit under every sill
  for (const name in add) { const a = g.attributes[name], all = new a.array.constructor(a.array.length + add[name].length); all.set(a.array); all.set(add[name], a.array.length); g.setAttribute(name, new THREE.BufferAttribute(all, a.itemSize, a.normalized)); }
  g.setIndex(idx); g.computeBoundingSphere(); return g;
}
// f.open [y0, y1, z]: from y0 to y1 along the front, up to height z, nothing of the house: a front modelled on its own stands there
function cutOut(g, y0, y1, top) {
  const names = Object.keys(g.attributes), A = names.map(n => g.attributes[n]), out = names.map(() => []), I = g.index.array, idx = []; let n = 0;
  const vert = i => A.flatMap(a => Array.from({ length: a.itemSize }, (_, k) => a.array[a.itemSize * i + k])), at = names.indexOf('position'), o = A.slice(0, at).reduce((s, a) => s + a.itemSize, 0);
  const side = (poly, axis, v, keep) => { const r = []; poly.forEach((p, i) => { const q = poly[(i + 1) % poly.length], a = keep * (p[o + axis] - v), b = keep * (q[o + axis] - v); if (a >= 0) r.push(p); if (a * b < 0) { const t = a / (a - b); r.push(p.map((x, k) => x + (q[k] - x) * t)); } }); return r; };
  const add = poly => { if (poly.length < 3) return; for (const p of poly) { let k = 0; names.forEach((_, j) => { for (let c = 0; c < A[j].itemSize; c++) out[j].push(p[k++]); }); } for (let i = 2; i < poly.length; i++) idx.push(n, n + i - 1, n + i); n += poly.length; };
  for (let t = 0; t < I.length; t += 3) { const tri = [vert(I[t]), vert(I[t + 1]), vert(I[t + 2])]; add(side(tri, 1, y0, -1)); add(side(tri, 1, y1, 1)); const mid = side(side(tri, 1, y0, 1), 1, y1, -1); add(side(mid, 2, top, 1)); }
  names.forEach((name, j) => g.setAttribute(name, new THREE.BufferAttribute(new A[j].array.constructor(out[j]), A[j].itemSize, A[j].normalized))); g.setIndex(idx); g.computeBoundingSphere();
}
export function* house(f, P) {      // like front() of city/build.js, with true heights: walls, copies and signs stand on the slope
  const h = yield* front(raised(f), P), b = bender(f), back = h.M.clone().invert(), local = new THREE.Matrix4(), M = h.M.clone(); M.elements[13] += f.base;
  bendWall(h.full, f, b); yield; bendWall(h.light, f, b); yield;
  for (const q of h.list) { if (!P[q.name]) { if (!q.name.startsWith('end_')) throw new Error(`front ${f.id}: there is no piece "${q.name}" (city/shared/pieces.json)`); q.name = 'end_bars'; }
    local.multiplyMatrices(back, q.m); const e = local.elements, y = e[13], z = e[14]; let k = 1;      // e[8..10] is the copy's own height axis
    if (z < TOP) { if (Math.abs(z) < .001) k = (f.band - b.ground(y)) / TOP; else if (/^(pipe|end_|run_|fr$|re$|lo$|sg$|mz$|bk$|br|hb$)/.test(q.name)) k = (b.lift(y, z + e[10]) - b.lift(y, z)) / e[10]; e[14] = b.lift(y, z); if (q.name === 'pipe' && z < .001) k = (b.lift(y, e[10]) - e[14]) / e[10]; } else e[14] = z - TOP + f.band;
    for (let i = 8; i < 11; i++) e[i] *= k; q.m = new THREE.Matrix4().multiplyMatrices(M, local); q.at.setFromMatrixPosition(q.m); }
  for (const s of h.signs) { const p = s.geometry.attributes.position; for (let i = 0; i < p.count; i += 4) { let y = 0, z = 0; for (let j = 0; j < 4 && i + j < p.count; j++) { y += p.getY(i + j) / 4; z += p.getZ(i + j) / 4; } const up = b.lift(y, z) - z; for (let j = 0; j < 4 && i + j < p.count; j++) p.setZ(i + j, p.getZ(i + j) + up); } }      // four corners move together: a sign stays level
  if (f.balustrade) { const n = Math.max(1, Math.round(f.L)); for (let i = 0; i < n; i++) { const m = new THREE.Matrix4().makeScale(1, f.L / n, 1).setPosition(.2, (i + .5) * f.L / n, f.eave + .4).premultiply(M); h.list.push({ name: 'run_turned', m, look: [.66, .63, .56, .5], at: new THREE.Vector3().setFromMatrixPosition(m) }); } }      // stone balustrade on the roof's edge, in front of a mansard
  if (f.open) { const [y0, y1, z] = f.open, top = z - f.base, gone = (y, h) => y > y0 - .1 && y < y1 + .1 && h < top, c = new THREE.Vector3(), inv = M.clone().invert(); cutOut(h.full, y0, y1, top); cutOut(h.light, y0, y1, top);
    h.list = h.list.filter(q => { c.copy(q.at).applyMatrix4(inv); return !gone(c.y, c.z); }); h.signs = h.signs.filter(s => { s.geometry.computeBoundingBox(); s.geometry.boundingBox.getCenter(c); return !gone(c.y, c.z); }); }
  h.M = M; h.mid = new THREE.Vector3(-5, f.L / 2, 8).applyMatrix4(M); return h;
}

// ---------- from far: painted windows, all houses in one mesh
const asked = new URLSearchParams(globalThis.location?.search ?? '').has('windows');      // ?windows: the new windows in every row, to look at
// The far balcony of city/build.js is only its handrail (x = .5, marked by abar: metres along, 1 below, 2 above). Here the handrail reaches down to the slab, and what lies between the bars is left out; too thin to see, they become an even grain. No triangle more; a material without this draws the handrail alone, as before
function flatBars(m) {
  m.onBeforeCompile = s => { const put = (t, a, b) => { if (!t.includes(a)) throw new Error('rows: shader of the far railing changed: ' + a); return t.replace(a, b); };
    s.vertexShader = put(put(s.vertexShader, '#include <common>', '#include <common>\nattribute vec2 abar; varying vec2 vBar;'), '#include <begin_vertex>', '#include <begin_vertex>\n vBar = abar; if (abar.y > .5 && abar.y < 1.5) transformed.y -= .9;');
    s.fragmentShader = put(put(s.fragmentShader, '#include <common>', '#include <common>\nvarying vec2 vBar;'), '#include <clipping_planes_fragment>', /* glsl */`#include <clipping_planes_fragment>
      if (vBar.y > .5) { float up = vBar.y - 1., px = max(fwidth(vBar.x), 1e-4), off = abs(fract(vBar.x / .115) - .5) * .115, a = mix(clamp((.012 - off) / px + .5, 0., 1.), .21, smoothstep(.04, .10, px)), phase = 0.;
        a = max(a, min(.55, .21 * (.5 + .45 * sqrt(1. / pow(max(.08, abs(dot(normalize(vViewPosition), normalize(vNormal)))), 2.) - 1.))) * smoothstep(.03, .08, px)); if (up > .95 || up > .06 && up < .10) a = 1.;      // along the street the bars close up, as in parts/stairs/bars.js
        #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS > 0
          phase = directionalLightShadows[0].shadowRadius;      // app/main.js: another grain in every frame
        #endif
        if (fract(52.9829189 * fract(dot(gl_FragCoord.xy + 5.588238 * phase, vec2(.06711056, .00583715)))) > a) discard; }`); };
  m.customProgramCacheKey = () => 'far bars'; return m;
}
export function farMesh(list, defines, across = 0) {      // across: metres to the houses opposite: windows with rooms, frames and depth (parts/windows); 0: dark squares
  const pos = [], nor = [], col = [], idx = [], win = [], wid = [], bar = [], spans = [], v = new THREE.Vector3(), n1 = new THREE.Vector3(), srgb = c => (c / 255) ** 2;
  for (const f of list) { const { geometry: g, M, wins } = distant(raised(f)), b = bender(f), p = g.attributes.position, n = g.attributes.normal, c = g.attributes.acol, n0 = pos.length / 3; M.elements[13] += f.base; let rails = 0;
    for (let i = 0; i < p.count; i++) { let z = b.lift(p.getY(i), p.getZ(i)); if (p.getZ(i) < .001) z -= .8; v.set(...within(f, p.getX(i), p.getY(i), p.getX(i) < -10.9 && n.getX(i) < -.99), z).applyMatrix4(M); pos.push(v.x, v.y, v.z); v.fromBufferAttribute(n, i).transformDirection(M); nor.push(v.x, v.y, v.z); col.push(srgb(c.array[4 * i]), srgb(c.array[4 * i + 1]), srgb(c.array[4 * i + 2])); if (p.getX(i) === .5) bar.push(p.getY(i), rails++ % 4 < 2 ? 1 : 2); else bar.push(0, 0); }
    spans.push([idx.length, idx.length + g.index.count]); if (across) { const a = win.length; for (let i = 0; i < p.count; i++) { win.push(0, 0, 0, 0); wid.push(0); } for (const q of wins) for (let k = 0; k < 4; k++) { const i = q.at + k; win.splice(a + 4 * i, 4, k === 1 || k === 2 ? q.w : 0, k > 1 ? q.h : 0, q.w, q.h); wid[a / 4 + i] = q.id; } }
    const bars = new Set(across ? wins.map(q => q.from + 6) : []); g.index.array.forEach((v, i) => idx.push(n0 + (bars.has(i - i % 6) ? 0 : v))); g.dispose();
    for (const [a, e, lo, hi, o, c0, c1] of farShops(raised(f), GOODS)) { const k = pos.length / 3; idx.push(k, k + 1, k + 2, k, k + 2, k + 3); n1.set(1, 0, 0).transformDirection(M);      // shop openings: door, shutter or window instead of distant()'s black rectangle
      for (const [y, z] of [[a, lo], [e, lo], [e, hi], [a, hi]]) { v.set(...within(f, o, y), b.lift(y, z)).applyMatrix4(M); pos.push(v.x, v.y, v.z); nor.push(n1.x, n1.y, n1.z); col.push(...z === lo ? c0 : c1); bar.push(0, 0); if (across) { win.push(0, 0, 0, 0); wid.push(0); } } } spans.at(-1)[1] = idx.length; }      // the painted bars shrink to a point: who counts triangles per house still counts right
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('abar', new THREE.Float32BufferAttribute(bar, 2)); g.setIndex(idx);
  const m = new THREE.Mesh(g, flatBars(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .85 }))); Object.assign(m.material.defines, defines); if (across) { g.setAttribute('awin', new THREE.Float32BufferAttribute(win, 4)); g.setAttribute('awid', new THREE.Float32BufferAttribute(wid, 1)); flatWindows(m.material, across); } m.name = 'rows_far'; m.userData.spans = spans; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; return m;
}
// With option reach: every house as a box of at most 16 triangles, windows and doors in one small picture (the grid of the Bairro Alto: 11,000 instead of 128,000). Seen from about 100 m and from the air
const CLAY = hex('b4694a'), BARE = [99, 99, 99] /* only a triangle over the next house: no rain runs */, ROWS = 15;      // cells of the picture from below: plain wall, doors, six floors with balcony, seven without (the first of them has the cornice)
function facade() {
  const c = new OffscreenCanvas(128, 128 * ROWS), x = c.getContext('2d'), box = (row, u, v, w, h, colour) => { x.fillStyle = colour; x.fillRect(u * 51, 128 * (ROWS - row) - (v + h) * 43, w * 51, h * 43); };      // metres in a cell of 2.5 by 3
  x.fillStyle = '#dedede'; x.fillRect(0, 0, 128, 128 * ROWS); box(1, .55, 0, 1.4, 2.75, '#fff'); box(1, .7, 0, 1.1, 2.6, '#33383a');
  for (let r = 2; r < ROWS; r++) { const low = r < 8 ? .25 : .7, h = r < 8 ? 2.2 : 1.7; box(r, .6, low - .12, 1.3, h + .27, '#fff'); box(r, .75, low, 1, h, '#3f4446'); box(r, 1.22, low, .06, h, '#e6e6e2'); box(r, .75, low + h * .68, 1, .06, '#e6e6e2'); if (r < 8) { box(r, .35, 0, 1.8, .2, '#fff'); box(r, .35, .2, 1.8, .85, 'rgba(24,26,28,.45)'); box(r, .35, 1.02, 1.8, .06, '#1b1d1f'); } if (r === 8) box(r, 0, 2.75, 2.5, .25, '#fff'); }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
export function paintMesh(list, defines) {
  const pos = [], nor = [], col = [], uv = [], down = [], idx = [], spans = [], p = new THREE.Vector3(), q = new THREE.Vector3(), sq = (c, k) => c.map(v => (v * k) ** 2 / .73);      // .73: the picture's wall is grey, so that window frames can be lighter than it
  for (const f of list) {
    const from = idx.length, u = [(f.b[0] - f.a[0]) / f.L, (f.b[1] - f.a[1]) / f.L], L = f.L, T = f.base + f.eave, foot = [f.z[0] - .8, f.z.at(-1) - .8], mid = f.base + f.band, n = f.bays.length, up = Math.min(6, f.floors.length), rx = -Math.min(5, .45 * f.cut[2]), R = T + (f.roof === 'mansard' ? 4.6 : 2.9), wall = sq(hex(f.plaster).map((v, i) => f.tiles ? .56 * v + .44 * hex(f.tiles[1])[i] : v), .7), gable = sq(hex('cfc7b4'), .8), tile = f.roof === 'attic' ? [.005, .005, .007] : sq(CLAY, .8);
    const at = (o, y, z, back) => { const [d, w] = within(f, o, y, back, back); return [f.a[0] + u[0] * w + u[1] * d, z, -(f.a[1] + u[1] * w - u[0] * d)]; }, face = (pts, c, cells, low = []) => { const i0 = pos.length / 3, P = pts.map(v => at(...v)); p.fromArray(P[1]).sub(q.fromArray(P[0])); const e = new THREE.Vector3().fromArray(P[2]).sub(q); p.cross(e).normalize(); P.forEach((v, i) => { down.push(low[i] ?? 0); pos.push(...v); nor.push(p.x, p.y, p.z); col.push(...c); uv.push(...cells ? [i % 3 ? cells[0] : 0, (i > 1 ? cells[2] : cells[1]) / ROWS] : [.5, .5 / ROWS]); }); for (let i = 2; i < P.length; i++) idx.push(i0, i0 + i - 1, i0 + i); };
    face([[0, 0, foot[0]], [0, L, foot[1]], [0, L, mid], [0, 0, mid]], wall, [n, 1, 2]); face([[0, 0, mid], [0, L, mid], [0, L, T], [0, 0, T]], wall, [n, 9 - up, 9]); face([[-11, L, foot[1], 1], [-11, 0, foot[0], 1], [-11, 0, T, 1], [-11, L, T, 1]], gable, [n, ROWS - up - 1, ROWS]);      // 1: not in the windows of the house behind or round the corner, which may be built while this one is still painted, because nobody sees its front
    face([[0, 0, T], [0, L, T], [rx, L, R], [rx, 0, R]], tile); face([[rx, 0, R], [rx, L, R], [-11, L, T], [-11, 0, T]], tile);
    const [c0, c1] = [0, 1].map(i => f.corner?.[i] || f.cover[i] && !f.slant[i]); face([...c1 ? [] : [[0, L, foot[1]], [-11, L, foot[1]]], [-11, L, T], [rx, L, R], [0, L, T]], gable, null, c1 ? BARE : [T - foot[1], T - foot[1]]); face([[0, 0, T], [rx, 0, R], [-11, 0, T], ...c0 ? [] : [[-11, 0, foot[0]], [0, 0, foot[0]]]], gable, null, c0 ? BARE : [0, 0, 0, T - foot[0], T - foot[0]]); spans.push([from, idx.length]);
  }
  const g = new THREE.BufferGeometry(); for (const [k, a, s] of [['position', pos, 3], ['normal', nor, 3], ['color', col, 3], ['uv', uv, 2], ['gableDown', down, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, s)); g.setIndex(idx);
  const m = new THREE.Mesh(g, wearGables(new THREE.MeshStandardMaterial({ vertexColors: true, map: facade(), roughness: .85 }))); Object.assign(m.material.defines, defines); m.name = 'rows_far'; m.userData.spans = spans; m.castShadow = m.receiveShadow = true; m.matrixAutoUpdate = false; return m;
}
export const walls = list => list.map(f => ({ ax: f.b[0], ay: f.b[1], bx: f.a[0], by: f.a[1], z0: Math.min(...f.z) - 1, z1: f.base + f.eave }));

export const ROOMS = ['display', 'clothes', 'clothesd', 'souvenir', 'souvenird', 'gold', 'goldd', 'cafe', 'cafed', 'cakes', 'cakesd', 'empty'];      // cells of data/rooms.webp (rooms.mjs)
const WARES = /^(cakes|gold|souvenir|display|show|tops|cafe|clothes)d?[+=]?$/, RAIL = /^(run|bal|bow)_/;      // goods behind glass and lace railings are the dearest pieces: full only from close by
export function lamps({ solid: d }) {      // lights in the shop: the pieces come almost black behind the glass, figures stood before nothing. Colours are the square root of the light. Warm back wall, brighter towards the top; the rest twice as light
  let back = 1e9; const n = d.pos.length / 3, room = i => d.kind[4 * i + 2] === 2 && d.pos[3 * i] < -.4; for (let i = 0; i < n; i++) if (room(i)) back = Math.min(back, d.pos[3 * i]);
  for (let i = 0; i < n; i++) if (room(i)) { const wall = d.pos[3 * i] < back + .05 && d.nor[3 * i] > .5, up = .030 + .045 * Math.min(1, Math.max(0, d.pos[3 * i + 2] / 3)); for (let k = 0; k < 3; k++) d.col[4 * i + k] = wall ? 255 * Math.sqrt(up * [1, .84, .62][k]) : Math.max(d.col[4 * i + k], Math.min(88, d.col[4 * i + k] * 1.42)); }
}
export function flatWare({ solid: d }) {      // a shop window from further off: its frame, and one dark sheet where the shop was
  const idx = [], n = d.pos.length / 3; let y0 = 1e9, y1 = -1e9, z1 = -1e9; for (let i = 0; i < d.idx.length; i += 3) { const t = [d.idx[i], d.idx[i + 1], d.idx[i + 2]]; if (!t.every(v => d.pos[3 * v] > -.36)) continue; idx.push(...t); for (const v of t) { y0 = Math.min(y0, d.pos[3 * v + 1]); y1 = Math.max(y1, d.pos[3 * v + 1]); z1 = Math.max(z1, d.pos[3 * v + 2]); } }
  const add = { pos: [-.35, y0, 0, -.35, y1, 0, -.35, y1, z1, -.35, y0, z1], nor: [1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0], col: [68, 57, 46, 255], kind: [0, 235, 0, 0], uv: new Array(8).fill(0) }; for (const k of ['col', 'kind']) add[k] = [0, 1, 2, 3].flatMap(() => add[k]);
  const out = { ...d, idx: Uint32Array.from([...idx, n, n + 1, n + 2, n, n + 2, n + 3]) }; for (const k in add) { out[k] = new d[k].constructor(d[k].length + add[k].length); out[k].set(d[k]); out[k].set(add[k], d[k].length); } return { solid: out };
}

// shortcut: the plain eave tile (26 m and more away) in city/shared/pieces.bin.gz is inside out, so you see the sky between cornice and roof; city/pieces.py eave() has its faces the wrong way round. Turns only faces that look back or down, so it does nothing once that is repaired
export function mend(P) {
  const { pos, nor, idx } = P.eave[1].solid, at = (i, k) => pos[3 * i + k], turned = new Set();
  for (let t = 0; t < idx.length; t += 3) { const [a, b, c] = idx.subarray(t, t + 3); if (Math.max(at(a, 0), at(b, 0), at(c, 0)) < .4) continue;      // the cornice's top board
    const [u, v] = [b, c].map(i => [0, 1, 2].map(k => at(i, k) - at(a, k))), out = u[1] * v[2] - u[2] * v[1] + u[0] * v[1] - u[1] * v[0]; if (out >= 0) continue; idx[t + 1] = c; idx[t + 2] = b; for (const i of [a, b, c]) turned.add(i); }
  for (const i of turned) for (let k = 0; k < 3; k++) nor[3 * i + k] *= -1;
  const d = P.eave[1].solid, n = pos.length / 3, last = 4 * (n - 1), more = { pos: [], nor: [], col: [], kind: [], uv: [] };      // dark boards behind the tiles' edge and under them: you looked in below the edge and between the rows too
  for (const [nx, nz, q] of [[1, 0, [[.42, -.1], [.42, .032]]], [.46, .89, [[.42, -.002], [-.55, .5]]]]) for (const [y, e] of [[-.5375, 0], [.5375, 0], [.5375, 1], [-.5375, 1]]) { more.pos.push(q[e][0], y, q[e][1]); more.nor.push(nx, 0, nz); more.col.push(70, 46, 34, 150); more.kind.push(...d.kind.subarray(last, last + 4)); more.uv.push(0, 0); }
  for (const k in more) { const all = new d[k].constructor(d[k].length + more[k].length); all.set(d[k]); all.set(more[k], d[k].length); d[k] = all; } const all = new Uint32Array(idx.length + 12); all.set(idx); all.set([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7].map(i => n + i), idx.length); d.idx = all;
  return P;
}

// ---------- what all places share: pieces, pictures, materials. Loaded once, with the first place that comes near
let common;
const get = (u, as) => fetch(u).then(r => { if (!r.ok) throw new Error(`${u}: ${r.status}`); return r[as](); });
function share(defines) {
  return common ??= (async () => {
    const { solid, glass, windows, shared, sign } = await import('../../city/look.js'), tex = (u, srgb) => new THREE.TextureLoader().loadAsync(u).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; });
    const [P, rooms, wares, signs, ...grain] = await Promise.all([loadPieces(get).then(mend).then(bars), shared.rooms.value ?? tex('/city/shared/interiors_c.webp'), shared.wares.value ?? tex('/city/shared/wares_c.webp'), tex('/city/shared/signs.webp', true), ...(shared.detail.value ? [] : ['stone', 'plaster', 'clay', 'wood'].map(n => get(`/city/shared/${n}.webp`, 'blob').then(createImageBitmap)))]);
    let detail = shared.detail.value; if (!detail) { const n = 1024, all = new Uint8Array(16 * n * n), x = new OffscreenCanvas(n, 3 * n).getContext('2d', { willReadFrequently: true });      // the same array of grain pictures as in city/main.js
      grain.forEach((im, k) => { x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, n, 3 * n).data; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = 4 * (k * n * n + j * n + i); for (let c = 0; c < 3; c++) all[o + c] = d[4 * ((3 * n - 1 - (c * n + j)) * n + i)]; all[o + 3] = 255; } });
      detail = new THREE.DataArrayTexture(all, n, n, 4); detail.wrapS = detail.wrapT = THREE.RepeatWrapping; detail.minFilter = THREE.LinearMipmapLinearFilter; detail.magFilter = THREE.LinearFilter; detail.generateMipmaps = true; detail.anisotropy = 8; detail.needsUpdate = true; }
    const swap = (s, a, b) => { const t = s.replace(a, b); if (t === s) throw new Error('city/look.js changed: ' + String(a).slice(0, 60)); return t; }, own = { detail: { value: detail }, wares: { value: wares }, rooms: { value: rooms } };
    const here = m => { Object.assign(m.defines, defines); const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.customProgramCacheKey = () => key + 'rows'; m.onBeforeCompile = (s, r) => { was(s, r); Object.assign(s.uniforms, own);      // Rua Augusta's light volume belongs to its axis. Here: the page's own sky light, less of it deep down between houses, and what the street throws back
      s.fragmentShader = swap(swap(swap(s.fragmentShader, /vec3 volume\(vec3 w, vec3 n\) \{[\s\S]*?\n\}/, 'vec3 volume(vec3 w, vec3 n) { return mix(vec3(.30, .27, .22), vec3(.34, .40, .50), n.y * .5 + .5); }'), /return PI \* 1\.25 \* volume\([^;]*;\s*\}\s*vec3 skyIrradiance\( const in vec3 normal \) \{/, ''), /reflectVec = around\(vW, reflectVec\);|\{ float t = acrossStreet\(vW\), side[\s\S]*?smoothstep\(16\., 20\., hit\.y\)\)\); \}/, ''); }; return m; };
    for (const [name, lods] of Object.entries(P)) { if (!Array.isArray(lods)) continue; if (WARES.test(name)) lods.forEach(lamps);
      if (/^goldd?$/.test(name)) { const d = lods[1].solid, keep = []; for (let i = 0; i < d.idx.length; i += 3) { const t = [d.idx[i], d.idx[i + 1], d.idx[i + 2]]; if (!t.every(v => d.pos[3 * v] > -2.9 && d.pos[3 * v] < -2.5 && d.pos[3 * v + 2] > 2 && d.pos[3 * v + 2] < 2.32)) keep.push(...t); } d.idx = Uint32Array.from(keep); }      // its lamp shades have 6 triangles left and look like black arrows
      if (WARES.test(name) && lods.length < 3) lods[2] = flatWare(lods[1]); if (/^(parasol|awning|cloth)$/.test(name)) for (const l of lods) for (let k = l.solid?.kind, i = 0; i < k?.length; i += 4) if (k[i + 3]) k[i + 2] = 3;      // cloth lets light through
      if (/^(run|bal|bow)_/.test(name) && lods.length < 3) { const d = lods[1].solid, [y0, y1] = [1e9, -1e9].map((v, s) => { for (let i = 1; i < d.pos.length; i += 3) v = s ? Math.max(v, d.pos[i]) : Math.min(v, d.pos[i]); return v; }); let o1 = -1e9; for (let i = 0; i < d.pos.length; i += 3) o1 = Math.max(o1, d.pos[i]); o1 -= .07; const idx = []; for (let i = 0; i < d.idx.length; i += 3) if ([0, 1, 2].every(j => d.pos[3 * d.idx[i + j] + 2] < .001)) idx.push(...d.idx.slice(i, i + 3));      // third level of a railing: its slab and a sheet with holes
        const cover = 255 * (name.endsWith('turned') ? .45 : .30); lods[2] = { solid: { ...d, idx: Uint32Array.from(idx) }, veil: { pos: new Float32Array([o1, y0, 0, o1, y1, 0, o1, y1, 1, o1, y0, 1]), nor: new Float32Array([1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0]), col: Uint8Array.from({ length: 16 }, (_, i) => i % 4 === 3 ? cover : 255), kind: Uint8Array.from({ length: 16 }, (_, i) => [0, 120, 0, 255][i % 4]), uv: new Uint16Array(8), idx: Uint32Array.from([0, 1, 2, 0, 2, 3]) } }; lods[2].veil = sides(lods[2].veil, name); } }
    const pane = new THREE.MeshPhysicalMaterial({ roughness: .03, ior: 1.9, transparent: true, opacity: .12, color: 0, depthWrite: false }); Object.assign(pane.defines, defines);
    const lattice = new THREE.MeshStandardMaterial({ map: ironwork(), alphaHash: true, roughness: 1, side: THREE.DoubleSide }); Object.assign(lattice.defines, defines); leaning(lattice, 'picture');
    return { P, looks: { lattice, solid: here(solid()), worn: here(solid({}, undefined, undefined, undefined, 1)), veil: leaning(here(solid({ VEIL: '' })), 'veil'), glass: here(glass()), pane }, windows: across => here(windows(across)), sign: here(sign(signs)), wall: (dirt, w, t, much) => here(solid({ FACADE: '' }, dirt, w, t, much)) };
  })();
}

// option dense, for copies of the shared pieces under the name with '+', so that other places keep theirs.
// Railings: every iron bar 1 cm thicker and matte (at a flat angle it mirrored the sky and went white); further off the slab and a cut-out picture of the ironwork, the same black, whole balconies alike
function bold(P, name) {
  if (P[name + '+']) return;
  const fat = d => { const pos = d.pos.slice(), kind = d.kind.slice(); for (let i = 0; i < pos.length / 3; i++) if (pos[3 * i + 2] > .01) { for (let k = 0; k < 3; k++) pos[3 * i + k] += .006 * d.nor[3 * i + k]; if (kind[4 * i + 3]) kind[4 * i + 1] = 255; } return { ...d, pos, kind }; };
  const d = P[name][1].solid, idx = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (let i = 0; i < d.idx.length; i += 3) { const t = [d.idx[i], d.idx[i + 1], d.idx[i + 2]]; if (t.every(v => d.pos[3 * v + 2] < .001)) idx.push(...t); else for (const v of t) if (d.pos[3 * v + 2] > .01) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], d.pos[3 * v + k]); hi[k] = Math.max(hi[k], d.pos[3 * v + k]); } }
  const quads = [[hi[0], lo[1], hi[0], hi[1]], ...(name.startsWith('run_') ? [] : [[lo[0], lo[1], hi[0], lo[1]], [hi[0], hi[1], lo[0], hi[1]]])], s = { pos: [], nor: [], col: [], kind: [], uv: [], idx: [] };      // front, and the two sides of a balcony
  quads.forEach(([x0, y0, x1, y1], n) => { const w = Math.hypot(x1 - x0, y1 - y0); s.pos.push(x0, y0, 0, x1, y1, 0, x1, y1, hi[2], x0, y0, hi[2]); for (let i = 0; i < 4; i++) { s.nor.push(1, 0, 0); s.col.push(255, 255, 255, 255); s.kind.push(0, 255, 0, 0); } s.uv.push(0, 0, w / .5, 0, w / .5, 1, 0, 1); s.idx.push(...[0, 1, 2, 0, 2, 3].map(i => i + 4 * n)); });
  const lattice = { pos: new Float32Array(s.pos), nor: new Float32Array(s.nor), col: new Uint8Array(s.col), kind: new Uint8Array(s.kind), uv: new Float32Array(s.uv), idx: Uint32Array.from(s.idx) }, far = { solid: { ...d, idx: Uint32Array.from(idx) }, lattice };
  P[name + '+'] = [{ ...P[name][0], solid: fat(P[name][0].solid) }, far, far];
}
// shop windows from further off: the lit room as a flat picture of about 40 triangles: back wall as bright as in lamps(), floor in the dark, and the goods of the trade as plain shapes, so that nothing jumps when the real goods take over
const GOODS = {      // [middle across 0..1, width in metres, from, to in metres, colour in square roots of light]
  display: () => [.3, .68].flatMap((y, i) => [[y, .34, 1.15, 1.72, i ? [118, 114, 104] : [52, 66, 92]], [y, .24, .42, 1.15, i ? [40, 42, 48] : [104, 98, 86]], [y, .14, 1.76, 1.98, [112, 104, 94]]]),
  clothes: () => [[.5, 2.1, 1.70, 1.73, [40, 40, 42]], ...[[104, 52, 44], [44, 58, 84], [112, 106, 92], [58, 80, 62], [96, 82, 44], [70, 48, 66], [48, 50, 54]].map((c, i) => [.16 + i * .113, .23, .78 - (i % 3) * .12, 1.68, c])],
  souvenir: () => [.55, 1.05, 1.55].flatMap((z, k) => [[.5, 2.3, z - .04, z, [72, 60, 46]], ...[[112, 46, 36], [48, 76, 104], [116, 108, 88], [110, 90, 40], [54, 86, 64]].map((c, i, a) => [.15 + i * .175, .3, z, z + .2 + .1 * ((i + k) % 3), a[(i + 2 * k) % 5]])]),
  gold: () => [.7, 1.2, 1.7].flatMap(z => [[.5, 2.3, z - .03, z, [78, 74, 66]], ...[.16, .33, .5, .67, .84].map((y, i) => [y, .2, z, z + .22, i % 2 ? [118, 96, 44] : [34, 32, 38]])]),
  cafe: () => [[.5, 2.5, .12, .98, [58, 41, 33]], [.5, 2.5, .98, 1.03, [110, 102, 90]], [.5, 1.9, 1.62, 1.66, [58, 44, 34]], ...[.2, .35, .5, .65, .8].map((y, i) => [y, .16, 1.66, 1.92, i % 2 ? [66, 88, 70] : [112, 100, 78]]), [.28, .22, 1.03, 1.3, [104, 104, 102]]],
};
GOODS.show = () => []; GOODS.tops = GOODS.clothes;      // show: ten displays in one piece, beyond `wares` only the lit room
GOODS.cakes = () => [[.5, 2.5, .12, .7, [92, 82, 68]], [.5, 2.5, .7, 1.2, [84, 74, 60]], ...[.14, .26, .38, .5, .62, .74, .86].map((y, i) => [y, .22, .78, .9 + .05 * (i % 2), [122, 92, 44]]), [.5, 2.5, 1.2, 1.24, [112, 108, 100]], [.35, 1.2, 1.7, 2.1, [98, 40, 36]]];
function glow(P, name) {
  if (P[name + '+']) return;
  const d = P[name][2].solid, n = d.pos.length / 3, [y0, y1, z1] = [d.pos[3 * n - 11], d.pos[3 * n - 8], d.pos[3 * n - 4]], add = { pos: [], nor: [], col: [], kind: [], uv: [] }, idx = [...d.idx];      // the last four corners are flatWare's sheet
  const wall = z => { const up = .030 + .045 * Math.min(1, z / 3); return [1, .84, .62].map(k => 255 * Math.sqrt(up * k)); }, floor = [50, 42, 34];
  const quad = (x, a, b, lo, hi, c0, c1 = c0) => { const k = n + add.pos.length / 3; idx.push(k, k + 1, k + 2, k, k + 2, k + 3); add.pos.push(x, a, lo, x, b, lo, x, b, hi, x, a, hi); add.col.push(...c0, 255, ...c0, 255, ...c1, 255, ...c1, 255); for (let i = 0; i < 4; i++) { add.nor.push(1, 0, 0); add.kind.push(0, 235, 2, 0); add.uv.push(0, 0); } };
  const a = y0 + .06, b = y1 - .06; quad(-.345, a, b, .02, .5, floor, floor); quad(-.345, a, b, .5, z1 - .04, wall(.5), wall(z1));
  for (const [y, w, lo, hi, c] of GOODS[name in GOODS ? name : name.slice(0, -1)]()) { const m = a + (b - a) * y; quad(-.335, Math.max(a, m - w / 2), Math.min(b, m + w / 2), lo, Math.min(hi, z1 - .06), c.map(v => v * .74), c.map(v => v * .9)); }
  const solid = { ...d, idx: Uint32Array.from(idx) }; for (const k in add) { solid[k] = new d[k].constructor(d[k].length + add[k].length); solid[k].set(d[k]); solid[k].set(add[k], d[k].length); }
  P[name + '+'] = [P[name][0], P[name][1], { solid }];
}
// option street, for copies under the name with '=': metres to the houses opposite. Shop glass then mirrors them (a painted row of houses, sunlit where the sun stands behind the shop, the sky over their roofs), the rooms behind are darker,
// and from 16 m on a shop is its frame and one sheet '=sheet' with the picture of its room (data/rooms.webp) and the same mirror: the goods are never drawn with few triangles
function mirrored(P, name) {
  if (P[name + '=']) return;
  const [full, , flat] = P[name], d = full.solid, col = d.col.slice(), idx = flat.solid.idx.slice(0, -6); for (let i = 0; i < col.length; i += 4) if (d.kind[i + 2] === 2) for (let k = 0; k < 3; k++) col[i + k] *= .84;      // the last two triangles are flatWare's sheet
  const frame = { solid: { ...flat.solid, idx } }; P[name + '='] = [{ ...full, solid: { ...d, col } }, frame];
  P['=sheet'] ??= (room => [{}, { room }])({ pos: new Float32Array([-.35, -1.1, 0, -.35, 1.1, 0, -.35, 1.1, 3.3, -.35, -1.1, 3.3]), nor: new Float32Array([1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0]), col: new Uint8Array(16).fill(255), kind: new Uint8Array(16), uv: new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), idx: Uint32Array.from([0, 1, 2, 0, 2, 3]) });
}
function mirror(defines, street, rooms, shows) {      // shows: clearer glass and the sheet of parts/windows/data/rooms.webp, eight rows, whose alpha says where a cloth colour goes
  const m = new THREE.MeshStandardMaterial({ color: 0, roughness: .04, transparent: !rooms, depthWrite: !!rooms }); Object.assign(m.defines, defines, rooms ? { ROOM: '', OPAQUE: '' } : {}); m.customProgramCacheKey = () => 'rowsmirror' + !!rooms + (shows ? 's' : '');
  m.onBeforeCompile = s => { s.uniforms.street = { value: street }; if (rooms) s.uniforms.rooms = { value: rooms };
    const swap = (t, ...pairs) => { for (let i = 0; i < pairs.length; i += 2) { if (!t.includes(pairs[i])) throw new Error('shader hook missing: ' + pairs[i]); t = t.replace(pairs[i], pairs[i + 1]); } return t; };
    s.vertexShader = swap(s.vertexShader, '#include <common>', '#include <common>\nattribute vec4 alook; varying vec3 vW; varying vec2 vRoom; flat varying vec4 vLook;', '#include <project_vertex>', '#include <project_vertex>\n vW = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz; vRoom = uv; vLook = alook;');
    s.fragmentShader = swap(s.fragmentShader, '#include <common>', `#include <common>
varying vec3 vW; varying vec2 vRoom; flat varying vec4 vLook; uniform float street; uniform sampler2D rooms;
${shows ? cloth : ''}float bar(float x, float a, float b, float e) { return smoothstep(a - e, a + e, x) * smoothstep(b + e, b - e, x); }
vec3 opposite(vec3 H, float u, float h, float e, float sunny, vec3 sun) {      // the row of houses across the street, as soft as a pane shows it: u along, h up, e softness in metres
  float id = floor(u / 13.), r = fract(sin(id * 12.99) * 43758.5), floor_ = fract((h - 4.3) / 3.3), up = smoothstep(4., 4.4, h), across = abs(fract(u / 3.1) - .5) * 3.1;
  vec3 wall = r < .3 ? vec3(.66, .56, .36) : r < .55 ? vec3(.66, .63, .56) : r < .8 ? vec3(.62, .58, .48) : vec3(.60, .47, .38);
  float open = mix(bar(across, -1., 1.05, e) * bar(h, .1, 3.2, e), bar(across, -1., .55, e) * bar(floor_ * 3.3, .55, 2.7, e), up);
  vec3 c = mix(wall, vec3(.05, .055, .06), open * .9); c = mix(c, vec3(.12), up * bar(floor_ * 3.3, .0, .42, e) * .45);
  return c * (vec3(.40, .43, .48) + sun * sunny);
}`, '#include <opaque_fragment>', `
  { vec3 V = normalize(vW - cameraPosition), N = normalize((vec4(normal, 0.) * viewMatrix).xyz); if (dot(N, V) > 0.) N = -N; float cosV = min(abs(dot(N, V)), 1.), F = ${shows ? '.055 + .945' : '.10 + .90'} * pow(1. - cosV, 5.);
    vec3 T = normalize(cross(vec3(0., 1., 0.), N)); N = normalize(N + T * (vLook.w - .5) * .02 + .003 * vec3(sin(vW.z * 2.1 + vW.y * 1.3), sin(vW.y * 2.7 + vW.x), sin(vW.x * 2.3 + vW.y * 1.1)));
    vec3 R = reflect(V, N); float far = street / max(dot(R, N), .05), base = clamp(cameraPosition.y - 1.6, vW.y - 3.4, vW.y); vec3 H = vW + R * far; float h = H.y - base, u = dot(H, T), e = .16 + .02 * far;
    vec3 sun = vec3(0.); float shade = 0.;
#if NUM_DIR_LIGHTS > 0
    { vec3 S = normalize((vec4(directionalLights[0].direction, 0.) * viewMatrix).xyz); float on = dot(-N, S); shade = 17. - street * S.y / max(on, .06); sun = directionalLights[0].color * max(on, 0.) * RECIPROCAL_PI; }
#endif
    vec3 sky = vec3(.55, .72, 1.);
#ifdef USE_ENVMAP
    sky = getIBLRadiance(-V, normal, .12);
#endif
    vec3 street_ = opposite(H, u, h, e, smoothstep(shade - 1.5, shade + 1.5, h), sun), ground = vec3(.40, .38, .34) * (vec3(.42) + .3 * sun);
    vec3 seen = mix(mix(ground, street_, smoothstep(-e, e, h)), sky, smoothstep(17. - e, 17. + e, h));
#ifdef ROOM
    vec3 d = V; float into = max(-dot(d, N), .25); vec2 q = clamp(vRoom + vec2(dot(d, T), d.y * .6) / into * .10, .012, .988); vec2 cell = vLook.rg;      // the back wall shifts against the frame as one walks past
    const vec2 GRID = vec2(4., ${shows ? '8.' : '3.'}); vec4 pic = textureGrad(rooms, (cell + q) / GRID, dFdx(vRoom) / GRID, dFdy(vRoom) / GRID); vec3 room = pow(pic.rgb, vec3(2.2)) * vLook.b${shows ? ' * mix(vec3(1.), clothOf(vLook.a, (q.x - .5) * 2.2, abs(cell.y - 5.) < .5 && cell.x > 1.5 ? cell.x + 1. : 2.), clamp(2. - 2. * pic.a, 0., 1.))' : ''}; float lamp = smoothstep(.12, .3, max(room.r, max(room.g, room.b)));
    room = mix(vec3(dot(room, vec3(.3, .5, .2))), room, mix(.75, 1., lamp)) * mix(1.95, 4., lamp);
    outgoingLight = mix(room, seen, F); diffuseColor.a = 1.;
#else
    outgoingLight = seen; diffuseColor.a = F;
#endif
  }
#include <opaque_fragment>`); };
  return m;
}
function ironwork() {      // half a metre of railing: two bars, two rails, scrolls between
  const c = new OffscreenCanvas(128, 256), x = c.getContext('2d'); x.strokeStyle = '#101314'; x.lineWidth = 9; x.beginPath(); for (const u of [5, 69]) { x.moveTo(u, 0); x.lineTo(u, 256); } x.stroke(); x.lineWidth = 16; x.beginPath(); for (const v of [8, 248]) { x.moveTo(0, v); x.lineTo(128, v); } x.stroke(); x.lineWidth = 7; for (const [u, v, r] of [[37, 70, 28], [37, 128, 26], [37, 186, 28], [101, 128, 26]]) { x.beginPath(); x.arc(u, v, r, 0, Math.PI * 2); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

// ---------- a place's rows in the scene
const much = f => { if (f.age === 'fresh') return .15; const k = random(seed('wear' + f.id))() + .6 * (f.wear - .55); return k < .22 ? .3 : k < .6 ? .85 : 1.6; };      // wear of the wall (parts/walls/wear.js): a third nearly clean, a third medium, a third strong; `wear` in houses.json shifts it
const D1 = 26, D2 = 95, D3 = 200, DW = 45, DP = 110, SMALL = /^(pipe|blind|flowers|urn|cartouche|swag|rail|console|table|cloth|setting|chair|drain|screen|note|board)/;
// scene.userData.defines: the walk's kit.defines, without which nothing here gets a sun shadow; a page without a kit needs none
const away = (f, e) => { const [ax, ay] = f.a, u = f.b[0] - ax, v = f.b[1] - ay, t = Math.min(1, Math.max(0, ((e.x - ax) * u + (-e.z - ay) * v) / (f.L * f.L))); return Math.hypot(ax + u * t - e.x, ay + v * t + e.z); };      // metres on the ground from the eye to a front
// Is a front hidden from this eye? Seen from behind, or other fronts stand before its whole upper edge (what lies lower is hidden too).
export function cover(list) {
  const F = list.map(f => [f.a[0], f.a[1], f.b[0], f.b[1], f.base + f.eave, f]); const about = new WeakMap();
  return (f, eye) => { let near = about.get(eye); if (!near) about.set(eye, near = F.filter(g => away(g[5], eye) < 160)); const [ax, ay] = f.a, [bx, by] = f.b, ex = eye.x, ey = -eye.z, ez = eye.y, top = f.base + f.eave + 1.5; if ((bx - ax) * (ey - ay) - (by - ay) * (ex - ax) > .3 * f.L) return true;      // the street lies on the right of a -> b
    const n = Math.max(2, Math.ceil(f.L / 4)); for (let i = 0; i <= n; i++) { const s = .02 + .96 * i / n, px = ax + (bx - ax) * s - ex, py = ay + (by - ay) * s - ey; let shut = false;
      for (const [cx, cy, dx, dy, h] of near) { const u = dx - cx, v = dy - cy, k = px * v - py * u; if (Math.abs(k) < 1e-9) continue; const t = ((cx - ex) * v - (cy - ey) * u) / k; if (t < .001 || t > .985) continue; const w = ((cx - ex) * py - (cy - ey) * px) / k; if (w > 0 && w < 1 && ez + (top - ez) * t < h) { shut = true; break; } }
      if (!shut) return false; } return true; };
}
export function addRows(scene, fronts, { wear = everywhere ? 1 : 0 /* dirt and wear of parts/walls: 1 as in the photos, .5 half, 0 as before; every house gets its own share */, dirt = .5, near = 28, dense = false, wares = DW, dress = null, shows = 1 /* ten displays, chosen by the shop's sign, and clearer shop glass (parts/windows/show.js); 0: the same two dummies in every window */, street = 0, roofs = null /* list from parts/roofs/make.py: the fronts it names get those roofs */, windows = asked ? street || 11 : 0, reach = 0 } = {}) {      // reach: for places with hundreds of fronts: only houses the visitor can see within so many metres are built and drawn in detail (and all within 45 m), the others stay painted; 0 = all.  windows: metres to the houses opposite, for the upstairs windows of parts/windows, 0 = the old glass. street: metres to the houses opposite, which shop glass then mirrors, 0 = as in Rua Augusta. dress(h, P): a place's own changes to a house after house() and before its meshes are made; new pieces go into P under new names only, P is shared by all places. wares: metres beyond which goods behind glass are one flat sheet. dense: black railings that stay whole far off, lit shop windows. fronts: see NOTES.md. near: metres to which a wall is drawn in full, railings 6 m less. dirt: size of the dirt pictures, 1 = Rua Augusta's 48 pixels a metre
  const defines = scene.userData.defines ?? {}, own = new Set(roofs?.flatMap(r => r.fronts)), roofing = roofs && addRoofs(scene, roofs, { defines }); if (roofs) fronts = fronts.map(f => own.has(f.id) ? { ...f, bare: true } : f); if (wear) fronts = fronts.map(f => ({ ...f, ends: .35 })); if (shows) fronts = fronts.map(fitting); const list = windows ? prepare(fronts).map(f => ({ ...f, windows })) : prepare(fronts), far = reach ? paintMesh(list, defines) : farMesh(list, defines, windows), group = new THREE.Group(), houses = [], buckets = new Map(), extras = []; let ready = null, job = 0, eye0 = null, mirrors = null, panes = null, painted = '', work = null; const coming = new Set();      // coming: built, the wall is still being painted
  const all = far.geometry.index.array.slice(), covers = cover(list), memo = new Map(); let eyes = [], stale = false; const hides = f => { let v = memo.get(f); if (v === undefined) memo.set(f, v = eyes.every(e => covers(f, e))); return v; }, stand = (eye, was) => { const d = was && was.distanceTo(eye); eyes = d > .1 && d < 8 ? [eye, eye.clone().lerp(was, -2.5 / d)] : [eye]; memo.clear(); };      // a house must also be hidden from 2.5 m further on: it is ready before you turn the corner
  scene.add(far); group.name = 'rows'; group.visible = false; scene.add(group);
  const bucket = (P, looks, name, lod, part) => { const key = name + lod + part; let b = buckets.get(key); if (!b) buckets.set(key, b = { key, g: geometry(P[name][lod][part]), look: looks[wear && part === 'solid' ? 'worn' : part], cast: part === 'solid' && !name.startsWith('show') /* its shadow would hold all ten */, size: 0 }); return b; };
  function fill(eye, { P, looks }) {
    let changed = false; const lists = new Map(), visit = q => { const d = q.at.distanceTo(eye), lods = P[q.name], lod = Math.min(lods.length - 1, d < (WARES.test(q.name) || q.name === '=sheet' ? 16 : RAIL.test(q.name) ? near - 6 : D1) ? 0 : d < (WARES.test(q.name) ? wares : RAIL.test(q.name) ? 58 : D2) ? 1 : 2); if (d > D3 || d >= D2 && SMALL.test(q.name)) return; for (const part in lods[lod]) if (part !== 'fac') { const b = bucket(P, looks, q.name, lod, part); let l = lists.get(b); if (!l) lists.set(b, l = []); l.push(q); } };
    for (const h of houses) { const gap = Math.max(0, h.mid.distanceTo(eye) - h.span), step = reach && hides(h.f) ? 2 : gap < near ? 0 : gap < DP ? 1 : 2; if (step < 2) h.list.forEach(visit);      // beyond DP a front is its painted far version
      if (h.step !== step) { h.step = step; [h.fullMesh, h.lightMesh, h.painted].forEach((o, i) => { if (o) o.visible = i === step; }); changed = true; } for (const o of h.boards) { const on = step < 2 && !(dense && gap > 60); if (o.visible !== on) { o.visible = on; changed = true; } } } extras.forEach(visit);
    if (reach) { const done = new Set(houses.filter(h => h.step < 2).map(h => h.f)), key = list.map(f => +done.has(f)).join(''); if (key !== painted) { painted = key; const ix = far.geometry.index; let n = 0; far.userData.spans.forEach(([a, b], i) => { if (key[i] === '0') { ix.array.set(all.subarray(a, b), n); n += b - a; } }); far.geometry.setDrawRange(0, n); ix.needsUpdate = true; changed = true; } }      // one painted mesh for all, without the houses that stand there in detail
    for (const b of buckets.values()) { const l = lists.get(b) ?? []; if (l.length > b.size) { if (b.m) { group.remove(b.m); b.m.dispose(); } b.size = Math.ceil(l.length * 1.3) + 4; b.m = new THREE.InstancedMesh(b.g, b.look, b.size); b.m.name = b.key; b.tint = new THREE.InstancedBufferAttribute(new Float32Array(4 * b.size), 4); b.g.setAttribute('alook', b.tint); b.m.matrixAutoUpdate = false; b.m.castShadow = b.cast; b.m.receiveShadow = true; group.add(b.m); changed = true; }
      if (!b.m) continue; b.m.count = l.length; b.m.visible = l.length > 0; if (!l.length) continue; if (/^show.*solid/.test(b.key)) only(b.g, l); l.forEach((q, i) => { q.m.toArray(b.m.instanceMatrix.array, 16 * i); b.tint.array.set(q.look, 4 * i); }); b.m.instanceMatrix.needsUpdate = b.tint.needsUpdate = true; b.m.computeBoundingSphere(); }
    return changed;
  }
  async function make(f, c, my, clock, later) {      // later: the pictures of the walls, painted by a worker (city/build.js); with its picture the house comes in
    const steps = house(f, c.P); let s; while (!(s = steps.next()).done) if (performance.now() - clock.t > (globalThis.walk?.covered ? 40 : 6)) { await new Promise(requestAnimationFrame); clock.t = performance.now(); } if (my !== job) return;
    const h = s.value; h.f = f; dress?.(h, c.P); if (shows) { vary(h, f, c.P); if (street) mirrored(c.P, 'display'); /* a place may still set single windows of the old kind (Chiado's tower) */ } if (street) for (const k of ['full', 'light']) { const a = h[k].attributes.akind.array; for (let i = 1; i < a.length; i += 4) if (a[i] === 89 && a[i - 1] === 0) a[i] = 200; }      // painted boards: at a flat angle the shiny paint mirrored the sky and went white
    if (dense) for (const q of [...h.list]) if (RAIL.test(q.name) || WARES.test(q.name)) { const shop = street && WARES.test(q.name); (RAIL.test(q.name) ? bold : shop ? mirrored : glow)(c.P, q.name);
    if (shop) { const k = Math.max(0, ROOMS.indexOf(q.name)); h.list.push({ ...q, name: '=sheet', look: [...(shows && /^(show|topsd?)$/.test(q.name) ? cellOf(q) : [k % 4, 2 - Math.floor(k / 4)]), .72 + .26 * q.look[3], q.look[3]] }); } q.name += shop ? '=' : '+'; }
    coming.add(f); later.push(h.dirt.texture(dirt).catch(e => { console.error(`rows: ${f.id} stays without dirt`, e); const plain = new THREE.DataTexture(new Uint8Array([224, 224, 224, 255]), 1, 1); plain.needsUpdate = true; return plain; }).then(pic => {      // in the order the pictures are ready; full() puts them back into list order
      if (my !== job) return pic.dispose(); coming.delete(f); stale = true; const look = c.wall(pic, h.wall, h.tiles, wear && (f.peel || f.scrawl) ? { much: wear * much(f), peel: f.peel, scrawl: f.scrawl } : wear * much(f));
    for (const k of ['full', 'light']) { const o = h[k + 'Mesh'] = new THREE.Mesh(h[k], look); o.matrixAutoUpdate = false; o.matrix.copy(h.M); o.castShadow = o.receiveShadow = true; group.add(o); } h.fullMesh.visible = false; if (!reach) { h.painted = farMesh([f], defines, windows); h.painted.material.dispose(); h.painted.material = far.material; h.painted.visible = false; group.add(h.painted); } h.boards = []; h.pic = pic;
    for (const { name, geometry } of h.signs) { const o = new THREE.Mesh(geometry, c.sign); o.name = name; o.matrixAutoUpdate = false; o.matrix.copy(h.M); o.receiveShadow = true; group.add(o); h.boards.push(o); } h.dirt = null; houses.push(h); }));
  }
  function inOrder() { const nth = new Map(list.map((f, i) => [f, i])), at = new Map(houses.sort((g, h) => nth.get(g.f) - nth.get(h.f)).flatMap(h => [h.fullMesh, h.lightMesh, h.painted, ...h.boards]).map((o, i) => [o, i])); group.children.sort((a, b) => (at.get(a) ?? 1e9) - (at.get(b) ?? 1e9)); }      // thinner(), gather() and Fanqueiros' blocks find a house by its place in the list. Without this, flat houses stood right beside you (27 December)
  function drop(h) { for (const o of [h.fullMesh, h.lightMesh, ...h.boards]) { group.remove(o); o.geometry.dispose(); } h.fullMesh.material.dispose(); h.pic.dispose(); houses.splice(houses.indexOf(h), 1); }
  const wanted = eye => { const up = new Set([...houses.map(h => h.f), ...coming]), l = []; for (const f of list) if (!up.has(f)) { const d = away(f, eye); if (d < 45 || d < reach && !hides(f)) l.push([d, f]); } return l.sort((a, b) => a[0] - b[0]).map(q => q[1]); };
  const fetch_ = (c, my) => work ??= (async () => { await null; const clock = { t: performance.now() }; let at = null, l = []; const later = []; try { while (my === job) { if (at !== eyes[0]) { at = eyes[0]; l = wanted(at); } const f = l.shift(); if (f) await make(f, c, my, clock, later); else if (later.length) { await Promise.all(later.splice(0)); at = null; } else break; } } finally { work = null; } })();      // the nearest first, from where the visitor stands by then. await null: with nothing to do it would end before work is set, and work would stay set for ever
  const api = { list, walls: walls(list), extras, group, far, busy: () => !!work,
    // copies of any shared piece (lamp, parasol, table, chair ...) at x, y, z, turned: api.spot('parasol', x, y, z, 0, { tint: [r, g, b] })
    spot(name, x, y, z, turn = 0, { s = 1, tint = [1, 1, 1] } = {}) { const m = new THREE.Matrix4().makeRotationZ(turn).scale(new THREE.Vector3(s, s, s)).premultiply(new THREE.Matrix4().makeBasis(new THREE.Vector3(1, 0, 0), new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, 1, 0))).setPosition(B(x, y, z)); extras.push({ name, m, look: [...tint, Math.abs(Math.sin(x * 12.9 + y * 78.2)) * 9 % 1], at: B(x, y, z) }); },
    full(eye) { return ready ??= (async () => { const my = ++job, all = await share(defines), c = { ...all, looks: { ...all.looks, ...(windows && { glass: panes ??= all.windows(windows) }), ...(street && (mirrors ??= { pane: mirror(defines, street, null, shows), room: mirror(defines, street, await new THREE.TextureLoader().loadAsync(shows ? '/parts/windows/data/rooms.webp' : new URL('./data/rooms.webp', import.meta.url).href), shows) })) } };
      if (reach) { await work; if (eye) { stand(eye.clone()); await fetch_(c, my); } } else { const clock = { t: performance.now() }, later = []; for (const f of list) { await make(f, c, my, clock, later); if (my !== job) return; } await Promise.all(later); inOrder(); } if (my !== job) return;
      api.common = c; eye0 = null; if (eye) api.update(eye); group.visible = true; roofing?.full(); far.visible = !!reach; })(); },
    light() { job++; coming.clear(); for (const h of houses) h.pic.dispose(); group.traverse(o => { if (!o.isMesh) return; o.geometry.dispose(); o.dispose?.(); if (o.material.uniforms || o.material.defines?.FACADE !== undefined) o.material.dispose(); }); group.clear(); houses.length = 0; buckets.clear(); ready = null; group.visible = false; far.visible = true; roofing?.light(); if (reach) { far.geometry.index.array.set(all); far.geometry.index.needsUpdate = true; far.geometry.setDrawRange(0, Infinity); painted = ''; } },
    update(eye) { if (!api.common || !reach && !houses.length || !stale && eye0 && eye0.distanceTo(eye) < 2) return false;
      stale = false; if (reach) { if (!eye0 || eye0.distanceTo(eye) >= .5) { stand(eye.clone(), eye0); eye0 = eye.clone(); } for (const h of [...houses]) if (away(h.f, eye) > reach * 1.25) drop(h); if (!work && wanted(eye).length) fetch_(api.common, job); } else eye0 = eye.clone();
      return fill(eye, api.common); },
    dispose() { api.light(); roofing?.dispose(); scene.remove(far, group); far.geometry.dispose(); far.material.map?.dispose(); far.material.dispose(); for (const m of Object.values(mirrors ?? {})) m.dispose(); panes?.dispose(); } };
  return api;
}
