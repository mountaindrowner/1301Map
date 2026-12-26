"""THE EMPTY CHAIR: every shot, timed to the narration (word numbers in timings.json). See main-street/ for the set."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(HERE)
ENG = os.environ.get("TSE", os.path.join(REPO, "town-story-engine"))
sys.path[:0] = [os.path.join(ENG, "bounce", d) for d in ("core", "moves", "camera", "tools")] + [os.path.join(REPO, "main-street")]
import anim  # noqa: E402
import act as A  # noqa: E402
import shots as C  # noqa: E402
import sit as SI  # noqa: E402
import use as U  # noqa: E402
import walk as W  # noqa: E402
import propinfo  # noqa: E402
import street_props as P  # noqa: E402

P.register_sizes()
FPS = 24
TM = json.load(open(os.path.join(HERE, "timings.json")))
w = [t[0] for t in TM["times"]]
STARTS = [0.0] + [w[i] for i in (11, 25, 37, 47, 63, 73, 89, 92, 97, 112, 116, 129)] + [TM["duration"]]
NAMES = "table touch backpack ladle important curb sneak mine howlong dude sat you card".split()
SEGMENTS = [(n, a, b, "main_street", None) for n, a, b in zip(NAMES, STARTS, STARTS[1:])]


def frames_of(t0, t1):
    return int(round(t0 * FPS)), int(round(t1 * FPS))


# ------------------------------------------------------------------ helpers (all times are story times, in seconds)
class Seg:
    def __init__(self, i):
        f0, f1 = frames_of(STARTS[i], STARTS[i + 1])
        self.T0 = f0 / FPS
        self.S = anim.Scene("chair_%02d" % i, duration=(f1 - f0) / FPS, set_name="main_street")
        self.end = f1 / FPS

    def t(self, v):
        return v - self.T0 if v - self.T0 > .03 else 0.0          # a part opens exactly on its first frame

    def actor(self, name, av, x, y, yaw=0.0, show=None, hide=None):
        a = self.S.actor(name, avatar=av, x=x, y=y, yaw=yaw)
        if show is not None or hide is not None:
            a.visible = [(0.0, show is None or show <= self.T0 + .01)]
            if show is not None and show > self.T0 + .01:
                a.visible.append((self.t(show), True))
            if hide is not None:
                a.visible.append((self.t(hide), False))
        return a

    def prop(self, name, x, y, z=0.0, yaw=0.0, path=None, show=None, hide=None, scale=1.0):
        d = dict(kind="lib", prop=name, name=name, pos=(x, y, z), yaw=yaw, scale=scale,
                 size=tuple(v * scale for v in propinfo.size(name)))
        if path:
            d["path"] = [(self.t(k[0]),) + tuple(k[1:]) for k in path]
        if show is not None or hide is not None:
            d["vis"] = [[0.0, show is None]] + ([[self.t(show), True]] if show is not None else [])
            if hide is not None:
                d["vis"].append([self.t(hide), False])
        self.S.props.append(d)
        return d

    def shot(self, t, on=(), to=None, move=None, ease="smooth", drift=None, **kw):
        """Cut to a camera at story time t; `move` = values to glide to by time `to`; drift = per-second rates."""
        t = self.t(t)
        c = self.S.cut(t, **kw)
        c.info = dict(subjects=list(on))
        if move:
            c.key(t, **{k: kw[k] for k in move})
            c.key(self.t(to), ease=ease, **move)
        c.layer(anim.drift(t if to is None else self.t(to), **(drift or dict(dist=-0.45))))
        return c

    def sfx(self, t, name, gain=0.6, dur=None):
        self.S.effect(self.t(t), "sfx", name=name, gain=gain, dur=dur)

    def fx(self, t, kind, **kw):
        self.S.effect(self.t(t), kind, **kw)

    def alive(self, *actors):
        for a in actors:
            U.alive_layer(a, 0.0, self.S.duration)


def seat(a, x=0.0, y=-0.05, yaw=0.0, h=1.55, face=None, t=-3.0):
    return SI.sit(a, t, seat=dict(h=h, x=x, y=y, yaw=yaw, box=False), face=face)


def laugh(a, t0, t1, k=0, amp=1.0):
    ph, hz = k * 1.7, 4.2 + 0.5 * (k % 3)

    @a.layer
    def fn(actor, t):
        if not t0 <= t <= t1:
            return {}
        s = math.sin(2 * math.pi * hz * t + ph)
        return {"torso.pitch": -4 * amp + 3.5 * amp * s, "head.nod": -7 * amp + 6 * amp * s, "head.tilt": 7 * math.sin(2.1 * t + ph)}


def cheer(a, t0, t1, k=0, spread=-45):
    a.face(t0, "joy")
    A.pose(a, t0, {"arms.swing": (168, 168), "arms.raise": (spread, spread), "head.nod": -8})
    ph = k * 2.1

    @a.layer
    def fn(actor, t):
        if not t0 <= t <= t1:
            return {}
        s = math.sin(2 * math.pi * 3.1 * (t - t0) + ph)
        return {"larm.raise": 6 * s, "rarm.raise": -6 * s, "root.z": 0.22 * abs(s), "head.tilt": 7 * s}


# ------------------------------------------------------------------ the story
def table(g):                                                     # 1: one empty chair at the table
    S = g.S
    g.prop("empty_chair", 0, 0)
    for k, a in P.diners(S, 36).items():
        laugh(a, 0, 9, k)
        if k % 3 == 0:
            U.eat(a, 0.1 + 0.07 * k % 0.5, 3.0)
    for (x0, y0, x1, y1, t0) in ((3.2, 40, -3.2, 35, 0.0), (-3.2, 27, 3.2, 22, 0.35), (3.2, 15, -3.2, 12, 0.8)):
        n = 8                                                     # dinner rolls flying across the table
        g.prop("bun", x0, y0, 4.6, path=[(t0 + .08 * j, x0 + (x1 - x0) * j / n, y0 + (y1 - y0) * j / n, 40 * j,
                                          4.6 + 10 * (j / n) * (1 - j / n), 60 * j) for j in range(n + 1)], hide=t0 + .66)
    g.shot(0, to=1.95, ty=52, tz=3.6, dist=14, el=17, az=6, fov=70, ease="out",
           move=dict(ty=.6, dist=8.6, el=9, az=0, tz=4.5), drift=dict(dist=-0.8))
    g.sfx(0.05, "whoosh", .5), g.sfx(w[6], "ding", .45)


def touch(g):                                                     # 2: nobody's allowed to touch that chair
    S = g.S
    b, c = w[18] - .04, w[23] - .02
    g.prop("empty_chair", 0, 0)
    D = P.diners(S, 26)
    for k, a in D.items():
        if k % 2 == 1 and k < 11:                                  # out of the way of the camera in the first shot
            a.visible = [(0.0, False), (g.t(c), True)]
        laugh(a, 0, g.t(c), k, 1.3)
        a.face(0, "joy" if k % 2 else "happy")
        s = 1 if k % 2 == 0 else -1
        if k in (2, 4, 6, 8):                                     # passing the plate
            tt = g.t(w[14] + (8 - k) / 2 * .30)
            A.pose(a, tt - .2, {"arms.swing": (78, 78), "arms.raise": (-4, -4)})
            A.pose(a, tt + .35, {"arms.swing": (36, 36), "arms.raise": (5, 5)})
        t = g.t(c)                                                # everybody freezes and stares
        a.face(t, "blank")
        A.pose(a, t, {"head.turn": 74 * s, "torso.twist": 14 * s, "arms.swing": (30, 30), "arms.raise": (5, 5)})
    y = lambda k: 4.4 + 2.0 * k
    g.prop("fries", 2.35, y(10), 4.05, path=[(w[14] - .3, 2.35, y(10), 0, 3.3), (w[14], 2.35, y(8), 0, 3.6), (w[14] + .3, 2.35, y(6), 0, 3.4),
                                          (w[14] + .6, 2.35, y(4), 0, 3.6), (w[14] + .9, 2.35, y(2), 0, 3.4)], hide=b)
    g.shot(STARTS[1], on=[D[4], D[6]], tx=3.3, ty=12.6, tz=3.7, dist=11.5, az=66, el=17, fov=60, drift=dict(dist=-.9, az=-3))
    m = g.actor("reach", "lily", 3.0, .3, 62, show=b)
    A.pose(m, g.t(b) - .3, {"rarm.swing": 20}, face="smug")
    m.move(g.t(b), c - b, {"rarm.swing": 84, "rarm.twist": 14, "torso.pitch": 12}, ease="smooth")
    g.shot(b, on=[m], tx=1.5, ty=0, tz=3.5, dist=8.6, az=26, el=14, fov=50, drift=dict(dist=-1.2))
    g.shot(c, tx=0, ty=12, tz=3.5, dist=10.8, az=180, el=11, fov=60, drift=dict(dist=-1.0))
    g.sfx(w[12], "plate", .3), g.sfx(w[15], "plate", .3), g.sfx(c, "ui_scratch", .75)
    g.alive(m)


def backpack(g):                                                  # 3: Kevin's backpack
    b, c = w[32] - .06, w[35] - .03
    g.prop("empty_chair", 0, 0)
    land, gone = w[29] + .02, b + .22
    g.prop("backpack", 1.5, .7, 3.3, yaw=0, path=[(STARTS[2], 1.5, 1.0, -20, 1.7), (w[26], 1.2, .9, -10, 2.7), (w[28], .5, .5, 0, 2.6), (land, 0, .1, 0, 1.56)],
           hide=gone)
    k = g.actor("kevin", "jax", 2.75, .15, 48)
    A.pose(k, -.5, {"arms.swing": (62, 62), "arms.twist": (8, 8)}, face="happy")
    A.pose(k, g.t(w[26]) - .1, {"arms.swing": (94, 94), "torso.pitch": -5})
    A.pose(k, g.t(land) - .12, {"arms.swing": (56, 56), "torso.pitch": 16, "head.nod": 6})
    A.pose(k, g.t(land) + .28, "hips", face="smug")
    g.shot(STARTS[2], on=[k], tx=1.5, ty=0, tz=3.3, dist=8.6, az=52, el=17, fov=50, drift=dict(dist=-.7))
    g.sfx(land, "cloth", .7), g.sfx(land, "hit_soft", .35)
    g.shot(b, tx=0, ty=-.2, tz=2.5, dist=6.8, az=58, el=20, fov=50, drift=dict(dist=-.5))
    for q in range(3):
        g.fx(gone + .03 * q, "dust", pos=(0, .1, 1.3 + .5 * q), n=7, spread=1.3, size=.42, dur=.5)
    g.sfx(gone, "ui_pop", .8), g.sfx(gone, "whoosh", .3)
    A.pose(k, g.t(c) - .3, {"arms.swing": (0, 0), "arms.raise": (3, 3), "torso.roll": 0, "torso.pitch": 0, "head.tilt": 0, "head.nod": 0}, face="blank")
    k.key(g.t(c) - .05, {"root.yaw": 48}), k.key(g.t(c) - .01, {"root.yaw": 2})
    g.shot(c, on=[k], tx=2.75, ty=.1, tz=4.2, dist=6.2, az=0, el=2, fov=44, drift=dict(dist=-1.1))
    g.sfx(c + .3, "ui_question", .3)


FENCE = (-10.0, -18.6, 3.3)


def ladle(g):                                                     # 4: the pastor never misses
    b, c = w[44] - .06, w[46] - .03
    rel, hit = w[45] + .05, w[46] + .17
    g.prop("empty_chair", 0, 0)
    p = g.actor("pastor", "pastor", -3.1, -1.0, 0)
    p.face(0, "pastor_neutral")
    A.pose(p, -1, {"rarm.swing": 30, "rarm.raise": 4})
    A.pose(p, g.t(w[43]) - .12, {"rarm.swing": 98, "rarm.raise": 6})
    p.held = [["ladle", 0.0, round(g.t(rel), 3)]]
    g.shot(STARTS[3], on=[p], to=w[43] + .1, tx=-3.3, ty=-1, tz=1.0, dist=4.3, az=6, el=9, fov=64,
           move=dict(tx=-2.5, tz=5.1, dist=7.4, el=1), drift=dict(dist=-1.2))
    g.fx(w[43] + .12, "sparkle", pos=(-3.3, .2, 6.5), n=1, size=1.0), g.sfx(w[43] + .1, "metal", .4)
    A.pose(p, g.t(b) + .02, {"rarm.swing": 62, "torso.pitch": 5})
    A.pose(p, g.t(rel) - .05, {"rarm.swing": 188, "torso.pitch": -5})    # over the shoulder, without looking
    g.shot(b, on=[p], tx=-3.5, ty=-1, tz=5.0, dist=11, az=6, el=8, fov=50, drift=dict(dist=-.6))
    fx, fy, fz = FENCE
    n, x0, y0, z0 = 6, -1.7, -2.2, 8.4
    keys = [(rel + (hit - rel) * j / n, x0 + (fx - x0) * j / n, y0 + (fy + .5 - y0) * j / n, 25,
             z0 + (fz - .6 - z0) * j / n + 5 * (j / n) * (1 - j / n), -200 * j) for j in range(n + 1)]
    keys += [(hit + .14, fx + .8, fy + 2.0, 60, 3.6, -1290), (hit + .34, fx + 1.4, fy + 3.2, 80, .3, -1440), (hit + 1.0, fx + 1.5, fy + 3.4, 80, .3, -1440)]
    g.prop("ladle", x0, y0, z0, path=keys, show=rel)
    can = [(hit, fx, fy, 0, fz, 0)] + [(hit + .09 * j, fx - .28 * j, fy - .5 * j, 70 * j, fz + .95 * j - .13 * j * j, -150 * j) for j in range(1, 9)]
    g.prop("soda", fx, fy, fz, path=can, scale=1.25)
    g.shot(c, tx=fx, ty=fy, tz=4.4, dist=8.4, az=14, el=5, fov=50, drift=dict(dist=-1.2))
    g.fx(hit, "impact", pos=(fx, fy + .5, fz + .5), radius=1.4, frames=3)
    g.sfx(rel, "whoosh", .7), g.sfx(hit, "metal_heavy", .9), g.sfx(hit + .5, "metal", .3)
    g.alive(p)


def important(g):                                                 # 5: a king, a celebrity, the ranch guy
    k1, k2, k3 = w[54] - .04, w[56] - .04, w[58] - .04
    g.prop("empty_chair", 0, 0)
    m = g.actor("max", "ben", -9.2, 6.0, 36, hide=k1)
    A.pose(m, -.5, {"arms.swing": (0, 0)}, face="sus")
    A.pose(m, .12, {"arms.raise": (36, 36), "arms.swing": (24, 24), "arms.twist": (-24, -24), "head.tilt": 12})
    A.look(m, g.t(w[52]), turn=-22, nod=-8)
    D = P.diners(g.S, 8)
    for k, a in D.items():
        laugh(a, 0, 9, k)
        a.visible = [(0.0, True), (g.t(k1), False)]
    g.shot(STARTS[4], on=[m], tx=-9.0, ty=5.8, tz=3.9, dist=8.6, az=20, el=5, fov=50, drift=dict(dist=-.8))
    cam = dict(tx=0, ty=0, tz=4.25, dist=8.4, el=4, fov=48)
    king = g.actor("king", "king", 0, 1.2, 0, show=k1, hide=k2)
    seat(king, face="smug"), A.pose(king, -1, {"arms.swing": (38, 38), "arms.raise": (30, 30), "head.nod": -9})
    A.pose(king, g.t(w[55]) + .05, {"rarm.swing": 150, "rarm.raise": -30, "head.nod": -13})
    g.shot(k1, on=[king], az=-5, drift=dict(dist=-1.0), **cam)
    g.fx(w[55], "sparkle", pos=(.5, .6, 6.1), n=2, area=.6, size=.7), g.sfx(w[55], "ding", .5)
    ce = g.actor("celeb", "celeb", 0, 1.2, 0, show=k2, hide=k3)
    seat(ce, face="grin"), A.pose(ce, -1, {"arms.swing": (20, 20), "arms.raise": (30, 30)})
    A.pose(ce, g.t(k2) + .1, "flex_r")
    A.pose(ce, g.t(k2) + .52, "flex_l")
    g.shot(k2, on=[ce], az=7, drift=dict(dist=-1.0), **cam)
    for q in (.16, .42, .66):
        g.fx(k2 + q, "flash", color="#ffffff", half=1.4, peak=.38, frames=5), g.sfx(k2 + q, "ui_toggle", .7)
    r = g.actor("ranchguy", "dad", 0, 1.2, 0, show=k3)
    seat(r, face="happy"), A.pose(r, -1, {"arms.swing": (30, 88), "arms.raise": (12, 12)})
    r.held = [["ranch", 0.0, 9.0]]
    A.pose(r, g.t(w[62]) - .16, {"rarm.swing": 112, "rarm.raise": 2, "head.nod": -6}, face="joy")
    on = w[62] - .06
    g.prop("glow", 0, -1.9, 4.6, path=[(on, 0, -1.9, 0, 4.6, 0, .25), (on + .16, 0, -1.9, 0, 4.6, 0, 1.12), (on + .28, 0, -1.9, 0, 4.6, 0, 1.0),
                                       (on + .9, 0, -1.9, 0, 4.6, 0, 1.08)], show=on)
    g.shot(k3, on=[r], az=0, drift=dict(dist=-1.1), **dict(cam, tz=4.6, dist=10.0, el=7))
    g.fx(on, "sparkle", pos=(0, .4, 6.4), n=7, area=2.0, size=.8), g.sfx(on, "sparkle", .8)
    g.alive(m)


CURB = (-14.55, 20.0)


def curb(g):                                                      # 6: I eat on the curb
    b, c = w[66] - .05, w[68] - .05
    g.prop("empty_chair", 0, 0)
    x, y = CURB
    m = g.actor("max", "ben", x, y + 1.2, 14)
    seat(m, x, y, 14, h=.5, face="neutral")
    m.held = [["sandwich", 0.0, 9.0]]
    A.pose(m, -1, {"rarm.swing": 62, "rarm.raise": -2, "larm.swing": 18, "larm.raise": 24, "head.nod": 2})
    for j, tt in enumerate((w[63], w[63] + .17, w[63] + .34, w[64] + .05, w[65])):    # shakes his head
        m.move(g.t(tt), .13, {"head.turn": (24, -24, 20, -14, 0)[j]}, ease="smooth")
    D = P.diners(g.S, 22)
    for k, a in D.items():
        laugh(a, 0, 9, k, 1.2)
    g.shot(STARTS[5], on=[m], tx=x, ty=y, tz=2.9, dist=7.0, az=24, el=3, fov=46, drift=dict(dist=-.5))
    A.pose(m, g.t(w[66]) - .02, {"larm.swing": 150, "larm.raise": -22, "head.tilt": -8}, face="worriedsoft")
    A.pose(m, g.t(w[67]) + .32, {"larm.swing": 18, "larm.raise": 24, "head.tilt": 0, "head.nod": 8}, face="sadsoft")
    g.shot(b, on=[m], tx=x + .2, ty=y, tz=2.4, dist=8.4, az=6, el=7, fov=46)
    A.pose(m, g.t(w[69]), {"rarm.swing": 120, "rarm.raise": -12, "rarm.twist": 22, "head.nod": 8})
    A.pose(m, g.t(w[72]) + .15, {"rarm.swing": 58, "rarm.raise": -2, "rarm.twist": 0, "head.nod": 10})
    g.shot(c, on=[m], tx=x + 2.3, ty=y - 1.0, tz=2.9, dist=12, az=30, el=9, fov=54, drift=dict(dist=1.5))
    g.sfx(w[72] + .25, "sad", .4)
    g.alive(m)


def late(g):
    g.S.look = P.LATE


def sneak(g):                                                     # 7: a name on it
    late(g)
    b = w[81] - .1
    g.prop("chair_max", 0, 0)
    m = g.actor("max", "ben", -17.0, 7.4, -72)
    m.face(0, "sus")
    W.walk(m, 0.0, -8.6, 4.7, scene=g.S, gait="walk")
    A.look(m, g.t(b) - .5, turn=30)

    @m.layer
    def hunch(a, t):
        k = min(1.0, max(0.0, (g.t(b) - t) / .1))
        return {"torso.pitch": 14 * k, "head.nod": -12 * k, "larm.swing": 40 * k, "rarm.swing": 40 * k}
    c = g.shot(STARTS[6], on=[m], tx=0, ty=0, tz=3.5, dist=10.5, az=-66, el=11, fov=52, drift=dict(dist=-1.6))
    for j in range(17):                                           # the camera backs up in front of him
        v = j * g.t(b) / 16
        q = m.world(v)["loc"]
        c.key(v, tx=q[0] + .3, ty=q[1] + .2)
    m2 = g.actor("max2", "ben", 2.9, 1.3, 128, show=b)
    A.pose(m2, 0, {"torso.pitch": 4, "head.nod": 4, "arms.swing": (0, 0), "arms.raise": (6, 6)}, face="sus")
    m2.move(g.t(b) + .15, 1.1, {"torso.pitch": 12, "head.nod": 6, "root.x": 2.3, "root.y": 1.1}, ease="smooth")
    m2.face(g.t(w[88]) + .05, "shock")
    A.pose(m2, g.t(w[88]) + .1, {"torso.pitch": 8, "head.nod": 2, "arms.raise": (30, 30)})
    m.visible = [(0.0, True), (g.t(b), False)]
    g.shot(b, on=[m2], tx=1.3, ty=0, tz=3.9, dist=8.6, az=166, el=6, fov=48, drift=dict(dist=-1.1))
    g.alive(m2)


def mine(g):                                                      # 8: It was mine!
    late(g)
    b = w[91] + .38
    g.prop("chair_max", 0, 0)
    g.shot(STARTS[7], to=w[91] + .1, tx=0, ty=-.74, tz=3.52, dist=6.4, az=0, el=6, fov=42, ease="out", move=dict(dist=3.7, el=3), drift=dict(dist=-.4))
    m = g.actor("max", "ben", 2.5, -.4, 0, show=b)
    m.face(0, "joy")
    A.pose(m, g.t(b) - .2, "both_arms_up")

    @m.layer
    def arms(a, t):
        if t < g.t(b) - .1:
            return {}
        s = math.sin(2 * math.pi * 4 * t)
        up = (t - g.t(b)) / .46
        z = (2.0, 1.7, 1.4, 1.1)[min(3, int(up))] * 4 * (up % 1) * (1 - up % 1) if up > 0 else 0
        return {"larm.raise": 12 * s, "rarm.raise": -12 * s, "head.tilt": 6 * s, "root.z": z}
    for q in range(3):
        A.pose(m, g.t(b) + .12 + .5 * q, {"arms.swing": (168, 168), "arms.raise": (-34, -34)})
    g.shot(b, on=[m], tx=1.7, ty=-.5, tz=4.9, dist=10.6, az=5, el=10, fov=54, drift=dict(dist=-1.0))
    for q in range(3):
        g.fx(b + .1 + .35 * q, "sparkle", pos=(2.2, -2.6, 6.6), n=6, area=3.0, size=.8)
    g.sfx(w[91], "sparkle", .8), g.sfx(w[89], "whoosh", .4)


def howlong(g):                                                   # 9: the pastor is right behind him
    late(g)
    b = w[96] + .12
    g.prop("chair_max", 0, 0)
    m = g.actor("max", "ben", 2.5, .2, 0)
    A.pose(m, -.4, {"arms.swing": (20, 20), "arms.raise": (20, 20)}, face="joy")
    A.pose(m, g.t(w[94]) - .08, {"arms.swing": (150, 150), "arms.raise": (-40, -40), "torso.pitch": -6, "head.nod": -8}, face="shock")
    A.pose(m, g.t(w[96]) - .05, {"arms.swing": (60, 60), "arms.raise": (30, 30), "torso.pitch": 8, "head.nod": 0}, face="joy")
    g.shot(STARTS[8], on=[m], tx=2.2, ty=.1, tz=4.2, dist=7.8, az=8, el=13, fov=46, drift=dict(dist=-1.3))
    p = g.actor("pastor", "pastor", 5.0, -2.9, 6, show=b)
    A.pose(p, -1, {"rarm.swing": 98, "rarm.raise": 4}, face="pastor_neutral")
    p.held = [["ladle", 0.0, 9.0]]
    A.pose(m, g.t(b) + .28, {"arms.swing": (8, 8), "arms.raise": (10, 10), "torso.pitch": 0}, face="worriedsoft")
    A.look(m, g.t(b) + .5, turn=-46, nod=-10)
    g.shot(b, on=[m, p], tx=3.35, ty=-1.0, tz=4.6, dist=11, az=-4, el=11, fov=50, drift=dict(dist=-1.6))
    g.sfx(b, "hit_soft", .8), g.sfx(b + .03, "boing", .4)
    g.alive(m, p)


def dude(g):                                                      # 10: your fries are getting cold
    late(g)
    off = w[101] - .1
    b, c, d, e = w[102] + .05, w[105] - .06, w[107] - .05, w[110] + .12
    g.prop("chair_max", 0, 0)
    X, Y = 4.6, -2.9
    p = g.actor("pastor", "pastor", X, Y, 6, hide=off)
    A.pose(p, -1, {"rarm.swing": 98, "rarm.raise": 4}, face="pastor_neutral")
    p.held = [["ladle", 0.0, round(g.t(w[98]), 3)]]
    q = g.actor("pastor2", "pastor_bare", X, Y, 6, show=off)
    face_up = {"rarm.swing": 146, "rarm.twist": 34, "rarm.raise": 0, "head.nod": 8}
    A.pose(p, g.t(w[99]) - .05, face_up)
    A.pose(q, -1, face_up, face="pastor_happy")
    q.held = [["shades", 0.0, round(g.t(c) - .05, 3)]]
    A.pose(q, g.t(off) + .06, {"rarm.swing": 62, "rarm.twist": 0, "rarm.raise": 14, "head.nod": 0, "head.tilt": 5})
    g.shot(STARTS[9], on=[p, q], tx=X, ty=Y, tz=4.9, dist=7.0, az=-3, el=0, fov=44, drift=dict(dist=-.9))
    m = g.actor("max", "ben", 2.5, -.1, 166, show=b, hide=c)
    A.pose(m, -1, {"arms.swing": (4, 4), "arms.raise": (6, 6), "head.nod": -10}, face="shock")
    m.face(g.t(b) + .45, "tearysoft")
    A.pose(m, g.t(b) + .5, {"arms.swing": (24, 24), "arms.raise": (10, 10), "head.tilt": 8, "head.nod": -8})
    g.shot(b, on=[m], tx=2.4, ty=-.1, tz=4.1, dist=6.8, az=168, el=3, fov=44, drift=dict(dist=-.9))
    A.pose(q, g.t(c) - .02, {"rarm.swing": 0, "larm.swing": 78, "larm.raise": 52, "head.turn": 20, "head.tilt": 6, "torso.twist": 8}, face="pastor_happy")
    g.shot(c, on=[q], tx=3.3, ty=-1.6, tz=4.6, dist=11, az=2, el=3, fov=50, drift=dict(dist=-.9))
    s0 = w[107] + .02
    g.prop("fries", .3, 9.6, 3.1, scale=.8, path=[(s0 + .62 * j / 8, .3 + .65 * j / 8, 9.6 - 6.3 * (1 - (1 - j / 8) ** 2), 0, 3.1) for j in range(9)], show=d)
    g.shot(d, tx=.25, ty=2.6, tz=3.7, dist=7.4, az=22, el=15, fov=48, drift=dict(dist=-1.0))
    g.sfx(s0, "whoosh", .35), g.sfx(s0 + .55, "plate", .55)
    A.pose(q, g.t(e) - .1, {"larm.swing": 0, "larm.raise": 4, "head.turn": 0, "torso.twist": 0, "head.tilt": 4}, face="pastor_happy")
    A.nod(q, g.t(e) + .35)
    g.shot(e, on=[q], tx=X, ty=Y, tz=4.75, dist=6.8, az=5, el=2, fov=44, drift=dict(dist=-.7))
    g.alive(p, q, m)


def sat(g):                                                       # 11: So I sat down!
    late(g)
    b = w[115] + .2
    g.prop("chair_max", 0, 0), g.prop("fries", .95, 3.3, 3.1, scale=.8)
    m = g.actor("max", "ben", 0, 1.15, 0)
    seat(m, face="grin")
    A.pose(m, -1, {"arms.swing": (24, 24), "arms.raise": (14, 14)})
    A.pose(m, g.t(w[114]) - .1, {"arms.swing": (60, 60), "arms.raise": (44, 44)}, face="joy")
    A.pose(m, g.t(w[115]) + .04, {"arms.swing": (24, 24), "arms.raise": (20, 20)})
    done = 0
    up, down = g.t(w[112]), g.t(w[115])

    @m.layer
    def plop(a, t):                                               # hops up and drops into his chair
        if t >= down:
            return {"root.z": -.12 * math.sin(math.pi * min(1, (t - down) / .16))}
        u = max(0.0, (t - up) / (down - up))
        return {"root.z": 1.15 + 1.6 * u - 2.75 * u * u}
    g.shot(STARTS[10], on=[m], tx=0, ty=.2, tz=3.9, dist=8.6, az=8, el=10, fov=48, drift=dict(dist=-1.0))
    g.sfx(w[115] - .02, "hit_soft_light", .6)
    p = g.actor("pastor", "pastor_bare", -3.9, -1.6, -8, show=b)
    cheer(p, g.t(b) - .1, 9, 5), cheer(m, max(done, g.t(b) - .05), 9, 2)
    for k, a in P.diners(g.S, 14).items():
        a.visible = [(0.0, False), (g.t(b), True)]
        cheer(a, g.t(b) - .15, 9, k, -8)
    g.shot(b, tx=0, ty=2.2, tz=4.2, dist=16.5, az=0, el=17, fov=66, drift=dict(dist=-2.2))
    for q in range(3):
        g.fx(b + .02 + .3 * q, "sparkle", pos=(0, 3, 8.4), n=9, area=4.2, size=.8)
    g.sfx(b, "sparkle", .7), g.sfx(b, "ui_confirm", .5)


def you(g):                                                       # 12: another empty chair
    late(g)
    b = w[123] - .02
    g.prop("chair_max", 0, 0), g.prop("fries", .95, 3.3, 3.1, scale=.8)
    m = g.actor("max", "ben", 0, 1.15, 0)
    seat(m, face="joy")
    m.held = [["one_fry", 0.0, 9.0]]
    A.pose(m, -1, {"rarm.swing": 70, "rarm.raise": -4, "larm.swing": 20, "larm.raise": 24})
    A.pose(m, g.t(w[119]), {"rarm.swing": 128, "rarm.raise": -16, "rarm.twist": 24, "head.nod": 2})
    A.pose(m, g.t(w[122]) + .12, {"rarm.swing": 84, "rarm.raise": -4, "rarm.twist": 0, "head.turn": -34}, face="shock")
    m.face(g.t(w[126]), "joy")
    g.shot(STARTS[11], on=[m], tx=0, ty=0, tz=3.95, dist=7.2, az=9, el=10, fov=44, drift=dict(dist=-.9))
    cx, cy, set_ = 3.35, -.3, w[125] + .12
    k = g.actor("kevin", "jax", 12.2, -2.4, 90, show=b)
    W.walk(k, g.t(b) - .1, cx + 2.3, -1.7, scene=g.S, gait="run")
    A.pose(k, g.t(set_) - .35, {"arms.swing": (80, 80), "arms.twist": (6, 6)}, face="grin")
    A.pose(k, g.t(set_) + .3, "both_arms_up", face="joy")
    k.move(g.t(set_) + .05, .2, {"root.yaw": 14})
    n, x0 = 6, 10.2
    path = [(b + (set_ - b) * j / n, x0 + (cx - x0) * j / n, -1.9 + (cy + 1.9) * j / n, 178, 1.3 * (1 - (j / n) ** 4) + .1 * (j % 2) * (j < n)) for j in range(n + 1)]
    turn = w[127] - .02
    path += [(turn, cx, cy, 178, 0), (turn + .2, cx, cy, 60, .25), (turn + .36, cx, cy, -8, .05), (turn + .46, cx, cy, 0, 0)]
    g.prop("chair_you", x0, -1.9, 0, yaw=178, path=path, show=b)
    p = g.actor("pastor", "pastor_bare", -3.7, -1.7, -6, show=b)
    A.pose(p, -1, {"arms.swing": (0, 0), "arms.raise": (4, 4)}, face="pastor_happy")
    D = P.diners(g.S, 4)
    for q, a in D.items():
        a.visible = [(0.0, False)]
    c = g.shot(b, to=w[128] + .4, tx=2.7, ty=0, tz=4.0, dist=12.4, az=0, el=15, fov=54, move=dict(tx=cx, ty=-.74, tz=3.6, dist=4.9, el=4),
           drift=dict(dist=-.45))
    for ch, v in dict(tx=2.7, ty=0, tz=4.0, dist=12.0, el=15).items():
        c.key(g.t(turn) - .12, **{ch: v})                          # hold wide until Kevin has put it down
    g.sfx(set_, "wood_knock", .8), g.sfx(turn, "whoosh", .4), g.sfx(w[128] + .1, "ding", .6)
    g.alive(p, k)


BUILD = [table, touch, backpack, ladle, important, curb, sneak, mine, howlong, dude, sat, you]


def build(index=None):
    i = int(os.environ.get("SEG", "0")) if index is None else index
    if i >= len(BUILD):                                           # the end card is drawn by end_card.py
        return Seg(i).S
    g = Seg(i)
    BUILD[i](g)
    return g.S
