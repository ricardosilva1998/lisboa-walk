// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// What lies at a point: every surface from above, and from the side, with the names of its objects. SPOTS='{"a": [x, y, z, dx, dy]}' (dx, dy: across the border), else as steps.mjs
const V = JSON.parse(process.env.SPOTS);
export default async ({ run, sleep, log }) => {
  const wait = async (code, most) => { const t = Date.now(); while (Date.now() - t < most * 1000) { if (await run(`!!(${code})`)) return true; await sleep(100); } return false; };
  await wait(`window.walk?.progress?.() >= 1 && document.querySelector('#lisboa-menu')?.shadowRoot?.querySelector('[data-do=play]')`, 90); await run(`document.querySelector('#lisboa-menu').shadowRoot.querySelector('[data-do=play]').click()`); await wait('!far.flying', 90);
  for (const [n, [x, y, z, dx, dy]] of Object.entries(V)) {
    const cam = `(() => { const t = joined.city.town, h = (x, y, q) => [x, y, q - t.drop(y)]; joined.city.setCamera({ pos: h(${x + 4 * dx}, ${y + 4 * dy}, ${z + 1.7}), look: h(${x}, ${y}, ${z}), mm: 24 }); return 1; })()`;
    await run(cam); await sleep(4000); await wait(`(${cam}, !joined.city.town.busy)`, 30); await sleep(1500);
    log(n, await run(`(async () => {
      const THREE = await import('three'), t = joined.city.town, R = new THREE.Raycaster(), out = {}; R.layers.enableAll();
      const scenes = [...new Set([t.scene, joined.city.square?.scene, joined.city.scene].filter(Boolean))]; for (const s of scenes) s.updateMatrixWorld(true);
      const hit = (o, d, far) => { R.set(new THREE.Vector3(...o), new THREE.Vector3(...d).normalize()); R.near = 0; R.far = far; const l = []; for (const s of scenes) s.traverseVisible(m => { if (!m.isMesh) return; try { const h = []; m.raycast(R, h); for (const k of h) { let p = m, name = []; while (p && name.length < 4) { if (p.name) name.push(p.name); p = p.parent; } l.push([k, name.join('<') || m.type, [].concat(m.material).map(q => q.name).join()]); } } catch (e) {} }); return l; };
      for (const s of [-.6, -.3, -.1, 0, .1, .3, .6]) { const x = ${x} + s * ${dx}, y = ${y} + s * ${dy}; out[s] = hit([x, ${z} + .6 - t.drop(y), -y], [0, -1, 0], 1.2).map(([k, n, m]) => (k.point.y + t.drop(y)).toFixed(3) + ' ' + n + ' [' + m + ']').sort().reverse().slice(0, 6); }
      return JSON.stringify(out, null, 1); })()`));
  }
};
