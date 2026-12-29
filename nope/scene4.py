from scene3 import *
from kit import _link as kit_link


def open_sea(s, amp=.12, look="day", **k):
    s.light(look, **k); sea = Sea(amp, 60, 96, y0=-140, y1=44, c=("#1a86cf", "#4fc0ec", "#ffffff"), foam=.6); s.up(lambda t, i: sea.show(t)); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-26, 36, 5), (24, 46, 6)))]; return sea


@cut("35", S[35] - .18)
def _(s):                                                              # "On it!" ... GULP
    sea = open_sea(s); F = Fish(scale=1.45); a, g = s.S(35), s.cue("gulp"); W_ = WHO["jonah"]["size"]; J0 = np.array([-2.7, 5.2, -1.2]); mz = np.array([0, 3.2, 3.6]); w = Worm(None, scale=.36); b = barrel(None, s=.9)
    def pl(t):
        u = np.clip((t - g + .26) / .30, 0, 1); p0 = J0 + [0, 0, .25 * math.sin(3 * t) + float(sea.h(np.array(J0[0]), np.array(J0[1]), t))]; p = p0 * (1 - u) + mz * u + np.array([0, 0, 2.6]) * math.sin(math.pi * u); k = 1 - .55 * u ** 2; return M4(p) @ M4(rot=(-25 * u, 95 * u, 30 * (1 - u))) @ M4(scale=k if u < 1 else .001)
    s.folk("jonah", lambda t: dict(mood="awe", mouth="o" if t > a + .3 else "", hip=1.99, fk=(20 * math.sin(7 * t), 24, -20 * math.sin(7 * t), 24), las=150 + 22 * math.sin(8 * t), ras=150 - 22 * math.sin(8 * t), lar=46, rar=46, le=20, re=20, turn=-34 * smooth((t - a + .1) / .2), nod=-8), 0, 0, 0, feet=still(0, 0, 0, W_), k=.4, wet=.5, plat=pl)
    splash(s, (0, 6, .2), g, 40, 1.3)
    def up(t, i):
        sal = pop(t, a - .10, .3) * (1 - smooth((t - g + .42) / .12)); an = smooth((t - g + .42) / .12) * (1 - smooth((t - g + .24) / .1)); op = smooth((t - g + .30) / .13) * (1 - smooth((t - g + .02) / .07)); sq = .5 * boing(t, g, 1, 2.6, 4) - .10 * an; lg = .9 * op
        F.set((.4, 0, 2.6 + .35 * math.sin(1.8 * t) + .5 * op), (3 - 8 * an + 8 * op, 0, -8 * (1 - op)), t, fins=(.2 + .4 * op, sal + .4 * op), smile=.8 if t < g else .3, mouth=op, lid=.34 - .3 * op + .2 * bump(t, g, g + .05, g + .3, g + .5), brow=(.3 + .5 * op, 0), squash=sq, full=smooth((t - g) / .15), gx=-.25 * (1 - op), gy=-.2, talk=s.talk(35, t)["open_"] * 1.0 if op < .1 else 0, pucker=(1 - s.talk(35, t)["wide"]) * .5 + .5 * bump(t, g, g + .05, g + .35, g + .5), wag=1)
        q = float(sea.h(np.array(4.2), np.array(6.), t)); wz_ = bar(b, 4.2, 6., q, t); w.set((4.2, 6., wz_), 0, t, gx=-.6, gy=.3, turn=-16, brow=(.5, 0, 0)); s.frame((0, 0, 3.6), 12.4 - .6 * smooth(t / s.d), 0, 6, fy=.36, fx=.5, roll=2.5 * boing(t, g, 1, 6, 5))
    s.up(up)


def duo(s, wx, wz, fish, wp, frame, line):
    """The Worm on a barrel in front, the Fish behind."""
    sea = open_sea(s); F = Fish(scale=1.08); w = Worm(None, scale=1.25); b = barrel(None, s=2.4)
    def up(t, i):
        q = float(sea.h(np.array(wx), np.array(9.), t)); top = bar(b, wx, 9., q, t, 2.2); F.set(*fish(t)[0], t, **fish(t)[1]); hi = s.beat(line, t); w.set((wx, 9., top), 0, t, **{**dict(nod=-4 * hi, stretch=1.03 + .05 * hi, brow=(.2 + .3 * hi, .1, 0), smile=.3, lid=.06), **s.talk(line, t), **wp(t)}); s.frame(*frame(t))
    s.up(up)


@cut("36a", S[36] - .16)
def _(s):                                                              # "Everybody says it was a whale."
    wh = s.W(36, 5)[1]; duo(s, 1.5, .6, lambda t: (((-1.7, 0, 3.05 + .3 * math.sin(1.7 * t)), (0, 0, 6)), dict(smile=-.8 * smooth((t - wh) / .2), lid=.34 + .2 * smooth((t - wh) / .2), brow=(-.1, -.7 * smooth((t - wh) / .2)), gx=.35, gy=-.6, fins=(0, 0), full=1.)), lambda t: dict(turn=8 * math.sin(1.7 * t), gx=-.3), lambda t: ((0, 4, 3.6), 8.8 - .2 * t, 0, 3, .36, .5), 36)


@cut("36b", WD_[36][6][1] - .10)
def _(s):                                                              # "The Bible says a big fish."
    bf = s.W(36, 10)[1]; duo(s, 1.5, .6, lambda t: (((-1.7, 0, 3.05 + .3 * math.sin(1.7 * t + 2) + .35 * boing(t, bf, 1, 2, 3)), (0, 0, 6)), dict(smile=-.8 + 1.7 * smooth((t - bf) / .25), lid=.5 - .3 * smooth((t - bf) / .25), brow=(-.1 + .7 * smooth((t - bf) / .25), -.6 * (1 - smooth((t - bf) / .25))), gx=.4, gy=-.5, fins=(.5 * smooth((t - bf) / .3), .5 * smooth((t - bf) / .3)), full=1.)), lambda t: dict(turn=-8 + 6 * math.sin(1.7 * t), gx=.1, brow=(.35, .1, .25)), lambda t: ((0, 4, 3.6), 8.4 - .2 * t, 0, 3, .36, .5), 36)


@cut("37", S[37] - .16)
def _(s):                                                              # "Thank you." right at us, touched. Hold.
    sea = open_sea(s); F = Fish(scale=1.35); w = Worm(None, scale=.34); b = barrel(None, s=.9); a = s.S(37); W_ = mat("#d9f2ff", .05, emit=.25, spec=1.); tr = [ball(.16, W_, squash=(1, 1, 1.25)) for _ in (0, 1)]
    def up(t, i):
        k = smooth((t - .1) / .5); F.set((0, 0, 3.6 + .2 * math.sin(1.5 * t)), (4, 0, 0), t, smile=.7, lid=.26 - .05 * k + .0, low=.18, brow=(.5 * k, -.75 * k), gx=0, gy=-.25, fins=(.62 * k, .15), full=1., **ft(s, 37, t, .9)); q = float(sea.h(np.array(3.0), np.array(6.), t)); wz_ = bar(b, 3.0, 6., q, t); w.set((3.0, 6., wz_), 0, t, gx=-.6, gy=.5, turn=-14)
        [tf(o, (0, 0, -9)) for o in tr]; s.frame((0, 0, 4.0), 8.6 - .9 * smooth(t / s.d), 0, 3, fy=.36, fx=.5)
    s.up(up)


def inside(s, warm=0.):
    s.light("belly", amb=.75, fill=.55, fillc="#cfc4ff"); B = Belly(); lamp((3, 5.2, 7.5), "#ffdce2", 600, 1.5); lamp((-4, 4, 5), "#8fa8ff", 520, 1.5, False); lamp((0, 5.6, 4), "#fff0ec", 260, 1.5, False); s.up(lambda t, i: B.show(t)); return B


def weeds(s, f, seed=1):
    """Seaweed on his head and one shoulder."""
    a = [seaweed(bez((-.6, .1, .74), (.1, .45, 1.04), (.74, .40, .62)), .13), seaweed(bez((.30, .3, .86), (.78, .52, .66), (.80, .46, -.15)), .11), seaweed(bez((-.55, .2, .72), (-.85, .3, .4), (-.88, .4, -.25)), .11)]; c = seaweed(bez((-.95, -.3, 1.05), (-.75, .5, 1.25), (-.62, .75, .1)), .13)
    def up(t, i): sp_ = f.spot(i); P = f.plat(t) if f.plat else np.eye(4); [setm(o, P @ T4(*sp_["head"]) @ M4(scale=f.s)) for o in a]; setm(c, P @ T4(*sp_["chest"]) @ M4(scale=f.s) @ M4((0, 0, -.0)))
    s.up(up); return a
def T4(p, R): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p; return M


def stool(x, y): return None
def hump(loc, r=1.6): return ball(r, mat("#c9698c", .45, spec=.4), None, loc, squash=(1.1, .9, .55), seg=30)


@cut("38", S[38] - .16)
def _(s):                                                              # three days, three nights, no snacks; a tiny fish slaps him
    inside(s); sl = s.cue("slap"); hump((0, .1, .0), 1.55); f = s.folk("jonah", lambda t: dict(SITG, mood="neutral" if t < sl else "awe", mouth="" if t < sl else "o", lid=.45 if t < sl else 0, las=30, ras=30, lar=4, rar=4, lat=20, rat=20, le=50, re=50, nod=6 - 6 * smooth((t - sl) / .1), turn=20 * boing(t, sl, 1, 1.6, 3.5) + 14 * math.exp(-3 * max(0, t - sl)) * (1 if t > sl else 0), tilt=8 * boing(t, sl, 1, 2, 4), gx=.7 * smooth((t - sl - .3) / .1), pitch=4), 0, .6, 0, k=.4, wet=1., blinks=[.9, 2.0]); weeds(s, f); tfh = tinyfish(None, .95); splash(s, (0, 2.2, .2), sl + .05, 10, .5)
    s.worm((-2.55, 1.6, .05), -16, .34, 2, gx=.5, gy=.4, turn=16, lid=.35)
    def up(t, i):
        u = (t - sl) / .30; p = np.array([1.1, 1.75, 3.95]); v = (np.array([3.9 * -u if u < 0 else 2.6 * u, 0, -2.2 * u * u - .2 * u]) if u < 0 else np.array([2.4 * u, .8 * u, 1.3 * u - 1.6 * u * u])); tf(tfh, p + v, (0, 40 * u, 180 + 50 * math.sin(30 * t) * .4), (1 - .4 * max(0, 1 - abs(u) * 4), 1, 1) if abs(u) < 3.5 else .001); s.frame((0, .4, 3.75), 5.8 - .5 * smooth(t / s.d), 0, 6, fy=.37, fx=.5)
    s.up(up)


@cut("39", S[39] - .16)
def _(s):                                                              # "Are you okay in there?"
    sea = open_sea(s); F = Fish(scale=1.35); w = Worm(None, scale=.34); b = barrel(None, s=.9)
    def up(t, i):
        F.set((0, 0, 3.8 + .2 * math.sin(1.5 * t)), (-9 * smooth(t / .4), 0, 5 * math.sin(1.2 * t)), t, smile=.1, lid=.38, low=.1, brow=(.2, -.7), gx=0, gy=-.95 * smooth((t - .05) / .25), fins=(-.55, -.55), full=1. + .2 * math.sin(5 * t), **ft(s, 39, t, .9)); q = float(sea.h(np.array(-3.0), np.array(6.), t)); wz_ = bar(b, -3.0, 6., q, t); w.set((-3.0, 6., wz_), 0, t, gx=.6, gy=.5, turn=14); s.frame((0, 0, 4.0), 8.4 - .2 * t, 5, 3, fy=.36, fx=.5)
    s.up(up)


@cut("40", S[40] - .16)
def _(s):                                                              # "NOPE."
    inside(s); a = s.S(40); hump((0, .1, .0), 1.55); f = s.folk("jonah", lambda t: dict(SITG, **dict(CROSS, mood="neutral", mouth=s.says(40, t), lid=.3, nod=-7 * boing(t, a - .1, 1, 2, 4), turn=8 * boing(t, a, 1, 2.2, 3.5), pitch=-3)), 0, .6, 0, k=.4, wet=1., blinks=[a + .8]); weeds(s, f); s.worm((2.3, 1.6, .05), 16, .34, 2, gx=-.5, gy=.4, turn=-16, lid=.35); s.up(lambda t, i: s.frame((0, .4, 3.75), 4.2 - .5 * pop(t, a - .1, .4), 0, 5, fy=.37, fx=.5))


def shaft(s, k):
    """A little warm light from above; k(t) = how much."""
    L = bpy.data.lights.new("spot", "SPOT"); L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = lin("#ffdf9e"), r_(46), .9, .8; o = kit_link(bpy.data.objects.new("spot", L)); o.location = (2.2, 3.5, 11.2); o.rotation_euler = Vector((-2.2, -3.0, -8.5)).to_track_quat("-Z", "Y").to_euler(); s.up(lambda t, i: setattr(L, "energy", 5200 * k(t))); return o


@cut("41", S[41] - .20)
def _(s):                                                              # he stops running. Quiet.
    inside(s); shaft(s, lambda t: smooth((t - .5) / 2.2)); hump((0, .1, .0), 1.55); f = s.folk("jonah", lambda t: dict(SITG, mood="sad", lid=.12 * (1 - smooth((t - 1.4) / .8)), las=30, ras=30, lar=2, rar=2, lat=20, rat=20, le=46, re=46, nod=14 - 26 * smooth((t - 1.2) / 1.3), gy=-.6 + 1.5 * smooth((t - 1.2) / 1.), pitch=8 - 8 * smooth((t - 1.2) / 1.4)), 0, .6, 0, k=.4, wet=1., blinks=[.7, 2.6]); weeds(s, f); s.up(lambda t, i: s.frame((0, .4, 3.75), 5.4 - .7 * smooth(t / s.d), 0, 5, fy=.37, fx=.5))


def pray(s, y=.6, **k): f = s.folk("jonah", lambda t: dict(KNEEL, **{**PRAY, **dict(mouth=s.says(42, t), nod=8 - 2.5 * s.beat(42, t), mood="sad", pitch=4), **{a: b(t) for a, b in k.items()}}), 0, y, 0, k=.4, wet=1., blinks=[1.3, 3.1]); weeds(s, f); return f


@cut("42a", S[42] - .75)
def _(s):                                                              # he kneels and prays: "God, I ran away from you."
    inside(s); shaft(s, lambda t: 1.); pray(s, lid=lambda t: 1.); s.up(lambda t, i: s.frame((0, .4, 4.0), 5.6 - .5 * smooth(t / s.d), 14 - 5 * t / s.d, 4, fy=.37, fx=.5))


@cut("42b", WD_[42][6][1] - .30)
def _(s):                                                              # "And you saved me anyway."
    inside(s); shaft(s, lambda t: 1.1); pray(s, lid=lambda t: 1 - smooth((t - .3) / .35), nod=lambda t: 8 - 20 * smooth((t - .3) / .9) - 2 * s.beat(42, t), gy=lambda t: smooth((t - .3) / .6), mood=lambda t: "sad"); s.up(lambda t, i: s.frame((0, .4, 4.1), 3.9 - .3 * smooth(t / s.d), -7, 2, fy=.37, fx=.5))


@cut("42c", WD_[42][11][1] - .35)
def _(s):                                                              # "I'll go."
    inside(s); shaft(s, lambda t: 1.1 + .5 * smooth(t / 1.5)); pray(s, lid=lambda t: .1, nod=lambda t: -8 + 10 * bump(t, .45, .75, .95, 1.4), gy=lambda t: .8, mood=lambda t: "neutral" if t < .8 else "awe"); s.up(lambda t, i: s.frame((0, .4, 4.1), 5.4 + 1.6 * smooth(t / s.d), 0, 5, fy=.38, fx=.5))


def beach(s, **k):
    s.light("day", sun=("#fff0c8", 4.2, 44, 32), **k); ground("#f0dba6", 60, 0.); sea = Sea(.10, 60, 90, y0=-140, y1=-9, c=("#1a9bd0", "#5fd0e8", "#ffffff"), foam=.8); sea.sh.ob.location = (0, 0, -.12); hills_([(-44, -90, 24, 9, 2), (46, -96, 26, 11, 2)]); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-26, 36, 5), (22, 46, 6)))]
    [palm((x, y, 0), 7, i, 1.) for i, (x, y) in enumerate(((7.4, -5), (-7.8, -6.5), (10, -8)))]; [shell(None, (x, y, .06), .3, c) for x, y, c in ((2.4, 2.6, "#ffd9cf"), (-1.9, 3.4, "#fff2dc"), (1.2, 4.8, "#f7c6d4"), (-3.0, 1.0, "#ffe9c9"))]; [rock((x, y, 0), z, i) for i, (x, y, z) in enumerate(((4.6, -3, .8), (5.6, -2.4, .5), (-5.2, -4, .9)))]; s.up(lambda t, i: sea.show(t)); return sea


@cut("43", S[43] - .20)
def _(s):                                                              # God told the fish to let him out: sunlight on the fish
    sea = open_sea(s, sun=("#ffe9b0", 4.6, 46, 28)); F = Fish(scale=1.35); w = Worm(None, scale=.34); b = barrel(None, s=.9)
    def up(t, i):
        k = smooth((t - .25) / .4); F.set((0, 0, 3.8 + .2 * math.sin(1.5 * t)), (12 * k - 6, 0, 4 * math.sin(1.2 * t)), t, smile=-.5 + 1.3 * k, lid=.52 - .36 * k, brow=(.1 + .5 * k, -.5), gx=.15, gy=-.7 + 1.6 * k, fins=(-.5 + .7 * k, -.5 + .7 * k), full=1.); q = float(sea.h(np.array(3.0), np.array(6.), t)); wz_ = bar(b, 3.0, 6., q, t); w.set((3.0, 6., wz_), 0, t, gx=-.6, gy=.5, turn=-14); s.frame((0, 0, 4.0), 9.0 - .5 * smooth(t / s.d), -4, 2, fy=.36, fx=.5)
    s.up(up)


@cut("44a", S[44] - .16)
def _(s):                                                              # "Oh, thank goodness. On it."
    sea = open_sea(s); F = Fish(scale=1.35); on = s.W(44, 3)[1]; w = Worm(None, scale=.34); b = barrel(None, s=.9); sp_ = s.d
    def up(t, i):
        k = pop(t, on - .1, .3) * (1 - smooth((t - on - .75) / .2)); r = bump(t, 0, .25, .9, 1.2); h = smooth((t - on - .8) / .5); F.set((0, 0, 3.8 - .4 * r + .2 * math.sin(1.5 * t) + .05 * h * math.sin(40 * t)), (-5 * r - 7 * h, 0, 0), t, smile=.7 - .9 * h, lid=.40 + .25 * r - .34 * h, brow=(.3 + .5 * h, -.6), gy=-.2, fins=(-.3 * r - .3 * h, k - .3 * h), full=1. + .5 * h, squash=.10 * r + .16 * h, **(ft(s, 44, t, .9) if h < .05 else dict(talk=0, pucker=h))); q = float(sea.h(np.array(-3.0), np.array(6.), t)); wz_ = bar(b, -3.0, 6., q, t); w.set((-3.0, 6., wz_), 0, t, gx=.6, gy=.5, turn=14, brow=(.5 * h, -.3 * h, 0)); s.frame((0, 0, 4.0), 8.6 - .6 * smooth(t / s.d), 0, 3, fy=.36, fx=.5)
    s.up(up)


@cut("44b", Q["spit"] - .10)
def _(s):                                                              # BLEHHH: out he flies
    sea = open_sea(s); F = Fish(scale=1.35); a = .10; W_ = WHO["jonah"]["size"]; rg = random.Random(5); DR = mat("#dff4ff", .2, spec=.7); D = [(ball(rg.uniform(.10, .30), DR, seg=10), rg.uniform(-1, 1), rg.uniform(-.5, 1.4), rg.uniform(7, 15), rg.uniform(0, .5)) for _ in range(46)]
    def pl(t): d = max(0, t - a); p = np.array([-.6 * d, 1.5 + 9.5 * d, 3.6 + 8.2 * d - 6.2 * d * d]); return M4(p) @ M4(rot=(-58 + 26 * d, 0, 10 * math.sin(6 * d))) @ M4(rot=(0, 0, 25 - 380 * d)) @ M4((0, 0, -2.4)) @ M4(scale=(.35 + .65 * min(1, d * 5)) if d > 0 else .001)
    s.folk("jonah", lambda t: dict(mood="awe", mouth="a", hip=1.99, fk=(20 + 12 * math.sin(20 * t), 20, -8 - 12 * math.sin(20 * t), 20), las=150 + 20 * math.sin(22 * t), ras=150 - 20 * math.sin(22 * t), lar=26, rar=26, le=10, re=10), 0, 0, 0, feet=still(0, 0, 0, W_), k=.4, wet=1., plat=pl); w = Worm(None, scale=.40); b = barrel(None, s=1.0)
    def up(t, i):
        o = smooth((t - .02) / .10) * (1 - .8 * smooth((t - .8) / .4)); F.set((0, 0, 3.4 + .06 * math.sin(50 * t) * o), (10 * o, 0, 0), t, mouth=o, lid=.75 * o, brow=(.1, -.4), fins=(.75 * o, .75 * o), full=1 - o, squash=-.14 * o + .3 * boing(t, a, 1, 2, 3), wag=1.5)
        for q, x, z, v, e in D: d = t - a - e; tf(q, (x * (1 + 4 * max(0, d)), 2.5 + v * max(0, d), 3.6 + (3 + 5 * z) * d - 8 * d * d), None, 1 if d > 0 else .001)
        z = float(sea.h(np.array(4.4), np.array(5.), t)); wz_ = bar(b, 4.4, 5., z, t); w.set((4.4, 5., wz_), 0, t, gx=-.6, gy=.5, turn=-14, brow=(.9, -.3, 0), open_=.5, wide=.1, lid=0); s.frame((0, 0, 5.0), 12.4, 0, 3, fy=.38, fx=.5, roll=1.6 * math.sin(30 * t) * math.exp(-3 * t))
    s.up(up)


def dripping(s, f, n=8, seed=3):
    W_ = mat("#cfeaff", .1, spec=.8); rg = random.Random(seed); D = [(ball(.065, W_, squash=(1, 1, 1.5), seg=8), rg.uniform(-1.4, 1.4), rg.uniform(0, 1), rg.uniform(1.0, 1.5)) for _ in range(n)]
    def up(t, i):
        H = f.spot(i)["chest"][0]
        for b, x, ph, v in D: u = (v * t + ph) % 1; tf(b, (H[0] + x, H[1] + .75, H[2] - .8 - u * u * (H[2] - .8)), None, 1)
    s.up(up)


@cut("44c", Q["land"] - .34)
def _(s):                                                              # face first in the sand
    beach(s); a = .34; W_ = WHO["jonah"]["size"]; SD = mat("#ead196", 1., spec=0); rg = random.Random(2); D = [(ball(rg.uniform(.08, .26), SD, seg=8), rg.uniform(0, 6.28), rg.uniform(.8, 3.4), rg.uniform(2, 7)) for _ in range(60)]; lathe([(0, .32), (.7, .34), (1.3, .22), (1.9, 0)], SD, None, 30, loc=(1.55, .6, -.04))
    def pl(t): u = min(1, t / a); v = max(0, t - a); fall = smooth(v / .42) ; ang = 118 - 0 * u; return M4((-1.9 * 1, .6, 0)) @ M4((3.5, 0, 0)) @ M4((-6.5 * (1 - u), -4 * (1 - u), 7.5 * (1 - u) ** 1.0 + .2)) @ M4(rot=(0, 160 - 62 * fall - 60 * (1 - u) + 4 * boing(v, .42, 1, 3, 5), 0)) @ M4(rot=(0, 0, 90)) @ M4((0, 0, -5.0))
    f = s.folk("jonah", lambda t: dict(mood="neutral", lid=1., hip=1.99, fk=(4 + 18 * math.exp(-4 * max(0, t - a)) * math.sin(22 * t), 14, 0 - 18 * math.exp(-4 * max(0, t - a)) * math.sin(22 * t), 22), las=30, ras=30, lar=52, rar=52, le=16, re=16, nod=-24), 0, 0, 0, feet=still(0, 0, 0, W_), k=.4, wet=1., plat=pl); s.worm((-2.5, 2.4, 0), -16, .34, 2, gx=.5, gy=.2, turn=16, brow=(.6, -.3, 0), lid=0)
    def up(t, i):
        v = t - a
        for b, q, r, w in D: z = w * v - 8 * v * v; tf(b, (1.6 + (r * math.cos(q)) * v * 1.4, .6 + r * math.sin(q) * v * 1.4, max(.02, .3 + z)), None, 1 if v > 0 else .001)
        s.frame((0, 0, 2.6), 8.4, 0, 9, fy=.40, fx=.5, roll=2.4 * boing(t, a, 1, 6, 6))
    s.up(up)
