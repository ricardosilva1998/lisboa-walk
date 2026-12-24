// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Runs in the page of the shared walk (street.sh, PLACES=arch or comercio): waits until the place stands in full, then goes through every way out and looks for holes and steps in the drawn floor.
(async (name) => {
  const nap = (ms) => new Promise((r) => setTimeout(r, ms)), say = [], t0 = performance.now();
  city.setCamera({ pos: [26.4, -652, 1.65], look: [26.4, -636, 6] });
  const spot = () => city.town?.spots?.all.find((p) => p.folder === name);
  while (!(spot()?.full && !city.town.busy) && performance.now() - t0 < 150000) await nap(300);
  await nap(3000);
  let arches = [];
  city.scenes.forEach((s, i) => s.traverse((o) => { if (o.name === 'arch far') { let m; o.traverse((q) => { m ??= q.isMesh && q.material; }); arches.push(`scene ${i}: height ${(o.position.y + (s === city.scene ? city.town.drop(-634) : 0)).toFixed(2)}, drawn ${o.visible && m.colorWrite}`); } }));
  say.push(`full ${spot()?.full} after ${Math.round((performance.now() - t0) / 1000)} s; arches: ${arches.join(' | ')}`);
  // the picture's own floor, true height, every 25 cm along these lines: a hole or a step over 4 cm is told
  const drawn = (x, y) => 1.6 - city.beneath(x, y, 1.6) + city.town.drop(y);
  for (const [what, ax, ay, bx, by] of [['passage middle', 26.4, -612, 26.4, -660], ['passage west', 23, -612, 23, -660], ['passage east', 30, -612, 30, -660], ['side arcade', -2, -634, 55, -635], ['front', 0, -644, 53, -644.9]]) {
    const n = Math.ceil(Math.hypot(bx - ax, by - ay) * 4), out = [];
    let was;
    for (let i = 0; i <= n; i++) {
      const x = ax + ((bx - ax) * i) / n, y = ay + ((by - ay) * i) / n, z = drawn(x, y);
      if (was !== undefined && Math.abs(z - was) > 0.04) out.push(`(${x.toFixed(1)}, ${y.toFixed(1)}) ${was.toFixed(2)} -> ${z.toFixed(2)}`);
      if (i % 40 === 0) await nap(0);
      was = z;
    }
    say.push(`${what}: ${drawn(ax, ay).toFixed(2)} to ${drawn(bx, by).toFixed(2)}; ${out.length ? 'steps ' + out.slice(0, 14).join('; ') : 'no step'}`);
  }
  // on foot, there and back
  for (const [what, ax, ay, bx, by] of [['street to square', 26.8, -612, 26.4, -660], ['square to street', 26.4, -660, 26.8, -612], ['arcade west to east', 16, -634.3, 37, -634.7]]) {
    city.setCamera({ pos: [ax, ay, 1.62], look: [bx, by, 1.62] });
    city.keys.add('ShiftLeft');
    let p = { x: ax, y: ay }, was;
    for (let i = 0; i < 40; i++) { was = p; p = await city.walk('f', 1); if (Math.hypot(p.x - was.x, p.y - was.y) < 0.05 || Math.hypot(p.x - ax, p.y - ay) > Math.hypot(bx - ax, by - ay)) break; }
    city.keys.delete('ShiftLeft');
    say.push(`${Math.hypot(p.x - ax, p.y - ay) > Math.hypot(bx - ax, by - ay) - 1 ? 'ok   ' : 'STUCK'} ${what}: at ${p.x.toFixed(1)}, ${p.y.toFixed(1)}, height ${(p.z + city.town.drop(p.y)).toFixed(2)}`);
  }
  return say.join('\n');
})('PLACE')
