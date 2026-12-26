// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node tools/street.mjs <place>      for tools/street.py: posts, signs and lights that stand in the road, asked of the walk's own ground and obstacles (WALK: the site). One JSON line: { posts, found: [[x, y, height], ...] }
const place = process.argv[2]; globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + place };
const { T } = await import('../drive/route.mjs'), { Vector3 } = await import('three'), P = T.spots.all.find(p => p.folder === place), xy = P.outline, at = i => (Math.min(...xy.map(q => q[i])) + Math.max(...xy.map(q => q[i]))) / 2, eye = new Vector3(at(0), 13, -at(1)), t0 = performance.now();
for (let i = 0, gone = 1; i < 5 || (gone || T.spots.busy) && performance.now() - t0 < 30000; i++) { gone = T.far.follow(eye, eye); T.spots.follow(eye, .1, t0 + i * 300, null); await new Promise(r => setTimeout(r, 10)); }
if (!P.up) { console.error(`${place} did not load`); process.exit(2); }
const road = (x, y) => /^(sett|asphalt|tram)$/.test(P.up.ground(x, y)?.kind), ring = (p, r) => [...Array(12)].map((_, i) => [p.x + r * Math.cos(i * Math.PI / 6), p.y + r * Math.sin(i * Math.PI / 6)]);
// in the road: setts or asphalt under it and all round, and a pavement within 5 m (a lane of setts from wall to wall has no other place for a post). Only signs, lamps and lights: bollards stand in rows on purpose, and a sunshade among its tables
const found = P.up.posts.filter(p => p.r < .2 && p.z1 - p.z0 > 1.6 && !P.up.posts.some(q => q.r > .2 && Math.hypot(q.x - p.x, q.y - p.y) < 1.5) && road(p.x, p.y) && ring(p, .2).every(q => road(...q)) && [1.5, 3, 5].some(r => ring(p, r).some(([x, y]) => P.up.ground(x, y)?.kind === 'calcada')));
console.log(JSON.stringify({ posts: P.up.posts.length, found: found.map(p => [p.x, p.y, p.z1 - p.z0]) })); process.exit(0);
