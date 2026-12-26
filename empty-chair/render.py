"""Draw the frames:  python render.py preview|final [segments, e.g. 3,8]  -> out/<preview|final>/seg<N>/frames
Skips parts that are already finished; name segments to redo them."""
import glob
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story  # noqa: E402

tag = sys.argv[1]
RES, SMP, Q, JOBS = dict(preview=("324x576", "4", "preview", 4), final=("1080x1920", "6", "final", 3))[tag]
count = lambda i: (lambda f: f[1] - f[0])(story.frames_of(*story.SEGMENTS[i][1:3]))
# TSE_NATIVE: draw at the true 1080x1920 instead of enlarging from 720x1280 (sharper, about twice as long)
redo = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
todo = redo if redo is not None else range(len(story.BUILD))


def one(i):
    out = os.path.join(HERE, "out", tag, "seg%d" % i)
    if redo is None and os.path.exists(out + "/ok"):
        return True
    t = time.time()
    r = subprocess.run([sys.executable, os.path.join(story.ENG, "bounce", "run.py"), os.path.join(HERE, "story.py"), "--fps", "24",
                        "--sheet-only", "--res", RES, "--samples", SMP, "--quality", Q, "--out", out],
                       env=dict(os.environ, SEG=str(i), TSE_NATIVE="1"), capture_output=True, text=True)
    good = len(glob.glob(out + "/frames/*.png")) == count(i) and "done ->" in r.stdout
    print("part", i, story.NAMES[i], count(i), "frames", "ok" if good else "FAILED " + r.stdout[-800:] + r.stderr[-800:], "%ds" % (time.time() - t), flush=True)
    if good:
        open(out + "/ok", "w").close()
    return good


with ThreadPoolExecutor(JOBS) as ex:
    res = list(ex.map(one, sorted(todo, key=lambda i: -count(i))))
sys.exit(0 if all(res) else 1)
