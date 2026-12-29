#!/bin/sh
# try.sh worm storm ...: draws one look at each and joins them in out/try.jpg
cd /home/user/1301Map/nope; for w in "$@"; do echo $w; done | xargs -P 4 -I{} sh -c '/opt/tse/blender/blender -b --python-exit-code 1 --python try_actor.py -- {} out/try_{}.jpg 2>&1 | grep -E "DREW|Error|line " | grep -v CUEW | head -12'
f=""; for w in "$@"; do f="$f out/try_$w.jpg"; done; /opt/tse/venv/bin/python /tmp/claude-0/s/757967628669/scratchpad/row.py out/try.jpg 900 $f
