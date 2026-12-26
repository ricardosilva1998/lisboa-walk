# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
# The Avenida without its old park, for the exchange with parts/parque: next/ without park.glb, its trees, its ring in hide and floors, the fillers along it and ease.   uv run -q --with shapely --with numpy python parts/avenida/nopark.py [look]  ->  cache/next/nopark/
import json, pathlib, shutil, sys
import shapely
A = pathlib.Path('parts/avenida'); N = A / 'next'; O = A / 'cache/next/nopark'; P = json.loads((A / 'place.json').read_text()); T = json.loads((N / 'data/things.json').read_text())
ring = P['hide'][-1]; assert ring == json.loads((A / 'data/park.json').read_text()); pk = shapely.Polygon(ring).buffer(0); own = shapely.Polygon(P['outline']).buffer(0)
dist = lambda t: pk.distance(shapely.Polygon([t[0:2], t[3:5], t[6:8]])); along = [t for t in T['gaps'] if dist(t) < .5]; kept = [t for t in T['gaps'] if dist(t) >= .5]
fl = [(shapely.Polygon(r).buffer(0), r) for r in P['floors']]; off = [r for g, r in fl if g.distance(pk) < .5]; on = [r for g, r in fl if g.distance(pk) >= .5]
print('fillers along', len(along), 'kept', len(kept), 'nearest kept', round(min(map(dist, kept)), 1), 'farthest along beyond the ring', round(max(shapely.Polygon([t[0:2], t[3:5], t[6:8]]).hausdorff_distance(pk.exterior) if 0 else dist(t) for t in along), 2)); print('floors off', [(len(r), r[0]) for r in off], 'kept', len(on))
holes = shapely.unary_union([shapely.Polygon([t[0:2], t[3:5], t[6:8]]).buffer(.3, join_style='bevel') for t in kept]); print('kept fillers without a floor', round(holes.difference(shapely.unary_union([shapely.Polygon(r).buffer(.05) for r in on])).area, 2), 'm2')
print('things in the ring', {k: n for k, l in T['things'].items() if (n := sum(pk.contains(shapely.Point(o[:2])) for o in l))}, 'posts', sum(pk.contains(shapely.Point(o[:2])) for o in T['posts']), 'walls', sum(pk.contains(shapely.Point(o[:2])) for o in T['walls']), '| ring outside our outline', round(pk.difference(own).area), 'of', round(pk.area))
if 'look' in sys.argv: sys.exit()
shutil.rmtree(O, ignore_errors=True); (O / 'data').mkdir(parents=True)
T.update(park={}, gaps=kept, ease=[]); (O / 'data/things.json').write_text(json.dumps(T)); P.update(hide=P['hide'][:-1], floors=on, files=[f for f in P['files'] if f != 'avenida/park']); (O / 'place.json').write_text(json.dumps(P)); shutil.copy(N / 'data/yard.json', O / 'data/')
s = (N / 'near.js').read_text()
def r(a, b):
    global s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
r(', afar, park] = await', ', afar] = await'); r("kit.load('avenida/afar.glb'), kit.load('avenida/park.glb')]", "kit.load('avenida/afar.glb')]")
r("let green = null; each(park, (m) => { green = m.material; }); const patch", "const green = own({ name: 'av_park', vertexColors: true, roughness: 1 }), park = new THREE.Group(); const patch"); r("ours = kit.floor(park, /av_park/), ", "")
r("const g = ours(x + a, y + b, top); if (g) { for (const [u, v, d] of T.ease) { const r = Math.hypot(x - u, y - v); if (r < 3) g.z += d * (1 - r / 3); } return g; } ", "")
r("scene.add(park); each(park, (m) => { m.receiveShadow = true; m.castShadow = false; });", "scene.add(park); hole.receiveShadow = true;"); r("[light, afar, park, ...far]) kit.drop(g);", "[light, afar, ...far]) kit.drop(g); scene.remove(park); patch.dispose(); green.dispose();")
(O / 'near.js').write_text(s)
for f in ('afar.js', 'lawn.js', 'street.js', 'near.check.mjs'): shutil.copy(N / f, O)
