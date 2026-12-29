from scene1 import *


@cut("10a", S[10] - .16)
def _(s):                                                              # God talks: warm light on Jonah's face
    country(s, look="day", clouds=False, sun=("#ffe0a4", 4.5, 40, 26), sky=("#fff0cf", "#b9dcf0", "#5fa8e0")); b = blob([(-.8, 0), (.8, 0), (3.2, 16), (-3.2, 16)], mat("#fff0c0", 1, emit=.5), .02, None); hide(b); f0 = 0.
    s.folk("jonah", lambda t: dict(las=-4 + 14 * smooth(t / 1.2), ras=-4 + 14 * smooth(t / 1.2), lar=8, rar=8, le=20, re=20, mood="awe", nod=-2 - 14 * smooth((t - .1) / .5), gy=1, gx=.3, turn=-10 * smooth(t / .6), pitch=-3), 0, 0, 0, k=.4); s.worm((1.7, 1.1, 0), 14, .24, 1, gy=1, nod=-14, lid=0, brow=(.5, 0, 0)); s.up(lambda t, i: s.frame((0, .4, 4.8), 4.9 - .5 * smooth(t / s.d), 8 - 6 * t / s.d, -3, fy=.37))


@cut("10b", WD_[10][5][1] - .08)
def _(s):
    country(s, look="day", clouds=False, sun=("#ffe0a4", 4.5, 40, 26), sky=("#fff0cf", "#b9dcf0", "#5fa8e0")); a = s.d - .9
    s.folk("jonah", lambda t: dict(mix(dict(las=6, ras=6, lar=8, rar=8, le=20, re=20), CROSS, smooth((t - a) / .4)), mood="awe" if t < a - .2 else "neutral", lid=.35 * smooth((t - a) / .3), nod=-12 + 14 * smooth((t - a) / .4), gy=1 - smooth((t - a) / .2), turn=6 * math.sin(2 * t) * (1 - smooth((t - a) / .3))), 0, 0, 0, k=1.2, blinks=[a + .05]); s.worm((-1.75, .9, 0), -16, .24, 2, gx=.6, gy=.5, turn=20); s.up(lambda t, i: s.frame((0, .4, 4.75), 3.9 + .2 * smooth(t / s.d), -7, 2, fy=.37))


@cut("11a", S[11] - .14)
def _(s):                                                              # Nineveh was mean
    s.light("day"); city_square(); b0 = s.S(11)
    def shove(t): u = bump(t, .35, .55, .8, 1.1); return dict(mood="angry", las=20 + 62 * u, ras=20 + 62 * u, le=70 - 60 * u, re=70 - 60 * u, pitch=8 * u - 4 * bump(t, .2, .32, .36, .5), nod=3 * math.sin(6 * t), mouth="" )
    def back(t): u = smooth((t - .5) / .15); return dict(mood="angry", pitch=-9 * u * math.exp(-max(0, t - .7) * 2.5), las=30 * u * math.exp(-max(0, t - .8)), ras=95 * smooth((t - 1.0) / .22) , re=14, rar=4, le=30, nod=-4 + 5 * math.sin(9 * max(0, t - 1.1)))
    s.folk("man1", shove, 1.75, 0, 68, k=1.); s.folk("man2", back, -1.95, 0, -68, k=3.); s.folk("wom1", lambda t: dict(HIPS, mood="angry", turn=18 * math.sin(2.2 * t)), 0, -3.6, 0, k=2.); s.worm((-1.0, 2.6, 0), -20, .24, 2, gx=.5, gy=.5, turn=14)
    s.up(lambda t, i: s.frame((0, 0, 4.9), 7.4 - .4 * t, 4 - 4 * t, 3, fy=.35, fx=.5))


@cut("11b", WD_[11][4][1] - .10)
def _(s):                                                              # even the babies: he takes a man's sandal
    s.light("day"); city_square(5); g = s.cue("sandal"); bx, by = 1.15, 2.0; bs = WHO["baby"]["size"]; sd = sandal(None, s=.62)
    s.folk("man3", lambda t: dict(las=6, ras=6, lar=10 + 30 * smooth((t - g) / .2), rar=10 + 30 * smooth((t - g) / .2), le=20, re=20, mood="neutral" if t < g else "awe", mouth="" if t < g else "o", nod=18, turn=14, gy=-1, gx=.6, pitch=5), -.75, -.6, 12, k=1.)
    def b(t): u = smooth((t - g + .22) / .18); v = smooth((t - g) / .2); return dict(mood="angry", pitch=34 * u * (1 - v), las=30 * u, ras=60 * u * (1 - v) + 158 * v, re=8 + 10 * v, rar=4, le=10, nod=-8 * v, turn=30 * (1 - v), lid=.1, hip=None)
    f = s.folk("baby", b, bx, by, 0, k=2., blinks=[g + 1.0], head=1.35); s.worm((2.6, 1.2, 0), 20, .22, 1, gx=-.5, turn=-10)
    def up(t, i): r = f.spot(i)["r"]; tf(sd, r[0] + np.array([0, .12, .20]) if t > g - .02 else np.array([bx - .55, by + .35, .02]), (0, 0, 20) if t < g - .02 else (70, 0, 12), .62); s.frame((.2, 1., 3.3), 5.5 - .5 * smooth(t / s.d), 4, 5, fy=.36, fx=.5)
    s.up(up)


@cut("11c", Q["drop"] - .52)
def _(s):                                                              # staring right at him, he drops it in the well
    s.light("day"); city_square(5); g = s.cue("drop"); gi = s.cue("giggle"); well((.35, 2.6, 0), .80); sd = sandal(None, s=.62); cr = crate(None, (-1.45, 1.55, 0), (0, 0, 12), 1.0)
    def b(t): v = smooth((t - g + .05) / .1); h = 1. if t > gi else 0; return dict(mood="angry" if t < gi else "smug", mouth=("e" if math.sin(38 * t) > 0 else "a") if gi < t < gi + 1.0 else "", las=20, ras=84, lat=0, rat=-46, le=20, re=4 + 8 * v, turn=-6, nod=-4 + 6 * h * abs(math.sin(19 * t)), roll=3 * h * math.sin(19 * t), pitch=2, lid=.1)
    f = s.folk("baby", b, -1.45, 1.55, 14, k=2., plat=lambda t: M4((0, 0, 1.0)), blinks=[], head=1.35); s.worm((1.72, 2.5, 0), 20, .20, 1, gx=-.4, gy=.6, turn=-10, lid=0, brow=(.6, 0, 0))
    def up(t, i): r = f.spot(i)["r"][0] + np.array([0, 0, 1.0]); d = max(0, t - g); p = r + np.array([0, .1, -.22]); p = p + (np.array([.35, 2.6, p[2]]) - p) * smooth(d / .2); tf(sd, p - [0, 0, 7.5 * d * d], (70 + 200 * d, 0, 12), .62); s.frame((-.95, 1.7, 2.7), 3.7 - .7 * smooth((t - gi) / .3), 2, 9, fy=.36, fx=.5)
    s.up(up)


@cut("12", S[12] - .15)
def _(s):                                                              # "Nope." again
    jset(s); a = s.S(12); s.folk("jonah", lambda t: dict(CROSS, mood="smug" if t < a - .02 else "neutral", mouth=s.says(12, t), nod=2 - 7 * boing(t, a - .1, 1, 2, 4), turn=9 * boing(t, a, 1, 2.2, 3.5), lid=.3, pitch=-3), 0, 0, 0, k=.4, blinks=[a + .8]); s.worm((-1.65, .7, 0), -18, .24, 3, turn=14); s.up(lambda t, i: s.frame((0, .4, 4.75), 3.5 - .3 * pop(t, a - .1, .4), 3, 2, fy=.37))


def arrow(parent=None):
    """A wooden sign shaped like an arrow, on a post, pointing right."""
    g = grp(parent); O = [(1.9, .48), (-.5, .48), (-.5, 1.1), (-2.1, 0), (-.5, -1.1), (-.5, -.48), (1.9, -.48)]; n = 7
    for k, m, d in ((1., mat("#ffcf3a", .5), .13), (1.10, mat("#b5452f", .6), .08)): P = [(x * (k if x > 0 else 1.07 if k > 1 else 1) , z * (1.0 if k == 1 else 1.16)) for x, z in O]; V = [(x, d, z) for x, z in P] + [(x, -d, z) for x, z in P]; mesh(V, [(0, 1, 5, 6), (2, 3, 4), (7, 13, 12, 8), (9, 11, 10)] + [((i + 1) % n, i, i + 7, (i + 1) % n + 7) for i in range(n)], m, False, g)
    box((.24, .16, 7.6), mat("#8a5a30", .8), g, (-.9, -.16, -3.4), bev=.04); return g


def runner(s, a, X0=0., dist=16.):
    """Get ready, then sprint to +x (left of the picture). a = when he goes. Returns pose(t), Feet, x(t)."""
    sz = WHO["jonah"]["size"]; x = lambda t: X0 + (0 if t < a else 11.5 * (t - a) ** 1.6 * 1.5 / (1 + .5 * (t - a))); yw = lambda t: 0 - 84 * smooth((t - a + .55) / .22); F_ = rig.Feet(X0, 0, 0, sz); F_.step(1, a - .55, a - .36, X0, 0, -84); F_.step(-1, a - .36, a - .18, X0, 0, -84); F_.walk(lambda t: (x(min(t, a + 3)), 0, -84), a, a + 1.6, .12, 1, .55)
    def m(t):
        u = smooth((t - a + .30) / .22) * (1 - smooth((t - a) / .08)); r = smooth((t - a) / .12); w = math.sin(2 * math.pi * (t - a) / .24); return dict(x=x(t), y=0, yaw=yw(t), pitch=-12 * u + 24 * r, las=(-30 * u + 70 * w * r), ras=(60 * u - 70 * w * r), le=20 + 70 * max(u, r), re=20 + 70 * max(u, r), hip=(None if t < a - .3 else (2 - .28 * u - .14 * r + .07 * r * abs(w))), nod=6 * r, hem=.30 * smooth((t - a + .28) / .16))
    return m, F_, x, yw


@cut("13a", S[13] - .16)
def _(s):                                                              # a big arrow points right
    jset(s); A = arrow(); a = s.S(13); s.folk("jonah", lambda t: dict(CROSS, mood="neutral", lid=.3, turn=26 * smooth((t - .5) / .25), nod=0, gx=-.6 if t > .5 else 0), .75, 0, 0, k=.4, blinks=[1.0]); s.worm((-1.75, .7, 0), 10, .24, 1, gx=.3, gy=.6, turn=10)
    def up(t, i): p = pop(t, .02, .4); tf(A, (-.2, -1.4, 7.0), (0, 2.5 * math.sin(5 * t), 0), (.95 * p, 1, .95 * p)); s.frame((.1, 0, 5.8), 5.6 - .3 * t, 0, 1, fy=.35, fx=.5)
    s.up(up)


def bolt(s, sg):
    m, F_, x, yw = runner(s, sg, .6); sz = WHO["jonah"]["size"]; f = s.folk("jonah", lambda t: dict(m(t), mood="smug" if t < sg - .3 else "worried" if t < sg else "awe", mouth="" if t < sg else "o", turn=0), .6, 0, 0, feet=F_, k=.4); f0 = [F_.get(k, sg - .1)[0] for k in (-1, 1)]; sd = [sandal(None) for _ in (0, 1)]; D = mat("#e4d3a8", 1., spec=0); rg = random.Random(3); du = [(ball(rg.uniform(.16, .42), D, seg=12), rg.uniform(.2, 3.2), rg.uniform(-.8, .8), rg.uniform(.4, 1.6), rg.uniform(.0, .22)) for _ in range(26)]
    def up(t, i):
        for q, (o, p) in enumerate(zip(sd, f0)): v = t - sg; h = max(0, .55 * v * 3 - 5.5 * v * v) if v > 0 else 0; tf(o, (p[0] - .2 + .75 * q, p[1] + .5 - .3 * q, .02 + h * (1 + .4 * q)), (0, 40 * boing(v, 0, 1, 2.5 + q, 4), p[2] - 90 * 0 + 60 * boing(v, 0, .6, 1.5, 4)), 1.35 if v > -.02 else .001)
        for o, vx, yy, z, d in du: v = t - sg - d; g = 0 if v < 0 else smooth(v / .1) * (1 - smooth((v - .2) / .7)); tf(o, (.6 + vx * (.4 + 1.6 * v if v > 0 else 0), yy, .15 + z * max(0, v)), None, max(.001, g))
    s.up(up); return f, x


@cut("13b", WD_[13][4][1] - .10)
def _(s):                                                              # ... so he runs left, right out of his sandals
    jset(s); sg = s.cue("sprint"); A = arrow(); tf(A, (-1.35, -1.6, 5.2), (0, 0, 0), .85); f, x = bolt(s, sg); s.worm((-1.7, 1.3, 0), -10, .24, 2, fn=lambda t: dict(turn=-34 * smooth((t - sg) / .15), gx=.8 * smooth((t - sg) / .1)), gx=0, lid=.1); s.up(lambda t, i: s.frame((.2, 0, 3.7), 6.2 + .5 * smooth((t - sg) / .3), 0, 4, fy=.42, fx=.5))


def dock(s, boat=True, look="day"):
    s.light(look); sea = Sea(.12, 60, 90, y0=-140, y1=24, c=("#1a86cf", "#4fc0ec", "#ffffff"), foam=.5); W = WD("#b98550", 9); planks(-9, 9, -3.4, 5.5, 0, W, None, (3, 2)); [box((18, .3, .5), mat("#7a4c2a", .85), None, (0, y, -.3), bev=.05) for y in (-3.4, 5.4)]
    for x in (-7.5, -2.6, 2.6, 7.5): lathe([(0, -4), (.42, -4), (.42, 1.25), (.36, 1.4), (0, 1.42)], mat("#8a5a34", .85), None, 18, loc=(x, -3.4, 0)); lathe([(.44, .5), (.50, .55), (.50, .85), (.44, .9)], mat("#d8c49a", .95), None, 18, loc=(x, -3.4, 0))
    b = Boat(True, 1.5) if boat else None; hills_([(-40, -90, 24, 9, 2), (46, -96, 26, 11, 2)]); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-26, 36, 5), (22, 44, 6)))]
    def up(t, i): sea.show(t); b and b.show(ride(sea, 1.5, -9.2, t, 8, 5, 2.4, .5, .2) @ M4((0, 0, -.6)), t, .25)
    tf(grp(), (0, 0, 0)); sea.sh.ob.location = (0, 0, -1.7); (setattr(b, "_", 1) if b else None); s.up(up); return sea, b


def table_(loc=(0, 1.9, 0)): g = grp(None, loc); box((3.4, 1.5, .22), WD("#a06c40", 3), g, (0, 0, 1.95), bev=.06); [box((.22, .22, 1.9), mat("#7a4c2a", .85), g, (x, y, .95), bev=.04) for x in (-1.45, 1.45) for y in (-.5, .5)]; return g


@cut("14", Q["bag"] - .34)
def _(s):                                                              # slams a bag of coins down
    dock(s); b = s.cue("bag"); table_(); B_ = coinbag(None, s=1.05); cs = [(coin(None), random.Random(i).uniform(0, 6.28), random.Random(i + 9).uniform(1.2, 2.6), random.Random(i + 20).uniform(3.2, 5.2)) for i in range(9)]
    def m(t): u = smooth(t / .16) * (1 - smooth((t - b + .11) / .11)); v = smooth((t - b + .11) / .11); e = smooth((t - b - .45) / .3); return add(dict(sp(s, 14, t), mood="awe" if s.beat(14, t) > .3 or t < b else "happy", rato=(-.15, 1.95, 3.0 + 2.6 * u, max(u, v) * (1 - e)), ras=30 + 70 * e * bump(t, b + .4, b + .7, b + 1.6, b + 2), re=40, las=20, le=40 + 20 * e, pitch=-8 * u + 14 * v * math.exp(-max(0, t - b) * 3) + 3), turn=4 * math.sin(3 * t))
    f = s.folk("jonah", m, 0, 0, 0, k=.4, blinks=[1.4]); s.worm((1.15, 1.9, 2.06), 14, .22, 1, gx=-.4, turn=-12, brow=(.5, 0, 0), lid=0)
    def up(t, i):
        r = f.spot(i)["r"][0]; z = 2.06; tf(B_, r + [0, .15, -.72] if t < b - .03 else (-.15, 1.95, z), None, (1 + .5 * boing(t, b, .5, 4, 6), 1 + .5 * boing(t, b, .5, 4, 6), 1 - boing(t, b, .55, 4, 6)))
        for o, q, v, w in cs: d = max(0, t - b); h = w * d - 9 * d * d; tf(o, (-.15 + v * math.cos(q) * min(d, .55), 1.95 + .55 * math.sin(q) * min(d, .55) * 2, max(z, z + .7 * (1 if d > 0 else 0) + h)), (0, 500 * d if h > -.6 else 0, 0), 1 if d > 0 else .001)
        s.frame((0, .5, 4.4), 5.0 - .3 * smooth(t / s.d) , 0, 5, fy=.37, fx=.5, roll=1.6 * boing(t, b, 1, 6, 6))
    s.up(up)


def cap_point(s, n):
    def m(t): u = smooth((t - s.S(n) + .15) / .28); return add(dict(sp(s, n, t), mood="neutral", ras=-8 * bump(t, 0, .1, .1, .3) + 6 * u, rar=100 * u + 4, re=8, las=-14, lar=34, lat=-10, le=74, turn=24 * u, lid=.22), pitch=2)
    return m


@cut("15", S[15] - .14)
def _(s):                                                              # "That's Spain."
    dock(s, True); s.folk("captain", cap_point(s, 15), .5, 0, 0, k=2., blinks=[.9]); s.worm((2.6, -1.4, 1.42), 14, .26, 2, gx=-.4, gy=.3, turn=-10); s.up(lambda t, i: s.frame((0, .4, 5.2), 6.5, 4 - 3 * t, 3, fy=.37, fx=.56))


@cut("16", S[16] - .14)
def _(s):                                                              # he squints
    dock(s, True); W_ = WHO["jonah"]["size"]
    s.folk("jonah", lambda t: dict(sp(s, 16, t), mood="neutral", lid=.55, turn=-22 + 14 * smooth((t - 1.) / .3), tilt=5, pitch=8 * smooth(t / .3), rato=(*headspot(0, 0, 0, W_, .98, .62, .80), smooth((t + .05) / .22)), las=8, le=24, lar=8), 0, 0, 0, k=.4); s.worm((-2.6, -1.4, 1.42), -14, .26, 2, gx=.4, turn=10); s.up(lambda t, i: s.frame((0, .4, 4.75), 4.0 - .2 * t, -6, 2, fy=.37))


@cut("17", S[17] - .12)
def _(s):                                                              # "Not even a little."
    dock(s, True); s.folk("captain", lambda t: add(dict(sp(s, 17, t, 2), mood="neutral", lid=.28), turn=13 * math.sin(5.2 * t) * bump(t, .1, .3, 1.0, 1.3), las=4, ras=4, le=16, re=16, lar=6, rar=6), 0, 0, 0, k=2., blinks=[1.2]); s.worm((2.05, 1.8, 0), 16, .24, 2, gx=-.3, gy=.6, turn=-10); s.up(lambda t, i: s.frame((0, .4, 5.1), 3.9 - .25 * t, 3, 2, fy=.37))


@cut("18", S[18] - .16)
def _(s):                                                              # he's already in the hammock
    s.light("day"); sea = Sea(.14, 60, 90, y0=-140, y1=24, c=("#1a86cf", "#4fc0ec", "#ffffff"), foam=.5); b = Boat(True, 1.75); hills_([(-40, -90, 24, 9, 2), (46, -96, 26, 11, 2)]); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-26, 44, 5), (22, 52, 6)))]
    M = lambda t: ride(sea, 0, 0, t, 0, 6.5, 2.6, .8, 1.25); hm = Sheet(20, 9, mat("#e9dcc0", .9, tex=stripetex("hammock", ("#e9dcc0", "#c9583f", "#e9dcc0")), spec=.05), False, None); hr = grp(); ropes = [Sheet(6, 8, mat("#d8c49a", .9), True, hr) for _ in (0, 1)]; W_ = WHO["jonah"]["size"]; posts = [lathe([(0, 0), (.20, 0), (.18, 5.2), (.0, 5.3)], mat("#8a5a30", .7), hr, 14, loc=(k * 3.9, .8, 0)) for k in (-1, 1)]; sw = lambda t: 7 * math.sin(2.3 * t)
    pl = lambda t: M(t) @ M4((0, .8, 4.9)) @ M4(rot=(sw(t), 0, 0)) @ M4((0, 0, -4.9)) @ M4((-2.9, .25, 2.75)) @ M4(rot=(0, 84, 0)) @ M4(rot=(0, 0, 42))
    f = s.folk("jonah", lambda t: dict(mood="smug", mouth=s.says(18, t), hip=1.99, fk=(14, 6, 20, 22), lato=None, las=10, ras=158, lar=10, rar=14, lat=40, rat=-20, le=50, re=118, nod=6 + 3 * math.sin(2.3 * t), turn=-8, tilt=-4), 0, 0, 0, k=.4, plat=pl, feet=still(0, 0, 0, W_), blinks=[1.1])
    s.up(lambda t, i: (sea.show(t), b.show(M(t), t, .4), setm(hr, M(t)), setm(hm.ob, M(t) @ M4((0, .8, 4.9)) @ M4(rot=(sw(t), 0, 0)) @ M4((0, 0, -4.9))))); u, v = np.meshgrid(np.linspace(-1, 1, 20), np.linspace(-1, 1, 9), indexing="ij"); hm.set(np.stack([u * 3.3, v * 1.25 * (1 - .75 * np.abs(u) ** 3), 1.55 + 2.7 * np.abs(u) ** 2.2 + .55 * v ** 2 * (1 - np.abs(u))], -1)); [r.set(tubepts(np.array([(k * 3.25, .0, 4.05), (k * 3.4, .1, 4.2), (k * 3.55, .3, 4.4), (k * 3.7, .5, 4.6), (k * 3.8, .7, 4.75), (k * 3.9, .8, 4.8)]), .05, 8)) for k, r in zip((-1, 1), ropes)]
    s.worm((3.9, .8, 5.32), 10, .24, 1, turn=-16, gy=-.3); s.up(lambda t, i: s.frame((.3, .8, 5.1), 8.2 - .4 * t, 6, 14, fy=.40, fx=.5))
