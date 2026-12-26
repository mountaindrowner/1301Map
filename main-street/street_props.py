"""Props for The Empty Chair. The set registers the shapes with the engine; the clip's story.py registers the sizes."""
SIZES = {
    "empty_chair": dict(size=(2.1, 2.1, 4.4)),
    "chair_max": dict(size=(2.1, 2.1, 4.4)),
    "chair_you": dict(size=(2.1, 2.1, 4.4)),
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


def register_shapes():
    import os
    import sys
    import proplib
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(proplib.__file__)), "..", "core"))
    register_sizes()
    proplib.BUILDERS["ladle"] = ladle
    proplib.BUILDERS.update(empty_chair=_chair, chair_max=lambda k: _chair(k, "MAX"), chair_you=lambda k: _chair(k, "YOU"))


# "One night": deep blue sky, moonlight, warm bulbs. Use as a beat's "look" on the main_street set.
LATE = dict(late=True, exposure=0.0, sat=1.1, haze=dict(color="#26356e", start=55.0, scale=170.0, max=0.6),
            sun=dict(energy=0.9, elev=48.0, az=35.0, color="#a9bcff", angle=3.0), ambient=dict(color="#4f66c4", strength=0.6),
            sky=[(0.0, "#3d56a8"), (0.08, "#2b3f8c"), (0.3, "#1b2a66"), (0.6, "#111b47"), (1.0, "#0a1130")],
            clouds=[(0.5, "#2c3f86"), (0.75, "#4359a6")])

TOWN = ["grandma", "dex", "rosa", "kai", "mom", "gary", "nora", "theo", "zoe", "dad", "ivy", "milo", "skye", "remy", "tess",
        "red", "lily", "doctor", "fogg", "teacher"]


def diners(S, n=16, skip=()):
    """Seat n townspeople at the table, nearest the empty chair first. seat k: row k//2, side x + (even) / - (odd)."""
    import sit
    out = {}
    for k in range(n):
        if k in skip:
            continue
        s = 1 if k % 2 == 0 else -1
        y = 4.4 + 4.0 * (k // 2)
        a = S.actor("diner%d" % k, avatar=TOWN[k % len(TOWN)], x=s * 3.7, y=y, yaw=90 * s)
        sit.sit(a, -3.0, seat=dict(h=1.55, x=s * 3.9, y=y, yaw=90 * s, box=False), face="happy")
        out[k] = a
    return out
