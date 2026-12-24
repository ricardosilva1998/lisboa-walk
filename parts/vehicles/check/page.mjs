// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What the trams ask of the page's own files (they belong to the sky session): [file, what stands there, what it becomes, why]. check/view.mjs puts them into the page it opens as long as they are not in the files; once they are, the line is skipped.
export const PATCHES = [
  ['/app/places.js', 'areas: [d.outline, ...d.hide ?? []].map(', 'areas: [...d.line ? [] : [d.outline], ...d.hide ?? []].map(', 'a place along a line ("line": true in place.json) owns no ground: opening it does not sort all tiles again (513 ms)'],
  ['/app/places.js', 'p.floor = [p.outline, ...p.floors ?? []].map(near);', 'p.floor = p.line ? [] : [p.outline, ...p.floors ?? []].map(near);', 'and no question for the ground runs along its 314 points'],
  ['/app/places.js', 'all.flatMap(p => p.up ? p.solid(x, y, r) : [])', 'all.flatMap(p => p.up ? [...p.solid(x, y, r), ...p.up.solid?.(x, y, r) ?? []] : [])', 'walls that move'],
  ['/app/places.js', 'return { all, follow, ground, solid, share,', 'return { all, follow, ground, solid, share, get mover() { for (const p of all) { const m = p.up?.mover; if (m) return m; } return null; },', 'the matrix of the nearest tram that moves'],
  ['/app/rossio.js', 'p.boxes.push(box ??= new THREE.Box3().setFromObject(o));', 'p.boxes.push(box ??= o.userData.where ?? new THREE.Box3().setFromObject(o));', 'things that move say themselves where they are (a Box3 that lives on), or their pictures stay at 256 pixels'],
  ['/city/main.js', 'const car = window.walk?.car?.matrix, moves', 'const own = window.walk?.car, car = own?.inside ? own.matrix : town?.spots?.mover ?? own?.matrix, moves', 'no ghost behind a passing tram: the blend over time follows it like the car'],
  ['/city/main.js', '  [me.x, me.y] = inStreet(x, y);\n}\nconst roomsAt', `  const z = me.z + (town?.drop(me.y) ?? 0), hits = (a, b) => town?.spots?.solid(a, b, .35).filter(w => w.z0 < z + 1.6 && w.z1 > z + .3).length ?? 0, now = hits(me.x, me.y);      // walls of places in the street: trams
  [me.x, me.y] = inStreet(...[[x, y], [x, me.y], [me.x, y]].find(p => hits(...p) <= now) ?? [me.x, me.y]);
}
const roomsAt`, 'nobody walks through a tram in the detailed streets'],
];
