#!/bin/sh
# look.sh <scene file> "<shot shot shot>" <moments like .1+.5+.9> [width] : quick look at shots, joined in out/look.jpg
cd /home/user/1301Map/nope; for c in $2; do echo $c; done | xargs -P 4 -I{} sh -c '/opt/tse/blender/blender -b --python-exit-code 1 --python draw.py -- scene7 {} '$3' '${4:-360}' 6 1 2>&1 | grep -E "DREW|FAILED|Error|line " | grep -v CUEW'
f=""; for c in $2; do for q in $(echo $3 | tr + " "); do f="$f out/look/${c}_$q.jpg"; done; done; /opt/tse/venv/bin/python /tmp/claude-0/s/757967628669/scratchpad/grid.py out/look.jpg ${5:-560} ${6:-9} $f
