// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walls whose foot stands above the ground just outside: WALK=$PWD/far/cache/look/piece/ node far/look/feet.mjs <x> <y> <radius>
globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), [X, Y, R] = process.argv.slice(2).map(Number);
const e = new Vector3(X, 80, -Y); for (let i = 0; i < 2500; i++) { const g = T.far.follow(e); await new Promise((r) => setTimeout(r, 4)); if (i > 60 && !g) break; }
const bad = []; let feet = 0;
for (const t of T.far.tiles.values()) for (const m of t.house?.meshes ?? []) {
  if (m.isInstancedMesh || !m.geometry.index) continue; const p = m.geometry.attributes.position, ix = m.geometry.index;

  const v = (i) => new Vector3().fromBufferAttribute(p, i).applyMatrix4(m.matrix);
  for (let i = 0; i < ix.count; i += 3) {
    const q = [0, 1, 2].map((k) => v(ix.getX(i + k))).sort((a, b) => a.y - b.y), n = q[1].clone().sub(q[0]).cross(q[2].clone().sub(q[0])).normalize();
    if (Math.abs(n.y) > 0.05 || Math.hypot(q[0].x - X, -q[0].z - Y) > R || Math.hypot(q[1].x - q[0].x, q[1].z - q[0].z) < 0.8 || q[2].y - q[0].y < 1.5 || q[1].y - q[0].y > 0.35 * Math.hypot(q[1].x - q[0].x, q[1].z - q[0].z)) continue;
    const s = q[2].y - q[1].y > 1 ? 1 : 0; if (!s) continue; feet++;
    for (let k = 1; k < 8; k++) { const c = q[0].clone().lerp(q[1], k / 8); let z = Infinity; for (const o of [0.15, -0.15]) { const g = T.ground(c.x + n.x * o, -c.z - n.z * o, c.y + 1.2); z = Math.min(z, g?.z ?? g ?? Infinity); } if (z < c.y - 0.02 && z > c.y - 1.5) { bad.push([+(c.y - z).toFixed(2), +c.x.toFixed(1), +(-c.z).toFixed(1), t.id, +c.y.toFixed(2), +Math.hypot(q[1].x - q[0].x, q[1].z - q[0].z).toFixed(1), m.geometry.attributes.code.getX(ix.getX(i)), +(q[0].y - q[1].y).toFixed(2)]); break; } }
  }
}
bad.sort((a, b) => b[0] - a[0]); console.log(feet, 'feet,', bad.length, 'above the ground; over 10 cm:', bad.filter((b) => b[0] > 0.1).length, JSON.stringify(bad.slice(0, +process.argv[5] || 8))); process.exit(0);
