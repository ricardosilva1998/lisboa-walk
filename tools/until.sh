#!/bin/zsh
# Wait for a slow job in short pieces: zsh tools/until.sh <log file> '<pattern>' [seconds, at most 240]
# A helper's stored conversation lives 5 minutes; one longer wait stores all of it again (docs/study/findings.md, 1).
# Ends with 0 when the pattern stands in the log, with 3 when it is not there yet: just call it again.
log=$1 want=$2 max=${3:-230}; [[ -n $want ]] || { echo "until.sh <log> '<pattern>' [seconds]"; exit 2 }
(( max > 240 )) && max=240
for (( t = 0; ; t += 3 )); do
  grep -qE -- "$want" $log 2>/dev/null && { grep -E -- "$want" $log | tail -3; exit 0 }
  (( t >= max )) && { echo "NOT YET after $max s, last line: $(tail -1 $log 2>/dev/null | cut -c1-160)"; exit 3 }
  sleep 3
done
