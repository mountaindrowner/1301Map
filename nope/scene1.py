from play import *
S, E, Q = S_, E_, CUE
HS = [(-9, -14, 15, 6.5, 1.5), (11, -20, 18, 8.5, 1.5), (-26, -34, 26, 12, 2), (3, -46, 26, 13, 2), (30, -44, 26, 12, 2)]


def country(s, sea=True, look="day", **lk):
    """Green hills by the sea."""
    s.light(look, **lk); hills_(HS); ground("#9ed468"); hf = hillh(HS); tufts(220, (-13, 13, -14, 8), 3, hf=hf); [cloud((x, y, z), q, seed=i) for i, (x, y, z, q) in enumerate(((-26, -90, 34, 4.4), (24, -100, 40, 5), (0, -110, 52, 4)))]
    [palm((x, y, hf(x, y) - .1), 5.5, i) for i, (x, y) in enumerate(((-8, -10), (9.5, -12), (13, -11)))]; return hf


@cut("1", 0)
def _(s):                                                              # sunlight sweeps over the hills and the sea
    s.cam.fov(48); L = s.light("day", sun=("#fff0c8", 4.2, 30, 60)); hs = [(-13, -24, 17, 9, 1), (17, -34, 21, 11, 1), (-34, -60, 32, 15, 2), (44, -70, 32, 16, 2)]; hills_(hs); hf = hillh(hs); sea = Sea(.16, 90, 100, y0=-160, y1=30, c=("#1a86cf", "#4fc0ec", "#ffffff"), foam=.5)
    tufts(120, (-24, 2, -34, -12), 2, hf=lambda x, y: hf(x, y), s=1.6); [palm((x, y, hf(x, y) - .2), 8, i, 1.2) for i, (x, y) in enumerate(((-10, -20), (-17, -17), (12, -24), (19, -22)))]; [cloud((x, y, z), q, seed=i) for i, (x, y, z, q) in enumerate(((-30, -150, 42, 7), (34, -170, 56, 8), (0, -190, 74, 7)))]
    bl = mesh([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [(0, 1, 2, 3)], mat("#000000")); bl.visible_camera = bl.visible_diffuse = bl.visible_glossy = False
    bs = [(bird(None, 1.5), k) for k in range(4)]; sun = ball(6, mat("#fff3c0", emit=3.), None, (-24, -200, 40), seg=30); noshadow(sun); b = barrel(None, (0, 0, 0), None, 1.0); w = Worm(None, scale=.42)
    def up(t):
        sea.show(t + 3); u = t / s.d; bl.location = (0, 60 - 330 * smooth(.12 + u * 1.25), 60); s.cam.look((5 - 8 * u, 26 - 9 * u, 6.2 + 2.6 * u), (-1 - 1.5 * u, -30, 9.5 - 2.0 * u), 3 - 5 * u)
        for (g, fl), k in bs: fl(t + k * .3); tf(g, (9 - 6.5 * t - 2.1 * (k % 3), -4 - 2.2 * k, 8.5 + .8 * k + .3 * math.sin(3 * t + k)), (0, 0, 80))
        z = float(sea.h(np.array(-4.6 + .4 * t), np.array(4.), t + 3)); tf(b, (-4.6 + .4 * t, 4., z - .45), (8 * math.sin(2 * t), 90, 14)); w.set((-4.6 + .4 * t, 4., z + .02), 10, t, gx=-.3, gy=.4, lid=.1, smile=.6, brow=(.5, 0, 0), turn=-10)
    s.up(up)


@cut("2", S[2] - .22)
def _(s):                                                              # Storm: "On it!" and a man's hat goes flying
    hf = country(s); st = Storm(scale=.92); a = s.S(2); h = s.cue("hat") - .20; hat = lathe([(1.35, 0), (1.40, .05), (.72, .10), (.70, .5), (.52, .72), (0, .76)], mat("#e0b45a", .8), None, 32); lathe([(.715, .12), (.73, .14), (.72, .28), (.70, .30)], mat("#b5452f", .8), hat, 32)
    def m(t):
        u = smooth((t - h + .02) / .16); q = dict(turn=0, nod=-12 - 6 * u, gy=1, mood="happy" if t < h - .1 else "awe", mouth="" if t < h else "o", pitch=-7 * u, las=8 + 120 * u, ras=8 + 120 * u, lar=12 + 25 * u, rar=12 + 25 * u, le=20 + 30 * u, re=20 + 30 * u); return q
    f = s.folk("man4", m, 0, 0, 0, k=1.); s.worm((2.05, 1.6, 0), 24, .24, 1, gy=.7, turn=-14)
    def up(t, i):
        sal = pop(t, a - .10, .32); blow = smooth((t - h + .10) / .14) * (1 - smooth((t - h - .35) / .3)); hop = boing(t, a - .1, .55, 2.6, 5); st.set((0, -1.2, 8.9 + hop), 0, t, hands=(None, (2.6 + (1.45 - 2.6) * sal, .9 + .9 * sal, -1.05 + 2.25 * sal)), squash=-.12 * boing(t, a - .1, 1, 3, 5) + .1 * blow, smile=.8, brow=(.5 - .3 * blow, .25 * blow, 0), gy=-.35 * smooth((t - .75) / .2), **(s.talk(2, t) if t < h - .06 else dict(open_=.45 * blow, wide=0.)), pit=10)
        H = f.spot(i)["head"]; p, R = H[0], H[1]; v = max(0, t - h); tf(hat, p + R @ np.array([0, 0, .62]) + np.array([-7.5 * v, 1.2 * v, 5.5 * v - 3 * v * v]), R @ Rx(r_(300 * v)) @ Ry(r_(-420 * v)), 1.0); s.frame((0, 0, 7.1), 6.6 - .25 * smooth(t / s.d), 0, 1, fy=.36, fx=.5)
    s.up(up)


@cut("3", Q["leap"] + .06)
def _(s):                                                              # Fish: leaps, salutes, belly flops
    s.light("day"); sea = Sea(.22, 60, 90, y0=-140, y1=24, c=("#1a86cf", "#4fc0ec", "#ffffff")); hills_([(-30, -70, 24, 11, 2), (28, -80, 28, 13, 2)]); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-22, 34, 5), (24, 44, 6)))]
    F = Fish(scale=.95); a = s.S(3); fl = s.cue("flop"); up0 = -.10; W_ = mat("#e8f8ff", .3, spec=.5); rg = random.Random(4); dr = [(ball(rg.uniform(.10, .34), W_, seg=10), rg.uniform(0, 6.28), rg.uniform(2.2, 5.5), rg.uniform(5, 10), i % 2) for i in range(70)]; wb = barrel(None, s=.8); W1 = Worm(None, scale=.3)
    def up(t, i):
        sea.show(t); top = 7.4; r = smooth((t - up0) / .34); dn = max(0., (t - (fl - .42)) / .42); z = -4.2 + (top + 4.2) * r - (top + .2) * min(1, dn) ** 2 - (.9 * boing(t, fl, 1, 1.6, 3) if t > fl else 0); hang = bump(t, .3, .5, fl - .5, fl - .3)
        tilt = -26 * (1 - r) + 8 * hang * math.sin(3 * t) + 4; sal = pop(t, a - .12, .30) * (1 - smooth((t - fl + .5) / .2)); ex = smooth((t - fl + .45) / .2) * (1 - smooth((t - fl - .1) / .2)); sq = .75 * boing(t, fl - .02, 1, 1.4, 4) - .22 * (1 - r)
        F.set((0, 0, z), (tilt, 0, 6 * math.sin(2 * t) - 8), t, fins=(ex, sal * .98 + ex * .4), smile=.8, brow=(.4 + .5 * ex, 0), lid=.30 - .3 * ex, talk=s.talk(3, t)["open_"] * 1.1, pucker=1 - s.talk(3, t)["wide"], squash=sq, wag=1.2, mouth=.10 * ex, gy=-.35); S2 = t - fl
        for b, q, v, vz, k in dr: tt = S2 if k else t - .02; g = 0 if tt < 0 or tt > 1.3 else 1; tf(b, (2.4 * math.cos(q) + v * math.cos(q) * tt, 1.4 * math.sin(q) + v * math.sin(q) * tt, max(-1, .2 + vz * tt - 9 * tt * tt)), None, max(.001, g * (1 - .5 * max(0, tt)) * (1.15 if k else .8)))
        z = float(sea.h(np.array(3.0), np.array(6.), t)); wz_ = bar(wb, 3.45, 6., z, t); W1.set((3.0, 6., wz_), 0, t, gx=-.6, gy=.5, turn=-20, smile=.2, brow=(.4, 0, 0)); s.frame((0, 0, 7.0), 9.4, 0, 0, fy=.36, fx=.5)
    s.up(up)


@cut("4", Q["pop"] - .10)
def _(s):                                                              # Plant pops out of the dirt and salutes
    hf = country(s); P = Plant(scale=.72); p0 = s.cue("pop"); a = s.S(4); D = mat("#8a5a34", .95); lathe([(0, .30), (.35, .28), (.75, .12), (1.1, 0)], D, None, 30); rg = random.Random(1); dr = [(ball(rg.uniform(.06, .17), D, seg=8), rg.uniform(0, 6.28), rg.uniform(1, 3), rg.uniform(3, 7)) for _ in range(26)]; s.worm((1.55, 1.0, 0), 22, .22, 2, turn=-10, gy=.5)
    def up(t, i):
        g = pop(t, p0, .42, 1.6); sal = pop(t, a - .1, .30); P.set((0, 0, 0), 0, t, grow=g, salute=sal, **s.talk(4, t), brow=(.4, 0, 0), bend=(.35 * boing(t, p0, 1, 2.4, 4), 0), H=4.6, tilt=-5 * sal)
        for b, q, v, vz in dr: tt = t - p0; tf(b, (.3 * math.cos(q) + v * math.cos(q) * max(0, tt), .3 * math.sin(q) + v * math.sin(q) * max(0, tt), max(.05, .1 + vz * max(0, tt) - 8 * max(0, tt) ** 2)), None, 1 if tt > 0 else .01)
        s.frame((0, 0, 3.75), 4.6 - .2 * t, 4, 3, fy=.38, fx=.5)
    s.up(up)


@cut("5a", S[5] - .14)
def _(s):                                                              # everything that obeys, stacked top to bottom
    s.light("day"); sea = Sea(.16, 60, 90, y0=-140, y1=26, c=("#1a86cf", "#4fc0ec", "#ffffff")); hills_([(-6.4, -5, 6.4, 3.6, .8), (-30, -70, 24, 11, 2), (28, -80, 28, 13, 2)]); st = Storm(scale=.86); F = Fish(scale=.80); P = Plant(scale=.62); [cloud((x, -120, z), q, seed=i) for i, (x, z, q) in enumerate(((-22, 44, 5), (24, 54, 6)))]
    s.worm((-3.7, .4, 1.0), 14, .30, 2, turn=14)
    def up(t, i):
        sea.show(t); k = lambda q: abs(math.sin(4.2 * t + q)); st.set((1.1, -2, 8.6 + .3 * k(0)), 0, t, hands=((-2.4, 1.0, .9 + .2 * k(0)), (2.4, 1.0, .9 + .2 * k(1))), smile=1, brow=(.6, 0, 0), open_=.25, pit=8); F.set((1.5, 0, 1.5 + .3 * k(1.)), (8, 0, 6), t, fins=(.7 + .2 * k(0), .7 + .2 * k(1)), smile=1, brow=(.5, 0), lid=.22, gy=-.2)
        P.set((-2.5, -2.4, 2.35), 8, t, bend=(.4 * math.sin(4.2 * t), 0), H=4.0, brow=(.5, 0, 0), smile=1, open_=.2, tilt=6 * math.sin(4.2 * t)); s.frame((0, 0, 3.6), 9.8 - .3 * t, 0, 3, fy=.40, fx=.5)
    s.up(up)


def jset(s, look="day", **k): hf = country(s, look=look, **k); return hf
JX = dict(x=0., y=0.)


@cut("5b", WD_[5][3][1] - .12)
def _(s):                                                              # except one guy: his back
    jset(s); a = 0.
    def m(t): return dict(CROSS, mood="neutral", turn=4 * math.sin(2 * t), roll=3, nod=6 - 8 * bump(t, .4, .55, .7, .9), pitch=-2)
    s.folk("jonah", m, 0, 0, 180, k=2.); s.worm((1.9, 1.2, 0), 160, .24, 2, turn=20); s.up(lambda t, i: s.frame((0, 0, 4.7), 5.2 - 1.0 * smooth(t / s.d), 6 - 8 * smooth(t / s.d), 4, fy=.38))


@cut("6", S[6] - .16)
def _(s):                                                              # "Nope."
    jset(s); a = s.S(6); j = s.folk("jonah", lambda t: dict(CROSS, mood="smug" if t < a - .02 else "neutral", mouth=s.says(6, t), nod=2 - 7 * boing(t, a - .1, 1, 2, 4) + 6 * bump(t, a - .02, a + .12, a + .3, a + .6), turn=10 * boing(t, a, 1, 2.2, 3.5), lid=.3, pitch=-3), 0, 0, 0, k=.4, blinks=[a + .85]); s.worm((1.85, .7, 0), 18, .24, 3, turn=-14); s.up(lambda t, i: s.frame((0, .4, 4.75), 3.9 - .35 * pop(t, a - .1, .4), -2, 2, fy=.36))


@cut("7", S[7] - .18)
def _(s):                                                              # his whole job is telling people what God says
    jset(s); T = s.W(7, 2)[1] - .1; W_ = WHO["jonah"]["size"]
    def m(t): u = smooth((t - T) / .28); q = dict(mix(CROSS, dict(lar=60, rar=60, le=95, re=95), u), mood="neutral", turn=12 * (1 - u), nod=-4 * u + 3 * u * math.sin(7 * t), tilt=7 * u * math.sin(3.5 * t), roll=2.5 * u * math.sin(3.5 * t), lid=.3 + .7 * u, mouth="puff" if u > .6 and math.sin(9 * t) > -.2 else ""); q.update(ears(0, 0, 0, W_, u)) if u > 0 else None; return q
    s.folk("jonah", m, 0, 0, 0, k=.4); s.worm((-1.9, .9, 0), -20, .24, 1, turn=16, gy=.6); s.up(lambda t, i: s.frame((0, .4, 4.75), 4.6 + .4 * smooth(t / s.d), 5, 2, fy=.37))


@cut("8", S[8] - .14)
def _(s):                                                              # "He had one job." Hold.
    jset(s); a = s.E(8); W_ = WHO["jonah"]["size"]
    def m(t): u = smooth((t - a - .15) / .5); return dict(dict(mood="neutral", lid=1 - .75 * u, turn=-20 + 20 * u, nod=-2, gx=0, tilt=4 * (1 - u) * math.sin(3 * t)), **ears(0, 0, 0, W_, 1.))
    s.folk("jonah", m, 0, 0, 0, k=.4, blinks=[a + .95]); s.worm((-1.5, .9, 0), -14, .24, 1, turn=10, gx=0, gy=0, lid=.35); s.up(lambda t, i: s.frame((0, .4, 4.65), 3.5, 0, 2, fy=.36))


@cut("9", S[9] - .16)
def _(s):                                                              # zoom in, and in, and in, to the Worm
    jset(s); z = s.cue("zoom"); fx = s.cue("flex"); w = Worm(None, scale=.30); P0 = np.array([1.75, 1.3, 0]); W_ = WHO["jonah"]["size"]; s.folk("jonah", lambda t: dict(dict(mood="neutral", lid=1., tilt=4 * math.sin(3 * t)), **ears(0, 0, 0, W_, 1.)), 0, 0, 0, k=.4)
    tufts(26, (.9, 2.6, .3, 1.0), 9, s=.55); tufts(12, (1.25, 2.3, 1.75, 2.1), 5, s=.3)
    def up(t, i):
        k = sum(smooth((t - q + .10) / .22) for q in z); wd = float(np.interp(k, [0, 1, 2, 3], [6.2, 3.6, 2.0, 1.12])); f = smooth(min(1, k)); tg = np.array([0, .4, 4.2]) * (1 - f) + (P0 + [0, 0, .50]) * f; fl = pop(t, fx - .02, .3, 1.4) * (1 if t > fx - .02 else 0); an = smooth((t - fx + .22) / .2) * (1 - smooth((t - fx) / .12)); hi = s.beat(9, t)
        q = s.talk(9, t); w.set(P0, 0, t, flex=min(1.15, fl), stretch=1 + .10 * fl - .16 * an + .04 * hi, lean=.05, turn=8 * math.sin(1.3 * t) * (1 - fl), tilt=4 * math.sin(2.1 * t + 1), nod=-5 * hi - 6 * fl + 8 * an, brow=(.15 + .3 * hi, .15 + .75 * fl, 0), lid=.12 + .10 * fl, smile=.35 + .4 * fl, gx=0, gy=.05, **q); s.frame(tg, wd, 0, 5 + 3 * k, fy=.34 + .02 * k, fx=.5)
    s.up(up)
