"""The animation test: CLIP=1..4 python clips.py check | (run through the engine by render_clips.py)."""
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "first-spot"))
from puppets import anim  # noqa: E402
import rig  # noqa: E402
import cast  # noqa: E402
from rig import Feet, Person, bump, check, keys, smooth  # noqa: E402
from talk import beat, mouth  # noqa: E402

FPS = 24
DUR = {1: 5.8, 2: 5.4, 3: 5.0, 4: 6.0}
V1, V2 = 3.35, .85                                                 # when the two voices start
W1 = [("We", .16, .32), ("only", .4, .8), ("bow", .88, 1.12), ("to", 1.2, 1.36), ("God.", 1.56, 2.0)]
W2 = [("My", .16, .32), ("knees", .4, .64), ("are", .72, .8), ("shaking.", .84, 1.32), ("But", 2.267, 2.32), ("they're", 2.36, 2.48), ("not", 2.6, 2.72), ("bending.", 2.88, 3.36)]
W1, W2 = [(w, a + V1, b + V1) for w, a, b in W1], [(w, a + V2, b + V2) for w, a, b in W2]


def swing(t, t0, t1, dt, first, amp, ph=0.0):
    """Arms against legs, easing in and out with the walk."""
    e = smooth((t - t0) / (1.2 * dt)) * (1 - smooth((t - t1 + .3 * dt) / (1.3 * dt)))
    return first * amp * e * math.sin(math.pi * (t - t0) / dt + ph), e


def clip1():
    s, dt, t0, t1 = 1.12, .43, -.5, 2.05
    A, B = (5.0, -1.6), (0.0, 0.0)
    head = math.degrees(math.atan2(-(B[0] - A[0]), B[1] - A[1]))

    def path(t):
        u = max(0., min(1., (t - t0) / (t1 - t0)))
        u = (u - .11 * math.sin(math.pi * u) * u ** 2 * 0) if u < .8 else .8 + .2 * (1 - (1 - (u - .8) / .2) ** 2) * .5 + .2 * .5 * min(1, (u - .8) / .2)
        return A[0] + (B[0] - A[0]) * u, A[1] + (B[1] - A[1]) * u, head
    f = Feet(*path(t0), s)
    f.walk(path, t0, t1, dt, first=1)
    a, b, c = head, 40, -4                                         # then he turns to us in three small steps
    f.step(1, 2.50, 2.76, 0, 0, b, .15), f.step(-1, 2.72, 3.00, 0, 0, c, .16), f.step(1, 2.96, 3.18, 0, 0, c, .12)

    def fn(t):
        x, y, _ = path(t)
        sw, e = swing(t, t0, t1, (t1 - t0) / 6, 1, 25)
        turn = keys(t, (2.22, 0), (2.58, -52), (3.10, 0))          # the head goes first, the body catches up
        yaw = keys(t, (2.44, a), (3.12, c))
        k = beat(W1, t)
        god = bump(t, V1 + 1.30, V1 + 1.62, 5.35, 5.75)
        only = bump(t, V1 + .22, V1 + .52, V1 + 1.15, V1 + 1.45)
        settle = keys(t, (1.75, 0), (2.02, -5.0), (2.25, 1.6), (2.5, 0))     # leans back a little to stop
        return dict(x=x, y=y, yaw=yaw, pitch=3.2 * e + settle + 1.5 * k * (t > V1) - 1.5 * god, roll=2.0 * e * math.cos(math.pi * (t - t0) / ((t1 - t0) / 6)), twist=.18 * sw,
                    las=sw + 16 * only, ras=-sw + 40 * only + 42 * god, le=14 + 12 * e + 8 * only, re=14 + 12 * e + 78 * only + 62 * god, rar=5 + 4 * only + 14 * god, lar=5, rat=-34 * only,
                    turn=turn, nod=3.5 * k * (t > V1) + 1.5 * e - 6 * god + 3 * bump(t, 2.3, 2.5, 2.75, 3.0), tilt=3 * only,
                    gx=keys(t, (2.12, 0), (2.20, -1), (2.62, -1), (2.95, 0), ease=lambda u: u), gy=keys(t, (V1 + 1.40, 0), (V1 + 1.5, .8), (V1 + 2.0, .8), (V1 + 2.12, 0)),
                    mood="happy" if t > V1 + 2.0 else "neutral", mouth=mouth(W1, t))
    return [Person("sh", "ei_shadrach", fn, f, .4, blinks=(1.0, 2.52, 4.52))], dict(tx=-.1, ty=0, tz=3.7, dist=25.5, az=0, el=5, fov=27), lambda c: c.layer(anim.drift(0, dist=-.35))


def clip2():
    s = 1.0
    f = Feet(0, 0, -10, s)

    def fn(t):
        k = beat(W2, t)
        down = bump(t, .62, .98, V2 + 1.30, V2 + 1.75)             # looks at his own knees, then at us
        firm = keys(t, (V2 + 1.75, 0), (V2 + 2.45, 1))
        w = 2 * math.pi
        a = 1 - .25 * firm                                         # they keep shaking: cute, small and quick
        q = a * (.75 + .25 * math.sin(2.1 * t))
        shake = math.sin(w * 5.3 * t)
        return dict(x=.012 * q * shake, y=0, yaw=-10, knock=-11 * q * (1 + math.sin(w * 4.7 * t)), hip=1.90 + .012 * q * math.sin(w * 7.9 * t + 1), roll=.8 * q * math.sin(w * 5.3 * t + .7), pitch=4.5 * (1 - firm) + 7 * down - 2.5 * firm + 1.2 * k * firm,
                    las=8 + 10 * down + 2.5 * q * math.sin(w * 6.1 * t), ras=8 + 10 * down + 2.5 * q * math.sin(w * 6.7 * t + 2), lar=7 - 3 * firm, rar=7 - 3 * firm,
                    le=46 - 26 * firm + 14 * down, re=46 - 26 * firm + 14 * down, lat=20 * (1 - firm), rat=20 * (1 - firm),
                    nod=26 * down + 3.4 * k - 5 * firm, turn=9 - 2 * down, tilt=-3 * (1 - firm) + 1.2 * q * math.sin(w * 5.3 * t),
                    gx=keys(t, (.35, -.75), (.45, 0)), gy=keys(t, (.45, 0), (.55, -1), (V2 + 1.32, -1), (V2 + 1.44, 0)), mood="worried", mouth=mouth(W2, t))
    return [Person("ab", "ei_abednego", fn, f, 1.3, blinks=(.38, 2.25, 3.0, 4.75))], dict(tx=0, ty=0, tz=3.1, dist=21.5, az=0, el=3, fov=27), lambda c: c.key(5.0, ease="smooth", dist=17.6, tz=3.45)


def bow(t, t0, D, yaw, x, y, s, rg):
    """The big bow: breath up, knees down, fold forward, hands to the ground, settle."""
    u = (t - t0) / D
    fw = keys(u, (.16, 0.), (.58, .635))
    hip = keys(u, (0, 2.008), (.20, 2.006), (.56, 1.20))
    pit = keys(u, (0, 0), (.16, -6), (.44, 12), (.98, 102), (1.2, 102))
    arm = keys(u, (0, 0), (.16, -10), (.46, 34), (.74, 74), (.95, 41), (1.1, 41))
    el = keys(u, (0, 10), (.16, 20), (.5, 26), (.78, 26), (.98, 48.5))
    a = math.radians(yaw)
    return dict(x=x - fw * s * math.sin(a), y=y + fw * s * math.cos(a), yaw=yaw, hip=None if u < 0 else hip, pitch=pit, las=arm + rg[0] * bump(u, .2, .5, .7, .95), ras=arm - rg[0] * bump(u, .2, .5, .7, .95), le=el, re=el,
                lar=4 + 8 * bump(u, .02, .16, .3, .6), rar=4 + 8 * bump(u, .02, .16, .3, .6), nod=keys(u, (0, 0), (.16, -9), (.4, 9), (.80, -2), (1.0, -5.5)), roll=rg[1] * bump(u, .2, .4, .6, .9),
                turn=keys(u, (-.4, rg[2]), (.1, 0)), gx=keys(u, (-.55, rg[2] / 26), (-.4, 0)), gy=keys(u, (0, 0), (.08, .6), (.3, .6), (.45, -.6)), lid=keys(u, (.5, 0), (.7, 1)), mood=rg[3], mouth="o" if .04 < u < .3 else "")


def clip3():
    P, rg = [], random.Random(11)
    order = ["ei_c09", "ei_c02", "ei_c04", "ei_c12", "ei_c05", "ei_c08", "ei_c07", "ei_c11", "ei_c03", "ei_c01", "ei_c06", "ei_c10"]
    for i, av in enumerate(order):
        row, col = i // 3, i % 3
        x, y = (1 - col) * 4.3 + (1.0 if row % 2 else -1.0) * .55 + rg.uniform(-.2, .2), 2 - row * 6.0 + rg.uniform(-.35, .35)
        yaw, s = rg.uniform(-7, 7), cast.SIZE[av]
        t0, D = .75 + row * .50 + rg.uniform(-.10, .13), rg.uniform(1.15, 1.42)
        g = (rg.uniform(-7, 7), rg.uniform(-2, 2), rg.choice((-22, -14, 0, 13, 20)), rg.choice(("neutral", "happy", "neutral", "worried" if row > 2 else "neutral")))
        P.append(Person("p%d" % i, av, (lambda t, t0=t0, D=D, yaw=yaw, x=x, y=y, s=s, g=g: bow(t, t0, D, yaw, x, y, s, g)), Feet(x, y, yaw, s), i * 1.7, blinks=(rg.uniform(.05, .6),)))
    return P, dict(tx=.35, ty=-6.5, tz=2.4, dist=50.5, az=7, el=25, fov=27), lambda c: c.key(5.0, ease="smooth", az=3, dist=48)


def clip4():
    P = []
    who = (("me", "ei_meshach", -2.8, -2.5, .58, 0.0, -1, 2.2), ("ab", "ei_abednego", .15, 1.1, .56, .21, 1, .9), ("sh", "ei_shadrach", 2.8, -2.1, .60, .36, 1, .2))
    v = 1.42
    for nm, av, x0, y0, dt, off, first, k in who:
        s = cast.SIZE[av]
        t0 = -3 * dt - off
        path = lambda t, x0=x0, y0=y0: (x0 + .12 * math.sin(.8 * min(t, 9) + x0), y0 - 4.6 + v * min(t, 9.), 0)
        f = Feet(*path(t0), s)
        f.walk(path, t0, t0 + 18 * dt, dt, first=first, lift=.15)

        def fn(t, path=path, t0=t0, dt=dt, first=first, k=k, nm=nm):
            x, y, yaw = path(t)
            sw = first * math.sin(math.pi * (t - t0) / dt)
            q = dict(x=x, y=y, yaw=yaw, pitch=.8, roll=1.5 * math.cos(math.pi * (t - t0) / dt), twist=.12 * 13 * sw, las=13 * sw, ras=-13 * sw, le=15, re=15, mood="happy")
            if nm == "me":                                         # looks at his own hand: not even warm
                h = bump(t, 1.0, 1.7, 3.4, 4.1)
                q.update(las=13 * sw * (1 - h) + 50 * h, le=15 + 62 * h, lat=-22 * h, nod=14 * h, turn=17 * h - 22 * bump(t, 4.7, 5.2, 7, 8), gx=keys(t, (.85, 0), (.95, .6), (3.5, .6), (3.6, 0), (4.6, 0), (4.7, -.8)), gy=keys(t, (.85, 0), (.95, -.8), (3.5, -.8), (3.6, 0)))
            elif nm == "ab":                                       # can't believe it: looks up and all around
                q.update(turn=keys(t, (.7, 0), (1.4, 26), (2.5, 26), (3.4, -24), (4.4, -24), (5.1, 0)), nod=-9 * bump(t, .7, 1.4, 4.2, 5.0), mood="awe", mouth="o" if 1.1 < t < 2.6 else "",
                         gx=keys(t, (.5, 0), (.62, 1), (2.3, 1), (2.45, -1), (4.2, -1), (4.35, 0)), gy=keys(t, (.5, 0), (.62, .7), (4.2, .7), (4.35, 0)))
            else:                                                  # calm; checks on his friends
                g = bump(t, 2.3, 2.9, 4.3, 4.9)
                q.update(turn=-30 * g, nod=3 * g, gx=keys(t, (2.1, 0), (2.2, -1), (4.2, -1), (4.3, 0)))
            return q
        P.append(Person(nm, av, fn, f, k * 2, blinks=(.6 + k * .5, 3.2 + k * .6, 5.0 + k * .2), alive=.8))
    c = dict(tx=0, ty=-4.9, tz=5.0, dist=30, az=0, el=5, fov=33)
    return P, c, lambda c: c.layer(lambda t: dict(ty=v * t, az=-2.5 + .9 * t))


def fire(S):
    rg, L = random.Random(3), []
    for s in (-1, 1):
        for i in range(12):
            L.append((s * rg.uniform(6.0, 7.2), -18 + i * 2.5, rg.uniform(3.2, 5.2), rg.uniform(1.0, 1.5), rg.uniform(0, 6)))
        for i in range(9):
            L.append((s * rg.uniform(8.4, 10.2), -18 + i * 3.1, rg.uniform(5.5, 8.5), rg.uniform(1.5, 2.1), rg.uniform(0, 6)))
    for i in range(9):
        L.append((-9 + i * 2.25 + rg.uniform(-.4, .4), rg.uniform(-19.5, -18), rg.uniform(5.5, 9), rg.uniform(1.5, 2.1), rg.uniform(0, 6)))
    for i in range(7):
        L.append((-7 + i * 2.33 + rg.uniform(-.4, .4), rg.uniform(-16, -15), rg.uniform(2.6, 4.2), rg.uniform(.9, 1.3), rg.uniform(0, 6)))
    S.effects.append(dict(t=0, kind="flames", list=L, sparks=(46, -8, 8, -17, -9, 14)))
    n = int(DUR[4] * FPS)
    for pos, aim, e, col, k in (((9, 2, 5), (0, -2, 3), 900, "#ffab58", 0), ((-9, 2, 5), (0, -2, 3), 900, "#ffab58", 2), ((0, -15, 9), (0, -2, 3), 1500, "#ffb860", 4), ((2, 15, 8), (0, -1, 3.4), 3000, "#ffe9cf", 5)):
        amp = .16 if pos[1] < 10 else .05
        S.props.append(dict(kind="light", type="POINT", pos=pos, aim=aim, color=col, radius=2.2, name="light", size=(1, 1, 1),
                            keys=[(i / FPS, e * (1 + amp * (.6 * math.sin(7.3 * i / FPS + k) + .4 * math.sin(12.1 * i / FPS + 2 * k)))) for i in range(n)]))


def people(n):
    P, cam, mv = {1: clip1, 2: clip2, 3: clip3, 4: clip4}[n]()
    return P, cam, mv


def build():
    n = int(os.environ["CLIP"])
    S = anim.Scene("clip%d" % n, duration=DUR[n], set_name="ei_fire" if n == 4 else "ei_test")
    P, cam, mv = people(n)
    N = int(round(DUR[n] * FPS))
    data = {}
    for p in P:
        b = p.bake(FPS, N)
        S.actor(p.name, avatar=p.av, x=b[0][0]["loc"][0], y=b[0][0]["loc"][1])
        data[p.name] = b
        S.effects.append(dict(t=0, kind="resize", actor=p.name, floor=0.0, sizes=[p.s] * N))
        S.effects.append(dict(t=0, kind="bend", actor=p.name, parts={k: [round(f[1][k], 3) for f in b] for k in b[0][1]}))
    if n == 4:
        fire(S)
        S.look = dict(exposure=.0, sat=1.08, contrast=.03, bloom=.5, bloom_threshold=.8, bloom_size=.6, sun=dict(energy=.0001, elev=50., az=0., color="#ffd9a8", angle=8.), ambient=dict(color="#ffe0c0", strength=.5), haze=dict(color="#ffb060", start=28., scale=60., max=.30))
    mv(S.cut(0, **cam))
    old = S.bake

    def bake(fps=24):
        d = old(fps)
        for nm, b in data.items():
            for i, fr in enumerate(d["frames"]):
                fr["actors"][nm].update(b[i][0])
        return d
    S.bake = bake
    return S


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "check":
    for n in map(int, (sys.argv[2] if len(sys.argv) > 2 else "1,2,3,4").split(",")):
        print("clip", n)
        for p in people(n)[0]:
            check(p.name, p.s, p.bake(FPS, int(round(DUR[n] * FPS))))
