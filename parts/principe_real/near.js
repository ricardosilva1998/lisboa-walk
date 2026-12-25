// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Praça do Príncipe Real as a place of the shared walk (parts/sky/NOTES.md, "How a new place plugs in"), after the model of parts/sao_roque/near.js.
// Ground, plain houses and small things are made in the page from data/: floor.json (ground.py), houses.json and bodies.json (houses.py). Trees: parts/trees_lamps/trees_principe_real.glb.
import * as THREE from 'three';
import { lay } from '../ground/lay.js';
import { age } from '../ground/age.js';
import { mow } from '../avenida/lawn.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { addRows } from '../chiado/rows.js';
import { bodies } from '../sao_domingos/near.js';
import { mesh } from '../sao_roque/near.js';
import { box, railing } from '../sao_roque/things.js';
import { street } from './street.js';
import { kerb } from '../kerb/kerb.js';

// ---------- made by hand in Blender: glb/<name>.glb. A file that is not there yet is skipped and its plain stand-in stays.
// at: where the file's own zero point stands (x, y; its height comes from floor.json), null: the file is in project metres already
const HAND = {
  near: { palace: null, cedar: [-661.6, 499.1], fig: [-690.7, 549.1], things: null, republic: null },
  far: { palace_far: null, cedar_far: [-661.6, 499.1], fig_far: [-690.7, 549.1] }, // with the light version
};
const KIND = { asphalt: 'asphalt', sett: 'sett', calcada: 'calcada', kerb: 'calcada', slabs: 'calcada', edge: 'calcada', sand: 'loose', soil: 'loose', grass: 'grass' };
// colour, picture, size of the picture in metres
const LOOK = { asphalt: [[1, 1, 1], 'asphalt', 6], sett: [[.62, .6, .57], 'sett', 3.75, 1.41], calcada: [[.80, .745, .65], 'stones', 3.05], kerb: [[.42, .39, .34]], sand: [[.80, .78, .74], 'sand', 4], slabs: [[.92, .92, .92], 'slabs', 3], edge: [[.30, .275, .23]], grass: [[.72, .80, .55], 'lawn', 3], soil: [[.13, .09, .06]], wall: [[.80, .78, .72], 'wall', 2.4], rail: [[.10, .095, .09]], paint: [[.62, .62, .60]] };
const json = async (u) => { const r = await fetch(u); if (!r.ok) throw new Error(`${u}: ${r.status}`); return r.json(); };
const M = (x, y, z, turn = 0, s = 1) => new THREE.Matrix4().makeRotationY(turn).scale(new THREE.Vector3(s, s, s)).setPosition(x, z, -y);
const tint = (g, rgb) => { g = g.index ? g.toNonIndexed() : g; g.deleteAttribute('uv'); const n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) c.set(rgb, 3 * i); return g.setAttribute('color', new THREE.BufferAttribute(c, 3)); };

// ---------- trees from afar: an uneven clump and a trunk each, one mesh
function clumps(trees) {
  const parts = trees.map(([x, y, z, h], i) => { const r = Math.min(6, .36 * h), g = new THREE.IcosahedronGeometry(r, h > 17 ? 1 : 0), v = g.attributes.position; for (let k = 0; k < v.count; k++) { const q = 1 + .2 * Math.sin(v.getX(k) * 2.1 + i) * Math.sin(v.getZ(k) * 1.7 + i); v.setXYZ(k, v.getX(k) * q, v.getY(k) * q * .85 + h - r * .9, v.getZ(k) * q); }
    return mergeGeometries([tint(g, [.075, .115 + .01 * (i % 3), .035]), tint(new THREE.CylinderGeometry(.14, .24, h * .6, 3, 1, true).translate(0, h * .3, 0), [.13, .12, .10])]).applyMatrix4(M(x, y, z, i * 2.4)); });
  const g = mergeGeometries(parts); g.computeVertexNormals(); return g;
}

// ---------- things on fronts, in metres along the front, up from its ground floor and out from the wall
const onFront = ({ a, b, base }) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; return new THREE.Matrix4().makeBasis(new THREE.Vector3(u[0], 0, -u[1]), new THREE.Vector3(0, 1, 0), new THREE.Vector3(u[1], 0, u[0])).setPosition(a[0], base, -a[1]); };
const block = (x0, x1, y0, y1, z0, z1, rgb) => tint(box(x1 - x0, y1 - y0, z1 - z0).translate((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), rgb);
function lattice(front) { // closed balcony on the blue house at the corner (photo 116): dark lattice you cannot look through, blue frame, a panelled foot, a row of points on top
  const blue = [.018, .062, .105], fine = [.007, .016, .024], [x0, x1, y0, y1, d] = [.45, 9.0, 4.15, 7.35, .95], foot = y0 + .85, p = [block(x0 + .1, x1 - .1, foot, y1, 0, d - .22, [.004, .006, .009]), block(x0, x1, y0 - .1, foot, 0, d - .04, fine), block(x0 - .05, x1 + .05, y0 - .14, y0 + .02, 0, d + .06, blue), block(x0 - .03, x1 + .03, foot - .06, foot + .05, 0, d + .04, blue), block(x0 - .08, x1 + .08, y1 - .1, y1 + .06, 0, d + .1, blue)];
  const wide = (x1 - x0) / 12; for (let i = 0; i <= 12; i++) { const x = x0 + wide * i, w = i % 4 ? .028 : .06; p.push(block(x - w, x + w, y0, y1, d - .05, d + .03, blue)); if (i < 12) { p.push(block(x + .1, x + wide - .1, y0 + .14, foot - .14, d - .05, d, blue), block(x, x + wide, y1 - .62, y1 - .57, d - .05, d + .01, blue)); for (let k = 1; k < 7; k++) p.push(block(x + wide * k / 7 - .013, x + wide * k / 7 + .013, foot, y1, d - .06, d - .03, fine)); } }
  for (let y = foot + .11; y < y1; y += .11) p.push(block(x0, x1, y - .012, y + .012, d - .07, d - .04, fine)); for (let x = x0 + .06; x < x1; x += .15) p.push(tint(new THREE.ConeGeometry(.045, .16, 4, 1, true).translate(x, y1 + .14, d + .04), blue));
  for (const x of [x0, x1]) { p.push(block(x - .035, x + .035, y0, foot, 0, d, blue)); for (let z = .1; z < d; z += .12) p.push(block(x - .02, x + .02, foot, y1, z, z + .035, fine)); }
  return mergeGeometries(p).applyMatrix4(onFront(front));
}
// opening with a low arch, drawn in front of the wall: its frame of stone, the dark inside
const arched = (w, h, rise = .16) => { const a = new THREE.Shape(); a.moveTo(-w / 2, 0); a.lineTo(w / 2, 0); a.lineTo(w / 2, h - rise); a.quadraticCurveTo(0, h + rise, -w / 2, h - rise); a.closePath(); return a; };
const plate = (x, y, z, w, h, rgb, rise, d = 0) => tint((d ? new THREE.ExtrudeGeometry(arched(w, h, rise), { depth: d, bevelEnabled: false, curveSegments: 6 }) : new THREE.ShapeGeometry(arched(w, h, rise), 6)).translate(x, y, z), rgb);
function sash(p, x, y, z, w, h, white = [.66, .65, .60]) { p.push(plate(x, y, z, w, h, white, .16), plate(x, y + .06, z + .008, w - .14, h - .12, [.022, .028, .034], .15), block(x - .035, x + .035, y, y + h - .02, z, z + .03, white), block(x - w / 2 + .03, x + w / 2 - .03, y + h * .68, y + h * .68 + .06, z, z + .03, white)); }
function corner(fronts) { // ground floor of the blue house (photo 116): pale stone on every side, barred windows, on the square two wide blue gates and two blue doors; the cellar shows where the street falls
  const pale = [.70, .66, .55], line = [.42, .385, .31], blue = [.020, .060, .115], deep = [.006, .016, .032], iron = [.014, .02, .024], stone = [], parts = [];
  for (const f of fronts) { const l = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), main = f.id.endsWith('_0'), at = (x) => { const u = Math.min(1, Math.max(0, x / l)) * (f.z.length - 1), i = Math.min(f.z.length - 2, Math.floor(u)); return f.z[i] + (f.z[i + 1] - f.z[i]) * (u - i) - f.base; }, low = Math.min(...f.z) - f.base - .6, m = onFront(f), p = [block(0, l, 4.0, 4.24, 0, .17, pale), block(0, l, 7.2, 7.32, 0, .06, pale)];
    const slab = box(l, 4 - low, .07).translate(l / 2, (4 + low) / 2, .035), v = slab.attributes.position, uv = slab.attributes.uv; for (let i = 0; i < v.count; i++) uv.setXY(i, v.getX(i) / 2.4, v.getY(i) / 2.4); stone.push(slab.applyMatrix4(m));
    for (let y = 3.5; y > low + .3; y -= .5) p.push(block(0, l, y, y + .018, .06, .073, line)); for (const x of [0, l - .62]) p.push(block(x, x + .62, low, 4, 0, .11, pale));
    f.bays.forEach((x, i) => { const gate = main && i < 2, door = main && (i === 4 || i === 5);
      if (gate || door) { const w = gate ? 2.05 : 1.35, h = gate ? 3.25 : 3.05, y = at(x) - .02; p.push(plate(x, y - .3, .05, w + .36, h + .5, pale, .2, .07), plate(x, y, .122, w, h, deep, .2)); for (const s of [-1, 1]) for (const [a, b] of [[.12, .95], [1.05, 1.3], [1.4, h - .85]]) p.push(block(x + s * w / 4 - w / 4 + .09, x + s * w / 4 + w / 4 - .09, y + a, y + b, .122, .15, blue)); p.push(block(x - .03, x + .03, y, y + h - .5, .122, .17, blue), block(x - w / 2, x + w / 2, y + h - .74, y + h - .66, .122, .17, blue)); for (let k = -4; k <= 4; k++) p.push(block(x + k * w / 10 - .012, x + k * w / 10 + .012, y + h - .7, y + h - .16, .122, .14, blue)); return; }
      const y = 1.25; p.push(plate(x, y - .16, .05, 1.5, 2.4, pale, .16, .06)); sash(p, x, y, .115, 1.12, 2.05); for (let k = main ? -3 : -4; k <= 4; k++) p.push(block(x + k * .13 - .009, x + k * .13 + .009, y, y + (main ? 1.95 : .5), .15, .17, iron)); if (!main) p.push(block(x - .56, x + .56, y + .48, y + .52, .15, .18, iron));
      if (at(x) < -1.5) p.push(plate(x, at(x) + .35, .075, .95, .62, pale, .1), plate(x, at(x) + .42, .08, .75, .48, iron, .1)); });
    parts.push(mergeGeometries(p).applyMatrix4(m)); }
  return { stone: mergeGeometries(stone), parts: mergeGeometries(parts) };
}
function dormers(fronts) { // one over every window, each with its own small tiled roof behind the balustrade (photo 116)
  const pale = [.66, .63, .55], tile = [.33, .115, .055], p = [], tri = new THREE.Shape([[-.92, 0], [.92, 0], [0, .52]].map((q) => new THREE.Vector2(...q)));
  for (const f of fronts) { const y = f.top - f.base, m = onFront(f), q = []; for (const x of f.bays) { q.push(block(x - .68, x + .68, y + .3, y + 2.75, -2.3, -.42, pale), tint(new THREE.ExtrudeGeometry(tri, { depth: 2.2, bevelEnabled: false }).translate(x, y + 2.75, -2.45), tile), block(x - .95, x + .95, y + 2.68, y + 2.77, -2.45, -.22, tile)); sash(q, x, y + 1.35, -.41, .92, 1.2); } if (q.length) p.push(mergeGeometries(q).applyMatrix4(m)); }
  return mergeGeometries(p);
}
function gable(left, right) { // middle part of Faria: three arched windows and a pediment with a round field in front of the slate roof (photo 22)
  const m = onFront(left), w = Math.hypot(right.b[0] - left.a[0], right.b[1] - left.a[1]), y = left.top - left.base, wall = [.62, .63, .50], pale = [.72, .70, .63], tri = new THREE.Shape([[-.3, 0], [w + .3, 0], [w / 2, 2.3]].map((q) => new THREE.Vector2(...q)));
  const p = [block(0, w, y, y + 3.5, -1.2, .02, wall), block(-.3, w + .3, y + 3.5, y + 3.8, -1.2, .4, pale), tint(new THREE.ExtrudeGeometry(tri, { depth: 1.3, bevelEnabled: false }).translate(0, y + 3.8, -1.1), pale), ...[0, w - .4].map((x) => block(x, x + .4, y, y + 3.5, 0, .12, pale))];
  // relief in the gable, windows with frames behind one balcony
  const relief = [.50, .48, .41]; p.push(tint(new THREE.TorusGeometry(.5, .07, 4, 12).scale(1, .8, .6).translate(w / 2, y + 4.75, .22), relief), tint(new THREE.SphereGeometry(.3, 7, 5).scale(1, .9, .35).translate(w / 2, y + 4.75, .22), relief)); for (const s of [-1, 1]) for (const [dx, r, dy] of [[.85, .27, 4.55], [1.4, .21, 4.42], [1.85, .15, 4.32]]) p.push(tint(new THREE.TorusGeometry(r, .055, 4, 8, 5).scale(s, 1, .6).translate(w / 2 + s * dx * Math.min(1, w / 6), y + dy, .22), relief));
  for (const x of [.22, .5, .78]) { p.push(plate(w * x, y + .1, .02, 1.42, 2.75, pale, .3, .06)); sash(p, w * x, y + .12, .085, 1.1, 2.45); } p.push(block(.1, w - .1, y - .02, y + .1, 0, .62, pale));
  return mergeGeometries(p).applyMatrix4(m);
}
function gableRail(left, right) { // its iron, only from near
  const p = [], w = Math.hypot(right.b[0] - left.a[0], right.b[1] - left.a[1]), y = left.top - left.base; const iron = [.018, .022, .022]; for (const h of [.18, .95]) p.push(block(.12, w - .12, y + h, y + h + .035, .56, .6, iron)); for (let x = .14; x < w - .1; x += .125) p.push(block(x - .009, x + .009, y + .1, y + .97, .57, .59, iron));
  return mergeGeometries(p).applyMatrix4(onFront(left));
}
function stoneFoot(fronts) { // Faria (photo 22): stone up to the ground floor's sills with joints, a ledge, barred cellar windows; a cover strip where the tall door's leaves meet
  const pale = [.70, .68, .61], line = [.40, .38, .33], dark = [.02, .022, .024], p = [];
  for (const f of fronts) { const l = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), q = [], door = f.shops.length; if (door) q.push(block(l / 2 - .05, l / 2 + .05, -.1, 6.2, -.3, .03, [.085, .034, .018]));
    else { q.push(block(0, l, -1.2, 4.72, 0, .06, pale), block(0, l, 4.66, 4.86, 0, .2, pale)); for (const y of [.55, 1.9, 2.7, 3.5]) q.push(block(0, l, y, y + .025, 0, .064, line)); if (f.bays.length > 1) for (const x of f.bays) { q.push(plate(x, .25, .062, 1.7, 1.28, line, .22, .03), plate(x, .34, .094, 1.5, 1.1, dark, .22)); for (let k = -.6; k < .65; k += .15) q.push(block(x + k - .012, x + k + .012, .34, 1.4 - .35 * k * k, .094, .115, [.03, .035, .03])); } }
    p.push(mergeGeometries(q).applyMatrix4(onFront(f))); }
  return mergeGeometries(p);
}
function lookout({ p: c, top }) { // the small room on the roof of Faria: windows on every side, a ledge, a low roof
  const p = [], wall = [.56, .57, .46], pale = [.70, .68, .61]; c.forEach((a, i) => { const b = c[(i + 1) % 4], l = Math.hypot(b[0] - a[0], b[1] - a[1]), q = [block(-.2, l + .2, -.3, 0, -.2, .28, pale), block(-.04, l + .04, -4.1, -3.95, 0, .12, pale)]; for (const x of [.3, .7]) { q.push(plate(l * x, -2.95, .055, 1.25, 2.4, pale, .2)); sash(q, l * x, -2.8, .065, .95, 2.1); } p.push(mergeGeometries(q).applyMatrix4(onFront({ a, b, base: top }))); });
  const [x, y] = [0, 1].map((k) => c.reduce((n, q) => n + q[k] / 4, 0)), r = Math.hypot(c[0][0] - x, c[0][1] - y) + .35; p.push(tint(new THREE.ConeGeometry(r, 1.3, 4, 1).rotateY(Math.atan2(c[0][0] - x, -(c[0][1] - y))).translate(x, top + .6, -y), [.075, .078, .085])); return mergeGeometries(p);
}
function balustrades(fronts) { // stone, on the edge of the roof (photos 116, 167)
  const pale = [.68, .65, .57], p = [];
  for (const f of fronts) { const l = Math.hypot(f.b[0] - f.a[0], f.b[1] - f.a[1]), y = f.top - f.base + .32, q = [block(0, l, y, y + .14, .02, .3, pale), block(0, l, y + .8, y + .94, .0, .32, pale)], n = Math.max(1, Math.round(l / 2.8)), one = tint(new THREE.CylinderGeometry(.05, .085, .68, 5, 1, true), pale);
    for (let i = 0; i <= n; i++) { const x = l * i / n; q.push(block(Math.max(0, x - .17), Math.min(l, x + .17), y, y + 1, -.01, .33, pale)); } for (let x = .3; x < l - .2; x += .27) if (Math.abs((x / l * n + .5) % 1 - .5) * l / n > .22) q.push(one.clone().translate(x, y + .47, .16)); p.push(mergeGeometries(q).applyMatrix4(onFront(f))); }
  return mergeGeometries(p);
}
// Arco do Evaristo: the round arch at the right end of the blue house and the passage behind it (photo 116); floor: PASSAGE in ground.py
function passage(ground) {
  const outer = [[-581.62, 465.42], [-580.24, 462.98]], inner = [[-578.43, 470.4], [-576.2, 468.92]], top = 71.67, p = [], pale = [.66, .60, .47], lime = [.50, .47, .40];
  for (const [a, b] of [outer, [inner[1], inner[0]]]) { // a wall with a round-topped hole, frame round it
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), base = Math.min(...[a, b].map((q) => ground(q[0], q[1])?.z ?? 67)) - .3, h = top - base, r = l / 2 - .34, spring = 66.9 + 2.5 - base, hole = (k) => { const s = new THREE.Path(); s.moveTo(l / 2 - r - k, -.01); s.lineTo(l / 2 + r + k, -.01); s.lineTo(l / 2 + r + k, spring); s.absarc(l / 2, spring, r + k, 0, Math.PI); s.lineTo(l / 2 - r - k, -.01); return s; };
    for (const [shape, k, d, z, rgb] of [[new THREE.Shape([[0, -.02], [l, -.02], [l, h], [0, h]].map((q) => new THREE.Vector2(...q))), 0, .4, -.42, pale], [new THREE.Shape(hole(.2).getPoints(10)), 0, .05, -.02, [.74, .69, .57]]]) { shape.holes.push(hole(k)); p.push(tint(new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: false, curveSegments: 10 }).translate(0, 0, z), rgb).applyMatrix4(onFront({ a, b, base }))); } }
  const quad = (a, b, c, d) => { const g = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([a, b, c, a, c, d].flatMap(([x, y, z]) => [x, z, -y]), 3)); g.computeVertexNormals(); p.push(tint(g, lime)); }, in_ = (l, k) => [l[0][0] + (l[1][0] - l[0][0]) * k, l[0][1] + (l[1][1] - l[0][1]) * k], [A, B, C, D] = [in_(outer, .11), in_(outer, .89), in_(inner, .11), in_(inner, .89)];
  quad([...C, 66], [...A, 66], [...A, 70.7], [...C, 70.7]); quad([...B, 66], [...D, 66], [...D, 70.7], [...B, 70.7]); quad([...A, 70.68], [...B, 70.68], [...D, 70.68], [...C, 70.68]);
  for (const g of p) { if (!g.attributes.normal) g.computeVertexNormals(); } return mergeGeometries(p);
}
// plain stand-ins for things.glb: basin, two kiosks, foot of the monument
function standIns({ pond, level }) {
  const stone = [.42, .40, .35], c = [-690, 503.2], p = [], ring = (h0, h1, k0, k1) => pond.forEach((a, i) => { const b = pond[(i + 1) % pond.length], q = (v, k, z) => [c[0] + (v[0] - c[0]) * k, z, -(c[1] + (v[1] - c[1]) * k)], [A, B, C, D] = [q(a, k0, h0), q(b, k0, h0), q(b, k1, h1), q(a, k1, h1)]; for (const t of [[A, C, B, A, D, C], [A, B, C, A, C, D]]) p.push(tint(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(t.flat(), 3)), stone)); });
  const z = level.pond; ring(z - .4, z + .9, 1, 1); ring(z + .9, z + .9, 1, .95); ring(z + .9, z + .2, .95, .95); for (const g of p) g.computeVertexNormals();
  for (const [[x, y], h, rgb] of [[[-618.6, 487], level.kiosks[0], [.05, .10, .07]], [[-701.5, 587.7], level.kiosks[1], [.45, .07, .07]]]) p.push(tint(new THREE.CylinderGeometry(2.1, 2.1, 2.7, 8).translate(0, 1.35, 0), rgb).applyMatrix4(M(x, y, h, .4)), tint(new THREE.CylinderGeometry(.3, 2.9, .9, 8).translate(0, 3.1, 0), [.55, .55, .52]).applyMatrix4(M(x, y, h, .4)));
  p.push(tint(new THREE.CylinderGeometry(.55, .8, 3, 4).translate(0, 1.5, 0), stone).applyMatrix4(M(-644, 487.6, level.monument, .4)));
  const water = new THREE.ShapeGeometry(new THREE.Shape(pond.map(([x, y]) => new THREE.Vector2(c[0] + (x - c[0]) * .96, c[1] + (y - c[1]) * .96)))).rotateX(-Math.PI / 2).translate(0, z + .55, 0);
  return { solid: mergeGeometries(p.map((g) => (g.attributes.normal || g.computeVertexNormals(), g))), water };
}

// all meshes of a hand-made file that share a material become one: things.glb has 40, one draw each
function joined(root) {
  root.updateMatrixWorld(true); const by = new Map(), back = root.matrixWorld.clone().invert(); root.traverse((o) => o.isMesh && by.set(o.material, [...by.get(o.material) ?? [], o]));
  for (const [material, list] of by) { if (list.length < 2) continue; const keys = Object.keys(list[0].geometry.attributes).filter((k) => list.every((o) => o.geometry.attributes[k]));
    const one = mergeGeometries(list.map((o) => { const g = o.geometry.clone(); for (const k of Object.keys(g.attributes)) if (!keys.includes(k)) g.deleteAttribute(k); return g.applyMatrix4(back.clone().multiply(o.matrixWorld)); }));
    if (!one) continue; for (const o of list) { o.removeFromParent(); o.geometry.dispose(); }
    root.add(Object.assign(new THREE.Mesh(one, material), { name: material.name, castShadow: true, receiveShadow: true })); }
  return root;
}

// changes to a loaded file's materials, inside kit.load: later ones are never seen
const patch = (g, name, what, change) => g.traverse((o) => { const m = o.material; if (m?.name !== name || m.userData.pr) return; m.userData.pr = true; const was = m.onBeforeCompile, key = m.customProgramCacheKey(); m.onBeforeCompile = function (s, r) { was.call(this, s, r); s.fragmentShader = change(s.fragmentShader); }; m.customProgramCacheKey = () => key + what; });
const dull = (k) => (t) => t.replace('#include <aomap_fragment>', `#include <aomap_fragment>\n reflectedLight.indirectSpecular *= ${k}; reflectedLight.directSpecular *= ${k};`);
const iron = (g) => patch(g, 'iron', ' pr iron', dull('.22')); // painted iron in the shade mirrored the sky and turned light grey
// the basin's water: the dark of the city's own ponds (far/tiles.js, kind 14) and what they lack, trees, houses and pyramids upside down (photos 154, 163): data/mirror.webp is the view all round from the middle (mirror.py), the five pyramids are worked out
const pond = (mirror) => (g) => { iron(g); patch(g, 'water', ' pr pond', (t) => dull('.04')(t).replace('#include <common>', `#include <common>
  uniform sampler2D prMirror;
  float pH(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
  float pN(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(pH(i), pH(i + vec2(1, 0)), f.x), mix(pH(i + vec2(0, 1)), pH(i + 1.), f.x), f.y); }`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
  { vec3 at = (inverse(viewMatrix) * vec4(-vViewPosition, 1.)).xyz, v = normalize(at - cameraPosition); vec2 p = vec2(at.x + 690., -at.z - 503.2), q = p * vec2(1.3, 2.1); float px = max(length(dFdx(p)), length(dFdy(p))), soft = 1. - smoothstep(.03, .3, px), wave = (pN(q + pN(p * .7) * 1.5) - .5) * .6 + (pN(q * 3.7) - .5) * .4;
    vec3 r = normalize(vec3(v.x + wave * .012 * soft, -v.z, abs(v.y) + wave * .035 * soft)); r.z = max(r.z, .004); vec2 d = normalize(r.xy); float b = dot(p, d), far_ = -b + sqrt(max(0., b * b - dot(p, p) + 576.)), rise = r.z / length(r.xy); vec2 e = p + d * far_; // the ring of trees stands 24 m from the middle
    vec3 seen = textureLod(prMirror, vec2(atan(e.y, e.x) / 6.2832, clamp(far_ * rise / 24. / .9, .01, .99)), 0.).rgb;
    for (int i = 0; i < 5; i++) { float a = .5 + float(i) * 1.25664; vec2 o = p - 5.4 * vec2(cos(a), sin(a)); mat2 m = mat2(cos(a), -sin(a), sin(a), cos(a)); o = m * o; vec3 l = vec3(m * r.xy, r.z); float t0 = 0., t1 = 60.; vec3 c = vec3(0.);
      for (int k = 0; k < 4; k++) { vec3 n = k == 0 ? vec3(1, 0, .758) : k == 1 ? vec3(-1, 0, .758) : k == 2 ? vec3(0, 1, .758) : vec3(0, -1, .758); float s = dot(n, l), u = (.568 - dot(n.xy, o)) / s; if (s < 0.) { if (u > t0) { t0 = u; c = vec3(.50, .53, .47) * (k == 0 ? .8 : k == 1 ? 1. : k == 2 ? .65 : .9); } } else t1 = min(t1, u); }
      if (t0 > 0. && t0 < t1) seen = t0 * l.z < .09 ? vec3(.03) : c; }
    float flat_ = 1. - abs(v.y); diffuseColor.rgb = mix(vec3(.050, .040, .018) * (.8 + .4 * pN(p * .23)), seen * .8, .10 + .75 * pow(flat_, 3.)); }`)); g.traverse((o) => { const m = o.material; if (m?.name !== 'water' || m.userData.mirror) return; m.userData.mirror = true; const was = m.onBeforeCompile; m.onBeforeCompile = function (s, r) { s.uniforms.prMirror = { value: mirror }; was.call(this, s, r); }; }); };
const metal = (g) => g.traverse((o) => { if (o.isMesh) { o.castShadow = o.receiveShadow = true; const b = /bronze/.test(o.name); o.material.metalness = b ? .5 : 0; o.material.roughness = b ? .55 : .95; } });

export async function addPrincipeReal(scene, kit) {
  const data = (name) /* names in full: publish/build.py copies what it finds in quotes */ => json(new URL('./' + name, import.meta.url)), pic = async (file, space) => Object.assign(await new THREE.TextureLoader().loadAsync(new URL('./' + file, import.meta.url).href), { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: 8, colorSpace: space });
  const PICTURES = { asphalt: ['data/asphalt_c.webp', 'data/asphalt_n.webp'], stones: ['data/stones_c.webp', 'data/stones_n.webp'], sett: ['data/sett_c.webp', 'data/sett_n.webp'], slabs: ['data/slabs_c.webp', 'data/slabs_n.webp'], sand: ['data/sand_c.webp'],  lawn: ['data/lawn_c.webp', 'data/lawn_n.webp'] /* Parque's, watered: deeper green (photo 49) */, wall: ['data/wall_c.webp'] };
  const [plan, houses, behind, garden, cars, worn, mirror, ...sheets] = await Promise.all([data('data/floor.json'), data('data/houses.json'), data('data/bodies.json'), data('data/solid.json') /* benches, busts, basin fence, roots: things.py */, data('data/rows.json') /* kerb lines for parts/kerb */, pic('data/worn.webp', THREE.NoColorSpace) /* ground.py */, pic('data/mirror.webp', THREE.SRGBColorSpace) /* mirror.py */, ...Object.values(PICTURES).map((l) => Promise.all(l.map((f, i) => pic(f, i ? THREE.NoColorSpace : THREE.SRGBColorSpace))))]);
  const maps = Object.fromEntries(Object.keys(PICTURES).map((k, i) => [k, sheets[i]])), own = [], shapes = [], { level } = plan;
  const material = (o) => { const m = new THREE.MeshStandardMaterial({ roughness: .9, ...o }); Object.assign(m.defines, kit.defines); own.push(m); return m; };
  const show = (g, m, name, shadow = true) => { const o = Object.assign(new THREE.Mesh(g, m), { name: 'pr ' + name, castShadow: shadow, receiveShadow: true }); shapes.push(g); return o; };
  const floor = Object.assign(new THREE.Group(), { name: 'pr floor' }), feet = new THREE.Group();
  for (const [name, part] of Object.entries(plan.mesh)) { const [rgb, sheet, w = 1, h = w] = LOOK[name], [map = null, normalMap = null] = maps[sheet] ?? [], o = mesh(name, part, plan.at, material({ name: name === 'grass' ? 'grass' : 'pr_' + name /* lawn.js knows it by this name */, map, normalMap, color: new THREE.Color(...rgb), ...(name === 'rail' ? { roughness: .5, metalness: .6 } : {}) }), [w, h]); o.name = 'pr_' + name; shapes.push(o.geometry); floor.add(o); if (KIND[name]) feet.add(new THREE.Mesh(o.geometry, new THREE.MeshBasicMaterial({ name }))); }
      // dirt at walls and kerbs, relaid pieces, hollows, moss (parts/ground)
  const { outline } = await data('place.json'); lay(floor, { outline, walls: plan.walls.map(([ax, ay, bx, by]) => ({ ax, ay, bx, by })), posts: plan.posts.map(([x, y]) => ({ x, y, r: .07 })), use: .9, only: /^pr_(asphalt|sett|calcada|kerb|slabs|sand)$/ }); worn.wrapS = worn.wrapT = mirror.wrapT = THREE.ClampToEdgeWrapping;
  { const m = floor.getObjectByName('pr_grass').material; m.normalScale.setScalar(.35); m.onBeforeCompile = (s) => { s.uniforms.prWorn = { value: worn }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D prWorn;').replace('#include <map_fragment>', `#include <map_fragment>
    { vec2 w = vMapUv * 3.; float dry = .55 * lNoise(w * .07) + .3 * lNoise(w * .23 + 9.) + .15 * lNoise(w * 1.1 + 4.), fine = lNoise(w * vec2(38., 9.)) * lNoise(w.yx * vec2(31., 8.)); diffuseColor.rgb *= mix(vec3(.80, .97, .80), vec3(1.30, 1.06, 1.10), smoothstep(.40, .68, dry)) * (.86 + .5 * fine); } // Parque's patches and grain (parque/near.js, worn)
    { vec2 w = (inverse(viewMatrix) * vec4(-vViewPosition, 1.)).xz; float e = texture2D(prWorn, (vec2(w.x, -w.y) - vec2(-760., 440.)) / 153.6).r * 2.4, n = .6 * lNoise(w * .55) + .3 * lNoise(w * 2.3) + .1 * lNoise(w * 9.), bare = smoothstep(1.2, .1, e + 3.2 * (n - .42)); // trodden bare beside the paths
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.27, .215, .145) * (.75 + .5 * lNoise(w * 5.)), .82 * bare); }`).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.specularF90 = .06; material.specularColor *= .3; material.specularColorBlended *= .3;'); }; } // blades shade each other: without this a lawn seen flat mirrors the sky and turns mint (props/skin.js)
  mow(floor); age(floor, { only: /^pr_sand$/, sunk: .7, moss: .3 });
  const ground = kit.floor(feet, /./, KIND), paint = material({ name: 'pr_painted', vertexColors: true, roughness: .8, side: THREE.DoubleSide });
  const rows = addRows(scene, houses.map(({ balustrade, ...f }) => f), { near: 14, dense: true }), backs = Object.assign(bodies(behind.filter((b) => !b.hand), kit), { name: 'pr backs' }), palace = Object.assign(bodies(behind.filter((b) => b.hand), kit), { name: 'pr palace, stand-in' });
  const blue = houses.filter((f) => /^96494500_\d/.test(f.id)), foot = corner(blue), ashlar = show(foot.stone, material({ name: 'pr_ashlar', map: maps.wall[0], color: new THREE.Color(1.12, 1.10, 1.02) }), 'ashlar');
  const front = (id) => houses.find((f) => f.id.startsWith(id)), part = (id, l) => houses.find((f) => f.id.startsWith(id) && f.id.endsWith(l)), extras = show(mergeGeometries([gable(part(96494536, 'b'), part(96494536, 'd')), passage(ground), stoneFoot(houses.filter((f) => f.id.startsWith('96494536_9'))), lookout(behind.find((b) => b.id === 'tower'))]), paint, 'gable and arch'), stand = standIns(plan);
  const put = (list) => Promise.all(Object.entries(list).map(async ([name, at]) => { try { const g = await kit.load(`principe_real/glb/${name}.glb`, { republic: { dress: metal }, things: { dress: pond(mirror) }, cedar: { dress: iron } }[name]); if (at) g.position.set(at[0], level[name.split('_')[0]], -at[1]); return [name, g]; } catch { return null; } })).then((l) => Object.fromEntries(l.filter(Boolean))); // not made yet: the stand-in stays
  const far = await put(HAND.far);
  const clump = show(clumps([...plan.trees.filter((t) => t[3] > 7), ...(far.fig_far ? [] : [[-690.7, 549.1, level.fig, 15.5]])]), paint, 'trees from afar'), basin = Object.assign(new THREE.Group(), { name: 'pr stand-ins' }); basin.add(show(stand.solid, paint, 'basin and kiosks'), show(stand.water, material({ name: 'pr_water', color: new THREE.Color(.03, .035, .02), roughness: .06 }), 'water', false));
  const fine = floor.children.filter((o) => /paint|rail|edge/.test(o.name)), detail = (on) => { for (const o of fine) o.visible = on; }; detail(false); // paint, rails and the beds' stone edges only with the real thing
  scene.add(floor, backs, palace, extras, ashlar, basin, clump);
  for (const g of Object.values(far)) scene.add(g); palace.visible = !far.palace_far;

  // near: real trees, plants, railing and posts
  const near = Object.assign(new THREE.Group(), { name: 'pr near' }), bar = material({ name: 'pr_iron', color: new THREE.Color(.035, .05, .04), roughness: .6, metalness: .3 });
  const { bars, spots } = railing(plan.fence), many = (g, list) => { const l = list.map((x) => g.clone().applyMatrix4(x)); g.dispose(); return l; };      // one mesh, one draw for the whole railing
  near.add(show(mergeGeometries([balustrades(houses.filter((f) => f.balustrade)), foot.parts, gableRail(part(96494536, 'b'), part(96494536, 'd')), lattice(front('96494500_0')), dormers(houses.filter((f) => f.id.startsWith('96494500')))]), paint, 'balustrades, lattice, dormers'));
  { const all = [bars, ...many(new THREE.CylinderGeometry(.009, .009, .86, 4, 1, true).translate(0, .5, 0), spots.map(([x, y, z]) => M(x, y, z))), ...many(mergeGeometries([new THREE.CylinderGeometry(.05, .06, .82, 8).translate(0, .41, 0), new THREE.SphereGeometry(.07, 8, 5).translate(0, .87, 0)]), plan.posts.map(([x, y, z]) => M(x, y, z)))].map((g) => { g = g.index ? g.toNonIndexed() : g; for (const k of Object.keys(g.attributes)) if (!/^(position|normal)$/.test(k)) g.deleteAttribute(k); return g; }); near.add(show(mergeGeometries(all), bar, 'railing')); }
  const planted = plan.shrubs.filter(([x, y]) => Math.sin(x * .19 + 2 * Math.sin(y * .11)) + Math.sin(y * .23 + 1.4 * Math.sin(x * .13))  > .0); // groups of low shrubs, lawn between them
  let tufts = null, crowns = null, low = null, big = [], small = [], leafed = []; near.visible = false; scene.add(near);
  const things = street({ plan, ground, material }); near.add(things.group); shapes.push(...things.geometries);
  let real = null, job = 0, last = null;
  const tall = { strelitzia_0: [], flax_0: [] }, roomy = (x, y, r) => [0, 1, 2, 3, 4, 5, 6, 7].every((i) => ground(x + r * Math.cos(i * .785), y + r * Math.sin(i * .785))?.kind === 'grass'); // giant strelitzia and flax between the shrubs (photo 49)
  for (const [i, [x, y, z]] of planted.entries()) for (const [k, r, gap] of [['strelitzia_0', 2.4, 13], ['flax_0', 1.3, 8]]) if (roomy(x, y, r) && [...tall.strelitzia_0, ...tall.flax_0].every((q) => Math.hypot(q[0] - x, q[1] - y) > gap) && plan.trees.every((t) => Math.hypot(t[0] - x, t[1] - y) > r)) { tall[k].push([x, y, z, .75 + .3 * Math.abs(Math.sin(i))]); break; }
  function grow(eye) { // shrubs within 27 m; the big ones in full within 22 m, beyond as simple crowns
    if (last && last.distanceTo(eye) < 3) return false; last = eye.clone(); const near_ = (o, d) => { const x = o[12] - eye.x, z = o[14] - eye.z; return x * x + z * z < d * d; }, deal = (mesh, l) => { l.forEach((m, i) => mesh.instanceMatrix.array.set(m, 16 * i)); mesh.count = l.length; mesh.visible = l.length > 0; mesh.instanceMatrix.needsUpdate = true; };
    deal(crowns, big.filter((o) => near_(o, 22))); deal(low, small.filter((o) => near_(o, 27))); deal(tufts, big.filter((o) => !near_(o, 22))); for (const [l, full, plain] of leafed) { deal(full, l.filter((o) => near_(o, 22))); deal(plain, l.filter((o) => !near_(o, 22))); } return true;
  }
  const RING = (r, n, from = 0) => Array.from({ length: n }, (_, i) => [-661.6 + r * Math.cos(from + i * 2 * Math.PI / n), 499.1 + r * Math.sin(from + i * 2 * Math.PI / n)]), solid = ([x, y], r, z, h = 3) => ({ x, y, r, z0: z - 1, z1: z + h });
  const place = {
    ground,
    walls: [...plan.walls.map(([ax, ay, bx, by, z0, z1]) => ({ ax, ay, bx, by, z0, z1 })), ...things.walls, ...garden.walls, ...houses.filter((f) => f.id.startsWith('96494628')).map((f) => ({ ax: f.a[0], ay: f.a[1], bx: f.b[0], by: f.b[1], z0: f.base - 1, z1: f.base + 3 }))], street: things,
    posts: [...things.posts, ...garden.posts, ...plan.trees.map(([x, y, z, h]) => solid([x, y], h > 12 ? .4 : .25, z)), ...plan.posts.map(([x, y, z]) => solid([x, y], .07, z, .9)), solid([-661.6, 499.1], 3.5, level.cedar), ...[...RING(12.3, 16), ...RING(7.6, 8)].map((p) => solid(p, .09, level.cedar)), // cedar.py: fence round the trunk, posts of the trellis
      solid([-690.7, 549.1], 1.6, level.fig), solid([-618.6, 487], 2.2, level.kiosks[0]), solid([-701.5, 587.7], 2.2, level.kiosks[1]), solid([-644, 487], 1.1, level.monument), ...tall.strelitzia_0.map(([x, y, z]) => solid([x, y], .5, z))],
    async full(eye) {
      if (real) return; const my = ++job, [wood, hand, beds, green] = await Promise.all([kit.load('trees_lamps/trees_principe_real.glb'), put(HAND.near), kit.load('props/beds.glb'), kit.load('trees_lamps/kit_garden.glb'), rows.full(eye), row.load(kit)]);
      if (my !== job) { for (const g of [wood, beds, green, ...Object.values(hand)]) kit.drop(g); row.drop(kit); return; }
      for (const k of ['things', 'palace', 'cedar']) if (hand[k]) joined(hand[k]); wood.traverse((o) => { if (/_far/.test(o.name)) o.visible = false; else if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } });
      const copies = (g, m, n, name) => { const o = new THREE.InstancedMesh(g, m, n); o.name = 'pr ' + name; o.castShadow = o.receiveShadow = true; o.frustumCulled = false; wood.add(o); return o; }, at = new THREE.Matrix4(), of = (name) => { const o = near.getObjectByName('pr st ' + name); o.visible = false; return Array.from({ length: o.count }, (_, i) => { o.getMatrixAt(i, at); return at.clone(); }); };
      // a shrub is the crown of the small dark tree, its trunk under the earth
      const leafy = wood.getObjectByName('dark'), squat = new THREE.Matrix4().makeScale(.29, .25, .29).setPosition(0, -.84, 0); big = of('bush').map((m) => m.multiply(squat).toArray());
      small = planted.map(([x, y, z], i) => { const k = .8 + .6 * Math.abs(Math.sin(i * 7.3)); return at.makeRotationY(i * 1.9).scale(new THREE.Vector3(k, .9 * k, k)).setPosition(x, z + .04 * k, -y).toArray(); }); // the cushion reaches .14 below its origin: deeper, the lawn cuts its leaves off in straight lines; higher, tufts hang free
      crowns = copies(leafy.geometry, leafy.material, big.length, 'bushes'); tufts = copies(wood.getObjectByName('dark_far').geometry, leafy.material, big.length, 'bushes from afar'); const mound = beds.getObjectByName('mound_0'), leaves = mound.geometry.clone(), ix = [...leaves.index.array], uv = leaves.attributes.uv; shapes.push(leaves); leaves.setIndex(ix.filter((_, i) => { const t = ix.slice(i - i % 3, i - i % 3 + 3); return Math.max(...t.map((v) => Math.hypot(uv.getX(v) - uv.getX(t[0]), uv.getY(v) - uv.getY(t[0])))) > .002; })); // without its dark core, an open box that showed between the leaves
      low = copies(leaves, mound.material, small.length, 'plants'); low.castShadow = false; // the shared leafy cushion
      // clipped hedge along the roads: the shared one; tall leaves in groups: shared bed plants
      const hedge = of('hedge').map((m) => m.multiply(new THREE.Matrix4().makeScale(1.03, .74, .8))); for (const k of ['hedge_1m', 'hedge_1m_fringe']) { const o = green.getObjectByName(k), c = copies(o.geometry, o.material, hedge.length, k); hedge.forEach((m, i) => c.setMatrixAt(i, m)); }
      leafed = Object.entries(tall).map(([k, l]) => [l.map(([x, y, z, s], i) => M(x, y, z - .03, i * 2.3, s).toArray()), ...[k, k + '_far'].map((q) => { const o = beds.getObjectByName(q); return copies(o.geometry, o.material, l.length, q); })]);
      hand.beds = beds; hand.green = green; beds.visible = green.visible = false;
      real = { wood, hand }; scene.add(wood, row.root, ...Object.values(hand)); near.visible = true; detail(true); clump.visible = false; for (const g of Object.values(far)) g.visible = false; palace.visible = !hand.palace; basin.visible = !hand.things;
      last = null; place.update(eye ?? new THREE.Vector3(-690, 68, -480));
    },
    light() { job++; if (real) { for (const g of [real.wood, ...Object.values(real.hand)]) kit.drop(g); for (const o of real.wood.children) if (o.isInstancedMesh) o.dispose(); row.root.removeFromParent(); row.drop(kit); real = null; } rows.light(); near.visible = false; detail(false); clump.visible = basin.visible = true; for (const g of Object.values(far)) g.visible = true; palace.visible = !far.palace_far; },
    update(eye) { const a = rows.update(eye); if (!real) return a; const b = grow(eye), c = row.update(eye); return a || b || c; },
    dispose() { place.light(); rows.dispose(); for (const g of Object.values(far)) kit.drop(g); scene.remove(floor, backs, palace, extras, ashlar, basin, clump, near); worn.dispose(); mirror.dispose(); near.traverse((o) => o.isInstancedMesh && o.dispose()); for (const o of [backs, palace]) { o.geometry.dispose(); o.material.dispose(); } for (const g of shapes) g.dispose(); for (const m of own) m.dispose(); for (const t of [...Object.values(maps).flat(), ...things.textures]) t.dispose(); },
  };
  const row = kerb(ground, cars.lines, { open: cars.open, posts: [...place.posts], walls: [...place.walls] }); place.walls.push(...row.walls); place.posts.push(...row.posts); // parked cars, van, scooters, signs, bollards along data/rows.json
  return place;
}
