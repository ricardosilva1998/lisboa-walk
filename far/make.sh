#!/bin/sh
# Everything from the downloaded map to the tiles: sh far/make.sh [ground|houses|land]
#   ground: also read the laser tiles again, houses: only houses, trees and light, for when the streets have not changed
#   land: only the country beyond the map (outside.json, land.*), after the laser tiles or the sun have changed
cd "$(dirname "$0")/.." || exit 1
if [ "$SLOT" != here ]; then SLOT=here exec python3 tools/slot.py sh far/make.sh "$@"; fi
run="uv run -q --with numpy --with scipy --with rasterio --with pyproj --with shapely>=2.1 --with triangle --with pillow python"
if [ "$1" = land ]; then $run far/around.py && $run far/outside.py && exec $run far/land.py; fi
if [ "$1" = ground ] || [ ! -f far/cache/top.npy ]; then $run far/ground.py || exit 1; fi
if [ "$1" != houses ]; then $run far/build.py && $run far/surfaces.py && $run far/sheet.py || exit 1; fi
$run far/houses.py && $run far/light.py && exec $run far/borders.py
