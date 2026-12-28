"""Costume pictures: python look.py <person,person,...|lineup|crowd|bows>  -> out/looks/<name>.png"""
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
FS = os.path.join(os.path.dirname(HERE), "first-spot")
sys.path.insert(0, FS)
from puppets import anim, ENG  # noqa: E402
import cast  # noqa: E402

r = math.radians


def body(x, y, yaw, hip=2.0, pitch=0, thigh=(0, 0), knee=(0, 0), arm=(0, 0), elbow=(8, 8), raise_=(3, 3), nod=0, turn=0, tilt=0, size=1.0):
    """Pose given by angles in the world: thigh and arm 0 = straight down, + = forward. -> frame data, bends"""
    p = r(pitch)
    fy, z = math.sin(p) * size, hip * size + math.cos(p) * size - 3 * size
    ya = r(yaw)
    loc = (x - fy * math.sin(ya), y + fy * math.cos(ya), z)
    j = {"Torso": (-p, 0, 0), "Head": (r(-nod), r(tilt), r(turn)),
         "Left Arm": (r(arm[0] + pitch), r(raise_[0]), 0), "Right Arm": (r(arm[1] + pitch), -r(raise_[1]), 0),
         "Left Leg": (r(thigh[0] + pitch), 0, 0), "Right Leg": (r(thigh[1] + pitch), 0, 0)}
    return dict(loc=loc, yaw=ya, joints={k: list(v) for k, v in j.items()}), {"Left Shin": knee[0], "Right Shin": knee[1], "Left Forearm": elbow[0], "Right Forearm": elbow[1]}


BOW = dict(hip=1.20, pitch=104, thigh=(46, 46), knee=(134, 134), arm=(44, 44), elbow=(46, 46), nod=-6)
STAND = dict()
TITLES = dict(lineup="Everybody together", crowd="The crowd", bows="The crowd, bowing", shadrach="Shadrach", meshach="Meshach", abednego="Abednego", kid="The Trumpet Kid", king="King Nebuchadnezzar",
              herald="The Herald", official="The Official", guard="A Guard", soup="The Soup Guy")


def build():
    page = os.environ["PAGE"]
    S = anim.Scene("look", duration=1 / 24, set_name="ei_studio")
    P = []                                                         # (avatar, x, y, yaw, pose)
    cam = dict(tx=0, ty=0, tz=2.6, dist=30, el=6, fov=20)
    if page == "lineup":
        ks = ["guard", "official", "herald", "king", "shadrach", "meshach", "abednego", "kid", "soup"]
        P = [("ei_" + k, 12.4 - 3.1 * i, 0, 0, STAND) for i, k in enumerate(ks)]
        cam.update(dist=39, tz=3.7, el=4)
    elif page == "crowd":
        ks = ["ei_c%02d" % i for i in range(1, 13)]
        kids = [k for k in ks if cast.SIZE[k] < .9]                # children in front, the tallest at the back
        big = sorted((k for k in ks if k not in kids), key=lambda k: cast.SIZE[k])
        n = len(big) // 2
        for row, y in ((kids, 3.2), (big[:n], 0), (big[n:], -4.2)):
            for i, k in enumerate(row):
                P.append((k, (len(row) - 1) * 1.95 - 3.9 * i + (1.3 if y < 0 else -.6 if y == 0 else 0), y, (i * 37 % 30) - 15, STAND))
        cam.update(dist=36, tz=2.7, el=15)
    elif page == "bows":
        ks = ["ei_c%02d" % i for i in range(1, 13)]
        for i, k in enumerate(ks):
            P.append((k, 8.6 - 3.4 * (i % 6) - (1.4 if i >= 6 else 0), -5.6 * (i // 6), 0 if i % 6 < 3 else (25 if i % 2 else -160), BOW))
        cam.update(dist=34, tz=.4, el=20)
    elif page.startswith("zoom"):
        n = "ei_" + page[4:]
        P = [(n, 2.2, 0, -90, BOW), (n, -2.6, 0, -35, BOW)]
        cam.update(dist=22, tz=1.0, el=10)
    else:
        n = "ei_" + page
        P = [(n, 6.9, 0, 0, STAND), (n, 3.0, 0, -90, STAND), (n, -.9, 0, 180, STAND), (n, -7.0 if n != "ei_king" else -8.8, 0, -90, BOW)]
        cam.update(tx=-.6 if n != "ei_king" else -1.4, dist=28 if n != "ei_king" else 31, tz=3.0 if n != "ei_king" else 4.5, el=4)
    sizes, data = {}, {}
    for i, (av, x, y, yaw, q) in enumerate(P):
        nm = "a%d" % i
        S.actor(nm, avatar=av, x=x, y=y, yaw=yaw)
        data[nm] = body(x, y, yaw, size=1, **q)
        S.effects.append(dict(t=0, kind="resize", actor=nm, floor=0.0, sizes=[cast.SIZE[av]]))
        S.effects.append(dict(t=0, kind="bend", actor=nm, parts={k: [v] for k, v in data[nm][1].items()}))
    S.cut(0, **cam)
    old = S.bake

    def bake(fps=24):
        d = old(fps)
        for nm, (fr, _) in data.items():
            d["frames"][0]["actors"][nm].update(fr)
        return d
    S.bake = bake
    return S


def one(page):
    out = HERE + "/out/looks/_" + page
    q = subprocess.run([sys.executable, ENG + "/bounce/run.py", os.path.realpath(__file__), "--sheet-only", "--res", os.environ.get("RES", "1280x560"), "--samples", os.environ.get("SMP", "8"), "--out", out],
                       env=dict(os.environ, PAGE=page, TSE_PLUGIN=HERE + "/blender_side.py", TSE_PIT="-9"), capture_output=True, text=True)
    ok = "done ->" in q.stdout
    if ok:
        from PIL import Image, ImageDraw, ImageFont
        im = Image.open(out + "/frames/0001.png").convert("RGB")
        d, k = ImageDraw.Draw(im), im.width / 1920
        f = ImageFont.truetype(os.path.join(ENG, "assets", "fonts", "Montserrat-800.ttf"), int(44 * k))
        d.text((36 * k, 24 * k), TITLES.get(page, page), font=f, fill=(255, 255, 255), stroke_width=int(5 * k), stroke_fill=(24, 34, 62))
        im.save(HERE + "/out/looks/%s.png" % page)
    return page, "ok" if ok else q.stdout[-1800:] + q.stderr[-1500:]


if __name__ == "__main__":
    os.makedirs(HERE + "/out/looks", exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        for x in ex.map(one, sys.argv[1].split(",")):
            print(*x)
