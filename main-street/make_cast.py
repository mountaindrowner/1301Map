"""Makes this story's costumes from the engine's own characters:  python make_cast.py <town-story-engine folder>
pastor = pastor_look.py + sunglasses, king = gary + crown and cape, celeb = lily + big sunglasses."""
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image

A = os.path.join(sys.argv[1], "assets", "avatars_classic")
V, N, U, FC = [], [], [], []
DARK, GLINT, GOLD, RED, WHITE, GEM = [((i + .5) / 6, .5) for i in range(6)]
RGB = [(14, 15, 20), (150, 170, 200), (244, 186, 44), (190, 30, 44), (250, 246, 238), (60, 120, 235)]


def box(c, s, uv):
    for ax in range(3):
        for sg in (-1, 1):
            n = [0, 0, 0]
            n[ax] = sg
            a, b = (ax + 1) % 3, (ax + 2) % 3
            o = len(V)
            for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v = list(c)
                v[ax] += sg * s[ax] / 2
                v[a] += p * s[a] / 2
                v[b] += q * s[b] / 2
                V.append(v), N.append(n), U.append(uv)
            q = [o, o + 1, o + 2, o + 3] if sg > 0 else [o + 3, o + 2, o + 1, o]
            FC.append([q[0], q[1], q[2]]), FC.append([q[0], q[2], q[3]])


def save(base, name, part, title, num):
    """Copy a character and hang the boxes collected so far on one body part (space: up +y, front -z)."""
    src, dst = os.path.join(A, base), os.path.join(A, name)
    if not os.path.isdir(dst):
        shutil.copytree(src, dst)
        shutil.copyfile(os.path.join(src, "avatar.json"), os.path.join(dst, "avatar.json"))
    d = json.load(open(os.path.join(dst, "avatar.json")))
    d["name"] = name
    tex = "acc_%d.png" % num
    d["accessories"] = [a for a in d["accessories"] if a["id"] != num]
    d["accessories"].append(dict(id=num, name=title, part=part, texture=tex, tint=[1.0, 1.0, 1.0],
                                 verts=V[:], normals=N[:], uvs=U[:], faces=FC[:]))
    im = np.zeros((8, 96, 3), np.uint8)
    for i, c in enumerate(RGB):
        im[:, i * 16:(i + 1) * 16] = c
    Image.fromarray(im).save(os.path.join(dst, tex))
    json.dump(d, open(os.path.join(dst, "avatar.json"), "w"))
    for q in (V, N, U, FC):
        q.clear()
    print("made", name, title)


def shades(k=1.0, frame=DARK):
    for s in (-1, 1):
        box((s * .25, .13, -.66), (.42 * k, .29 * k, .07), DARK)
        box((s * .25, .13 + .14 * k, -.67), (.46 * k, .05, .09), frame)
        box((s * .25 - .08, .19, -.70), (.12, .05, .01), GLINT)
        box((s * .62, .2, -.32), (.05, .08, .72), frame)
    box((0, .2, -.67), (.14, .06, .07), frame)


shades()
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.realpath(__file__)), "pastor_look.py"), sys.argv[1]], check=True)
save("pastor_bare", "pastor", "Head", "Sunglasses", 1301)
shades(1.18, GOLD)
save("lily", "celeb", "Head", "Star sunglasses", 1302)
for k in range(12):                                      # crown: a ring of gold plates with points and gems
    a = 2 * math.pi * k / 12
    x, z = .60 * math.sin(a), -.60 * math.cos(a)
    box((x, .72, z), (.36, .30, .36), GOLD)
    if k % 2 == 0:
        box((x, .98, z), (.18, .34, .18), GOLD)
        box((x * 1.32, .74, z * 1.32), (.12, .12, .12), GEM if k % 4 else RED)
save("gary", "king", "Head", "Crown", 1303)
box((0, -.55, .58), (2.3, 3.0, .10), RED)
box((0, .92, .50), (2.35, .34, .34), WHITE)
for s in (-1, 1):
    box((s * .8, .92, -.1), (.5, .34, 1.1), WHITE)
save("gary", "king", "Torso", "Royal cape", 1304)

F = os.path.join(sys.argv[1], "assets", "generated", "faces")      # softer sad faces: brows up in the middle
for a, b in (("sad", "sadsoft"), ("teary", "tearysoft"), ("worried", "worriedsoft")):
    im = Image.open(os.path.join(F, a + ".png")).convert("RGBA")
    w, h = im.size
    for x0, x1 in ((.18, .47), (.53, .80)):
        q = tuple(int(v) for v in (x0 * w, .20 * h, x1 * w, .32 * h))
        im.paste(im.crop(q).transpose(Image.FLIP_LEFT_RIGHT), q)
    im.save(os.path.join(F, b + ".png"))
