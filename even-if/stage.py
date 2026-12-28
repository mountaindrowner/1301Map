"""One shot of Even If at a time: people, things they hold, lamps, crowd and camera. Times are story seconds (audio/timings.json)."""
import json
import math
import os
import random
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), "first-spot")]
from puppets import anim  # noqa: E402
import cast  # noqa: E402
import clips  # noqa: E402
import rig  # noqa: E402
from rig import Feet, Person, along, bump, euler, keys, smooth, spots  # noqa: E402
import talk  # noqa: E402

FPS = 24
TM = json.load(open(os.path.join(HERE, "audio", "timings.json")))
LINES = {l["n"]: l for l in TM["lines"]}
W = {n: [tuple(w) for w in l["words"]] for n, l in LINES.items()}
T, E = {n: l["start"] for n, l in LINES.items()}, {n: l["end"] for n, l in LINES.items()}

# ---------------------------------------------------------------- times of day
DAY = dict(exposure=.0, sat=1.08, contrast=.04, bloom=.3, haze=dict(color="#e9d9c2", start=90., scale=260., max=.6), sun=dict(energy=3.0, elev=44., az=-52., color="#ffedd0", angle=2.),
           ambient=dict(color="#cbc3ee", strength=.72), sky=[(0., "#f3e6cd"), (.05, "#cfe3ef"), (.25, "#6fb4ee"), (.7, "#2f7fd8")], dof=((22., 0.), (12., 1.5), (7., 3.2)))
LATE = dict(DAY, sun=dict(energy=3.0, elev=24., az=-60., color="#ffd49a", angle=2.5), ambient=dict(color="#cdbbe6", strength=.68), sky=[(0., "#ffe2b0"), (.06, "#ffd3a0"), (.25, "#9cc0e6"), (.7, "#4a86cf")], haze=dict(color="#f3d3a8", start=90., scale=260., max=.6))
DUSK = dict(DAY, exposure=.05, bloom=.5, bloom_threshold=.82, sun=dict(energy=1.25, elev=16., az=-75., color="#ff9e66", angle=4.), ambient=dict(color="#8f82cc", strength=.62), sky=[(0., "#ffbe7a"), (.06, "#f58d6a"), (.22, "#b0628f"), (.5, "#5a4796"), (1., "#2d2a66")],
            clouds=[(.5, "#c97a8a"), (.75, "#ffc39a")], haze=dict(color="#d98f78", start=80., scale=240., max=.62))
GOLD = dict(DAY, exposure=.04, bloom=.4, sun=dict(energy=2.9, elev=26., az=-48., color="#ffcf92", angle=3.), ambient=dict(color="#d3bfe2", strength=.74), sky=[(0., "#fff0c4"), (.05, "#ffdca0"), (.2, "#ffc7a0"), (.5, "#8fb7e4"), (1., "#5a90d4")],
            clouds=[(.5, "#ffd9b8"), (.75, "#fffaf0")], haze=dict(color="#f7dcb0", start=90., scale=260., max=.6))
INSIDE = dict(exposure=.0, sat=1.08, contrast=.03, bloom=.5, bloom_threshold=.8, bloom_size=.6, sun=dict(energy=.0001, elev=50., az=0., color="#ffd9a8", angle=8.), ambient=dict(color="#ffe0c0", strength=.5), haze=dict(color="#ffb060", start=28., scale=60., max=.30))


def fwd(yaw):
    a = math.radians(yaw)
    return -math.sin(a), math.cos(a)


def at(x, y, yaw, side, ahead, up, floor=0.0):
    """A place near somebody: side + = to their right hand, ahead = in front of them. World units."""
    f = fwd(yaw)
    return x + side * f[1] + ahead * f[0], y - side * f[0] + ahead * f[1], floor + up


def toward(x, y, tx, ty):
    """The yaw that faces (tx, ty)."""
    return math.degrees(math.atan2(-(tx - x), ty - y))


def say(n, t, amp=1.0):
    k = talk.beat(W[n], t)
    return dict(mouth=talk.mouth(W[n], t), nod=3.2 * k * amp, pitch=1.2 * k * amp), k


def add(q, **kw):
    """Adds numbers to a pose, replaces everything else."""
    for a, v in kw.items():
        if isinstance(v, (int, float)) and not isinstance(v, bool) and a not in ("hip", "lid"):
            q[a] = q.get(a, rig.BASE.get(a) or 0.) + v
        else:
            q[a] = v
    return q


def cam(p, q, fov, p2=None, q2=None, fov2=None, t0=None, t1=None, push=.02):
    """From place p looking at q. With p2/q2: glides there between t0 and t1. Always a very slow push-in."""
    p, q = np.array(p, float), np.array(q, float)
    p2, q2, fov2 = p if p2 is None else np.array(p2, float), q if q2 is None else np.array(q2, float), fov2 or fov

    def fn(t, S):
        u = smooth((t - (t0 if t0 is not None else S.t0)) / max(.01, (t1 if t1 is not None else S.t1) - (t0 if t0 is not None else S.t0)))
        a, b, f = p + (p2 - p) * u, q + (q2 - q) * u, fov + (fov2 - fov) * u
        return a + (b - a) * push * (t - S.t0) / 4, b, f
    return fn


def grid():
    """Everybody on the plain: (x, y, which person). The same places in every shot."""
    rg, G = random.Random(21), []
    for j in range(22):
        for i in range(-12, 13):
            G.append((i * 5.0 + (2.5 if j % 2 else 0) + rg.uniform(-.45, .45), -26.5 + 5.6 * j + rg.uniform(-.5, .5), rg.randrange(12), rg.uniform(-9, 9), rg.random(), rg.random()))
    return G


GRID = grid()
STAY = lambda t, g: -9.


def wave(t0, speed=34., D=1.25, spread=.16):
    """The bow travels from the front row to the back."""
    return lambda t, g: (t - (t0 + (g[1] + 26.5) / speed + spread * (g[4] - .5) * 2)) / (D * (.92 + .22 * g[5]))


def down(t, g):
    return 1.35


class Shot:
    def __init__(self, id, t0, t1, camera, look=DAY, set="ei_plain", picks=None):
        self.id, self.t0, self.t1, self.set, self.look, self.camera = id, round(t0 * FPS) / FPS, round(t1 * FPS) / FPS, set, dict(look), camera
        self.N = int(round((self.t1 - self.t0) * FPS))
        self.P, self.holds, self.lamps, self.fx, self.masses, self.check = [], [], [], [], [], []
        self.picks = picks or [self.t0 + .6 * (self.t1 - self.t0)]
        self.rg = random.Random(zlib.crc32(id.encode()))
        c = camera(self.t0 + .01, self)
        if set == "ei_plain" and c[1][1] > c[0][1]:                # looking toward the city: the sun comes from the statue side
            self.look["sun"] = dict(self.look["sun"], az=-180 - self.look["sun"]["az"])
            self.fx.append(dict(t=0, kind="noshadow", names=["ep_furnace"]))   # it is behind the camera: its long shadow must not fall on everybody

    def person(self, name, av, x, y, yaw=0., fn=None, floor=0., feet=None, w=.5, alive=1., k=None, main=True):
        s, rg = cast.SIZE[av], random.Random(zlib.crc32((self.id + name).encode()))
        b, t = [], self.t0 + rg.uniform(.3, 2.6)
        while t < self.t1:
            b.append(t - self.t0)
            t += rg.uniform(2.3, 4.6)
        T0 = self.t0
        f = feet or Feet(x, y, yaw, s, w)
        p = Person(name, av, lambda t: dict(dict(x=x, y=y, yaw=yaw), **(fn(t + T0) if fn else {})), _Shift(f, T0) if feet else f, rg.uniform(0, 6) if k is None else k, blinks=b, alive=alive, floor=floor)
        self.P.append(p)
        if main:
            self.check.append(name)
        return p

    def hold(self, prop, fn, name=None):
        """fn(t, B) -> None (not seen) or place, rotation (3x3 or degrees), size. B[person] = places of head, chest, hands (l, r)."""
        self.holds.append((prop, fn, name or prop))

    def lamp(self, pos, energy, color="#ffab58", radius=1.5, flick=0.0, k=0.0, shadow=True):
        self.lamps.append((pos if callable(pos) else (lambda t, p=pos: p), energy if callable(energy) else (lambda t, e=energy: e), color, radius, flick, k, shadow))

    def flames(self, L, sparks):
        self.fx.append(dict(t=0, kind="flames", list=L, sparks=sparks))

    def crowd(self, u=STAY, near=30., most=18, clear=(), lane=0.0, look=None, mood=None, rows=(-99, 99), lean=None, pose=None):
        """u(t, g): how far somebody is in the big bow (below 0 stands, 1 and more is down). The nearest ones are fully animated people."""
        T_ = [self.t0, (self.t0 + self.t1) / 2, self.t1 - .01]
        C = [self.camera(t, self) for t in T_]
        real, far = [], []
        for n, g in enumerate(GRID):
            if not rows[0] <= g[1] <= rows[1] or any(math.hypot(g[0] - c[0], g[1] - c[1]) < c[2] for c in clear):
                continue
            best, bad = 1e9, False
            for p, q, f in C:
                v, d = np.array([g[0], g[1], 2.5]) - p, q - p
                D = np.linalg.norm(d)
                d = d / D
                z = v @ d
                if np.linalg.norm(v[:2]) < 5.5:
                    bad = True
                if lane:                                           # nobody between the camera and what it looks at
                    dd = (q - p)[:2]
                    u_ = max(0, min(1.0, (v[:2] @ dd) / (dd @ dd)))
                    if np.linalg.norm(v[:2] - dd * u_) < lane:
                        bad = True
                r = np.cross(d, (0, 0, 1.))
                r /= np.linalg.norm(r)
                h, t_ = abs(v @ r), math.tan(math.radians(f / 2))
                if z > 1 and h < z * t_ * .5625 + 3.5:
                    best = min(best, np.linalg.norm(v))
            if bad:
                continue
            (real if best < near else far).append((best, n, g)) if best < 1e8 else None
        real.sort(key=lambda r: r[0])
        far += real[most:]
        for _, n, g in real[:most]:
            self.villager("v%d" % n, g, u, look, mood, lean, pose)
        if far:
            fr = [self.t0 + i / FPS for i in range(self.N)]
            self.fx.append(dict(t=0, kind="mass", people=[(round(g[0], 2), round(g[1], 2), 180 + g[3], cast.SIZE["ei_c%02d" % (g[2] + 1)], g[2]) for _, _, g in far],
                                bow=[[round(smooth((u(t, g) - .1) / .85), 3) for _, _, g in far] for t in fr]))

    def villager(self, name, g, u, look=None, mood=None, lean=None, pose=None, av=None, yaw=None):
        av = av or "ei_c%02d" % (g[2] + 1)
        s, ya = cast.SIZE[av], (180 + g[3] if yaw is None else yaw)
        rn = random.Random(int(g[4] * 1e6))
        m = mood or rn.choice(("neutral", "happy", "neutral"))
        z = (rn.uniform(-7, 7), rn.uniform(-2, 2), rn.choice((-16, -8, 0, 9, 15)), m)

        def fn(t):
            v = max(-1., u(t, g))
            q = clips.bow(v, 0., 1., ya, g[0], g[1], s, z)
            if v < 0:
                q.update(le=12, re=12, las=2, ras=2)
            if look:
                add(q, **look(t, g))
            if pose:
                add(q, **pose(t, g))
            if lean:
                add(q, pitch=lean(t, g))
            return q
        self.person(name, av, g[0], g[1], ya, fn, main=False)

    # ------------------------------------------------------------
    def bake(self):
        return {p.name: p.bake(FPS, self.N) for p in self.P}

    def build(self):
        S = anim.Scene("ei_" + self.id, duration=self.N / FPS, set_name=self.set)
        S.look = self.look
        data = self.bake()
        sp = []
        for i in range(self.N):
            sp.append(_Lazy(self, data, i))
        for p in self.P:
            b = data[p.name]
            S.actor(p.name, avatar=p.av, x=b[0][0]["loc"][0], y=b[0][0]["loc"][1])
            S.effects.append(dict(t=0, kind="resize", actor=p.name, floor=p.floor, sizes=[p.s] * self.N))
            S.effects.append(dict(t=0, kind="bend", actor=p.name, parts={k: [round(f[1][k], 3) for f in b] for k in b[0][1]}))
        for prop, fn, name in self.holds:
            fr, vis, last = [], [], None
            for i in range(self.N):
                r = fn(self.t0 + i / FPS, sp[i])
                on = r is not None
                if not vis or vis[-1][1] != on:
                    vis.append([i / FPS if i else 0.0, on])
                r = r or last or ((0, 0, -50), (0, 0, 0), 1)
                last = r
                pos, rot, sc = r[:3]
                rot = euler(rot) if isinstance(rot, np.ndarray) and rot.shape == (3, 3) else rot
                if fr:                                             # no sudden full turns between two pictures
                    rot = [a + 360 * round((b - a) / 360) for a, b in zip(rot, fr[-1]["r"][3:6])]
                sc = sc if isinstance(sc, (tuple, list)) else (sc,) * 3
                fr.append(dict(r=[round(float(v), 4) for v in (*pos, *rot, *sc)], j={a: list(v) for a, v in (r[3] if len(r) > 3 else {}).items()}))
            S.props.append(dict(kind="puppet", prop=prop, name=name, pos=(0, 0, 0), size=(1, 1, 1), fr=fr, vis=vis if len(vis) > 1 or not vis[0][1] else None))
        for pos, en, col, rad, fl, k, sh in self.lamps:
            S.props.append(dict(kind="mlight", name="lamp", color=col, radius=rad, shadow=sh, pos=(0, 0, 0), size=(1, 1, 1),
                                fr=[(*map(float, pos(t)), float(en(t) * (1 + fl * (.6 * math.sin(7.3 * t + k) + .4 * math.sin(12.1 * t + 2 * k))))) for t in (self.t0 + i / FPS for i in range(self.N))]))
        S.effects += self.fx
        S.cut(0, tx=0, ty=0, tz=3, dist=20)
        old = S.bake

        def bake(fps=24):
            d = old(fps)
            for i, fr in enumerate(d["frames"]):
                for nm, b in data.items():
                    fr["actors"][nm].update(b[i][0])
                p, q, f = self.camera(self.t0 + i / FPS, self)
                fr["cam"] = dict(pos=[float(v) for v in p], target=[float(v) for v in q], roll=0., fov=float(f), sx=0., sy=0.)
            return d
        S.bake = bake
        return S


class _Shift:
    """Feet planned in story seconds, used by a person who counts from the start of the shot."""
    def __init__(self, f, t0):
        self.f, self.t0 = f, t0

    def get(self, k, t):
        return self.f.get(k, t + self.t0)


class _Lazy(dict):
    def __init__(self, shot, data, i):
        self.s, self.d, self.i = {p.name: p for p in shot.P}, data, i

    def __missing__(self, n):
        f, p = self.d[n][self.i], self.s[n]
        self[n] = spots(f[0], f[1], p.s, p.floor)
        return self[n]
