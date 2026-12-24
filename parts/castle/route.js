// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// A visitor's walk with the page's own keys: sh parts/castle/look.sh <folder> castle --js "$(cat parts/castle/route.js)"      prints how far it got
(() => {
  const way = [[483, -194], [482.8, -183], [482.8, -180], [485.5, -180], [493.2, -181.7], [499.9, -182.8], [500, -183.9], [489.3, -182.3], [500, -183.9], [499.9, -182.8], [493.2, -181.7], [485.5, -180.4], [484.5, -177], [485.0, -171.2], [484.8, -167.5], [497, -150], [498.6, -136], [497, -130.8], [493.6, -129.3], [490.4, -127.6], [482, -120], [477.6, -113.9], [472, -116.9], [469.8, -119], [467, -123.9], [465.4, -123.6], [462, -129.3], [460.6, -133.3], [459.6, -135.4], [457.2, -139.6], [455, -144.6], [451.8, -152.4], [455, -144.6], [457.2, -139.6], [459.6, -135.4], [460.6, -133.3], [462, -129.3], [467.6, -120.2], [470.4, -115.8], [484.2, -108.8], [487.5, -108.8], [498.4, -115.8], [484, -140.5], [469.6, -162.8], [471.2, -164.3], [476.6, -166.4], [482.5, -169.8], [485, -171.4], [504.8, -174.8], [506.2, -173.4], [508.6, -169], [511.4, -155.2], [511.6, -153.2], [514.3, -145], [518, -141.4], [522.6, -131.9], [523.6, -129.4], [510.5, -120.2]],
    out = [];
  far.go({ pos: way[0], look: way[1] });
  far.move(1 / 60);
  far.keys.add('f');
  let top = 0;
  for (const [x, y] of way.slice(1)) {
    let n = 0;
    for (; n < 2400; n++) {
      const [a, b] = far.at();
      if (Math.hypot(x - a, y - b) < 0.35) break;
      far.look.y = Math.atan2(y - b, x - a) - Math.PI / 2;
      far.move(1 / 60);
    }
    top = Math.max(top, far.feet);
    if (n === 2400) { out.push(`STUCK at ${far.at().map((v) => v.toFixed(1))}, cannot reach ${x},${y}, feet ${far.feet.toFixed(2)}, touching ${far.touching(...far.at())}, round it ${Array.from({ length: 12 }, (_, q) => [far.at()[0] + 0.45 * Math.cos((q * Math.PI) / 6), far.at()[1] + 0.45 * Math.sin((q * Math.PI) / 6)]).map(([a, b]) => (window.nearCastle?.inside(a, b, far.feet) ? 'castle ' : '') + (far.far.indoors(a, b, far.feet) ? 'in ' : '') + far.far.under(a, b, far.feet + 1.1)?.z.toFixed(2))}`); break; }
    out.push(`${x},${y} z ${far.feet.toFixed(1)}`);
  }
  far.keys.delete('f');
  return out.slice(-4).join(' | ') + ` | ${out.length} of ${way.length - 1} points, highest ${top.toFixed(1)}`;
})()
