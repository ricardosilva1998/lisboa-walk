// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// SITE=<package> node parts/alcantara/dump.mjs out.json x0,x1,y0,y1 [more boxes] : visible triangles of the page in a box (z -9 to -4), with the name of their part
process.env.WALK = process.env.SITE + '/'; globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const { check } = await import('../ground/limit.mjs'), { T } = await import('../../drive/route.mjs'), THREE = await import('three'), { writeFileSync } = await import('node:fs');
const [, , out, ...boxes] = process.argv, res = [];
for (const box of boxes) { const [x0, x1, y0, y1] = box.split(',').map(Number);
for (let s = 0, n = Math.max(1, Math.ceil((y1 - y0) / 40)); s < n; s++) { const eye = new THREE.Vector3((x0 + x1) / 2, 5, -(y0 + (y1 - y0) * (s + .5) / n)), t0 = performance.now(); let gone = 1; for (let i = 0; i < 30 || (gone || T.spots.busy) && performance.now() - t0 < 30000; i++) { gone = T.far.follow(eye, eye); check(); T.spots.follow(eye, .1, t0 + i * 1100, null); await new Promise(r => setTimeout(r, 15)); } 
T.scene.updateMatrixWorld(true); const lo = y0 + (y1 - y0) * s / n, hi = y0 + (y1 - y0) * (s + 1) / n, v = new THREE.Vector3();
T.scene.traverseVisible(o => { if (!o.isMesh || o.isInstancedMesh) return; const g = o.geometry, p = g.attributes.position, ix = g.index, from = g.drawRange.start, to = Math.min(ix ? ix.count : p.count, from + g.drawRange.count); let up = ''; for (let q = o; q; q = q.parent) up = q.name || up;
  for (let i = from; i < to; i += 3) { const t = []; for (let k = 0; k < 3; k++) { const j = ix ? ix.getX(i + k) : i + k; v.fromBufferAttribute(p, j).applyMatrix4(o.matrixWorld); t.push(v.x, -v.z, v.y); }
    const mx = (t[0] + t[3] + t[6]) / 3, my = (t[1] + t[4] + t[7]) / 3; if (Math.max(t[0], t[3], t[6]) < x0 || Math.min(t[0], t[3], t[6]) > x1 || Math.max(t[1], t[4], t[7]) < lo || Math.min(t[1], t[4], t[7]) > hi || Math.min(t[2], t[5], t[8]) > -4 || Math.max(t[2], t[5], t[8]) < -9) continue; if (n > 1 && (my < lo && s || my > hi && s < n - 1)) continue; res.push([`${up}/${(Array.isArray(o.material) ? o.material[0] : o.material).name || o.name}`, ...t.map(a => +a.toFixed(3))]); } }); } }
writeFileSync(out, JSON.stringify(res)); console.log(res.length, 'triangles'); process.exit(0);
