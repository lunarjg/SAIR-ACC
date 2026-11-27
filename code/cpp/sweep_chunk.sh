#!/bin/bash
# Run acs2 on lines FIRST..LAST of targets_unsolved.txt (data lines, 1-based), 4 in parallel.
# Usage: [MACRO=1] code/cpp/sweep_chunk.sh FIRST LAST OUTDIR [SECONDS]   (MACRO=1 enables macro moves)
set -e
D=$(cd "$(dirname "$0")" && pwd)
FIRST=$1; LAST=$2; OUT=$3; SECS=${4:-30}
mkdir -p "$OUT"
[ -x "$D/acs2" ] || g++ -O2 -std=c++17 -o "$D/acs2" "$D/acs2.cpp"
grep -v '^#' "$D/targets_unsolved.txt" | sed -n "${FIRST},${LAST}p" | \
  xargs -P 4 -L 1 bash -c 'L=$0; id=$1; o='"$OUT"'/$id.txt; timeout $(('"$SECS"'+60)) '"$D"'/acs2 "$2" "$3" $((L+10)) 1000000000 6 '"$D"'/solved_classes.txt '"$SECS"' > $o 2>/dev/null; echo "$id $4 $5 L=$L :: $(grep -m1 -E "^TERMINAL|^NONE" $o || echo TIMEOUT)"'
