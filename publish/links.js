// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Only in the online preview: one walk without page changes. The detailed walk (/city/: Rossio and Rua Augusta) loads in a frame behind the menu; it fades in where it is built
// and the simple city takes over where it ends. The page underneath keeps the keys, the mouse and the menu and passes them on.
// shortcut: two pictures on one page, goes away when menu, simple city and detail share one scene (app/walk.js)
if (top !== self) document.head.append(Object.assign(document.createElement('style'), { textContent: 'p { display: none !important }' }));      // inside the frame: the menu has its own texts
else if (!location.pathname.startsWith('/menu')) location.replace('/menu/');
else {
  const S = await fetch('/city/data/rua-augusta.json').then(r => r.json()), [[x0, y0], [x1, y1]] = S.axis, SOUTH = Math.min(...S.houses.flatMap(h => h.y)) + 3, DEG = 180 / Math.PI;
  const detailed = (x, y, inset = 0) => y > -101.5 ? x > -46 + inset && x < 47 - inset && y < 93 - inset : y > SOUTH + inset && Math.abs(x - x0 - (x1 - x0) * (y - y0) / (y1 - y0)) < 16.8 - inset;
  while (!(window.walk?.land && window.far && walk.progress() >= 1)) await new Promise(r => setTimeout(r, 200));      // the simple city first
  const F = window.far, frame = Object.assign(document.createElement('iframe'), { src: '/city/?nobrands', title: 'Rossio and Rua Augusta', tabIndex: -1 }), keys = new Set(); let D = null, inside = false, paused = true, synced = null;
  frame.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;border:0;opacity:0;transition:opacity .35s;pointer-events:none'; document.querySelector('canvas').after(frame);
  frame.contentWindow.hold = 1; frame.contentWindow.beat = 0; frame.addEventListener('load', () => { Object.assign(frame.contentWindow, { hold: inside ? 0 : 1, beat: 0 }); });
  const hold = v => { frame.contentWindow.hold = v; }, city = () => D ??= frame.contentWindow.city?.ready ? frame.contentWindow.city : null, built = y => city() && (D.square || y < -106);
  const facing = c => { const e = c.matrixWorld.elements; return [-e[8], e[10], -e[9]]; }, ground = (x, y) => { let s = F.far.under(x, y), low = s; while (s && (s = F.far.under(x, y, s.z - 2))) low = s; return low?.z ?? F.feet; };
  let near = [1e9, 0], rest = 0; function prepare(x, y) {      // the street builds itself round a place in small steps, unseen, while you fly or walk there
    if (inside || Math.hypot(x - near[0], y - near[1]) < 15) return; near = [x, y]; D.jump({ pos: [x, y, 1.65], look: [x, y + 9, 1.65] }); hold(0); clearTimeout(rest); rest = setTimeout(() => { if (!inside) hold(2); }, 6000);
  }
  async function warm() {      // while you are in the menu: draw the square once in every direction, so that its materials are ready when you land
    const next = () => new Promise(requestAnimationFrame); hold(0); for (const [x, y] of [[12, -65], [35, -98]]) for (let a = 0; a < 6; a++) { if (inside) return; D.jump({ pos: [x, y, 1.65], look: [x + 9 * Math.cos(a), y + 9 * Math.sin(a), 2.5] }); for (let i = 0; i < 12; i++) await next(); } near = [1e9, 0]; prepare(16, -66); window.joined.warm = true;
  }
  function enter(x, y, [dx, dy, dz]) {
    prepare(x, y); clearTimeout(rest); near = [1e9, 0]; D.jump({ pos: [x, y, 1.65], look: [x + dx * 9, y + dy * 9, 1.65 + dz * 9], mm: 18 / Math.tan(F.camera.fov / 2 / DEG) / Math.max(1, innerWidth / innerHeight) });
    inside = true; hold(0); frame.style.opacity = 1; setTimeout(() => { if (inside) window.asleep = true; }, 400); sync();
  }
  function sync() { const { x, y } = D.me; F.camera.position.set(x, ground(x, y) + walk.eye.height, -y); F.camera.quaternion.copy(D.camera.quaternion); F.camera.updateMatrixWorld(); synced = F.camera.position.clone(); }
  function leave() { inside = false; synced = null; window.asleep = false; frame.style.opacity = 0; hold(2); }
  const { pause, land, where, ready } = walk;
  Object.assign(walk, {
    pause: on => { pause(on); paused = on; if (inside) hold(on ? 2 : 0); },
    ready: (x, y, step) => { if (detailed(x, y) && built(y)) prepare(x, y); return ready(x, y, step); },
    where: () => inside ? { ...where(), x: D.me.x, y: D.me.y, z: ground(D.me.x, D.me.y) } : where(),
    land: to => { land(to); if (detailed(to.x, to.y) && built(to.y)) { const d = [to.look[0] - to.x, to.look[1] - to.y, (to.look[2] ?? walk.eye.height + ground(to.x, to.y)) - ground(to.x, to.y) - walk.eye.height], n = Math.hypot(...d); enter(to.x, to.y, d.map(v => v / n)); } },
  });
  // the graphics card was reset (too little memory, a driver update): start again at the same spot instead of a white picture
  const spot = JSON.parse(sessionStorage.getItem('spot')); sessionStorage.removeItem('spot'); if (spot) { document.querySelector('#lisboa-menu').shadowRoot.querySelector('.menu button').click(); const back = setInterval(() => { if (paused) return; clearInterval(back); walk.land(spot); }, 100); }
  const again = () => { const w = walk.where(); if (!paused) sessionStorage.setItem('spot', JSON.stringify({ x: w.x, y: w.y, look: [w.x + w.dx * 9, w.y + w.dy * 9, w.z + walk.eye.height] })); setTimeout(() => location.reload(), 500); }; F.renderer.domElement.addEventListener('webglcontextlost', again);
  let warmed = false; requestAnimationFrame(function tick() {
    requestAnimationFrame(tick);
    if (!warmed && city()?.square) { warmed = true; D.renderer.domElement.addEventListener('webglcontextlost', again); warm(); }
    if (inside && paused) { if (F.camera.position.distanceTo(synced) > .5) leave(); return; }      // the menu flies off with the camera
    if (paused || F.wanted || F.flying) return;
    if (!inside) { const [x, y] = F.at(); if (!city()) return; if (detailed(x, y, 1) && built(y)) enter(x, y, facing(F.camera)); else if (warmed && detailed(x, y, -40)) prepare(x, y); return; }
    sync(); const f = keys.has('KeyW') + keys.has('ArrowUp') - keys.has('KeyS') - keys.has('ArrowDown'), s = keys.has('KeyD') + keys.has('ArrowRight') - keys.has('KeyA') - keys.has('ArrowLeft'); if (!f && !s) return;
    const { x, y } = D.me, [dx, dy, dz] = facing(F.camera), a = Math.atan2(dy, dx) - Math.atan2(s, f), u = Math.cos(a), v = Math.sin(a); if (detailed(x + u * 1.2, y + v * 1.2)) return;      // still in the detailed part
    let z = ground(x, y); for (const m of [1.2, 2.5, 4, 6, 8]) { const g = F.far.under(x + u * m, y + v * m, z + 1.1); if (!g || g.z < z - 1.2 || F.far.indoors(x + u * m, y + v * m, z)) return; z = g.z; }      // a wall, not a street
    const at = [x + u * 1.2, y + v * 1.2]; leave(); F.go({ pos: at, look: [at[0] + dx * 9, at[1] + dy * 9, ground(...at) + walk.eye.height + dz * 9] });
  });
  // keys and mouse reach the frame as if it had them itself
  for (const type of ['keydown', 'keyup']) addEventListener(type, e => { if (e.metaKey || e.ctrlKey) return; type === 'keydown' ? keys.add(e.code) : keys.delete(e.code); const w = frame.contentWindow; w.dispatchEvent(new w.KeyboardEvent(type, { code: e.code, key: e.key, bubbles: true, cancelable: true })); });
  addEventListener('blur', () => { keys.clear(); frame.contentWindow.dispatchEvent(new Event('blur')); });
  document.addEventListener('mousemove', e => { const c = document.querySelector('canvas'), w = frame.contentWindow; if (!inside || document.pointerLockElement !== c && !(e.buttons & 1 && e.target === c)) return;
    const m = new w.MouseEvent('mousemove', { bubbles: true, buttons: 1 }); Object.defineProperties(m, { movementX: { value: e.movementX }, movementY: { value: e.movementY } }); w.document.querySelector('canvas').dispatchEvent(m); });
  window.joined = { detailed, ground, get inside() { return inside; }, get ready() { return !!D?.square; }, get progress() { return city()?.loading?.progress ?? 0; }, get city() { return D; } };
}
