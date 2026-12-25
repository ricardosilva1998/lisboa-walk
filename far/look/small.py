# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""far/cache/look/roofs-tiles.js (the page's tiles.js of r36) + small cities of their own (far/small.py) -> far/cache/look/small-tiles.js.   python3 far/look/small.py"""
import pathlib

L = pathlib.Path(__file__).resolve().parent.parent / "cache/look"
s = (L / "roofs-tiles.js").read_text()


def put(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90])
    s = s.replace(a, b)


# the light: unpacked and switched on are two things now, because each city has its own
put("async function loadLight(packed) {", "async function readLight(packed) {")
put("""  LIGHT.shadowTop.value = picture(top, w, h, THREE.RedFormat, THREE.HalfFloatType);
  LIGHT.skySeen.value = picture(seen, w / 2, h / 2, THREE.RedFormat, THREE.UnsignedByteType);
  LIGHT.streetWall.value = picture(wall, w2, h2, THREE.RGFormat, THREE.UnsignedByteType);
  LIGHT.lightBox.value.set(x0 - 0.5, y0 - 0.5, 2 * w, 2 * h);
}
""", """  return {
    shadowTop: picture(top, w, h, THREE.RedFormat, THREE.HalfFloatType),
    skySeen: picture(seen, w / 2, h / 2, THREE.RedFormat, THREE.UnsignedByteType),
    streetWall: picture(wall, w2, h2, THREE.RGFormat, THREE.UnsignedByteType),
    lightBox: new THREE.Vector4(x0 - 0.5, y0 - 0.5, 2 * w, 2 * h),
  };
}
const useLight = (l) => {
  for (const k in l) LIGHT[k].value = l[k];
};
""")
put("    await loadLight(light);\n", "    useLight((mainLight = await readLight(light)));\n")
put("    busy = 0,\n    bytes = 0,\n", "    busy = 0,\n    mainLight = null,\n    bytes = 0,\n")

# where they are
put("export async function openFar(scene, { hide = false, base = '/far/', houses = true, around = true } = {}) {\n  const get = async (f, as, tries = 4) => {\n",
    """// small cities of their own, far from the rest (small.py): folder, middle, radius of their ground. They come when one gets near, and stand on a ring of land of their own out to RING (ring.py)
const SMALL = [
    ['/far-luz/', -2401.3, 5325.9, 400],
    ['/far-alvalade/', -134.0, 5580.9, 400],
  ],
  RING = 1000,
  COME = 1800; // metres from the edge of its ground
export async function openFar(scene, { hide = false, base = '/far/', houses = true, around = true } = {}) {
  const get = async (f, as, tries = 4) => {
""")
put("        const r = await fetch(base + f, { cache: 'no-cache' });", "        const r = await fetch(f[0] === '/' ? f : base + f, { cache: 'no-cache' });")
put("await unpack(`tiles/${t.id}.${file}`)", "await unpack(`${t.file ?? `tiles/${t.id}`}.${file}`)")
put("await get(`tiles/${t.id}.tile`, 'arrayBuffer')", "await get(`${t.file ?? `tiles/${t.id}`}.tile`, 'arrayBuffer')")

# the land beyond the map: one material for the big one, with holes, and one for the rings
put("""    const { points: q, triangles } = await get('data/outside.json', 'json'),
      g = new THREE.BufferGeometry(),
      m = new THREE.MeshLambertMaterial();
""", """    const landOf = (q, triangles, holes) => {
    const g = new THREE.BufferGeometry(),
      m = new THREE.MeshLambertMaterial();
""")
put("      Object.assign(s.uniforms, LAND);\n", "      Object.assign(s.uniforms, LAND);\n      s.uniforms.holes = { value: holes };\n")
put("uniform vec4 landBox; uniform vec4 edge[", "uniform vec4 landBox; uniform vec3 holes[${SMALL.length}]; uniform vec4 edge[")
put("          `float px = length(fwidth(at)), blur", "          `for (int i = 0; i < ${SMALL.length}; i++) if (distance(at.xz, holes[i].xy) < holes[i].z) discard;\n          float px = length(fwidth(at)), blur")
put("""    land.name = 'far: land beyond the map';
    scene.add(land);
  }
""", """    land.name = 'far: land beyond the map';
    return land;
    };
    ringOf = (q, triangles) => landOf(q, triangles, SMALL.map(() => new THREE.Vector3()));
    const { points, triangles } = await get('data/outside.json', 'json');
    scene.add(landOf(points, triangles, holes));
  }
""")
put("  let landAsked = !around,\n", "  let landAsked = !around,\n")
put("  if (around) {\n    // the land beyond the map: a hazy backdrop, no detail\n", """  const holes = SMALL.map(() => new THREE.Vector3()); // x, z, metres: where a small city stands with land of its own
  let ringOf = null;
  if (around) {
    // the land beyond the map: a hazy backdrop, no detail
""")

# its plain houses: the same blocks, made by one function
put("""      LAND.landBox.value.set(box.x, box.y, box.w, box.h);
""", """      LAND.landBox.value.set(box.x, box.y, box.w, box.h);
      scene.add((blocks = blocksOf(raw, box)));
    } catch (e) {
      console.warn(e); // the plain backdrop stays
    }
  }
  function blocksOf(raw, box) {
""")
put("""      blocks = new THREE.Group();
      blocks.name = 'far: houses beyond the map';
""", """      const blocks = new THREE.Group();
      blocks.name = 'far: houses beyond the map';
""")
put("""        blocks.add(mesh);
      }
      scene.add(blocks);
    } catch (e) {
      console.warn(e); // the plain backdrop stays
    }
  }
""", """        blocks.add(mesh);
      }
      return blocks;
  }
  // ---------- small cities of their own
  const small = SMALL.map(([folder, x, y, r], i) => ({ folder, x, y, r, i, state: around ? 'away' : 'left out', tries: 0 }));
  function fences(ends) {
    // where a street stops: panels of sheet metal on feet of concrete, as round a building site
    const wide = 2.2,
      at = ends.flatMap(([x, y, z, a, w]) => {
        const n = Math.max(1, Math.round(w / wide));
        return Array.from({ length: n }, (_, k) => [x - Math.sin(a) * (k - (n - 1) / 2) * wide, y + Math.cos(a) * (k - (n - 1) / 2) * wide, z, a]);
      }),
      part = (w, h, d, x, y, z, c) => {
        const g = new THREE.BoxGeometry(w, h, d).translate(x, y, z),
          k = new THREE.Color(c);
        return g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(Array.from({ length: g.attributes.position.count }, () => [k.r, k.g, k.b]).flat()), 3));
      },
      ribs = Array.from({ length: 10 }, (_, k) => part(0.05, 1.85, 0.05, -0.99 + k * 0.22, 1.12, 0, k % 2 ? '#aab0b2' : '#b9bebf')),
      g = mergeGeometries([part(wide - 0.06, 1.85, 0.02, 0, 1.12, 0, '#b3b8ba'), ...ribs, part(0.24, 0.16, 0.7, -1.05, 0.08, 0, '#8f8d88'), part(0.05, 2.1, 0.05, -1.08, 1.05, 0, '#7e8486')]),
      mesh = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial({ vertexColors: true }), at.length),
      M = new THREE.Matrix4();
    at.forEach(([x, y, z, a], k) => {
      const e = under(x, y, z + 1.5)?.z ?? z;
      mesh.setMatrixAt(k, M.makeRotationY(a + Math.PI / 2).setPosition(x, e, -y));
    });
    mesh.castShadow = mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    mesh.name = 'far: fences';
    return mesh;
  }
  async function openSmall(c) {
    c.state = 'coming';
    try {
      const d = c.folder + 'data/',
        [index_, streets_, town_, light_, land_, box, raw, ends] = await Promise.all([
          ...['index.json', 'streets.json', 'houses.json'].map((f) => get(d + f, 'json')),
          houses && get(d + 'light.bin', 'arrayBuffer'),
          get(d + 'outside.json', 'json'),
          get(d + 'land.json', 'json'),
          get(d + 'land.bin', 'arrayBuffer'),
          get(d + 'ends.json', 'json'),
        ]);
      if (index_.kinds.join() !== NAMES.join() || index_.tile !== S) throw new Error(`${c.folder}: another kind of tiles`);
      Object.assign(streets, streets_);
      if (light_) {
        bytes += light_.byteLength;
        c.light = await readLight(light_);
      }
      if (houses) {
        for (const [id, ...q] of town_.tiles) built.set(c.folder + id, [c.folder + id, ...q]);
        town.lamps.push(...town_.lamps);
      }
      c.tiles = index_.tiles.map(([id, x, y, z0, z1, n, m]) => ({ id: c.folder + id, file: `${c.folder}tiles/${id}`, city: c, x, y, z0, z1, n, m, state: 'away' }));
      for (const t of c.tiles) tiles.set(t.id, t);
      c.group = new THREE.Group();
      c.group.name = `far: round ${c.folder}`;
      c.group.add(ringOf(land_.points, land_.triangles), blocksOf(raw, box));
      c.group.visible = false;
      c.ends = ends;
      scene.add(c.group);
      c.state = 'here';
    } catch (e) {
      console.warn(e);
      c.state = 'away';
      c.wait = performance.now() + Math.min(60000, 2000 * 2 ** ++c.tries);
      if (c.tries > 4) c.state = 'left out'; // the package has none, or it is lost: the plain land stays
    }
  }
  function tendSmall(eye, goal) {
    // returns how many are on their way to where one stands or flies
    let coming = 0,
      own = null;
    for (const c of small) {
      if (c.state === 'left out') continue;
      const d = Math.min(Math.hypot(eye.x - c.x, eye.z + c.y), goal ? Math.hypot(goal.x - c.x, goal.z + c.y) : Infinity) - c.r;
      if (c.state === 'away' && d < COME && !(c.wait > performance.now())) openSmall(c);
      if (c.state === 'coming') coming++;
      if (c.state !== 'here') continue;
      const stands = c.tiles.every((t) => t.state === 'here');
      if (c.group.visible !== stands) {
        c.group.visible = stands;
        holes[c.i].set(c.x, -c.y, stands ? RING - 2 : 0); // 2 m of the ring lie over the big land
      }
      if (stands && c.ends && c.tiles.every((t) => t.data)) {
        c.group.add(fences(c.ends));
        c.ends = null;
      }
      if (c.light && Math.hypot(eye.x - c.x, eye.z + c.y) < 1200 + c.r) own = c.light;
    }
    own ??= mainLight;
    if (own && LIGHT.shadowTop.value !== own.shadowTop) useLight(own);
    return coming;
  }
""")
# their tiles: always with the real ground, and only from near
put("    let broken = 0;\n    for (const t of tiles.values()) {\n", "    let broken = 0;\n    const towns = tendSmall(eye, goal);\n    for (const t of tiles.values()) {\n")
put("""        e = goal ? away(t, goal.x, -goal.z) : Infinity,
        r = goal ? radius(goal.y) : 0;
""", """        e = goal ? away(t, goal.x, -goal.z) : Infinity,
        R = t.city ? Math.min(R_, COME) : R_,
        r = goal ? (t.city ? COME : radius(goal.y)) : 0;
""")
put("      R = radius(eye.y),\n      want = [],", "      R_ = radius(eye.y),\n      want = [],")
put("        close = !sheet || d3 < GROUND || e < GROUND;", "        close = !sheet || !!t.city || d3 < GROUND || e < GROUND;")
put("t.data && sheet && d3 > 1.2 * GROUND + 100", "t.data && sheet && !t.city && d3 > 1.2 * GROUND + 100")
put("    const missing = want.length + more.length + busy + broken + landing;", "    const missing = want.length + more.length + busy + broken + landing + towns;")
put("  return {\n    index,\n", "  return {\n    index,\n    small,\n")
# low down in a small city the houses of the big one, 2.5 km and more away, are not drawn: from there only its hills show
put("    own ??= mainLight;\n", "    away_ = own && eye.y < 200;\n    own ??= mainLight;\n")
put("  function tendSmall(eye, goal) {\n", "  let away_ = false; // one stands in a small city\n  function tendSmall(eye, goal) {\n")
put("      for (const q of t.house.meshes) q.visible = on;\n", "      for (const q of t.house.meshes) q.visible = on && !(away_ && !t.city);\n      if (away_ && !t.city) continue;\n")
put("    if (blocks) blocks.visible = eye.y > 60;", "    if (blocks) blocks.visible = eye.y > 60 && !away_;")
# seen from a small city: no landmark of the big one, no river; what a page takes away itself stays away
put("    own ??= mainLight;\n", """    if (away_ || put_away.size)
      for (const o of scene.children) {
        if (!/ far$|^river$/.test(o.name)) continue;
        const hide = away_ && o.name !== `${near_} far`;
        if (hide && o.visible) (o.visible = false), put_away.add(o);
        else if (!hide && put_away.delete(o)) o.visible = true;
      }
    own ??= mainLight;
""")
put(" own = c.light;\n", " (own = c.light), (near_ = c.folder.slice(5, -1));\n")
put("  let away_ = false; // one stands in a small city\n", "  let away_ = false, // one stands in a small city\n    near_ = '';\n  const put_away = new Set(); // landmarks and river not drawn from there\n")
# the stadium's light version takes our plain house away: each small city has a list of its own, and the light version may be there first
put("        [index_, streets_, town_, light_, land_, box, raw, ends] = await Promise.all([\n          ...['index.json', 'streets.json', 'houses.json'].map(", "        [index_, streets_, town_, stands_, light_, land_, box, raw, ends] = await Promise.all([\n          ...['index.json', 'streets.json', 'houses.json', 'stands.json'].map(")
put("      Object.assign(streets, streets_);\n", "      Object.assign(streets, streets_);\n      Object.assign(landmarks, stands_);\n      for (const n in stands_) if (early.has(n)) stand(n, early.get(n));\n")
put("    if (!q || standing.includes(q)) return;\n", "    if (!q) early.set(name, model);\n    if (!q || standing.includes(q)) return;\n")
put("  const standing = [],\n", "  const early = new Map(), // stands already, but its small city has not said yet what makes room for it\n    standing = [],\n")
# the far list of the page with both stadiums
a = "  ['/parts/panteao/far.js', 'addFarPanteao', [1240, -272], Infinity],\n"
t = (L.parent / "next/far-r37/above.js").read_text()
assert t.count(a) == 1
t = t.replace(a, a + "  ['/parts/luz/far.js', 'addFarLuz', [-2401, 5326], 3000],\n  ['/parts/alvalade/far.js', 'addFarAlvalade', [-134, 5581], 3000],\n")
(L / "small-above.js").write_text(t)
(L / "small-tiles.js").write_text(s)
