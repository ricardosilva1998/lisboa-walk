// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The one key E: getting in and out of car, trams, buses and boats, with the line of text for it, which the menu draws (walk.hint). app/game.js puts it on the walk as walk.enter; each kind of vehicle calls walk.enter.add(v) once and has no key, no text and no walk.beforeDraw of its own. v:
//   offer(x, y, z)   four times a second on foot: null, or { door: [x, y, z], line, go() }. door: a free point just outside the door. far: metres to the vehicle, when door is not where it is (trams and buses: the visitor's own feet). at: [x, y], the point of the vehicle nearest to the visitor. What the visitor faces is offered first, the nearest of it; then a notice; then what is beside or behind. line: [{ key, text, more, done }], done: E has been pressed and holds. Without door it is only a notice; go, if it has one, is what E does then; due: it matters at this moment (step aside, it is coming), not in some minutes
//   inside, step(now)   step runs before every picture, on foot too, and moves walk.camera while inside is true
//   mode   'ride' or 'car', a name in MODES of app/keys.js: whose keys the menu shows on board
//   passing(x, y)   may be left out: the name of one that drives by, null without
//   line(), leave()   on board: what to show, or null, and what E does. The vehicle finds its own spot and ends in walk.land
//   out()   off at once, without a spot: somebody chose another place on the map
const HIGH = 1.5, STEP = .08;      // metres: more than HIGH up or down is another level. STEP: shut() feels 5 cm round a point, so no wall fits between two of them

export function addEnter(walk, city) {
  const all = []; let said = '', looked = 0, own = false;
  const say = (parts, mode = null, due = false) => { const now = JSON.stringify([parts, mode, due]); if (now === said || !walk.hint) return; said = now; walk.hint(parts, mode, due); };      // walk.hint: menu/controls.js. Told only when something changes; mode: null on foot; due: now is the moment for this line, nothing else may stand beside it
  const busy = () => walk.paused || !!(document.querySelector('dialog[open]') || document.activeElement?.shadowRoot?.querySelector('dialog[open]'));
  const theirs = f => { own = true; try { f(); } finally { own = false; } };      // the vehicle's own code runs: the walk.land in which it ends must not throw it out once more
  const open = ([x, y, z], [a, b, c]) => {      // no wall between feet and door, by the walk's own answers
    const T = city.town, n = Math.ceil(Math.hypot(a - x, b - y) / STEP); if (Math.abs(c - z) > HIGH) return false;
    for (let i = 1; i <= n; i++) { const k = i / n, X = x + (a - x) * k, Y = y + (b - y) * k; if (T.detailed(X, Y) ? !city.free(X, Y) : T.shut(X, Y, z + (c - z) * k)) return false; } return true; };
  const best = () => { const at = [...walk.at(), walk.feet], e = walk.camera.matrixWorld.elements, far = ({ door: [x, y], far: d = Math.hypot(x - at[0], y - at[1]) }) => d, offers = all.map(v => v.offer(...at)).filter(Boolean), doors = offers.filter(o => o.door).sort((a, b) => far(a) - far(b));
    const faced = o => { if (!o.at || far(o) < .3) return true; const X = o.at[0] - at[0], Y = o.at[1] - at[1]; return X * -e[8] + Y * e[10] > .5 * Math.hypot(X, Y) * Math.hypot(e[8], e[10]); };      // within 60 degrees of the look; right against it the direction means nothing
    const near = doors.find(o => faced(o) && open(at, o.door)), note = offers.find(o => !o.door); if (near || note?.go) return near ?? note;
    const beside = doors.find(o => open(at, o.door)); return note && beside ? { ...beside, line: [...note.line, ...beside.line ?? []] } : beside ?? note ?? null; };      // a notice for which E does nothing leaves E to the door beside: "Your car is in the way of the 28", E Drive
  function press() {      // what E does; true when it did something. Also for the car's controller
    if (busy()) return false; const on = all.find(v => v.inside); if (on) { theirs(() => on.leave()); return true; }
    const o = best(); if (!o?.go) return false; walk.keys.clear(); theirs(() => o.go()); return true; }
  addEventListener('keydown', e => { if (e.code !== 'KeyE' || e.repeat || e.metaKey || e.ctrlKey || e.altKey || !press()) return; e.preventDefault(); e.stopImmediatePropagation(); });      // not in the capture phase: what the open menu keeps for itself never comes here. A press that did something goes no further, or the lift in Cristo Rei would take it too
  addEventListener('blur', () => { if (walk.paused) say(null, all.find(v => v.inside)?.mode); });      // walk.pause sends it: no line over the menu, but whoever sits in the tram still does
  walk.beforeDraw(now => {
    theirs(() => { for (const v of all) v.step(now); }); const on = all.find(v => v.inside); if (on) { looked = 0; const parts = on.line(); say(parts, on.mode, !!parts); return true; }
    if (now - looked > 250) { looked = now; const o = best(); say(o?.line ?? null, null, !!o?.line && !!(o.door || o.due)); } return false; });
  return { add: v => { all.push(v); }, press, passing: () => busy() || all.some(v => v.inside) ? null : all.map(v => v.passing?.(...walk.at())).find(Boolean) ?? null, out() { if (own) return; for (const v of all) if (v.inside) theirs(() => v.out()); } };
}
