// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The screen between a click and the flight, when the place is not loaded yet: a comic cover of our own, slanted panels of pictures in two layers, a title, a line about Lisbon, a true bar.
// Pictures and lines are in loading/list.json: a new picture needs no code. The pictures stand still and the bar blinks in steps, so the screen costs next to nothing while the city is being built.
import { get } from './map.js';
const LOOK = 'real';      // 'real' or 'drawn'. The owner chose the realistic look (23 December 2026); the drawn pages stay. Each look is one list in loading/
const LISTS = { drawn: 'list.json', real: 'real.json' };
const HERE = new URL('loading/', import.meta.url), url = f => new URL(f, HERE).href, still = matchMedia('(prefers-reduced-motion: reduce)'), EACH = 7000, EVERY = 5, PAGE = 'lisboa-loading';
export const SILENCE = 30000;      // ms in which nothing at all arrives, before the visitor is asked

export const BOARD = keys => `<div class="board" tabindex="-1" role="group" aria-label="Loading" hidden><div class="slides" aria-hidden="true"></div><img class="cover-title" alt="">${keys}<div class="foot"><div class="meter" role="progressbar" aria-label="Loading the street" aria-valuemin="0" aria-valuemax="100"><i></i></div><b class="pct">0%</b><span class="got"></span><button class="sound" data-sound aria-pressed="true"><kbd>N</kbd> <span>Music on</span></button><p class="stuck" hidden><span role="status"></span><button data-again>Try again</button><button data-back>Back</button></p></div></div>`;
export function makeBoard(el, { back, again, look = LOOK }) {      // el: the .board of the menu's dialog
  const $ = s => el.querySelector(s), slides = $('.slides'), meter = $('.meter'), pct = $('.pct'), stuck = $('.stuck');
  let pages = [], first = 0, lines = [], line = 0, on = null, round = 0, shown = 0, had = null, quiet = 0, retry = 0, trying = false, sign = '', before = 0, next = 0, built = null, under = [], leaving = 0;
  const wait = ms => new Promise(r => setTimeout(r, ms)), caption = p => { p.slide.lastElementChild.textContent = lines.length ? lines[line++ % lines.length] : ''; };
  // a page holds five panels. The visit begins with another page than the last one, then they follow in turn, so none comes twice before all have been shown
  const build = () => built ??= get(url(LISTS[look] ?? `${look}.json`), 'json').then(list => {
    lines = list.lines; line = Math.random() * lines.length | 0; const n = Math.ceil(list.pictures.length / EVERY); pages = Array.from({ length: n }, (_, i) => ({ pictures: Array.from({ length: EVERY }, (_, k) => list.pictures[(i * EVERY + k) % list.pictures.length]) }));
    let last = null; try { last = localStorage.getItem(PAGE); } catch {} first = last === null ? Math.random() * n | 0 : (+last + 1 + (Math.random() * (n - 1) | 0)) % n || 0; try { localStorage.setItem(PAGE, first); } catch {}
    $('.cover-title').src = url(list.title); ready(pages[first], 'high');
  }).catch(e => { built = null; console.error(`loading/${LISTS[look]}`, e); });
  // true when all pictures of a page are there; only then it is shown. A page that lost one is skipped and asked for again next time round
  const ready = (p, priority) => p.ready ??= (() => {
    const s = document.createElement('div'), all = []; s.className = 'slide'; p.pictures.forEach((q, k) => { const panel = document.createElement('div'), frame = document.createElement('div'); panel.className = `panel p${k}`; frame.className = 'frame'; for (const [name, v] of Object.entries(q.fit ?? {})) frame.style.setProperty(`--${name}`, v); for (const c of ['back', 'mid', 'front']) if (q[c]) { const i = new Image(); i.className = c; i.alt = ''; i.fetchPriority = priority; i.src = url(q[c]); all.push(i.decode()); frame.append(i); } panel.append(frame); s.append(panel); });
    s.append(document.createElement('p')); return Promise.all(all).then(() => { p.slide = s; slides.append(s); return true; }, () => { p.ready = null; return false; });
  })();
  async function run() {      // page after page. The one that stands stays until the next is complete, however long that takes
    halt(); const me = round, n = pages.length; let i = on ? (pages.indexOf(on) + (pages[(pages.indexOf(on) + 1) % n].slide ? 1 : 0)) % n : first; on = null;
    while (n) {
      const p = pages[i], ok = await ready(p, on ? 'low' : 'high'); if (me !== round) return; i = (i + 1) % n;
      if (ok) { show(p); ready(pages[i], 'low'); } await wait(ok ? EACH : 1000); if (me !== round) return;
    }
  }
  function show(p) {      // the panels appear one after the other over the old page, never through black. Nothing moves after that: see the note on steps() in menu.css
    caption(p); if (p === on) return; const old = on, me = round; on = p; p.slide.style.zIndex = 1; p.slide.classList.add('on'); if (old) { old.slide.style.zIndex = 0; old.slide.lastElementChild.textContent = ''; }
    const off = () => { if (me === round) old?.slide.classList.remove('on'); }; if (still.matches) return off();
    p.slide.querySelectorAll('.panel').forEach((e, k) => e.animate([{ opacity: 0 }, { opacity: 0 }], k * 160)); setTimeout(off, EVERY * 160);
  }
  function halt() { round++; for (const p of pages) p.slide?.classList.remove('on'); }
  const draw = () => { clearTimeout(next); next = 0; pct.textContent = `${shown}%`; meter.setAttribute('aria-valuenow', shown); meter.firstElementChild.style.transform = `scaleX(${shown / 100})`; };
  const tell = text => { stuck.hidden = false; stuck.firstElementChild.textContent = text; $('[data-again]').hidden = trying; };
  $('[data-again]').onclick = () => { quiet = retry = 0; trying = true; tell('Trying again…'); el.focus({ focusVisible: false }); again(); }; $('[data-back]').onclick = () => back();
  return {
    load: build,      // fetch the first page ahead of the first click
    open() { clearTimeout(leaving); el.classList.remove('leaving'); shown = 0; had = null; $('.got').textContent = ''; this.set(0); stuck.hidden = true; el.hidden = false; under = [...el.parentElement.children].filter(c => c !== el && !c.inert && !c.matches('.say, .credit, .wait')); for (const c of under) c.inert = true; quiet = retry = before = 0; trying = false; el.focus({ focusVisible: false }); build().then(() => { if (!el.hidden) run(); }); },
    // every frame. news: any text that changes when something has arrived; files: some are still outstanding; lost: some failed for good; absent: the server does not have them.
    // The screen stays as long as it takes. Only silence brings the message, never slow work on files that are already here; it goes when something arrives. Lost files are asked for again every 10 s without a click
    hear(news, { files, lost, absent, got }, now) {
      if (got !== undefined) { const mb = `${Math.floor((got - (had ??= got)) / 1e6)} MB`; if ($('.got').textContent !== mb) $('.got').textContent = mb; }      // one big file can take a minute on a slow line and moves no bar: the visitor sees that something comes
      const dt = now - before, slept = !before || dt < 0 || dt > 5000; before = now; if (slept || !files) quiet = retry = 0; else { quiet += Math.min(1000, dt); retry = lost ? retry + Math.min(1000, dt) : 0; }
      if (news !== sign || !files) { sign = news; quiet = 0; stuck.hidden = true; trying = false; } if (retry > 10000) { retry = 0; again(true); }
      if (quiet > (lost ? 3000 : SILENCE) && (stuck.hidden || trying)) { trying = false; tell(absent ? 'Part of the city could not be loaded.' : 'Nothing is arriving. Check your connection.'); $('[data-again]').focus(); }
    },
    // the number and the bar change about four times a second, not with every file
    set(p) { shown = Math.max(shown, Math.floor(Math.max(0, Math.min(1, p || 0)) * 100)); const step = shown - parseInt(pct.textContent); if (step < 0 || step > 4 || shown === 100) draw(); else if (step) next ||= setTimeout(draw, 250); },
    close(slow) { for (const c of under) c.inert = false; under = []; const off = () => { el.hidden = true; el.classList.remove('leaving'); halt(); }; clearTimeout(leaving); if (!slow) return off(); el.classList.add('leaving'); leaving = setTimeout(off, 450); }      // slow: melts into the city behind it
  };
}
