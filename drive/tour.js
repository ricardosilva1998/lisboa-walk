// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A driver who only has keys, for tests: drives from where the car stands to a point, along the streets of menu/map.json. import('/drive/tour.js').then(m => m.tour([x, y], { top: 50 }))
const far = window.far.far,
  { car } = window.drive,
  long = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
let net;
async function read() {
  const M = await fetch('/menu/map.json').then((r) => r.json());
  net = new Map();
  for (const part of M.net.split('M').slice(1)) {
    const q = part.match(/-?\d+/g).map(Number),
      p = [[q[0] / 2, -q[1] / 2]];
    for (let i = 2; i < q.length; i += 2) p.push([p.at(-1)[0] + q[i] / 2, p.at(-1)[1] - q[i + 1] / 2]);
    let cost = 0;
    for (let i = 1; i < p.length; i++) {
      const g = far.under((p[i - 1][0] + p[i][0]) / 2, (p[i - 1][1] + p[i][1]) / 2);
      cost += long(p[i - 1], p[i]) * (g && /asphalt|sett|^tram$/.test(g.kind) ? 1 : 12);
    }
    for (const [a, b, line] of [
      [p[0].join(), p.at(-1).join(), p],
      [p.at(-1).join(), p[0].join(), [...p].reverse()],
    ])
      net.set(a, [...(net.get(a) ?? []), { to: b, line, cost }]);
  }
}
export async function way(from, to) {
  if (!net) await read();
  const near = (q) => [...net.keys()].reduce((b, k) => (long(k.split(',').map(Number), q) < long(b.split(',').map(Number), q) ? k : b)),
    a = near(from),
    z = near(to),
    best = new Map([[a, [0]]]),
    todo = [a];
  while (todo.length) {
    todo.sort((p, q) => best.get(q)[0] - best.get(p)[0]);
    const k = todo.pop();
    if (k === z) break;
    for (const e of net.get(k)) {
      const d = best.get(k)[0] + e.cost;
      if (d < (best.get(e.to)?.[0] ?? Infinity)) (best.set(e.to, [d, k, e]), todo.includes(e.to) || todo.push(e.to));
    }
  }
  const line = [];
  for (let k = z; best.get(k)?.[2]; k = best.get(k)[1]) line.unshift(...best.get(k)[2].line.slice(1));
  return line;
}
export async function tour(to, { top = 45, seconds = 240, each } = {}) {
  const line = await way([car.p[0], car.p[1]], to),
    out = { metres: Math.round(line.reduce((a, p, i) => a + (i ? long(line[i - 1], p) : 0), 0)), hits: [], stuck: [], tilt: 0, high: 0, fastest: 0, rescued: 0 },
    down = new Set(),
    key = (k, on) => {
      if (on === down.has(k)) return;
      down[on ? 'add' : 'delete'](k);
      document.body.dispatchEvent(new KeyboardEvent(on ? 'keydown' : 'keyup', { code: k, bubbles: true, cancelable: true }));
    },
    times = [];
  let i = 0,
    still = 0,
    back = 0,
    last = performance.now(),
    lastHit = 0;
  const begin = last;
  // knocks are cleared by drive.js after each picture: catch them on the way
  let hit = 0;
  Object.defineProperty(car, 'hit', { configurable: true, get: () => hit, set: (v) => ((hit = v), v > 1 && performance.now() - lastHit > 1200 && ((lastHit = performance.now()), out.hits.push(`${v.toFixed(1)} m/s at ${car.p[0].toFixed(0)},${car.p[1].toFixed(0)}`))) });
  await new Promise((done) => {
    const tick = (now) => {
      const dt = (now - last) / 1000;
      last = now;
      times.push(dt * 1000);
      const [x, y] = car.p,
        v = car.speed;
      while (i < line.length - 1 && long(line[i], [x, y]) < 4 + Math.abs(v) * 0.55) i++;
      const err = (p) => {
          let e = Math.atan2(p[1] - y, p[0] - x) - car.heading();
          return e - 2 * Math.PI * Math.round(e / 2 / Math.PI);
        },
        e = err(line[i]);
      let room = 0,
        bend = 0;
      for (let j = i; j < line.length - 1 && room < v * v * 0.14 + 8; j++) {
        room += long(line[j], line[j + 1]);
        const a = Math.atan2(line[j + 1][1] - line[j][1], line[j + 1][0] - line[j][0]),
          b = j ? Math.atan2(line[j][1] - line[j - 1][1], line[j][0] - line[j - 1][0]) : a;
        bend = Math.max(bend, Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b))) / Math.max(1, room / 14));
      }
      const want = Math.max(12, top * (1 - Math.min(0.85, Math.max(bend, Math.abs(e)) * 0.9))) / 3.6,
        turned = e - Math.atan(car.steer) * 0.7 - car.w[2] * 0.18;
      if (back > 0) back -= dt;
      const r = back > 0;
      key('KeyA', r ? e < -0.1 : turned > 0.045);
      key('KeyD', r ? e > 0.1 : turned < -0.045);
      key('KeyW', !r && v < want);
      key('KeyS', r || v > want * 1.25 + 1);
      still = Math.abs(v) < 0.5 && !r ? still + dt : 0;
      if (still > 2.5) ((still = 0), (back = 2.2), out.stuck.push(`${x.toFixed(0)},${y.toFixed(0)}`));
      const [, , u] = car.axes(),
        g = window.drive.city.ground(x, y, car.p[2]);
      out.tilt = Math.max(out.tilt, (Math.acos(u[2]) * 180) / Math.PI);
      if (g) out.high = Math.max(out.high, car.p[2] - g.z - 0.55);
      out.fastest = Math.max(out.fastest, v * 3.6);
      each?.(car, out);
      if ((i >= line.length - 1 && long(line[i], [x, y]) < 8) || now - begin > seconds * 1000) {
        for (const k of [...down]) key(k, false);
        return done();
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  });
  delete car.hit;
  car.hit = 0;
  times.sort((a, b) => a - b);
  return { ...out, seconds: Math.round((performance.now() - begin) / 1000), left: Math.round(long(line.at(-1), car.p)), at: car.p.map((v) => +v.toFixed(1)), picture: `${times[times.length >> 1].toFixed(1)} ms, slowest 1 % ${times[Math.floor(times.length * 0.99)].toFixed(1)}` };
}
