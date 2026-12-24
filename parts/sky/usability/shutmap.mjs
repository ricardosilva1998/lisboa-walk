// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What stops one at a spot, 10 cm apart, without a browser: WALK=<site> PLACES=a node parts/sky/usability/shutmap.mjs x0,x1,y0,y1      # shut  . free, first line = north; then which place says so
globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + (process.env.PLACES ?? '') };
const { T } = await import('../../../drive/route.mjs'), { Vector3 } = await import('three'), [a, b, c, d] = process.argv[2].split(',').map(Number), want = (process.env.PLACES ?? '').split(','), at = new Vector3((a + b) / 2, 5, -(c + d) / 2);
for (let i = 0; i < 400 && !want.every(w => T.spots.all.some(p => p.up && p.folder == w)); i++) { T.spots.follow(at, .1, performance.now() + i * 100, null); await new Promise(r => setTimeout(r, 20)) }
const hits = new Set(); for (let y = d; y >= c; y -= .1) { let l = ''; for (let x = a; x <= b; x += .1) { const z = T.under(x, y)?.z, s = T.shut(x, y, z); l += s ? '#' : '.'; if (s) hits.add([x.toFixed(1), y.toFixed(1)].join()) } console.log(y.toFixed(1).padStart(7), l) } process.exit(0);
