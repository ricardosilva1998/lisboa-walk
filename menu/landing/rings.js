// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// The rings of our Graphify graph (drawn by tools/main/graph/rings.py): point at a dot to see its links, click it to turn it to the right side, drag to turn the wheel.
const fig = document.querySelector('.graph'), svg = fig.querySelector('.rings'), wheel = svg.querySelector('.wheel'), bar = fig.querySelector('.turns'), about = fig.querySelector('.about'), find = fig.querySelector('.find'), list = find.querySelector('select');
const small = matchMedia('(max-width: 760px)').matches; if (small) svg.setAttribute('viewBox', '-920 -560 1840 1120');      // the names of single places are hidden there, so the areas move in
const calm = matchMedia('(prefers-reduced-motion: reduce)'), all = q => [...svg.querySelectorAll(q)], TAU = 2 * Math.PI;
const nodes = all('[data-n]').map(g => ({ g, name: g.dataset.name, size: +g.dataset.size, know: +g.dataset.know, a: +g.dataset.a, place: g.classList.contains('place'), text: g.querySelector('text') }));
const level = all('[data-half]').map(t => ({ t, a: +t.dataset.a, r: small && !t.dataset.of ? 455 : +t.dataset.r, half: t.getComputedTextLength() / 2 || +t.dataset.half })), ties = all('[data-t]').map(p => ({ p, t: p.dataset.t.split(' ').map(Number) }));
const byNode = key => Object.fromEntries(all(`[data-${key}]`).filter(p => p.localName === 'path').map(p => [p.dataset[key], p])), rays = byNode('r'), lit = byNode('l'), label = Object.fromEntries(all('[data-of]').map(t => [t.dataset.of, t]));
let turn = 0, chosen = -1, shown = -2, flight = 0, from = null;

function place(to) {
  turn = to; wheel.setAttribute('transform', `rotate(${(turn * 360 / TAU).toFixed(2)})`);
  for (const { t, a, r, half } of level) { const x = Math.sin(a + turn), y = -Math.cos(a + turn); t.setAttribute('x', (x * (r + half)).toFixed(1)); t.setAttribute('y', (y * r + 6).toFixed(1)); }
  for (const n of nodes) if (n.place) {      // no name stands on its head
    const flip = Math.sin(n.a + turn) < -1e-6; if (flip === n.flip) continue; n.flip = flip; const x = n.text.getAttribute('x');
    if (flip) { n.text.setAttribute('transform', `rotate(180 ${x} 0)`); n.text.setAttribute('text-anchor', 'end'); } else { n.text.removeAttribute('transform'); n.text.removeAttribute('text-anchor'); }
  }
}
function fly(to) {
  cancelAnimationFrame(flight); const start = turn, t0 = performance.now(), time = calm.matches ? 0 : 700;
  (function step(now) { const t = time ? Math.min(1, Math.max(0, (now - t0) / time)) : 1, e = t < .5 ? 4 * t ** 3 : 1 - (2 - 2 * t) ** 3 / 2; place(start + (to - start) * e); if (t < 1) flight = requestAnimationFrame(step); })(t0);
}
const note = about.textContent, make = (tag, ...inside) => { const e = document.createElement(tag); e.append(...inside); return e; };
const dot = n => { const i = make('i'); i.style.setProperty('--c', n.place ? '#4f94ea' : '#2fa883'); return i; };
function show(i) {
  if (i === shown) return; shown = i; const near = new Map();
  for (const { p, t } of ties) { const on = t[0] === i || t[1] === i; p.classList.toggle('on', on); if (on) near.set(t[0] === i ? t[1] : t[0], t[2]); }
  for (const k in rays) { rays[k].classList.toggle('on', +k === i); lit[k].classList.toggle('on', +k === i); }
  nodes.forEach((n, k) => { for (const o of [n.g, label[k]]) if (o) { o.classList.toggle('on', k === i); o.classList.toggle('near', near.has(k)); } });
  svg.classList.toggle('one', i >= 0);
  about.classList.toggle('on', i >= 0); if (i < 0) { about.textContent = note; return; }
  const n = nodes[i], best = [...near].sort((a, b) => b[1] - a[1]).slice(0, 3), name = make('b', dot(n), n.name); name.className = 'name';
  const sums = make('p', [[n.size, 'piece', 'pieces'], [near.size, 'link', 'links'], [n.know, 'lesson', 'lessons']].map(([k, one, more]) => `${k.toLocaleString('en')} ${k === 1 ? one : more}`).join(', ')); sums.className = 'sums';
  const lead = make('p', 'Closest to'), links = make('div', ...best.map(([k]) => { const b = make('button', dot(nodes[k]), nodes[k].name); b.type = 'button'; b.dataset.to = k; return b; })); lead.className = 'near-to'; links.className = 'links';
  about.replaceChildren(name, sums, ...(best.length ? [lead, links] : []));
}
function choose(i) {
  chosen = i; list.value = i < 0 ? '' : i; show(i);
  if (i >= 0) { let by = (TAU / 4 - nodes[i].a - turn) % TAU; if (by > Math.PI) by -= TAU; if (by < -Math.PI) by += TAU; fly(turn + by); }
}
const under = e => +(e.target.closest?.('[data-n]')?.dataset.n ?? -1);
const angle = e => { const b = svg.getBoundingClientRect(); return Math.atan2(e.clientY - b.top - b.height / 2, e.clientX - b.left - b.width / 2); };
svg.addEventListener('pointerdown', e => { if (e.button) return; from = { X: e.clientX, Y: e.clientY, at: angle(e), i: under(e), moved: false }; });
svg.addEventListener('pointermove', e => {
  if (!from) { if (e.pointerType === 'mouse') { const i = under(e); show(i >= 0 ? i : chosen); } return; }
  if (!from.moved) { if (Math.hypot(e.clientX - from.X, e.clientY - from.Y) < 5) return; from.moved = true; cancelAnimationFrame(flight); svg.setPointerCapture(e.pointerId); svg.classList.add('held'); from.at = angle(e); }
  const a = angle(e); let by = a - from.at; if (by > Math.PI) by -= TAU; if (by < -Math.PI) by += TAU; from.at = a; place(turn + by);
});
const drop = () => { const f = from; from = null; svg.classList.remove('held'); return f; };
svg.addEventListener('pointerup', () => { const f = drop(); if (f && !f.moved) choose(f.i === chosen ? -1 : f.i); });
svg.addEventListener('pointercancel', drop);
svg.addEventListener('pointerleave', () => { if (!from?.moved) { drop(); show(chosen); } });
for (const [title, place] of [['Places in the city', true], ['Kits and work rooms', false]]) { const g = make('optgroup'); g.label = title; nodes.map((n, i) => [n.name, i]).filter(([, i]) => nodes[i].place === place).sort((a, b) => a[0].localeCompare(b[0], 'pt')).forEach(([n, i]) => g.append(new Option(n, i))); list.append(g); }
about.addEventListener('click', e => { const to = e.target.closest('button')?.dataset.to; if (to) { choose(+to); about.focus({ preventScroll: true }); } });
list.addEventListener('change', () => choose(list.value === '' ? -1 : +list.value));
bar.addEventListener('click', e => { const by = e.target.closest('button')?.dataset.turn; if (by === '0') { choose(-1); fly(Math.round(turn / TAU) * TAU); } else if (by) fly(turn + by * TAU / 9); });
fig.addEventListener('keydown', e => { if (e.key === 'Escape' && chosen >= 0) choose(-1); });
bar.hidden = find.hidden = false; place(0); show(-1);
