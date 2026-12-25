// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// How the trams run, without any drawing: places on the line, speed, stops, giving way. near.js draws them; run.check.mjs drives them for hours without a browser.
// lines.json: lines { points [x, y], stops [metres, name], kind, apart, next: the line it goes on with at its end (itself: a loop) }; follow: stretches of two lines on the same rails; shared: places where one tram at a time has room. All places are those of the middle of the tram.
const PULL = .8, BRAKE = .8, HARD = 3, FOOT = 2.5, FAST = 5.6, SIDE = .55, SLOW = 2.2;      // m/s2, m/s2, in need for a car (assumed: rail brakes; a bus 6), for somebody on foot (harder only as `need` says: 6 put a bus into a runner), m/s (20 km/h), sideways push in curves (m/s2), slowest in a curve
const BUS = { fast: 7.5, side: .9, pull: 1, brake: 1.25, hard: 6, early: 7 };      // a bus on rubber tyres: 27 km/h, quicker in bends, 7 s less at a stop; what is missing for a tram is above
export const SIZES = { 28: { front: 4.45, back: 4.4, hold: [.99, -.99] }, 15: { front: 12.1, back: 12.1, hold: [9.28, 2.07], middle: 2.07 }, b12: { front: 6, back: 6, hold: [3.3, -2.6], ...BUS }, b18: { front: 9, back: 9, hold: [6.3, .4], tail: [[-1.46, -5.57]], ...BUS } };      // the tram from its middle to its ends; hold: the two places on the rails that point its front body; tail: the parts behind a joint: where the joint is, and the place on the rails that part points to; middle: half of the short middle part, which lies on its own bogie, the long ones hang between it and theirs (near.js, poseBig)
const HALF = 1.3, LOOK = 25, SPACE = 4;      // half its path's width; how far it looks ahead, how far off it stops
const STOP = { open: .8, opened: 2.4, shut: 17, gone: 19 };      // seconds after it stands at a stop
const DWELL = 20, AGAIN = 2;      // seconds at a stop; after the path is clear
const GUEST = 16, WAITS = 12;      // somebody within so many metres of where it stands (all who can get on, ride.js): its doors stay open for them so many seconds at least

export function track({ points, stops, front = 0, rear = 0, kind = 28 }, loop = false) {
  const { fast = FAST, side = SIDE, brake = BRAKE } = SIZES[kind], n = points.length, sum = new Float64Array(n);
  for (let i = 1; i < n; i++) sum[i] = sum[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]);
  const length = sum[n - 1];
  const at = (s) => { // straight on past the ends, a loop goes round
    if (loop) s = ((s % length) + length) % length;
    let a = 0, b = n - 1;
    while (b - a > 1) { const m = (a + b) >> 1; sum[m] <= s ? (a = m) : (b = m); }
    const t = (s - sum[a]) / (sum[b] - sum[a]), p = points[a], q = points[b];
    return [p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])];
  };
  // the most it may do at every metre: by the bend over the two metres round it, then so that it can brake in time
  const most = new Float32Array(Math.ceil(length) + 2);
  for (let i = 0; i < most.length; i++) {
    const [a, b, c] = [at(i - 2), at(i), at(i + 2)], u = [b[0] - a[0], b[1] - a[1]], v = [c[0] - b[0], c[1] - b[1]], turn = Math.abs(Math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1]));
    most[i] = Math.max(SLOW, Math.min(fast, Math.sqrt((side * 2) / Math.max(turn, 1e-4))));
  }
  for (let i = most.length - 2; i >= 0; i--) most[i] = Math.min(most[i], Math.sqrt(most[i + 1] ** 2 + 2 * brake));
  const calls = stops.filter(([s]) => loop || (s > SIZES[kind].front && s < length - 1));
  return { points, kind, stops: calls.map(([s]) => s), names: calls.map(([, n]) => n), first: stops[0]?.[1] ?? '', last: stops.at(-1)?.[1] ?? '', length, loop, at, most, front, rear, size: SIZES[kind] };
}

const roomFor = (d, a = BRAKE) => Math.sqrt(2 * a * Math.max(0, d)); // the speed from which it still stops within d metres

// a tram: line (its name), s (metres), v, stop (the next one, -1: none), stands (seconds at a stop), hold, doors 0..1, brakes, went (metres in all)
// clash (with the buses): for every shared place the pairs of stretches that get in each other's way, the others go together, and who has waited longest goes first. Without it one tram at a time, the nearest first
export function traffic({ lines, follow, shared, clash }) {
  const tracks = {}, trams = [], taken = shared.map(() => []), here = {}, onto = {}, pairs = clash?.map((c) => new Set(c.map(([i, j]) => i * 999 + j))); let clock = 0;
  for (const n in lines) { tracks[n] = track(lines[n], lines[n].next === n); here[n] = []; onto[n] = {}; }
  shared.forEach((z, k) => z.forEach(([n, a, b], e) => here[n].push({ k, a, b, e })));
  const mine = (t, z) => taken[z.k].some((c) => c.t === t && (!pairs || c.z === z)), bars = (p, q) => p.k === q.k && (!pairs || pairs[p.k].has(p.e * 999 + q.e)), free = (t, z) => taken[z.k].every((c) => c.t === t || !bars(z, c.z));
  const lay = (a, a0, a1, b, b0, b1) => { const m = (onto[a][b] ??= new Float32Array(Math.ceil(tracks[a].length) + 2).fill(NaN)); for (let i = Math.ceil(a0); i <= a1; i++) m[i] = b0 + ((i - a0) / (a1 - a0)) * (b1 - b0); }; // for every metre of a the place on b
  for (const [a, a0, a1, b, b0, b1] of follow) { lay(a, a0, a1, b, b0, b1); if (a !== b && b1 > b0) lay(b, b0, b1, a, a0, a1); }
  const rests = (T) => !(T.stops[0] < T.size.front + 40); // does it wait at the start of its line? Not with its first stop right there: the 15 stood across the arch, the way into the Praça do Comércio, and 29 m on once more
  const lead = (T, from, to) => { const d = to - from; return T.loop ? ((d % T.length) + T.length) % T.length : d; }; // metres from one place on to the other
  const within = (t, z) => { const { loop, length } = tracks[t.line]; return (t.s > z.a && t.s < z.b) || (loop && ((z.a < 0 && t.s > z.a + length) || (z.b > length && t.s < z.b - length))); }; // a stretch may reach over the seam of a round line: without that its owner lost it there for a metre
  const nextStop = (T, s) => { const i = T.stops.findIndex((q) => q > s + .1); return i < 0 && T.loop && T.stops.length ? 0 : i; };
  for (const n in lines) {
    const T = tracks[n], many = Math.floor(T.length / lines[n].apart), first = 40 + 97 * Object.keys(lines).indexOf(n);
    for (let i = 0; i < many; i++) {
      const t = { line: n, s: (first + i * T.length / many) % T.length, v: 0, stop: 0, stands: 0, hold: 0, doors: 0, brakes: false, went: 0 };
      for (let again = true; again; ) { again = false; for (const z of here[n]) if (within(t, z)) { t.s = z.b + .5; again = true; } } // nobody starts where only one has room
      if (T.loop) t.s %= T.length; else if (t.s > T.length - 30) continue;
      if (trams.some((o) => { const [x, y] = T.at(t.s), [a, b] = tracks[o.line].at(o.s); return Math.hypot(x - a, y - b) < T.size.front + tracks[o.line].size.front + SPACE + 1; })) continue;
      t.stop = nextStop(T, t.s); trams.push(t);
    }
  }

  // where o stands on t's line: on the same line or on the same rails, else null
  function on(o, line) {
    if (o.line === line) return o.s;
    const m = onto[o.line][line], i = Math.round(o.s), p = m?.[i]; return p >= 0 ? p + o.s - i : null;
  }
  // the next tram in front on these rails: metres from middle to middle, less both ends
  function ahead(t) {
    const T = tracks[t.line]; let best = Infinity, o = null;
    for (const q of trams) if (q !== t) { const s = on(q, t.line); if (s === null) continue; const far = lead(T, t.s, s), d = far - T.size.front - tracks[q.line].size.back; if (far > 0 && d < best) { best = d; o = q; } }
    return { room: best, o };
  }
  const way = (t, z, first) => first.room - lead(tracks[t.line], t.s, z.b) > SPACE + tracks[t.line].size.back; // is there room for it behind the meeting place? Otherwise two queues lock each other for ever

  // where the middle of the nose is when the tram stands at s, and which way it looks: in a bend it swings out beside the rails
  const nose = (T, s) => { const { front, hold } = T.size, a = T.at(s + hold[0]), b = T.at(s + hold[1]), l = Math.hypot(a[0] - b[0], a[1] - b[1]), u = [(a[0] - b[0]) / l, (a[1] - b[1]) / l]; return { at: [a[0] + u[0] * (front - hold[0]), a[1] + u[1] * (front - hold[0])], u }; };
  // its parts from the front: the middle of the front end, which way it looks, how long; near.js sets them the same way
  const bodies = (T, s) => (T.size.middle ? three(T, s) : chain(T, s)), to = ([a, b], [c, d]) => { const l = Math.hypot(c - a, d - b); return [(c - a) / l, (d - b) / l]; };
  const three = (T, s) => { const { front, back, hold, middle: m } = T.size, [x, y] = T.at(s), u = to(T.at(s - .95), T.at(s + .95)), F = [x + u[0] * m, y + u[1] * m], R = [x - u[0] * m, y - u[1] * m], v = to(F, T.at(s + hold[0])), w = to(T.at(s - hold[0]), R); return [[[F[0] + v[0] * (front - m), F[1] + v[1] * (front - m)], v, front - m], [F, u, 2 * m], [R, w, back - m]]; };
  const chain = (T, s) => { const { at, u } = nose(T, s), { front, back, tail = [] } = T.size, all = [[at, u, front - (tail[0]?.[0] ?? -back)]]; tail.forEach(([from, to], i) => { const [[a, b], v, l] = all[i], J = [a - v[0] * l, b - v[1] * l], q = T.at(s + to), n = Math.hypot(J[0] - q[0], J[1] - q[1]); all.push([J, [(J[0] - q[0]) / n, (J[1] - q[1]) / n], from - (tail[i + 1]?.[0] ?? -back)]); }); return all; };
  // metres that are free in front of it, at most LOOK, until somebody on foot or a car: [x, y, how wide to each side (.35: a person)]
  let guests = []; const person = (t) => guests.reduce((d, g) => Math.min(d, one(t, g)), Infinity);
  function one(t, visitor) {
    const wide = HALF + (visitor[2] ?? .35);
    const T = tracks[t.line], { front, back } = T.size, [x, y] = T.at(t.s);
    if (Math.hypot(visitor[0] - x, visitor[1] - y) > LOOK + front + 3) return Infinity;
    const seen = (s) => bodies(T, s).map(([[a, b], u, l]) => { const f = visitor[0] - a, g = visitor[1] - b; return [f * u[0] + g * u[1], Math.abs(f * u[1] - g * u[0]), l]; }), under = ([f, g, l]) => f <= 0 && f > -l && g < HALF, now = seen(t.s), [along, off] = now[0], beside = along <= 0 && along > -front - back && off < wide;
    if (now.some((q) => under(q) && q[1] < HALF - .1)) return Infinity; // already within the body: it does not wait for them, they would lock each other
    for (let d = 0; d <= LOOK; d += .5) { const all = seen(t.s + d); if ((!beside && Math.hypot(all[0][0], all[0][1]) < wide) || all.some((q, i) => under(q) && (!under(now[i]) || q[1] < now[i][1] - .03))) return d; } // a part they already touch goes by, unless it swings further in; the next one may still reach them
    // the nose, or in a bend a side, which swings in behind the nose, or the tail out
    return Infinity;
  }

  // visitor: null, one [x, y] or a list of them
  function step(dt, visitor = null) {
    guests = !visitor ? [] : typeof visitor[0] === 'number' ? [visitor] : visitor;
    // a meeting place belongs to a tram until its middle has left; a free one goes to one that is about to need it and has room behind it
    clock += dt;
    taken.forEach((c, k) => { if (c.length) taken[k] = c.filter(({ t, z: own }) => (pairs ? [own] : here[t.line].filter((z) => z.k === k)).some((z) => here[t.line].includes(z) && (within(t, z) || lead(tracks[t.line], t.s, z.a) < 30 && lead(tracks[t.line], t.s, z.a) >= 0))); });
    const first = new Map(), want = [];
    for (const t of trams) {
      const f = ahead(t); first.set(t, f);
      if (t.stands > 0 && t.stands < DWELL - 2) continue;
let next = null; // only the first one that is not its own yet: who holds the second and waits for the first locks others
      for (const z of here[t.line]) if (!mine(t, z)) { const d = within(t, z) ? 0 : lead(tracks[t.line], t.s, z.a); if (d < LOOK && d >= 0 && !(next?.d <= d)) next = { z, d, t }; }
      if (t.asks?.z !== next?.z) t.asks = next && { z: next.z, at: clock };
      if (next && way(t, next.z, f)) want.push(next);
    }
    want.sort(pairs ? (p, q) => p.t.asks.at - q.t.asks.at || p.d - q.d : (p, q) => p.d - q.d);
    want.forEach((w, i) => { w.waits = !free(w.t, w.z) || want.slice(0, i).some((o) => o.waits && bars(w.z, o.z)); if (!w.waits) taken[w.z.k].push(w); });
    for (const t of trams) {
      const T = tracks[t.line], { pull = PULL, brake = BRAKE, hard = HARD } = T.size, was = t.v, who = person(t), waited = t.waits ?? 0; t.waits = 0; // waits: seconds it has stood before somebody or a car (ride.js, held)
      if (t.stands > 0) { // at a stop: doors, then on
        t.stands += dt;
        const [X, Y] = T.at(t.s), guest = t.doors === 1 && guests.some((g) => Math.hypot(g[0] - X, g[1] - Y) < GUEST); if (guest) t.until ??= clock + WAITS; // counted once a stop, or somebody who stays would hold it for ever
        const early = guest ? 0 : T.size.early ?? 0; if (t.until > clock && t.stands > STOP.shut - 1) t.stands = STOP.shut - 1;
        const q = t.stands > STOP.opened + 2 && t.stands < STOP.opened + 2 + early ? (t.stands += early) : t.stands;
        t.doors = q < STOP.open ? 0 : q < STOP.opened ? (q - STOP.open) / (STOP.opened - STOP.open) : q < STOP.shut ? 1 : q < STOP.gone ? 1 - (q - STOP.shut) / (STOP.gone - STOP.shut) : 0;
        t.brakes = true;
        if (q < DWELL) continue;
        t.stands = t.doors = 0; t.until = undefined;
      }
      if (who < SPACE + 6 && t.v < .05) { t.hold = AGAIN; t.v = 0; t.brakes = true; t.waits = waited + dt; t.car = !guests.some((g) => g[2] === undefined && one(t, g) <= who); continue; } // somebody stands in front: it waits, and two seconds longer
      if (t.hold > 0 && t.v < .05 && who === Infinity) { t.hold -= dt; continue; }
      let { room } = first.get(t);
      for (const z of here[t.line]) { const d = lead(T, t.s, z.a); if (d < LOOK && d >= 0 && !mine(t, z)) room = Math.min(room, d + SPACE - 1); } // it stops one metre before the meeting place
      const next = t.stop < 0 ? Infinity : lead(T, t.s, T.stops[t.stop]), end = T.loop ? Infinity : T.length - t.s, i = Math.max(0, Math.min(T.most.length - 1, Math.floor(t.s)));
      const most = Math.min(T.most[i], roomFor(next, brake), roomFor(room - SPACE, brake), roomFor(end, brake), roomFor(who - SPACE, 1.4));
      const onFoot = who < Infinity ? guests.reduce((d, g) => (g[2] === undefined ? Math.min(d, one(t, g)) : d), Infinity) : Infinity, need = onFoot < Infinity ? t.v * t.v / 2 / Math.max(.01, onFoot - .5) : 0; // who runs across right in front of it: it stops as hard as it must, or they were inside it
      t.v += Math.max(-(who < Infinity ? Math.max(who < onFoot ? hard : FOOT, need) : brake * 1.5) * dt, Math.min(pull * dt, most - t.v));
      if (t.v < 1e-3) t.v = 0;
      t.s += t.v * dt;
      t.went += t.v * dt;
      t.brakes = t.v < was - .2 * dt || t.v === 0;
      if (next - t.v * dt < .06) { t.s = T.stops[t.stop]; t.v = 0; t.stands = 1e-3; t.stop = nextStop(T, t.s); }
      else if (end - t.v * dt < .06) { // the end: on the other line, as soon as its first metres are free. shortcut: it changes over in one picture; a turning loop when somebody can walk there
        if (t.rider) { t.v = 0; t.stands = 1e-3; continue; } // somebody rides along: doors open here first, it changes over when they are out
        const line = lines[t.line].next, N = tracks[line], { front } = N.size, s = front + .1, zones = here[line].filter((z) => s > z.a && s < z.b);
        t.v = 0;
        t.ends ??= clock; const wait = clock - t.ends < 20, near = guests.some((g) => { for (let q = 0; q <= 2 * front; q++) { const [a, b] = N.at(q); if (Math.hypot(g[0] - a, g[1] - b) < (wait ? front + 3 : HALF + (g[2] ?? .35))) return true; } return false; }); // it does not appear beside somebody; after 20 s only not on top of them, or who stays there holds up every tram behind it: they stood across the arch for good
        if (near || zones.some((z) => !free(t, z)) || trams.some((o) => { const q = o === t ? null : on(o, line); return q !== null && q < 20 + 2 * front; })) continue;
        for (const z of zones) taken[z.k].push({ t, z });
        Object.assign(t, { line, s, stands: rests(N) ? 1e-3 : 0, ends: undefined }); t.stop = nextStop(N, s);
      }
      if (T.loop && t.s >= T.length) t.s -= T.length;
    }
  }
  // ---------- for who waits at a stop (ride.js): s, the place of the stop on the line
  const PACE = 4.6; // m/s between two stops, by what the trams really need (check/rides.check.mjs)
  const between = (T, from, d) => T.stops.filter((q) => { const k = lead(T, from, q); return k > .05 && k < d - .1; }).length; // .05: a stop counts until one stands there (step() lands from .06 m), or the time drops by 20 s for a moment
  function coming(line, s) { // [{ t, d: metres, seconds }], the soonest first
    const T = tracks[line], P = T.loop ? null : Object.keys(lines).find((n) => n !== line && lines[n].next === line), list = [];
    for (const t of trams) {
      let d = t.line === line ? lead(T, t.s, s) : t.line === P ? tracks[P].length - t.s + s - T.size.front : -1; if (d < -.1) continue; d = Math.max(0, d);
      if (d < .1 && (t.stands > STOP.shut - 1 || (!t.stands && T.stops[t.stop] !== s))) { if (!T.loop) continue; d = T.length; } // its doors shut, or it is just leaving: the next one
      const halts = t.line === line ? between(T, t.s, d) : between(tracks[P], t.s, Infinity) + rests(T) + between(T, T.size.front, s - T.size.front);
      list.push({ t, d, seconds: d < .1 ? 0 : d / PACE + DWELL * halts + (t.stands > 0 ? DWELL - t.stands : 0) });
    }
    return list.sort((a, b) => a.seconds - b.seconds);
  }
  const eta = (line, s) => coming(line, s)[0]?.seconds ?? Infinity;
  // nobody waits for more than about two minutes: what is still far off goes on to a place nearer to the stop, `hidden` metres or more away from who waits, where the rails are free. True: one did
  function sooner(line, s, [x, y], hidden = 235, most = 110) {
    const T = tracks[line], c = coming(line, s)[0]; if (!c || c.seconds <= most || c.t.rider) return false;
    const { t } = c, far = (q, Q = T) => { const [a, b] = Q.at(q); return Math.hypot(a - x, b - y) > hidden; }; if (!far(t.s, tracks[t.line])) return false;
    for (const limit of [most, 150]) if (c.seconds > limit) for (let d = Math.min(c.d - 20, 600); d > 100; d -= 10) { // some stops in the hills have no hidden place so near: then a little longer
      const q = s - d, place = T.loop ? ((q % T.length) + T.length) % T.length : q; if (q < T.size.front && !T.loop) continue;
      if (d / PACE + DWELL * between(T, place, d) > limit - 10 || !far(place)) continue;
      const was = { ...t }; Object.assign(t, { line, s: place }); const [a, b] = T.at(place), clear = !here[line].some((z) => within(t, z)) && !guests.some((g) => Math.hypot(g[0] - a, g[1] - b) < T.size.front + 12) && !trams.some((o) => { if (o === t) return false; const [e, f] = tracks[o.line].at(o.s); return Math.hypot(e - a, f - b) < T.size.front + tracks[o.line].size.front + 12; });
      if (!clear) { Object.assign(t, was); continue; }
      Object.assign(t, { v: 0, stands: 0, hold: 0, doors: 0, until: undefined, asks: null, stop: nextStop(T, place) }); return true;
    }
    return false;
  }
  return { tracks, trams, step, taken, eta, sooner };
}
