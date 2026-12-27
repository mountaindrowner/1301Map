"""Draw every picture of the full version:  python render.py [part names]  -> out/final/<part>/frames
1280x720 (enlarged to 1920x1080 by finish.py), 4 parts at a time. Finished parts are skipped; name parts to redo them.
A part that stops halfway goes on where it stopped."""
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

RES, SMP = os.environ.get("RES", "1280x720"), os.environ.get("SMP", "3")
redo = sys.argv[1].split(",") if len(sys.argv) > 1 else None
CHUNK = 60                                                         # so a crash costs a minute or two, not a scene


def count(nm):
    f = story.frames_of(*story.PARTS[story.NAMES.index(nm)][1:3])
    return f[1] - f[0]


def one(job):
    nm, a, b = job
    dst = os.path.join(HERE, "out", "final", nm, "frames")
    os.makedirs(dst, exist_ok=True)
    want = [f for f in range(a, b + 1) if not os.path.exists(dst + "/%04d.png" % f)]
    if not want:
        return True
    out, t = os.path.join(HERE, "out", "final", nm, "_%04d" % a), time.time()
    r = subprocess.run([sys.executable, story.ENG + "/bounce/run.py", HERE + "/story.py", "--fps", "24", "--sheet-only", "--res", RES, "--samples", SMP, "--quality", "final", "--out", out],
                       env=dict(os.environ, SEG=nm, TSE_PLUGIN=HERE + "/blender_side.py", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, want))), capture_output=True, text=True)
    got = glob.glob(out + "/frames/*.png") if "done ->" in r.stdout else []
    for f in got:
        os.replace(f, os.path.join(dst, os.path.basename(f)))
    good = len(got) == len(want)
    print(time.strftime("%H:%M"), nm, a, b, "ok" if good else "FAILED " + r.stdout[-800:] + r.stderr[-800:], "%.1f s a picture" % ((time.time() - t) / len(want)), flush=True)
    return good


if redo:
    for nm in redo:
        for f in glob.glob(os.path.join(HERE, "out", "final", nm, "frames", "*.png")):
            os.remove(f)
for f in glob.glob(os.path.join(HERE, "out", "final", "*", "_*", "frames", "*.png")):   # keep what an interrupted run had finished
    raw = open(f, "rb").read()
    if raw[-8:-4] == b"IEND":                                      # a complete picture
        os.replace(f, os.path.join(os.path.dirname(f), "..", "..", "frames", os.path.basename(f)))
jobs = [(nm, a, min(a + CHUNK - 1, count(nm))) for nm in (redo or story.NAMES) for a in range(1, count(nm) + 1, CHUNK)]
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(one, jobs))
bad = [j for j, r in zip(jobs, res) if not r]
if bad:
    print("again:", bad, flush=True)
    bad = [j for j in bad if not one(j)]
print("ALL DRAWN" if not bad else "STILL MISSING %s" % bad, flush=True)
sys.exit(1 if bad else 0)
