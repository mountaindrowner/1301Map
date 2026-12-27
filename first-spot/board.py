"""The storyboard's stills (one per shot, plus a before and after for every BOING and pop) -> out/board/<start frame>.png"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story  # noqa: E402
import stills  # noqa: E402

OUT = os.path.join(HERE, "out", "board")
E = story.E
boing = {"spot_2": E[3] + .6, "controller_1": story.word(9, "first")[1] + .3, "trophy_0": E[16] + .35, "own_1": story.S[24] - 1.25}
# shot -> [(from when, which moment to show)] in story seconds
MORE = {k: [(None, t - .5), (t, t + .75)] for k, t in boing.items()}
MORE.update(trophy_0=[(None, 58.9), (boing["trophy_0"], boing["trophy_0"] + .75), (60.97, 61.3)], own_0=[(None, 87.3), (88.1, 88.9)], couch_0=[(None, 35.35), (35.54, 36.5)], night_2=[(None, 52.3), (55.64, 56.2)],
            biscuit_0=[(None, 24.2), (24.95, 25.2), (25.5, 25.62), (25.95, 26.3)], race_1=[(None, 72.05), (73.5, 73.85)], cookie_0=[(None, 100.75), (101.3, 101.95)], cookie_4=[(None, 107.2), (108.4, 108.65), (109.0, 109.3)],
            own_3=[(None, 93.9), (95.3, 95.45), (95.7, 96.3)], alone_2=[(None, 83.0), (84.85, 85.35)], small_0=[(None, 185.0), (186.48, 186.98), (187.18, 187.75)], small_1=[(None, 188.0), (188.6, 188.72), (189.1, 189.9)],
            small_2=[(None, 190.7), (191.85, 192.05)], shelf_0=[(None, 193.6), (194.4, 194.8), (195.4, 196.2)], shelf_1=[(None, 197.5), (198.5, 199.2)], again_1=[(None, 204.3), (204.8, 205.6)], again_3=[(None, 210.45), (212.7, 213.4)],
            turn_1=[(None, 168.2), (168.75, 170.3)], brush_0=[(None, 63.5)], march_0=[(None, 2.9)], march_1=[(None, 5.6)], race_2=[(None, 76.4)], where_0=[(None, 123.0)], lunch_2=[(None, 20.6), (21.0, 21.3)], pray_2=[(None, 142.0)], test_2=[(None, 152.2)])


def plan(nm):
    """-> [(first frame, frame to show)] of a part, 1-based."""
    s = story.build(story.NAMES.index(nm))
    T0 = story.frames_of(story.PARTS[story.NAMES.index(nm)][1], 0)[0] / 24
    n = int(round(s.duration * 24))
    ts = [t for t, _ in s.cuts] + [s.duration]
    out = []
    for k, (a, b) in enumerate(zip(ts, ts[1:])):
        first = 1 if a == 0 else int(-(-(a * 24 - 1e-6) // 1)) + 1
        for frm, show in MORE.get("%s_%d" % (nm, k)) or [(None, T0 + a + (b - a) * stills.BEST.get("%s_%d" % (nm, k), .55))]:
            f = first if frm is None else int(round((frm - T0) * 24)) + 1
            out.append((f, max(f, min(n, int(round((show - T0) * 24)) + 1))))
    return out


def one(nm):
    P, out = plan(nm), os.path.join(OUT, "_" + nm)
    r = subprocess.run([sys.executable, story.ENG + "/bounce/run.py", HERE + "/story.py", "--fps", "24", "--sheet-only", "--res", "1280x720", "--samples", "4", "--quality", "final", "--out", out],
                       env=dict(os.environ, SEG=nm, TSE_PLUGIN=HERE + "/blender_side.py", TSE_NATIVE="1", PICK_FRAMES=",".join(sorted({str(p[1]) for p in P}, key=int))), capture_output=True, text=True)
    ok = all(os.path.exists(out + "/frames/%04d.png" % p[1]) for p in P)
    print(nm, len(P), "ok" if ok else "FAILED " + r.stdout[-600:] + r.stderr[-600:], flush=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, sys.argv[1].split(",") if len(sys.argv) > 1 else story.NAMES))
