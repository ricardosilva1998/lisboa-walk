// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Getting on, riding and getting off in the page. app/enter.js has the key E, the line of text and the time before every picture; here is what it asks a vehicle (its head says what). ride.js does the rest
// where somebody can stand (the page's own rule for landing, walk.spot, but on the level of the tram, not on a roof or bridge over it) and whether one can walk on from there. city: null without a page
export function feet(T, city) {
  const free = (x, y, top) => { if (T.detailed(x, y)) { const s = T.under(x, y, top), z = T.ground(x, y); return s && (!city || city.free(x, y)) ? { z, kind: s.kind } : null; } const s = T.under(x, y, top); return s && !T.shut(x, y, s.z) ? s : null; };
  const leads = (x, y, z) => { if (T.detailed(x, y)) return true; let ways = 0; for (let i = 0; i < 8 && ways < 2; i++) { let p = [x, y, z]; for (let k = 0; k < 60; k++) p = T.step(p[0], p[1], Math.cos(i * Math.PI / 4) * .1, Math.sin(i * Math.PI / 4) * .1, p[2], () => false) ?? p; if (Math.hypot(p[0] - x, p[1] - y) > 4) ways++; } return ways > 1; };
  return { free, leads };
}
const KEEP = 20; // metres one may walk from where E was pressed early: stepping aside for the tram is not leaving
const time = (s) => (s < 5 ? 'is coming' : s < 90 ? `${Math.max(1, Math.round(s / 10)) * 10} sec` : `${Math.round(s / 60)} min`);

// one for the whole visit, the place behind it opens and closes: enter.js has no way to take a vehicle out again
let here = null, known = false; // here: { r: ride.js, tried, full, still, was }
export function addBoard(walk, r) { // null without the module (app/enter.js): then nobody gets on
  if (!walk?.enter) return null;
  const me = (here = { r, offered: null, early: null, tried: 0, full: -1e4, still: [0, 0, 0], was: 0 });
  if (!known) { known = true; walk.enter.add(vehicle(walk)); document.addEventListener('mousemove', (e) => { const canvas = walk.renderer?.domElement; if (!here?.r.on || walk.paused || (document.pointerLockElement !== canvas && !(e.buttons & 1 && e.target === canvas))) return; const k = .0018 * (walk.mouse ?? 1); here.r.turn(e.movementX * k, e.movementY * k); }); }
  return { dispose() { r.leave(); if (here === me) here = null; } };
}
function vehicle(walk) {
  const { camera: C } = walk;
  function off() { // beside the door, looking the way the tram looks. No spot: stay on, the next stop has one
    const { r } = here, o = r.on, { free, leads } = feet(globalThis.city.town, globalThis.city), q = r.spot(o, free, leads); if (!q) return false;
    const [u, v] = o.u; r.leave(); walk.keys.clear(); walk.land({ x: q.x, y: q.y, z: q.z + .5, look: [q.x + u * 9, q.y + v * 9, q.z + 1.6] }); return true;
  }
  return {
    offer(x, y, z) {
      if (!here) return null; const { r } = here, now = performance.now(); if (Math.hypot(x - here.still[0], y - here.still[1]) > 1.5) here.still = [x, y, now];
      const { free } = feet(globalThis.city.town, globalThis.city), w = r.open(x, y, z, free), was = here.offered, go = (o) => () => { here.offered = here.early = null; r.get(o); };
      if (here.early && Math.hypot(x - here.early.at[0], y - here.early.at[1]) > KEEP) here.early = null; // walked away
      if (w && here.early?.line === w.o.t.line) { here.early = null; walk.keys.clear(); r.get(w.o); return null; } // E was pressed before it stood
      if (w) { const { o, far, at } = w; here.offered = { o, far, near: at, at: [x, y], stop: o.t.s }; return { far, at, door: [x, y, z], line: [((n) => ({ key: 'E', text: `Get on the ${n[0]}`, more: n.slice(1).join(' ') }))(r.name(o).split(' '))], go: go(o) }; } // ride.js has looked at the way, also round the end of a tram: app/enter.js, which only knows straight ones, need not. far: for when it chooses between a car and a tram
      if (was && was.o.t.s === was.stop && r.late(was.o) && Math.hypot(x - was.at[0], y - was.at[1]) < 1) return { far: was.far, at: was.near, door: [x, y, z], line: null, go: go(was.o) }; here.offered = null; // its doors are shutting: no text any more, but E still works
      const list = r.waiting(x, y, now - here.still[2] > 6000); const { early } = here, done = !!early || undefined, it = early ? list.find((q) => q.line === early.line) : list[0]; const h = r.held(x, y), held = h && { line: [{ text: h.car ? `Your car is in the way of the ${h.n}` : `Step aside, so that the ${h.n} can pass` }], due: true }; if (!it && !early) return held;
      const n = early?.n ?? it.name.split(' ')[0], line = early?.line ?? it.line, ask = () => { here.early = here.early ? null : { line, n, at: [x, y] }; }, stands = it?.seconds === 0, e = early ? { key: 'E', text: 'Stay here' } : { key: 'E', text: `Get on the ${n}${stands ? '' : ' when it stops'}` }; // E before it stands: one gets on by oneself when its doors open; E once more takes it back
      if (r.blocked(x, y, line)) return { line: [{ text: `Step aside, so that the ${n} can reach the stop`, done }, e], due: true, go: ask };
      if (held && !early) return held;
      if (early) return { line: [{ text: !it || it.open ? `You will get on the ${n} when it stops` : stands ? `The ${n} is here, you will get on` : it.seconds < 5 ? `The ${n} is coming, you will get on` : `The ${n} comes in ${time(it.seconds)}, you will get on`, done }, e], due: true, go: ask };
      const by = stands ? null : r.beside(x, y), [m, ...to] = by?.name.split(' ') ?? []; // a tram right beside one, and the line speaks of minutes: say what that one does
      return { line: [...(by ? [{ text: by.left ? `This ${m} is leaving` : list.some((q) => q.name.split(' ')[0] === m) ? `This ${m} goes to ${to.join(' ')}` : `This ${m} does not stop here` }] : []), ...list.slice(0, by ? 2 : 3).map((q) => ({ text: q.name, more: q.seconds === 0 ? 'is here' : time(q.seconds) })), ...(it.open ? [] : [e])], due: it.seconds < 5, go: it.open ? null : ask }; // open: it stands here, but a wall or a railing is between
    },
    mode: 'ride', passing: (x, y) => here?.r.passing(x, y) ?? null, get inside() { return !!here?.r.on; },
    step(now) {
      if (!here?.r.on) return; const { r } = here;
      if (r.due && now - here.tried > 500) { here.tried = now; if (off()) return; here.full = now; } // one search in half a second: it takes some milliseconds
      const k = walk.keys, dt = Math.min(.1, (now - here.was) / 1000); here.was = now; r.walk(k.has('f') - k.has('b'), k.has('r') - k.has('l'), k.has('run'), dt); // the page's own walking rests meanwhile
      const { eye, look } = r.step(); C.position.copy(eye); C.quaternion.copy(look); C.updateMatrixWorld();
    },
    line() {
      if (!here?.r.on) return null; const { r } = here, stop = r.next(); if (performance.now() - here.full < 6000) return [{ text: 'No room to get off here, at the next stop' }];
      return r.want ? [{ text: stop ? `Getting off at ${stop}` : 'Getting off at the next stop', done: true }, { key: 'E', text: 'Stay on' }] : [{ key: 'E', text: stop ? `Get off at ${stop}` : 'Get off at the next stop' }];
    },
    leave() { here?.r.ask(); }, out() { here?.r.leave(); },
  };
}
