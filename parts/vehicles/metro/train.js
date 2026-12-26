// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The metro train of the green line (series ML97/ML99): one unit of three cars, used twice, 97 m, plain code like the station (parts/metro/kit.js), no Blender, no live lights.
// Metres in the train: x forwards, y left, z up from the platform (car floor 0, rail -0.86). Measured in Wikimedia photos 086 (side), 090 and 077 (front), 075, 056, 096 (cache/metro/photos): 137 pixels a metre in 086.
// No operator's name or logo. One shader for everything: it knows the station's two lines of lamps, so steel, paint and glass mirror the real lamps.
import * as THREE from 'three';
import { where, next, LENGTH, MIDDLE, FROM, TO } from './run.js';
import { metroSound } from './sound.js';

export const CAR = 16.2; const SLIDE = .78, HALF = .87, WAIST = .77, TOP = 2.31, WIDE = 1.395, RAIL = -.86;
const FLAT = 0, STEEL = 1, RIBS = 1.5, PAINT = 2, GLASS = 3, GLOW = 4, LAMP = 6, LAMP2 = 7;      // LAMP: white at the head of the train, red at its tail, off between the units; LAMP2: only white
const out = z => z < WAIST ? WIDE : WIDE - (z - WAIST) * .095;      // half the width at a height: upright to the waist, then leaning in
const lin = hex => { const c = new THREE.Color(hex); return [c.r, c.g, c.b]; };
const C = Object.fromEntries(Object.entries({ steel: 0xb3bac0, dull: 0x6b6f72, blue: 0x4a7bb0, red: 0xb52a20, black: 0x0b0c0e, rubber: 0x17181a, dark: 0x24262a, iron: 0x3a3835, wall: 0x9db9c6, ceil: 0xb9c0c2, floor: 0x55575a, cork: 0xb58a55, shell: 0xa81c20, white: 0xdfe3e4, panel: 0xc3d3d0, tube: 0xc6cacc, desk: 0x8d8570, lamp: 0xffffff }).map(([k, v]) => [k, lin(v)]));

// the middle line of a seat from its front lip to the top of its back: forwards, up, light (dark in the bend)
const SEAT = [[.215, .405, .8], [.2, .436, 1], [.15, .448, 1], [0, .443, .92], [-.095, .436, .78], [-.15, .446, .58], [-.183, .49, .62], [-.198, .555, .8], [-.214, .66, .95], [-.236, .8, 1], [-.25, .89, 1], [-.262, .945, .95]];

// ---------- collecting triangles
class Heap {
  p = []; n = []; c = []; u = []; k = []; i = [];
  add(points, normals, faces, { c, k = FLAT, ins = 0, uv, shade = 1, shades }) { const b = this.p.length / 3; points.forEach((q, j) => { this.p.push(...q); this.n.push(...(normals.length === 1 ? normals[0] : normals[j])); const l = shades ? shades[j] : shade; this.c.push(c[0] * l, c[1] * l, c[2] * l); this.u.push(...(uv ? uv[j] : [.01, .99])); this.k.push(k, ins); }); for (const f of faces) this.i.push(b + f[0], b + f[1], b + f[2]); }
  geometry() { const g = new THREE.BufferGeometry(), set = (n, a, s) => g.setAttribute(n, new THREE.Float32BufferAttribute(a, s)); set('position', this.p, 3); set('normal', this.n, 3); set('tint', this.c, 3); set('uv', this.u, 2); set('kind', this.k, 2); g.setIndex(this.i); return g; }
}
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], unit = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); };
const rounded = (x, z, w, h, r, n = 5) => { const o = []; [[1, 1], [-1, 1], [-1, -1], [1, -1]].forEach(([a, b], q) => { for (let i = 0; i <= n; i++) { const t = (q + i / n) * Math.PI / 2; o.push([x + a * (w / 2 - r) + r * Math.cos(t), z + b * (h / 2 - r) + r * Math.sin(t)]); } }); return o; };
const rect = (x0, x1, z0, z1) => [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];

function tools(H, G, put) {      // put: moves a point (or a direction) of the car into the train
  const P = q => put(q, 0), N = q => put(q, 1), heap = o => o.k === GLASS ? G : H;
  const T = {
    raw(points, normals, faces, o) { heap(o).add(points.map(P), normals.map(N), faces, o); },
    quad(a, b, c, d, o) { heap(o).add([a, b, c, d].map(P), [N(unit(cross(sub(b, a), sub(d, a))))], [[0, 1, 2], [0, 2, 3]], o); },
    box(x0, x1, y0, y1, z0, z1, o) { const v = (i, j, k) => [i ? x1 : x0, j ? y1 : y0, k ? z1 : z0]; for (const [a, b, c, d] of [[[0, 0, 0], [0, 1, 0], [0, 1, 1], [0, 0, 1]], [[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]], [[0, 1, 0], [1, 1, 0], [1, 1, 1], [0, 1, 1]], [[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]]]) T.quad(v(...a), v(...b), v(...c), v(...d), o); },
    // a flat piece with holes, drawn in (x, z) and laid on the side wall, off metres outside its skin
    sheet(outline, holes, s, off, o) { const v = l => l.map(([x, z]) => new THREE.Vector2(x, z)), all = [outline, ...holes].flat(), f = THREE.ShapeUtils.triangulateShape(v(outline), holes.map(v)), on = ([x, z]) => [x, s * (out(z) + off), z], slope = z => .095 * Math.min(1, Math.max(0, (z - .3) / .95)); heap(o).add(all.map(on).map(P), all.map(q => N(unit([0, s, slope(q[1])]))), f, o); },
    // the strip round an outline from one depth to another: window frames, door edges
    rim(outline, s, a, b, o) { outline.forEach((q, i) => { const r = outline[(i + 1) % outline.length], on = ([x, z], d) => [x, s * (out(z) + d), z]; T.quad(on(q, a), on(r, a), on(r, b), on(q, b), o); }); },
    bar(a, b, r, o, n = 8, open) { const d = unit(sub(b, a)), e = unit(cross(d, Math.abs(d[2]) > .9 ? [1, 0, 0] : [0, 0, 1])), f = cross(d, e), pts = [], nrm = [], fs = []; for (let i = 0; i <= n; i++) { const t = i / n * 2 * Math.PI, m = [0, 1, 2].map(k => e[k] * Math.cos(t) + f[k] * Math.sin(t)); for (const q of [a, b]) { pts.push(P(q.map((v, k) => v + m[k] * r))); nrm.push(N(m)); } if (i < n) fs.push([2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2]); } heap(o).add(pts, nrm, fs, o); if (!open) for (const [q, s] of [[a, -1], [b, 1]]) heap(o).add([q, ...Array.from({ length: n }, (_, i) => { const t = i / n * 2 * Math.PI; return [0, 1, 2].map(k => q[k] + r * (e[k] * Math.cos(t) + f[k] * Math.sin(t))); })].map(P), [N(d.map(v => v * s))], Array.from({ length: n }, (_, i) => [0, 1 + i, 1 + (i + 1) % n]), o); },
    // a curved patch on the front: outline in (y, z) filled with rings towards its middle, at depth f(y, z, how far out 0..1)
    patch(outline, f, rings, o) { const cy = (Math.min(...outline.map(q => q[0])) + Math.max(...outline.map(q => q[0]))) / 2, cz = (Math.min(...outline.map(q => q[1])) + Math.max(...outline.map(q => q[1]))) / 2, m = outline.length, pts = [], nrm = [], fs = [];
      const at = (y, z, s) => [f(y, z, s), y, z]; for (const s of rings) outline.forEach(([y, z], j) => { const A = outline[(j + m - 3) % m], B = outline[(j + 3) % m], g = [B[1] - A[1], A[0] - B[0]], away = g[0] * (y - cy) + g[1] * (z - cz);      // how far out changes across the outline, not away from the middle
        const Y = cy + (y - cy) * s, Z = cz + (z - cz) * s, e = .004, w = (a, b) => { const y1 = Y + a, z1 = Z + b, d = a * g[0] + b * g[1]; return at(y1, z1, s + d / away); }; pts.push(at(Y, Z, s)); nrm.push(unit(cross(sub(w(e, 0), w(-e, 0)), sub(w(0, e), w(0, -e))))); });
      for (let r = 0; r + 1 < rings.length; r++) for (let j = 0; j < m; j++) { const a = r * m + j, b = r * m + (j + 1) % m; fs.push([a, b, b + m], [a, b + m, a + m]); } heap(o).add(pts.map(P), nrm.map(N), fs, o); },
  }; return Object.assign(T, { put, H, G });
}

const WINDOW = { z0: .83, z1: 1.94 }, baysOf = cab => cab ? [-2.80, 2.41] : [-2.705, 2.705]; export const doorsOf = cab => cab ? [-5.41, -.195, 5.02] : [-5.41, 0, 5.41];      // in a cab car the doors stand a little closer: room for the driver's door (photo 075)
const leafHole = x => rounded(x, 1.405, .4, 1.07, .17);

function car(T, L, cab) {
  const front = cab ? 7.5 : 7.85, back = -7.85, DOORS = doorsOf(cab), bays = baysOf(cab), wins = [...bays.map(x => [x, 2.35]), [-7.29, .83], ...(cab ? [] : [[7.29, .83]])], steel = { c: C.steel, k: STEEL }, inside = (c, shade = 1, k = FLAT) => ({ c, k, ins: 1, shade });
  const edges = [back, ...DOORS.flatMap(d => [d - HALF, d + HALF]), front];
  for (const s of [1, -1]) {
    for (let e = 0; e < edges.length; e += 2) {      // the wall between two doors
      const x0 = edges[e], x1 = edges[e + 1], here = wins.filter(([x]) => x > x0 && x < x1).map(([x, w]) => rounded(x, (WINDOW.z0 + WINDOW.z1) / 2, w, WINDOW.z1 - WINDOW.z0, .12));
      const crew = cab && e === 6 ? [6.67, 7.29] : null, spans = crew ? [[x0, crew[0]], [crew[1], x1]] : [[x0, x1]];
      for (const [a, b] of spans) { T.sheet(rect(a, b, -.02, WAIST), [], s, 0, { c: C.steel, k: RIBS }); T.sheet(rect(a, b, WAIST, 2.02), here, s, 0, steel); }
      if (crew) { T.sheet(rect(...crew, .05, WAIST), [], s, .012, { c: C.blue, k: PAINT }); const hole = rounded(6.98, 1.36, .34, 1.12, .14); T.sheet(rect(...crew, WAIST, 2.02), [hole], s, .012, { c: C.blue, k: PAINT }); T.sheet(hole, [], s, .004, { c: C.black, k: PAINT }); T.box(6.74, 6.86, s * 1.40, s * 1.425, .92, .95, { c: C.tube, k: STEEL }); for (const x of [6.70, 7.33]) T.bar([x, s * 1.45, .1], [x, s * 1.45, .95], .014, { c: C.tube, k: STEEL }); }
      T.sheet(rect(x0, x1, 2.02, 2.16), [], s, -.02, { c: C.rubber }); for (const z of [2.045, 2.105]) T.box(x0 + .06, x1 - .06, s * (out(z) - .02), s * (out(z) + .004), z, z + .022, { c: C.dull, k: STEEL }); for (const x of [x0, x1 - .06]) T.sheet(rect(x, x + .06, 2.02, 2.16), [], s, 0, steel);
      T.sheet(rect(x0, x1, -.02, 2.12), here, s, -.09, inside(C.wall));
      for (const h of here) { const grow = d => { const cx = (Math.min(...h.map(q => q[0])) + Math.max(...h.map(q => q[0]))) / 2, w = Math.max(...h.map(q => q[0])) - cx; return rounded(cx, (WINDOW.z0 + WINDOW.z1) / 2, 2 * (w + d), WINDOW.z1 - WINDOW.z0 + 2 * d, .12 + d); };
        T.sheet(grow(.018), [grow(-.022)], s, .006, { c: C.rubber }); T.rim(h, s, .004, -.09, { c: C.dark, ins: .5 }); T.sheet(h, [], s, -.012, { c: C.black, k: GLASS });
        const [x, w] = [h.reduce((a, q) => a + q[0], 0) / h.length, Math.max(...h.map(q => q[0])) - Math.min(...h.map(q => q[0]))]; T.box(x - w / 2, x + w / 2, s * (out(1.68) - .02), s * (out(1.68) + .006), 1.665, 1.695, { c: C.dull, k: STEEL }); if (w > 1) T.box(x - .012, x + .012, s * (out(1.8) - .02), s * (out(1.8) + .004), 1.69, 1.93, { c: C.dull, k: STEEL }); }
    }
    for (const d of DOORS) {
      for (const x of [d - HALF, d + HALF]) T.quad([x, s * WIDE, -.02], [x, s * (WIDE - .1), -.02], [x, s * (out(2.16) - .1), 2.16], [x, s * out(2.16), 2.16], { c: C.dull, k: STEEL, ins: .5 });
      T.box(d - HALF, d + HALF, s * 1.28, s * 1.4, -.05, 0, { c: C.dull, k: STEEL }); T.quad([d - HALF, s * out(2.16), 2.16], [d + HALF, s * out(2.16), 2.16], [d + HALF, s * 1.15, 2.16], [d - HALF, s * 1.15, 2.16], { c: C.dark, ins: .5 });
      T.sheet(rect(d - HALF, d + HALF, 2.0, 2.12), [], s, -.1, inside(C.wall, .9));
      for (const q of [-1, 1]) {      // two leaves; they hang outside the skin and slide along it
        const D = L[s > 0 ? (q > 0 ? 1 : 0) : 2], a = q > 0 ? d + .012 : d - .87, b = q > 0 ? d + .87 : d - .012, x = d + q * .44, h = leafHole(x), blue = { c: C.blue, k: PAINT };
        D.sheet(rect(a, b, .01, WAIST), [], s, .055, blue); D.sheet(rect(a, b, WAIST, 2.15), [h], s, .055, blue); D.sheet(rect(a, b, .01, WAIST), [], s, .02, inside(C.wall, .85)); D.sheet(rect(a, b, WAIST, 2.15), [h], s, .02, inside(C.wall, .85));
        const e = rect(a, b, .01, 2.15); D.rim([...e.slice(0, 2), [b, WAIST], ...e.slice(2), [a, WAIST]], s, .055, .02, { c: C.blue, k: PAINT, shade: .6 }); D.rim(h, s, .055, .02, { c: C.rubber }); D.sheet(h, [], s, .04, { c: C.black, k: GLASS });
        for (const [z0, z1] of [[.01, WAIST], [WAIST, 2.15]]) D.sheet(rect(q > 0 ? d : b - .03, q > 0 ? a + .03 : d, z0, z1), [], s, .058, { c: C.rubber });
        const r = rect(x - .06, x + .06, 1.69, 1.83), o = { c: C.lamp, k: FLAT, uv: [[.26, .02], [.49, .02], [.49, .48], [.26, .48]].map(([u, v]) => [(s * T.dir) > 0 ? .75 - u : u, v]) }; D.sheet(r, [], s, .045, o);
      }
    }
    // gutter, roof and the plain sill below the doors
    T.quad([back, s * out(2.16), 2.16], [front, s * out(2.16), 2.16], [front, s * (out(TOP) + .03), TOP - .03], [back, s * (out(TOP) + .03), TOP - .03], steel);
    const roof = [[out(TOP) + .03, TOP - .03], [out(TOP), TOP + .02], [1.12, 2.42], [.85, 2.52], [.45, 2.6], [0, 2.63]]; for (let i = 0; i + 1 < roof.length; i++) T.quad([back, s * roof[i][0], roof[i][1]], [front, s * roof[i][0], roof[i][1]], [front, s * roof[i + 1][0], roof[i + 1][1]], [back, s * roof[i + 1][0], roof[i + 1][1]], { c: C.dull, k: STEEL });
    T.quad([back, s * WIDE, -.02], [front, s * WIDE, -.02], [front, s * (WIDE - .02), -.21], [back, s * (WIDE - .02), -.21], { c: C.dull, k: STEEL, shade: .7 });
  }
  // ends inside a unit: a wall with the open way through, and half the bellows
  for (const [x, w] of cab ? [[back, -1]] : [[back, -1], [front, 1]]) {
    for (const s of [1, -1]) for (const [d, o] of [[0, { c: C.dull, k: STEEL, shade: .5 }], [-w * .06, inside(C.wall, .8)]]) T.quad([x + d, s * .66, -.02], [x + d, s * 1.33, -.02], [x + d, s * 1.24, 2.3], [x + d, s * .66, 2.3], o);
    T.quad([x - w * .06, -.66, 2.0], [x - w * .06, .66, 2.0], [x - w * .06, .66, 2.12], [x - w * .06, -.66, 2.12], inside(C.wall, .7));
    for (let i = 0; i < 4; i++) { const a = x + w * i * .0625, b = a + w * .03125, c = b + w * .03125; for (const [p, q, y, z] of [[a, b, 0, 1], [b, c, 1, 0]]) { const Y = [1.2 + y * .07, 1.2 + z * .07], Z = [2.22 + y * .07, 2.22 + z * .07]; for (const s of [1, -1]) T.quad([p, s * Y[0], -.3], [q, s * Y[1], -.3], [q, s * Y[1], Z[1]], [p, s * Y[0], Z[0]], { c: C.iron }); T.quad([p, -Y[0], Z[0]], [q, -Y[1], Z[1]], [q, Y[1], Z[1]], [p, Y[0], Z[0]], { c: C.iron }); } }
    for (const s of [1, -1]) T.quad([x, s * .66, 0], [x + w * .25, s * .66, 0], [x + w * .25, s * .66, 2], [x, s * .66, 2], inside(C.tube, .55)); T.quad([x, -.66, 0], [x + w * .25, -.66, 0], [x + w * .25, .66, 0], [x, .66, 0], inside(C.floor, .8)); T.quad([x, -.66, 2], [x + w * .25, -.66, 2], [x + w * .25, .66, 2], [x, .66, 2], inside(C.dark));
  }
  // the room: floor, ceiling with two lines of lamps, seats back to back by the big windows, benches at the ends, screens and poles by the doors
  const end = cab ? 6.3 : front;
  T.quad([back, -1.3, 0], [end, -1.3, 0], [end, 1.3, 0], [back, 1.3, 0], inside(C.floor)); T.quad([back, -1.25, 2.12], [end, -1.25, 2.12], [end, 1.25, 2.12], [back, 1.25, 2.12], inside(C.ceil, .55));
  for (const s of [1, -1]) { T.box(back + .3, end - .3, s * .42, s * .66, 2.09, 2.12, { c: C.lamp, k: GLOW }); T.bar([back + .4, s * .8, 1.86], [end - .3, s * .8, 1.86], .017, inside(C.tube, 1, STEEL)); }
  const seat = (x, y, w) => {      // w: looks forwards or back
    const at = (d, z, side) => [x + w * d, y + side, z], n = SEAT.length, dirs = SEAT.map((q, k) => { const a = SEAT[Math.max(0, k - 1)], b = SEAT[Math.min(n - 1, k + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]); return [(b[1] - a[1]) / l, -(b[0] - a[0]) / l]; });      // away from the seat's upper side
    const layer = (thick, cols, c, rows, up, dark) => { const pts = [], nrm = [], shades = [], fs = [], m = cols.length; rows.forEach(([k, narrow], r) => { const [d, z, s] = SEAT[k], [p, q] = dirs[k]; cols.forEach(([side, sink, lean], i) => { const h = thick + sink * (up ? 1 : -1); pts.push((at(d + p * h, z + q * h, side * narrow))); nrm.push((unit([w * p * (up ? -1 : 1), lean, q * (up ? -1 : 1)]))); shades.push(s * dark * (i === 0 || i === m - 1 ? .8 : 1)); if (r && i) fs.push([(r - 1) * m + i - 1, r * m + i - 1, r * m + i], [(r - 1) * m + i - 1, r * m + i, (r - 1) * m + i]); }); }); T.raw(pts, nrm, fs, { c, ins: 1, shades }); };
    const all = SEAT.map((_, k) => [k, k === 0 || k === n - 1 ? .93 : 1]); layer(0, [[-.218, .016, -1], [-.202, 0, -.25], [.202, 0, .25], [.218, .016, 1]], C.shell, all, true, 1); layer(.034, [[-.218, .018, -1], [-.202, 0, -.25], [.202, 0, .25], [.218, .018, 1]], C.shell, all, false, .55);
    for (const rows of [[[1, .82], [2, 1], [3, 1], [4, .84]], [[7, .84], [8, 1], [9, 1], [10, .84]]]) layer(-.004, [[-.165, 0, -.1], [.165, 0, .1]], C.cork, rows, true, 1.02);
  };
  const bench = (x, s) => { const turn = tools(T.H, T.G, (q, dir) => T.put(dir ? [q[1], s * -q[0], q[2]] : [x + q[1], s * (1.03 - q[0]), q[2]], dir)); const keep = T.raw; T.raw = turn.raw; seat(0, 0, 1); T.raw = keep; T.box(x - .15, x + .15, s * 1.0, s * 1.28, 0, .4, inside(C.dark, .7)); };
  for (const s of [1, -1]) {
    for (const m of bays) for (const [d, w] of [[-1.2, 1], [-.32, -1], [.32, 1], [1.2, -1]]) { for (const y of [1.04, .6]) seat(m + d, s * y, w); T.box(m + d - .15, m + d + .15, s * .55, s * 1.2, 0, .4, inside(C.dark, .7)); }
    for (const m of cab ? [-7.05] : [-7.05, 7.05]) for (const d of [-.45, 0, .45]) { bench(m + d, s); }
    for (const d of DOORS) for (const w of [-1, 1]) { const x = d + w * .96; if (x > end) continue; const o = rounded(.86, .6, .84, .92, .09, 4), m = o.length, on = ([y, z], k) => [x + k, s * y, z];
      const sheet = rounded(.86, .6, .81, .89, .075, 4); for (const k of [-.011, .011]) T.raw(sheet.map(q => on(q, k)), [[Math.sign(k), 0, 0]], THREE.ShapeUtils.triangulateShape(sheet.map(q => new THREE.Vector2(...q)), []), { c: C.panel, ins: 1, shades: sheet.map(q => .62 + .3 * q[1]) });
      o.forEach((q, i) => { const r = o[(i + 1) % m]; if (Math.hypot(r[0] - q[0], r[1] - q[1]) > .001) T.bar(on(q, 0), on(r, 0), .021, inside(C.shell, q[1] > 1 ? 1.1 : .85), 6, true); });
      const rail = [[.4, 0], [.4, 1.0], [.415, 1.09], [.46, 1.16], [.53, 1.185], [.92, 1.185], [.99, 1.16], [1.03, 1.1], [1.035, 1.05]]; rail.slice(1).forEach((q, i) => T.bar(on(rail[i], 0), on(q, 0), .017, inside(C.tube, 1, STEEL), 8, true)); T.bar([x, s * .4, 1.0], [x, s * .4, 2.1], .017, inside(C.tube, 1, STEEL), 8, true); }
  }
  for (const d of DOORS) T.bar([d, 0, 0], [d, 0, 2.12], .019, inside(C.tube, 1, STEEL));
  // under the floor: two bogies, boxes, tanks, all in the dark
  const under = (c, shade = .8) => ({ c, shade });
  T.quad([back, -1.37, -.21], [front, -1.37, -.21], [front, 1.37, -.21], [back, 1.37, -.21], under(C.dark, .5));
  for (const m of [-5.3, 5.3]) { for (const w of [-1.05, 1.05]) { for (const s of [1, -1]) { T.bar([m + w, s * .66, -.43], [m + w, s * .80, -.43], .425, { c: C.iron, k: STEEL, shade: .7 }, 20); T.box(m + w - .16, m + w + .16, s * .88, s * 1.1, -.58, -.3, under(C.iron)); } T.bar([m + w, -.66, -.43], [m + w, .66, -.43], .08, under(C.iron)); } for (const s of [1, -1]) { T.box(m - 1.35, m + 1.35, s * .86, s * 1.0, -.5, -.34, under(C.iron)); T.bar([m - .35, s * 1.02, -.42], [m + .35, s * 1.02, -.42], .13, under(C.dull, .7), 12); T.box(m - 1.25, m + 1.25, s * 1.2, s * 1.34, -.76, -.72, under(C.dark)); } T.box(m - .5, m + .5, -.6, .6, -.62, -.25, under(C.dark)); }
  for (const s of [1, -1]) { for (const [a, b, z] of [[-3.3, -2.1, -.66], [-1.9, -.5, -.6], [-.3, 1.7, -.68], [2.0, 3.2, -.62]]) { T.box(a, b, s * .55, s * 1.22, z, -.21, under(C.dark)); T.box(a + .06, b - .06, s * 1.22, s * 1.235, z + .05, -.27, under(C.iron, .8)); T.box((a + b) / 2 - .05, (a + b) / 2 + .05, s * 1.235, s * 1.25, z + .16, z + .2, under(C.dull)); } }
  if (cab) face(T, front, s => inside(s));
}

// the red front with its black windscreen
function face(T, front) {
  const nose = 7.98, red = { c: C.red, k: PAINT }, lean = z => z > .7 ? .085 * (z - .7) ** 1.35 : z < .05 ? (.05 - z) * .12 : 0, F = (y, z) => nose - .075 * y * y - lean(z);
  const half = [[1.36, .14], [1.385, .3], [WIDE, .55], [WIDE, .77], [out(1.3), 1.3], [out(1.8), 1.8], [out(2.15), 2.15], [1.235, 2.3], [1.17, 2.40], [1.0, 2.49], [.7, 2.57], [.35, 2.62]];
  const outline = [...half, [0, 2.64], ...half.map(([y, z]) => [-y, z]).reverse(), [-.9, .14], [-.5, .14], [0, .14], [.5, .14], [.9, .14]];
  const DEEP = [1, .9, .78, .65, .52, .38, .2, .001], FEW = [1, .6, .3, .001], twice = o => o.flatMap((a, i) => { const b = o[(i + 1) % o.length]; return [a, [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]]; }), fine = o => twice(twice(o));
  T.patch(fine(outline), (y, z, s) => F(y, z) - .13 * Math.max(0, (s - .93) / .07) ** 2.4, [1, .995, .985, .97, .95, ...DEEP.slice(1)], red);
  const round = ([y, z]) => F(y, z) - .13; const edge = [...half, [0, 2.64]], side = edge.map((_, i) => { const a = edge[Math.max(0, i - 1)], b = edge[Math.min(edge.length - 1, i + 1)]; return i === edge.length - 1 ? [0, 0, 1] : unit([0, b[1] - a[1], a[0] - b[0]]); });
  for (const s of [1, -1]) T.raw(edge.flatMap(q => [[round(q), s * q[0], q[1]], [front, s * q[0], q[1]]]), side.flatMap(([, y, z]) => [unit([.3, s * y, z]), [0, s * y, z]]), half.flatMap((_, i) => [[2 * i, 2 * i + 1, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 2]]), red);
  for (const s of [1, -1]) {      // the lower corners: black louvres over a red lip, open between them for the coupler
    const low = [[.5, .14], [1.36, .14], [1.35, -.06], [1.32, -.25], [.6, -.25], [.52, -.18]].map(([y, z]) => [s * y, z]); T.patch(twice(low), (y, z, q) => F(y, z) - .05 * Math.max(0, (Math.min(q, 1) - .9) / .1) ** 2, [1, .97, ...DEEP.slice(1)], red);
    for (const [y, a, b] of [[1.35, -.25, .14], [.5, -.25, .14]]) T.quad([F(y, 0) - .05, s * y, a], [front, s * y, a], [front, s * y, b], [F(y, 0) - .05, s * y, b], red); T.quad([F(1, 0) - .06, s * .5, -.25], [F(1, 0) - .08, s * 1.35, -.25], [front, s * 1.35, -.25], [front, s * .5, -.25], red);
    const grid = rounded(s * .93, .035, .82, .2, .02, 1); T.patch(twice(grid), (y, z) => F(y, z) + .006, FEW, { c: C.black }); for (let i = 0; i < 4; i++) T.patch(twice(rounded(s * .93, -.045 + i * .053, .8, .026, .01, 1)), (y, z) => F(y, z) + .02, [1, .001], { c: C.dark, k: PAINT });
    T.patch(rounded(s * .97, .425, .35, .235, .03, 3), (y, z) => F(y, z) + .006, [1, .5, .001], { c: C.tube, k: STEEL }); T.patch(rounded(s * .97, .425, .3, .185, .025, 3), (y, z) => F(y, z) + .010, [1, .5, .001], { c: C.dark, k: PAINT });
    [[-.07, LAMP], [.07, LAMP2]].forEach(([d, k]) => T.patch(rounded(s * (.97 + d), .425, .125, .125, .062, 5), (y, z) => F(y, z) + .014, [1, .5, .001], { c: C.tube, k }));
  }
  const pane = [[1.24, .74], [1.27, .95], [1.262, 1.3], [1.215, 1.8], [1.16, 2.2], [1.09, 2.34], [.9, 2.43], [.6, 2.495], [.3, 2.525]], glass = [...pane, [0, 2.535], ...pane.map(([y, z]) => [-y, z]).reverse(), [-1.0, .71], [-.5, .685], [0, .68], [.5, .685], [1.0, .71]];
  T.patch(fine(glass), (y, z) => F(y, z) + .008, DEEP, { c: C.black, k: PAINT, shade: .8 });
  // behind the glass, painted just on it: the lit desk edge and the cab in the dark; one patch each, no room behind
  { const rows = [[.9, .3], [.93, .75], [1.05, .9], [1.12, .7], [1.17, .25]], n = 24, pts = [], nrm = [], shades = [], fs = []; rows.forEach(([z, l], r) => { for (let i = 0; i <= n; i++) { const y = 1.235 * (1 - 2 * i / n); pts.push([F(y, z) + .014, y, z]); nrm.push(unit([1, .15 * y, .04])); shades.push(l * .35); if (r && i) fs.push([(r - 1) * (n + 1) + i - 1, r * (n + 1) + i - 1, r * (n + 1) + i], [(r - 1) * (n + 1) + i - 1, r * (n + 1) + i, (r - 1) * (n + 1) + i]); } }); T.raw(pts, nrm, fs, { c: C.desk, k: PAINT, shades }); } T.patch(rounded(-.55, 1.42, .42, .5, .1, 3), (y, z) => F(y, z) + .013, FEW, { c: C.dark, k: PAINT, shade: .8 }); T.patch(rounded(.15, 1.27, .3, .22, .02, 2), (y, z) => F(y, z) + .013, FEW, { c: C.rubber, k: PAINT });
  for (let i = 0; i < 8; i++) { const a = .6 - i * .15, b = a - .15, u = q => T.dir > 0 ? .5 + q / 1.2 : .5 - q / 1.2, on = (y, z) => [F(y, z) + .02, y, z]; for (const [z0, z1] of [[2.12, 2.225], [2.225, 2.33]]) T.quad(on(a, z0), on(b, z0), on(b, z1), on(a, z1), { c: C.lamp, k: GLOW, uv: [[a, z0], [b, z0], [b, z1], [a, z1]].map(([y, z]) => [u(y), .52 + (z - 2.12) / .21 * .2]) }); }
  T.bar([F(0, 2.45) + .05, -.62, 2.44], [F(0, 1.8) + .05, -.18, 1.86], .013, { c: C.rubber }); T.bar([F(0, 1.8) + .045, -.42, 2.02], [F(0, 1.8) + .045, -.05, 1.62], .01, { c: C.rubber });
  // coupler and its hoses
  T.box(front - .1, nose + .06, -.13, .13, -.32, -.1, { c: C.iron, k: STEEL }); T.box(nose + .02, nose + .12, -.24, .24, -.36, 0, { c: C.dull, k: STEEL, shade: .7 }); for (const y of [-.11, .11]) T.bar([nose + .05, y, -.16], [nose + .16, y, -.16], .075, { c: C.iron, k: STEEL }, 14); T.box(nose, nose + .1, -.2, .2, -.47, -.38, { c: C.dark });
  for (const s of [1, -1]) { let last = [front, s * .3, -.3]; for (let i = 1; i <= 7; i++) { const t = i / 7, q = [front + .4 * t, s * (.34 + .16 * Math.sin(t * 3)), -.3 - .28 * Math.sin(t * Math.PI)]; T.bar(last, q, .024, { c: C.rubber }, 6); last = q; } }
  T.quad([front, -1.3, -.21], [front, 1.3, -.21], [front, 1.3, .2], [front, -1.3, .2], { c: C.black }); T.quad([6.3, -1.25, 0], [6.3, 1.25, 0], [6.3, 1.2, 2.12], [6.3, -1.2, 2.12], { c: C.wall, ins: 1, shade: .8 });
}

// what is written on the train: destination and the small sign on the doors. No operator's name, no car numbers
function writing(text) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 512, 512); const v = (a, b) => [512 * (1 - b), 512 * (b - a)];
  { const [y, h] = v(.52, .72); g.fillStyle = '#0a0b08'; g.fillRect(0, y - 10, 512, h + 20); g.fillStyle = '#c9e04a'; g.font = '600 62px "Avenir Next Condensed","Arial Narrow",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text.toUpperCase(), 256, y + h / 2 + 3, 470); g.fillStyle = 'rgba(10,11,8,.55)'; for (let x = 0; x < 512; x += 5) g.fillRect(x, y, 1.6, h); for (let q = 0; q < h; q += 5) g.fillRect(0, y + q, 512, 1.6); }
  { const [y, h] = v(.02, .48); g.fillStyle = '#c7382e'; g.fillRect(.26 * 512, y, .23 * 512, h); g.fillStyle = '#fff'; g.beginPath(); g.arc(.375 * 512, y + 70, 24, 0, 7); g.fill(); g.fillRect(.375 * 512 - 22, y + 100, 44, 90); g.save(); g.translate(.375 * 512, y + 118); g.rotate(.7); g.fillStyle = '#c7382e'; g.fillRect(-90, -9, 180, 18); g.restore(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}

const VERT = `attribute vec3 tint; attribute vec2 kind; varying vec3 vP, vN, vC, vL; varying vec2 vUv, vK; uniform float home, low;
void main() { vec4 w = modelMatrix * vec4(position, 1.); vP = vec3(w.x - home, -w.z, w.y + low); vec3 n = mat3(modelMatrix) * normal; vN = vec3(n.x, -n.z, n.y); vC = tint; vUv = uv; vK = kind; vL = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`;      // not through w: 10 km from the origin the card counts in millimetres, and layers a few millimetres apart would cut each other
const FRAG = `uniform sampler2D map; uniform float home, mid, way, low, riding, marked; varying vec3 vP, vN, vC, vL; varying vec2 vUv, vK;
float hash(vec2 p) { return fract(sin(dot(p, vec2(12.99, 78.23))) * 43758.5); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y); }
vec3 lamps(vec3 p, vec3 r, float w) {      // the two lines of lamps mirrored: tubes of 4.3 m every 5 m from x 55 to 151, w = blur
  float s = 0.; for (int i = 0; i < 2; i++) { vec2 d = vec2(i == 0 ? -2.7 : -11.3, -4.34) - p.yz, q = r.yz; float l = length(d), t = l / max(length(q), .05), off = length(d / l - q / max(length(q), .05)), a = .06 / l + w, x = p.x + r.x * t, u = abs(mod(x - 57.15, 5.) - 2.5), e = w * t + .03; s += smoothstep(a, a * .35, off) * (.07 / a) * smoothstep(.35 - e, .35 + e, u) * step(55., x) * step(x, 151.); }
  return vec3(1.6, 1.58, 1.48) * min(s, 1.); }
vec3 around(vec3 p, vec3 r) { vec3 c = mix(vec3(.10, .10, .09), vec3(.40, .37, .31), smoothstep(.35, -.05, r.z)); return mix(c, vec3(.03), smoothstep(-.25, -.7, r.z) * step(p.z, -7.)); }      // ceiling, walls, floor, pit
void main() {
  if (riding < .5 && (vP.x < 41. || vP.x > 165.)) discard;
  float k = vK.x, ins = vK.y; vec3 V = normalize(vec3(cameraPosition.x - home, -cameraPosition.z, cameraPosition.y + low) - vP), N = normalize(vN); if (dot(N, V) < 0.) N = -N;
  vec3 c = vC * texture2D(map, vUv).rgb;
  bool ribs = k > 1.4 && k < 1.6; if (ribs) { float h = vL.y / .077, f = fract(h), keep = clamp(1.3 - fwidth(h) * 2., 0., 1.); N = normalize(N + vec3(0., 0., (f - .5) * .34 * keep)); c *= 1. - mix(.10, .5 * smoothstep(.84, .93, f) * smoothstep(1., .97, f), keep); }
  bool metal = k > .5 && k < 1.6; float wear = noise(vL.xy * vec2(1.3, 2.4)) * .6 + noise(vL.xy * vec2(9., 3.)) * .4;
  float smear = noise(vec2(vP.x - mid + 60., vL.y * .25) * vec2(1.2, 1.)) * .55 + noise(vec2(vP.x - mid + 60., vL.y * .6) * vec2(5.5, 1.)) * .3 + noise(vec2((vP.x - mid) * .8, vL.y * 160.)) * .15;
  float mouth = clamp(1. - max(vP.x - 147., 59. - vP.x) / 7., .05, 1.), pit = smoothstep(-8.9, -7.95, vP.z) * .75 + .25; if (vP.x > 59. && vP.x < 147.) mouth = 1.; if (low > 0.) mouth = .05;
  float s = 0.; for (int i = 0; i < 2; i++) { vec2 d = vec2(i == 0 ? -2.7 : -11.3, -4.34) - vP.yz; float l = length(d); s += (.08 + .92 * max(0., dot(N.yz, d / l))) / (l + .25); }
  float day = (.13 + .8 * 3.1 * s / (1. + .8 * s * 3.1)) * mouth * pit, room = (.42 + .26 * abs(N.z) - .10 * abs(N.x)) * (1. - .42 * smoothstep(-6.4, -8., vP.z)) * (.86 + .2 * wear);
  vec3 light = mix(vec3(day) * vec3(1., .985, .95), vec3(room) * vec3(.97, 1., 1.02), ins), col = c * light, R = reflect(-V, N); float a = 1.;
  float grazing = pow(1. - clamp(dot(N, V), 0., 1.), 5.);
  if (k > 5.5) { float e = (vP.x - mid) * way; if (e > 45.) { k = 4.; c = vec3(1., .95, .8); } else if (e < -45. && k < 6.5) { k = 4.; c = vec3(.4, .012, .008); } else { k = 1.; metal = true; } }
  if (k > 3.5) col = c * 1.5;
  else if (metal && ins < .9) col = c * (light * .2 + around(vP, R) * mouth * pit * .95) * (.42 + 1.05 * smear) + c * lamps(vP, R, .13) * 1.6 * mouth;
  else if (metal) col = c * (light * .8 + .2 * smoothstep(.2, .9, R.z));
  else if (k > 1.9 && k < 2.1) col = col * (.94 + .1 * wear) + (.04 + .7 * grazing) * (around(vP, R) + lamps(vP, R, .018) * 5. * smoothstep(-8.3, -7.8, vP.z)) * mouth * (1. - ins);
  else if (k > 2.5) { a = .5 + .3 * grazing; col = vec3(.012) * a + (.05 + .8 * grazing) * (around(vP, R) + lamps(vP, R, .008) * 4.) * mouth; }
  gl_FragColor = vec4(col, marked > .5 && a > .99 ? 2. : a);      // 2: the page's blend over time follows this one's movement (mover, as for trams in ../near.js)
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

let shapes = null;      // the triangles of one unit, shared by all units
function build() {
  const H = new Heap, G = new Heap, leaf = [0, 1].map(() => [new Heap, new Heap]);
  for (let n = 0; n < 3; n++) {
    const middle = (1 - n) * CAR, dir = n === 2 ? -1 : 1, put = ([x, y, z], direction) => direction ? [dir * x, z, -y] : [middle + dir * x, z, -y];
    const T = tools(H, G, put), L = [0, 1].map(j => tools(leaf[j][0], leaf[j][1], put)); if (dir < 0) L.reverse(); T.dir = dir; car(T, [...L, T], n !== 1);
  }
  return [H, G, ...leaf.flat()].map(h => h.geometry());
}

// scene: the station's; home: x where the station starts; ends: [towards +x, towards -x]; tracks: 0 = A, 1 = B. The platforms' doors are on the train's left
// boards: x of the station's departure boards over platform A; they show the seconds until the next two trains really stop
function departures(scene, home, name, boards) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d'), map = new THREE.CanvasTexture(c), mat = new THREE.MeshBasicMaterial({ map }), shape = new THREE.PlaneGeometry(1.8, .44); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; let shown = '';
  const planes = boards.flatMap(x => [-1, 1].map(s => { const m = new THREE.Mesh(shape, mat); m.position.set(home + x + s * .072, -4.74, 1); m.rotation.y = s * Math.PI / 2; scene.add(m); return m; }));
  return { show(waits) { const text = waits.map(w => { const n = Math.max(0, Math.floor(w)); return `${String(n / 60 | 0).padStart(2, '0')}:${String(n % 60).padStart(2, '0')}`; }); if (text.join() === shown) return false; shown = text.join(); g.fillStyle = '#0b0b0c'; g.fillRect(0, 0, 512, 128); g.fillStyle = '#ffab2e'; g.font = "700 40px 'Avenir Next', 'Segoe UI', sans-serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; text.forEach((w, i) => { g.fillText(name.toUpperCase(), 190, 44 + 50 * i, 340); g.fillText(w, 440, 44 + 50 * i); }); map.needsUpdate = true; return true; }, dispose() { planes.forEach(m => scene.remove(m)); shape.dispose(); mat.dispose(); map.dispose(); } };
}
export function addMetroTrains(scene, home, ends, { tracks = [0, 1], boards = [] } = {}) {
  shapes ??= build(); const trains = tracks.map(track => {
    const g = new THREE.Group(), map = writing(ends[track]), of = glass => new THREE.ShaderMaterial({ name: glass ? 'metro_panes' : 'metro_train', uniforms: { map: { value: map }, home: { value: home }, mid: { value: 0 }, way: { value: track ? -1 : 1 }, low: { value: 0 }, riding: { value: 0 }, marked: { value: 0 } }, vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, ...(glass && { transparent: true, depthWrite: false, premultipliedAlpha: true }) }), solid = of(false), panes = of(true);
    const m = [-1.5 * CAR, 1.5 * CAR].flatMap(x => shapes.map((s, i) => { const o = new THREE.Mesh(s, i % 2 ? panes : solid); o.position.x = x; if (i % 2) o.renderOrder = 2; g.add(o); return { o, x, leaf: i < 2 ? 0 : i < 4 ? -1 : 1 }; }));
    g.position.set(home, -8, track ? 9.5 : 4.5); g.rotation.y = track ? Math.PI : 0; scene.add(g);      // visible until the first update(): the page prepares only what it can draw (warm() in app/rossio.js)
     return { track, g, m, map, mats: [solid, panes] };
  });
  let clock = 0, was = null, last = '', moved = -1, ear = null; const signs = departures(scene, home, ends[0], boards), sound = metroSound();
  // rider: { x } metres of somebody's eye from the middle of train A. When it passes the end of the tunnel that is built, the train stands 30 m further down in a tunnel of its own and the walls move (ride.js), until it is due again: the clock and the boards stay right
  let rider = null; const DEEP = 30, ride = { deep: 0, speed: 0, gone: 0, x: MIDDLE };
  const show = t => trains.forEach(({ track, g, m, mats }) => {
    const mine = rider && !track, p = where(track, t); if (mine) { const x = p ? p.x + rider.x : NaN; ride.deep = x > FROM + 2 && x < TO - 2 ? 0 : DEEP; ride.x = ride.deep ? MIDDLE : p.x; if (p) ride.speed = p.v; } const deep = mine ? ride.deep : 0;
    g.visible = !!p || deep > 0; if (!g.visible) return; g.position.x = home + (mine ? ride.x : p.x); g.position.y = -8 - deep;
    for (const { uniforms: u } of mats) { u.mid.value = mine ? ride.x : p.x; u.low.value = deep; u.riding.value = mine ? 1 : 0; } for (const { o, x, leaf } of m) if (leaf) o.position.x = x + leaf * SLIDE * (p?.open ?? 0);
  });
  // The page calls update() only while it draws; at rest it only asks `moving`. The clock runs in both, or somebody who stands still would never see a train come
  const tick = (eye, lead) => {      // lead: from the rider, before the eye is put on the train; until the next one nothing else moves it
    if (eye) ear = [eye.x - home, -eye.z, eye.y]; if (rider && !lead) return;
    const now = performance.now(), dt = was === null ? 0 : Math.min(.1, (now - was) / 1000); clock += dt; was = now; show(clock); if (rider) { ride.gone += ride.speed * dt; if (ride.speed || ride.deep) moved = clock; }
    const at = tracks.map(k => where(k, clock)), here = at.map(p => p ? `${p.x} ${p.open}` : '').join(); if (here !== last) { last = here; moved = clock; } if (signs.show(next(0, clock))) moved = clock;
    if (rider) sound.play(at.map((p, i) => i ? null : { d: 3, v: ride.speed, s: p?.s ?? 99 })); else if (ear) sound.play(at.map((p, i) => p && { d: Math.hypot(Math.max(0, Math.abs(ear[0] - p.x) - LENGTH / 2), ear[1] + (tracks[i] ? 9.5 : 4.5)), v: p.v, s: p.s, upstairs: ear[2] > -5 }));
  };
  return { get moving() { tick(); return rider && ride.deep > 0 || clock - moved < .2; }, get clock() { return clock; }, set clock(t) { clock = t; show(t); }, update: tick,
    get mover() { const moving = trains.find(({ track }) => !(rider && ride.deep) && where(track, clock)?.v > 0); for (const q of trains) for (const m of q.mats) m.uniforms.marked.value = q === moving ? 1 : 0; moving?.g.updateMatrixWorld(); return moving?.g.matrixWorld ?? null; },
    lead() { tick(null, true); }, get at() { return where(0, clock); }, ride, get rider() { return rider; }, set rider(r) { rider = r; show(clock); }, sound, triangles: 2 * shapes.reduce((a, s) => a + s.index.count / 3, 0), dispose() { signs.dispose(); sound.dispose(); for (const { g, map, mats } of trains) { scene.remove(g); map.dispose(); mats.forEach(q => q.dispose()); } shapes?.forEach(s => s.dispose()); shapes = null; } };
}
