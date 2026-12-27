"""Runs inside Blender (loaded by cpu-render/cycles_render.py through TSE_PLUGIN): the bosses, animals and props of
The First Spot, moving puppets, timed lights, and people drawn bigger or smaller than normal."""
import json
import math
import os
import random

import bpy

import proplib
import sets as S
from proplib import Kit

FLOOR = {}


# ------------------------------------------------------------------ puppets: named joints that are keyed on every frame
class Joint(Kit):
    def __init__(self, k, name, loc):
        super().__init__(k.name + "_" + name)
        self.root.parent, self.root.location = k.root, loc
        self.home = tuple(loc)


class Puppet(Kit):
    def __init__(self, name):
        super().__init__(name)
        self.j = {}

    def joint(self, name, loc, of=None):
        self.j[name] = Joint(of or self, name, loc)
        return self.j[name]


def star(k, r, depth, loc, color, rot=(0, 0, 0), emit=0.0, rough=.3):
    """Five-pointed star facing +y (front)."""
    pts = [((r if i % 2 == 0 else r * .46) * math.sin(math.pi * i / 5), (r if i % 2 == 0 else r * .46) * math.cos(math.pi * i / 5)) for i in range(10)]
    v = [(x, y, z) for y in (-depth / 2, depth / 2) for x, z in pts] + [(0, -depth / 2, 0), (0, depth * .9, 0)]
    f = []
    for i in range(10):
        n = (i + 1) % 10
        f += [(i, n, 10 + n, 10 + i), (20, n, i), (21, 10 + i, 10 + n)]
    me = bpy.data.meshes.new("star")
    me.from_pydata(v, [], f)
    me.materials.append(proplib._m(color, rough, emit))
    me.update()
    ob = S._link(bpy.data.objects.new("star", me))
    ob.parent, ob.location, ob.rotation_euler = k.root, loc, tuple(math.radians(a) for a in rot)
    return ob


def ball(k, r, loc, color, scale=(1, 1, 1), rough=.5, emit=0.0):
    return k.sphere(r, loc, color, scale=scale, rough=rough, emit=emit)


def eyes(k, x, y, z, r, brow="#2a1d16", bz=1.35, squash=.6):
    for s in (-1, 1):
        ball(k, r, (s * x, y, z), "#ffffff", (1, squash, 1.12), .25)
    p = k.joint("pup", (0, y + r * squash * .80, z))
    for s in (-1, 1):
        ball(p, r * .46, (s * x * .93, 0, 0), "#15151a", (1, .5, 1.08), .2)
        ball(p, r * .15, (s * x * .93 + r * .14, r * .22, r * .18), "#ffffff", (1, .5, 1), .2, .6)
    for s, n in ((-1, "lbrow"), (1, "rbrow")):
        b = k.joint(n, (s * x, y + r * .30, z + r * bz))
        b.box((r * 1.7, r * .42, r * .36), (0, 0, 0), brow, bevel=r * .12)


def limbs(k, ax, az, alen, lx, lz, col, shoe, thick=.27, glove="#ffffff", ay=0.0):
    for s, n in ((-1, "l"), (1, "r")):
        a = k.joint(n + "arm", (s * ax, ay, az))
        a.cyl(thick, alen, (0, 0, -alen / 2), col)
        ball(a, thick * 2.1, (0, 0, -alen - thick * .9), glove, (1, .85, 1.1))
        ball(a, thick * 1.0, (s * thick * 1.6, thick * .7, -alen - thick * .3), glove)
        g = k.joint(n + "leg", (s * lx, 0, lz))
        g.cyl(thick * 1.05, lz - .35, (0, 0, -(lz - .35) / 2), col)
        g.box((thick * 3.0, thick * 5.0, .62), (0, thick * 1.0, -lz + .31), shoe, bevel=.18)
        g.box((thick * 3.1, thick * 5.2, .16), (0, thick * 1.0, -lz + .09), "#ffffff", bevel=.05)


def controller_body(k, z=4.2):
    k.box((6.2, 1.7, 3.0), (0, 0, z), "#6d4fe0", bevel=.5)
    for s in (-1, 1):
        ball(k, 1.55, (s * 2.75, 0, z - .75), "#5a3dcc", (.95, .62, 1.35))
        k.box((1.9, 1.3, .5), (s * 1.95, -.1, z + 1.55), "#3b2a8f", bevel=.14)
    for a, b in ((1.25, .42), (.42, 1.25)):                       # arrow pad
        k.box((a, .3, b), (-2.35, .92, z + .55), "#241a52", bevel=.08)
    for i, c in enumerate(("#ff5d73", "#ffd23c", "#3ddc97", "#4fc3ff")):
        a = math.pi / 2 * i
        k.cyl(.27, .3, (2.35 + .55 * math.cos(a), .92, z + .55 + .55 * math.sin(a)), c, rot=(90, 0, 0))
    star(k, .32, .12, (0, .92, z - .95), "#ffd23c", emit=.5)


def boss_controller(k):
    controller_body(k)
    for s in (-1, 1):
        k.cyl(1.0, .3, (s * .95, .88, 4.55), "#241a52", rot=(90, 0, 0))
    eyes(k, .95, 1.02, 4.6, .84, "#1c1440")
    limbs(k, 3.55, 4.0, 2.0, 1.4, 2.5, "#3b2a8f", "#ff5d73")


def toy_controller(k):
    c = Kit("tc")
    c.root.parent, c.root.scale = k.root, (.23,) * 3
    c.root.location = (0, 0, .12)
    c.root.rotation_euler = (math.radians(-62), 0, 0)
    controller_body(c, 1.3)
    for s in (-1, 1):
        c.cyl(.62, .5, (s * .95, .95, 1.4), "#241a52", rot=(90, 0, 0))


def cup(k, z):
    gold, deep = "#ffc62e", "#e39a10"
    k.box((3.4, 2.7, .8), (0, 0, z + .4), "#7a4526", bevel=.12)
    k.box((2.2, .12, .42), (0, 1.36, z + .42), gold, bevel=.03)
    k.cyl(.95, .35, (0, 0, z + .95), gold, r2=.5, rough=.22)
    k.cyl(.40, .7, (0, 0, z + 1.35), deep, rough=.22)
    ball(k, .62, (0, 0, z + 1.6), gold, (1, 1, .6), .22)
    ball(k, 2.0, (0, 0, z + 3.35), gold, (1, .92, .88), .22)
    k.cyl(1.72, 2.1, (0, 0, z + 4.35), gold, r2=2.12, rough=.22)
    k.torus(2.12, .17, (0, 0, z + 5.4), deep, rough=.22)


def boss_trophy(k):
    z = 1.7
    cup(k, z)
    eyes(k, .80, 1.86, z + 4.55, .78, "#5a2f10", 1.30)
    star(k, .62, .16, (0, 1.88, z + 2.75), "#fff6d6", rot=(-14, 0, 0), emit=.25)
    limbs(k, 1.95, z + 3.9, 2.1, 1.0, 1.8, "#e39a10", "#2f6fe0", .26)
    ball(k, 2.02, (0, -.05, z + 5.45), "#e23b3b", (1, 1, .62), .6)              # coach's cap
    k.box((2.6, 1.7, .22), (0, 2.35, z + 5.62), "#c22a2e", rot=(-8, 0, 0), bevel=.1)
    ball(k, .22, (0, -.05, z + 6.72), "#ffffff")
    w = k.joint("whistle", (0, 1.95, z + 3.35))
    w.cyl(.36, .42, (0, .25, 0), "#dfe6ee", rot=(0, 90, 0), rough=.2)
    w.box((.34, .85, .30), (0, .45, .22), "#dfe6ee", bevel=.06, rough=.2)
    ball(w, .14, (0, .25, .02), "#e23b3b", (1.7, 1, 1))
    for s in (-1, 1):
        k.box((.09, .09, 1.7), (s * .85, 1.72, z + 3.9), "#e23b3b", rot=(0, s * 48, 0), bevel=.02)


def toy_trophy(k):
    c = Kit("tt")
    c.root.parent, c.root.scale = k.root, (.30,) * 3
    cup(c, 0)
    for s in (-1, 1):
        c.torus(.85, .17, (s * 2.2, 0, 3.9), "#e39a10", rot=(90, 0, 0), rough=.22)
    star(c, .8, .2, (0, 1.95, 4.0), "#fff6d6", emit=.2)


def sandwich_stack(k, z):
    crust, crumb = "#c98a45", "#f3d9a4"
    k.box((5.2, 4.4, .95), (0, 0, z + .48), crust, bevel=.28)
    k.box((4.95, 4.15, .3), (0, 0, z + .92), crumb, bevel=.1)
    rng = random.Random(3)
    for i in range(30):                                          # lettuce ruffle
        a = 2 * math.pi * i / 30
        x, y = 2.75 * math.copysign(min(1, abs(1.35 * math.cos(a))), math.cos(a)), 2.35 * math.copysign(min(1, abs(1.35 * math.sin(a))), math.sin(a))
        ball(k, .46, (x, y, z + 1.22 + rng.uniform(-.1, .1)), "#6cc644" if i % 2 else "#57ad34", (1, 1, .5), .6)
    k.box((5.0, 4.2, .3), (0, 0, z + 1.25), "#6cc644", bevel=.1)
    for s in (-1, 1):
        k.cyl(1.35, .34, (s * 1.25, .85, z + 1.6), "#e8432e", sides=28)
        k.cyl(1.35, .34, (s * 1.25, -.8, z + 1.6), "#e8432e", sides=28)
    k.box((4.9, 4.2, .2), (0, 0, z + 1.88), "#ffc933", rot=(0, 0, 9), bevel=.05)
    k.box((5.0, 4.3, .35), (0, 0, z + 2.14), "#f29aa0", rot=(0, 0, -4), bevel=.12)
    k.box((4.95, 4.15, .3), (0, 0, z + 2.42), crumb, bevel=.1)
    k.box((5.2, 4.4, 1.5), (0, 0, z + 3.15), crust, bevel=.45)


def boss_sandwich(k):
    z = 1.7
    sandwich_stack(k, z)
    eyes(k, 1.0, 2.12, z + 3.75, .92, "#6b3f17", 1.32)
    limbs(k, 2.75, z + 2.3, 2.0, 1.3, 1.8, "#c98a45", "#3fa34d")
    k.cyl(.07, 1.6, (.9, -.6, z + 4.5), "#f2d7a0")
    ball(k, .42, (.9, -.6, z + 5.3), "#7fae3a", (1, 1, 1.2))
    ball(k, .16, (.9, -.22, z + 5.35), "#e8432e")


def toy_sandwich(k):
    c = Kit("ts")
    c.root.parent, c.root.scale = k.root, (.26,) * 3
    sandwich_stack(c, 0)


def giant_donut(k):
    k.torus(2.0, 1.05, (0, 0, 4.6), "#d99a56", rot=(90, 0, 0))
    k.torus(2.0, 1.0, (0, .22, 4.6), "#ff8fc0", rot=(90, 0, 0), rough=.3)
    rng = random.Random(2)
    for i in range(34):
        a, r = rng.uniform(0, 6.28), rng.uniform(1.5, 2.6)
        if abs(math.sin(a)) < .45 and r > 1.2:
            continue
        k.box((.12, .12, .42), (r * math.cos(a), 1.16 + .06 * (1 - abs(r - 2)), 4.6 + r * math.sin(a)), ("#ffffff", "#ffd23c", "#4fc3ff", "#7ee081")[i % 4],
              rot=(0, rng.uniform(0, 180), 0), bevel=.04)
    eyes(k, .95, 1.05, 5.0, .75)
    limbs(k, 2.95, 4.4, 1.9, 1.0, 2.0, "#d99a56", "#7a4ad8")


def giant_phone(k):
    k.box((3.6, .9, 6.2), (0, 0, 4.7), "#1d2540", bevel=.27)
    k.box((3.15, .1, 5.5), (0, .45, 4.7), "#8fe0ff", emit=.55, bevel=.04)
    for i in range(9):
        k.box((.7, .1, .7), (-.95 + .95 * (i % 3), .52, 4.3 - .95 * (i // 3)), ("#ff5d73", "#ffd23c", "#3ddc97", "#b48cff", "#ff9a3c")[i % 5], bevel=.03)
    eyes(k, .78, .62, 6.1, .68)
    limbs(k, 1.95, 4.9, 2.0, .9, 1.9, "#1d2540", "#ff9a3c")


def giant_clock(k):
    k.cyl(2.4, 1.3, (0, 0, 4.4), "#2fb9b0", rot=(90, 0, 0), sides=36)
    k.cyl(2.05, .1, (0, .68, 4.4), "#fffdf4", rot=(90, 0, 0), sides=36)
    for i in range(12):
        a = math.pi * i / 6
        k.box((.14, .1, .36), (1.75 * math.sin(a), .74, 4.4 + 1.75 * math.cos(a)), "#26343f", rot=(0, math.degrees(a), 0), bevel=.02)
    k.box((.16, .1, 1.0), (.36, .78, 3.65), "#26343f", rot=(0, 150, 0), bevel=.02)
    k.box((.16, .1, .8), (-.33, .78, 3.75), "#e23b3b", rot=(0, 215, 0), bevel=.02)
    for s in (-1, 1):
        ball(k, .95, (s * 1.35, 0, 6.75), "#ffc62e", (1, 1, .7), .22)
    k.box((.3, .3, .9), (0, 0, 7.1), "#26343f")
    eyes(k, .78, .82, 5.05, .66)
    limbs(k, 2.45, 4.2, 1.9, 1.1, 2.1, "#1f8f88", "#e23b3b")


def animal_legs(k, xs, ys, z, r, col, paw):
    for y, a in zip(ys, "fb"):
        for s, n in ((-1, "l"), (1, "r")):
            g = k.joint(n + a, (s * xs, y, z))
            g.box((r, r, z - .05), (0, 0, -(z - .05) / 2), col, bevel=.1)
            g.box((r * 1.15, r * 1.5, .2), (0, r * .25, -z + .1), paw, bevel=.07)


def dog(k):
    coat, light, ear = "#d59a5b", "#fff0d8", "#8a5429"
    k.box((1.3, 2.6, 1.15), (0, 0, 1.55), coat, bevel=.3)
    k.box((1.05, 1.0, .5), (0, .75, 1.15), light, bevel=.14)
    ball(k, .55, (.35, -.5, 1.85), ear, (1.0, 1.1, .7))
    h = k.joint("head", (0, 1.25, 2.15))
    h.box((1.25, 1.15, 1.15), (0, .3, .35), coat, bevel=.3)
    h.box((.75, .75, .5), (0, 1.02, .10), light, bevel=.18)
    ball(h, .18, (0, 1.42, .28), "#1b1512", rough=.25)
    h.box((.36, .3, .1), (0, 1.25, -.22), "#f27ea0", rot=(-18, 0, 0), bevel=.04)
    for s in (-1, 1):
        ball(h, .19, (s * .32, .86, .60), "#ffffff", (1, .6, 1.1), .2)
        ball(h, .11, (s * .30, .96, .59), "#15151a", (1, .6, 1.1), .2)
        e = k.joint("lear" if s < 0 else "rear", (s * .58, .25, .80), of=h)
        e.box((.24, .5, .85), (s * .10, 0, -.32), ear, bevel=.1)
    t = k.joint("tail", (0, -1.2, 1.95))
    t.box((.24, .26, .95), (0, -.12, .42), coat, bevel=.1)
    animal_legs(k, .42, (.9, -.9), 1.05, .38, coat, light)
    k.box((1.36, .24, .28), (0, 1.12, 1.92), "#2f8fe0", bevel=.06)
    ball(k, .16, (0, 1.32, 1.72), "#ffc62e", rough=.2)


def squirrel(k):
    fur, light = "#b8622d", "#ffe3bd"
    ball(k, 1.0, (0, -.1, 1.45), fur, (.85, 1.25, .92))
    ball(k, .75, (0, .45, 1.25), light, (.75, .85, .8))
    h = k.joint("head", (0, .95, 2.0))
    ball(h, .78, (0, .25, .35), fur, (.95, 1, .9))
    ball(h, .42, (0, .85, .12), light, (1.05, .8, .75))
    ball(h, .12, (0, 1.18, .22), "#2a1712", rough=.25)
    for s in (-1, 1):
        ball(h, .24, (s * .40, .78, .52), "#ffffff", (1, .6, 1.15), .2)
        ball(h, .14, (s * .38, .92, .51), "#15151a", (1, .6, 1.1), .2)
        h.cyl(.24, .55, (s * .45, .05, 1.12), fur, r2=.05, rot=(0, s * 10, 0), sides=12)
    h.box((.26, .06, .20), (0, 1.12, -.12), "#ffffff", bevel=.02)
    t = k.joint("tail", (0, -1.15, 1.35))
    for i in range(7):
        a = i / 6
        ball(t, .55 + .32 * math.sin(math.pi * min(1, .25 + a * .8)), (0, -.45 - .75 * math.sin(a * 2.6), .15 + 2.5 * a), fur if i % 2 == 0 else "#cd7437", (.8, 1, 1))
    animal_legs(k, .48, (.7, -.75), .95, .32, fur, light)


# ------------------------------------------------------------------ plain props
def first_spot(k):
    cream, blue = "#fff4dc", "#3f7fd6"
    k.cyl(1.18, .22, (0, 0, .11), blue, sides=36)
    k.cyl(.80, 1.25, (0, 0, .80), cream, r2=.66, sides=32)
    k.cyl(1.25, .30, (0, 0, 1.52), blue, sides=40)
    k.cyl(1.16, .08, (0, 0, 1.70), cream, sides=40)
    star(k, .82, .09, (0, 0, 1.76), "#ffc21f", rot=(90, 0, 0), emit=.35)
    star(k, .46, .12, (0, .78, .88), "#ffc21f", rot=(4, 0, 0), emit=.35)


def couch(k):
    c, d = "#e8705a", "#cf5744"
    k.box((11, 3.6, 1.1), (0, 0, 1.0), d, bevel=.25)
    for x in (-3.4, 0, 3.4):
        k.box((3.3, 3.2, .65), (x, .25, 1.75), c, bevel=.25)
        k.box((3.3, .95, 2.7), (x, -1.45, 3.2), c, bevel=.35)
    for x in (-5.7, 5.7):
        k.box((1.0, 3.9, 2.7), (x, 0, 1.75), d, bevel=.35)
    for x in (-5, 5):
        for y in (-1.3, 1.3):
            k.cyl(.2, .5, (x, y, .25), "#6b4427")


def cake(k):
    k.cyl(1.35, .08, (0, 0, .04), "#e9edf2", sides=32)
    k.cyl(1.12, .62, (0, 0, .39), "#fff3e0", sides=32)
    k.cyl(1.15, .24, (0, 0, .78), "#ff8fc0", sides=32)
    k.cyl(.84, .5, (0, 0, 1.12), "#fff3e0", sides=32)
    k.cyl(.87, .2, (0, 0, 1.44), "#ff8fc0", sides=32)
    for i in range(14):
        a = 2 * math.pi * i / 14
        ball(k, .12, (1.12 * math.cos(a), 1.12 * math.sin(a), .68), "#ffffff")
    for i in range(5):
        a = 2 * math.pi * i / 5
        k.cyl(.05, .45, (.5 * math.cos(a), .5 * math.sin(a), 1.72), ("#4fc3ff", "#ffd23c", "#7ee081")[i % 3])
        ball(k, .08, (.5 * math.cos(a), .5 * math.sin(a), 2.02), "#ffb43c", (1, 1, 1.5), emit=3)


def cake_left(k):
    """What's left of the cake: a low, squashed piece with crumbs."""
    k.cyl(1.55, .08, (0, 0, .04), "#e9edf2", sides=32)
    ball(k, 1.05, (0, 0, .28), "#fff3e0", (1.1, .95, .42))
    ball(k, 1.0, (.05, 0, .44), "#ff8fc0", (1.12, .95, .36))
    rng = random.Random(8)
    for i in range(16):
        a, r = rng.uniform(0, 6.28), rng.uniform(1.05, 1.5)
        ball(k, rng.uniform(.05, .12), (r * math.cos(a), r * math.sin(a), .12), ("#ff8fc0", "#fff3e0")[i % 2])


def plate(k):
    k.cyl(.6, .08, (0, 0, .04), "#ffffff", r2=.78, sides=28)


def cake_plate(k):
    plate(k)
    k.box((.55, .75, .42), (0, 0, .30), "#fff3e0", bevel=.05)
    k.box((.58, .78, .14), (0, 0, .55), "#ff8fc0", bevel=.05)


def breakfast(k):
    plate(k)
    for i in range(3):
        k.cyl(.48, .12, (0, 0, .14 + .13 * i), "#e2a65c", sides=24)
    k.box((.22, .22, .10), (0, 0, .54), "#ffe680", bevel=.03)
    k.cyl(.26, .85, (1.1, 0, .43), "#ffb43c", sides=20)


def dinner(k):
    plate(k)
    ball(k, .46, (0, 0, .22), "#f6d28a", (1, 1, .55))
    for i in range(3):
        ball(k, .17, (.2 * math.cos(2.1 * i), .2 * math.sin(2.1 * i), .46), "#a5522b")
    k.cyl(.26, .85, (1.1, 0, .43), "#ffffff", sides=20)


def mailbox(k):
    k.box((.3, .3, 3.0), (0, 0, 1.5), "#8a5a33", bevel=.04)
    k.box((1.1, 1.7, .8), (0, 0, 3.3), "#3f7fd6", bevel=.1)
    k.cyl(.55, 1.68, (0, 0, 3.68), "#3f7fd6", rot=(90, 0, 0))
    k.box((.08, .3, .9), (.62, -.2, 4.0), "#e23b3b", bevel=.02)


def start_line(k):
    for i in range(8):
        for j in range(2):
            k.box((.5, .5, .03), (.25 + .5 * j - .5, -1.75 + .5 * i, .02), "#ffffff" if (i + j) % 2 else "#20242c", bevel=0)


def sink(k):
    k.box((4.2, 1.9, 2.5), (0, -.2, 1.25), "#8ed0e0", bevel=.08)
    k.box((4.5, 2.2, .3), (0, -.2, 2.62), "#ffffff", bevel=.08)
    k.cyl(.8, .10, (0, .05, 2.79), "#dfeaf0", r2=.95, sides=28)
    k.cyl(.1, .8, (0, -.95, 3.1), "#cfd8e2", rough=.2)
    k.box((.16, .75, .16), (0, -.65, 3.5), "#cfd8e2", rough=.2)


def bible(k):
    """Open Bible, held in front: pages up."""
    for s in (-1, 1):
        k.box((.92, 1.35, .10), (s * .46, 0, .02), "#7a3327", rot=(0, -s * 14, 0), bevel=.03)
        k.box((.84, 1.24, .14), (s * .44, 0, .12), "#fffaf0", rot=(0, -s * 14, 0), bevel=.03)
        for i in range(6):
            k.box((.62, .05, .012), (s * .44, .45 - .17 * i, .205), "#a9a59c", rot=(0, -s * 14, 0), bevel=0)
    k.box((.08, .05, .5), (.05, -.72, .05), "#e23b3b", rot=(20, 0, 0), bevel=.01)


def closed_bible(k):
    k.box((1.2, 1.6, .34), (0, 0, .17), "#7a3327", bevel=.05)
    k.box((.12, .7, .02), (0, .05, .35), "#ffc62e", bevel=0)
    k.box((.5, .12, .02), (0, .2, .35), "#ffc62e", bevel=0)


def spelling_test(k):
    import sets_school as K
    k.box((1.5, .05, 1.95), (0, 0, 0), "#fffdf6", bevel=.01)
    for i in range(7):
        k.box((1.0 - .12 * (i % 3), .012, .05), (-.12, .03, .55 - .17 * i), "#9fb4cc", bevel=0)
    for t, z, s in (("42", -.72, .62), ("SPELLING", .72, .27)):
        o = K.text(t, (0, .045, z), s, "#e02b34" if t == "42" else "#26343f", extrude=.012)
        o.parent = k.root


def sun_disc(k):
    ball(k, 1.0, (0, 0, 0), "#ffe9a6", emit=6.0).data.materials[0]["no_haze"] = True


def jar(k):
    k.cyl(.55, 1.0, (0, 0, .5), "#fff0d0", sides=24)
    k.cyl(.6, .2, (0, 0, 1.08), "#e8705a", sides=24)
    ball(k, .16, (0, 0, 1.28), "#e8705a")


def table(k):
    k.cyl(1.9, .22, (0, 0, 2.75), "#ffffff", sides=36)
    k.cyl(1.94, .10, (0, 0, 2.62), "#e8705a", sides=36)
    k.cyl(.22, 2.6, (0, 0, 1.3), "#c9ced8")
    k.cyl(1.0, .14, (0, 0, .07), "#c9ced8", sides=28)


def chair(k):
    k.box((2.0, 1.9, .26), (0, 0, 1.42), "#f2b134", bevel=.06)
    for x in (-.84, .84):
        k.box((.24, .24, 1.3), (x, .76, .65), "#d98f1c")
        k.box((.26, .24, 3.9), (x, -.82, 1.95), "#d98f1c")
    for z in (2.5, 3.5):
        k.box((1.7, .16, .55), (0, -.82, z), "#f2b134", bevel=.05)


def lunch_tray(k):
    k.box((1.9, 1.35, .12), (0, 0, .06), "#4fc3ff", bevel=.05)
    k.box((.7, .6, .3), (-.45, 0, .26), "#e2a65c", bevel=.08)
    ball(k, .24, (.45, .25, .32), "#e23b3b")
    k.box((.4, .4, .55), (.45, -.3, .38), "#ffffff", bevel=.03)


def couch_tv(k):
    k.box((6, .5, 3.6), (0, 0, 3.6), "#1d2130", bevel=.1)
    k.box((5.5, .06, 3.1), (0, .27, 3.6), "#58c7ff", emit=1.2, bevel=0)


PUPPETS = dict(boss_controller=boss_controller, boss_trophy=boss_trophy, boss_sandwich=boss_sandwich, giant_donut=giant_donut,
               giant_phone=giant_phone, giant_clock=giant_clock, dog=dog, squirrel=squirrel)
PLAIN = dict(first_spot=first_spot, couch=couch, cake=cake, cake_left=cake_left, cake_plate=cake_plate, breakfast=breakfast, dinner=dinner,
             mailbox=mailbox, start_line=start_line, sink=sink, bible=bible, closed_bible=closed_bible, spelling_test=spelling_test,
             sun_disc=sun_disc, jar=jar, table=table, chair=chair, lunch_tray=lunch_tray, toy_controller=toy_controller,
             toy_trophy=toy_trophy, toy_sandwich=toy_sandwich, toy_controller_h=toy_controller, cake_plate_h=cake_plate, plate=plate, ball_hip=lambda k: proplib.soccer_ball(k), couch_tv=couch_tv)


# ------------------------------------------------------------------ hooks into the engine
def _key_all(ob, f):
    for c in ("location", "rotation_euler", "scale"):
        ob.keyframe_insert(c, frame=f)


def _vis(objs, vis, fps):
    for o in objs:
        o.hide_render = not vis[0][1]
        o.keyframe_insert("hide_render", frame=0)
        for t, v in vis:
            o.hide_render = not v
            o.keyframe_insert("hide_render", frame=int(round(t * fps)) + 1)


def puppet(p, fps):
    if p["prop"] in PUPPETS:
        k = Puppet(p["prop"])
        PUPPETS[p["prop"]](k)
        joints = k.j
        root = k.root
    else:
        root, joints = proplib.build(p["prop"]), {}
    for o in [root] + [j.root for j in joints.values()]:
        o.rotation_mode = "XYZ"
    last = {}
    for i, fr in enumerate(p["fr"]):
        f = i + 1
        q = fr["r"]
        if last.get("r") != q:
            if i and last.get("rf") != f - 1:
                root.keyframe_insert("location", frame=f - 1), root.keyframe_insert("rotation_euler", frame=f - 1), root.keyframe_insert("scale", frame=f - 1)
            root.location, root.scale = q[:3], q[6:9]
            root.rotation_euler = tuple(math.radians(a) for a in q[3:6])
            _key_all(root, f)
            last["r"], last["rf"] = q, f
        for n, v in fr["j"].items():
            j = joints.get(n)
            if j is None or last.get(n) == v:
                continue
            if i and last.get(n + "f") != f - 1:
                _key_all(j.root, f - 1)
            j.root.rotation_euler = tuple(math.radians(a) for a in v[:3])
            j.root.location = tuple(a + b for a, b in zip(j.home, v[3:6]))
            j.root.scale = (v[6],) * 3
            _key_all(j.root, f)
            last[n], last[n + "f"] = v, f
    if p.get("vis"):
        _vis(S._all_children(root), p["vis"], fps)
    return root


def light(p, fps):
    from mathutils import Vector
    L = bpy.data.lights.new("story_light", p["type"])
    L.color = S.hexcol(p["color"])[:3]
    if p["type"] == "SUN":
        L.angle = math.radians(p.get("angle", 3))
    else:
        L.shadow_soft_size = p.get("radius", 1.0)
    if p["type"] == "SPOT":
        L.spot_size, L.spot_blend = math.radians(p.get("spread", 40)), .7
    ob = S._link(bpy.data.objects.new("story_light", L))
    ob.location = p["pos"]
    ob.rotation_euler = (Vector(p["aim"]) - Vector(p["pos"])).to_track_quat("-Z", "Y").to_euler()
    for t, e in p["keys"]:
        L.energy = e
        L.keyframe_insert("energy", frame=t * fps + 1)


def install():
    import propinfo_first_spot as I
    I.register()
    proplib.BUILDERS.update(PLAIN)
    old_prop, old_fx = S.prop, S.build_effects

    def prop(p, fps=24):
        if p.get("kind") == "puppet":
            return puppet(p, fps)
        if p.get("kind") == "light":
            return light(p, fps)
        return old_prop(p, fps)

    def build_effects(data):
        for e in data.get("effects", []):
            if e["kind"] == "resize":                             # people bigger or smaller than life, around their own feet
                r = bpy.data.objects[e["actor"] + "_root"]
                h = S._link(bpy.data.objects.new(e["actor"] + "_size", None))
                r.parent = h
                for i, (fr, s) in enumerate(zip(data["frames"], e["sizes"])):
                    x, y, _ = fr["actors"][e["actor"]]["loc"]
                    h.scale = (s,) * 3
                    h.location = ((1 - s) * x, (1 - s) * y, (1 - s) * e["floor"])
                    h.keyframe_insert("scale", frame=i + 1), h.keyframe_insert("location", frame=i + 1)
        old_fx(data)

    S.prop, S.build_effects = prop, build_effects
