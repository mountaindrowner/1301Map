"""python still.py clip:seconds ...  -> out/clips/still_<clip>_<seconds>.png (full size)"""
import os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.realpath(__file__))
ENG = os.path.join(os.path.dirname(HERE), "town-story-engine")


def one(a):
    c, t = a.split(":")
    fr, out = int(round(float(t) * 24)) + 1, "%s/out/clips/_s%s_%s" % (HERE, c, t)
    q = subprocess.run([sys.executable, ENG + "/bounce/run.py", HERE + "/clips.py", "--fps", "24", "--sheet-only", "--res", "720x1280", "--samples", "4", "--quality", "final", "--out", out],
                       env=dict(os.environ, CLIP=c, TSE_PLUGIN=HERE + "/blender_side.py", TSE_PIT="-9", TSE_NATIVE="1", PICK_FRAMES=str(fr)), capture_output=True, text=True)
    try:
        os.replace(out + "/frames/%04d.png" % fr, HERE + "/out/clips/still_%s_%s.png" % (c, t))
        return a + " ok"
    except OSError:
        return a + q.stdout[-1500:] + q.stderr[-1500:]


with ThreadPoolExecutor(4) as ex:
    print(*ex.map(one, sys.argv[1:]))
