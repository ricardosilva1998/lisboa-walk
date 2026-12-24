// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Coloured windows with lead lines (photo 425, Casa do Alentejo) and a dirty glass roof (photos 381, 384). Drawn by formula in the browser, nothing is loaded; each material is one draw, as before.
//   stained(model, { match: /^sa_colour$/ })      every pane of that material: a round one becomes the rose, an upright one the window. One bare face per pane, 2 cm apart or more, no bars
//   skylight(model, { match: /^sa_glass$/ })    milky glass with dust lines where the sheets overlap; the iron ribs stay in the model
import * as THREE from 'three';
import { panesOf } from './glass.js';

const LEAD = '#14110d', W = 512, H = 1024, ROSE = 320, picture = (w, h, draw) => { const c = new OffscreenCanvas(w, h), x = c.getContext('2d'); draw(x); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
function lead(x) {
  const glass = (colour, line = 4) => { x.fillStyle = colour; x.fill(); x.strokeStyle = LEAD; x.lineWidth = line; x.stroke(); }, poly = (p, colour, line) => { x.beginPath(); p.forEach(([a, b], i) => i ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); glass(colour, line); }, round = (a, b, r, colour, line) => { x.beginPath(); x.arc(a, b, r, 0, Math.PI * 2); glass(colour, line); };
  x.fillStyle = LEAD; x.fillRect(0, 0, W, H);
  // the rose: red ring with white stones, eight blue petals, eight yellow ones over them
  const m = ROSE / 2, at = (r, a) => [m + r * Math.sin(a), m - r * Math.cos(a)], petal = (a, r0, r1, wide, colour) => { x.beginPath(); x.moveTo(...at(r0, a)); x.quadraticCurveTo(...at((r0 + r1) / 2, a + wide), ...at(r1, a)); x.quadraticCurveTo(...at((r0 + r1) / 2, a - wide), ...at(r0, a)); glass(colour, 3); };
  round(m, m, 156, '#c8231c', 6); for (let i = 0; i < 16; i++) { const a = (i + .5) * Math.PI / 8; poly([at(152, a), at(140, a + .06), at(128, a), at(140, a - .06)], i % 2 ? '#fbf3d8' : '#f6dcc0', 3); x.beginPath(); x.moveTo(...at(124, a + .196)); x.lineTo(...at(156, a + .196)); x.lineWidth = 3; x.stroke(); }
  round(m, m, 124, '#f4efdf', 4); for (let i = 0; i < 8; i++) petal((i + .5) * Math.PI / 4, 30, 122, .62, '#a9c4e6'); round(m, m, 62, '#e2c3cf', 3); for (let i = 0; i < 8; i++) petal(i * Math.PI / 4, 0, 118, .44, '#ecd06a');
  // the window: yellow border with a red chain, two columns of blue-green four-leaved flowers on mauve
  const top = ROSE, tall = H - top, n = 6, cell = tall / n;
  for (const s of [0, 1]) { const X = v => s ? W - v : v; for (let i = 0; i < 2 * n; i++) for (const [a, b] of [[4, 36], [80, 112]]) poly([[X(a), top + i * cell / 2], [X(b), top + i * cell / 2], [X(b), top + (i + 1) * cell / 2], [X(a), top + (i + 1) * cell / 2]], i % 3 ? '#e3b94a' : '#edcd6c', 3);
    for (let i = 0; i < n; i++) { const y = top + (i + .5) * cell, k = cell / 2; poly([[X(36), y - k], [X(80), y - k], [X(80), y + k], [X(36), y + k]], '#e3b94a', 3); poly([[X(58), y - k], [X(76), y - k * .62], [X(76), y + k * .62], [X(58), y + k], [X(40), y + k * .62], [X(40), y - k * .62]], '#a51a18', 3); poly([[X(58), y - k * .55], [X(66), y - k * .38], [X(66), y + k * .38], [X(58), y + k * .55], [X(50), y + k * .38], [X(50), y - k * .38]], '#f6efe0', 3); }
    for (let i = 0; i < n; i++) { const c = X(182), y = top + (i + .5) * cell, r = 54; poly([[X(112), y - cell / 2], [X(252), y - cell / 2], [X(252), y + cell / 2], [X(112), y + cell / 2]], '#c9aecb', 3); round(c, y, r + 8, '#dfb84e', 3); for (const [u, v] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) round(c + u * r * .5, y + v * r * .5, r * .5, ['#a7dcd6', '#8fcad0', '#b9e3cd'][(i + u + 2 * s + 3) % 3], 3); } }
  x.fillStyle = LEAD; x.fillRect(W / 2 - 5, top, 10, tall); x.lineWidth = 8; x.strokeStyle = LEAD; x.strokeRect(4, top + 4, W - 8, tall - 8);
}
function dust(x) {      // 1.41 m wide, 1 m high in the building (1.9 m along the slope); repeats
  let k = 7; const r = () => (k = Math.imul(k, 48271) >>> 0, k / 2 ** 32); x.fillStyle = 'rgba(226,232,226,.72)'; x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 90; i++) { const a = r() * 256, b = r() * 256, h = 20 + 90 * r(), w = 2 + 7 * r(); for (const e of [-256, 0]) { const g = x.createLinearGradient(0, b + e, 0, b + e + h); g.addColorStop(0, 'rgba(126,116,92,0)'); g.addColorStop(1, `rgba(126,116,92,${(.05 + .16 * r()).toFixed(3)})`); x.fillStyle = g; x.fillRect(a, b + e, w, h); } }      // rain drags the dust down
  for (const y of [84, 169, 254]) { x.fillStyle = 'rgba(96,88,70,.55)'; x.fillRect(0, y, 256, 2); x.fillStyle = 'rgba(120,110,86,.30)'; x.fillRect(0, y - 7, 256, 7); }      // three sheets overlap
}
const made = {}, once = (name, make) => made[name] ??= make();
function dress(root, match, material, place) {
  let count = 0; root.updateMatrixWorld(true);
  root.traverse(o => { if (!o.isMesh || Array.isArray(o.material) || !match.test(o.material.name)) return; const { geometry: g, windows } = panesOf(o, .02), a = g.attributes.awin, uv = new Float32Array(2 * a.count); for (let i = 0; i < a.count; i++) uv.set(place(a.getX(i), a.getY(i), a.getZ(i), a.getW(i)), 2 * i); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.deleteAttribute('awin'); g.deleteAttribute('awid'); o.geometry = g; o.material = material(); count += windows; });
  return count;
}
/** Coloured glass on every pane of the material. light: how bright the day shines through */
export function stained(root, { match = /^sa_colour$/, light = 1.6 } = {}) { return dress(root, match, () => once('stained' + light, () => new THREE.MeshBasicMaterial({ name: 'windows_stained', map: picture(W, H, lead), color: new THREE.Color().setScalar(light) })), (x, y, w, h) => Math.abs(w / h - 1) < .1 ? [x / w * ROSE / W, 1 - ROSE / H * (1 - y / h)] : [x / w, y / h * (1 - ROSE / H)]); }
/** Milky glass roof, seen from below and from outside */
export function skylight(root, { match = /^sa_glass$/ } = {}) { return dress(root, match, () => once('skylight', () => { const map = picture(256, 256, dust); map.wrapS = map.wrapT = THREE.RepeatWrapping; return new THREE.MeshStandardMaterial({ name: 'windows_skylight', map, transparent: true, depthWrite: false, side: THREE.DoubleSide, roughness: .3, emissive: 0xffffff, emissiveMap: map, emissiveIntensity: .55 }); }), (x, y) => [x / 1.41, y]); }
