// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The land edge of the quay follows the ground that is really beyond it: the simple city, or the detailed neighbour once it stands. Used by parts/quay/ and parts/quay_east/.
import { meet } from '../comercio/near.js';

const inside = (o, x, y) => { let odd = false; for (let i = 0, j = o.length - 1; i < o.length; j = i++) { const [a, b] = o[i], [c, d] = o[j]; if (b > y !== d > y && x < ((c - a) * (y - b)) / (d - b) + a) odd = !odd; } return odd; };

// from, to: the ends of the land side in the outline. Returns the walking floor and a look, once a second, whether the ground beyond has changed
export function fit(dock, kit, outline, from, to) {
  const at = ([x, y]) => outline.reduce((b, p, i) => (Math.hypot(p[0] - x, p[1] - y) < Math.hypot(outline[b][0] - x, outline[b][1] - y) ? i : b), 0),
    line = outline.slice(at(from), at(to) + 1), open = line.slice(1).map((p, i) => [...line[i], ...p]),
    beyond = (x, y, top) => (inside(outline, x, y) ? null : kit.ground(x, y, top)), // never our own floor
    look = () => open.flatMap(([ax, ay, bx, by]) => { const L = Math.hypot(bx - ax, by - ay), l = 0.3 / L, u = (by - ay) * l, v = (ax - bx) * l, n = Math.ceil(L / 3); return Array.from({ length: n }, (_, i) => { const k = (i + 0.5) / n, x = ax + (bx - ax) * k, y = ay + (by - ay) * k; return (beyond(x, y, -5) ?? beyond(x + u, y + v, -5) ?? beyond(x - u, y - v, -5))?.z ?? 0; }); }), // every 3 m, and on the line first, as meet() asks: there the simple city's shore still counts at the first fit and is gone once we stand
    floors = [];
  dock.traverse((o) => { if (o.isMesh && /quay_(floor|coping)/.test(o.name)) floors.push(o); });
  let ground, known, wait = 1;
  const go = (now) => { known = now; for (const o of floors) meet(o, open, beyond); ground = kit.floor(dock, /quay_floor/); };
  go(look());
  return {
    ground: (x, y, top) => ground(x, y, top),
    update(eye, dt) {
      if ((wait -= dt) > 0) return false;
      wait = 1; const now = look(); if (now.every((z, i) => Math.abs(z - known[i]) < 0.02)) return false;
      go(now); return true;
    },
  };
}
