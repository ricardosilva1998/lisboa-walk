// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The game's start, map, pause and what you see while walking. Behind it all is the live city: this file directs its camera and lays menus, names and crosshair over it, it draws nothing of the city itself.
// The walking page calls addMenu(walk) once, as early as it can; NOTES.md describes `walk`. addMenu(walk, { above: false }) begins in the street.
import { DOWN, LENS, across, down, play, up } from './flight.js';
import { get, makeSheet, NORTH } from './map.js';
import { BOARD, SILENCE, makeBoard } from './loading.js';
import { makeMusic } from './music.js';
import { FIRST, fillTab, makeHints } from './controls.js';
const HERE = new URL('.', import.meta.url), url = f => new URL(f, HERE).href, still = matchMedia('(prefers-reduced-motion: reduce)'), sleep = ms => new Promise(r => setTimeout(r, ms));
const ON = [['On', true], ['Off', false]], TABS = ['map', 'places', 'controls', 'settings'], PAGES = TABS.slice(1);
const SOUND = 0.7;      // how loud all sounds are together at the start
const SETTINGS = [['mouse', 'Mouse speed', 'How fast you look round', [['Very slow', .35], ['Slow', .6], ['Normal', 1], ['Fast', 1.6], ['Very fast', 2.4]]], ['quality', 'Picture quality', 'Lower it if the picture stutters', [['Low', .6], ['Normal', .8], ['High', 1]]], ['angle', 'View angle', 'How much of the street you see at once', [['Narrow', .8], ['Normal', 1], ['Wide', 1.25]]], ['music', 'Music', 'A song while the city loads', ON], ['sounds', 'Sounds', 'Your steps, the fountains, the city round you', [['Off', 0], ['Quiet', 0.28], ['Normal', SOUND], ['Loud', 1.26]]], ['mini', 'Minimap', 'The small map while you walk', ON], ['names', 'Street names', 'The name when you enter a street', ON], ['drop', 'Camera drop', 'Fly down, or cut straight to the street', ON]];      // first the ones the walk itself carries out (walk.set)
const HTML = /* html */`<link rel="stylesheet" href="${url('menu.css')}">
<div class="hud" hidden><canvas class="mini" aria-hidden="true"></canvas><p class="here" lang="pt" aria-hidden="true"><b></b><span></span></p><div class="corner"><button class="open">Menu<kbd>Esc</kbd></button><button class="full">Full screen<kbd>Alt Enter</kbd></button><button class="show-keys" aria-expanded="false">Controls<kbd>K</kbd></button></div><section class="list" aria-label="Controls" hidden></section><div class="tips" role="status"><div class="ride" hidden></div><div class="step" hidden></div></div><p class="togo" hidden></p><p class="credit"></p><p class="unseen say" role="status"></p></div>
<dialog aria-label="Lisboa" closedby="none">
  <canvas class="paper" aria-hidden="true"></canvas><div class="dusk"></div>
  <canvas class="sheet" tabindex="-1" role="application" aria-label="Lisbon from straight above, north at the top. Arrow keys move the crosshair, Enter lands there, plus and minus zoom."></canvas>
  <div class="ring" hidden></div><div class="shade"></div><div class="rush"></div><div class="flash"></div>
  <h1 class="title">Lisboa</h1>
  
  <ul class="menu"><li><button data-do="play">Play</button></li><li><button data-do="map">Map</button></li><li><button data-do="places">Places</button></li><li class="hands"><button data-do="controls">Controls</button></li><li><button data-do="settings">Settings</button></li><li class="fs"><button data-do="full">Full screen</button></li><li><button data-do="about">About</button></li></ul>
  <div class="tabs"><div role="tablist" aria-label="Menu"><button role="tab" data-tab="map">Map</button><button role="tab" data-tab="places">Places</button><button role="tab" data-tab="controls" class="hands">Controls</button><button role="tab" data-tab="settings">Settings</button></div><button class="quit">Quit<span> to title</span></button><button class="resume">Resume</button></div>
  <section class="places" role="tabpanel" aria-label="Places"><ul></ul></section>
  <section class="controls" role="tabpanel" aria-label="Controls"></section>
  <section class="settings" role="tabpanel" aria-label="Settings"><ul>${SETTINGS.map(([k, name, what]) => `<li><button data-set="${k}"><b>${name}</b><span>${what}</span><i></i></button></li>`).join('')}</ul></section>
  <div class="zoom"><button class="in" aria-label="Zoom in">+</button><button class="out" aria-label="Zoom out">−</button></div>
  <p class="name" aria-hidden="true"><b lang="pt"></b><span></span></p><button class="go" hidden>Go there<span></span><kbd>F</kbd></button>
  <p class="keys"></p><p class="wait" hidden></p><p class="unseen say" role="status"></p><p class="credit"></p>
  ${BOARD(FIRST)}
  <div class="cover"></div>
</dialog>`;
const CREDIT = '<span class="by">Made by <a href="https://github.com/ricardosilva1998/lisboa-walk" target="_blank" rel="noopener">ricardosilva1998</a></span> © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap contributors</a>, Direção-Geral do Território (CC BY 4.0), CM Lisboa';

export function addMenu(walk, { above = true } = {}) {
  const host = document.body.appendChild(document.createElement('div')); host.id = 'lisboa-menu'; const root = host.attachShadow({ mode: 'open' }); host.style.display = 'none'; root.innerHTML = HTML; for (const p of root.querySelectorAll('.credit')) p.innerHTML = CREDIT;
  const first = document.querySelector('#first'), $ = s => root.querySelector(s), $$ = s => [...root.querySelectorAll(s)], dialog = $('dialog'), hud = $('.hud'), wait = $('.wait'), cover = $('.cover'), ring = $('.ring'), name = $('.name');
  // screen: load, start, aim (choosing from above), places, settings, map (drawn, in the pause), fly, street. paused: the menus were opened from the street. controls: the tab with the keyboard (controls.js)
  let sheet = null, list = [], screen = above ? 'load' : 'street', paused = false, live = false, shown = -1, flight = null, bound = null, broken = null, saying = 0, last = 0, tab = 'map', late = 0, leg = 0, flown = 0, mapped = 0, styled = false, over = false, landing = null, seeking = false, boarding = null, hear = null, heard = 0;      // over: the camera hangs straight above; otherwise it sails at a slant over the river
  const music = makeMusic(), set = { mouse: 1, quality: 1, angle: 1, music: true, sounds: SOUND, drop: true, mini: true, names: true, ...(() => { try { return JSON.parse(localStorage.getItem('lisboa')) ?? {}; } catch { return {}; } })() }; for (const [k, , , all] of SETTINGS) if (!all.some(o => o[1] === set[k])) set[k] = all === ON ? true : k === 'sounds' ? SOUND : 1;
  const save = () => { try { localStorage.setItem('lisboa', JSON.stringify(set)); } catch { /* private window: lasts until you leave */ } }, hints = makeHints({ hud, walk, set, save, stopNear: (x, y) => sheet?.stopNear(x, y), liftNear: (x, y) => Math.min(...list.filter(p => p.icon === 'lift').map(p => Math.hypot(p.at[0] - x, p.at[1] - y))) });
  save();      // at once: the metro reads the loudness of the sounds from there
  const calm = () => still.matches || !set.drop, small = () => innerWidth < innerHeight || innerWidth < 761, finger = () => small() || matchMedia('(hover: none)').matches;
  const say = (text, ms = 0) => { clearTimeout(saying); saying = setTimeout(() => { const p = $(`${dialog.open ? 'dialog' : '.hud'} .say`); if (p.textContent !== text) p.textContent = text; }, ms); };
  const tell = text => { wait.textContent = text; wait.hidden = false; say(text); clearTimeout(tell.t); tell.t = setTimeout(() => { if (wait.textContent === text && !flight) wait.hidden = true; }, 2600); };
  const keys = { start: 'Arrows|Choose|Enter|Select', aim: 'Click|Land there|Wheel|Zoom|Esc|Back', map: 'Click|Set waypoint|Wheel|Zoom|Q E|Tabs|Esc|Resume', places: 'Enter|Go there|Q E|Tabs|Esc|Back', controls: 'Q E|Tabs|Esc|Back', settings: 'Enter|Change|Q E|Tabs|Esc|Back' }, taps = { start: 'Tap the city|', aim: 'Tap a street|to land there', map: 'Tap a street|to set a waypoint' };

  const choice = (b, ring = false) => { if (!b) return; for (const o of $$('button.on')) o.classList.toggle('on', o === b); if (b.matches('button')) b.classList.add('on'); b.focus({ focusVisible: ring }); };      // the class and not :focus, which does not match while the address bar has the keyboard
  function show(next) {      // one screen at a time; the style sheet does the rest through data-screen
    if (styled && next !== 'load' && (above || walk.where)) first?.remove(); if (next === 'fly') flown = performance.now(); sheet?.letGo(); if (next !== 'street') { $('.here').classList.remove('on'); hear?.rest?.(); heard = 0; } screen = next; dialog.dataset.screen = next; dialog.classList.toggle('paused', paused); const busy = next === 'load' || next === 'fly', on = (e, yes) => { e.inert = !yes; };
    on($('.menu'), next === 'start'); for (const e of $$('.hands, .show-keys')) e.hidden = finger(); on($('.tabs'), TABS.includes(next) || next === 'aim'); on($('.places'), next === 'places'); on($('.settings'), next === 'settings'); on($('.controls'), next === 'controls'); if (next === 'controls') fillTab($('.controls'), walk, paused ? hints.mode : 'foot'); on($('.zoom'), next === 'aim' || next === 'map'); $('.sheet').tabIndex = next === 'aim' || next === 'map' ? 0 : -1;
    for (const b of $$('.tabs [role=tab]')) b.setAttribute('aria-selected', b.dataset.tab === (next === 'aim' ? 'map' : next)); $('.resume').textContent = paused ? 'Resume' : 'Back'; $('.quit').hidden = !paused; offer(); const words = ((finger() ? taps : keys)[next] ?? '').split('|'); $('.keys').innerHTML = words.map((w, i) => i % 2 ? `<span>${w}</span>` : w && `<kbd>${w}</kbd>`).join('') + (next === 'aim' || next === 'map' ? (walk.enter && !finger() ? '<b class="halt">28</b><span>Tram or bus stop</span>' : '') + '<i class="laid"></i><span>Detailed</span>' : '');
    if (sheet) { sheet.quiet = busy || next === 'start' || PAGES.includes(next); sheet.live = next === 'map' ? 0 : 1; if (busy || PAGES.includes(next)) sheet.clear(); sheet.measure(); } hud.hidden = next !== 'street' || !walk.where; ring.hidden = true; name.classList.remove('on'); $('.rush').style.opacity = 0;
    const top = { start: '.menu button', places: '.places button', settings: '.settings button', aim: '.sheet', map: '.sheet' }[next]; if (top && dialog.open) choice($(top)); remember();
  }

  // ---------- where you land: the nearest point where somebody can stand, in the middle of the street, looking down it
  const free = (x, y) => { for (let r = 1; r < 6; r++) for (let i = 0; i < 8; i++) if (!walk.spot(x + r * Math.cos(i * Math.PI / 4), y + r * Math.sin(i * Math.PI / 4))) return r - 1; return 5; };      // metres of open ground all round
  function* rings(list) { for (const r of list) { const n = r ? Math.min(28, Math.ceil(r * 1.6) + 4) : 1; for (let i = 0; i < n; i++) yield [r * Math.sin(i / n * 2 * Math.PI), r * Math.cos(i / n * 2 * Math.PI), r]; } }
  // A tram line carries one street's name along its whole length, so tracks never name a place
  const street = (x, y) => { for (const [a, b] of rings([0, 3, 7, 12, 18])) { const s = walk.spot(x + a, y + b); if (s?.name && s.kind !== 'tram') return s.name; } return ''; };
  const yards = new Map(); function shut(x, y) {      // a closed yard: less than 700 square metres to walk on
    const key = `${Math.round(x / 6)},${Math.round(y / 6)}`; if (yards.has(key)) return yards.get(key); const seen = new Set(['0,0']), todo = [[0, 0]]; let out = true, n = 0; while (todo.length) { const [i, j] = todo.pop(), s = walk.spot(x + 3 * i, y + 3 * j); if (!s) continue; if (++n > 78) { out = false; break; } for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const k = `${i + a},${j + b}`; if (!seen.has(k)) { seen.add(k); todo.push([i + a, j + b]); } } } yards.set(key, out); return out;
  }
  function find(x, y) {      // right here or a few steps on, else at the nearest street of the map
    if (!walk.spot) return null; const near = (x, y, most) => { const radii = []; for (let r = 0; r <= most; r = r < 12 ? r + 2 : r * 1.22) radii.push(r); for (const [a, b] of rings(radii)) { const s = walk.spot(x + a, y + b); if (s && !shut(x + a, y + b)) return { x: x + a, y: y + b, z: s.z, name: street(x + a, y + b) || 'Land here' }; } return null; }, here = near(x, y, 12); if (here) return here; const q = sheet.nearest(x, y); return Math.hypot(q[0] - x, q[1] - y) < 1600 ? near(...q, 60) : null;
  }
  function point(x, y) {      // on the drawn map: exactly here, called after the street, the square or the nearest name on the map; the streets themselves may not be loaded
    const f = find(x, y); if (f && f.name !== 'Land here' && Math.hypot(f.x - x, f.y - y) < 30) return { x, y, z: f.z, name: f.name }; let best = [45, 'Waypoint']; for (const [n, , a, b] of sheet.names) { const d = Math.hypot(a - x, b - y); if (d < best[0]) best = [d, n]; } for (const [n, , a, b, m2] of sheet.spots) { const d = Math.hypot(a - x, b - y); if (d < Math.min(best[0], Math.sqrt(m2 / Math.PI))) best = [d, n]; } return { x, y, z: 0, name: best[1] };
  }
  const called_ = t => t.name === 'Land here' && sheet.quarter(t.x, t.y) || t.name;
  function roomy([x, y]) { let best = [-1, x, y]; for (const [a, b, r] of rings([0, 1.5, 3, 4.5, 6])) if (walk.spot(x + a, y + b)) { const f = free(x + a, y + b) - r * .2; if (f > best[0]) best = [f, x + a, y + b]; } return best.slice(1); }
  function openView({ x, y }) {      // looks along the street: where it is open longest, or towards a place worth seeing
    let best = [-1, 0]; for (let i = 0; i < 32; i++) { const a = NORTH + i * Math.PI / 16; let d = 2; while (d < 90 && walk.spot(x - Math.sin(a) * d, y + Math.cos(a) * d)) d += d < 20 ? 2 : 5; const sight = list.some(p => { const u = p.at[0] - x, v = p.at[1] - y, m = Math.hypot(u, v); return m > 25 && m < 420 && Math.abs(Math.sin((Math.atan2(-u, v) - a) / 2)) < .12; }), score = Math.min(d, 90) * (1 + .15 * Math.cos(a - NORTH) + (sight && d > 24 ? .6 : 0)); if (score > best[0]) best = [score, a]; } return [x - Math.sin(best[1]) * 30, y + Math.cos(best[1]) * 30];
  }
  function target(to) {
    const p = to.place, at = p ? (p.stand ?? p.at) : [to.x, to.y], s = find(...at); if (!s) return null;
    if (p?.stand && walk.spot(...p.stand)) Object.assign(s, { x: p.stand[0], y: p.stand[1] }); else if (to.stop && walk.spot(...at)) Object.assign(s, { x: at[0], y: at[1] }); else [s.x, s.y] = roomy([s.x, s.y]); s.z = walk.spot(s.x, s.y).z; const look = p?.look ?? to.look ?? openView(s); return { x: s.x, y: s.y, name: p?.name ?? (to.stop ? to.name : called_(s)), look: [look[0], look[1], look[2] ?? s.z + walk.eye.height], z: s.z };
  }

  // ---------- the camera
  const aimCamera = p => { const c = walk.camera, [a, b, d, e] = [Math.cos(p.yaw / 2), Math.sin(p.yaw / 2), Math.cos(p.pitch / 2), Math.sin(p.pitch / 2)]; c.position.set(p.x, p.g + p.h, -p.y); c.quaternion.set(a * e, b * d, -b * e, a * d); if (c.fov !== p.fov) { c.fov = p.fov; c.updateProjectionMatrix(); } };
  const hang = (g = 0) => { const v = sheet.view; return { x: v.x, y: v.y, g, h: v.h - g, yaw: NORTH, pitch: DOWN, fov: LENS }; };
  const standing = t => { const dx = t.look[0] - t.x, dy = t.look[1] - t.y, h = walk.eye.height; return { x: t.x, y: t.y, g: t.z, h, yaw: Math.atan2(-dx, dy), pitch: Math.atan2(t.look[2] - t.z - h, Math.hypot(dx, dy)), fov: walk.eye.fov }; };
  function eyes() { const w = walk.where(), c = walk.camera, q = c.quaternion, fx = -2 * (q.x * q.z + q.w * q.y), fy = -2 * (q.y * q.z - q.w * q.x), fz = 2 * (q.x * q.x + q.y * q.y) - 1; return { w, look: [w.x + fx * 30, w.y - fz * 30, c.position.y + fy * 30], pose: { x: c.position.x, y: -c.position.z, g: w.z, h: c.position.y - w.z, yaw: Math.atan2(-fx, -fz), pitch: Math.asin(Math.max(-1, Math.min(1, fy))), fov: c.fov } }; }
  function slant(now) {      // the start: from over the river towards Baixa, castle and hills, sailing slowly
    const t = calm() ? 0 : now / 1000, a = .16 + .2 * Math.sin(t / 38), r = 1240 + 60 * Math.sin(t / 23); return { x: 190 + r * Math.sin(a), y: -330 - r * Math.cos(a), g: 0, h: 330 + 30 * Math.sin(t / 31), yaw: a + (small() ? 0 : .13), pitch: -.265, fov: small() ? 42 : 32 };
  }
  function holding(on) {      // the line under the glide while a place loads; with a number and a bar if the walk knows how far it is (walk.loaded)
    if (wait.hidden === !!on) { wait.hidden = !on; wait.innerHTML = `Loading <span></span> <i></i>${finger() ? '' : '<kbd>Esc</kbd>'}`; wait.firstElementChild.textContent = bound.name; if (on) say(`Loading ${bound.name}. Escape goes back.`); if (on) name.classList.remove('on'); }
    const p = on && walk.loaded?.(bound.x, bound.y); if (!Number.isFinite(p)) return; const n = `${Math.floor(Math.max(0, Math.min(1, p)) * 100)}%`, i = wait.querySelector('i'); if (i.textContent !== n) { i.textContent = n; i.style.setProperty('--done', n); }
  }
  const pose = () => { const c = walk.camera, q = c.quaternion, fy = -2 * (q.y * q.z - q.w * q.x); return { x: c.position.x, y: -c.position.z, g: 0, h: c.position.y, yaw: Math.atan2(2 * (q.x * q.z + q.w * q.y), 1 - 2 * (q.x * q.x + q.y * q.y)), pitch: Math.asin(Math.max(-1, Math.min(1, fy))), fov: c.fov }; };
  function move(from, legs, end, ready, skip) { leg = 0; flight = { step: play(from, legs, ready), end, skip }; }
  function frame(now) {
    if (now === last) return; last = now; if (!sheet) { if (screen === 'load') progress(walk.failed || broken ? 0 : Math.min(.99, walk.progress?.() || 0), now); return; } pad(now); if (screen === 'street') return hudFrame(now);
    if ((walk.failed || broken) && !paused) { if (screen !== 'load') { flight = null; boarding = null; ahead(false); walk.covered = false; board?.close(); music.stop(); firstLoad(); } return progress(0); }
    if (!live) { const p = Math.min(1, walk.progress?.() || 0); progress(screen === 'load' ? Math.min(.99, p) : p, now); if (p < 1) return; live = true; walk.set?.(set); walk.pause(true); }
    if (screen === 'load') { aimCamera(slant(now)); look(); return; }
    if (boarding) { const p = prepare(boarding.x, boarding.y); board.set(p); board.hear(news(p), { files: outstanding(), lost: missing(), absent: job?.absent, got: job?.got }, now); if (p >= 1) boarded(false); return sheet.tick(now); }
    if (flight) { const f = flight.step(now); aimCamera(f.pose); if (f.leg !== leg) { leg = f.leg; if (f.rush !== undefined && f.rush > 0) { const b = $('.flash'); b.classList.remove('on'); void b.offsetWidth; b.classList.add('on'); } } $('.rush').style.opacity = f.rush ?? 0; flight.waiting = f.waiting; holding(f.waiting); if (f.done) flight.end(); return; }
    sheet.tick(now); if (paused || screen === 'fly') return; aimCamera(over ? hang() : slant(now));
  }

  // the loading picture stays until two pictures of the city are there and bright: the first ones can be black, for long on a slow computer. Then it melts into the city, never through black
  const eye = Object.assign(document.createElement('canvas'), { width: 16, height: 9 }).getContext('2d', { willReadFrequently: true }); let looking = false, bright = 0, waited = 0;
  const look = () => { if (looking) return; looking = true; setTimeout(() => requestAnimationFrame(now => { looking = false; if (screen !== 'load' || walk.failed || broken || !drawn(now)) return; progress(1, now); say('The city is ready.'); music.load(); board.close(true); show('start'); })); };      // asked for between two pictures, this runs last in the next one, when the city has drawn it and before the browser takes it away
  function drawn(now) {
    waited ||= now; if (now - waited > 20000) { cover_(false); return true; }      // shortcut: after 20 s it opens all the same, better a dark city than none; a night city needs a lower mark than 50
    const c = document.querySelector('body > canvas'); if (!c?.width) return false; eye.fillStyle = '#000'; eye.fillRect(0, 0, 16, 9); eye.drawImage(c, 0, 0, 16, 9); const d = eye.getImageData(0, 0, 16, 9).data; let sum = 0; for (let i = 0; i < d.length; i += 4) sum += d[i] + d[i + 1] + d[i + 2];
    if (sum / (16 * 9 * 3) > 50) { bright++; cover_(false); } return bright > 1;
  }

  // ---------- down into the street, up again
  async function fade(change) { cover.classList.add('on'); await sleep(190); change(); await sleep(110); cover.classList.remove('on'); }
  function drop(to, hop, anyway) {      // from above to the street, or from the street you stand in (hop: where the camera is)
    if (flight || screen === 'fly' || !live || boarding) return; if (!hop && !anyway && !prepared(to)) return; if (paused) return target(to) ? again(to, anyway) : seek(to);
    const came = { screen: screen === 'places' || screen === 'start' ? screen : 'aim', over, card: screen === 'places' && root.activeElement };
    const t = target(to); if (!t) return seek(to); const stand = standing(t), from = hop ?? (over ? hang(t.z) : { ...pose(), g: t.z, h: pose().h - t.z }), ready = n => anyway || n === undefined || walk.ready(t.x, t.y, n) && (!hop || n > 0 || walk.progress() >= 1), all = () => [2, 1, 0].every(n => ready(n)); bound = { x: t.x, y: t.y, name: to.place?.name ?? t.name }; if (hop) ready(0); hints.toggle(false); show('fly'); deeper(2); say(`Landing: ${t.name}`); landing = came; if (!calm()) { $('.name b').textContent = bound.name; $('.name span').textContent = finger() ? 'Tap to skip' : 'Click to skip'; name.classList.add('on'); }
    const end = () => { if (landing !== came) return; landing = null; flight = null; over = false; aimCamera(stand); wait.hidden = true; dialog.close(); show('street'); walk.pause(false); called = ''; sheet.lead(t.x, t.y); say(t.name, 100); if (!finger()) hints.start(); landed = { ...t, place: to.place }; walk.below = null; walk.land({ x: t.x, y: t.y, look: t.look }); };
    if (calm()) { if (all()) return void fade(end); const high = { ...hang(), x: t.x, y: t.y, h: 300 }; flight = { step: () => ({ pose: high, waiting: !all(), done: all() }), end: () => { flight = null; wait.hidden = true; fade(end); }, skip: () => {} }; return; }
    move(from, (hop ? across : down)(from, stand), end, ready, () => { if (all()) { flight = null; fade(end); } });
  }
  function seek(to) {      // far away the ground of the streets is only fetched when somebody is going there: ask for it and try again
    const [x, y] = to.place ? to.place.stand ?? to.place.at : [to.x, to.y], q = sheet.nearest(x, y), from = screen, t0 = performance.now(), own = to.place?.stand; if (!own && Math.hypot(q[0] - x, q[1] - y) > 60) return tell('No street near here'); if (seeking) return; seeking = true; const text = own ? `Loading ${to.place.name}…` : 'Loading the street…'; clearTimeout(tell.t); wait.textContent = text; wait.hidden = false; say(text);      // a place of its own may be far off the drawn streets and come only after Rossio
    const step = () => { walk.ready(x, y, 1); const there = screen === from && !flight && target(to); if (!there && screen === from && !flight && performance.now() - t0 < (own ? 60000 : 8000)) return void setTimeout(step, 250); seeking = false; wait.hidden = true; if (there) return drop(to); walk.goal = null; if (screen === from) tell('No street near here'); }; setTimeout(step, 250);
  }
  // ---------- one load before the flight: the loading screen stands until everything round the place is there, and then nothing loads any more
  // walk.prepare(x, y), polled, does the loading: { progress: 0 to 1, 1 when all is there; done: a promise, false in it: something is missing; files: how many are on their way or lost; lost: names of those that failed for good; absent: the server does not have one; again(): fetches the lost ones once more; got: bytes read so far, a count that only grows, may be missing }. walk.heard: when bytes last arrived. Without prepare, ready() and loaded() stand in
  const short = new WeakSet(), known = new WeakSet(), full = new WeakSet(); let job = null; function prepare(x, y) {      // 0 to 1. A job that ends without all its files never counts as 1
    job = walk.prepare?.(x, y); if (job) { const j = job, fresh = !known.has(j); if (fresh) { known.add(j); j.done.then(ok => { if (ok === false) short.add(j); }, () => short.add(j)); } if (j.progress < 1 || missing()) return Math.min(.99, j.progress); if (!fresh && !full.has(j) && !j.lost) { full.add(j); return .99; } return 1; } const there = [2, 1, 0].map(n => walk.ready(x, y, n)), n = there.filter(Boolean).length; return n === 3 ? 1 : Math.min(.99, walk.loaded?.(x, y) ?? n / 3);
  }
  const news = p => `${p} ${job?.progress} ${fed} ${walk.heard}`, missing = () => !!job && (short.has(job) || !!job.absent || !!job.lost?.length), fetchAgain = byItself => { if (job?.again && !job.absent) job.again(); else if (!byItself) location.reload(); };
  const outstanding = () => missing() || (job?.files ?? !/^the (light|pictures)$/.test(job?.what ?? '')) > 0;      // files on their way or lost; else the computer is busy with what is here
  addEventListener('online', () => { if (boarding && missing()) fetchAgain(true); });
  function prepared(to) {      // true: fly at once
    const [x, y] = to.place ? to.place.stand ?? to.place.at : [to.x, to.y], p = prepare(x, y); if (p >= 1) return true;
    boarding = { to, x, y, from: root.activeElement, name: to.place?.name ?? to.name ?? 'the street' }; walk.covered = true; board.open(); ahead(true); if (set.music) music.start(); board.set(p); say(`Loading ${boarding.name}. Escape goes back.`); return false;
  }
  // what stands over the street after the landing is drawn once here, over the loading page and all but see-through: Chrome builds its own programs for it at the first sight, on Windows a second long. Beneath the page or at opacity 0 it would skip it
  function ahead(on) {
    if (!hud.showPopover || on === hud.hasAttribute('popover')) return; const p = $('.here'); hud.popover = on ? 'manual' : null; hud.hidden = !on; if (!on) return;
    if (!finger()) hints.start(); if (walk.where) { const w = walk.where(); p.firstChild.textContent = street(w.x, w.y) || 'Lisboa'; p.lastChild.textContent = 'Lisboa'; } hud.showPopover(); if (walk.where && set.mini) sheet.mini($('.mini'), walk.where());
  }
  function boarded(anyway) {      // the screen leaves; with a place to go: fly
    const b = boarding; boarding = null; ahead(false); board.close(); music.stop(); walk.covered = false; if (anyway === undefined) { walk.goal = null; if (b.from) choice(b.from); return say('Back'); } drop(b.to, undefined, true);      // everything is there: the flight never stops to ask again
  }
  function again(to, anyway) {      // from one street to another: a hop if its ground is loaded, else up in steps, over, and down
    const { w, pose } = eyes(), quick = !calm() && target(to); paused = false; over = true; sheet.follow(w.x, w.y, 900 + w.z); if (quick) return drop(to, pose, anyway); bound = { name: 'the city' }; show('fly');
    const far = () => walk.progress() >= 1, on = () => { flight = null; wait.hidden = true; show('aim'); drop(to, undefined, anyway); }, go = () => { if (far()) return on(); flight = { step: () => ({ pose: hang(), waiting: !far(), done: far() }), end: on, skip: () => {} }; };
    if (calm()) return void fade(go); move(pose, up(pose, { ...hang(w.z), h: 2600 }).slice(0, -1), go, undefined, () => {});
  }
  const whole = () => sheet.look(...(small() ? [60, -260, 1500] : [-120, -420, 1700]));      // Baixa, castle and river
  // metro and car: each has its sign on the maps only while the walk has it, the car where it stands now, none while you sit in it. way: like a stop's, where you are put or led to
  const METRO = { icon: 'metro', way: { z: 0, name: 'Metro', stop: 'metro', tip: 'Go down with E' } }, CAR = { icon: 'car', way: { z: 0, name: 'Car', stop: 'car', tip: 'Get in with E' } };
  function signs() {
    const m = walk.metro, c = walk.car, out = []; if (!walk.enter) return out; if (m) { Object.assign(METRO, { x: m.x, y: m.y }); Object.assign(METRO.way, m); out.push(METRO); }
    if (c?.car && !c.inside) { const [x, y] = c.car.p; if (!CAR.free || Math.hypot(x - CAR.x, y - CAR.y) > .1) { const h = c.car.heading(), at = ([f, l]) => [x + f * Math.cos(h) - l * Math.sin(h), y + f * Math.sin(h) + l * Math.cos(h)], all = [[-1, 3.2], [-1, -3.2], [-4.5, 0], [4.5, 0]].map(at), q = all.find(q => walk.spot(...q)); CAR.free = !!q; const [a, b] = q ?? all[0]; Object.assign(CAR, { x, y }); Object.assign(CAR.way, { x: a, y: b, look: [x, y] }); } out.push(CAR); }      // the driver's side first, near enough for E, far enough to see it whole
    return out;
  }
  function rise() {      // from the start screen to the view from straight above
    if (flight || !live) return; const go = () => { flight = null; tab = 'map'; show('aim'); }; over = true; show('fly'); deeper(1); if (calm()) return void fade(go); move(pose(), [{ to: hang(), ms: 900, ease: 'glide' }], go, undefined, () => { flight = null; fade(go); });
  }
  function quit() {      // up to the start screen
    const { w, pose: p } = eyes(), leave = paused; if (flight) return; paused = false; over = false; sheet.me = null; sheet.setWay(null); show('fly'); const top = hang(); whole(); const go = () => { flight = null; show('start'); }; if (calm()) return void fade(go); const to = { ...slant(performance.now() + 1600), g: 0 }; move(leave ? p : top, leave ? up(p, to) : [{ to, ms: 900, ease: 'glide' }], go, undefined, () => { flight = null; fade(go); });
  }

  // ---------- pause: the picture stands still and dark behind the tabs
  function pause(which = 'map') {
    if (screen !== 'street' || !sheet || !walk.where) return; late = performance.now(); document.exitPointerLock?.(); walk.pause(true); paused = true; const { w } = eyes(); hints.let(); if (which === 'map') hints.map(); if (!dialog.open) dialog.showModal(); sheet.size(innerWidth, innerHeight); sheet.me = w; sheet.look(w.x, w.y, small() ? 700 : 1000); choose(which);
  }
  function resume() { paused = false; dialog.close(); show('street'); led = [1e9, 0]; walk.pause(false); }
  function choose(which) { if (which === 'map' && !paused && !over) return rise(); tab = which; show(which === 'map' && !paused ? 'aim' : which); }
  const metres = m => m === null ? '' : `${Math.round(m / 10) * 10} m`;
  function offer() { const w = sheet?.way, b = $('.go'); b.hidden = screen !== 'map' || !w; if (!b.hidden) { const p = walk.where(); b.querySelector('span').textContent = metres(sheet.lead(p.x, p.y)); } }      // a waypoint is set: how far it is by street; go there at once, or walk
  function mark(to) { const w = sheet.way, a = w && sheet.on(w.x, w.y), b = !to.place && sheet.on(to.x, to.y); if (w && (to.place ? to.place === w.place : Math.hypot(a[0] - b[0], a[1] - b[1]) < 14)) { sheet.setWay(null); say('Waypoint removed'); } else { const t = to.place ? { x: (to.place.stand ?? to.place.at)[0], y: (to.place.stand ?? to.place.at)[1], name: to.place.name, place: to.place } : to.stop ? to : point(to.x, to.y); sheet.setWay(t); const w = walk.where(), m = sheet.lead(w.x, w.y); say(`${t.name === 'Waypoint' ? '' : 'Waypoint: '}${t.name}, ${m === null ? 'no street leads there' : `${Math.round(m / 10) * 10} metres`}`); } offer(); }
  const turnTab = d => { const all = TABS.filter(t => t !== 'controls' || !finger()), n = all.length; if (boarding || screen !== 'aim' && !all.includes(screen)) return; choose(all[(all.indexOf(tab) + d + n) % n]); };
  const back = () => { if (boarding) return boarded(); if (screen === 'fly') { const c = landing ?? (flight?.waiting && { screen: 'aim' }); if (!c) return; flight = null; landing = null; wait.hidden = true; name.classList.remove('on'); $('.rush').style.opacity = 0; fade(() => { over = c.screen === 'aim' || c.over; if (!over) { sheet.me = null; whole(); } show(c.screen); if (c.card) choice(c.card); }); } else if (paused) resume(); else if (screen === 'aim') quit(); else if (PAGES.includes(screen)) { const b = screen; if (over) choose('map'); else { show('start'); choice($(`[data-do=${b}]`)); } } };

  let landed = null;

  // ---------- the browser's Back button: from the street to the map, from the map to the start, and only then away. Each step down is one entry in the history of the tab
  const depth = () => paused || screen === 'street' ? 2 : screen === 'start' ? 0 : 1, entry = () => history.state?.menu ?? 0; let wanted = false, mine = false;
  function remember() {      // called when a screen stands
    if (!above || screen === 'load' || screen === 'fly') return; if (wanted) { wanted = false; return travel(); } const to = depth(), at = entry(); if (at > to) { mine = true; history.go(to - at); } else deeper(to);
  }
  function deeper(to) { if (above) for (let i = entry() + 1; i <= to; i++) history.pushState({ ...history.state, menu: i }, ''); }
  function travel() {
    if (mine) { mine = false; return; } if (screen === 'load') return; if (boarding) return void boarded(); if (screen === 'fly') { if (!flight) { wanted = true; return; } flight = null; landing = null; wait.hidden = true; return void fade(() => { over = entry() > 0; if (over) { tab = 'map'; show('aim'); } else { sheet.me = null; whole(); show('start'); } }); } const to = entry(), at = depth(); if (to === at) return;
    if (to > at) { if (at === 0) rise(); else if (landed) drop(landed.place ? { place: landed.place } : landed); else remember(); } else if (at === 2) lift(); else if (over) quit(); else show('start');      // one step at a time, even if the browser jumps over an entry
  }
  addEventListener('popstate', travel);
  function lift() {      // from the street up to the map
    if (flight) return; document.exitPointerLock?.(); walk.pause(true); if (!dialog.open) dialog.showModal(); const { w, pose } = eyes(); paused = false; over = true; sheet.me = null; sheet.setWay(null); show('fly'); sheet.size(innerWidth, innerHeight); sheet.follow(w.x, w.y, 900 + w.z); const go = () => { flight = null; tab = 'map'; show('aim'); };
    if (calm()) fade(go); else move(pose, up(pose, hang(w.z)), go, undefined, () => { flight = null; fade(go); });
  }

  // ---------- in the street: minimap, and the name of the street you walk into
  let called = '', seen = '', since = 0, count = 0, led = [1e9, 0];
  function hudFrame(now) {
    if (!walk.where) { if (walk.failed) first?.classList.add('bad'); return; } if (!live) { live = true; walk.set?.(set); hud.hidden = false; if (styled) first?.remove(); } const w = walk.where(), box = $('.mini'); box.hidden = !set.mini || !!walk.below; if (!box.hidden && now - mapped > 30) { mapped = now; sheet.mini(box, w); } hints.frame(now, w); if (hear) hear.frame?.(now, w, hints.mode); else if (set.sounds && (heard ||= now) && now - heard > 1500) { hear = {}; import(url('sounds.js')).then(m => { hear = m.makeSounds(); hear.level(set.sounds); }, e => console.error('no sounds', e)); } if (count++ % 12) return; if (sheet.way) { const g = sheet.way, d = Math.hypot(g.x - w.x, g.y - w.y); if (g.stop && walk.enter ? d < 2 || d < 14 && hints.line : d < 14) { sheet.setWay(null); say('You are there.'); } else if (Math.hypot(w.x - led[0], w.y - led[1]) > 3) { led = [w.x, w.y]; const t = metres(sheet.lead(w.x, w.y)); $('.togo').textContent = t && `${g.tip ? g.name : g.stop ? `Stop of the ${g.stop}` : 'Waypoint'} ${t}`; } } $('.togo').hidden = !sheet.way || hints.telling; const n = street(w.x, w.y); if (n !== seen) { seen = n; since = now; } if (n && n !== called && now - since > 350) { called = n; if (set.names) { const p = $('.here'); p.firstChild.textContent = n; p.lastChild.textContent = sheet.quarter(w.x, w.y); p.classList.remove('on'); void p.offsetWidth; p.classList.add('on'); say(n, 200); } }
  }

  // ---------- the first loading: the same screen as before a flight (loading.js)
  function firstLoad() { cover_(true); show('load'); board.open(); }
  // the city draws itself under the loading picture, as often as the screen can: hidden, Chrome does not put each of those on the screen. It shows again with its first bright picture, before the loading picture begins to melt
  function cover_(on) { document.documentElement.classList.toggle('covered', on); }
  let since0 = 0, fed = 0;      // when the bar last moved; when a file last arrived (on a slow line the bar stands for long while files still come)
  new PerformanceObserver(l => { if (l.getEntries().some(e => e.responseStatus === undefined || e.responseStatus >= 200 && e.responseStatus < 400)) fed = performance.now(); }).observe({ type: 'resource' });      // a request that failed is no arrival
  let looked = 0; function progress(p, now = 0) {
    if (now - looked > 5000) since0 = now; looked = now;      // the laptop slept, the tab was away or the computer was busy: count afresh
    const percent = Math.floor(p * 100), bad = walk.failed || broken; if (percent === shown && !bad) { if (now - Math.max(since0, fed, walk.heard ?? 0) > SILENCE && wait.hidden) trouble('Loading takes longer than usual.'); return; } if (shown >= 0 && !bad) wait.hidden = true; shown = percent; since0 = now; board.set(p); if (bad && !dialog.classList.contains('bad')) { dialog.classList.add('bad'); trouble('The city could not load. Check your connection.'); }
  }
  function trouble(text) { wait.hidden = false; wait.innerHTML = `${text} <button>Try again</button>`; wait.firstElementChild.onclick = () => location.reload(); wait.firstElementChild.focus(); say(text); }

  // ---------- hands
  const act = {      // what keys and the controller do in the menus
    move([x, y]) { if (boarding) return; if (screen === 'aim' || screen === 'map') return sheet.key({ key: x ? x < 0 ? 'ArrowLeft' : 'ArrowRight' : y < 0 ? 'ArrowUp' : 'ArrowDown', preventDefault() {} }); const all = $$({ start: '.menu button', places: '.places button', settings: '.settings button', controls: '.controls button' }[screen] ?? 'none'), now = root.activeElement, i = all.indexOf(now); if (i < 0) return choice(all[0], true); let j = i; if (screen === 'settings' && x) return now.turn(x); if (screen === 'places') { const a = now.getBoundingClientRect(), d = all.map(b => { const q = b.getBoundingClientRect(), u = q.x + q.width / 2 - a.x - a.width / 2, v = q.y + q.height / 2 - a.y - a.height / 2, along = u * x + v * y; return along > 5 ? along + 3 * Math.abs(u * y + v * x) : 1e9; }), m = Math.min(...d); if (m < 1e9) j = d.indexOf(m); } else j = (i + (x + y) + all.length) % all.length; choice(all[j], true); },
    ok() { if (boarding) return void (root.activeElement?.matches('.board button') && root.activeElement.click()); if (screen === 'fly') flight?.skip(); else if (screen === 'aim' || screen === 'map') sheet.key({ key: 'Enter', preventDefault() {} }); else root.activeElement?.click?.(); }, back, tab: turnTab };
  const board = makeBoard($('.board'), { back, again: fetchAgain });
  $('.sound').onclick = () => { $('[data-set=music]').turn(1); if (!set.music) music.stop(.3); else if (boarding) music.start(); }; addEventListener('visibilitychange', () => { if (document.hidden) music.stop(.3); else if (boarding && set.music) music.start(); });      // a hidden page draws nothing and would never land
  // the whole page goes full screen. Where the browser allows it (Chrome), Esc keeps opening our menu there and leaves full screen only when held
  async function fullScreen() { try { if (document.fullscreenElement) return await document.exitFullscreen(); await document.documentElement.requestFullscreen({ navigationUI: 'hide' }); await navigator.keyboard?.lock?.(['Escape']); } catch (e) { console.warn('full screen', e); } }
  document.addEventListener('fullscreenchange', () => {
    const on = !!document.fullscreenElement; $('.full').hidden = on; $('[data-do=full]').textContent = on ? 'Leave full screen' : 'Full screen';
    if (on && dialog.open) { const at = root.activeElement; dialog.close(); dialog.showModal(); at?.focus({ focusVisible: false }); }      // the page now lies above everything opened before it: open the menu again on top
  });
  if (!document.fullscreenEnabled) $('.full').hidden = $('.fs').hidden = true;      // iPhone
  const doing = { play: () => drop({ place: list[0] }), map: () => choose('map'), places: () => choose('places'), settings: () => choose('settings'), controls: () => choose('controls'), full: fullScreen, about: () => { location.href = '/'; } }; for (const b of $$('[data-do]')) { b.onclick = doing[b.dataset.do]; } dialog.addEventListener('focusin', e => { if (e.target.matches('button') && !e.target.classList.contains('on')) choice(e.target, e.target.matches(':focus-visible')); });
  let mouse = null; dialog.addEventListener('pointermove', e => { if (e.pointerType !== 'mouse') return; const was = mouse; mouse = [e.screenX, e.screenY]; const b = e.target.closest('.menu button, .places button, .settings button, .modes button'); if (was && b && b !== root.activeElement && String(was) !== String(mouse)) choice(b); });      // a page that scrolls under a resting mouse is no choice
  for (const b of $$('[data-tab]')) b.onclick = () => choose(b.dataset.tab); $('.resume').onclick = back; $('.quit').onclick = quit; $('.go').onclick = () => drop(sheet.way); $('.dusk').onclick = () => rise(); $('.open').onclick = () => pause(); $('.full').onclick = fullScreen; $('.in').onclick = () => sheet?.zoom(1.6); $('.out').onclick = () => sheet?.zoom(1 / 1.6);
  for (const b of $$('[data-set]')) { const k = b.dataset.set, all = SETTINGS.find(s => s[0] === k)[3], put = () => { b.querySelector('i').textContent = (all.find(o => o[1] === set[k]) ?? all[0])[0]; walk.set?.(set); if (k === 'sounds') hear?.level?.(set.sounds); if (k === 'music') { $('.sound span').textContent = `Music ${set.music ? 'on' : 'off'}`; $('.sound').setAttribute('aria-pressed', set.music); } }; put(); b.turn = d => { set[k] = all[(all.findIndex(o => o[1] === set[k]) + d + all.length) % all.length][1]; put(); save(); say(`${b.querySelector('b').textContent}: ${b.querySelector('i').textContent}`); }; b.onclick = () => b.turn(1); }
  dialog.addEventListener('pointerdown', e => { if (screen === 'fly') { e.preventDefault(); e.stopPropagation(); if (performance.now() - flown > 450) flight?.skip(); } }, true);      // a double click must not skip the flight it started
  dialog.oncancel = e => e.preventDefault(); dialog.onclose = () => { if (screen !== 'street' && !dialog.open) dialog.showModal(); };
  document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement && screen === 'street' && document.hasFocus()) pause(); });      // Esc only gives the mouse back; in a game that means pause
  for (const t of ['keydown', 'keyup']) addEventListener(t, e => { if (screen === 'street' || screen === 'controls' || t === 'keyup') hints.key(e); }, true); addEventListener('blur', () => hints.let());
  addEventListener('keydown', e => {      // at the window, before the walk sees them
    if (e.altKey && e.key === 'Enter') { e.preventDefault(); e.stopPropagation(); if (!e.repeat) fullScreen(); return; }
    if (e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; if (boarding) { e.stopPropagation(); if (k === 'Escape') { e.preventDefault(); back(); } else if (k === 'n') { if (!e.repeat) $('.sound').click(); } else if (k !== 'Tab' && !(root.activeElement?.matches('.board button') && (k === 'Enter' || k === ' '))) e.preventDefault(); return; } if (screen === 'street') { if (e.repeat) return; if (k === 'k') { e.preventDefault(); e.stopPropagation(); return hints.toggle(); } if (k === 'Enter' && !root.activeElement && hints.skip()) return void e.preventDefault(); if (k !== 'm' && k !== 'Escape') return; e.preventDefault(); e.stopPropagation(); return pause(); }
    e.stopPropagation(); if (k === 'Tab' || screen === 'load') return; const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[k]; if (k === 'Escape') { e.preventDefault(); if (!e.repeat && performance.now() - late > 200) back(); return; } if (k === 'm') { if (!e.repeat) { if (paused && screen === 'map') resume(); else if (paused || screen === 'start') choose('map'); } return; } if (k === 'k' && !finger()) { if (!e.repeat) { if (paused && screen === 'controls') resume(); else if (screen !== 'fly') choose('controls'); } return; }
    if (screen === 'fly') { if ((k === 'Enter' || k === ' ') && !e.repeat) { e.preventDefault(); flight?.skip(); } return; } if (k === 'q' || k === 'e') { if (!e.repeat) turnTab(k === 'q' ? -1 : 1); return; }
    if (k === 'f' && !$('.go').hidden) return void (!e.repeat && drop(sheet.way)); if (screen === 'aim' || screen === 'map') { if (d || '+=-'.includes(k) || root.activeElement === $('.sheet')) { if (sheet.key(e)) $('.sheet').focus({ focusVisible: false }); } return; } if (d) { e.preventDefault(); act.move(d); }
  }, true);
  let held = {}, next = 0; function pad(now) {      // a game controller: stick or cross moves, A chooses, B goes back, the shoulder buttons turn the tabs, Start pauses
    const g = navigator.getGamepads?.().find(Boolean); if (!g) return; const b = i => g.buttons[i]?.pressed, once = (n, on, f) => { if (on && !held[n]) f(); held[n] = on; }, [x, y] = g.axes, aim = screen === 'aim' || screen === 'map', dir = b(14) || x < -.5 ? [-1, 0] : b(15) || x > .5 ? [1, 0] : b(12) || y < -.5 ? [0, -1] : b(13) || y > .5 ? [0, 1] : null;
    once('start', b(9), () => screen === 'street' ? pause() : back()); if (screen === 'street') return; once('ok', b(0), act.ok); once('back', b(1), back); once('go', b(2), () => { if (!$('.go').hidden) drop(sheet.way); }); once('l', b(4), () => turnTab(-1)); once('r', b(5), () => turnTab(1)); if (!dir) next = 0; else if (now >= next) { act.move(dir); next = now + (aim ? 0 : next ? 130 : 380); } if (aim && Math.abs(g.axes[3] ?? 0) > .2) sheet.zoom(1 - g.axes[3] * .05);
  }

  async function begin() {
    // Nothing of the menu shows before its style and the loading screen's title are there; until then the page's own title and bar (#first) stand in the same places
    $('link').onload = async () => { if (above) await Promise.race([board.load().then(() => $('.cover-title').decode()).catch(() => {}), sleep(3000)]); styled = true; host.style.display = ''; if (above) first?.remove(); if (sheet) show(screen); };      // display and not visibility, which an open dialog ignores
    $('link').onerror = () => { first?.classList.add('bad'); host.remove(); };      // an open dialog, even unseen, would keep the page's own Try again from working
    walk.each = frame; if (above) { walk.pause?.(true); dialog.showModal(); firstLoad(); say('Loading the city'); } else show('street'); const own = now => { if (live) return; frame(now); requestAnimationFrame(own); }; requestAnimationFrame(own);
    list = (await get(url('places.json'), 'json')).filter(p => p.state !== 'shut' || !p.stand); for (const p of list) if (p.state !== 'detailed') delete p.laid;      // a place that waits for its release (shut, with a landing spot) is left out altogether: the simple city there stays open to walk
   
    const put = (x, y) => { ring.hidden = x === null || screen === 'fly'; if (x !== null) ring.style.translate = `${x}px ${y}px`; }, shownName = t => { const p = t?.place, text = p?.name ?? (t?.stop ? t.name : t ? called_(t) : ''); const old = $('.name b').textContent, was = name.classList.contains('on'); name.classList.toggle('on', !!t); if (t) $('.name b').textContent = text; if (t) { $('.name span').textContent = p ? p.state === 'detailed' ? 'Detailed' : p.state === 'shut' ? 'Not built yet' : 'Rough' : t.tip ?? (t.stop ? `Stop of the ${t.stop}` : sheet.quarter(t.x, t.y) === text ? '' : sheet.quarter(t.x, t.y)); if (root.activeElement === $('.sheet')) say(text, 350); } if (was !== !!t || t && old !== text) sheet?.measure(); };
    sheet = await makeSheet($('.sheet'), $('.paper'), list, { base: HERE, lens: LENS, find: (x, y) => !live ? null : screen === 'map' ? point(x, y) : find(x, y), leave: to => { if (screen === 'map') mark(to); else if (screen === 'aim' && to.place?.state !== 'shut') drop(to); }, choose: put, point: shownName, rides: () => !!walk.enter, signs });
    sheet.size(innerWidth, innerHeight); whole(); for (const p of list) if (p.state !== 'shut') { const li = document.createElement('li'), b = document.createElement('button'), i = new Image(384, 240); i.src = url(`pictures/${p.picture}.webp`); i.alt = ''; const t = document.createElement('b'), s = document.createElement('span'); t.lang = 'pt'; t.textContent = p.name; s.textContent = p.state === 'detailed' ? 'Detailed' : 'Rough'; b.className = p.state; b.append(i, t, s); b.onclick = () => drop({ place: p }); li.append(b); $('.places ul').append(li); }
    show(screen);
  }
  begin().catch(e => { console.error(e); broken = e; progress(0); });
  return { get open() { return screen !== 'street'; }, get screen() { return screen; }, get live() { return live; }, pause, resume, quit, drop, find, get sheet() { return sheet; }, get flight() { return flight; }, get settings() { return set; }, music, hints, get hear() { return hear; } };
}
