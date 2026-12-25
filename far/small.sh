#!/bin/sh
# builds a small city (small.py) from its map to its tiles: python3 tools/slot.py sh far/small.sh luz|alvalade|saldanha [houses]; OUT=<name>: another folder than far-<city>
cd "$(dirname "$0")/.." || exit 1
uv run -q --with numpy --with "shapely>=2.1" python far/small.py "$1" && cd "far/cache/small/$1" && SLOT=here sh far/make.sh $2 || exit 1
rm -rf far/cache/uncut-*  # make.sh keeps the ground of the build before; here it can be built again in a minute
run="uv run -q --with numpy --with scipy --with rasterio --with pyproj --with shapely>=2.1 --with pillow python"
$run far/ring.py && $run far/land.py || exit 1
out="../../next/${OUT:-far-$1}" && rm -rf "$out" && mkdir -p "$out/data" && cp -R far/tiles "$out/" && (cd far/data && cp ends.json hide.json houses.json index.json land.bin land.json light.bin outside.json stands.json streets.json "../../$out/data/") && if [ -d parts/edge ]; then cp far/data/sheet.json far/data/sheet.bin far/data/sheet.webp "$out/data/"; fi && du -sh "$out"
