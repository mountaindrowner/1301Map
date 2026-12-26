"""The pastor: side part with faded sides, mustache, black t-shirt, jeans.  python pastor_look.py <town-story-engine folder>
Makes the characters pastor_bare and pastor (= pastor_bare; make_cast.py then adds the sunglasses) and his two faces.
Head space: x right, y up, front -z, head radius .6, top at y .6."""
import json
import math
import os
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = sys.argv[1]
A = os.path.join(ROOT, "assets", "avatars_classic")
SKIN = (214, 160, 121)
HAIR, SHINE = np.array([26, 20, 18.]), np.array([74, 56, 46.])
PART = .40                                                        # the part line; hair is combed from here to -x
rng = np.random.default_rng(7)


def body():
    """Max's plain t-shirt dyed black + the mailman's jeans, on his own skin colour (all bodies share one layout)."""
    ben = np.asarray(Image.open(os.path.join(A, "ben", "body.png")).convert("RGB")).astype(float)
    fogg = np.asarray(Image.open(os.path.join(A, "fogg", "body.png")).convert("RGB")).astype(float)
    out = ben.copy()
    r, g, b = ben[..., 0], ben[..., 1], ben[..., 2]
    shirt = (b < 60) & (r > 200)
    skin = (abs(r - 224) < 12) & (abs(g - 172) < 14) & (abs(b - 134) < 16)
    line = ~shirt & ~skin
    out[skin] = SKIN
    out[line & (r > 90) & (r - b > 40)] = np.array(SKIN) * .93      # the thin guide lines between the panels
    yy, xx = np.mgrid[0:ben.shape[0], 0:ben.shape[1]]
    fold = 3.0 * np.sin(xx / 37 + 2.2 * np.sin(yy / 53)) + rng.normal(0, 1.2, shirt.shape)
    out[shirt] = (np.array([25, 25, 28.])[None] + fold[shirt][:, None])
    legs = np.zeros(shirt.shape, bool)
    legs[:646, 1192:2010] = True
    legs[641:800, 940:1518] = True
    out[legs] = fogg[legs]
    im = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    for box, col in (((290, 186, 420, 326), (40, 40, 45)), ((304, 198, 420, 314), SKIN)):      # crew neck: ribbed collar, then neck
        m = Image.new("L", (520, 640), 0)                          # drawn 4x and shrunk: smooth edges
        ImageDraw.Draw(m).ellipse([(box[0] - 280) * 4, (box[1] - 176) * 4, (box[2] - 280) * 4, (box[3] - 176) * 4], fill=255)
        m = m.resize((130, 160), Image.LANCZOS)
        m.paste(0, (108, 0, 111, 160))
        im.paste(col, (280, 176), m)
    return im


def fade():
    """Skin fading up to dark hair, painted on a copy of the head's own surface so no edge shows; open over the face."""
    h = json.load(open(os.path.join(A, "principal", "avatar.json")))["parts"]["Head"]
    P, NN = np.array(h["verts"]), np.array(h["normals"])
    A0 = [0, 47, 54, 68, 80, 100, 180]
    L0 = [.46, .46, .38, .33, -.06, .04, -.16]
    V, N, U, F = [], [], [], []
    for f in h["faces"]:
        p, n = P[f], NN[f]
        a = np.arctan2(p[:, 0], p[:, 2]) / (2 * math.pi) % 1           # 0 = back of the head, .5 = the face
        mid = p.mean(0)
        am = math.atan2(mid[0], mid[2]) / (2 * math.pi) % 1
        flat = np.hypot(p[:, 0], p[:, 2]) < 1e-3
        a = np.where(flat, am, a + np.round(am - a))
        if p[:, 1].max() <= np.interp(abs(a - .5) * 360, A0, L0).min():
            continue
        o = len(V)
        V.extend(map(tuple, p + n * .0012)), N.extend(map(tuple, n))
        U.extend((.25 + .5 * u, (.61 - y) / 1.22) for u, y in zip(a, p[:, 1]))
        F.append((o, o + 1, o + 2))
    W, H = 3072, 1024                                              # u covers -.5..1.5 turns, so nothing wraps
    x, yv = np.meshgrid(((np.arange(W) + .5) / W - .25) * 2 % 1, .61 - 1.22 * (np.arange(H) + .5) / H)
    front = abs(x - .5) * 360                                     # degrees away from the nose
    amount = np.clip((yv - np.interp(front, A0, L0)) / np.interp(front, [0, 48, 56, 68, 82, 100, 180], [.03, .03, .08, .12, .42, .44, .52]), 0, 1) ** 1.15
    spots = rng.random((H, W)) * .30 + .85
    dark = np.array([34, 27, 25.])
    tex = np.array(SKIN)[None, None] * (1 - amount[..., None]) + dark * amount[..., None] * spots[..., None]
    return V, N, U, F, Image.fromarray(tex.clip(0, 255).round().astype(np.uint8))


def lock(out, pts, width, thick, up, row):
    """One thick lock of hair along pts: rounded on top, pointed at the end."""
    V, N, U, F = out
    P = np.array(pts, float)
    m, k = len(P), 10
    T = np.gradient(P, axis=0)
    o = len(V)
    for i in range(m):
        s = i / (m - 1)
        t = T[i] / np.linalg.norm(T[i])
        n = up[i] - t * np.dot(up[i], t)
        n /= np.linalg.norm(n)
        side = np.cross(t, n)
        g = min(1, .06 + 3.2 * s ** .6) * (1 - max(0, (s - .62) / .38) ** 2.2 * .93)
        for q in range(k):
            a = 2 * math.pi * q / k
            ca, sa = math.cos(a), math.sin(a)
            V.append(tuple(P[i] + side * ca * width * g + n * sa * thick * g))
            nn = side * ca / width + n * sa / thick
            N.append(tuple(nn / np.linalg.norm(nn)))
            U.append((s, (row + .5 + .42 * ca) / 8))
    for i in range(m - 1):
        for q in range(k):
            a, b = o + i * k + q, o + i * k + (q + 1) % k
            F.extend([(a, a + k, b), (b, a + k, b + k)])


def surface(x, z, lift):
    """Height of the combed hair above (x, z)."""
    r = min(1.0, math.hypot(x, z) / .66)
    return .40 + .24 * math.sqrt(max(0, 1 - r ** 3.2)) + lift


def top():
    out = ([], [], [], [])
    rows = np.linspace(-.56, .50, 13)
    for layer in range(2):
        for j, z0 in enumerate(rows + (.045 if layer else 0)):
            f = max(0.0, min(1.0, (.12 - z0) / .6))                 # 1 at the front, 0 toward the back
            half = math.sqrt(max(.05, .62 ** 2 - z0 ** 2))
            end = -half * .97 + rng.uniform(-.02, .02)
            start = min(PART, half * .80) + (0 if not layer else -.05)
            pts, up = [], []
            jit = rng.uniform(-.025, .025)
            for i in range(13):
                s = i / 12
                x = start + (end - start) * (s ** .92)
                z = z0 - (.13 * f) * math.sin(math.pi * min(1, s * 1.15)) + .16 * s * s * (1 - .3 * f) + jit * s
                y = surface(x, z * .93, 0) + (.05 + .19 * f) * math.sin(math.pi * min(1, .12 + .80 * s)) ** .8 + .03 * layer
                y -= .07 * max(0, s - .75) / .25
                if s < .1:
                    y -= .03
                pts.append((x, y, z)), up.append(np.array([x * .7, 1.0, z * .5 - .2 * f]))
            lock(out, pts, rng.uniform(.075, .092), rng.uniform(.062, .08), up, int(rng.integers(0, 8)))
    for x0 in np.linspace(.43, -.45, 11):                          # the front hairline: roots rising into the sweep
        zf = -math.sqrt(.60 ** 2 - x0 ** 2) if abs(x0) < .59 else 0
        pts, up = [], []
        for i in range(9):
            s = i / 8
            pts.append((x0 - min(.20, max(.02, .50 + x0)) * s ** 1.5, .455 + .33 * s ** .9 - .10 * max(0, s - .7), zf - .015 - .075 * math.sin(math.pi * s) + .20 * s ** 2.4))
            up.append(np.array([x0 * .3, .25 + s, -1.0]))
        lock(out, pts, .062, .040, up, int(rng.integers(0, 8)))
    H, W = 512, 512
    v = np.arange(H)[:, None] / H
    u = np.arange(W)[None] / W
    strand = np.interp(np.arange(H), np.arange(0, H, 3), rng.random(len(range(0, H, 3))))[:, None]
    fine = rng.random((H, 1))
    glow = np.exp(-((u - .42) / .20) ** 2)
    m = np.clip(.10 + .42 * strand * (.35 + glow) + .10 * fine, 0, 1)
    edge = 1 - .55 * abs(((v * 8) % 1) - .5) * 2
    tex = (HAIR + (SHINE - HAIR) * m[..., None]) * edge[..., None]
    return (*out, Image.fromarray(tex.clip(0, 255).astype(np.uint8)))


def mustache():
    """The mailman's mustache: dark, a bit thinner, and lower on the face than before."""
    a = next(q for q in json.load(open(os.path.join(A, "fogg", "avatar.json")))["accessories"] if q["name"].endswith("(mustache)"))
    v = np.array(a["verts"])
    lo, hi = v.min(0), v.max(0)
    v[:, 1] = (v[:, 1] - (lo[1] + hi[1]) / 2) * .72 + MUSTACHE_Y
    v[:, 0] *= .92
    v[:, 2] += -.615 - lo[2] - .02
    tex = np.asarray(Image.open(os.path.join(A, "fogg", a["texture"])).convert("RGB")).astype(float)
    tex = np.array([24, 18, 16.]) + tex * .55
    return v.tolist(), a["normals"], a["uvs"], a["faces"], Image.fromarray(tex.clip(0, 255).astype(np.uint8))


MUSTACHE_Y = -.205                                                # was -.135


def faces():
    """neutral and happy with the mouth moved down, so it still shows under the mustache."""
    F = os.path.join(ROOT, "assets", "generated", "faces")
    for n in ("neutral", "happy"):
        im = Image.open(os.path.join(F, n + ".png")).convert("RGBA")
        cut = im.crop((0, 640, 1024, 1024))
        im.paste((0, 0, 0, 0), (0, 640, 1024, 1024))
        im.paste(cut.crop((0, 0, 1024, 330)), (0, 640 + 54))
        if n == "neutral":                                        # worn under the sunglasses: no eyes peeking out
            im.paste((0, 0, 0, 0), (0, 0, 1024, 640))
        im.save(os.path.join(F, "pastor_%s.png" % n))


def main():
    dst = os.path.join(A, "pastor_bare")
    shutil.rmtree(dst, ignore_errors=True)
    os.makedirs(dst)
    d = json.load(open(os.path.join(A, "principal", "avatar.json")))
    d["name"], d["accessories"] = "pastor_bare", []
    d["parts"]["Head"]["color"] = [c / 255 for c in SKIN]
    shutil.copyfile(os.path.join(A, "principal", "face.png"), os.path.join(dst, "face.png"))
    body().save(os.path.join(dst, "body.png"))
    for num, name, made in ((1311, "Faded sides", fade()), (1312, "Side part", top()), (1313, "Mustache", mustache())):
        v, n, u, f, tex = made
        tex.save(os.path.join(dst, "acc_%d.png" % num))
        d["accessories"].append(dict(id=num, name=name, part="Head", texture="acc_%d.png" % num, tint=[1.0, 1.0, 1.0],
                                     verts=[list(map(float, q)) for q in v], normals=[list(map(float, q)) for q in n],
                                     uvs=[list(map(float, q)) for q in u], faces=[list(map(int, q)) for q in f]))
    json.dump(d, open(os.path.join(dst, "avatar.json"), "w"))
    shutil.rmtree(os.path.join(A, "pastor"), ignore_errors=True)
    faces()
    print("made pastor_bare")


main()
