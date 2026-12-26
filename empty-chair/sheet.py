"""One picture from the middle of every shot:  python sheet.py [segments, e.g. 0,3,4] -> out/shots/ and out/sheet.jpg"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import story  # noqa: E402

B = os.path.join(story.ENG, "bounce")
OUT = os.path.join(HERE, "out", "shots")
segs = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else range(len(story.BUILD))


def one(i):
    S = story.build(i)
    ts = [t for t, _ in S.cuts] + [S.duration]
    pick = {max(1, int((a + b) / 2 * story.FPS) + 1): k for k, (a, b) in enumerate(zip(ts, ts[1:]))}
    out = os.path.join(OUT, "seg%d" % i)
    r = subprocess.run([sys.executable, os.path.join(B, "run.py"), os.path.join(HERE, "story.py"), "--sheet-only", "--res", "432x768",
                        "--samples", "6", "--out", out], env=dict(os.environ, SEG=str(i), PICK_FRAMES=",".join(map(str, pick))),
                       capture_output=True, text=True)
    if "done" not in r.stdout:
        print(i, "FAILED", r.stdout[-1500:], r.stderr[-1500:])
    res = []
    for f, k in pick.items():
        p = os.path.join(out, "frames", "%04d.png" % f)
        if os.path.exists(p):
            q = os.path.join(OUT, "s%02d_%d.png" % (i, k))
            os.replace(p, q)
            res.append(q)
    print("part", i, story.NAMES[i], len(res), "shots", flush=True)


os.makedirs(OUT, exist_ok=True)
with ThreadPoolExecutor(4) as ex:
    list(ex.map(one, segs))
fs = sorted(f for f in os.listdir(OUT) if f.endswith(".png") and int(f[1:3]) in segs)
W, H, n = 270, 480, min(len(fs), 7)
im = Image.new("RGB", (W * n, H * -(-len(fs) // n)), "black")
for j, f in enumerate(fs):
    im.paste(Image.open(os.path.join(OUT, f)).convert("RGB").resize((W, H)), (W * (j % n), H * (j // n)))
    ImageDraw.Draw(im).text((W * (j % n) + 6, H * (j // n) + 4), f[1:-4], fill="yellow", stroke_width=2, stroke_fill="black")
im.save(os.path.join(HERE, "out", "sheet.jpg"), quality=90)
print(len(fs), "pictures")
