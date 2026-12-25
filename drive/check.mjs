// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// node drive/check.mjs: the car's figures without a browser, against the maker's and test figures. Every line that starts with "!!" is outside its limits.
import { createCar, MEGANE, SURFACES } from './car.js';
import { wayBack } from './city.js';
import { performance } from 'node:perf_hooks';
import { readFileSync } from 'node:fs';
import * as THREE from 'three';
import { dent, mend } from './dent.js';

const flat = (kind = 'asphalt', slope = 0) => (x) => ({ z: x * slope, sx: slope, sy: 0, kind }),
  start = (ground = flat(), solid, heading = 0, x = 0, y = 0) => {
    const car = createCar({ ground, solid });
    car.place(x, y, heading);
    return car;
  },
  run = (car, seconds, input, each, fps = 60) => {
    for (let i = 0; i < Math.round(seconds * fps); i++) {
      car.update(1 / fps, typeof input === 'function' ? input(i / fps, car) : input);
      if (each?.(i / fps, car) === false) return i / fps;
    }
    return seconds;
  },
  kmh = (car) => car.speed * 3.6,
  deg = 180 / Math.PI;
// already rolling at that speed
const roll = (c, v) => {
  const h = c.heading();
  c.v = [(Math.cos(h) * v) / 3.6, (Math.sin(h) * v) / 3.6, 0];
  c.holding = false;
  for (const w of c.wheels) w.spin = v / 3.6 / c.data.roll;
  c.gear = v < 25 ? 1 : v < 45 ? 2 : 3;
};
let bad = 0;
const only = process.argv[2];
function say(what, value, low, high, unit = '', real = '') {
  const ok = value >= low && value <= high;
  if (!ok) bad++;
  console.log(`${ok ? '  ' : '!!'} ${what.padEnd(52)} ${value.toFixed(2).padStart(8)} ${unit.padEnd(7)} ${real || `(${low} to ${high})`}`);
}
const tests = {
  parked() {
    const c = start();
    run(c, 3, {});
    say('standing: height of the front hub', c.p[2] + c.wheels[0].rest + c.wheels[0].s, 0.29, 0.31, 'm');
    say('standing: weight on the front wheels', ((c.wheels[0].load + c.wheels[1].load) / c.data.mass / 9.81) * 100, 60, 63, '%');
    for (const [slope, kind] of [
      [0.1, 'asphalt'],
      [0.2, 'sett'],
      [-0.2, 'sett'],
    ]) {
      const h = start(flat(kind, slope)),
        x = h.p[0];
      run(h, 1, {});
      const a = h.p[0];
      run(h, 60, {});
      say(`parked on ${slope * 100} % ${kind}, drift in a minute`, Math.abs(h.p[0] - a) * 1000, 0, 1, 'mm');
      say('  settling in the first second', Math.abs(a - x) * 1000, 0, 40, 'mm');
    }
    const h = start(flat('sett', 0.2));
    run(h, 1, {});
    let back = 0;
    run(h, 3, { throttle: 0.7 }, () => void (back = Math.min(back, h.speed)));
    say('hill start on 20 % setts: rolls back at most', -back * 3.6, 0, 1, 'km/h');
    say('  speed after 3 s', kmh(h), 18, 32, 'km/h');
  },
  pull() {
    const c = start(),
      at = {};
    let far = 0,
      gears = '';
    run(c, 60, { throttle: 1 }, (t) => {
      for (const v of [50, 80, 100, 120]) if (!at[v] && kmh(c) >= v) at[v] = t;
      if (!far && c.p[0] > 1000) far = t;
      if (gears.at(-1) !== String(c.gear)) gears += c.gear;
    });
    say('0 to 50 km/h', at[50], 3, 4.2, 's');
    say('0 to 100 km/h', at[100], 8.7, 9.8, 's', '9.2 Renault (EDC), 9.5 (manual)');
    say('80 to 120 km/h, rolling in full throttle', at[120] - at[80], 5.5, 8, 's');
    say('1000 m from standstill', far, 28.5, 32, 's');
    console.log('   gears used', gears);
    run(c, 90, { throttle: 1 });
    say('top speed', kmh(c), 195, 215, 'km/h', '205 Renault');
    const p = start();
    run(p, 20, { throttle: 1 }, () => kmh(p) < 60);
    say('60 to 100 km/h', run(p, 20, { throttle: 1 }, () => kmh(p) < 100), 4.7, 6, 's', '5.4 ADAC (manual)');
  },
  stop() {
    for (const [v, real, low, high] of [
      [50, '', 8, 10.4],
      [100, '34.6 ADAC', 32.5, 37],
    ])
      for (const kind of ['asphalt', 'sett']) {
        const c = start(flat(kind));
        run(c, 60, { throttle: 1 }, () => kmh(c) < v + 3);
        run(c, 20, {}, () => kmh(c) > v);
        const x = c.p[0],
          y = c.p[1];
        const t = run(c, 20, { brake: 1 }, () => c.speed > 0.05);
        say(`${v} km/h to 0 on ${kind}`, c.p[0] - x, ...(kind === 'sett' ? [low * 1.2, high * 1.35] : [low, high]), 'm', `${real} ${t.toFixed(2)} s, sideways ${Math.abs(c.p[1] - y).toFixed(2)}`);
      }
  },
  turn() {
    for (const side of [1, -1]) {
      const c = start();
      run(c, 6, { steer: side });
      let a = [1e9, 1e9, -1e9, -1e9];
      run(c, 1, { throttle: 0.15, steer: side });
      run(c, 40, () => ({ throttle: c.speed < 1.8 ? 0.15 : 0, steer: side }), () => {
        const w = c.wheels[side > 0 ? 1 : 0],
          [f, l] = c.axes(),
          x = c.p[0] + f[0] * w.x + l[0] * w.y,
          y = c.p[1] + f[1] * w.x + l[1] * w.y;
        a = [Math.min(a[0], x), Math.min(a[1], y), Math.max(a[2], x), Math.max(a[3], y)];
      });
      say(`turning circle ${side > 0 ? 'left' : 'right'}, kerb to kerb`, Math.max(a[2] - a[0], a[3] - a[1]) + 0.2, 10.7, 11.9, 'm', '11.2 Renault, 11.6 and 11.2 ADAC');
    }
  },
  corner() {
    for (const [kind, low, high] of [
      ['asphalt', 0.86, 1.0],
      ['sett', 0.66, 0.84],
    ]) {
      // 40 m circle, faster and faster, a driver who holds the line
      const c = start(flat(kind), undefined, Math.PI / 2, 40, 0);
      c.stability = false;
      let best = 0,
        roll = 0,
        i = 0;
      run(c, 60, () => {
        const r = Math.hypot(c.p[0], c.p[1]),
          want = c.time * 0.45 + 5,
          range = Math.min(c.data.lock, Math.atan((c.data.wheelbase * 9.6) / Math.max(c.speed ** 2, 1)) + 0.05);
        i = Math.max(-0.4, Math.min(0.4, i + (r - 40) * 0.0006));
        const vr = (c.v[0] * c.p[0] + c.v[1] * c.p[1]) / r;
        return { throttle: Math.max(0, Math.min(1, (want - c.speed) * 0.5)), steer: (0.067 + (r - 40) * 0.05 + vr * 0.08 + i) / range, analog: true };
      }, () => {
        const r = Math.hypot(c.p[0], c.p[1]);
        if (Math.abs(r - 40) < 1.5 && c.time > 5) {
          const a = c.speed ** 2 / r / 9.81;
          if (a > best) [best, roll] = [a, Math.asin(c.axes()[1][2]) * deg];
        }
        return r < 60;
      });
      say(`side grip on ${kind}, 40 m circle`, best, low, high, 'g');
      say('  body roll there, per g', Math.abs(roll / best), 3, 5.5, 'deg');
    }
    // lane change, keyboard, full lock both ways
    for (const v of [60, 100, 140]) {
      const c = start();
      run(c, 60, { throttle: 1 }, () => kmh(c) < v);
      let slip = 0,
        up = 0;
      run(c, 4, (t) => ({ throttle: 0.3, steer: t < 0.6 ? 1 : t < 1.4 ? -1 : 0 }), () => {
        const [f, l, u] = c.axes();
        slip = Math.max(slip, Math.abs(Math.atan2(c.v[0] * l[0] + c.v[1] * l[1], c.speed)) * deg);
        up = Math.max(up, Math.acos(u[2]) * deg);
      });
      say(`swerve with keys at ${v} km/h: most sideways`, slip, 0, 12, 'deg');
      say('  most lean', up, 0, 8, 'deg');
      say('  still turning 4 s later', Math.abs(c.w[2]), 0, 0.05, 'rad/s');
    }
  },
  same() {
    const drive = (fps) => {
      const kerb = (x) => ({ z: x > 30 && x < 34 ? 0.12 : 0, sx: 0, sy: 0, kind: x > 60 ? 'sett' : 'asphalt' }),
        c = start(kerb);
      let t = 0;
      for (let i = 0; i < 12 * fps; i++) {
        const k = Math.floor((i * 2) / fps + 1e-6) / 2; // keys change every half second
        c.update(1 / fps, { throttle: k < 7 ? 1 : 0, steer: k < 3 ? 0 : k < 4 ? 0.5 : k < 6 ? -0.6 : 0.2, brake: k > 9 ? 1 : 0 });
      }
      return c.p;
    };
    const [a, b, c] = [30, 144, 60].map(drive);
    say('30 against 144 pictures a second, 12 s drive', Math.hypot(a[0] - b[0], a[1] - b[1]) * 1000, 0, 60, 'mm');
    say('60 against 144', Math.hypot(c[0] - b[0], c[1] - b[1]) * 1000, 0, 60, 'mm');
  },
  kerb() {
    for (const [v, h] of [
      [0, 0.06],
      [0, 0.12],
      [5, 0.12],
      [15, 0.12],
      [40, 0.12],
    ]) {
      const c = start((x) => ({ z: x > (v ? 60 : 1.8) ? h : 0, sx: 0, sy: 0, kind: 'sett' }), undefined, 0, v ? 60 - 5 - v * v * 0.02 : 0);
      let most = 0,
        up = 0,
        slowest = 99;
      const x0 = v ? 60 : 1.8;
      run(c, 14, () => ({ throttle: c.speed * 3.6 < Math.max(v, 4) ? (v ? 0.5 : 1) : 0, gear: 'D' }), () => {
        up = Math.max(up, c.p[2] - 0.55);
        if (c.p[0] > x0 - 1.4 && c.p[0] < x0 + 2) slowest = Math.min(slowest, c.speed * 3.6);
        most = Math.max(most, c.wheels[0].load);
      });
      say(`kerb of ${h * 100} cm at ${v} km/h: car ends up on it`, c.p[2] - 0.55, h - 0.03, h + 0.03, 'm', `slowest ${slowest.toFixed(1)} km/h, front wheel ${(most / 1000).toFixed(1)} kN`);
      say('  highest the car goes above the kerb', up - h, -0.02, 0.09, 'm');
    }
    const c = start((x, y) => ({ z: y > 1.2 ? 0.12 : 0, sx: 0, sy: 0, kind: 'sett' }));
    run(c, 5, () => ({ throttle: c.speed < 5 ? 0.4 : 0, steer: c.time > 3 ? 0.12 : 0 }));
    let up = 0;
    run(c, 3, { steer: 0.25 }, () => void (up = Math.max(up, c.p[2] - 0.55)));
    say('drawn along a kerb at 18 km/h: jumps', up, -0.02, 0.2, 'm');
  },
  traffic() {
    const bus = (x, y, h) => [[-6, 1.28], [6, 1.28], [6, -1.28], [-6, -1.28]].map(([f, l]) => [x + Math.cos(h) * f - Math.sin(h) * l, y + Math.sin(h) * f + Math.cos(h) * l]).map(([ax, ay], i, c) => { const [bx, by] = c[(i + 1) % 4], l = Math.hypot(bx - ax, by - ay); return { ax, ay, bx, by, z0: -1, z1: 4, nx: (ay - by) / l, ny: (bx - ax) / l }; });
    for (const [what, at] of [['a standing bus', () => [70, 0, 0]], ['a bus across the lane', () => [90, 0, Math.PI / 2]], ['a bus at 15 km/h', (t) => [45 + (15 / 3.6) * t, 0, 0]], ['a bus beside the lane', () => [70, 2.75, 0]]]) {
      let now = [];
      const solid = () => now,
        c = createCar({ ground: flat(), solid, traffic: solid });
      c.place(0, 0, 0);
      let hit = 0, gap = 1e9;
      run(c, 20, (t) => { now = bus(...at(t)); return { throttle: c.speed < 50 / 3.6 ? 0.8 : 0.1 }; }, (t) => { hit = Math.max(hit, c.hit); gap = Math.min(gap, at(t)[0] - (at(t)[2] ? 1.28 : 6) - c.p[0] - 1.83); });
      say(`throttle held behind ${what}: knock`, hit, 0, 0, 'm/s', `closest ${gap.toFixed(1)} m, at the end ${kmh(c).toFixed(0)} km/h`);
      if (/beside/.test(what)) say('  and drives past it', c.p[0], 150, 400, 'm');
      else say('  keeps a distance', gap, 0.8, /15/.test(what) ? 8 : 4, 'm');
    }
  },
  async cutin() {
    // somebody drives in front of a coming tram or bus at the last moment and brakes on its line: it stops or hits the car, never one inside the other. VEHICLES: another folder with run.js and near.js
    const at = new URL(process.env.VEHICLES ? `file://${process.env.VEHICLES}/` : '../parts/vehicles/', import.meta.url),
      { traffic } = await import(new URL('run.js', at)),
      told = console.log('trams and buses from', at.pathname, process.env.VEHICLES ? '' : '(the repo; a package has its own: VEHICLES=<package>/parts/vehicles)'),
      near = readFileSync(new URL('near.js', at), 'utf8'),
      from = near.indexOf('export function walls('),
      walls = new Function(`return (${near.slice(from + 7, near.indexOf('\n}', from) + 2)})`)(),
      plan = JSON.parse(readFileSync(new URL('../parts/vehicles/traffic.json', import.meta.url))),
      { hypot, cos, sin, PI, abs, max, min, atan2 } = Math;
    for (const line of ['25', '736']) {
      let deepest = 0, hits = 0, still = 0, stuck = 0, hardest = 0, thrown = 0;
      for (const speed of [15, 20, 25, 30, 35, 40])
        for (const gap of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12]) {
          const run = traffic(plan),
            t = run.trams.find((o) => o.line === line),
            T = run.tracks[line];
          run.trams.splice(0, 99, t);
          let s = 200;
          for (; ; s += 5) {
            // a straight piece without a stop, at full speed
            const q = [0, 20, 40, 60].map((k) => T.at(s + k));
            if (abs(atan2(q[1][1] - q[0][1], q[1][0] - q[0][0]) - atan2(q[3][1] - q[2][1], q[3][0] - q[2][0])) < 0.01 && !T.stops.some((z) => z > s - 5 && z < s + 70) && T.most[s + 10] > 5) break;
          }
          Object.assign(t, { s, v: T.most[s], stands: 0, hold: 0, stop: max(0, T.stops.findIndex((q) => q > s)) });
          const body = () => {
              const p = T.at(t.s), a = T.at(t.s + 2), l = hypot(a[0] - p[0], a[1] - p[1]);
              return [p, [(a[0] - p[0]) / l, (a[1] - p[1]) / l], [-T.size.back, T.size.front, 1.28]];
            },
            solid = (x, y, r) => {
              const [p, u, b] = body(), f = (x - p[0]) * u[0] + (y - p[1]) * u[1], l = (y - p[1]) * u[0] - (x - p[0]) * u[1], inside = f > b[0] && f < b[1] && abs(l) < b[2];
              if (hypot(f, l) > 14 + r || (inside && r > 0.1)) return [];
              return walls(p, u, b, -1, 4, t.v).filter((o) => {
                const c = o.bx - o.ax, d = o.by - o.ay, k = max(0, min(1, ((x - o.ax) * c + (y - o.ay) * d) / (c * c + d * d)));
                return inside || hypot(x - o.ax - k * c, y - o.ay - k * d) <= r;
              });
            },
            car = createCar({ ground: () => ({ z: 0, sx: 0, sy: 0, kind: 'sett', rail: 0 }), solid, traffic: solid }),
            [, u] = body(), h = atan2(u[1], u[0]) + PI / 2, v = speed / 3.6, goal = T.at(t.s + T.size.front + gap + (t.v * 8) / v);
          // it is over the middle of the rails when the vehicle's nose would be `gap` metres off
          car.place(goal[0] - cos(h) * 8, goal[1] - sin(h) * 8, h);
          ((car.v[0] = cos(h) * v), (car.v[1] = sin(h) * v));
          for (const w of car.wheels) w.spin = v / car.data.roll;
          const inside = () => {
            const [q, w, b] = body(), H = car.heading();
            let m = 0;
            for (let a = -2.1; a <= 2.11; a += 0.3)
              for (const c of [-0.85, 0, 0.85]) {
                const x = car.p[0] + cos(H) * a - sin(H) * c, y = car.p[1] + sin(H) * a + cos(H) * c, f = (x - q[0]) * w[0] + (y - q[1]) * w[1], l = (y - q[1]) * w[0] - (x - q[0]) * w[1];
                m = max(m, min(f - b[0], b[1] - f, b[2] - abs(l)));
              }
            return m;
          };
          const go = (seconds, drive) => {
            for (let i = 0; i < 60 * seconds; i++) {
              const H = car.heading();
              run.step(1 / 60, [1.5, 0, -2].map((k) => [car.p[0] + k * cos(H), car.p[1] + k * sin(H), 0.95]));
              car.update(1 / 60, drive());
              deepest = max(deepest, inside());
              thrown = max(thrown, car.p[2] - 0.55);
              if (car.knock) (hardest = max(hardest, car.knock.v)), (car.knock = null, touched = true);
            }
          };
          let there = false, touched = false;
          go(12, () => ((there ||= hypot(car.p[0] - goal[0], car.p[1] - goal[1]) < 2.5), there ? { throttle: 0, brake: 1 } : { throttle: car.speed < v ? 1 : 0 }));
          hits += touched;
          if (t.v < 0.05) still++;
          const [x, y] = car.p;
          go(6, () => ({ throttle: 0.5 }));
          if (hypot(car.p[0] - x, car.p[1] - y) < 4) go(6, () => ({ throttle: 0.5, gear: 'R' }));
          if (hypot(car.p[0] - x, car.p[1] - y) < 4) stuck++;
        }
      say(`car cuts in before line ${line}, 66 times: deepest inside it`, deepest, 0, 0.25, 'm');
      say('  hit', hits, 3, 40, '', `at up to ${(hardest * 3.6).toFixed(0)} km/h; it stood after ${still}`);
      say('  thrown up', thrown, -0.05, 0.15, 'm');
      say('  could not drive away afterwards', stuck, 0, 0);
    }
  },
  crash() {
    const wall = (ax, ay, bx, by) => {
        const n = Math.hypot(bx - ax, by - ay);
        return { ax, ay, bx, by, nx: -(by - ay) / n, ny: (bx - ax) / n, z0: -1, z1: 9 };
      },
      all = [wall(50, 100, 50, -100)]; // free side: x below 50? the normal decides
    all[0].nx = -1;
    all[0].ny = 0;
    for (const [v, angle] of [
      [50, 0],
      [100, 0],
      [60, 60],
      [60, 80],
      [90, 70],
    ]) {
      const c = start(flat(), () => all, angle / deg, angle ? 46.5 - 6 * Math.cos(angle / deg) : 0, 0); // close, or the car bends away before it
      c.v = [Math.cos(angle / deg) * v / 3.6, Math.sin(angle / deg) * v / 3.6, 0];
      c.holding = false;
      for (const w of c.wheels) w.spin = v / 3.6 / 0.309;
      c.gear = 4;
      let up = 0,
        through = 0,
        back = 0,
        hit = false,
        most = 0;
      run(c, 5, { throttle: 0.5 }, () => {
        up = Math.max(up, c.p[2] - 0.55);
        hit ||= c.hit > 0;
        if (hit) back = Math.min(back, c.v[0]);
        const f = c.axes()[0];
        through = Math.max(through, c.p[0] + f[0] * 1.93 - 50);
        most = Math.max(most, Math.abs(c.w[2]));
      });
      say(`wall at ${v} km/h, ${90 - angle} deg to it: through it`, through, -0.6, 0.1, 'm', `speed left ${kmh(c).toFixed(0)}, turns ${most.toFixed(1)} rad/s`);
      say('  touched it', +hit, 1, 1);
      say('  thrown up', up, -0.02, 0.12, 'm');
      say('  thrown back', -back * 3.6, 0, 10, 'km/h');
      if (!angle) {
        const x = c.p[0];
        run(c, 4, { throttle: 0.5, gear: 'R' });
        say('  drives away backwards', x - c.p[0], 3, 30, 'm');
      }
    }
    {
      // the throttle held against a wall: steady revs, and the knock is reported for the dents
      const c = start(flat('sett'), () => all, 0, 44, 0),
        revs = [];
      run(c, 8, { throttle: 1, keys: true }, (t) => void (t > 4 && revs.push(c.rpm)));
      say('throttle held against a wall: revs swing by', Math.max(...revs) - Math.min(...revs), 0, 60, 'rpm', `at ${revs[0].toFixed(0)}`);
      say('  knock reported, pushes back', c.knock ? c.knock.nx : 0, -1.01, -0.9, '', `${c.knock?.v.toFixed(1)} m/s`);
      say('  a flat wall marks the whole front', c.knock?.wide ?? 0, 0.8, 1, 'm to each side');
    }
    {
      // the dents of a straight hit at 37 km/h: the nose folds, the front plate goes with it in one piece, the rear one (same mesh) stays
      const root = new THREE.Group(),
        skin = new THREE.Mesh(new THREE.BoxGeometry(4.36, 1.2, 1.83, 60, 16, 24)),
        front = new THREE.PlaneGeometry(0.52, 0.11).rotateY(Math.PI / 2),
        rear = front.clone().translate(-4.37, 0, 0),
        both = new THREE.BufferGeometry(),
        plates = new THREE.Mesh(both, new THREE.MeshBasicMaterial({ name: 'megane_plate' }));
      for (const k of ['position', 'normal']) both.setAttribute(k, new THREE.Float32BufferAttribute([...front.attributes[k].array, ...rear.attributes[k].array], 3));
      skin.position.y = 0.8;
      plates.position.set(2.185, 0.5, 0);
      root.add(skin, plates);
      root.updateMatrixWorld(true);
      const old = [skin.geometry, both];
      dent(root, { v: 10.5, x: 2.18, y: 0, nx: -1, ny: 0, wide: 0.91 }, 0);
      const back = (m, was) => Array.from({ length: was.attributes.position.count }, (_, i) => was.attributes.position.getX(i) - m.geometry.attributes.position.getX(i)),
        p = back(plates, both);
      const rubbed = (far) => Math.max(...Array.from({ length: old[0].attributes.position.count }, (_, i) => (2.18 - old[0].attributes.position.getX(i) > far ? skin.geometry.attributes.scuff.getX(i) : 0)));
      say('paint scraped at the nose', rubbed(-1), 0.5, 1, '');
      say('  and 25 cm behind it, on the folded bonnet', rubbed(0.25), 0, 0.001, '');
      say('dents at 37 km/h: nose pushed in', Math.max(...back(skin, old[0])), 0.15, 0.35, 'm');
      say('  front plate goes along', Math.min(...p.slice(0, 4)), 0.1, 0.35, 'm');
      say('  and stays flat', Math.max(...p.slice(0, 4)) - Math.min(...p.slice(0, 4)), 0, 0.001, 'm');
      say('  rear plate stays', Math.max(...p.slice(4).map(Math.abs)), 0, 0.001, 'm');
      mend(root);
      say('  mended', Number(skin.geometry === old[0] && plates.geometry === both), 1, 1);
    }
    {
      // the side against a house at 65 km/h, five times: the wheels stand 1 cm inside the skin and hold it up. A post between them goes in deep
      const make = () => {
          const root = new THREE.Group(),
            skin = new THREE.Mesh(new THREE.BoxGeometry(4.36, 1.2, 1.8, 60, 16, 24));
          skin.position.y = 0.8;
          root.add(skin);
          for (const [n, x, z] of [['fl', 1.33, -0.78], ['fr', 1.33, 0.78], ['rl', -1.34, -0.78], ['rr', -1.34, 0.78]]) {
            const w = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.62, 0.22));
            (w.name = 'wheel_' + n), w.position.set(x, 0.31, z), root.add(w);
          }
          // the real file's nose does not lie along its own x: what counts is the heading
          const turned = new THREE.Group();
          turned.add(...root.children);
          turned.rotation.y = -1.2;
          root.rotation.y = 1.2;
          root.add(turned);
          root.updateMatrixWorld(true);
          return [root, skin, skin.geometry];
        },
        // how far the right side (three.js +z) went in, over the stretch a to b
        gone = ([, m, was], a, b) => Math.max(...Array.from({ length: was.attributes.position.count }, (_, i) => { const x = was.attributes.position.getX(i), z = was.attributes.position.getZ(i); return x >= a && x <= b && z > 0.89 ? z - m.geometry.attributes.position.getZ(i) : 0; })),
        wall = make(), post = make(), corner = make();
      for (let i = 0; i < 5; i++) dent(wall[0], { v: 12, x: 0, y: -0.9, nx: 0, ny: 1, wide: 2 }, 0);
      say('side against a house, five times: skin behind the tyres', gone(wall, -2.2, 2.2), 0.01, 0.05, 'm');
      dent(post[0], { v: 12, x: 0, y: -0.9, nx: 0, ny: 1, wide: 0.1 }, 0);
      say('  a post between the wheels goes in', gone(post, -0.4, 0.4), 0.15, 0.35, 'm');
      say('  but not at the wheels', Math.max(gone(post, -2.2, -1), gone(post, 1, 2.2)), 0, 0.05, 'm');
      dent(corner[0], { v: 12, x: -2, y: -0.9, nx: 0, ny: 1, wide: 0.3 }, 0);
      say('  nor the corner behind the rear wheel', gone(corner, -2.2, -1), 0.01, 0.05, 'm');
    }
    const pole = [{ x: 30, y: 0.5, r: 0.1, z0: 0, z1: 5 }],
      c = start(flat(), () => pole);
    run(c, 8, { throttle: 0.6 });
    say('pole: speed after', Math.abs(kmh(c)), 0, 3, 'km/h', `x ${c.p[0].toFixed(1)}, turned ${(c.heading() * deg).toFixed(0)} deg`);
    const other = { x: 30, y: 0.6, h: 0.3, l: 2.1, w: 0.9, m: 1200, vx: 0, vy: 0, vh: 0, z0: 0, z1: 1.4 },
      d = start(flat(), () => [other]);
    let up = 0;
    run(d, 8, () => ({ throttle: d.p[0] < 26 ? 1 : 0, brake: d.p[0] > 27.5 ? 1 : 0 }), () => void (up = Math.max(up, d.p[2] - 0.55)));
    say('parked car: pushed', Math.hypot(other.x - 30, other.y - 0.6), 2, 7, 'm', `own speed ${kmh(d).toFixed(0)}`);
    say('  thrown up', up, -0.02, 0.05, 'm');
  },
  bank() {
    // ground too steep to drive on, and a terrace without a railing: nothing may turn the car over
    for (const [name, S, high] of [
      ['36 deg bank', 0.72, 0.7],
      ['50 deg bank', 1.2, 1.5],
      ['drop of 4 m', -3, -4],
    ])
      for (const side of [0, 1]) {
        let tilt = 0,
          up = 0;
        for (const v of [10, 20, 26, 40, 60]) {
          const g = (x, y) => {
              const d = side && y < 0.3 ? 0 : Math.max(0, x);
              return d > 0 ? (d < high / S ? { z: d * S, sx: S, sy: 0, kind: 'calcada' } : { z: high, sx: 0, sy: 0, kind: 'calcada' }) : { z: 0, sx: 0, sy: 0, kind: 'sett' };
            },
            c = start(g, undefined, 0, -8, 0);
          roll(c, v);
          run(c, 5, () => ({ throttle: kmh(c) < v ? 0.5 : 0 }), () => {
            tilt = Math.max(tilt, Math.acos(Math.max(-1, Math.min(1, c.axes()[2][2]))) * deg);
            up = Math.max(up, Math.abs(c.p[2] - 0.55));
          });
        }
        say(`${name}, ${side ? 'left wheels' : 'straight on'}, 10 to 60 km/h: tilt`, tilt, 0, 15, 'deg');
        say('  up or down', up, 0, 0.35, 'm');
      }
    // but folds, kerbs and cracks of the simple city must not stop it
    const line = (f) => (x) => ({ z: f(x), sx: (f(x + 0.01) - f(x - 0.01)) / 0.02, sy: 0, kind: 'sett' }),
      climb = (x, w, s) => Math.max(0, Math.min(w, x) * s);
    for (const [name, f] of [
      ['step of 14 cm', (x) => climb(x, 0.1, 1.4)],
      ['step of 20 cm, slope 0.6', (x) => climb(x, 0.333, 0.6)],
      ['crack 80 cm wide, 56 cm deep', (x) => -Math.max(0, Math.min(x, 0.8 - x)) * 1.4],
      ['hole 2 m wide, 60 cm deep', (x) => -Math.min(0.6, Math.max(0, Math.min(x, 2 - x)) * 1.4)],
      ['fold 60 cm wide, 18 cm high', (x) => Math.max(0, Math.min(x, 0.6 - x)) * 0.6],
      ['street that starts to climb 30 %', (x) => climb(x, 99, 0.3)],
    ]) {
      const c = start(line(f), undefined, 0, -8, 0);
      let hit = 0,
        tilt = 0;
      roll(c, 40);
      run(c, 2, { throttle: 0.4 }, () => {
        hit = Math.max(hit, c.hit);
        tilt = Math.max(tilt, Math.acos(Math.min(1, c.axes()[2][2])) * deg);
      });
      say(`${name}: passed at`, kmh(c), 25, 60, 'km/h', `tilt ${tilt.toFixed(0)}`);
      say('  knock', hit, 0, 0.5, 'm/s');
    }
    const c = start(flat('sett', 0.32));
    run(c, 6, { throttle: 1 });
    say('steepest real street, 32 %: still climbs, after 6 s', kmh(c), 15, 60, 'km/h');
  },
  wheel() {
    for (const v of [0, 7, 30, 60]) {
      const c = start();
      roll(c, v);
      c.steer = 0.2;
      say(`${v} km/h, 11 deg left, press right: straight after`, run(c, 5, { steer: -1 }, () => c.steer > 0), 0.1, 0.6, 's');
    }
    const c = start();
    roll(c, 30);
    c.steer = 0.2;
    say('30 km/h, let go: nearly straight after', run(c, 5, {}, () => c.steer > 0.02), 0.1, 1, 's');
    const b = start();
    run(b, 2.5, { throttle: 0.5, gear: 'R', steer: 1 });
    say('reversing with the wheel to the left: nose turns', b.heading() * deg, -170, -20, 'deg');
    for (const [stable, low, high] of [
      [true, 20, 120],
      [false, 100, 260],
    ]) {
      const h = start();
      roll(h, 60);
      h.stability = stable;
      let a = 0,
        most = 0,
        last = 0;
      run(h, 5, (t) => ({ steer: t < 1.2 ? 1 : 0, handbrake: t > 0.3 && t < 1.8 }), () => {
        const n = h.heading();
        a += Math.atan2(Math.sin(n - last), Math.cos(n - last));
        last = n;
        most = Math.max(most, Math.abs(a) * deg);
      });
      say(`handbrake turn from 60 km/h, stability ${stable ? 'on' : 'off'}`, most, low, high, 'deg');
    }
  },
  gears() {
    for (const kind of ['sett', 'calcada']) {
      const c = start(flat(kind));
      let over = 0;
      run(c, 8, { throttle: 1 }, () => void (over += Math.max(...[0, 1].map((i) => c.wheels[i].spin * 0.309 - c.speed)) > 2.5 ? 1 / 60 : 0));
      say(`full throttle on ${kind}: wheels spin more than 2.5 m/s`, over, 0, 0.15, 's');
    }
    for (const v of [48, 70]) {
      const c = start();
      run(c, 30, () => ({ throttle: Math.min(0.4, Math.max(0, 0.12 + (v / 3.6 - c.speed) * 0.3)) }));
      const g = c.gear;
      run(c, 0.7, { throttle: 1 });
      say(`${v} km/h in gear ${g}, throttle down: gears changed back`, g - c.gear, 1, 4);
    }
    // a driver with keys: W below the wished speed, off above it, as input.js turns the key into a pedal
    for (const v of [30, 50, 80, 100]) {
      const c = start();
      let gas = 0,
        key = true,
        revs = 0,
        presses = 0,
        changes = 0,
        g = 0;
      run(c, 70, (t) => {
        const was = key;
        if (kmh(c) < v - 2) key = true;
        if (kmh(c) > v + 2) key = false;
        if (t > 30) {
          if (key && !was) presses++;
          if (g !== c.gear) changes++;
          revs += c.rpm / 2400;
        }
        g = c.gear;
        gas = key ? Math.min(1, gas + 2.4 / 60) : Math.max(0, gas - 6 / 60);
        return { throttle: gas, keys: true };
      });
      say(`W on and off round ${v} km/h: gear changes in 40 s`, changes, 0, 2.2 * presses, '', `${presses} presses`);
      say('  revs on average', revs, 1400, 3000);
    }
    const lift = start();
    while (kmh(lift) < 50) lift.update(1 / 60, { throttle: 1 });
    run(lift, 1.6, {});
    say('full throttle to 50, let go: gear after 1.6 s', lift.gear, 4, 6);
    const twice = start();
    roll(twice, 90);
    twice.gear = 6;
    run(twice, 1, (t) => ({ throttle: 0.2, shift: t < 0.05 || (t > 0.15 && t < 0.2) ? -1 : 0 }));
    say('Z twice within 0.15 s: gears down', 6 - twice.gear, 2, 2);
    const c = start(flat('sett', -0.1));
    roll(c, 40);
    run(c, 20, {});
    say('10 % downhill without pedals from 40 km/h, after 20 s', kmh(c), 35, 70, 'km/h', `gear ${c.gear}`);
  },
  others() {
    const car = (x, y = 0, h = 0) => ({ x, y, h, l: 2.1, w: 0.9, m: 1200, vx: 0, vy: 0, vh: 0, z0: 0, z1: 1.4 }),
      wall = { ax: 20, ay: 50, bx: 20, by: -50, nx: -1, ny: 0, z0: -1, z1: 9 };
    for (const v of [30, 100]) {
      const o = car(15, 0.2, 0.1),
        c = start(flat(), () => [o, wall]);
      roll(c, v);
      let past = -9,
        up = 0;
      run(c, 6, { throttle: 0.6 }, () => {
        past = Math.max(past, o.x + Math.abs(Math.cos(o.h)) * 2.1 - 20);
        up = Math.max(up, c.p[2] - 0.55);
      });
      say(`parked car pushed into a wall at ${v} km/h: through it`, past, -4, 0.2, 'm');
      say('  thrown up', up, -0.02, 0.05, 'm');
    }
    const row = [car(10), car(14.4), car(18.8)],
      c = start(flat(), () => row);
    roll(c, 60);
    run(c, 6, {});
    say('row of three parked cars hit at 60: least gap', Math.min(row[1].x - row[0].x, row[2].x - row[1].x) - 4.2, -0.05, 1, 'm');
    const long = { ax: 500, ay: 1.05, bx: -500, by: 1.05, nx: 0, ny: -1, z0: -1, z1: 9 },
      d = start(flat(), () => [long]);
    run(d, 4, { throttle: 0.4, steer: 1 });
    say('along a wall, steering into it, 40 % throttle: moves', d.p[0], 3, 40, 'm');
    // a house, hit from everywhere
    const P = [[10, -5], [22, -5], [22, 5], [10, 5]],
      N = [[0, -1], [1, 0], [0, 1], [-1, 0]],
      house = P.map(([ax, ay], i) => ({ ax, ay, bx: P[(i + 1) % 4][0], by: P[(i + 1) % 4][1], nx: N[i][0], ny: N[i][1], z0: -1, z1: 9, ca: N[(i + 3) % 4], cb: N[(i + 1) % 4] }));
    let seed = 1,
      deep = 0,
      high = 0;
    const any = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    for (let n = 0; n < 60; n++) {
      const h = any() * 2 * Math.PI,
        e = start(flat(), () => house, h, 16 + (any() - 0.5) * 12 - Math.cos(h) * 20, (any() - 0.5) * 10 - Math.sin(h) * 20);
      roll(e, 10 + any() * 100);
      run(e, 4, { throttle: 0.5, steer: any() * 2 - 1 }, () => {
        const [f, l] = e.axes();
        high = Math.max(high, e.p[2] - 0.55);
        for (const [a, b] of [[1.9, 0.5], [1.9, -0.5], [-2.3, 0.6], [-2.3, -0.6]]) {
          const x = e.p[0] + f[0] * a + l[0] * b,
            y = e.p[1] + f[1] * a + l[1] * b;
          deep = Math.max(deep, Math.min(x - 10, 22 - x, y + 5, 5 - y));
        }
      });
    }
    say('60 crashes into a house from all sides: deepest', deep, -1, 0.25, 'm');
    say('  highest', high, -0.02, 0.1, 'm');
  },
  ride() {
    // the body on its springs, against figures of a usual hatchback; ranges: NOTES.md, "The ride"
    SURFACES.even = { ...SURFACES.asphalt, small: [0, 1], long: [0, 1] };
    const rms = (a) => {
        const m = a.reduce((x, y) => x + y, 0) / a.length;
        return Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length);
      },
      swing = (kick, read) => {
        // turning points after a push: time and size
        const c = start(flat('even'));
        run(c, 1, {}, null, 480);
        const z = read(c),
          s = [];
        kick(c);
        run(c, 1.5, {}, () => void s.push(read(c) - z), 480);
        return s.flatMap((v, i) => (i && i < s.length - 1 && (v - s[i - 1]) * (s[i + 1] - v) <= 0 ? [[i / 480, v]] : [])).slice(0, 3);
      },
      own = ([a, , b]) => {
        const d = Math.log(a[1] / b[1]) / 2 / Math.PI, // a whole swing between them
          damping = d / Math.hypot(1, d);
        return [1 / (b[0] - a[0]) / Math.sqrt(1 - damping ** 2), damping];
      },
      [bounce, damping] = own(swing((c) => (c.v[2] = 0.2), (c) => c.p[2]));
    say('body bounce on its own', bounce, 1.2, 1.5, 'Hz');
    say('  damping, share of critical', damping, 0.25, 0.4);
    for (const i of [0, 2]) {
      const [a, b] = swing((c) => (c.wheels[i].ds = c.wheels[i + 1].ds = 1), (c) => c.wheels[i].s);
      say(`wheel hop ${i ? 'behind' : 'in front'}`, 0.5 / (b[0] - a[0]), 10, 14, 'Hz');
    }
    const nose = (input, v) => {
      const c = start(flat('even'));
      if (v) roll(c, v);
      let a = 0,
        g = 0;
      run(c, 1.5, input, (t) => void (t > 0.8 && ((a += Math.asin(c.axes()[0][2]) * deg), (g += c.accel[0]))));
      return a / g;
    };
    say('nose down when braking, per g', nose({ brake: 0.35 }, 100), 2, 3, 'deg');
    say('nose up when pulling away, per g', nose({ throttle: 0.5 }), 2, 3.5, 'deg');
    const shake = (kind, v) => {
      const c = start(flat(kind)),
        a = [],
        tilt = [];
      roll(c, v);
      let was = 0,
        neck = 0;
      run(c, 12, () => ({ throttle: Math.max(0, Math.min(1, 0.1 + (v / 3.6 - c.speed) * 0.5)) }), (t) => {
        const p = Math.asin(c.axes()[0][2]) * deg;
        neck += (p - neck) * (1 - Math.exp(-7 / 480)); // as eye.pitch in film() of drive.js
        if (t > 2) (a.push((c.v[2] - was) * 480), tilt.push(neck));
        was = c.v[2];
      }, 480);
      return [rms(a), rms(tilt), Math.max(...a.map(Math.abs))];
    };
    for (const [kind, v, low, high] of [
      ['asphalt', 30, 0.05, 0.2],
      ['asphalt', 50, 0.1, 0.3],
      ['calcada', 30, 0.2, 0.45],
      ['calcada', 50, 0.3, 0.6],
      ['sett', 30, 0.3, 0.6],
      ['sett', 50, 0.4, 0.63],
    ]) {
      const [up, tilt, most] = shake(kind, v);
      say(`shake on ${kind} at ${v} km/h (RMS, up and down)`, up, low, high, 'm/s2', `(${low} to ${high}), most ${most.toFixed(1)}`);
      say('  picture from the seat tilts (RMS)', tilt, 0, 0.25, 'deg');
    }
    // tram rails 1.1 m apart on an even road, so that only they count
    const over = (angle, v) => {
      const a = angle / deg,
        c = start((x, y) => ({ z: 0, sx: 0, sy: 0, kind: 'even', rail: Math.max(0, 1 - Math.abs(Math.abs(y) - 0.55) / 0.13) }), undefined, a, angle ? -6 * Math.cos(a) : 0, angle ? -6 * Math.sin(a) - 0.6 : -0.25);
      roll(c, v);
      let was = [0, 0],
        up = 0,
        aside = 0,
        thump = 0;
      run(c, 3, () => ({ throttle: Math.max(0, 0.1 + (v / 3.6 - c.speed) * 0.5) }), (t) => {
        const l = c.axes()[1],
          side = c.v[0] * l[0] + c.v[1] * l[1] + 0;
        if (t > 0.3) ((up = Math.max(up, Math.abs(c.v[2] - was[0]) * 480)), (aside = Math.max(aside, Math.abs(side - was[1]) * 480)));
        was = [c.v[2], side];
        thump = Math.max(thump, c.thump);
      }, 480);
      return [up, aside, thump, Math.abs(Math.sin(c.heading() - a)) * deg];
    };
    const straight = over(90, 30),
      slant = over(15, 30),
      along = over(0, 30);
    say('straight over tram rails at 30 km/h: jolt', straight[0], 0.5, 2, 'm/s2');
    say('  thump for the ear', straight[2], 0.1, 0.4);
    say('slanting over them, 15 deg: tug to the side', slant[1], 0.3, 1.5, 'm/s2');
    say('  turns the car by', slant[3], 0, 0.5, 'deg');
    say('along a rail for 3 s: turns the car by', along[3], 0, 1.5, 'deg');
    const kerb = (h) => {
      const c = start((x) => ({ z: x > 8 ? h : 0, sx: 0, sy: 0, kind: 'sett' }));
      roll(c, 20);
      let most = 0,
        when = 0;
      run(c, 3, { throttle: 0.2 }, (t) => {
        if (c.thump > 0.05 && !when) when = c.p[0] + c.wheels[0].x;
        most = Math.max(most, c.thump);
      }, 480);
      return [most, when];
    };
    const [low, high] = [kerb(0.06), kerb(0.12)];
    say('kerb of 6 cm at 20 km/h: thump', low[0], 0.15, 0.6);
    say('kerb of 12 cm: thump', high[0], 0.6, 1);
    say('  front wheels then stand this far from the kerb', high[1] - 8, -0.32, 0, 'm');
    const calm = start(flat('sett'));
    roll(calm, 50);
    run(calm, 10, { throttle: 0.3 });
    say('no thump on setts alone, 10 s', calm.thump, 0, 0.03);
  },
  knocks() {
    // everything a street has to run into, fast and slow, forward and back. The car stops or glances off, and always gets away again
    const post = (x, y, r = 0.1) => ({ x, y, r, z0: -1, z1: 3 }),
      wall = (ax, ay, bx, by) => {
        // free side: where the car starts
        const n = Math.hypot(bx - ax, by - ay),
          k = (by - ay) * ax - (bx - ax) * ay > 0 ? 1 : -1;
        return { ax, ay, bx, by, nx: (-k * (by - ay)) / n, ny: (k * (bx - ax)) / n, z0: -1, z1: 9 };
      },
      parked = (x, y, h = 0) => ({ x, y, h, l: 2.1, w: 0.9, m: 1200, vx: 0, vy: 0, vh: 0, z0: 0, z1: 1.4 }),
      back = (o) => (o.nx === undefined ? { ...o, x: -o.x } : { ...o, ax: -o.ax, bx: -o.bx, nx: -o.nx }),
      corners = (c) => {
        const [f, l] = c.axes();
        return [[1.9, 0.55], [1.9, -0.55], [-2.4, 0.68], [-2.4, -0.68]].map(([a, b]) => [c.p[0] + f[0] * a + l[0] * b, c.p[1] + f[1] * a + l[1] * b]);
      };
    for (const [name, make] of Object.entries({
      'post in the middle': () => [post(8, 0)],
      'post at the edge': () => [post(8, 0.88)],
      'lamp, a little to the side': () => [post(8, 0.3, 0.25)],
      'between two posts, too narrow': () => [post(8, 0.9), post(8, -0.9)],
      'between two posts, one further on': () => [post(8, 0.93), post(8.6, -0.93)],
      'wall ahead': () => [wall(8, -50, 8, 50)],
      'wall at 20 degrees': () => [wall(30, -8, -2, 4)],
      'blind alley 2.6 m wide': () => [wall(8, -1.3, 8, 1.3), wall(8, 1.3, -50, 1.3), wall(-50, -1.3, 8, -1.3)],
      'walls that close in': () => [wall(12, 0, -20, 8), wall(-20, -8, 12, 0)],
      'parked car': () => [parked(8, 0.5)],
      'parked car before a wall': () => [parked(8, 0.3), wall(12, -50, 12, 50)],
    })) {
      let grown = 0,
        up = 0,
        deep = -9,
        spin = 0,
        away = 99,
        touched = 99;
      for (const v of [10, 30, 50, 90, -10, -20])
        for (const steer of [0, 0.5]) {
          const list = v > 0 ? make() : make().map(back),
            c = start(flat(), () => list),
            energy = () => (c.data.mass * (c.v[0] ** 2 + c.v[1] ** 2 + c.v[2] ** 2) + 2150 * c.w[2] ** 2 + c.wheels.reduce((a, w) => a + 1.1 * w.spin ** 2, 0) + list.reduce((a, o) => a + (o.l ? o.m * (o.vx ** 2 + o.vy ** 2 + ((o.l ** 2 + o.w ** 2) / 3) * o.vh ** 2) : 0), 0)) / 2000;
          run(c, 0.5, { gear: 'N', brake: 1 }); // out of gear, or the engine adds its own
          roll(c, v);
          c.gear = 0;
          let hit = 0,
            last = energy();
          run(c, 4, (t) => ({ gear: 'N', steer: t > 0.3 ? steer : 0 }), () => {
            const e = energy();
            grown = Math.max(grown, e - last);
            last = e;
            hit = Math.max(hit, c.hit);
            up = Math.max(up, Math.abs(c.p[2] - 0.55));
            spin = Math.max(spin, Math.abs(c.w[2]));
            for (const o of list)
              if (o.nx !== undefined) {
                for (const [x, y] of corners(c)) {
                  const t = ((x - o.ax) * (o.bx - o.ax) + (y - o.ay) * (o.by - o.ay)) / ((o.bx - o.ax) ** 2 + (o.by - o.ay) ** 2);
                  if (t > 0 && t < 1) deep = Math.max(deep, -((x - o.ax) * o.nx + (y - o.ay) * o.ny));
                }
              } else if (o.r) {
                const [f, l] = c.axes(),
                  a = (o.x - c.p[0]) * f[0] + (o.y - c.p[1]) * f[1],
                  b = Math.abs((o.x - c.p[0]) * l[0] + (o.y - c.p[1]) * l[1]);
                deep = Math.max(deep, Math.min(1.94 - a, a + 2.42, 0.915 - b, (0.365 * (1.94 - a) + 0.28 * (0.55 - b)) / 0.46, (0.235 * (a + 2.42) + 0.2 * (0.68 - b)) / 0.309) + o.r); // the car's corners are cut
              }
          }, 480);
          if (!steer) touched = Math.min(touched, hit);
          // and now away: the other way first, then forward
          const pose = [[...c.p], [...c.q]],
            ways = [];
          for (const g of v < 0 ? ['D', 'R'] : ['R', 'D']) {
            ((c.p = [...pose[0]]), (c.q = [...pose[1]]));
            ((c.v = [0, 0, 0]), (c.w = [0, 0, 0]));
            run(c, 4, () => ({ gear: g, throttle: c.select === g ? 0.5 : 0, brake: c.select === g ? 0 : 1 }));
            ways.push(Math.hypot(c.p[0] - pose[0][0], c.p[1] - pose[0][1]));
          }
          away = Math.min(away, Math.max(...ways));
        }
      say(`${name}, 10 to 90 km/h and in reverse: gets away again`, away, 3, 60, 'm', `softest touch ${touched.toFixed(1)} m/s`);
      say('  energy grows from one step to the next by at most', grown, 0, 0.1, 'kJ');
      say('  up or down', up, 0, 0.12, 'm');
      say('  goes into it', deep, -9, 0.1, 'm');
      say('  turns at most', spin, 0, 6, 'rad/s');
    }
    let up = 0,
      tilt = 0,
      slow = 99;
    for (const v of [10, 30, 50, 90, -10, -20])
      for (const angle of [90, 30, 15]) {
        const a = (90 - angle) / deg,
          c = start((x) => ({ z: x > 0 ? 0.14 : 0, sx: 0, sy: 0, kind: 'sett' }), undefined, a + (v < 0 ? Math.PI : 0), -6 * Math.cos(a) - 1, 0);
        roll(c, v);
        if (v < 0) ((c.gear = -1), (c.select = 'R'));
        run(c, 3, () => ({ gear: v < 0 ? 'R' : 'D', throttle: Math.max(0, Math.min(0.5, (Math.abs(v) / 3.6 - Math.abs(c.speed)) * 0.5)) }), () => {
          up = Math.max(up, c.p[2] - 0.55 - 0.14);
          tilt = Math.max(tilt, Math.acos(c.axes()[2][2]) * deg);
        });
        slow = Math.min(slow, c.speed / (v / 3.6));
      }
    say('kerb of 14 cm, 10 to 90 km/h, 90 to 15 degrees: jumps', up, -0.02, 0.12, 'm');
    say('  leans', tilt, 0, 12, 'deg');
    say('  goes on with this share of its speed', slow, 0.7, 1.1);
  },
  back() {
    // the R key in a made-up town: a street 7 m wide along x between kerbs and houses, a paved square with a statue in the south, a courtyard in the north, a river further south
    const wall = (ax, ay, bx, by) => {
        const n = Math.hypot(bx - ax, by - ay);
        return { ax, ay, bx, by, nx: (ay - by) / n, ny: (bx - ax) / n, z0: 0, z1: 9 };
      },
      things = [wall(200, 6, -200, 6), wall(-200, -45, -60, -6), { x: 0, y: -25, r: 2, z0: 0, z1: 9 }, { x: 30, y: 1, r: 0.1, z0: 0, z1: 1 }],
      world = {
        ground: (x, y, top = Infinity) => (y < -80 || top < 0 ? null : Math.abs(y) < 3.5 ? { z: 0, sx: 0, sy: 0, kind: 'asphalt' } : { z: 0.12, sx: 0, sy: 0, kind: y > 0 ? 'loose' : 'calcada' }),
        solid: (x, y, r) => things.filter((o) => o.nx !== undefined || Math.hypot(o.x - x, o.y - y) < r + 4),
      },
      test = (name, x, y, spoil, from = [-20, -1.5, 0.05]) => {
        const c = createCar(world),
          way = wayBack(world);
        c.place(...from);
        way.start(...from, c.p[2]);
        run(c, 3, { throttle: 0.3 }, () => way.mark(c));
        c.p = [x, y, 0.7];
        spoil?.(c);
        way.back(c);
        run(c, 1, {});
        const [px, py] = c.p,
          on = c.wheels.filter((w) => w.kind === 'asphalt' && w.load > 800).length;
        say(`R ${name}: wheels on the road`, on, 4, 4, '', `at ${px.toFixed(0)}, ${py.toFixed(1)}`);
        say('  off the direction of the street', Math.abs(Math.sin(c.heading())) * deg, 0, 8, 'deg');
        say('  upright, no knock', c.axes()[2][2] - c.hit, 0.99, 1);
        const p = [...c.p];
        run(c, 3, { throttle: 0.4 });
        say('  drives on', Math.hypot(c.p[0] - p[0], c.p[1] - p[1]), 5, 40, 'm');
      };
    test('on its roof', 5, 0, (c) => (c.q = [1, 0, 0, 0]));
    test('in the river', 0, -90);
    test('below the ground', 5, 0, (c) => (c.p[2] = -3));
    test('beside the statue on the square', 0, -22);
    test('having started on the square', 0, -30, null, [0, -30, 1.5]);
    test('in a courtyard, having started there', 0, 25, null, [0, 25, 0.8]);
  },
  async keys() {
    // input.js without a page
    const on = {},
      did = [];
    globalThis.addEventListener = (t, f) => (on[t] = f);
    Object.defineProperty(globalThis, 'navigator', { value: { getGamepads: () => pads }, configurable: true });
    let pads = [];
    const { driverInput } = await import('./input.js'),
      input = driverInput(Object.fromEntries(['camera', 'leave', 'lights', 'stability', 'rescue'].map((k) => [k, () => did.push(k)]))),
      key = (type, code, more) => {
        let kept = false;
        on[type]({ type, code, preventDefault() {}, stopImmediatePropagation: () => (kept = true), ...more });
        return kept;
      },
      read = (s = 0.5) => input.read(s, 5, 'D');
    say('on foot the keys stay with the page', Number(key('keydown', 'KeyW')), 0, 0);
    input.active = true;
    key('keydown', 'KeyW');
    say('W: throttle', read().throttle, 1, 1);
    key('keyup', 'KeyW', { altKey: true });
    say('W let go while Alt is down: throttle', read().throttle, 0, 0);
    key('keydown', 'KeyW');
    read();
    key('keyup', 'KeyW');
    say('W just let go: the falling throttle is still a key', Number(read(0.02).keys), 1, 1);
    read();
    say('M and F do not reach the page', Number(key('keydown', 'KeyM') && key('keydown', 'KeyF')), 1, 1);
    say('Cmd+R does', Number(key('keydown', 'KeyR', { metaKey: true })), 0, 0);
    key('keydown', 'KeyD');
    on.blur();
    say('window loses focus: steering', read().steer, 0, 0);
    const button = Array.from({ length: 17 }, () => ({ value: 0 }));
    pads = [{ connected: true, mapping: 'standard', axes: [-1, 0, 0, 0], buttons: button }];
    button[7].value = 0.5;
    const p = read();
    say('controller: half throttle, full left', p.throttle + p.steer, 1.5, 1.5);
    key('keydown', 'KeyQ');
    say('controller throttle with Q held: is not a key', Number(read().keys), 0, 0);
    key('keyup', 'KeyQ');
    input.active = false;
    read();
    button[2].value = button[3].value = 1;
    input.active = false;
    button[3].value = 0;
    input.door();
    button[3].value = 1;
    input.door();
    say('controller on foot: only the door button counts', did.join() === 'leave' ? 1 : 0, 1, 1, '', did.join());
  },
  cost() {
    const c = start((x, y) => ({ z: Math.sin(x / 40), sx: Math.cos(x / 40) / 40, sy: 0, kind: 'sett' }));
    const t = performance.now();
    run(c, 30, { throttle: 0.6, steer: 0.05 });
    say('computer time for one second of driving', (performance.now() - t) / 30, 0, 8, 'ms');
    say('a number is broken', Number([...c.p, ...c.q].some((v) => !Number.isFinite(v))), 0, 0);
  },
};
for (const [name, test] of Object.entries(tests)) if (!only || only.split(',').includes(name)) await test();
console.log(bad ? `${bad} outside the limits` : 'OK');
process.exit(bad ? 1 : 0);
