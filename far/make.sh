#!/bin/sh
# Everything from the downloaded map to the tiles: sh far/make.sh [ground|houses|land|cut [list of places]]
#   ground: also read the laser tiles again, houses: only houses, trees and light, for when the streets have not changed
#   land: only the country beyond the map (outside.json, land.*), after the laser tiles or the sun have changed
#   cut: only the cut along the places' borders, from the kept ground (far/cache/uncut, as build.py left it). The list names the places that ship, else app/places.json.
#        For a release this step alone: a new build moves heights that finished places stand on. The page needs tiles.js that reads "stay"
cd "$(dirname "$0")/.." || exit 1
if [ "$SLOT" != here ]; then SLOT=here exec python3 tools/slot.py sh far/make.sh "$@"; fi
run="uv run -q --with numpy --with scipy --with rasterio --with pyproj --with shapely>=2.1 --with triangle --with pillow python"
cut() {
  [ -f far/cache/uncut/index.json ] || { echo "no far/cache/uncut: build the ground first"; exit 1; }
  cp far/cache/uncut/*.tile far/tiles/ && cp far/cache/uncut/index.json far/data/ && $run far/cutlines.py far parts "${1:-app/places.json}" && { [ -f far/data/area.json ] || $run far/columns.py far; } && $run far/hidden.py far || exit 1  # area.json: a small city (small.py), without the columns of our bridges
}
if [ "$1" = cut ]; then cut "$2"; exit; fi
if [ "$1" = land ]; then $run far/around.py && $run far/outside.py && node far/meet.mjs && exec $run far/land.py; fi
if [ "$1" = ground ] || [ ! -f far/cache/top.npy ]; then $run far/ground.py || exit 1; fi
if [ "$1" != houses ]; then $run far/build.py && $run far/surfaces.py && $run far/sheet.py || exit 1; [ ! -d far/cache/uncut ] || mv far/cache/uncut "far/cache/uncut-$(date +%m%d-%H%M%S)"; mkdir far/cache/uncut && cp far/tiles/*.tile far/data/index.json far/cache/uncut/ || exit 1; cut; fi
$run far/houses.py || exit 1
if [ "$1" = houses ]; then $run far/treefeet.py far/cache/uncut far/tiles; else cp far/tiles/*.house far/cache/uncut/; fi || exit 1
$run far/light.py && exec $run far/borders.py
