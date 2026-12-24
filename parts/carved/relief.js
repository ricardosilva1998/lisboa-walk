// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Lays the carved plaster of relief.py on walls of a finished model, by material name: ..._carved_stars, _vine, _net, _lozenge, _band. One small picture each, no new triangle, one draw per name.
//   import { carve, pictures } from '../carved/relief.js';   const load = await pictures(); kit.load('place/inside.glb', { dress: (g) => carve(g, { load, middle: [28, 245], foot: { band: 12.98 } }) })
// The faces are white (vertex colour = only the painted light), upright and flat, with their own normals.
import * as THREE from 'three';
const NAME = /_carved_(stars|vine|net|lozenge|band)$/, FILES = { stars: new URL('./data/relief/stars.webp', import.meta.url), vine: new URL('./data/relief/vine.webp', import.meta.url), net: new URL('./data/relief/net.webp', import.meta.url), lozenge: new URL('./data/relief/lozenge.webp', import.meta.url), band: new URL('./data/relief/band.webp', import.meta.url) };
export const SIZE = { stars: [.55, .55], vine: [.3444, .6888], net: [.24, .24], lozenge: [.18, .18], band: [1.1714, .42] };   // metres of one repeat, wide and high

// The pictures, loaded before the model: right after dress() the page reads their size (send() in app/rossio.js), and a picture still on its way stops the whole place. kinds: only the patterns a place uses.
export async function pictures(kinds = Object.keys(FILES)) { const l = new THREE.TextureLoader(), m = new Map(await Promise.all(kinds.map(async (k) => [FILES[k].href, await l.loadAsync(FILES[k].href)]))); return (url) => m.get(url.href); }

// load: what pictures() gives; middle: x, y (project) of the room or front from which patterns run to both sides, a repeat's middle on it (vine: half a repeat further, so that strips at 1.55 m lie right); foot: z where the repeat starts, by name or one for all; size: other sizes by name
export function carve(root, { middle = [0, 0], foot = 0, size = {}, load } = {}) {
  if (!load) throw new Error('carve: give it load, from await pictures()');
  root.updateMatrixWorld(true); const done = new Map(), p = new THREE.Vector3(), n = new THREE.Vector3(), turn = new THREE.Matrix3();
  root.traverse((o) => {
    const kind = o.isMesh && o.material.name.match(NAME)?.[1]; if (!kind) return;
    const { position, normal } = o.geometry.attributes, uv = new Float32Array(2 * position.count), [w, h] = size[kind] ?? SIZE[kind], z0 = foot[kind] ?? (typeof foot === 'number' ? foot : 0), half = kind === 'vine' ? 0 : .5; turn.getNormalMatrix(o.matrixWorld);
    for (let i = 0; i < position.count; i++) { p.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld); n.fromBufferAttribute(normal, i).applyMatrix3(turn); const l = Math.hypot(n.x, n.z) || 1; uv[2 * i] = ((p.x - middle[0]) * n.z - (p.z + middle[1]) * n.x) / l / w + half; uv[2 * i + 1] = (p.y - z0) / h; }
    o.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    if (!done.has(o.material)) { const map = load(FILES[kind]); if (!map) throw new Error(`carve: picture ${kind} is not loaded`); map.colorSpace = THREE.SRGBColorSpace; map.wrapS = map.wrapT = THREE.RepeatWrapping; map.anisotropy = 8; done.set(o.material, Object.assign(o.material.clone(), { map, roughness: .9 })); }
    o.material = done.get(o.material);
  });
  return root;
}
