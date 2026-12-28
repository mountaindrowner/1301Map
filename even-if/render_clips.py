"""python render_clips.py draft|final [clips]: draws the test clips. draft = small, every 3rd picture, onto one sheet."""
import glob
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import clips  # noqa: E402
import cv2  # noqa: E402
import numpy as np  # noqa: E402

mode = sys.argv[1]
which = [int(c) for c in (sys.argv[2] if len(sys.argv) > 2 else "1,2,3,4").split(",")]
STEP = int(os.environ.get("STEP", "3"))
RES, SMP = ("216x384", "2") if mode == "draft" else (os.environ.get("RES", "720x1280"), os.environ.get("SMP", "4"))


def run(job):
    n, fr, part = job
    out = "%s/out/clips/%s%d/_%s" % (HERE, mode, n, part)
    q = subprocess.run([sys.executable, clips.anim.__file__.rsplit("/core", 1)[0] + "/run.py", HERE + "/clips.py", "--fps", "24", "--sheet-only", "--res", RES, "--samples", SMP, "--out", out] + (["--quality", "final"] if mode == "final" else []),
                       env=dict(os.environ, CLIP=str(n), TSE_PLUGIN=HERE + "/blender_side.py", TSE_PIT="-9", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, fr))), capture_output=True, text=True)
    got = glob.glob(out + "/frames/*.png")
    dst = "%s/out/clips/%s%d/frames" % (HERE, mode, n)
    os.makedirs(dst, exist_ok=True)
    for f in got:
        os.replace(f, dst + "/" + os.path.basename(f))
    if len(got) != len(fr):
        print("FAILED", n, part, len(got), "of", len(fr), q.stdout[-1200:], q.stderr[-1500:], flush=True)
    return len(got) == len(fr)


jobs = []
for n in which:
    d = "%s/out/clips/%s%d" % (HERE, mode, n)
    if mode == "draft" or os.environ.get("REDO"):                  # a final run goes on where it stopped, unless REDO=1
        subprocess.run(["rm", "-rf", d])
    os.makedirs(d + "/frames", exist_ok=True)
    for f in glob.glob(d + "/_*/frames/*.png"):
        if open(f, "rb").read()[-8:-4] == b"IEND":                 # a complete picture from an interrupted run
            os.replace(f, d + "/frames/" + os.path.basename(f))
    N = int(round(clips.DUR[n] * 24))
    fr = [i for i in range(1, N + 1, STEP if mode == "draft" else 1) if mode == "draft" or not os.path.exists("%s/frames/%04d.png" % (d, i))]
    if not fr:
        continue
    k = len(fr) if mode == "draft" and len(which) >= 4 else -(-len(fr) // (4 if mode == "draft" else 4))
    jobs += [(n, fr[i:i + k], "%03d" % i) for i in range(0, len(fr), k)]
with ThreadPoolExecutor(4) as ex:
    ok = all(ex.map(run, jobs))
if mode == "draft":
    for n in which:
        ims = []
        for f in sorted(glob.glob("%s/out/clips/draft%d/frames/*.png" % (HERE, n))):
            im = cv2.imread(f)
            cv2.putText(im, "%.2f" % ((int(os.path.basename(f)[:-4]) - 1) / 24), (6, 20), cv2.FONT_HERSHEY_PLAIN, 1.3, (0, 0, 200), 2)
            ims.append(im)
        w = 12
        while len(ims) % w:
            ims.append(np.zeros_like(ims[0]))
        cv2.imwrite("%s/out/clips/draft%d.jpg" % (HERE, n), np.vstack([np.hstack(ims[i:i + w]) for i in range(0, len(ims), w)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
print("ALL DRAWN" if ok else "PROBLEM")
