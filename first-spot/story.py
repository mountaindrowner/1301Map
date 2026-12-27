"""THE FIRST SPOT: every shot, timed to audio/timings.json. Times are story seconds; S[n]/E[n] = start/end of line n.
Screen left is +x. Milo's yard is x 12 (stand at 8), Ruby's x -12 (stand at -8). See sets/ and puppets.py."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
import puppets  # noqa: E402
from puppets import Puppet, anim, ENG  # noqa: E402
import act as A  # noqa: E402
import sit as SI  # noqa: E402
import use as U  # noqa: E402
import walk as W  # noqa: E402
import propinfo  # noqa: E402
import propinfo_first_spot  # noqa: E402

propinfo_first_spot.register()
_pose, _sit = A.pose, SI.sit


def pose_seated(a, t, p, **kw):
    """A lean normally swings the legs back so the feet stay planted: wrong for somebody on a chair, so keep the legs forward."""
    if t >= getattr(a, "seated", 1e9):
        p = dict(A._full(p))
        if "torso.pitch" in p and not any("leg." in c for c in p):
            p["lleg.swing"] = p["rleg.swing"] = 97 + p["torso.pitch"]
    return _pose(a, t, p, **kw)


def sit_marked(a, t, *k, **kw):
    a.seated = t + .2
    return _sit(a, t, *k, **kw)


A.pose, SI.sit = pose_seated, sit_marked
FPS = int(os.environ.get("FS_FPS", "24"))
TM = json.load(open(os.path.join(HERE, "audio", "timings.json")))
LINES = {l["n"]: l for l in TM["lines"]}
S = {n: l["start"] for n, l in LINES.items()}
E = {n: l["end"] for n, l in LINES.items()}
CARD = TM["card"]
MS, RS, TS = (8, 1), (-8, 1), (-34, 1)                            # Milo's, Ruby's and the bathrobe man's First Spots
MILO, RUBY, GIANT, SIS = "fs_milo", "fs_ruby", "fs_giant", "mia"

DAWN = dict(exposure=.05, sat=1.1, contrast=.04, bloom=.4, bloom_threshold=.85, bloom_size=.6, dof=((18.0, 0.0), (10.0, 2.5), (5.5, 5.0)),
            haze=dict(color="#ffd9b0", start=60.0, scale=170.0, max=.62), sun=dict(energy=3.0, elev=17.0, az=-72.0, color="#ffc58a", angle=2.5),
            ambient=dict(color="#c9b4ea", strength=.66), sky=[(0.0, "#ffe2a8"), (0.06, "#ffc48c"), (0.22, "#f7a6a0"), (0.5, "#8fb4ea"), (1.0, "#4f86dd")],
            clouds=[(0.5, "#ffc9b0"), (0.75, "#fff0d8")])
MORNING = dict(haze=dict(color="#dfeef4", start=60.0, scale=170.0, max=.6), sun=dict(energy=2.9, elev=40.0, az=-42.0, color="#ffeccb", angle=2.0), ambient=dict(color="#b3b6f2", strength=.66))
GOLDEN = dict(MORNING, sun=dict(energy=2.9, elev=30.0, az=-38.0, color="#ffdca6", angle=2.5), ambient=dict(color="#c4b4ea", strength=.66), haze=dict(color="#ffe6c4", start=60.0, scale=170.0, max=.6))
QUIET = dict(GOLDEN, sun=dict(energy=2.6, elev=26.0, az=-34.0, color="#ffd29a", angle=3.0), sat=1.04)
NIGHT = dict(night=True, exposure=.35, sat=1.05, ambient=dict(color="#8a96e0", strength=.62), lights=.4)


def word(n, w, nth=0):
    q = [x for x in LINES[n]["words"] if x[0].strip(".,!?'\"").lower() == w.lower()]
    return q[nth][1:]


def frames_of(t0, t1):
    return int(round(t0 * FPS)), int(round(t1 * FPS))


class Seg:
    def __init__(self, i):
        self.name, t0, t1, st, _ = PARTS[i]
        f0, f1 = frames_of(t0, t1)
        self.T0, self.end, self.dur = f0 / FPS, f1 / FPS, (f1 - f0) / FPS
        self.S = anim.Scene("spot_" + self.name, duration=self.dur, set_name=st)
        self.pups, self.sizes = [], []
        if st == "fs_street":
            for x in (8, -8, 34, -34, 60, -60):
                self.prop("first_spot", x, 1)

    def t(self, v):
        return v - self.T0 if v - self.T0 > .03 else 0.0

    def actor(self, name, av, x, y, yaw=0.0, face="happy", show=None, hide=None, size=None, floor=0.0):
        a = self.S.actor(name, avatar=av, x=x, y=y, yaw=yaw)
        a.face(-5, face)
        if show is not None or hide is not None:
            a.visible = [(0.0, show is None or show <= self.T0 + .01)]
            if show is not None and show > self.T0 + .01:
                a.visible.append((self.t(show), True))
            if hide is not None:
                a.visible.append((self.t(hide), False))
        if size is not None:
            self.size(name, size, floor)
        return a

    def size(self, name, fn, floor=0.0):
        """fn: a number, or a function of story time."""
        n = int(round(self.dur * FPS))
        self.S.effects.append(dict(t=0, kind="resize", actor=name, floor=floor, sizes=[round(fn(self.T0 + i / FPS), 4) if callable(fn) else fn for i in range(n)]))

    def pup(self, prop, *a, **kw):
        p = Puppet(self, prop, *a, **kw)
        self.pups.append(p)
        return p

    def prop(self, name, x, y, z=0.0, yaw=0.0, show=None, hide=None, scale=1.0, path=None):
        d = dict(kind="lib", prop=name, name=name, pos=(x, y, z), yaw=yaw, scale=scale, size=tuple(v * scale for v in propinfo.size(name)))
        if path:
            d["path"] = [(self.t(k[0]),) + tuple(k[1:]) for k in path]
        if show is not None or hide is not None:
            d["vis"] = [[0.0, show is None or show <= self.T0 + .01]] + ([[self.t(show), True]] if show is not None and show > self.T0 + .01 else [])
            if hide is not None:
                d["vis"].append([self.t(hide), False])
        self.S.props.append(d)
        return d

    def light(self, type, pos, aim, color, keys, **kw):
        self.S.props.append(dict(kind="light", type=type, pos=pos, aim=aim, color=color, keys=[(self.t(t), e) for t, e in keys], name="light", size=(1, 1, 1), **kw))

    def shot(self, t, to=None, move=None, ease="smooth", drift=None, **kw):
        t = self.t(t)
        c = self.S.cut(t, **kw)
        if move:
            c.key(t, **{k: kw[k] for k in move})
            c.key(self.t(to), ease=ease, **move)
        c.layer(anim.drift(t if to is None else self.t(to), **(drift or dict(dist=-.22))))
        return c

    def fx(self, t, kind, **kw):
        self.S.effect(self.t(t), kind, **kw)

    def puff(self, t, x, y, z=.3, size=.8, n=10, spread=3.0):
        self.fx(t, "dust", pos=(x, y, z), n=n, spread=spread, size=size, dur=.6)

    def alive(self, *actors):
        for a in actors:
            U.alive_layer(a, 0.0, self.dur)

    def talk(self, a, n, base="happy", big=False, rest=None):
        """Mouth opens and closes with the words of line n, then goes to `rest`."""
        ws = LINES[n]["words"]
        for k, (_, w0, w1) in enumerate(ws):
            if w1 < self.T0 or w0 > self.end:
                continue
            a.face(self.t(w0), base + ("_a" if big or k % 3 == 1 else "_o"))
            if w1 - w0 > .30:
                a.face(self.t(w0 + (w1 - w0) * .5), base + "_o")
            nxt = ws[k + 1][1] if k + 1 < len(ws) else 1e9
            if nxt - w1 > .07 or w1 - w0 > .16:
                a.face(self.t(w1 - .04), base)
        if E[n] < self.end:
            a.face(self.t(E[n]) + .02, rest or base)

    def done(self):
        for p in self.pups:
            self.S.props.append(p.bake(FPS, self.dur))
        return self.S


def seat(a, x, y, yaw=0.0, h=2.08, face=None, t=-3.0):
    return SI.sit(a, t, seat=dict(h=h, x=x, y=y, yaw=yaw, box=False), face=face)


def shake(a, t0, t1, ch, amp, hz, ph=0.0):
    @a.layer
    def fn(actor, t):
        if not t0 <= t <= t1:
            return {}
        s = math.sin(2 * math.pi * hz * t + ph)
        return {c: amp * s * k for c, k in ch.items()}


def back(a, t, x0, x1, yaw=-26):
    a.key(t, {"root.x": x0}), a.key(t + .2, {"root.x": x1, "root.yaw": yaw}, "out")


def stroll(a, t0, t1, p0, p1, hz=1.6, amp=26):
    """Walk in a straight line between two exact points (local times)."""
    for c, i in (("root.x", 0), ("root.y", 1)):
        a.spring[c] = None
        a.ch[c].keys = []
        a.key(t0, {c: p0[i]}, "linear"), a.key(t1, {c: p1[i]}, "linear")

    @a.layer
    def legs(actor, t):
        if not t0 <= t < t1:
            return {}
        s = math.sin(2 * math.pi * hz * t)
        return {"lleg.swing": amp * s, "rleg.swing": -amp * s, "larm.swing": -amp * .8 * s, "root.z": .10 * abs(math.cos(2 * math.pi * hz * t))}


def spring(u, small):
    """BOING for people: same curve as the bosses."""
    return small if u < 0 else 1 - (1 - small) * math.exp(-6 * u) * math.cos(14 * u)


STEP = (.5 - .26 - 1.04, 1 / 1.04)                                # giant feet land on the footstep sounds


# ------------------------------------------------------------------ scene 1: the rule
def march(g):
    g.S.look = DAWN
    b = 3.35
    g.prop("sun_disc", 330, 20, 26, scale=15)
    v = 4.9
    for i, (p, sz) in enumerate((("giant_donut", 1.15), ("giant_phone", 1.2), ("giant_clock", 1.1))):
        x0 = 9.0 + 11.5 * i
        q = g.pup(p, x0, 9.5, .08, yaw=90, size=sz)
        q.set(0, x=x0), q.set(b, x=x0 - v * b)
        x1 = 11.0 + 10.5 * i
        q.set(b + .02, x=x1), q.set(6.2, x=x1 - v * (6.2 - b), yaw=90)
        q.set(b, yaw=90), q.set(b + .02, yaw=62)
        q.set(6.2, yaw=62)
        q.march(STEP[0], 9, STEP[1], phase=0 if i != 1 else math.pi)
        for k, (av, dy) in enumerate(((("theo", -1.9), ("lily", 2.0)), (("dad", 1.9),), (("rosa", -1.8), ("kai", 2.0)))[i]):
            for part, (xa, ta, tb) in enumerate(((x0 + 5.2 + 1.6 * k, 0.0, b), (x1 + 5.4 + 1.5 * k, b, 6.2))):
                a = g.actor("p%d%d%d" % (i, k, part), av, xa, 9.5 + dy, 90, "worriedsoft" if k == 0 else "shock", show=ta, hide=tb)
                W.walk(a, ta - .6, xa - v * (tb - ta + .9), 9.5 + dy, scene=None, gait="run", stop_at_end=False)
                a.key(-1, {"root.x": xa + v * .6})
                a.spring["root.x"] = None
                a.ch["root.x"].keys = []
                a.key(ta - 1, {"root.x": xa + v}, "linear"), a.key(tb + 1, {"root.x": xa - v * (tb - ta + 1)}, "linear")
                A.pose(a, max(0, ta - .5), {"arms.swing": (60, 60), "arms.raise": (12, 12)})
    g.shot(0, to=b, tx=0, ty=9.8, tz=4.4, dist=21, az=74, el=5, fov=46, move=dict(tx=-1.5, tz=4.9, dist=19), drift=dict(dist=0))
    g.shot(b, tx=1.5, ty=8, tz=4.7, dist=17.5, az=-8, el=1.5, fov=48, drift=dict(tx=-.7, dist=.25))


def spot(g):
    g.S.look = DAWN
    b, c = 7.75, 9.62
    x, y = TS
    boing = E[3] + .6
    # the row of porches, then one stand close up
    g.shot(5.9, to=b, tx=4, ty=1, tz=2.7, dist=17, az=30, el=9, fov=44, move=dict(tx=-9), ease="smooth", drift=dict(dist=0))
    g.shot(b, tx=x, ty=y, tz=1.55, dist=6.6, az=14, el=17, fov=38, drift=dict(dist=-.45, az=-3))
    g.fx(word(2, "Spot")[0], "sparkle", pos=(x, y + .6, 2.1), n=5, area=1.1, size=.55, every=5)
    # a sandwich goes on it, the sun comes up, it grows
    put = word(3, "one")[0] + .25
    sy = 1.80
    n = 14
    path = [(c, x - .9, y, 0, 3.6), (put - .25, x - .5, y, 0, 3.3), (put, x, y, 0, sy)]
    q0 = E[3] + .15
    path += [(q0 + .032 * j, x + .10 * (-1) ** j * min(1, j / 5), y, 9 * (-1) ** j, sy + .08 * (j % 3)) for j in range(n + 1)]
    g.prop("toy_sandwich", x, y, sy, path=path, show=c, hide=boing)
    m = g.actor("man", "fs_robe", x - 2.9, y - .4, -62, "neutral", show=c)
    A.pose(m, -1, {"rarm.swing": 88, "rarm.raise": -4, "torso.pitch": 6})
    A.pose(m, g.t(put) + .1, {"rarm.swing": 10, "rarm.raise": 4, "torso.pitch": 0}, face="happy")
    A.look(m, g.t(word(3, "sun")[0]), turn=-30, nod=-14)
    A.look(m, g.t(word(3, "grows")[0]), turn=0, nod=12)
    m.face(g.t(q0) + .1, "sus")
    A.pose(m, g.t(boing) + .04, {"arms.swing": (16, 16), "arms.raise": (72, 72), "torso.pitch": -14, "head.nod": -12}, face="shock")
    m.key(g.t(boing), {"root.x": x - 2.9}), m.key(g.t(boing) + .22, {"root.x": x - 5.9, "root.yaw": -44})
    k = g.pup("boss_sandwich", x, y, 1.75, yaw=22, size=1.22, show=boing)
    k.boing(boing), k.idle(1)
    k.go(boing + .5, boing + .8, look=-.5, lookz=-.6)
    s = word(3, "sun")
    g.light("SPOT", (x + 26, y + 16, 22), (x, y, 1.6), "#ffd890", [(c, 0), (s[0] - .1, 0), (s[1] + .5, 42000), (boing + .8, 26000)], spread=26, radius=1.2)
    g.fx(word(3, "grows")[0], "sparkle", pos=(x, y + .4, 2.6), n=6, area=1.0, size=.5, every=4)
    cam = g.shot(c, to=boing - .1, tx=x - .7, ty=y, tz=2.35, dist=9.2, az=10, el=9, fov=42, move=dict(tx=x - .8, dist=8.5, tz=2.6), drift=dict(dist=0))
    for ch, v in dict(tx=x - 1.2, tz=5.6, dist=19.5, el=3).items():
        cam.key(g.t(boing) - .04, **{ch: cam.ch[ch].sample(g.t(boing) - .04)}), cam.key(g.t(boing) + .26, ease="out", **{ch: v})
    g.puff(boing + .02, x, y, 1.6, .9), g.fx(boing, "impact", pos=(x, y + 2.6, 4.6), radius=4.2, frames=3, n=11)


def lunch(g):
    g.S.look = MORNING
    b, c, d = 18.12, 20.12, 21.62
    X = -38.0
    k = g.pup("boss_sandwich", X + 6.6, -2.2, 0, yaw=52, size=1.22)
    k.idle(2), k.talk(LINES[5]["words"], 1.0), k.talk(LINES[7]["words"], 2.4)
    k.set(15, pitch=13, look=.25, lookz=-.8, brow=-6), k.set(b, pitch=13, look=.25)
    k.go(b + .05, b + .25, pitch=4, yaw=16, larm_raise=92, larm_swing=30, look=.9, brow=14)
    k.set(d - .1, larm_raise=88), k.go(d, d + .16, pitch=14, larm_raise=104, larm_swing=34, brow=26, look=.9)
    k.go(d + 1.2, d + 1.6, pitch=6, larm_raise=20, brow=4)
    g.prop("chair", X - 4.2, .3), g.prop("table", X - 4.2, 3.7)
    g.prop("plate", X - 4.2, 3.9, 2.86), g.prop("toy_sandwich", X - 4.2, 3.9, 2.92, scale=.75)
    m = g.actor("man", "fs_robe", X, 1.2, -36, "worriedsoft", hide=c)
    A.look(m, -1, turn=-12, nod=-26)
    A.pose(m, -1, {"arms.swing": (24, 24), "arms.raise": (6, 6)})
    A.look(m, g.t(b) + .5, turn=34, nod=0)
    g.shot(15.3, tx=X + 2.6, ty=1, tz=4.6, dist=15.8, az=8, el=4, fov=46, drift=dict(dist=-.5))
    g.shot(b, tx=X + .8, ty=1.4, tz=4.4, dist=18.6, az=-6, el=6, fov=48)
    m2 = g.actor("man2", "fs_robe", X, 1.2, 0, "neutral", show=c, hide=d)      # checks his watch, then looks at us
    A.pose(m2, -1, {"larm.swing": 40})
    A.pose(m2, g.t(c) + .06, {"larm.swing": 66, "larm.twist": 58, "larm.raise": -4, "head.nod": 22, "head.turn": 10})
    A.pose(m2, g.t(word(6, "seven")[1]) + .02, {"larm.swing": 52, "larm.twist": 50, "head.nod": 0, "head.turn": 0}, face="blank")
    g.shot(c, tx=X, ty=1.2, tz=4.0, dist=6.4, az=0, el=5, fov=42, drift=dict(dist=-.5))
    m3 = g.actor("man3", "fs_robe", X - 1.4, .9, -20, "shock", show=d)
    A.look(m3, g.t(d) - .1, turn=-20, nod=-20)
    W.walk(m3, g.t(S[7]) + .05, X - 4.2, 1.35, scene=None, gait="run")
    sit = g.t(E[7] + .25) - .16
    W.release(m3, sit - .05)
    SI.sit(m3, sit, seat=dict(h=1.55, x=X - 4.2, y=.25, yaw=0, box=False), face="shock")
    A.pose(m3, sit + .5, {"arms.swing": (62, 62), "arms.raise": (6, 6)}, face="blank")
    g.shot(d, tx=X + .1, ty=1.4, tz=4.2, dist=17.0, az=0, el=8, fov=48, drift=dict(dist=-.9))
    g.puff(E[7] + .25, X - 4.2, .6, .3, .6, 8, 2.4)


def biscuit(g):
    g.S.look = MORNING
    m = g.actor("milo", MILO, 11.5, 2.6, 4)
    A.pose(m, -1, {"rarm.swing": 6, "larm.swing": 4})
    A.pose(m, g.t(S[8]) + 1.55, "shrug", face="neutral")
    A.pose(m, g.t(S[8]) + 2.5, {"arms.raise": (4, 4), "arms.swing": (4, 4), "arms.twist": (0, 0), "head.tilt": 0, "torso.roll": 0}, face="happy")
    t0 = E[8] - 2.4                                              # squirrel whoosh
    for p, sz, dt in (("squirrel", 1.9, 0), ("dog", 1.0, .42)):
        a = g.pup(p, 60, 8.4, .08, yaw=90, size=sz)
        a.gallop(20, 30, 3.2 if p == "dog" else 2.5)
        u = t0 + dt - .30
        a.set(u, x=34), a.set(u + 1.55, x=-24)
        w = E[8] + .15 + dt                                       # and back the other way, farther off
        a.set(w - .02, x=-32, y=8.4, yaw=90), a.set(w, x=-32, y=11, yaw=-90), a.set(w + 1.7, x=36, y=11)
        for z in (.02, .10, .18):
            for sx in (11, 5, -1):
                g.puff(u + (34 - sx) / 58 * 1.55 + z, sx, 8.4, .1, .5, 5, 1.4)
    g.shot(23.7, tx=8.4, ty=2, tz=4.2, dist=21.5, az=-3, el=6, fov=44, drift=dict(dist=-.35))


# ------------------------------------------------------------------ scene 2: the Controller
def controller(g):
    g.S.look = MORNING
    b = word(9, "On")[0] - .12
    x, y = MS
    boing = word(9, "first")[1] + .3
    m = g.actor("milo", MILO, x - 3.0, y + .9, 8)
    m.held = [["toy_controller_h", 0.0, round(g.t(word(9, "game")[0]) + .1, 3)]]
    put = word(9, "game")[0] + .1
    A.pose(m, -1, {"rarm.swing": 84, "rarm.raise": 30, "larm.swing": 8})
    A.wave(m, g.t(S[9]) - .1, side="l", n=2, face="happy")
    g.talk(m, 9, "happy")
    m.key(g.t(b) - .05, {"root.yaw": 8}), m.key(g.t(b) + .2, {"root.yaw": -46})
    A.pose(m, g.t(put) - .12, {"rarm.swing": 62, "torso.pitch": 9, "head.nod": 8})
    A.pose(m, g.t(put) + .3, {"rarm.swing": 6, "torso.pitch": 0, "head.nod": 0})
    back(m, g.t(boing), x - 3.0, x - 6.0)
    A.pose(m, g.t(boing) + .02, {"arms.swing": (40, 40), "arms.raise": (56, 56), "torso.pitch": -10, "head.nod": -22}, face="shock")
    j = g.t(word(9, "Best")[0]) - .06
    A.pose(m, j, "both_arms_up", face="joy")
    shake(m, j, 99, {"larm.raise": 1, "rarm.raise": -1, "head.tilt": .5}, 12, 3.2)
    g.prop("toy_controller", x, y, 1.80, path=[(put, x, y, 0, 1.8)] + [(boing - .42 + .03 * q, x + .09 * (-1) ** q, y, 7 * (-1) ** q, 1.8 + .06 * (q % 3)) for q in range(14)], show=put, hide=boing)
    k = g.pup("boss_controller", x + .4, y - .2, 1.75, yaw=-4, size=1.25, show=boing)
    k.boing(boing), k.idle(1), k.go(boing + .5, boing + .7, look=.5, lookz=-.5, brow=8)
    k.go(j + g.T0 + .5, j + g.T0 + .8, rarm_raise=100, larm_raise=60)
    g.shot(28.9, tx=x - 2.8, ty=y, tz=3.9, dist=7.6, az=2, el=4, fov=42, drift=dict(dist=-.4))
    c = g.shot(b, to=boing - .1, tx=x - 1.3, ty=y, tz=2.9, dist=9.6, az=-4, el=9, fov=42, move=dict(dist=8.4), drift=dict(dist=0))
    for ch, v in dict(tx=x - 1.3, tz=5.5, dist=19.0, el=3).items():
        c.key(g.t(boing) - .04, **{ch: c.ch[ch].sample(g.t(boing) - .04)}), c.key(g.t(boing) + .26, ease="out", **{ch: v})
    g.puff(boing + .02, x, y, 1.6, .9), g.fx(boing, "impact", pos=(x, y + 2, 5), radius=4.2, frames=3, n=11)
    g.alive(m)


CX, CY = 6.0, -5.0                                                # the couch


def couch(g):
    land = E[9] + .55
    b, c = 37.72, S[12] - .12
    d, e = word(12, "I", 1)[0] - .1, word(12, "I", 2)[0] - .1
    q = g.pup("couch", CX, CY)
    mx = CX - 3.6

    def tip(v):
        u = v - land
        return 0 if u < 0 else 7.0 * (1 - math.exp(-7 * u) * math.cos(12 * u))
    q.layer(lambda v: {"roll": tip(v), "z": 5.6 * math.sin(math.radians(tip(v)))})
    lift = lambda v: 5.6 * math.sin(math.radians(tip(v))) + 3.6 * math.sin(math.radians(tip(v)))
    m = g.actor("milo", MILO, mx, CY, 0, "happy", hide=c)
    seat(m, mx, CY - .1, 0, 2.08, "happy")
    A.pose(m, -1, "hold_forward")
    m.held = [["toy_controller_h", 0.0, round(g.t(b), 3)]]

    @m.layer
    def fly(a, t):
        v = t + g.T0
        u = v - land
        return {"root.z": lift(v) + (1.3 * math.sin(math.pi * min(1, u / .42)) if u > 0 else 0), "torso.roll": .6 * tip(v), "head.tilt": 6 * math.sin(9 * t) if 0 < u < .6 else 0}
    m.face(g.t(land), "shock"), m.face(g.t(land) + .8, "happy")
    A.look(m, g.t(land) + .3, turn=-42, nod=-14)
    k = g.pup("boss_controller", CX + 2.3, CY + .2, 7.5, yaw=6, size=1.12)
    k.set(20, lleg_swing=86, rleg_swing=86, larm_raise=30, rarm_raise=30, look=.6)
    z = .75
    k.set(land - .32, z=8.0).set(land, z=z - .35), k.set(land + .12, z=z + .5), k.set(land + .3, z=z - .15)
    k.layer(lambda v: {"sq": -.32 * math.exp(-8 * (v - land)) * math.cos(16 * (v - land)) if v > land else 0, "roll": .5 * tip(v)})
    k.talk(LINES[10]["words"], 1.4), k.idle(0, .7)
    g.shot(35.2, tx=CX - .3, ty=CY, tz=4.4, dist=14.6, az=-4, el=6, fov=46, drift=dict(dist=-.35))
    for z in (0, .06):
        g.puff(land + z, CX + 2.3, CY + 1.5, .3, .8, 9, 3.4)
    # Yes, boss!
    A.look(m, g.t(b) - .05, turn=-16, nod=-8)
    A.pose(m, g.t(S[11]) - .1, {"rarm.swing": 154, "rarm.twist": 0, "rarm.raise": 6, "larm.swing": 40, "larm.twist": 0, "head.nod": -6, "head.tilt": -7})
    g.talk(m, 11, "happy", big=True, rest="grin")
    g.shot(b, tx=mx, ty=CY, tz=5.4, dist=6.6, az=-10, el=3, fov=42, drift=dict(dist=-.4))
    # breakfast, dinner, birthday: the same pose every time
    T = (-11, -6.1)
    for i, (t0, t1) in enumerate(((c, d), (d, e), (e, 45.7))):
        a = g.actor("table%d" % i, "fs_party" if i == 2 else MILO, T[0], T[1], 0, "neutral" if i < 2 else "blank", show=t0, hide=t1 if i < 2 else None)
        seat(a, T[0], T[1], 0, 1.55)
        A.pose(a, -1, {"arms.swing": (92, 92), "arms.twist": (12, 12), "head.nod": 3})
        a.held = [["toy_controller_h", round(g.t(t0), 3), 99.0]]
        shake(a, 0, 99, {"larm.twist": 1, "rarm.twist": 1, "head.tilt": .5}, 3, 5.5, i)
        g.shot(t0, tx=T[0] + (.35 if i < 2 else 0), ty=-4, tz=4.0, dist=10.2 if i < 2 else 13.6, az=0, el=6, fov=44, drift=dict(dist=-.4))
    g.prop("chair", T[0], T[1] - .1)
    g.prop("breakfast", T[0] - .3, -3.6, 2.9, scale=1.15, show=c, hide=d), g.prop("dinner", T[0] - .3, -3.6, 2.9, scale=1.15, show=d, hide=e)
    g.prop("cake", T[0] + 2.5, -3.4, 2.9, scale=.78, show=e)
    k2 = g.pup("boss_controller", T[0] + 5.6, -6.4, .0, yaw=20, size=.98, show=c)
    k2.set(e - .02, x=T[0] + 5.6).set(e, x=T[0] + 9.3)
    k2.set(c, look=.5, brow=6), k2.idle(1, 1.6)
    for i, (av, x, y, yaw) in enumerate((("kai", -15.3, -6.3, -6), ("zoe", -6.7, -6.3, 6), ("theo", -17.0, -1.9, -58), ("ivy", -5.0, -1.9, 58))):
        a = g.actor("guest%d" % i, av, x, y, yaw, "joy", show=e)
        a.held = [["cake_plate_h", round(g.t(e), 3), 99.0]]
        A.pose(a, -1, {"rarm.swing": 66, "larm.swing": 40})
        [a.face(g.t(e) + .1 * i + .22 * q, "joy" if q % 2 else "happy_o") for q in range(12)]
        shake(a, 0, 99, {"head.nod": 1, "torso.roll": .4}, 6, 1.7, i)
    g.fx(e + .1, "sparkle", pos=(-11, -4.4, 8.2), n=9, area=4.0, size=.6)


def night(g):
    g.S.look = NIGHT
    b, c = 47.55, 51.45
    mx = CX - 3.3
    g.pup("couch", CX, CY)
    m = g.actor("milo", MILO, mx, CY, 0, "tired", hide=c)
    seat(m, mx, CY - .1, 0, 2.08)
    A.pose(m, -1, {"arms.swing": (70, 70), "arms.twist": (10, 10), "torso.pitch": 7, "head.nod": 4})
    m.held = [["toy_controller_h", 0.0, 99.0]]
    A.look(m, g.t(S[13]) - .2, turn=-26, nod=-12)
    g.talk(m, 13, "tired")
    k = g.pup("boss_controller", CX + 3.0, CY + .5, .75, yaw=4, size=1.12, hide=c)
    k.set(20, lleg_swing=86, rleg_swing=86, look=.5, lookz=-.2, brow=4), k.idle(0, .6)
    k.go(b, E[14] + .2, "smooth", x=CX + 2.4, y=CY + 1.2, yaw=26, roll=-12, pitch=10, look=.9, lookz=-.6, brow=24, larm_raise=60)
    k.talk(LINES[14]["words"], .8)
    A.look(m, g.t(b) + 1.5, turn=-34, nod=-16)
    m.move(g.t(b) + .3, 2.8, {"torso.roll": -16, "root.x": mx - .5}, ease="smooth")
    g.light("POINT", (CX - 1, 2.5, 4.5), (CX, CY, 4), "#7ec8ff", [(45, 170), (60, 170)], radius=1.5)
    g.shot(45.7, tx=mx, ty=CY, tz=4.9, dist=6.0, az=0, el=2, fov=42, drift=dict(dist=-.4))
    g.shot(b, to=E[14], tx=CX - .3, ty=CY, tz=4.7, dist=12.5, az=0, el=3, fov=46, move=dict(dist=11.0, tx=CX - .5), drift=dict(dist=-.1))
    # nodding off over what's left of the cake
    T = (-11, -6.1)
    a = g.actor("sleepy", "fs_party", T[0], T[1], 0, "tired", show=c)
    seat(a, T[0], T[1], 0, 1.55)
    A.pose(a, -1, {"arms.swing": (48, 48), "arms.raise": (22, 22), "torso.pitch": 8, "head.nod": 6})
    fall = E[15] + .35
    for q, t in enumerate((52.4, 53.5, 54.5)):
        a.move(g.t(t), .7, {"torso.pitch": 16 + 5 * q, "head.nod": 22 + 4 * q}, ease="smooth")
        a.face(g.t(t) + .35, "sleep")
        a.move(g.t(t) + .8, .14, {"torso.pitch": 6, "head.nod": 2}, ease="out")
        a.face(g.t(t) + .8, "tired")
    a.face(g.t(fall) - .35, "sleep")
    a.move(g.t(fall) - .17, .17, {"torso.pitch": 53, "head.nod": 22, "arms.swing": (100, 100), "arms.raise": (34, 34)}, ease="in")
    a.spring_at(g.t(fall) - .2, ["torso", "head"], (5 / 30., .8))
    g.prop("chair", T[0], T[1] - .1), g.prop("cake_left", T[0], -3.95, 2.9, scale=.95)
    for i, x in enumerate((-14.4, -7.8)):
        g.prop("cake_plate", x, -3.4, 2.9)
    g.puff(fall, T[0], -3.6, 3.0, .28, 12, 1.9)
    k2 = g.pup("boss_controller", T[0] + 5.6, -6.2, 0, yaw=-20, size=.98, show=c)
    k2.set(c, look=.4, brow=6), k2.idle(1, 1.2)
    g.light("POINT", (-11, 3, 7), (-11, -5, 3), "#ffd9a0", [(45, 260), (60, 260)], radius=1.5)
    g.shot(c, tx=T[0] + .5, ty=-4, tz=3.9, dist=11.0, az=0, el=8, fov=44, drift=dict(dist=-.45))


# ------------------------------------------------------------------ scene 3: the Trophy
def trophy(g):
    g.S.look = MORNING
    x, y = MS
    boing = E[16] + .35
    put = word(16, "trophy")[0] + .1
    m = g.actor("milo", MILO, x - 3.0, y + .7, -46)
    A.pose(m, -1, {"rarm.swing": 84, "torso.pitch": 6, "head.nod": 4})
    A.pose(m, g.t(put) + .15, {"rarm.swing": 6, "torso.pitch": 0, "head.nod": 0})
    A.pose(m, g.t(put) + .6, "hips", face="smug")
    n = 8
    path = [(56.5 + (put - 56.5) * j / n, x - 1.3 + 1.3 * (j / n) ** 2, y + .1, 0, 3.6 - 1.8 * (j / n) ** 2) for j in range(n + 1)]
    path += [(boing - .42 + .03 * q, x + .09 * (-1) ** q, y, 7 * (-1) ** q, 1.8 + .06 * (q % 3)) for q in range(14)]
    g.prop("toy_trophy", x, y, 1.8, path=path, hide=boing)
    back(m, g.t(boing), x - 3.0, x - 6.0)
    A.pose(m, g.t(boing) + .02, {"arms.swing": (40, 40), "arms.raise": (56, 56), "torso.pitch": -10, "head.nod": -22}, face="shock")
    wh = boing + 1.0
    k = g.pup("boss_trophy", x + .4, y - .2, 1.75, yaw=-4, size=1.12, show=boing)
    k.boing(boing), k.idle(1, 1.2), k.go(boing + .4, boing + .6, look=.55, lookz=-.4, brow=12)
    k.set(wh - .12, whistle_out=0, whistle_puff=0, pitch=0, brow=12).set(wh, whistle_out=1, whistle_puff=1, pitch=12, brow=28), k.set(wh + .75, whistle_out=1, whistle_puff=.7, pitch=12), k.set(wh + .95, whistle_out=0, whistle_puff=0, pitch=2, brow=14)
    k.set(wh - .1, rarm_raise=0, rarm_swing=0).set(wh + .05, rarm_raise=20, rarm_swing=130), k.set(wh + .8, rarm_raise=20, rarm_swing=130), k.set(wh + 1.0, rarm_swing=0)
    k.layer(lambda v: {"roll": 3 * math.sin(60 * v), "sq": .03 * math.sin(75 * v)} if wh < v < wh + .75 else {})
    A.pose(m, g.t(wh) + .05, {"arms.swing": (150, 150), "arms.raise": (12, 12), "arms.twist": (0, 0), "torso.pitch": -14, "head.nod": 6, "head.tilt": 8}, face="pain")
    g.fx(wh, "impact", pos=(x + .2, y + 4.2, 6.2), radius=2.2, frames=4, n=9), g.fx(wh + .3, "impact", pos=(x + .2, y + 4.2, 6.2), radius=2.6, frames=4, n=9)
    c = g.shot(56.5, to=boing - .1, tx=x - 1.3, ty=y, tz=3.1, dist=10.0, az=-4, el=8, fov=42, move=dict(dist=8.4), drift=dict(dist=0))
    for ch, v in dict(tx=x - 1.3, tz=5.7, dist=19.0, el=3).items():
        c.key(g.t(boing) - .04, **{ch: c.ch[ch].sample(g.t(boing) - .04)}), c.key(g.t(boing) + .26, ease="out", **{ch: v})
    g.puff(boing + .02, x, y, 1.6, .9), g.fx(boing, "impact", pos=(x, y + 2, 5), radius=4.2, frames=3, n=11)
    g.alive(m)


def brush(g):
    X = -27.0
    b = word(17, "BRUSHING")[0] - .35 if any(w[0].startswith("BRUSH") for w in LINES[17]["words"]) else 64.6
    c = S[17.5] - .12
    g.prop("sink", X, -7.6)
    k = g.pup("boss_trophy", X + 4.2, -4.3, 0, yaw=-24, size=.98)
    k.idle(0, 1.4), k.talk(LINES[17]["words"], 1.9), k.set(60, brow=24, look=.6, lookz=-.4)
    k.layer(lambda v: {"rarm.swing": 100 + 45 * math.sin(2 * math.pi * 2.3 * v), "larm.swing": 100 - 45 * math.sin(2 * math.pi * 2.3 * v), "larm.raise": 24, "rarm.raise": 24})
    m = g.actor("milo", MILO, X - 2.6, -3.9, 14, "grin", hide=b)
    A.pose(m, -1, {"arms.swing": (30, 30)})

    @m.layer
    def knees(a, t):                                              # warming up on the spot
        s = math.sin(2 * math.pi * 2.6 * t)
        return {"lleg.swing": 42 * max(0, s), "rleg.swing": 42 * max(0, -s), "larm.swing": -50 * s, "rarm.swing": 50 * s, "root.z": .25 * abs(s)}
    f = g.actor("foamy", "fs_foam", X - 2.6, -3.9, 10, "shock", show=b)
    f.held = [["toothbrush", round(g.t(b), 3), 99.0]]
    A.pose(f, -1, {"rarm.swing": 93, "rarm.twist": 40, "rarm.raise": -4, "larm.swing": 40, "larm.raise": 20, "head.nod": -3})
    shake(f, 0, 99, {"rarm.twist": 1, "rarm.raise": .55, "head.turn": -.45, "torso.twist": .3}, 13, 6.2)
    for q in range(int((69.2 - b) / .11)):
        t = b + .1 + .11 * q
        g.fx(t, "dust", pos=(X - 2.6 + (1.5 + .5 * math.sin(q * 2.3)) * (1 if q % 2 else -1), -3.4, 3.1), n=4, spread=.8, size=.20, dur=.55)   # beside his face, never over his eyes
    for w, w0, w1 in LINES[17.5]["words"]:
        f.move(g.t(w0) - .03, .1, {"torso.pitch": 16, "head.nod": -14}, ease="out"), f.face(g.t(w0), "shock_a")
        f.move(g.t(w0) + .3, .16, {"torso.pitch": -4, "head.nod": 2}), f.face(g.t(w1), "shock")
    g.shot(62.2, tx=X + .8, ty=-5, tz=4.9, dist=16.5, az=0, el=4, fov=46, drift=dict(dist=-.6))
    g.shot(b, tx=X + .2, ty=-4.6, tz=4.7, dist=13.6, az=-6, el=4, fov=44, drift=dict(dist=-.6))
    g.shot(c, tx=X - 2.5, ty=-3.9, tz=4.35, dist=5.6, az=8, el=1, fov=42, drift=dict(dist=-.35))


def follow(g, c, a, t0, t1, dx=0.0, n=30):
    for j in range(n + 1):
        v = t0 + (t1 - t0) * j / n
        c.key(v, "linear", tx=a.world(v)["loc"][0] + dx)


def race(g):
    g.S.look = MORNING
    go = E[18]
    b, c = 71.42, 74.88
    line, finish = 26.0, -13.5
    g.prop("start_line", line - 1.2, 9.5, .09), g.prop("mailbox", finish - 1.6, 7.0, .05, yaw=0)
    m = g.actor("milo", MILO, line + .9, 11.3, 90, "smug", hide=c)
    G = g.actor("gran", "grandma", line + .9, 7.2, 90, "happy", hide=c)
    for a in (m, G):
        A.pose(a, -1, {"torso.pitch": 26, "head.nod": -22, "arms.swing": (40, -34), "lleg.swing": 34, "rleg.swing": -12})
    A.look(m, g.t(70.3), turn=28, nod=-16), m.face(g.t(70.3), "smug")
    k = g.pup("boss_trophy", line - 4.6, 5.0, 0, yaw=-24, size=1.0)
    k.idle(0, 1.2), k.set(69, look=-.5, brow=16, rarm_swing=150, rarm_raise=10), k.set(go - .05, rarm_swing=150).set(go + .1, rarm_swing=30)
    k.set(go - .12, whistle_out=0, whistle_puff=0).set(go, whistle_out=1, whistle_puff=1), k.set(go + .5, whistle_out=1, whistle_puff=.6)

    def run(a, t0, xs, y):
        """xs: [(time, x)]: running legs with exact positions."""
        a.spring["root.x"] = None
        a.ch["root.x"].keys = []
        for t, x in xs:
            a.key(g.t(t), {"root.x": x}, "linear")
        a.key(g.t(t0), {"torso.pitch": 26, "head.nod": -22, "lleg.swing": 34, "rleg.swing": -12, "arms.swing": (40, -34)}), a.key(g.t(t0) + .12, {"torso.pitch": 17, "head.nod": -13, "lleg.swing": 0, "rleg.swing": 0, "arms.swing": (0, 0)})

    def stride(a, t0, t1, hz, amp):
        @a.layer
        def fn(actor, t):
            if not g.t(t0) <= t <= g.t(t1):
                return {}
            s = math.sin(2 * math.pi * hz * t)
            return {"lleg.swing": amp * s, "rleg.swing": -amp * s, "larm.swing": -amp * 1.25 * s + 20, "rarm.swing": amp * 1.25 * s + 20, "root.z": .32 * abs(math.cos(2 * math.pi * hz * t))}
    v = 8.0
    run(m, go, [(69, line + .9), (go, line + .9), (c + 1.0, line + .9 - v * (c + 1.0 - go))], 11.3)
    stride(m, go, c, 3.0, 46)
    xm = lambda t: line + .9 - v * (t - go)
    pas = E[18.5] - .42
    run(G, go, [(69, line + .9), (go, line + .9), (go + .2, line + 1.4), (pas - .5, xm(pas - .5) + 11), (pas + .35, xm(pas + .35) - 9), (c, xm(c) - 24)], 7.2)
    stride(G, go, c, 3.6, 50)
    g.shot(69.2, tx=line - .6, ty=9, tz=3.7, dist=12.4, az=42, el=4, fov=44, drift=dict(dist=-.35))
    cam = g.shot(b, tx=0, ty=9.6, tz=3.9, dist=12.4, az=40, el=4, fov=44, drift=dict(dist=0))
    for t in (b, c):
        cam.key(g.t(t), "linear", tx=xm(t) - .4)
    for w, w0, w1 in LINES[18.5]["words"]:
        m.face(g.t(w0), "shock_a"), m.face(g.t(w1), "shock")
        m.move(g.t(w0) - .03, .1, {"head.nod": -24}, ease="out"), m.move(g.t(w0) + .25, .15, {"head.nod": -10})
    m.face(g.t(pas) + .3, "blank")
    for q in range(8):
        t = pas - .3 + .09 * q
        g.puff(t, xm(pas) + 8 - 2.6 * q * 1.4, 7.2, .1, .5, 5, 1.3)
    # the finish: Grandma has already won
    G2 = g.actor("gran2", "grandma", finish + 2.6, 9.0, -4, "joy", show=c)

    @G2.layer
    def dance(a, t):
        s, q = math.sin(2 * math.pi * 1.9 * t), math.sin(2 * math.pi * 3.8 * t)
        return {"root.z": .45 * abs(s), "torso.roll": 9 * s, "head.tilt": -9 * s, "lleg.raise": 10 * max(0, s), "rleg.raise": 10 * max(0, -s), "larm.raise": 10 * q, "rarm.raise": 10 * q, "root.yaw": 24 * s}
    A.pose(G2, 0, {"arms.swing": (165, 165), "arms.raise": (-32, -32)})
    m2 = g.actor("milo2", MILO, finish + 17, 10.0, 90, "tired", show=c)
    arr = g.t(c) + 1.15
    run(m2, 60, [(c, finish + 15), (c + 1.15, finish + 7.6), (99, finish + 7.6)], 10)
    stride(m2, c, c + 1.15, 2.7, 40)
    A.pose(m2, arr + .02, {"torso.pitch": 34, "head.nod": -4, "arms.swing": (42, 42), "arms.raise": (4, 4), "root.yaw": 40}, face="tired_o")
    shake(m2, arr + .2, 99, {"torso.pitch": 1, "head.nod": -.6}, 4, 2.4)
    g.fx(c + .1, "sparkle", pos=(finish + 2.4, 9, 7.6), n=9, area=2.4, size=.7, every=4)
    g.shot(c, tx=finish + 3.2, ty=9, tz=3.9, dist=13.4, az=4, el=5, fov=46, drift=dict(dist=-.4))


def alone(g):
    b, c = 79.3, 81.9
    k = g.pup("boss_trophy", 4.6, -1.5, 0, yaw=-10, size=1.2)
    k.idle(0), k.talk(LINES[20]["words"], .7)
    k.set(77.3, brow=20, look=.2, lookz=-.3, larm_raise=34, rarm_raise=34, larm_swing=-10, rarm_swing=-10)
    for j, a in enumerate((26, -26, 22, -20, 12, -6, 0)):
        k.set(77.45 + .24 * j, yaw=-10 + a)
    k.set(b - .02, x=4.6, y=-1.5, yaw=-10).set(b, x=7.6, y=-6.0, yaw=16)
    g.shot(77.3, tx=4.4, ty=-1.5, tz=6.2, dist=9.8, az=6, el=1, fov=46, drift=dict(dist=-.4))
    # everybody else goes home with the ball
    m = g.actor("milo", MILO, 2.4, 1.5, 62, "neutral", show=b, hide=c)
    A.pose(m, -1, {"arms.raise": (5, 5)})
    A.pose(m, g.t(b) + .9, {"rarm.swing": 62, "rarm.raise": 24, "head.nod": -4}, face="worriedsoft")
    A.pose(m, g.t(b) + 1.9, {"rarm.swing": 0, "rarm.raise": 4, "head.nod": 14, "torso.pitch": 5}, face="sadsoft")
    for i, (av, x, y) in enumerate((("kai", -3.6, 2.4), ("zoe", -4.4, -2.4), ("theo", -9.4, 2.8), ("ivy", -10.2, -2.0))):
        a = g.actor("kid%d" % i, av, x, y, 90, "neutral", show=b, hide=c)
        stroll(a, g.t(b) - .6, g.t(c) + .2, (x + 2.5, y), (x - 7.5, y - .5), 1.7 + .1 * i)
        if i == 0:
            a.held = [["soccer_ball", 0.0, 99.0]]
            A.pose(a, -.9, {"rarm.swing": 40, "rarm.raise": 26})
    g.shot(b, to=c, tx=-1.6, ty=0, tz=3.8, dist=17.5, az=-4, el=7, fov=46, move=dict(tx=.2, dist=18.6), drift=dict(dist=.2))
    # sits down. whistle.
    wh = E[22] + .45
    s = g.actor("sit", MILO, 0, .6, 0, "neutral", show=c)
    SI.sit(s, g.t(c) + .25, face="sadsoft")
    A.pose(s, g.t(c) + 1.1, {"arms.swing": (52, 52), "arms.raise": (8, 8), "torso.pitch": 10, "head.nod": 0})
    s.face(g.t(word(22, "But")[0]), "worriedsoft")
    k2 = k
    k2.set(c - .02, x=7.6, y=-6.0, yaw=16, brow=20, look=.2).set(c, x=8.0, y=-1.8, yaw=30, brow=10)
    k2.go(83.6, wh - .15, x=5.4, y=-.9, yaw=52, pitch=20, look=.6, lookz=-.9, brow=26)
    k2.set(wh - .12, whistle_out=0, whistle_puff=0).set(wh, whistle_out=1.2, whistle_puff=1.2), k2.set(wh + .8, whistle_out=1.2, whistle_puff=.8), k2.set(wh + 1.0, whistle_out=0, whistle_puff=0)
    k2.layer(lambda v: {"roll": 3 * math.sin(60 * v), "sq": .03 * math.sin(75 * v)} if wh < v < wh + .8 else {})
    A.pose(s, g.t(wh) + .02, {"arms.swing": (150, 150), "arms.raise": (14, 14), "torso.pitch": -4, "torso.roll": -20, "head.nod": 0, "head.tilt": -14}, face="pain")
    shake(s, g.t(wh), g.t(wh) + .8, {"head.tilt": 1, "torso.roll": .5}, 5, 11)
    g.fx(wh, "impact", pos=(1.6, .9, 4.4), radius=1.5, frames=4, n=9), g.fx(wh + .3, "impact", pos=(1.6, .9, 4.4), radius=1.9, frames=4, n=9)
    g.shot(c, tx=2.2, ty=0, tz=4.3, dist=15.5, az=0, el=5, fov=46, drift=dict(dist=-.5))


# ------------------------------------------------------------------ scene 4: Giant Milo
def own(g):
    g.S.look = MORNING
    x, y = MS
    boing = S[24] - 1.25
    b, c = 90.3, S[24] - .28
    d = 93.0
    up = word(23, "figured")[0]
    m = g.actor("milo", MILO, x - 2.9, y + .4, -50, "smug", hide=d)
    m.key(0, {"root.x": x - 2.9})
    A.pose(m, g.t(up) - .3, {"torso.pitch": 18, "arms.swing": (-30, -30), "head.nod": -10})
    t = g.t(up)
    m.spring["root.z"] = None
    for j in range(9):                                            # up onto the stand
        u = j / 8
        m.key(t + .42 * u, {"root.x": x - 2.9 + 2.9 * u, "root.y": y + .4 - .4 * u, "root.z": 1.78 * u + 5.2 * u * (1 - u)}, "linear")
    A.pose(m, t + .08, {"arms.swing": (130, 130), "arms.raise": (20, 20), "torso.pitch": -4})
    m.move(t + .2, .2, {"root.yaw": 0})
    A.pose(m, t + .5, "hips", face="smug")
    A.pose(m, g.t(word(23, "own")[0]) - .1, {"rarm.swing": 60, "rarm.twist": 74, "rarm.raise": 4, "head.nod": -8}, face="smug")   # thumb to his chest
    A.pose(m, g.t(boing) + .02, {"arms.swing": (40, 40), "arms.raise": (56, 56), "arms.twist": (0, 0), "torso.pitch": -6, "head.nod": -16}, face="shock")
    A.look(m, g.t(boing) + .5, turn=48, nod=-26)
    m.face(g.t(boing) + 1.3, "joy")
    big, gx, gy = 2.65, x - 7.6, y - 1.2
    G = g.actor("giant", GIANT, gx, gy, -6, "smug", show=boing, hide=d, size=lambda v: big * spring(v - boing, .16))
    A.pose(G, -1, "hips", face="smug")
    g.talk(G, 24, "smug", big=True)
    A.pose(G, g.t(S[24]) - .06, {"rarm.swing": 62, "rarm.twist": 74, "rarm.raise": 4, "head.nod": -6})
    G.face(g.t(d) - .02, "smug")
    g.shot(86.6, to=88.6, tx=x - 1.0, ty=y, tz=3.6, dist=11.5, az=-4, el=7, fov=44, move=dict(tz=4.8, dist=10.6), drift=dict(dist=-.3))
    g.shot(b, tx=x - 4.4, ty=y, tz=7.4, dist=22.5, az=0, el=2, fov=46, drift=dict(dist=-.4))
    g.puff(boing + .02, gx, gy, .3, 1.1, 12, 5), g.fx(boing, "impact", pos=(gx, gy + 3, 7), radius=6, frames=3, n=11)
    g.shot(c, tx=gx, ty=gy, tz=11.4, dist=13.5, az=-5, el=-14, fov=46, drift=dict(dist=-.5))
    # fist bump
    bump = E[25] + .3
    f = g.actor("milo2", MILO, x, y, 62, "joy", show=d)
    f.key(-1, {"root.z": 1.78})
    f.spring["root.z"] = None
    g.talk(f, 25, "happy", rest="joy")
    A.pose(f, -1, {"arms.swing": (10, 10), "head.nod": -20})
    A.pose(f, g.t(bump) - .45, {"rarm.swing": 60, "torso.twist": -14})
    f.move(g.t(bump) - .1, .1, {"rarm.swing": 104, "rarm.twist": -6, "torso.twist": 12}, ease="in")
    G2 = g.actor("giant2", GIANT, x - 7.4, y - 1.0, -52, "smug", show=d, size=big)
    A.pose(G2, -1, {"arms.swing": (4, 4), "arms.raise": (6, 6), "head.nod": 12})
    A.pose(G2, g.t(bump) - .6, {"rarm.swing": -22, "torso.pitch": 12, "head.nod": 10})
    G2.move(g.t(bump) - .12, .12, {"rarm.swing": 40, "torso.pitch": 16}, ease="in")
    A.pose(G2, g.t(bump) + .7, {"rarm.swing": 0, "torso.pitch": 0, "head.nod": 14})
    fall = E[25] + .75                                            # lands on the grass
    t0 = g.t(bump) + .02
    f.face(t0, "shock"), f.face(g.t(fall), "dizzy")
    n = 8
    for j in range(n + 1):
        u = j / n
        f.key(t0 + (g.t(fall) - t0) * u, {"root.x": x + 4.4 * u, "root.z": 1.78 * (1 - u) + 4.6 * u * (1 - u)}, "linear")
    f.move(t0, .30, {"torso.pitch": -88, "arms.swing": (100, 100), "arms.raise": (40, 40), "legs.swing": (-52, -40), "head.nod": 0}, ease="smooth")
    f.move(g.t(fall), .15, {"torso.pitch": -90, "legs.swing": (-88, -80), "arms.swing": (20, 20), "arms.raise": (70, 70)})
    g.fx(bump, "impact", pos=(x - 2.0, y + 1, 5.6), radius=2.2, frames=3, n=9), g.puff(fall, x + 5, y, .2, .7, 10, 3)
    g.shot(d, tx=x - 2.4, ty=y, tz=7.2, dist=22.5, az=6, el=3, fov=46, drift=dict(dist=-.5))
    g.alive(m, G)


def line(g):                                                      # he cut the lunch line
    big = 1.95
    y = -2.6
    for i, (av, x) in enumerate((("kai", 1.4), ("zoe", 4.4), (MILO, 7.2), ("theo", 10.0))):
        a = g.actor("kid%d" % i, av, x, y, 62, "shock" if i else "worriedsoft")
        A.pose(a, -1, {"arms.swing": (74, 74), "arms.twist": (8, 8), "head.nod": -16})
        a.held = [["lunch_tray", 0.0, 99.0]]
        a.move(.35, .2, {"root.x": x + 1.0, "torso.roll": -9})
    G = g.actor("giant", GIANT, -9, y + .5, 40, "smug", size=big)
    G.spring["root.x"] = None
    for t, x in ((0, -9.5), (.42, -3.4), (3, -3.4)):
        G.key(t, {"root.x": x}, "out")
    A.pose(G, 0, {"arms.swing": (40, 40), "head.tilt": 6})
    A.pose(G, .5, "hips", face="smug")
    l = g.actor("cook", "lunchlady", .5, -8.6, 0, "shock")
    g.shot(g.T0, tx=1.2, ty=-3, tz=5.6, dist=16.5, az=10, el=3, fov=48, drift=dict(dist=-.6))


def best(g):                                                      # he took the best seat
    big = 1.95
    g.pup("couch", CX, CY)
    G = g.actor("giant", GIANT, CX + .9, CY, 0, "smug", size=big)
    seat(G, CX + .9, CY + .1, 0, 2.08 / big)
    A.pose(G, -1, {"arms.raise": (74, 74), "arms.swing": (12, 12), "head.nod": -6})
    m = g.actor("milo", MILO, CX - 5.0, CY + 2.9, 0, "sus")
    SI.sit(m, -3, face="sus")
    A.pose(m, -1, {"arms.swing": (52, 52), "arms.raise": (8, 8)}), A.look(m, .3, turn=-34, nod=-22)
    s = g.actor("sis", SIS, CX + 6.4, CY + 3.0, 0, "worriedsoft", size=.74)
    SI.sit(s, -3, face="worriedsoft")
    A.look(s, .4, turn=36, nod=-24)
    g.shot(g.T0, tx=CX + .6, ty=CY + 1, tz=5.4, dist=16.8, az=0, el=5, fov=46, drift=dict(dist=-.6))


def cookie(g):
    g.S.look = MORNING
    big = 2.65
    b, c, d, e = 102.22, 103.72, 104.80, 106.62
    gx, gy, sx, sy = 3.2, -1.2, 9.6, 3.2
    take = word(26, "took", 1)[0] + .1
    G = g.actor("giant", GIANT, gx, gy, -50, "smug", size=big)
    A.pose(G, -1, {"arms.swing": (6, 6), "torso.pitch": 14, "head.nod": 14})
    A.pose(G, g.t(take) - .15, {"rarm.swing": 34, "torso.pitch": 24, "head.nod": 12})
    A.pose(G, g.t(take) + .3, {"rarm.swing": 98, "torso.pitch": 0, "head.nod": 16})
    G.held = [["cookie", round(g.t(take), 3), round(g.t(E[30]) + .46, 3)]]
    s = g.actor("sis", SIS, sx, sy, 12, "happy", hide=b, size=.74)
    A.pose(s, -1, {"rarm.swing": 92, "rarm.raise": -6, "larm.swing": 20})
    s.held = [["cookie", 0.0, round(g.t(take), 3)]]
    s.face(g.t(take) + .05, "shock"), s.face(g.t(take) + .5, "tearysoft")
    A.look(s, g.t(take) + .2, turn=20, nod=-24)
    A.pose(s, g.t(word(26, "last")[0]), {"rarm.swing": 14, "head.nod": 2, "head.turn": 0})
    for q in range(14):                                           # her lip shakes
        s.face(g.t(word(26, "sister's")[0]) + .2 + .11 * q, "tearysoft_b" if q % 2 else "tearysoft")
    cam = g.shot(99.6, tx=5.6, ty=0, tz=7.2, dist=22, az=2, el=3, fov=46, drift=dict(dist=0))
    t = g.t(word(26, "little")[0])
    for ch, v in dict(tx=sx, ty=sy, tz=3.05, dist=5.2, el=2).items():
        cam.key(t, **{ch: cam.ch[ch].sample(t)}), cam.key(g.t(b) - .4, ease="smooth", **{ch: v})
    # way, way up
    mx, my = 9.0, 4.2
    m = g.actor("milo", MILO, mx, my, 46, "angry", show=b)
    A.pose(m, -1, {"arms.swing": (14, 14), "arms.raise": (8, 8), "head.nod": -34, "torso.pitch": -8})
    g.talk(m, 27, "angry", big=True)
    A.pose(m, g.t(word(27, "GIVE")[0]) - .05, {"arms.swing": (100, 100), "arms.raise": (18, 18), "torso.pitch": -14})
    A.pose(G, g.t(b) - .05, {"rarm.swing": 98, "head.nod": 18, "torso.pitch": 4})
    g.shot(b, tx=mx - .3, ty=my, tz=3.7, dist=8.4, az=26, el=33, fov=46, drift=dict(dist=-.5))
    # Make me.
    A.pose(G, g.t(c) - .3, "arms_crossed", face="smug")
    G.move(g.t(c) - .35, .1, {"root.yaw": -16})
    g.talk(G, 28, "smug", big=True)
    g.shot(c, tx=gx, ty=gy, tz=11.2, dist=13.4, az=-10, el=-16, fov=46, drift=dict(dist=-.4))
    # I AM YOU!
    st = S[29] - .12
    m.key(g.t(d) - .02, {"root.yaw": 46}), m.key(g.t(d), {"root.yaw": 30})
    m.key(g.t(d) - .02, {"rleg.swing": 0}), m.key(g.t(d), {"rleg.swing": 52}), m.key(g.t(st) - .02, {"rleg.swing": 52}), m.key(g.t(st) + .05, {"rleg.swing": 0}, "in")
    A.pose(m, g.t(st) + .03, {"arms.swing": (-22, -22), "arms.raise": (22, 22), "torso.pitch": 12, "head.nod": -34}, face="angry")
    g.talk(m, 29, "angry", big=True)
    g.puff(st + .06, mx, my, .1, .6, 9, 2.4)
    A.pose(m, g.t(word(29, "YOU")[0]) - .06, {"rarm.swing": 80, "rarm.raise": 30})
    g.shot(d, tx=mx - .1, ty=my, tz=3.9, dist=8.2, az=-6, el=-2, fov=44, drift=dict(dist=-.4))
    # Exactly. (crunch)
    A.pose(G, g.t(e) - .3, {"arms.swing": (6, 92), "arms.raise": (4, 4), "arms.twist": (0, 0), "head.nod": 12, "head.tilt": 0, "torso.roll": 0}, face="smug")
    g.talk(G, 30, "smug", big=True)
    bite = E[30] + .45
    A.pose(G, g.t(bite) - .22, {"rarm.swing": 114, "rarm.twist": 52, "rarm.raise": -6, "head.nod": 6}, face="smug_a")
    G.face(g.t(bite), "smug")
    A.pose(G, g.t(bite) + .5, {"rarm.swing": 8, "rarm.twist": 0, "rarm.raise": 4, "head.nod": 6})
    fw = (gx + .9, gy + 3.2, 11.0)
    g.fx(bite, "dust", pos=fw, n=9, spread=1.7, size=.16, dur=.55)
    A.pose(m, g.t(e) - .05, {"rarm.swing": 6, "arms.raise": (5, 5), "torso.pitch": 0, "head.nod": -30}, face="blank")
    m.face(g.t(bite) + .5, "sadsoft")
    A.look(m, g.t(bite) + .8, turn=0, nod=10)
    g.shot(e, tx=gx + 1.6, ty=gy, tz=7.4, dist=21.5, az=-14, el=-3, fov=46, drift=dict(dist=-.3))
    g.alive(G, m)


STEPS = (12.0, -2.55)                                             # Milo's porch step


def worst(g):
    g.S.look = QUIET
    m = g.actor("milo", MILO, STEPS[0], STEPS[1], 0, "sadsoft")
    seat(m, STEPS[0], STEPS[1], 0, .5, "sadsoft")
    A.pose(m, -1, {"arms.swing": (56, 56), "arms.raise": (4, 4), "torso.pitch": 14, "head.nod": 6})
    A.look(m, g.t(S[31]) + .2, turn=0, nod=-4)
    m.face(g.t(E[31]) + .3, "sadsoft")
    m.move(g.t(E[31]) + .2, .4, {"head.nod": 8})
    g.shot(109.6, to=112.8, tx=STEPS[0] - .8, ty=STEPS[1], tz=3.4, dist=11.5, az=4, el=6, fov=44, move=dict(tx=STEPS[0], dist=7.4, tz=2.9), drift=dict(dist=0))
    g.alive(m)


# ------------------------------------------------------------------ scene 5: Ruby
def knee(g, a, x, y, t0, t1, first=E[31] + .9, every=.55):
    """The ball pops up off her knee on every beat."""
    z0, h = 3.45, 1.35
    path = []
    t = first - every
    while t < t1 + every:
        for j in range(8):
            u = j / 8
            path.append((t + every * u, x + 1.25, y + 1.25, 40 * (t - first) / every + 40 * u, z0 + h * 4 * u * (1 - u), 0))
        t += every
    path = [p for p in path if t0 - .05 <= p[0] <= t1 + .1]
    g.prop("soccer_ball", x + 1.25, y + 1.25, z0, path=path, show=t0, hide=t1, scale=.85)

    @a.layer
    def kick(actor, t):
        p = ((t + g.T0 - first) / every) % 1
        k = max(0, 1 - min(p, 1 - p) / .28)
        return {"rleg.swing": 66 * k ** .7, "rleg.raise": 16 * k, "torso.pitch": -4 * k, "head.nod": 5 - 14 * math.sin(math.pi * p), "larm.raise": 8 * k, "rarm.raise": 8 * k}
    A.pose(a, -1, {"arms.swing": (24, 24), "arms.raise": (22, 22)})


def ruby(g):
    g.S.look = GOLDEN
    a0, a1, b, c = 112.8, 114.52, 116.55, 118.0
    rx, ry = -11.2, 2.2
    r = g.actor("ruby", RUBY, rx, ry, 6, "happy")
    r.face(0, "happy")
    knee(g, r, rx, ry, a0, 121.5)
    g.shot(a0, tx=rx + .4, ty=ry, tz=3.5, dist=10.2, az=-8, el=5, fov=44, drift=dict(dist=-.3))
    m = g.actor("milo", MILO, 3.9, 2.0, 86, "sus")
    A.pose(m, -1, {"torso.pitch": 12, "head.nod": -8})
    m.face(g.t(a1) + .7, "shock"), m.face(g.t(c), "sus")
    m.move(g.t(a1) + .3, 1.1, {"torso.pitch": 20, "root.x": 3.2}, ease="smooth")
    A.pose(m, g.t(c) + .2, {"torso.pitch": 2, "head.nod": -2, "root.yaw": 82})
    A.pose(m, g.t(word(32, "normal")[0]) - .2, {"rarm.swing": 118, "rarm.twist": 42, "head.tilt": 10}, face="sus")
    g.shot(a1, tx=3.0, ty=2, tz=4.3, dist=6.4, az=48, el=3, fov=42, drift=dict(dist=-.4))
    g.shot(b, tx=rx + .4, ty=ry, tz=3.9, dist=8.0, az=14, el=2, fov=44, drift=dict(dist=-.3))
    g.prop("toy_controller", rx - 3.4, -3.2, .52, yaw=20, scale=1.15)
    g.shot(c, to=121.2, tx=-9.5, ty=0, tz=3.3, dist=12.5, az=10, el=8, fov=44, move=dict(tx=-7.2, dist=16.5, tz=3.9), drift=dict(dist=0))


def twoshot(g, mface="sus", rface="happy", ball=True, yaw=(56, -52)):
    """Milo (screen left) and Ruby either side of her First Spot."""
    m = g.actor("milo", MILO, RS[0] + 3.4, RS[1] + .6, yaw[0], mface)
    r = g.actor("ruby", RUBY, RS[0] - 3.4, RS[1] + .6, yaw[1], rface)
    if ball:
        r.held = [["ball_hip", 0.0, 99.0]]
        A.pose(r, -1, {"rarm.swing": 14, "rarm.raise": 26, "larm.swing": 6})
    return m, r


def where(g):
    g.S.look = GOLDEN
    b, c = 124.28, 128.05
    m, r = twoshot(g)
    A.look(m, 0, turn=0, nod=0)
    g.talk(m, 33, "sus", rest="sus")
    A.pose(m, g.t(S[33]) + .05, "shrug", face="sus")
    pt = g.t(word(33, "Your")[0]) - .1
    A.pose(m, pt, {"rarm.swing": 62, "rarm.raise": 4, "arms.twist": (0, 0), "larm.swing": 4, "larm.raise": 5, "torso.roll": 0, "torso.pitch": 7, "head.nod": 14, "head.tilt": 0})
    A.look(r, .1, turn=0, nod=0)
    A.look(r, pt + .2, turn=14, nod=14)
    A.look(r, g.t(E[33]), turn=0, nod=0)
    g.shot(121.4, tx=RS[0], ty=1.4, tz=3.5, dist=12.2, az=0, el=6, fov=44, drift=dict(dist=-.4))
    r2 = r
    g.talk(r2, 34, "happy")
    r2.key(g.t(b) - .02, {"root.yaw": -58}), r2.key(g.t(b), {"root.yaw": -26})
    A.pose(r2, g.t(word(34, "I")[0]) - .1, {"larm.raise": 34, "larm.swing": 12, "larm.twist": -20, "head.tilt": 8})
    A.pose(r2, g.t(E[34]) + .1, {"larm.raise": 5, "larm.swing": 6, "larm.twist": 0, "head.tilt": 0})
    g.shot(b, tx=RS[0] - 3.2, ty=1.6, tz=4.25, dist=6.9, az=8, el=2, fov=42, drift=dict(dist=-.3))
    # looks under the stand
    m2 = m
    t = g.t(c)
    m2.move(t - .02, .02, {"root.x": RS[0] + 3.0, "root.yaw": 82})
    A.pose(m2, t + .06, {"torso.pitch": 68, "legs.swing": (66, 60), "arms.swing": (50, 50), "head.nod": -16, "head.tilt": 12, "head.turn": 0, "rarm.twist": 0, "rarm.raise": 4}, face="sus")
    g.talk(m2, 35, "sus")
    r2.key(t - .02, {"root.yaw": -26}), r2.key(t, {"root.yaw": -50})
    A.look(r2, t + .2, turn=0, nod=16)
    g.shot(c, tx=RS[0] + .2, ty=1.4, tz=2.9, dist=10.4, az=4, el=5, fov=44, drift=dict(dist=-.4))
    g.alive(m, r)


def sun(g):
    g.S.look = GOLDEN
    b = word(36, "He")[0] - .15
    c = 133.05
    glow = E[36] + .25
    m, r = twoshot(g, "neutral")
    r.key(-1, {"root.yaw": -36}), m.key(-1, {"root.yaw": 58})
    g.talk(r, 36, "happy")
    A.pose(r, g.t(word(36, "fit")[0]) - .1, {"larm.swing": 58, "larm.raise": 10, "head.tilt": 6})
    A.look(m, 0, turn=0, nod=6)
    g.shot(129.4, tx=RS[0] - 2.6, ty=1.6, tz=4.0, dist=7.6, az=10, el=3, fov=42, drift=dict(dist=-.3))
    A.pose(r, g.t(b) + .1, {"larm.swing": 8, "larm.raise": 138, "larm.twist": 0, "head.nod": -34, "torso.pitch": -8, "head.tilt": 0})
    A.pose(m, g.t(b) + .5, {"head.nod": -34, "torso.pitch": -8}, face="shock_o")
    m.face(g.t(glow) + .3, "happy"), r.face(g.t(glow) + .3, "joy")
    g.prop("sun_disc", 20, -260, 330, scale=30)
    g.light("SUN", (-30, 60, 60), (0, 0, 0), "#ffcf7a", [(129, 0), (b, 0), (glow + .9, 2.4), (140, 2.4)], angle=4)
    g.shot(b, to=c, tx=RS[0], ty=1.4, tz=4.4, dist=13.0, az=0, el=2, fov=46, move=dict(dist=11.6), drift=dict(dist=-.2))
    g.shot(c, to=134.5, tx=RS[0] + 1.5, ty=0, tz=21, dist=21, az=0, el=-50, fov=50, move=dict(tz=22, el=-53), drift=dict(tz=.3))
    g.shot(134.5, tx=RS[0], ty=1.4, tz=3.9, dist=11.6, az=-3, el=2, fov=46, drift=dict(dist=.5, tz=.15))
    for q in range(3):
        g.fx(134.5 + .4 * q, "sparkle", pos=(RS[0], 1, 6.6), n=6, area=3.6, size=.5, every=5)
    g.alive(m, r)


def pray(g):
    g.S.look = GOLDEN
    b, c = word(37, "I", 1)[0] - .15, word(37, "And")[0] - .12
    sx, sy = -12.0, -2.55
    r = g.actor("ruby", RUBY, sx, sy, 0, "pray", hide=b)          # praying on the porch step
    seat(r, sx, sy, 0, .5, "pray")
    A.pose(r, -1, {"arms.swing": (78, 78), "arms.twist": (54, 54), "torso.pitch": 10, "head.nod": 8})
    g.shot(136.05, tx=sx, ty=sy, tz=3.0, dist=8.4, az=-14, el=5, fov=42, drift=dict(dist=-.35))
    r2 = g.actor("ruby2", RUBY, sx + 1, sy, 0, "happy", show=b, hide=c)
    seat(r2, sx + 1, sy, 0, .5, "happy")
    r2.held = [["bible", round(g.t(b), 3), 99.0]]
    A.pose(r2, -1, {"arms.swing": (90, 90), "arms.twist": (40, 48), "torso.pitch": 8, "head.nod": 8})
    r2.move(g.t(b) + 1.0, .5, {"head.turn": 9}), r2.move(g.t(b) + 1.8, .4, {"head.turn": -8})
    g.shot(b, tx=sx + 1, ty=sy + .5, tz=2.7, dist=8.4, az=14, el=19, fov=42, drift=dict(dist=-.35))
    # hands her swing to a smaller kid
    wx, wy = -25.0, 2.4
    g.prop("swing_set", wx, wy)
    h = g.t(c)
    r3 = g.actor("ruby3", RUBY, wx + 2.2, wy, 0, "happy", show=c)
    seat(r3, wx + 2.2, wy, 0, 1.66, "happy")
    A.pose(r3, -1, {"arms.swing": (150, 150), "arms.raise": (6, 6)})
    k = g.actor("small", "theo", wx - 4.2, wy + 3.2, 0, "sadsoft", show=c, size=.72)
    k.key(-1, {"root.yaw": -70})
    A.pose(k, -1, {"arms.swing": (10, 10), "head.nod": -8})
    t1 = h + .75
    A.look(r3, h + .3, turn=40, nod=0)
    A.look(r3, t1 + .5, turn=0, nod=-18)
    ask = g.t(word(37, "God", 0)[0]) - .15
    r3.face(ask, "pray"), A.look(r3, ask, turn=0, nod=12)
    dcut = g.t(E[37]) - 1.5
    r3.face(dcut, "happy")
    r3.visible.append((dcut, False))
    r4 = g.actor("ruby4", RUBY, wx + 8.3, wy + 2.4, 58, "happy", show=c)
    r4.visible = [(0.0, False), (dcut, True)]
    A.pose(r4, dcut - .2, {"larm.swing": 70, "larm.raise": 30, "torso.pitch": 6}, face="happy")
    k.visible.append((dcut, False))
    k2 = g.actor("small2", "theo", wx + 2.2, wy, 0, "joy", show=c, size=.72)
    k2.visible = [(0.0, False), (dcut, True)]
    seat(k2, wx + 2.2, wy, 0, 1.66 / .72, "joy")
    A.pose(k2, -1, {"arms.swing": (150, 150), "arms.raise": (6, 6)})
    shake(k2, 0, 99, {"legs.swing": 1, "torso.pitch": -.6}, 14, .8)
    g.shot(c, tx=wx + .4, ty=wy, tz=3.7, dist=13.5, az=-6, el=6, fov=46, drift=dict(dist=-.45))
    g.shot(dcut + g.T0, tx=wx + 4.6, ty=wy, tz=3.6, dist=12.4, az=-10, el=5, fov=44, drift=dict(dist=-.4))
    g.alive(r, r2, k)


def test(g):
    g.S.look = GOLDEN
    b, c = 148.6, 151.55
    m, r = twoshot(g, "happy", ball=False)
    m.key(-1, {"root.x": RS[0] + 2.7})
    g.talk(m, 38, "happy", rest="happy")
    m.move(g.t(S[38]) - .1, 1.2, {"torso.pitch": 15, "head.nod": -8}, ease="smooth")
    A.look(r, 0, turn=0, nod=0)
    g.shot(146.4, tx=RS[0] + .1, ty=1.5, tz=4.1, dist=10.4, az=17, el=3, fov=44, drift=dict(dist=-.5))
    r.key(g.t(b) - .02, {"root.yaw": -58}), r.key(g.t(b), {"root.yaw": -14})
    up = g.t(word(39, "got")[0]) - .1
    r.held = [["spelling_test", round(up + .05, 3), 99.0]]
    A.pose(r, g.t(b) - .05, {"rarm.swing": 20})
    A.pose(r, up, {"rarm.swing": 101, "rarm.raise": 4, "head.tilt": 6})
    g.talk(r, 39, "happy", rest="happy")
    g.shot(b, tx=RS[0] - 2.9, ty=2.2, tz=4.0, dist=8.4, az=-2, el=2, fov=42, drift=dict(dist=-.5))
    m.key(g.t(c) - .02, {"root.yaw": 72, "torso.pitch": 15}), m.key(g.t(c), {"root.yaw": 40, "torso.pitch": 0})
    m.face(g.t(c), "neutral")
    A.pose(m, g.t(S[40]) - .03, {"torso.pitch": -12, "arms.raise": (22, 22), "arms.swing": (50, 50), "head.tilt": 14, "head.nod": 4}, face="pain")
    g.shot(c, tx=RS[0] + 2.7, ty=1.5, tz=4.2, dist=6.2, az=-6, el=2, fov=42, drift=dict(dist=-.3))
    g.alive(r)


def loved(g):
    g.S.look = GOLDEN
    b, c = word(41, "before")[0] - .12, word(41, "Did")[0] - .15
    d, e = S[42] - .42, 163.98
    m, r = twoshot(g, "neutral", ball=False)
    r.key(-1, {"root.yaw": -30})
    A.pose(r, -1, {"rarm.swing": 30, "rarm.raise": 6})
    g.talk(r, 41, "happy")
    A.pose(r, g.t(word(41, "loved")[0]) - .2, {"larm.swing": 74, "larm.twist": 60, "larm.raise": -4, "head.tilt": 6})   # hand on her heart
    A.pose(r, g.t(b), {"larm.swing": 8, "larm.twist": 0, "larm.raise": 5, "head.tilt": 0})
    g.shot(152.9, tx=RS[0] - 3.0, ty=1.6, tz=4.1, dist=7.4, az=6, el=2, fov=42, drift=dict(dist=-.28))
    A.look(m, g.t(b) - .2, turn=0, nod=2)
    m.face(g.t(b) + .6, "happy")
    g.shot(b, tx=RS[0] + 2.4, ty=1.5, tz=4.2, dist=7.4, az=24, el=2, fov=42, drift=dict(dist=-.3))
    m.face(g.t(c), "neutral")
    r.key(g.t(c) - .02, {"root.yaw": -30}), r.key(g.t(c), {"root.yaw": -66})
    A.pose(r, g.t(word(41, "trophy")[0]) - .2, {"rarm.swing": 98, "rarm.twist": 26, "rarm.raise": 4})
    m.move(g.t(word(41, "ever")[0]) if any(w[0].startswith("ever") and w[1] > c for w in LINES[41]["words"]) else g.t(E[41]) - .3, .25, {"head.turn": -68, "torso.twist": -22})
    g.shot(c, tx=RS[0] + .2, ty=1.2, tz=3.9, dist=11.6, az=6, el=4, fov=44, drift=dict(dist=-.4))
    up, down = S[42] - .3, E[42] + .25
    k = g.pup("boss_trophy", 0, -8.9, -8, yaw=-4, size=.86)
    k.set(up - .02, z=-7.6), k.set(up + .16, z=1.0), k.set(up + .26, z=.55), k.set(down, z=.55), k.go(down, down + .34, "in", z=-7.8)
    k.set(up, larm_raise=16, rarm_raise=16, look=.1, brow=6)
    for j, y in enumerate((16, -16, 12, 0)):
        k.set(S[42] - .02 + .14 * j, yaw=y)
    g.shot(d, tx=0, ty=-7, tz=5.6, dist=11.6, az=0, el=2, fov=44, drift=dict(dist=-.3))
    r5, m5 = r, m
    m5.key(g.t(e) - .02, {"head.turn": -68, "torso.twist": -22, "root.yaw": 72}), m5.key(g.t(e), {"head.turn": 0, "torso.twist": 0, "root.yaw": 34})
    m5.face(g.t(e), "sadsoft"), A.look(m5, g.t(e) + .3, turn=0, nod=12)
    A.pose(r5, g.t(e) - .1, {"rarm.swing": 6, "rarm.twist": 0, "rarm.raise": 5})
    r5.key(g.t(e) - .02, {"root.yaw": -66}), r5.key(g.t(e), {"root.yaw": -46})
    g.shot(e, tx=RS[0] + .6, ty=1.4, tz=3.9, dist=10.2, az=0, el=4, fov=44, drift=dict(dist=-.35))
    g.alive(m, r)


# ------------------------------------------------------------------ scene 6: the turn
def turn(g):
    g.S.look = QUIET
    b = 168.05
    mx, my = STEPS[0] - 1.9, STEPS[1]
    m = g.actor("milo", MILO, mx, my, 0, "sadsoft")
    seat(m, mx, my, 0, .5, "sadsoft")
    A.pose(m, -1, {"arms.swing": (56, 56), "arms.raise": (4, 4), "torso.pitch": 10, "head.nod": 6, "head.turn": 30, "torso.twist": 10})
    g.talk(m, 43, "sadsoft")
    g.shot(165.7, tx=mx - 1.0, ty=my + 1, tz=3.0, dist=9.4, az=-26, el=7, fov=44, drift=dict(dist=-.35))
    r = g.actor("ruby", RUBY, mx + 7.4, my + 3.2, 90, "happy", show=b)
    W.walk(r, g.t(b) - .5, mx + 4.25, my + 1.3, gait="walk")
    W.release(r, g.t(b) + .55)
    SI.sit(r, g.t(b) + .55, seat=dict(h=.5, x=mx + 4.25, y=my, yaw=0, box=False), face="happy")
    A.pose(r, g.t(b) + 1.5, {"arms.swing": (50, 50), "arms.raise": (4, 4), "torso.pitch": 6})
    A.look(r, g.t(b) + 1.35, turn=36, nod=2)
    g.talk(r, 44, "happy")
    A.look(m, g.t(S[44]) - .1, turn=-34, nod=0)
    m.move(g.t(S[44]) - .1, .3, {"torso.twist": -6})
    m.face(g.t(word(44, "now")[1]) + .1, "happy")
    g.shot(b, tx=mx + 2.1, ty=my, tz=3.2, dist=10, az=0, el=5, fov=44, drift=dict(dist=-.3))
    g.alive(m)


def prayer(g):
    g.S.look = QUIET
    b = word(45, "I", 1)[0] - .35
    mx, my = STEPS[0] - 1.9, STEPS[1]
    m = g.actor("milo", MILO, mx, my, 0, "pray")
    r = g.actor("ruby", RUBY, mx + 4.25, my, 0, "pray")
    for a, nod in ((m, 14), (r, 14)):
        seat(a, a.value("root.x", 0), my, 0, .5, "pray")
        A.pose(a, -1, {"arms.swing": (76, 76), "arms.twist": (54, 54), "torso.pitch": 11, "head.nod": nod - 14})
        a.move(.1, .7, {"head.nod": nod - 4}, ease="smooth")
    for w, w0, w1 in LINES[45]["words"]:
        m.face(g.t(w0), "pray_o"), m.face(g.t(max(w0 + .1, w1 - .06)), "pray")
    g.light("SPOT", (mx + 16, 26, 26), (mx, my, 3), "#ffd48a", [(172, 0), (174.5, 3000), (180, 15000), (185, 15000)], spread=30, radius=2)
    g.shot(172.4, to=b, tx=mx + 2.1, ty=my, tz=3.0, dist=11.5, az=0, el=6, fov=44, move=dict(dist=8.2, tz=2.9), ease="linear", drift=dict(dist=-.2))
    g.shot(b, to=183.9, tx=mx + .2, ty=my, tz=2.9, dist=6.6, az=16, el=1, fov=42, move=dict(dist=5.4), ease="linear", drift=dict(dist=0))


def small(g):
    g.S.look = GOLDEN
    p1, p2 = E[46] + .35, E[46] + 1.05
    b, c = 187.95, S[48] - .22
    k = g.pup("boss_controller", 10.8, 1.4, 0, yaw=-10, size=1.2, hide=p1)
    q = g.pup("boss_trophy", 3.4, 1.4, 0, yaw=8, size=1.05, hide=p2)
    k.idle(0), q.idle(2)
    for z in (k, q):
        z.set(183, brow=10), z.go(185.0, 185.6, brow=-22, browz=.2, look=.2)
    k.set(184, look=0), q.set(p1, look=0).set(p1 + .15, look=-.8)
    k.layer(lambda v: {"roll": 2 * math.sin(50 * v)} if p1 - .5 < v < p1 else {}), q.layer(lambda v: {"roll": 2 * math.sin(50 * v)} if p2 - .4 < v < p2 else {})
    k.pop(p1), q.pop(p2)
    g.prop("toy_controller", 10.8, 2.2, .02, yaw=-14, show=p1), g.prop("toy_trophy", 3.4, 2.2, 0, yaw=8, show=p2)
    for t, x in ((p1, 10.8), (p2, 3.4)):
        g.puff(t - .02, x, 1.8, .6, .9, 12, 3.4), g.fx(t, "impact", pos=(x, 3, 2.6), radius=3, frames=3, n=10), g.fx(t + .1, "sparkle", pos=(x, 3, 2), n=5, area=1.2, size=.5)
    cam = g.shot(183.9, tx=7.2, ty=1.4, tz=4.7, dist=17.5, az=0, el=6, fov=46, drift=dict(dist=0))
    for ch, v in dict(tz=2.6, dist=13.5, el=9).items():
        cam.key(g.t(p2) + .1, **{ch: cam.ch[ch].sample(0)}), cam.key(g.t(p2) + .8, **{ch: v})
    # Giant Milo shrinks to the size of a grape on Milo's hand-high stand
    w = LINES[47]["words"]
    s0, s1 = S[47] - .1, E[47] + .1
    top = 1.78

    def sz(v):
        u = min(1, max(0, (v - s0) / (s1 - s0)))
        u = u * u * (3 - 2 * u)
        return 2.3 * (.115 / 2.3) ** u
    pop = E[48] + .55
    x, y = MS
    G = g.actor("giant", GIANT, x, y, 0, "smug", show=b, hide=pop, size=sz, floor=top)
    G.key(-1, {"root.z": top})
    A.pose(G, -1, "hips", face="smug")
    A.pose(G, g.t(s0) + .1, {"arms.swing": (60, 60), "arms.raise": (40, 40), "arms.twist": (0, 0), "head.nod": 4, "torso.roll": 0}, face="shock")
    for _, w0, w1 in w:
        G.face(g.t(w0), "shock_a"), G.face(g.t(w1), "shock")
    G.face(g.t(E[47]) + .1, "worriedsoft")
    A.look(G, g.t(E[47]) + .1, turn=24, nod=-26)
    m = g.actor("milo", MILO, x - 3.0, y - .4, -58, "neutral", show=b)
    A.look(m, .0, turn=0, nod=-24)
    m.move(g.t(s0), s1 - s0, {"head.nod": 14, "torso.pitch": 8}, ease="smooth")
    cam = g.shot(b, tx=x - .9, ty=y, tz=6.9, dist=18, az=0, el=2, fov=46, drift=dict(dist=0))
    for ch, v in dict(tz=3.2, dist=9.0, el=7, tx=x - 1.3).items():
        cam.key(g.t(s0), **{ch: cam.ch[ch].sample(0)}), cam.key(g.t(s1), **{ch: v})
    # one-finger pat
    g.talk(m, 48, "happy", rest="happy")
    m.key(g.t(c) - .02, {"torso.pitch": 8, "root.x": x - 3.0}), m.key(g.t(c), {"torso.pitch": 18, "root.x": x - 2.25})
    A.pose(m, g.t(c) - .1, {"rarm.swing": 92, "rarm.raise": -3, "head.nod": 16})
    for j in range(3):
        t = g.t(S[48]) + .12 + .3 * j
        m.move(t, .1, {"rarm.swing": 70}), m.move(t + .13, .1, {"rarm.swing": 82})
    A.pose(m, g.t(E[48]) + .1, {"rarm.swing": 88})
    A.pose(m, g.t(pop) + .35, {"rarm.swing": 8, "torso.pitch": 10, "head.nod": 8}, face="happy")
    g.shot(c, tx=x - 1.0, ty=y, tz=3.25, dist=6.7, az=-6, el=8, fov=42, drift=dict(dist=-.4))
    g.fx(pop, "impact", pos=(x, y + .5, 2.2), radius=.7, frames=3, n=9), g.fx(pop, "sparkle", pos=(x, y + .6, 2.3), n=5, area=.5, size=.35, every=3)
    g.alive(m)


SHELF = (13.2, -8.15, 4.43)


def shelf(g):
    n = [w for w in LINES[49]["words"]]
    snd = [w for w in n if w[0].startswith("game")][0][2], [w for w in n if w[0].startswith("trophy")][0][2]
    p1, p2 = snd[0] + .1, snd[1] + .1
    b = E[49] - .55
    g.pup("couch", 2.4, CY)
    x, y, z = SHELF
    m = g.actor("milo", MILO, x - 3.1, y + 2.2, -80, "happy", hide=b)
    A.look(m, -1, turn=14, nod=-6)
    for t, tx, nm, s0 in ((p1, x + .95, "toy_controller", g.T0), (p2, x - .7, "toy_trophy", p1 + .45)):
        hx, hy, hz = x - .95, y + .85, z + .16                       # on his hand
        low = (hx + .1, hy, z - 1.75) if nm == "toy_trophy" else (hx, hy, hz)
        g.prop(nm, tx, y, z, show=s0, path=[(s0,) + low[:2] + (0, low[2]), (s0 + .12,) + low[:2] + (0, low[2]), (max(s0 + .4, t - .5), hx, hy, 0, hz), (t - .12, tx, y + .1, 0, z + .3), (t, tx, y, 0, z)])
        if nm == "toy_trophy":
            A.pose(m, g.t(s0) - .02, {"rarm.swing": 42}, dur=.14), A.pose(m, g.t(max(s0 + .4, t - .5)) - .24, {"rarm.swing": 100}, dur=.24)
        else:
            A.pose(m, -1, {"rarm.swing": 100})
        m.move(g.t(t) - .4, .3, {"torso.pitch": 9 if nm == "toy_controller" else 3}), m.move(g.t(t) + .1, .25, {"torso.pitch": 0})
        A.pose(m, g.t(t) + .1, {"rarm.swing": 42 if nm == "toy_controller" else 6})
        g.fx(t + .06, "sparkle", pos=(tx, y + .9, z + .9), n=3, area=.5, size=.35)
    m.move(g.t(p2) + .35, .3, {"root.yaw": -34})
    g.shot(192.9, tx=x - 1.7, ty=y + 1, tz=4.5, dist=9.6, az=6, el=4, fov=44, drift=dict(dist=-.35))
    # a new cookie, and a hug
    bx, by = 4.4, -1.2
    m2 = g.actor("milo2", MILO, bx + 2.3, by, 78, "happy", show=b)
    s = g.actor("sis", SIS, bx - 1.7, by, -78, "neutral", show=b, size=.74)
    giv = g.t(b) + .55
    m2.held = [["cookie", round(g.t(b), 3), round(giv + .35, 3)]]
    s.held = [["cookie", round(giv + .35, 3), 99.0]]
    A.pose(m2, -1, {"rarm.swing": 60, "torso.pitch": 12, "head.nod": 8})
    A.pose(m2, giv - .3, {"rarm.swing": 66, "torso.pitch": 16})
    A.pose(s, giv, {"rarm.swing": 96, "head.nod": -14}, face="joy")
    hug = giv + .85
    A.pose(m2, hug - .2, {"rarm.swing": 40, "larm.swing": 40, "arms.raise": (26, 26), "torso.pitch": 14})
    s.move(hug, .22, {"root.x": bx + .75}, ease="in")
    A.pose(s, hug + .02, {"arms.swing": (92, 92), "arms.raise": (22, 22), "arms.twist": (-8, -8), "head.nod": 0, "torso.pitch": 6}, face="joy")
    A.pose(m2, hug + .18, {"arms.swing": (62, 62), "arms.raise": (6, 6), "arms.twist": (22, 22), "torso.pitch": 20, "head.nod": 18}, face="joy")
    shake(m2, hug + .3, 99, {"torso.roll": 1, "head.tilt": .6}, 3.5, 1.1), shake(s, hug + .3, 99, {"torso.roll": -1}, 3.5, 1.1)
    g.S.contacts = [(("milo2", "sis"), 0, 99)]
    g.fx(hug + .3 + g.T0, "sparkle", pos=(bx + .6, by + 1, 6.2), n=5, area=1.4, size=.45, every=5)
    g.shot(b, tx=bx + .4, ty=by, tz=3.6, dist=9.6, az=0, el=5, fov=44, drift=dict(dist=-.4))


# ------------------------------------------------------------------ scene 7: the handoff
def again(g):
    g.S.look = MORNING
    b, c, d = 203.77, 206.45, 210.02
    # the street of shot 1, everything its normal size
    pairs = (("dad", "theo", -1.0, 6.6), ("lily", "rosa", 6.5, 9.6), ("kai", "zoe", 7.5, 3.0), ("fs_robe", "grandma", 14.5, 8.4), ("ivy", "remy", 19, 4.6))
    for i, (p, q, x, y) in enumerate(pairs):
        for j, av in enumerate((p, q)):
            a = g.actor("t%d%d" % (i, j), av, x, y + (1.75 if j else -1.75), 138 if j else 42, "happy", hide=b)
            A.pose(a, -1, {"arms.swing": (10, 10), "arms.raise": (5, 5)})
            for k in range(3):
                t = g.t(199.9) + .15 + 1.1 * k + (.55 if j else 0) + .13 * i
                a.face(t, "happy_a"), a.face(t + .25, "happy_o"), a.face(t + .5, "happy")
                A.pose(a, t, {"rarm.swing": 64, "rarm.raise": 10, "head.tilt": 6}), A.pose(a, t + .5, {"rarm.swing": 10, "rarm.raise": 5, "head.tilt": 0})
    r0 = g.actor("ruby0", RUBY, -5.0, 3.4, 24, "happy", hide=b)
    knee(g, r0, -5.0, 3.4, 199.9, b, first=200.3)
    dn = g.pup("dog", -60, 40)
    g.prop("sun_disc", 330, 20, 60, scale=14)
    g.shot(199.9, to=b, tx=0, ty=9.8, tz=4.4, dist=21, az=74, el=6, fov=46, move=dict(tx=2.5, dist=20), drift=dict(dist=0))
    x, y = MS
    m = g.actor("milo", MILO, x - 2.5, y + .3, 150, "happy", show=b)
    A.pose(m, -1, {"arms.raise": (5, 5)})
    m.spring["root.yaw"] = None
    m.key(-1, {"root.yaw": 112})
    m.move(g.t(b) + .15, 1.5, {"root.yaw": 0}, ease="smooth")
    g.talk(m, 51, "happy")
    A.look(m, g.t(b) + 1.0, turn=0, nod=-2)
    A.pose(m, g.t(word(51, "your")[0]) - .1, {"rarm.swing": 70, "rarm.raise": 12, "head.tilt": 5})
    A.pose(m, g.t(E[51]) + .1, {"rarm.swing": 5, "rarm.raise": 5, "head.tilt": 0})
    g.shot(b, tx=x - 1.5, ty=y, tz=3.7, dist=10.5, az=0, el=5, fov=44, drift=dict(dist=-.45))
    # tap, tap ... and wait
    g.talk(m, 52, "happy", rest="happy")
    t1, t2 = g.t(E[52] + .45), g.t(E[52] + .65)
    A.pose(m, g.t(word(52, "YOUR")[0]) - .1, {"rarm.swing": 44, "rarm.raise": 52, "torso.roll": 7, "head.tilt": 5})
    for t in (t1, t2):
        m.move(t - .1, .05, {"rarm.raise": 60, "rarm.swing": 52}), m.move(t - .05, .05, {"rarm.raise": 47, "rarm.swing": 38}, ease="in")
    m.face(t2 + .5, "happy"), A.look(m, t2 + .7, turn=0, nod=-3)
    m.move(t2 + 1.0, .2, {"head.tilt": 12})
    g.shot(c, tx=x - 1.3, ty=y, tz=3.35, dist=8.4, az=0, el=6, fov=42, drift=dict(dist=-.3))
    # he's standing right there
    m.key(g.t(d) - .02, {"rarm.raise": 47, "rarm.swing": 38, "torso.roll": 7}), m.key(g.t(d), {"rarm.raise": 6, "rarm.swing": 8, "torso.roll": 0, "head.tilt": 0})
    g.talk(m, 53, "happy", rest="grin")
    A.pose(m, g.t(S[53]) + .02, {"arms.swing": (62, 62), "arms.raise": (26, 26), "head.tilt": -8})
    A.pose(m, g.t(word(53, "Ask")[0]) - .1, {"arms.swing": (6, 6), "arms.raise": (5, 5), "head.tilt": 0})
    A.pose(m, g.t(word(53, "right")[0]) - .25, {"rarm.swing": 88, "rarm.raise": 2, "rarm.twist": 0, "torso.pitch": 8, "head.nod": -7, "head.turn": 8}, face="grin")
    g.shot(d, tx=x - 2.5, ty=y + 1, tz=3.95, dist=7.6, az=4, el=3, fov=44, drift=dict(dist=-.25))
    g.S.props = [p for p in g.S.props if p is not None]
    g.pups.remove(dn)
    g.alive(m)


def trot(g):
    g.S.look = MORNING
    k = g.pup("dog", 1, 5.6, .05, yaw=-72, size=1.0)
    s = g.pup("squirrel", 1, 5.6, 2.1, yaw=-72, size=.46)
    t0, t1 = g.T0 - .3, g.end + .3
    for p in (k, s):
        p.set(t0, x=.5), p.set(t1, x=8.2)
    hz = 2.5
    k.layer(lambda v: {"lf.swing": 34 * math.sin(2 * math.pi * hz * v), "rb.swing": 34 * math.sin(2 * math.pi * hz * v), "rf.swing": -34 * math.sin(2 * math.pi * hz * v), "lb.swing": -34 * math.sin(2 * math.pi * hz * v),
                       "z": .16 * abs(math.sin(2 * math.pi * hz * v)), "tail.wag": 34 * math.sin(2 * math.pi * 5 * v), "tail.up": -10})
    s.layer(lambda v: {"z": .16 * abs(math.sin(2 * math.pi * hz * v - .3)), "pitch": 4 * math.sin(2 * math.pi * hz * v), "lf.swing": 70, "rf.swing": 70, "lb.swing": 60, "rb.swing": 60, "tail.up": 5 * math.sin(9 * v)})
    k.set(TM["bark"] - .1, head_nod=0).set(TM["bark"], head_nod=-22), k.set(TM["bark"] + .14, head_nod=4), k.set(TM["bark"] + .3, head_nod=0)
    m = g.actor("milo", MILO, 12.4, 2.2, -22 + 40, "joy")
    A.pose(m, -1, "both_arms_up")
    shake(m, 0, 99, {"larm.raise": 1, "rarm.raise": -1}, 10, 3)
    g.shot(214.1, tx=7.4, ty=5, tz=2.9, dist=11, az=0, el=5, fov=44, drift=dict(tx=.6, dist=-.2))


PARTS = [("march", 0, 5.9, "fs_street", march), ("spot", 5.9, 15.3, "fs_street", spot), ("lunch", 15.3, 23.7, "fs_street", lunch), ("biscuit", 23.7, 28.9, "fs_street", biscuit),
         ("controller", 28.9, 35.2, "fs_street", controller), ("couch", 35.2, 45.7, "fs_room", couch), ("night", 45.7, 56.5, "fs_room", night),
         ("trophy", 56.5, 62.2, "fs_street", trophy), ("brush", 62.2, 69.2, "fs_room", brush), ("race", 69.2, 77.3, "fs_street", race), ("alone", 77.3, 86.6, "fs_field", alone),
         ("own", 86.6, 96.5, "fs_street", own), ("line", 96.5, 98.0, "cafeteria", line), ("best", 98.0, 99.6, "fs_room", best), ("cookie", 99.6, 109.6, "fs_street", cookie),
         ("worst", 109.6, 112.8, "fs_street", worst), ("ruby", 112.8, 121.4, "fs_street", ruby), ("where", 121.4, 129.4, "fs_street", where), ("sun", 129.4, 136.05, "fs_street", sun),
         ("pray", 136.05, 146.4, "fs_street", pray), ("test", 146.4, 152.9, "fs_street", test), ("loved", 152.9, 165.7, "fs_street", loved), ("turn", 165.7, 172.4, "fs_street", turn),
         ("prayer", 172.4, 183.9, "fs_street", prayer), ("small", 183.9, 192.9, "fs_street", small), ("shelf", 192.9, 199.9, "fs_room", shelf), ("again", 199.9, 214.1, "fs_street", again),
         ("trot", 214.1, CARD, "fs_street", trot)]
NAMES = [p[0] for p in PARTS]


def build(index=None):
    i = NAMES.index(os.environ["SEG"]) if index is None else index
    g = Seg(i)
    PARTS[i][4](g)
    return g.done()


if __name__ == "__main__":                                       # quick check: every part builds, and how many shots there are
    n = 0
    for i, nm in enumerate(NAMES):
        s = build(i)
        s.bake(FPS)
        n += len(s.cuts)
        bad = s.collisions()
        print(nm, len(s.cuts), "shots", "overlaps: %s" % bad if bad else "")
    print(n, "shots")
