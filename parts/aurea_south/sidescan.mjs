// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// WALK=<site> PLACES=aurea_south node parts/aurea_south/sidescan.mjs: from the middle of Rua Áurea, at every metre, how far east and west one can walk (steps of 10 cm: longer ones jump through walls)
globalThis.walk = { covered: true }; globalThis.location = { search: '?places=' + (process.env.PLACES ?? '') };
const { T } = await import('../../drive/route.mjs'), { Vector3 } = await import('three'), up = () => T.spots.all.filter(p => p.up).map(p => p.folder); const mid = y => -37.54 + (y + 200) * .0194, open = { east: [], west: [] };
for (let y0 = -160; y0 > -470; y0 -= 60) for (let i = 0; i < 40; i++) { T.spots.follow(new Vector3(-39, .5, -y0), .1, performance.now(), null); await new Promise(r => setTimeout(r, 15)); }
for (let y = -160; y > -475; y--) for (const [side, to] of [['east', -24], ['west', -56]]) { let x = mid(y), v = y, z = T.under(x, v)?.z; const s = Math.sign(to - x) * .1; if (z === undefined) continue; for (let k = 0; k < 210; k++) { const p = T.step(x, v, s, 0, z, () => false); if (!p || Math.abs(p[0] - x) < .01) break; [x, v, z] = p; if ((to - x) * s <= 0) { open[side].push(y); break; } } }
const runs = l => l.reduce((a, y) => { const e = a.at(-1); e && e[1] - y === 1 ? e[1] = y : a.push([y, y]); return a; }, []).map(r => r.join('..')).join('  ');
console.log('up', up().filter(n => /cross|nicolau|conceicao|aurea|carmo/.test(n)).join()); for (const k in open) console.log(k.padEnd(5), runs(open[k])); process.exit(0);
