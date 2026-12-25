// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The display at the front inside the 12 m bus (material sign_next): the stop that comes, in dots like the real one. The file has "Próxima: ROSSIO" painted on
import * as THREE from 'three';
const W = 128, H = 16, DOT = 8;      // dots across and down, pixels a dot
export const words = name => !name || name === 'this stop' ? ['Próxima paragem'] : [`Próxima: ${name.toUpperCase()}`, name.toUpperCase(), name.toUpperCase().replace(/ (DO|DA|DE|DOS|DAS) /g, ' ')];      // the first that fits
export function display(material) {
  const small = Object.assign(document.createElement('canvas'), { width: W, height: H }), big = Object.assign(document.createElement('canvas'), { width: W * DOT, height: H * DOT }), a = small.getContext('2d', { willReadFrequently: true }), b = big.getContext('2d', { willReadFrequently: true }), picture = new THREE.CanvasTexture(big); let said;
  Object.assign(picture, { flipY: false, colorSpace: THREE.SRGBColorSpace, anisotropy: 4 });
  return name => {
    if (material.map !== picture) material.map = material.emissiveMap = picture;      // the page swaps the pictures of a file for sharper ones
    if (name === said) return; said = name; a.font = '700 13px "Arial Narrow", "Roboto Condensed", Arial, sans-serif'; a.textBaseline = 'middle'; a.textAlign = 'center'; const all = words(name), text = all.find(t => a.measureText(t).width < W - 4) ?? all.at(-1);
    a.clearRect(0, 0, W, H); a.fillStyle = '#fff'; a.fillText(text, W / 2, H / 2 + 1, W - 4); const on = a.getImageData(0, 0, W, H).data;
    b.fillStyle = '#17110c'; b.fillRect(0, 0, W * DOT, H * DOT); for (let i = 0; i < W * H; i++) { b.fillStyle = on[i * 4 + 3] > 115 ? '#ffa53d' : '#241b12'; b.beginPath(); b.arc((i % W + .5) * DOT, (Math.floor(i / W) + .5) * DOT, DOT * .44, 0, 7); b.fill(); } picture.needsUpdate = true;
  };
}
