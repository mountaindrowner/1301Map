"""Makes The First Spot's characters from the engine's own parts:  python make_cast.py
fs_milo (messy hair, orange hoodie, untied shoe), fs_giant (+ sunglasses, tiny crown), fs_party (+ party hat),
fs_ruby (yellow jacket, two puffs, muddy sneakers), fs_robe (man in a bathrobe), and talking versions of the faces."""
import colorsys
import json
import math
import os
import shutil

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.realpath(__file__))
ENG = os.environ.get("TSE", os.path.join(os.path.dirname(HERE), "town-story-engine"))
A = os.path.join(ENG, "assets", "avatars_classic")
F = os.path.join(ENG, "assets", "generated", "faces")
PAL = dict(dark=(16, 17, 22), glint=(160, 178, 205), gold=(248, 192, 48), red=(214, 44, 52), white=(250, 246, 238),
           blue=(60, 120, 235), robe=(122, 40, 58), robe2=(238, 214, 170), hair=(38, 27, 23), pink=(240, 110, 150), lace=(250, 246, 238))
NAMES = list(PAL)


class Mesh:
    """Boxes and balls for one accessory (space: x right, y up, front -z)."""
    def __init__(self):
        self.V, self.N, self.U, self.F = [], [], [], []

    def uv(self, c):
        return ((NAMES.index(c) + .5) / len(NAMES), .5)

    def box(self, c, s, col, rot=0.0):
        cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        for ax in range(3):
            for sg in (-1, 1):
                n = [0, 0, 0]
                n[ax] = sg
                a, b = (ax + 1) % 3, (ax + 2) % 3
                o = len(self.V)
                for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    v = [0, 0, 0]
                    v[ax] = sg * s[ax] / 2
                    v[a] = p * s[a] / 2
                    v[b] = q * s[b] / 2
                    v = [v[0] * cr - v[1] * sr, v[0] * sr + v[1] * cr, v[2]]
                    self.V.append([c[k] + v[k] for k in range(3)])
                    self.N.append([n[0] * cr - n[1] * sr, n[0] * sr + n[1] * cr, n[2]])
                    self.U.append(self.uv(col))
                q = [o, o + 1, o + 2, o + 3] if sg > 0 else [o + 3, o + 2, o + 1, o]
                self.F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]

    def ball(self, c, r, col, lump=0.0, keep=None, n=22, m=14, seed=0, square=0):
        """Lumpy ball; keep(unit x, y, z) -> False drops that part of the surface."""
        rng = np.random.default_rng(seed)
        ph = rng.random((5, 3)) * 6.28
        o = len(self.V)
        r = r if isinstance(r, (tuple, list)) else (r, r, r)
        pts = []
        for j in range(m + 1):
            for i in range(n):
                a, b = 2 * math.pi * i / n, math.pi * j / m
                d = (math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a))
                k = (1 if not square else (math.hypot(d[0], d[2]) ** square + abs(d[1]) ** square) ** (-1 / square)) * (1 + lump * sum(math.sin(5 * d[q % 3] * (1 + q * .35) + ph[q][0] + 4 * d[(q + 1) % 3]) for q in range(5)) / 5)
                pts.append(d)
                self.V.append([c[q] + d[q] * r[q] * k for q in range(3)])
                self.N.append(list(d))
                self.U.append(self.uv(col))
        for j in range(m):
            for i in range(n):
                q = [j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i]
                if keep and not all(keep(*pts[k]) for k in q):
                    continue
                q = [o + k for k in q]
                self.F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]


def clone(src, dst):
    d = os.path.join(A, dst)
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(A, src), d)
    for f in os.listdir(d):                                     # the originals may be links or read-only
        os.chmod(os.path.join(d, f), 0o644)
    return d, json.load(open(os.path.join(d, "avatar.json")))


def add(d, js, mesh, part, title, num):
    im = np.zeros((8, 16 * len(NAMES), 3), np.uint8)
    for i, c in enumerate(NAMES):
        im[:, i * 16:(i + 1) * 16] = PAL[c]
    Image.fromarray(im).save(os.path.join(d, "acc_%d.png" % num))
    js["accessories"].append(dict(id=num, name=title, part=part, texture="acc_%d.png" % num, tint=[1.0, 1.0, 1.0],
                                  verts=mesh.V, normals=mesh.N, uvs=mesh.U, faces=mesh.F))


def save(d, js, name):
    js["name"] = name
    json.dump(js, open(os.path.join(d, "avatar.json"), "w"))
    print("made", name)


def img(name):
    return np.asarray(Image.open(os.path.join(A, name, "body.png")).convert("RGB")).astype(float)


def legs_of(out, src):
    out[:646, 1192:2010] = src[:646, 1192:2010]
    out[641:800, 940:1518] = src[641:800, 940:1518]


def swap_skin(out, ref, skin):
    m = np.abs(out - np.array(ref, float)).max(-1) < 26
    out[m] = out[m] + (np.array(skin, float) - np.array(ref, float))


def milo():
    d, js = clone("remy", "fs_milo")
    b = img("jax")                                              # Jax's hoodie, dyed orange
    r, g, bl = b[..., 0], b[..., 1], b[..., 2]
    blue = (bl > r + 25)
    lum = (b.max(-1) / 255.0)
    sat = 1 - b.min(-1) / np.maximum(b.max(-1), 1)
    b[blue] = np.stack([255 * lum, 255 * lum * (1 - .56 * sat), 255 * lum * (1 - .92 * sat)], -1)[blue]
    legs_of(b, img("kai"))
    skin = tuple(img("remy")[900, 1000])
    swap_skin(b, img("jax")[900, 1000], skin)
    Image.fromarray(b.clip(0, 255).astype(np.uint8)).save(os.path.join(d, "body.png"))
    for a in js["accessories"]:                                 # lift the fringe off his eyes
        if a["part"] == "Head":
            v = np.array(a["verts"])
            front = np.clip((-v[:, 2] - .15) / .35, 0, 1)
            low = np.minimum(v[:, 1], .56)
            v[:, 1] += front * np.where(v[:, 1] < .56, (.56 - low) * .74, 0) + .03
            a["verts"] = v.tolist()
    m = Mesh()                                                  # the lace that is always untied (right shoe)
    m.box((.10, -.80, -.56), (.10, .10, .10), "lace")
    m.box((.32, -.90, -.60), (.52, .07, .06), "lace", -14)
    m.box((-.14, -.90, -.62), (.50, .07, .06), "lace", 24)
    add(d, js, m, "Right Leg", "Untied lace", 1401)
    save(d, js, "fs_milo")
    return skin


def extra(base, name, build):
    d, js = clone(base, name)
    m = Mesh()
    build(m)
    add(d, js, m, "Head", name, 1402)
    save(d, js, name)


def boss_gear(m):
    for s in (-1, 1):
        m.box((s * .26, .13, -.67), (.44, .30, .07), "dark")
        m.box((s * .26 - .08, .19, -.71), (.13, .05, .01), "glint")
        m.box((s * .63, .2, -.32), (.05, .08, .74), "dark")
    m.box((0, .2, -.68), (.14, .06, .07), "dark")
    for k in range(10):                                         # a crown that is much too small
        a = 2 * math.pi * k / 10
        x, z = .30 * math.sin(a), -.30 * math.cos(a)
        m.box((x, 1.02, z - .05), (.20, .20, .20), "gold")
        if k % 2 == 0:
            m.box((x, 1.19, z - .05), (.10, .22, .10), "gold")
            m.box((x * 1.35, 1.03, z * 1.35 - .05), (.08, .08, .08), "red" if k % 4 else "blue")


def party(m):
    for k in range(7):
        r = .40 * (1 - k / 7.4)
        m.ball((0, .74 + .16 * k, -.05), (r, .10, r), ("pink", "white", "blue", "gold")[k % 4], n=14, m=6)
    m.ball((0, 1.88, -.05), .12, "gold", n=10, m=6)


def foam(m):
    rng = np.random.default_rng(2)
    for i in range(26):
        a = math.pi * (i / 25 - .5) * 1.0
        m.ball((.36 * math.sin(a) + rng.uniform(-.05, .05), -.30 - .10 * math.cos(a) + rng.uniform(-.08, .08), -.62 - rng.uniform(0, .08)), float(rng.uniform(.07, .13)), "white", 0, n=10, m=7)


def ruby():
    d, js = clone("kai", "fs_ruby")
    b = img("kai")
    r, g, bl = b[..., 0], b[..., 1], b[..., 2]
    yel = (r > bl + 70) & (g > bl + 45)                          # brighter, sunnier yellow
    b[yel] = np.clip(b[yel] * np.array([1.18, 1.10, 1.0]) + np.array([14, 10, 6]), 0, 255)
    rng = np.random.default_rng(5)                              # mud on the sneakers: the light strips at the end of the legs
    mud = Image.fromarray((rng.random((60, 120)) * 255).astype(np.uint8)).resize((2048, 1024), Image.BICUBIC)
    mud = np.asarray(mud).astype(float)
    leg = np.zeros(b.shape[:2], bool)
    leg[:646, 1192:2010] = True
    leg[641:800, 940:1518] = True
    shoe = leg & (b.min(-1) > 120) & (b.max(-1) - b.min(-1) < 30)
    spots = shoe & (mud > 128)
    b[spots] = b[spots] * .25 + np.array([112, 74, 44]) * .75
    Image.fromarray(b.clip(0, 255).astype(np.uint8)).save(os.path.join(d, "body.png"))
    js["accessories"] = []
    m = Mesh()
    # hair pulled back smooth: open over the face
    m.ball((0, .03, .015), (.66, .655, .665), "hair", .006, keep=lambda x, y, z: y > .50 or z > .10 - .35 * (y < .2) + .2 * (y < -.25) or (abs(x) > .86 and y > .05), n=48, m=40, square=5)
    rng = np.random.default_rng(11)
    for s in (-1, 1):                                           # two big curly puffs made of many small curls
        c = np.array([s * .62, .66, .08])
        m.ball(tuple(c), .34, "hair", .05, n=16, m=10)
        for i in range(46):
            y = 1 - 2 * (i + .5) / 46
            a = i * 2.39996
            q = math.sqrt(1 - y * y)
            m.ball(tuple(c + .33 * np.array([q * math.cos(a), y, q * math.sin(a)])), float(rng.uniform(.10, .135)), "hair", 0, n=9, m=6)
        m.ball((s * .42, .50, .06), (.19, .19, .19), "gold", 0, n=12, m=8)
    add(d, js, m, "Head", "Two puffs", 1403)
    save(d, js, "fs_ruby")


def robe():
    d, js = clone("dad", "fs_robe")
    b = img("dad")
    skin = b[900, 1000].copy()
    grey = np.zeros(b.shape[:2], bool)
    grey[:, :1192] = True
    grey[641:, 1518:] = True
    grey &= (b.max(-1) - b.min(-1) < 22) & (b.max(-1) > 70)
    xx = np.arange(b.shape[1])[None, :, None]
    lum = b.mean(-1, keepdims=True) / 175.0
    b[grey] = (np.array(PAL["robe"], float) * lum)[grey]
    leg = np.zeros(b.shape[:2], bool)
    leg[:646, 1192:2010] = True
    leg[641:800, 940:1518] = True
    b[leg] = skin                                               # bare legs, then the robe down to the shins, fuzzy slippers
    for x0 in (1192, 1592):
        b[:646, x0 + 130:x0 + 400] = np.array(PAL["robe"], float) * .97
        b[:646, x0:x0 + 62] = np.array([122, 170, 214.])
    b[641:800, 940:1230] = np.array(PAL["robe"], float)
    b[641:800, 1230:1518] = np.array([122, 170, 214.])
    Image.fromarray(b.clip(0, 255).astype(np.uint8)).save(os.path.join(d, "body.png"))
    m = Mesh()
    for s in (-1, 1):
        m.box((s * .26, .52, -.53), (.24, 1.05, .07), "robe2", s * 24)
    m.box((0, -.55, 0), (2.06, .22, 1.08), "robe2")
    m.box((.22, -.62, -.57), (.24, .24, .10), "robe2")
    m.box((.10, -.98, -.57), (.12, .62, .06), "robe2", 8)
    m.box((.36, -.92, -.57), (.12, .50, .06), "robe2", -10)
    add(d, js, m, "Torso", "Robe collar and belt", 1404)
    m = Mesh()
    m.box((0, -.55, 0), (1.06, .16, 1.06), "dark")               # wristwatch on his left arm
    m.box((-.55, -.55, 0), (.10, .30, .34), "gold")
    m.box((-.61, -.55, 0), (.02, .22, .26), "white")
    add(d, js, m, "Left Arm", "Watch", 1405)
    save(d, js, "fs_robe")


def faces():
    """<face>_o: the same eyes with a small open mouth, <face>_a: a bigger one, for people who are talking."""
    small, big = (Image.open(os.path.join(F, n + ".png")).convert("RGBA") for n in ("talk", "grin"))
    W, H = small.size
    cut = int(H * .605)
    for n in ("happy", "neutral", "worriedsoft", "sadsoft", "sus", "smug", "shock", "blank", "angry"):
        base = Image.open(os.path.join(F, n + ".png")).convert("RGBA")
        for tag, src in (("o", small), ("a", big)):
            im = base.copy()
            im.paste((0, 0, 0, 0), (0, cut, W, H))
            im.paste(src.crop((0, cut, W, H)), (0, cut))
            im.save(os.path.join(F, "%s_%s.png" % (n, tag)))
    t = Image.open(os.path.join(F, "tearysoft.png")).convert("RGBA")     # shaking lip: the mouth line flipped and moved
    im = t.copy()
    box = (int(W * .36), int(H * .60), int(W * .64), int(H * .76))
    m = t.crop(box).transpose(Image.FLIP_LEFT_RIGHT)
    im.paste((0, 0, 0, 0), box)
    im.paste(m, (box[0], box[1] - int(H * .02)))
    im.save(os.path.join(F, "tearysoft_b.png"))
    s = Image.open(os.path.join(F, "sleep.png")).convert("RGBA")         # praying: closed eyes, small smile
    h = Image.open(os.path.join(F, "happy.png")).convert("RGBA")
    p = s.copy()
    p.paste((0, 0, 0, 0), (0, cut, W, H))
    p.paste(h.crop((0, cut, W, H)), (0, cut))
    p.save(os.path.join(F, "pray.png"))
    p.paste((0, 0, 0, 0), (0, cut, W, H))
    p.paste(small.crop((0, cut, W, H)), (0, cut))
    p.save(os.path.join(F, "pray_o.png"))
    e = Image.open(os.path.join(F, "terror.png")).convert("RGBA")        # huge tired eyes: heavy lids and dark rings
    from PIL import ImageDraw
    t = Image.open(os.path.join(F, "shock.png")).convert("RGBA")
    px = np.asarray(t).copy()
    px[int(H * .0):int(H * .30)] = 0
    px[cut:] = 0
    t = Image.fromarray(px)
    dr = ImageDraw.Draw(t)
    for cx in (.312, .642):
        for k in range(2):
            y = .59 + .035 * k
            dr.arc([int((cx - .13) * W), int((y - .06) * H), int((cx + .13) * W), int((y + .03) * H)], 30, 150, fill=(118, 84, 120, 255), width=int(.014 * W))
    n = Image.open(os.path.join(F, "neutral.png")).convert("RGBA").crop((0, int(H * .66), W, H))
    for tag, src in (("", n), ("_o", small.crop((0, int(H * .66), W, H))), ("_a", small.crop((0, int(H * .66), W, H)))):
        q = t.copy()
        q.alpha_composite(src, (0, int(H * .66)))
        q.save(os.path.join(F, "tired%s.png" % tag))


milo()
extra("fs_milo", "fs_giant", boss_gear)
extra("fs_milo", "fs_party", party)
extra("fs_milo", "fs_foam", foam)
ruby()
robe()
faces()
