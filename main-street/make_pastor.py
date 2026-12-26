"""Makes the "pastor" character: the engine's `principal` (black suit) plus sunglasses. Run once per install."""
import json
import os
import shutil
import sys

import numpy as np
from PIL import Image

A = os.path.join(sys.argv[1], "assets", "avatars_classic")
src, dst = os.path.join(A, "principal"), os.path.join(A, "pastor")
shutil.copytree(src, dst, dirs_exist_ok=True)
d = json.load(open(os.path.join(src, "avatar.json")))
d["name"] = "pastor"
V, N, U, FC = [], [], [], []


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


for s in (-1, 1):                                        # head space: up +y, front -z
    box((s * .25, .13, -.66), (.42, .29, .07), (.25, .5))
    box((s * .25, .27, -.67), (.46, .05, .09), (.25, .5))
    box((s * .25 - .08, .19, -.70), (.12, .05, .01), (.75, .5))   # glint
    box((s * .62, .2, -.32), (.05, .08, .72), (.25, .5))
box((0, .2, -.67), (.14, .06, .07), (.25, .5))
d["accessories"].append(dict(id=1301, name="Sunglasses", part="Head", texture="acc_1301.png", tint=[1.0, 1.0, 1.0],
                             verts=V, normals=N, uvs=U, faces=FC))
im = np.zeros((16, 32, 3), np.uint8)
im[:, :16], im[:, 16:] = (14, 15, 20), (150, 170, 200)
Image.fromarray(im).save(os.path.join(dst, "acc_1301.png"))
json.dump(d, open(os.path.join(dst, "avatar.json"), "w"))
print("made", dst)
