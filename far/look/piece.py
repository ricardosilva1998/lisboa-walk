# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""far/cache/look/small-tiles.js + pieces of the rest of Lisbon (small.py PIECES: they join the big city and are drawn beside it) + modern fronts -> far/cache/look/piece-tiles.js.   python3 far/look/piece.py
A piece differs from a small city: it has straight sides, its own copy of every material with its own baked light, its own coarse sheet, and its tiles come and go one by one like the big city's."""
import pathlib, re, sys

L = pathlib.Path(__file__).resolve().parent.parent / "cache/look"
sys.path.insert(0, str(L.parent.parent))
from small import HERE, INSIDE, PIECES, seams

s = (L / "small-tiles.js").read_text()


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


n = len(PIECES)
# ---------- where they are
put("  RING = 1000,\n", "  // pieces of the rest of Lisbon: folder and corners, turning left; convex, at most five; the sides towards today's city\n  PIECES = [\n" + "".join(f"    ['/far-{k}/', {[list(q) for q in v]}, {[i for i, q in enumerate(seams(k)) if HERE in q]}],\n" for k, v in PIECES.items() if (L.parent / f"next/far-{k}").is_dir()) + "  ],\n  BELT = 600, // metres of land of its own round a piece (ring.py)\n  RING = 1000,\n")
# ---------- light: whoever compiles a shader says whose
put("function addLight(s, lift", """// a piece's own copy of a material: the same shader, with the piece's baked light. walking: for what stands round the walker, whose light changes with him
let whose = LIGHT;
const walking = { ...LIGHT, ...Object.fromEntries(['shadowTop', 'skySeen', 'streetWall', 'lightBox'].map((k) => [k, { value: null }])) };
function lit(m, light) {
  const q = m.clone();
  q.onBeforeCompile = (s, r) => {
    const was = whose;
    whose = light;
    m.onBeforeCompile(s, r);
    whose = was;
  };
  q.customProgramCacheKey = () => m.customProgramCacheKey();
  return q;
}
function addLight(s, lift""")
put("  Object.assign(s.uniforms, LIGHT);\n", "  Object.assign(s.uniforms, whose);\n")
put("  for (const k in l) LIGHT[k].value = l[k];\n", "  for (const k in l) LIGHT[k].value = walking[k].value = l[k];\n")
i = s.index("  lanterns.material.onBeforeCompile")
j = s.index("    addLight(s, '1.');", i)
s = s[:j] + "    whose = walking;\n    addLight(s, '1.');\n    whose = LIGHT;" + s[j + len("    addLight(s, '1.');"):]
j = s.index("        addLight(s, '1.');", i)
s = s[:j] + "        whose = walking;\n        addLight(s, '1.');\n        whose = LIGHT;" + s[j + len("        addLight(s, '1.');"):]
# ---------- the land beyond the map is left out under a piece and its belt
put("uniform vec3 holes[${SMALL.length}];", "uniform vec3 holes[${SMALL.length}]; uniform vec4 sides[${5 * PIECES.length || 1}]; uniform float cut[${PIECES.length || 1}];")
put("if (distance(at.xz, holes[i].xy) < holes[i].z) discard;\n", """if (distance(at.xz, holes[i].xy) < holes[i].z) discard;
          for (int i = 0; i < ${PIECES.length}; i++) { float d = -1e9; for (int k = 0; k < 5; k++) d = max(d, dot(at.xz - sides[5 * i + k].xy, sides[5 * i + k].zw)); if (d < cut[i]) discard; }
""")
put("      s.uniforms.holes = { value: holes };\n", "      s.uniforms.holes = { value: holes };\n      s.uniforms.sides = { value: sides };\n      s.uniforms.cut = { value: holes.cut ?? cut };\n      if (!PIECES.length) (s.uniforms.sides.value = [new THREE.Vector4()]), (s.uniforms.cut.value = [-1e9]);\n")
put("landOf(q, triangles, SMALL.map(() => new THREE.Vector3()))", "landOf(q, triangles, noHoles)")
put("  let ringOf = null;\n", """  const noHoles = SMALL.map(() => new THREE.Vector3()),
    cut = PIECES.map(() => -1e9), // metres from the piece's sides within which the big land is not drawn
    beltCut = PIECES.map(() => cut.map(() => -1e9)), // the same for the belt of every piece: not on another's ground, and not where an earlier one has its belt
    cutFor = (i, on) => {
      cut[i] = on ? BELT - 2 : -1e9;
      beltCut.forEach((q, j) => (q[i] = on && i !== j ? (i < j ? BELT - 2 : 0) : -1e9));
    },
    sides = PIECES.flatMap(([, p]) =>
      [...p, p[0]].slice(0, 5).map(([x, y], i) => {
        const [X, Y] = p[(i + 1) % p.length],
          l = Math.hypot(X - x, Y - y);
        return new THREE.Vector4(x, -y, (Y - y) / l, (X - x) / l);
      }),
    ),
    outOf = (i, x, z) => Math.max(...sides.slice(5 * i, 5 * i + 5).map((q) => (x - q.x) * q.z + (z - q.y) * q.w)); // how far outside piece i
  let ringOf = null;
""")
# ---------- the big city's plain blocks for the land beyond its edge give way as well: they stood in the streets in front of the real houses
put("scene.add((blocks = blocksOf(raw, box)));", "scene.add((blocks = blocksOf(raw, box, PIECES.length > 0 && cut)));")
put("c.group.add(ringOf(land_.points, land_.triangles), blocksOf(raw, box));", "c.group.add(ringOf(land_.points, land_.triangles, c.poly && beltCut[c.i]), blocksOf(raw, box, c.poly && beltCut[c.i]));")
put("ringOf = (q, triangles) => landOf(q, triangles, noHoles);", "ringOf = (q, triangles, cut) => landOf(q, triangles, Object.assign([...noHoles], { cut: cut || PIECES.map(() => -1e9) }));")
put("  function blocksOf(raw, box) {", "  function blocksOf(raw, box, giveWay = false) {")
put("attribute float part; varying float roof, up, along; varying vec3 at;')", "attribute float part; varying float roof, up, along; varying vec3 at; flat varying vec2 mid;')")
put("'#include <begin_vertex>\\nroof = min(part, 1.);", "'#include <begin_vertex>\\nmid = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xz; roof = min(part, 1.);")
put("varying float roof, up, along; varying vec3 at;')\n          .replace('#include <color_fragment>', `#include <color_fragment>", "varying float roof, up, along; varying vec3 at; flat varying vec2 mid;' + (giveWay ? ` uniform vec4 sides[${5 * PIECES.length}]; uniform float cut[${PIECES.length}];` : ''))\n          .replace('#include <color_fragment>', `#include <color_fragment>\\n${giveWay ? ` for (int i = 0; i < ${PIECES.length}; i++) { float d = -1e9; for (int k = 0; k < 5; k++) d = max(d, dot(mid - sides[5 * i + k].xy, sides[5 * i + k].zw)); if (d < cut[i]) discard; }` : ''}")
put("      m.onBeforeCompile = (s) => {\n        s.vertexShader = s.vertexShader\n          .replace('#include <common>', '#include <common>\\nattribute float part;", "      m.customProgramCacheKey = () => 'plain blocks' + !!giveWay;\n      m.onBeforeCompile = (s) => {\n        if (giveWay) (s.uniforms.sides = { value: sides }), (s.uniforms.cut = { value: giveWay });\n        s.vertexShader = s.vertexShader\n          .replace('#include <common>', '#include <common>\\nattribute float part;")
# ---------- opening one
put("  const small = SMALL.map(([folder, x, y, r], i) => ({ folder, x, y, r, i, state: around ? 'away' : 'left out', tries: 0 }));\n", """  const small = SMALL.map(([folder, x, y, r], i) => ({ folder, x, y, r, i, state: around ? 'away' : 'left out', tries: 0 }));
  small.push(...PIECES.map(([folder, poly], i) => ({ folder, poly, i, state: around ? 'away' : 'left out', tries: 0 })));
""")
put("      if (light_) {\n        bytes += light_.byteLength;\n        c.light = await readLight(light_);\n      }\n", """      if (light_) {
        bytes += light_.byteLength;
        c.light = await readLight(light_);
      }
      if (c.poly && c.light) {
        const own = { ...LIGHT, ...Object.fromEntries(Object.entries(c.light).map(([k, value]) => [k, { value }])) };
        Object.assign(c, { ground: lit(material, own), brick: lit(brick, own), own, wood: { ...wood } });
        for (const k of ['leaf', 'bark']) c.wood[k] = lit(wood[k], own);
        const [j, packed, picture] = await Promise.all([get(d + 'sheet.json', 'json'), get(d + 'sheet.bin', 'arrayBuffer'), new THREE.TextureLoader().loadAsync(d + 'sheet.webp')]);
        bytes += packed.byteLength;
        picture.colorSpace = THREE.SRGBColorSpace;
        picture.anisotropy = 8;
        const m = lit(sheetMaterial, own);
        m.map = picture;
        c.sheet = { sheet: j, heights: new Uint16Array(await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), m };
      }
""")
put("city: c, x, y, z0, z1, n, m, state: 'away' }));\n", "city: c.poly ? null : c, piece: c.poly ? c : null, x, y, z0, z1, n, m, state: 'away' }));\n")
put("      const d = Math.min(Math.hypot(eye.x - c.x, eye.z + c.y), goal", """      if (c.poly) {
        const at = Math.min(outOf(c.i, eye.x, eye.z), goal ? outOf(c.i, goal.x, goal.z) : Infinity),
          far_ = Math.max(radius(eye.y), goal ? radius(goal.y) : 0);
        if (c.state === 'away' && at < far_ && !(c.wait > performance.now())) openSmall(c);
        if (c.state === 'coming') coming++;
        if (c.state !== 'here') continue;
        // it stands once every tile in reach does; from far away the plain land and its blocks are there again
        if (at > 1.3 * far_ + 600 && c.tiles.every((t) => t.state === 'away')) {
          closePiece(c);
          continue;
        }
        const reach = c.tiles.filter((t) => away(t, eye.x, -eye.z) < radius(eye.y)),
          stands = reach.length > 0 && (c.group.visible || reach.every((t) => t.state === 'here'));
        c.group.visible = stands;
        cutFor(c.i, stands);
        if (c.ends) {
          // where the next piece goes on, so does the street
          const q = c.ends.filter(([x, y]) => !PIECES.some((_, i) => i !== c.i && outOf(i, x, -y) < 4));
          c.fence = q.length ? fences(q) : null;
          if (c.fence) c.group.add(c.fence);
          c.ends = null;
        }
        if (c.fence) c.fence.visible = at < 400;
        if (wood.card && !c.wood.card) Object.assign(c.wood, { soft: wood.soft, card: lit(wood.card, c.own) });
        if (c.light && outOf(c.i, eye.x, eye.z) < 0) walker = c.light;
        continue;
      }
      const d = Math.min(Math.hypot(eye.x - c.x, eye.z + c.y), goal""")
put("    let coming = 0,\n      own = null;\n", "    let coming = 0,\n      own = null,\n      walker = null;\n")
put("    if (own && LIGHT.shadowTop.value !== own.shadowTop) useLight(own);\n", "    if (own && LIGHT.shadowTop.value !== own.shadowTop) useLight(own);\n    walker ??= own;\n    if (walker && walking.shadowTop.value !== walker.shadowTop) for (const k in walker) walking[k].value = walker[k];\n")
# ---------- far away it lets go of its pictures: there may be 60 of them one day
put("  let away_ = false, // one stands in a small city\n", """  function closePiece(c) {
    c.group.visible = false;
    cutFor(c.i, false);
    scene.remove(c.group);
    c.group.traverse((o) => {
      if (o.isInstancedMesh) o.dispose();
      o.geometry?.dispose();
      o.material?.dispose();
    });
    for (const t of c.tiles) tiles.delete(t.id), built.delete(t.id);
    town.lamps = town.lamps.filter((q) => !c.lamps.has(q));
    for (const m of [c.ground, c.brick, c.sheet?.m, c.wood?.leaf, c.wood?.bark, c.wood?.card]) if (m && ![wood.leaf, wood.bark, wood.card].includes(m)) m.dispose();
    for (const t of [c.sheet?.m.map, ...['shadowTop', 'skySeen', 'streetWall', 'softEdge'].map((k) => c.light?.[k])]) t?.dispose();
    Object.assign(c, { state: 'away', light: null, ground: null, brick: null, own: null, wood: null, sheet: null, group: null, tiles: [], tries: 0 });
  }
  let away_ = false, // one stands in a small city
""")
put("        town.lamps.push(...town_.lamps);\n", "        town.lamps.push(...town_.lamps);\n        c.lamps = new Set(town_.lamps);\n")
# ---------- what its tiles are drawn with
put("    const { x: x0, y: y0, w, h, step, nx } = sheet,\n", "    const { sheet: own, heights: high, m: with_ } = t.piece?.sheet ?? { sheet, heights, m: sheetMaterial },\n      { x: x0, y: y0, w, h, step, nx } = own,\n")
put("heights[((y - y0) / step) * nx + (x - x0) / step]", "high[((y - y0) / step) * nx + (x - x0) / step]")
put("    const q = new THREE.Mesh(g, sheetMaterial);\n", "    const q = new THREE.Mesh(g, with_);\n")
put("      h.mesh = new THREE.Mesh(g, brick);\n", "      h.mesh = new THREE.Mesh(g, t.piece?.brick ?? brick);\n")
put("      const mesh = new THREE.Mesh(g, material);\n", "      const mesh = new THREE.Mesh(g, t.piece?.ground ?? material);\n")
put("      h.crowns = many(wood.far, wood.leaf);\n      h.trunks = many(wood.trunk, wood.bark);\n", "      h.crowns = many(wood.far, (t.piece?.wood ?? wood).leaf);\n      h.trunks = many(wood.trunk, (t.piece?.wood ?? wood).bark);\n")
put("        const soft = wood.soft && camera.position.y < 400;", "        const wood_ = t.piece?.wood ?? wood,\n          soft = wood_.soft && camera.position.y < 400;")
put("material = soft ? wood.card : wood.leaf;", "material = soft ? wood_.card : wood_.leaf;")
put("    material,\n", "    material,\n    brick,\n")
put("      const e = under(x, y, z + 1.5)?.z ?? z;\n", "      const e = under(x, y, z + 1.5)?.z ?? z;\n")
# ---------- soft edges: light.py's last layer says what lies on the ground (0 paved, 0.5 bare, 1 grass, 2 m cells); a noisy threshold on it breaks the edge, whatever the triangles do
put("  '74904f',\n  'b09f84',\n", "  '66743f',\n  '9c8f78',\n")  # grass and bare ground as parts/props/skin.js has them in August
put("  live: { value:", "  softEdge: { value: null }, // what lies on the ground there: light.py\n  softHere: { value: 0 }, // 0: this city's light.bin has no such layer\n  live: { value:")
put("if (b.length !== 2 * n + m + 2 * w2 * h2)", "const plain = 2 * n + m + 2 * w2 * h2;\n  if (b.length !== plain && b.length !== plain + n)")
put("  const picture = (a, w, h, format, type) => {", "  const soft = b.length > plain ? new Uint8Array(n) : null;\n  if (soft) for (let j = 0, i = 0; j < h; j++) for (let k = 0, a = 0; k < w; k++, i++) soft[i] = a = (a + b[plain + i]) & 255;\n  const picture = (a, w, h, format, type) => {")
put("    lightBox: new THREE.Vector4(x0 - 0.5, y0 - 0.5, 2 * w, 2 * h),\n", "    lightBox: new THREE.Vector4(x0 - 0.5, y0 - 0.5, 2 * w, 2 * h),\n    softEdge: soft && picture(soft, w, h, THREE.RedFormat, THREE.UnsignedByteType),\n    softHere: soft ? 1 : 0,\n")
put("uniform vec3 look[16]; uniform sampler2D stones;", "uniform vec3 look[16]; uniform sampler2D stones, softEdge; uniform float softHere;")
put("        if (k == 12) { float grass = smoothstep(.10, .34, vSteep + .5 * (n2(at.xz * .11) - .5) * step(.03, vSteep)), dry = n2(at.xz * .06 + 40.); c = mix(c, mix(vec3(.21, .25, .09), vec3(.38, .33, .16), dry), .92 * grass); }",
"""        if (k > 6 && k < 13) { vec2 g = at.xz; float broad = n2(g / 7.3 + 3.), mid = n2(g / 2.1 + 17.), small = mix(n2(g / .55 + 41.), .5, smoothstep(.2, .8, px)), v = k == 11 ? 1. : k == 12 ? .5 : 0.;
          ${LIGHT.shadowTop.value ? 'vec2 su = (vec2(at.x, -at.z) - lightBox.xy) / lightBox.zw; if (softHere > .5 && all(greaterThan(su, vec2(0.))) && all(lessThan(su, vec2(1.)))) v = texture2D(softEdge, su).r;' : ''}
          float s = v + (mid - .5) * .16 + (n2(g / .8 + 7.) - .5) * .22 + (mix(n2(g / .19 + 61.), .5, smoothstep(.08, .3, px)) - .5) * .16, weeds = smoothstep(.56, .74, .55 * broad + .30 * n2(g / .9 + 23.) + .15 * small + .9 * smoothstep(.10, .34, vSteep));
          vec3 lawn = mix(look[11] * vec3(.86, .96, .74), look[11] * vec3(1.16, 1.10, 1.12), mid * .6 + small * .4); lawn = mix(lawn, vec3(.235, .205, .092), .85 * smoothstep(.42, .76, .5 * broad + .32 * mid + .18 * small)); lawn *= .86 + .28 * small;
          vec3 bare = look[12] * (.80 + .22 * broad + .20 * mid) * (.90 + .20 * small); bare = mix(bare, lawn, .75 * weeds);
          float fine_ = 1. - smoothstep(.006, .05, px); if (fine_ > 0.) { bare *= 1. + fine_ * (.34 * (n2(g * 17.) - .5) + .42 * (n2(g * 53.) - .5)); lawn *= 1. + fine_ * (.5 * (n2(g * vec2(41., 97.)) - .5) + .5 * (n2(g * vec2(89., 37.) + 9.) - .5)); }
          float green = k == 11 ? smoothstep(.56, .68, s) : k == 12 ? smoothstep(.72, .84, s) : smoothstep(.76, .86, s), earth = k > 10 ? 1. : .85 * smoothstep(.40, .50, s);
          c = mix(mix(c, bare, earth), lawn, green); }""")
# ---------- modern fronts: colour 29 to 31 on a plain wall (houses.py): look/modern.glsl. Its paint is in the two bits of the old styles and in u (1 + 64 x the rest)
i = s.index("return outc; }`,\n", s.index("vec3 facade(")) + len("return outc; }")
s = s[:i] + "\n" + (pathlib.Path(__file__).parent / "modern.glsl").read_text().rstrip() + s[i:]
put("          if ((kind == 0 || fine > .5) && f > .5) { vec3 plain", """          if (kind == 0 && k > 28) c = modern(k, f, int(mod(floor(raw / 32.), 4.)) + 4 * int(floor(vHouse.x / 64.)), step(128., raw));
          else if ((kind == 0 || fine > .5) && f > .5) { vec3 plain""")
# their balconies: depth 20000 + paint: 1.1 m deep, the first sort with a wall in the paint of the house, the other with a railing
put("""      const [x, y, z, turn, w, deep] = slabs.subarray(6 * i, 6 * i + 6),
""", """      const [x, y, z, turn, w, deep_] = slabs.subarray(6 * i, 6 * i + 6),
        paint = deep_ < 20000 ? -1 : deep_ - 20000,
        deep = paint < 0 ? deep_ : 1100,
        solid = paint >> 2 === 1,
""")
put("        c[q] = rail ? 6 * 32 : 3 * 32 + 10;\n", """        c[q] = rail ? 6 * 32 : 3 * 32 + 10;
        if (paint >= 0 && (solid || !rail)) (c[q] = 30), (f[q] = (paint & 3) * 32), (p[4 * q + 3] = (1 + 64 * (paint >> 2)) * 256), (v[q] = 8 * 1024);
""")
# ---------- roads of the pieces: neutral dark asphalt with a fine grain. Along the side that touches today's city its older, warmer road goes over into it within 40 m
put("  softHere: { value: 0 },", "  ours: { value: [0, 0, 0].map(() => new THREE.Vector4()) }, // up to three sides towards today's city: a point on each and the direction out of the piece; zero: this is that city\n  softHere: { value: 0 },")
put("        Object.assign(c, { ground: lit(material, own)", "        own.ours = { value: [0, 1, 2].map((k) => sides[5 * c.i + PIECES[c.i][2][k]] ?? new THREE.Vector4(1e6, 0, 1, 0)) };\n        Object.assign(c, { ground: lit(material, own)")
put("uniform float softHere;", "uniform float softHere; uniform vec4 ours[3];")
put("        if (k < 2 && vAcross > .5) { float m", """        if (k == 0) { vec2 g = at.xz; float fresh = 1.; for (int i = 0; i < 3; i++) fresh = min(fresh, smoothstep(0., 40., -dot(g - ours[i].xy, ours[i].zw)));
          fresh = max(fresh, marques);
          if (fresh > 0.) { float mid = n2(g * .6), stone_ = 1. - smoothstep(.004, .03, px), grain = 1. - smoothstep(.015, .10, px), age = smoothstep(.40, .70, n2(g * .045 + 7.) * .75 + .25 * n2(g * .31)); vec3 a = mix(vec3(.120, .118, .116), vec3(.164, .160, .155), age) * (.88 + .24 * mid);
            a *= 1. + stone_ * .75 * (n2(g * 130.) - .5) + grain * .40 * (n2(g * 41.) - .5) + .10 * (n2(g * 5.3) - .5); a += stone_ * .11 * step(.86, h2(floor(g * 95.)));
            float vein = abs(n2(g * .33 + 3.) + .35 * n2(g * 1.3) + .06 * n2(g * 7.) - .70); a *= 1. - .50 * grain * (1. - smoothstep(.003, .010, vein)) * smoothstep(.50, .62, n2(g * .055 + 30.));      // cracks, sealed
            vec2 r = floor(g / vec2(11.3, 7.7)), h = fract(g / vec2(11.3, 7.7)); a *= 1. - .20 * step(.86, h2(r)) * step(.1, h.x) * step(h.x, .3 + .5 * h2(r + 3.)) * step(.2, h.y) * step(h.y, .6);
            c = mix(c, a, fresh); } }
        if (k == 15 && abs(abs(vAcross) - .25) < .1) c = vec3(.300, .298, .290) * (.84 + .16 * n2(at.xz * .4 + at.y) + .16 * n2(at.xz * 2.3 + at.y * 3.)) * (1. - .12 * (1. - smoothstep(.02, .10, px)) * n2(at.xz * 31. + at.y * 17.));      // tunnels and their ramps: concrete
        if (k == 0 && vAcross < -.5) { float m = (-.6 - vAcross) * 20., w = fwidth(m) + 1e-4, e = abs(fract(m / 2.5 + .5) - .5) * 2.5; c = mix(c, vec3(.70, .69, .65) * (.9 + .1 * n2(at.xz * 6.)), (1. - smoothstep(.05, .05 + w * 1.5, e)) * min(1., .10 / w) * (.55 + .40 * n2(at.xz * 2.7))); }      // parking bays, worn white lines (build.py, BAYS)
        if (k < 2 && vAcross > .5) { float m""")
# ---------- today's city round the Marques and the park (metres to a line along both; 1 within 330 m, 0 from 480 m on): the new asphalt too, for Avenida and Parque end in grey, and the footpaths are small limestone like theirs, no orange earth
put("        if (k > 6 && k < 13) { vec2 g = at.xz;", """        vec2 mq = at.xz - vec2(-450., -1250.), ml = vec2(-250., -700.); float marques = 1. - smoothstep(330., 480., length(mq - ml * clamp(dot(mq, ml) / dot(ml, ml), 0., 1.))); if (k == 10 && marques > .5) { k = 9; c = mix(look[9], look[1], .35); }
        if (k > 6 && k < 13) { vec2 g = at.xz;""")
# a stadium's small city shares the big city's ground material: its asphalt is the new one too, all of it
put("    softHere: soft ? 1 : 0,", "    softHere: soft ? 1 : 0,\n    ours: [0, 0, 0].map(() => new THREE.Vector4()),")
put("        c.light = await readLight(light_);", "        c.light = await readLight(light_);\n        c.light.ours = [0, 0, 0].map(() => new THREE.Vector4(1e6, 0, 1, 0));")
# ---------- inside a tunnel: no sun, no sky, an even light of its lamps, a little darker than a street in the shade
put("    addLight(s, '.15', false, GROUND_SHADE);", """    addLight(s, '.15', false, GROUND_SHADE);
    s.fragmentShader = s.fragmentShader.replace('reflectedLight.directDiffuse *= mix(1., inSun, own);', 'if (abs(vAcross - .25) < .1 && (vKind < .5 || vKind > 14.5)) { reflectedLight.directDiffuse = vec3(0.); reflectedLight.indirectDiffuse = diffuseColor.rgb * vec3(.98, .92, .80) * .24; } else { reflectedLight.directDiffuse *= mix(1., inSun, own);').replace('vec3(1.), open); } }', 'vec3(1.), open); } } }');""")
# ---------- a grass bank is no wall of stone unless it is steeper than 60 degrees, and the long blocks belong to Belém alone, not to Benfica
put("abs(face.y)) * smoothstep(.36, .46, vSteep));", "abs(face.y)) * smoothstep(.36, .46, vSteep)); if (softHere > .5 && (k == 11 || k == 12)) wall = smoothstep(.55, .45, abs(face.y));")
put("at.x > -3500. && at.x < -2300.", "at.x > -3500. && at.x < -2300. && at.z > -2000.")
# ---------- between the houses: where the layer says paved (light.py) lie old concrete slabs, not earth
put("          c = mix(mix(c, bare, earth), lawn, green); }", """          if (k > 10 && softHere > .5) { vec2 t = g / 1.0 + .5 * vec2(step(.5, fract(g.y * .5)), 0.), tw = fwidth(g) + 1e-4, te = .5 - abs(fract(t) - .5); vec3 slab = vec3(.33, .315, .285) * (.80 + .22 * broad + .14 * mid) * (.93 + .12 * h2(floor(t)) * (1. - smoothstep(.2, .7, px))); slab *= 1. - .35 * (1. - smoothstep(.2, .6, px)) * max(1. - smoothstep(.006, .012 + tw.x, te.x), 1. - smoothstep(.006, .012 + tw.y, te.y)); slab *= 1. + (1. - smoothstep(.01, .06, px)) * .25 * (n2(g * 47.) - .5); bare = mix(slab, bare, smoothstep(.20, .30, v + .10 * (mid - .5))); }
          c = mix(mix(c, bare, earth), lawn, green); }""")
whole = s
for k, v in INSIDE.items():  # a stadium's small city goes when the piece round the stadium stands; out of reach, for the shader wants at least one
    for q in v:
        if (L.parent / f"next/far-{k}").is_dir():
            whole, m = re.subn(rf"\['/far-{q}/', [^\]]*\]", f"['/far-{q}/', 1e7, 1e7, 0]", whole)
            assert m == 1
(L / "piece-tiles.js").write_text(whole)
if "release3" not in sys.argv:  # what follows is handed over for release 3 and write-protected
    sys.exit()
i, j = s.index("  PIECES = [\n"), s.index("  BELT = 600")
(L / "small3-tiles.js").write_text(s[:i] + "  PIECES = [],\n" + s[j:])  # the same without pieces: for a package that has only the stadium cities. small2-tiles.js is the handed-in one (9bd317f83d43) and stays
low = (L / "small3-tiles.js").read_text()  # and with engine's change for the houses that are only cut away when low (hide.json, houses_low)
for a, b in (("      if (hiding && (isGone(id) ||", "      if (hiding && ((!drawn && low.has(id)) || isGone(id) ||"), ("    gone = new Set([...list.streets, ...list.houses].map(String)),\n", "    gone = new Set([...list.streets, ...list.houses].map(String)),\n    low = new Set(list.houses_low), // drawn, and the page cuts them away when low (town.js), but never in anybody's way: the detailed ones are\n")):
    assert low.count(a) == 1
    low = low.replace(a, b)
(L / "small3-low-tiles.js").write_text(low)

# ---------- release 3: the same without the modern fronts in tiles.js. Only the houses round the stadiums use them (more than half of theirs): they get a material of their own, fetched and built when such a city opens, never at the start
glsl = (pathlib.Path(__file__).parent / "modern.glsl").read_text().rstrip()
assert "`" not in glsl and "${" not in glsl and "\\" not in glsl
(L / "release3-fronts.js").write_text("// fronts of tower blocks, flats and offices (look/modern.glsl): tiles.js puts them into the houses of a small city\nexport default `\n" + glsl + "`;\n")
for name in ("small3", "small3-low"):
    t = (L / f"{name}-tiles.js").read_text()
    for a, b in (
        ("\n" + glsl, "${fronts}"),
        ("          if (kind == 0 && k > 28) c = modern(k, f, int(mod(floor(raw / 32.), 4.)) + 4 * int(floor(vHouse.x / 64.)), step(128., raw));\n          else if", "          ${fronts && 'if (kind == 0 && k > 28) c = modern(k, f, int(mod(floor(raw / 32.), 4.)) + 4 * int(floor(vHouse.x / 64.)), step(128., raw)); else '}if"),
        ("export function houseMaterial() {", "export function houseMaterial(fronts = '') {"),
        ("    more = { value: MORE.map((c) => new THREE.Color('#' + c)) };\n", "    more = { value: MORE.map((c) => new THREE.Color('#' + c)) };\n  if (fronts) m.customProgramCacheKey = () => 'houses with modern fronts'; // three.js tells programs apart by the text of onBeforeCompile, the same for both\n"),
        ("  async function openSmall(c) {\n    c.state = 'coming';\n    try {\n", "  let modern = null; // the houses of the small cities: with modern fronts\n  async function openSmall(c) {\n    c.state = 'coming';\n    try {\n      if (houses) modern ??= houseMaterial((await import('./fronts.js')).default);\n"),
        ("t.piece?.brick ?? brick)", "t.city ? modern : brick)"),
    ):
        assert t.count(a) == 1, (t.count(a), a[:80])
        t = t.replace(a, b)
    (L / f"{name.replace('small3', 'release3')}-tiles.js").write_text(t)
