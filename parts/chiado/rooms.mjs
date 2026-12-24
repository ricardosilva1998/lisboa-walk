// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Pictures of the shop rooms for the row houses from 16 m on: every room of the shared pieces, drawn straight on from the street, 12 in one sheet. node parts/chiado/rooms.mjs -> data/rooms.webp
// The rooms shine by themselves (city/look.js, kind 2), so a picture needs no light: colour and depth of each triangle, twice as fine as the sheet
import fs from 'node:fs'; import sharp from 'sharp'; import { loadPieces } from '../../city/build.js'; import { lamps, ROOMS } from './rows.js';
const ROOT = new URL('../../', import.meta.url).pathname, get = async (u, as) => { const b = fs.readFileSync(ROOT + u); return as === 'json' ? JSON.parse(b) : as === 'blob' ? new Blob([b]) : b.toString(); };
const P = await loadPieces(get), W = 512, H = 768, COLS = 4, sheet = await sharp(ROOT + 'city/shared/wares_c.webp').ensureAlpha().raw().toBuffer({ resolveWithObject: true });
const wares = (u, v, c) => { const { width: w, height: h } = sheet.info, x = Math.floor((u - Math.floor(u)) * w) % w, y = Math.floor((1 - (v - Math.floor(v))) * h) % h; return (sheet.data[4 * (y * w + x) + c] / 255) ** 2.2; };
const EYE = [6.5, 1.6], X = -.35, HALF = 1.1, TALL = 3.3, all = new Float32Array(3 * W * H * ROOMS.length);      // eye: 6.5 m out, 1.6 m high; the picture hangs at X
ROOMS.forEach((name, cell) => {
  const d = P[name][0].solid; lamps({ solid: d }); const n = d.pos.length / 3, px = new Float32Array(n), py = new Float32Array(n), pz = new Float32Array(n), depth = new Float32Array(W * H).fill(1e9), out = all.subarray(3 * W * H * cell, 3 * W * H * (cell + 1)), big = d.uv instanceof Uint16Array ? 65535 : 1;
  for (let i = 0; i < n; i++) { const far = EYE[0] - d.pos[3 * i], k = (EYE[0] - X) / far; px[i] = (d.pos[3 * i + 1] * k + HALF) / (2 * HALF) * W; py[i] = (1 - (EYE[1] + (d.pos[3 * i + 2] - EYE[1]) * k) / TALL) * H; pz[i] = 1 / far; }
  for (let t = 0; t < d.idx.length; t += 3) { const [a, b, c] = [d.idx[t], d.idx[t + 1], d.idx[t + 2]]; if (![a, b, c].every(v => d.pos[3 * v] < -.3)) continue;
    const area = (px[b] - px[a]) * (py[c] - py[a]) - (px[c] - px[a]) * (py[b] - py[a]); if (Math.abs(area) < 1e-6) continue; const lit = d.kind[4 * a + 2] === 2, layer = d.kind[4 * a];
    for (let y = Math.max(0, Math.floor(Math.min(py[a], py[b], py[c]))); y <= Math.min(H - 1, Math.ceil(Math.max(py[a], py[b], py[c]))); y++) for (let x = Math.max(0, Math.floor(Math.min(px[a], px[b], px[c]))); x <= Math.min(W - 1, Math.ceil(Math.max(px[a], px[b], px[c]))); x++) {
      const u = x + .5, v = y + .5, wb = ((u - px[a]) * (py[c] - py[a]) - (px[c] - px[a]) * (v - py[a])) / area, wc = ((px[b] - px[a]) * (v - py[a]) - (u - px[a]) * (py[b] - py[a])) / area, wa = 1 - wb - wc; if (wa < 0 || wb < 0 || wc < 0) continue;
      const q = wa * pz[a] + wb * pz[b] + wc * pz[c], i = y * W + x; if (1 / q >= depth[i]) continue; depth[i] = 1 / q; const mix = (arr, s, k) => (wa * pz[a] * arr[s * a + k] + wb * pz[b] * arr[s * b + k] + wc * pz[c] * arr[s * c + k]) / q;
      for (let k = 0; k < 3; k++) out[3 * i + k] = (mix(d.col, 4, k) / 255) ** 2 * (layer === 5 ? wares(mix(d.uv, 2, 0) / big, mix(d.uv, 2, 1) / big, k) : 1) * (lit ? 1 : .35); } }
  const spots = name.startsWith('gold') ? [.18, .4, .62, .84] : [.24, .5, .76], z = .10;      // lamps under the ceiling with their glow: what one sees first through shop glass by day
  for (const s of spots) for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const r = Math.hypot(x - s * W, (y - (z + .02 * Math.sin(9 * s)) * H)) / W, g = Math.max(0, 1 - r / .016) * 2 + .10 * Math.exp(-r * r / .0022); if (g > .002) [1, .84, .60].forEach((c, k) => { out[3 * (y * W + x) + k] += c * g; }); }
});
const w = W / 2, h = H / 2, rows = Math.ceil(ROOMS.length / COLS), pic = Buffer.alloc(3 * w * COLS * h * rows);
ROOMS.forEach((_, cell) => { const x0 = cell % COLS * w, y0 = Math.floor(cell / COLS) * h; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) for (let k = 0; k < 3; k++) { let s = 0; for (const [i, j] of [[0, 0], [1, 0], [0, 1], [1, 1]]) s += Math.min(1, all[3 * (cell * W * H + (2 * y + j) * W + 2 * x + i) + k]) / 4; pic[3 * ((y0 + y) * w * COLS + x0 + x) + k] = 255 * s ** (1 / 2.2); } });
const file = ROOT + 'parts/chiado/data/rooms.webp'; await sharp(pic, { raw: { width: w * COLS, height: h * rows, channels: 3 } }).webp({ quality: 82 }).toFile(file); console.log(file, w * COLS, h * rows, fs.statSync(file).size);
