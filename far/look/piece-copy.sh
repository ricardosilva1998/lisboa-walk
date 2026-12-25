# test copy far/cache/look/piece: far/cache/look/r37 (package + the cut after r36) + the pieces of the rest of Lisbon: sh far/look/piece-copy.sh
cd "$(dirname "$0")/../.." || exit 1
R=$PWD T=far/cache/look/piece
uv run -q --with numpy --with "shapely>=2.1" python far/look/piece.py && T=$T sh far/look/small-copy.sh far/cache/look/r37 || exit 1  # never touches far/cache/look/small: a reviewer draws on it
for d in far/cache/next/far-*; do p=${d##*/far-}; [ -d far/cache/small/$p/parts/edge ] && ln -s $R/$d $T/far-$p; done
rm -rf $T/paint && cp -RL parts/roads_plan/cache/paint-saldanha $T/paint && ln -s $R/parts/roads_plan/paint.js $T/paint/paint.js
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
s = s.replace(a, a + "  { const { addPaint } = await import('/paint/paint.js'), paint = await addPaint(scene, '/paint/'), cull = far.cull; far.cull = (camera, ...r) => { paint.follow(camera.position.x, -camera.position.z); return cull(camera, ...r); }; }\n")
pathlib.Path('far/cache/look/piece/app/around.js').write_text(s)
P
