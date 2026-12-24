// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Ground floor of the walkway house beside the lift (terrace.py, wall 0): its windows begin at z 12.4, the street lies at 5.8 to 6.5, and a walker saw 6 m of bare wall.
// parts/carmo_streets ends at the neighbours on both sides (its W3 and W5), so this one is needed with and without it. Reached by near.js; s runs from the house's south corner to the north, o out of the wall.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const A = [-87.41, -178.89], U = [.316, .949], O = [.949, -.316], LONG = 8.22, street = (s) => 6.47 - .077 * s;
export function streetFront(defines) {
  const M = new THREE.Matrix4().makeBasis(new THREE.Vector3(U[0], 0, -U[1]), new THREE.Vector3(0, 1, 0), new THREE.Vector3(O[0], 0, -O[1])).setPosition(A[0], 0, -A[1]), dull = [], shiny = [];
  const box = (list, s0, s1, z0, z1, o0, o1, rgb, foot = 1) => { const g = new THREE.BoxGeometry(s1 - s0, z1 - z0, o1 - o0).translate((s0 + s1) / 2, (z0 + z1) / 2, (o0 + o1) / 2), n = g.attributes.position.count, c = new Float32Array(3 * n); for (let i = 0; i < n; i++) { const k = g.attributes.position.getY(i) < (z0 + z1) / 2 ? foot : 1; c.set(rgb.map((v) => v * k), 3 * i); } list.push(g.setAttribute('color', new THREE.BufferAttribute(c, 3)).applyMatrix4(M)); };
  const HOLES = [[1, 3.2], [3.72, 4.68], [5.2, 7.4]], TOP = 9.05, STONE = [.52, .50, .44], IRON = [.02, .035, .028];
  box(dull, 0, LONG, 5.2, 9.75, .0, .03, [.2, .19, .165]);      // joints
  for (let row = 0, z = 5.2; z < 9.7; row++, z += .65) { // courses of cut stone, open where the shops are
    const spans = z + .325 < TOP ? [[0, 1], [3.2, 3.72], [4.68, 5.2], [7.4, LONG]] : [[0, LONG]]; for (const [a, b] of spans) { const n = Math.max(1, Math.round((b - a) / 1.15)), w = (b - a) / n, shift = n > 1 && row % 2 ? w / 2 : 0; for (let i = shift ? -1 : 0; i < n; i++) { const p = Math.max(a, a + i * w + shift), q = Math.min(b, a + (i + 1) * w + shift), t = .9 + .16 * ((Math.sin(row * 12.9 + i * 78.2 + a * 3) * 43758.5 % 1 + 1) % 1), low = z - street((p + q) / 2) < .7 ? .72 : 1; if (q - p > .05) box(dull, p + .006, q - .006, z + .006, Math.min(z + .65, 9.75) - .006, .02, .075, STONE.map((v) => v * t * low), low < 1 ? .7 : .97); } } }
  box(dull, -.03, LONG + .03, 9.75, 9.9, 0, .16, STONE); box(dull, -.05, LONG + .05, 9.9, 10, 0, .24, STONE.map((v) => v * 1.06));
  for (const [i, [a, b]] of HOLES.entries()) { const g = street((a + b) / 2), sill = i === 1 ? g : g + .38, f = .055;
    if (i === 1) { box(dull, a, b, sill - .3, TOP - .75, .02, .035, [.03, .06, .04]); for (const [p, q] of [[a + .08, (a + b) / 2 - .03], [(a + b) / 2 + .03, b - .08]]) for (const [y, h] of [[.2, .55], [.9, .75]]) box(dull, p + .03, q - .03, sill + y, sill + y + h, .03, .05, [.042, .08, .055]); box(shiny, a, b, TOP - .7, TOP, .02, .034, [.03, .035, .04]); box(dull, a, b, TOP - .75, TOP - .69, .02, .06, IRON); }
    else { box(dull, a, b, sill - .9, sill, .02, .1, STONE.map((v) => v * .62)); box(shiny, a, b, sill, TOP, .02, .034, [.12, .095, .07], .55); box(dull, a + .1, b - .1, sill, sill + .5, .034, .038, [.17, .13, .09]); for (const p of [a, (a + b) / 2 - f / 2, b - f]) box(dull, p, p + f, sill, TOP, .03, .065, IRON); for (const z of [sill, TOP - .75, TOP - f]) box(dull, a, b, z, z + f, .03, .065, IRON); }
    box(dull, a - .02, b + .02, TOP, TOP + .1, .02, .12, STONE.map((v) => v * .95)); }
  for (const s of [2.1, 6.3]) { const w = .525; box(dull, s - w - .17, s + w + .17, 10.2, 11.95, 0, .05, STONE.map((v) => v * 1.02)); box(shiny, s - w, s + w, 10.35, 11.8, .04, .055, [.03, .035, .04]); for (const p of [s - w, s - .03, s + w - .06]) box(dull, p, p + .06, 10.35, 11.8, .05, .075, [.55, .55, .51]); for (const z of [10.35, 11.05, 11.74]) box(dull, s - w, s + w, z, z + .05, .05, .075, [.55, .55, .51]); box(dull, s - w - .22, s + w + .22, 10.12, 10.22, 0, .12, STONE); }
  const mesh = (list, name, o) => { const m = new THREE.Mesh(mergeGeometries(list), new THREE.MeshStandardMaterial({ name, vertexColors: true, ...o })); Object.assign(m.material.defines, defines); m.castShadow = m.receiveShadow = true; m.name = name; return m; }, out = new THREE.Group(); out.name = 'carmo street front';
  out.add(mesh(dull, 'carmo_front', { roughness: .9 }), mesh(shiny, 'carmo_front_glass', { roughness: .15 })); for (const g of [...dull, ...shiny]) g.dispose(); return out;
}
