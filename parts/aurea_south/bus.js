// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
(async () => { // stands on the lane north of Santa Justa until a bus holds the walker up, then: does it leave by itself, can one step aside and walk on?
  const S = city.square.town, nap = ms => new Promise(r => setTimeout(r, ms)), at = () => [city.me.x, city.me.y].map(v => +v.toFixed(2)), log = [], t0 = performance.now(), T = () => +((performance.now() - t0) / 1000).toFixed(1);
  const cars = () => S.spots.all.filter(p => p.up && p.folder === 'vehicles').flatMap(p => [...p.solid(city.me.x, city.me.y, 3), ...p.up.solid?.(city.me.x, city.me.y, 3) ?? []]).map(w => [w.ax, w.ay, w.bx, w.by].map(v => +v.toFixed(1)));
  const d = S.drop(-200), z = S.spots.ground(-37.5, -200, 90).z + 1.62; city.setCamera({ pos: [-37.5, -200, z - d], look: [-37.2, -170, z - d], mm: 24 }); await nap(500); log.push([T(), 'start', at()]);
  while (T() < 420) { if (cars().length) { log.push([T(), 'vehicle near', at(), cars()]);
      const a = at(); await city.walk('f', 3); const b = at(); log.push([T(), 'walked forward 3 s', a, b]); const gone = Math.hypot(a[0] - b[0], a[1] - b[1]);
      if (gone < 2) { for (let i = 0; i < 6; i++) { await nap(5000); log.push([T(), 'stood still', at(), cars().length]); if (!cars().length) break; }
        for (const k of ['r', 'l', 'b', 'f']) { const p = at(); await city.walk(k, 2); const q = at(); log.push([T(), 'key ' + k + ' 2 s', p, q, +Math.hypot(p[0] - q[0], p[1] - q[1]).toFixed(2)]); } return log; } return log; }
    await nap(500); } return [...log, 'no vehicle came in 7 minutes']; })()
