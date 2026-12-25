// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node parts/windows/show_rooms.mjs [--big out.png]      no browser: draws the displays of show.js straight on, from 6.5 m, as parts/chiado/rooms.mjs draws its rooms (that sheet is taken over unchanged as the three lower rows) -> data/rooms.webp
// Where a colour may change, the picture holds the grey of show.js and its alpha is .5 instead of 1; the shader of the sheet lays the cloth colour on. --big: two example colours laid on, large, to look at, nothing else written
import fs from 'node:fs'; import sharp from 'sharp'; import { loadPieces } from '../../city/build.js'; import { lamps } from '../chiado/rows.js'; import { addShows, clothFor } from './show.js';
const ROOT = new URL('../../', import.meta.url).pathname, P = await loadPieces(async (u, as) => { const b = fs.readFileSync(ROOT + u); return as === 'json' ? JSON.parse(b) : new Blob([b]); }), big = process.argv.indexOf('--big') > 0 && process.argv.at(-1);
for (const n of ['display', 'clothes', 'clothesd']) P[n].forEach(lamps); addShows(P);
const W = 512, H = 768, EYE = [6.5, 1.6], X = -.35, HALF = 1.1, TALL = 3.3, wares = await sharp(ROOT + 'city/shared/wares_c.webp').ensureAlpha().raw().toBuffer({ resolveWithObject: true }), TOPS = [[.55, .10, .08], [.62, .60, .55], [.10, .20, .16]];
const ware = (u, v, c) => { const { width: w, height: h } = wares.info, x = Math.floor((u - Math.floor(u)) * w) % w, y = Math.floor((1 - (v - Math.floor(v))) * h) % h; return (wares.data[4 * (y * w + x) + c] / 255) ** 2.2; };
export function draw(d, show, lod = 0, from = X + .05) {      // colours and mask of one window, twice as fine as the sheet
  const n = d.pos.length / 3, px = new Float32Array(n), py = new Float32Array(n), pz = new Float32Array(n), depth = new Float32Array(W * H).fill(1e9), out = new Float32Array(4 * W * H), full = d.uv instanceof Uint16Array ? 65535 : 1;
  for (let i = 0; i < n; i++) { const far = EYE[0] - d.pos[3 * i], k = (EYE[0] - X) / far; px[i] = (d.pos[3 * i + 1] * k + HALF) / (2 * HALF) * W; py[i] = (1 - (EYE[1] + (d.pos[3 * i + 2] - EYE[1]) * k) / TALL) * H; pz[i] = 1 / far; }
  for (let t = 0; t < d.idx.length; t += 3) { const [a, b, c] = d.idx.subarray(t, t + 3); if (![a, b, c].every(v => d.pos[3 * v] < from)) continue; const code = d.kind[4 * a + 3], which = Math.floor(code / 10), s = code % 10; if (code > 127 || which && which !== show) continue;
    const area = (px[b] - px[a]) * (py[c] - py[a]) - (px[c] - px[a]) * (py[b] - py[a]); if (area > -1e-6) continue; const layer = d.kind[4 * a], lit = d.kind[4 * a + 2] === 2;      // only faces that look at the street
    for (let y = Math.max(0, Math.floor(Math.min(py[a], py[b], py[c]))); y <= Math.min(H - 1, Math.ceil(Math.max(py[a], py[b], py[c]))); y++) for (let x = Math.max(0, Math.floor(Math.min(px[a], px[b], px[c]))); x <= Math.min(W - 1, Math.ceil(Math.max(px[a], px[b], px[c]))); x++) {
      const u = x + .5, v = y + .5, wb = ((u - px[a]) * (py[c] - py[a]) - (px[c] - px[a]) * (v - py[a])) / area, wc = ((px[b] - px[a]) * (v - py[a]) - (u - px[a]) * (py[b] - py[a])) / area, wa = 1 - wb - wc; if (wa < 0 || wb < 0 || wc < 0) continue;
      const q = wa * pz[a] + wb * pz[b] + wc * pz[c], i = y * W + x; if (1 / q >= depth[i]) continue; depth[i] = 1 / q; const mix = (arr, m, k) => (wa * pz[a] * arr[m * a + k] + wb * pz[b] * arr[m * b + k] + wc * pz[c] * arr[m * c + k]) / q;
      for (let k = 0; k < 3; k++) out[4 * i + k] = (mix(d.col, 4, k) / 255) ** 2 * (layer === 5 ? ware(mix(d.uv, 2, 0) / full, mix(d.uv, 2, 1) / full, k) : 1) * (s > 1 ? .3 / TOPS[s - 2][k] : 1) * (lit ? 1 : .35); out[4 * i + 3] = s ? 1 : 0; } }
  return out;
}
const cells = [...Array.from({ length: 10 }, (_, i) => ['show', i + 1, 2]), ['tops', 0, 3], ['topsd', 0, 4]], w = W / 2, h = H / 2;
if (big) {
  const lod = +(process.argv.find(a => a.startsWith('--lod='))?.slice(6) ?? 0), cols = 6, rows = 2, K = 2.2, pic = Buffer.alloc(3 * W * cols * H * rows);      // K: as bright as the shader makes lit things, seen by an eye used to the street in the shade
  cells.forEach(([name, show, parts], c) => { const o = draw(P[name][lod].solid, show), own = (c * .37 + .13) % 1; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const i = y * W + x, tint = o[4 * i + 3] ? clothFor(own, (x / W - .5) * 2.2, parts) : [1, 1, 1]; for (let k = 0; k < 3; k++) { const v = o[4 * i + k] * tint[k] * K; pic[3 * ((Math.floor(c / cols) * H + y) * W * cols + (c % cols) * W + x) + k] = 255 * Math.min(1, v) ** (1 / 2.2); } } });
  await sharp(pic, { raw: { width: W * cols, height: H * rows, channels: 3 } }).resize(1920).jpeg({ quality: 88 }).toFile(big); console.log(big);
} else {
  const old = await sharp(ROOT + 'parts/chiado/data/rooms.webp').ensureAlpha().raw().toBuffer({ resolveWithObject: true }); if (old.info.width !== 4 * w || old.info.height !== 3 * h) throw new Error('parts/chiado/data/rooms.webp has another size');
  const pic = Buffer.alloc(4 * 4 * w * 6 * h); old.data.copy(pic, 4 * 4 * w * 3 * h);
  cells.forEach(([name, show], c) => { const o = draw(P[name][0].solid, show), x0 = c % 4 * w, y0 = (2 - Math.floor(c / 4)) * h; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let k = 0; k < 4; k++) { let s = 0; for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) s += Math.min(1, o[4 * ((2 * y + j) * W + 2 * x + i) + k]) / 4; pic[4 * ((y0 + y) * 4 * w + x0 + x) + k] = Math.round(255 * (k < 3 ? s ** (1 / 2.2) : 1 - .5 * s)); } });
  fs.mkdirSync(ROOT + 'parts/windows/data', { recursive: true }); const file = ROOT + 'parts/windows/data/rooms.webp'; await sharp(pic, { raw: { width: 4 * w, height: 6 * h, channels: 4 } }).webp({ quality: 82, alphaQuality: 90 }).toFile(file); console.log(file, 4 * w, 6 * h, fs.statSync(file).size);
}
