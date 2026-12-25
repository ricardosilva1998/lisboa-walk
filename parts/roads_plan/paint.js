// Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
// Lines on the roads (paint.py):  const paint = await addPaint(scene, '/paint/');  then paint.follow(x, y) now and then, in our metres. Draws on top of the ground that is there and moves nothing.
// The paint multiplies what lies below it, so sun, shade, baked light and wear come from the road itself.
import * as THREE from 'three';

const NEAR = 380, FAR = 520; // metres to a tile: fetched, dropped
const material = () => new THREE.ShaderMaterial({
  name: 'road_paint', transparent: true, depthWrite: false, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8,
  blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.DstColorFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, // road x (1 + paint)
  vertexShader: `attribute vec4 mark; varying vec4 vMark; varying vec3 at; varying float far_; void main() { vMark = mark; vec4 w = modelMatrix * vec4(position, 1.); at = w.xyz; vec4 e = viewMatrix * w; far_ = -e.z; gl_Position = projectionMatrix * e; }`,
  fragmentShader: `varying vec4 vMark; varying vec3 at; varying float far_;      // mark: metres right of the line, metres along it, kind, length
    float h(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
    float n(vec2 p) { vec2 i = floor(p), f = fract(p); f *= f * (3. - 2. * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + 1.), f.x), f.y); }
    float box(vec2 p, vec2 a, vec2 b, vec2 w) { vec2 s = smoothstep(a - w, a + w, p) * (1. - smoothstep(b - w, b + w, p)); return s.x * s.y; }
    float head(vec2 p, float w, float l) { return p.y < 0. || p.y > l ? 0. : step(abs(p.x), w * (1. - p.y / l)); }      // a triangle standing on p.y = 0
    float word(vec2 p) { ivec2 c = ivec2(floor(p * vec2(17., 7.))); if (c.x < 0 || c.x > 16 || c.y < 0 || c.y > 6) return 0.; int r = 6 - c.y, b = r == 0 ? 123983 : r == 1 || r == 2 ? 70736 : r == 3 ? 123982 : r < 6 ? 70721 : 123806; return float((b >> (16 - c.x)) & 1); }
    void main() {
      float u = vMark.x, v = vMark.y, l = vMark.w, a = 1.; int k = int(vMark.z + .5); vec2 w = fwidth(vMark.xy) + 1e-4;
      if (k == 1) { float e = abs(fract(v / 4.) - .5); a = mix(1. - smoothstep(.25 - w.y / 4., .25 + w.y / 4., e), .5, smoothstep(.8, 2.5, w.y)); }      // 2 m painted, 2 m not
      else if (k == 3) { float e = abs(fract(v / 3.) - .5); a = mix(1. - smoothstep(.25 - w.y / 3., .25 + w.y / 3., e), .5, smoothstep(.6, 2., w.y)); }      // bus lane: broad, 1.5 m
      else if (k == 4) a = max(1. - smoothstep(.10, .10 + w.x, abs(u + .95)), 1. - smoothstep(.05, .05 + w.y, abs(mod(v, 5.5) - 2.75))) * (1. - smoothstep(.3, 1.2, w.y));      // a row of bays: line to the lanes, a stroke every 5.5 m
      else if (k == 10) a = word(vec2(u / 1.7 + .5, v / l));
      else if (k > 4) { bool s = k == 5 || k > 7; vec2 p = vec2(u, v);      // arrows, 2.1 m
        a = s ? max(box(p, vec2(-.09, 0.), vec2(.09, 1.3), w * .5), head(p - vec2(0., 1.25), .27, .85)) : box(p, vec2(-.09, 0.), vec2(.09, 1.25), w * .5);
        if (k != 5) { float d = k == 6 || k == 8 ? -1. : 1., y = s ? .75 : 1.15; vec2 q = vec2(u * d, v - y); a = max(a, max(box(q, vec2(0., -.12), vec2(.22, .12), w * .5), head(vec2(q.y, q.x - .18), .38, .27))); } }
      float worn = .55 + .45 * n(at.xz * 2.3) - .35 * smoothstep(.62, .85, n(at.xz * .33 + 9.)) - .25 * step(.8, n(at.xz * 17.)) * (1. - smoothstep(4., 14., far_));
      a *= clamp(worn, .12, 1.) * (1. - smoothstep(220., 360., far_)); if (a < .01) discard;
      gl_FragColor = vec4(vec3(2.6, 2.6, 2.5) * a, 1.); }`,
});

export async function addPaint(scene, base) {
  const { tile: S, tiles } = await fetch(base + 'paint.json').then((r) => r.json()), m = [material(), new THREE.MeshBasicMaterial({ name: 'tunnel_lamp', color: 0xfff1d6, side: THREE.DoubleSide })], all = tiles.map(([id, x, y]) => ({ id, x, y }));
  async function load(t) {
    t.state = 1;
    try {
      const r = await fetch(`${base}${t.id}.paint`), b = new DataView(await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), pos = [], mark = [], idx = [], lamps = [];
      for (let o = 0; o < b.byteLength; ) {
        const kind = b.getUint8(o), n = b.getUint8(o + 1), half = b.getUint8(o + 2) / 200, p = []; let s = b.getUint32(o + 4, true) / 100, long = 0; o += 8;
        for (let i = 0; i < n; i++, o += 6) p.push([b.getInt16(o, true) / 100 + S / 2, b.getInt16(o + 2, true) / 100 + S / 2, b.getUint16(o + 4, true) * 0.004 - 20 + 0.012]);
        for (let i = 1; i < n; i++) long += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
        for (let i = 0; i < n; i++) {
          const a = p[Math.max(0, i - 1)], c = p[Math.min(n - 1, i + 1)], l = Math.hypot(c[0] - a[0], c[1] - a[1]) || 1, x = (c[1] - a[1]) / l, y = -(c[0] - a[0]) / l; // to the right
          if (i) s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
          for (const e of [-half, half]) { pos.push(p[i][0] + x * e, p[i][2], -(p[i][1] + y * e)); mark.push(e, s, kind, long); }
          if (i) { const k = pos.length / 3 - 4; (kind === 11 ? lamps : idx).push(k, k + 1, k + 2, k + 2, k + 1, k + 3); }
        }
      }
      if (!t.state) return; // gone meanwhile
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('mark', new THREE.Float32BufferAttribute(mark, 4)); g.setIndex([...idx, ...lamps]); g.addGroup(0, idx.length, 0); if (lamps.length) g.addGroup(idx.length, lamps.length, 1);
      t.mesh = new THREE.Mesh(g, m); t.mesh.name = 'road_paint'; t.mesh.position.set(t.x, 0, -t.y); t.mesh.renderOrder = 1; scene.add(t.mesh);
    } catch (e) { console.warn('paint', t.id, e); t.state = 0; t.wait = performance.now() + 10000; }
  }
  return {
    material: m,
    follow(x, y) { // returns how many are still on their way
      let due = 0;
      for (const t of all) { const d = Math.hypot(Math.max(t.x - x, 0, x - t.x - S), Math.max(t.y - y, 0, y - t.y - S));
        if (!t.state && d < NEAR && !(t.wait > performance.now())) load(t); else if (t.state && d > FAR) { if (t.mesh) { scene.remove(t.mesh); t.mesh.geometry.dispose(); t.mesh = null; } t.state = 0; }
        if (t.state && !t.mesh) due++; }
      return due;
    },
  };
}
