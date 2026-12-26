"""Redraw only some frames at full quality:  python fix_shots.py 3:1-44 8:31-52 ...   -> out/fix/<part>_<from>/frames
Two at a time. Afterwards: python fix_shots.py use   copies them into out/final (then run finish.py final)."""
import glob
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
ENG = os.path.join(os.path.dirname(HERE), "town-story-engine")


def one(job):
    part, span = job.split(":")
    a, b = map(int, span.split("-"))
    out, t = os.path.join(HERE, "out", "fix", "%s_%03d" % (part, a)), time.time()
    if os.path.exists(out + "/ok"):
        return True
    r = subprocess.run([sys.executable, os.path.join(ENG, "bounce", "run.py"), os.path.join(HERE, "story.py"), "--fps", "24", "--sheet-only",
                        "--res", "1080x1920", "--samples", "5", "--quality", "final", "--out", out],
                       env=dict(os.environ, SEG=part, TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, range(a, b + 1)))), capture_output=True, text=True)
    good = len(glob.glob(out + "/frames/*.png")) == b - a + 1
    print(job, "ok" if good else "FAILED " + r.stdout[-600:] + r.stderr[-600:], "%ds" % (time.time() - t), flush=True)
    if good:
        open(out + "/ok", "w").close()
    return good


if sys.argv[1] == "use":
    for d in sorted(glob.glob(os.path.join(HERE, "out", "fix", "*_*"))):
        fs = glob.glob(d + "/frames/*.png")
        for f in fs:
            shutil.copyfile(f, os.path.join(HERE, "out", "final", "seg" + os.path.basename(d).split("_")[0], "frames", os.path.basename(f)))
        print("used", os.path.basename(d), len(fs))
else:
    with ThreadPoolExecutor(2) as ex:
        sys.exit(0 if all(list(ex.map(one, sys.argv[1:]))) else 1)
