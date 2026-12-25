// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The parliament itself, plain: walls with real openings, cornices, hoods, balustrade, portico with loggia and gable, roofs behind; and the new building of 1999. Measures: STUDY.md 3, heights read off photo 244 at the width of the front.
// Axes: u along the front to the north-east, v into the building, z height. Returns shapes in the page's world: near: { stone, panes, copies: [{ kind, at }], solids }, far: { stone }.
// Near by, window stone, columns, balustrades and cornices are the carved pieces of parts/carved (stone.py, data/carved.glb); kit: name -> shape.
// Windows (parts/windows, 23 December): one bare face as big as the opening, 20 cm behind the wall, no frames, all in one mesh named sao_bento_pane.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { tint } from '../santa_catarina/things.js';

export const D = [-1215.7, 235.9], U = [.7001, .7140], V = [-.7140, .7001];
export const world = (u, v) => [D[0] + U[0] * u + V[0] * v, D[1] + U[1] * u + V[1] * v];
export const SHADE = [.25, .235, .205], WOOD = [.115, .085, .055];      // the vestibule's stone
const STONE = [.70, .665, .59], TRIM = [.76, .73, .66], DIM = [.56, .53, .47], DARK = [.022, .024, .026], BLUE = [.05, .10, .19], ROOF = [.42, .40, .37], TILE = [.36, .16, .10], WHITE = [.74, .74, .72], IRON = [.025, .027, .028], DEEP = [.06, .056, .05], GREEN = [.005, .11, .03], RED = [.55, .012, .012], GOLD = [.75, .52, .01];      // SHADE, DEEP: the page has no light from walls to walls, so the vestibule is painted as dark as the photos show it
export const ARCHES = [-10.75, -4.85, 0, 4.85, 10.75], SEATS = [-14, -8, 8, 14];
const COLUMNS = [-14.2, -13.1, -8.35, -7.25, -2.4, 2.4, 7.25, 8.35, 13.1, 14.2], HALF = 1.6, CROWN = 28.05, FLOOR = 31.4, BEAM = 40.3;
const NEW = [[92.7, 105.2], [165.8, 106.1], [165.6, 121.7], [149.1, 121.5], [149, 130.1], [123.9, 129.8], [124, 122.7], [109.2, 121.2], [109.1, 130.3], [92.5, 130.1]], LINK = [[64.8, 104.9], [92.7, 105.2], [92.6, 120.7], [64.7, 120.5]];
const BODY = [[-64.7, 5.2], [65.1, 5.2], [64.8, 117.3], [53.6, 117.3], [53.7, 69.8], [-64.9, 69.7]];
const HIGH = [[-54.5, -23.5, 46.8, 69.7, 48, TILE], [-23.4, -4.5, 28.2, 47.1, 45.5, TILE], [-9.1, 4.5, 20.8, 54.4, 44, ROOF], [-22.5, 45.7, 57, 69.7, 45.5, TILE], [32.4, 45.6, 15.9, 57, 45.6, ROOF], [26.7, 32.4, 20.8, 57, 51, WHITE]];      // roofs that rise over the balustrade, from the laser

// a carved shape as this file's own are: no index, colours as plain numbers
const loose = (g) => { const n = g.toNonIndexed(), c = n.attributes.color, rgb = new Float32Array(3 * c.count); for (let i = 0; i < c.count; i++) for (let k = 0; k < 3; k++) rgb[3 * i + k] = c.getComponent(i, k); return n.setAttribute('color', new THREE.BufferAttribute(rgb, 3)); };

export function palace(kit) {
  const near = !!kit, stone = [], panes = [], copies = [], solids = [], fixed = (name, at) => stone.push(loose(kit.get(name)).applyMatrix4(at)), copy = (kind, at) => copies.push({ kind, at });
  // a wall from a to b [u, v], outside on the right hand: x along it, y height, z out of it
  function side(a, b) {
    const [p, q] = [world(...a), world(...b)], l = Math.hypot(q[0] - p[0], q[1] - p[1]), [c, s] = [(q[0] - p[0]) / l, (q[1] - p[1]) / l], at = new THREE.Matrix4().makeBasis(new THREE.Vector3(c, 0, -s), new THREE.Vector3(0, 1, 0), new THREE.Vector3(s, 0, c)).setPosition(p[0], 0, -p[1]);
    const put = (g, rgb, to = stone) => { const n = g.index ? g.toNonIndexed() : g; to.push(tint(n, rgb).applyMatrix4(at)); }, box = (x0, x1, z0, z1, o0, o1, rgb = TRIM) => put(new THREE.BoxGeometry(x1 - x0, z1 - z0, o1 - o0).translate((x0 + x1) / 2, (z0 + z1) / 2, (o0 + o1) / 2), rgb);
    return { l, at, put, box };
  }
  const outline = ({ x, w, z0, z1, arch, round }, more = 0) => { const h = w / 2 + more; if (round) return Array.from({ length: 16 }, (_, i) => [x + h * Math.cos(i * Math.PI / 8), (z0 + z1) / 2 + h * Math.sin(i * Math.PI / 8)]); if (!arch) return [[x - h, z0 - more], [x + h, z0 - more], [x + h, z1 + more], [x - h, z1 + more]]; return [[x - h, z0], [x + h, z0], ...Array.from({ length: near ? 13 : 7 }, (_, i, n = near ? 12 : 6) => [x + h * Math.cos(i * Math.PI / n), z1 - w / 2 + h * Math.sin(i * Math.PI / n)])]; };
  const shape = (l) => new THREE.Shape(l.map((p) => new THREE.Vector2(...p)));
  // the wall z0 to z1 with its openings { x, w, z0, z1, arch, round, door, open, deep }
  function wall(f, z0, z1, holes, rgb = STONE, x0 = 0, x1 = f.l) {
    if (near) { const s = shape([[x0, z0], [x1, z0], [x1, z1], [x0, z1]]); for (const h of holes) s.holes.push(new THREE.Path(outline(h).reverse().map((p) => new THREE.Vector2(...p)))); f.put(new THREE.ShapeGeometry(s, 1), rgb); } else f.put(new THREE.PlaneGeometry(x1 - x0, z1 - z0).translate((x0 + x1) / 2, (z0 + z1) / 2, 0), rgb);
    for (const h of holes) { const l = outline(h), deep = near ? h.deep ?? .2 : -.03;
      if (near) { const p = []; l.forEach((a, i) => { const b = l[(i + 1) % l.length]; p.push(...a, 0, ...b, 0, ...b, -deep, ...a, 0, ...b, -deep, ...a, -deep); }); const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); f.put(g, rgb); }
      if (!h.open) f.put(new THREE.ShapeGeometry(shape(l), 1).translate(0, 0, -deep), h.door ?? DARK, near && !h.door ? panes : stone); }
  }
  const frame = (f, h, t = .2, out = .07) => { if (!near) return; const o = outline(h, t), s = shape(o); s.holes.push(new THREE.Path(outline(h).reverse().map((p) => new THREE.Vector2(...p)))); f.put(new THREE.ExtrudeGeometry(s, { depth: out, bevelEnabled: false, curveSegments: 1 }), TRIM); };
  const move = (f, x, y = 0, z = 0, sx = 1) => f.at.clone().multiply(new THREE.Matrix4().makeTranslation(x, y, z)).multiply(new THREE.Matrix4().makeScale(sx, 1, 1));
  const bands = (f, list, x0 = 0, x1 = f.l) => { for (const [z0, z1, o] of near ? list : [list.reduce((a, b) => [Math.min(a[0], b[0]), Math.max(a[1], b[1]), Math.max(a[2], b[2])])]) f.box(x0 - o, x1 + o, z0, z1, -.05, o); };
  const top = (f, closed, wall) => { if (wall) { const [a, b] = wall; f.box(a, b, 38.6, 40.1, -.35, .12, STONE); f.box(a - .1, b + .1, 40.1, 40.35, -.45, .24); if (near) for (let i = 0; i < 7; i++) { const x = a + (b - a) * i / 6; f.box(x - .45, x + .45, 38.6, 40.1, 0, .22); } } if (!near) { bands(f, [[37.65, 38.6, .75]]); f.put(new THREE.PlaneGeometry(f.l, .7).translate(f.l / 2, 39.05, -.09), DIM); f.box(0, f.l, 39.42, 39.6, -.3, .12); return; } const n = Math.max(1, Math.round(f.l / 4.5)); for (let i = 0; i < n; i++) { if (wall && f.l * (i + .5) / n > wall[0] && f.l * (i + .5) / n < wall[1]) continue; const at = move(f, f.l * i / n, 38.6, -.1, f.l / n / 4.5); if (closed) fixed('rail_2', at); else copy('rail', at); } };      // the cornice: 'rest'
  // three rows of windows at the places xs; arched: which axes have an arched main window
  function rows(f, xs, foot, { arched = [], cellar = false, extra = [], closed = false, parapet } = {}) {
    const holes = [...extra]; xs.forEach((x, i) => {
      const round = arched.includes(i), low = near ? 31.9 : 32.7; holes.push({ x, w: round ? 1.75 : 1.5, z0: low, z1: round ? 36.3 : 35.5, arch: round }, { x, w: 1.28, z0: 28, z1: 29.5 }, { x, w: 1.28, z0: 23.45, z1: 26.1 }); const kind = round ? 'axis_round' : i % 2 ? 'axis_arc' : 'axis_tri';
      if (!near) { if (!round) f.box(x - 1.45, x + 1.45, 36.2, 36.5, 0, .4); } else if (closed || round) fixed(kind + (closed ? '_2' : '_1'), move(f, x)); else copy(kind, move(f, x));
      if (cellar) for (const s of [-.62, .62]) holes.push({ x: x + s, w: .7, z0: 19.9, z1: 20.7 }); });
    wall(f, foot, 38.7, holes); bands(f, [[30.45, 30.85, .16], [30.85, 31.25, .42], [31.25, 31.8, .2]]); bands(f, [[22.45, 22.75, .14]]); top(f, closed, parapet);
    if (!near) return; const piers = [.5, ...xs.slice(1).map((x, i) => (x + xs[i]) / 2), f.l - .5]; for (const x of piers) { f.box(x - .42, x + .42, 22.75, 30.45, 0, .13, STONE); f.box(x - .52, x + .52, 29.9, 30.45, 0, .24); f.box(x - .5, x + .5, 22.75, 23.2, 0, .2); f.box(x - .5, x + .5, 31.8, 37.7, 0, .12, STONE); f.box(x - .56, x + .56, 31.8, 32.2, 0, .18); }
  }
  const spread = (x0, x1, n) => Array.from({ length: n }, (_, i) => x0 + (x1 - x0) * (i + .5) / n);
  const L = side([-64.7, 5.2], [-15, 5.2]), R = side([15.3, 5.2], [65.1, 5.2]), NE = side([65.1, 5.2], [64.8, 117.3]), N = side([64.8, 117.3], [53.6, 117.3]), C = side([53.6, 117.3], [53.7, 69.8]), B = side([53.7, 69.8], [-64.9, 69.7]), SW = side([-64.9, 69.7], [-64.7, 5.2]);
  rows(L, spread(0, L.l, 11), 17.5, { arched: [0], cellar: true }); rows(R, spread(0, R.l, 11), 13, { arched: [10], cellar: true });
  // photo 238: raised middle of six axes between two arched windows, four equal blue doors under it, pairs of cellar windows, round ones below them where the ground falls
  const ne = spread(0, NE.l, 22), doors = { 8: 14.85, 10: 15.3, 11: 15.47, 13: 15.79 }, raised = [NE.l * 8 / 22, NE.l * 14 / 22];
  rows(NE, ne, 13, { arched: [8, 13], parapet: raised, extra: ne.flatMap((x, i) => doors[i] ? [{ x, w: 2.2, z0: doors[i], z1: 19.9, arch: true, door: BLUE, deep: .45 }] : !near ? [] : [...[-.62, .62].map((d) => ({ x: x + d, w: .7, z0: 19.9, z1: 20.7 })), ...(i < 8 ? [{ x, w: 1.05, z0: 16.1, z1: 17.15, round: true }] : [])]) });
  rows(SW, spread(0, SW.l, 14), 17); rows(B, spread(0, B.l, 26), 20.5, { closed: true }); rows(C, spread(0, C.l, 10), 20.5, { closed: true }); rows(N, spread(0, N.l, 2), 16, { closed: true });

  // portico: five arches, vestibule behind them
  const P = side([-15, 0], [15.3, 0]), X = (u) => u + 15, arch = ARCHES.map((u) => ({ x: X(u), w: 2 * HALF, z0: 19, z1: CROWN, arch: true, open: near, deep: .9 }));
  if (near) { const s = shape([[0, 19], ...arch.flatMap((h) => { const [a, b, ...r] = outline(h); return [a, ...r.reverse(), b]; }), [P.l, 19], [P.l, FLOOR], [0, FLOOR]]); P.put(new THREE.ExtrudeGeometry(s, { depth: .9, bevelEnabled: false }).translate(0, 0, -.9), STONE); } else wall(P, 19, FLOOR, arch);      // arches stand on the floor: the wall's own edge runs through them
  if (near) for (const h of arch) for (const [r, d] of [[.65, .08], [.42, .15]]) { const ring = (R) => Array.from({ length: 17 }, (_, i) => [h.x + R * Math.cos(i * Math.PI / 16), CROWN - HALF + R * Math.sin(i * Math.PI / 16)]); P.put(new THREE.ExtrudeGeometry(shape([[h.x + HALF + r, 20.8], ...ring(HALF + r), [h.x - HALF - r, 20.8], [h.x - HALF, 20.8], ...ring(HALF).reverse(), [h.x + HALF, 20.8]]), { depth: d, bevelEnabled: false }), TRIM); }      // the moulding runs down to the floor (photo 245)
  bands(P, [[29.9, 30.3, .15], [30.3, 30.9, .5], [30.9, FLOOR, .3]]);
  for (const [a, b] of [[[15.3, 0], [15.3, 5.2]], [[-15, 5.2], [-15, 0]]]) { const f = side(a, b); wall(f, 17, FLOOR, []); bands(f, [[29.9, 30.3, .15], [30.3, 30.9, .5], [30.9, FLOOR, .3]], .05, f.l - .05); }
  for (const u of SEATS) { P.box(X(u) - 1.05, X(u) + 1.05, 18.9, 21.75, 0, 1.95, STONE); P.box(X(u) - 1.12, X(u) + 1.12, 21.75, 22, 0, 2.02); }
  if (near) { const inner = side([-14, 7.5], [14, 7.5]); wall(inner, 20.6, 29.8, ARCHES.map((u, i) => ({ x: u + 14, w: i === 2 ? 2.7 : 2.9, z0: 20.8, z1: i === 2 ? 26 : 26.6, arch: true, door: i === 2 ? [.03, .028, .025] : DEEP, deep: i === 2 ? .5 : .25 })), SHADE);
    // doors: frame, rails and a fan of bars in every arch (photos 277, 278)
    for (const [i, u] of ARCHES.entries()) { const x = u + 14, w = (i === 2 ? 2.7 : 2.9) / 2, up = (i === 2 ? 26 : 26.6) - w, o = i === 2 ? -.5 : -.25, bar = (a, b, z0, z1) => inner.box(x + a, x + b, z0, z1, o, o + .07, WOOD); for (const [a, b] of [[-w, -w + .12], [-.06, .06], [w - .12, w]]) bar(a, b, 20.8, up); for (const z of [20.8, 21.9, 23.4]) bar(-w, w, z, z + .12); bar(-w, w, up - .1, up + .08);
      for (const k of [1, 2, 3, 4]) { const a = k * Math.PI / 5, l = w - .05; inner.put(new THREE.BoxGeometry(l, .06, .06).translate(l / 2, 0, 0).applyMatrix4(new THREE.Matrix4().makeRotationZ(a)).translate(x, up, o + .035), WOOD); } if (i === 2) for (let q = -w + .3; q < w - .2; q += .16) if (Math.abs(q) > .1) inner.box(x + q, x + q + .025, 22.02, up - .1, o, o + .03, IRON); }
    for (const [a, b] of [[[-14, .9], [-14, 7.5]], [[14, 7.5], [14, .9]]]) wall(side(a, b), 20.6, 29.8, [], SHADE); const ceiling = side([-14, .9], [14, .9]); ceiling.put(new THREE.PlaneGeometry(28, 6.6).rotateX(Math.PI / 2).translate(14, 29.8, -3.3), SHADE); for (const x of [2.1, 7.7, 11.6, 16.4, 20.3, 25.9]) ceiling.box(x - .3, x + .3, 29.3, 29.8, -6.6, 0, SHADE);
    for (const u of ARCHES) { ceiling.box(u + 14 - .02, u + 14 + .02, 26.9, 29.8, -3.32, -3.28, IRON); ceiling.put(new THREE.CylinderGeometry(.34, .2, .85, 6).translate(u + 14, 26.5, -3.3), IRON); } }
  // loggia: balustrade, columns, wall with arched windows, beam
  P.put(new THREE.PlaneGeometry(P.l, 5.2).rotateX(-Math.PI / 2).translate(P.l / 2, FLOOR, -2.6), DIM);
  const back = side([-15, 4.6], [15.3, 4.6]), lights = ARCHES.map((u) => ({ x: X(u), w: 2, z0: 31.6, z1: 34.75, arch: true })); wall(back, FLOOR, BEAM, lights); for (const h of lights) { frame(back, h, .26, .1); if (near) { back.box(h.x - 1.2, h.x + 1.2, 36.4, 37.9, 0, .1); back.box(h.x - 1, h.x + 1, 36.6, 37.7, .05, .13, DIM); } } if (near) for (const u of COLUMNS) back.box(X(u) - .38, X(u) + .38, FLOOR, BEAM, 0, .22);
  for (const u of [-14.9, 15.1]) P.box(X(u) - .4, X(u) + .2, FLOOR, BEAM, -4.6, -3.7, TRIM);
  if (near) { const at = move(P, 15); fixed('front', at); fixed('rest', at); for (const u of COLUMNS) copy('column', move(P, X(u), BEAM - 7.95, -.75)); for (const [a, b] of [[[15.3, 1.5], [15.3, 4.6]], [[-15, 4.6], [-15, 1.5]]]) { const f = side(a, b); copy('rail', move(f, 0, FLOOR, -.4, f.l / 4.5)); } }
  else { for (const u of COLUMNS) { P.put(new THREE.CylinderGeometry(.36, .43, 7, 6, 1, true).translate(X(u), BEAM - 4.45, -.75), TRIM); P.put(new THREE.BoxGeometry(1.1, .95, 1.1).translate(X(u), BEAM - .48, -.75), TRIM); } for (const [a, b] of [[-14.9, -12.4], [-9.05, -6.55], [-3, -1.8], [1.8, 3], [6.55, 9.05], [12.4, 14.9]]) P.box(X(a), X(b), FLOOR, BEAM - 7.95, -1.45, -.02, STONE); P.put(new THREE.PlaneGeometry(P.l, .9).translate(P.l / 2, FLOOR + .45, -.75), DIM); }
  P.box(0, P.l, BEAM, 42.4, -5.2, -.1, STONE); for (const [z0, z1, o] of near ? [[40.75, 40.85, .06]] : [[41.8, 42.9, .75]]) P.box(-o, P.l + o, z0, z1, -5.2, o);
  // gable: wall for the relief, sloping cornices, roof behind
  const mid = P.l / 2, slope = Math.atan2(5.35, mid + .75), run = Math.hypot(5.35, mid + .75), tri = shape([[-.2, 42.9], [P.l + .2, 42.9], [mid, 48.1]]); P.put(new THREE.ShapeGeometry(tri).translate(0, 0, -.36), STONE); for (const s of [-1, 1]) for (const [h, o, d] of near ? [[.32, .75, 0], [.3, .35, .3]] : [[.6, .75, 0]]) P.put(new THREE.BoxGeometry(run, h, 1.1 + o).rotateZ(-s * slope).translate(mid + s * (mid + .75) / 2, 42.9 + 2.675 - d - h / 2 + .3, (o - 1.1) / 2), TRIM);
  for (const s of [-1, 1]) { const x = mid + s * (mid + .7), a = [x, 42.95, .7], b = [x, 42.95, -20.8], c = [mid, 48.4, .7], d = [mid, 48.4, -20.8], g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute((s > 0 ? [a, b, c, b, d, c] : [a, c, b, b, c, d]).flat(), 3)); g.computeVertexNormals(); P.put(g, TILE); }
  for (const [a, b] of [[[15.3, 5.2], [15.3, 20.8]], [[-15, 20.8], [-15, 5.2]]]) wall(side(a, b), 38.6, 42.9, []); { const f = side([15.3, 20.8], [-15, 20.8]); f.put(new THREE.ShapeGeometry(shape([[0, 38.6], [f.l, 38.6], [f.l, 42.9], [f.l / 2, 48.3], [0, 42.9]])), STONE); }
  P.box(mid - .05, mid + .05, 48.2, 55.5, -1.2, -1.1, WHITE);
  // the flag, 3 by 2 m, in a light wind; both sides
  if (near) { const wave = (g) => { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i); p.setXYZ(i, mid + .05 + x, 53.4 + p.getY(i) - .05 * x * x, p.getZ(i) - 1.15 + .16 * x * Math.sin(2.4 * x)); } g.computeVertexNormals(); return g; }, flat = (w, h, x, n, z = 0) => new THREE.PlaneGeometry(w, h, n, 1).translate(x, 1, z); for (const s of [1, -1]) for (const [g, rgb] of [[flat(1.2, 2, .6, 4), GREEN], [flat(1.8, 2, 2.1, 6), RED], [new THREE.CircleGeometry(.5, 14).translate(1.2, 1, .02 * s), GOLD], [flat(.42, .5, 1.2, 1, .04 * s), RED], [flat(.2, .26, 1.2, 1, .06 * s), WHITE]]) { if (s < 0) { const i = g.index.array; for (let k = 0; k < i.length; k += 3) [i[k], i[k + 1]] = [i[k + 1], i[k]]; } P.put(wave(g), rgb); } }

  // roofs: the flat one inside the balustrade, what rises over it
  const lid = (poly, z, rgb) => { const g = new THREE.ShapeGeometry(shape(poly)), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const [x, y] = world(p.getX(i), p.getY(i)); p.setXYZ(i, x, z, -y); } const n = g.toNonIndexed(); n.computeVertexNormals(); stone.push(tint(n, rgb)); };
  lid(BODY, 38.75, ROOF); const block = (u0, u1, v0, v1, z0, z1, rgb, above = rgb) => { const q = [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]; q.forEach((a, i) => wall(side(a, q[(i + 1) % 4]), z0, z1, [], rgb)); lid(q, z1, above); }; for (const [u0, u1, v0, v1, z, rgb] of HIGH) block(u0, u1, v0, v1, 38.6, z, STONE, rgb); block(-12.9, -4.3, 69.6, 76, 20.5, 31, STONE, ROOF);      // the last one: small wing at the back
  for (const [v0, v1, l] of [[20.8, 29, [[4.5, 53], [15, 51], [25, 49]]], [29, 46.5, [[4.5, 57.5], [10, 58], [15, 57], [20, 54], [26.7, 51]]], [46.5, 55.4, [[4.5, 53.5], [15, 52], [26.7, 49.5]]]]) { const f = side([4.5, v0], [26.7, v0]), end = l.at(-1); f.put(new THREE.ExtrudeGeometry(shape([[0, 38.6], [end[0] - 4.5, 38.6], ...l.map(([u, z]) => [u - 4.5, z]).reverse()]), { depth: v1 - v0, bevelEnabled: false }).translate(0, 0, v0 - v1), WHITE); }      // the chamber's roof falls to one side (laser)

  // the new building and the low piece between: white slabs, bands of windows
  for (const [poly, z0, z1, first] of [[NEW, 15, 37.4, 20.5], [LINK, 15, 21, 0]]) { poly.forEach((a, i) => { const f = side(a, poly[(i + 1) % poly.length]), n = Math.floor(f.l / 3.4), holes = []; if (first) for (let z = first; z < z1 - 2.5; z += 3.5) for (const x of spread(.4, f.l - .4, n)) holes.push({ x, w: 2.3, z0: z, z1: z + 1.9 }); else for (const x of spread(0, f.l, Math.max(1, Math.round(f.l / 4)))) if (f.l > 20) holes.push({ x, w: 2.6, z0: 17.6, z1: 20 }); wall(f, z0, z1, holes, WHITE); f.box(0, f.l, z1 - .1, z1 + .35, -.3, .08, WHITE); }); lid(poly, z1, ROOF); }

  // what one cannot walk through: the piers between the arches and the women's blocks; the free side lies on the left from a to b
  const pier = (u0, u1, v0, v1) => { const q = [[u0, v0], [u0, v1], [u1, v1], [u1, v0]].map((p) => world(...p)); q.forEach((a, i) => { const b = q[(i + 1) % 4]; solids.push({ ax: a[0], ay: a[1], bx: b[0], by: b[1], z0: 17, z1: 31 }); }); };
  const cuts = [-15, ...ARCHES.flatMap((u) => [u - HALF, u + HALF]), 15.3]; for (let i = 0; i < cuts.length; i += 2) pier(cuts[i], cuts[i + 1], 0, .9); for (const u of SEATS) pier(u - 1.05, u + 1.05, -1.95, .3);
  const join = (l) => mergeGeometries(l.map((g) => { for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(k)) g.deleteAttribute(k); return g; }));
  if (!near) return { stone: join([...stone, ...panes]), solids };
  return { stone: join(stone), panes: join(panes), copies, solids };
}
