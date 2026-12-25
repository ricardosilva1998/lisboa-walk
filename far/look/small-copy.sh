# test copy far/cache/look/small: a package + this tiles.js + both small cities + the two stadiums: sh far/look/small-copy.sh parts/sky/cache/w/r36a6/.public/site
cd "$(dirname "$0")/../.." || exit 1
R=$PWD S=$PWD/$1 T=${T:-far/cache/look/small}
rm -rf $T && mkdir -p $T/app $T/parts $T/far || exit 1
for f in $S/*; do case ${f##*/} in app|parts|far) ;; *) ln -s $f $T/ ;; esac; done
for d in app parts far; do for f in $S/$d/*; do ln -s $f $T/$d/; done; done
for p in luz alvalade; do ln -sfn $R/parts/$p $T/parts/$p; ln -s $R/far/cache/next/far-$p $T/far-$p; done
ln -sfn $R/parts/stadium_kit $T/parts/stadium_kit
rm $T/app/places.json $T/far/tiles.js $T/far/above.js
ln -s $R/far/cache/look/small-above.js $T/far/above.js
python3 -c "import json,sys; a=json.load(open(sys.argv[1])); json.dump(a+[p for p in ('luz','alvalade') if p not in a], open(sys.argv[2],'w'))" $S/app/places.json $T/app/places.json
ln -s $R/far/cache/look/small2-tiles.js $T/far/tiles.js
