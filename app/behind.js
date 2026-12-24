// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What closed rows of houses hide from where you stand, for every scene and every place: a map of the houses (solid.bin, made by parts/sky/solid.py) is walked in all directions, and a box counts as hidden when houses nearer than it reach higher than it all along its width.
// Geometry, not a picture of the frame before: nothing appears too late when you come round a corner. Metres: x east, y north, z true height.
import * as THREE from 'three';
const N = 1440, RINGS = [12, 24, 48, 96, 192, 384, 576, 768], SKY = 60, STEP = .5, ROOM = 5;      // RINGS: metres; for each the steepest look at a house that near. SKY: nothing higher than this is ever hidden. STEP: metres you move before it is worked out again; the houses in the map are 1 m smaller than the real ones. ROOM: a house does not hide what stands this many metres behind its front, you may see it through the shop window
const turn = [...Array(N)].map((_, i) => [Math.cos(i * 2 * Math.PI / N), Math.sin(i * 2 * Math.PI / N)]);
export function behind(map, [x0, x1, y0, y1]) {      // map: rows from the south, half metres above -20, 0: open
  const w = x1 - x0, h = y1 - y0, steep = RINGS.map(() => new Float32Array(N).fill(-Infinity)), eye = { x: NaN, y: NaN, z: NaN }; let on = false;
  function look(x, y, z) {
    on = !!map && x > x0 && x < x1 && y > y0 && y < y1 && z < SKY; if (!on || Math.hypot(x - eye.x, y - eye.y, z - eye.z) < STEP) return; Object.assign(eye, { x, y, z });
    for (let i = 0; i < N; i++) { const [c, s] = turn[i]; let best = -Infinity, out = false, k = 0;      // out: past the house you may be standing in (a passage, a shop)
      for (let t = 0; k < RINGS.length; t += t < 60 ? 1 : t < 160 ? 2 : 4) { while (k < RINGS.length && t > RINGS[k]) steep[k++][i] = best; const u = Math.floor(x + c * t - x0), v = Math.floor(y + s * t - y0), top = u >= 0 && u < w && v >= 0 && v < h ? map[v * w + u] : 0;
        if (!top) out = true; else if (out) best = Math.max(best, (top / 2 - 20 - z) / t); if (best * t + z > SKY) { while (k < RINGS.length) { if (t <= RINGS[k]) steep[k][i] = best; k++; } } } }
  }
  function hides(ax, bx, ay, by, top) {      // west, east, south, north, height
    if (!on || top > SKY - 1) return false; const { x, y, z } = eye, near = Math.hypot(Math.max(ax - x, 0, x - bx), Math.max(ay - y, 0, y - by)) - STEP - ROOM; if (near < RINGS[0]) return false;
    let k = RINGS.length - 1; while (RINGS[k] > near) k--; const far = Math.hypot(Math.max(x - ax, bx - x), Math.max(y - ay, by - y)), need = (top + 1.5 - z) / (top + 1.5 > z ? near : far), mid = Math.atan2((ay + by) / 2 - y, (ax + bx) / 2 - x); let lo = 0, hi = 0;
    for (const px of [ax, bx]) for (const py of [ay, by]) { let a = Math.atan2(py - y, px - x) - mid; a -= 2 * Math.PI * Math.round(a / (2 * Math.PI)); lo = Math.min(lo, a); hi = Math.max(hi, a); }
    const from = Math.floor((mid + lo) * N / (2 * Math.PI)) - 3, to = Math.ceil((mid + hi) * N / (2 * Math.PI)) + 3;      // 3: three quarters of a degree to spare on both sides, a gap a hand wide shows what is behind
    for (let i = from; i <= to; i++) if (!(steep[k][((i % N) + N) % N] > need)) return false; return true;
  }
  function water(camera) {      // can any of the river be in the picture? Only asked in the middle of the old town, where all of it lies south, beyond y = -770; nearer to it, or outside: yes
    if (!on || Math.abs(eye.x) > 250 || eye.y < -600) return true; let k = RINGS.length - 1; while (RINGS[k] > eye.y + 770) k--; const e = camera.matrixWorld.elements, mid = Math.atan2(e[10], -e[8]), half = Math.atan(1 / camera.projectionMatrix.elements[0]) + .3;      // .3: looking up or down the picture is wider than half
    for (let i = Math.floor((mid - half) * N / (2 * Math.PI)); i <= (mid + half) * N / (2 * Math.PI); i++) { const j = ((i % N) + N) % N; if (turn[j][1] < .1 && !(steep[k][j] > 0)) return true; } return false;
  }
  return { look, hides, water, blocked: i => { let k = RINGS.length - 1; while (RINGS[k] > eye.y + 770) k--; return steep[k][i] > 0; }, get on() { return on; } };
}
// Every mesh of a scene that hides() hides is left out of the next pictures, until the function it gives back is called. Layers instead of visible: what hangs below a mesh is asked by itself, and visible belongs to the places
const boxes = new WeakMap(), one = new THREE.Box3(), m4 = new THREE.Matrix4();
function boxOf(o) {      // in the world, kept until the mesh moves or other copies are shown
  const q = boxes.get(o), n = o.isInstancedMesh ? o.count : 1, v = o.isInstancedMesh ? o.instanceMatrix.version : 0; if (q && q.g === o.geometry && q.n === n && q.v === v && q.m.equals(o.matrixWorld)) return q.box;
  if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const box = q?.box ?? new THREE.Box3(); if (!o.isInstancedMesh) box.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld); else { box.makeEmpty(); for (let i = 0; i < n; i++) { o.getMatrixAt(i, m4); box.union(one.copy(o.geometry.boundingBox).applyMatrix4(m4.premultiply(o.matrixWorld))); } }
  boxes.set(o, { box, g: o.geometry, n, v, m: q?.m.copy(o.matrixWorld) ?? o.matrixWorld.clone() }); return box; }
export function leaveOut(scene, hides) {      // frustumCulled false: its shader puts it somewhere else than its box says
  const out = []; scene.traverseVisible(o => { if (o.isMesh && o.frustumCulled && !o.isSkinnedMesh && o.layers.mask && hides(boxOf(o))) { out.push([o, o.layers.mask]); o.layers.mask = 0; } }); return () => { for (const [o, mask] of out) o.layers.mask = mask; }; }
export async function openBehind() {      // without the map everything is drawn: slower, never wrong
  try { const r = await fetch('/app/solid.bin'); if (!r.ok) throw new Error(r.status); const raw = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), box = [...new Int32Array(raw, 0, 4)]; return behind(new Uint8Array(raw, 16), box); }
  catch (e) { console.error('solid.bin did not come, houses hide nothing', e); return behind(null, [0, 0, 0, 0]); }
}
