// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Stand-in for the walk: the simple city's own page (far/main.js) behind the interface that menu.js needs. Goes away when the shared walk is there.
import * as THREE from 'three';
export function stand(query, walk = {}) {
  Object.assign(walk, { eye: { height: 1.65, fov: 55 }, log: [], progress: () => 0 }); const slow = 1000 * +(query.get('seconds') ?? 0), began = performance.now(); let F = null, paused = false;
  const tick = now => { requestAnimationFrame(tick); walk.each?.(now); }; requestAnimationFrame(tick);      // starts before the simple city's own loop, so the camera is set before it draws
  let rate = 1; addEventListener('mousemove', e => { if (rate === 1 || e.slowed) return; e.stopImmediatePropagation(); const m = new MouseEvent('mousemove', { bubbles: true, buttons: e.buttons }); Object.defineProperties(m, { movementX: { value: e.movementX * rate }, movementY: { value: e.movementY * rate }, slowed: { value: true } }); e.target.dispatchEvent(m); }, true);      // mouse speed, without touching far/
  const HTML = '<canvas tabindex="0" aria-label="The simple city"></canvas><p class="over" id="street"></p><p class="over" id="help"></p><p class="over" id="stats"></p><dialog id="menu"><div id="places"></div></dialog>'; document.body.insertAdjacentHTML('afterbegin', HTML);
  import('/far/main.js').then(() => {
    F = window.far; const f = F.far, feet = (x, y) => { const s = f.under(x, y); return s && !['pool', 'block', 'rail', 'ballast', 'tram_up', 'stone'].includes(s.kind) && !f.indoors(x, y, s.z) ? s : null; };
    Object.assign(walk, { camera: F.camera, pause: on => { walk.log.push(on ? 'pause' : 'on'); if (!on) F.camera.fov = walk.eye.fov; document.querySelector('#street').style.visibility = on ? 'hidden' : ''; if (!on) document.querySelector('canvas').focus(); }, spot: feet, progress: () => { const s = F.stats(), all = s.tiles + s.missing, p = all > 100 ? s.tiles / all : 0; return slow ? Math.min(p, (performance.now() - began) / slow) : query.has('share') ? Math.min(p, +query.get('share')) : p; },
      where: () => { const d = F.camera.getWorldDirection(new THREE.Vector3()), [x, y] = F.at(); return { x, y, z: F.feet, dx: d.x, dy: -d.z }; }, ready: (x, y, step) => !(walk.block?.(step)), land: ({ x, y, look }) => { walk.log.push([x, y, look]); F.go({ pos: [x, y], look }); } });
    walk.set = o => { rate = o.mouse; walk.eye.fov = 55 * o.angle; F.renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5) * o.quality); };
    if (query.has('fail')) walk.failed = 'stand-in';
  }).catch(e => { walk.failed = String(e); console.error(e); });
  return walk;
}
