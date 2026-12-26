// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Everything that shows the keys. The keys and their words are in ONE list, app/keys.js (shared with app/enter.js): the steps after the first landing, the hints beside a tram, the list over the running game, the Controls tab and the loading screen.
import { MODES, fresh, learn } from '/app/keys.js';
const STEPS = ['walk', 'look', 'run', 'map'], RIDES = 'Trams and buses take you along. Their stops are on the map';
const DECK = ['Esc 1 2 3 4 5 6 7 8 9 0 ⌫', '⇥ Q W E R T Y U I O P Enter', '⇪ A S D F G H J K L', 'Shift Z X C V B N M , . ↑ ⇧', 'Ctrl Alt Space AltGr ← ↓ →'];
const CODE = { KeyW: 'W', KeyA: 'A', KeyS: 'S', KeyD: 'D', ArrowUp: 'W', ArrowLeft: 'A', ArrowDown: 'S', ArrowRight: 'D', ShiftLeft: 'Shift', ShiftRight: 'Shift', Escape: 'Esc', AltLeft: 'Alt', AltRight: 'Alt', Comma: ',', Period: '.' }, name = e => CODE[e.code] ?? e.code.replace(/^Key/, '');
const MOUSE = '<svg class="mouse" data-key="Mouse" viewBox="0 0 64 56" role="img" aria-label="Mouse"><rect x="19" y="6" width="26" height="44" rx="13"/><path d="M32 6v17M19 23h26M10 20l-7 8 7 8M54 20l7 8-7 8"/></svg>';
const cap = k => `<kbd data-key="${k}">${k}</kbd>`, caps = keys => keys[0] === 'Mouse' ? MOUSE : keys.map(cap).join(' '), large = keys => keys.length === 4 ? `<span class="wasd">${caps(keys)}</span>` : caps(keys);
const row = r => `<li><span class="caps">${caps(r.caps)}</span> <span>${r.text}${r.more ? ` <small>${r.more}</small>` : ''}</span></li>`;
// jump and E work only with walk.enter, the car's keys only with walk.car, the metro only with walk.metro
const groups = walk => Object.keys(MODES).filter(m => m === 'foot' || walk.enter && (m !== 'car' || walk.car)), rows = (walk, mode) => MODES[mode].keys.filter(r => r.id === 'in' ? walk.enter && walk.car : r.id === 'down' ? walk.enter && walk.metro : walk.enter || r.id !== 'jump' && r.id !== 'on'), by = id => MODES.foot.keys.find(r => r.id === id);

// for the loading screen: the first keys, drawn large
export const FIRST = `<div class="first-keys"><ul>${[...STEPS, 'list'].map(by).map(r => `<li>${large(r.caps)}<span>${r.text}</span></li>`).join('')}</ul></div>`;

// the tab in the menu: a keyboard and a mouse with the keys of one group marked, its words below, and a button for each group, all on two columns
export function fillTab(el, walk, mode) {
  const all = groups(walk); el.innerHTML = `<div class="board-keys" aria-hidden="true">${DECK.map(l => `<div>${l.split(' ').map(k => `<i data-key="${k}"${'↑←↓→'.includes(k) ? ' data-arrow' : ''}>${k === 'Space' ? '' : k}</i>`).join('')}</div>`).join('')}</div><div class="hand" aria-hidden="true">${MOUSE}</div>${all.map(id => `<ul class="rows" data-group="${id}">${rows(walk, id).map(row).join('')}</ul>`).join('')}<div class="modes">${all.map(id => `<button data-group="${id}">${MODES[id].name}</button>`).join('')}</div>`;
  const mark = id => { const used = new Set(rows(walk, id).flatMap(r => r.caps)); for (const k of el.querySelectorAll(':is(.board-keys, .hand) [data-key]')) k.classList.toggle('used', used.has(k.dataset.key) || k.hasAttribute('data-arrow') && used.has('W')); for (const g of el.querySelectorAll('[data-group]')) { const on = g.dataset.group === id; if (g.matches('ul')) g.hidden = !on; else g.setAttribute('aria-pressed', on); } };
  for (const b of el.querySelectorAll('.modes button')) { b.onfocus = b.onclick = () => mark(b.dataset.group); } mark(all.includes(mode) ? mode : 'foot');
}

const BOARDED = 8000;      // ms the hint about trams stands (it was 14 s, a hundred metres of walking); and ms on board after which only the line of E stays, low. In the car the keys need a wide window, else they stand in a block over it; the list of K has them all
// while you walk. hud: the menu's layer over the street
export function makeHints({ hud, walk, set, save, stopNear, liftNear }) {
  const $ = s => hud.querySelector(s), stepBox = $('.step'), rideBox = $('.ride'), listBox = $('.list'), button = $('.show-keys'), tips = $('.tips'), held = new Set();
  let n = -1, ticked = 0, last = null, went = 0, ran = 0, turned = 0, mode = 'foot', parts = null, asked = 0, loose = 0, walked = 0, before = 0, told = 0, onward = 0, all = 0, due = false, aboard = 0;      // due: the line of E matters at this moment, app/enter.js says so. n: the step that is shown, -1 none. onward: ms walked in this step. all: ms the steps have been shown since the first metres. walked: ms in the street since the steps were over
  const html = (el, text) => { if (el.said === text) return; el.said = text; el.hidden = !text; el.innerHTML = text; for (const k of held) light(k, true); };
  const light = (k, on) => { for (const e of hud.getRootNode().querySelectorAll('[data-key]')) if (e.dataset.key === k) e.classList.toggle('down', on); };
  const dots = () => `<span class="dots" aria-hidden="true">${STEPS.map((_, i) => `<i class="${i < n || i === n && ticked ? 'done' : i === n ? 'now' : ''}"></i>`).join('')}</span>`;
  const lesson = () => n >= 0 && mode === 'foot' && listBox.hidden && !(due && parts);      // one panel at a time: at a door the lesson steps aside for the line of E and comes back after it; any other line waits until the lesson is done or skipped
  function drawStep() {
    if (!lesson()) return html(stepBox, ''); const over = n === STEPS.length, r = by(over ? 'list' : STEPS[n]), small = document.pointerLockElement ? r.more.replace('click once, then ', '') : r.more;
    html(stepBox, `<span class="cap">${large(r.caps)}</span><p>${over ? '' : `<span class="unseen">${n + 1} of ${STEPS.length}</span>`}<b>${r.text}</b> <small>${small}${r.id === 'walk' ? ' <kbd>↑</kbd> <kbd>←</kbd> <kbd>↓</kbd> <kbd>→</kbd>' : ''}</small></p>${ticked && !over ? '<span class="tick" aria-label="Done">✓</span>' : ''}${over ? '' : `<span class="foot-line">${dots()}<span class="skip"><kbd>Enter</kbd> Skip</span></span>`}`); stepBox.classList.toggle('ok', !!ticked && !over);
  }
  const text = s => { const i = document.createElement('i'); i.textContent = s; return i.innerHTML; };      // names of stops come from data
  function drawRide() {      // what E does here, the keys on board that nobody has used yet, or once that one can ride at all
    const say = (lesson() ? [] : parts ?? (asked && mode === 'foot' && whereStop() || [])).map(p => `<span>${p.key ? caps([p.key].flat().map(text)) : ''} ${text(p.text ?? '')}${p.more ? ` <b>${text(p.more)}</b>` : ''}</span>`).join(' '), look = by('look'), more = !listBox.hidden ? '' : n < 0 && loose > 500 ? `<span>${MOUSE} ${look.text} <small>${look.more}</small></span>` : mode === 'ride' && aboard < BOARDED || mode === 'car' && innerWidth >= 1060 ? fresh(mode).map(r => `<span>${caps(r.caps)} ${r.text}</span>`).join(' ') : '';
    const booked = !!say && parts?.some(p => p.done); rideBox.classList.toggle('booked', booked);      // done: E has been pressed and holds
    html(rideBox, (more ? `<p class="mode">${more}</p>` : '') + (say ? `<p>${booked ? '<span class="tick" aria-hidden="true">✓</span>' : ''}${say}</p>` : told > 0 && listBox.hidden && mode === 'foot' ? `<p><span>${RIDES} ${cap('M')}</span></p>` : ''));
  }
  function whereStop() {      // E close to a stop but not at it: nothing in the street shows the stop, so say where it is. At a lift: that it stands still
    if (walk.below) return null; const w = walk.where(), s = stopNear(w.x, w.y), l = liftNear(w.x, w.y); if (l < 30 && !(s?.d < l)) return [{ text: 'The lift does not run yet' }]; if (!s || s.d > 40) return null; const x = s.x - w.x, y = s.y - w.y, a = Math.atan2(w.dx * y - w.dy * x, w.dx * x + w.dy * y) * 180 / Math.PI;
    return [{ text: `Stop of the ${s.stop}`, more: `${Math.round(s.d)} m ${Math.abs(a) < 45 ? 'ahead' : Math.abs(a) > 135 ? 'behind you' : a > 0 ? 'to your left' : 'to your right'}` }];
  }
  const draw = () => { drawStep(); drawRide(); }, toggle = (on = listBox.hidden) => { if (on) listBox.innerHTML = `<h2>${MODES[mode].name}</h2><ul class="rows">${rows(walk, mode).map(row).join('')}</ul>`; listBox.hidden = !on; listBox.dataset.mode = mode; button.setAttribute('aria-expanded', on); draw(); };
  const learned = () => { n = -1; if (!set.learned) { set.learned = true; save(); } draw(); }, done = now => { if (!ticked && n >= 0) { ticked = now; draw(); } };
  const used = k => { const now = fresh(mode).filter(r => r.caps.includes(k)); if (!now.length) return; for (const r of now) learn(r.id); drawRide(); };
  let looked = 0; document.addEventListener('mousemove', e => { if (mode !== 'foot' && !walk.paused && (document.pointerLockElement || e.buttons & 1)) looked += Math.abs(e.movementX) + Math.abs(e.movementY); });      // on board the tram turns the view too, so the hand counts, in pixels
  const corner = $('.corner'); new ResizeObserver(() => { if (corner.offsetWidth) hud.style.setProperty('--corner', `${Math.ceil(hud.getBoundingClientRect().right - corner.getBoundingClientRect().left)}px`); }).observe(corner);      // the list stands beside the buttons, and how wide they are depends on the computer's font
  button.onclick = () => { toggle(); document.querySelector('body > canvas')?.focus(); };
  // the browser took the mouse back (after the menu, say): whoever moves it now wonders why nothing turns, so say it until they click
  const free = () => { loose = 0; draw(); }; document.addEventListener('pointerlockchange', free); document.addEventListener('pointerdown', free);
  document.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse' || e.buttons || walk.paused || document.pointerLockElement) return; const was = loose; loose += Math.abs(e.movementX) + Math.abs(e.movementY); if (was <= 500 && loose > 500) draw(); });
  walk.hint = (line, kind = null, now = false) => { const next = MODES[kind] ? kind : 'foot'; parts = line; due = now; if (next !== mode) { mode = next; aboard = 0; hud.classList.remove('rides'); rideBox.dataset.mode = mode; if (mode !== 'foot') { told = -1; if (!set.rode) { set.rode = true; save(); } } last = null; if (!listBox.hidden) toggle(true); } draw(); };      // app/enter.js: the line of E, and what you are in: 'ride', 'car' or null
  return {
    get mode() { return mode; }, get line() { return !!parts; }, get telling() { return !!asked && !lesson() && !!whereStop(); },      // telling: where the stop is stands in the middle
    get step() { return n < 0 ? null : STEPS[n] ?? 'end'; }, toggle,
    start() { if (set.learned || n >= 0) return; n = 0; ticked = went = ran = turned = onward = all = 0; last = null; draw(); },
    skip() { if (n < 0 || stepBox.hidden) return false; learned(); return true; },
    key(e) { const k = name(e), on = e.type === 'keydown'; if (on === held.has(k)) return; held[on ? 'add' : 'delete'](k); light(k, on); if (!on || walk.paused) return; if (mode !== 'foot') used(k); else if (k === 'E' && walk.enter && !parts) { asked = performance.now(); drawRide(); } },
    let() { for (const k of held) light(k, false); held.clear(); last = null; },
    map() { told = told > 0 ? -1 : told; if (n >= 0 && STEPS[n] === 'map') done(performance.now()); draw(); },
    frame(now, w) {
      const dt = Math.min(1000, now - before), going = 'WASD'.split('').some(k => held.has(k)); before = now; const drives = mode === 'car' && !!walk.car?.inside; hud.classList.toggle('drives', drives); tips.classList.toggle('seat', drives && walk.car.view === 'seat'); if (mode === 'ride' && aboard < BOARDED && (aboard += dt) >= BOARDED) { hud.classList.add('rides'); drawRide(); } if (asked) { if (parts || now - asked > 12000) asked = 0; drawRide(); }
      if (last) { const d = Math.hypot(w.x - last.x, w.y - last.y), a = Math.atan2(w.dx, w.dy) - Math.atan2(last.dx, last.dy), t = Math.abs(Math.atan2(Math.sin(a), Math.cos(a))); if (mode === 'foot') { if (going && d < 3) { went += d; if (held.has('Shift')) ran += d; } if (t < 1.5) turned += t; } else if (looked > 200) { looked = 0; used('Mouse'); } } last = w;
      if (n >= 0 && mode === 'foot') {      // a step is over when it has been done, or after 8 s of walking without it; all of them after 30 s. Whoever has not walked yet keeps the first
        const next = () => { n++; ticked = n === STEPS.length ? now : 0; went = ran = turned = onward = 0; draw(); }; if (lesson() && (n || went > 1.5) && (all += dt) > 30000) return learned();
        if (n === STEPS.length) { if (!lesson()) ticked = now; else if (now - ticked > 6000) { ticked = 0; learned(); } return; }
        if (!ticked) { if ({ walk: went > 1.5, look: turned > .5, run: ran > 2 }[STEPS[n]]) done(now); else if (going && lesson() && (onward += dt) > 8000) next(); } else if (now - ticked > 900) next();
      } else if (mode === 'foot' && walk.enter && !set.rode && told >= 0) {      // once a visit, for whoever has never been on board
        if (told) { if (now - told > BOARDED) { told = -1; draw(); } } else if ((walked += dt) > 60000 || walked > 5000 && now % 500 < dt && walk.enter.passing?.()) { told = now; draw(); }
      }
    },
  };
}
