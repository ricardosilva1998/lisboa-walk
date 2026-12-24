// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A front made of flat pieces, in metres on its own wall: s to the right as seen from the street, z height, o out of the wall towards the street. Used by church.js and things.js.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

export class Front {
  constructor(a, b, z = 0, light = false) { this.simple = light; // simple: seen from afar, without thin bars and with one box for a moulding
    const l = Math.hypot(b[0] - a[0], b[1] - a[1]), u = [(b[0] - a[0]) / l, (b[1] - a[1]) / l]; this.width = l; this.parts = new Map(); this.M = new THREE.Matrix4().makeBasis(new THREE.Vector3(u[0], 0, -u[1]), new THREE.Vector3(0, 1, 0), new THREE.Vector3(u[1], 0, u[0])).setPosition(a[0], z, -a[1]); } // x = s, y = z, z = out
  put(mat, g, size) { if (this.simple) mat = { door: 'glass', dark: 'glass', pale: 'white' }[mat] ?? mat;      // fewer draws from afar
    // size: [metres, metres] one picture covers; by the direction of each face
    g = g.index ? g.toNonIndexed() : g; if (!g.attributes.normal) g.computeVertexNormals();
    const p = g.attributes.position, n = g.attributes.normal, uv = new Float32Array(2 * p.count), [w, h] = size ?? [2.4, 2.4];
    for (let i = 0; i < p.count; i++) { const x = Math.abs(n.getX(i)), y = Math.abs(n.getY(i)), z = Math.abs(n.getZ(i)); uv.set(y > .72 ? [p.getX(i) / w, p.getZ(i) / h] : x > z ? [p.getZ(i) / w, p.getY(i) / h] : [p.getX(i) / w, p.getY(i) / h], 2 * i); }
    const q = new THREE.BufferGeometry().setAttribute('position', p.clone()).setAttribute('normal', n.clone()).setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    (this.parts.get(mat) ?? this.parts.set(mat, []).get(mat)).push(q.applyMatrix4(this.M)); return this;
  }
  box(mat, s0, s1, z0, z1, o0, o1, size) { if (this.simple && Math.min(s1 - s0, z1 - z0) < .11) return this; return this.put(mat, new THREE.BoxGeometry(s1 - s0, z1 - z0, o1 - o0).translate((s0 + s1) / 2, (z0 + z1) / 2, (o0 + o1) / 2), size); }
  // a moulding along the wall: steps [height, out], from the bottom up, starting at z
  ledge(mat, s0, s1, z, steps) { let y = z; if (this.simple) { const o = Math.max(...steps.map((q) => q[1])); return this.box(mat, s0 - o, s1 + o, z + steps[0][0] / 2, z + steps.reduce((n, q) => n + q[0], 0), -.05, o); } for (const [h, o] of steps) { this.box(mat, s0 - o, s1 + o, y, y + h, -.05, o); y += h; } return this; }
  prism(mat, points, o0, o1, size) { return this.put(mat, new THREE.ExtrudeGeometry(new THREE.Shape(points.map((p) => new THREE.Vector2(...p))), { depth: o1 - o0, bevelEnabled: false }).translate(0, 0, o0), size); }
  // sloping bar between two points of the wall, thick across, standing out from o0 to o1
  bar(mat, [s0, z0], [s1, z1], thick, o0, o1) { if (this.simple && thick < .11) return this; const l = Math.hypot(s1 - s0, z1 - z0); return this.put(mat, new THREE.BoxGeometry(l, thick, o1 - o0).rotateZ(Math.atan2(z1 - z0, s1 - s0)).translate((s0 + s1) / 2, (z0 + z1) / 2, (o0 + o1) / 2)); }
  static opening({ s, z, w, h, arch = 0, round = false }) { // outline from the lower left, counter-clockwise
    if (round) return Array.from({ length: 28 }, (_, i) => [s + w / 2 * Math.cos(i * Math.PI / 14), z + h / 2 + h / 2 * Math.sin(i * Math.PI / 14)]);
    const top = Array.from({ length: arch ? 13 : 2 }, (_, i, a) => { const t = 1 - 2 * i / (arch ? 12 : 1); return [s + t * w / 2, z + h - arch + (arch ? arch * Math.sqrt(1 - t * t) : 0)]; });
    return [[s - w / 2, z], [s + w / 2, z], ...top];
  }
  // wall with holes; every opening gets its reveal, a back and a frame of stone
  wall(mat, outline, openings = [], { size, stone = 'stone', deep = .38 } = {}) {
    const zs = outline.map((p) => p[1]); size ??= [14, Math.max(...zs) - Math.min(...zs)]; // one height of the wall = one height of the picture: soot under the eave, damp at the foot
    const shape = new THREE.Shape(outline.map((p) => new THREE.Vector2(...p)));
    for (const o of openings) {
      const line = Front.opening(o), n = line.length, d = o.deep ?? deep; shape.holes.push(new THREE.Path([...line].reverse().map((p) => new THREE.Vector2(...p))));
      const pos = []; line.forEach((a, i) => { const b = line[(i + 1) % n]; for (const [p, q] of [[a, 0], [b, 0], [b, 1], [a, 0], [b, 1], [a, 1]]) pos.push(p[0], p[1], -d * q); });
      this.put(stone, new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)));
      this.put(o.back ?? 'glass', new THREE.ShapeGeometry(new THREE.Shape(line.map((p) => new THREE.Vector2(...p)))).translate(0, 0, -d + .01), [1, 1]);
      if (o.frame !== 0) { const f = o.frame ?? .26, t = o.out ?? .09, big = new THREE.Shape(this.grown(line, f, !o.round && !o.sill).map((p) => new THREE.Vector2(...p))); big.holes.push(new THREE.Path([...line].reverse().map((p) => new THREE.Vector2(...p)))); this.put(stone, new THREE.ExtrudeGeometry(big, { depth: t, bevelEnabled: false })); }
      if (o.panes) { const [nx, nz] = o.panes, bar = o.bar ?? .05, a = o.s - o.w / 2, top = o.z + o.h; for (let i = 0; i <= nx; i++) this.box('white', a + o.w * i / nx - bar / 2, a + o.w * i / nx + bar / 2, o.z, top - (o.arch ?? 0) * (i === 0 || i === nx ? 1 : .25), -d + .02, -d + .08); for (let i = 0; i <= nz; i++) this.box('white', a, a + o.w, o.z + (o.h - (o.arch ?? 0)) * i / nz - bar / 2, o.z + (o.h - (o.arch ?? 0)) * i / nz + bar / 2, -d + .02, -d + .075); }
      if (o.leaves) for (let i = 0; i < o.leaves[0]; i++) for (let k = 0; k < o.leaves[1]; k++) { const w = o.w / o.leaves[0], h = (o.h - (o.arch ?? 0)) / o.leaves[1], a = o.s - o.w / 2 + i * w, b = o.z + k * h; this.box(o.back, a + w * .16, a + w * .84, b + h * .1, b + h * .9, -d, -d + .05, [1, 1]); }
    }
    return this.put(mat, new THREE.ShapeGeometry(shape), size);
  }
  grown(line, f, foot) { // the outline f metres outwards; a door frame keeps its foot on the ground
    const n = line.length; return line.map((p, i) => { const a = line[(i + n - 1) % n], b = line[(i + 1) % n], e = [p[0] - a[0], p[1] - a[1]], g = [b[0] - p[0], b[1] - p[1]], el = Math.hypot(...e) || 1, gl = Math.hypot(...g) || 1, m = [e[1] / el + g[1] / gl, -e[0] / el - g[0] / gl], k = Math.max(.35, 1 + (e[0] * g[0] + e[1] * g[1]) / el / gl); return [p[0] + m[0] * f / k, foot && i < 2 ? p[1] : p[1] + m[1] * f / k]; });
  }
}
// all fronts of one thing as one mesh per material
export function meshes(fronts, materials, name) {
  const by = new Map(); for (const f of fronts) for (const [mat, list] of f.parts) by.set(mat, [...(by.get(mat) ?? []), ...list]);
  return [...by].map(([mat, list]) => { const m = new THREE.Mesh(mergeGeometries(list), materials[mat]); for (const g of list) g.dispose(); m.name = `${name}_${mat}`; m.castShadow = m.receiveShadow = true; return m; });
}
