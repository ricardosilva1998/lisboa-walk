# test copy far/cache/look/w3 = release 3 as far as it is there: Avenida's test site (r36a6 + Parque + cars) + the cut (far-w3) + the ground of both stadiums, Luz -3, Alvalade -4, + small3-tiles.js: sh far/look/w3-copy.sh
cd "$(dirname "$0")/../.." || exit 1
R=$PWD T=far/cache/look/w3 N=far/cache/next/far-w3
T=$T sh far/look/small-copy.sh ${1:-parts/avenida/cache/next/r37_nopark} || exit 1
for f in data tiles above.js; do rm -f $T/far/$f && ln -s $R/$N/$f $T/far/$f; done
for p in luz alvalade; do ln -sfn $R/far/cache/next/far-$p-$([ $p = luz ] && echo 3 || echo 4) $T/far-$p; done
ln -sf $R/far/cache/look/release3-tiles.js $T/far/tiles.js; ln -sf $R/far/cache/look/release3-fronts.js $T/far/fronts.js
ln -sfn $R/parts/parque $T/parts/parque
q=$(readlink $T/parts/props) && rm $T/parts/props && mkdir $T/parts/props && ln -s $q/* $T/parts/props/ && ln -sf $R/parts/props/road_kit.glb $R/parts/props/skin.js $T/parts/props/  # the stadiums' lamps
python3 -c "import json; a=json.load(open('$N/cut-places.json')); json.dump([p for p in a if __import__('os').path.isdir('$T/parts/'+p)] + ['luz', 'alvalade'], open('$T/app/places.json', 'w')); print([p for p in a if not __import__('os').path.isdir('$T/parts/'+p)])"
