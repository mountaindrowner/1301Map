from scene5 import *


def hill(s, look="day", city=True, **k):
    """On top of the hill above Nineveh. The city is behind (toward -y), far below."""
    s.light(look, **k); ball(1, mat(dict(gold="#b9bd62", hot="#b3b06a").get(look, "#a9c76a"), .95, spec=.05), None, (0, 0, -9), squash=(24, 17, 9), seg=80); ground("#d9c690" if look != "gold" else "#dfc07e", 500, -13); hf = lambda x, y: -9 + 9 * math.sqrt(max(0, 1 - (x / 24) ** 2 - (y / 17) ** 2)); tufts(130, (-9, 9, -7, 9), 4, c=("#8db653", "#b7bf5c"), hf=hf, flowers=False)
    if city: minicity((0, -72, -13), .72)
    hills_([(-74, -175, 78, 16, 14), (60, -185, 84, 17, 14), (-6, -240, 120, 20, 14)], dict(gold=("#bfa872", "#b39c64", "#c9b584"), hot=("#c2b070", "#b5a468", "#cdbd84")).get(look, ("#a9bd78", "#9ab069", "#b4c48a"))); [cloud((x, -170, z), q, "#ffffff" if look != "gold" else "#ffe3bd", i) for i, (x, z, q) in enumerate(((-34, 44, 6), (30, 54, 7)))]; return hf


TOP = np.array([0, .34, 1.36, 1.])
def seat(x=0, y=0): return rock((x, y - .42, .22), 1.05, 7, "#a89a80")
def strawhat(parent=None, s=1.):
    g = grp(parent, scale=s); lathe([(1.35, 0), (1.40, .05), (.72, .10), (.70, .5), (.52, .72), (0, .76)], mat("#e0b45a", .8), g, 32); lathe([(.715, .12), (.73, .14), (.72, .28), (.70, .30)], mat("#b5452f", .8), g, 32); return g
def sweat(s, f, n=7):
    W_ = mat("#bfe9ff", .1, spec=.9); rg = random.Random(1); D = [(ball(.085, W_, squash=(1, 1, 1.5), seg=10), rg.choice((-1, 1)) * rg.uniform(.45, .80), rg.uniform(0, 1), rg.uniform(.8, 1.3)) for _ in range(n)]
    def up(t, i):
        H = f.spot(i)["head"]
        for b, x, p, v in D: u = (v * t + p) % 1; q = H[0] + H[1] @ np.array([x * (1 + .5 * u), .70 + .1 * u, .55 - 1.5 * u * u]); tf(b, q if not f.plat else (f.plat(t) @ np.array([*q, 1.]))[:3])
    s.up(up)


@cut("54a", S[54] - .16)
def _(s):                                                              # everybody was happy!
    s.light("day", sun=("#ffe9ba", 4.4, 42, 30)); city_square(5)
    for j, (n, x, y, yw) in enumerate(PARTY[:5] + (("man4", -3.8, -3.2, 20),)): z = WHO[n]["size"]; s.folk(n, lambda t, j=j: (lambda c: dict(mood="happy", mouth="a" if (j + int(4 * t)) % 3 else "", las=130 + 34 * c, ras=130 - 34 * c, lar=20, rar=20, le=20, re=20, hip=1.86 + .12 * abs(c), roll=4 * c, turn=8 * c))(math.sin(8.6 * t + 1.7 * j)), x, y, yw, k=j * 1.3, sack=True)
    s.folk("baby", lambda t: dict(mood="happy", las=20, ras=150 + 16 * math.sin(10 * t), lar=10, rar=16, le=20, re=10, hip=1.9 + .08 * math.sin(10 * t)), -.9, 2.6, 0, k=2., head=1.35, sack=True); s.worm((2.4, 2.6, 0), 12, .28, 2, gx=-.3, gy=.5, smile=.6, turn=-10); s.up(lambda t, i: s.frame((0, 0, 4.7), 7.4 - .3 * t, 0, 4, fy=.35, fx=.5))


@cut("54b", WD_[54][3][1] - .08)
def _(s):                                                              # except one guy
    s.light("day", sun=("#ffe9ba", 4.4, 42, 30)); city_square(5); st = s.cue("stop2"); fz = lambda t: smooth((t - st) / .15)
    for j, (n, x, y, yw) in enumerate((("man1", 2.6, -3.2, -20), ("wom1", -2.6, -3.2, 20), ("man2", -.2, -5.0, 0))): s.folk(n, lambda t, j=j: (lambda c, f: dict(mood="happy" if f < .5 else "neutral", las=(130 + 34 * c) * (1 - .6 * f), ras=(130 - 34 * c) * (1 - .6 * f), lar=20, rar=20, le=20, re=20, hip=1.86 + .12 * abs(c) * (1 - f) + .1 * f, turn=8 * c * (1 - f) + (18, -18, 0)[j] * f))(math.sin(8.6 * t + 1.7 * j), fz(t)), x, y, yw, k=j * 1.3, sack=True, blinks=[st + .5 + .2 * j])
    s.folk("jonah", lambda t: dict(CROSS, mood="neutral", lid=.45, pitch=-3, nod=2, turn=3 * math.sin(2 * t)), 0, .8, 0, k=.4, wet=0, blinks=[st + .35]); s.worm((-1.9, 2.0, 0), -14, .26, 2, gx=.6, gy=.7, turn=16); s.up(lambda t, i: s.frame((0, .8, 4.75), 6.2 - 1.9 * smooth((t - .1) / 1.1), 0, 3, fy=.36, fx=.5))


@cut("55a", S[55] - .15)
def _(s):                                                              # "Nope."
    s.light("day", sun=("#ffe9ba", 4.4, 42, 30)); city_square(5); a = s.S(55); s.folk("jonah", lambda t: dict(CROSS, mood="smug" if t < a - .02 else "neutral", mouth=s.says(55, t), nod=2 - 7 * boing(t, a - .1, 1, 2, 4), turn=9 * boing(t, a, 1, 2.2, 3.5), lid=.3, pitch=-3), 0, 0, 0, k=.4, blinks=[a + .75]); s.worm((1.7, .8, 0), 16, .24, 3, turn=-14); s.up(lambda t, i: s.frame((0, .4, 4.75), 3.6 - .3 * pop(t, a - .1, .4), -3, 2, fy=.37))


@cut("55b", WD_[55][1][1] - .12)
def _(s):                                                              # "I knew it! I KNEW you'd be nice to them!"
    s.light("day", sun=("#ffe9ba", 4.4, 42, 30)); city_square(5); kn = s.W(55, 5)[1]
    s.folk("jonah", lambda t: (lambda v, w: add(dict(sp(s, 55, t, 4), mood="angry"), las=30 + 50 * v + 20 * w * math.sin(12 * t), ras=30 + 50 * v - 20 * w * math.sin(12 * t), lar=26, rar=26, le=60 - 20 * v, re=60 - 20 * v, lat=-20, rat=-20, pitch=-6 * bump(t, kn - .3, kn - .1, kn - .06, kn + .05) + 7 * v, hip=1.93 + .07 * abs(math.sin(6 * t)) * w, turn=8 * math.sin(4 * t)))(smooth((t - kn + .06) / .12), smooth((t - kn) / .3)), 0, 0, 0, k=.4, blinks=[.5]); s.worm((-1.8, .9, 0), -16, .24, 3, turn=14, brow=(.6, -.2, 0), lid=0); s.up(lambda t, i: s.frame((0, .4, 4.7), 4.6 - .5 * smooth((t - kn + .1) / .2), 4 - 3 * t, 2, fy=.37, roll=1.5 * math.sin(16 * t) * bump(t, kn, kn + .05, kn + .2, kn + .5)))


@cut("55c", WD_[55][8][1] - .10)
def _(s):                                                              # stomps up the hill and sits with his back to the city
    hf = hill(s); a, b = s.cue("stomp"), s.cue("sit"); seat(0, 0); sz = WHO["jonah"]["size"]; T0 = a + .02; p = lambda t: np.clip((t + .2) / (T0 + .2), 0, 1); y = lambda t: 1.25 - .65 * p(t); X = lambda t: 3.3 * (1 - p(t)) ** .9; Y_ = lambda t: 78 * (1 - smooth((p(t) - .62) / .38)); F_ = rig.Feet(3.3, 1.25, 78, sz); F_.walk(lambda t: (X(t), y(t), Y_(t)), -.2, T0, .26, 1, .55); u = lambda t: smooth((t - T0 - .02) / .22)
    s.folk("jonah", lambda t: dict(mix(dict(las=34 * math.sin(2 * math.pi * t / .6), ras=-34 * math.sin(2 * math.pi * t / .6), le=70, re=70, lar=8, rar=8), CROSS, smooth((t - b + .05) / .25)), x=X(t), y=y(t), yaw=Y_(t), hem=.12 * (1 - u(t)), mood="angry", mouth=s.says(55, t), hip=None if u(t) <= 0 else 2 - .99 * u(t) - .12 * boing(t, b, 1, 3, 5), fk=(88, 86, 88, 90, u(t)), air=False, pitch=6 - 8 * u(t), nod=4 + 8 * boing(t, b, 1, 2, 4), turn=-.7 * Y_(t)), 3.3, 1.25, 78, feet=F_, k=.4, blinks=[b + .5], plat=lambda t: M4((0, 0, hf(0, y(t))))); s.worm((-2.3, 1.4, 0), -16, .26, 2, gx=.5, gy=.5, turn=-14); s.up(lambda t, i: s.frame((X(t) * .45, y(t) * .5, 4.4 - .8 * u(t)), 6.0 - .4 * t, 3, 8, fy=.37, fx=.5, roll=1.2 * boing(t, b, 1, 7, 6)))


HOT = dict(look="hot")
SLUMP = dict(las=6, ras=6, lar=16, rar=16, le=10, re=10)


@cut("56a", S[56] - .16)
def _(s):                                                              # it was hot: Jonah melts
    hill(s, "hot"); seat(); sun = ball(5.0, mat("#fff2b0", emit=2.4), None, (-15, -150, 30), seg=30); noshadow(sun); m = lambda t: smooth(t / 1.4)
    f = s.folk("jonah", lambda t: dict(SITG, **SLUMP, mood="worried" if t < .6 else "sad", lid=.3 + .3 * m(t), mouth="a" if t > .7 else "", nod=-14 * m(t) + 3 * math.sin(5 * t), tilt=14 * m(t), pitch=-9 * m(t), roll=7 * m(t)), 0, 0, 0, k=.4, plat=lambda t: M4(scale=1) @ np.diag([1 + .10 * m(t), 1 + .06 * m(t), 1 - .15 * m(t), 1])); sweat(s, f, 9); w = Worm(None, scale=.28); fan = blob([(0, -.5), (.4, .1), (.25, .6), (0, .75), (-.25, .6), (-.4, .1)], mat("#4f9e3a", .7), .04)
    s.up(lambda t, i: (w.set((-1.9, 1.5, 0), -12, t, lid=.45, brow=(.2, -.5, 0), open_=.3, gx=.4, stretch=.92), tf(fan, (-2.35, 1.7, .55), (0, 30 + 28 * math.sin(13 * t), 0), .75), s.frame((0, 0, 3.9), 5.4 - .3 * t, -4, 4, fy=.39, fx=.5)))


@cut("56b", WD_[56][3][1] - .10)
def _(s):                                                              # so God grew him a plant: light on the ground, a little sprout
    hill(s, "hot", sun=("#ffe0ae", 3.8, 60, 20)); P = Plant(scale=.95); D = mat("#8a6a3e", .95); lathe([(0, .22), (.35, .20), (.75, .09), (1.1, 0)], D, None, 30, loc=(0, 0, 0)); fw = s.cue("fwoop"); w = Worm(None, scale=.62); seat(1.9, -3.6)
    s.folk("jonah", lambda t: dict(SITG, **SLUMP, mood="sad", lid=.6, nod=10, tilt=12, turn=-30 * smooth((t - .4) / .4), pitch=8), 1.9, -3.6, 0, k=.4)
    s.up(lambda t, i: (P.set((0, 0, .1), 0, t, grow=.03 + .20 * pop(t, .3, .5) + .015 * math.sin(20 * t) * smooth((t - .8) / .4), brow=(.3, 0, 0), smile=.8, H=4.4), w.set((-1.2, .7, 0), 16, t, gx=.7, gy=.1, turn=24 * smooth((t - .3) / .2), lid=.02, brow=(.7 * smooth((t - .3) / .2), 0, 0), smile=0.), s.frame((.62, 0, 1.95), 6.0 - .4 * t, 4, 8, fy=.38, fx=.5)))


def shady(s, look="day", **k): hf = hill(s, look, **k); return hf


@cut("57", Q["fwoop"] - .06)
def _(s):                                                              # "On it!" FWOOP. Instant shade.
    hill(s, "hot"); seat(1.15, 0); L = s.L; P = Plant(scale=1.05); fw = s.cue("fwoop"); a = s.S(57); D = mat("#8a6a3e", .95); rg = random.Random(1); dr = [(ball(rg.uniform(.06, .17), D, seg=8), rg.uniform(0, 6.28), rg.uniform(1, 3), rg.uniform(3, 7)) for _ in range(20)]
    s.folk("jonah", lambda t: dict(SITG, **SLUMP, mood="sad" if t < fw + .12 else "awe", lid=.5 * (t < fw + .12), nod=8 - 20 * smooth((t - fw - .1) / .2), gy=smooth((t - fw - .1) / .1), gx=-.5, turn=16 * smooth((t - fw - .1) / .2)), 1.15, 0, 0, k=.4)
    s.worm((3.0, 1.6, 0), 14, .26, 2, gx=-.6, gy=.8, turn=-18, lid=0, brow=(.7, 0, 0))
    def up(t, i):
        L["sun"].data.energy = 3.7 - .9 * smooth((t - fw) / .2); g = pop(t, fw, .42, 1.6); sal = pop(t, a - .06, .28); P.set((-1.5, -.5, 0), 0, t, grow=max(.22, g), salute=0 if t < a - .1 else sal, **s.talk(57, t), brow=(.5, 0, 0), bend=(1.0 * g + .4 * boing(t, fw, 1, 2.4, 4), .2), H=5.6, spread=1.5, tilt=4)
        for b, q, v, vz in dr: tt = t - fw; tf(b, (-1.5 + (.3 + v * max(0, tt)) * math.cos(q), -.5 + (.3 + v * max(0, tt)) * math.sin(q), max(.05, .1 + vz * max(0, tt) - 8 * max(0, tt) ** 2)), None, 1 if tt > 0 else .01)
        s.frame((0, 0, 4.9), 6.4 - .2 * t, 0, 4, fy=.38, fx=.5)
    s.up(up)


@cut("58a", S[58] - .16)
def _(s):                                                              # "Finally. I love you, plant." a hug
    hill(s); P = Plant(scale=1.0); g = s.W(58, 1)[1] - .25; W_ = WHO["jonah"]["size"]; X = .98
    s.folk("jonah", lambda t: (lambda v: dict(sp(s, 58, t, 2), mood="happy" if v < .5 else "smug", lid=1. if v > .8 and s.says(58, t) == "" else .5 * v, yaw=38, lato=(-1.10, 1.05, 3.5, v), rato=(-1.35, .75, 2.75, v), tilt=-14 * v, turn=-26 * v, roll=-5 * v + 2.5 * math.sin(3 * t) * v, las=10, ras=10))(smooth((t - g) / .35)), X, 0, 38, k=.4); s.worm((2.6, 1.5, 0), 14, .26, 2, gx=-.6, gy=.7, turn=-16)
    s.up(lambda t, i: (P.set((-.72, .30, 0), 0, t, H=5.0, bend=(.35 * smooth((t - g) / .4) + .1 * math.sin(3 * t), 0), tilt=10 * smooth((t - g) / .4), brow=(.4, 0, 0), smile=1., lid=.6 * bump(t, g + .3, g + .5, g + 1.2, g + 1.5), gx=.4), s.frame((.1, 0, 4.9), 6.0 - .3 * t, 0, 3, fy=.37, fx=.5)))


@cut("58b", Q["hat2"] - .62)
def _(s):                                                              # a tiny hat for the plant
    hill(s); P = Plant(scale=1.0); h = s.cue("hat2"); H = strawhat(None, .5); W_ = WHO["jonah"]["size"]; tp = lambda t: np.array([-.70, .25, 6.62])
    f = s.folk("jonah", lambda t: (lambda v, e: dict(mood="happy", yaw=30, rato=None, lato=(.30, 1.55, 4.9 + 1.7 * smooth((t - h + .32) / .16) - .2 * smooth((t - h + .10) / .1), v * (1 - .9 * e)), nod=-10 * v, turn=-6, gy=.7 * v, las=10, ras=10, lar=6, le=20))(smooth((t + .25) / .3), smooth((t - h - .05) / .22)), 1.25, .1, 30, k=.4)
    def up(t, i):
        P.set((-.72, .20, 0), 0, t, H=4.6, bend=(.05 * math.sin(3 * t), 0), brow=(.4 + .4 * smooth((t - h) / .1), 0, 0), smile=1., gx=.2 * (t < h), gy=.6 * (1 - smooth((t - h) / .1)), tilt=5 * boing(t, h, 1, 2.4, 4)); l = f.spot(i)["l"][0]; M = np.array(P.head.matrix_basis)
        top = np.array([-.72, .20, 0]) + (M @ TOP)[:3] ; c = smooth((t - h + .22) / .22); q = (l + np.array([-.10, .55, .10])) * (1 - c) + (top + [0, 0, .06]) * c + np.array([0, .5, .9]) * math.sin(math.pi * c); tf(H, q, M[:3, :3] / np.linalg.norm(M[:3, 0]) if t > h else (-26 * (1 - c), 6, 0), .62 * (1 + .3 * boing(t, h, 1, 3, 5))); s.frame((-.1, 0, 5.35), 4.9 - .3 * smooth(t / s.d), 0, 2, fy=.36, fx=.5)
    s.up(up); s.worm((-2.1, 1.3, 3.2), -14, .2, 1) if False else None; s.worm((2.3, 1.7, 2.9), 14, .01, 2)


@cut("59a", S[59] - .18)
def _(s):                                                              # "Wait. Plant. Hill. Pouting."
    hill(s); w = Worm(None, scale=1.0); sc = scroll(None, .5); P = Plant(scale=1.1); H = strawhat(None, .55); tufts(20, (-2.5, 2.5, 5.2, 6.6), 3, s=.7, flowers=False); ks = [s.W(59, j)[1] for j in range(4)]; seat(2.6, -4)
    s.folk("jonah", lambda t: dict(SITG, **CROSS, mood="smug", nod=4, tilt=5 * math.sin(1.4 * t)), 2.6, -4, -10, k=.4)
    def up(t, i):
        P.set((-2.3, -4.2, 0), 0, t, H=3.1, bend=(.9, 0), spread=1.4, brow=(.4, 0, 0), smile=1.); M = np.array(P.head.matrix_basis); tf(H, np.array([-2.3, -4.2, 0]) + (M @ TOP)[:3] * 1.1, (0, 6, 0), .80)
        j = sum(t > k - .05 for k in ks); hi = max(boing(t, k - .05, 1, 2.2, 5) for k in ks); q = s.talk(59, t); gx = (0, .1, -.75, .1, .75)[min(j, 4)]; w.set((0, 6, -.56), 0, t, gx=gx, gy=-.1 if j < 2 else .35, turn=-20 * gx, stretch=1.02 + .16 * hi, lid=.30 if j < 1 else .0, brow=(.1 + .22 * j, .1, .3 * (j < 2)), smile=0., nod=-4 * hi, big=1 + .03 * j, **q); tf(sc, (-.95, 6.9, .75 + .04 * math.sin(3 * t)), (4, 8, 22), .5); s.frame((0, 6, 1.35), 3.7 - .35 * smooth(t / s.d), 0, 6, fy=.36, fx=.5)
    s.up(up)


@cut("59b", WD_[59][4][1] - .12)
def _(s):                                                              # "IT'S MY PART!" drops the scroll
    hill(s); w = Worm(None, scale=1.0); sc = scroll(None, .5); dr = max(.05, s.cue("drop2") - .35); tufts(20, (-2.5, 2.5, 5.2, 6.6), 3, s=.7, flowers=False); a = .10
    def up(t, i):
        j = boing(t, a, 1, 2.6, 3); q = s.talk(59, t); w.set((0, 6, -.56 + .35 * abs(math.sin(7.5 * t)) * smooth(t / .1)), 0, t, stretch=1.10 + .22 * j + .06 * math.sin(15 * t), big=1.12, brow=(.9, 0, 0), lid=0, smile=.9, gx=0, gy=0, hat=(.12 * abs(math.sin(7.5 * t)), 6 * math.sin(15 * t)), tilt=5 * math.sin(7.5 * t), **{**q, "open_": min(1, q["open_"] * 1.3)}); v = max(0, t - dr); tf(sc, (-.95 - .3 * v, 6.9, max(-.55, .75 - 7 * v * v)), (4 + 80 * min(1, 2.4 * v), 8, 22), .5); s.frame((0, 6, 1.35), 3.2 - .35 * smooth(t / .3), 0, 5, fy=.36, fx=.5, roll=2 * math.sin(17 * t) * math.exp(-3 * t))
    s.up(up)


@cut("60a", S[60] - .15)
def _(s):                                                              # "ON IT!" the biggest DING
    s.light("gold", sun=("#fff0c8", 4.4, 40, 30)); w = Worm(None, scale=1.0); a = s.S(60); O, Y_ = mat("#ff9d2e", 1., emit=.55, spec=0), mat("#ffd24a", 1., emit=.75, spec=0); R = grp(None, (0, -6, 2.0)); [mesh([(0, 0, 0), (30 * math.cos(q), 0, 30 * math.sin(q)), (30 * math.cos(q + math.pi / 12), 0, 30 * math.sin(q + math.pi / 12))], [(2, 1, 0)], O if j % 2 else Y_, False, R) for j, q in enumerate(np.arange(24) * math.pi / 12)]; ground("#e2b04a")
    s.up(lambda t, i: (tf(R, (0, -6, 2.0), (0, 40 * t, 0)), w.set((0, 2, 0), 0, t, flex=1.15 * pop(t, a - .06, .28, 1.4), stretch=1.05 + .18 * boing(t, a - .08, 1, 2.6, 4) - .14 * bump(t, a - .22, a - .12, a - .1, a), brow=(.35, .9, 0), lid=.08, smile=.7, hat=(.10 * boing(t, a, 1, 4, 5), 0), gx=0, gy=0, **{**s.talk(60, t), "open_": min(1, 1.25 * s.talk(60, t)["open_"])}), s.frame((0, 2, 1.85), 3.3 - .5 * pop(t, a - .1, .35), 0, 0, fy=.36, fx=.5, roll=3 * boing(t, a, 1, 6, 5))))


@cut("60b", Q["train"] - .03)
def _(s):                                                              # training: push-ups
    hill(s, city=False); g = grp(None, (.35, 4, .1)); w = Worm(g, scale=.9); b = [ball(.5, mat("#8f8a80", .9), None, (x, 3.2, .3), seg=20) for x in (-2.2, 2.3)]
    s.up(lambda t, i: (tf(g, (1.3, 4, -.06 + .34 * abs(math.sin(15 * t))), Rz(r_(0)) @ Ry(r_(-76 + 10 * abs(math.sin(15 * t))))), w.set((0, 0, 0), 26, t, flex=1., tail=.2, brow=(.2, .9, 0), lid=.15, smile=-.2, open_=.3 * (math.sin(15 * t) > 0), wide=.9, turn=0), s.frame((.1, 4, .95), 4.3, 0, 8, fy=.40, fx=.5)))


@cut("60c", Q["train"] + .38)
def _(s):                                                              # training: a tiny sprint
    hill(s, city=False); w = Worm(None, scale=.85); D = mat("#e4d3a8", 1., spec=0); du = [(ball(.13 + .05 * (j % 3), D, seg=10), j * .035) for j in range(12)]; X = lambda t: -2.2 + 9.5 * t
    def up(t, i):
        w.set((X(t), 4, -.22 + .34 * abs(math.sin(20 * t))), -72, t, lean=.5, stretch=1.0 + .20 * math.sin(40 * t), brow=(.2, .9, 0), lid=.05, smile=.1, open_=.3, turn=30, hat=(.08, -8), tail=1.); [tf(b, (X(t - d - .03) - .5, 4 + .2 * math.sin(9 * j), -.12 + 1.2 * min(t, d)), None, max(.01, (1 - d * 1.8) * (t > d))) for j, (b, d) in enumerate(du)]; s.frame((X(t) * .75, 4, 1.05), 4.6, 0, 7, fy=.40, fx=.5)
    s.up(up)


@cut("60d", Q["train"] + .79)
def _(s):                                                              # training: click goes the helmet strap
    hill(s, city=False); w = Worm(None, scale=1.0); st = tube([(.545 * math.sin(q), .10, -.60 * math.cos(q) + .08) for q in np.linspace(-1.75, 1.75, 30)], .045, mat("#3a2a1a", .6), w.head, 8, flat=.7); bk = box((.16, .10, .14), mat("#f3c33a", .3, spec=.7), w.head, (.44, .20, -.26), bev=.03); c = .17
    s.up(lambda t, i: (tf(st, (0, .02, -.10 + .10 * smooth((t - c + .08) / .08))), w.set((0, 5, -.38), 0, t, hat=(.16 * (1 - smooth((t - c + .08) / .08)), 0), stretch=1.02 - .12 * boing(t, c, 1, 4, 6), brow=(.1, 1., 0), lid=.22, smile=.1, gx=0, gy=0), s.frame((0, 5, 1.55), 2.3 - .15 * smooth(t / .3), 0, 1, fy=.37, fx=.5)))


def biteshot(s, k, w0, yaw):
    """Chomp k (0, 1, 2) on the stem. The stem gets thinner each time."""
    hill(s, city=False); c = s.cue("chomp", k); G = mat("#57a83c", .55); r = [(.44, .30), (.30, .18), (.18, .07)][k]; sh = lambda q: lathe([(.50, 0), (.44, .3), (.43, .75), (.40, .92), (q, 1.14), (q, 1.22), (.40, 1.46), (.42, 2.), (.40, 9)], G, None, 30); A, B_ = sh(r[0]), sh(r[1]); w = Worm(None, scale=.78); rg = random.Random(k); ch = [(ball(rg.uniform(.05, .13), mat("#8fd060", .7), seg=8), rg.uniform(0, 6.28), rg.uniform(1, 3), rg.uniform(1, 5)) for _ in range(18)]; lathe([(0, .16), (.7, .16), (1.3, 0)], mat("#8a6a3e", .95), None, 30)
    def up(t, i):
        an = smooth((t - c + .20) / .12) * (1 - smooth((t - c + .05) / .05)); v = t - c; tf(A, None or (0, 0, 0), (0, 0, 0), 1 if v < 0 else .001); tf(B_, (0, 0, 0), (0, 0, 1.5 * boing(t, c, 1, 8, 7)), 1 if v >= 0 else .001); w.set((1.12 + .22 * an - .20 * smooth((t - c + .06) / .06) * math.exp(-2 * max(0, v)), .42, .10), 58, t, turn=-8, side=0, lean=.22 - .35 * an, open_=.95 * an + .25 * abs(math.sin(22 * v)) * (v > .05), wide=.8, smile=.1, brow=(.2, .9, 0), lid=.05, gx=-.1, gy=-.1, stretch=1.0 + .10 * an - .14 * boing(t, c, 1, 4, 6))
        for b, q, u, z in ch: tf(b, (.35 + u * math.cos(q) * max(0, v), .35 + abs(u * math.sin(q)) * max(0, v), 1.2 + z * v - 9 * v * v), None, 1 if v > 0 else .001)
        s.frame((.62, .3, 1.55), w0 - .15 * smooth(t / s.d), yaw, 3, fy=.39, fx=.5, roll=2.5 * boing(t, c, 1, 7, 7))
    s.up(up)


@cut("61a", Q["chomp"][0] - .20)
def _(s): biteshot(s, 0, 4.4, 0)
@cut("61b", Q["chomp"][1] - .16)
def _(s): biteshot(s, 1, 3.5, -8)
@cut("61c", Q["chomp"][2] - .16)
def _(s): biteshot(s, 2, 2.8, 6)


@cut("61d", Q["tip"] - .18)
def _(s):                                                              # the plant tips over in slow motion, still smiling
    hill(s); seat(2.7, -1.0); P = Plant(scale=1.0); H = strawhat(None, .5); a, b = s.cue("tip"), s.cue("down"); ti = lambda t: -86 * (np.clip((t - a) / (b - a), 0, 1) ** 2.2) + 7 * boing(t, b, 1, 3, 5)
    s.folk("jonah", lambda t: dict(SITG, mood="smug" if t < a + .35 else "awe", mouth="" if t < a + .35 else "o", las=10 + 70 * smooth((t - a - .5) / .8), ras=10 + 70 * smooth((t - a - .5) / .8), lar=10, rar=10, le=20, re=20, turn=34 * smooth((t - a - .35) / .5), gx=-.7 * smooth((t - a - .3) / .2), nod=6 * smooth((t - b + .5) / .5)), 2.7, -1.0, 0, k=.4); w = Worm(None, scale=.42)
    def up(t, i):
        P.set((.55, .4, .05), 0, t, tip=ti(t), H=5.0, spread=1.3, smile=1., brow=(.5, 0, 0), open_=.12, lid=0, gx=0, gy=-.1); R = np.array(P.root.matrix_basis); M = R @ np.array(P.head.matrix_basis); q = (M @ TOP)[:3]; hb = max(0, t - b); tf(H, q + np.array([-.5 * min(hb, .3), .5 * min(hb, .3), 0]), M[:3, :3] / np.linalg.norm(M[:3, 0]), .62); w.set((1.45, 1.5, 0), 40 * (1 - smooth((t - a) / .3)), t, gx=-.4, gy=.7, turn=16, brow=(.5, .3, 0), lid=.1, smile=.4, open_=.1 * abs(math.sin(14 * t)) * (t < a + .6)); s.frame((.9 - 3.5 * smooth((t - a - .2) / (b - a - .2)), 0, 4.6 - 1.7 * smooth((t - a - .5) / (b - a - .5))), 7.8, 0, 5, fy=.38, fx=.5, roll=1.5 * boing(t, b, 1, 6, 5))
    s.up(up)


@cut("62", S[62] - .18)
def _(s):                                                              # "I've been training my whole life." A tiny burp.
    hill(s, city=False); w = Worm(None, scale=1.0); b = s.cue("burp"); lathe([(.50, 0), (.44, .3), (.42, .8), (.30, 1.0), (.10, 1.12), (0, 1.1)], mat("#57a83c", .55), None, 30, loc=(-1.35, 4.4, -.32)); lathe([(0, .16), (.7, .16), (1.3, 0)], mat("#8a6a3e", .95), None, 30, loc=(-1.35, 4.4, -.32)); P = Plant(scale=1.0); [ball(.07, mat("#8fd060", .7), None, (x, y, -.40 - .12 * (y - 5)), seg=8) for x, y in ((-.5, 5.8), (.7, 6.2), (.4, 5.2), (-.9, 6.1))]; pf = [noshadow(ball(.14, mat("#dff5d2", 1., emit=.75, spec=0), None, seg=12)) for _ in range(3)]
    def up(t, i):
        P.set((-.8, -1.2, .05), 0, t, tip=-84, H=5., smile=1., brow=(.5, 0, 0)); hi = s.beat(62, t); bb = bump(t, b - .22, b - .06, b + .02, b + .2); w.set((.35, 5, -.38), 0, t, gx=0, gy=.15 * (t < b), nod=-4 * hi + 5 * bb, stretch=1.04 + .04 * hi - .12 * bump(t, b - .2, b - .1, b - .06, b) + .12 * boing(t, b, 1, 3, 5), smile=.35 * (1 - bb), brow=(.15 + .6 * smooth((t - b) / .08), .15 * (t < b), 0), lid=.24 * (t < b), **(s.talk(62, t) if t < b - .1 else dict(open_=.42 * bump(t, b, b + .04, b + .12, b + .22), wide=0.)))
        for j, o in enumerate(pf): v = t - b - .04 * j; tf(o, (.35 + .1 * j + .15 * v, 5.95 + .3 * v, 1.12 + .9 * v + .12 * j), None, max(.001, (.5 + 1.5 * v) * (1 - v / .5)) if 0 < v < .5 else .001)
        s.frame((0.1, 5, 1.5), 3.7 - .3 * smooth(t / s.d), 0, 4, fy=.37, fx=.5)
    s.up(up)


@cut("63", Q["kneel2"] - .16)
def _(s):                                                              # "MY PLANT!" on his knees, holding up the tiny hat
    hill(s); P = Plant(scale=1.0); H = strawhat(None, .5); a = s.S(63); k0 = s.cue("kneel2"); u = lambda t: smooth((t - k0 + .20) / .20); W_ = WHO["jonah"]["size"]
    f = s.folk("jonah", lambda t: (lambda v, h: add(dict(sp(s, 63, t, 6), mood="sad"), hip=2 - .51 * v + .08 * boing(t, k0, 1, 3, 5), fk=(0, 90 * v, 0, 90 * v, v), air=False, lato=(-1.02, .55, 6.0 + .06 * math.sin(20 * t), h), rato=(1.02, .55, 6.0 + .06 * math.sin(20 * t), h), las=150, ras=150, lar=30, rar=30, nod=-16 * h, gy=.9, pitch=-5 * h, tilt=3 * math.sin(9 * t) * h))(u(t), smooth((t - a + .25) / .25)), 0, 0, 0, k=.4, blinks=[1.7])
    s.worm((2.0, 1.6, 0), 14, .28, 2, gx=-.6, gy=.7, turn=-16, lid=.2, smile=-.2, brow=(.4, -.5, 0))
    def up(t, i): z = f.spot(i); m = (z["l"][0] + z["r"][0]) / 2; P.set((-1.0, -1.4, .05), 0, t, tip=-84, H=5., smile=1., brow=(.5, 0, 0)); tf(H, m + np.array([0, .10, .05]), (-14, 0, 0), .70); s.frame((0, .3, 4.7), 5.8 - .5 * smooth((t - a + .1) / .3), 0, 2, fy=.38, fx=.5)
    s.up(up)


GOLD = dict(look="gold", sun=("#ffc886", 4.2, 26, 42))


@cut("64", S[64] - .30)
def _(s):                                                              # quiet: the sun goes gold
    hill(s, "gold", sun=("#ffc886", 4.2, 26, 42)); P = Plant(scale=1.0); H = strawhat(None, .5); u = lambda t: 1.
    f = s.folk("jonah", lambda t: dict(KNEEL, mood="sad", lid=.4 - .3 * smooth((t - 1.) / .6), las=36, ras=36, lat=30, rat=30, lar=2, rar=2, le=50, re=50, nod=16 - 26 * smooth((t - .9) / .9), gy=-.6 + 1.3 * smooth((t - .9) / .7), pitch=5 - 5 * smooth((t - .9) / .9)), 0, 0, 0, k=.4, blinks=[.6, 2.0])
    def up(t, i): z = f.spot(i); m = (z["l"][0] + z["r"][0]) / 2; P.set((-1.0, -1.4, .05), 0, t * .6, tip=-84, H=5., smile=.6, brow=(.3, 0, 0)); tf(H, m + np.array([0, .30, .20]), (-10, 0, 0), .62); s.frame((0, .3, 4.0), 5.4 - .5 * smooth(t / s.d), 4, 3, fy=.37, fx=.5)
    s.up(up)


@cut("65a", S[65] - .22)
def _(s):                                                              # the camera rises over his shoulder and shows the city
    hill(s, "gold", sun=("#ffc886", 4.2, 26, 42)); s.folk("jonah", lambda t: dict(KNEEL, mood="sad", las=20, ras=20, lat=20, rat=20, le=40, re=40, nod=8 - 10 * smooth(t / s.d)), 0, 0, 180, k=.4)
    def up(t, i): u = smooth(t / s.d); s.cam.look((1.5 + .7 * u, 8.6 + .8 * u, 4.4 + 5.0 * u), (-.4 - .9 * u, -30, 1.8 - 2.0 * u), 0, 36)
    s.up(up)


def people_gold(s): s.light("gold", sun=("#ffd49a", 4.3, 30, 38)); city_square(5)


@cut("65b", WD_[65][8][1] - .16)
def _(s):                                                              # all those people: kids playing, the Mean Baby gives someone a flower
    people_gold(s); fl = grp(); tube([(0, 0, -.5), (0, 0, .15)], .035, mat("#4f9e3a", .7), fl, 8); [ball(.12, mat("#ff8fb0", .7), fl, (.15 * math.cos(q), .02, .22 + .15 * math.sin(q)), squash=(1, .5, 1), seg=12) for q in np.linspace(0, 6.28, 6)[:-1]]; ball(.09, mat("#ffd24a", .6), fl, (0, .06, .22), seg=12); bx, by = .75, 2.2
    f = s.folk("baby", lambda t: dict(mood="happy", ras=20, las=112 * smooth((t + .1) / .6), lar=0, lat=24, le=8, re=16, nod=-14, turn=20, gy=.6, gx=-.4), bx, by, 24, k=2., head=1.35, blinks=[1.1])
    s.folk("wom1", lambda t: dict(KNEEL, mood="happy", las=50 + 6 * math.sin(2 * t), ras=50, lat=20, rat=20, le=40, re=40, nod=16, turn=-14, tilt=6), -1.0, .7, -26, k=1., blinks=[.9])
    for j, n in enumerate(("kid1", "kid2")):
        z = WHO[n]["size"]; A = lambda t, j=j: 1.5 * t + math.pi * j + .6; X = lambda t, A=A: (1.5 + 1.7 * math.cos(A(t)), -4.4 + 1.5 * math.sin(A(t)), math.degrees(A(t))); F_ = rig.Feet(*X(0), z, .4); F_.walk(X, -.2, s.d + .3, .22, 1, .3); s.folk(n, lambda t, X=X: dict(x=X(t)[0], y=X(t)[1], yaw=X(t)[2], mood="happy", las=50 + 40 * math.sin(14 * t), ras=50 - 40 * math.sin(14 * t), le=50, re=50, pitch=9, lar=12, rar=12), *X(0), feet=F_, k=j * 2.)
    def up(t, i): l = f.spot(i)["l"][0]; tf(fl, l + np.array([-.02, .14, .42]), (0, -10 + 5 * math.sin(3 * t), 0), .9); s.frame((-.1, 0, 3.55), 6.2 - .4 * smooth(t / s.d), 0, 6, fy=.40, fx=.5)
    s.up(up)


@cut("66a", S[66] - .24)
def _(s):                                                              # God gave Jonah a second chance
    hill(s, "gold", sun=("#ffc886", 4.2, 26, 42)); s.folk("jonah", lambda t: dict(KNEEL, mood="sad" if t < .9 else "neutral", las=20, ras=20, lat=20, rat=20, le=40, re=40, turn=44 - 6 * smooth(t / s.d), nod=-3, gx=-.4, lid=.1, tilt=3), 0, 0, 14, k=.4, blinks=[1.0]); s.up(lambda t, i: s.frame((0, .3, 4.0), 4.9 - .3 * smooth(t / s.d), -10, 5, fy=.38, fx=.5))


@cut("66b", WD_[66][6][1] - .20)
def _(s):                                                              # He wanted to give them one too. Hold.
    hill(s, "gold", sun=("#ffc886", 4.2, 26, 42)); s.folk("jonah", lambda t: dict(KNEEL, mood="neutral", las=20, ras=20, lat=20, rat=20, le=40, re=40, nod=-2), 0, 0, 180, k=.4); bs = [(bird(None, 1.2, "#fff3dc"), j) for j in range(4)]
    def up(t, i):
        u = t / s.d; s.cam.look((2.0 - .9 * u, 9.6 + 1.6 * u, 8.6 + .9 * u), (-1.0 + .3 * u, -30, .6), 0, 36)
        for (g, fl), j in bs: fl(.6 * t + j * .3); tf(g, (12 - 3.2 * t - 2.4 * j, -40 - 2 * j, 10 + 1.2 * (j % 2) + .3 * math.sin(2 * t + j)), (0, 0, 80))
    s.up(up)
