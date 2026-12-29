"""Draw every picture of the full version:  python render.py [shot ids]  -> out/final/<shot>/frames
720x1280 (enlarged to 1080x1920 by finish.py), 4 pieces at a time. Pictures already drawn are skipped; name shots to redo them.
If it stops halfway, run it again: it goes on where it stopped.
Rough moving version, every 3rd picture:  OUT=rough STEP=3 RES=216x384 SMP=2 python render.py"""
import glob
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import shots  # noqa: E402

ENG = os.path.join(os.path.dirname(HERE), "town-story-engine")
RES, SMP, STEP = os.environ.get("RES", "720x1280"), os.environ.get("SMP", "6"), int(os.environ.get("STEP", "1"))
OUT = os.path.join(HERE, "out", os.environ.get("OUT", "final"))
CHUNK = 60 * STEP                                                  # a crash costs a few minutes, not a scene
N = {k: f().N for k, f in shots.SHOTS.items()}
redo = sys.argv[1].split(",") if len(sys.argv) > 1 else None


def whole(f):
    with open(f, "rb") as h:
        return h.read()[-8:-4] == b"IEND"


def one(job):
    k, a, b = job
    dst = os.path.join(OUT, k, "frames")
    os.makedirs(dst, exist_ok=True)
    want = [f for f in range(a, b + 1, STEP) if not os.path.exists(dst + "/%04d.png" % f)]
    if not want:
        return True
    o, t = os.path.join(OUT, k, "_%04d" % a), time.time()
    r = subprocess.run([sys.executable, ENG + "/bounce/run.py", HERE + "/story.py", "--fps", "24", "--sheet-only", "--res", RES, "--samples", SMP, "--quality", "final", "--out", o],
                       env=dict(os.environ, SHOT=k, TSE_PLUGIN=HERE + "/blender_side.py", TSE_PIT="-99", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, want))), capture_output=True, text=True)
    got = [f for f in glob.glob(o + "/frames/*.png") if whole(f)]
    for f in got:
        os.replace(f, os.path.join(dst, os.path.basename(f)))
    good = len(got) == len(want)
    print(time.strftime("%H:%M"), k, a, b, "ok" if good else "FAILED " + r.stdout[-800:] + r.stderr[-800:], "%.1f s a picture" % ((time.time() - t) / len(want)), flush=True)
    return good


if redo:
    for k in redo:
        for f in glob.glob(os.path.join(OUT, k, "frames", "*.png")) + glob.glob(os.path.join(OUT, k, "_*", "frames", "*.png")):
            os.remove(f)
for f in glob.glob(os.path.join(OUT, "*", "_*", "frames", "*.png")):   # keep what an interrupted run had finished
    if whole(f):
        os.replace(f, os.path.normpath(os.path.join(os.path.dirname(f), "..", "..", "frames", os.path.basename(f))))
jobs = [(k, a, min(a + CHUNK - 1, N[k])) for k in (redo or shots.SHOTS) for a in range(1, N[k] + 1, CHUNK)]
with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(one, jobs))
bad = [j for j, ok in zip(jobs, res) if not ok]
if bad:
    print("again:", bad, flush=True)
    bad = [j for j in bad if not one(j)]
print("ALL DRAWN" if not bad else "STILL MISSING %s" % bad, flush=True)
sys.exit(1 if bad else 0)
