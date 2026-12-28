"""Stills for the storyboard: python board.py [ids or all] [WxH] [samples] -> out/board/<id>_<n>.png  and a contact sheet out/board/_sheet<k>.jpg"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import shots  # noqa: E402

ENG = os.path.join(os.path.dirname(HERE), "town-story-engine")
OUT = os.path.join(HERE, "out", os.environ.get("OUT", "board"))


def frames(k):
    S = shots.SHOTS[k]()
    return S, [max(1, min(S.N, int(round((t - S.t0) * 24)) + 1)) for t in S.picks]


def one(k):
    S, fr = frames(k)
    o = os.path.join(OUT, "_" + k)
    r = subprocess.run([sys.executable, ENG + "/bounce/run.py", HERE + "/story.py", "--fps", "24", "--sheet-only", "--res", RES, "--samples", SMP, "--quality", "final", "--out", o],
                       env=dict(os.environ, SHOT=k, TSE_PLUGIN=HERE + "/blender_side.py", TSE_PIT="-99", TSE_NATIVE="1", PICK_FRAMES=",".join(map(str, fr))), capture_output=True, text=True)
    try:
        for i, f in enumerate(fr):
            os.replace(o + "/frames/%04d.png" % f, OUT + "/%s_%d.png" % (k, i))
        return ""
    except OSError:
        return k + " FAILED " + r.stdout[-1200:] + r.stderr[-1800:]


if __name__ == "__main__":
    a = sys.argv[1:]
    ks = list(shots.SHOTS) if not a or a[0] == "all" else a[0].split(",")
    RES, SMP = a[1] if len(a) > 1 else "360x640", a[2] if len(a) > 2 else "3"
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        print(*[r for r in ex.map(one, ks) if r], sep="\n")
    from PIL import Image, ImageDraw
    F = ["%s_%d" % (k, i) for k in ks for i in range(len(shots.SHOTS[k]().picks)) if os.path.exists(OUT + "/%s_%d.png" % (k, i))]
    for p in range(0, len(F), 10):
        w = Image.new("RGB", (400 * 5, 711 * 2))
        for j, n in enumerate(F[p:p + 10]):
            im = Image.open(OUT + "/%s.png" % n).convert("RGB").resize((400, 711))
            ImageDraw.Draw(im).text((8, 6), n, fill="white", stroke_width=2, stroke_fill="black", font_size=26)
            w.paste(im, (j % 5 * 400, j // 5 * 711))
        w.save(OUT + "/_sheet%d.jpg" % (p // 10), quality=88)
    print(len(F), "pictures")
