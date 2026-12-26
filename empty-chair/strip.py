"""Check motion quickly: python strip.py <part> <n>  -> n evenly spaced pictures of a part in out/strip_<part>.jpg"""
import os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import story
from PIL import Image
i, n = int(sys.argv[1]), int(sys.argv[2])
H = os.path.dirname(os.path.realpath(__file__)); out = H + "/out/strip%d" % i
f0, f1 = story.frames_of(*story.SEGMENTS[i][1:3]); N = f1 - f0
pick = [1 + round((N - 1) * k / (n - 1)) for k in range(n)]
r = subprocess.run([sys.executable, story.ENG + "/bounce/run.py", H + "/story.py", "--sheet-only", "--res", "270x480", "--samples", "4", "--out", out],
                   env=dict(os.environ, SEG=str(i), PICK_FRAMES=",".join(map(str, pick))), capture_output=True, text=True)
fs = [out + "/frames/%04d.png" % k for k in pick]
if not all(map(os.path.exists, fs)): sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
im = Image.new("RGB", (190 * n, 338))
for k, f in enumerate(fs): im.paste(Image.open(f).convert("RGB").resize((190, 338)), (190 * k, 0))
im.save(H + "/out/strip_%d.jpg" % i)
