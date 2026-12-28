"""Looks at the outdoor set from several places: python sets_test.py [names] -> out/sets/<name>.png  (the engine loads build() with VIEW set)."""
import os, subprocess, sys, json
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.realpath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "first-spot")]
ENG = os.path.join(os.path.dirname(HERE), "town-story-engine")
DAY = dict(exposure=.0, sat=1.08, contrast=.04, bloom=.3, haze=dict(color="#e9d9c2", start=90., scale=260., max=.6), sun=dict(energy=3.1, elev=44., az=-52., color="#ffedd0", angle=2.),
           ambient=dict(color="#c3bdf0", strength=.62), sky=[(0., "#f3e6cd"), (.05, "#cfe3ef"), (.25, "#6fb4ee"), (.7, "#2f7fd8")])
V = {"statue": dict(tx=0, ty=-76, tz=40, dist=125, az=0, el=-10, fov=44), "base": dict(tx=0, ty=-62, tz=12, dist=42, az=8, el=6, fov=40), "king": dict(tx=-30, ty=-52, tz=8, dist=42, az=0, el=6, fov=34),
     "furnace": dict(tx=40, ty=-34, tz=11, dist=52, az=0, el=3, fov=38), "city": dict(tx=0, ty=0, tz=9, dist=45, az=180, el=6, fov=45), "wide": dict(tx=2, ty=-50, tz=20, dist=140, az=0, el=16, fov=44), "toe": dict(tx=3.2, ty=-65, tz=8.4, dist=12, az=-28, el=4, fov=34)}


def build():
    from puppets import anim
    v = os.environ["VIEW"]
    s = anim.Scene("v", duration=1, set_name="ei_plain")
    s.look = dict(DAY, sun=dict(DAY["sun"], az=-140. if v == "city" else -52.))
    s.cut(0, **V[v])
    return s


def one(v):
    o = HERE + "/out/sets/_" + v
    q = subprocess.run([sys.executable, ENG + "/bounce/run.py", HERE + "/sets_test.py", "--fps", "24", "--sheet-only", "--res", "540x960", "--samples", "6", "--out", o],
                       env=dict(os.environ, VIEW=v, TSE_PLUGIN=HERE + "/blender_side.py", TSE_PIT="-9", TSE_NATIVE="1", PICK_FRAMES="1"), capture_output=True, text=True)
    try:
        os.replace(o + "/frames/0001.png", HERE + "/out/sets/%s.png" % v)
        return v + " ok"
    except OSError:
        return v + q.stdout[-1500:] + q.stderr[-2500:]


if __name__ == "__main__":
    os.makedirs(HERE + "/out/sets", exist_ok=True)
    names = sys.argv[1:] or list(V)
    with ThreadPoolExecutor(4) as ex:
        print(*ex.map(one, names), sep="\n")
    from PIL import Image
    im = [Image.open(HERE + "/out/sets/%s.png" % n).convert("RGB") for n in names]
    w = Image.new("RGB", (sum(i.width for i in im[:4]), im[0].height * ((len(im) + 3) // 4)))
    for k, i in enumerate(im):
        w.paste(i, (k % 4 * i.width, k // 4 * i.height))
    w.save(HERE + "/out/sets/_sheet.jpg", quality=88)
