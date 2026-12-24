// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walks through Ribeira das Naus in the real page, run by view.mjs: every way through and out; ways under 40 m in both directions, long ones in turn there or back. Each way is a list of points; the walker is steered from one to the next.
// Tells where one is stopped (more than 2.5 m short of a point), and measures the floor every 10 cm along the way: holes and steps over 10 cm.
(async () => {
  const q = city.square, wait = s => new Promise(r => setTimeout(r, s * 1000)), d = y => q.town.drop(y), t0 = performance.now(), g = (x, y) => q.town.ground(x, y), out = [], say = t => { out.push(t); console.log('walk: ' + t); }; let nth = 0;
  const WAYS = {
    'Cais do Sodre, whole length': [[-650, -690], [-600, -690], [-540, -690], [-470, -690], [-442, -690], [-438, -660]],      // name: [points], '~' at the start of a name: seats or ledges are on the way, steps are meant
    'promenade, west half': [[-460, -813], [-446, -813.5], [-412, -813], [-330, -815], [-270, -816]],
    'promenade, east half to Praca do Comercio': [[-270, -816], [-185, -816], [-110, -812], [-96, -811], [-78, -811]],
    'river road': [[-446,-800.3],[-380,-803],[-330,-804.5],[-280,-806],[-190,-811],[-100,-808]],
    '~river steps, west': [[-400, -818], [-400, -837]], '~river steps, middle': [[-300, -818], [-300, -837]], '~river steps, east': [[-200, -818], [-200, -837]],
    'to the square, y -808': [[-98,-808],[-62,-808]], 'to the square, y -820': [[-98,-820],[-62,-820]], 'kerb to the square, x -69': [[-69, -816], [-69, -823]],
    'small dock, south side': [[-190, -808.5], [-150, -807.5], [-121, -808]],
    'small dock, north side': [[-200, -753.5], [-172, -753.3], [-150, -753.5], [-127, -753.6]],
    'small dock, east side': [[-121, -806], [-121.2, -785], [-121.2, -764]],
    'small dock, round the north-east corner': [[-121.2, -775], [-121.2, -757.6], [-127, -754], [-140, -753.5]],
    'avenue': [[-195, -806], [-195, -780], [-203.5, -752], [-203, -720], [-202.6, -684]],
    'sunken walk beside the small dock': [[-186, -807], [-186, -797], [-186, -758], [-187, -752], [-203, -752]],
    'ministry front': [[-203, -690], [-215, -679], [-250, -678]],
    'dry dock, down the ramp': [[-352, -800], [-345, -780], [-335, -752], [-322, -722]],
    'dry dock, west side': [[-374, -796], [-373, -772], [-370, -764], [-352, -724], [-343, -692]],
    'dry dock, east side': [[-330, -796], [-318, -770], [-304, -738], [-300, -700]],
    'lawn, west': [[-455, -795], [-430, -770], [-400, -730]], 'lawn, east': [[-300, -800], [-270, -770], [-245, -755], [-215, -752]],
    'way north beside the arsenal': [[-420, -795], [-425, -740], [-425, -690], [-440, -645]],
    'west end, along the river front of the office block': [[-456,-815.5],[-496,-815.5]],
    'under the parasols': [[-452, -811], [-448, -809], [-447.5, -805.5], [-437.5, -805.8], [-433.5, -807.7], [-432, -811], [-412, -811]] };
  async function go(name, P) {
    city.setCamera({ pos: [...P[0], g(...P[0]) + 1.62 - d(P[0][1])], look: [...P[1], g(...P[0]) + 1.62 - d(P[1][1])], mm: 24 });
    for (let i = 0; i < 200 && (i < 4 || q.town.spots.busy || !q.town.near(...P[0], 60)); i++) await wait(.1);
    let e = null, short = '';
    for (let i = 1; i < P.length; i++) {
      const [x, y] = P[i], tries = 5;
      for (let k = 0; k < tries; k++) {
        const px = e?.x ?? P[0][0], py = e?.y ?? P[0][1], l = Math.hypot(x - px, y - py); if (l < 1.2) break; const z = (e ? e.z + d(e.y) : g(px, py) + 1.62);
        city.setCamera({ pos: [px, py, z - d(py)], look: [px + (x - px) / l * 30, py + (y - py) / l * 30, z - d(py + (y - py) / l * 30)], mm: 24 }); e = await city.walk('f', Math.min(12, Math.max(.3, l / speed)));
      }
      const left = Math.hypot(x - e.x, y - e.y); if (left > 2.5) { short = `STOPPED at ${e.x.toFixed(1)}, ${e.y.toFixed(1)}, ${left.toFixed(1)} m before ${x}, ${y}`; break; }
    }
    return `${short || 'through'}, ends ${e.x.toFixed(1)} ${e.y.toFixed(1)}, floor ${(e.z + d(e.y) - 1.62).toFixed(2)}`;
  }
  city.keys.add('run'); city.setCamera({ pos: [-300, -816, -5 - d(-816)], look: [-330, -816, -5 - d(-816)], mm: 24 }); await wait(3); const a = await city.walk('f', .5), b = await city.walk('f', 2), speed = Math.max(2, Math.hypot(b.x - a.x, b.y - a.y) / 2); say(`runs ${speed.toFixed(1)} m a second`);
  for (const [name, P] of Object.entries(WAYS)) {
    let worst = 0, at = '', holes = 0;
    for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / .1); let was = null; for (let k = 0; k <= n; k++) { const x = a[0] + (b[0] - a[0]) * k / n, y = a[1] + (b[1] - a[1]) * k / n, z = g(x, y); if (z == null || !isFinite(z)) { holes++; was = null; continue; } if (was != null && Math.abs(z - was) > worst) { worst = Math.abs(z - was); at = `${x.toFixed(1)}, ${y.toFixed(1)}`; } was = z; } }
    const long = P.slice(1).reduce((l, p, i) => l + Math.hypot(p[0] - P[i][0], p[1] - P[i][1]), 0), R = [...P].reverse(), turn = nth++ % 2, said = long < 40 ? `${await go(name, P)} | back: ${await go(name, R)}` : `${turn ? 'back: ' : ''}${await go(name, turn ? R : P)}`;
    say(`${name}: ${said} | highest step ${(worst * 100).toFixed(0)} cm at ${at}${worst > .1 && name[0] !== '~' ? ' STEP' : ''}${holes ? `, ${holes} points without floor HOLE` : ''}`);
    if (performance.now() - t0 > 300000) { say('TIME IS UP, the rest not walked'); break; }
  }
  city.keys.delete('run'); return out.length + ' lines';
})()
