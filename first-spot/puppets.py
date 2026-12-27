"""Timelines for the bosses, animals and moving props (drawn by blender_side.py).  Times are story seconds."""
import math
import os
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
REPO = os.path.dirname(HERE)
ENG = os.environ.get("TSE", os.path.join(REPO, "town-story-engine"))
sys.path[:0] = [os.path.join(ENG, "bounce", d) for d in ("core", "moves", "camera", "tools")] + [HERE]
import anim  # noqa: E402

BASE = dict(x=0, y=0, z=0, yaw=0, pitch=0, roll=0, s=1, sq=0)
JOINTS = ("larm", "rarm", "lleg", "rleg", "lf", "rf", "lb", "rb", "head", "tail", "lear", "rear", "whistle")


class Puppet:
    """Channels: x y z yaw pitch roll s (size) sq (stretch +, squash -); <arm or leg>.swing (forward) .raise (outward);
    head.nod/.turn/.tilt, tail.wag/.up, brow (+ cross, - worried), browz, look (+ its left), lookz; whistle.out."""

    def __init__(self, seg, prop, x, y, z=0.0, yaw=0.0, size=1.0, show=None, hide=None):
        self.seg, self.prop, self.ch, self.layers, self.vis = seg, prop, {}, [], None
        self.set(-9, x=x, y=y, z=z, yaw=yaw, s=size)
        self.size = size
        if show is not None or hide is not None:
            self.vis = [[0.0, show is None or show <= seg.T0 + .01]]
            if show is not None and show > seg.T0 + .01:
                self.vis.append([seg.t(show), True])
            if hide is not None:
                self.vis.append([seg.t(hide), False])

    def _c(self, n):
        return self.ch.setdefault(n, anim.Channel(BASE.get(n, 0.0)))

    def set(self, t, **kw):
        for n, v in kw.items():
            self._c(n.replace("_", ".")).key(t, v, "smooth")
        return self

    def go(self, t0, t1, ease="smooth", **kw):
        """Glide from where it is at t0 to the new values at t1."""
        for n, v in kw.items():
            c = self._c(n.replace("_", "."))
            c.key(t0, c.sample(t0), "smooth")
            c.key(t1, v, ease)
        return self

    def layer(self, fn):
        self.layers.append(fn)
        return fn

    # ---- the shared moves
    def boing(self, t, small=.16):
        """The one BOING: from toy size to giant with a big springy overshoot."""
        def fn(v):
            u = v - t
            if u < 0:
                return dict(_k=small)
            e = math.exp(-6.0 * u)
            return dict(_k=1 - (1 - small) * e * math.cos(14 * u), sq=.38 * e * math.sin(14 * u + .6),
                        **{"larm.raise": 70 * e, "rarm.raise": 70 * e, "z": 1.6 * e * abs(math.sin(9 * u))})
        self.layer(fn)

    def pop(self, t):
        """The one POP: swells for a moment, then it is gone (the caller shows the toy)."""
        def fn(v):
            u = v - (t - .16)
            return {} if u < 0 else dict(_k=1 + .16 * math.sin(math.pi * min(1, u / .1)) if u < .1 else max(.12, 1 - (u - .1) / .06 * .88))
        self.layer(fn)

    def talk(self, words, amp=1.0):
        def fn(v):
            for w, a, b in words:
                if a - .02 <= v <= b + .06:
                    q = math.sin(math.pi * (v - a + .02) / (b - a + .08))
                    return {"z": .30 * amp * q * self.size, "sq": .11 * amp * q, "pitch": 3.5 * amp * q, "browz": .16 * q}
            return {}
        self.layer(fn)

    def idle(self, k=0.0, amp=1.0):
        def fn(v):
            s, c = math.sin(2.6 * v + k), math.sin(1.3 * v + 1.7 * k)
            return {"sq": .018 * amp * s, "roll": 1.2 * amp * c, "larm.swing": 5 * amp * s, "rarm.swing": -5 * amp * c, "larm.raise": 3 * amp * c, "rarm.raise": 3 * amp * s}
        self.layer(fn)

    def march(self, t0, t1, hz=0.96, amp=1.0, phase=0.0):
        """Two steps per turn of hz; feet land when the phase is 0."""
        def fn(v):
            if not t0 <= v <= t1:
                return {}
            a = 2 * math.pi * hz * (v - t0) + phase
            s = math.sin(a)
            return {"lleg.swing": 34 * amp * s, "rleg.swing": -34 * amp * s, "larm.swing": -38 * amp * s, "rarm.swing": 38 * amp * s,
                    "z": .42 * amp * self.size * abs(math.cos(a)), "roll": 5 * amp * math.cos(a), "sq": .05 * amp * math.cos(2 * a)}
        self.layer(fn)

    def gallop(self, t0, t1, hz=3.4, amp=1.0):
        def fn(v):
            if not t0 <= v <= t1:
                return {}
            a = 2 * math.pi * hz * (v - t0)
            s, c = math.sin(a), math.cos(a)
            return {"lf.swing": 52 * amp * s, "rf.swing": 52 * amp * math.sin(a + .5), "lb.swing": -52 * amp * s, "rb.swing": -52 * amp * math.sin(a + .5),
                    "z": .42 * amp * self.size * max(0, c), "pitch": 9 * amp * math.sin(a + .8), "lear.swing": 30 * amp * c, "rear.swing": 30 * amp * c,
                    "tail.up": 14 * amp * s, "head.nod": -6 * amp * s}
        self.layer(fn)

    def value(self, n, v):
        c = self.ch.get(n)
        x = c.sample(v) if c else BASE.get(n, 0.0)
        return x

    def bake(self, fps, dur):
        names = set(self.ch) | set(BASE)
        out = []
        for i in range(int(round(dur * fps))):
            v = self.seg.T0 + i / fps
            q = {n: self.value(n, v) for n in names}
            k = 1.0
            for fn in self.layers:
                for n, d in (fn(v) or {}).items():
                    if n == "_k":
                        k *= d
                    else:
                        q[n] = q.get(n, 0.0) + d
            g = lambda n: q.get(n, 0.0)
            s, sq = q["s"] * k, max(-.6, min(.8, q["sq"]))
            w = 1 / math.sqrt(1 + sq)
            j = {}
            for side, n in ((-1, "larm"), (1, "rarm"), (-1, "lleg"), (1, "rleg")):
                j[n] = [g(n + ".swing"), -side * g(n + ".raise"), side * g(n + ".twist"), 0, 0, 0, 1]
            for n in ("lf", "rf", "lb", "rb", "lear", "rear"):
                j[n] = [g(n + ".swing"), 0, 0, 0, 0, 0, 1]
            j["head"] = [-g("head.nod"), g("head.tilt"), g("head.turn"), 0, 0, 0, 1]
            j["tail"] = [g("tail.up"), 0, g("tail.wag"), 0, 0, 0, 1]
            j["pup"] = [0, 0, 0, -.30 * g("look"), 0, .30 * g("lookz"), 1]
            j["lbrow"] = [0, g("brow"), 0, 0, 0, g("browz"), 1]
            j["rbrow"] = [0, -g("brow"), 0, 0, 0, g("browz"), 1]
            j["whistle"] = [g("whistle.pitch"), 0, 0, 0, .3 * g("whistle.out"), .9 * g("whistle.out"), 1 + .5 * g("whistle.puff")]
            out.append(dict(r=[round(x, 4) for x in (q["x"], q["y"], q["z"], -q["pitch"], q["roll"], q["yaw"], s * w, s * w, s * (1 + sq))],
                            j={n: [round(x, 3) for x in l] for n, l in j.items() if any(abs(x) > 1e-4 for x in l[:6]) or l[6] != 1 or n == "pup" or i}))
        return dict(kind="puppet", prop=self.prop, name=self.prop, pos=(0, 0, 0), size=(1, 1, 1), fr=out, vis=self.vis)
