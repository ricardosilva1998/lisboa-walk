// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// parts/<place>/waysout.json for tools/waysout.mjs: every gate, stair and tunnel (data/ways.json, from the build) and every street and footpath of the map that crosses the outline (far/cache/ways.json knows none out here).   node parts/stadium_kit/waysout.mjs
import { readFileSync, writeFileSync } from 'node:fs'; import { crossings } from '../../tools/zonecheck-rules.js'; import { U } from './views.mjs';
const read = f => JSON.parse(readFileSync(new URL('../' + f, import.meta.url))), r = v => +v.toFixed(2);
const metres = P => P.slice(1).flatMap(([x, y], i) => { const [a, b] = P[i], n = Math.max(1, Math.round(Math.hypot(x - a, y - b))); return Array.from({ length: n }, (_, k) => [r(a + (x - a) * k / n), r(b + (y - b) * k / n)]); }).concat([P.at(-1).map(r)]);
for (const p of ['luz', 'alvalade']) {
  const [a, b] = U[p], [x0, y0, z0] = read(p + '/data/seats.json').mid, W = read(p + '/data/ways.json');
  const own = W.map((w, k) => ({ name: w.at(-1)[2] < -1 ? 'the white steps' : k === W.length - 1 ? "players' tunnel" : `gate ${(k >> 1) + 1}, ${k % 2 ? 'stairs to the upper tier' : 'street to walkway'}`, path: w.map(([x, y, z]) => [r(x0 + x * b + y * a), r(y0 - x * a + y * b), r(z0 + z)]) }));
  const KIND = /^(primary|secondary|tertiary|residential|living_street|unclassified|pedestrian|steps|footway|path|service)(_link)?$/, no = v => v === undefined || v === 'no' || v === '0';
  const map = read(p + '/data/osm.json').ways.filter(({ tags: t = {} }) => KIND.test(t.highway ?? '') && no(t.tunnel) && no(t.bridge) && no(t.layer) && no(t.indoor) && t.area !== 'yes' && !['private', 'no'].includes(t.access)).map(w => [w.id, w.tags.highway, w.tags.name ?? '', false, metres(w.pts)]);
  for (const w of own.filter(o => o.name === 'the white steps')) { const [[ax, ay], [bx, by]] = [w.path[0], w.path.at(-1)], l = Math.hypot(bx - ax, by - ay); map.push(['steps', 'steps', 'white steps to the square', false, metres([[ax, ay], [bx + (bx - ax) / l * 8, by + (by - ay) / l * 8]])]); }          // and on into the city
  const out = crossings(map, read(p + '/place.json').outline).map(c => ({ name: `${c.name || c.kind} ${c.at.map(Math.round)}`, path: c.path })); writeFileSync(new URL(`../${p}/waysout.json`, import.meta.url), '[' + [...own, ...out].map(w => JSON.stringify(w)).join(',\n ') + ']\n'); console.log(p, own.length, 'gates and stairs,', out.length, 'streets');
}
