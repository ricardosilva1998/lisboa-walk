// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Finds by itself where rain runs down a model's walls: below every sill, hood, balcony and cornice. One small grey picture (mask) for the whole model, its walls packed side by side
import * as THREE from 'three';

// plan(root, walls): gives every upright wall of the meshes `walls` its place in the picture (attribute wearAt), at once, before the graphics card gets them. fill(): a generator that paints the picture bit by bit
export function plan(root, walls, { reach = 2.2, wide = 1024 } = {}) {
  root.updateMatrixWorld(true); const planes = [], v = new THREE.Vector3(), n = new THREE.Vector3(), turn = new THREE.Matrix3(), taken = new Set();
  const found = new Map(), e = [];      // walls in one plane are one wall. Looked up by rounded direction and distance, then equal ones are put together
  for (const o of walls) {
    if (taken.has(o.geometry)) o.geometry = o.geometry.clone(); taken.add(o.geometry); const { position: p, normal } = o.geometry.attributes, own = o.geometry.userData.own = new Int32Array(p.count).fill(-1); e.splice(0, 16, ...o.matrixWorld.elements); turn.getNormalMatrix(o.matrixWorld);
    for (let i = 0; i < p.count; i++) {
      n.fromBufferAttribute(normal, i).applyMatrix3(turn).normalize(); if (Math.abs(n.y) > .2) continue; const l = Math.hypot(n.x, n.z), nx = n.x / l, nz = n.z / l, X = p.getX(i), Y = p.getY(i), Z = p.getZ(i), x = e[0] * X + e[4] * Y + e[8] * Z + e[12], y = e[1] * X + e[5] * Y + e[9] * Z + e[13], z = e[2] * X + e[6] * Y + e[10] * Z + e[14], off = x * nx + z * nz;
      const key = (Math.round(nx * 60) + 64) * 1e9 + (Math.round(nz * 60) + 64) * 1e6 + Math.round(off * 10) + 500000; let k = found.get(key); if (k === undefined) { found.set(key, k = planes.length); planes.push({ nx, nz, off, s0: 1e9, s1: -1e9, y0: 1e9, y1: -1e9 }); }
      const q = planes[k], s = z * q.nx - x * q.nz; own[i] = k; if (s < q.s0) q.s0 = s; if (s > q.s1) q.s1 = s; if (y < q.y0) q.y0 = y; if (y > q.y1) q.y1 = y;
    }
  }
  const size = q => (q.s1 - q.s0) * (q.y1 - q.y0); for (let k = 0; k < planes.length; k++) { const q = planes[k]; if (size(q) < 3) continue; const t = planes.find((t, j) => j < k && !t.is && size(t) >= 3 && t.nx * q.nx + t.nz * q.nz > .9995 && Math.abs(t.off - q.off) < .06); if (!t) continue; q.is = t; t.s0 = Math.min(t.s0, q.s0); t.s1 = Math.max(t.s1, q.s1); t.y0 = Math.min(t.y0, q.y0); t.y1 = Math.max(t.y1, q.y1); }
  const big = planes.filter(q => !q.is && q.s1 - q.s0 > .8 && q.y1 - q.y0 > 1.5).sort((a, b) => size(b) - size(a)).slice(0, 48).sort((a, b) => b.y1 - b.y0 - a.y1 + a.y0); let dense = 6 / .8, high;      // points per metre; fewer when the walls do not fit
  do { dense *= .8; let x = 2, y = 0, row = 0; for (const q of big) { q.w = Math.ceil((q.s1 - q.s0) * dense) + 3; q.h = Math.ceil((q.y1 - q.y0) * dense) + 3; if (x + q.w > wide) { x = 2; y += row; row = 0; } q.x = x; q.y = y; x += q.w; row = Math.max(row, q.h); } high = y + row; } while (high > 1024 || big.some(q => q.w > wide - 2));      // the first two columns stay clean, for everything without a place
  high = Math.max(4, high); const data = new Uint8Array(wide * high), map = new THREE.DataTexture(data, wide, high, THREE.RedFormat); map.minFilter = map.magFilter = THREE.LinearFilter; map.unpackAlignment = 1; map.needsUpdate = true;
  for (const o of walls) { const { position: p } = o.geometry.attributes, { own } = o.geometry.userData, at = new Float32Array(2 * p.count); delete o.geometry.userData.own;
    for (let i = 0; i < p.count; i++) { let q = planes[own[i]]; q = q?.is ?? q; if (!q?.w) { at[2 * i] = .5 / wide; at[2 * i + 1] = .5 / high; continue; } v.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); at[2 * i] = (q.x + 1.5 + (v.z * q.nx - v.x * q.nz - q.s0) * dense) / wide; at[2 * i + 1] = (q.y + 1.5 + (v.y - q.y0) * dense) / high; }
    o.geometry.setAttribute('wearAt', new THREE.BufferAttribute(at, 2)); }
  const all = []; root.traverse(o => { if (o.isMesh && !o.isInstancedMesh && o.geometry.index) all.push({ p: o.geometry.attributes.position, i: o.geometry.index, m: o.matrixWorld.clone() }); });
  const fill = function* () {
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), ledge = new Float32Array(wide * high); let done = 0;
    for (const { p, i, m } of all) for (let t = 0; t < i.count; t += 3) {
      if (++done % 1000 === 0) yield; a.fromBufferAttribute(p, i.getX(t)).applyMatrix4(m); b.fromBufferAttribute(p, i.getX(t + 1)).applyMatrix4(m); c.fromBufferAttribute(p, i.getX(t + 2)).applyMatrix4(m);
      const ux = b.x - a.x, uy = b.y - a.y, uz = b.z - a.z, wx = c.x - a.x, wy = c.y - a.y, wz = c.z - a.z, fx = uy * wz - uz * wy, fy = uz * wx - ux * wz, fz = ux * wy - uy * wx; if (fy > -.7 * Math.hypot(fx, fy, fz) || fy > -1e-4) continue;      // looks down
      const y = (a.y + b.y + c.y) / 3; for (const q of big) { if (y < q.y0 + .3 || y > q.y1 + .4) continue; const d = [a, b, c].map(e => e.x * q.nx + e.z * q.nz - q.off), out = Math.max(...d); if (out < .03 || Math.min(...d) > .35 || Math.min(...d) < -.6) continue;      // stands out from this wall and touches it
        const s = [a, b, c].map(e => e.z * q.nx - e.x * q.nz), s0 = Math.max(0, Math.round((Math.min(...s) - q.s0) * dense)), s1 = Math.min(q.w - 3, Math.round((Math.max(...s) - q.s0) * dense)), k = Math.min(1, .7 + out), row = q.y + 1 + Math.min(q.h - 3, Math.round((y - q.y0) * dense)); for (let x = s0; x <= s1; x++) { const at = q.x + 1 + x + wide * row; ledge[at] = Math.max(ledge[at], k); } }
    }
    for (const q of big) { yield; for (let x = q.x; x < q.x + q.w; x++) { const m = (x - q.x) / dense + q.s0, r = Math.abs(Math.sin(x * 12.9898 + q.y * 78.233) * 43758.5453) % 1, wet = Math.max(0, Math.min(1, .5 + .45 * Math.sin(m * 1.9 + q.y) + .4 * Math.sin(m * .83 + 2 * q.y))); let now = 0, fall = 1;      // runs come in groups, and every one ends somewhere else (photo 784)
      for (let y = q.h - 1; y >= 0; y--) { const at = x + wide * (q.y + y), l = ledge[at], end = l && (!ledge[at - 2] || !ledge[at + 2]); now -= fall; const k = l * (end ? 1 : .55 + .3 * wet); if (k > now) { now = k; fall = 1 / (reach * (end ? .9 + .6 * r : .4 + .4 * r + 1.1 * r * wet) * dense); } data[at] = 255 * Math.max(0, now); } } }      // most water comes off the ends of a sill
    map.needsUpdate = true;
  };
  return { map, fill, planes: big, dense, wide, high, data };
}
