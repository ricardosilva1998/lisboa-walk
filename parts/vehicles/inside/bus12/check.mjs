// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/vehicles/inside/bus12/check.mjs [bus18] [list] [bend=20] [shell=path of another outer file]   budget, gaps and faces seen from behind from every eye, free eyes, `hide` names, bounds. Seconds, no page. `list` prints where the faults are, `bend` turns the joint by so many degrees as near.js does
import { readFileSync, statSync } from 'node:fs'; globalThis.self = globalThis; globalThis.ProgressEvent ??= class { };
const T = await import('three'), { GLTFLoader } = await import('three/examples/jsm/loaders/GLTFLoader.js'), { MeshoptDecoder } = await import('three/examples/jsm/libs/meshopt_decoder.module.js');
T.ImageBitmapLoader.prototype.load = T.ImageLoader.prototype.load = (u, ok) => { setTimeout(() => ok({ width: 1, height: 1, close() { } })); };
const ARG = k => process.argv.find(q => q.startsWith(k + '='))?.slice(k.length + 1), NAME = process.argv.includes('bus18') ? 'bus18' : 'bus12', [TRIS, DRAWS, MB, HALF] = { bus12: [120000, 12, 3.5, 6.03], bus18: [150000, 14, 3.5, 8.97] }[NAME], bend = (ARG('bend') ?? 0) * Math.PI / 180, here = new URL(`../${NAME}/`, import.meta.url), file = new URL('inside.glb', here), info = JSON.parse(readFileSync(new URL('inside.json', here))), bad = [], list = process.argv.includes('list');
const load = async f => { const b = readFileSync(f), s = (await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(b.buffer.slice(b.byteOffset, b.byteOffset + b.length), '')).scene; s.updateMatrixWorld(true); return s; };
const say = (ok, words) => { console.log(ok ? 'ok   ' : 'WRONG', words); ok || bad.push(words); };
const inner = await load(file), outer = (await load(ARG('shell') ?? new URL(`../../out/${NAME}.glb`, here))).getObjectByName(`${NAME}_LOD0`), P = [], kind = []; let draws = 0;
if (bend) { for (const s of [inner, outer]) { s.traverse(o => { const m = /^(body2|bellows(\d))_0$/.exec(o.name); if (m) o.rotation.y = bend * (m[2] ?? 4) / 4; }); s.updateMatrixWorld(true); } }
for (const s of info.seats) { const o = inner.getObjectByName(s.body ?? 'body_0'); if (bend && o) s.eye = new T.Vector3(...s.eye).sub(o.position).applyMatrix4(o.matrixWorld).toArray(); }
const take = o => { if (!o.isMesh) return; const p = o.geometry.attributes.position, ix = o.geometry.index, v = new T.Vector3; for (let i = 0; i < ix.count; i++) { v.fromBufferAttribute(p, ix.getX(i)).applyMatrix4(o.matrixWorld); P.push(v.x, v.y, v.z); if (i % 3 === 0) kind.push(/^glass/.test(o.material.name) ? 1 : 0); } };
inner.traverse(o => { o.isMesh && draws++; take(o); }); const own = kind.length; outer.traverse(o => /^door/.test(o.name) && !info.hide.includes(o.name) && take(o));      // leaves of the outer file that stay
const n = kind.length, mb = statSync(file).size / 1e6;
say(own <= TRIS, `${own} triangles of ${TRIS}`); say(draws <= DRAWS, `${draws} draws of ${DRAWS}`); say(mb <= MB, `${mb.toFixed(2)} MB of ${MB}`);
const names = new Set; outer.traverse(o => names.add(o.name)); const lost = info.hide.filter(h => !names.has(h)); say(info.hide.length > 0 && !lost.length, `hide: ${info.hide.length} names, not found: ${lost.join(' ') || 'none'}`);
const a = new T.Box3().setFromObject(inner), b = new T.Box3().setFromObject(outer).expandByScalar(.02); say(b.containsBox(a), `bounds ${[...a.min, ...a.max].map(v => v.toFixed(2))} inside ${[...b.min, ...b.max].map(v => v.toFixed(2))}`);
// every eye: six pictures of 90 degrees, nearest face per pixel
const S = 320, sides = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
for (const [e, seat] of info.seats.entries()) {
  const E = seat.eye; let gap = 0, back = 0, near = 9, spot = ''; const where = new Map(), note = (k, x, y, z) => { const q = k + ' ' + [x, y, z].map(v => (Math.round(v / .2) * .2).toFixed(1)).join(' '); where.set(q, (where.get(q) ?? 0) + 1); };
  for (const f of sides) {
    const u = f[1] ? [1, 0, 0] : [0, 1, 0], r = [f[1] * u[2] - f[2] * u[1], f[2] * u[0] - f[0] * u[2], f[0] * u[1] - f[1] * u[0]], z = new Float32Array(S * S), hit = new Int32Array(S * S).fill(-1), through = new Uint8Array(S * S), dot = (p, q) => p[0] * q[0] + p[1] * q[1] + p[2] * q[2], hand = -1;
    for (let t = 0; t < n; t++) {
      let c = []; for (let k = 0; k < 3; k++) { const p = [P[t * 9 + k * 3] - E[0], P[t * 9 + k * 3 + 1] - E[1], P[t * 9 + k * 3 + 2] - E[2]]; c.push([dot(p, r), dot(p, u), dot(p, f)]); }
      if (c.every(p => p[2] < .02)) continue;
      if (c.some(p => p[2] < .02)) { const o = []; for (let k = 0; k < 3; k++) { const p = c[k], q = c[(k + 1) % 3]; if (p[2] >= .02) o.push(p); if (p[2] >= .02 !== q[2] >= .02) { const m = (.02 - p[2]) / (q[2] - p[2]); o.push(p.map((v, i) => v + m * (q[i] - v))); } } c = o; }
      const s = c.map(p => [(p[0] / p[2] + 1) * S / 2, (p[1] / p[2] + 1) * S / 2, 1 / p[2]]);
      const G = c.length && (([o, p, q]) => dot([(p[1] - o[1]) * (q[2] - o[2]) - (p[2] - o[2]) * (q[1] - o[1]), (p[2] - o[2]) * (q[0] - o[0]) - (p[0] - o[0]) * (q[2] - o[2]), (p[0] - o[0]) * (q[1] - o[1]) - (p[1] - o[1]) * (q[0] - o[0])], o))(c) * hand > 0 ? .9985 : 1;      // of two faces at one place the one that looks here wins
      for (let k = 1; k + 1 < s.length; k++) {
        const [A, B, C] = [s[0], s[k], s[k + 1]], area = (B[0] - A[0]) * (C[1] - A[1]) - (B[1] - A[1]) * (C[0] - A[0]); if (!area) continue;
        for (let y = Math.max(0, Math.ceil(Math.min(A[1], B[1], C[1]) - .5)); y < S && y + .5 <= Math.max(A[1], B[1], C[1]); y++) for (let x = Math.max(0, Math.ceil(Math.min(A[0], B[0], C[0]) - .5)); x < S && x + .5 <= Math.max(A[0], B[0], C[0]); x++) {
          const X = x + .5, Y = y + .5, wb = ((X - A[0]) * (C[1] - A[1]) - (Y - A[1]) * (C[0] - A[0])) / area, wc = ((B[0] - A[0]) * (Y - A[1]) - (B[1] - A[1]) * (X - A[0])) / area; if (wb < -1e-6 || wc < -1e-6 || wb + wc > 1 + 1e-6) continue;
          const i = y * S + x, d = G * (A[2] + wb * (B[2] - A[2]) + wc * (C[2] - A[2])); if (kind[t]) { through[i] = 1; continue; } if (d > z[i]) { z[i] = d; hit[i] = t; }
        }
      }
    }
    for (let i = 0; i < S * S; i++) {
      const X = (i % S + .5) / S * 2 - 1, Y = (Math.floor(i / S) + .5) / S * 2 - 1, d = [0, 1, 2].map(k => f[k] + X * r[k] + Y * u[k]), t = hit[i];
      if (t < 0) { if (!through[i]) { gap++; const m = Math.min(...[[1.19, 0], [2.7, 1], [HALF, 2]].map(([w, k]) => ((d[k] > 0 ? w : k === 1 ? .36 : -w) - E[k]) / d[k])); note('gap', ...E.map((v, k) => v + d[k] * m)); } continue; }
      const l = Math.hypot(...d) / z[i]; if (f[1] !== -1 && l < near) near = l, spot = E.map((v, k) => (v + d[k] / z[i]).toFixed(2));
      const q = k => [P[t * 9 + k * 3], P[t * 9 + k * 3 + 1], P[t * 9 + k * 3 + 2]], [A, B, C] = [q(0), q(1), q(2)], g = B.map((v, k) => v - A[k]), h = C.map((v, k) => v - A[k]), N = [g[1] * h[2] - g[2] * h[1], g[2] * h[0] - g[0] * h[2], g[0] * h[1] - g[1] * h[0]];
      if (dot(N, d) > 0 && !(through[i] && Math.abs(E[0] + d[0] / z[i]) > 1.2)) {      // beyond the panes the outer skin stands before it
        back++; note(through[i] ? 'back behind glass' : 'back', ...E.map((v, k) => v + d[k] / z[i])); }
    }
  }
  const all = 6 * S * S, words = `eye ${e} (${E}): gaps ${(gap / all * 1e4).toFixed(1)}, faces from behind ${(back / all * 1e4).toFixed(1)} of 10,000 pixels, nearest thing ${near.toFixed(2)} m at ${spot}`; say(gap / all < 2e-5 && back / all < 2e-5 && near > .25, words);
  if (list) for (const [k, v] of [...where].sort((p, q) => q[1] - p[1]).slice(0, 12)) console.log('       ', k, v);
}
console.log(bad.length ? `${bad.length} wrong` : 'all good'); process.exit(bad.length ? 1 : 0);
