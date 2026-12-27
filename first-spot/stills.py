"""One picture from every shot:  python stills.py [part names, e.g. spot,lunch]  [WxH] -> out/shots/<part>_<k>.png
MID env: where in the shot (0-1), default .55; a shot can have its own best moment in BEST."""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story  # noqa: E402

BEST = {"spot_2": .93, "controller_1": .72, "trophy_0": .82, "couch_0": .5, "own_1": .75, "own_3": .72, "night_2": .95, "small_0": .9, "small_1": .8, "small_2": .55, "loved_3": .5, "cookie_4": .62, "sun_2": .5, "alone_2": .72,
        "lunch_3": .75, "lunch_2": .3, "shelf_0": .62, "shelf_1": .8, "race_0": .3, "turn_1": .8, "again_2": .5, "again_3": .85, "line_0": .6, "best_0": .5, "biscuit_0": .32, "sun_1": .8}
OUT = os.path.join(HERE, "out", os.environ.get("OUT", "shots"))
names = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] != "all" else story.NAMES
RES = sys.argv[2] if len(sys.argv) > 2 else "640x360"


def one(nm):
    S = story.build(story.NAMES.index(nm))
    ts = [t for t, _ in S.cuts] + [S.duration]
    pick = {}
    for k, (a, b) in enumerate(zip(ts, ts[1:])):
        u = float(os.environ["MID"]) if "MID" in os.environ else BEST.get("%s_%d" % (nm, k), .55)
        pick[max(1, min(int(S.duration * story.FPS), int((a + (b - a) * u) * story.FPS) + 1))] = k
    out = os.path.join(OUT, "_" + nm)
    r = subprocess.run([sys.executable, story.ENG + "/bounce/run.py", HERE + "/story.py", "--fps", str(story.FPS), "--sheet-only", "--res", RES, "--samples", os.environ.get("SMP", "4"), "--out", out],
                       env=dict(os.environ, SEG=nm, TSE_PLUGIN=HERE + "/blender_side.py", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, pick))), capture_output=True, text=True)
    if "done ->" not in r.stdout:
        print(nm, "FAILED", r.stdout[-1500:], r.stderr[-1500:], flush=True)
        return
    for f, k in pick.items():
        os.replace(os.path.join(out, "frames", "%04d.png" % f), os.path.join(OUT, "%02d_%s_%d.png" % (story.NAMES.index(nm), nm, k)))
    print(nm, end=" ", flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, names))
