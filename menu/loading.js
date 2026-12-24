// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The screen between a click and the flight, when the place is not loaded yet: a comic cover of our own, slanted panels of pictures in two layers, a title, a line about Lisbon, a true bar.
// Pictures and lines are in loading/list.json: a new picture needs no code. All movement is transform and opacity (Web Animations), so it stays smooth while the city is being built.
import { get } from './map.js';
const LOOK = 'real';      // 'real' or 'drawn'. The owner chose the realistic look (23 December 2026); the drawn pages stay. Each look is one list in loading/
const LISTS = { drawn: 'list.json', real: 'real.json' };
const HERE = new URL('loading/', import.meta.url), url = f => new URL(f, HERE).href, still = matchMedia('(prefers-reduced-motion: reduce)'), EACH = 7000, EVERY = 5;
export const SILENCE = 30000;      // ms in which nothing at all arrives, before the visitor is asked

export const BOARD = keys => `<div class="board" tabindex="-1" role="group" aria-label="Loading" hidden><div class="slides" aria-hidden="true"></div><img class="cover-title" alt="">${keys}<div class="foot"><div class="meter" role="progressbar" aria-label="Loading the street" aria-valuemin="0" aria-valuemax="100"><i></i></div><b class="pct">0%</b><span class="got"></span><button class="sound" data-sound aria-pressed="true"><kbd>N</kbd> <span>Music on</span></button><p class="stuck" hidden><span role="status"></span><button data-again>Try again</button><button data-back>Back</button></p></div></div>`;
export function makeBoard(el, { back, again, look = LOOK }) {      // el: the .board of the menu's dialog
  const $ = s => el.querySelector(s), slides = $('.slides'), meter = $('.meter'), pct = $('.pct'), stuck = $('.stuck');
  let pictures = [], lines = [], line = 0, shown = 0, had = null, quiet = 0, retry = 0, trying = false, sign = '', before = 0, turn = 0, moving = [], built = null, under = [], leaving = 0;
  const caption = s => { s.lastElementChild.textContent = lines.length ? lines[line++ % lines.length] : ''; };
  const build = () => built ??= get(url(LISTS[look] ?? `${look}.json`), 'json').then(list => {      // a page holds five panels
    lines = list.lines; line = Math.random() * lines.length | 0; const all = list.pictures, n = Math.ceil(all.length / EVERY);
    pictures = Array.from({ length: n }, (_, page) => {
      const s = document.createElement('div'); s.className = 'slide';
      for (let k = 0; k < EVERY; k++) { const p = all[(page * EVERY + k) % all.length], panel = document.createElement('div'), frame = document.createElement('div'); panel.className = `panel p${k}`; frame.className = 'frame'; for (const [name, v] of Object.entries(p.fit ?? {})) frame.style.setProperty(`--${name}`, v); for (const c of ['back', 'mid', 'front']) if (p[c]) { const i = new Image(); i.className = c; i.alt = ''; i.src = url(p[c]); i.onerror = () => i.remove(); frame.append(i); } panel.append(frame); s.append(panel); }
      s.append(document.createElement('p')); caption(s); return s;
    });
    $('.cover-title').src = url(list.title); slides.replaceChildren(...pictures);
  }).catch(e => { built = null; console.error(`loading/${LISTS[look]}`, e); });
  const FROM = ['-101%, 0', '0, -101%', '101%, 0', '0, 101%', '101%, 0'];
  function run() {
    halt(); const n = pictures.length; if (!n) return;
    if (still.matches) { let i = 0; const next = () => { pictures.forEach(s => s.classList.remove('on')); const s = pictures[i++ % n]; caption(s); s.classList.add('on'); }; next(); turn = setInterval(next, EACH); return; }
    const all = n * EACH, one = 1 / n, jump = 1e-4, move = (e, frames, t) => moving.push(e.animate(frames, t));
    pictures.forEach((s, i) => {
      const t = { duration: all, delay: i * EACH, iterations: n > 1 ? Infinity : 1, fill: n > 1 ? 'none' : 'both' };      // one page after the other, round and round; a single page slides in once and stays
      move(s, n > 1 ? [{ opacity: 1, zIndex: 1, offset: 0 }, { opacity: 1, zIndex: 1, offset: one }, { opacity: 1, zIndex: 0, offset: one + jump }, { opacity: 1, zIndex: 0, offset: one + 900 / all }, { opacity: 0, zIndex: 0, offset: one + 1200 / all }, { opacity: 0, zIndex: 0, offset: 1 }] : [{ opacity: 1 }, { opacity: 1 }], t);      // the old page stays below until the new one has slid over it: never a black screen
      if (n > 1) move(s.lastElementChild, [{ opacity: 1, offset: 0 }, { opacity: 1, offset: one }, { opacity: 0, offset: one + jump }, { opacity: 0, offset: 1 }], t);
      s.querySelectorAll('.panel').forEach((p, k) => {      // the panels slide in one after the other, then the two layers move slowly against each other
        const go = k * 160 / all, there = go + 450 / all;
        move(p, [{ transform: `translate(${FROM[k]})`, offset: 0 }, { transform: `translate(${FROM[k]})`, offset: go, easing: 'cubic-bezier(.2,.8,.2,1)' }, { transform: 'none', offset: there }, { transform: 'none', offset: 1 }], t);
        p.querySelectorAll('img').forEach(c => { const [x0, x1] = c.className === 'back' ? [-2, 2] : [5, -3]; if (n === 1) return move(c, [{ transform: `translateX(${x0}%)` }, { transform: `translateX(${x1}%)` }], { duration: 2 * EACH, direction: 'alternate', iterations: Infinity, easing: 'ease-in-out' }); move(c, [{ transform: `translateX(${x0}%)`, offset: 0 }, { transform: `translateX(${x1}%)`, offset: one }, { transform: `translateX(${x1}%)`, offset: 1 }], t); });
      });
    });
    turn = setInterval(() => { const s = pictures[Math.random() * n | 0]; if (n === 1 || +getComputedStyle(s).opacity === 0) caption(s); }, EACH);      // lines that are not on screen are swapped for new ones
  }
  function halt() { for (const a of moving) a.cancel(); moving = []; clearInterval(turn); }
  const tell = text => { stuck.hidden = false; stuck.firstElementChild.textContent = text; $('[data-again]').hidden = trying; };
  $('[data-again]').onclick = () => { quiet = retry = 0; trying = true; tell('Trying again…'); el.focus({ focusVisible: false }); again(); }; $('[data-back]').onclick = () => back();
  return {
    load: build,      // fetch the pictures ahead of the first click
    open() { clearTimeout(leaving); el.classList.remove('leaving'); shown = 0; had = null; $('.got').textContent = ''; this.set(0); stuck.hidden = true; el.hidden = false; under = [...el.parentElement.children].filter(c => c !== el && !c.inert && !c.matches('.say, .credit, .wait')); for (const c of under) c.inert = true; quiet = retry = before = 0; trying = false; el.focus({ focusVisible: false }); build().then(() => { if (!el.hidden) run(); }); },
    // every frame. news: any text that changes when something has arrived; files: some are still outstanding; lost: some failed for good; absent: the server does not have them.
    // The screen stays as long as it takes. Only silence brings the message, never slow work on files that are already here; it goes when something arrives. Lost files are asked for again every 10 s without a click
    hear(news, { files, lost, absent, got }, now) {
      if (got !== undefined) { const mb = `${Math.floor((got - (had ??= got)) / 1e6)} MB`; if ($('.got').textContent !== mb) $('.got').textContent = mb; }      // one big file can take a minute on a slow line and moves no bar: the visitor sees that something comes
      const dt = now - before, slept = !before || dt < 0 || dt > 5000; before = now; if (slept || !files) quiet = retry = 0; else { quiet += Math.min(1000, dt); retry = lost ? retry + Math.min(1000, dt) : 0; }
      if (news !== sign || !files) { sign = news; quiet = 0; stuck.hidden = true; trying = false; } if (retry > 10000) { retry = 0; again(true); }
      if (quiet > (lost ? 3000 : SILENCE) && (stuck.hidden || trying)) { trying = false; tell(absent ? 'Part of the city could not be loaded.' : 'Nothing is arriving. Check your connection.'); $('[data-again]').focus(); }
    },
    set(p) { shown = Math.max(shown, Math.floor(Math.max(0, Math.min(1, p || 0)) * 100)); if (pct.textContent !== `${shown}%`) { pct.textContent = `${shown}%`; meter.setAttribute('aria-valuenow', shown); meter.firstElementChild.style.transform = `scaleX(${shown / 100})`; } },
    close(slow) { for (const c of under) c.inert = false; under = []; const off = () => { el.hidden = true; el.classList.remove('leaving'); halt(); }; clearTimeout(leaving); if (!slow) return off(); el.classList.add('leaving'); leaving = setTimeout(off, 450); }      // slow: melts into the city behind it
  };
}
