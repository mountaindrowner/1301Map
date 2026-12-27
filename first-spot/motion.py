"""Tiny every-4th-frame draft of each part, to check the motion:  python motion.py [parts] [step] -> out/motion/<part>/*.png + out/motion/<part>.jpg"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story
import cv2, numpy as np
names = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else story.NAMES
step = int(sys.argv[2]) if len(sys.argv) > 2 else 4


def one(nm):
    i = story.NAMES.index(nm)
    f0, f1 = story.frames_of(*story.PARTS[i][1:3])
    out = os.path.join(HERE, "out", "motion", nm)
    subprocess.run(["rm", "-rf", out])
    fr = range(1, f1 - f0 + 1, step)
    r = subprocess.run([sys.executable, story.ENG + "/bounce/run.py", HERE + "/story.py", "--fps", "24", "--sheet-only", "--res", "320x180", "--samples", "2", "--out", out],
                       env=dict(os.environ, SEG=nm, TSE_PLUGIN=HERE + "/blender_side.py", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, fr))), capture_output=True, text=True)
    fs = sorted(glob.glob(out + "/frames/*.png"))
    if len(fs) != len(fr):
        print(nm, "FAILED", r.stdout[-900:], r.stderr[-900:], flush=True)
        return
    ims = []
    for f in fs:
        im = cv2.imread(f)
        cv2.putText(im, "%.2f" % (f0 / 24 + (int(os.path.basename(f)[:-4]) - 1) / 24), (4, 14), cv2.FONT_HERSHEY_PLAIN, 1, (80, 255, 255), 1)
        ims.append(im)
    while len(ims) % 6:
        ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out + ".jpg", np.vstack([np.hstack(ims[k:k + 6]) for k in range(0, len(ims), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    print(nm, end=" ", flush=True)


with ThreadPoolExecutor(4) as ex:
    list(ex.map(one, names))
print("all done")
