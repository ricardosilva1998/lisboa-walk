// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Asked in the running walk (parts/docas/walkview.mjs --places docas,bridge --eval): exactly one version of the bridge at every distance, and the pillars stop a walker
(async () => { const t = city.square.town, S = t.scene, get = n => S.getObjectByName(n), p = t.spots.all.find(p => p.folder === 'bridge'), out = [], wait = ms => new Promise(r => setTimeout(r, ms));
  for (const [x, y] of [[-3700, -300], [-3300, -900], [-3100, -300], [-3760, -330]]) { city.setCamera({ pos: [x, y, 2 - t.drop(y)], look: [-3800, -500, 20 - t.drop(-500)], mm: 24 }); await wait(2500); out.push({ x, y, e: Math.round(p.e), full: p.full, near: get('bridge near')?.visible, far: get('bridge far')?.visible }); }
  const bad = out.filter(o => o.near === o.far || o.near !== o.full); if (bad.length) console.error('bridge: both or none', JSON.stringify(bad));
  const w = JSON.parse(JSON.stringify({ hit: t.spots.solid(-3745, -330, .45).length > 0, free: t.spots.solid(-3700, -330, .45).length === 0 })); return { out, w }; })()
