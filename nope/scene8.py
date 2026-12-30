"""Added after the first finished version: the fish under water, the long walk, and a real ending."""
from scene7 import *
import scene1

CUTS[:] = [c for c in CUTS if c[0] != "70"]                             # the old last shot is replaced below


# ------------------------------------------------------------------ under the sea
def deep(s, floor=0., surface=None, seed=1, area=(-13, 13, -16, 3)):
    """Clear blue water: sand, seaweed that sways, corals, slanting light and rising bubbles."""
    s.light("day", sky=("#1f6fae", "#2f93cc", "#8fe0f4"), amb=.95, sun=("#d6f6ff", 3.0, 66, 25), fill=.7, fillc="#9fdcff"); ground("#5fa9b4", 220, floor); hills_([(-20, -46, 22, 9, 1 - floor), (22, -52, 24, 12, 1 - floor), (0, -90, 50, 15, 2 - floor)], ("#3f8fb4", "#377fa8", "#3078a4"))
    rg = random.Random(seed); [rock((x, y, floor + .2), z, i, c) for i, (x, y, z, c) in enumerate(((-6.4, -6, 2.0, "#5f8fa0"), (7.2, -8, 2.6, "#567f98"), (3.6, -12, 1.5, "#6b9aa6"), (-9, -13, 2.8, "#4f7a96")))]; W_ = []
    for i in range(16):
        x, y = rg.uniform(*area[:2]), rg.uniform(*area[2:]); h = rg.uniform(2.2, 5.6)
        if abs(x) < 2.6 and y > -5: x += 5 * (1 if x > 0 else -1)
        g = grp(None, (x, y, floor)); tube([(.22 * math.sin(2.4 * q + i), 0, h * q) for q in np.linspace(0, 1, 14)], np.linspace(.22, .05, 14), mat(("#2f8f6a", "#3fa56a", "#56b36a")[i % 3], .5, spec=.4), g, 8, flat=.35); W_.append((g, i))
    for i, (x, y, c) in enumerate(((-4.6, -3.4, "#ff7f6a"), (5.0, -4.2, "#ff9ac0"), (8.8, -3.0, "#ffb04f"), (-8.6, -5.6, "#d98af0"))):
        for j in range(6): a = j * 1.05; tube(bez((x, y, floor), (x + .5 * math.cos(a), y + .5 * math.sin(a), floor + .8), (x + 1.0 * math.cos(a), y + .8 * math.sin(a), floor + 1.3 + .3 * (j % 3))), np.linspace(.20, .13, 16), mat(c, .7), None, 8)
    for i, (x, w) in enumerate(((-12.5, 1.6), (-8.6, .7), (-3.0, 1.9), (1.4, .8), (6.0, 1.5))):                                        # light falling through the water
        o = noshadow(mesh([(x, -14 - i, 34), (x + w, -14 - i, 34), (x + 1.5 * w + 4.5, -14 - i, floor), (x + 3.2, -14 - i, floor)], [(0, 1, 2, 3)], mat("#d8fbff", 1., emit=.5, alpha=.065, spec=0), False)); o.visible_diffuse = o.visible_glossy = False
    s.up(lambda t, i: [tf(g, g.location[:], (4 * math.sin(1.1 * t + k), 9 * math.sin(1.4 * t + .8 * k), 0)) for g, k in W_])
    if surface is not None:
        sf_ = Sheet(60, 70, mat(rough=1., vcol=True, spec=0), True, None, col=True); noshadow(sf_.ob); X, Y = np.meshgrid(np.linspace(-1, 1, 70), 20 - 260 * np.linspace(0, 1, 60) ** 2.2); X = X * (16 + .9 * (20 - Y)); far = np.clip((20 - Y) / 95, 0, 1)[..., None]; A_, B_, C_ = (np.array(lin(c)) for c in ("#6fcbe8", "#f2fdff", "#3189bf"))
        def up(t, i): h = np.sin(1.1 * X + 1.6 * t + .6 * np.sin(.8 * Y + t)) + np.sin(1.3 * Y - 1.3 * t + .7 * X); k = np.clip((h - .9) / .9, 0, 1)[..., None]; sf_.set(np.stack([X, Y, surface + .16 * h], -1), ((A_ * (1 - k) + B_ * k) * (1 - far) + C_ * far) * 1.7)
        s.up(up)


BUB = lambda: mat("#e6fbff", .05, emit=.35, alpha=.42, spec=1.)
def bubbles(s, at, n=26, seed=2, spread=(1.2, .8), size=(.07, .24), v=(1.4, 3.0), t0=-9., rate=1.4):
    """Bubbles leaving the place at(t) and wobbling up."""
    rg = random.Random(seed); D = [(noshadow(ball(rg.uniform(*size), BUB(), seg=14)), rg.random(), rg.uniform(-1, 1) * spread[0], rg.uniform(-1, 1) * spread[1], rg.uniform(*v)) for _ in range(n)]
    def up(t, i):
        for o, ph, x, y, w in D:
            u = (t / rate + ph) % 1; b = t - u * rate; p = np.array(at(b), float); d = u * rate; tf(o, p + [x * (.4 + u) + .12 * math.sin(7 * t + 9 * ph), y, w * d], None, (.4 + .6 * min(1, 4 * u)) * (1 - smooth((u - .85) / .15)) + .001 if b > t0 else .001)
    s.up(up)


def school(s, c, start, vel, n=9, seed=5, size=.42):
    """A few small fish passing by. They look along -x when not turned."""
    rg = random.Random(seed); D = [(tinyfish(None, size * rg.uniform(.8, 1.2), c), rg.uniform(-2.2, 2.2), rg.uniform(-1, 1), rg.uniform(-1.0, 1.0), rg.uniform(0, 6)) for _ in range(n)]; yw = 0 if vel[0] < 0 else 180
    s.up(lambda t, i: [tf(o, np.array(start, float) + np.array(vel, float) * t + [x, y, z + .15 * math.sin(3 * t + k)], (0, 0, yw + 14 * math.sin(13 * t + k))) for o, x, y, z, k in D])


def inbubble(s, scale=.5):
    """The Worm inside his own air bubble. place(loc, yaw, t, **face)"""
    w = Worm(None, scale=scale); b = noshadow(ball(1.62 * scale, mat("#e8fcff", .03, alpha=.09, spec=1.), seg=36)); h = noshadow(ball(.20 * scale, mat("#ffffff", .1, emit=1.), seg=12, squash=(1.5, .5, .8)))
    def place(p, yaw, t, **k): p = np.array(p, float) + [.10 * math.sin(1.3 * t), 0, .12 * math.sin(1.9 * t)]; w.set(p - [0, 0, 1.12 * scale], yaw, t, tail=.35, **k); tf(b, p + [0, 0, .02], (0, 0, 0), (1 + .03 * math.sin(3 * t), 1, 1 - .03 * math.sin(3 * t))); tf(h, p + np.array([.75, 1.05, .95]) * scale, (0, 35, 0))
    return place


@cut("71a", Q["dive"])
def _(s):                                                              # "And down they went." He dives through the surface
    deep(s, floor=-16, surface=9.2); F = Fish(scale=.95); W1 = inbubble(s, .52); d = s.d
    P = lambda t: np.array([3.0 - 3.6 * smooth((t + .15) / 1.5) - 1.0 * t, -1.0, 11.0 - 9.6 * smooth((t + .1) / 1.1) - 1.2 * t]); bubbles(s, lambda b: P(b) + [1.6, 0, 1.6], 46, 3, (1.7, 1.2), (.10, .40), (1.2, 3.4), -.2, .9); school(s, "#ffc24a", (-6, -6, 4.2), (4.2, 0, -.5), 8, 5, .5)
    def up(t, i):
        F.set(P(t), (-34 + 16 * smooth((t - .5) / .7), 0, 44), t, smile=.6, lid=.30, brow=(.4, -.1), fins=(.35 + .35 * math.sin(7 * t), .35 + .35 * math.sin(7 * t)), wag=2.2, full=1., gy=-.5, gx=-.3); W1(P(t) + [2.6 - .2 * t, 2.2, 3.0 - .4 * t], 20, t, gx=-.5, gy=-.6, turn=-20, brow=(.8, -.2, 0), open_=.25, lid=0, lean=-.1); s.frame((0, 0, 3.4 - 2.2 * smooth(t / d)), 10.6, 0, -4, fy=.42, fx=.5)
    s.up(up)


@cut("71b", WD_[71][4][1] - .10)
def _(s):                                                              # "Way, way down." Small fish, big sea
    deep(s, floor=0., seed=4); F = Fish(scale=.62); W1 = inbubble(s, .36); d = s.d; P = lambda t: np.array([3.4 - 2.7 * t, -4.0, 12.4 - 3.6 * t + .5 * t * t]); bubbles(s, lambda b: P(b) + [1.6, 0, .4], 24, 6, (.6, .6), (.06, .20), (1.4, 2.6), -9, 1.2); school(s, "#ff9a3a", (-7, -7, 6.0), (3.0, 0, .2), 12, 7, .42); school(s, "#ffe06a", (6, -3, 3.4), (-2.0, 0, .1), 9, 9, .34)
    def up(t, i):
        F.set(P(t), (-20 + 8 * smooth(t / d), 0, 62), t, smile=.5, lid=.34, brow=(.3, 0), fins=(.3 + .4 * math.sin(5 * t), .3 + .4 * math.sin(5 * t)), wag=1.8, full=1.); W1(P(t) + [2.3, 1.6, 1.9], 30, t, gx=-.6, gy=-.4, turn=-24, brow=(.4, 0, 0), lid=.1, smile=.2); s.frame((0, -4, 7.6 - 1.6 * smooth(t / d)), 12.6, 0, 2, fy=.40, fx=.5)
    s.up(up)


@cut("72", Q["knock"] - .12)
def _(s):                                                              # "It smells like fish in here!" from inside. He looks down at his tummy
    deep(s, seed=6); F = Fish(scale=1.12); W1 = inbubble(s, .62); k0, a, e = s.cue("knock"), s.S(72), s.E(72); bubbles(s, lambda b: (2.6, -2.0, 2.2), 14, 8, (.8, .6), (.06, .2), (1.4, 2.6), -9, 1.5); school(s, "#ffc24a", (-9, -8, 8.0), (3.4, 0, .1), 9, 3, .42)
    def up(t, i):
        kn = sum(boing(t, k0 + .15 * q, .10, 6, 14) for q in range(3)); tk = s.talk(72, t)["open_"]; lk = smooth((t - k0 - .10) / .25); F.set((-.5, 0, 5.3 + .22 * math.sin(1.7 * t)), (2, 0, 14), t, smile=.45 - .5 * lk, lid=.30 - .14 * lk, brow=(.2 + .6 * lk, -.3 * lk), gx=.10, gy=-1.0 * lk, fins=(.1 + .2 * math.sin(3 * t), .1 + .2 * math.sin(3 * t + .4)), wag=1.2, full=1. + 2.2 * kn + .55 * tk, squash=.35 * kn + .10 * tk)
        W1((2.45, 4.0, 3.3), 16, t, gx=-.7, gy=.45, turn=-24, brow=(.5, 0, .5), lid=.05, smile=.05); s.frame((0, 0, 4.9), 8.6 - .5 * smooth(t / s.d), 0, 2, fy=.38, fx=.5)
    s.up(up)


@cut("73", S[73] - .30)
def _(s):                                                              # "Well... that's rude." Hurt feelings. Hold.
    deep(s, seed=8); F = Fish(scale=1.35); r = s.W(73, 1)[1]; bubbles(s, lambda b: (.2, 3.6, 4.2), 7, 4, (.35, .3), (.06, .16), (1.4, 2.4), -9, 1.6); W1 = inbubble(s, .44)
    def up(t, i):
        k = smooth((t - .15) / .4); h = smooth((t - r) / .25); F.set((0, 0, 5.0 + .2 * math.sin(1.5 * t)), (5, 0, 0), t, lid=.30 + .10 * h, low=.2, brow=(.45, -.95 * k), gx=.55 * (1 - smooth((t - .55) / .2)), gy=-.45 * (1 - smooth((t - .55) / .2)), fins=(.1 + .1 * math.sin(3 * t), .1 + .1 * math.sin(3 * t + 1)), full=1., wag=.8, **{**ft(s, 73, t, .9), "smile": -.75 * k}); W1((-2.15, 4.4, 2.75), -14, t, gx=.6, gy=.6, turn=16, brow=(.3, -.5, 0), lid=.15, smile=-.2); s.frame((0, 0, 5.2), 8.0 - .7 * smooth(t / s.d), 0, 2, fy=.37, fx=.5)
    s.up(up)


# ------------------------------------------------------------------ the long walk
def flies(s, f, n=4):
    fl = [ball(.055, mat("#3a4a2a", 1.), seg=8) for _ in range(n)]
    def up(t, i): H = f.spot(i)["head"][0]; [tf(o, H + [1.0 * math.sin(4 * t + 2 * j) + .2 * math.sin(11 * t + j), .5 + .5 * math.cos(4 * t + 2 * j), .75 + .35 * math.sin(6 * t + 1.7 * j)]) for j, o in enumerate(fl)]
    s.up(up)


def walkman(s, x0, y0, yaw, v, dt, pose, lift=.24, wet=.6, dirx=None):
    """Jonah walking in a straight line at speed v; each foot is planted while the body passes over it."""
    a = r_(yaw); dx, dy = -math.sin(a), math.cos(a); X = lambda t: (x0 + dx * v * t, y0 + dy * v * t); F_ = rig.Feet(x0 - dx * v * .4, y0 - dy * v * .4, yaw, WHO["jonah"]["size"]); F_.walk(lambda t: (*X(min(t, s.d + 2)), yaw), -.4, s.d + .8, dt, 1, lift)
    f = s.folk("jonah", lambda t: (lambda q: dict(dict(x=X(t)[0], y=X(t)[1], yaw=yaw, le=22, re=22), **q))(pose(t, math.sin(math.pi * (t + .4) / dt))), *X(0), yaw, feet=F_, k=.4, wet=wet); weeds(s, f); flies(s, f); return f, X


@cut("74a", Q["walk0"])
def _(s):                                                              # "Nineveh was a long..." trudging, still soggy
    s.light("day", sun=("#fff0c8", 4.2, 44, 32)); ground("#e2cf94", 300); hs = [(-16, -40, 20, 7, 1.5), (17, -52, 24, 9, 1.5), (0, -80, 40, 11, 2)]; hills_(hs, ("#d9c080", "#cdb474", "#c2ab70")); tufts(110, (-12, 12, -26, 9), 6, c=("#a9b75a", "#8fa850"), flowers=False); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-24, 32, 4.5), (22, 42, 5)))]; [rock((x, y, 0), z, i, "#b5a07a") for i, (x, y, z) in enumerate(((4.2, -5, .7), (-4.8, -9, 1.0), (6, -14, 1.3)))]
    f, X = walkman(s, 0, -2.4, 0, 1.9, .34, lambda t, w: dict(mood="neutral", lid=.42, las=24 * w, ras=-24 * w, lar=8, rar=8, nod=8, tilt=5 * w, pitch=5, roll=2 * w)); w = Worm(None, scale=.30); s.up(lambda t, i: (w.set((1.75, X(t)[1] + 1.2, 0), 8, t, stretch=1 + .22 * math.sin(11 * t), gx=-.3, gy=.6, turn=-8, lid=.3, brow=(.3, 0, .2), smile=-.1), s.frame((0, X(t)[1], 4.35), 5.4, 0, 3, fy=.37, fx=.5)))


@cut("74b", WD_[74][5][1] - .12)
def _(s):                                                              # "... LONG walk away." The city is a dot
    s.light("day", sun=("#fff0c8", 4.2, 44, 32)); ground("#e2cf94", 500); minicity((27, -190, 0), .42); hills_([(-60, -170, 54, 10, 3), (75, -290, 84, 15, 3), (0, -360, 130, 20, 4)], ("#d2bb80", "#c6ae76", "#bba47a")); tufts(260, (-16, 16, -70, 8), 6, c=("#a9b75a", "#8fa850"), flowers=False); [cloud((x, -260, z), q, seed=i) for i, (x, z, q) in enumerate(((-46, 74, 9), (44, 92, 10)))]
    mesh([(x + k * w, y, .03) for x, y, w in ((0, 14, 1.5), (.3, -8, 1.4), (3.4, -34, 1.5), (13, -84, 1.8), (27, -176, 2.4)) for k in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(4)], mat("#cfb377", 1., spec=0), True)
    f, X = walkman(s, .2, -1.0, 180, 1.9, .34, lambda t, w: dict(mood="sad", lid=.4, las=20 * w, ras=-20 * w, lar=8, rar=8, nod=-4 + 16 * smooth((t - .35) / .35), pitch=2 + 7 * smooth((t - .35) / .35), roll=2 * w)); w = Worm(None, scale=.36); s.up(lambda t, i: (w.set((-2.2, 1.2, 0), 160 - 150 * smooth((t - .25) / .4), t, gx=0, gy=.2, lid=.2, brow=(.6, -.2, 0), smile=-.3), s.frame((0, -2, 5.2), 9.6 + .5 * smooth(t / s.d), 0, 7, fy=.38, fx=.5)))


@cut("75a", Q["gate"])
def _(s):                                                              # "And the city was so big..." in through the gate, looking up and around
    s.light("day"); city_square(2); f, X = walkman(s, 0, -8.6, 0, 3.0, .32, lambda t, w: dict(mood="awe", mouth="o" if t > .35 else "", las=20 * w, ras=-20 * w, lar=10, rar=10, nod=-16 * smooth((t - .1) / .3), gy=.7, turn=-34 * smooth((t - .15) / .3) + 66 * smooth((t - .75) / .35)), wet=.6); s.worm((1.95, -.8, 0), 12, .30, 2, gx=-.5, gy=.6, turn=-14)
    for n, x, y, yw in (("man3", -3.4, -5.4, 40), ("wom3", 3.8, -6.6, -40)): s.folk(n, lambda t, x=x: dict(mood="neutral", las=4, ras=4, le=14, re=14, turn=(12 if x < 0 else -12), **({} if t < .2 else {"nod": 2})), x, y, yw, k=abs(x), blinks=[.7])
    s.up(lambda t, i: s.frame((0, X(t)[1], 5.4), 7.6 - .5 * smooth(t / s.d), 0, -3, fy=.42, fx=.5))


@cut("75b", WD_[75][6][1] - .10)
def _(s):                                                              # "... it took three days just to walk through it." Roofs as far as you can see
    s.light("day", sun=("#fff0c8", 4.2, 46, 32)); ground("#d9c690", 700, -1.); [minicity((x, y, 0), 1., i + 1) for i, (x, y) in enumerate(((0, -34), (-46, -74), (46, -78), (0, -100)))]; hills_([(-120, -250, 110, 18, 6), (120, -270, 120, 22, 6)], ("#a9bd78", "#9ab069")); [cloud((x, -260, z), q, seed=i) for i, (x, z, q) in enumerate(((-40, 70, 9), (44, 84, 10)))]
    wallbox((16, 2.4, 6), BR("mini", "#d9b47e"), None, (0, 9.4, 6.6), None, .16); battlements(-8, 8, 10.3, 12.6, mat("#d9b47e", .92), None, .8, .5); w = Worm(None, scale=.95); n = s.W(75, 9)[1]
    s.up(lambda t, i: (w.set((1.35, 9.6, 12.6), 150 - 150 * smooth((t - n + .1) / .45), t, gx=.0, gy=.1, nod=-3 * s.beat(75, t), stretch=1.03 + .04 * s.beat(75, t), brow=(.7, -.1, 0), lid=.03, smile=.1, **s.talk(75, t)), s.cam.look((-.5 + 1.2 * t / s.d, 20.5, 17.6 + 1.2 * t / s.d), (0, -30, 3.0), 0, 40)))


def block(seed, zig=False):
    """Another part of the same huge city: no gate anywhere, just more houses."""
    import places as pl
    g, h = pl.gate, pl.house; pl.gate = pl.house = lambda *a, **k: None
    try: city_square(seed)
    finally: pl.gate, pl.house = g, h
    rg = random.Random(seed); cs = ["#dcb988", "#cfa877", "#e6caa0", "#c99b6b", "#d9b48f"]; x = -26 + rg.uniform(0, 3)
    while x < 26: w = rg.uniform(4.6, 7.2); house((x + w / 2, -9 - rg.uniform(0, 1.6), 0), (w, 5, rg.uniform(5.2, 10.5)), rg.choice(cs), None, int(x * 7) + seed, 0); x += w + rg.uniform(.1, 1.3)
    x = -40
    while x < 40: w = rg.uniform(6, 9); house((x + w / 2, -21, 0), (w, 5, rg.uniform(10, 15)), rg.choice(cs), None, int(x * 5) + seed, 0); x += w + .4
    if zig: [wallbox((22 - 5 * i, 12 - 2 * i, 5), BR("zig", "#e0b87c" if i % 2 else "#d3a468"), None, (-2, -36, 9 + 5 * i), None, .12) for i in range(4)]
    [jar(None, (rg.uniform(-10, 10), -5.6, 0), rg.uniform(.7, 1.1)) for _ in range(4)]


def street(s, seed, x0, v, dt, pose, look, w=6.4, fy=.37, yaw=88, **lk):
    s.light(look, **lk); city_square(seed) if seed == 3 else block(seed, seed == 5); f, X = walkman(s, x0, 1.2, yaw, v, dt, pose); return f, X


@cut("76a", Q["days"][0])
def _(s):                                                              # "So Jonah walked." Morning: brisk
    f, X = street(s, 3, 3.0, 3.7, .24, lambda t, w: dict(mood="neutral", las=30 * w, ras=-30 * w, le=30, re=30, pitch=5, turn=-46, nod=-3), "gold", sun=("#ffd9a8", 4.0, 22, 55)); w = Worm(None, scale=.30)
    s.folk("man1", lambda t: dict(mood="neutral", las=4, ras=4, le=14, re=14, turn=-34 + 60 * smooth(t / 1.1)), -1.2, -3.6, 0, k=1., blinks=[.8]); s.up(lambda t, i: (w.set((X(t)[0] + 2.3, 2.6, 0), 84, t, stretch=1 + .25 * math.sin(15 * t), turn=-40, gx=-.3, lid=.05, smile=.5, brow=(.4, 0, 0)), s.frame((X(t)[0] - .1, 1.2, 4.0), 6.6, 0, 3, fy=.38, fx=.5)))


@cut("76b", Q["days"][1])
def _(s):                                                              # "And walked." Noon: hot, and the baby has found a new sandal
    f, X = street(s, 7, 2.0, 2.3, .34, lambda t, w: dict(mood="worried", lid=.3, las=20 * w, ras=-20 * w, le=20, re=20, pitch=7, turn=-46, nod=4, tilt=4 * w), "day"); w = Worm(None, scale=.30); jr = jar(None, (0, 0, 0), .55)
    b = s.folk("baby", lambda t: dict(mood="happy", mouth="a" if math.sin(16 * t) > 0 else "", las=150, ras=150, lar=14, rar=14, le=20, re=20, turn=-20, tilt=6 * math.sin(9 * t)), -2.1, 2.6, -6, k=2., head=1.35)
    def up(t, i): z = b.spot(i); m = (z["l"][0] + z["r"][0]) / 2; tf(jr, m + [0, 0, .05], (0, 6 * math.sin(9 * t), 0), .55); w.set((X(t)[0] + 2.1, 2.6, 0), 84, t, stretch=1 + .22 * math.sin(10 * t), turn=-40, gx=-.3, lid=.35, smile=-.1); s.frame((X(t)[0] - .3, 1.2, 4.0), 6.6, 0, 3, fy=.38, fx=.5)
    s.up(up)


@cut("76c", Q["days"][2])
def _(s):                                                              # "And WALKED." So slow that the Worm passes him
    f, X = street(s, 5, .7, .95, .50, lambda t, w: dict(mood="sad", lid=.55, mouth="a" if math.sin(9 * t) > .2 else "", las=34 + 8 * w, ras=34 - 8 * w, lar=2, rar=2, le=8, re=8, pitch=20, turn=-44, nod=8, tilt=5 * w, roll=3 * w), "hot", sun=("#ffdca8", 3.9, 34, 45)); w = Worm(None, scale=.36)
    s.up(lambda t, i: (w.set((2.6 - 4.3 * t, 3.4, 0), 84, t, stretch=1 + .28 * math.sin(16 * t), turn=-50, gx=-.2, lid=.1, smile=.4, brow=(.5, 0, 0)), s.frame((X(t)[0] - .1, 1.2, 3.8), 6.4, 0, 3, fy=.38, fx=.5)))


@cut("77", Q["stopwalk"])
def _(s):                                                              # "Is this... STILL Nineveh?" Bent over, hands on his knees
    s.light("hot", sun=("#ffdca8", 3.9, 34, 45)); block(5, True); a = s.S(77); up_ = s.W(77, 2)[1] - .25; W_ = WHO["jonah"]["size"]; br = lambda t: math.sin(8.5 * t)
    def m(t): u = smooth((t - up_) / .35); return dict(sp(s, 77, t, 3), mood="worried", lid=.35 * (1 - u), mouth=s.says(77, t) or ("a" if br(t) > .1 and u < .5 and t < a else ""), pitch=26 * (1 - u) + 2.2 * br(t) * (1 - .5 * u), nod=-14 * (1 - u) - 3 * u, las=52 * (1 - u) + 24 * u, ras=52 * (1 - u) + 24 * u, lar=8 + 26 * u, rar=8 + 26 * u, lat=0, rat=0, le=4 + 40 * u, re=4 + 40 * u, turn=30 * math.sin(2.4 * (t - up_)) * u, gx=.4 * math.sin(2.4 * (t - up_)) * u)
    f = s.folk("jonah", m, 0, 0, 0, k=.4, wet=.5, blinks=[.3, up_ + .1]); weeds(s, f); flies(s, f, 5); sweat(s, f, 9); s.worm((1.75, 1.6, 0), 14, .30, 2, gx=-.5, gy=.6, turn=-14, lid=.2, brow=(.4, 0, .4)); [s.folk(n, lambda t, q=q: dict(mood="neutral", las=4, ras=4, le=14, re=14, nod=2, turn=q), x, y, yw, k=abs(x), blinks=[.9, 1.8]) for n, x, y, yw, q in (("wom1", -2.7, -4.6, 14, 6), ("man2", 2.9, -5.2, -16, -6))]
    s.up(lambda t, i: s.frame((0, .3, 3.9 + .45 * smooth((t - up_) / .35)), 5.6 - .4 * smooth(t / s.d), 0, 3, fy=.37, fx=.5))


@cut("78", S[78] - .22)
def _(s):                                                              # "Yep."
    s.light("hot", sun=("#ffdca8", 3.9, 34, 45)); block(5, True); w = Worm(None, scale=1.0); a = s.S(78); s.up(lambda t, i: (w.set((0, 2, 0), 0, t, gx=0, gy=.05, nod=9 * bump(t, a - .05, a + .08, a + .12, a + .35), lid=.34, smile=.12, brow=(.05, .05, .15), **s.talk(78, t)), s.frame((0, 2, 1.8), 3.7 - .25 * smooth(t / s.d), 0, 3, fy=.37, fx=.5)))


# ------------------------------------------------------------------ the end
@cut("70a", S[70] - .20)
def _(s):                                                              # "So when God says go..."
    finale(s); w = Worm(None, scale=1.0); e = s.W(70, 4)[1]
    s.up(lambda t, i: (w.set((0, 5.4, -.46), 0, t, gx=0, gy=0, nod=-4 * s.beat(70, t), stretch=1.03 + .05 * s.beat(70, t), brow=(.05, .15 * (1 - smooth((t - e) / .12)), 1.0 * smooth((t - e) / .12)), lid=.14, smile=.4, skew=.15 * smooth((t - e) / .15), **s.talk(70, t)), s.frame((0, 5.4, 1.38), 3.3 - .3 * smooth(t / s.d), 0, 3, fy=.37, fx=.5)))


@cut("70b", WD_[70][5][1] - .10)
def _(s):                                                              # "... what are YOU gonna say?" He leans right in
    finale(s); w = Worm(None, scale=1.0); e = s.W(70, 7)[1]; n = s.E(70)
    s.up(lambda t, i: (w.set((0, 5.4, -.46), 0, t, gx=0, gy=0, lean=.28 * smooth((t - e + .15) / .2), tilt=9 * smooth((t - n + .1) / .3), nod=-5 * s.beat(70, t), stretch=1.03 + .05 * s.beat(70, t), brow=(.35 + .3 * smooth((t - n) / .15), 0, .5), lid=.06, smile=.45, **s.talk(70, t)), s.frame((0, 5.4, 1.40), 2.85 - .25 * smooth(t / s.d), 0, 3, fy=.37, fx=.5)))


def everyone(s):
    beach(s); D = mat("#8a5a34", .95); lathe([(0, .30), (.35, .28), (.75, .12), (1.1, 0)], D, None, 30, loc=(-2.9, -2.2, 0), scale=1.2); lathe([(.0, .26), (.5, .24), (1.1, .1), (1.5, 0)], mat("#ead196", 1., spec=0), None, 30, loc=(2.2, 2.8, -.02))
    return Storm(scale=.92), Fish(scale=1.25), Plant(scale=.80), Worm(None, scale=.92)


FEET = [1., .85]
@cut("79", S[79] - .34)
def _(s):                                                              # ON IT! Everybody salutes
    st, F, P, w = everyone(s); a = s.S(79) - .02; W_ = WHO["jonah"]["size"]; lk = s.cue("turn")
    f = s.folk("jonah", lambda t: dict(mood="neutral" if t < a else "awe", las=4, ras=4, lar=8, rar=8, le=14, re=14, nod=-3 - 4 * boing(t, a, 1, 3, 5), gx=.8 * bump(t, a + .1, a + .2, a + .4, a + .5) - .8 * bump(t, a + .5, a + .6, a + .85, a + .95), turn=12 * bump(t, a + .1, a + .25, a + .4, a + .5) - 12 * bump(t, a + .5, a + .65, a + .85, a + .95)), 0, -.6, 0, k=.4, blinks=[a + .05])
    def up(t, i):
        sal = pop(t, a - .12, .30); h = boing(t, a - .1, .5, 2.6, 5); u = smooth((t - lk) / .3)
        st.set((.3, -3.2, 9.7 + h), 0, t, hands=(None, (2.6 + (1.45 - 2.6) * sal, .9 + .9 * sal, -1.05 + 2.25 * sal)), squash=-.12 * boing(t, a - .1, 1, 3, 5), smile=.9, brow=(.5, 0, 0), gy=-.2 - .6 * u, pit=12, **s.talk(79, t))
        F.set((4.0, -12.0, 3.4 + .8 * h), (4, 0, 14), t, fins=(.2, .2 + .8 * sal), smile=.9, brow=(.5, 0), lid=.24, gx=-.5 * u, gy=-.2, **ft(s, 80, t, 1.))
        P.set((-2.9, -2.2, .1), 6, t, salute=sal, brow=(.5, 0, 0), smile=1., H=4.4, tilt=-5 * sal, gx=.7 * u, turn=12 * u, **s.talk(81, t)); w.set((2.35, 3.0, .16), 0, t, flex=1.1 * pop(t, a - .06, .28, 1.4), stretch=1.05 + .16 * boing(t, a - .08, 1, 2.6, 4), brow=(.5, .3, 0), lid=.06, smile=.7, gx=-.8 * u, turn=-22 * u, gy=.3 * u, hat=(.10 * boing(t, a, 1, 4, 5), 0), **s.talk(82, t)); s.frame((.2, -1, 5.7), 9.6 - .5 * pop(t, a - .1, .35), 0, 3, fy=.42, fx=.5, roll=1.6 * boing(t, a, 1, 6, 5))
    s.up(up)


@cut("83", Q["turn"] + .12)
def _(s):                                                              # Everybody looks at Jonah. "Okay. On it." A real smile, a real salute. Hold. The end.
    st, F, P, w = everyone(s); o = s.W(83, 1)[1] - .02; k0 = s.S(83); W_ = WHO["jonah"]["size"]; hp = lambda t: smooth((t - o) / .2)
    f = s.folk("jonah", lambda t: dict(mood="neutral" if t < k0 - .05 else "happy", mouth=s.says(83, t), las=4, lar=8, rar=8, le=14, re=14, lid=.25 * (1 - smooth((t - k0) / .2)), nod=4 * bump(t, k0 - .25, k0 - .05, k0 + .2, k0 + .4) - 5 * boing(t, o, 1, 2.6, 5), gx=.9 * bump(t, .05, .12, .3, .38) - .9 * bump(t, .38, .45, .58, .64), tilt=3 * hp(t), **salute(0, -.6, 0, W_, pop(t, o - .14, .32))), 0, -.6, 0, k=.4, blinks=[k0 - .1, o + 1.3])
    def up(t, i):
        u = 1 - smooth((t - o - .30) / .3); c = smooth((t - o - .05) / .2); hop = lambda q: .32 * abs(math.sin(5.2 * (t - o) + q)) * c * (1 - smooth((t - o - 1.1) / .5))
        st.set((.3, -3.2, 8.7 + hop(0)), 0, t, hands=((-2.4, 1.0, -.6 + 1.7 * c), (2.4, 1.0, -.6 + 1.7 * c)), smile=1., brow=(.6, 0, 0), gy=-.8 * u - .1, pit=14, open_=.45 * c, wide=.6)
        F.set((3.7, -11.0, 3.4 + hop(1)), (4, 0, 14), t, fins=(.2 + .6 * c, .2 + .6 * c), smile=1., brow=(.6, 0), lid=.24, gx=-.6 * u, gy=-.1, mouth=.12 * c)
        P.set((-2.7, -2.2, .1), 6, t, bend=(.35 * math.sin(5.2 * (t - o)) * c, 0), brow=(.6, 0, 0), smile=1., H=4.4, gx=.8 * u, turn=14 * u, open_=.4 * c); w.set((1.95, 2.6, .20), 0, t, flex=c * .9, stretch=1.04 + .10 * boing(t, o, 1, 2.6, 4) + .3 * hop(2), brow=(.5, 0, .3), lid=.06, smile=.8, gx=-.85 * u, turn=-26 * u, gy=.35 * u, open_=.45 * c); s.frame((.1, -.6, 5.0 + .4 * c), 6.6 + 1.6 * smooth((t - o - .1) / .7), 0, 3, fy=.40, fx=.5)
    s.up(up)
