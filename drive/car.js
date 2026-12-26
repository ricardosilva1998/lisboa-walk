// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The driving physics of one car. Knows nothing about a page, three.js or Lisbon: it gets a ground, obstacles and input, and gives back a pose.
//   const car = createCar({ ground, solid });  car.place(x, y, heading);  each frame: car.update(seconds, input);  then read car.view
//   traffic(x, y, r)  → optional: the walls round trams and buses, as solid gives them, with vx, vy (m/s) while they move; the car brakes for them by itself, and is pushed by one that runs into it
// World: metres, x east, y north, z up. Car: x forward, y to its left, z up. Heading 0 looks east, positive turns left.
//   ground(x, y, top) → { z, sx, sy, kind, rail } or null: highest surface not above top, its slope in x and y, a key of SURFACES, and how much of the tyre is on a rail (0 to 1)
//   solid(x, y, r)    → list of { ax, ay, bx, by, nx, ny, z0, z1, ca, cb } walls (n points to the free side; ca, cb: neighbour's normal if that end is an outer corner),
//                       { x, y, r, z0, z1 } poles, { x, y, h, l, w, m, vx, vy, vh, z0, z1 } other cars (heading, half length, half width, mass: they get pushed)
// Sources and what is assumed: NOTES.md

const G = 9.81,
  H = 1 / 480, // fixed step: tyres and wheels need it, the picture is interpolated
  { sin, cos, abs, min, max, hypot, sign, atan, atan2, tan, exp, floor, sqrt, PI } = Math,
  clamp = (v, a, b) => min(b, max(a, v)),
  mix = (a, b, t) => a + (b - a) * t,
  toward = (v, to, step) => (v < to ? min(to, v + step) : max(to, v - step)),
  RPM = 30 / PI,
  NOSE = 1.83, // front bumper in front of the centre of gravity
  STEEP = 0.5, // rise over run; the steepest street of Lisbon has about 0.3
  ABS = [1.1, 6, 9, 3]; // release above this share of the best slip, how fast, how fast back when far below it, and near it

export const MEGANE = {
  mass: 1334 + 75, // with driver
  wheelbase: 2.669,
  track: [1.591, 1.586],
  front: 0.615, // share of the weight on the front wheels
  cg: 0.55,
  inertia: [500, 2000, 2150], // roll, pitch, yaw
  size: { front: 2.25, back: 2.11, half: 0.915, floor: 0.17, roof: 1.43 }, // from the middle of the wheelbase
  drag: 0.32 * 2.19,
  hub: 38, // unsprung mass of a wheel
  spring: [25000, 21000],
  bump: [1500, 1350],
  rebound: [2700, 2300],
  bar: [14000, 9500],
  rollCentre: [0.05, 0.13],
  antiDive: [0.15, 0.3],
  travel: [0.075, 0.085], // up from rest, down from rest
  radius: 0.3185,
  roll: 0.309, // metres rolled per radian
  tyre: 215000,
  wheelInertia: 1.1,
  lock: 0.592, // rad, mean of both front wheels
  gears: [4.462, 2.824, 1.593, 1.114, 0.851, 0.771, 0.638],
  finals: [4.176, 4.176, 4.733, 4.733, 4.733, 4.176, 4.176],
  reverse: 3.895 * 4.176,
  loss: 0.87,
  // revs, full-load torque
  torque: [
    [700, 90],
    [1000, 135],
    [1300, 195],
    [1600, 240],
    [3500, 240],
    [4000, 229],
    [4500, 213],
    [5000, 197],
    [5500, 175],
    [6000, 146],
    [6300, 120],
  ],
  idle: 850,
  limit: 6250,
  flywheel: 0.19,
  brakes: [2750, 1150], // Nm per wheel with the pedal down
  handbrake: 1500,
  grip: [1.34, 1.02], // along, across: peak on dry asphalt at 3.5 kN
  peak: [0.11, 0.135], // slip and slip angle (rad) at that peak
};
// grip (asphalt 1), rolling resistance, bumps: height and length in metres of the small ones and the long ones
export const SURFACES = {
  asphalt: { grip: 1, roll: 0.011, small: [0.002, 0.5], long: [0.01, 6] },
  sett: { grip: 0.8, roll: 0.016, small: [0.007, 0.31], long: [0.014, 2.3] },
  calcada: { grip: 0.62, roll: 0.014, small: [0.0045, 0.23], long: [0.012, 2.9] },
  rail: { grip: 0.42 },
  steps: { grip: 0.62, roll: 0.03, small: [0.03, 0.4], long: [0.01, 3] },
  loose: { grip: 0.58, roll: 0.045, small: [0.008, 0.42], long: [0.02, 3.1] },
  grass: { grip: 0.5, roll: 0.06, small: [0.008, 0.6], long: [0.025, 3.7] },
};

const RAIL = 0.01; // metres a tram rail stands above the setts beside it

const hash = (i, j) => {
    let h = Math.imul(i, 374761393) + Math.imul(j, 668265263);
    h = Math.imul(h ^ (h >>> 13), 1274126177);
    return ((h ^ (h >>> 16)) >>> 0) / 2147483648 - 1;
  },
  noise = (x, y) => {
    const i = floor(x),
      j = floor(y),
      a = (x -= i) * x * (3 - 2 * x),
      b = (y -= j) * y * (3 - 2 * y);
    return mix(mix(hash(i, j), hash(i + 1, j), a), mix(hash(i, j + 1), hash(i + 1, j + 1), a), b);
  },
  bumps = (s, x, y) => s.small[0] * noise(x / s.small[1], y / s.small[1]) + s.long[0] * noise(x / s.long[1] + 71, y / s.long[1] - 33);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  add = (a, b, k = 1) => [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k],
  put = (a, b, k = 1) => {
    a[0] += b[0] * k;
    a[1] += b[1] * k;
    a[2] += b[2] * k;
  },
  unit = (a) => {
    const l = hypot(a[0], a[1], a[2]) || 1;
    return [a[0] / l, a[1] / l, a[2] / l];
  };

export function createCar({ ground, solid = () => [], traffic, data: D = MEGANE }) {
  const L = D.wheelbase,
    ahead = D.front * L - L / 2, // centre of gravity in front of the middle of the wheelbase
    sprung = D.mass - 4 * D.hub,
    wheels = [0, 1, 2, 3].map((i) => {
      // front left, front right, rear left, rear right
      const f = i < 2,
        load = (D.mass * G * (f ? D.front : 1 - D.front)) / 2;
      return {
        front: f,
        axle: f ? 0 : 1,
        x: (f ? L / 2 : -L / 2) - ahead,
        y: ((i % 2 ? -1 : 1) * D.track[f ? 0 : 1]) / 2,
        rest: D.radius - load / D.tyre - D.cg, // hub under the centre of gravity
        load0: load,
        force0: load - D.hub * G,
        s: 0, // spring compression from rest
        ds: 0,
        spin: 0,
        angle: 0,
        steer: 0,
        u: 0, // tyre deflection along and across: this is what holds the car still on a hill
        v: 0,
        hold: 1, // what ABS leaves of the brake
        extra: 0, // brake torque asked by traction or stability control
        level: null,
        load,
        usual: load, // over the last 0.2 s
        on: false, // a rail
        slip: 0,
        slide: 0,
        kind: 'asphalt',
        rail: 0,
      };
    }),
    car = {
      data: D,
      wheels,
      p: [0, 0, 0],
      q: [0, 0, 0, 1],
      v: [0, 0, 0],
      w: [0, 0, 0],
      rpm: D.idle,
      gear: 1,
      select: 'D',
      steer: 0,
      throttle: 0, // what the engine really gets
      brake: 0,
      holding: true,
      stability: true,
      abs: false,
      esc: false,
      manual: 0,
      speed: 0,
      time: 0,
      hit: 0, // strength of the last knock in m/s, for sound; the page sets it back
      knock: null, // the hardest one since the page set it back: { v (m/s), x, y, nx, ny (from the obstacle to the car), wide (half the width that touched), other }, for the dents
      thump: 0, // a wheel over a kerb or a rail, 0 to 1, for sound; the page sets it back too
      scrape: 0,
      most: () => Infinity, // m/s it is driven at most, asked once a picture; see gently()
      waits: false, // it brakes by itself behind a tram or a bus
      accel: [0, 0], // along and across, in g
    };
  let boost = 0,
    engine = D.idle / RPM,
    shifting = 0,
    asked = 0,
    goal = 0, // gear asked for by hand while another change was still running
    foot = 0,
    held = 0, // how long the pedal has been well down
    lower = false, // the last change was a change down
    sinceShift = 9,
    cut = 0,
    pinned = 0, // seconds of throttle without getting anywhere
    came = 0, // metres it last went, forwards > 0, 3 at most
    aground = 0, // seconds the way back is asked for in vain
    left = 0,
    before = null,
    near = [],
    nearAt = null,
    passing = false, // a tram or bus is near: its walls move, also while the car stands
    rubs = 0, // a wall on the left (> 0) or right side: seconds it still counts
    tick = 0;
  const rolling = new Set(); // other cars that were hit and still move

  // ---------- pose
  // The emergency brake that the real car has too: metres free in front of the bumper, along the bend it is in, up to a tram or a bus
  function room(reach) {
    const h = car.heading(),
      k = tan(car.steer) / L,
      low = car.p[2] - D.cg,
      seen = traffic(car.p[0] + (cos(h) * reach) / 2, car.p[1] + (sin(h) * reach) / 2, reach / 2 + 4).filter((o) => o.nx !== undefined && o.z1 > low + 0.25 && o.z0 < low + 1.3);
    let [x, y] = car.p,
      a = h;
    for (let s = 0; seen.length && s < reach; s += 0.4) {
      for (const side of [-0.8, 0, 0.8]) {
        const px = x + cos(a) * NOSE - sin(a) * side,
          py = y + sin(a) * NOSE + cos(a) * side;
        for (const o of seen) {
          const u = o.bx - o.ax,
            v = o.by - o.ay,
            t = clamp(((px - o.ax) * u + (py - o.ay) * v) / (u * u + v * v || 1), 0, 1);
          if (hypot(px - o.ax - t * u, py - o.ay - t * v) < 0.45) return s;
        }
      }
      x += cos(a) * 0.4;
      y += sin(a) * 0.4;
      a += k * 0.4;
    }
    return Infinity;
  }
  // No faster than car.most(): the last 13 km/h come ever more slowly, there is no wall. When the limit falls, the car eases down to it
  let most = 0;
  function gently(input, seconds) {
    const goal = car.most(),
      v = abs(car.speed);
    if (goal === Infinity) return input;
    most = toward(most || goal, goal, 1.5 * seconds);
    return { ...input, throttle: min(input.throttle ?? 0, clamp(0.1 + (most - v) * 0.25, 0, 1)), brake: max(input.brake ?? 0, clamp((v - most - 0.6) * 0.15, 0, 0.3)) };
  }
  function wary(input) {
    const v = max(0, car.speed);
    if ((input.gear ?? car.select) !== 'D' || car.speed < -0.5) return ((car.waits = false), input);
    const free = room(4 + v * 0.6 + (v * v) / 5) - 1.5, // it stops a metre and a half behind
      need = (v * v) / (2 * max(free, 0.2));
    car.waits = free < 0.5 + v * 0.5 || need > (car.waits ? 1.5 : 3);
    return car.waits ? { ...input, throttle: 0, brake: max(input.brake ?? 0, clamp(need / 8.5, 0.15, 1)) } : input;
  }
  const axes = (q) => {
    const [x, y, z, w] = q;
    return [
      [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w)],
      [2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w)],
      [2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y)],
    ];
  };
  function place(x, y, heading, top = Infinity) {
    // stand still there, level with the ground
    const g = ground(x, y, top);
    if (!g) return false;
    const c = cos(heading),
      s = sin(heading),
      n = unit([-g.sx, -g.sy, 1]),
      f = unit([c, s, g.sx * c + g.sy * s]),
      l = cross(n, f),
      m = [f, l, n], // to a quaternion
      t = f[0] + l[1] + n[2];
    if (t > 0) {
      const k = 0.5 / sqrt(t + 1);
      car.q = [(l[2] - n[1]) * k, (n[0] - f[2]) * k, (f[1] - l[0]) * k, 0.25 / k];
    } else {
      const i = f[0] > l[1] && f[0] > n[2] ? 0 : l[1] > n[2] ? 1 : 2,
        j = (i + 1) % 3,
        k = (i + 2) % 3,
        r = sqrt(1 + m[i][i] - m[j][j] - m[k][k]) * 2;
      car.q = [0, 0, 0, (m[j][k] - m[k][j]) / r];
      car.q[i] = r / 4;
      car.q[j] = (m[j][i] + m[i][j]) / r;
      car.q[k] = (m[k][i] + m[i][k]) / r;
    }
    car.p = add(add([x, y, g.z], n, D.cg), f, ahead);
    car.v = [0, 0, 0];
    car.w = [0, 0, 0];
    for (const w of wheels) Object.assign(w, { s: 0, ds: 0, spin: 0, u: 0, v: 0, hold: 1, extra: 0, level: null, load: w.load0, usual: w.load0, on: false });
    Object.assign(car, { gear: 1, select: 'D', steer: 0, throttle: 0, brake: 0, holding: true, manual: 0, speed: 0, hit: 0, knock: null, thump: 0, scrape: 0 });
    engine = D.idle / RPM;
    boost = cut = pinned = came = aground = shifting = left = goal = foot = held = 0;
    nearAt = null;
    before = keep();
    car.view = before;
    return true;
  }
  const keep = () => ({
    p: [...car.p],
    q: [...car.q],
    rpm: engine * RPM,
    speed: car.speed,
    steer: car.steer,
    wheels: wheels.map((w) => ({ s: w.s, steer: w.steer, angle: w.angle })),
  });
  function blend(a, b, t) {
    const k = dot(a.q, b.q) + a.q[3] * b.q[3] < 0 ? -1 : 1,
      q = a.q.map((v, i) => mix(v, b.q[i] * k, t)),
      n = hypot(...q);
    return {
      p: a.p.map((v, i) => mix(v, b.p[i], t)),
      q: q.map((v) => v / n),
      rpm: mix(a.rpm, b.rpm, t),
      speed: mix(a.speed, b.speed, t),
      steer: mix(a.steer, b.steer, t),
      wheels: a.wheels.map((w, i) => ({
        s: mix(w.s, b.wheels[i].s, t),
        steer: mix(w.steer, b.wheels[i].steer, t),
        angle: mix(w.angle, b.wheels[i].angle, t),
      })),
    };
  }

  // ---------- engine, gearbox
  const pull = (rpm) => {
      const T = D.torque;
      if (rpm <= T[0][0]) return T[0][1];
      for (let i = 1; i < T.length; i++) if (rpm < T[i][0]) return mix(T[i - 1][1], T[i][1], (rpm - T[i - 1][0]) / (T[i][0] - T[i - 1][0]));
      return T.at(-1)[1];
    },
    drag = (rpm) => 14 + rpm * 0.0055, // friction and pumping, Nm
    ratio = (g) => (g === -1 ? -D.reverse : g ? D.gears[g - 1] * D.finals[g - 1] : 0);
  function shiftTo(g, time) {
    lower = g < car.gear;
    car.gear = g;
    shifting = time;
    sinceShift = 0;
  }
  function choose(speed, thr, input, dip) {
    // automatic: light foot changes up near 2000 rpm, full throttle near 6000, downhill without throttle it lets the engine brake; paddles take over for a while
    const want = input.gear ?? car.select;
    if (want !== car.select && (abs(speed) < 1.5 || want === 'N')) {
      car.select = want;
      shiftTo({ D: 1, R: -1 }[want] ?? 0, 0.25);
    }
    // presses count during a gear change too
    if (car.select !== 'D') goal = 0;
    else if (input.shift && input.shift !== asked) ((goal = clamp((goal || car.gear) + input.shift, 1, 7)), (car.manual = 9));
    asked = input.shift ?? 0;
    // what the gearbox takes for the driver's wish. A key (`input.keys`) is full throttle or none: only when it stays down for a second (or when moving off) is that a wish for power, a short press is a light foot. Forgotten in about 1.5 s
    held = thr > 0.6 ? held + H : 0;
    if (thr <= foot) foot += ((thr - foot) * H) / 1.5;
    else if (thr <= 0.6 || held > (input.keys ? 1.1 : 0.15) || speed < 4) foot = min(thr, foot + 2 * H);
    else foot = max(foot, min(0.35, foot + 0.4 * H));
    if (car.select !== 'D' || shifting > 0) return;
    const v = max(0, speed) / D.roll,
      rev = (g) => v * ratio(g) * RPM,
      g = car.gear;
    if (goal) {
      const to = goal;
      goal = 0;
      if (to !== g && rev(to) < 6200 && (to < g || rev(to) > 900)) return shiftTo(to, to > g ? 0.18 : 0.28);
    }
    if (car.manual > 0) {
      car.manual -= H;
      if (abs(speed) < 1) car.manual = 0;
      if (rev(g) > 6150 && g < 7) shiftTo(g + 1, 0.18);
      else if (rev(g) < 950 && g > 1) shiftTo(g - 1, 0.25);
      return;
    }
    const steep = thr < 0.05 ? clamp((dip - 0.04) / 0.1, 0, 1) : 0,
      up = mix(1950, 5850, foot ** 1.6) + 2700 * steep,
      down = mix(1150, 3500, foot ** 1.6) + 500 * car.brake + 1500 * steep;
    if (g < 7 && rev(g) > up && rev(g + 1) > 1150 && (sinceShift > (lower ? 2 : 0.35) || rev(g) > 5600) && wheels[0].load + wheels[1].load > 500) shiftTo(g + 1, 0.22);
    else if (g > 1 && rev(g) < down && rev(g - 1) < up * 0.93 && rev(g - 1) < 5600 && sinceShift > 0.5) shiftTo(g - 1, 0.28);
  }
  function drive(speed, input, twist) {
    // gives the torque on each front wheel. twist: what the tyres do to the two of them, Nm. The clutch is solved exactly: it sticks or it slips
    const rpm = engine * RPM,
      thr = car.throttle * (1 - cut),
      full = pull(rpm);
    boost = toward(boost, thr * full, H * (thr * full > boost ? (boost < 105 ? 1500 : 380) : 2500)); // the turbo takes a moment
    car.torque = max(0, min(boost, thr * full)); // Nm, for the instruments
    let T = car.torque + (thr > 0.02 ? drag(rpm) * min(1, thr * 4) : 0) - drag(rpm);
    if (rpm < D.idle + 60) T += clamp((D.idle + 25 - rpm) * 0.5, 0, 110);
    if (rpm > D.limit) T = -drag(rpm);
    const k = ratio(car.gear),
      half = (wheels[0].spin + wheels[1].spin) / 2,
      own = half * k * RPM; // revs on the wheel side
    let grab = 0;
    if (car.gear) {
      const start = 1150 + 1250 * thr ** 1.5;
      if (own > 1250 || (own > rpm - 40 && own > 950)) grab = 420;
      else {
        const pedal = clamp((rpm - D.idle) / (start - D.idle), 0, 1.3);
        grab = thr > 0.02 ? 15 + pedal ** 2 * (30 + 1.1 * thr * full) : car.holding || car.brake > 0.05 || input.handbrake ? 0 : 24; // it creeps without throttle
      }
      if (rpm < 760) grab = min(grab, 8);
      if (shifting > 0) grab = min(grab, abs(T) * 0.55 + 35);
    }
    const Ie = D.flywheel,
      Iw = 2 * D.wheelInertia,
      eased = k * (half + (H * (twist[0] + twist[1])) / Iw),
      stick = (engine + (H * T) / Ie - eased) / (H * (1 / Ie + (k * k) / Iw)),
      through = clamp(stick, -grab, grab);
    engine = max(0, engine + (H * (T - through)) / Ie);
    if (shifting > 0 && own > 950) engine += ((own / RPM - engine) * H) / max(shifting, H); // the electronics bring the engine to the revs of the new gear, so it does not lurch
    const out = (through * k * (through * k * half >= 0 ? D.loss : 1 / D.loss)) / 2;
    return out;
  }

  // ---------- the tyre and what it stands on
  const surface = (g) => SURFACES[g.kind] ?? SURFACES.asphalt;
  function touch(w, hub, fwd, side, vel) {
    // → { n, pen, at } the contact, and a push from the side when the wheel rubs along a kerb
    const R = D.radius,
      top = hub[2] + 0.05,
      here = ground(hub[0], hub[1], top),
      // off a step and in under its edge there is no floor to be found: the wheel stands on the lower one it came from, or it would drop without end and pull the car over
      g = here ?? (w.under && hub[2] < w.under.z + 1 && ground(hub[0], hub[1], top + 1.5) ? w.under : null);
    w.under = g;
    if (!g) {
      w.level = null;
      return null;
    }
    w.kind = g.kind;
    w.rail = g.rail ?? 0;
    const S = surface(g),
      fl = hypot(fwd[0], fwd[1]) || 1,
      fx = fwd[0] / fl,
      fy = fwd[1] / fl,
      sl = hypot(side[0], side[1]) || 1,
      lx = side[0] / sl,
      ly = side[1] / sl,
      wide = (d, a, b) => {
        const e = ground(hub[0] + a * d, hub[1] + b * d, top + 0.05);
        aside = e?.rail ?? 0;
        return e ? e.z - g.z - (g.sx * a + g.sy * b) * d : -1; // how much higher than the plane under the wheel
      };
    let z = g.z + bumps(S, hub[0], hub[1]) + RAIL * w.rail;
    if (w.level !== null && z > w.level + 0.03) z = min(z, w.level + H * (1.5 + hypot(vel[0], vel[1]) * 0.9)); // pushed over a kerb sideways: it climbs, it does not jump
    w.level = z;
    if (w.rail > 0.4 && !w.on) car.thump = max(car.thump, 0.3 * min(1, hypot(vel[0], vel[1]) / 12));
    w.on = w.rail > (w.on ? 0.1 : 0.4);
    let n = unit([-g.sx, -g.sy, 1]),
      pen = R - (hub[2] - z) * n[2],
      push = 0,
      aside = 0, // rail under the last place asked for
      edge = false;
    for (const d of [0.28, -0.28]) {
      const rise = wide(d, fx, fy);
      if (rise < 0.025) continue;
      let a = 0,
        b = d;
      for (let i = 0; i < 7; i++) {
        const m = (a + b) / 2;
        if (wide(m, fx, fy) > rise * 0.5) b = m;
        else a = m;
      }
      const e = [hub[0] + fx * b, hub[1] + fy * b, 0],
        eg = ground(e[0], e[1], top + 0.05);
      if (!eg) continue;
      const far = hypot(b, hub[2] - eg.z);
      if (R - far > pen) {
        pen = R - far;
        n = unit([-fx * b, -fy * b, hub[2] - eg.z]);
        edge = true;
      }
    }
    if (!edge)
      for (const d of [0.11, -0.11]) {
        const rise = wide(d, lx, ly);
        push -= sign(d) * aside * 0.2 * w.load; // half on a rail the tyre is pushed off it: the tug
        if (rise < 0.05 || z < g.z - 0.03) continue;
        let a = 0,
          b = d;
        for (let i = 0; i < 6; i++) {
          const m = (a + b) / 2;
          if (wide(m, lx, ly) > 0.05) b = m;
          else a = m;
        }
        const out = -sign(d) * (vel[0] * lx + vel[1] * ly);
        push -= sign(d) * clamp((0.11 - abs(b)) * 90000 - out * 2500, 0, 6500);
      }
    return { n, pen, push: [lx * push, ly * push, 0], edge, S };
  }

  // ---------- one step
  function step(input) {
    const [f, l, u] = axes(car.q),
      V = car.v,
      W = [0, 1, 2].map((i) => f[i] * car.w[0] + l[i] * car.w[1] + u[i] * car.w[2]),
      vx = dot(V, f),
      vy = dot(V, l),
      going = abs(vx);
    car.speed = vx;
    car.time += H;
    rubs = toward(rubs, 0, H);
    sinceShift += H;
    if (shifting > 0) shifting -= H;

    // ----- the driver's hands and feet, and the electronics
    const asks = clamp(input.throttle ?? 0, 0, 1);
    car.throttle = toward(car.throttle, car.select === 'N' ? asks * 0.6 : asks, H * 9);
    const stop = clamp(input.brake ?? 0, 0, 1),
      hand = !!input.handbrake;
    car.brake = toward(car.brake, stop, H * (stop > car.brake ? 9 : 12));
    if (car.holding ? asks > 0.03 : asks < 0.03 && hypot(...V) < 0.12 && (stop > 0.05 || hand || car.select === 'N')) car.holding = !car.holding; // the car's own Auto-Hold
    const range = min(D.lock, atan((L * 9.6) / max(vx * vx, 1)) + 0.05 + 0.02 * exp(-going / 12)), // more lock than the tyres can use at this speed is of no use
      tail = going > 4 && vx > 0 ? atan2(vy - car.w[2] * (L / 2 + ahead), vx) : 0, // how far the rear axle slides: sideways speed further forward is only the bend
      // with the tail out a loose steering wheel turns to where the car goes, and the driver's hands let it
      target = clamp(clamp(input.steer ?? 0, -1, 1) * range + tail * 0.8 * clamp((abs(tail) - 0.07) * 14, 0, 1), rubs < 0 ? -0.1 : -D.lock, rubs > 0 ? 0.1 : D.lock), // along a wall nobody steers further into it
      way = sign(input.steer ?? 0),
      free = 0.12 + min(0.75, going * 0.09), // let go: the wheel returns with the speed
      hands = mix(0.75, 0.32, clamp(going / 30, 0, 1));
    car.steer = toward(car.steer, target, H * (input.analog ? 1.0 : way * car.steer < 0 ? max(free, hands) : abs(target) < abs(car.steer) && !rubs ? free : hands));
    const arc = tan(car.steer) / L;
    for (const w of wheels) if (w.front) w.steer = atan((arc * L) / (1 - arc * w.y)); // the inner wheel turns more

    const grip0 = wheels.reduce((a, w) => a + surface(w).grip * mix(1, 0.6, w.rail), 0) / 4,
      best = (vx * arc) / (1 + 0.0022 * vx * vx),
      ideal = clamp(best, (-9.6 * grip0) / max(going, 4), (9.6 * grip0) / max(going, 4)),
      over = (car.w[2] - ideal) * (sign(ideal) || sign(car.w[2])),
      spinOut = max(over - 0.09, (abs(tail) - 0.1) * 1.5);
    car.esc = false;
    for (const w of wheels) w.extra = 0;
    let less = 0;
    if (car.stability && vx > 5) {
      const outer = car.w[2] > 0 ? 1 : 0;
      if (spinOut > 0) {
        wheels[outer].extra = min(2400, spinOut * 9000);
        less = spinOut > 0.1 ? 1 : 0;
        car.esc = true;
      } else if (over < -0.12 && abs(ideal) > 0.1) {
        wheels[3 - outer].extra = min(900, (-over - 0.12) * 3000);
        less = 0.6;
        car.esc = car.throttle > 0.1;
      }
    }
    if (car.stability && car.gear) {
      const way = sign(car.gear),
        slip = [0, 1].map((i) => way * (wheels[i].spin * D.roll - vx)),
        most = 0.7 + going * 0.07,
        run = max(...slip);
      if (run > most && car.throttle > 0) less = max(less, clamp((min(...slip) > most * 0.6 ? 0.35 : 0.1) + (run - most) * 0.35, 0, 0.9));
      for (const i of [0, 1]) if (going < 22) wheels[i].extra += clamp((slip[i] - slip[1 - i] - 0.5) * 900, 0, 1400) * (car.throttle > 0.05 ? 1 : 0);
    }
    pinned = going < 0.5 && car.throttle > 0.3 ? pinned + H : 0;
    car.stuck = pinned;
    // Aground, with a drive wheel in the air or the belly on a kerb: hands push it back the way it came. Only that way, so nothing new can be reached
    came = clamp(came + vx * H, -3, 3);
    aground = pinned && car.gear * came < 0 ? min(1.6, aground + H) : max(0, aground - 2 * H);
    const shove = clamp(aground - 0.6, 0, 1);
    if (car.stability && pinned > 1) less = max(less, 0.6); // against a wall: steady revs, or the wheels break loose and are caught again without end
    cut = toward(cut, less, H * (less > cut ? 8 : 2.5));
    choose(vx, car.throttle, input, -f[2] * sign(vx));

    // ----- wheels: contact, tyre
    const F = [0, 0, 0], // in the plane of the car: moves all of it
      M = [0, 0, 0],
      lift = [0, 0, 0, 0],
      twist = [0, 0, 0, 0],
      contact = [];
    let up = 0;
    car.abs = false;
    wheels.forEach((w, i) => {
      const r = add(add([f[0] * w.x, f[1] * w.x, f[2] * w.x], l, w.y), u, w.rest + w.s),
        hub = add(car.p, r),
        vel = add(add(V, cross(W, r)), u, w.ds),
        c = cos(w.steer),
        s = sin(w.steer),
        fwd = add([f[0] * c, f[1] * c, f[2] * c], l, s),
        side = add([l[0] * c, l[1] * c, l[2] * c], f, -s),
        t = touch(w, hub, fwd, side, vel);
      let N = 0,
        Fx = 0,
        Fy = 0;
      contact[i] = null;
      if (t && t.pen > 0) {
        const { n, pen, S } = t;
        N = clamp(D.tyre * pen + 700000 * max(0, pen - 0.05) - dot(vel, n) * 900, 0, 32000);
        const a = unit(add(fwd, n, -dot(fwd, n))),
          b = cross(n, a),
          vl = dot(vel, a),
          vc = dot(vel, b),
          run = w.spin * D.roll - vl,
          load = N / 3500,
          mu = S.grip * mix(1, SURFACES.rail.grip / S.grip, w.rail * 0.7) * (1.07 - 0.07 * min(load, 5)) * (t.edge ? 1.35 : 1), // a tyre grips round an edge
          kp = D.peak[0],
          ap = D.peak[1] * (0.8 + 0.2 * load),
          speed = abs(vl);
        w.u = (w.u + H * run) / (1 + (H * speed) / 0.25);
        w.v = (w.v - H * vc) / (1 + (H * speed) / 0.45);
        let ka = w.u / 0.25 / kp,
          al = w.v / 0.45 / ap,
          rho = hypot(ka, al);
        const most = 1.15 + min(5, hypot(run, vc) * 1.5);
        if (rho > most) {
          w.u *= most / rho;
          w.v *= most / rho;
          ka *= most / rho;
          al *= most / rho;
          rho = most;
        }
        const form = rho > 1e-6 ? sin(1.45 * atan(1.886 * rho)) / rho : 2.73,
          slow = max(0, 1 - speed / 2.5) * min(1, N / 2000);
        Fx = mu * D.grip[0] * N * form * ka + slow * 2500 * run;
        Fy = mu * D.grip[1] * N * form * al - slow * 2500 * vc;
        const cap = (mu * N) / max(1e-6, hypot(Fx / D.grip[0], Fy / D.grip[1]));
        if (cap < 1) {
          Fx *= cap;
          Fy *= cap;
        }
        w.slip = run / max(speed, 3);
        w.slide = max(0, rho - 1) * min(1, hypot(run, vc) / 2);
        const all = [0, 0, 0];
        put(all, n, N);
        put(all, a, Fx);
        put(all, b, Fy);
        put(all, t.push);
        const h = dot(all, u),
          flat = add(all, u, -h),
          foot = add(r, n, -(D.radius - pen));
        put(F, flat);
        put(M, cross(foot, flat));
        lift[i] = h;
        // the links carry part of the load change past the springs
        const along = dot(flat, f),
          across = dot(flat, l);
        w.link = (w.front ? -1 : 1) * D.antiDive[w.axle] * ((along * D.cg) / (L / 2)) - (sign(w.y) * across * D.rollCentre[w.axle]) / (D.track[w.axle] / 2);
        twist[i] = -Fx * D.roll;
        contact[i] = S;
      } else {
        w.u = w.v = w.slip = w.slide = w.link = 0;
      }
      w.usual += (N - w.usual) * H * 5;
      car.thump = max(car.thump, min(1, (N - w.usual - 2000) / 14000));
      w.load = N;
    });

    // ----- drive and brakes
    const torque = drive(vx, input, twist);
    wheels.forEach((w, i) => {
      const S = contact[i],
        before = w.spin;
      let hold = car.brake * D.brakes[w.axle];
      if (hold && going > 1.8) {
        // ABS keeps each wheel near the slip where the tyre holds best
        const s = w.slip * sign(vx || 1),
          rho = hypot(w.u / 0.25 / D.peak[0], w.v / 0.45 / D.peak[1]);
        if (s < -0.02 && rho > ABS[0]) {
          w.hold = max(0.05, w.hold - H * ABS[1] * min(3, rho));
          car.abs = true;
        } else w.hold = min(1, w.hold + H * (rho < 0.85 ? ABS[2] : ABS[3]));
        hold *= w.hold;
      } else w.hold = 1;
      hold += w.extra;
      if (car.holding) hold = 2600;
      if (hand && !w.front) hold = max(hold, D.handbrake);
      if (S) hold += S.roll * w.load * D.roll * (1 + going / 90);
      w.spin += (H * (twist[i] + (w.front ? torque : 0))) / D.wheelInertia;
      const most = (H * hold) / D.wheelInertia;
      w.spin = abs(w.spin) < most ? 0 : w.spin - sign(w.spin) * most;
      w.angle += ((before + w.spin) / 2) * H;
    });

    // ----- springs, dampers, bars
    const load = [0, 0, 0, 0];
    wheels.forEach((w, i) => {
      const a = w.axle,
        other = wheels[i ^ 1],
        [high, low] = D.travel;
      let P = max(0, w.force0 + D.spring[a] * w.s) + D.bar[a] * (w.s - other.s) + w.ds * (w.ds > 0 ? D.bump[a] : D.rebound[a]) + (w.link || 0);
      if (w.s > high) P += (w.s - high) * 260000 + max(0, w.ds) * 2500;
      if (w.s < -low) P += (w.s + low) * 120000 + min(0, w.ds) * 2000;
      load[i] = P;
      up += P;
      const r = add([f[0] * w.x, f[1] * w.x, f[2] * w.x], l, w.y);
      put(M, cross(r, u), P);
    });

    // ----- air, and the body itself touching the ground
    const air = hypot(...V);
    put(F, V, -0.6 * D.drag * air);
    const Z = D.size;
    for (const [x, y, z] of [
      [Z.front, 0.72, Z.floor],
      [Z.front, -0.72, Z.floor],
      [-Z.back, 0.72, Z.floor + 0.04],
      [-Z.back, -0.72, Z.floor + 0.04],
      [0, 0.75, Z.floor - 0.02],
      [0, -0.75, Z.floor - 0.02],
      ...(u[2] < 0.6
        ? [
            [0.3, 0.6, Z.roof],
            [0.3, -0.6, Z.roof],
            [-1.2, 0.6, Z.roof],
            [-1.2, -0.6, Z.roof],
            [0.3, 0.9, 0.8],
            [0.3, -0.9, 0.8],
          ]
        : []),
    ]) {
      const r = add(add([f[0] * (x - ahead), f[1] * (x - ahead), f[2] * (x - ahead)], l, y), u, z - D.cg),
        q = add(car.p, r),
        g = ground(q[0], q[1], q[2] + 0.35),
        deep = g ? g.z - q[2] : 0;
      if (deep <= 0) continue;
      const vel = add(V, cross(W, r)),
        N = clamp(70000 * min(deep, 0.2) - 5000 * vel[2], 0, 20000),
        flat = hypot(vel[0], vel[1]) || 1,
        rub = (0.4 * (1 - shove) * N * min(1, flat * 4)) / flat,
        P = [-vel[0] * rub, -vel[1] * rub, N];
      put(F, P);
      put(M, cross(r, P));
      car.scrape = max(car.scrape, min(1, N / 6000) * min(1, flat / 3));
    }

    // At walking pace a real car lies down with its belly on a step or a bank and does not roll over. The belly here is six points and finds no edge, so past 26 degrees something holds it. Fast it can still turn over
    const hold = u[2] > 0.2 ? clamp((0.9 - u[2]) * 10, 0, 1) * clamp((14 - air) / 5, 0, 1) : 0;
    if (hold) {
      const n = hypot(u[0], u[1]);
      put(M, [u[1] / n, -u[0] / n, 0], 9000 * hold);
      put(M, [W[0], W[1], 0], -2500 * hold);
    }

    // ----- move
    const A = [F[0] / D.mass, F[1] / D.mass, F[2] / D.mass];
    put(A, u, up / sprung);
    put(A, [f[0], f[1], 0], 6 * shove * sign(car.gear));
    const T = [dot(M, f), dot(M, l), dot(M, u)],
      [I, J, K] = D.inertia,
      [a, b, c] = car.w,
      turn = [(T[0] - (K - J) * b * c) / I, (T[1] - (I - K) * a * c) / J, (T[2] - (J - I) * a * b) / K];
    wheels.forEach((w, i) => {
      const body = up / sprung + turn[0] * w.y - turn[1] * w.x;
      w.ds += H * ((lift[i] - load[i]) / D.hub - body);
      w.s += H * w.ds;
      if (w.s > 0.16) ((w.s = 0.16), (w.ds = min(0, w.ds)));
      if (w.s < -0.13) ((w.s = -0.13), (w.ds = max(0, w.ds)));
    });
    const smooth = 1 - exp(-H * 12);
    car.accel[0] += (dot(A, f) / G - car.accel[0]) * smooth;
    car.accel[1] += (dot(A, l) / G - car.accel[1]) * smooth;
    A[2] -= G;
    put(V, A, H);
    put(car.w, turn, H);
    if (tick++ % 4 === 0) banks(f, l);
    collide(f);
    put(car.p, V, H);
    const q = car.q,
      [wx, wy, wz] = car.w.map((v) => (v * H) / 2),
      [x, y, z, w] = q;
    q[0] += w * wx + y * wz - z * wy;
    q[1] += w * wy + z * wx - x * wz;
    q[2] += w * wz + x * wy - y * wx;
    q[3] -= x * wx + y * wy + z * wz;
    const n = 1 / hypot(...q);
    for (let i = 0; i < 4; i++) q[i] *= n;
    car.rpm = engine * RPM;
  }

  // ---------- banks: ground too steep to drive on stops the bumper or the side like a low wall, or it would be a ramp that turns the car over.
  // A drop of more than 1.2 m, or the top of such a bank, counts as a railing: such places have one, but the simple city does not show it. Water is no drop: one can drive off a quay
  function banks(f, l) {
    const fl = hypot(f[0], f[1]) || 1,
      [cx, cy, cz] = add(car.p, axes(car.q)[2], -D.cg),
      lean = [clamp(f[2], -0.3, 0.3), clamp(l[2], -0.05, 0.05)],
      under = ground(cx, cy, cz + 1),
      stands = under && abs(under.z - cz) < 0.6,
      flat = under && hypot(under.sx, under.sy) < STEEP && cz - under.z < 1.2 && under,
      // how high the street would be there. With a wheel up the bank the car leans and rises with it and nothing would ever be too high: the street under the middle counts
      level = (X, Y) => (flat ? min(cz, flat.z + 0.1) + flat.sx * X + flat.sy * Y : cz + (lean[0] * (X * f[0] + Y * f[1]) + lean[1] * (Y * f[0] - X * f[1])) / fl),
      goesOn = (x, y, ux, uy, by) => {
        // folds and cracks of the simple city are no banks: a metre further up, or 2.5 m further down, the ground must still be that much above or below the car
        const X = x + ux - cx,
          Y = y + uy - cy,
          g = ground(X + cx, Y + cy, cz + 3) ?? (by > 0 ? ground(X + cx, Y + cy, cz + 9) : null), // far in a steep bank it is much higher
          plane = by > 0 ? level(X, Y) : cz + (lean[0] * (X * f[0] + Y * f[1]) + lean[1] * (Y * f[0] - X * f[1])) / fl;
        return g ? (g.z - plane) * sign(by) > abs(by) : by < 0;
      };
    for (const [a, b] of [...ring, [Z.front - ahead, 0], [-Z.back - ahead, 0], [0, Z.half], [0, -Z.half]]) {
      const x = cx + (f[0] * a - f[1] * b) / fl,
        y = cy + (f[1] * a + f[0] * b) / fl,
        g = ground(x, y, cz + 2) ?? ground(x, y, cz + 6),
        s = g ? hypot(g.sx, g.sy) : 0,
        over = g ? g.z - level(x - cx, y - cy) - 0.1 : 0;
      if (s > STEEP && over > 0 && goesOn(x, y, g.sx / s, g.sy / s, 0.45)) bump({ x, y, nx: -g.sx / s, ny: -g.sy / s, depth: clamp(over / s, 0.01, 0.3) });
      else if (g && stands && g.z < cz + lean[0] * a + lean[1] * b - (s > STEEP ? 0.4 : 1.2)) {
        const d = hypot(a, b);
        if (goesOn(x, y, (2.5 * (x - cx)) / d, (2.5 * (y - cy)) / d, s > STEEP ? -0.6 : -1.2)) bump({ x, y, nx: (cx - x) / d, ny: (cy - y) / d, depth: 0.01 });
      }
    }
  }

  // ---------- walls, poles, other cars: seen from above, so a knock never lifts the car
  const Z = D.size,
    ring = [
      // outline with cut corners, as the car's own metres from its centre of gravity
      [Z.front - ahead, 0.55],
      [Z.front - 0.28 - ahead, Z.half],
      [-Z.back + 0.2 - ahead, Z.half],
      [-Z.back - ahead, 0.68],
      [-Z.back - ahead, -0.68],
      [-Z.back + 0.2 - ahead, -Z.half],
      [Z.front - 0.28 - ahead, -Z.half],
      [Z.front - ahead, -0.55],
    ],
    outline = (x, y, c, s, r = ring) => r.map(([a, b]) => [x + a * c - b * s, y + a * s + b * c]);
  function into(R, px, py, r, ok) {
    // a point or round pole against an outline that runs anticlockwise: the shallowest way out
    let best = null;
    for (let i = 0; i < R.length; i++) {
      const [ax, ay] = R[i],
        [bx, by] = R[(i + 1) % R.length],
        n = hypot(bx - ax, by - ay),
        nx = (by - ay) / n,
        ny = -(bx - ax) / n, // outward
        d = (px - ax) * nx + (py - ay) * ny;
      if (d > r) return null;
      if ((!best || d > best.d) && (!ok || ok(-nx, -ny))) best = { d, nx, ny };
    }
    return best && { depth: r - best.d, nx: -best.nx, ny: -best.ny, x: px, y: py };
  }
  function behind(x, y, mx, my, walls) {
    // a corner of a car with its middle at mx, my: how far it is in a wall
    let best = null;
    for (const o of walls) {
      const d = (x - o.ax) * o.nx + (y - o.ay) * o.ny,
        ex = o.bx - o.ax,
        ey = o.by - o.ay,
        t = (x - o.ax) * ex + (y - o.ay) * ey;
      if (d > 0 || d < -1 || t < 0 || t > ex * ex + ey * ey) continue;
      if ((mx - o.ax) * o.nx + (my - o.ay) * o.ny < 0) continue; // the middle of the car is behind it: that is the back of another house
      if (!best || -d < best.depth) best = { depth: -d, nx: o.nx, ny: o.ny, x, y, vx: o.vx, vy: o.vy };
    }
    return best;
  }
  const box = (o) =>
    outline(o.x, o.y, cos(o.h), sin(o.h), [
      [o.l, o.w - 0.25],
      [o.l - 0.25, o.w],
      [-o.l + 0.2, o.w],
      [-o.l, o.w - 0.2],
      [-o.l, -o.w + 0.2],
      [-o.l + 0.2, -o.w],
      [o.l - 0.25, -o.w],
      [o.l, -o.w + 0.25],
    ]);
  function print(c) {
    // which part of the car folds up on a wall: all that would touch it 35 cm further in, not only the corner that came first
    const on = outline(car.p[0], car.p[1], cos(car.heading()), sin(car.heading()))
      .filter(([x, y]) => behind(x - 0.35 * c.nx, y - 0.35 * c.ny, car.p[0], car.p[1], c.walls))
      .map(([x, y]) => (y - c.y) * c.nx - (x - c.x) * c.ny);
    if (on.length < 2) return null;
    const [a, b] = [min(...on), max(...on)],
      m = (a + b) / 2;
    return { x: c.x - m * c.ny, y: c.y + m * c.nx, wide: max(0.1, (b - a) / 2) };
  }
  function bump(c, other) {
    // impulse at (c.x, c.y) along c.n, which points from the obstacle to the car
    const rx = c.x - car.p[0],
      ry = c.y - car.p[1],
      V = car.v,
      ox = other ? c.x - other.x : 0,
      oy = other ? c.y - other.y : 0,
      ux = V[0] - car.w[2] * ry - (other ? other.vx - other.vh * oy : c.vx ?? 0),
      uy = V[1] + car.w[2] * rx - (other ? other.vy + other.vh * ox : c.vy ?? 0),
      vn = ux * c.nx + uy * c.ny,
      tx = -c.ny,
      ty = c.nx,
      vt = ux * tx + uy * ty,
      I = D.inertia[2],
      J = other ? (other.m * (other.l ** 2 + other.w ** 2)) / 3 : 1,
      im = 1 / D.mass + (other ? 1 / other.m : 0),
      weight = (x, y) => im + (rx * y - ry * x) ** 2 / I + (other ? (ox * y - oy * x) ** 2 / J : 0);
    if (vn < 0) {
      const jn = (-vn * (vn < -1.2 ? 1 + 0.12 * min(1, 5 / -vn) : 1)) / weight(c.nx, c.ny), // metal folds: hardly any bounce
        jt = clamp(-vt / weight(tx, ty), -0.32 * jn, 0.32 * jn),
        x = c.nx * jn + tx * jt,
        y = c.ny * jn + ty * jt;
      V[0] += x / D.mass;
      V[1] += y / D.mass;
      car.w[2] += (rx * y - ry * x) / I;
      if (other) {
        rolling.add(other);
        other.vx -= x / other.m;
        other.vy -= y / other.m;
        other.vh -= (ox * y - oy * x) / J;
      }
      car.hit = max(car.hit, -vn);
      if (-vn > (car.knock?.v ?? 0)) car.knock = { v: -vn, x: c.x, y: c.y, nx: c.nx, ny: c.ny, wide: c.wide ?? 0.1, other, ...(c.walls && print(c)) };
      car.scrape = max(car.scrape, min(1, abs(vt) / 6));
    }
    const left = -c.nx * sin(car.heading()) + c.ny * cos(car.heading());
    if (abs(left) > 0.7) rubs = -sign(left) * 0.8;
    const out = max(0, c.depth - 0.004) * 0.25;
    if (other) {
      const k = D.mass / (D.mass + other.m);
      other.x -= c.nx * out * k;
      other.y -= c.ny * out * k;
      car.p[0] += c.nx * out * (1 - k);
      car.p[1] += c.ny * out * (1 - k);
    } else {
      car.p[0] += c.nx * out;
      car.p[1] += c.ny * out;
    }
  }
  function collide(f) {
    if (!nearAt || hypot(car.p[0] - nearAt[0], car.p[1] - nearAt[1]) > 1.5) {
      near = solid(car.p[0], car.p[1], 5);
      nearAt = [car.p[0], car.p[1]];
    }
    for (const o of rolling) coast(o);
    if (!near.length) return;
    const fl = hypot(f[0], f[1]) || 1,
      low = car.p[2] - D.cg + 0.25,
      high = car.p[2] - D.cg + 1.3;
    for (let turn = 0; turn < 3; turn++) {
      const R = outline(car.p[0], car.p[1], f[0] / fl, f[1] / fl),
        hits = [],
        walls = [];
      for (const o of near) {
        if (o.z1 < low || o.z0 > high) continue;
        if (o.l) {
          const Q = box(o);
          for (const [x, y] of Q) {
            const c = into(R, x, y, 0);
            if (c) hits.push([c, o]);
          }
          for (const [x, y] of R) {
            const c = into(Q, x, y, 0);
            if (c) hits.push([{ ...c, nx: -c.nx, ny: -c.ny }, o]);
          }
        } else if (o.r !== undefined) {
          const c = into(R, o.x, o.y, o.r);
          if (c) hits.push([{ ...c, wide: o.r }]);
        } else {
          walls.push(o);
          for (const [x, y, m] of [
            [o.ax, o.ay, o.ca],
            [o.bx, o.by, o.cb],
          ]) {
            // the corner of a house in the side of the car: out along one of its two walls, never along the street
            const c = m && into(R, x, y, 0, (nx, ny) => nx * o.nx + ny * o.ny > -0.05 && nx * m[0] + ny * m[1] > -0.05);
            if (c && c.depth < 1.2) hits.push([{ ...c, vx: o.vx, vy: o.vy }]);
          }
        }
      }
      for (const [x, y] of R) {
        const best = behind(x, y, car.p[0], car.p[1], walls);
        if (best) hits.push([{ ...best, walls }]);
      }
      if (!hits.length) return;
      // touching along a whole side: one knock where it presses most, or a straight hit would spin the car
      while (hits.length) {
        const [c, o] = hits.pop(),
          same = hits.filter((h) => h[1] === o && h[0].nx * c.nx + h[0].ny * c.ny > 0.98);
        if (same.length) c.wide = max(...same.map((h) => hypot(h[0].x - c.x, h[0].y - c.y))) / 2;
        let all = c.depth + 0.002,
          x = c.x * all,
          y = c.y * all;
        for (const h of same) {
          const k = h[0].depth + 0.002;
          x += h[0].x * k;
          y += h[0].y * k;
          all += k;
          c.depth = max(c.depth, h[0].depth);
          hits.splice(hits.indexOf(h), 1);
        }
        c.x = x / all;
        c.y = y / all;
        bump(c, o);
      }
    }
  }
  function coast(o) {
    // a parked car that was hit slides on locked tyres (0.8 g) and stops, at the latest at a wall or another car
    const v = hypot(o.vx, o.vy),
      k = max(0, 1 - (H * 8) / max(v, 1e-6));
    o.x += o.vx * H;
    o.y += o.vy * H;
    o.h += o.vh * H;
    o.vx *= k;
    o.vy *= k;
    o.vh = toward(o.vh, 0, H * 5);
    const round = solid(o.x, o.y, 3).filter((b) => b !== o && b.z1 > o.z0 + 0.25 && b.z0 < o.z0 + 1.3),
      Q = box(o),
      stop = (c, b) => {
        const share = b ? 0.5 : 1, // two cars: both give way and go on together
          vn = (o.vx - (b?.vx ?? 0)) * c.nx + (o.vy - (b?.vy ?? 0)) * c.ny;
        o.x += c.nx * c.depth * share;
        o.y += c.ny * c.depth * share;
        if (vn < 0) {
          o.vx -= c.nx * vn * share;
          o.vy -= c.ny * vn * share;
          o.vh *= 0.98;
        }
        if (!b) return;
        b.x -= c.nx * c.depth * share;
        b.y -= c.ny * c.depth * share;
        if (vn < 0) ((b.vx += c.nx * vn * share), (b.vy += c.ny * vn * share));
        rolling.add(b);
      },
      walls = round.filter((b) => b.nx !== undefined);
    let worst = null;
    for (const [x, y] of Q) {
      const c = behind(x, y, o.x, o.y, walls);
      if (c && (!worst || c.depth > worst.depth)) worst = c;
    }
    if (worst) stop(worst);
    for (const b of round) {
      if (b.r !== undefined) {
        const c = into(Q, b.x, b.y, b.r);
        if (c) stop(c);
      } else if (b.l) {
        const R = box(b),
          c = [...Q.map(([x, y]) => into(R, x, y, 0)).map((c) => c && { ...c, nx: -c.nx, ny: -c.ny }), ...R.map(([x, y]) => into(Q, x, y, 0))].filter(Boolean).sort((p, q) => q.depth - p.depth)[0];
        if (c && c.depth > 0.002) stop(c, b);
      }
    }
    if (hypot(o.vx, o.vy) < 1e-3 && !o.vh) rolling.delete(o);
  }

  return Object.assign(car, {
    place,
    axes: () => axes(car.q),
    heading: () => atan2(axes(car.q)[0][1], axes(car.q)[0][0]),
    upside: () => axes(car.q)[2][2] < 0.35,
    update(seconds, input = {}) {
      input = gently(input, seconds);
      if (traffic) {
        input = wary(input);
        const was = passing;
        passing = traffic(car.p[0], car.p[1], 5).length > 0;
        if (was || passing) nearAt = null;
      }
      left += min(seconds, 0.12);
      while (left >= H - 1e-9) {
        before = left < 2 * H ? keep() : before;
        step(input);
        left -= H;
      }
      return (car.view = blend(before, keep(), clamp(left / H, 0, 1)));
    },
  });
}
