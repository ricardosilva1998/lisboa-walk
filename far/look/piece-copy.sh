# test copy far/cache/look/piece: far/cache/look/r37 (package + the cut after r36) + the pieces of the rest of Lisbon: sh far/look/piece-copy.sh
cd "$(dirname "$0")/../.." || exit 1
R=$PWD T=far/cache/look/piece
uv run -q --with numpy --with "shapely>=2.1" python far/look/piece.py && T=$T sh far/look/small-copy.sh far/cache/look/r37 || exit 1  # never touches far/cache/look/small: a reviewer draws on it
for d in far/cache/next/far-*; do p=${d##*/far-}; [ -d far/cache/small/$p/parts/edge ] && ln -s $R/$d $T/far-$p; done
rm -rf $T/paint && mkdir $T/paint && cp parts/roads_plan/paint.js $T/paint/  # lines and tunnel lamps from "places", a folder per piece (benfica is their luz)
for d in $T/far-*/; do p=$(basename $d); p=${p#far-}; q=$p; [ $p = benfica ] && q=luz; [ -d far/cache/small/$p/parts/edge ] && cp -RL parts/roads_plan/cache/paint-$q $T/paint/$p; done; true
rm $T/far/tiles.js $T/app/around.js && ln -s $R/far/cache/look/piece-tiles.js $T/far/tiles.js
# engine's file, one word changed: the big city's own house material, not that of whichever tile came first
python3 - <<'P'
import pathlib
s = pathlib.Path('far/cache/look/r37/app/around.js').read_text(); a = "trimmed(houses = t.house.mesh.material,"
assert s.count(a) == 1
s = s.replace(a, "trimmed(houses = far.brick,")
# lines on the roads, from "places" (parts/roads_plan/paint.js): fetched round the walker
a = "  const far = await openFar(scene, { hide: true });\n"
assert s.count(a) == 1
s = s.replace(a, a + "  { const { addPaint } = await import('/paint/paint.js'), paint = await Promise.all(PAINTED.map(p => addPaint(scene, `/paint/${p}/`))), cull = far.cull; far.cull = (camera, ...r) => { for (const q of paint) q.follow(camera.position.x, -camera.position.z); return cull(camera, ...r); }; }\n")
s = s.replace('PAINTED', str(sorted(p.name for p in pathlib.Path('far/cache/look/piece/paint').iterdir() if p.is_dir())))
pathlib.Path('far/cache/look/piece/app/around.js').write_text(s)
P
