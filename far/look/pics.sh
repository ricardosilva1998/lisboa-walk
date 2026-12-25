# pictures of a test copy: sh far/look/pics.sh <old|ground|new> <view,view>  ->  far/cache/look/pics-<copy>/
cd "$(dirname "$0")/../.." && VIEWS=$2 STEPS=$PWD/far/look/steps.mjs ROOT=$PWD/far/cache/look/$1 exec python3 tools/slot.py --pics node parts/sky/cache/w/gshot_pub.mjs --shot far/cache/look/pics-$1 --res 1280x800 > far/cache/look/pics-$1.log 2>&1
