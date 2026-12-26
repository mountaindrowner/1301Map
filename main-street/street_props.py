"""Props for The Empty Chair. The set registers the shapes with the engine; the clip's story.py registers the sizes."""
SIZES = {
    "empty_chair": dict(size=(2.1, 2.1, 4.4)),
    "chair_max": dict(size=(2.1, 2.1, 4.4)),
    "chair_you": dict(size=(2.1, 2.1, 4.4)),
    "backpack": dict(size=(1.5, 1.0, 1.9)),
    "sandwich": dict(size=(1.0, 1.0, 0.6), hand=True, grip=(0.0, 0.5, -1.35), hold_rot=(-90, 0, 0)),
    "ranch": dict(size=(0.9, 0.9, 2.1), hand=True, grip=(0.0, 0.5, -1.2), hold_rot=(-90, 0, 0)),
    "glow": dict(size=(9.0, 0.1, 9.0)),
    "fries": dict(size=(1.7, 1.7, 1.2)),
    "one_fry": dict(size=(0.16, 0.16, 0.9), hand=True, grip=(0.0, 0.4, -1.4), hold_rot=(-90, 0, 0)),
    "bun": dict(size=(0.8, 0.8, 0.5)),
    "shades": dict(size=(1.2, 0.3, 0.4), hand=True, grip=(0.0, 0.1, -1.7)),
    "ladle": dict(size=(0.9, 0.9, 3.3), hand=True, grip=(0.0, -0.5, -1.55)),
}


def register_sizes():
    import propinfo
    propinfo.PROPS.update(SIZES)
    propinfo.HAND.update(k for k, v in SIZES.items() if v.get("hand"))


def _chair(k, name=None):
    wood, seat = "#c8372f", "#e9574a"
    k.box((2.1, 2.0, .26), (0, 0, 1.42), seat, bevel=.06)
    for x in (-.88, .88):
        k.box((.26, .26, 1.3), (x, .82, .65), wood)
        k.box((.28, .26, 4.5), (x, -.88, 2.25), wood)
        k.sphere(.2, (x, -.88, 4.55), "#f2b134")
    for z, h in ((2.2, .3), (3.45, 1.5)):
        k.box((1.7, .18, h), (0, -.88, z), wood)
    if name:
        import math
        import sets_school as K
        k.box((1.62, .06, .95), (0, -.74, 3.5), "#fffaf0", bevel=.02)
        t = K.text(name, (0, -.70, 3.48), .72, "#1f2a44", extrude=.012)
        t.parent = k.root


def ladle(k):
    """Big soup ladle, bowl up, front +y."""
    steel = "#c9d2dc"
    k.cyl(.09, 2.7, (0, 0, 1.35), steel, rough=.25)
    k.cyl(.14, .8, (0, 0, .5), "#2b2f36", rough=.5)
    k.torus(.16, .05, (0, 0, -.05), steel, rot=(90, 0, 0), rough=.25)
    k.sphere(.52, (0, .3, 2.85), steel, scale=(1, .72, 1), rough=.22)
    k.cyl(.44, .04, (0, .66, 2.85), "#7f8a96", rot=(90, 0, 0), rough=.35)


def backpack(k):
    k.box((1.4, .75, 1.6), (0, 0, .85), "#2f6fd6", bevel=.22)
    k.box((1.05, .3, .75), (0, .48, .55), "#2459b0", bevel=.12)
    k.box((1.1, .1, .08), (0, .40, 1.18), "#f7c948")
    k.box((.12, .14, .2), (.42, .46, 1.1), "#f7c948")
    k.torus(.2, .06, (0, -.1, 1.72), "#1c3f7c", rot=(90, 0, 0))
    for x in (-.4, .4):
        k.box((.22, .12, 1.3), (x, -.42, .85), "#1c3f7c")


def sandwich(k):
    """A sad, thin, slightly bitten sandwich."""
    k.box((.95, .8, .16), (0, 0, .10), "#e8c48a", bevel=.05)
    k.box((.9, .78, .05), (.02, .02, .20), "#f2a0a0", rot=(0, 4, 0))
    k.box((1.02, .5, .03), (.03, .2, .235), "#8fae55", rot=(8, 0, 0))
    k.box((.92, .78, .16), (-.02, 0, .34), "#dfb574", rot=(3, -5, 4), bevel=.05)


def ranch(k):
    k.cyl(.36, 1.25, (0, 0, .64), "#fbfaf2", rough=.3)
    k.cyl(.36, .35, (0, 0, 1.43), "#fbfaf2", r2=.15, rough=.3)
    k.cyl(.17, .3, (0, 0, 1.72), "#2f9c4a", rough=.4)
    k.cyl(.375, .62, (0, 0, .68), "#2f9c4a", rough=.5)
    import sets_school as K
    t = K.text("RANCH", (0, .40, .68), .23, "#ffffff", extrude=.012)
    t.parent = k.root


def glow(k):
    """Gold sunburst to stand behind someone (faces +y)."""
    import math
    import bpy
    import sets as S
    for r0, r1, n, w, col, e, y in ((1.2, 4.6, 12, .16, "#ffd75a", 2.2, 0), (1.0, 3.6, 12, .10, "#fff3c0", 3.0, -.05)):
        v, f = [], []
        for i in range(n):
            a = 2 * math.pi * (i + (.5 if y else 0)) / n
            o = len(v)
            v += [(r0 * math.sin(a - w / 2), y, r0 * math.cos(a - w / 2)), (r1 * math.sin(a - w), y, r1 * math.cos(a - w)),
                  (r1 * math.sin(a + w), y, r1 * math.cos(a + w)), (r0 * math.sin(a + w / 2), y, r0 * math.cos(a + w / 2))]
            f.append((o, o + 1, o + 2, o + 3))
        me = bpy.data.meshes.new("glow")
        me.from_pydata(v, [], f)
        me.materials.append(S.emit_mat("glow", col, e))
        ob = S._link(bpy.data.objects.new("glow", me))
        ob.parent = k.root
    k.torus(1.55, .12, (0, 0, 0), "#ffd75a", rot=(90, 0, 0), emit=2.5)
    L = bpy.data.lights.new("glow", "POINT")
    L.energy, L.color, L.shadow_soft_size = 700, (1.0, .78, .3), 1.0
    o = S._link(bpy.data.objects.new("glow_light", L))
    o.parent, o.location = k.root, (0, 2.5, 3.0)


def fries(k):
    import random
    rng = random.Random(4)
    k.cyl(.62, .07, (0, 0, .04), "#5aa9c9", r2=.85)
    k.cyl(.56, .07, (0, 0, .09), "#fdfdfb", r2=.75)
    k.box((.85, .5, .7), (0, 0, .46), "#d9483b", bevel=.05)
    for i in range(16):
        k.box((.1, .1, .75), (-.34 + .045 * i, rng.uniform(-.16, .16), .88 + rng.uniform(0, .2)), "#f7c948",
              rot=(rng.uniform(-9, 9), rng.uniform(-11, 11), 0), bevel=.02)


def one_fry(k):
    k.box((.15, .15, .9), (0, 0, .45), "#f7c948", bevel=.02)


def bun(k):
    k.sphere(.42, (0, 0, .25), "#e0a04a", scale=(1, 1, .7))


def shades(k):
    for s in (-1, 1):
        k.box((.48, .08, .32), (s * .29, 0, .2), "#0e0f14", bevel=.05)
    k.box((.16, .06, .07), (0, 0, .28), "#0e0f14")


def register_shapes():
    import os
    import sys
    import proplib
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(proplib.__file__)), "..", "core"))
    register_sizes()
    proplib.BUILDERS.update(ladle=ladle, backpack=backpack, sandwich=sandwich, ranch=ranch, glow=glow, fries=fries,
                            one_fry=one_fry, bun=bun, shades=shades)
    proplib.BUILDERS.update(empty_chair=_chair, chair_max=lambda k: _chair(k, "MAX"), chair_you=lambda k: _chair(k, "YOU"))


# "One night": deep blue sky, moonlight, warm bulbs. Use as a beat's "look" on the main_street set.
LATE = dict(late=True, exposure=0.0, sat=1.1, haze=dict(color="#26356e", start=55.0, scale=170.0, max=0.6),
            sun=dict(energy=0.9, elev=48.0, az=35.0, color="#a9bcff", angle=3.0), ambient=dict(color="#4f66c4", strength=0.6),
            sky=[(0.0, "#3d56a8"), (0.08, "#2b3f8c"), (0.3, "#1b2a66"), (0.6, "#111b47"), (1.0, "#0a1130")],
            clouds=[(0.5, "#2c3f86"), (0.75, "#4359a6")])

TOWN = ["grandma", "dex", "rosa", "kai", "mom", "milo", "nora", "theo", "zoe", "teacher", "ivy", "pizza_guy", "mia",
        "remy", "tess", "red", "doctor", "fogg"]


def diners(S, n=16, skip=()):
    """Seat n townspeople at the table, nearest the empty chair first. seat k: row k//2, side x + (even) / - (odd)."""
    import act
    import sit
    out = {}
    for k in range(n):
        if k in skip:
            continue
        s = 1 if k % 2 == 0 else -1
        y = 4.4 + 4.0 * (k // 2)
        a = S.actor("diner%d" % k, avatar=TOWN[k % len(TOWN)], x=s * 3.7, y=y, yaw=90 * s)
        sit.sit(a, -3.0, seat=dict(h=1.55, x=s * 3.9, y=y, yaw=90 * s, box=False), face="happy")
        act.pose(a, -1.5, {"arms.swing": (42 + 7 * (k % 3), 36 + 9 * (k % 2)), "arms.raise": (5, 5), "arms.twist": (8, 8)})
        out[k] = a
    return out
