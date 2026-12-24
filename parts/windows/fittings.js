// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What hangs on a window outside: stone frame and hood, iron lattice, balcony, louvred shutters. For finished models with one bare pane per window: it finds the panes by itself, as glaze() does.
//   model.add(fittings(model, { match: /^riv_glass$/, wear: w => w.z > 20 ? { frame: .22, hood: 'pointed', balcony: true, louvres: .5 } : { frame: .22, louvres: .8 } }))      before glaze(), on the same panes
// wear gets { x, y, z, w, h, along, out } (city metres, z up, lower left corner) and returns null for a bare window, or: frame: width of the stone border, hood: 'straight' or 'pointed', lattice: true, balcony: true, louvres: share of leaves that are shut (0 to 1; the others stand open against the wall)
// Windows of nearly the same size share one shape: one draw per kind and size, one more for all louvres. depth: how far the pane lies behind the wall's face; 0 when it stands on the wall: bars and shut leaves then lie 3 cm before it, stone reaches 14 cm back
import * as THREE from 'three';
import { panesOf } from './glass.js';
const STONE = [.52, .49, .43], IRON = [.016, .026, .023], WHITE = [.56, .56, .53];
class Parts {      // x along the wall from the window's middle, y up from its foot, z out of the wall
  constructor() { this.p = []; this.n = []; this.c = []; }
  add(g, c) { g = g.index ? g.toNonIndexed() : g; this.p.push(...g.attributes.position.array); this.n.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) this.c.push(...c); g.dispose(); return this; }
  box(x0, x1, y0, y1, z0, z1, c, turn = 0) { return this.add(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0).rotateZ(turn).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), c); }
  plate(pts, z0, z1, c) { return this.add(new THREE.ExtrudeGeometry(new THREE.Shape(pts.map(q => new THREE.Vector2(...q))), { depth: z1 - z0, bevelEnabled: false }).translate(0, 0, z0), c); }
  done() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); return g; }
}
export function set(w, h, { frame = 0, hood, lattice, balcony }, depth = .2) {
  const s = new Parts(), a = w / 2, f = frame, e = a + f;
  if (f) { s.box(-e, -a, 0, h, -.14, .06, STONE).box(a, e, 0, h, -.14, .06, STONE).box(-e, e, h, h + f, -.14, .06, STONE); if (!balcony) s.box(-e - .05, e + .05, -.16, 0, -.14, .12, STONE); }
  if (hood) { const y = h + f; s.box(-e, e, y, y + .16, -.14, .05, STONE); if (hood === 'pointed') { const lip = (o, z, b, t) => s.plate([[-e - o, y + b], [0, y + b + .34], [e + o, y + b], [e + o, y + b + t], [0, y + b + t + .34], [-e - o, y + b + t]], -.14, z, STONE); lip(.06, .16, .16, .07); lip(.12, .25, .23, .07); s.plate([[-.11, y + .1], [.11, y + .1], [.15, y + .46], [-.15, y + .46]], -.14, .29, STONE); } else s.box(-e - .08, e + .08, y + .16, y + .23, -.14, .15, STONE).box(-e - .15, e + .15, y + .23, y + .31, -.14, .25, STONE); }
  if (lattice) { const k0 = Math.max(0, .08 - depth), n = Math.max(2, Math.round(w / .36)), m = Math.max(2, Math.round(h / .36)), u = w / n, v = h / m, l = Math.hypot(u, v), k = Math.atan2(v, u); for (let i = 1; i < n; i++) s.box(-a + i * u - .011, -a + i * u + .011, 0, h, k0 - .05, k0 - .028, IRON); for (let j = 0; j <= m; j++) s.box(-a, a, j * v - .012, j * v + .012, k0 - .055, k0 - .023, IRON);      // square bars, a cross in every other field
    for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) if ((i + j) % 2 === 0) { const x = -a + (i + .5) * u, y = (j + .5) * v; for (const t of [k, -k]) s.box(x - l / 2, x + l / 2, y - .007, y + .007, k0 - .046, k0 - .032, IRON, t); } }
  if (balcony) { const b = a + f + .12, d = .42; s.box(-b, b, -.16, -.03, -.14, d + .04, STONE); for (const x of [-b + .18, b - .18]) s.add(new THREE.ExtrudeGeometry(new THREE.Shape([[0, -.16], [d * .8, -.16], [d * .7, -.24], [.10, -.42], [0, -.46]].map(q => new THREE.Vector2(...q))), { depth: .1, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(x + .05, 0, 0), STONE);      // cut in the plane of the wall, then turned out of it
    for (const y of [.93, .02]) { s.box(-b, b, y, y + .045, d - .045, d, IRON); for (const x of [-b, b - .045]) s.box(x, x + .045, y, y + .045, 0, d, IRON); }
    const bar = (x, z) => s.add(new THREE.LatheGeometry([[.011, .06], [.011, .28], [.026, .40], [.012, .52], [.012, .66], [.022, .72], [.011, .80], [.011, .93]].map(q => new THREE.Vector2(...q)), 5).translate(x, 0, z), IRON), n = Math.round((2 * b - .05) / .13); for (let i = 0; i <= n; i++) bar(-b + .022 + (2 * b - .045) * i / n, d - .022); for (const x of [-b + .022, b - .022]) for (const z of [.12, .25]) bar(x, z); }
  return s.done();
}
function leaf() {      // half a window wide, hinge at x = 0: .6 x 2.4 m, stretched to the window
  const s = new Parts(); for (const [a, b, c, d] of [[0, .055, 0, 2.4], [.545, .6, 0, 2.4], [.055, .545, 0, .08], [.055, .545, 1.02, 1.10], [.055, .545, 2.32, 2.4]]) s.box(a, b, c, d, -.018, .018, WHITE);
  for (const [a, b] of [[.08, 1.02], [1.10, 2.32]]) for (let y = a + .01; y < b - .03; y += .052) s.add(new THREE.PlaneGeometry(.49, .056).rotateX(-.65).translate(.3, y + .02, 0), WHITE.map(v => v * .92)); return s.done();
}
const looks = {}, look = side => looks[side] ??= new THREE.MeshStandardMaterial({ name: 'windows_fittings', vertexColors: true, roughness: .7, side });
export function fittings(root, { match = /glass|pane/i, wear, depth = .2, gap = .16 } = {}) {
  const sets = [], leaves = [], out = new THREE.Group(); out.name = 'fittings'; root.updateMatrixWorld(true);
  const back = root.matrixWorld.clone().invert(), up = new THREE.Vector3(0, 1, 0), hash = v => { const q = Math.sin(v * 12.9898) * 43758.5453; return q - Math.floor(q); };
  root.traverse(o => { if (!o.isMesh || Array.isArray(o.material) || !match.test(o.material.name)) return; panesOf(o, gap, undefined, q => {
    const what = wear(q); if (!what) return ''; const { louvres, ...rest } = what, key = JSON.stringify(rest), O = new THREE.Vector3(q.out[0], 0, -q.out[1]), U = up.clone().cross(O), at = new THREE.Vector3(q.x + q.along[0] * q.w / 2, q.z, -q.y - q.along[1] * q.w / 2).addScaledVector(O, depth), M = new THREE.Matrix4().makeBasis(U, up, O).setPosition(at).premultiply(back);
    if (Object.values(rest).some(Boolean)) { let t = sets.find(t => t.key === key && Math.abs(q.w / t.W - 1) < .12 && Math.abs(q.h / t.H - 1) < .12); if (!t) sets.push(t = { key, W: q.w, H: q.h, rest, all: [] }); t.all.push(M.clone().scale(new THREE.Vector3(q.w / t.W, q.h / t.H, 1))); }
    if (louvres !== undefined) { const k = hash(q.x * .37 + q.y * .73 + q.z), pair = hash(k * 91) < .8; for (const e of [-1, 1]) { const shut = (pair ? k : hash(k * 7 + e)) < louvres, turn = shut ? 0 : hash(k * 13 + e) < .85 ? Math.PI : 1.9; leaves.push(M.clone().multiply(new THREE.Matrix4().makeRotationY(e < 0 ? -turn : Math.PI + turn).setPosition(e * q.w / 2, 0, shut ? Math.max(-.05, .03 - depth) : .10)).scale(new THREE.Vector3(q.w / 1.2, q.h / 2.4, 1))); } }
    return ''; }); });
  const many = (geometry, side, list) => { const m = new THREE.InstancedMesh(geometry, look(side), list.length); list.forEach((t, i) => m.setMatrixAt(i, t)); m.castShadow = m.receiveShadow = true; m.computeBoundingSphere(); out.add(m); };
  for (const { W, H, rest, all } of sets) many(set(W, H, rest, depth), THREE.FrontSide, all); if (leaves.length) many(leaf(), THREE.DoubleSide, leaves); return out;
}
