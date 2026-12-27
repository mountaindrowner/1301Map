"""fs_field: a small-town soccer field. Goal behind at y -26, bleachers, trees, striped grass."""
import math
import os
import random
import sys

import sets as S
from sets import Batch, mat, plane

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))


def build(rng, lk):
    import fs_street as T
    rng = random.Random(7)
    plane("ff_grass", -500, -500, 500, 500, -.02, S._noise_mat("ff_far", "#74bf4e", "#66b044", scale=.6, rough=.95, bump=.04, detail=3))
    G = Batch("ff_field")
    a, b, w = mat("ff_a", "#7ccc52", .95), mat("ff_b", "#69ba44", .95), mat("ff_w", "#ffffff", .9)
    for k in range(-8, 8):
        G.box((k * 7 + 3.5, 0, .0), (7, 64, .02), a if k % 2 else b)
    for x, y, sx, sy in ((0, -28, 112, .5), (0, 20, 112, .5), (0, -18, 34, .4), (-17, -23, .4, 10), (17, -23, .4, 10)):
        G.box((x, y, .02), (sx, sy, .02), w)
    for i in range(48):
        q = 2 * math.pi * i / 48
        G.box((9 * math.cos(q), 2 + 9 * math.sin(q), .02), (.4, 1.25, .02), w, math.degrees(q))
    for s in (-1, 1):
        G.box((s * 8, -28, 3.6), (.5, .5, 7.2), w)
        G.box((s * 8, -32, 1.8), (.3, .3, 3.6), w)
        G.box((s * 8, -30, .2), (.25, 4, .25), w)
    G.box((0, -28, 7.2), (16.5, .5, .5), w)
    for k in range(17):
        G.box((-8 + k, -32, 1.8), (.07, .07, 3.6), w)
    for k in range(6):
        G.box((0, -32, .3 + k * .65), (16, .07, .07), w)
    wood = mat("ff_wood", "#d9a066", .7)
    for x0 in (-34, 34):
        for k in range(4):
            G.box((x0, -31 - k * 1.8, .8 + k * 1.1), (22, 1.7, .3), wood)
            G.box((x0, -31 - k * 1.8, .4 + k * .55), (21, .3, .8 + k * 1.1), mat("ff_metal", "#aab4c0", .5))
    G.build(shadows=True)
    T.trees(rng, [(x, -44 - 6 * ((i * 7) % 3), 1.2 + .15 * (i % 3)) for i, x in enumerate(range(-75, 80, 13))] + [(-58, -12, 1.2), (58, -12, 1.2), (-62, 8, 1.2), (62, 6, 1.3)])
    hill = S._noise_mat("ff_hill", "#8fcf78", "#7abf68", scale=.05, rough=1, bump=0, detail=2)
    for x, y, r in ((-90, -170, 70), (20, -200, 85), (130, -170, 75)):
        h = T.blob("hill", r, hill, rng, .34, .01)
        h.location = (x, y, -4)
