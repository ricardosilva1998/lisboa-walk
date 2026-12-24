// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The border with Praça do Comércio (y -818.8, x -91.5 to -66) in the real walk: walks over it at three places both ways (and once on to our strip beside the navy block), then compares the floors as they are DRAWN. CHECK=parts/cais_do_sodre/kerb.city.js zsh parts/cais_do_sodre/city.sh join_road,beach parts/cais_do_sodre/cache/kerb
(async () => {
  const q = city.square, wait = s => new Promise(r => setTimeout(r, s * 1000)), t0 = performance.now(), late = () => performance.now() - t0 > 90000, d = y => q.town.drop(y);
  while (!q.town.spots && !late()) await wait(.1);
  city.setCamera({ pos: [-80, -814, -5.8 - d(-814)], look: [-80, -830, -7 - d(-830)], mm: 24 });
  const spots = ['cais_do_sodre', 'comercio'].map(n => q.town.spots.all.find(p => p.folder === n));
  while (!spots.every(p => p?.full) && !late()) await wait(.1);
  let out = 'full ' + spots.map(p => p?.full) + ', walked over the kerb:', stuck = 0;
  await wait(2.5);      // Comércio looks for new neighbours once a second
  for (const x of [-88, -78, -69]) for (const [y, to] of [[-816, -822], [-821.5, -815.5]]) {
    city.setCamera({ pos: [x, y, -5.9 - d(y)], look: [x, to, -5.9 - d(to)] }); await wait(.3);
    const e = await city.walk('f', 5), ok = (to < y ? e.y < -820 : e.y > -817.5); stuck += !ok; out += `\n  x ${x} from ${y} to ${e.y.toFixed(1)}, height ${(e.z + d(e.y)).toFixed(2)}${ok ? '' : ' STUCK'}`;
  }
  city.setCamera({ pos: [-383, -688, -4 - d(-688)], look: [-370, -688, -4 - d(-688)] }); await wait(.3);      // from the simple city's street on to our strip beside the navy block, where our edge was moved to the evening city
  const n = await city.walk('f', 5); if (n.x < -379) stuck++; out += `\n  beside the navy block from x -383 to ${n.x.toFixed(1)}, height ${(n.z + d(n.y)).toFixed(2)}${n.x < -379 ? ' STUCK' : ''}`;
  const T = { comercio: [], cds: [] };
  q.town.scene.updateMatrixWorld(true);
  q.town.scene.traverseVisible(o => {
    if (!o.isMesh || o.isInstancedMesh) return; const kind = [].concat(o.material).map(m => m.name.match(/^(comercio|cds)/)?.[1]).find(Boolean); if (!kind) return;
    const P = o.geometry.attributes.position, I = o.geometry.index, M = o.matrixWorld.elements, n = I ? I.count : P.count, v = i => { i = I ? I.getX(i) : i; const [a, b, c] = [P.getX(i), P.getY(i), P.getZ(i)]; return [M[0] * a + M[4] * b + M[8] * c + M[12], -(M[2] * a + M[6] * b + M[10] * c + M[14]), M[1] * a + M[5] * b + M[9] * c + M[13]]; };
    for (let i = 0; i < n; i += 3) { const t = [v(i), v(i + 1), v(i + 2)], X = t.map(p => p[0]), Y = t.map(p => p[1]); if (Math.max(...X) > -92 && Math.min(...X) < -65 && Math.max(...Y) > -819 && Math.min(...Y) < -818.6) T[kind].push(t); }
  });
  const top = (L, x, y) => { let best = -99; for (const [a, b, c] of L) { const D = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1]); if (Math.abs(D) < 1e-7) continue; const u = ((b[1] - c[1]) * (x - c[0]) + (c[0] - b[0]) * (y - c[1])) / D, w = ((c[1] - a[1]) * (x - c[0]) + (a[0] - c[0]) * (y - c[1])) / D; if (u < 0 || w < 0 || u + w > 1) continue; const z = u * a[2] + w * b[2] + (1 - u - w) * c[2]; if (z > best && z < -6.8) best = z; } return best; };
  const rows = []; for (let x = -91.3; x < -66.1; x += .5) { const a = top(T.comercio, x, -818.77), b = top(T.cds, x, -818.84); if (a > -99 && b > -99) rows.push([a - b, x]); }
  rows.sort((a, b) => a[0] - b[0]); const cm = r => `${(r[0] * 100).toFixed(1)} cm at x ${r[1].toFixed(1)}`;
  return out + `\n  stuck ${stuck} of 7\n  drawn floors, ${rows.length} of 51 points: Comércio against ours from ${rows.length ? cm(rows[0]) + ' to ' + cm(rows.at(-1)) : 'nothing found'}`;
})()
