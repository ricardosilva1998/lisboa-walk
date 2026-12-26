# sh far/look/lay.sh <piece> ...: builds one after the other, says how long each took by itself (without the queue)
cd "$(dirname "$0")/../.." || exit 1; S=$PWD/far/cache/small/log  # a log per piece
for n in "$@"; do
  python3 tools/slot.py sh -c "date +%s > $S/$n.t0; sh far/small.sh $n; r=\$?; date +%s > $S/$n.t1; exit \$r" > $S/$n.log 2>&1 || { echo "FAILED $n"; tail -7 $S/$n.log | cut -c1-300; exit 1; }
  d=far/cache/next/far-$n
  echo "$n $(( $(cat $S/$n.t1) - $(cat $S/$n.t0) )) s; sum $(cd $d && find . -type f | sort | xargs shasum -a 256 | shasum -a 256 | cut -c1-12); $(find $d -type f | xargs stat -f %z | awk '{s+=$1} END {print s/1e6}') MB"
  grep -E "roads made even|edge: |open edges|openings|houses stand|height from floors|steeper|lost outside|AssertionError|bank along" $S/$n.log | cut -c1-200
done
