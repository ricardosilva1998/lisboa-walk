// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Riding: the visitor's eye hangs on a vehicle, gets on at an open door, gets off at a free spot beside it. No page in here: near.js brings the vehicles, board.js the page (app/enter.js), check/rides.mjs tries every stop without a browser.
import * as THREE from 'three';

// seat: the eye (x right, y over the rail, z back) and which way it looks first (degrees to the left); doors: metres in front of the middle, the exit first; half: from the middle to the side; walk: where there is room to stand [left, front, right, back]; floors: from which z on the floor is how high (the tram's is 20 cm lower under the beams of its doorways: one ducks). Both keep the eye 14 cm from everything: check/headroom.py
export const RIDES = { 28: { seat: [.86, 1.95, -.301], turn: 14, doors: [-3.25, 3.25], half: 1.25, walk: [[-.4, -3.45, .4, -2.9], [.02, -3, .22, -1.8], [-.3, -1.9, .3, 2.4], [-.2, 2.3, .2, 2.95], [-.4, 2.85, .4, 3.35]], floors: [[-9, .75], [-3.05, .55], [-2.2, .75], [2.2, .55], [3.1, .75]] }, b12: { seat: [.9, 1.56, -.43], turn: 14, doors: [-.685, 4.89], half: 1.25, walk: [[-.05, -5.15, .9, -4.4], [.1, -4.45, .3, -3.6], [-.1, -3.75, .28, -2.6], [-.1, -2.7, .1, 4.75], [-.1, .3, .9, 1.2], [-.6, .75, .9, 1.15]], floors: [[-9, .362], [1.59, .622]] } };
export const TURN = { 736: 3300, 728: 2560, 759: 2700 }; // buses drive a loop: metres from its start where the sign changes to the other end of the line
const NAMES = { '28_west': '28 Prazeres', '28_east': '28 Martim Moniz', 12: '12 Martim Moniz', 25: '25 Pç. Figueira', 736: ['736 Odivelas', '736 Cais do Sodré'], 759: ['759 Estação Oriente', '759 Restauradores'] };
export const title = (line, s) => { const n = NAMES[line] ?? line; return Array.isArray(n) ? n[s < TURN[line] ? 0 : 1] : n; };
const EYE = 1.62, PACE = 1.3; // the eye of who stands; metres a second inside, twice that with Shift
const PATIENT = 4; // seconds a vehicle stands before somebody until they are told
const REACH = 10, STOP = 11, LANE = 2.4; // metres: from a standing vehicle to who gets on, from a stop to who waits there (each of them gets on too); beside it, in a lane without room for a point outside its door
const NEVER = ['pool', 'block', 'rail', 'ballast', 'tram_up', 'stone'], ROAD = /asphalt|sett|tram|grass|green/; // kinds of ground: nobody can stand there; not where one gets off if there is pavement

// somebody inside a vehicle, in its own metres: sits, looks round, gets up with the first step and walks about where there is room
function somebody() {
  const at = new THREE.Vector3(), aim = new THREE.Vector3(), eye = new THREE.Vector3(), look = new THREE.Quaternion(), own = new THREE.Quaternion(), turned = new THREE.Euler(0, 0, 0, 'YXZ'); let R = null, stood = false;
  return {
    at, last: { eye, look }, get facing() { return [turned.y, turned.x]; },
    sit(of) { R = of; stood = false; turned.set(0, R.turn * Math.PI / 180, 0); at.set(...R.seat); },
    see(group) { group.updateMatrixWorld(true); eye.copy(at).applyMatrix4(group.matrixWorld); look.setFromRotationMatrix(group.matrixWorld).multiply(own.setFromEuler(turned)); return { eye, look }; },
    turn(x, y) { turned.y -= x; turned.x = Math.max(-1.3, Math.min(1.2, turned.x - y)); },
    // forward, right (-1 to 1) as one looks, fast, seconds. The first step gets up from the seat into the aisle; the eye follows softly, also over a step in the floor
    walk(f, r, fast, dt) {
      const { walk, floors } = R, gap = ([a, , c]) => Math.max(a - aim.x, aim.x - c, 0), room = (x, z) => walk.some(([a, b, c, d]) => x >= a && x <= c && z >= b && z <= d);
      if (f || r) {
        if (!stood) { stood = true; const [x, , z] = R.seat, far = Math.hypot; aim.set(...walk.map(([a, b, c, d]) => [Math.max(a, Math.min(c, x)), 0, Math.max(b, Math.min(d, z))]).sort((a, b) => far(a[0] - x, a[2] - z) - far(b[0] - x, b[2] - z))[0]); }
        const v = PACE * (fast ? 2 : 1) * dt / Math.hypot(f, r), s = Math.sin(turned.y), c = Math.cos(turned.y), x = aim.x + (c * r - s * f) * v, z = aim.z - (c * f + s * r) * v;
        if (room(x, aim.z)) aim.x = x;
        if (room(aim.x, z)) aim.z = z; else if (Math.abs(z - aim.z) > .4 * v * Math.hypot(f, r)) { // the way on is narrower: slides sideways into it, instead of standing at a pole
          const [a, , c] = walk.filter(([, b, , d]) => z >= b && z <= d).sort((p, q) => gap(p) - gap(q))[0] ?? []; if (a !== undefined) { const to = Math.max(a, Math.min(c, aim.x)), s = Math.sign(to - aim.x) * Math.min(v, Math.abs(to - aim.x)); if (room(aim.x + s, aim.z)) aim.x += s; if (room(aim.x, z)) aim.z = z; /* at once: turned a hair off the line, the next step would leave it again */ } }
      }
      if (stood) { aim.y = floors.findLast(([z]) => aim.z >= z)[1] + EYE; at.lerp(aim, 1 - Math.exp(-dt * 9)); }
    },
  };
}

// all: the vehicles of near.js; run: run.js; tick(): time goes on (nothing else moves it while somebody rides, or eye and vehicle shake); pose(o): puts o in its place, false without ground; ready(o): is there ground in front of it?
export function riding({ all, run, tick, pose, ready }) {
  const { tracks } = run, side = (o, f, r) => [o.p[0] + o.u[0] * f + o.u[1] * r, o.p[1] + o.u[1] * f - o.u[0] * r], can = (o) => RIDES[o.n] && o.p && o.car?.group.visible;
  const last = (t) => { const T = tracks[t.line]; return !T.loop && T.length - t.s < .1; }; // the end of its line: all get off
  // where somebody at x, y is, seen from o: metres in front of its middle, to the right of it (its doors are there), and from its nearest side; at: that nearest point
  const seen = (o, x, y) => { const { front, back } = tracks[o.t.line].size, X = x - o.p[0], Y = y - o.p[1], f = X * o.u[0] + Y * o.u[1], r = X * o.u[1] - Y * o.u[0]; const h = RIDES[o.n].half; return { f, r, far: Math.hypot(Math.max(f - front, -back - f, 0), Math.max(Math.abs(r) - h, 0)), at: side(o, Math.max(-back, Math.min(front, f)), Math.max(-h, Math.min(h, r))) }; };
  // the way on foot from there to its door side: straight, round a bollard, or round one of its ends. free(x, y, top) as for spot(). True: nothing is between. The door point lies clear of the wall near.js puts round it (AIR)
  function way(o, x, y, z, free) {
    const { doors, half } = RIDES[o.n], { front, back } = tracks[o.t.line].size, { f, r } = seen(o, x, y), low = Math.min(...doors), high = Math.max(...doors), out = half + .4;
    const slot = [0, 1, 2, 3, 4].some((k) => !free(...side(o, f, r + Math.sign(r) * k * .08), z + 1.1)); // a wall right at one's back: some streets have a second, unseen one 29 cm in front of the houses, and who is set down between the two may step out
    const on = (list) => { let [X, Y, Z] = [x, y, z], first = slot; for (const [a, b] of list) { const n = Math.ceil(Math.hypot(a - X, b - Y) / .08); for (let i = 1; i <= n; i++) { const g = free(X + (a - X) * i / n, Y + (b - Y) * i / n, Z + 1.1); if (g && !NEVER.slice(0, 2).includes(g.kind) && Math.abs(g.z - Z) < .35) Z = g.z; else if (!first || i > 4) return false; } [X, Y] = [a, b]; first = false; } return true; }; // 8 cm a step: no railing fits between two of them.
    const goals = [Math.max(low, Math.min(high, f)), ...doors], ends = [front + 1, -back - 1].sort((a, b) => Math.abs(a - f) - Math.abs(b - f));
    if (r >= half) for (const g of goals) for (const list of [[], [side(o, f, (r + out) / 2)], [side(o, f, out)], ...[.9, -.9].map((s) => [side(o, f + s, r), side(o, f + s, Math.max(out, r - 1.2))])]) if (on([...list, side(o, g, out)])) return true; // straight; first a step away from the house wall, a straight way scrapes along the shopfronts; or a step to the side, round a bollard
    for (const e of ends) for (const list of r < half ? [[side(o, e, half + 1)], [side(o, e, -half - 1), side(o, e, half + 1)]] : [[side(o, e, half + 1)]]) { const g = side(o, e > 0 ? high : low, out); if ((r >= half || list.length > 1 || f > front || f < -back) && on([...list, g])) return true; }
    if (r < half || free(...side(o, goals[0], out), z + 1.1)) return false; // a lane too narrow for a point outside its doors: from close by, or to its corner 2 m past a door
    return Math.hypot(Math.max(low - f, f - high, 0), r - half) < LANE || [low - 2, high + 2].some((g) => on([side(o, g, half + .8)]) || on([side(o, g, out)]));
  }
  const me = somebody(); let on = null, want = false, from = 0, moved = 0, since = 0; // from: how far it had gone when somebody got on; since when it has not moved
  const seat = () => me.see(on.car.group);

  // a free spot to stand: pavement before road, close to a door before far, no rails and no bus within reach, nothing between it and the door. free(x, y, top): { z, kind } where somebody can stand, else null; leads(x, y, z): can one walk on from there?
  function spot(o, free, leads = () => true) {
    const { doors, half } = RIDES[o.n], list = [], tried = new Map();
    const at = (x, y) => { const k = `${x.toFixed(2)},${y.toFixed(2)}`; if (!tried.has(k)) { const g = free(x, y, o.z + 1.1); tried.set(k, g && !NEVER.includes(g.kind) && Math.abs(g.z - o.z) < 1 ? g : null); } return tried.get(k); };
    doors.forEach((door, n) => { for (let f = -6; f <= 6; f += .5) for (let r = half + .3; r < 8; r += .3) list.push({ door, f: door + f, r, cost: n * .5 + Math.abs(f) + Math.abs(r - half - .8) }); });
    list.sort((a, b) => a.cost - b.cost); // first pavement on the level of the rails; then also the road and a step; last, in a lane as narrow as the tram, beside its very side, also further along it than the door (Calçada de São Vicente: a wall right at the door)
    for (const pass of [0, 1, 2]) for (const c of list) {
      const [x, y] = side(o, c.f, c.r), g = at(x, y); if (!g || (!pass && (ROAD.test(g.kind) || Math.abs(g.z - o.z) > .3))) continue;
      if (Object.values(tracks).some((T) => near(T, x, y) < (pass > 1 ? 1.5 : T.size.fast ? 1.8 : 1.65))) continue;
      if ([0, 1, 2, 3, 4, 5, 6, 7].some((i) => { const h = at(x + (pass > 1 ? .2 : .35) * Math.cos(i * Math.PI / 4), y + (pass > 1 ? .2 : .35) * Math.sin(i * Math.PI / 4)); return !h || Math.abs(h.z - g.z) > .2; })) continue;
      const [a, b] = side(o, pass > 1 ? c.f : c.door, half + .3), n = Math.ceil(Math.hypot(x - a, y - b) / .3); let z = null, shut = false;
      for (let i = 0; i <= n && !shut; i++) { const h = i === n ? g : at(a + (x - a) * i / n, b + (y - b) * i / n); shut = !h || (z !== null && Math.abs(h.z - z) > .35); z = h?.z; }
      if (!shut && leads(x, y, g.z)) return { x, y, z: g.z, kind: g.kind, pass };
    }
    return null;
  }
  // metres from a point to the middle of a line
  function near(T, x, y) {
    T.cells ??= T.points.reduce((m, [a, b], i) => { if (!i) return m; const [p, q] = T.points[i - 1], n = Math.ceil(Math.hypot(a - p, b - q) / 5) || 1; for (let k = 0; k <= n; k++) { const c = `${Math.floor((p + (a - p) * k / n) / 10)},${Math.floor((q + (b - q) * k / n) / 10)}`; (m.get(c) ?? m.set(c, new Set()).get(c)).add(i); } return m; }, new Map());
    let best = Infinity; const X = Math.floor(x / 10), Y = Math.floor(y / 10);
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const k of T.cells.get(`${X + i},${Y + j}`) ?? []) { const [p, q] = T.points[k - 1], [a, b] = T.points[k], u = a - p, v = b - q, t = Math.max(0, Math.min(1, ((x - p) * u + (y - q) * v) / (u * u + v * v || 1))); best = Math.min(best, Math.hypot(x - p - t * u, y - q - t * v)); }
    return best;
  }

  return {
    get on() { return on; }, get want() { return want; }, spot, near,
    // the vehicle somebody at x, y, z could get on now, the nearest first: { o, far: metres }
    open(x, y, z, free) {
      const near = all.filter((o) => can(o) && o.t.stands > 0 && o.t.doors > .9 && !last(o.t)).map((o) => [seen(o, x, y).far, o]).filter(([d]) => d < REACH).sort((a, b) => a[0] - b[0]);
      for (const [far, o] of near) { // the way costs some milliseconds: kept for two seconds while who asks and the vehicle stand still
        const w = o.way, now = performance.now(); if (!w || w.s !== o.t.s || now - w.now > 2000 || Math.hypot(x - w.x, y - w.y) > .3) o.way = { x, y, s: o.t.s, now, free: way(o, x, y, z, free) }; if (o.way.free) return { o, far, at: seen(o, x, y).at };
      } return null;
    },
    // it still stands where it was when E was offered, its doors shutting: who pressed a moment late gets on all the same
    late: (o) => can(o) && o.t.stands > 0 && !last(o.t),
    // what comes to the stop where somebody stands: [{ line, name, seconds }], the soonest first; what would take too long comes nearer, unseen, once somebody really waits (stays)
    waiting(x, y, stays) {
      const list = [];
      for (const line in tracks) { const T = tracks[line]; if (!RIDES[T.kind]) continue; let at = null, best = STOP; for (const s of T.loop ? T.stops : [T.size.front + .1, ...T.stops]) { const [a, b] = T.at(s), d = Math.hypot(a - x, b - y); if (d < best) { best = d; at = s; } } if (at !== null) { if (stays) run.sooner(line, at, [x, y]); const seconds = run.eta(line, at); if (seconds < Infinity) list.push({ line, name: title(line, at), seconds, open: !seconds && all.some((o) => o.t.line === line && o.t.s === at && o.t.stands > 0 && o.t.doors > .9) }); } }
      return list.sort((a, b) => a.seconds - b.seconds);
    },
    get(o) { on = o; want = false; o.t.rider = true; from = moved = o.t.went; since = performance.now(); me.sit(RIDES[o.n]); seat(); },
    // somebody at x, y stands in the way of what comes to the stop there: it halts 4 m before them and never gets to the stop. The line's name, or null
    blocked(x, y, line) {
      const T = tracks[line], { front } = T.size, i = T.loop ? T.length : 0, stop = T.stops.find((s) => { const [a, b] = T.at(s); return Math.hypot(a - x, b - y) < 20; }); if (stop === undefined) return false;
      return all.some((o) => { if (!o.p || o.t.line !== line || o.t.stands > 0) return false; const left = i ? (((stop - o.t.s) % i) + i) % i : stop - o.t.s; if (left < .1 || left > 40) return false;
        for (let d = 0; d < Math.min(25, left + 4); d += .5) { const [a, b] = T.at(o.t.s + front + d); if (Math.hypot(a - x, b - y) < 1.8) return true; } return false; }); // 1.8: half a vehicle, half a person, and what the nose swings out in a bend
    },
    // one that has stood for more than PATIENT seconds before who stands at x, y, or before the car: { n: '28', car, seconds, at: the middle of its nose }, or null. 15 m from its nearest side. Both would wait for ever
    held(x, y) { const o = all.find((o) => o.p && o.t.waits > PATIENT && seen(o, x, y).far < 15); return o ? { n: title(o.t.line, o.t.s).split(' ')[0], car: o.t.car, seconds: o.t.waits, at: side(o, tracks[o.t.line].size.front, 0) } : null; },
    // the line of one that drives by, close enough to be noticed: '28', or null
    passing(x, y) { const o = all.find((o) => can(o) && o.t.v > 1 && seen(o, x, y).far < 25); return o ? title(o.t.line, o.t.s).split(' ')[0] : null; },
    // one right beside somebody at a stop that cannot be got on: { name, left: it has just been there, or drives another way }. null: none, or it still comes to this stop
    beside(x, y) {
      const close = (T, s) => { const [a, b] = T.at(s); return Math.hypot(a - x, b - y) < STOP; };
      for (const [far, o] of all.filter((o) => can(o)).map((o) => [seen(o, x, y).far, o]).sort((a, b) => a[0] - b[0])) {
        const { t } = o, T = tracks[t.line]; if (far > 4) return null; if (t.stands > 0 && (t.stands < 10 || t.doors > .9)) continue; // it opens its doors, or they are open
        const left = T.stops.some((s) => { const d = T.loop ? (t.s - s + T.length) % T.length : t.s - s; return d >= 0 && d < 25 && close(T, s); });
        if (left || (t.v < 1 && !(t.stop >= 0 && close(T, T.stops[t.stop])))) return { name: title(t.line, t.s), left };
      } return null;
    },
    name: (o) => title(o.t.line, o.t.s),
    turn: (x, y) => me.turn(x, y),
    walk: (f, r, fast, dt) => me.walk(f, r, fast, dt),
    get at() { return me.at; }, get facing() { return me.facing; }, // for tests
    ask() { want = !want; },
    // the stop where E lets out: the one where it stands until its doors shut (not where one has just got on), else the next one; what the map can draw; the place `metres` ahead on the line, for loading
    next: () => { const T = on && tracks[on.t.line]; if (!T) return ''; const { t } = on, i = t.stands > 0 && t.went > from + 1 && (t.stands < 10 || t.doors > .9) ? T.stops.findIndex((s) => Math.abs(s - t.s) < .1) : -1; return i >= 0 ? T.names[i] || 'this stop' : t.stop < 0 ? T.last : T.names[t.stop]; },
    get line() { const T = on && tracks[on.t.line]; return T ? { name: title(on.t.line, on.t.s), points: T.points, stops: T.stops.map((s, i) => ({ at: T.at(s), name: T.names[i] })) } : null; },
    ahead: (metres) => on && tracks[on.t.line].at(on.t.s + metres),
    // before every picture: time goes on, the eye follows. Without ground in front the city waits
    step() {
      const { t } = on; if (t.went !== moved || t.stands > 0) { moved = t.went; since = performance.now(); }
      if (!on.car) return me.last; if (ready(on)) { tick(); pose(on); } return seat();
    },
    // is it time to get off? Doors open where somebody asked for it (not where they got on), or at the end of the line; or it has stood for 8 s between stops, a car on the rails perhaps
    get due() { if (!on) return false; const { t } = on; return t.stands > 0 ? t.doors > .9 && ((want && t.went > from + 1) || last(t)) : want && performance.now() - since > 8000; },
    leave() { if (on) on.t.rider = false; on = null; want = false; },
  };
}
