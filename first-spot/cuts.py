"""The pictures just before, on and after every cut, tiny: finds black or half-way frames.  python cuts.py"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.realpath(__file__)); sys.path.insert(0, HERE)
import story, cv2, numpy as np


def one(nm):
    i = story.NAMES.index(nm); S = story.build(i); n = int(round(S.duration * 24))
    fr = sorted({f for t, _ in S.cuts for f in (round(t * 24), round(t * 24) + 1, round(t * 24) + 2) if 1 <= f <= n} | {n})
    out = os.path.join(HERE, "out", "cuts", nm); subprocess.run(["rm", "-rf", out])
    r = subprocess.run([sys.executable, story.ENG + "/bounce/run.py", HERE + "/story.py", "--fps", "24", "--sheet-only", "--res", "192x108", "--samples", "1", "--out", out],
                       env=dict(os.environ, SEG=nm, TSE_PLUGIN=HERE + "/blender_side.py", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, fr))), capture_output=True, text=True)
    ims = []
    for f in fr:
        im = cv2.imread(out + "/frames/%04d.png" % f)
        if im is None: return print(nm, "FAILED", r.stdout[-500:], r.stderr[-500:])
        if im.mean() < 25: print("BLACK", nm, f)
        cv2.putText(im, "%s %d" % (nm, f), (2, 10), cv2.FONT_HERSHEY_PLAIN, .8, (80, 255, 255), 1); ims.append(im)
    return ims


with ThreadPoolExecutor(4) as ex:
    A = [x for l in ex.map(one, sys.argv[1].split(",") if len(sys.argv) > 1 else story.NAMES) for x in (l or [])]
while len(A) % 10: A.append(np.zeros_like(A[0]))
cv2.imwrite(HERE + "/out/looks/cuts.jpg", np.vstack([np.hstack(A[k:k + 10]) for k in range(0, len(A), 10)]))
