"""Faces that can blink, look around and talk. face(mood, mouth, gx, gy, lid, skin) draws (once) and returns the picture's name.
Same drawing style as the engine's own faces. gx + = toward the person's left, gy + = up, lid 0 open .. 1 shut."""
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.realpath(__file__))
DIR = os.path.join(os.environ.get("TSE", os.path.join(os.path.dirname(HERE), "town-story-engine")), "assets", "generated", "faces")
K = 1024 / 200
INK = (22, 21, 21)
_done = set()


def _p(*xy):
    return (np.array(xy, float) * K * 16).round().astype(int)


def line(im, pts, w=4, col=INK, a=255):
    pts = np.array(pts, float)
    cv2.polylines(im, [(pts * K * 16).round().astype(np.int32)], False, (*col, a), int(round(w * K)), cv2.LINE_AA, 4)


def oval(im, x, y, rx, ry, col, a=255, w=-1):
    cv2.ellipse(im, tuple(int(v) for v in _p(x, y)), tuple(int(v) for v in _p(rx, ry)), 0, 0, 360, (*col, a), w if w < 0 else int(round(w * K)), cv2.LINE_AA, 4)


def draw(mood, mouth, gx, gy, lid, skin):
    sk = tuple(int(skin.lstrip("#")[i:i + 2], 16) for i in (4, 2, 0))
    im = np.zeros((1024, 1024, 4), np.uint8)
    if mood == "angry":                                            # red in the face
        for x, y, rx, ry, a in ((100, 100, 92, 88, 95), (55, 134, 26, 17, 120), (145, 134, 26, 17, 120)):
            q = np.zeros((1024, 1024), np.float32)
            cv2.ellipse(q, tuple(int(v) for v in _p(x, y)), tuple(int(v) for v in _p(rx, ry)), 0, 0, 360, 1., -1, cv2.LINE_AA, 4)
            q = cv2.GaussianBlur(q, (0, 0), 45) * a / 255
            q *= np.clip(np.minimum(np.arange(1024), np.arange(1023, -1, -1)) / 150., 0, 1)[None] ** 1.3   # gone before the edge of the face, so no straight line shows
            k = im[..., 3] / 255. * (1 - q) + q
            im[..., :3], im[..., 3] = (24, 22, 214), (k * 255).astype(np.uint8)
    flush = im.copy()                                              # an eyelid is as red as the face around it
    half = .42 if mood == "smug" else 0
    lid = max(lid, half)
    for s in (-1, 1):
        cx, cy = 100 + 32.5 * s, 94
        if lid < .93:
            oval(im, cx, cy, 27.3, 24.3, (255, 255, 255))
            oval(im, cx + 13 * gx, cy - 10 * gy + 1, 7.3, 7.3, INK)
        if lid > 0:                                                # an eyelid the colour of the skin comes down
            m = np.zeros((1024, 1024), np.uint8)
            cv2.ellipse(m, tuple(int(v) for v in _p(cx, cy)), tuple(int(v) for v in _p(29.3, 26.3)), 0, 0, 360, 255, -1, cv2.LINE_AA, 4)
            y = cy - 26 + 50 * lid
            m[int(y * K):] = 0
            im[m > 0] = flush[m > 0] if mood == "angry" else (*sk, 255)
            h = max(0., 1 - ((y - cy) / 26.5) ** 2) ** .5 * 28
            line(im, [(cx - h, y), (cx + h, y)], 3.4)
        if lid < .93:
            t = np.linspace(0, 2 * np.pi, 90)
            e = np.stack([cx + 27.6 * np.cos(t), cy + 24.6 * np.sin(t)], 1)
            if lid > 0:
                y = cy - 26 + 50 * lid
                e = e[e[:, 1] >= y - .5]
                e = e[np.argsort(-np.arctan2(e[:, 0] - cx, e[:, 1] - cy))]
            line(im, e, 3.8)
        if mood == "worried":
            line(im, [(cx - 22 * s - 1, 48), (cx + 22 * s, 60)] if s > 0 else [(cx + 22, 48), (cx - 22, 60)], 4)
        elif mood == "angry":
            line(im, [(cx - 24 * s, 66), (cx + 22 * s, 50)] if s > 0 else [(cx - 24 * s, 66), (cx + 22 * s, 50)], 5.5)
        elif mood == "sad":
            line(im, [(cx - 20 * s, 52), (cx + 20 * s, 60)], 3.8)
        elif mood == "awe":
            line(im, [(cx - 18, 56), (cx, 52), (cx + 18, 56)], 3.8)
    if mood == "worried":                                          # one drop of sweat
        d = np.array([(172, 50), (180, 66), (178, 74), (172, 77), (166, 74), (164, 66)], float)
        cv2.fillPoly(im, [(d * K * 16).round().astype(np.int32)], (255, 178, 104, 255), cv2.LINE_AA, 4)
        oval(im, 172, 68.5, 8.4, 8.4, (255, 178, 104))
    mo = 146
    if mouth == "a" and mood != "happy":                           # a plain open mouth, not a grin
        oval(im, 100, mo + 1, 14, 13, (52, 26, 120)), oval(im, 100, mo + 8, 8, 4, (128, 106, 240)), oval(im, 100, mo - 8.5, 8.5, 2.6, (255, 255, 255)), oval(im, 100, mo + 1, 14, 13, INK, w=3.4)
    elif mouth == "a":
        t = np.linspace(0, np.pi, 40)
        q = np.stack([100 + 25 * np.cos(t), 135 + 22 * np.sin(t)], 1)
        cv2.fillPoly(im, [(q * K * 16).round().astype(np.int32)], (52, 26, 120, 255), cv2.LINE_AA, 4)
        oval(im, 100, 153, 10, 4.5, (128, 106, 240))
        cv2.fillPoly(im, [(np.array([(76, 135), (124, 135), (122, 140), (78, 140)], float) * K * 16).astype(np.int32)], (255, 255, 255, 255), cv2.LINE_AA, 4)
        line(im, np.vstack([q, q[:1]]), 3.6)
    elif mouth == "e":
        oval(im, 100, mo, 17, 7, (52, 26, 120)), oval(im, 100, mo - 2.5, 13, 3, (255, 255, 255)), oval(im, 100, mo, 17, 7, INK, w=3.4)
    elif mouth == "o":
        oval(im, 100, mo, 10, 9.5, (52, 26, 120)), oval(im, 100, mo + 4, 6, 3.4, (128, 106, 240)), oval(im, 100, mo, 10, 9.5, INK, w=3.4)
    elif mouth == "puff":                                          # blowing: small round lips and full cheeks
        for x in (62, 138):
            oval(im, x, mo - 2, 17, 13, tuple(int(v * .5 + w * .5) for v, w in zip(sk, (120, 120, 235))))
        oval(im, 100, mo, 6.5, 6, (52, 26, 120)), oval(im, 100, mo, 7.5, 7, INK, w=3.4)
    elif mood in ("angry", "sad"):
        t = np.linspace(-1, 1, 30)
        line(im, np.stack([100 + 17 * t, 144 + 6 * t ** 2], 1), 4)
    elif mood == "worried":
        line(im, [(80, 147), (86, 143), (93, 147), (100, 143), (107, 147), (114, 143), (120, 147)], 3.4)
    elif mood in ("happy", "awe") or mouth == "smile":
        t = np.linspace(-1, 1, 30)
        line(im, np.stack([100 + 22 * t, 151 - 11 * t ** 2], 1), 4)
    elif mood == "smug":
        line(im, [(84, 147), (102, 149), (118, 138)], 4)
    else:
        line(im, [(87, 146.5), (113, 143.5)], 4)
    return im


def face(mood="neutral", mouth="", gx=0.0, gy=0.0, lid=0.0, skin="#bf8b61"):
    gx, gy, lid = round(max(-1, min(1, gx)) * 4) / 4, round(max(-1, min(1, gy)) * 4) / 4, round(lid * 4) / 4
    n = "ei_%s_%s_%d_%d_%d_%s" % (mood, mouth or "x", gx * 4, gy * 4, lid * 4, skin.lstrip("#"))
    p = os.path.join(DIR, n + ".png")
    if n not in _done and not os.path.exists(p):
        tmp = "%s.%d.png" % (p, os.getpid())                        # several programs may want the same face at once
        cv2.imwrite(tmp, draw(mood, mouth, gx, gy, lid, skin))
        os.replace(tmp, p)
    _done.add(n)
    return n
