// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Walking on a phone, only in the online version: left half of the screen is a stick, right half looks around. It plays the keys and the mouse the pages already know.
if (matchMedia('(pointer: coarse)').matches) {
  const on = t => t.target.tagName === 'CANVAS' && !t.target.closest('dialog'), down = new Set(), fingers = new Map();
  const key = (code, press) => { if (press === down.has(code)) return; press ? down.add(code) : down.delete(code); dispatchEvent(new KeyboardEvent(press ? 'keydown' : 'keyup', { code, bubbles: true, cancelable: true })); };
  const stick = (x, y) => { key('KeyW', y < -14); key('KeyS', y > 14); key('KeyA', x < -14); key('KeyD', x > 14); key('ShiftLeft', Math.hypot(x, y) > 75); };
  const style = document.createElement('style'); style.textContent = 'canvas{touch-action:none;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}#touch{position:fixed;left:50%;bottom:64px;translate:-50%;z-index:9;margin:0;padding:8px 14px;background:#000a;color:#fff;font:14px/1.3 system-ui;text-align:center;pointer-events:none}'; document.head.append(style);
  addEventListener('touchstart', e => { for (const t of e.changedTouches) if (on(t)) { e.preventDefault(); fingers.set(t.identifier, { walk: t.clientX < innerWidth / 2, x0: t.clientX, y0: t.clientY, x: t.clientX, y: t.clientY }); document.querySelector('#touch')?.remove(); } }, { passive: false });
  addEventListener('touchmove', e => { for (const t of e.changedTouches) { const f = fingers.get(t.identifier); if (!f) continue; e.preventDefault();
    if (f.walk) stick(t.clientX - f.x0, t.clientY - f.y0);
    else { const m = new MouseEvent('mousemove', { bubbles: true, buttons: 1 }); Object.defineProperty(m, 'movementX', { value: 2.4 * (t.clientX - f.x) }); Object.defineProperty(m, 'movementY', { value: 2.4 * (t.clientY - f.y) }); t.target.dispatchEvent(m); }
    f.x = t.clientX; f.y = t.clientY; } }, { passive: false });
  const end = e => { for (const t of e.changedTouches) { if (fingers.get(t.identifier)?.walk) stick(0, 0); fingers.delete(t.identifier); } }; addEventListener('touchend', end); addEventListener('touchcancel', end);
  if (!location.pathname.startsWith('/menu')) { const p = document.createElement('p'); p.id = 'touch'; p.textContent = 'Left thumb walks, right thumb looks around'; document.body.append(p); }
}
