// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The one key E: getting in and out of car, trams, buses and boats, with the line of text for it. app/game.js puts it on the walk as walk.enter; each kind of vehicle calls walk.enter.add(v) once and has no key, no text and no walk.beforeDraw of its own. v:
//   offer(x, y, z)   four times a second on foot: null, or { door: [x, y, z], line, go() }. door: a free point just outside the door. line: [{ key, text, more }]. Without door and go it is only a notice, shown when nobody offers a door
//   inside, step(now)   step runs before every picture, on foot too, and moves walk.camera while inside is true
//   line(), leave()   on board: what to show, or null, and what E does. The vehicle finds its own spot and ends in walk.land
//   out()   off at once, without a spot: somebody chose another place on the map
const CSS = `:host { all: initial; font: 600 22px/1.35 "Avenir Next Condensed", "Roboto Condensed", Bahnschrift, "HelveticaNeue-CondensedBold", "Arial Narrow", sans-serif-condensed, sans-serif; color: #f5f4ef; -webkit-font-smoothing: antialiased }
p { position: fixed; left: 50%; bottom: 12%; translate: -50%; z-index: 9; margin: 0; background: #101315d9; padding: 10px 18px; pointer-events: none; transition: opacity .2s; opacity: 0; max-width: 92vw } p.on { opacity: 1 }
kbd { font: inherit; font-weight: 700; padding: 0 .5em; background: #f5f4ef; color: #101315; border-radius: 2px; margin-right: 6px } span + span { margin-left: 22px } b { color: #f8b90f; margin-left: 6px }
@media (max-width: 640px) { p { bottom: 176px; font-size: 18px } } @media (prefers-reduced-motion: reduce) { p { transition: none } }`;
const HIGH = 1.5, STEP = .08;      // metres: more than HIGH up or down is another level. STEP: shut() feels 5 cm round a point, so no wall fits between two of them

export function addEnter(walk, city) {
  const host = document.createElement('div'), root = host.attachShadow({ mode: 'open' }); root.innerHTML = `<style>${CSS}</style><p role="status"></p>`; document.body.append(host);
  const line = root.querySelector('p'), all = []; let said = 'null', looked = 0, own = false;
  const say = parts => { const key = JSON.stringify(parts); if (key === said) return; said = key; line.classList.toggle('on', !!parts); if (parts) line.replaceChildren(...parts.map(({ key: k, text, more }) => { const s = document.createElement('span'); if (k) s.append(Object.assign(document.createElement('kbd'), { textContent: k })); s.append(text); if (more) s.append(Object.assign(document.createElement('b'), { textContent: more })); return s; })); };
  const busy = () => walk.paused || !!(document.querySelector('dialog[open]') || document.activeElement?.shadowRoot?.querySelector('dialog[open]'));
  const theirs = f => { own = true; try { f(); } finally { own = false; } };      // the vehicle's own code runs: the walk.land in which it ends must not throw it out once more
  const open = ([x, y, z], [a, b, c]) => {      // no wall between feet and door, by the walk's own answers
    const T = city.town, n = Math.ceil(Math.hypot(a - x, b - y) / STEP); if (Math.abs(c - z) > HIGH) return false;
    for (let i = 1; i <= n; i++) { const k = i / n, X = x + (a - x) * k, Y = y + (b - y) * k; if (T.detailed(X, Y) ? !city.free(X, Y) : T.shut(X, Y, z + (c - z) * k)) return false; } return true; };
  const best = () => { const at = [...walk.at(), walk.feet], far = ({ door: [x, y] }) => Math.hypot(x - at[0], y - at[1]), offers = all.map(v => v.offer(...at)).filter(Boolean); return offers.filter(o => o.door).sort((a, b) => far(a) - far(b)).find(o => open(at, o.door)) ?? offers.find(o => !o.door) ?? null; };
  function press() {      // what E does; true when it did something. Also for the car's controller
    if (busy()) return false; const on = all.find(v => v.inside); if (on) { theirs(() => on.leave()); return true; }
    const o = best(); if (!o?.go) return false; walk.keys.clear(); theirs(() => o.go()); return true; }
  addEventListener('keydown', e => { if (e.code !== 'KeyE' || e.repeat || e.metaKey || e.ctrlKey || e.altKey || !press()) return; e.preventDefault(); e.stopImmediatePropagation(); });      // not in the capture phase: what the open menu keeps for itself never comes here. A press that did something goes no further, or the lift in Cristo Rei would take it too
  addEventListener('blur', () => { if (walk.paused) say(null); });      // walk.pause sends it: no line over the menu
  walk.beforeDraw(now => {
    theirs(() => { for (const v of all) v.step(now); }); const on = all.find(v => v.inside); if (on) { looked = 0; say(on.line()); return true; }
    if (now - looked > 250) { looked = now; say(best()?.line ?? null); } return false; });
  return { add: v => { all.push(v); }, press, out() { if (own) return; for (const v of all) if (v.inside) theirs(() => v.out()); } };
}
