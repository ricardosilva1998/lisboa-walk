// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walks round a stadium inside its outline with the page's own step, no browser: WALK=$PWD/far/cache/look/small/ node far/look/round.mjs luz [metres inside, 3]      a wall may be passed further inside, up to 12 m
globalThis.walk = { covered: true }; globalThis.location = { search: '' };
const name = process.argv[2], { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), P = T.spots.all.find((q) => q.folder === name), o = P.outline, n = o.length;
const M = o.reduce((a, q) => [a[0] + q[0] / n, a[1] + q[1] / n], [0, 0]), near = +(process.argv[3] ?? 3), bad = []; let now = performance.now();
const settle = async (x, y, z) => { const e = new Vector3(x, z + 1.7, -y); for (let i = 0; i < 1500; i++) { const gone = T.far.follow(e, e); T.spots.follow(e, 0.1, (now += 300), null); await new Promise((r) => setTimeout(r, 4)); if (i > 30 && P.up && !gone) return; } console.log('NOT LOADED', x, y); };
const go = (x, y, u, w, z) => { for (let i = 0; i < 400; i++) { const d = Math.hypot(u - x, w - y); if (d < 0.2) return z; const s = T.step(x, y, ((u - x) / d) * 0.12, ((w - y) / d) * 0.12, z, () => false); if (!s) return null; [x, y, z] = s; } return null; };
await settle(o[0][0], o[0][1], P.height?.[0] ?? 70);
const at = (i, m) => { const q = o[(i + n) % n], d = Math.hypot(q[0] - M[0], q[1] - M[1]); return [q[0] - ((q[0] - M[0]) / d) * m, q[1] - ((q[1] - M[1]) / d) * m]; };
const widths = [near, 1.5, 5, 7, 9, 12], H = (await import('node:fs')).readFileSync(`parts/${name}/place.json`, 'utf8'), h = JSON.parse(H).height;
let ok = 0; for (let i = 0; i < n; i++) { const way = widths.find((m) => { const [a, b] = at(i, m), [c, d] = at(i + 1, m), z = T.ground(a, b, h[i] + 1.5); return z != null && go(a, b, c, d, z.z ?? z) != null; }); way ? ok++ : bad.push(o[i].map(Math.round)); if (way && way !== near) console.log('at', o[i].map(Math.round).join(), 'passes', way, 'm inside'); }
console.log(name, n, 'pieces', ok, 'free, shut:', JSON.stringify(bad)); process.exit(0);
