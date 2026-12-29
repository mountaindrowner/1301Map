#!/bin/bash
# ./strip.sh "<shots>" out.jpg : seven moments through each shot, one row per two shots
cd /home/user/1301Map/nope; M=.03+.18+.34+.5+.66+.82+.97
for c in $1; do echo $c; done | xargs -P 4 -I{} sh -c "/opt/tse/blender/blender -b --python draw.py -- scene7 {} $M 220 4 1 2>&1 | grep FAILED"
P=""; for c in $1; do for m in .03 .18 .34 .5 .66 .82 .97; do P="$P out/look/${c}_$m.jpg"; done; done
/opt/tse/venv/bin/python /tmp/claude-0/s/757967628669/scratchpad/grid.py $2 300 14 $P
