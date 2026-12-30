from scene4 import *
import people


def fingers(o, x, y, yaw, s, u): return dict(rato=(*headspot(x, y, yaw, s, .22, 1.02, -.50), u), ras=70 * u, rat=40 * u)      # holding his nose


@cut("45", S[45] - .20)
def _(s):                                                              # dripping, a starfish on his face, warm light again
    beach(s); SD = mat("#ead196", 1., spec=0); lathe([(0, .10), (.9, .16), (1.4, .10), (1.9, 0)], SD, None, 30, loc=(0, .4, -.02)); st = starfish(None, 1.); up_ = lambda t: smooth((t - .25) / .5); W_ = WHO["jonah"]["size"]
    f = s.folk("jonah", lambda t: dict(mood="neutral", lid=.45 - .1 * up_(t), hip=None if t > .85 else 1.49 + .49 * up_(t), fk=(0, 90 * (1 - up_(t)), 0, 90 * (1 - up_(t)), 1 - smooth((t - .55) / .3)), air=False, las=4 + 20 * (1 - up_(t)), ras=4 + 20 * (1 - up_(t)), lar=14 - 6 * up_(t), rar=14 - 6 * up_(t), le=14, re=14, nod=10 - 16 * smooth((t - .9) / .4), gy=.8 * smooth((t - 1.0) / .2), pitch=6 * (1 - up_(t))), 0, .4, 0, k=.4, wet=1., blinks=[.15, 1.6]); weeds(s, f); dripping(s, f); s.worm((-1.75, 1.6, 0), -16, .28, 2, gx=.5, gy=.6, turn=16)
    def up(t, i): H = f.spot(i)["head"]; tf(st, H[0] + H[1] @ np.array([-.36, .74, .10]), H[1] @ Ry(r_(14)), .95 * f.s); s.frame((0, .4, 4.0 + .6 * up_(t)), 5.4 - .3 * smooth(t / s.d), 4 - 4 * t / s.d, 3, fy=.36, fx=.5)
    s.up(up)


@cut("46", S[46] - .55)
def _(s):                                                              # "...On it." a soggy salute
    beach(s); st = starfish(None, 1.); a = s.S(46); W_ = WHO["jonah"]["size"]; sl = .62
    f = s.folk("jonah", lambda t: dict(mood="neutral", mouth=s.says(46, t), lid=.45, las=2, lar=6, rar=8, le=12, re=20, nod=4 - 3 * smooth((t - a) / .3), tilt=4, **{k: v for k, v in salute(0, .4, 0, W_, pop(t, a - .16, .55, .9) * (1 - .55 * smooth((t - a - .75) / .5))).items()}, pitch=2), 0, .4, 0, k=.4, wet=1., blinks=[.2, a + .8]); weeds(s, f); dripping(s, f, 12); s.worm((-1.6, 1.4, 0), -16, .28, 2, gx=.5, gy=.6, turn=16, brow=(.4, 0, .3))
    def up(t, i): H = f.spot(i)["head"]; v = max(0, t - sl - a + .5); p = H[0] + H[1] @ np.array([-.36, .74, .10]); tf(st, p + np.array([-.1 * v, .5 * min(v, .3), -max(0, .35 * v if v < .25 else .0875 + 9 * (v - .25) ** 2)]), H[1] @ Ry(r_(14 + 50 * v)), .95 * f.s); s.frame((0, .4, 4.65), 4.3 - .2 * smooth(t / s.d), 0, 2, fy=.37, fx=.5)
    s.up(up)


@cut("47a", S[47] - .16)
def _(s):                                                              # "In forty days, Nineveh will be destroyed!"
    s.light("day"); city_square(); st = crate(None, (0, 0, 0)); st.scale = (2.7, 1.9, .7); up_ = s.W(47, 1)[1] - .12
    f = s.folk("jonah", lambda t: add(dict(sp(s, 47, t, 3), mood="neutral"), ras=170 * pop(t, up_, .3) - 18 * abs(math.sin(5 * t)) * (t > up_), rar=12, re=6, las=10, lar=10, le=30, pitch=-4, turn=16 * math.sin(1.9 * t)), 0, 0, 0, k=.4, wet=.7, plat=lambda t: M4((0, 0, .7)), blinks=[1.2]); weeds(s, f); fl = [ball(.055, mat("#3a4a2a", 1.), seg=8) for _ in range(5)]; s.worm((1.5, 1.4, 0), 14, .26, 2, gx=-.5, gy=.7, turn=-12)
    s.up(lambda t, i: ([tf(o, (1.0 * math.sin(4 * t + 2 * j) + .2 * math.sin(11 * t + j), .7 + .5 * math.cos(4 * t + 2 * j), 6.3 + .35 * math.sin(6 * t + 1.7 * j))) for j, o in enumerate(fl)], s.frame((0, 0, 5.4), 5.0 - .3 * smooth(t / s.d), 4, 0, fy=.37, fx=.5)))


@cut("47b", WD_[47][3][1] - .10)
def _(s):                                                              # people hold their noses
    s.light("day"); city_square(3)
    for j, (n, x, y, yw) in enumerate((("man1", 1.75, 0, -14), ("wom2", -1.75, -.3, 14), ("man2", .1, -2.6, 0))): z = WHO[n]["size"]; s.folk(n, lambda t, j=j, x=x, y=y, yw=yw, z=z: dict(mood="worried", las=8, le=20, lar=8, re=90, pitch=-6 * smooth((t - .15 * j) / .3), turn=(10 - 10 * j) + 5 * math.sin(2 * t + j), nod=-3, **fingers(0, x, y, yw, z, smooth((t - .05 - .12 * j) / .22))), x, y, yw, k=j * 1.7, blinks=[.5 + .3 * j])
    s.folk("baby", lambda t: dict(mood="angry", ras=80 + 14 * math.sin(16 * t), re=30, las=-6, le=20, nod=-6, turn=-14), -.1, 2.2, 8, k=2., head=1.35); jr = jar(None, (.75, 2.4, 0), .8); s.worm((-2.3, 2.2, 0), -14, .26, 2, gx=.5, gy=.5, turn=12)
    s.up(lambda t, i: (tf(jr, (.62 + .10 * math.sin(16 * t), 2.55, 0), (0, 6 * math.sin(16 * t), 0), .8), s.frame((0, 0, 4.7), 6.8 - .4 * smooth(t / s.d), 0, 4, fy=.34, fx=.5)))


@cut("48a", S[48] - .18)
def _(s):                                                              # that was the whole sermon: he's already leaving
    s.light("day"); city_square(3); sz = WHO["jonah"]["size"]; x = lambda t: .9 + 3.5 * t; F_ = rig.Feet(.9, 1.6, -88, sz); F_.walk(lambda t: (x(min(t, 4)), 1.6, -88), -.2, 2.2, .24, 1, .3)
    f = s.folk("jonah", lambda t: dict(x=x(t), y=1.6, yaw=-88, mood="neutral", lid=.35, pitch=5, las=26 * math.sin(2 * math.pi * t / .48), ras=-26 * math.sin(2 * math.pi * t / .48), le=24, re=24, turn=0), .9, 1.6, -88, feet=F_, k=.4, wet=.5)
    for j, (n, a, b, yw) in enumerate((("man1", 2.0, -1.6, -8), ("wom2", -1.9, -1.4, 12), ("man2", .05, -3.2, 0))): s.folk(n, lambda t, j=j: dict(mood="neutral", las=4, ras=4, le=14, re=14, turn=(-16, -38, -28)[j] * smooth((t - .2) / .7), nod=2), a, b, yw, k=j * 1.7, blinks=[.45 + .12 * j, .95 + .1 * j, 1.5 + .1 * j])
    s.folk("baby", lambda t: dict(mood="angry", las=4, ras=4, turn=-60 * smooth((t - .1) / .5), nod=-8), -2.3, 1.6, 8, k=2., head=1.35, blinks=[.7, 1.3]); s.worm((-1.05, 2.8, 0), -10, .30, 2, fn=lambda t: dict(turn=-30 + 50 * smooth(t / 1.)), gx=.5, gy=.3); s.up(lambda t, i: s.frame((0, 0, 4.6), 7.6, 0, 4, fy=.35, fx=.5))


@cut("48b", WD_[48][7][1] - .20)
def _(s):                                                              # "Your pastor could learn a thing or two." He slowly turns and looks right at us.
    s.light("day"); city_square(3); w = Worm(None, scale=1.0); wl = well((-.35, 1.0, 0), .95); y = s.W(48, 7)[1]; en = s.E(48)
    for j, (n, a, b) in enumerate((("man3", 2.3, -6.0), ("wom1", -2.4, -6.4))): s.folk(n, lambda t: dict(mood="neutral", las=4, ras=4, le=14, re=14), a, b, 0, k=j * 2., blinks=[.6 + j * .2, 1.6, 2.6 + j * .1])
    def up(t, i): u = smooth((t - y + .1) / .75); q = s.talk(48, t); hi = s.beat(48, t); w.set((-.05, 2.0, 1.22), 62 * (1 - u), t, turn=-12 * (1 - u), gx=0, gy=.05, nod=-3 * hi, stretch=1.03 + .03 * hi, smile=.12, lid=.26, brow=(.05 + .55 * smooth((t - en - .10) / .2), .1, .35 * smooth((t - en - .10) / .2)), alive=.6, **q); s.frame((0, 2.0, 2.85), 3.4 - .45 * smooth((t - .4) / (s.d - .4)), 0, 3, fy=.37, fx=.5)
    s.up(up)


@cut("49", S[49] - .16)
def _(s):                                                              # it worked! the baby's lip shakes; he gives the sandal back
    s.light("day"); city_square(5); g = max(.75, s.cue("baby2") - .1); bx, by = .95, 2.0; sd = sandal(None, s=.62)
    s.folk("man3", lambda t: dict(las=6, ras=6, lar=10, rar=10, le=20, re=20, mood="neutral" if t < g else "awe", nod=20, turn=14, gy=-1, gx=.6, pitch=5), -.62, -.7, 12, k=1.)
    f = s.folk("baby", lambda t: dict(mood="sad", mouth="" if math.sin(26 * t) > -.3 else "o", gy=.7, ras=20 + 70 * smooth((t - g + .2) / .3), rar=2, rat=30, re=20, las=10, lat=30 * smooth((t - g + .2) / .3), nod=-14, tilt=3 * math.sin(20 * t), turn=18 * smooth((t - .3) / .3), roll=1.2 * math.sin(20 * t)), bx, by, 10, k=2., blinks=[.55], head=1.35); T_ = mat("#bfe6ff", .05, emit=.2, spec=1.); tr = [ball(.05, T_, squash=(1, 1, 1.4), seg=10) for _ in (0, 1)]; s.worm((2.35, 1.4, 0), 18, .24, 1, gx=-.5, turn=-10, lid=0, brow=(.6, 0, 0))
    def up(t, i):
        z = f.spot(i); r = z["r"]; tf(sd, r[0] + np.array([0, .14, .16]), (70, 0, 12), .62); H = z["head"]
        for k, o in zip((-1, 1), tr): v = (1.3 * t + .5 * (k > 0)) % 1; tf(o, H[0] + H[1] @ np.array([k * .20, .27, .02 - .22 * v]))
        s.frame((.25, 1.4, 2.75), 4.8 - .6 * smooth(t / s.d), 3, 5, fy=.38, fx=.5)
    s.up(up)


def throne(loc):
    g = grp(None, loc); P, G = mat("#6a2148", .8), mat("#e0a83a", .35, spec=.6); wallbox((5.4, 3.6, .5), BR("dais", "#cda470"), g, (0, .4, 0)); wallbox((4.2, 2.6, .5), BR("dais", "#cda470"), g, (0, 0, .5)); box((2.7, 1.8, .22), P, g, (0, .1, 2.05), bev=.08); box((3.0, 1.9, .95), G, g, (0, 0, 1.5), bev=.06); box((3.0, .4, 6.2), G, g, (0, -.95, 3.6), bev=.10); box((2.4, .2, 4.6), P, g, (0, -.72, 4.1), bev=.10); [box((.34, 1.9, 1.5), G, g, (k * 1.5, 0, 2.4), bev=.08) for k in (-1, 1)]; [ball(.34, G, g, (k * 1.35, -.95, 6.95)) for k in (-1, 0, 1)]; return g


@cut("50a", Q["king"] - .06)
def _(s):                                                              # the King climbs down from his throne
    s.light("day"); city_square(5); throne((0, -4.4, 0)); sz = WHO["king"]["size"]; F_ = rig.Feet(0, -2.0, 0, sz); y = lambda t: -2.0 + 2.6 * smooth(t / .95); F_.walk(lambda t: (0, y(t), 0), -.1, .95, .30, 1, .16); z = lambda t: .45 * (1 - smooth((y(t) + 1.1) / 1.2)); box((7.0, 5.2, .45), mat("#c99a5c", .9), None, (0, -3.35, .225), bev=.05); box((2.6, 5.22, .02), mat("#8f2f3c", .95), None, (0, -3.35, .455), bev=.005)
    f = s.folk("king", lambda t: dict(x=0, y=y(t), mood="sad", las=16, ras=16, lar=8, rar=8, le=26, re=26, pitch=4, nod=6, tilt=3), 0, -2.0, 0, feet=F_, k=1., plat=lambda t: M4((0, 0, z(t)))); s.worm((2.1, 1.0, 0), 16, .26, 2, gx=-.5, gy=.6, turn=-14, lid=0, brow=(.6, 0, 0)); s.up(lambda t, i: s.frame((0, y(t), 5.8 + z(t) * .6), 6.4 - .4 * t, 0, 2, fy=.35, fx=.5))


def robepile(loc, n="king"): 
    m = mat("#ffffff", .85, tex=robetex(n), spec=.1); a = np.linspace(0, 2 * np.pi, 60); s_ = Sheet(8, 60, m, False, None, uv=(1, 1)); r = np.array([.05, .5, .95, 1.25, 1.42, 1.62, 1.72, 1.80]); z = np.array([.52, .58, .50, .40, .30, .18, .08, .02]); P = np.stack([r[:, None] * np.cos(a) * (1 + .10 * np.sin(5 * a)), r[:, None] * np.sin(a) * .8 * (1 + .12 * np.sin(4 * a + 1)), z[:, None] * (1 + .30 * np.sin(6 * a) + .2 * np.sin(3 * a))], -1); s_.set(P); s_.ob.location = loc; g = grp(None, loc); lathe([(.74, .0), (.78, .02), (.72, .42), (.60, .95), (.50, 1.05), (0, 1.08)], mat("#7a2436", .7), g, 30, loc=(.2, .3, .5), rot=(14, 10, 0), scale=.95); lathe([(.79, .04), (.82, .06), (.80, .24), (.77, .26)], mat("#f7c640", .3, spec=.7), g, 30, loc=(.2, .3, .5), rot=(14, 10, 0), scale=.95); return s_, g


@cut("50b", Q["robe"] - .04)
def _(s):                                                              # robe off, sackcloth on, on his knees: "God, we're so sorry."
    s.light("day"); city_square(5); throne((0, -5.2, 0)); k0 = s.cue("kneel"); pile = robepile((2.25, .5, 0)); u = lambda t: smooth((t - k0 + .32) / .34)
    f = s.folk("kingbare", lambda t: dict(PRAY, mood="sad", mouth=s.says(50, t), hip=2.0 - .51 * u(t) + .06 * boing(t, k0, 1, 2.5, 6), fk=(0, 90 * u(t), 0, 90 * u(t), u(t)), air=False, nod=10 * u(t) - 2 - 3 * s.beat(50, t), pitch=5 * u(t), gy=.5 * smooth((t - k0 - .3) / .3), lid=.15), 0, 0, 0, k=1., sack=True, blinks=[k0 + .3, k0 + 2.4])
    for j, (n, x, y, yw) in enumerate((("man1", -2.5, -1.9, 12), ("wom1", 2.6, -2.3, -12))): s.folk(n, lambda t, j=j: (lambda v: dict(PRAY, mood="sad", hip=2.0 - .51 * v, fk=(0, 90 * v, 0, 90 * v, v), air=False, nod=16 * v))(smooth((t - k0 - .35 - .3 * j) / .4)), x, y, yw, k=2. + j, sack=True, blinks=[1.2 + j * .4, 3.])
    s.worm((-1.75, 1.7, 0), -14, .26, 2, gx=.5, gy=.5, turn=12, lid=.2, brow=(.3, -.6, 0), smile=-.3); s.up(lambda t, i: s.frame((0, 0, 5.4 - .75 * u(t)), 6.2 - .9 * smooth(t / s.d), 0, 3, fy=.36, fx=.5))


def cows(s, n=3, sun=True):
    out = []
    for i, (x, y, yw) in enumerate(((-2.2, 1.6, -52), (-.4, -1.9, -50), (1.5, -5.4, -48))[:n]): c = Cow(scale=.95, col=("#f3ece0", ("#7a4a2c", "#3a2c26", "#a8683a")[i])); out.append((c, x, y, yw))
    return out


@cut("51a", S[51] - .16)
def _(s):                                                              # even the cows: a row of them in sackcloth
    s.light("day"); city_square(3); cs = cows(s); 
    def up(t, i): [c.set((x, y, 0), yw, t, nod=.9 + .10 * math.sin(1.3 * t + j) - .3 * bump(t, .5 + .5 * j, .8 + .5 * j, 1.0 + .5 * j, 1.5 + .5 * j), k=j * 2.1, lid=.35, brow=(.2, -1., 0)) for j, (c, x, y, yw) in enumerate(cs)]; s.frame((-.2, 0, 3.1), 8.4 - .25 * t, 0, 9, fy=.38, fx=.5)
    s.up(up); s.worm((-2.1, 3.6, 0), -10, .30, 2, gx=.2, gy=.5, turn=8)


@cut("51b", WD_[51][13][1] - .12)
def _(s):                                                              # "That's really in the Bible."
    s.light("day"); city_square(3); c = Cow(scale=1.1); w = Worm(None, scale=.62)
    def up(t, i): hi = s.beat(51, t); c.set((-1.1, -1.4, 0), -40, t, nod=.75 + .08 * math.sin(1.4 * t), k=1., lid=.4, brow=(.2, -1., 0), gx=.5, gy=-.4); w.set((.75, 1.8, 0), 0, t, turn=5 * math.sin(2 * t), nod=-5 * hi, stretch=1.03 + .05 * hi, brow=(.45 + .3 * hi, .1, 0), lid=.05, smile=.15, **s.talk(51, t)); s.frame((.2, 1, 2.35), 5.0 - .3 * smooth(t / s.d), 0, 5, fy=.38, fx=.5)
    s.up(up)


@cut("52", S[52] - .24)
def _(s):                                                              # the saddest moo ever
    s.light("day"); city_square(3); c = Cow(scale=1.15); a = s.S(52); W_ = mat("#a9dcff", .05, emit=.95, spec=1.); T = ball(.10, W_, squash=(1, 1, 1.4), seg=12)
    def up(t, i): m = s.talk(52, t)["open_"]; u = max(0, t - a - .7); c.set((-.45, -1.1, 0), -26, t, nod=.55 - .75 * bump(t, a - .25, a + .15, a + 1.0, a + 1.5), k=.5, open_=max(m, .55 * bump(t, a, a + .1, a + .7, a + 1.0)), lid=.32, brow=(.4, -1.1, 0), gx=0, gy=.1, tilt=5 * smooth(t / .5), squash=-.05 * bump(t, a, a + .3, a + .8, a + 1.2)); tf(T, (.50, 1.75, 3.30 - .25 * u - 1.9 * max(0, u - .25) ** 2), None, .001); s.frame((0, 1, 3.3), 4.4 - .5 * smooth(t / s.d), 0, 3, fy=.37, fx=.5)
    s.up(up); s.worm((-1.45, 1.9, 0), -12, .28, 2, gx=.5, gy=.6, turn=14, lid=.2, brow=(.3, -.8, 0), smile=-.4)


PARTY = (("man1", 1.95, -.6, -20), ("wom1", -1.95, -.5, 20), ("man2", .1, -2.9, 0), ("kid1", .55, 2.2, -8), ("wom3", 3.9, -3.0, -20), ("man4", -3.8, -3.2, 20))


@cut("53a", S[53] - .18)
def _(s):                                                              # God forgave them: sunlight fills the city
    L = s.light("day", sun=("#ffe2a6", .6, 40, 30), amb=.5, fill=.3); city_square(5); bs = [(bird(None, 1.3), j) for j in range(3)]
    for j, (n, x, y, yw) in enumerate(PARTY[:4]): s.folk(n, lambda t, j=j: (lambda v: dict(mood="sad" if v < .4 else "awe", las=44 * (1 - v) + 14, ras=44 * (1 - v) + 14, lat=30 * (1 - v), rat=30 * (1 - v), lar=6 + 14 * v, rar=6 + 14 * v, le=66 - 40 * v, re=66 - 40 * v, nod=14 - 28 * v, gy=v))(smooth((t - .45 - .08 * j) / .45)), x, y, yw, k=j * 1.3, sack=True, blinks=[.35 + .1 * j])
    s.worm((-1.3, 2.7, 0), -12, .28, 2, gy=.9, nod=-10, brow=(.6, 0, 0), lid=0)
    def up(t, i):
        k = smooth((t - .25) / .8); L["sun"].data.energy = .6 + 4.0 * k; L["bg"].inputs[1].default_value = .5 + .5 * k; L["fill"].data.energy = .3 + .6 * k
        for (g, fl), j in bs: fl(t + j * .3); tf(g, (5 - 7 * (t - .5) - 2 * j, -6 - j, 9.5 + j + .3 * math.sin(4 * t + j)), (0, 0, 80))
        s.frame((0, 0, 4.7), 7.0 + .5 * smooth(t / s.d), 0, 4, fy=.35, fx=.5)
    s.up(up)


def hug(s, a, b, x0, y0, g, kk=0., d=1.15, sack=True, mood="happy"):
    """Two people walk into a hug, side on to us."""
    for sg, n, o in ((1, a, 1.), (-1, b, 2.)):
        z = WHO[n]["size"]; X = lambda t, sg=sg: x0 + sg * (d + 1.2 * (1 - smooth((t - g + .5) / .5))); yw = 62 * sg; F_ = rig.Feet(X(0), y0, yw, z); F_.walk(lambda t, X=X, yw=yw: (X(t), y0, yw), g - .55, g + .05, .22, sg, .25)
        s.folk(n, lambda t, sg=sg, X=X, yw=yw, o=o: (lambda v: dict(x=X(t), y=y0, yaw=yw, mood=mood, lid=.0 + 1. * smooth((t - g - .1) / .15), las=18 + 60 * v, ras=18 + 60 * v, lar=8, rar=8, lat=26 * v, rat=26 * v, le=20 + 26 * v, re=20 + 26 * v, pitch=4 * v, tilt=sg * -8 * v, turn=-sg * 40 * v, roll=3 * math.sin(3 * (t - g)) * v))(smooth((t - g + .25) / .3)), X(0), y0, yw, feet=F_, k=o + kk, sack=sack)


@cut("53b", WD_[53][4][1] - .10)
def _(s):                                                              # "All of them." people hug
    s.light("day", sun=("#ffe9ba", 4.4, 42, 30)); city_square(5); hug(s, "man1", "man2", 0, 0, .55); bz = WHO["baby"]["size"]
    s.folk("baby", lambda t: dict(mood="happy", las=150 + 14 * math.sin(9 * t), ras=150 + 14 * math.sin(9 * t + 1), lar=18, rar=18, le=10, re=10, hip=1.9 + .08 * math.sin(9 * t)), .1, 2.5, 0, k=2., head=1.35, sack=True); s.folk("wom1", lambda t: dict(mood="happy", las=60, ras=60, lat=30, rat=30, le=80 + 16 * math.sin(14 * t), re=80 + 16 * math.sin(14 * t), nod=3), .15, -3.0, 0, k=3., sack=True)
    s.worm((-1.9, 2.4, 0), -14, .28, 2, gx=.5, gy=.4, smile=.8, brow=(.4, 0, 0), turn=12); s.up(lambda t, i: s.frame((0, 0, 4.8), 6.9 - .4 * smooth(t / s.d), 0, 4, fy=.35, fx=.5))
